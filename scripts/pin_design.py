"""pin_design.py - draws a 1000x1500 Pinterest pin: photo, cream title card, brand strip.
layout: "top", "bottom" or "center" puts the title card in a different place for variety."""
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


def render(photo, title, kicker, brand, credit, layout="top"):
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
    card_y = {"top": 90, "bottom": H - card_h - 230, "center": (H - card_h) // 2 - 60}[layout]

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


