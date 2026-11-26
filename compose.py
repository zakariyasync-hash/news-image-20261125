#!/usr/bin/env python3
"""Compose the 25 November 2026 one-page news image.

Reads the four generated photos in assets/, lays out a newspaper front
page (masthead, lead story, three columns, markets strip, ticker, footer)
and writes a deterministic 1024x1024 JPEG to entry.png in this directory
(or to the directory given as argv[1]).

Determinism: fixed fonts, fixed geometry, fixed JPEG quality and no
metadata, so repeated runs produce byte-identical output.
"""
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

NAVY = (15, 30, 58)
NAVY_LIGHT = (24, 48, 88)
GOLD = (212, 175, 55)
RED = (178, 34, 34)
INK = (20, 20, 20)
GREY = (90, 90, 90)
PAPER = (250, 248, 243)
CARD = (255, 255, 255)
RULE = (200, 196, 188)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 54)
F_DATE = font("DejaVuSans-Bold.ttf", 22)
F_KICKER = font("DejaVuSans-Bold.ttf", 15)
F_HEAD = font("DejaVuSerif-Bold.ttf", 30)
F_HEAD_SM = font("DejaVuSerif-Bold.ttf", 21)
F_DECK = font("DejaVuSans.ttf", 16)
F_DECK_SM = font("DejaVuSans.ttf", 13)
F_STRIP = font("DejaVuSans-Bold.ttf", 14)
F_TICK = font("DejaVuSans.ttf", 15)
F_FOOT = font("DejaVuSans.ttf", 12)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning lines that fit inside width pixels."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, spacing=4):
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def cover(img, w, h):
    """Centre-crop an image to fill w x h exactly."""
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    img = img.resize((round(iw * scale), round(ih * scale)), Image.LANCZOS)
    left = (img.width - w) // 2
    top = (img.height - h) // 2
    return img.crop((left, top, left + w, top + h))


def load(name):
    path = os.path.join(ROOT, "assets", name)
    return Image.open(path).convert("RGB")


def build(out_path):
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead -------------------------------------------------
    d.rectangle([0, 0, W, 116], fill=NAVY)
    d.rectangle([0, 116, W, 120], fill=GOLD)
    d.text((24, 14), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=(255, 255, 255))
    d.text((24, 78), "WEDNESDAY  \u00b7  25 NOVEMBER 2026", font=F_DATE, fill=GOLD)
    d.text((700, 82), "ONE DAY \u00b7 ONE PAGE", font=F_KICKER, fill=(180, 195, 220))

    # ---- Lead story: Houthi strikes on Saudi Arabia --------------
    lead = cover(load("lead-riyadh.webp"), 600, 330)
    page.paste(lead, (24, 136))
    d.rectangle([24, 136, 624, 466], outline=RULE, width=2)
    lx = 648
    d.text((lx, 140), "MIDDLE EAST", font=F_KICKER, fill=RED)
    y = draw_wrapped(d, lx, 164,
                     "Houthis strike Saudi oil hub and Riyadh tower",
                     F_HEAD, 352, INK, spacing=5)
    y = draw_wrapped(d, lx, y + 8,
                     "Yemen's Houthis said on Wednesday they had "
                     "attacked the Ras Tanura oil refinery and "
                     "Riyadh's financial district. Saudi air "
                     "defences intercepted four drones over Ras "
                     "Tanura; 11 people were wounded in Tuesday's "
                     "strike on a tower in the capital.",
                     F_DECK, 352, (50, 50, 50), spacing=5)
    d.text((lx, 440), "Sources: Reuters, 25 Nov 2026", font=F_FOOT, fill=GREY)

    d.line([24, 484, 1000, 484], fill=RULE, width=2)

    # ---- Three columns -------------------------------------------
    cols = [
        ("UNITED STATES", "huawei-court.webp",
         "Huawei guilty on 10 of 12 counts",
         "A Brooklyn jury convicted Huawei of bank fraud, wire "
         "fraud and stealing US trade secrets, but acquitted "
         "it of racketeering."),
        ("SPACE", "shenzhou-space.webp",
         "Pakistan's first astronaut reaches China's station",
         "Shenzhou-24 carried Muhammad Zeeshan Ali \u2014 the first "
         "foreign astronaut aboard China's Tiangong station."),
        ("MARKETS", "markets-red.webp",
         "Tariff fears and AI slide sink Asian stocks",
         "Fresh US tariff threats and a fading tech rally hit "
         "Asia: Seoul fell as much as 5.3%, Tokyo 2.9%. The "
         "Nasdaq dropped 1.5%."),
    ]
    cx = 24
    for kicker, img_name, head, deck in cols:
        d.rectangle([cx, 500, cx + 312, 806], fill=CARD, outline=RULE, width=1)
        photo = cover(load(img_name), 312, 140)
        page.paste(photo, (cx, 500))
        d.text((cx + 12, 648), kicker, font=F_KICKER, fill=RED)
        y = draw_wrapped(d, cx + 12, 668, head, F_HEAD_SM, 288, INK, spacing=3)
        draw_wrapped(d, cx + 12, y + 6, deck, F_DECK_SM, 288, (50, 50, 50), spacing=3)
        cx += 332

    # ---- Markets strip -------------------------------------------
    d.rectangle([24, 820, 1000, 874], fill=NAVY_LIGHT)
    d.text((40, 836), "MARKETS  \u00b7  25 NOV", font=F_STRIP, fill=GOLD)
    d.text((240, 836),
           "KOSPI \u22125.3%   NIKKEI \u22122.9%   NASDAQ \u22121.5%   "
           "NVIDIA \u22125.9%   BRENT $90.97   BTC $59,258",
           font=F_STRIP, fill=(255, 255, 255))

    # ---- Ticker: also today --------------------------------------
    d.text((24, 888), "ALSO TODAY", font=F_KICKER, fill=RED)
    ticker = (
        "Puigdemont to return to Spain on 12 December after a decade in exile  \u00b7  "
        "Bangladesh garment workers protest as minimum wage rises to 17,000 taka  \u00b7  "
        "UK energy bills to rise 26% from January  \u00b7  "
        "Kilmar \u00c1brego Garc\u00eda leaves the US for Spain  \u00b7  "
        "BepiColombo enters orbit around Mercury  \u00b7  "
        "Colombian police free 20 hostages held 17 hours"
    )
    draw_wrapped(d, 24, 910, ticker, F_TICK, 976, (50, 50, 50), spacing=4)

    # ---- Footer ---------------------------------------------------
    d.line([24, 984, 1000, 984], fill=RULE, width=1)
    d.text((24, 992),
           "The World in One Page \u2014 25 November 2026 \u00b7 "
           "Reporting: Reuters, AP, BBC, CNN \u00b7 Images: AI-generated illustrations",
           font=F_FOOT, fill=GREY)

    page.save(out_path, "JPEG", quality=88, optimize=True)
    return out_path


def validate(out_path):
    """Gate check: the file must be a whole JPEG, 1024x1024, under 1 MiB."""
    size = os.path.getsize(out_path)
    with Image.open(out_path) as im:
        assert im.size == (W, H), f"bad dimensions {im.size}"
        assert im.format == "JPEG", f"bad format {im.format}"
    assert size <= 1048576, f"too large: {size} bytes"
    with open(out_path, "rb") as fh:
        head = fh.read(2)
    assert head == b"\xff\xd8", "not a JPEG"
    return size


if __name__ == "__main__":
    dest_dir = sys.argv[1] if len(sys.argv) > 1 else ROOT
    os.makedirs(dest_dir, exist_ok=True)
    out = os.path.join(dest_dir, "entry.png")
    build(out)
    nbytes = validate(out)
    print("wrote", out, nbytes, "bytes (validated)")
