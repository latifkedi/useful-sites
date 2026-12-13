# -*- coding: utf-8 -*-
"""The roadmap pages of roadmaps.py: one page per roadmap plus an index, in
both languages.

  k/harita/<tr_slug>.html, k/harita/index.html             Turkish
  k/en/roadmap/<en_slug>.html, k/en/roadmap/index.html     English

A roadmap page reads without JavaScript: every stage, every topic and every
resource is in the HTML, each topic a <details> whose summary line is the
map and whose body is the reading list. harita.js (the one script a static
page loads, hence the wider CSP below) adds what roadmap.sh has on top:
ticking a topic done, the progress line, opening every topic at once, and
opening the topic a #link points at. Progress stays in localStorage.
"""
import hashlib
import io
import json
import os

import emit
from emit import esc, SITE, LANGS, _host, _first, _code, trust, site_foot, _places, _anchors
from notes import key as url_key
from roadmaps import ROADMAPS, TYPES, KINDS

ROMAN = emit.ROMAN

TX = {
    'tr': {
        'dir': 'harita', 'head': 'Yol haritaları',
        'desc': ('Bir alanın bütününü gösteren haritalar: sırayla aşamalar, her aşamada öğrenilecek konular '
                 've her konuda okunacaklar. roadmap.sh’nin yapısında, ama konu başına daha çok kaynakla ve '
                 'dizindeki kayıtlar da içinde.'),
        'foot': ('Dizinden gelen her kaynak başlık sayfasındaki kaydına bağlı; dışarıdan gelenler haftalık '
                 'olarak taranıyor. Konuları işaretlediğin bilgi yalnız bu tarayıcıda durur.'),
        'topics': 'konu', 'res': 'kaynak', 'from_dir': 'dizinden', 'stages': 'aşama', 'nmaps': 'harita',
        'dir_head': 'Dizinden', 'ext_head': 'Dışarıdan', 'keys': 'Kapsadığı',
        'legend': 'Gösterim', 'short': 'Kısa yol', 'short_text': '{p} öğrenme yolu, aynı alanın {n} adımlık düz hâli.',
        'others': 'Diğer yol haritaları', 'tr_badge': 'Türkçe',
        'see_cat': '%s başlığında',
        'paths_more': 'Daha kısa, düz bir sıra istersen {a}öğrenme yollarına{b} bak.',
    },
    'en': {
        'dir': 'roadmap', 'head': 'Roadmaps',
        'desc': ('Maps of a whole field: stages in order, the topics to learn in each, and what to read for '
                 "every topic. Built the way roadmap.sh is, with more resources per topic and the directory's "
                 'own entries among them.'),
        'foot': ('Every resource from the directory links to its entry on the heading page; outside resources '
                 'are scanned weekly. What you tick stays in this browser only.'),
        'topics': 'topics', 'res': 'resources', 'from_dir': 'from the directory', 'stages': 'stages',
        'nmaps': 'roadmaps',
        'dir_head': 'From the directory', 'ext_head': 'From elsewhere', 'keys': 'Covers',
        'legend': 'Key', 'short': 'Short route', 'short_text': 'The {p} learning path: the same field as {n} steps in a line.',
        'others': 'Other roadmaps', 'tr_badge': 'Turkish',
        'see_cat': 'in %s',
        'paths_more': 'For a shorter, straight sequence, see the {a}learning paths{b}.',
    },
}

# One script, from the site itself; everything else stays as strict as the
# other static pages.
CSP_OLD = "default-src 'none'; style-src 'self';"
CSP_NEW = "default-src 'none'; script-src 'self'; style-src 'self';"

PAGE = emit.HEAD.replace(CSP_OLD, CSP_NEW) + """<main class="catpage rmpage" data-rm="{slug}">
<p class="crumb"><a href="{hub}">{hub_name}</a><b>/</b><a href="index.html">{head}</a></p>
<h1 class="ph">{h1}</h1>
<p class="lede">{intro}</p>
<p class="count">{count}</p>
{short}<div class="rm-key" aria-label="{legend}">{key}</div>
<p class="rm-prog" hidden></p>
{stages}
<nav class="other"><h2 class="sh">{others_head}</h2><p>{others}</p></nav>
</main>
<footer>
{foot}
</footer>
</div>
<script src="{js}" defer></script>
</body>
</html>
"""


def counts(r):
    """(topics, resources, of them directory records) of one roadmap."""
    topics = [t for s in r['stages'] for t in s['topics']]
    res = [x for t in topics for x in t['res']]
    return len(topics), len(res), sum(1 for x in res if isinstance(x, str))


def _js_href(out_dir, L):
    h = hashlib.sha1(io.open(os.path.join(out_dir, 'harita.js'), 'rb').read()).hexdigest()[:8]
    return ('../../../' if L['dir'] else '../../') + 'harita.js?v=' + h


def _count_line(r, T):
    nt, nr, nd = counts(r)
    return '%d %s, %d %s, %d %s (%d %s, %d %s)' % (
        len(r['stages']), T['stages'], nt, T['topics'], nr, T['res'], nd, T['from_dir'],
        nr - nd, T['ext_head'].lower())


def _topic(t, L, T, byurl, yer, label, en_desc):
    li = L['li']
    recs, ext = [], []
    for x in t['res']:
        if isinstance(x, str):
            i, d = byurl[url_key(x)]
            text = en_desc[i] if li and i < len(en_desc) else d['tr']
            k, a = yer[d['url']]
            recs.append(
                '<li><a class="name" href="%s" rel="noopener noreferrer nofollow">%s</a>'
                '<span class="host">%s</span>\n<p class="desc">%s <a href="../%s.html#%s">%s</a></p>'
                '<div class="mt">%s</div></li>'
                % (esc(d['url']), esc(d['name']), esc(_host(d['url'])), _code(esc(_first(text))),
                   esc(k), esc(a), esc(T['see_cat'] % label[k]), trust(d, L, full=False)))
        else:
            ext.append(x)
    order = list(TYPES)
    ext.sort(key=lambda x: order.index(x[0]))
    exts = []
    for x in ext:
        ty, title, url = x[0], x[1], x[2]
        tr = len(x) > 3 and x[3] == 'tr'
        exts.append('<li><span class="rm-ty">%s</span><a class="name" href="%s" rel="noopener noreferrer nofollow">'
                    '%s</a><span class="host">%s</span>%s</li>'
                    % (esc(TYPES[ty][li]), esc(url), esc(title), esc(_host(url)),
                       ('<span class="badge rm-tr">%s</span>' % esc(T['tr_badge'])) if tr else ''))
    body = ['<p class="rm-d">%s</p>' % esc(t['desc'][li]),
            '<p class="rm-c"><b>%s:</b> %s</p>' % (esc(T['keys']), esc(t['keys'][li]))]
    if recs:
        body.append('<h3 class="rm-h">%s</h3>\n<ul class="rm-r">\n%s\n</ul>' % (esc(T['dir_head']), '\n'.join(recs)))
    if exts:
        body.append('<h3 class="rm-h">%s</h3>\n<ul class="rm-r rm-x">\n%s\n</ul>' % (esc(T['ext_head']), '\n'.join(exts)))
    return ('<details class="rm-t rm-%s" id="%s">\n<summary><span class="rm-tt">%s</span>'
            '<span class="rm-k">%s</span><span class="n">%d %s</span></summary>\n'
            '<div class="rm-b">\n%s\n</div>\n</details>'
            % (t['kind'], esc(t['id']), esc(t[L['code']]), esc(KINDS[t['kind']][li]),
               len(t['res']), esc(T['res']), '\n'.join(body)))


def write(core, cats, en_desc, out_dir):
    """Write every roadmap page and both indexes. Returns sitemap entries."""
    from paths import PATHS
    paths = {p['tr_slug']: p for p in PATHS}
    byurl = {url_key(d['url']): (i, d) for i, d in enumerate(core)}
    yer = _places(core)
    pairs, newest_rows = [], []
    for lang, L in sorted(LANGS.items()):
        li, T = L['li'], TX[lang]
        label = dict((c[0], c[L['ci']]) for c in cats)
        slug = 'en_slug' if li else 'tr_slug'
        toc = []
        key = ''.join('<span class="rm-kd rm-%s">%s</span>' % (k, esc(v[li])) for k, v in KINDS.items())
        for r in ROADMAPS:
            stages = []
            for n, s in enumerate(r['stages']):
                stages.append('<section class="rm-s" id="asama-%d">\n<h2 class="rm-sh"><span class="rn">%s</span>%s</h2>\n%s\n</section>'
                              % (n + 1, ROMAN[n], esc(s[L['code']]),
                                 '\n'.join(_topic(t, L, T, byurl, yer, label, en_desc) for t in s['topics'])))
            p = paths.get(r['path']) if r.get('path') else None
            short = ''
            if p:
                pdir = '../%s/%s.html' % (L['pdir'], p[slug])
                short = ('<p class="rm-short"><b>%s:</b> %s</p>\n'
                         % (esc(T['short']), T['short_text'].format(
                             p='<a href="%s">%s</a>' % (esc(pdir), esc(p[L['code']])), n=len(p['steps']))))
            title = r[L['code']]
            path_tr, path_en = 'harita/%s.html' % r['tr_slug'], 'roadmap/%s.html' % r['en_slug']
            kw = emit._sub_page(L, out_dir, path_tr, path_en)
            others = ' '.join('<a href="%s.html">%s</a>' % (esc(o[slug]), esc(o[L['code']]))
                              for o in ROADMAPS if o is not r)
            rows = [byurl[url_key(x)] for s in r['stages'] for t in s['topics'] for x in t['res']
                    if isinstance(x, str)]
            nt, nr, nd = counts(r)
            ld = json.dumps({'@context': 'https://schema.org', '@type': 'LearningResource',
                             'name': title, 'url': kw['canon'], 'inLanguage': L['code'],
                             'description': r['intro'][li], 'learningResourceType': 'roadmap',
                             'hasPart': [{'@type': 'LearningResource', 'name': t[L['code']]}
                                         for s in r['stages'] for t in s['topics']]},
                            ensure_ascii=False)
            emit._write(out_dir, L, T['dir'], r[slug] + '.html', PAGE.format(
                title=esc('%s — %s' % (title, T['head'])), h1=esc(title), slug=esc(r['en_slug']),
                desc=esc(r['intro'][li][:180]), intro=esc(r['intro'][li]), app=kw['home'],
                head=esc(T['head']), count=esc(_count_line(r, T)), short=short,
                legend=esc(T['legend']), key=key, stages='\n'.join(stages),
                others_head=esc(T['others']), others=others, js=_js_href(out_dir, L),
                foot='<p>%s</p>\n%s' % (esc(T['foot']), site_foot(L, sub=True)),
                jsonld=ld.replace('</', '<\\/'), **kw))
            toc.append('<li><a class="tt" href="%s.html"><span class="tn">%s</span><span class="ld"></span>'
                       '<span class="n">%d %s, %d %s</span></a><p class="td">%s</p></li>'
                       % (esc(r[slug]), esc(title), nt, esc(T['topics']), nr, esc(T['res']),
                          esc(r['intro'][li])))
            if lang == 'tr':
                newest_rows += rows
                pairs.append(('%s/k/%s' % (SITE, path_tr), '%s/k/en/%s' % (SITE, path_en), emit.newest(rows)))
        kw = emit._sub_page(L, out_dir, 'harita/index.html', 'roadmap/index.html')
        items = ','.join('{"@type":"ListItem","position":%d,"url":%s,"name":%s}'
                         % (n, json.dumps('%s/k/%s%s/%s.html' % (SITE, L['dir'], T['dir'], r[slug])),
                            json.dumps(r[L['code']], ensure_ascii=False))
                         for n, r in enumerate(ROADMAPS, 1))
        emit._write(out_dir, L, T['dir'], 'index.html', emit.HUB.replace(
            '<main class="fieldpage">',
            '<main class="fieldpage">\n<p class="crumb"><a href="{hub}">{hub_name}</a></p>').format(
            title=esc('%s — %s' % (T['head'], L['name'])), h1=esc(T['head']),
            desc=esc(T['desc'][:180]), intro=esc(T['desc']), app=kw['home'],
            count=sum(counts(r)[1] for r in ROADMAPS), word_links=esc(T['res']),
            ncat=len(ROADMAPS), word_cats=esc(T['nmaps']), items='\n'.join(toc),
            extra=('<nav class="other" aria-label="%s"><p>%s</p></nav>\n'
                   % (esc(L['paths_head']), esc(T['paths_more']).format(
                       a='<a href="../%s/index.html">' % L['pdir'], b='</a>'))),
            foot='<p>%s</p>\n%s' % (esc(T['foot']), site_foot(L, sub=True)),
            jsonld=('{"@context":"https://schema.org","@type":"CollectionPage","name":%s,"url":%s,'
                    '"inLanguage":"%s","mainEntity":{"@type":"ItemList","numberOfItems":%d,'
                    '"itemListElement":[%s]}}'
                    % (json.dumps(T['head'], ensure_ascii=False), json.dumps(kw['canon']),
                       L['code'], len(ROADMAPS), items)),
            **kw))
        emit._prune(out_dir, L, T['dir'], {r[slug] + '.html' for r in ROADMAPS} | {'index.html'})
    pairs.insert(0, ('%s/k/harita/index.html' % SITE, '%s/k/en/roadmap/index.html' % SITE,
                     emit.newest(newest_rows)))
    return pairs
