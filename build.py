#!/usr/bin/env python3
"""Builds the static site into ./public.

Pages live in src/pages/*.html. Each starts with a small header block:

    ---
    title: Page title for <title>
    description: Meta description
    path: /services/            (URL the page is served at)
    nav: services               (which nav item to highlight)
    ---
    <section>...</section>

Anywhere in a page, {{key}} is replaced with the value from site.json,
plus a few computed values (year, areas_list, ...). Files in src/static
are copied as-is (with the same {{key}} replacement for text files).
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "public"
TEXT_EXT = {".html", ".css", ".js", ".php", ".txt", ".xml", ".svg", ".htaccess", ".webmanifest"}


def load_site():
    site = json.loads((ROOT / "site.json").read_text())
    site["year"] = str(date.today().year)
    areas = site["service_areas"]
    site["areas_list"] = "".join(
        f'<li><a href="/service-areas/#{slug(a)}">{html.escape(a)}</a></li>' for a in areas
    )
    notes = json.loads((SRC / "areas.json").read_text())
    site["areas_blocks"] = "".join(
        f'<div class="area-block reveal" id="{slug(a)}"><h2>Sod installation in {html.escape(a)}, TX</h2>'
        f'<p>{html.escape(notes.get(a, f"We provide sod installation, lawn replacement and soil prep throughout {a} and nearby communities."))}</p>'
        f'<p><a href="/contact/">Get a free {html.escape(a)} sod quote →</a></p></div>'
        for a in areas
    )
    site["areas_inline"] =", ".join(areas[:-1]) + " and " + areas[-1]
    site["address_line"] = ", ".join(
        p for p in [site.get("street"), f'{site["city"]}, {site["region"]} {site["postal"]}'.strip()] if p
    )
    social = []
    for key, label in (("google_reviews_url", "Google"), ("facebook_url", "Facebook"), ("instagram_url", "Instagram")):
        if site.get(key):
            social.append(f'<a href="{html.escape(site[key])}" rel="noopener" target="_blank">{label}</a>')
    site["social_links"] = " · ".join(social)
    return site


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fill(text, site):
    def repl(m):
        key = m.group(1)
        if key not in site:
            sys.exit(f"Unknown placeholder {{{{{key}}}}}")
        val = site[key]
        return val if isinstance(val, str) else json.dumps(val)
    return re.sub(r"\{\{(\w+)\}\}", repl, text)


def parse_page(path):
    raw = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", raw, re.S)
    if not m:
        sys.exit(f"{path} is missing its --- header block")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, raw[m.end():]


NAV = [
    ("home", "/", "Home"),
    ("services", "/services/", "Services"),
    ("grass", "/grass-types/", "Grass Types"),
    ("pricing", "/pricing/", "Pricing"),
    ("areas", "/service-areas/", "Service Areas"),
    ("faq", "/faq/", "FAQ"),
]


def local_business_schema(site):
    data = {
        "@context": "https://schema.org",
        "@type": "LandscapingBusiness",
        "name": site["business_name"],
        "url": site["domain"] + "/",
        "telephone": site["phone_tel"],
        "email": site["email"],
        "image": site["domain"] + "/assets/img/og-image.png",
        "priceRange": "$$",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": site["city"],
            "addressRegion": site["region"],
            "postalCode": site["postal"],
            "addressCountry": "US",
        },
        "areaServed": [{"@type": "City", "name": f"{a}, TX"} for a in site["service_areas"]],
        "openingHours": site["hours_schema"],
    }
    if site.get("street"):
        data["address"]["streetAddress"] = site["street"]
    same = [site[k] for k in ("google_reviews_url", "facebook_url", "instagram_url") if site.get(k)]
    if same:
        data["sameAs"] = same
    return json.dumps(data, ensure_ascii=False)


def render(meta, body, site, layout):
    nav_html = "".join(
        f'<li><a href="{href}"{" aria-current=page" if meta.get("nav") == key else ""}>{label}</a></li>'
        for key, href, label in NAV
    )
    path = meta.get("path", "/")
    extra_schema = ""
    if meta.get("schema") == "faq":
        qa = re.findall(r'<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', body, re.S)
        faq = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": re.sub("<[^>]+>", "", q).strip(),
                    "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s+", " ", re.sub("<[^>]+>", "", a)).strip()},
                }
                for q, a in qa
            ],
        }
        extra_schema = f'<script type="application/ld+json">{fill(json.dumps(faq, ensure_ascii=False), site)}</script>'
    page = layout
    page = page.replace("%%TITLE%%", html.escape(fill(meta["title"], site)))
    page = page.replace("%%DESCRIPTION%%", html.escape(fill(meta["description"], site)))
    page = page.replace("%%CANONICAL%%", site["domain"] + path)
    page = page.replace("%%NAV%%", nav_html)
    page = page.replace("%%SCHEMA%%", f'<script type="application/ld+json">{local_business_schema(site)}</script>{extra_schema}')
    page = page.replace("%%ROBOTS%%", meta.get("robots", "index,follow"))
    page = page.replace("%%BODY%%", body)
    return fill(page, site)


def main():
    site = load_site()
    if OUT.exists():
        shutil.rmtree(OUT)
    # static files
    for f in (SRC / "static").rglob("*"):
        if f.is_dir():
            continue
        dest = OUT / f.relative_to(SRC / "static")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix in TEXT_EXT or f.name in TEXT_EXT:
            dest.write_text(fill(f.read_text(), site))
        else:
            shutil.copy2(f, dest)
    layout = (SRC / "layout.html").read_text()
    urls = []
    for p in sorted((SRC / "pages").glob("*.html")):
        meta, body = parse_page(p)
        path = meta.get("path", "/")
        if path.endswith("/"):
            dest = OUT / path.lstrip("/") / "index.html"
        else:
            dest = OUT / path.lstrip("/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(meta, body, site, layout))
        if meta.get("sitemap", "yes") != "no":
            urls.append(path)
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    today = date.today().isoformat()
    for u in urls:
        sitemap.append(f"  <url><loc>{site['domain']}{u}</loc><lastmod>{today}</lastmod></url>")
    sitemap.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sitemap) + "\n")
    print(f"Built {len(urls)} pages into {OUT}")


if __name__ == "__main__":
    main()
