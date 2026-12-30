#!/usr/bin/env python3
"""Apply the shared site chrome and generated blocks to every page, then rebuild the sitemap.

    python3 tools/build_site.py          # rewrite pages + sitemap.xml
    python3 tools/build_site.py --check  # only validate, change nothing

What it does, for every *.html page outside tools/, assets/ and screenshots/:
  * replaces the block between <!-- SITE HEADER --> and <!-- /SITE HEADER -->
    with the shared header and nav (built from tools/site.json);
  * replaces the block between <!-- SITE FOOTER --> and <!-- /SITE FOOTER -->
    with the shared footer, keeping the page's own <div class="disclosure"> text;
  * builds the annual Christmas feature and area links from "christmas_season";
  * fills any <!-- GENERATED:name --> ... <!-- /GENERATED:name --> block
    (area-cards, area-options, area-links, guide-cards, photo-credits);
  * builds Amazon product boxes, contents links and footer disclosures on the
    guides configured under "amazon_associates" in tools/site.json;
  * fills the AFFILIATE CTA SLOT on area pages whose "region" matches an
    approved partner in tools/site.json (for example GRIDCO in the North East);
  * updates the affiliate disclosure paragraph when a live referral link is
    present, and keeps the "no live affiliate links on this page" wording off
    those pages;
  * validates JSON-LD, canonical URLs, local links/images, AFFILIATE CTA SLOT
    comments, and that partner codes and URLs only appear on pages in that
    partner's coverage area, and fails loudly if something is wrong;
  * inserts the Cloudflare Web Analytics beacon just before </body> on every
    page (idempotent: existing copies are replaced so a second run does not
    duplicate it);
  * regenerates sitemap.xml via tools/build_sitemap.py.

To add a page: copy tools/templates/area-page.html or guide-page.html, add an
entry to "areas" or "guides" in tools/site.json (area pages need a "region"),
then run this script. The build fills a matching partner CTA; do not add one
by hand, and never use a partner outside its coverage area.
"""
from __future__ import annotations

import datetime as dt
import html
from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "tools", "screenshots", "assets", "node_modules"}
SITE = json.loads((ROOT / "tools" / "site.json").read_text(encoding="utf-8"))
FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">'
CF_BEACON = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"bc46d42629ba4a1cb759eea7d9f68816\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)
CF_BEACON_RE = re.compile(
    r"[ \t]*<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->[ \t]*\n?",
    re.S,
)

DEFAULT_DISCLOSURE = """
        <p>This site is not affiliated with the Environment Agency, Defra, any council or any waste company. Listings are a starting point, not a recommendation or guarantee. Always check a carrier yourself on the official register before you hire them. Registrations can expire or change.</p>
        <p><strong>Affiliate disclosure.</strong> Some links on this site may be affiliate or referral links. If we earn a commission, it should not change the price you pay. We mark those links clearly.</p>
      """

AFFILIATE_DISCLOSURE_RE = re.compile(r'<p><strong>Affiliate disclosure\.</strong>.*?</p>', re.S)
AFFILIATE_BLOCK_RE = re.compile(
    r'(<!-- AFFILIATE CTA SLOT:.*?-->)(\s*)(<aside class="cta-(?:placeholder|offer)"[^>]*>.*?</aside>)',
    re.S,
)
PARTNER_REQUIRED = (
    "id", "name", "status", "coverage", "coverage_label", "coverage_detail",
    "referral_code", "customer_url", "cta_heading", "cta_button",
)

BRAND_SVG = """<svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
  <rect width="64" height="64" rx="16" fill="#17694b"/>
  <path d="M12 26h40l-5 22H17z" fill="#f5b82e"/>
  <path d="M22 35l7 7 13-14" fill="none" stroke="#0f4a35" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def icon(name: str, prefix: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="{prefix}assets/icons.svg#{name}"/></svg>'


def picture(slug: str | None, prefix: str, sizes: str, eager: bool = False, cls: str = "") -> str:
    """<picture> markup for an image in tools/site.json "images" (WebP srcset + JPEG fallback)."""
    if not slug:
        return ""
    im = SITE["images"][slug]
    widths = im["widths"]
    small = widths[0]
    rw, rh = (int(x) for x in im.get("ratio", "3:2").split(":"))
    srcset = ", ".join(f"{prefix}assets/img/{slug}-{w}.webp {w}w" for w in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    h = round(small * rh / rw)
    c = f' class="{cls}"' if cls else ""
    return (f'<picture{c}><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="{prefix}assets/img/{slug}-{small}.jpg" width="{small}" height="{h}" alt="{esc(im["alt"])}" {load} decoding="async"></picture>')


def credit(slug: str, prefix: str) -> str:
    im = SITE["images"][slug]
    return (f'Photo: <a href="{esc(im["source_url"])}">{esc(im["author"])}</a>, '
            f'<a href="{esc(im["licence_url"])}">{esc(im["licence"])}</a>, via {esc(im["source_name"])} ({esc(im["changes"])}). '
            f'<a href="{prefix}credits.html">All photo credits</a>')


def header(prefix: str, current: str) -> str:
    def link(path: str, label: str, cls: str = "") -> str:
        cur = ' aria-current="page"' if path == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'<a{c} href="{prefix}{path}"{cur}>{esc(label)}</a>'
    areas = "\n".join(f"              <li>{link(a['path'], a['name'])}</li>" for a in SITE["areas"])
    guides = "\n".join(f"              <li>{link(g['path'], g['name'])}</li>" for g in SITE["guides"] if g["path"] != "guides/check-a-waste-carrier.html")
    return f"""<!-- SITE HEADER: generated by tools/build_site.py from tools/site.json. Do not edit by hand. -->
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{prefix}index.html">
        {BRAND_SVG}
        <span class="brand-text">
          <strong>{esc(SITE['site_name'])}</strong>
          <span>Licensed skip &amp; rubbish removal</span>
        </span>
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">{icon('i-list', prefix)} Menu</button>
      <nav class="site-nav" id="site-nav" aria-label="Main">
        <ul class="nav-list">
          <li>{link('index.html', 'Home')}</li>
          <li>
            <details class="nav-group">
              <summary>Find a firm</summary>
              <ul>
{areas}
              </ul>
            </details>
          </li>
          <li>
            <details class="nav-group">
              <summary>Guides</summary>
              <ul>
{guides}
              </ul>
            </details>
          </li>
          <li>{link('guides/check-a-waste-carrier.html', 'Check a licence', 'nav-cta')}</li>
        </ul>
      </nav>
    </div>
  </header>
  <!-- /SITE HEADER -->"""


def footer(prefix: str, disclosure: str) -> str:
    areas = "\n".join(f'            <li><a href="{prefix}{a["path"]}">Skip hire in {esc(a["card_title"])}</a></li>' for a in SITE["areas"])
    guides = "\n".join(f'            <li><a href="{prefix}{g["path"]}">{esc(g["card_title"])}</a></li>' for g in SITE["guides"])
    return f"""<!-- SITE FOOTER: generated by tools/build_site.py. Page-specific text lives in the disclosure div and is kept. -->
  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          {BRAND_SVG}
          <h2>{esc(SITE['site_name'])}</h2>
          <p>An independent, unofficial directory to help householders in England find licensed skip hire, skip bags and junk removal, and check a waste carrier before they hire one.</p>
        </div>
        <div>
          <h2>Find a firm</h2>
          <ul>
{areas}
          </ul>
        </div>
        <div>
          <h2>Guides</h2>
          <ul>
{guides}
          </ul>
        </div>
        <div>
          <h2>Official registers</h2>
          <ul>
            <li><a href="https://environment.data.gov.uk/public-register/view/search-waste-carriers-brokers">England: Environment Agency register</a></li>
            <li><a href="https://www.gov.uk/dispose-household-waste">Dispose of household waste (GOV.UK)</a></li>
            <li><a href="https://www.gov.uk/government/publications/waste-duty-of-care-code-of-practice/waste-duty-of-care-code-of-practice">Waste duty of care: code of practice</a></li>
            <li><a href="{prefix}credits.html">Photo credits</a></li>
          </ul>
        </div>
      </div>
      <div class="disclosure">{disclosure}</div>
    </div>
  </footer>
  <!-- /SITE FOOTER -->"""


def area_cards(prefix: str) -> str:
    out = []
    for a in SITE["areas"]:
        pic = picture(a.get("image"), prefix, "(min-width: 56rem) 22rem, (min-width: 36rem) 45vw, 92vw")
        photo = f'<div class="card-photo">{pic}</div>' if pic else f'<div class="card-photo card-photo-blank">{icon("i-pin", prefix)}</div>'
        out.append(f"""          <article class="card">
            {photo}
            <p class="card-meta">{icon('i-pin', prefix)} {esc(a.get('postcodes', ''))}</p>
            <h3>{esc(a['card_title'])}</h3>
            <p>{esc(a['blurb'])}</p>
            <a class="card-link" href="{prefix}{a['path']}">See licensed firms {icon('i-arrow', prefix)}</a>
          </article>""")
    return "\n" + "\n".join(out) + "\n          "


def guide_cards(prefix: str) -> str:
    out = []
    for g in SITE["guides"]:
        out.append(f"""          <article class="card">
            <span class="icon-bubble">{icon(g.get('icon', 'i-book'), prefix)}</span>
            <h3>{esc(g['card_title'])}</h3>
            <p>{esc(g['blurb'])}</p>
            <a class="card-link" href="{prefix}{g['path']}">Read the guide {icon('i-arrow', prefix)}</a>
          </article>""")
    return "\n" + "\n".join(out) + "\n          "


def area_options(prefix: str) -> str:
    opts = "\n".join(f'              <option value="{prefix}{a["path"]}">{esc(a["name"])} ({esc(a.get("postcodes", ""))})</option>' for a in SITE["areas"])
    return "\n" + opts + "\n              "


def area_links(prefix: str) -> str:
    return "\n" + "\n".join(f'            <li><a class="chip" href="{prefix}{a["path"]}">{esc(a["name"])}</a></li>' for a in SITE["areas"]) + "\n          "


def photo_credits(prefix: str) -> str:
    rows = []
    for slug, im in SITE["images"].items():
        rows.append(f"""            <li class="credit-item">{picture(slug, prefix, '8rem')}
              <div><strong>{esc(im['alt'])}</strong><br>
              By <a href="{esc(im['source_url'])}">{esc(im['author'])}</a>, licensed under <a href="{esc(im['licence_url'])}">{esc(im['licence'])}</a>, via {esc(im['source_name'])}. Changes: {esc(im['changes'])}.</div></li>""")
    return "\n" + "\n".join(rows) + "\n          "


GENERATORS = {
    "area-cards": area_cards,
    "guide-cards": guide_cards,
    "area-options": area_options,
    "area-links": area_links,
    "photo-credits": photo_credits,
}


def iter_pages() -> list[Path]:
    pages = []
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        pages.append(rel)
    return sorted(pages)


def london_today() -> dt.date:
    return dt.datetime.now(ZoneInfo("Europe/London")).date()


def christmas_in_season(today: dt.date | None = None) -> bool:
    """Annual, inclusive window in Europe/London, with optional manual override."""
    cfg = SITE.get("christmas_season") or {}
    if not cfg:
        return False
    mode = cfg.get("mode", "auto")
    if mode not in ("auto", "on", "off"):
        raise ValueError('tools/site.json: christmas_season.mode must be "auto", "on" or "off"')
    start, end = cfg.get("start", "12-20"), cfg.get("end", "01-15")
    for value in (start, end):
        if not re.fullmatch(r"\d{2}-\d{2}", value):
            raise ValueError(f"tools/site.json: invalid Christmas season date {value!r}; use MM-DD")
        dt.date.fromisoformat("2024-" + value)  # leap year permits 02-29
    if mode == "on":
        return True
    if mode == "off":
        return False
    day = (today or london_today()).strftime("%m-%d")
    if start <= end:
        return start <= day <= end
    return day >= start or day <= end


XMAS_BLOCK_RE = re.compile(
    r"^[ \t]*<!-- GENERATED:christmas-(home|area) -->.*?<!-- /GENERATED:christmas-\1 -->[ \t]*\n?"
    r"|<!-- GENERATED:christmas-(home|area) -->.*?<!-- /GENERATED:christmas-\2 -->",
    re.S | re.M,
)


def insert_christmas_block(text: str, pos: int, name: str, content: str, indent: str) -> str:
    line_start = text.rfind("\n", 0, pos) + 1
    if not text[line_start:pos].strip():
        pos = line_start
    inner = f"{indent}  {content}\n" if content else ""
    block = (f"{indent}<!-- GENERATED:christmas-{name} -->\n"
             f"{inner}{indent}<!-- /GENERATED:christmas-{name} -->\n")
    return text[:pos] + block + text[pos:]


def first_uncommented(pattern: str, text: str, start: int = 0, end: int | None = None):
    comments = [m.span() for m in re.finditer(r"<!--.*?-->", text, re.S)]
    for m in re.finditer(pattern, text, re.S):
        if m.start() < start or (end is not None and m.start() >= end):
            continue
        if not any(a <= m.start() < b for a, b in comments):
            return m
    return None


def fill_christmas(rel: Path, text: str, prefix: str) -> str:
    """Generate seasonal links for the home page and every area page, including new ones."""
    cfg = SITE.get("christmas_season") or {}
    current = rel.as_posix()
    area = area_by_path(current)
    is_home = current == "index.html"
    is_area = area is not None or rel.parts[0] == "areas"
    text = XMAS_BLOCK_RE.sub("", text)
    if not cfg or not (is_home or is_area):
        return text
    target = cfg.get("path", "guides/christmas-trees-and-festive-waste.html")
    if not any(g["path"] == target for g in SITE.get("guides", [])):
        return text
    href = esc(prefix + target)
    active = christmas_in_season()

    if is_home:
        content = ""
        if active:
            content = (
                '<section class="seasonal-home" aria-label="Christmas tree recycling">\n'
                '      <div class="wrap">\n'
                '        <div class="seasonal-home-inner">\n'
                f'          <span class="icon-bubble">{icon("i-recycle", prefix)}</span>\n'
                '          <div class="seasonal-home-text">\n'
                '            <p class="seasonal-home-title">Getting rid of your Christmas tree?</p>\n'
                '            <p>See council collections, drop-off points and tip rules, plus how to recycle the rest of your festive waste.</p>\n'
                '          </div>\n'
                f'          <a class="btn btn-primary" href="{href}">Christmas tree disposal guide {icon("i-arrow", prefix)}</a>\n'
                '        </div>\n'
                '      </div>\n'
                '    </section>'
            )
        hero = text.find('<section class="hero"')
        if hero == -1:
            raise ValueError("index.html: cannot find home hero for Christmas feature")
        end = text.index("</section>", hero) + len("</section>")
        following = text.find("<section", end)
        pos = following if following != -1 else text.index("</main>")
        return insert_christmas_block(text, pos, "home", content, "    ")

    sources = first_uncommented(r'<details class="sources-box"[^>]*>', text)
    main_end = text.find("</main>")
    if active:
        info = cfg.get("area_links", {}).get(current)
        if info:
            link = f'<a href="{href}#local-trees">{esc(info["anchor"])}</a>'
            sentence = f'{esc(info.get("lead", "Getting rid of your Christmas tree?"))} See {link}.'
        else:
            link = f'<a href="{href}">how to dispose of your Christmas tree and festive waste</a>'
            sentence = f"Getting rid of your Christmas tree? Read {link}."
        content = f'<p class="seasonal-area">{icon("i-recycle", prefix)} <span>{sentence}</span></p>'
        start = text.find("<main")
        first = first_uncommented(r'<section class="block"(?:\s|>)', text, start, main_end) if start != -1 else None
        if first:
            pos = first.start()
        elif sources:
            pos = sources.start()
        else:
            pos = main_end
    else:
        content = (f'<p class="seasonal-area seasonal-area-quiet"><strong>Related guide:</strong> '
                   f'<a href="{href}">Christmas trees and festive waste: how to recycle them</a></p>')
        pos = sources.start() if sources else main_end
    if pos == -1:
        raise ValueError(f"{rel}: cannot place Christmas guide link")
    return insert_christmas_block(text, pos, "area", content, "      ")


def approved_partners() -> list[dict]:
    return [p for p in SITE.get("partners", []) if p.get("status") == "approved"]


def area_by_path(path: str) -> dict | None:
    for a in SITE.get("areas", []):
        if a["path"] == path:
            return a
    return None


def partners_for_page(rel: Path) -> list[dict]:
    """Approved partners whose coverage includes this area page's region. None on home or guides."""
    area = area_by_path(rel.as_posix())
    if not area:
        return []
    region = area.get("region")
    return [p for p in approved_partners() if region in p.get("coverage", [])]


def default_placeholder(rel: Path) -> str:
    area = area_by_path(rel.as_posix())
    if area:
        place = area.get("card_title") or area.get("name") or "this area"
        return (f'<aside class="cta-placeholder">\n'
                f'<p>A {html.escape(place)} quote or referral block may be added here later. '
                f'This slot has no affiliate link yet.</p>\n'
                f'</aside>')
    return ('<aside class="cta-placeholder">\n'
            '<p>A quote or booking block may be added here later. This slot has no affiliate link yet.</p>\n'
            '</aside>')


def partner_cta(partner: dict, prefix: str) -> str:
    name = esc(partner["name"])
    code = esc(partner["referral_code"])
    url = esc(partner["customer_url"])
    heading = esc(partner["cta_heading"])
    button = esc(partner["cta_button"])
    label = esc(partner["coverage_label"])
    detail = esc(partner["coverage_detail"])
    terms = partner.get("terms_url")
    terms_bit = f' <a href="{esc(terms)}">Referral terms</a>.' if terms else ""
    return (
        f'<aside class="cta-offer" data-partner="{esc(partner["id"])}">\n'
        f'  <p class="cta-offer-title">{icon("i-truck", prefix)} {heading}</p>\n'
        f'  <p>{name} arranges skip hire and rubbish clearance in {label}, including {detail}. '
        f'Mention code <strong>{code}</strong> when you contact them, so they know you found them here.</p>\n'
        f'  <p class="btn-row"><a class="btn btn-primary" href="{url}" rel="sponsored noopener">{button}</a></p>\n'
        f'  <p class="fine">This is a referral link. If you book and mention that code, we may earn a small fee. '
        f'It should not change the price you pay.{terms_bit}</p>\n'
        f'</aside>'
    )


def fill_affiliate_slot(rel: Path, text: str, prefix: str) -> str:
    partners = partners_for_page(rel)
    if partners:
        cta = "\n".join(partner_cta(p, prefix) for p in partners)
        def repl(m, cta=cta):
            return m.group(1) + "\n        " + cta
        new, n = AFFILIATE_BLOCK_RE.subn(repl, text, count=1)
        return new if n else text
    def restore(m):
        aside = m.group(3)
        if 'class="cta-offer"' in aside or "data-partner=" in aside:
            return m.group(1) + m.group(2) + default_placeholder(rel)
        return m.group(0)
    return AFFILIATE_BLOCK_RE.sub(restore, text, count=1)


def affiliate_disclosure_html(rel: Path) -> str:
    partners = partners_for_page(rel)
    extra = ""
    if partners:
        names = " and ".join(p["name"] for p in partners)
        extra = f" The {html.escape(names)} link on this page is a referral link."
    return (
        "<p><strong>Affiliate disclosure.</strong> Some links on this site may be "
        "affiliate or referral links. If we earn a commission, it should not change "
        f"the price you pay. We mark those links clearly.{extra}</p>"
    )


def refresh_disclosure(rel: Path, disclosure: str) -> str:
    block = affiliate_disclosure_html(rel)
    if AFFILIATE_DISCLOSURE_RE.search(disclosure):
        return AFFILIATE_DISCLOSURE_RE.sub(block, disclosure, count=1)
    # credits.html and any short footer: add the paragraph before the copyright line if possible
    m = re.search(r'(<p>©)', disclosure)
    if m:
        return disclosure[:m.start()] + block + "\n        " + disclosure[m.start():]
    return disclosure.rstrip() + "\n        " + block + "\n      "


def partner_appears_on_page(partner: dict, text: str) -> bool:
    needles = [
        partner.get("referral_code"),
        partner.get("customer_url"),
        partner.get("referral_url"),
        partner.get("referral_url_fallback"),
        partner.get("terms_url"),
        f'data-partner="{partner["id"]}"' if partner.get("id") else None,
    ]
    for url in (partner.get("customer_url"), partner.get("referral_url"), partner.get("referral_url_fallback")):
        if url and "://" in url:
            needles.append(url.split("://", 1)[1].split("/")[0])
    return any(n and n in text for n in needles)



def ensure_cf_beacon(text: str) -> str:
    """Place exactly one Cloudflare Web Analytics beacon just before </body>."""
    text = CF_BEACON_RE.sub("", text)
    new, n = re.subn(r"</body>", CF_BEACON + "\n</body>", text, count=1, flags=re.I)
    return new if n else text


class SectionFinder(HTMLParser):
    """Find the end of a top-level named section, allowing nested sections."""

    def __init__(self, text: str, section_id: str):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.section_id = section_id
        self.depth = 0
        self.end = None
        self.lines = [0]
        for m in re.finditer("\n", text):
            self.lines.append(m.end())

    def handle_starttag(self, tag, attrs):
        if tag != "section" or self.end is not None:
            return
        if self.depth:
            self.depth += 1
        elif dict(attrs).get("id") == self.section_id:
            self.depth = 1

    def handle_endtag(self, tag):
        if tag == "section" and self.depth and self.end is None:
            self.depth -= 1
            if not self.depth:
                line, col = self.getpos()
                self.end = self.lines[line - 1] + col + len("</section>")


AMAZON_BLOCK_RE = re.compile(r"<!-- AMAZON PRODUCTS -->.*?<!-- /AMAZON PRODUCTS -->", re.S)
AMAZON_TOC_RE = re.compile(r'<li data-amazon-products="toc">.*?</li>', re.S)
AMAZON_FOOTER_RE = re.compile(r'<p data-amazon-products="disclosure">.*?</p>', re.S)


def amazon_config() -> dict:
    return SITE.get("amazon_associates") or {}


def render_amazon_box(rel: Path, cfg: dict, guide: dict) -> str:
    tag = cfg.get("tag", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]+-21", tag) or "YOUR" in tag.upper():
        raise ValueError("tools/site.json: amazon_associates.tag must be a real UK Amazon tracking ID")
    prefix = "../" * (len(rel.parts) - 1)
    items = guide.get("products", [])
    if not 3 <= len(items) <= 5:
        raise ValueError(f"{rel}: Amazon product box must contain 3 to 5 products")
    icons = cfg["icons"]
    cards = []
    for item in items:
        asin = item["asin"]
        if not re.fullmatch(r"[A-Z0-9]{10}", asin):
            raise ValueError(f"{rel}: invalid Amazon ASIN {asin!r}")
        product = cfg["products"][asin]
        name = esc(product["name"])
        url = esc(f"https://www.amazon.co.uk/dp/{asin}?tag={tag}")
        cards.append(
            '<li class="pb-product">\n'
            f'<div class="pb-icon">{icons[product["icon"]]}</div>\n'
            f'<div class="pb-copy"><h3>{name}</h3><p>{esc(item["why"])}</p></div>\n'
            f'<a class="pb-button" href="{url}" rel="sponsored nofollow noopener" target="_blank" '
            f'aria-label="Check price on Amazon for {name} (opens in a new tab)">'
            'Check price on Amazon <span aria-hidden="true">↗</span></a>\n'
            '</li>'
        )
    return (
        '<!-- AMAZON PRODUCTS -->\n'
        '<section class="pb-box" id="what-youll-need" aria-labelledby="pb-title">\n'
        '<div class="pb-top"><p class="pb-ad">Affiliate links <span>#ad</span></p>'
        f'<p class="pb-season">{icons["spring"]} Spring clear-out</p></div>\n'
        '<h2 id="pb-title">What you’ll need</h2>\n'
        f'<p class="pb-intro">{esc(guide["intro"])} You don’t need to buy anything to use this guide; reuse what you already have.</p>\n'
        f'<ul class="pb-grid pb-count-{len(cards)}">' + "".join(cards) + '</ul>\n'
        f'<div class="pb-safety"><p>{esc(guide["note"])}</p>'
        '<p><strong>Safety first:</strong> an FFP3 mask does not make it safe to remove asbestos yourself. '
        'If you suspect asbestos, stop work and leave it alone; asbestos needs licensed professionals. '
        f'<a href="{prefix}guides/asbestos.html">Read our asbestos guide</a>.</p></div>\n'
        '</section>\n'
        '<p class="pb-disclosure"><strong>As an Amazon Associate I earn from qualifying purchases.</strong> '
        'If you buy through these links, we may earn a commission.</p>\n'
        '<!-- /AMAZON PRODUCTS -->'
    )


def fill_amazon_products(rel: Path, text: str) -> str:
    cfg = amazon_config()
    guide = cfg.get("guides", {}).get(rel.as_posix())
    text = AMAZON_TOC_RE.sub("", text)
    text = AMAZON_FOOTER_RE.sub("", text)
    existing = list(AMAZON_BLOCK_RE.finditer(text))
    if len(existing) > 1:
        raise ValueError(f"{rel}: more than one Amazon product box")

    if not guide:
        return AMAZON_BLOCK_RE.sub("", text)

    block = render_amazon_box(rel, cfg, guide)
    if existing:
        text = AMAZON_BLOCK_RE.sub(lambda _: block, text, count=1)
    else:
        parser = SectionFinder(text, guide["insert_after_section"])
        parser.feed(text)
        if parser.end is None:
            raise ValueError(f'{rel}: Amazon product box anchor section not found: {guide["insert_after_section"]}')
        text = text[:parser.end] + block + text[parser.end:]

    def add_toc(m):
        nav = m.group(0)
        anchor = guide["insert_after_section"]
        link = '<li data-amazon-products="toc"><a class="chip" href="#what-youll-need">What you’ll need</a></li>'
        found = re.search(r'<li><a\b[^>]*href="#' + re.escape(anchor) + r'"[^>]*>.*?</a></li>', nav, re.S)
        if found:
            return nav[:found.end()] + link + nav[found.end():]
        # If the anchor section has no contents entry, insert before the next listed section.
        position = text.find('<!-- AMAZON PRODUCTS -->')
        for li in re.finditer(r'<li><a\b[^>]*href="#([^"]+)"[^>]*>.*?</a></li>', nav, re.S):
            target = text.find('id="' + li.group(1) + '"')
            if target > position:
                return nav[:li.start()] + link + nav[li.start():]
        return nav.replace("</ul>", link + "</ul>", 1)

    text = re.sub(r'<nav\b[^>]*class="toc"[^>]*>.*?</nav>', add_toc, text, count=1, flags=re.S)
    disclosure = (
        '<p data-amazon-products="disclosure"><strong>Amazon affiliate links.</strong> '
        'As an Amazon Associate I earn from qualifying purchases.</p>'
    )
    m = AFFILIATE_DISCLOSURE_RE.search(text)
    if not m:
        raise ValueError(f"{rel}: footer affiliate disclosure not found")
    text = text[:m.end()] + disclosure + text[m.end():]
    return text



def process(rel: Path, text: str) -> str:
    prefix = "../" * (len(rel.parts) - 1)
    current = rel.as_posix()
    text = fill_affiliate_slot(rel, text, prefix)
    # Disclosure (page-specific) from the existing footer, with the affiliate paragraph refreshed
    m = re.search(r'<div class="disclosure">(.*?)</div>', text, re.S)
    disclosure = refresh_disclosure(rel, m.group(1) if m else DEFAULT_DISCLOSURE)
    # Header
    hdr = header(prefix, current)
    if "<!-- SITE HEADER" in text:
        text = re.sub(r"<!-- SITE HEADER.*?<!-- /SITE HEADER -->", lambda _: hdr, text, count=1, flags=re.S)
    else:
        text = re.sub(r'<header class="site-header">.*?</header>', lambda _: hdr, text, count=1, flags=re.S)
    ftr = footer(prefix, disclosure)
    if "<!-- SITE FOOTER" in text:
        text = re.sub(r"<!-- SITE FOOTER.*?<!-- /SITE FOOTER -->", lambda _: ftr, text, count=1, flags=re.S)
    else:
        text = re.sub(r'<footer class="site-footer">.*?</footer>', lambda _: ftr, text, count=1, flags=re.S)
    # Generated blocks
    for name, fn in GENERATORS.items():
        text = re.sub(rf"(<!-- GENERATED:{name} -->)(.*?)(<!-- /GENERATED:{name} -->)",
                      lambda mm, fn=fn: mm.group(1) + fn(prefix) + mm.group(3), text, flags=re.S)
    text = fill_christmas(rel, text, prefix)
    if rel.as_posix() in amazon_config().get("guides", {}):
        product_css = f'<link rel="stylesheet" href="{prefix}assets/product-boxes.css">'
        if product_css not in text:
            text = text.replace("</head>", product_css + "\n</head>", 1)
    text = fill_amazon_products(rel, text)
    # Fonts: one family, swap
    text = re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', FONT_LINK, text)
    text = re.sub(r'<meta[^>]*name="theme-color"[^>]*>', '<meta name="theme-color" content="#17694b">', text)
    text = ensure_cf_beacon(text)
    return text


def validate_partners_config() -> list[str]:
    errs = []
    ids = []
    for i, p in enumerate(SITE.get("partners", [])):
        label = p.get("id") or f"partners[{i}]"
        for key in PARTNER_REQUIRED:
            if not p.get(key):
                errs.append(f"tools/site.json: partner {label} is missing {key}")
        if not isinstance(p.get("coverage", []), list):
            errs.append(f"tools/site.json: partner {label} coverage must be a list")
        if p.get("id"):
            ids.append(p["id"])
    if len(ids) != len(set(ids)):
        errs.append("tools/site.json: partner ids must be unique")
    for a in SITE.get("areas", []):
        if not a.get("region"):
            errs.append(f"tools/site.json: area {a.get('path')} is missing region")
    return errs


def validate(rel: Path, text: str) -> list[str]:
    errs = []
    prefix_dir = (ROOT / rel).parent
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try:
            json.loads(block)
        except json.JSONDecodeError as e:
            errs.append(f"{rel}: invalid JSON-LD ({e})")
    if 'rel="canonical"' not in text:
        errs.append(f"{rel}: missing canonical link")
    beacons = CF_BEACON_RE.findall(text)
    if len(beacons) != 1 or CF_BEACON not in text:
        errs.append(f"{rel}: expected exactly one Cloudflare Web Analytics beacon, found {len(beacons)}")
    if rel.as_posix() != "credits.html" and "AFFILIATE CTA SLOT" not in text:
        errs.append(f"{rel}: no AFFILIATE CTA SLOT comment")
    if text.count("<main") != 1 or text.count("</main>") != 1:
        errs.append(f"{rel}: expected exactly one <main>")
    for attr in re.findall(r'(?:href|src)="([^"#:?]+)(?:#[^"]*)?"', text):
        if attr.startswith(("http", "mailto", "tel", "//")) or attr == "":
            continue
        if not (prefix_dir / attr).resolve().exists():
            errs.append(f"{rel}: broken local link {attr}")
    for s in re.findall(r'srcset="([^"]+)"', text):
        for part in s.split(","):
            url = part.strip().split(" ")[0]
            if not (prefix_dir / url).resolve().exists():
                errs.append(f"{rel}: missing image {url}")
    if "YOUR" + "TAG" in text:
        errs.append(f"{rel}: placeholder affiliate tag remains")
    amazon_guide = amazon_config().get("guides", {}).get(rel.as_posix())
    amazon_links = re.findall(r'<a\b[^>]*href="https?://(?:www\.)?amazon\.co\.uk[^"]*"[^>]*>', text)
    if amazon_guide:
        cfg = amazon_config()
        if text.count('id="what-youll-need"') != 1:
            errs.append(f"{rel}: expected one Amazon product box")
        if "As an Amazon Associate I earn from qualifying purchases." not in text or "#ad" not in text:
            errs.append(f"{rel}: missing Amazon affiliate disclosure")
        if len(amazon_links) != len(amazon_guide["products"]):
            errs.append(f"{rel}: unexpected number of Amazon product links")
        for link, item in zip(amazon_links, amazon_guide["products"]):
            expected = esc(f'https://www.amazon.co.uk/dp/{item["asin"]}?tag={cfg["tag"]}')
            if f'href="{expected}"' not in link or 'rel="sponsored nofollow noopener"' not in link:
                errs.append(f"{rel}: incorrect Amazon product link {link}")
    elif amazon_links or "<!-- AMAZON PRODUCTS -->" in text:
        errs.append(f"{rel}: Amazon product links on a page not configured for them")

    allowed = {p["id"] for p in partners_for_page(rel)}
    for p in approved_partners():
        present = partner_appears_on_page(p, text)
        if present and p["id"] not in allowed:
            errs.append(f"{rel}: partner {p['id']} appears on a page outside its coverage")
        if p["id"] in allowed:
            if p["referral_code"] not in text or p["customer_url"] not in text:
                errs.append(f"{rel}: missing live {p['id']} referral CTA (code or customer link)")
            if 'class="cta-placeholder"' in text and 'class="cta-offer"' not in text:
                errs.append(f"{rel}: still has an empty affiliate placeholder but {p['id']} should fill it")
            if "There are no live affiliate links" in text:
                errs.append(f"{rel}: disclosure still says there are no live affiliate links")
    return errs


def main() -> int:
    check_only = "--check" in sys.argv
    errors = validate_partners_config()
    try:
        christmas_in_season()
    except (ValueError, TypeError) as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 1
    for rel in iter_pages():
        path = ROOT / rel
        old = path.read_text(encoding="utf-8")
        try:
            new = old if check_only else process(rel, old)
        except (ValueError, KeyError) as exc:
            errors.append(f"{rel}: {exc}")
            continue
        errors += validate(rel, new)
        if new != old:
            path.write_text(new, encoding="utf-8")
            print(f"updated {rel}", file=sys.stderr)
    for e in errors:
        print("ERROR", e, file=sys.stderr)
    if not check_only:
        sys.path.insert(0, str(ROOT / "tools"))
        import build_sitemap
        build_sitemap.main()
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
