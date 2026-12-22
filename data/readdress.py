# -*- coding: utf-8 -*-
"""Moves an entry to its new address without losing anything tied to the old one.

    python data/readdress.py OLD NEW ["why"]

For the same product at a new address (neon.tech -> neon.com), after a person
has opened the new one. An entry's identity is its address, so changing "url" by
hand strands shared ?e= links, the lists visitors saved, the comparisons that
point at it and its check date. This rewrites the note, every "vs" that names
it, picks.py, paths.py and roadmaps.py, renames its key in verified.json,
health.json and manual.json, and adds a "re-addressed to" line to removed.txt,
from which the build writes the old-to-new map the site follows. Run
data/build.py afterwards.

Refuses an OLD that is not in the directory and a NEW that already is.
"""
import io
import json
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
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


def swap(text, old, new):
    """`text` with every quoted form of the address `old` replaced: a full URL by
    `new`, a bare key (as in roadmaps.py) by the new key. Returns (text, count)."""
    n = [0]

    def one(m):
        if key(m.group(2)) != key(old):
            return m.group(0)
        n[0] += 1
        return m.group(1) + (new if m.group(2).startswith('http') else key(new)) + m.group(1)
    return re.sub(r'(["\'])([^"\'\s]+)\1', one, text), n[0]


def readdress(old, new, why=WHY, d=D):
    """Does the move under `d`; returns {file: replacements}. ValueError if refused."""
    if not re.match(r'^https?://[^\s<>"\']+$', new):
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
        text, n = swap(_read(p), old, new)
        if n:
            _write(p, text)
            out[os.path.basename(p)] = n
    if key(new) == key(old):
        return out                      # only the scheme, www or a slash: the same identity
    for f in STATE:
        p = os.path.join(d, f)
        if not os.path.exists(p):
            continue
        s = _read(p)
        s2 = s.replace('\n %s: {' % json.dumps(key(old), ensure_ascii=False),
                       '\n %s: {' % json.dumps(key(new), ensure_ascii=False))
        if s2 != s:
            _write(p, s2)
            out[f] = 1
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
