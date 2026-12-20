# Useful Sites

[![Build check](https://github.com/latifkedi/useful-sites/actions/workflows/build.yml/badge.svg)](https://github.com/latifkedi/useful-sites/actions/workflows/build.yml)
[![Link check](https://github.com/latifkedi/useful-sites/actions/workflows/link-check.yml/badge.svg)](https://github.com/latifkedi/useful-sites/actions/workflows/link-check.yml)
[![Weekly backup](https://github.com/latifkedi/useful-sites/actions/workflows/backup.yml/badge.svg)](https://github.com/latifkedi/useful-sites/actions/workflows/backup.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Content: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](LICENSE-CONTENT)

An annotated link directory: every entry says what the resource does and how it
differs from the tools that resemble it. Published in Turkish and English, with
no trackers and no analytics.

**Live site: <https://latifkedi.github.io/useful-sites/>**

![Useful Sites: annotated links, each saying where it parts ways with its neighbours](og.png)

The directory holds <!-- n -->2,200+<!-- /n --> links across ten areas, from
software and AI to security, economics and architecture, organised into
<!-- c -->48<!-- /c --> categories. Every link is re-checked each week, dead ones
are marked, and archived or dormant repositories are flagged.

The project was created using AI: the descriptions are machine-assisted and
human-reviewed (see [Attribution](#attribution)).

## Why it exists

A bookmark's name and URL convey nothing about what the resource actually is
until the site is opened. Every entry here therefore states two things: what
the resource does, and where it parts ways with the tools that resemble it.

The second is the one that carries weight. When several tools address the same
problem, what is needed is not a feature list but the line along which they
diverge.

## Features

- Bilingual (Turkish and English) records and interface; the app opens in the
  light theme unless you have chosen dark.
- Search with synonyms, filters, and a side-by-side
  comparison of entries.
- A shelf for saving entries, and a command palette (Ctrl/Cmd+K).
- Six roadmaps (front end, back end, DevOps, security, systems and networking,
  AI) and eight learning paths, built from the directory's own records.
- Weekly link checks: dead links are marked, archived or dormant GitHub
  repositories are flagged, and each entry links to its Wayback Machine copy.
- Static pages for every category and entry under `k/`, Atom feeds, and a
  service worker for offline use.
- The whole dataset as open data: JSON and CSV in [data/v1/](data/v1/SCHEMA.md).
- No runtime dependencies: plain HTML, CSS and JavaScript served from the
  repository root (GitHub Pages).

## The ten areas

The directory opens on ten top-level areas. Each gathers a set of categories;
you pick an area, then browse its categories.

| Area | What it holds |
|------|---------------|
| **Yazılım · Software** | Languages; C, C++ and Rust; Java and the JVM; web; CSS and UI kits; backend, API and system design; mobile and desktop; databases; testing; games. |
| **Veri & Yapay Zeka · Data & AI** | Models and assistants, agents and infrastructure, RAG and vectors, applied tools, generative media; data science and ML; data engineering. |
| **Altyapı & Sistem · Infrastructure & Systems** | DevOps, networking, self-hosting and media servers, hardware and CAD, electronics, wearables. |
| **Güvenlik · Security** | Privacy; offence, defence and OSINT; CTFs and hands-on labs; certification and career. |
| **Bilim & Matematik · Science & Mathematics** | Science and academia, mathematics, quantum. |
| **Ekonomi & Finans · Economics & Finance** | Economic data and research; markets, valuation and crypto. |
| **Tasarım & Medya · Design & Media** | UI design, colour and type; icons, photos and illustration; media editing, files and diagrams; architecture. |
| **Öğrenme & Başvuru · Learning & Reference** | Roadmaps and courses; practice and challenges; free books and long reads; cheat sheets and quick reference. |
| **Geliştirici Araçları & Keşif · Dev Tools & Discovery** | Editors, IDEs and terminals; online playgrounds; converters and checkers; everyday tools; open source; lists and discovery. |
| **Açık Erişim & Korsan · Open Access & Piracy** | Legal open access and archives, kept apart from piracy meta-hubs and tooling. |

The design is an index card: ink on cool paper, and one vermilion used only as
a mark — entry numbers, the area numerals, where you are, where to start, and
the `≠` that opens the line saying how an entry differs. An enso stands in for
a logo. The app opens in the light theme unless you have chosen dark (a
deliberate choice, not an oversight); the static `k/` pages, which carry no
theme switch, follow the system setting.

## Using the directory

Open the [site](https://latifkedi.github.io/useful-sites/), pick an area or
type a query, and read the line that follows each name: it says what the entry
is and what sets it apart. The "start here" marker shows where to begin in a
category. The data is also available without the site, as
[JSON and CSV](data/v1/SCHEMA.md).

## Contributing

- **Suggest a link:** use the *Submit a Link* control on the site, or open a
  [new-link issue](../../issues/new?template=new-link.yml). The "how does it
  differ" field is required.
- **Report a dead or wrong entry:** open a
  [broken-entry issue](../../issues/new?template=broken-entry.yml).
- **How a suggestion is handled:** the maintainer reads the issue and, if it
  fits the scope, adds the `approved` label. A workflow then writes the record
  into a pull request; its description is rewritten in both languages by hand
  before it is merged.

Scope, what is turned away, and the topics the directory is looking for:
[CONTRIBUTING.md](CONTRIBUTING.md).

## Local development

The build needs only the Python standard library. The rest is for the weekly
scans, the generated images and the browser tests.

```sh
pip install -r requirements-dev.txt   # requests, Pillow, PyYAML
python data/build.py                  # regenerate links.js, app.js, k/, feeds, data/v1/

python data/test_build.py
python data/test_helpers.py
python data/test_repo.py
node test_search.js

npm ci && npx playwright install chromium
npm run e2e                           # browser tests, see e2e/README.md
```

Records live in `data/notes/<category>.json`; `links.js`, `app.js`, `k/` and
the other generated files are produced by `python data/build.py` and are not
edited by hand. The Build check fails if a rebuild changes anything that is
committed. Adding an entry: [data/README.md](data/README.md).

## Project structure

| Path | Contents |
|---|---|
| `data/notes/` | The records, one JSON file per category |
| `data/` | Build, test and scan scripts; `v1/` is the open-data export |
| `src/app/` | Source parts of the site's script, concatenated into `app.js` |
| `index.html`, `style.css`, `harita.js`, `sw.js` | The site |
| `k/`, `feed/`, `feed.xml` | Generated static pages and feeds |
| `e2e/` | Playwright browser tests |
| `.github/` | Workflows, issue forms, Dependabot configuration |

## Automation

| Workflow | When | What it does |
|---|---|---|
| `build.yml` | Push to `main`, pull requests | Rebuilds, runs the tests, checks that the committed output equals a fresh build, runs the browser tests |
| `link-check.yml` | Weekly (Sunday 23:00 UTC) | Scans every link and GitHub repository, updates the verification data, rebuilds, and posts the report on the pinned `link-check` issue |
| `roadmap-links.yml` | Pull requests touching the roadmaps, or by hand | Checks the roadmaps' external links |
| `approve-link.yml` | `approved` label on a new-link issue | Opens a pull request with the record already written; never merges |
| `backup.yml` | Weekly (Wednesday 03:30 UTC) | Attaches a git bundle and a data tarball to a release; keeps the latest eight |

Dependabot proposes version updates weekly. The runbook, including backups and
restoring from them, is in [MAINTAINERS.md](MAINTAINERS.md); the method and
structure are in [ABOUT.md](ABOUT.md) (on the site: `k/en/about.html`).

## Attribution

The links were selected and curated by hand. The descriptions, the category
scheme, the tag vocabulary and the site itself were produced with AI assistance
and reviewed before publication.

This is stated plainly because of what the entries claim. Each carries a
comparative judgement — grounded in the projects' own documentation and in
metadata collected from the sites themselves, but a judgement nonetheless.
Corrections are welcome and are best filed as issues.

## License

Two licences, one for each half of the repository:

- **Code** (build and check scripts, the site's scripts and styles, tests,
  workflows): MIT, see [LICENSE](LICENSE).
- **Content** (the records, their descriptions, the categories and the
  arrangement): CC BY 4.0, see [LICENSE-CONTENT](LICENSE-CONTENT).

The linked sites remain the property of their authors, under their own terms.
Records found in another compilation keep that list's own licence and notice
(MIT, CC0, CC BY-SA and so on); each source's terms are in `data/sources.py`
and on the credits page.
