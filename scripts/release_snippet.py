"""Generate generated/release.md: the latest Burroughs release's own words, for the landing page.

1. Resolve the latest vX.Y.Z tag through the GitHub API (scripts/latest_tag.py),
   unless BURROUGHS_TAG is set.
2. Fetch CHANGELOG.md at that tag from raw.githubusercontent.com.
3. Extract that version's block (`## [X.Y.Z] - DATE`): its contract line, its
   lead paragraphs (everything before the **Known limits** paragraph), and the
   Known limits list.
4. Write them, verbatim apart from relative links made absolute at the tag, to
   generated/release.md, which docs/index.md includes.

5. Check that every hand-written page's version marker names this tag. A page says which release it was written
   against ("Written against `vX.Y.Z`", "As of `vX.Y.Z`", "as of `vX.Y.Z`"), and a new release fails the build
   until each marked page has been re-read and its marker moved. The blog is exempt: its posts are history.

   This replaced a one-off guard keyed to #1122, the limit v0.12.0 lifted, which made the build fail until the
   landing page's prose was re-read. That guard fired exactly once, on v0.12.0, which is the case it was for. The
   marker check generalises it to every release.

Usage: python3 scripts/release_snippet.py [--check]
  --check   do not write; fail if generated/release.md differs from what would be written.
"""

import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import latest_tag  # noqa: E402

REPO = "scttfrdmn/burroughs"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "generated", "release.md")


def fetch(tag):
    url = f"https://raw.githubusercontent.com/{REPO}/{tag}/CHANGELOG.md"
    with urllib.request.urlopen(url, timeout=30) as resp:
        return resp.read().decode("utf-8")


def block(changelog, version):
    head = re.compile(r"^## \[" + re.escape(version) + r"\] - (\d{4}-\d{2}-\d{2})\s*$", re.M)
    m = head.search(changelog)
    if not m:
        sys.exit(f"release_snippet: no '## [{version}] - DATE' heading in CHANGELOG.md")
    rest = changelog[m.end():]
    nxt = re.search(r"^## \[", rest, re.M)
    return m.group(1), rest[: nxt.start()] if nxt else rest


def paragraphs(text):
    """Split into blank-line-separated chunks, keeping each chunk's lines intact."""
    return [p.strip("\n") for p in re.split(r"\n\s*\n", text) if p.strip()]


def absolute_links(md, tag):
    def fix(m):
        target = m.group(2)
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        return f"{m.group(1)}(https://github.com/{REPO}/blob/{tag}/{target.lstrip('./')})"

    return re.sub(r"(\[[^\]]*\])\(([^)\s]+)\)", fix, md)


def extract(text):
    # The lead stops at the first ### subsection.
    lead_text = re.split(r"^### ", text, maxsplit=1, flags=re.M)[0]
    contract, lead, limits_intro, limits = None, [], None, None
    chunks = paragraphs(lead_text)
    i = 0
    while i < len(chunks):
        c = chunks[i]
        if contract is None and re.match(r"^\*Implements contract", c):
            contract = c
        elif c.startswith("**Known limits"):
            # The intro line may carry the list directly beneath it.
            lines = c.split("\n")
            limits_intro = lines[0]
            items = "\n".join(lines[1:]).strip("\n")
            # Gather following list chunks (a list may be split by blank lines). A chunk whose first line is
            # indented is a continuation paragraph of the item above it, and the list goes on after it, so it is
            # kept, with its blank line, which makes it the item's own paragraph. v0.26.0's block was the first
            # with one, and stopping there dropped every limit after it, the gate:compiler section among them.
            j = i + 1
            while j < len(chunks):
                if re.match(r"^\s*[-*] ", chunks[j]):
                    items += "\n" + chunks[j]
                elif re.match(r"^\s+\S", chunks[j]):
                    items += "\n\n" + chunks[j]
                else:
                    break
                j += 1
            limits = items
            return contract, lead, limits_intro, limits
        else:
            lead.append(c)
        i += 1
    sys.exit("release_snippet: no **Known limits** paragraph before the first ### subsection")


LIST_ITEM = re.compile(r"^\s*[-*] ")


def list_break(p):
    """Put a blank line before the first item of each list in a lead paragraph.

    The CHANGELOG writes a list directly under the sentence that introduces it, which CommonMark (and GitHub)
    renders as a list, but Python-Markdown does not: without a blank line before it, the list is read as the
    paragraph's own text, and its items run together inline. v0.12.0's block was the first whose lead carried lists.
    """
    lines = p.split("\n")
    out = []
    in_list = False
    for line in lines:
        item = bool(LIST_ITEM.match(line))
        if item and not in_list and out and out[-1].strip():
            out.append("")
        if item:
            in_list = True
        elif not line.startswith(" "):
            in_list = False
        out.append(line)
    return "\n".join(out)


def render(tag, date, contract, lead, limits_intro, limits):
    src = f"https://github.com/{REPO}/blob/{tag}/CHANGELOG.md"
    out = [
        "<!-- Generated by scripts/release_snippet.py from CHANGELOG.md at "
        f"{tag}. Do not edit; re-run the script. -->",
        "",
        f"## The current release: `{tag}` ({date})",
        "",
        '<div class="bx-release" markdown>',
        "",
    ]
    if contract:
        out += [contract, ""]
    for p in lead:
        out += [list_break(p), ""]
    out += [limits_intro, "", limits, "", "</div>", ""]
    out += [
        f'<p class="bx-generated">Quoted from the <a href="{src}">{tag} block of the engine\'s CHANGELOG.md</a>, '
        "regenerated from the latest release tag on every build. References to sections \"below\" are to that "
        "CHANGELOG block.</p>",
        "",
    ]
    md = absolute_links("\n".join(out), tag)
    # The CHANGELOG is hard-wrapped, so a wrapped line can begin with an issue number ("#1121)."), which
    # Python-Markdown would read as a heading. Escape a line-leading '#' that is not a real heading.
    return re.sub(r"(?m)^(\s*)#(?=[^#\s])", r"\1\\#", md)


MARKER = re.compile(r"(?:Written against|[Aa]s of) `(v\d+\.\d+\.\d+)`")


def stale_markers(tag):
    """Every docs page outside the blog whose version marker names a release other than tag, with its line."""
    found = []
    docs = os.path.join(ROOT, "docs")
    for dirpath, dirnames, filenames in os.walk(docs):
        dirnames[:] = [d for d in dirnames if d != "blog"]
        for name in sorted(filenames):
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    for m in MARKER.finditer(line):
                        if m.group(1) != tag:
                            found.append(f"{os.path.relpath(path, ROOT)}:{n}: {m.group(0)}")
    return found


def main():
    check = "--check" in sys.argv[1:]
    tag = os.environ.get("BURROUGHS_TAG") or latest_tag.latest(REPO)
    date, text = block(fetch(tag), tag.lstrip("v"))
    contract, lead, limits_intro, limits = extract(text)
    stale = stale_markers(tag)
    if stale:
        sys.exit(
            "release_snippet: these pages were written against a different release than " + tag + ". Re-read each, "
            "bring what it says up to " + tag + ", then move its marker:\n  " + "\n  ".join(stale)
        )
    md = render(tag, date, contract, lead, limits_intro, limits)
    if check:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != md:
            sys.exit(f"release_snippet: generated/release.md is stale against {tag}; re-run the script")
        print(f"release_snippet: generated/release.md is current for {tag}")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"release_snippet: wrote generated/release.md from {tag} ({date})")


if __name__ == "__main__":
    main()
