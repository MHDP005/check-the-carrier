# Check My Skip

Version one of an independent UK directory for licensed skip hire, skip bags and junk/man-and-van removal.

Built as a static HTML/CSS site. One small Python script (`tools/build_site.py`, standard library only) keeps the shared header, nav, footer, home-page cards, sitemap and approved partner CTAs in sync.

Approved referral partners live in `tools/site.json` under `"partners"`. GRIDCO is approved for the North East of England only (region `north-east`: Northumberland, Tyne and Wear, County Durham and Teesside). The first North East page is `/areas/newcastle.html` (region `north-east`), so the build fills the disclosed GRIDCO CTA there and nowhere else. Any further North East page needs `"region": "north-east"` for the same. Never add that link or code to the home page, guides, or areas outside the North East. Do not publish commission amounts on the site.

## Pages

- `/index.html` — home
- `/guides/check-a-waste-carrier.html` — how to check a waste carrier is licensed
- `/guides/skip-vs-skip-bag-vs-man-and-van.html` — comparison guide
- `/guides/skip-sizes.html` — skip size guide (published figures checked 21 November 2026)
- `/guides/what-cant-go-in-a-skip.html` — what you can’t put in a skip, and the legal route for each item (sources checked 23 November 2026)
- `/guides/skip-permits.html` — when a skip on the highway needs a council permit, who applies, and published fees/timescales for Slough, RBWM, Surrey, Hillingdon and Buckinghamshire (sources checked 25 November 2026)
- `/guides/garden-waste.html` — garden waste: 2026/27 council garden bin prices for Slough, RBWM, Spelthorne and Hillingdon, local tips, soil/turf DIY limits, Japanese knotweed and bonfire rules (sources checked 27 November 2026)
- `/guides/plasterboard.html` — plasterboard: why gypsum is kept separate, Chalvey, Stafferton Way, Surrey (Shepperton), Harefield and re3 tip allowances and charges, skips, skip bags, Artex and the householder duty of care (sources checked 29 November 2026)
- `/guides/asbestos.html` — asbestos: why it can’t go in a skip, HSE rules for householders vs licensed work, hazardous waste and consignment note basics, and what Slough (Chalvey), RBWM (Stafferton Way), Surrey (Shepperton), Hillingdon (collection), re3 and Newcastle offer (sources checked 1 December 2026)
- `/guides/mattresses.html` — old mattresses: council bulky collection prices for Slough, RBWM, Spelthorne, Hillingdon, Reading, Newcastle and Sunderland, what Chalvey, Stafferton Way, Surrey, Newcastle and Sunderland tips say, skip/skip bag mattress charges, POPs status, charity fire-label rules and the duty of care fine (sources checked 3 December 2026)
- `/guides/rubble-and-soil.html` — rubble, soil and hardcore: free DIY tip limits and over-limit charges for Slough (Chalvey), RBWM (Stafferton Way), Surrey, Hillingdon (Harefield), re3, Newcastle, Sunderland, Middlesbrough and Redcar and Cleveland, landfill tax inert vs standard rates, skip sizes and skip bag rules for heavy waste, clean-hardcore pricing, knotweed soil and builder waste (sources checked 5 December 2026)
- `/guides/fridges-and-electricals.html` — old fridges, freezers and electricals (WEEE): why they can’t go in a skip, free shop take-back rules (like-for-like, 28 days, under-25 cm items at big shops), the 2026 national fridge backlog (LGA survey, Hillingdon and Spelthorne pauses), council fridge collection prices for all 10 council areas we cover, tip rules and battery fire safety (sources checked 9 December 2026)
- `/guides/paint.html` — old paint: why liquid paint can’t go in a skip, bin or drain, water-based vs gloss/solvent paint, Community RePaint and council paint reuse (re3paint, Surrey’s Guildford paint shop, Durham’s free paint), how to harden emulsion, and what Slough (Chalvey), RBWM (Stafferton Way), Surrey, Hillingdon (Harefield), re3, Newcastle, Durham, Haverton Hill (Stockton/Middlesbrough), Sunderland and Darlington tips say about paint, plus HIPPO and FJL skip rules (sources checked 11 December 2026)
- `/guides/skip-hire-prices.html` — skip hire prices: published skip prices (Reading Recycling, Langley Skip Hire, FJL) and HIPPO skip bag prices, 20% VAT, council skip permit fees for all 12 council areas we cover (from £22.40 in Middlesbrough to £139 in Surrey), landfill tax standard and lower rates (2025, 2026 and 2027), weight limits and overfilling, extra charges for mattresses, sofas, tyres, fridges and plasterboard, hire periods and how to compare quotes (sources checked 13 December 2026)
- `/guides/tyres.html` — old tyres: the landfill ban (whole and shredded tyres; bicycle tyres and tyres over 1,400 mm excepted), garage take-back and disposal fees, tip limits and charges for all 14 council areas we cover (£5 at Chalvey and Surrey, £5.25 at Dunsdale, 4 at Newcastle, Pallion and re3, 5 at Durham), bulky collections that refuse tyres, HIPPO/FJL/Reading Recycling skip rules, the RPS 301 planter limit and the duty of care fine (sources checked 17 December 2026)
- `/areas/slough.html` — first local page for Slough and Langley
- `/areas/windsor.html` — local page for Windsor (listings verified 20 November 2026)
- `/areas/maidenhead.html` — local page for Maidenhead, Cookham and SL6 (listings verified 22 November 2026)
- `/areas/staines.html` — local page for Staines-upon-Thames, Spelthorne and TW18 (listings verified 24 November 2026)
- `/areas/uxbridge.html` — local page for Uxbridge, Hillingdon and UB8/UB10, with Hillingdon skip permits and Harefield Civic Amenity Site rules (listings verified 26 November 2026)
- `/areas/reading.html` — local page for Reading, Caversham, Tilehurst and RG1/RG2/RG4/RG30, with Reading skip licences (and Wokingham/West Berkshire fees for border areas), Smallmead (re3) tip DIY charges and Reading bulky collections (listings verified 28 November 2026)
- `/areas/bracknell.html` — local page for Bracknell, Binfield, Warfield, Crowthorne and Sandhurst (RG12/RG42/RG45/GU47), with Bracknell Forest Council’s skip rules (skip firms must hold a £110 council skip operator licence; road permits £60 including the first week, then £40 a week, 3 clear working days’ notice, £500 for an unlicensed skip), Longshot Lane (re3) tip rules (booked slots, 400-litre DIY allowance, £3.20 per 25-litre unit, van permits, free weighbridge), £59/£75 bulky collections and 3-weekly bins (listings verified 12 December 2026)
- `/areas/newcastle.html` — first North East page: Newcastle upon Tyne (NE1–NE7, NE13, NE15), with Newcastle’s £40 skip permit and permit terms, Gateshead permit fees, what Brunswick, Byker and Walbottle tips accept (and the van/WasteBot rule), Newcastle bulky collection prices, and the disclosed GRIDCO referral box filled by the build (listings verified 30 November 2026)
- `/areas/sunderland.html` — second North East page: Sunderland, Washington, Houghton-le-Spring and Hetton-le-Hole (SR1–SR6, NE37–NE38, DH4–DH5), with Sunderland’s £34 skip licence and full fee table, Pallion and Campground tip rules (bookings, van limits, Gateshead waste permits), the free 6-item council bulky collection, and the disclosed GRIDCO referral box filled by the build (listings verified 2 December 2026)
- `/areas/middlesbrough.html` — third North East page: Middlesbrough and Teesside (TS1–TS8), with Middlesbrough’s £22.40 7-day skip licence (2 days’ notice, £35 late fee), Redcar and Cleveland’s licence rule, Haverton Hill and Dunsdale tip rules (bookings, van limits, rubble limits), the £24.90 weight-scored council bulky collection, and the disclosed GRIDCO referral box filled by the build (listings verified 4 December 2026)
- `/areas/darlington.html` — fifth North East page: Darlington (DL1–DL3), with Darlington Borough Council’s £27 skip licence (5 days’ notice, £44 at shorter notice, registered skip companies only), Mewburn Road tip rules (DIY limit, free van permits collected from the Town Hall, permit times), the £24.90 six-item bulky collection, and the disclosed GRIDCO referral box filled by the build (listings verified 8 December 2026)
- `/areas/stockton-on-tees.html` — sixth North East page: Stockton-on-Tees, Billingham, Thornaby, Ingleby Barwick, Eaglescliffe and Yarm (TS15–TS20, TS22–TS23), with Stockton-on-Tees Borough Council’s £21 skip licence (2026/27 fees) and unlicensed-skip removal charge, Haverton Hill tip rules for Stockton residents (booked slots, photo ID, text-for-a-van-permit with 12 free visits, £25 permit for rubble, kitchens and bathrooms), the £28 six-item bulky collection, fortnightly bins and £40 garden waste, and the disclosed GRIDCO referral box filled by the build (listings verified 10 December 2026)
- `/areas/north-tyneside.html` — seventh North East page: North Tyneside (Wallsend, North Shields, Tynemouth, Cullercoats, Whitley Bay, Monkseaton, Killingworth and Longbenton; NE12, NE25–NE30), with North Tyneside Council’s £15 skip permit (fees page; June 2026 report proposed £25), £100 skip operator licence and £100 retrospective fee for unlicensed skips, the Wallsend Road (North Shields) tip rules (appointments, van permits, DIY charges £2 a bag to £80 a van load, trade waste ban), £15 bulky collections and £42 garden waste for 2027, and the disclosed GRIDCO referral box filled by the build (listings verified 14 December 2026)
- `/areas/south-tyneside.html` — eighth North East page: South Tyneside (South Shields, Jarrow, Hebburn, Boldon, Cleadon and Whitburn; NE31–NE36), with South Tyneside Council’s skip permit rules (skip firm registered with the council, £5 million public liability, two-working-day target, no tacit consent, fee not shown on the permit page), the council’s own brokered 4- and 8-yard skip hire service, Recycling Village rules (booked slots, 4 car visits a month, free van permits with 12 visits a year, 6 bags of soil and 6 of rubble, no DIY charges), the £30 eight-item bulky collection (October 2026 proposal £33 for ten) and £45 garden waste (proposed £47 for 2027), and the disclosed GRIDCO referral box filled by the build (listings verified 16 December 2026)
- `/credits.html` — photo credits and licences (generated from `tools/site.json`)

## Preview locally

From this directory:

```bash
python3 -m http.server 4173
```

Then open http://127.0.0.1:4173/

## Screenshots

`screenshots/` is git-ignored and only holds local preview PNGs. Each page's `og:image` now points at its own photo in `assets/img/`.

## Listings

Local listings were verified on 19 November 2026 against the Environment Agency public register and each company’s website. Always re-check before hiring.

## Publishing a new page (nightly routine)

1. **Copy a template**: `tools/templates/area-page.html` → `areas/<town>.html`, or `tools/templates/guide-page.html` → `guides/<slug>.html`. Replace every `{{...}}` placeholder and delete the template comment at the top. Leave `<!-- SITE HEADER --><!-- /SITE HEADER -->` and the `<!-- SITE FOOTER -->` block in place: the build fills them. Only edit the `<div class="disclosure">` text inside the footer (council names, "Last reviewed" date).
2. **Register the page in `tools/site.json`**: add an object to `"areas"` (`path`, `name` for the nav, `card_title`, `blurb` of under 90 characters, `postcodes`, `region`, `image` or `null`) or to `"guides"` (`path`, `name`, `card_title`, `blurb`, `icon` from `assets/icons.svg`, `image` or `null`). Area `region` values in use are `berkshire`, `surrey`, `greater-london` and, for a future North East page, `north-east`. That one entry adds the page to the nav, footer, home-page cards and area picker on every page, and is what matches a partner CTA.
3. **Build and validate**: `python3 tools/build_site.py`. It rewrites the shared chrome on all pages, fills a matching approved partner CTA, refreshes the affiliate disclosure, regenerates `sitemap.xml`, and exits non-zero on invalid JSON-LD, a missing canonical, a missing `AFFILIATE CTA SLOT`, a partner link on the wrong page, a broken local link or a missing image. Fix any error before committing. `python3 tools/build_site.py --check` validates without writing.
4. Commit and push. (`python3 tools/build_sitemap.py` still works on its own, but `build_site.py` already runs it.)

### Writing style for every page

- Plain English for homeowners. One idea per paragraph, about 2 sentences (300 characters max).
- Start with **Quick answer** (1–2 sentences) and **Key facts** (4–5 bullets, each with a figure). Only use facts that appear, with their source, lower down the page.
- One `<section class="block">` per H2, with an icon. Show the first 1–2 short paragraphs; put longer detail in `<details class="more"><summary>Show the full detail</summary><div class="more-body">…</div></details>`.
- Two-column "situation / what the council says" tables become fact cards (`.fact-cards-block`). Wider comparison tables use `<table class="stack">` with `data-label` on each `<td>`.
- Carrier listings are `.listing` cards with the green `badge-licence` ("Licence checked D Mon YYYY"), a one-sentence `.teaser`, prices and detail in a collapsed `details.more`, the registration line in `p.reg`, and the two buttons.
- Keep every fact and every source; collapse, don't delete. Sources go in `<details class="sources-box">` at the end, with the count in the summary.
- Keep the `AFFILIATE CTA SLOT` comment and `aside.cta-placeholder` on every new page. If the area's `region` matches an approved partner in `tools/site.json`, `tools/build_site.py` replaces the placeholder with a live, disclosed referral CTA. Leave that to the build; do not add partner links by hand. GRIDCO is North East only. Do not mention commission amounts on the public site.

## Design system

All styles are in `assets/styles.css` (mobile-first, one font: Nunito). Icons are an SVG sprite in `assets/icons.svg`: `<svg class="icon" aria-hidden="true" focusable="false"><use href="../assets/icons.svg#i-check"/></svg>`.

| Component | Markup |
| --- | --- |
| Page hero | `section.page-hero > .wrap.page-hero-grid` with breadcrumb, `p.kicker`, `h1`, `p.lead`, `ul.chip-row`, `figure.hero-photo` |
| Quick answer | `div.callout.callout-quick` with `p.callout-title` |
| Key facts | `div.key-facts > h2 + ul.fact-list > li > span.icon-bubble + span` |
| Callouts | `callout-watch` (coral, "Watch out"), `callout-tip` (green), `callout-note` (blue) |
| Section card | `section.block > h2.block-title > span.icon-bubble[.sun/.coral/.sky] + span` |
| Collapsible detail | `details.more > summary + div.more-body` |
| Icon card grid | `div.item-grid > section.block.item-card`, or `div.card-grid > article.card` |
| Fact cards | `div.fact-cards-block > p.fact-cards-caption + div.fact-cards > div.fact-card` |
| Checklist | `ol.steps` (numbered) or `ul.checklist` (ticks) |
| Skip sizes | `div.size-grid > div.size-card` (inline SVG skip, `p.size-bags`, `p.size-heavy.yes/.no`) |
| Carrier card | `div.listings > article.listing` (see template) |
| Affiliate slot | `<!-- AFFILIATE CTA SLOT: … -->` + `aside.cta-placeholder`, or `aside.cta-offer` when the build has filled a live partner CTA |
| Sources | `details.sources-box` |

Generated blocks (do not edit by hand): `<!-- GENERATED:area-cards -->`, `area-options`, `area-links`, `guide-cards`, `photo-credits`, plus `christmas-home`, `christmas-area` and `SITE HEADER` and `SITE FOOTER` blocks.

## Seasonal Christmas links

Controlled by "christmas_season" in tools/site.json and generated by tools/build_site.py.

- "mode": "auto" (default): from **20 December through 15 January inclusive every year**, using the build date in **Europe/London**, the home page shows a Christmas feature directly below the hero, and every area page shows a seasonal note before its first content section. From 16 January through 19 December, the home feature is hidden and each area page shows a quiet related-guide link just before its sources. The guide remains in the normal guides list, navigation and footer all year.
- "mode": "off" forces the quieter off-season version at any time. "mode": "on" forces the seasonal version. After using either override, set the mode back to "auto" to restore the annual schedule.
- start and end are recurring MM-DD dates. area_links optionally gives registered area pages their own anchor text linking to the guide's local arrangements; update these when refreshing the guide each year. Other areas, including all future area pages, automatically receive a general link.
- These links apply to every registered or areas/*.html area page. tools/templates/area-page.html includes the markers, but the build adds the block itself even if a copied page has no markers. Do not add or edit these links by hand.
- This is a static site: a change takes effect only after rebuilding and publishing. The nightly rebuild handles the transitions. Without a rebuild, the previously published version stays as it is.

## Partners

Approved partners are listed in `tools/site.json` under `"partners"`. The build only puts a partner CTA on an area page whose `"region"` is in that partner's `"coverage"`.

| Partner | Region | Customer link | Referral code | Notes |
| --- | --- | --- | --- | --- |
| GRIDCO | `north-east` | [Contact GRIDCO](https://gridcowastemanagement.com/contact) | `GRID005` | Covers Northumberland, Tyne and Wear, County Durham and Teesside. Customers mention the code when they get in touch. The partner introduction URL (`https://gridcowastemanagement.com/partners#referral`, fallback `/partners`) and [referral terms](https://gridcowastemanagement.com/partners/terms) are stored in `site.json` for the site owner; do not send householders to the partners rewards page, and do not publish commission amounts. |

## Amazon product boxes

Approved Amazon Associates UK product boxes are configured in tools/site.json under "amazon_associates". The tracking ID is checkmyskip-21. tools/build_site.py regenerates each box from this data and adds it to the configured guides only. To add a box, add the guide's path and its products under "guides", using the existing entries as examples.

Keep the #ad label and "As an Amazon Associate I earn from qualifying purchases." visible. Do not add hand-written prices. The illustrations and styling match the approved preview; styling is in assets/product-boxes.css.

## Photos

- Only photos whose licence allows commercial reuse (CC0, CC BY, CC BY-SA, Unsplash or Pexels licence). Download them into `assets/img/`; never hotlink.
- Save each photo as `<slug>-<width>.webp` for every width and `<slug>-<smallest width>.jpg` as the fallback (3:2 crop, 640 and 1200 wide; the home hero is 16:9 at 800 and 1600). Quality about 70; keep each file under about 150 KB.
- Add the photo to `"images"` in `tools/site.json` with `alt`, `author`, `licence`, `licence_url`, `source_url`, `source_name`, `changes` (e.g. "cropped and resized"), `widths` and `ratio`. `credits.html` is built from that list.
- Show the credit under the photo (`figcaption`) when the licence requires attribution (CC BY and CC BY-SA do).
- Photos must not show, or look like an endorsement of, a listed firm. No photo? Use `assets/img/illustration-skips.svg`.

## Live site

The site is published on GitHub Pages at [https://checkmyskip.co.uk/](https://checkmyskip.co.uk/). The previous project URL, `https://mhdp005.github.io/check-the-carrier/`, should redirect once the custom domain is attached.

## Search engines

- `sitemap.xml` lists every HTML page with an absolute URL under `https://checkmyskip.co.uk/`.
- `robots.txt` sits at the domain root and points crawlers at that sitemap, so Google will honour it once the custom domain is serving the site.
