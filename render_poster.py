#!/usr/bin/env python3
"""Draw the front page of THE DAILY GLOBE for Friday 4 December 2026.

A newspaper front page: masthead, one lead story and six boxed stories,
each with a small flat illustration drawn with Pillow primitives.
No photographs, no network, fully deterministic output.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1024, 1024
PAPER = (247, 241, 224)      # warm newsprint
INK = (26, 26, 26)           # near-black
RED = (164, 30, 34)          # headline red
NAVY = (31, 78, 121)         # illustration blue
BLUE = (47, 117, 181)        # lighter blue
GREY = (90, 84, 72)          # footer grey
GREEN = (46, 125, 50)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_spaced(draw, cx, y, text, fnt, fill, tracking=6):
    """Draw text centred on cx with extra letter tracking."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def tag(draw, x, y, label, fill=INK):
    """Black pill with white label; returns the pill width."""
    fnt = SANS_B(15)
    tw = draw.textlength(label, font=fnt)
    pad, h = 10, 26
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + h], radius=4, fill=fill)
    draw.text((x + pad, y + 5), label, font=fnt, fill=PAPER)
    return tw + 2 * pad


def headline_block(draw, x, y, max_w, text, size, leading=None):
    """Draw a wrapped bold serif headline; returns y after the block."""
    fnt = SERIF_B(size)
    leading = leading or int(size * 1.12)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=INK)
        y += leading
    return y


def body_block(draw, x, y, max_w, text, size=19, leading=None):
    """Draw a wrapped sans body; returns y after the block."""
    fnt = SANS(size)
    leading = leading or int(size * 1.32)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=INK)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_parliament(d, x, y, s):
    """A domed parliament building, s = width in px."""
    h = int(s * 0.62)
    d.rectangle([x, y + h - 10, x + s, y + h], fill=INK)                    # base
    d.rectangle([x + 6, y + h - 22, x + s - 6, y + h - 10], fill=INK)       # step
    for i in range(5):                                                       # columns
        cx = x + 14 + i * (s - 28) / 4
        d.rectangle([cx - 5, y + 40, cx + 5, y + h - 22], fill=NAVY)
    d.polygon([(x + 8, y + 42), (x + s / 2, y + 12), (x + s - 8, y + 42)],
              fill=NAVY)                                                     # pediment
    d.pieslice([x + s / 2 - 18, y - 6, x + s / 2 + 18, y + 30],
               180, 360, fill=RED)                                          # dome
    d.rectangle([x + s / 2 - 2, y - 12, x + s / 2 + 2, y - 6], fill=RED)   # finial


def icon_chip(d, x, y, s):
    """A microchip with pins."""
    pin = 8
    for i in range(3):
        off = 12 + i * (s - 24) / 2
        d.rectangle([x + off, y - pin, x + off + 10, y], fill=INK)
        d.rectangle([x + off, y + s, x + off + 10, y + s + pin], fill=INK)
        d.rectangle([x - pin, y + off, x, y + off + 10], fill=INK)
        d.rectangle([x + s, y + off, x + s + pin, y + off + 10], fill=INK)
    d.rectangle([x, y, x + s, y + s], fill=NAVY)
    d.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                fill=BLUE)
    d.rectangle([x + s * 0.38, y + s * 0.38, x + s * 0.62, y + s * 0.62],
                fill=PAPER)


def icon_sun(d, x, y, s):
    """A blazing sun."""
    cx, cy, r = x + s / 2, y + s / 2, s * 0.30
    for k in range(8):
        ang = k * math.pi / 4
        x1 = cx + (r + 4) * math.cos(ang)
        y1 = cy + (r + 4) * math.sin(ang)
        x2 = cx + (r + 16) * math.cos(ang)
        y2 = cy + (r + 16) * math.sin(ang)
        d.line([x1, y1, x2, y2], fill=RED, width=5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55],
              fill=(255, 176, 66))


def icon_quake(d, x, y, s):
    """Two shaken buildings over a cracked ground."""
    h = int(s * 0.78)
    d.polygon([(x + 4, y + h), (x + 14, y + 4), (x + 54, y + 10),
               (x + 48, y + h)], fill=NAVY)
    d.polygon([(x + s - 56, y + h), (x + s - 48, y + 12), (x + s - 6, y + 4),
               (x + s - 14, y + h)], fill=INK)
    for wx, wy in [(x + 24, y + 26), (x + 36, y + 42), (x + s - 36, y + 30)]:
        d.rectangle([wx, wy, wx + 8, wy + 8], fill=PAPER)
    pts = [(x, y + h), (x + s * 0.25, y + h - 8), (x + s * 0.45, y + h + 4),
           (x + s * 0.65, y + h - 8), (x + s * 0.85, y + h + 2), (x + s, y + h - 6)]
    d.line(pts, fill=RED, width=5, joint="curve")


def icon_document(d, x, y, s):
    """A legal document with a red seal."""
    h = int(s * 0.78)
    d.rectangle([x, y, x + s, y + h], fill=(255, 255, 255), outline=INK, width=3)
    d.polygon([(x + s - 18, y), (x + s, y + 18), (x + s - 18, y + 18)],
              fill=GREY)
    for i, lw in enumerate([s * 0.62, s * 0.72, s * 0.55]):
        d.line([x + 12, y + 22 + i * 16, x + 12 + lw, y + 22 + i * 16],
               fill=INK, width=4)
    cx, cy = x + s - 26, y + h - 26
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=RED)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=PAPER, width=2)


def icon_broken_ring(d, x, y, s):
    """A peace ring broken in two."""
    cx, cy, r = x + s / 2, y + s / 2, s * 0.36
    d.arc([cx - r, cy - r, cx + r, cy + r], 40, 320, fill=NAVY, width=7)
    d.line([cx + r * 0.62, cy - r * 0.75, cx + r * 0.95, cy - r * 0.25,
            cx + r * 0.55, cy - r * 0.05], fill=RED, width=5, joint="curve")
    d.line([cx - r * 0.2, cy + r * 0.55, cx + r * 0.25, cy + r * 0.75],
           fill=GREEN, width=4)
    d.ellipse([cx - r * 0.32, cy + r * 0.42, cx - r * 0.02, cy + r * 0.62],
              fill=GREEN)
    d.ellipse([cx + r * 0.05, cy + r * 0.58, cx + r * 0.35, cy + r * 0.78],
              fill=GREEN)


def icon_pi(d, x, y, s):
    """Pi over the first primes."""
    fnt = SERIF_B(int(s * 0.58))
    d.text((x + s * 0.22, y - 4), "\u03c0", font=fnt, fill=NAVY)
    fnt2 = SANS_B(int(s * 0.17))
    d.text((x + s * 0.14, y + s * 0.62), "2·3·5·7", font=fnt2, fill=RED)


ICONS = {
    "parliament": icon_parliament,
    "chip": icon_chip,
    "sun": icon_sun,
    "quake": icon_quake,
    "document": icon_document,
    "ring": icon_broken_ring,
    "pi": icon_pi,
}

LEAD = {
    "tag": "LEAD  ·  NEW DELHI",
    "headline": "India clears women's quota and a bigger parliament",
    "body": ("The Rajya Sabha passes three bills 177-65: the Lok Sabha grows to "
             "850 seats and a third of them are reserved for women. Half of the "
             "states must now ratify the change."),
    "icon": "parliament",
}

STORIES = [
    {
        "tag": "CAPITOL HILL",
        "headline": "Nvidia chief admits chip smuggling",
        "body": ("Jensen Huang tells a Senate panel computers with Nvidia's AI "
                 "chips are being smuggled out."),
        "icon": "chip",
    },
    {
        "tag": "CLIMATE",
        "headline": "Strongest El Niño on record",
        "body": ("The UN says the Pacific warming is the strongest since 1950 "
                 "and will last well into 2027."),
        "icon": "sun",
    },
    {
        "tag": "TÜRKİYE",
        "headline": "Quake rattles Turkey, felt in Ankara",
        "body": ("A 5.5 tremor hits İskilip in Çorum at 3:01 p.m.; homes "
                 "damaged, no deaths reported."),
        "icon": "quake",
    },
    {
        "tag": "WASHINGTON",
        "headline": "Senate sends Epstein bill to Trump",
        "body": ("Passed unanimously, it lets survivors and states sue for "
                 "records the Justice Dept. withholds."),
        "icon": "document",
    },
    {
        "tag": "SUDAN",
        "headline": "UAE quits Sudan peace group",
        "body": ("Abu Dhabi leaves the four-nation Quad at once, saying its "
                 "call for a ceasefire won no consensus."),
        "icon": "ring",
    },
    {
        "tag": "SCIENCE",
        "headline": "Riemann $1m prize in doubt",
        "body": ("The Clay Institute has yet to decide if an AI-assisted proof "
                 "wins the 167-year-old problem's prize."),
        "icon": "pi",
    },
]


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 30                      # side margin
    right = W - mx

    # ---- masthead
    d.text((W / 2, 14), "THE DAILY GLOBE", font=SERIF_B(64),
           fill=INK, anchor="ma")
    d.rectangle([mx, 96, right, 100], fill=RED)
    draw_spaced(d, W / 2, 108, "FRIDAY 4 DECEMBER 2026", SANS_B(23), RED, 5)
    d.rectangle([mx, 140, right, 142], fill=INK)
    d.rectangle([mx, 145, right, 146], fill=INK)

    # ---- lead story
    ly, lh = 158, 236
    d.rectangle([mx, ly, right, ly + lh], outline=INK, width=2)
    tag(d, mx + 14, ly + 12, LEAD["tag"], fill=RED)
    hy = headline_block(d, mx + 14, ly + 48, 600, LEAD["headline"], 37)
    body_block(d, mx + 14, hy + 8, 600, LEAD["body"], 20)
    ICONS[LEAD["icon"]](d, right - 250, ly + 62, 210)

    # ---- story grid, 3 x 2
    gy, gh, gap = 406, 256, 12
    bw = (right - mx - 2 * gap) // 3
    for i, st in enumerate(STORIES):
        col, row = i % 3, i // 3
        x = mx + col * (bw + gap)
        y = gy + row * (gh + gap)
        d.rectangle([x, y, x + bw, y + gh], outline=INK, width=2)
        tag(d, x + 10, y + 10, st["tag"])
        ICONS[st["icon"]](d, x + bw - 96, y + 40, 76)
        hy = headline_block(d, x + 12, y + 122, bw - 24, st["headline"], 24)
        body_block(d, x + 12, hy + 6, bw - 24, st["body"], 16)

    # ---- footer
    fy = gy + 2 * gh + gap + 14
    d.rectangle([mx, fy, right, fy + 2], fill=INK)
    d.text((mx, fy + 10),
           "ALSO: US senators see a path to a funding deal before the 11 Dec. "
           "shutdown deadline. — Reuters",
           font=SANS(16), fill=INK)
    d.text((mx, fy + 34),
           "Sources: The Hindu · Al Jazeera · Reuters · AP · CNN · BBC — full "
           "list in SOURCES.md. Drawn by a program; no photographs.",
           font=SANS(15), fill=GREY)
    return img


def main():
    img = draw_page()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
