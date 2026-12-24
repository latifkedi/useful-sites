# -*- coding: utf-8 -*-
"""Scans the links in links.js and writes the failures to rapor.md.

Meant for GitHub Actions; runs locally too:  python data/ci_check.py

One classification drives both the report and verified.json. The first
version used two: the report called only 404/410/no-answer "dead", while
verified.json marked everything outside a short list of blocking codes as
dead -- so a 400 or a 418 from a bot-shy site read as "suspect" in the report
and showed up on the site as a Dead badge. Eleven live entries carried one.

    ok       the page answered below 400
    dead     404 or 410, or the host name does not resolve
    suspect  anything else: other 4xx/5xx, timeouts, refused connections, TLS
             failures -- the usual signature of bot blocking or a slow server,
             not of a page that is gone

A link that answers is still reported, apart from the failures, when it answers
from somewhere else (linkstate.moved): another registered domain, a subdomain's
bare domain, or a deep page's front door. Nine entries once read "checked 21
December" while their addresses showed the products that had replaced them.
Nothing is marked on the site; a person looks, then data/readdress.py or a new
description. (A page put up for sale at its own address answers without moving:
data/ci_fresh.py reads the titles for that.)

An entry is marked "olu" (the Dead badge on the site) only after DEAD_AFTER
consecutive dead scans; a first dead scan counts as suspect. Sites go down
for an afternoon, and a directory that removes a link on one bad Monday
teaches its readers to ignore the badge.

data/manual.json holds decisions a person made after checking by hand
("opens fine in a browser; the scanner gets a 404"). They win over the scan in
verified.json, so a weekly run cannot undo them -- the first version of this
check re-flagged every hand-verified entry each Monday. They are still listed
in the report while the scan keeps failing, so a stale decision gets noticed.
"""
import json
import re
import io
import os
import sys
import time
import datetime
import concurrent.futures as cf

import requests
import urllib3

urllib3.disable_warnings()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readlinks  # noqa: E402
from notes import key  # noqa: E402
from linkstate import (classify, is_bot_block, next_state, may_write, recheck_due, orphan_keys,  # noqa: E402
                       scan_changes, moved, moved_ok, shown, cell, DEAD_AFTER)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
# The Accept header matters: crates.io answers the same URL as an API or as the
# page depending on it, and without text/html it returns 404 to the scanner.
HEADERS = {'User-Agent': UA, 'Accept-Language': 'tr,en;q=0.9',
           'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}

# HEAD is tried first because it is cheap, but only a GET is believed: plenty of
# servers refuse HEAD or answer it differently from a real page load. The first
# version retried only on a short list of codes -- not 404 -- so a HEAD-shy
# site (Kaggle, Wolfram Alpha, crates.io) was marked dead on a HEAD 404 while
# serving the page to every browser.

# requests wraps a failed DNS lookup in a plain ConnectionError; the cause is
# only visible in the message. A name that does not resolve is a gone domain,
# unlike a refused or timed-out connection.
DNS_SIGNS = ('NameResolutionError', 'getaddrinfo failed', 'Name or service not known',
             'nodename nor servname', 'No address associated', 'Temporary failure in name')

MANUAL_STATES = ('ok', 'engel')
PAGE_BYTES, PAGE_SECONDS = 1000000, 20
MOVED = {'domain': 'other domain', 'root': 'subdomain gone', 'home': 'page gone'}


def start_of(r):
    """A streamed response holding only the start of its body. Read whole, one address
    that answers with a live stream or a disk image never ended, and the job's time
    limit then threw away the week's scan with it."""
    body, end = b'', time.monotonic() + PAGE_SECONDS
    with r:
        for part in r.iter_content(4096):
            body += part
            if len(body) >= PAGE_BYTES or time.monotonic() > end:
                break
    r._content = body                  # what .text and .content read
    return r


def check(rec):
    """None when the link is fine, otherwise what went wrong -- or, for a link
    that answers from another address, {"moved": kind, "to": address}."""
    try:
        return _check(rec)
    except Exception as e:             # one odd URL must not abort the whole scan
        return {'name': rec['name'], 'url': rec['url'], 'cat': rec.get('cat_tr', ''),
                'status': 0, 'error': type(e).__name__, 'dns': False}


def _check(rec):
    url = rec['url']
    out = {'name': rec['name'], 'url': url, 'cat': rec.get('cat_tr', '')}
    for method in ('head', 'get'):
        try:
            try:
                r = requests.request(method, url, headers=HEADERS,
                                     timeout=(6, 14), allow_redirects=True,
                                     verify=True, stream=(method == 'get'))
            except requests.exceptions.SSLError:
                r = requests.request(method, url, headers=HEADERS,
                                     timeout=(6, 14), allow_redirects=True,
                                     verify=False, stream=(method == 'get'))
            if method == 'get':
                r.close()
            out['status'] = r.status_code
            out.pop('error', None)
            out.pop('dns', None)
            if r.status_code < 400:
                kind = moved(url, r.url)
                return dict(out, moved=kind, to=r.url) if kind else None
            if method == 'head':
                continue                # never trust a failed HEAD; ask again with GET
            return out
        except requests.exceptions.RequestException as e:
            out['status'] = 0
            out['error'] = type(e).__name__
            out['dns'] = any(s in repr(e) for s in DNS_SIGNS)
    return out


def load_manual():
    path = os.path.join(ROOT, 'data', 'manual.json')
    if not os.path.exists(path):
        return {}
    data = json.load(io.open(path, encoding='utf-8'))
    bad = [k for k, v in data.items() if v.get('s', '' if not v.get('to') else 'ok') not in MANUAL_STATES]
    if bad:
        raise ValueError('manual.json: "s" must be one of %s, or left out beside "to" -- %s' % (MANUAL_STATES, bad[:3]))
    # "r" is required: 99 of 106 entries once had none, so all of them fell due
    # a year after "d" -- in the same week of October 2027.
    nodate = [k for k, v in data.items() if not re.match(r'^\d{4}-\d{2}-\d{2}$', v.get('d', ''))
              or not re.match(r'^\d{4}-\d{2}-\d{2}$', v.get('r', ''))]
    if nodate:
        raise ValueError('manual.json: every entry needs "d" (decided) and "r" (look again), '
                         'both YYYY-MM-DD; python data/mark_ok.py writes both -- %s' % nodate[:3])
    return data


def write_verified(links, results, manual, today):
    """Refreshes verified.json; returns {url: final status} and what changed.

    The site shows "last verified" on every entry and this file is where that
    comes from: the top-level "scanned" date, or an entry's own "d" where it
    has one (a dead entry's last good date). "f" counts consecutive dead scans. The changes are measured
    against the file as the previous scan left it, so the report can lead with
    what is new this week.
    """
    path = os.path.join(ROOT, 'data', 'verified.json')
    ver = json.load(io.open(path, encoding='utf-8')) if os.path.exists(path) else {}
    last_scan = ver.pop('scanned', None)
    prev = dict(ver)
    final = {}
    for l in links:
        k = key(l['url'])
        ent = next_state(ver.get(k, {}), classify(results.get(l['url'])), manual.get(k), today, last_scan)
        ver[k] = ent
        final[l['url']] = ent['s']

    # Entries removed from the directory leave their verification behind. The
    # file had once accumulated 251 such keys against 988 records. Anything
    # with no record is dropped on each run.
    for k in orphan_keys(ver, [l['url'] for l in links], key):
        del ver[k]

    if may_write(sys.argv, os.environ):
        # "scanned" first: the date every entry without its own "d" was checked
        # on (linkstate.next_state). build.py reads it the same way.
        json.dump(dict({'scanned': today}, **ver), io.open(path, 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, indent=1)
    else:
        print('verified.json left alone (local run); pass --write to refresh it')
    return final, scan_changes(prev, {key(l['url']): ver[key(l['url'])] for l in links})


def _row(r, extra=''):
    st = r.get('error') or r['status']
    return '| %s | %s | `%s`%s | %s |' % (cell(r['name']), r['cat'], st, extra, r['url'])


def report(links, results, final, manual, today, changes=None, gone_to=()):
    failing = [r for r in results.values()]
    due = [{'name': l['name'], 'cat': l.get('cat_tr', ''), 'url': l['url'],
            'status': ' '.join('%s=%s' % (f, manual[key(l['url'])][f]) for f in ('d', 'r', 'to')
                               if f in manual[key(l['url'])])}
           for l in links if key(l['url']) in manual and recheck_due(manual[key(l['url'])], today)]
    held = {k for k, v in manual.items() if v.get('s')}
    over = [r for r in failing if key(r['url']) in held]
    rest = [r for r in failing if key(r['url']) not in held]
    dead = [r for r in rest if final.get(r['url']) == 'olu']
    first = [r for r in rest if classify(r) == 'dead' and final.get(r['url']) != 'olu']
    suspect_all = [r for r in rest if classify(r) == 'suspect' and final.get(r['url']) != 'olu']
    botwall = [r for r in suspect_all if is_bot_block(r)]
    suspect = [r for r in suspect_all if not is_bot_block(r)]
    # Left out while a person's "to" in manual.json covers it, until its date to look again.
    gone_to = [r for r in gone_to if not moved_ok(manual.get(key(r['url'])), r)
               or recheck_due(manual[key(r['url'])], today)]
    changes = changes or {'newly_dead': [], 'newly_failing': [], 'recovered': []}

    print('scanned: %d | dead: %d | first dead scan: %d | suspect: %d | bot-blocked: %d | manual: %d'
          % (len(links), len(dead), len(first), len(suspect), len(botwall), len(over)))
    print('since last scan: newly dead %d | newly failing %d | recovered %d'
          % tuple(len(changes[k]) for k in ('newly_dead', 'newly_failing', 'recovered')))

    path = os.path.join(ROOT, 'rapor.md')
    if gone_to:
        print('answering from another address: %d' % len(gone_to))
    if not failing and not due and not gone_to and not changes['recovered']:
        # Written even so: link-check.yml takes a missing report for a crashed scan.
        io.open(path, 'w', encoding='utf-8', newline='\n').write(
            '# Link check - %s\n\n`%d` links scanned. Nothing to report.\n' % (today, len(links)))
        return 0

    head = '| Entry | Category | Status | URL |\n|---|---|---|---|'
    by_key = {}
    for l in links:
        by_key[key(l['url'])] = results.get(l['url']) or {
            'name': l['name'], 'cat': l.get('cat_tr', ''), 'url': l['url'], 'status': 'ok'}

    def table(rows):
        out = [head]
        for r in sorted(rows, key=lambda x: (x['cat'], x['name'])):
            out.append(_row(r))
        return out + ['']

    # The main body is only what moved since the previous scan: the standing
    # list of bot-blocked sites is the same fifty rows every week, and printed
    # in full it buried the one link that actually broke.
    L = ['# Link check - %s' % today, '',
         '`%d` links scanned. Still failing: %d dead, %d failed once, %d suspect, %d bot-blocked, %d held by '
         'manual.json; %d manual decisions due for a recheck.'
         % (len(links), len(dead), len(first), len(suspect), len(botwall), len(over), len(due)), '',
         '## Since the last scan', '']
    news = [
        ('newly_dead', 'Newly dead', 'Marked dead on the site this week (%d consecutive dead scans). '
                                     'Replace or remove.' % DEAD_AFTER),
        ('newly_failing', 'Newly failing', 'Answered last week, failing now. A first dead scan is not '
                                           'marked on the site yet.'),
        ('recovered', 'Recovered', 'Failing last week, answering now. Nothing to do.'),
    ]
    moved = False
    for k, title, blurb in news:
        rows = [by_key[x] for x in changes[k] if x in by_key]
        if not rows:
            continue
        moved = True
        L += ['### %s (%d)' % (title, len(rows)), '', blurb, ''] + table(rows)
    if not moved:
        L += ['Nothing changed since the last scan.', '']

    sections = [
        ([dict(r, error='%s -> %s' % (MOVED[r['moved']], shown(r['to']))) for r in gone_to],
         'Moved, or something else now (%d)' % len(gone_to),
         'These answer, but from another address. Open each: the same product at a new address -> '
         '`python data/readdress.py OLD NEW` (old links and saved lists keep working); a different '
         'product -> rewrite or remove the entry; fine as it is -> '
         '`python data/mark_ok.py --moved ADDRESS WHERE_IT_LEADS`.'),
        (dead, 'Dead (%d)' % len(dead),
         'Dead on %d consecutive scans (404/410 or the domain no longer '
         'resolves). Marked dead on the site. Replace or remove.' % DEAD_AFTER),
        (first, 'Failed once (%d)' % len(first),
         'Dead on this scan only. Not marked on the site yet; another dead scan '
         'next week will. Worth a look now if the domain looks lapsed.'),
        (suspect, 'Suspect (%d)' % len(suspect),
         'Other errors, timeouts or refused connections -- usually bot blocking '
         'or a slow server. These most likely open fine in a browser.'),
        (botwall, 'Bot-blocked, probably alive (%d)' % len(botwall),
         '403/429: the site refuses scripts. These almost always open fine in a browser; '
         'look only if one stays here for weeks.'),
        (over, 'Held by manual.json (%d)' % len(over),
         'Still failing the scan, but a person checked these by hand and '
         'recorded a decision in data/manual.json. Revisit if it looks stale.'),
        (due, 'Manual decisions due for a recheck (%d)' % len(due),
         'A person decided these by hand, and the date to look again (r in manual.json) '
         'has come. Open each in a browser; if it is still what the directory says, run '
         'python data/mark_ok.py <address> to renew the decision (--moved <address> <where it leads> '
         'for one with "to").'),
    ]
    for rows, title, blurb in sections:
        if not rows:
            continue
        L += ['<details><summary>%s</summary>' % title, '', blurb, ''] + table(rows) + ['</details>', '']
    L.append('<sub>Generated by `data/ci_check.py`.</sub>')
    io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    return 1 if dead else 0


def main():
    links = readlinks.read(ROOT)
    manual = load_manual()
    today = datetime.date.today().isoformat()
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        found = [r for r in ex.map(check, links) if r]
    results = {r['url']: r for r in found if 'moved' not in r}      # what failed
    gone_to = [r for r in found if 'moved' in r]
    final, changes = write_verified(links, results, manual, today)
    return report(links, results, final, manual, today, changes, gone_to)


if __name__ == '__main__':
    sys.exit(main())
