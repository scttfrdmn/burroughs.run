"""MkDocs hook: the blog's index of posts is generated from the posts, so it cannot omit one.

A page that carries the marker line `<!-- posts-index -->` gets it replaced by a table of every post under
`blog/posts/`, in file order: the post's number and title from its first heading, its `date:` (the date of the
events it describes), and its `description:` front matter, which is also the page's meta description.

The index stood as a hand-written table in `blog/index.md` until 2026-12-22. It stopped at post 11 while the
project went on for twelve more releases, and the sidebar listed no posts at all, so nothing a reader could reach
listed every post (#1842). A post with no `description:` fails the build rather than getting a row with a blank
the hook made up, and a page that should carry the marker and does not fails it too.
"""

import datetime
import os
import re

from mkdocs.exceptions import PluginError
from mkdocs.utils.meta import get_data

MARKER = "<!-- posts-index -->"
PAGES_WITH_INDEX = ("blog/index.md", "blog/all-posts.md")
TITLE = re.compile(r"^# (\d+)\. (.+)$", flags=re.M)


def _rows(page, files):
    here = os.path.dirname(page.file.src_uri)
    rows = []
    posts = sorted(
        (f for f in files if f.src_uri.startswith("blog/posts/") and f.src_uri.endswith(".md")),
        key=lambda f: f.src_uri,
    )
    for f in posts:
        with open(f.abs_src_path, encoding="utf-8") as fh:
            body, meta = get_data(fh.read())
        m = TITLE.search(body)
        if m is None:
            raise PluginError(f"{f.src_uri}: a post's first heading must read `# <number>. <title>`")
        description = meta.get("description")
        if not description:
            raise PluginError(f"{f.src_uri}: a post needs `description:` front matter, its row in the index")
        date = meta.get("date")
        if isinstance(date, (datetime.date, datetime.datetime)):
            date = date.strftime("%Y-%m-%d")
        link = os.path.relpath(f.src_uri, here)
        rows.append(f"| {m.group(1)} | [{m.group(2)}]({link}) | {date} | {description} |")
    if not rows:
        raise PluginError("blog/posts/ holds no posts, so the index would be empty")
    return rows


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri not in PAGES_WITH_INDEX:
        return markdown
    if MARKER not in markdown:
        raise PluginError(f"{page.file.src_uri}: the page lists the posts, and needs the marker line {MARKER}")
    table = "\n".join(["| # | Post | Date | What it covers |", "|---|---|---|---|", *_rows(page, files)])
    return markdown.replace(MARKER, table)
