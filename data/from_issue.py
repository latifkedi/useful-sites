# -*- coding: utf-8 -*-
"""Turns an approved issue into a directory record.

Run by .github/workflows/approve-link.yml when a maintainer puts the
`approved` label on a "Suggest a link" issue. It appends a record to
data/notes/<category>.json, rebuilds, and the workflow opens a pull request with the result.

The point is not to save typing. It is that a submission which sits in an
issue is worth nothing until someone transcribes it, and transcription is
exactly the step that gets postponed. This closes that gap while leaving the
final say with a human: the workflow opens a PR, it does not merge one.

Nothing here trusts the issue text. The URL is checked, duplicates are
refused, tags go through the canonical table, and the record is written as JSON
data -- there is no code for a submission to break into.
"""
import io
import json
import os
import re
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)

from linkstate import address, quoted  # noqa: E402
from notes import CATS, load_records  # noqa: E402
from tags import normalise, UNCOUNTED, MAX_TAGS  # noqa: E402

NOTES = os.path.join(D, 'notes')
REMOVED = os.path.join(D, 'removed.txt')
# A submission is credited to the community source, not to the owner's archive:
# the default ('kedi') claimed the owner had gone through it first-hand.
SOURCE = 'community'
CAT_BY_EN = dict((c[2], c[0]) for c in CATS)
# The labels of .github/ISSUE_TEMPLATE/new-link.yml, in lower case.
LABELS = ('url', 'name', 'category', 'what does it do?', 'how does it differ?', 'tags (optional)', 'checks',
          'licence')
# Characters nobody sees: controls (one in feed.xml makes the whole feed unreadable),
# zero-width blanks and the marks that turn the direction of the text around them.
INVISIBLE = re.compile('[\x00-\x1f\x7f-\x9f\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\ufeff]')


class Refused(Exception):
    """Something in the issue makes it unusable. The workflow reports it."""


def fields(body):
    """Splits a GitHub issue-form body into {heading: value}.

    Issue forms render as '### Label' followed by the value. Empty optional
    fields come through as the literal '_No response_'.

    What the maintainer who puts the label on cannot see does not count: an HTML
    comment is dropped, and only the first of two equal headings is the field -- a
    second "### URL" inside a description used to replace the address. Any other
    heading belongs to the text it stands in, which used to end there.
    """
    out, key = {}, None
    body = re.sub(r'<!--.*?(-->|\Z)', '', (body or '').replace('\r\n', '\n'), flags=re.S)
    for line in body.split('\n'):
        label = line[4:].strip().lower() if line.startswith('### ') else ''
        if label in LABELS and label not in out:
            key = label
            out[key] = []
        elif key:
            out[key].append(line)
    out = {k: '\n'.join(v).strip() for k, v in out.items()}
    return {k: '' if v == '_No response_' else v for k, v in out.items()}


def norm(u):
    u = re.sub(r'^https?://', '', u.strip().lower())
    u = re.sub(r'^www\.', '', u)
    return u.rstrip('/')


def same_page(a, b):
    """Whether two addresses are one page: equal without the query, and one query says
    nothing the other contradicts. watch?v=A&t=10s is watch?v=A, and x.dev/?ref=y is
    x.dev; watch?v=A is not watch?v=B, which used to refuse every new video."""
    bare = lambda u: re.split(r'[?#]', norm(u))[0].rstrip('/')  # noqa: E731
    query = lambda u: set(filter(None, address(norm(u)).partition('?')[2].split('&')))  # noqa: E731
    return norm(a) == norm(b) or bare(a) == bare(b) and (query(a) <= query(b) or query(b) <= query(a))


def parse(body):
    f = fields(body)
    url = f.get('url', '').strip()
    if not re.match(r'^https?://[^\s<>"]+\.[^\s<>"]+$', url):
        raise Refused('URL does not look like a URL: %s' % (quoted(url, 120) or 'it is empty'))
    if INVISIBLE.search(url) or '@' in re.split(r'[/?#]', url)[2]:
        raise Refused('URL hides where it leads (an invisible character, or a user name before the host)')
    if len(url) > 400:
        raise Refused('URL is absurdly long')

    line = lambda k: ' '.join(INVISIBLE.sub(' ', f.get(k, '')).split())  # noqa: E731
    name = line('name')[:80]
    if not name:
        raise Refused('Name is empty')

    what = line('what does it do?')
    diff = line('how does it differ?')
    if not what:
        raise Refused('"What does it do?" is empty')

    # The form makes the box required, but an issue body can be edited after the
    # fact; without the consent there is no licence to publish the text under.
    if not re.search(r'^- \[[xX]\] ', f.get('licence', ''), re.M):
        raise Refused('The licence box (CC BY 4.0 for the text you wrote) is not ticked')

    cat = CAT_BY_EN.get(f.get('category', '').strip())

    raw = [t.strip() for t in re.split(r'[,;]', f.get('tags (optional)', '')) if t.strip()]
    tg = cap_tags(normalise(raw))

    return {'url': url, 'name': name, 'cat': cat, 'tags': tg,
            'what': what[:400], 'diff': diff[:400]}


def cap_tags(tags):
    """At most MAX_TAGS tags besides price and licence, the same ceiling test_build holds."""
    out, n = [], 0
    for t in tags:
        if t not in UNCOUNTED:
            if n == MAX_TAGS:
                continue
            n += 1
        out.append(t)
    return out


def removed_reason(url, path=REMOVED):
    """Why this URL was taken out of the directory on purpose, or None.

    removed.txt holds one URL per line, a tab, then the reason; '#' lines are comments.
    """
    if not os.path.exists(path):
        return None
    for line in io.open(path, encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        u, _, why = line.rstrip('\n').partition('\t')
        if same_page(u, url):
            return why or 'no reason recorded'
    return None


def already_there(url):
    # Checked against the notes themselves, not the built links.js: the notes
    # are the source of truth, and links.js can lag behind an unbuilt edit.
    return any(same_page(d['url'], url) for d in load_records(NOTES))


def record(rec, issue, now=None):
    """The note to append, as plain data.

    Nothing from the issue is ever written as code any more: notes are JSON,
    so a crafted description has nothing to break out into. The submitter
    wrote one language in one voice, so both fields carry the same text, and
    the "review" field says so -- test_build.py fails while it is present,
    which keeps the pull request red until a person has done the pass.
    """
    tr = rec['what'] + ((' ' + rec['diff']) if rec['diff'] else '')
    why = 'from issue #%d -- description needs a pass: one language, one voice' % issue
    if not rec['cat']:
        why += '; category was "Not sure", filed under araclar'
    # "added" is the day it arrived; without it the build dated the record by
    # its source's intake, which for a submission meant nothing.
    return {'url': rec['url'], 'name': rec['name'], 'tags': rec['tags'],
            'tr': tr, 'en': tr, 'src': SOURCE,
            'added': int(time.time() if now is None else now), 'review': why}


def append(note, cat):
    path = os.path.join(NOTES, cat + '.json')
    have = json.load(io.open(path, encoding='utf-8')) if os.path.exists(path) else []
    io.open(path, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(have + [note], ensure_ascii=False, indent=2) + '\n')


def main():
    body = os.environ.get('ISSUE_BODY', '')
    issue = int(os.environ.get('ISSUE_NUMBER', '0') or 0)
    try:
        rec = parse(body)
        if already_there(rec['url']):
            raise Refused('This URL is already in the directory')
        why = removed_reason(rec['url'])
        if why:
            raise Refused('This URL was removed on purpose (data/removed.txt): %s' % why)
    except Refused as e:
        io.open(os.path.join(D, '..', 'issue-error.txt'), 'w',
                encoding='utf-8').write(str(e))
        print('refused:', e)
        return 1

    cat = rec['cat'] or 'araclar'
    append(record(rec, issue), cat)
    print('appended to notes/%s.json:' % cat, rec['name'], '->', rec['url'])
    print('category:', rec['cat'] or 'araclar (was Not sure)')
    print('tags    :', rec['tags'] or '(none)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
