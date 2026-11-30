"""Build the work-samples site: _src/**/*.md -> <path>/index.html.

Run from the repo root with a Python that has `markdown` and `pymdown-extensions`:
    python _src/build.py
"""
import html
import os
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "Guy Sphatt · Work samples"

SECTIONS = [("", "Home"), ("technical-writing", "Technical writing"),
            ("case-studies", "Case studies"), ("ads", "Ads"),
            ("thumbnails", "Thumbnails"), ("projects", "Projects")]

DOC_SETS = {
    "technical-writing/gpu-rendering": ["index.md", "cli-reference.md", "troubleshooting.md"],
    "technical-writing/lumen": ["index.md", "getting-started.md", "api-reference.md", "events.md"],
}

DESCRIPTIONS = {
    "index.md": "Work samples by Guy Sphatt: technical writing, product design case studies, and ad creative.",
    "technical-writing/index.md": "Developer documentation samples: getting-started guides, CLI and API references, and troubleshooting.",
    "case-studies/index.md": "Product design case studies by Guy Sphatt.",
    "ads/index.md": "Ad creative and launch films by Guy Sphatt.",
    "projects/index.md": "Open-source projects by Guy Sphatt on GitHub: an inbound lead router, an LLM eval harness and a Remotion ad-variant generator.",
    "thumbnails/index.md": "YouTube thumbnails and Shorts covers designed by Guy Sphatt for a documentary series, with his design process.",
}


def out_dir(rel: str) -> str:
    """'a/b/index.md' -> 'a/b', 'a/b/page.md' -> 'a/b/page', 'index.md' -> ''."""
    p = Path(rel)
    d = p.parent.as_posix() if p.name == "index.md" else (p.parent / p.stem).as_posix()
    return "" if d == "." else d


def rel_url(from_dir: str, to_dir: str) -> str:
    r = os.path.relpath(to_dir or ".", from_dir or ".").replace("\\", "/")
    return "./" if r == "." else r + "/"


def title_of(md: str) -> str:
    m = re.search(r"^# (.+)$", md, re.M)
    return m.group(1).strip() if m else SITE


def first_para(md: str) -> str:
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if b and not b.startswith(("#", "!!!", "|", "<", "`", "-")):
            return re.sub(r"[`*\[\]]|\(.*?\)", "", b)[:200]
    return SITE


def build_page(src: Path):
    rel = src.relative_to(SRC).as_posix()
    here = out_dir(rel)
    text = src.read_text(encoding="utf-8")

    def fix_link(m):
        target, anchor = m.group(2), m.group(3) or ""
        dest = (Path(rel).parent / target).as_posix()
        dest = os.path.normpath(dest).replace("\\", "/")
        return f"{m.group(1)}({rel_url(here, out_dir(dest))}{anchor})"

    text = re.sub(r"(\]\s*)\(([\w./-]+\.md)(#[\w-]+)?\)", fix_link, text)
    md = markdown.Markdown(extensions=[
        "tables", "admonition", "attr_list", "md_in_html", "def_list",
        "toc", "pymdownx.superfences"],
        extension_configs={"toc": {"permalink": "#", "permalink_title": "Link to this section"}})
    body = md.convert(text)
    title = title_of(text)
    desc = DESCRIPTIONS.get(rel) or first_para(text)

    root = rel_url(here, "")
    section = here.split("/")[0] if here else ""
    nav = "".join(
        f'<a href="{rel_url(here, s)}"{" aria-current=page" if s == section else ""}>{n}</a>'
        for s, n in SECTIONS)

    crumbs = ""
    parts = here.split("/") if here else []
    if parts:
        trail = [f'<a href="{root}">Home</a>']
        names = {"technical-writing": "Technical writing", "case-studies": "Case studies", "ads": "Ads", "thumbnails": "Thumbnails", "projects": "Projects",
                 "gpu-rendering": "GPU rendering", "lumen": "Lumen"}
        for i, p in enumerate(parts[:-1]):
            trail.append(f'<a href="{rel_url(here, "/".join(parts[:i+1]))}">{names.get(p, p)}</a>')
        crumbs = '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(trail) + "</nav>"

    setnav = ""
    for set_dir, pages in DOC_SETS.items():
        if rel.startswith(set_dir + "/"):
            items = []
            for pg in pages:
                prel = f"{set_dir}/{pg}"
                ptitle = title_of((SRC / prel).read_text(encoding="utf-8"))
                cur = ' aria-current="page"' if prel == rel else ""
                items.append(f'<li><a href="{rel_url(here, out_dir(prel))}"{cur}>{html.escape(ptitle)}</a></li>')
            setnav = '<nav class="setnav" aria-label="Pages in this set"><ol>' + "".join(items) + "</ol></nav>"

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {SITE}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{root}assets/style.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{root}">Guy Sphatt <span>Work samples</span></a>
<nav class="main" aria-label="Main">{nav}</nav>
</div></header>
<main class="wrap">
{crumbs}
{setnav}
<article>
{body}
</article>
</main>
<footer class="foot"><div class="wrap">
<span>Guy Sphatt</span>
<a href="https://objectbloom.com">objectbloom.com</a>
<a href="https://www.linkedin.com/in/guysphatt">LinkedIn</a>
</div></footer>
</body>
</html>
"""
    dest = ROOT / here / "index.html" if here else ROOT / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8", newline="\n")
    print("built", dest.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    for f in sorted(SRC.rglob("*.md")):
        build_page(f)
