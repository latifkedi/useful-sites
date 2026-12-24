# -*- coding: utf-8 -*-
"""The link-check rules, with no network in sight.

ci_check.py does the requests; this decides what a result means and how an
entry in verified.json moves from one scan to the next. Kept apart so the rules
can be unit-tested in the build job, which does not install requests.
"""

import datetime
import re
import zlib

DEAD_CODES = {404, 410}
DEAD_AFTER = 2
BOT_CODES = {403, 429}      # a site refusing a script: almost always fine in a browser

# github.com paths that are GitHub's own pages, not an owner.
GITHUB_SITE = {'topics', 'features', 'education', 'sponsors', 'orgs', 'collections',
               'marketplace', 'settings', 'search', 'explore', 'trending', 'about'}
# Second path segments that are a tab of a user or organisation page.
GITHUB_TABS = {'repositories', 'followers', 'following', 'stars', 'projects',
               'packages', 'people', 'sponsoring', 'teams'}


def github_target(url):
    """What a github.com URL points at, for the repository audit.

    ('repo', owner, name) for a repository or a path inside one; ('page', owner,
    None) for a user or organisation page -- which has no single repository to
    judge, and used to be scanned like a project homepage, its first link
    taken as "the" repository and a 404 reported as a deleted repo; None for
    GitHub's own pages and for other sites.
    """
    m = re.match(r'https?://(?:www\.)?github\.com/([^/?#]+)(?:/([^/?#]+))?', url or '', re.I)
    if not m or m.group(1).lower() in GITHUB_SITE:
        return None
    owner, name = m.group(1), m.group(2)
    if not name or name.lower() in GITHUB_TABS:
        return ('page', owner, None)
    return ('repo', owner, re.sub(r'\.git$', '', name).rstrip('.'))


def _squash(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


# Hosts where the project is the label in front, not the registered name.
SHARED_HOSTS = ('github.io', 'gitlab.io', 'readthedocs.io', 'codeberg.page', 'sourceforge.io',
                'netlify.app', 'vercel.app', 'pages.dev')


# example.co.uk: the second label belongs to the country's registry.
SECOND_LEVEL = ('co', 'com', 'org', 'ac', 'gov', 'edu', 'net')


def site_stem(url):
    """The word a project's address is built on: docs.vllm.ai -> 'vllm',
    argoproj.github.io -> 'argoproj', scala-lang.org -> 'scalalang'."""
    host = re.sub(r'^https?://(www\.)?', '', (url or '').lower())
    host = re.split(r'[/:?#]', host)[0]
    for h in SHARED_HOSTS:
        if host.endswith('.' + h):
            return _squash(host[:-len(h) - 1].split('.')[-1])
    parts = host.split('.')
    if len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in SECOND_LEVEL:
        parts = parts[:-1]                        # example.co.uk
    return _squash(parts[-2] if len(parts) > 1 else parts[0])


def _host(url):
    host = re.sub(r'^[a-z]+://', '', (url or '').strip().lower())
    host = re.split(r'[/?#]', host)[0].rsplit('@', 1)[-1]
    return re.sub(r'^www\.', '', re.sub(r':\d+$', '', host))


def registered(url):
    """The domain somebody registered: docs.example.co.uk -> example.co.uk.
    On a shared host the project's label counts: a.github.io is not b.github.io."""
    host = _host(url)
    for h in SHARED_HOSTS:
        if host.endswith('.' + h):
            return '.'.join(host.split('.')[-len(h.split('.')) - 1:])
    parts = host.split('.')
    second = len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in SECOND_LEVEL
    return '.'.join(parts[-3 if second else -2:])


# A sign-in page is where the address led, not where the entry moved to.
SIGN_IN = ('accounts.google.com', 'login.microsoftonline.com', 'login.live.com')


def moved(url, final):
    """How the page that answered is no longer the address in the directory:

      'domain'  another registered domain (windsurf.com -> devin.ai)
      'root'    a subdomain sent to its bare domain (kandi.example.com -> example.com)
      'home'    a page inside a site sent to the site's front door
      None      the same place

    None of these is dead: a product that changed its address and one that was
    bought and replaced both answer 200. A person looks and decides.
    A query string is not a page: /old sent to /?ref=404 has left its page, and
    /?lang=en sent to / has not.
    """
    if not final or _host(final) in SIGN_IN:
        return None
    if registered(url) != registered(final):
        return 'domain'
    path = lambda u: re.sub(r'^[a-z]+://[^/?#]*|[?#].*$', '', u.strip()).rstrip('/')  # noqa: E731
    if _host(url) != _host(final) and _host(final) == registered(final):
        return 'root'
    if path(url) and not path(final):
        return 'home'
    return None


def follows(entry):
    """Whether a verified.json entry still means something once its record has a new
    address. A count of dead scans does not: the old address being dead is why the
    record moved, and carried along it put the Dead badge on the live one."""
    return not (isinstance(entry, dict) and entry.get('f'))


READDRESSED = re.compile(r'^re-addressed to (https?://\S+)')


def aliases(removed_lines, live, keyfn):
    """{old key: today's key} from the "re-addressed to" lines of removed.txt.

    An entry's identity is its address, so shared ?e= links and the list saved
    in a visitor's browser hold the old one. Chains are followed (a -> b -> c);
    an address that is in the directory again, or whose target has since left
    it, gets no alias.
    """
    to = {}
    for line in removed_lines:
        old, _, why = line.partition('\t')
        m = READDRESSED.match(why)
        if m and not line.startswith('#'):
            to[keyfn(old)] = keyfn(m.group(1))
    out = {}
    for old in to:
        k, seen = old, set()
        while k in to and k not in live and k not in seen:
            seen.add(k)
            k = to[k]
        if k in live and k != old:
            out[old] = k
    return out


def pick_repo(url, name, html):
    """The project's own github.com (owner, repo) among a homepage's links, or None.

    A repository counts only when its owner or name matches the entry's address
    or its name. The page's first GitHub link used to stand in when nothing
    matched, and that put "Repo archived" on PocketBase (a drawing of gophers it
    credits) and "Repo dormant" on Dart (one engineer's side project). No badge
    is better than a stranger's: an entry whose page does not name its own
    repository carries "repo" in its note instead.
    """
    words = [w for w in (site_stem(url), _squash(name)) if len(w) >= 3]
    best, best_score = None, 0
    for m in re.finditer(r'https?://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+', html or ''):
        t = github_target(m.group(0))
        if not t or t[0] != 'repo' or t[2].lower().endswith(('.png', '.svg', '.jpg', '.css', '.js')) \
                and _squash(t[2]) not in words:
            continue
        o, n = _squash(t[1]), _squash(t[2])
        score = 0
        for w in words:
            # the repository named like the project, then the owner, then a part of either
            for s, hit in ((4, n == w), (3, o == w and len(o) >= 3),
                           (2, w in n or (len(n) >= 3 and n in w)),
                           (1, w in o or (len(o) >= 3 and o in w))):
                if hit:
                    score = max(score, s)
                    break
        if score > best_score:
            best, best_score = (t[1], t[2]), score
    return best


def weekly_slice(rows, limit, week):
    """`limit` rows, a different stretch each week, wrapping round.

    The audit reads a bounded number of homepages a week. It used to take the
    first 240 of 403 every time, so 163 projects were never looked at; now
    consecutive weeks take consecutive stretches and every row comes up within
    ceil(len / limit) weeks.
    """
    if len(rows) <= limit:
        return list(rows)
    at = (week * limit) % len(rows)
    return (list(rows) + list(rows))[at:at + limit]


# A YouTube page is a JavaScript shell: the scan sees an empty or generic title
# and almost no text, so "is the recorded name still on the page" has no answer.
YOUTUBE = re.compile(r'https?://(?:[a-z0-9-]+\.)?(?:youtube\.com|youtu\.be)/', re.I)


def name_check_applies(url, title):
    """Whether "the name is missing from the page" can mean anything for this page.

    ci_fresh's "name not on the page" list was half noise: 19 of its 50 entries
    were YouTube channels and 34 had no <title> at all. A page with no title, and
    a site whose page is a script shell, cannot be judged by its words.
    """
    return bool((title or '').strip()) and not YOUTUBE.match(url or '')


# A decision made by hand is true on the day it is made. Sites change hands (es6console.com
# went from a JavaScript console to a betting site), so every entry in manual.json
# carries a date to look again, "r"; one written without it is due a year after "d".
RECHECK_DAYS = 365


def recheck_due(entry, today):
    """Whether a manual.json entry is due for another look (ISO dates)."""
    r = entry.get('r')
    if r:
        return r <= today
    d = entry.get('d')
    if not d:
        return True
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=RECHECK_DAYS)).isoformat() <= today


def recheck_date(today, days=180):
    """The "r" that a new manual.json entry gets: look again in half a year."""
    return (datetime.date.fromisoformat(today) + datetime.timedelta(days=days)).isoformat()


# verified.json keys that are not a record: the date of the scan that wrote the file.
META_KEYS = ('scanned',)


def orphan_keys(keys, urls, keyfn):
    """Keys of verified.json (or manual.json) that no record in the directory carries.

    A removed or re-addressed record leaves its entry behind; the file once held 251
    such keys against 988 records. Matches a record by its key with and without the
    query string, as the scan always has. The file's own META_KEYS are not records.
    """
    live = set(META_KEYS)
    for u in urls:
        k = keyfn(u)
        live.add(k)
        live.add(re.split(r'[?#]', k)[0].rstrip('/'))
    return sorted(k for k in keys if k not in live)


# A year in a description is usually a fact about the past ("dropped its free tier
# in 2022", "in development since 2011") and stays true. It is a claim that can go
# stale only when it is set beside a word that speaks of now: "latest release
# 2023", "currently version 5 (2024)". ci_fresh used to flag every year older than
# two: 22 of 22 hits were past-tense facts, so the list taught nobody anything.
PRESENT = re.compile(
    r'(latest|newest|current|currently|as of|today|right now|at present|'
    r'son sürüm|en yeni|güncel|şu an|şimdilik|bugün)(?![a-zçğıöşüÇĞİÖŞÜ])', re.I)
YEAR = re.compile(r'\b(19[89]\d|20[0-4]\d)\b')


def stale_years(text, this_year, window=45):
    """Years older than two that sit within `window` characters of a word about now."""
    out = set()
    for m in YEAR.finditer(text or ''):
        y = int(m.group(1))
        if y > this_year - 2:
            continue
        near = text[max(0, m.start() - window):m.end() + window]
        if PRESENT.search(near):
            out.add(y)
    return sorted(out)


# Freshness tiers. A description goes stale at the speed of its field: an AI tool's
# pricing, model list or waitlist changes within a quarter, a textbook's in years.
# So a record is due a description recheck every 90 days in the AI categories and
# finance/crypto, every 365 elsewhere. Stateless on purpose: the due week is
# derived from the record's arrival date (or, without one, from a hash of its URL),
# so a weekly run sees each record once per interval and nothing has to be stored.
FAST_PREFIXES = ('yz_',)
FAST_CATS = ('finans',)
FAST_DAYS, SLOW_DAYS = 90, 365
WEEK = 7

# The words that make a description perishable: what it costs and whether you can
# get in. "lock-free" and "free-form" are not price claims, hence the lookarounds.
CLAIM = re.compile(r'(?<![-\w])(free|ücretsiz\w*|beta|waitlist|wait-list|bekleme listesi|'
                   r'early access|erken erişim)(?![-\w])', re.I)
# A week's review list stays short enough to be read. What does not fit is carried
# into the next week's list, ahead of that week's own records -- still stateless:
# each run replays the last CARRY_WEEKS weeks of the queue from the same rules.
CLAIM_CAP = 25
CARRY_WEEKS = 8


def recheck_days(cat):
    """How often a record in this category is due a description recheck."""
    cat = cat or ''
    return FAST_DAYS if cat.startswith(FAST_PREFIXES) or cat in FAST_CATS else SLOW_DAYS


def description_due(cat, url, added, today, window=WEEK):
    """Whether a record's description falls due in the week starting `today` (ISO date).

    `added` is the record's unix arrival time or None. A record is never due before
    one full interval has passed since it arrived.
    """
    days = recheck_days(cat)
    t = datetime.date.fromisoformat(today).toordinal()
    if added:
        start = datetime.datetime.fromtimestamp(added, datetime.timezone.utc).date().toordinal()
    else:
        start = zlib.crc32((url or '').encode('utf-8')) % days
    age = t - start
    return age >= days and age % days < window


def time_claims(text):
    """The perishable words (price, beta, waitlist) a description contains, lowercased."""
    return sorted({m.group(1).lower() for m in CLAIM.finditer(text or '')})


def claim_rechecks(rows, today, cap=CLAIM_CAP, carry_weeks=CARRY_WEEKS):
    """Records due this week whose description makes a perishable claim.

    rows: dicts with cat, url, added (or None), tr, en. Returns (picked, overflow):
    at most `cap` of them, and how many are left for next week.

    The overflow used to be dropped ("next interval brings them back" -- 90 or
    365 days later). Now the queue is replayed week by week from `carry_weeks`
    ago: each week takes `cap` records, oldest due week first, then the 90-day
    tier, then an order shuffled by hash of URL and week so that one site does
    not always sort first. Same inputs, same list: nothing is stored.
    """
    claims = []
    for r in rows:
        words = time_claims((r.get('tr') or '') + ' ' + (r.get('en') or ''))
        if words:
            claims.append(dict(r, claims=words))
    t = datetime.date.fromisoformat(today)
    queue = []
    for back in range(carry_weeks, -1, -1):
        week = t - datetime.timedelta(days=WEEK * back)
        w = week.isoformat()
        for r in claims:
            if description_due(r.get('cat'), r.get('url'), r.get('added'), w):
                queue.append((week.toordinal(), recheck_days(r.get('cat')),
                              zlib.crc32(('%s %s' % (r.get('url') or '', w)).encode('utf-8')), r))
        queue.sort(key=lambda q: q[:3])
        picked, queue = queue[:cap], queue[cap:]
    return [q[3] for q in picked], len(queue)


def scan_changes(prev, new):
    """What moved between two verified.json snapshots ({key: entry}).

    The weekly report used to repeat every failing link every week, so the
    one that broke this week drowned among the fifty that were already known.
    Returns {'newly_dead', 'newly_failing', 'recovered'} as sorted key lists;
    a key absent from `prev` counts as previously ok.
    """
    out = {'newly_dead': [], 'newly_failing': [], 'recovered': []}
    for k, e in new.items():
        was = (prev.get(k) or {}).get('s', 'ok')
        now = e.get('s')
        if now == 'olu' and was != 'olu':
            out['newly_dead'].append(k)
        elif now == 'engel' and was == 'ok':
            out['newly_failing'].append(k)
        elif now == 'ok' and was in ('engel', 'olu'):
            out['recovered'].append(k)
    return {k: sorted(v) for k, v in out.items()}


def health_changes(prev, new):
    """What moved between two health.json snapshots ({key: {'s': state}}).

    Returns {state: [keys]} for keys that reached arşiv, bayat or yok this run,
    and 'recovered' for keys that left one of them.
    """
    bad = ('arşiv', 'bayat', 'yok')
    out = {'yok': [], 'arşiv': [], 'bayat': [], 'recovered': []}
    for k, e in new.items():
        was = (prev.get(k) or {}).get('s')
        now = e.get('s')
        if now in bad and now != was:
            out[now].append(k)
        elif was in bad and now not in bad:
            out['recovered'].append(k)
    return {k: sorted(v) for k, v in out.items()}


def may_write(argv, env):
    """Whether a scan may rewrite the tracked data files (verified.json, health.json).

    Only the weekly workflow -- or someone who asks with --write -- does. A scan
    run by hand used to rewrite both files, and committing them collided with the
    bot's commit on main: two people's scans, one file of ~3,800 changed lines,
    one rebase conflict every time. The report is still written either way.
    """
    return '--write' in argv or env.get('GITHUB_ACTIONS') == 'true'


# Query parameters that say how a visitor arrived, not which page this is.
TRACKING = re.compile(r'(utm_.*|fbclid|gclid|gclsrc|dclid|msclkid|yclid|igshid|mc_cid|mc_eid|'
                      r'srsltid|_ga|_gl|ref_src|ref_url)$', re.I)


# Characters that could end the code span or table cell the report puts an
# address in, or that read as markup: blanks, controls and `<>[](),|
UNSAFE = re.compile(r'[\x00-\x20\x7f-\xa0\u2000-\u200f\u2028-\u202f\u2060-\u2069\ufeff`<>\[\](),|]')
SHOWN = 300        # the longest address the report prints in full


def escape(url):
    return UNSAFE.sub(lambda m: ''.join('%%%02X' % b for b in m.group(0).encode('utf-8')), url)


def shown(url):
    """An address another server sent, made fit to print in the report."""
    s = escape((url or '').split('#')[0])
    return s if len(s) <= SHOWN else re.sub(r'%[0-9A-F]?$', '', s[:SHOWN]) + '…(cut)'


def quoted(text, limit=70):
    """Words another site or a submitter wrote, as a code span for the report: raw, a
    page title could end the table row, hide the rest behind "<!--" or @-mention people."""
    s = ' '.join(re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', text or '').split()).replace('`', "'").replace('|', '/')
    return '`%s`' % s[:limit].strip() if s else ''


def cell(text):
    """One of our own names in a table cell: LIQUi|> has a column separator in it."""
    return (text or '').replace('|', '\\|')


def address(url):
    """What names a page: host, path and query. No scheme, "www.", "#", trailing
    slash or tracking parameter; the order of parameters and the case of percent
    escapes make no difference, and neither does whether a character escape() covers
    is written raw or encoded."""
    s = escape(re.sub(r'^[a-z]+://', '', (url or '').strip(), flags=re.I).split('#')[0])
    s = re.sub(r'%[0-9a-fA-F]{2}', lambda m: m.group(0).upper(), s)
    s, _, query = s.partition('?')
    host, _, path = s.partition('/')
    path = path.rstrip('/')
    query = '&'.join(sorted(q for q in query.split('&') if q and not TRACKING.match(q.split('=')[0])))
    return _host(host) + ('/' + path if path else '') + ('?' + query if query else '')


def moved_ok(entry, result):
    """Whether manual.json already accepts where this link leads: "to" names the
    page (address()) a person saw there. Another domain or another path a month
    later is news again."""
    return bool(entry and entry.get('to')) and address(result['to']) == address(entry['to'])


def classify(result):
    if result is None or 'moved' in result:      # answered, from another address (moved)
        return 'ok'
    if result.get('status') in DEAD_CODES or result.get('dns'):
        return 'dead'
    return 'suspect'


def is_bot_block(result):
    """A suspect result that is only a bot wall (403/429), not a real failure."""
    return classify(result) == 'suspect' and (result or {}).get('status') in BOT_CODES


def next_state(prev, c, manual_entry, today, last_scan=None):
    """One entry's verified.json value after a scan classified as c.

    Pure, so the rules can be tested without a network: ok resets the count;
    suspect keeps it (neither confirms nor clears), so a dead entry whose host
    times out this week is still dead; dead increments it and
    only reaches "olu" at DEAD_AFTER. A manual decision about the state ("s")
    overrides all three; one that only accepts a redirect ("to") overrides none,
    so the entry can still be found dead.

    The file carries the scan's date once, at the top ("scanned"), and an
    entry carries its own "d" only where that differs: a dead entry keeps the
    date of the scan it first failed on (a stale date carries its own warning, and the site
    points at the archive). Every other entry was checked on the scanned date,
    so it needs none. Writing today's date into all 1,900 entries made every
    weekly commit a 1,900-line diff that hid the few entries that changed;
    now only a change of state touches an entry. `today` is the date of this
    scan, `last_scan` the "scanned" date of the previous one.
    """
    if manual_entry and manual_entry.get('s'):
        return {'s': manual_entry['s']}
    f = prev.get('f', 0)
    if c == 'ok':
        return {'s': 'ok'}
    if c == 'suspect':
        if prev.get('s') == 'olu':
            return dict(prev)
        return dict({'s': 'engel'}, **({'f': f} if f else {}))
    f += 1
    if f >= DEAD_AFTER:
        return {'d': prev.get('d') or last_scan or today, 's': 'olu', 'f': f}
    return {'s': 'engel', 'f': f}
