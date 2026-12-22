# -*- coding: utf-8 -*-
"""The registry of curator notes.

Every record lives in data/notes/<category>.json -- one file per category, a
JSON array of objects. The file a record sits in *is* its category, so
moving an entry is moving an object from one file to another.

    {
      "url":  "https://example.com",       required, http(s)
      "name": "Example",                   required
      "tags": ["açık-kaynak", "python"],   required, canonical (see tags.py)
      "tr":   "Ne işe yarar, farkı ne.",    required
      "en":   "What it does, how it differs.", required
      "src":  "kedi",                       required, a key of sources.py
      "added": 1763065356,                  optional, unix time it arrived
      "review": "...",                      optional, a note that the entry
                                            still needs a human pass
      "repo": "owner/name"                  optional, its GitHub repository, for
                                            an entry whose URL is not on GitHub
    }

What the tr/en fields aim at: "what this is for" plus "where it parts ways
with its neighbours". Not a marketing line -- a line that helps you choose.

This replaced 44 part_*.py files and 14 bulk_notes*.json files that held the
same data in two shapes. The old loader had a failure mode worth naming: a
record added twice silently overwrote the first, and a broken part file
dropped every record below the error without raising. load_records() raises
instead -- a malformed file, an unknown field, a duplicate URL or a record in
an undeclared category stops the build with the file and position named.
"""
import io
import json
import os
import re

# key, Turkish label, English label.
# Ordered to follow GROUPS below: records sort field by field, and the app
# derives its category order from this sequence.
CATS = [
    # -- Yazılım
    ('diller',     'Programlama Dilleri',           'Programming Languages'),
    ('c_rust',     'C, C++ & Rust',                 'C, C++ & Rust'),
    ('jvm',        'Java & JVM',                    'Java & JVM'),
    ('web',        'Web & Frontend',                'Web & Frontend'),
    ('css',        'CSS & Arayüz Kitleri',          'CSS & UI Kits'),
    ('backend',    'Backend, API & Sistem Tasarımı', 'Backend, API & System Design'),
    ('mobil',      'Mobil & Masaüstü',              'Mobile & Desktop'),
    ('veritabani', 'Veritabanı',                    'Databases'),
    ('test',       'Test & Kalite',                 'Testing & QA'),
    ('oyun',       'Oyun Geliştirme',               'Game Development'),
    # -- Veri & Yapay Zeka
    ('yz_model',   'YZ · Modeller & Asistanlar',    'AI · Models & Assistants'),
    ('yz_altyapi', 'YZ · Agent & Altyapı',          'AI · Agents & Infrastructure'),
    ('yz_rag',     'YZ · RAG, Gömme & Vektör',      'AI · RAG, Embeddings & Vectors'),
    ('yz_arac',    'YZ · Uygulama Araçları',        'AI · Applied Tools'),
    ('yz_uretim',  'YZ · Üretken Medya',            'AI · Generative Media'),
    ('veri',       'Veri Bilimi & Makine Öğrenmesi', 'Data Science & ML'),
    ('veri_muh',   'Veri Mühendisliği',             'Data Engineering'),
    # -- Altyapı & Sistem
    ('devops',     'DevOps & Altyapı',              'DevOps & Infrastructure'),
    ('ag',         'Ağ & Sistem Yönetimi',          'Networking & Sysadmin'),
    ('barindirma', 'Öz-Barındırma & Kişisel Bulut', 'Self-Hosting & Personal Cloud'),
    ('donanim',    'Donanım, CAD & Gömülü',         'Hardware, CAD & Embedded'),
    ('elektronik', 'Elektrik & Elektronik',         'Electrical & Electronics'),
    ('gozluk',     'Akıllı Gözlük & Giyilebilir',   'Smart Glasses & Wearables'),
    # -- Güvenlik
    ('guvenlik',   'Gizlilik & Kişisel Güvenlik',   'Privacy & Personal Security'),
    ('guv_teknik', 'Saldırı, Savunma & OSINT',      'Offence, Defence & OSINT'),
    ('guv_lab',    'CTF & Uygulamalı Lab',          'CTF & Hands-on Labs'),
    ('guv_kariyer', 'Sertifika & Kariyer',          'Certification & Career'),
    # -- Bilim & Matematik
    ('bilim',      'Bilim & Akademik',              'Science & Academia'),
    ('matematik',  'Matematik',                     'Mathematics'),
    ('kuantum',    'Kuantum Bilişim',               'Quantum Computing'),
    # -- Ekonomi & Finans
    ('ekonomi',    'Ekonomi',                       'Economics'),
    ('finans',     'Finans, Piyasa & Kripto',       'Finance, Markets & Crypto'),
    # -- Tasarım & Medya
    ('arayuz',     'Arayüz Tasarımı, Renk & Yazı Tipi', 'UI Design, Colour & Type'),
    ('gorsel',     'İkon, Fotoğraf & İllüstrasyon', 'Icons, Photos & Illustration'),
    ('medya',      'Medya, Dosya & Diyagram',       'Media, Files & Diagrams'),
    ('mimari',     'Mimari & Yapı',                 'Architecture & Building'),
    # -- Öğrenme & Başvuru
    ('ogrenme',    'Öğrenme & Yol Haritaları',      'Learning & Roadmaps'),
    ('pratik',     'Pratik & Alıştırma',            'Practice & Challenges'),
    ('kitaplik',   'Ücretsiz Kitaplar & Uzun Okumalar', 'Free Books & Long Reads'),
    ('referans',   'Kopya Kâğıtları & Başvuru',     'Cheat Sheets & Quick Reference'),
    # -- Geliştirici Araçları & Keşif
    ('editor',     'Editör, IDE & Terminal',        'Editors, IDEs & Terminals'),
    ('oyunalani',  'Çevrimiçi Kod Alanları & Derleyiciler', 'Online Playgrounds & Compilers'),
    ('donusturucu', 'Dönüştürücü, Biçimlendirici & Denetleyici', 'Converters, Formatters & Checkers'),
    ('araclar',    'Üretkenlik & Günlük Araçlar',   'Productivity & Everyday Tools'),
    ('acik_kaynak', 'Açık Kaynak & Katkı',          'Open Source & Contributing'),
    ('koleksiyon', 'Listeler, Dizinler & Keşif',    'Lists, Directories & Discovery'),
    # -- Açık Erişim & Korsan
    ('acik_erisim', 'Açık Erişim & Arşiv',          'Open Access & Archives'),
    ('korsan',     'Korsan',                        'Piracy'),
]

# Top-level fields (üst-alan): each groups a run of categories. The homepage
# and the text hub render category cards under these headings; feeds and
# per-category pages are unchanged. key, Turkish label, English label, cats.
#
# October 2026 regroup (no record changed category): the nine-category,
# 355-record "Learning, Reference & Tools" field split into Learning & Reference
# (things you study from, practice included) and Dev Tools & Discovery (things
# you use); the two-category Data field folded into Data & AI, since the data
# science and ML categories sat one click from the models they feed. The keys
# 'yapayzeka' and 'ogrenmealan' are kept so ?f= links still land; 'verialan' is gone.
GROUPS = [
    ('yazilim',     'Yazılım',            'Software',
     ['diller', 'c_rust', 'jvm', 'web', 'css', 'backend', 'mobil', 'veritabani', 'test', 'oyun']),
    ('yapayzeka',   'Veri & Yapay Zeka',  'Data & AI',
     ['yz_model', 'yz_altyapi', 'yz_rag', 'yz_arac', 'yz_uretim', 'veri', 'veri_muh']),
    ('sistem',      'Altyapı & Sistem',   'Infrastructure & Systems',
     ['devops', 'ag', 'barindirma', 'donanim', 'elektronik', 'gozluk']),
    ('guvenlikalan', 'Güvenlik',          'Security',
     ['guvenlik', 'guv_teknik', 'guv_lab', 'guv_kariyer']),
    ('bilimmat',    'Bilim & Matematik',  'Science & Mathematics',
     ['bilim', 'matematik', 'kuantum']),
    ('ekonomialan', 'Ekonomi & Finans',   'Economics & Finance',
     ['ekonomi', 'finans']),
    ('tasarim',     'Tasarım & Medya',    'Design & Media',
     ['arayuz', 'gorsel', 'medya', 'mimari']),
    ('ogrenmealan', 'Öğrenme & Başvuru',  'Learning & Reference',
     ['ogrenme', 'pratik', 'kitaplik', 'referans']),
    ('aracalan',    'Geliştirici Araçları & Keşif', 'Dev Tools & Discovery',
     ['editor', 'oyunalani', 'donusturucu', 'araclar', 'acik_kaynak', 'koleksiyon']),
    ('korsanalan',  'Açık Erişim & Korsan', 'Open Access & Piracy',
     ['acik_erisim', 'korsan']),
]

# One line per field, shown on its card. Kept with the data rather than in
# app.js so the build can pre-render the homepage from the same source.
FIELD_NOTES = {
    'yazilim': ('Diller, web, backend, mobil, veritabanı, test ve oyun.',
                'Languages, web, backend, mobile, databases, testing and games.'),
    'yapayzeka': ('Modeller, altyapı, RAG, araçlar ve üretken yapay zeka; veri bilimi, veri kaynakları '
                  've veri mühendisliği.',
                  'Models, infrastructure, RAG, tooling and generative AI; data science, data sources '
                  'and data engineering.'),
    'sistem': ('DevOps, ağ, öz-barındırma ve medya sunucuları, donanım, elektronik ve giyilebilir.',
               'DevOps, networking, self-hosting and media servers, hardware, electronics and wearables.'),
    'guvenlikalan': ('Gizlilik; saldırı, savunma ve OSINT; CTF ve laboratuvarlar; sertifika ve kariyer.',
                     'Privacy; offence, defence and OSINT; CTFs and labs; certification and career.'),
    'bilimmat': ('Bilim, matematik ve kuantum.', 'Science, mathematics and quantum.'),
    'ekonomialan': ('İktisat verisi ve araştırması; piyasa, değerleme ve kripto araçları.',
                    'Economic data and research; market, valuation and crypto tools.'),
    'tasarim': ('Tasarım ve medya araçları, mimari.', 'Design and media tools, architecture.'),
    'ogrenmealan': ('Yol haritaları ve kurslar; pratik ve alıştırma; ücretsiz kitaplar; kopya kâğıtları '
                    've başvuru.',
                    'Roadmaps and courses; practice and challenges; free books; cheat sheets and '
                    'quick reference.'),
    'aracalan': ('Editörler, kod alanları, dönüştürücüler ve günlük araçlar; açık kaynak; listeler '
                 've keşif.',
                 'Editors, playgrounds, converters and everyday tools; open source; lists and '
                 'discovery.'),
    'korsanalan': ('Yasal açık erişim ve arşivler; korsan meta-merkezleri ve araç zinciri.',
                   'Legal open access and archives; piracy meta-hubs and the toolchain.'),
}

NOTES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notes')

REQUIRED = ('url', 'name', 'tags', 'tr', 'en', 'src')
OPTIONAL = ('added', 'review', 'vs', 'repo')


class NoteError(ValueError):
    """A note file cannot be used as it stands. The message names where."""


def key(u):
    """The identity of a URL: no scheme, no leading www, no trailing slash."""
    u = re.sub(r'^https?://', '', u.strip().lower())
    u = re.sub(r'^www\.', '', u)
    return u.rstrip('/')


def _text(v):
    return isinstance(v, str) and v.strip() != ''


def validate(rec, sources):
    """Structural problems with one record, as a list of short messages.

    Only shape is checked here -- what makes the build impossible. Quality
    rules (a tag on every record, no pending review, a description long
    enough to help) live in test_build.py, so a submission can still be
    built and opened as a pull request before a person has passed over it.
    """
    if not isinstance(rec, dict):
        return ['not an object']
    out = ['missing "%s"' % f for f in REQUIRED if f not in rec]
    extra = sorted(set(rec) - set(REQUIRED) - set(OPTIONAL))
    if extra:
        out.append('unknown field(s): %s' % ', '.join(extra))
    url = rec.get('url')
    if 'url' in rec and not (isinstance(url, str)
                             and re.match(r'^https?://[^\s<>"]+$', url)):
        out.append('url must be http(s) with no spaces: %r' % (url,))
    for f in ('name', 'tr', 'en'):
        if f in rec and not _text(rec[f]):
            out.append('"%s" must be non-empty text' % f)
    if 'tags' in rec and not (isinstance(rec['tags'], list)
                              and all(isinstance(t, str) for t in rec['tags'])):
        out.append('"tags" must be a list of strings')
    if 'src' in rec and rec['src'] not in sources:
        out.append('unknown source %r (declare it in sources.py)' % (rec['src'],))
    if 'added' in rec and not (isinstance(rec['added'], int)
                               and not isinstance(rec['added'], bool)):
        out.append('"added" must be an integer unix time')
    if 'review' in rec and not _text(rec['review']):
        out.append('"review" must be non-empty text')
    if 'repo' in rec:
        if not (isinstance(rec['repo'], str) and re.match(r'^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$', rec['repo'])):
            out.append('"repo" must be "owner/name" on GitHub: %r' % (rec['repo'],))
        elif isinstance(url, str) and re.match(r'https?://(www\.)?github\.com/', url, re.I):
            out.append('"repo" is for entries hosted elsewhere; this URL already names a repository')
    if 'vs' in rec:
        out.extend(_validate_vs(rec))
    return out


def _validate_vs(rec):
    from axes import AXIS_KEYS
    vs = rec['vs']
    if not (isinstance(vs, list) and vs):
        return ['"vs" must be a non-empty list of {"u": url, "a": axis}']
    out, seen = [], set()
    for i, e in enumerate(vs):
        if not (isinstance(e, dict) and set(e) == {'u', 'a'}):
            out.append('vs #%d must be {"u": url, "a": axis}' % (i + 1))
            continue
        if e['a'] not in AXIS_KEYS:
            out.append('vs #%d: unknown axis %r (one of %s)' % (i + 1, e['a'], ', '.join(AXIS_KEYS)))
        if not isinstance(e['u'], str):
            out.append('vs #%d: "u" must be a URL' % (i + 1))
            continue
        k = key(e['u'])
        if k == key(rec.get('url', '')):
            out.append('vs #%d points at the record itself' % (i + 1))
        if k in seen:
            out.append('vs #%d repeats %s' % (i + 1, e['u']))
        seen.add(k)
    return out


def load_records(notes_dir=NOTES_DIR, sources=None):
    """Every record, in category order then file order, each with its cat.

    Raises NoteError listing every problem found, not just the first -- one
    run should show everything that needs fixing.
    """
    if sources is None:
        from sources import SOURCES as sources
    cats = [c[0] for c in CATS]
    errors = []
    files = sorted(f for f in os.listdir(notes_dir) if f.endswith('.json'))
    for f in files:
        if f[:-5] not in cats:
            errors.append('%s: no such category in notes.CATS' % f)

    records, seen = [], {}
    for cat in cats:
        path = os.path.join(notes_dir, cat + '.json')
        if not os.path.exists(path):
            continue
        try:
            data = json.load(io.open(path, encoding='utf-8'))
        except ValueError as e:
            errors.append('%s.json: not valid JSON (%s)' % (cat, e))
            continue
        if not isinstance(data, list):
            errors.append('%s.json: top level must be a list' % cat)
            continue
        for i, rec in enumerate(data):
            where = '%s.json #%d' % (cat, i + 1)
            errors.extend('%s: %s' % (where, p) for p in validate(rec, sources))
            if not isinstance(rec, dict) or not isinstance(rec.get('url'), str):
                continue
            k = key(rec['url'])
            if k in seen:
                errors.append('%s: duplicate URL, already at %s' % (where, seen[k]))
                continue
            seen[k] = where
            r = dict(rec)
            r['cat'] = cat
            records.append(r)

    # A comparison must name a record that is in the directory: a rival that has
    # been removed or re-addressed would otherwise vanish from the page silently.
    for r in records:
        for e in r.get('vs', []):
            if isinstance(e, dict) and isinstance(e.get('u'), str) and key(e['u']) not in seen:
                errors.append('%s (%s): vs points at %s, which is not in the directory'
                              % (r['name'], r['cat'], e['u']))

    if errors:
        shown = errors[:40]
        more = len(errors) - len(shown)
        raise NoteError('\n'.join(shown) + ('\n... and %d more' % more if more else ''))
    return records
