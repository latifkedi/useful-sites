# Useful Sites

https://latifkedi.github.io/useful-sites/

A link directory where every entry is annotated: what the resource does, and
how it differs from the tools that resemble it. Every link is re-checked each
week, dead ones are marked, and archived or dormant repositories are flagged.
Published in Turkish and English, with no trackers and no analytics.

An annotated directory of <!-- n -->2,200+<!-- /n --> links across ten areas, from
software and AI to security, economics and architecture, organised into
<!-- c -->48<!-- /c --> categories.

The project was created using AI: the descriptions are machine-assisted and
human-reviewed (see [Attribution](#attribution)).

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

## What an entry contains

A bookmark's name and URL convey nothing about what the resource actually is
until the site is opened. Every entry here therefore states two things: what
the resource does, and where it parts ways with the tools that resemble it.

The second is the one that carries weight. When several tools address the same
problem, what is needed is not a feature list but the line along which they
diverge.

## Attribution

The links were selected and curated by hand. The descriptions, the category
scheme, the tag vocabulary and the site itself were produced with AI assistance
and reviewed before publication.

This is stated plainly because of what the entries claim. Each carries a
comparative judgement — grounded in the projects' own documentation and in
metadata collected from the sites themselves, but a judgement nonetheless.
Corrections are welcome and are best filed as issues.

## Maintenance

A scheduled job runs weekly. It checks every link, audits the linked GitHub
repositories for archival and inactivity, and records a verification date per
entry. Entries that fail are marked on the site, and every entry carries a link
to its Wayback Machine copy.

Method and structure: [ABOUT.md](ABOUT.md) (on the site: `k/en/about.html`).
Every record as open data: [data/v1/](data/v1/SCHEMA.md) (JSON and CSV).
Build scripts and how to add an entry: [data/README.md](data/README.md).
Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).
Running and maintaining it (weekly, quarterly and yearly tasks, backups):
[MAINTAINERS.md](MAINTAINERS.md).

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
