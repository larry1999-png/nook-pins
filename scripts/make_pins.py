#!/usr/bin/env python3
"""
make_pins.py - builds a month of Pinterest pins for the reading-nook account.

For every pin in content/<month>.json it:
  1. searches Pexels for a portrait photo (skipping photos already used),
  2. draws the pin design on top (title card, brand strip, photo credit),
  3. saves it to pins/<date>.jpg,
then writes pinterest_<month>.csv, ready for Pinterest's "Bulk create Pins" upload.

Environment:
  PEXELS_API_KEY   required (free key from pexels.com/api)
  REPO             owner/name of this GitHub repo (must be PUBLIC so Pinterest can fetch images)
  AMAZON_TAG       Amazon Associates tracking ID, e.g. thebigpetshop-20
  MONTH            plan file to build, e.g. 2027-01 (defaults to the newest file in content/)
  BRANCH           defaults to main
  LOCAL_PHOTO      optional: path to a photo to use instead of Pexels (for previews)
"""
import csv
import io
import json
import os
import sys
import textwrap
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1000, 1500
CREAM = (250, 245, 236)
INK = (43, 36, 31)
ACCENT = (150, 92, 62)
DISCLOSURE = "#ad As an Amazon Associate I earn from qualifying purchases."


def font(name, size, weight):
    f = ImageFont.truetype(str(ROOT / "fonts" / name), size)
    f.set_variation_by_name(weight)
    return f


def cover(img, w, h):
    """Scale and centre-crop img to exactly w x h."""
    r = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def wrap_to_width(draw, text, fnt, max_w):
    words, lines, line = text.split(), [], ""
    for wd in words:
        test = (line + " " + wd).strip()
        if draw.textlength(test, font=fnt) <= max_w:
            line = test
        else:
            lines.append(line)
            line = wd
    if line:
        lines.append(line)
    return lines


def render(photo, title, kicker, brand, credit):
    base = cover(photo.convert("RGB"), W, H)
    draw = ImageDraw.Draw(base)

    # Title card: cream panel near the top with a thin accent rule
    pad, card_x, card_w = 56, 70, W - 140
    title_f = font("PlayfairDisplay.ttf", 76, "Bold")
    kicker_f = font("Inter.ttf", 26, "SemiBold")
    lines = wrap_to_width(draw, title, title_f, card_w - 2 * pad)
    while len(lines) > 3:  # shrink long titles
        title_f = font("PlayfairDisplay.ttf", title_f.size - 6, "Bold")
        lines = wrap_to_width(draw, title, title_f, card_w - 2 * pad)
    line_h = int(title_f.size * 1.15)
    card_h = pad + 34 + 26 + len(lines) * line_h + pad - 10
    card_y = 90

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (card_x + 6, card_y + 10, card_x + card_w + 6, card_y + card_h + 10), 28, fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    base = Image.alpha_composite(base.convert("RGBA"), shadow)
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle((card_x, card_y, card_x + card_w, card_y + card_h), 28, fill=CREAM + (246,))

    y = card_y + pad - 6
    draw.text((W // 2, y), kicker.upper(), font=kicker_f, fill=ACCENT, anchor="mt")
    y += 34
    draw.line((W // 2 - 40, y + 4, W // 2 + 40, y + 4), fill=ACCENT, width=3)
    y += 26
    for ln in lines:
        draw.text((W // 2, y), ln, font=title_f, fill=INK, anchor="mt")
        y += line_h

    # Bottom brand strip with a soft fade behind it
    fade = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    for i in range(260):
        fd.line((0, i, W, i), fill=(20, 14, 10, int(170 * (i / 260) ** 1.6)))
    base.alpha_composite(fade, (0, H - 260))
    draw = ImageDraw.Draw(base)
    brand_f = font("PlayfairDisplay.ttf", 40, "SemiBold")
    small_f = font("Inter.ttf", 20, "Regular")
    draw.text((W // 2, H - 92), brand, font=brand_f, fill=CREAM, anchor="mm")
    draw.text((W // 2, H - 44), credit, font=small_f, fill=(235, 228, 218), anchor="mm")
    return base.convert("RGB")


def pexels_photo(query, used, api_key):
    import requests
    r = requests.get(
        "https://api.pexels.com/v1/search",
        params={"query": query, "orientation": "portrait", "per_page": 40},
        headers={"Authorization": api_key}, timeout=30)
    r.raise_for_status()
    for p in r.json().get("photos", []):
        if str(p["id"]) in used:
            continue
        img = requests.get(p["src"]["large2x"], timeout=60)
        img.raise_for_status()
        return Image.open(io.BytesIO(img.content)), p
    raise RuntimeError(f"No unused Pexels photo for '{query}' - change the query in the plan")


def check_rotation(plan, month):
    """Every pin must be a different sub-niche, the same board can't run on back-to-back days,
    and a sub-niche used in either of the previous two months is only a warning."""
    subs = [p["sub_niche"] for p in plan["pins"]]
    dupes = sorted({s for s in subs if subs.count(s) > 1})
    if dupes:
        sys.exit(f"Sub-niche used twice this month: {', '.join(dupes)}")
    boards = [p["board"] for p in plan["pins"]]
    for i in range(1, len(boards)):
        if boards[i] == boards[i - 1]:
            sys.exit(f"Pins {i} and {i + 1} are both on '{boards[i]}' - reorder so boards alternate")
    earlier = sorted(f for f in (ROOT / "content").glob("*.json") if f.stem < month)[-2:]
    recent = {p["sub_niche"] for f in earlier for p in json.loads(f.read_text())["pins"]}
    for s in subs:
        if s in recent:
            print(f"warning: '{s}' was also used in the last two months")


def amazon_link(query, tag):
    return "https://www.amazon.com/s?" + urllib.parse.urlencode({"k": query, "tag": tag})


def description(story, call_to_action):
    text = f"{story}\n\n{call_to_action}\n\n{DISCLOSURE}"
    if len(text) > 500:
        raise ValueError(f"Description is {len(text)} characters (max 500): {story[:40]}...")
    return text


def main():
    plans = sorted((ROOT / "content").glob("*.json"))
    month = os.environ.get("MONTH") or plans[-1].stem
    plan = json.loads((ROOT / "content" / f"{month}.json").read_text())
    tag = os.environ.get("AMAZON_TAG") or plan.get("amazon_tag", "")
    repo = os.environ.get("REPO") or "OWNER/REPO"
    branch = os.environ.get("BRANCH") or "main"
    api_key = os.environ.get("PEXELS_API_KEY", "")
    local = os.environ.get("LOCAL_PHOTO")
    if not tag:
        sys.exit("Set AMAZON_TAG (your Amazon Associates tracking ID).")
    if not api_key and not local:
        sys.exit("Set PEXELS_API_KEY.")

    check_rotation(plan, month)

    used_path = ROOT / "used_photos.json"
    used = json.loads(used_path.read_text()) if used_path.exists() else {}
    start = date.fromisoformat(plan["start_date"])
    rows = []

    for i, pin in enumerate(plan["pins"]):
        day = start + timedelta(days=i)
        out = ROOT / "pins" / f"{day.isoformat()}.jpg"
        if local:
            photo, credit = Image.open(local), "Photo: Pexels"
        elif out.exists() and pin.get("photo_id"):
            photo, credit = None, None  # already made on an earlier run
        else:
            photo, meta = pexels_photo(pin["pexels_query"], used, api_key)
            credit = f"Photo: {meta['photographer']} / Pexels"
            used[str(meta["id"])] = day.isoformat()
            pin["photo_id"] = meta["id"]
            pin["photo_credit"] = credit
        if photo is not None:
            render(photo, pin["title"], pin["kicker"], plan["brand"], credit).save(out, "JPEG", quality=88)
            print(f"made {out.name}: {pin['title']}")

        rows.append({
            "Title": pin["title"][:100],
            "Media URL": f"https://raw.githubusercontent.com/{repo}/{branch}/pins/{out.name}",
            "Pinterest board": pin["board"],
            "Thumbnail": "",
            "Description": description(pin["story"], plan["call_to_action"]),
            "Link": amazon_link(pin["amazon_query"], tag),
            # 01:00 UTC = 8pm US Eastern, the evening scroll
            "Publish date": f"{(day + timedelta(days=1)).isoformat()}T01:00:00",
            "Keywords": pin.get("keywords", ""),
        })

    if not local:
        used_path.write_text(json.dumps(used, indent=2) + "\n")
        (ROOT / "content" / f"{month}.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
    csv_path = ROOT / f"pinterest_{month}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    print(f"wrote {csv_path.name} with {len(rows)} pins")


if __name__ == "__main__":
    main()
