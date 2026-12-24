# -*- coding: utf-8 -*-
"""Scans the outside links of the roadmaps (data/roadmaps.py) and writes rapor-harita.md.

The directory's own records are in links.js and the weekly scan (ci_check.py)
already watches them; a roadmap's outside resources are not records, so
nothing else would notice one going away. This uses the same request and the
same classification as ci_check.py:

    ok       the page answered below 400
    dead     404 or 410, or the host name does not resolve
    suspect  anything else (bot walls, timeouts, TLS trouble)

A link that answers from another address (linkstate.moved) is listed with where it
leads; it neither fails the run nor counts as suspect.

Exits 1 when a link is dead, so a pull request that adds a broken one fails;
suspect links are listed but do not fail the run, since most are bot walls
that open fine in a browser.

    python data/ci_roadmaps.py
"""
import concurrent.futures as cf
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ci_check import check  # noqa: E402
from linkstate import classify, is_bot_block, shown  # noqa: E402
from roadmaps import ROADMAPS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def outside():
    """Every outside resource once: url -> (title, [where it is used])."""
    out = {}
    for r in ROADMAPS:
        for s in r['stages']:
            for t in s['topics']:
                for x in t['res']:
                    if isinstance(x, str):
                        continue
                    title, url = x[1], x[2]
                    out.setdefault(url, (title, []))[1].append('%s / %s' % (r['tr_slug'], t['id']))
    return out


def main():
    links = outside()
    recs = [{'name': v[0], 'url': u} for u, v in sorted(links.items())]
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        results = list(ex.map(check, recs))
    dead, suspect, gone_to = [], [], []
    for rec, res in zip(recs, results):
        c = classify(res)
        if res and 'moved' in res:
            gone_to.append((rec, res))
        if c == 'dead':
            dead.append((rec, res))
        elif c == 'suspect':
            suspect.append((rec, res))

    def row(rec, res):
        why = '-> <%s>' % shown(res['to']) if 'moved' in res else str(res.get('status') or res.get('error') or '?')
        return '| %s | <%s> | %s | %s |' % (rec['name'].replace('|', '/'), rec['url'], why,
                                           ', '.join(links[rec['url']][1]))

    lines = ['## Roadmap outside links', '',
             '%d outside links in %d roadmaps: %d dead, %d suspect (%d of them bot walls), %d moved.'
             % (len(recs), len(ROADMAPS), len(dead), len(suspect),
                sum(1 for _, r in suspect if is_bot_block(r)), len(gone_to)), '']
    for head, rows in (('Dead (404/410 or no such host): fix or replace', dead),
                       ('Suspect (check by hand; most open fine in a browser)', suspect),
                       ('Moved (open each: still the same resource?)', gone_to)):
        if rows:
            lines += ['### ' + head, '', '| Title | URL | Answer | Used in |', '|---|---|---|---|']
            lines += [row(a, b) for a, b in rows] + ['']
    io.open(os.path.join(ROOT, 'rapor-harita.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return 1 if dead else 0


if __name__ == '__main__':
    sys.exit(main())
