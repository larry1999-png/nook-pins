#!/usr/bin/env python3
"""
build_site.py - builds The Reading Nook Edit website and its Pinterest feeds.

Reads content/guides.json and writes the site into docs/ (served by GitHub Pages):
  docs/index.html                 home page with every guide
  docs/guides/<slug>/index.html   one buying guide per sub-niche
  docs/pins/<slug>-<n>.jpg        3 pin designs per guide
  docs/feeds/<board>.xml          one RSS feed per Pinterest board (only pins released up to today)
  docs/sitemap.xml, robots.txt, CNAME, disclosure and privacy pages

Photos come from Pexels the first time a guide is built and are cached in docs/img/ and
content/photos.json, so daily runs only update the feeds.

Environment:
  PEXELS_API_KEY  needed when a guide has no photos yet
  AMAZON_TAG      Amazon Associates tracking ID (falls back to guides.json)
  TODAY           optional YYYY-MM-DD override for testing the release schedule
  LOCAL_PHOTO     optional photo to use instead of Pexels (previews only)
"""
import html
import io
import json
import os
import re
import sys
import urllib.parse
from datetime import date, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pin_design import render  # noqa: E402
import theme  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CONTENT = ROOT / "content"
DESIGNS = 3
FEED_LENGTH = 3  # newest pins per feed; Pinterest sometimes re-reads a feed and reposts everything in it
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."


def esc(s):
    return html.escape(s, quote=True)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def page_path(g):
    return g.get("path") or f"/guides/{g['slug']}/"


def pin_titles(g):
    """Designs 1-3, then any "extra_pins" ({"title", "idea"}) that give a winning guide more pins."""
    extra = [x["title"] for x in g.get("extra_pins") or []]
    if g.get("pin_titles"):  # guides whose name doesn't fit the standard wording
        return g["pin_titles"][:DESIGNS] + extra
    short = g["short"]
    second = f"5 Cozy Picks for Your {short}"
    article = "an" if short[0].lower() in "aeiou" else "a"
    third = f"How to Create {article} {short}"
    if g["slug"] == "spring-refresh":
        second, third = "5 Easy Spring Updates for Your Reading Nook", "How to Refresh Your Reading Nook for Spring"
    return [g["title"], second, third] + extra


def n_designs(g):
    return DESIGNS + len(g.get("extra_pins") or [])


# ---------- photos ----------

def fetch_photos(g, n, used, api_key):
    import requests
    found, page = [], 1
    while len(found) < n and page <= 3:
        r = requests.get("https://api.pexels.com/v1/search",
                         params={"query": g["pexels_query"], "orientation": "portrait", "per_page": 40, "page": page},
                         headers={"Authorization": api_key}, timeout=30)
        r.raise_for_status()
        for p in r.json().get("photos", []):
            if str(p["id"]) in used or len(found) >= n:
                continue
            img = requests.get(p["src"]["large2x"], timeout=60)
            img.raise_for_status()
            found.append((Image.open(io.BytesIO(img.content)).convert("RGB"), p))
        page += 1
    if len(found) < n:
        raise RuntimeError(f"Only {len(found)} unused Pexels photos for '{g['pexels_query']}'")
    return found


def picked_photo(p):
    """Download a hand-picked photo straight from its saved address (no Pexels search needed)."""
    import requests
    r = requests.get(p["src"], timeout=60)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def apply_picks(guides, brand, photos):
    """content/photo_picks.json holds photos chosen by eye: {"slug": {"pins": {"2": photo}, "ideas": {"5": photo}}}.
    Anything listed there replaces what is on the site; anything not listed is left alone."""
    f = CONTENT / "photo_picks.json"
    if not f.exists():
        return
    picks = json.loads(f.read_text())

    def entry(p):
        return {"id": p["id"], "photographer": p["photographer"], "url": p["url"], "credit": f"Photo: {p['photographer']} / Pexels"}

    for g in guides:
        slug, mine = g["slug"], picks.get(g["slug"], {})
        for n, p in sorted(mine.get("pins", {}).items()):
            i = int(n) - 1
            hero = DOCS / "img" / (f"{slug}.jpg" if i == 0 else f"{slug}-{n}.jpg")
            pin = DOCS / "pins" / f"{slug}-{n}.jpg"
            meta = photos.setdefault(slug, [])
            meta += [None] * (i + 1 - len(meta))
            if meta[i] and meta[i]["id"] == p["id"] and hero.exists() and pin.exists():
                continue
            img = picked_photo(p)
            render(img, pin_titles(g)[i], g["kicker"], brand, entry(p)["credit"], ["top", "bottom", "center"][i % 3]).save(pin, "JPEG", quality=86)
            img.thumbnail((1400, 1400))
            img.save(hero, "JPEG", quality=84)
            meta[i] = entry(p)
            print(f"picked pin photo {slug}-{n}")
        for n, p in sorted(mine.get("ideas", {}).items(), key=lambda t: int(t[0])):
            i = int(n) - 1
            out = DOCS / "img" / slug / f"idea-{n}.jpg"
            meta = photos.setdefault(f"{slug}:ideas", [])
            meta += [None] * (i + 1 - len(meta))
            if meta[i] and meta[i]["id"] == p["id"] and out.exists():
                continue
            img = picked_photo(p)
            img.thumbnail((1400, 1400))
            out.parent.mkdir(parents=True, exist_ok=True)
            img.save(out, "JPEG", quality=84)
            meta[i] = entry(p)
            print(f"picked idea photo {slug} {n}")


def ensure_media(guides, brand):
    photos_path = CONTENT / "photos.json"
    photos = json.loads(photos_path.read_text()) if photos_path.exists() else {}
    used = {str(p["id"]) for v in photos.values() for p in v if p}
    api_key = os.environ.get("PEXELS_API_KEY", "")
    local = os.environ.get("LOCAL_PHOTO")
    (DOCS / "img").mkdir(parents=True, exist_ok=True)
    (DOCS / "pins").mkdir(parents=True, exist_ok=True)
    if not local:
        apply_picks(guides, brand, photos)
        used = {str(p["id"]) for v in photos.values() for p in v if p}
    for g in guides:
        slug = g["slug"]
        if slug in photos and not local:
            backfill_gallery(slug, photos[slug], api_key)
            if g.get("version") == 3:
                ensure_idea_photos(g, photos, api_key)
        done = all((DOCS / "pins" / f"{slug}-{i + 1}.jpg").exists() for i in range(DESIGNS)) and slug in photos
        if done:
            continue
        if local:
            got = [(Image.open(local).convert("RGB"), {"id": f"local{i}", "photographer": "Pexels", "url": ""}) for i in range(DESIGNS)]
        else:
            if not api_key:
                sys.exit("Set PEXELS_API_KEY to fetch photos for new guides.")
            got = fetch_photos(g, DESIGNS, used, api_key)
        meta = []
        for i, (img, p) in enumerate(got):
            used.add(str(p["id"]))
            credit = f"Photo: {p['photographer']} / Pexels"
            meta.append({"id": p["id"], "photographer": p["photographer"], "url": p.get("url", ""), "credit": credit})
            hero = img.copy()
            hero.thumbnail((1400, 1400))
            hero.save(DOCS / "img" / (f"{slug}.jpg" if i == 0 else f"{slug}-{i + 1}.jpg"), "JPEG", quality=84)
            layout = ["top", "bottom", "center"][i % 3]
            render(img, pin_titles(g)[i], g["kicker"], brand, credit, layout).save(
                DOCS / "pins" / f"{slug}-{i + 1}.jpg", "JPEG", quality=86)
            print(f"made pin {slug}-{i + 1}")
        photos[slug] = meta
    for g in guides:
        ensure_extra_pins(g, photos, brand)
    if not local:
        photos_path.write_text(json.dumps(photos, indent=2, ensure_ascii=False) + "\n")
    return photos


def ensure_extra_pins(g, photos, brand):
    """Extra designs for winning guides, drawn from the guide's own idea photos (no new Pexels searches)."""
    meta = photos.get(f"{g['slug']}:ideas", [])
    titles = pin_titles(g)
    for k, x in enumerate(g.get("extra_pins") or []):
        n = DESIGNS + k + 1
        out = DOCS / "pins" / f"{g['slug']}-{n}.jpg"
        src = DOCS / "img" / g["slug"] / f"idea-{x['idea']}.jpg"
        if out.exists():
            continue
        if not src.exists():
            print(f"extra pin {g['slug']}-{n} waits for idea photo {x['idea']}")
            continue
        i = x["idea"] - 1
        credit = meta[i]["credit"] if i < len(meta) and meta[i] else "Photo: Pexels"
        render(Image.open(src).convert("RGB"), titles[n - 1], g["kicker"], brand, credit, ["top", "bottom", "center"][(n - 1) % 3]).save(out, "JPEG", quality=86)
        print(f"made extra pin {g['slug']}-{n}")


SEARCH_BUDGET = {"left": 150}  # Pexels allows 200 searches an hour; leave headroom


def ensure_idea_photos(g, photos, api_key):
    """v3 guides: one landscape photo per idea, cached in docs/img/<slug>/idea-N.jpg."""
    import requests
    ideas = g.get("ideas") or []
    key = f"{g['slug']}:ideas"
    meta = photos.get(key, [])
    used = {str(p["id"]) for v in photos.values() for p in v if p}
    for i, idea in enumerate(ideas):
        out = DOCS / "img" / g["slug"] / f"idea-{i + 1}.jpg"
        if out.exists() and i < len(meta) and meta[i]:
            continue
        if not api_key or SEARCH_BUDGET["left"] <= 0:
            print(f"skipping idea photos for {g['slug']} this run (search budget used)")
            break
        SEARCH_BUDGET["left"] -= 1
        r = requests.get("https://api.pexels.com/v1/search", params={"query": idea["pexels_query"], "orientation": "landscape", "per_page": 30},
                         headers={"Authorization": api_key}, timeout=30)
        if r.status_code == 429:
            SEARCH_BUDGET["left"] = 0
            print("Pexels hourly limit reached; the next run fills the rest")
            break
        r.raise_for_status()
        p = next((x for x in r.json().get("photos", []) if str(x["id"]) not in used), None)
        if p is None:
            raise RuntimeError(f"No unused photo for idea '{idea['title']}'")
        img = Image.open(io.BytesIO(requests.get(p["src"]["large2x"], timeout=60).content)).convert("RGB")
        img.thumbnail((1400, 1400))
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, "JPEG", quality=84)
        used.add(str(p["id"]))
        entry = {"id": p["id"], "photographer": p["photographer"], "url": p["url"], "credit": f"Photo: {p['photographer']} / Pexels"}
        meta = meta + [None] * (i + 1 - len(meta))
        meta[i] = entry
        print(f"idea photo {g['slug']} {i + 1}")
    photos[key] = meta


def backfill_gallery(slug, meta, api_key):
    """Older guides only saved the hero photo; fetch photos 2 and 3 by their Pexels id."""
    import requests
    for i, p in enumerate(meta[1:], start=2):
        out = DOCS / "img" / f"{slug}-{i}.jpg"
        if out.exists() or not api_key:
            continue
        r = requests.get(f"https://api.pexels.com/v1/photos/{p['id']}", headers={"Authorization": api_key}, timeout=30)
        r.raise_for_status()
        img = Image.open(io.BytesIO(requests.get(r.json()["src"]["large2x"], timeout=60).content)).convert("RGB")
        img.thumbnail((1400, 1400))
        img.save(out, "JPEG", quality=84)
        print(f"gallery photo {out.name}")


# ---------- release schedule ----------

def schedule(data):
    """Order every pin (design 1 of every guide, then design 2, then 3) and give each a date.
    A guide's "pin_dates" ({"2": "2027-01-20"}) fixes a seasonal pin to its own day instead."""
    fixed = {}
    for g in data["guides"]:
        for n, when in (g.get("pin_dates") or {}).items():
            fixed.setdefault(date.fromisoformat(when), []).append((g, int(n) - 1))
    held = {(g["slug"], d) for v in fixed.values() for g, d in v}
    order = [(g, d) for d in range(DESIGNS) for g in data["guides"] if (g["slug"], d) not in held]
    # extra designs for winning guides go after every guide's first three, so nothing already released moves
    most = max((n_designs(g) for g in data["guides"]), default=DESIGNS)
    order += [(g, d) for d in range(DESIGNS, most) for g in data["guides"] if d < n_designs(g) and (g["slug"], d) not in held]
    rules = sorted(data["schedule"], key=lambda r: r["from"])
    day = date.fromisoformat(rules[0]["from"])
    out, i = [], 0
    while i < len(order):
        per_day = [r for r in rules if date.fromisoformat(r["from"]) <= day][-1]["per_day"]
        today_fixed = fixed.pop(day, [])
        out += [{"guide": g, "design": d, "date": day} for g, d in today_fixed]
        for _ in range(max(0, per_day - len(today_fixed))):
            if i < len(order):
                g, d = order[i]
                out.append({"guide": g, "design": d, "date": day})
                i += 1
        day += timedelta(days=1)
    for when in sorted(fixed):  # seasonal pins after the main run ends
        out += [{"guide": g, "design": d, "date": when} for g, d in fixed[when]]
    return out


def last_modified(data, photos, today):
    """Date each guide's own content last changed, so the sitemap doesn't claim every page changed today."""
    import hashlib
    f = DOCS / ".lastmod.json"
    seen = json.loads(f.read_text()) if f.exists() else {}
    for g in data["guides"]:
        content = {k: v for k, v in g.items() if k not in ("pin_dates", "pin_titles", "pin_desc", "extra_pins")}
        blob = json.dumps([content, photos.get(g["slug"]), photos.get(f"{g['slug']}:ideas")], sort_keys=True)
        h = hashlib.sha256(blob.encode()).hexdigest()[:16]
        if seen.get(g["slug"], {}).get("hash") != h:
            seen[g["slug"]] = {"hash": h, "date": today.isoformat()}
    f.write_text(json.dumps(seen, indent=1) + "\n")
    return {s: v["date"] for s, v in seen.items()}


# ---------- HTML ----------

CSS = """
:root{--cream:#faf5ec;--ink:#2b241f;--accent:#965c3e;--muted:#6f645b;--line:#e7ddd0}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font:17px/1.65 Inter,system-ui,sans-serif}
a{color:var(--accent)}img{max-width:100%;display:block}
.wrap{max-width:760px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid var(--line);background:#fff8}
header .wrap{display:flex;justify-content:space-between;align-items:center;padding:14px 20px}
.brand{font:600 24px 'Playfair Display',Georgia,serif;color:var(--ink);text-decoration:none;display:flex;align-items:center;gap:10px}.brand img{width:40px;height:40px;border-radius:50%}
nav a{margin-left:18px;color:var(--muted);text-decoration:none;font-size:15px}
.note{font-size:13px;color:var(--muted);background:#f2e9dc;padding:8px 12px;border-radius:8px;margin:18px 0}
.kicker{text-transform:uppercase;letter-spacing:.12em;font-size:13px;font-weight:600;color:var(--accent);margin:26px 0 4px}
h1{font:700 40px/1.15 'Playfair Display',Georgia,serif;margin:0 0 16px}
h2{font:700 28px/1.2 'Playfair Display',Georgia,serif;margin:40px 0 14px}
.hero{border-radius:14px;overflow:hidden;margin:8px 0 6px;max-height:560px}
.hero img{width:100%;height:560px;object-fit:cover}
.credit{font-size:12px;color:var(--muted);margin-bottom:18px}
.story{font-size:19px}
.pick{display:flex;gap:16px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px;margin:12px 0}
.num{font:700 28px 'Playfair Display',Georgia,serif;color:var(--accent);min-width:32px}
.pick h3{margin:0 0 4px;font-size:19px}.pick p{margin:0 0 10px;color:var(--muted)}
.btn{display:inline-block;background:var(--ink);color:#fff;text-decoration:none;padding:9px 16px;border-radius:999px;font-size:14px;font-weight:600}
.btn:hover{background:var(--accent)}
.tip{background:#fff;border-left:4px solid var(--accent);padding:14px 18px;border-radius:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px;margin:20px 0 40px}
.card{text-decoration:none;color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.card img{height:240px;width:100%;object-fit:cover}.card div{padding:12px 14px}
.card small{color:var(--accent);text-transform:uppercase;letter-spacing:.1em;font-weight:600;font-size:11px}
.card strong{display:block;font:600 18px/1.3 'Playfair Display',Georgia,serif;margin-top:4px}
footer{border-top:1px solid var(--line);margin-top:50px;padding:24px 0;font-size:14px;color:var(--muted)}
.step{display:flex;gap:16px;margin:14px 0}.step span{flex:none;width:34px;height:34px;border-radius:50%;background:var(--accent);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
.step h3{margin:2px 0 4px;font-size:19px}.step p{margin:0}
.tier{font:600 15px Inter,sans-serif;text-transform:uppercase;letter-spacing:.1em;color:var(--accent);margin:24px 0 4px}
.gallery{display:grid;grid-template-columns:1fr 1fr;gap:14px}.gallery img{border-radius:12px;height:420px;width:100%;object-fit:cover}
.gallery figcaption{font-size:12px;color:var(--muted);margin-top:4px}figure{margin:0}
.faq details{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:10px 0}
.faq summary{font-weight:600;cursor:pointer}.faq p{margin:8px 0 0;color:var(--muted)}
.checklist{background:#fff;border:1px solid var(--line);border-radius:12px;padding:6px 22px 14px;margin:26px 0}
.checklist h2{font-size:22px;margin:16px 0 8px}.checklist li{margin:4px 0}
.toc{background:#f2e9dc;border-radius:12px;padding:14px 22px;margin:20px 0}.toc ol{margin:8px 0 0;padding-left:22px;columns:2;column-gap:28px}
.toc a{text-decoration:none}.idea figure img{border-radius:12px;width:100%;max-height:520px;object-fit:cover}
.idea figcaption{font-size:12px;color:var(--muted);margin-top:4px}.shop span{font-weight:600;margin-right:6px}
.shop .btn{margin:4px 6px 4px 0}.shoplist li{margin:6px 0}.shoplist small{color:var(--muted);margin-left:6px}
@media(max-width:600px){.toc ol{columns:1}}
@media(max-width:600px){.gallery{grid-template-columns:1fr}}
@media(max-width:600px){h1{font-size:31px}.hero img{height:380px}}
"""


def page(title, desc, body, data, path, image=None):
    domain = data["domain"]
    url = f"https://{domain}{path}"
    verify = data.get("pinterest_verify", "")
    meta_verify = f'<meta name="p:domain_verify" content="{esc(verify)}">' if verify else ""
    og_img = f'<meta property="og:image" content="https://{domain}{image}">' if image else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{meta_verify}
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">{og_img}
<meta property="og:site_name" content="{esc(data['brand'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css"></head><body>
<header><div class="wrap"><a class="brand" href="/"><img src="/logo.png" alt="" width="40" height="40">{esc(data['brand'])}</a>
<nav><a href="/#guides">Nook ideas</a><a href="/about/">About</a></nav></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">{esc(data['brand'])} shares cozy reading nook ideas. {esc(DISCLOSURE)}
Photos from <a href="https://www.pexels.com">Pexels</a>. <a href="/about/">About</a> · <a href="/disclosure/">Disclosure</a> · <a href="/privacy/">Privacy</a></div></footer>
<script async defer src="https://assets.pinterest.com/js/pinit.js" data-pin-hover="true" data-pin-tall="true"></script>
</body></html>
"""


def amazon(q, tag):
    return "https://www.amazon.com/s?" + urllib.parse.urlencode({"k": q, "tag": tag})


def guide_page_v2(g, data, photos, tag):
    meta = photos[g["slug"]]
    steps = "".join(f'<div class="step"><span>{i + 1}</span><div><h3>{esc(st["title"])}</h3><p>{esc(st["text"])}</p></div></div>'
                    for i, st in enumerate(g["steps"]))
    tiers = []
    n = 0
    for tier in dict.fromkeys(p["tier"] for p in g["picks"]):
        rows = ""
        for p in [p for p in g["picks"] if p["tier"] == tier]:
            n += 1
            rows += (f'<div class="pick"><div class="num">{n}</div><div><h3>{esc(p["name"])}</h3><p>{esc(p["why"])}</p>'
                     f'<a class="btn" href="{esc(amazon(p["amazon_query"], tag))}" target="_blank" rel="sponsored nofollow noopener">See options on Amazon</a></div></div>')
        tiers.append(f'<h3 class="tier">{esc(tier)}</h3>{rows}')
    gallery = "".join(f'<figure><img src="/img/{g["slug"]}-{i}.jpg" alt="{esc(g["short"])} idea" loading="lazy"><figcaption>{esc(meta[i - 1]["credit"])}</figcaption></figure>'
                      for i in (2, 3) if (DOCS / "img" / f"{g['slug']}-{i}.jpg").exists())
    faq = "".join(f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in g["faq"])
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in g["faq"]]})
    related = [x for x in data["guides"] if x["board"] == g["board"] and x["slug"] != g["slug"]][:3]
    body = f"""
<p class="note">This guide contains affiliate links. If you buy through them we may earn a small commission at no extra cost to you. {esc(DISCLOSURE)}</p>
<p class="kicker">{esc(g['kicker'])}</p><h1>{esc(g['title'])}</h1>
<div class="hero"><img src="/img/{g['slug']}.jpg" alt="{esc(g['short'])} inspiration" loading="eager"></div>
<p class="credit">{esc(meta[0]['credit'])}</p>
<p class="story">{esc(g['story'])}</p><p>{esc(g['intro'])}</p>
<h2>The look in 3 steps</h2>{steps}
<h2>{len(g['picks'])} picks to create it</h2><p>Start with the budget picks for the feel of the room, then add the bigger pieces as you go.</p>{''.join(tiers)}
{f'<h2>More inspiration</h2><div class="gallery">{gallery}</div>' if gallery else ''}
<h2>How much space you need</h2><p class="tip">{esc(g['sizing'])}</p>
<h2>Styling tip</h2><p class="tip">{esc(g['tip'])}</p>
<h2>Questions</h2><div class="faq">{faq}</div>
<h2>More nook ideas</h2><div class="grid">{''.join(card(x) for x in related)}</div>
<script type="application/ld+json">{faq_ld}</script>"""
    desc = f"{g['short']} ideas: how to create the look in 3 steps, {len(g['picks'])} picks from budget to splurge, and how much space you need."
    return page(f"{g['title']} | {data['brand']}", desc, body, data, f"/guides/{g['slug']}/", f"/img/{g['slug']}.jpg")


def guide_page_v3(g, data, photos, tag):
    meta = photos.get(f"{g['slug']}:ideas", [])
    check = "".join(f"<li>{esc(c)}</li>" for c in g["checklist"])
    toc = "".join(f'<li><a href="#idea-{i + 1}">{esc(x["title"])}</a></li>' for i, x in enumerate(g["ideas"]))
    ideas = ""
    for i, x in enumerate(g["ideas"]):
        img = f"/img/{g['slug']}/idea-{i + 1}.jpg"
        has_img = (DOCS / img.lstrip("/")).exists()
        credit = meta[i]["credit"] if i < len(meta) and meta[i] else ""
        links = " ".join(f'<a class="btn" href="{esc(amazon(p["amazon_query"], tag))}" target="_blank" rel="sponsored nofollow noopener">{esc(p["name"])} on Amazon</a>' for p in x["picks"])
        fig = (f'<figure><img src="{img}" alt="{esc(x["title"])}" loading="lazy"><figcaption>{esc(credit)}</figcaption></figure>'
               if has_img else '')
        ideas += (f'<section class="idea" id="idea-{i + 1}"><h2>{i + 1}. {esc(x["title"])}</h2>{fig}'
                  f'<p>{esc(x["text"])}</p><p class="shop"><span>Get the look:</span> {links}</p></section>')
    shop_items = g["picks"] if all("tier" in p for p in g["picks"]) else [p for x in g["ideas"] for p in x["picks"]]
    shop = "".join(f'<li><a href="{esc(amazon(p["amazon_query"], tag))}" target="_blank" rel="sponsored nofollow noopener">{esc(p["name"])}</a> <small>{esc(p.get("tier", ""))}</small></li>' for p in shop_items)
    faq = "".join(f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in g["faq"])
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in g["faq"]]})
    related = [x for x in data["guides"] if x["board"] == g["board"] and x["slug"] != g["slug"]][:3]
    body = f"""
<p class="note">This guide contains affiliate links. If you buy through them we may earn a small commission at no extra cost to you. {esc(DISCLOSURE)}</p>
<p class="kicker">{esc(g['kicker'])}</p><h1>{esc(g['seo_title'])}</h1>
<div class="hero"><img src="/img/{g['slug']}.jpg" alt="{esc(g['short'])} inspiration" loading="eager"></div>
<p class="credit">{esc(photos[g['slug']][0]['credit'])}</p>
<p class="story">{esc(g['story'])}</p><p>{esc(g['intro'])}</p>
<div class="checklist"><h2>{esc(g["short"])} essentials</h2><ul>{check}</ul></div>
<nav class="toc"><strong>The {len(g['ideas'])} ideas</strong><ol>{toc}</ol></nav>
{ideas}
{f'<h2>How much space you need</h2><p class="tip">{esc(g["sizing"])}</p>' if g.get('sizing') else ''}
<h2>Shop the whole look</h2><ul class="shoplist">{shop}</ul>
<h2>Questions</h2><div class="faq">{faq}</div>
<h2>More nook ideas</h2><div class="grid">{''.join(card(x) for x in related)}</div>
<script type="application/ld+json">{faq_ld}</script>"""
    desc = g.get("meta_desc") or f"{len(g['ideas'])} {g['short'].lower()} ideas with photos, an essentials checklist and the picks to get the look."
    return page(f"{g['seo_title']} | {data['brand']}", desc, body, data, page_path(g), f"/img/{g['slug']}.jpg")


def redirect_page(to):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{to}"><meta http-equiv="refresh" content="0; url={to}"><meta name="robots" content="noindex">
<script>location.replace("{to}" + location.hash)</script></head><body><a href="{to}">Continue</a></body></html>
'''


def guide_page(g, data, photos, tag):
    if g.get("version") == 3:
        return guide_page_v3(g, data, photos, tag)
    if g.get("version") == 2:
        return guide_page_v2(g, data, photos, tag)
    credit = photos[g["slug"]][0]["credit"]
    picks = "".join(
        f'<div class="pick"><div class="num">{i + 1}</div><div><h3>{esc(p["name"])}</h3><p>{esc(p["why"])}</p>'
        f'<a class="btn" href="{esc(amazon(p["amazon_query"], tag))}" target="_blank" rel="sponsored nofollow noopener">See options on Amazon</a></div></div>'
        for i, p in enumerate(g["picks"]))
    related = [x for x in data["guides"] if x["board"] == g["board"] and x["slug"] != g["slug"]][:3]
    cards = "".join(card(x) for x in related)
    body = f"""
<p class="note">This guide contains affiliate links. If you buy through them we may earn a small commission at no extra cost to you. {esc(DISCLOSURE)}</p>
<p class="kicker">{esc(g['kicker'])}</p><h1>{esc(g['title'])}</h1>
<div class="hero"><img src="/img/{g['slug']}.jpg" alt="{esc(g['short'])} inspiration" loading="eager"></div>
<p class="credit">{esc(credit)}</p>
<p class="story">{esc(g['story'])}</p>
<h2>5 picks to create it</h2>{picks}
<h2>Styling tip</h2><p class="tip">{esc(g['tip'])}</p>
<h2>More nook ideas</h2><div class="grid">{cards}</div>"""
    desc = f"{g['short']} ideas: {g['story'][:120]}"
    return page(f"{g['title']} | {data['brand']}", desc, body, data, f"/guides/{g['slug']}/", f"/img/{g['slug']}.jpg")


def card(g):
    return (f'<a class="card" href="{page_path(g)}"><img src="/img/{g["slug"]}.jpg" alt="" loading="lazy">'
            f'<div><small>{esc(g["kicker"])}</small><strong>{esc(g["title"])}</strong></div></a>')


def home(data):
    boards = []
    for b in dict.fromkeys(g["board"] for g in data["guides"]):
        items = "".join(card(g) for g in data["guides"] if g["board"] == b)
        boards.append(f'<h2>{esc(b)}</h2><div class="grid">{items}</div>')
    body = f"""<p class="kicker">Cozy reading nook ideas</p><h1>A new reading nook idea for every reader and every space</h1>
<p class="story">Dark academia corners, closet hideaways, window seats, reading tents for the kids and sheds at the bottom of the garden. Each guide gives you around ten ideas to copy, the pieces that make it work, and answers to the questions people ask most.</p>
<div id="guides">{''.join(boards)}</div>"""
    return page(f"{data['brand']} | Cozy Reading Nook Ideas", "Cozy reading nook ideas for every reader and every space, with ten ideas and shopping picks in every guide.", body, data, "/")


def simple(title, text, data, path):
    return page(f"{title} | {data['brand']}", title, f"<h1>{esc(title)}</h1>{text}", data, path)


# ---------- RSS ----------

def feeds(data, sched, today, photos):
    domain, tz = data["domain"], ZoneInfo("America/New_York")
    by_board = {}
    for s in sched:
        if s["date"] <= today:
            by_board.setdefault(s["guide"]["board"], []).append(s)
    for b in dict.fromkeys(g["board"] for g in data["guides"]):
        items = []
        for s in by_board.get(b, [])[-FEED_LENGTH:]:
            g, d = s["guide"], s["design"]
            title = pin_titles(g)[d]
            img = f"https://{domain}/pins/{g['slug']}-{d + 1}.jpg"
            pub = format_datetime(datetime.combine(s["date"], datetime.min.time(), tz).replace(hour=8 + 4 * d % 12))
            desc = f"{g['story']} {g.get('pin_desc') or 'See the 5 picks to create it.'}"
            items.append(f"""<item><title>{esc(title)}</title><link>https://{domain}{page_path(g)}</link>
<guid isPermaLink="false">{g['slug']}-{d + 1}</guid><pubDate>{pub}</pubDate>
<description>{esc(desc)}</description><enclosure url="{img}" type="image/jpeg" length="0"/>
<media:content url="{img}" medium="image" type="image/jpeg"/></item>""")
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<title>{esc(data['brand'])}: {esc(b)}</title><link>https://{domain}/</link>
<description>{esc(b)} from {esc(data['brand'])}</description><language>en-us</language>
{''.join(items)}
</channel></rss>
"""
        (DOCS / "feeds").mkdir(parents=True, exist_ok=True)
        (DOCS / "feeds" / f"{slugify(b)}.xml").write_text(xml, encoding="utf-8")
    released = sum(1 for s in sched if s["date"] <= today)
    print(f"feeds: {released} of {len(sched)} pins released as of {today}")


INDEXNOW_KEY = "9f3c2b7a41d84e6c8a5b0d1e7f2c4a96"


def indexnow(data, urls):
    """Tell Bing/Yandex (IndexNow) about every page once a day, only when running in GitHub Actions."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    stamp = DOCS / ".indexnow-date"
    today = date.today().isoformat()
    if stamp.exists() and stamp.read_text().strip() == today:
        return
    try:
        import requests
        r = requests.post("https://api.indexnow.org/indexnow", json={"host": data["domain"], "key": INDEXNOW_KEY,
                          "keyLocation": f"https://{data['domain']}/{INDEXNOW_KEY}.txt",
                          "urlList": [f"https://{data['domain']}{u}" for u in urls]}, timeout=30)
        print("indexnow", r.status_code)
        stamp.write_text(today)
    except Exception as e:  # never fail the build over this
        print("indexnow skipped:", e)


def use_products(data, today):
    """Swap in the exact products from `products` until their brand campaign ends, then go back to the Amazon search."""
    for g in data["guides"]:
        for p in list(g.get("picks") or []) + [p for x in g.get("ideas") or [] for p in x.get("picks", [])]:
            chosen = data.get("products", {}).get(p.get("product"))
            if chosen and today <= date.fromisoformat(chosen["until"]):
                p.update(name=chosen["name"], url=chosen["url"])
                if p.get("why"):
                    p["why"] = chosen["why"]
                g["brand_bonus"] = True


def main():
    data = json.loads((CONTENT / "guides.json").read_text())
    tag = os.environ.get("AMAZON_TAG") or data["amazon_tag"]
    today = date.fromisoformat(os.environ["TODAY"]) if os.environ.get("TODAY") else datetime.now(ZoneInfo("Europe/London")).date()
    use_products(data, today)
    photos = ensure_media(data["guides"], data["brand"])

    lastmod = last_modified(data, photos, today)
    data["lastmod"] = lastmod
    (DOCS / "style.css").write_text(theme.CSS.strip() + "\n")
    (DOCS / "logo-source.svg").write_text(theme.LOGO_SVG_FILE)
    (DOCS / "index.html").write_text(theme.home(data))
    (DOCS / "search.json").write_text(theme.search_index(data))
    for b in theme.HUB_ORDER:
        hp = DOCS / theme.hub_path(b).strip("/")
        hp.mkdir(parents=True, exist_ok=True)
        (hp / "index.html").write_text(theme.hub(data, b))
    for g in data["guides"]:
        p = DOCS / page_path(g).strip("/")
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(theme.guide(g, data, photos, tag))
        if page_path(g) != f"/guides/{g['slug']}/":
            old = DOCS / "guides" / g["slug"]
            old.mkdir(parents=True, exist_ok=True)
            (old / "index.html").write_text(redirect_page(page_path(g)))
    for path, title, text in [
        ("about", "About The Reading Nook Edit", "<p>The Reading Nook Edit is a small, independent site about one thing: making a corner of your home somewhere you actually want to sit and read.</p>"
         "<p>Every guide takes one kind of nook, whether that's a closet, a bay window, a toddler's corner or a moody dark academia library, and breaks it into practical ideas you can copy, from the seat and the lighting to the small details that make it feel finished. We focus on ideas that work in real homes, including rented flats and tight budgets.</p>"
         "<h2>How the guides are put together</h2><p>Photos come from photographers on <a href=\"https://www.pexels.com\">Pexels</a> and are credited on each guide. Product suggestions are the kinds of things we'd put in our own reading nooks. We choose what goes in, and brands can't buy a place. Most links go to Amazon searches so you can compare options and prices yourself. A few go to one product, and for some of those the brand pays us extra commission if you buy.</p>"
         "<h2>How the site is funded</h2><p>Some links are affiliate links, so if you buy through them we may earn a small commission at no extra cost to you. You can read more on our <a href=\"/disclosure/\">disclosure page</a>.</p>"
         "<p>Find new ideas every day on <a href=\"https://www.pinterest.com/thereadingnookedit/\">Pinterest</a>.</p>"),
        ("disclosure", "Affiliate disclosure", f"<p>{esc(data['brand'])} is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com. {esc(DISCLOSURE)}</p><p>Some links on this site are affiliate links. If you buy through them we may earn a small commission at no extra cost to you. For some products, the brand also pays us a bonus commission on top of Amazon's. Guides that include one say so at the top. We only suggest the kinds of products we'd put in our own reading nooks.</p>"),
        ("privacy", "Privacy", "<p>This site doesn't use accounts, forms or its own tracking cookies. Shops we link to, such as Amazon, use their own cookies to record affiliate referrals; their privacy policies apply once you leave this site.</p>"),
    ]:
        (DOCS / path).mkdir(parents=True, exist_ok=True)
        (DOCS / path / "index.html").write_text(theme.simple(title, text, data, f"/{path}/"))

    sched = schedule(data)
    feeds(data, sched, today, photos)
    newest = max(lastmod.values())
    dates = {"/": newest, "/about/": None}
    for b in theme.HUB_ORDER:
        dates[theme.hub_path(b)] = max(lastmod[g["slug"]] for g in data["guides"] if g["board"] == b)
    dates.update({page_path(g): lastmod[g["slug"]] for g in data["guides"]})
    urls = list(dates)
    (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>https://{data['domain']}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in dates.items()) + "</urlset>\n")
    (DOCS / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{data['domain']}/sitemap.xml\n")
    (DOCS / "CNAME").write_text(data["domain"] + "\n")
    (DOCS / ".nojekyll").write_text("")
    (DOCS / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n")
    indexnow(data, urls)
    print(f"built {len(data['guides'])} guides; last pin goes out on {max(s['date'] for s in sched if not (s['guide'].get('pin_dates') or {}).get(str(s['design'] + 1)))}")


if __name__ == "__main__":
    main()
