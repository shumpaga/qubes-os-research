# qubes-os-research

Notes and research on [Qubes OS](https://www.qubes-os.org), a security-focused desktop operating system that runs everything in isolated virtual machines ("qubes").

## What's here

- [`docs-index/`](docs-index/) is an index of the complete official documentation (<https://doc.qubes-os.org>), generated from its source:
  - [`README.md`](docs-index/README.md) lists every page in table-of-contents order, with links, sizes and a suggested starting path. Start here.
  - [`outline.md`](docs-index/outline.md) has each page's section headings, linked directly. Search it to find which page covers a topic.
  - [`pages.csv`](docs-index/pages.csv) holds the same entries as a table, handy for tracking what you have read.
- [`scripts/build_docs_index.py`](scripts/build_docs_index.py) regenerates the index. It needs only Python 3 and its standard library.

## Refreshing the index

The documentation changes often. To rebuild the index from the latest source:

```bash
git clone --depth 1 https://github.com/QubesOS/qubes-doc /tmp/qubes-doc
```

```bash
python3 scripts/build_docs_index.py /tmp/qubes-doc docs-index
```
