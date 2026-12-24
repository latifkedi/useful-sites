"""Fits a scan's verified.json and health.json to the records main has now.

The weekly scan runs for an hour against the main it checked out; link-check.yml
then moves to the current main before it rebuilds. If someone removed or
re-addressed a record in between, the scan's files still hold its old key:
test_build rejects the one, the other loses the repository badge. A re-addressed
record's entry moves to its new key (removed.txt says where) unless it says the
old address is dead, the rest is dropped, the same rule ci_check applies at the end of a scan.

    python data/prune_verified.py
"""
import io
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from linkstate import aliases, follows, orphan_keys  # noqa: E402
from notes import load_records, key  # noqa: E402


def fit(data, urls, removed_lines):
    """(data under today's keys, how many entries moved, how many were dropped)."""
    to = aliases(removed_lines, {key(u) for u in urls}, key)
    out = {k: v for k, v in data.items() if k not in to}
    moved = 0
    for k, v in data.items():
        if k in to and to[k] not in out and follows(v):
            out[to[k]] = v
            moved += 1
    gone = orphan_keys(out, urls, key)
    for k in gone:
        del out[k]
    return out, moved, len(data) - len(out)


def main():
    urls = [r['url'] for r in load_records()]
    removed = io.open(os.path.join(D, 'removed.txt'), encoding='utf-8').read().splitlines()
    for f in ('verified.json', 'health.json'):
        path = os.path.join(D, f)
        data, moved, gone = fit(json.load(io.open(path, encoding='utf-8')), urls, removed)
        json.dump(data, io.open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('%s: %d key(s) moved, %d dropped' % (f, moved, gone))


if __name__ == '__main__':
    main()
