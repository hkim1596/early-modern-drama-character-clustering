"""
refresh_site_shell.py — write the shared parts of every published page again
============================================================================
Stage 07 needs the site's data table (data/cluster_xy_table__archetype.csv), which is
too large for the repository. This script changes only what does not depend on that
table, in the pages already published under docs/:

  every page        the stylesheet address (it carries the site version), the top menu
                    and the footer, all taken from the functions of 07_generate_site.py
  site.css          written again from SITE_CSS
  index.html        the landing page, written again from the four figures it prints
  case-studies/index.html   written again (it needs no data table)
  methods.html      the "Sources and code" section, added or replaced

No number, table, figure or text of a cluster, character or case study page changes.
The presentation under docs/talks/ has its own layout and is left alone.

Run it after a change to the menu, the footer, the stylesheet or the landing page:

    python code/refresh_site_shell.py            # write the pages
    python code/refresh_site_shell.py --check    # report what would change, write nothing

A full run of stages 06 and 07 and of the case study scripts gives the same shell.
"""

import argparse
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_spec = importlib.util.spec_from_file_location("stage07", HERE / "07_generate_site.py")
s7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s7)

DOCS = s7.config.RESULTS_DIR

LINK_RE = re.compile(r'<link rel="stylesheet" href="((?:\.\./)*)site\.css(?:\?v=[^"]*)?">')
MAST_RE = re.compile(r'<header class="masthead">.*?</header>', re.S)
OLD_FOOTER_RE = re.compile(r'<div class="footer">.*?</div>\n', re.S)
NEW_FOOTER_RE = re.compile(r'<footer class="site-footer">.*?</footer>\n?', re.S)
SOURCES_RE = re.compile(r'<!-- sources:start -->.*?<!-- sources:end -->', re.S)
END = "</body></html>"

ACTIVE_BY_TARGET = {"interactive_clusters__archetype.html": "map",
                    "cluster_evidence.html": "clusters",
                    "case-studies/index.html": "cases",
                    "methods.html": "methods"}


def refresh_shell(text: str, name: str) -> str:
    """Stylesheet address, menu and footer of one page."""
    link = LINK_RE.search(text)
    if link is None:
        raise ValueError(f"{name}: no link to site.css")
    root = link.group(1)
    text = LINK_RE.sub(lambda m: s7.stylesheet_link(root), text, count=1)

    mast = MAST_RE.search(text)
    if mast is None:
        raise ValueError(f"{name}: no top menu")
    marked = re.search(r'<a class="active" href="(?:\.\./)*([^"]+)"', mast.group(0))
    active = ACTIVE_BY_TARGET[marked.group(1)] if marked else ""
    text = text[:mast.start()] + s7.masthead(root, active) + text[mast.end():]

    text = OLD_FOOTER_RE.sub("", text)
    text = NEW_FOOTER_RE.sub("", text)
    if text.count(END) != 1:
        raise ValueError(f"{name}: expected one closing </body></html>")
    return text.replace(END, s7.site_footer(root) + "\n" + END)


def landing_from_published(text: str) -> str:
    """The landing page again, from the four figures in its fact strip."""
    facts = re.findall(r'<div class="f"><b>([^<]+)</b><i>([^<]+)</i></div>', text)
    by_label = {label: value for value, label in facts}
    return s7.landing_page_html(by_label["characters"], by_label["plays"],
                                by_label["clusters"], by_label["years covered"])


def methods_with_sources(text: str) -> str:
    """Add the 'Sources and code' section before 'Provenance', or replace it."""
    k = re.search(r"\(k=(\d+), seed", text).group(1)
    section = s7.methods_sources_section(k)
    if SOURCES_RE.search(text):
        return SOURCES_RE.sub(lambda m: section, text, count=1)
    mark = "<h2>Provenance</h2>"
    if text.count(mark) != 1:
        raise ValueError("methods.html: expected one Provenance heading")
    return text.replace(mark, section + "\n\n" + mark)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true",
                    help="report what would change and write nothing")
    args = ap.parse_args()

    planned: dict[Path, str] = {}
    planned[DOCS / "site.css"] = s7.SITE_CSS
    planned[DOCS / "index.html"] = landing_from_published(
        (DOCS / "index.html").read_text(encoding="utf-8"))
    planned[DOCS / "case-studies" / "index.html"] = s7.render_case_index()

    pages = sorted(p for p in DOCS.rglob("*.html") if "talks" not in p.relative_to(DOCS).parts)
    for path in pages:
        if path in planned:
            continue
        text = path.read_text(encoding="utf-8")
        name = str(path.relative_to(DOCS))
        if name == "methods.html":
            text = methods_with_sources(text)
        planned[path] = refresh_shell(text, name)

    changed = 0
    for path, new in planned.items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != new:
            changed += 1
            if not args.check:
                path.write_text(new, encoding="utf-8")
    verb = "would change" if args.check else "written"
    print(f"{len(planned)} files checked (site v{s7.SITE_VERSION}), {changed} {verb}")


if __name__ == "__main__":
    main()
