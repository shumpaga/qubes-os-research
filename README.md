# Qubes OS research

Our study of [Qubes OS](https://www.qubes-os.org), a security-focused desktop operating system that runs everything in isolated virtual machines called *qubes*. The goal: decide as a team whether to move to it, and how to try it safely.

> [!TIP]
> **Start with the [handbook](HANDBOOK.md).** Everything we've learned is in that one page. Part I is a 13-minute decision briefing.

## Find your way

| I want to… | Go to |
|---|---|
| Decide whether Qubes OS is for us | [Part I: Decision briefing](HANDBOOK.md#part-i-decision-briefing) |
| Understand how it works | [Part II: How Qubes works](HANDBOOK.md#part-ii-how-qubes-works) |
| Install it | [Part III: Installation runbook](HANDBOOK.md#part-iii-installation-runbook), with its [checklist](HANDBOOK.md#312-installation-checklist) |
| See what we haven't studied yet | [Part IV: Daily use (to study next)](HANDBOOK.md#part-iv-daily-use-to-study-next) |
| Fix an installation or boot problem | [5.1 Troubleshooting](HANDBOOK.md#51-troubleshooting-install-and-boot) |
| Look up a term | [5.3 Glossary](HANDBOOK.md#53-glossary) |
| Find which official page covers a topic | The [docs index](docs-index/README.md) and its [outline of every page's sections](docs-index/outline.md) |

## Status

| Area | Status |
|---|---|
| Index of the official docs: 192 pages, about 187,000 words | ✅ Done |
| Decision briefing, how Qubes works, installation runbook | ✅ Done, for Qubes OS 4.3.2 |
| Daily use: updates, software, devices, backups, networking… | 🚧 Next ([Part IV](HANDBOOK.md#part-iv-daily-use-to-study-next)) |
| Pilot on real hardware | ⬜ Not started ([proposal](HANDBOOK.md#19-proposal-a-time-boxed-pilot)) |

Snapshot: official docs at source commit `a3a30a8` (2026-11-10) and the Qubes security pack at commit `61a418d` (2026-12-07). Last checked 2026-12-09.

## What's in this repository

```text
HANDBOOK.md                   the main document: read this
docs-index/
├── README.md                 every docs page in table-of-contents order, with links and sizes
├── outline.md                every page's section headings, each linked
└── pages.csv                 the same entries as a table
scripts/
└── build_docs_index.py       rebuilds docs-index/ from the docs' source
```

## Refreshing the docs index

The documentation changes often. To rebuild the index from the latest source (Python 3, standard library only):

```bash
git clone --depth 1 https://github.com/QubesOS/qubes-doc /tmp/qubes-doc
```

```bash
python3 scripts/build_docs_index.py /tmp/qubes-doc docs-index
```
