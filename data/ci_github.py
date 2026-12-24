# -*- coding: utf-8 -*-
"""Audits the health of linked GitHub repositories: archived, or untouched.

A repository can die without ever returning 404 -- it gets archived, turns
read-only, or simply goes years without a commit. A link check cannot see
any of that. This script can.

Runs inside GitHub Actions with GITHUB_TOKEN (5000 requests/hour).
Locally it hits the anonymous limit after 60; pass a token:
    GH_TOKEN=ghp_xxx python data/ci_github.py
"""
import json
import io
import os
import re
import sys
import datetime
import concurrent.futures as cf

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readlinks  # noqa: E402
import linkstate  # noqa: E402
import notes  # noqa: E402
from ci_check import start_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')

HEADERS = {'User-Agent': 'link-directory-health', 'Accept': 'application/vnd.github+json'}
if TOKEN:
    HEADERS['Authorization'] = 'Bearer ' + TOKEN

# A repository untouched for this long counts as stale.
STALE_DAYS = 730          # iki yil


# A project can go quiet on its own domain while its repository still tells the
# truth -- Foundation for Sites is exactly that case: the site was reachable and
# advertising a webinar from 2017, and only the repository showed the last
# release was September 2024. Scanning only github.com URLs misses those, so
# open-source entries hosted elsewhere get their homepage read to find the
# repository they point at (linkstate.pick_repo), a different stretch of them
# each week (linkstate.weekly_slice). A note's "repo" field settles it outright.
HOMEPAGE_LIMIT = 240          # bounded: this runs weekly


def _find_repo(rec):
    """((owner, repo) or None, whether the homepage could be read at all)."""
    try:
        r = start_of(requests.get(rec['url'], headers={'User-Agent': HEADERS['User-Agent']},
                                  timeout=(6, 15), allow_redirects=True, stream=True))
        if r.status_code >= 400:
            return None, False
        return linkstate.pick_repo(rec['url'], rec['name'], r.text[:200000]), True
    except Exception:                  # as in ci_check.check: one odd page is one unread page
        return None, False


def targets(rows, repo_of, known, week, find):
    """(name, cat, owner, repo, url) to audit, and the URLs deliberately left
    out: user and organisation pages have no single repository to judge, and a
    homepage that was read and names no repository of its own must not keep an
    older run's guess.

    repo_of: {key: "owner/name"} from the notes' "repo" field, which beats any
    guess and costs no page read. known: the same from health.json; an earlier
    find that still reads as the project's own is audited again when today's
    page does not show it. find: _find_repo, or a stand-in in the tests.
    """
    out, dolayli, skipped = [], [], []
    for r in rows:
        t = linkstate.github_target(r['url'])
        if t and t[0] == 'repo':
            out.append((r['name'], r.get('cat_tr', ''), t[1], t[2], r['url']))
        elif t and t[0] == 'page':
            skipped.append(r['url'])
        elif repo_of.get(_key(r['url'])):
            o, n = repo_of[_key(r['url'])].split('/')
            out.append((r['name'], r.get('cat_tr', ''), o, n, r['url']))
        elif 'açık-kaynak' in (r.get('tags') or []) and not re.match(r'https?://(www\.)?github\.com/', r['url']):
            dolayli.append(r)

    dolayli = linkstate.weekly_slice(dolayli, HOMEPAGE_LIMIT, week)
    if dolayli:
        print('proje sayfasindan depo aranan kayit: %d' % len(dolayli),
              file=sys.stderr)
        with cf.ThreadPoolExecutor(max_workers=8) as ex:
            bulunan = list(ex.map(lambda r: (r, find(r)), dolayli))
        for r, (hit, read) in bulunan:
            hit = hit or linkstate.pick_repo(r['url'], r['name'],
                                             'https://github.com/' + (known.get(_key(r['url'])) or ''))
            if hit:
                out.append((r['name'], r.get('cat_tr', ''), hit[0], hit[1], r['url']))
            elif read:
                skipped.append(r['url'])
    return out, skipped


def repos():
    rows = readlinks.read(ROOT)
    repo_of = {_key(r['url']): r['repo'] for r in notes.load_records() if r.get('repo')}
    known = {}
    path = os.path.join(ROOT, 'data', 'health.json')
    if os.path.exists(path):
        known = {k: v.get('r') for k, v in json.load(io.open(path, encoding='utf-8')).items()}
    out, skipped = targets(rows, repo_of, known, datetime.date.today().toordinal() // 7, _find_repo)
    return out, skipped, [r['url'] for r in rows]


def check(t):
    try:
        return _check(t)
    except Exception as e:             # a 200 that is not JSON must not lose the other answers
        return {'name': t[0], 'cat': t[1], 'url': t[4], 'state': 'hata', 'detail': type(e).__name__}


def _check(t):
    name, cat, owner, repo, url = t
    try:
        r = requests.get('https://api.github.com/repos/%s/%s' % (owner, repo),
                         headers=HEADERS, timeout=15)
    except requests.exceptions.RequestException as e:
        return {'name': name, 'cat': cat, 'url': url, 'state': 'hata', 'detail': type(e).__name__}

    if r.status_code == 404:
        return {'name': name, 'cat': cat, 'url': url, 'state': 'yok', 'detail': 'depo silinmiş'}
    if r.status_code in (403, 429):
        return {'name': name, 'cat': cat, 'url': url, 'state': 'kota', 'detail': str(r.status_code)}
    if r.status_code != 200:
        return {'name': name, 'cat': cat, 'url': url, 'state': 'hata', 'detail': str(r.status_code)}

    j = r.json()
    pushed = (j.get('pushed_at') or '')[:10]
    rec = {'name': name, 'cat': cat, 'url': url, 'pushed': pushed,
           'stars': j.get('stargazers_count'),
           'repo': '%s/%s' % (owner, repo)}
    if j.get('archived'):
        rec['state'] = 'arşiv'
        return rec
    if pushed:
        age = (datetime.date.today() - datetime.date.fromisoformat(pushed)).days
        if age > STALE_DAYS:
            rec['state'] = 'bayat'
            rec['detail'] = '%d gün' % age
            return rec
    rec['state'] = 'aktif'
    return rec


def _key(u):
    return re.sub(r'^https?://(www\.)?', '', u.strip().lower()).rstrip('/')


def write_health(results, skipped=(), current=None):
    """Per-record repository health, for the site to show.

    The audit already knew all of this and told nobody: it went into an issue
    that the reader of the directory never sees. Which is the exact failure the
    directory is supposed to be about -- an entry can look fine while the
    project behind it stopped moving two years ago.

    Returns what moved since the previous run (linkstate.health_changes).

    Existing entries are kept when a run cannot reach them (rate limit, network
    error), so a bad run degrades to stale data rather than to no data. Two
    kinds are dropped: entries for URLs the audit now skips on purpose (user
    and organisation pages, once misread as deleted repositories, and homepages
    that name no repository of their own), and entries for records that are no
    longer in the directory.
    """
    path = os.path.join(ROOT, 'data', 'health.json')
    out = {}
    if os.path.exists(path):
        out = json.load(io.open(path, encoding='utf-8'))
    prev = dict(out)
    for u in skipped:
        out.pop(_key(u), None)
    if current is not None:
        keep = {_key(u) for u in current}
        out = {k: v for k, v in out.items() if k in keep}

    today = datetime.date.today().isoformat()
    yeni = 0
    for r in results:
        if r['state'] in ('kota', 'hata'):
            continue                     # eski kaydi koru
        k = _key(r['url'])
        rec = {'s': r['state'], 'd': today}
        if r.get('pushed'):
            rec['p'] = r['pushed']
        if r.get('stars') is not None:
            rec['y'] = r['stars']
        if r.get('repo'):
            rec['r'] = r['repo']
        out[k] = rec
        yeni += 1

    if linkstate.may_write(sys.argv, os.environ):
        json.dump(out, io.open(path, 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, indent=1, sort_keys=True)
        print('health.json: %d kayit (%d tazelendi)' % (len(out), yeni))
    else:
        print('health.json left alone (local run); pass --write to refresh it')
    return linkstate.health_changes(prev, out)


def main():
    rs, skipped, current = repos()
    if not TOKEN:
        print('UYARI: token yok, 60 istek sonrasi kotaya takilacak', file=sys.stderr)
    with cf.ThreadPoolExecutor(max_workers=8 if TOKEN else 3) as ex:
        results = list(ex.map(check, rs))

    changes = write_health(results, skipped, current)

    by = {}
    for r in results:
        by.setdefault(r['state'], []).append(r)

    print('taranan depo: %d' % len(rs))
    for k in sorted(by):
        print('  %-7s %d' % (k, len(by[k])))

    flagged = by.get('arşiv', []) + by.get('bayat', []) + by.get('yok', [])
    if not flagged and not changes['recovered']:
        # Yine de yazılıyor: link-check.yml eksik raporu çökmüş tarama sayıyor.
        io.open(os.path.join(ROOT, 'rapor-github.md'), 'w', encoding='utf-8', newline='\n').write(
            '# GitHub depo sağlığı — %s\n\n`%d` depo tarandı, işaretlenecek bir şey yok.\n'
            % (datetime.date.today().isoformat(), len(rs)))
        return 0

    head = ['| Kayıt | Kategori | Son itme | Yıldız | URL |', '|---|---|---|---|---|']

    def table(rows):
        out = list(head)
        for r in sorted(rows, key=lambda x: x.get('pushed') or ''):
            out.append('| %s | %s | %s | %s | %s |' % (
                linkstate.cell(r['name']), r['cat'], r.get('pushed') or r.get('detail', '—'),
                r.get('stars', '—'), r['url']))
        return out + ['']

    by_key = {_key(r['url']): r for r in results}
    STATES = [
        ('yok',    'Silinmiş', 'Depo artık yok.'),
        ('arşiv',  'Arşivlenmiş', 'Salt okunur. Sorunlar kapanmıyor, ölü bağlantılar temizlenmiyor. '
                                  'Açıklamaya not düşülmeli ya da kayıt çıkarılmalı.'),
        ('bayat',  'Bayat (2+ yıl dokunulmamış)', 'Terk edilmiş olabilir; alternatifi var mı bakılmalı.'),
    ]

    # Ana gövde yalnızca geçen taramadan bu yana değişeni gösterir; her hafta
    # aynı uzun bayat listesini basmak yeni arşivlenen depoyu gömüyordu.
    L = ['# GitHub depo sağlığı — %s' % datetime.date.today().isoformat(), '',
         '`%d` depo tarandı. Şu an işaretli: %d silinmiş, %d arşivlenmiş, %d bayat.'
         % (len(rs), len(by.get('yok', [])), len(by.get('arşiv', [])), len(by.get('bayat', []))), '',
         '## Geçen taramadan bu yana', '']
    moved = False
    for state, baslik, aciklama in STATES + [('recovered', 'Toparlanan', 'Geçen hafta işaretliydi, artık değil.')]:
        rows = [by_key[k] for k in changes.get(state, []) if k in by_key]
        if not rows:
            continue
        moved = True
        yeni = '' if state == 'recovered' else 'Yeni: '
        L += ['### %s%s (%d)' % (yeni, baslik, len(rows)), '', aciklama, ''] + table(rows)
    if not moved:
        L += ['Geçen taramadan bu yana değişen yok.', '']

    for state, baslik, aciklama in STATES:
        rows = by.get(state, [])
        if not rows:
            continue
        L += ['<details><summary>Tümü: %s (%d)</summary>' % (baslik, len(rows)), '', aciklama, ''] + table(rows) + ['</details>', '']

    if by.get('kota'):
        L.append('> %d depo API kotası yüzünden denetlenemedi.' % len(by['kota']))
        L.append('')

    L.append('<sub>`data/ci_github.py` tarafından otomatik üretildi.</sub>')
    io.open(os.path.join(ROOT, 'rapor-github.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main())
