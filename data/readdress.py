# -*- coding: utf-8 -*-
"""Moves an entry to its new address without losing anything tied to the old one.

    python data/readdress.py OLD NEW ["why"]

For the same product at a new address (neon.tech -> neon.com), after a person
has opened the new one. An entry's identity is its address, so changing "url" by
hand strands shared ?e= links, the lists visitors saved, the comparisons that
point at it and its check date. This rewrites the note, every "vs" that names
it, picks.py, paths.py and roadmaps.py, renames its key in verified.json,
health.json and manual.json (a Dead mark is dropped, not carried), and adds a "re-addressed to" line to removed.txt,
from which the build writes the old-to-new map the site follows. Run
data/build.py afterwards.

Refuses an OLD that is not in the directory and a NEW that already is.
"""
import ast
import io
import json
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from linkstate import follows  # noqa: E402
from notes import key  # noqa: E402

LISTS = ('picks.py', 'paths.py', 'roadmaps.py')
STATE = ('verified.json', 'health.json', 'manual.json')
WHY = 'the same site at its new address'


def _read(p):
    with io.open(p, encoding='utf-8', newline='') as f:
        return f.read()


def _write(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def in_note(text, old, new):
    """A note file with `old` replaced where a record holds an address: its "url"
    and the "u" of a comparison. A name can be spelled like an address
    (Rocket.Chat, gitignore.io) and must not follow it. Returns (text, count)."""
    n = [0]

    def one(m):
        if key(m.group(2)) != key(old):
            return m.group(0)
        n[0] += 1
        return m.group(1) + json.dumps(new, ensure_ascii=False)
    return re.sub(r'("(?:url|u)"\s*:\s*)"([^"\\]*)"', one, text), n[0]


def in_list(text, old, new):
    """picks.py, paths.py or roadmaps.py with `old` replaced: a full URL anywhere, a
    bare key only as an item of a list, which is how roadmaps.py names a record
    (titles and explanations sit in tuples and calls). Returns (text, count)."""
    tree, spots = ast.parse(text), []
    items = {id(x) for n in ast.walk(tree) if isinstance(n, ast.List) for x in n.elts}
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Constant) and isinstance(n.value, str)) or key(n.value) != key(old):
            continue
        if re.match(r'https?://', n.value, re.I):
            spots.append((n, new))
        elif id(n) in items and n.value == key(old):
            spots.append((n, key(new)))
    lines = text.encode('utf-8').splitlines(True)      # ast counts columns in bytes
    for n, to in sorted(spots, key=lambda x: (x[0].lineno, x[0].col_offset), reverse=True):
        row = lines[n.lineno - 1]
        quote = row[n.col_offset:n.col_offset + 1]
        lines[n.lineno - 1] = row[:n.col_offset] + quote + to.encode('utf-8') + quote + row[n.end_col_offset:]
    return b''.join(lines).decode('utf-8'), len(spots)


def in_state(text, old, new):
    """verified.json, health.json or manual.json with the entry of `old` under the
    key of `new`, in the same place. What an earlier record left under the new
    key gives way, so no key is written twice. A count of dead scans stays behind
    (linkstate.follows): the new address reads "not scanned yet" until the next
    scan. Returns (text, count)."""
    data = json.loads(text)
    was, now = key(old), key(new)
    if was not in data:
        return text, 0
    out = {now if k == was else k: v for k, v in data.items()
           if k != now and (k != was or follows(v))}
    return json.dumps(out, ensure_ascii=False, indent=1) + ('\n' if text.endswith('\n') else ''), 1


def readdress(old, new, why=WHY, d=D):
    """Does the move under `d`; returns {file: replacements}. ValueError if refused."""
    if not re.match(r'^https?://[^\s<>"\'\\]+$', new):
        raise ValueError('not an http(s) address: %r' % new)
    notes_dir = os.path.join(d, 'notes')
    files = [os.path.join(notes_dir, f) for f in sorted(os.listdir(notes_dir)) if f.endswith('.json')]
    live = {key(r['url']): r['url'] for p in files for r in json.loads(_read(p))}
    if key(old) not in live:
        raise ValueError('not in the directory: %s' % old)
    if key(new) != key(old) and key(new) in live:
        raise ValueError('already in the directory: %s' % new)
    was, out = live[key(old)], {}
    for p in files + [os.path.join(d, f) for f in LISTS]:
        text, n = (in_note if p in files else in_list)(_read(p), old, new)
        if n:
            _write(p, text)
            out[os.path.basename(p)] = n
    if key(new) == key(old):
        return out                      # only the scheme, www or a slash: the same identity
    for f in STATE:
        p = os.path.join(d, f)
        if not os.path.exists(p):
            continue
        text, n = in_state(_read(p), old, new)
        if n:
            _write(p, text)
            out[f] = n
    p = os.path.join(d, 'removed.txt')
    s = _read(p)
    _write(p, s + ('' if not s or s.endswith('\n') else '\n')
           + '%s\tre-addressed to %s (%s)\n' % (was, new, why))
    return out


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__)
        return 1
    try:
        done = readdress(*argv)
    except ValueError as e:
        print('nothing written: %s' % e)
        return 1
    print('%s -> %s  (%s)' % (argv[0], argv[1], ', '.join('%s %d' % kv for kv in sorted(done.items()))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
