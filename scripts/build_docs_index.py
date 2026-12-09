#!/usr/bin/env python3
"""Build an index of the official Qubes OS documentation from its source.

The documentation at https://doc.qubes-os.org is built with Sphinx from the
reStructuredText files in https://github.com/QubesOS/qubes-doc. This script
reads a local clone of that repository as plain text (nothing in it is
imported or executed) and writes three files:

  README.md   the table of contents as published, with a link and an
              approximate size for every page
  outline.md  every page with its section headings, each linked directly
  pages.csv   one row per entry, for filtering or tracking reading progress

Usage:
  git clone --depth 1 https://github.com/QubesOS/qubes-doc /path/to/qubes-doc
  python3 scripts/build_docs_index.py /path/to/qubes-doc docs-index

Standard library only. Titles, headings and the navigation tree are read from
the source the way Sphinx reads them; links follow the site's URL pattern
(https://doc.qubes-os.org/en/latest/<path>.html) and are not fetched.
"""

import argparse
import csv
import datetime
import re
import subprocess
import sys
import unicodedata
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

DEFAULT_BASE_URL = "https://doc.qubes-os.org/en/latest/"
SOURCE_REPO = "https://github.com/QubesOS/qubes-doc"

# Substitutions defined for every page in the docs' conf.py (rst_epilog).
GLOBAL_SUBSTITUTIONS = {
    "debian-codename": "trixie",
    "debian-version": "13",
    "main-title": "Qubes OS documentation",
}

# A few pages worth opening first when you are about to try Qubes OS.
# This repository's picks, not an official list; missing pages are skipped.
FIRST_STOPS = [
    ("introduction/intro", "what Qubes OS is and the idea behind it"),
    ("user/hardware/system-requirements", "check your computer before anything else"),
    ("user/hardware/certified-hardware/certified-hardware", "machines tested to work well with Qubes"),
    ("user/downloading-installing-upgrading/supported-releases", "which releases are current and supported"),
    ("https://www.qubes-os.org/downloads/", "the official download page"),
    ("project-security/verifying-signatures", "how to check that the download is genuine"),
    ("user/downloading-installing-upgrading/installation-guide", "the step-by-step install"),
    ("introduction/getting-started", "first steps after installing"),
    ("user/reference/glossary", "Qubes vocabulary (qube, dom0, template, disposable, ...)"),
    ("introduction/faq", "quick answers to the questions people ask most"),
]

# Directives whose content is code or navigation, left out of word counts.
NON_PROSE_DIRECTIVES = {
    "code", "code-block", "sourcecode", "literalinclude", "highlight", "toctree",
    "image", "raw", "youtube", "csv-table", "graphviz",
}
# Directives whose argument is prose (".. note:: Do this first").
ADMONITIONS = {
    "note", "warning", "tip", "important", "attention", "caution", "danger",
    "error", "hint", "admonition", "seealso",
}

ADORNMENT_RE = re.compile(r"^([!-/:-@\[-`{-~])\1{2,}\s*$")
TOCTREE_RE = re.compile(r"^(\s*)\.\. toctree::\s*$")
LABEL_RE = re.compile(r"^\.\. _(`[^`]+`|[^:`][^:]*):(?:\s|$)")
SUBST_DEF_RE = re.compile(r"^\.\. \|([^|]+)\|\s+replace::\s*(.+)$")
DIRECTIVE_RE = re.compile(r"^(\s*)\.\. ([\w:-]+)::(.*)$")
OPTION_RE = re.compile(r"^:[\w-]+:(\s|$)")
ROLE_RE = re.compile(r":[\w:+.-]+:`((?:[^`\\]|\\.)*)`")
DOCREF_RE = re.compile(r":doc:`((?:[^`\\]|\\.)*)`")
EXPLICIT_TITLE_RE = re.compile(r"^(.*?)\s*<([^<>]+)>$", re.S)
LIST_MARKER_RE = re.compile(r"^([-*+•]|#\.|\d+[.)]|\(\d+\)|[a-zA-Z][.)])\s+")


# --------------------------------------------------------------------------
# reStructuredText helpers
# --------------------------------------------------------------------------

def make_id(text):
    """A section's HTML id, derived from its title as docutils does it."""
    s = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-z0-9]+", "-", " ".join(s.split()))
    return re.sub(r"^[-0-9]+|-+$", "", s)


def clean_inline(text, substitutions, doc_titles=None, from_doc=""):
    """Reduce inline reST markup in a title to the text a reader sees."""
    literals = []

    def keep_literal(m):
        literals.append(m.group(1))
        return "\x00%d\x00" % (len(literals) - 1)

    def role(m):
        content = m.group(1)
        explicit = EXPLICIT_TITLE_RE.match(content)
        if explicit and explicit.group(1).strip():
            return explicit.group(1).strip()
        target = (explicit.group(2) if explicit else content).lstrip("~!")
        if m.group(0).startswith(":doc:") and doc_titles:
            return doc_titles.get(resolve_doc(target, from_doc), target)
        return target

    text = re.sub(r"``(.+?)``", keep_literal, text)
    text = ROLE_RE.sub(role, text)
    text = re.sub(r"`([^`<]+?)\s*<[^`>]+>`__?", r"\1", text)
    text = re.sub(r"`([^`]+)`__?", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\|([^|\s][^|]*)\|", lambda m: substitutions.get(m.group(1), m.group(0)), text)
    text = re.sub(r"\\(.)", r"\1", text)
    text = re.sub("\x00(\\d+)\x00", lambda m: literals[int(m.group(1))], text)
    return " ".join(text.split())


def resolve_doc(target, from_doc):
    """Resolve a toctree or :doc: target to a docname, as Sphinx does."""
    target = target.strip()
    if target.endswith(".rst"):
        target = target[:-4]
    if target.startswith("/"):
        path = PurePosixPath(target.lstrip("/"))
    else:
        path = PurePosixPath(from_doc).parent / target
    parts = []
    for part in path.parts:
        if part == "..":
            if parts:
                parts.pop()
        elif part not in (".", ""):
            parts.append(part)
    return "/".join(parts)


def split_entry(raw):
    """'Title <target>' or 'target' -> (title or None, target)."""
    explicit = EXPLICIT_TITLE_RE.match(raw.strip())
    if explicit and explicit.group(1).strip():
        return explicit.group(1).strip(), explicit.group(2).strip()
    return None, raw.strip()


def is_url(target):
    return bool(re.match(r"^[a-z][a-z0-9+.-]*://", target))


def indent_of(line):
    return len(line) - len(line.lstrip())


def text_indent(line):
    """Indentation of a line's text, counting a leading list marker."""
    marker = LIST_MARKER_RE.match(line.lstrip())
    return indent_of(line) + (marker.end() if marker else 0)


def folder_of(docname):
    return docname.rsplit("/", 1)[0] if "/" in docname else ""


# --------------------------------------------------------------------------
# One source file
# --------------------------------------------------------------------------

class Doc:
    def __init__(self, docname, text):
        self.docname = docname
        self.lines = [line.expandtabs() for line in text.splitlines()]
        self.orphan = any(line.strip() == ":orphan:" for line in self.lines[:5])
        self.substitutions = dict(GLOBAL_SUBSTITUTIONS)
        for line in self.lines:
            m = SUBST_DEF_RE.match(line)
            if m:
                self.substitutions[m.group(1)] = m.group(2).strip()
        self.raw_headings = self._scan_headings()  # (start, end, level, raw title), 0-based
        self.labels = self._scan_labels()          # (line index, id)
        self.toctrees = self._scan_toctrees()
        self.doc_refs = [m.group(1) for m in DOCREF_RE.finditer("\n".join(self.lines))]
        self.words = self._count_prose_words()
        self.title = docname
        self.headings = []                         # (level, text, anchor or None)

    def _scan_headings(self):
        lines, n = self.lines, len(self.lines)
        found, styles, i, last_end = [], [], 0, -1
        while i < n:
            line = lines[i]
            starts_block = i == 0 or not lines[i - 1].strip() or i == last_end
            if not starts_block or not line.strip():
                i += 1
                continue
            over = ADORNMENT_RE.match(line)
            if (over and i + 2 < n and lines[i + 1].strip()
                    and not ADORNMENT_RE.match(lines[i + 1])
                    and ADORNMENT_RE.match(lines[i + 2])
                    and lines[i + 2].strip()[0] == line.strip()[0]):
                style, title, size = (True, line.strip()[0]), lines[i + 1].strip(), 3
            elif (not over and indent_of(line) == 0 and i + 1 < n
                    and ADORNMENT_RE.match(lines[i + 1])
                    and not (len(line.rstrip()) > len(lines[i + 1].strip())
                             and len(lines[i + 1].strip()) < 4)):
                style, title, size = (False, lines[i + 1].strip()[0]), line.strip(), 2
            else:
                i += 1
                continue
            if style not in styles:
                styles.append(style)
            found.append((i, i + size, styles.index(style) + 1, title))
            i = last_end = i + size
        return found

    def _scan_labels(self):
        labels = []
        for index, line in enumerate(self.lines):
            m = LABEL_RE.match(line)
            if m:
                name = " ".join(m.group(1).strip("`").lower().split())
                labels.append((index, make_id(name)))
        return labels

    def _scan_toctrees(self):
        trees, i, lines = [], 0, self.lines
        while i < len(lines):
            m = TOCTREE_RE.match(lines[i])
            if not m:
                i += 1
                continue
            base, tree, j = len(m.group(1)), {"line": i, "caption": None, "entries": []}, i + 1
            while j < len(lines):
                line = lines[j]
                if line.strip():
                    if indent_of(line) <= base:
                        break
                    option = re.match(r"^:([\w-]+):\s*(.*)$", line.strip())
                    if option and not tree["entries"]:
                        if option.group(1) == "caption":
                            tree["caption"] = option.group(2).strip()
                    else:
                        tree["entries"].append(line.strip())
                j += 1
            trees.append(tree)
            i = j
        return trees

    def _count_prose_words(self):
        """Approximate words of prose; code, literal blocks and markup are skipped."""
        words, skip_deeper_than = 0, None
        for line in self.lines:
            if skip_deeper_than is not None:
                if not line.strip() or indent_of(line) > skip_deeper_than:
                    continue
                skip_deeper_than = None
            stripped = line.strip()
            if not stripped or ADORNMENT_RE.match(line) or stripped == ":orphan:":
                continue
            directive = DIRECTIVE_RE.match(line)
            if directive:
                if directive.group(2) in NON_PROSE_DIRECTIVES:
                    skip_deeper_than = indent_of(line)
                    continue
                stripped = directive.group(3) if directive.group(2) in ADMONITIONS else ""
            elif stripped.startswith(".."):
                # labels, substitution definitions, footnotes, comments
                if not (LABEL_RE.match(stripped) or SUBST_DEF_RE.match(stripped)):
                    skip_deeper_than = indent_of(line)
                continue
            elif OPTION_RE.match(stripped):
                continue
            if stripped.endswith("::"):
                skip_deeper_than = text_indent(line)  # a literal block follows
            text = re.sub(r"\s*<[^<>`]+>`", "`", stripped)
            text = re.sub(r":[\w:+.-]+:`", "`", text)
            words += sum(1 for token in text.split() if re.search(r"[A-Za-z0-9]", token))
        return words

    def finish(self, doc_titles):
        """Clean the titles and work out each section's anchor.

        docutils gives a section the id made from its title unless an earlier
        element already took that id; then the section gets a generated
        "idN" id that cannot be predicted here, so no anchor is linked. Labels
        written directly above a heading belong to that heading."""
        used = set()
        labels = list(self.labels)
        for start, end, level, raw in self.raw_headings:
            attached = []
            while labels and labels[0][0] < start:
                index, label_id = labels.pop(0)
                between = self.lines[index + 1:start]
                if all(not l.strip() or LABEL_RE.match(l) for l in between):
                    attached.append(label_id)
                else:
                    used.add(label_id)
            text = clean_inline(raw, self.substitutions, doc_titles, self.docname)
            anchor = make_id(text)
            if not anchor or anchor in used:
                anchor = None
            used.update([a for a in [anchor] if a] + attached)
            self.headings.append((level, text, anchor))
        if self.headings:
            self.title = self.headings[0][1]


# --------------------------------------------------------------------------
# The navigation tree
# --------------------------------------------------------------------------

class Entry:
    def __init__(self, title, kind, url, docname=None, parent=None):
        self.title, self.kind, self.url, self.docname = title, kind, url, docname
        self.parent, self.children, self.part, self.section = parent, [], None, None


def discover(src):
    docs = {}
    for path in sorted(src.rglob("*.rst")):
        rel = path.relative_to(src)
        # The same exclusions as exclude_patterns in the docs' conf.py.
        if rel.parts[0].startswith("_") or rel.parts[0] == "attachment" \
                or any(p.startswith(".") for p in rel.parts):
            continue
        docname = rel.with_suffix("").as_posix()
        docs[docname] = Doc(docname, path.read_text(encoding="utf-8"))
    first_titles = {d.docname: clean_inline(d.raw_headings[0][3], d.substitutions)
                    for d in docs.values() if d.raw_headings}
    for doc in docs.values():
        doc.finish(first_titles)
    return docs


def walk(entries):
    for entry in entries:
        yield entry
        yield from walk(entry.children)


def all_entries(parts):
    return [e for p in parts for s in p["sections"] for e in walk(s["entries"])]


def build_tree(docs, base_url):
    url_for = lambda docname: base_url + docname + ".html"
    visited, warnings = {"index"}, []

    def make_entry(raw, from_doc, parent):
        title, target = split_entry(raw)
        if is_url(target):
            return Entry(title or target, "external", target, parent=parent)
        docname = resolve_doc(target, from_doc)
        doc = docs.get(docname)
        if doc is None:
            warnings.append("a toctree in %s lists a missing page: %s" % (from_doc, docname))
            return Entry(title or target, "missing", url_for(docname), docname, parent)
        entry = Entry(clean_inline(title, doc.substitutions) if title else doc.title,
                      "page", url_for(docname), docname, parent)
        if docname not in visited:
            visited.add(docname)
            for tree in doc.toctrees:
                entry.children += [make_entry(item, docname, entry)
                                   for item in tree["entries"] if item != "self"]
        return entry

    # Walk index.rst in order. Headings below level 2 ("User Documentation",
    # ...) open a part; every toctree is one section of the current part.
    index = docs["index"]
    events = [(h[0], "heading", h) for h in index.raw_headings]
    events += [(t["line"], "toctree", t) for t in index.toctrees]
    parts, current = [], None
    for _line, kind, payload in sorted(events, key=lambda e: e[0]):
        if kind == "heading":
            _start, end, level, raw = payload
            if level >= 3:
                current = {"title": clean_inline(raw, index.substitutions),
                           "intro": paragraph_after(index.lines, end), "sections": []}
                parts.append(current)
            continue
        if current is None:  # toctrees above the first part heading
            current = {"title": payload["caption"] or "Introduction", "intro": "", "sections": []}
            parts.append(current)
        current["sections"].append({
            "caption": payload["caption"] or current["title"],
            "entries": [make_entry(item, "index", None) for item in payload["entries"]],
        })

    for part in parts:
        for section in part["sections"]:
            for entry in walk(section["entries"]):
                entry.part, entry.section = part["title"], section["caption"]
    place_linked_pages(docs, parts, visited, url_for, warnings)
    return parts, warnings


def paragraph_after(lines, start):
    """The first paragraph at or after line `start` (0-based), unless markup comes first."""
    i = start
    while i < len(lines) and not lines[i].strip():
        i += 1
    para = []
    while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(".."):
        para.append(lines[i].strip())
        i += 1
    return " ".join(para)


def place_linked_pages(docs, parts, visited, url_for, warnings):
    """Place pages that no toctree lists (":orphan:" pages) beside a page that
    links to them, preferring one in the same folder. A page named after its
    folder (certified-hardware/certified-hardware) or an index page takes them
    as sub-pages; any other page gets them as siblings."""
    listed = {}
    for entry in all_entries(parts):
        if entry.kind == "page":
            listed.setdefault(entry.docname, entry)
    referrers = {}
    for doc in docs.values():
        for ref in doc.doc_refs:
            target = resolve_doc(split_entry(ref)[1].lstrip("~!"), doc.docname)
            referrers.setdefault(target, [])
            if doc.docname not in referrers[target]:
                referrers[target].append(doc.docname)
    leftovers = []
    for docname in sorted(d for d in docs if d not in visited):
        if not docs[docname].orphan:
            warnings.append("%s is in no toctree and not marked :orphan:" % docname)
        folder = folder_of(docname)
        hosts = [r for r in referrers.get(docname, []) if r in listed]
        hosts.sort(key=lambda r: (folder_of(r) != folder, -len(common_prefix(r, docname)), r))
        entry = Entry(docs[docname].title, "linked-page", url_for(docname), docname)
        if not hosts:
            leftovers.append(entry)
            continue
        host = listed[hosts[0]]
        host_name = host.docname.rsplit("/", 1)[-1]
        if folder_of(host.docname) == folder and host_name in ("index", folder.rsplit("/", 1)[-1]):
            entry.parent = host
            host.children.append(entry)
        else:
            entry.parent = host.parent
            siblings = host.parent.children if host.parent else next(
                s["entries"] for p in parts for s in p["sections"]
                if p["title"] == host.part and s["caption"] == host.section)
            siblings.append(entry)
        entry.part, entry.section = host.part, host.section
    if leftovers:
        section = {"caption": "Pages not linked from the table of contents", "entries": leftovers}
        parts.append({"title": "Other pages", "intro": "", "sections": [section]})
        for entry in leftovers:
            entry.part, entry.section = "Other pages", section["caption"]
            warnings.append("no listed page links to %s" % entry.docname)


def common_prefix(a, b):
    common = []
    for x, y in zip(a.split("/"), b.split("/")):
        if x != y:
            break
        common.append(x)
    return common


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def approx(words):
    if words < 50:
        return "< 50 words"
    if words < 995:
        return "~%d words" % int(round(words, -1))
    return "~%.1fk words" % (words / 1000.0)


def github_slug(text, seen):
    slug = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else "%s-%d" % (slug, count)


def md_text(text):
    """Escape characters that would turn a title into Markdown markup."""
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", text)


def shares_words(a, b):
    """Whether two titles share a word, comparing the first five letters of words."""
    stems = lambda s: {w[:5] for w in re.findall(r"[a-z]{3,}", s.lower())}
    return bool(stems(a) & stems(b))


def entry_line(entry, depth, docs):
    pad = "  " * depth
    if entry.kind == "external":
        return "%s- [%s](%s) ↗ *%s*" % (pad, md_text(entry.title), entry.url, urlparse(entry.url).netloc)
    if entry.kind == "missing":
        return "%s- %s · *listed but missing from the source*" % (pad, md_text(entry.title))
    doc = docs[entry.docname]
    line = "%s- [%s](%s)" % (pad, md_text(entry.title), entry.url)
    if not shares_words(entry.title, doc.title):
        line += ": *%s*" % md_text(doc.title)  # the sidebar label alone says little
    line += " · %s" % approx(doc.words)
    if entry.kind == "linked-page":
        line += " · *linked page, not in the sidebar*"
    return line


def render_readme(parts, docs, meta):
    entries = all_entries(parts)
    totals = summarize(entries, docs)
    seen = {}
    for heading in ("Qubes OS documentation: index", "At a glance", "Where to start", "Contents"):
        github_slug(heading, seen)

    out = [
        "# Qubes OS documentation: index",
        "",
        "A map of the official Qubes OS documentation at <https://doc.qubes-os.org>: every page, "
        "in the order of the site's own table of contents, with a link and a rough size. "
        "What we have learned from these pages is in the [handbook](../HANDBOOK.md), and its "
        "[study coverage](../HANDBOOK.md#54-study-coverage) shows which pages we have read.",
        "",
        "- **Source:** [`QubesOS/qubes-doc`](%s), branch `%s`, commit [`%s`](%s/commit/%s) (%s). "
        "The site is built from these files." % (
            SOURCE_REPO, meta["branch"], meta["commit"][:7], SOURCE_REPO, meta["commit"],
            meta["commit_date"]),
        "- **Links** go to `%s…`, the documentation of the latest supported release." % meta["base_url"],
        "- **Generated** %s by [`scripts/build_docs_index.py`](../scripts/build_docs_index.py); "
        "run it again to refresh." % meta["generated"],
        "- **Also here:** [`outline.md`](outline.md) lists every page's section headings, each "
        "linked; [`pages.csv`](pages.csv) has the same entries as a table.",
        "",
        "## At a glance",
        "",
        "| Part | Pages | Linked pages¹ | External links | Approx. words² |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for part in parts:
        t = summarize([e for s in part["sections"] for e in walk(s["entries"])], docs)
        out.append("| %s | %d | %d | %d | %s |" % (
            part["title"], t["pages"], t["linked"], t["external"], "{:,}".format(t["words"])))
    out += [
        "| **Total** | **%d** | **%d** | **%d** | **%s** |" % (
            totals["pages"], totals["linked"], totals["external"], "{:,}".format(totals["words"])),
        "",
        "¹ Pages on the site that are reached through links from other pages rather than "
        "from the sidebar.  ",
        "² Prose only (code and command blocks left out), counted from the source. At about 200 "
        "words a minute, the whole set is roughly %d hours of reading." % round(totals["words"] / 12000),
        "",
        "**External documentation** is unofficial, community-written material (mostly on the "
        "Qubes forum) that the site links to; it is not maintained as part of the official docs.",
        "",
        "**Legend:** ↗ external link (not a page of the docs site) · indented entries are "
        "sub-pages of the entry above them.",
        "",
        "## Where to start",
        "",
        "If you only open a few pages before trying Qubes OS, this order works well. "
        "It is this repository's pick, not an official list.",
        "",
    ]
    stops = [(t, why) for t, why in FIRST_STOPS if is_url(t) or t in docs]
    for n, (target, why) in enumerate(stops, 1):
        if is_url(target):
            out.append("%d. [Download Qubes OS](%s) ↗: %s" % (n, target, why))
        else:
            out.append("%d. [%s](%s%s.html): %s" % (
                n, md_text(docs[target].title), meta["base_url"], target, why))
    out += ["", "## Contents", ""]

    body = [""]
    for part in parts:
        out.append("- [%s](#%s)" % (part["title"], github_slug(part["title"], seen)))
        body += ["## %s" % part["title"], ""]
        if part["intro"]:
            body += ["*%s*" % part["intro"], ""]
        for section in part["sections"]:
            if section["caption"] != part["title"]:
                out.append("  - [%s](#%s)" % (section["caption"], github_slug(section["caption"], seen)))
                body += ["### %s" % section["caption"], ""]
            stack = [(entry, 0) for entry in reversed(section["entries"])]
            while stack:
                entry, depth = stack.pop()
                body.append(entry_line(entry, depth, docs))
                stack += [(child, depth + 1) for child in reversed(entry.children)]
            body.append("")
    out += body
    out += [
        "## Other ways to read the docs",
        "",
        "- **Offline copy:** clone [`QubesOS/qubes-doc`](%s); every page is a plain `.rst` "
        "text file." % SOURCE_REPO,
        "- **PDF, EPUB and zipped HTML:** the docs' Read the Docs configuration builds these "
        "formats as well as the website.",
        "- **Over Tor:** the docs' `conf.py` gives the stable documentation an onion mirror, "
        "`http://doc.qubesosfasa4zl44o4tws22di6kepyzfeqv3tg4e3ztknltfxqrymdad.onion`.",
        "",
        "## How this index was made",
        "",
        "Parsed from the source, not scraped. The order and grouping come from the `toctree` "
        "directives in `index.rst` and in the pages it lists. A title is the page's first "
        "heading, or the label the table of contents gives it. Linked pages are the source's "
        "`:orphan:` pages, placed beside a page that links to them. Links follow the site's "
        "URL pattern and were not fetched one by one.",
        "",
    ]
    return "\n".join(out)


def summarize(entries, docs):
    docnames = {e.docname for e in entries if e.kind in ("page", "linked-page")}
    return {
        "pages": len({e.docname for e in entries if e.kind == "page"}),
        "linked": len({e.docname for e in entries if e.kind == "linked-page"}),
        "external": sum(1 for e in entries if e.kind == "external"),
        "words": sum(docs[d].words for d in docnames),
    }


def render_outline(parts, docs, meta):
    out = [
        "# Qubes OS documentation: page outlines",
        "",
        "Every page from the [index](README.md) with its section and subsection headings, each "
        "linked straight to that part of the page. Search this file to find which page covers "
        "a topic. External links appear in the index only.",
        "",
        "Source: [`QubesOS/qubes-doc`](%s) at commit `%s` (%s). A heading without a link "
        "repeats an earlier one on the same page, so its anchor cannot be predicted; "
        "use the page link." % (SOURCE_REPO, meta["commit"][:7], meta["commit_date"]),
        "",
    ]
    for part in parts:
        out += ["## %s" % part["title"], ""]
        for section in part["sections"]:
            if section["caption"] != part["title"]:
                out += ["### %s" % section["caption"], ""]
            for entry in walk(section["entries"]):
                if entry.kind not in ("page", "linked-page"):
                    continue
                doc, trail, node = docs[entry.docname], [], entry.parent
                while node is not None:
                    trail.insert(0, md_text(node.title))
                    node = node.parent
                prefix = "".join(t + " › " for t in trail)
                out += ["#### %s[%s](%s)" % (prefix, md_text(entry.title), entry.url), ""]
                subs = [h for h in doc.headings[1:] if h[0] <= 3]
                if not subs:
                    out += ["*(no sections)*", ""]
                    continue
                for level, text, anchor in subs:
                    pad = "  " * (level - 2)
                    if anchor:
                        out.append("%s- [%s](%s#%s)" % (pad, md_text(text), entry.url, anchor))
                    else:
                        out.append("%s- %s" % (pad, md_text(text)))
                out.append("")
    return "\n".join(out)


def write_csv(path, parts, docs):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["order", "part", "section", "depth", "parent", "title", "page_title",
                         "kind", "source", "url", "approx_words", "sections"])
        order = 0
        for part in parts:
            for section in part["sections"]:
                stack = [(entry, 1) for entry in reversed(section["entries"])]
                while stack:
                    entry, depth = stack.pop()
                    order += 1
                    doc = docs.get(entry.docname) if entry.kind != "external" else None
                    writer.writerow([
                        order, part["title"], section["caption"], depth,
                        entry.parent.title if entry.parent else "", entry.title,
                        doc.title if doc else "", entry.kind,
                        entry.docname + ".rst" if doc else "", entry.url,
                        doc.words if doc else "",
                        sum(1 for h in doc.headings if h[0] == 2) if doc else "",
                    ])
                    stack += [(child, depth + 1) for child in reversed(entry.children)]


def git_info(src):
    def run(*args):
        try:
            return subprocess.run(["git", "-C", str(src)] + list(args), capture_output=True,
                                  text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return "unknown"
    return {"commit": run("rev-parse", "HEAD"), "commit_date": run("log", "-1", "--format=%cs"),
            "branch": run("rev-parse", "--abbrev-ref", "HEAD")}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="local clone of QubesOS/qubes-doc")
    parser.add_argument("output", type=Path, help="directory to write the index into")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL,
                        help="prefix for page links (default: %(default)s)")
    args = parser.parse_args()
    if not (args.source / "index.rst").is_file():
        sys.exit("%s does not look like a qubes-doc clone (no index.rst)" % args.source)

    docs = discover(args.source)
    parts, warnings = build_tree(docs, args.base_url)
    meta = dict(git_info(args.source), base_url=args.base_url,
                generated=datetime.date.today().isoformat())

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "README.md").write_text(render_readme(parts, docs, meta), encoding="utf-8")
    (args.output / "outline.md").write_text(render_outline(parts, docs, meta), encoding="utf-8")
    write_csv(args.output / "pages.csv", parts, docs)

    entries = all_entries(parts)
    placed = {e.docname for e in entries if e.docname}
    print("source pages: %d, plus the index page" % (len(docs) - 1))
    print("entries: %d (%d pages, %d linked pages, %d external links)" % (
        len(entries), sum(e.kind == "page" for e in entries),
        sum(e.kind == "linked-page" for e in entries), sum(e.kind == "external" for e in entries)))
    print("pages missing from the index: %s" % (sorted(set(docs) - {"index"} - placed) or "none"))
    for warning in warnings:
        print("warning:", warning)


if __name__ == "__main__":
    main()
