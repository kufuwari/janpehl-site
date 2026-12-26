"""Builds janpehl.de into dist/.

Each file in pages/ is one page: a few "key: value" lines, a line with ---,
then the page's HTML. This script wraps it in templates/base.html, copies
static/ next to it and checks that no placeholder or internal link is broken.

Run:  python3 build.py        (needs only Python 3.9+, no packages)
      python3 build.py --strict   also fails on open [PLACEHOLDER] text (used before deploy)
      python3 build.py --soon     "coming soon" site: start page from pages/_coming-soon.html,
                                  plus Impressum, Datenschutz and 404, no menu
      python3 build.py --staging  test site: password protected, hidden from search engines,
                                  includes pages marked "draft: true"
Look: python3 -m http.server -d dist 8000   then open http://localhost:8000
"""

import re
import shutil
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "pages"
STATIC = ROOT / "static"
TEMPLATE = ROOT / "templates" / "base.html"
DIST = ROOT / "dist"
SITE_URL = "https://janpehl.de"
SOON = "--soon" in sys.argv
STAGING = "--staging" in sys.argv
SOON_PAGES = {"impressum", "datenschutz", "404"}

# Added to .htaccess on the test site. The password file is created once on
# Uberspace with:  htpasswd -c /var/www/virtual/pehloid/staging.htpasswd jan
# (not in ~: Apache may not read the home folder, which gives a 500 after login)
STAGING_HTACCESS = """
# Test site: password and no search engines
AuthType Basic
AuthName "janpehl.de Testseite"
AuthUserFile /var/www/virtual/pehloid/staging.htpasswd
Require valid-user

<IfModule mod_headers.c>
  Header set X-Robots-Tag "noindex, nofollow"
</IfModule>
"""

# Main menu: (key, label, url, subtitle in the phone menu)
NAV = [
    ("start", "Start", "/", "Überblick"),
    ("projekte", "Projekte", "/projekte/", "Was ich gebaut habe"),
    ("lernlog", "Lernlog", "/lernlog/", "Was ich gerade lerne"),
    ("ueber", "Über mich", "/ueber-mich/", "Werdegang"),
    ("kontakt", "Kontakt", "/kontakt/", "Lass uns reden"),
]

LOGO_PATH = (
    "M272.2 48.0 C277.2 171.4 266.0 328.4 240.2 485.9 "
    "L36.0 285.9 C59.4 266.5 115.0 256.6 178.2 252.9"
)


def logo(size: int, stroke: int, dot: int, cls: str) -> str:
    """Inline J logo. Colours come from CSS, so dark mode works by itself."""
    return (
        f'<svg class="{cls}" viewBox="0 30 474 474" width="{size}" height="{size}" aria-hidden="true">'
        f'<path d="{LOGO_PATH}" fill="none" stroke-width="{stroke}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="410.1" cy="414" r="{dot}"/></svg>'
    )


def read_page(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    head, sep, body = text.partition("\n---\n")
    if not sep:
        sys.exit(f"{path.name}: missing '---' line after the page settings")
    meta = {}
    for line in head.splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    for key in ("title", "description"):
        if key not in meta:
            sys.exit(f"{path.name}: missing '{key}:'")
    return meta, body


def out_path(page: Path) -> tuple[Path, str]:
    """pages/index.html -> /, pages/projekte.html -> /projekte/, pages/404.html -> /404.html"""
    stem = page.stem
    if stem == "index":
        return DIST / "index.html", "/"
    if stem == "404":
        return DIST / "404.html", "/404.html"
    return DIST / stem / "index.html", f"/{stem}/"


def nav_html(current: str) -> tuple[str, str, str]:
    if SOON:
        return "", "", ""
    tabs, tiles, label = [], [], "Menü"
    for key, text, url, sub in NAV:
        on = key == current
        if on:
            label = text
        tabs.append(
            f'    <a class="lw-tab" href="{url}"' + (' aria-current="page"' if on else "") + f">{text}</a>"
        )
        tiles.append(
            f'      <a class="lw-tile" href="{url}"' + (' aria-current="true"' if on else "")
            + f"><b>{text}</b><small>{sub}</small></a>"
        )
    return "\n".join(tabs), "\n".join(tiles), label


def render(template: str, values: dict) -> str:
    def swap(m):
        key = m.group(1)
        if key not in values:
            sys.exit(f"template uses {{{{{key}}}}} but build.py does not fill it")
        return values[key]

    return re.sub(r"\{\{(\w+)\}\}", swap, template)


def check_links(built: dict[Path, str]) -> list[str]:
    problems = []
    for path, html in built.items():
        if "{{" in html or "}}" in html:
            problems.append(f"{path.relative_to(DIST)}: leftover {{{{ }}}} placeholder")
        for href in re.findall(r'(?:href|src)="(/[^"#?]*)', html):
            target = DIST / href.lstrip("/")
            if href.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                problems.append(f"{path.relative_to(DIST)}: broken link {href}")
    return problems


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST)

    template = TEMPLATE.read_text(encoding="utf-8")
    built, urls = {}, []
    pages = [p for p in sorted(PAGES.glob("*.html")) if not p.name.startswith("_")]
    if SOON:
        pages = [p for p in pages if p.stem in SOON_PAGES] + [PAGES / "_coming-soon.html"]
    for page in pages:
        meta, body = read_page(page)
        if meta.get("draft") == "true" and not STAGING:
            print("DRAFT ", page.name, "left out (only on the test site)")
            continue
        target, url = out_path(page)
        if page.name == "_coming-soon.html":
            target, url = DIST / "index.html", "/"
        tabs, tiles, label = nav_html(meta.get("nav", ""))
        title = meta["title"]
        html = render(template, {
            "page_title": "jan pehl" if url == "/" else f"{title} · jan pehl",
            "description": escape(meta["description"]),
            "canonical": SITE_URL + url,
            "body_class": (meta.get("class", "") + (" soon" if SOON else "")).strip(),
            "logo": logo(48, 14, 44, "logo"),
            "logo_small": logo(20, 38, 58, "logo"),
            "nav_tabs": tabs,
            "nav_tiles": tiles,
            "current_label": label,
            "content": body.strip(),
        })
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        built[target] = html
        if page.stem != "404":
            urls.append(url)

    if STAGING:
        (DIST / ".htaccess").write_text(
            (DIST / ".htaccess").read_text(encoding="utf-8") + STAGING_HTACCESS, encoding="utf-8")
        (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")

    today = date.today().isoformat()
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
    sitemap.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")

    problems = check_links(built)
    open_items = [p.relative_to(DIST) for p, html in built.items() if 'class="placeholder"' in html]
    for p in open_items:
        print("OPEN  ", p, "still has [PLACEHOLDER] text")
    if open_items and "--strict" in sys.argv:
        problems.append("placeholders must be filled before deploying")
    for p in problems:
        print("ERROR", p)
    if problems:
        sys.exit(1)
    mode = ("coming soon" if SOON else "full") + (", staging" if STAGING else "")
    print(f"Built {len(built)} pages ({mode}) into {DIST.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
