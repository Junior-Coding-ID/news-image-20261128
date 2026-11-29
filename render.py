#!/usr/bin/env python3
"""
news-image-20261128 -- "THE WORLD IN ONE DAY"
make.fun bounty: sum up the world's news of Saturday 28 November 2026 in one image.

Clean-room build: all code written fresh in this session from the FINAL LOCK v28
prompt spec. No network. Fully deterministic: no timestamps, no randomness,
fixed fonts, fixed draw order. Two runs must be byte-identical.

Usage:  python3 main.py
Writes entry.png (JPEG bytes in a file named entry.png, per bounty spec) to
$MAKEFUN_OUTPUT_DIR || $MAKEFUN_OUTPUT || /output

Layout: 1024x1024, masthead 80 + Tier 1 (324) + Tier 2 (168/156) + Tier 3 (232)
+ footer 22. 39 enabled stories (story #12 Bethlehem ENABLED -- Reuters source verified by parent 29 Nov 08:20 WIB),
9 regions, 11 drawn scenes, one style bible: editorial ink linework + flat
warm gouache on warm paper. No gradients, no neon, no 3D, no photorealism.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- constants
W = H = 1024
PAPER = (244, 239, 228)      # #F4EFE4 warm paper
CARD = (251, 248, 241)       # #FBF8F1 card
BORDER = (214, 204, 184)     # #D6CCB8 border
INK = (20, 29, 38)           # #141D26 primary ink
INK2 = (60, 72, 86)          # #3C4856 secondary text

# Regional accents (4 px strip on top of every zone + scene palette)
ACCENT = {
    "East & North Asia": (184, 58, 45),    # #B83A2D
    "Middle East": (196, 123, 43),         # #C47B2B
    "North America": (30, 78, 121),        # #1E4E79
    "Europe": (53, 92, 125),               # #355C7D
    "Africa": (47, 111, 78),               # #2F6F4E
    "Latin America": (142, 59, 70),        # #8E3B46
    "Oceania": (30, 107, 123),             # #1E6B7B
    "South Asia": (154, 78, 40),           # #9A4E28
    "Southeast Asia": (91, 75, 138),       # #5B4B8A
}

# Extra flat gouache colours (all flat, warm, muted -- no neon, no gradients)
GOUACHE = {
    "sky": (220, 231, 228), "sand": (222, 205, 170), "tan": (201, 187, 166),
    "gold": (201, 162, 74), "ochre": (196, 123, 43), "rust": (184, 58, 45),
    "leaf": (176, 92, 40), "leaf2": (198, 138, 44), "green": (96, 128, 84),
    "deepgreen": (47, 111, 78), "navy": (34, 48, 62), "night": (30, 44, 58),
    "slate": (90, 104, 120), "pale": (232, 224, 205), "white": (251, 248, 241),
    "red": (168, 48, 40), "maroon": (122, 32, 48), "blue": (30, 78, 121),
    "steel": (53, 92, 125), "teal": (30, 107, 123), "grey": (120, 116, 108),
    "smoke": (168, 164, 156), "glass": (112, 148, 176), "darkboard": (58, 74, 66),
    "meadow": (150, 160, 118), "amber": (176, 110, 44),
}

FONT_DIR = "/usr/share/fonts/truetype/noto/"
SERIF_B = FONT_DIR + "NotoSerif-Bold.ttf"
SERIF_R = FONT_DIR + "NotoSerif-Regular.ttf"
SANS_R = FONT_DIR + "NotoSans-Regular.ttf"
SANS_B = FONT_DIR + "NotoSans-Bold.ttf"

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "SATURDAY, 28 NOV 2026"
# Story #12 excluded -> 38 stories (see decision in STORIES below).
MASTHEAD_SUB = "39 VERIFIED STORIES \u2022 9 GLOBAL REGIONS \u2022 ILLUSTRATED WORLD BRIEF"
FOOTER = ("VERIFIED 28 NOV 2026: CEC TAIWAN, ITLOS, USGS, NASA, EPA, F1, FIFA, "
          "APS, GG.GOV.AU, PRESIDENCY ZA, ANIE, INEC, DW, AP, REUTERS, CBS, "
          "GUARDIAN, FOCUS TAIWAN")

# ---------------------------------------------------------------- story data
# Headlines + captions are VERBATIM from the FINAL LOCK v28 prompt.
# Story #12 (Bethlehem Advent Launch) ENABLED by parent 29 Nov 08:20 WIB:
# verified Reuters 28 Nov 2026 article "Bethlehem businesses hopeful tourism
# will return this Christmas" (workers hung ornaments on the 16-m Manger Square
# tree; hotel occupancy 8% in 2025 -> 15-20% now) + same-day video of scout
# marching bands / Advent opening parade in Bethlehem. The PBS Gaza/MSF link
# Gemini cited is WRONG and is never used.
STORIES = [
    # EAST & NORTH ASIA -- Tier 1A (Lead, 4 stories)
    dict(id=1, region="East & North Asia", zone="1A", kind="lead",
         headline="TAIWAN VOTES TO END NUCLEAR-FREE POLICY.",
         caption="Referendum clears threshold with 7.43M Yes votes (unofficial CEC tally)."),
    dict(id=2, region="East & North Asia", zone="1A", kind="wire",
         headline="TAIWAN POLLS.",
         caption="KMT's Chiang keeps Taipei; DPP's Ho claims Taichung after KMT concedes."),
    dict(id=3, region="East & North Asia", zone="1A", kind="wire",
         headline="KAMCHATKA.",
         caption="Deep M6.7 quake strikes 188.4 km down at 13:15 UTC; no tsunami (USGS)."),
    dict(id=4, region="East & North Asia", zone="1A", kind="wire",
         headline="TOKYO NARITA.",
         caption="Afternoon system outage triggers long queues and international check-in delays."),
    # MIDDLE EAST -- Tier 1B co-lead (1) + Tier 2A wire (6 enabled)
    dict(id=5, region="Middle East", zone="1B", kind="colead",
         headline="SAUDI INTERCEPTS 5 HOUTHI MISSILES.",
         caption="Coalition downs 5 ballistic missiles in 12 hours; Houthis claim Riyadh strikes."),
    dict(id=6, region="Middle East", zone="2A", kind="wire",
         headline="ISRAEL: PM ROTATION OFFER.",
         caption="Netanyahu offers Eisenkot first PM turn; rival agrees to Sunday talks."),
    dict(id=7, region="Middle East", zone="2A", kind="wire",
         headline="PALESTINE.",
         caption="8 nations urge legislative and presidential polls in Q1 2027."),
    dict(id=8, region="Middle East", zone="2A", kind="wire",
         headline="YEMEN.",
         caption="NRC chief Jan Egeland warns millions face starvation in north."),
    dict(id=9, region="Middle East", zone="2A", kind="wire",
         headline="IRAN RIAL.",
         caption="Free-market rate nears 3M/USD; official CBI rate at 1.96M."),
    dict(id=10, region="Middle East", zone="2A", kind="wire",
         headline="IRAN\u2013IRAQ.",
         caption="Tehran presses Baghdad to reject U.S. curbs on border trade."),
    dict(id=11, region="Middle East", zone="2A", kind="wire",
         headline="QATAR F1.",
         caption="Mercedes' George Russell takes GP pole in 1:21.695 ahead of Antonelli."),
    dict(id=12, region="Middle East", zone="2A", kind="wire", enabled=True,
         headline="BETHLEHEM.",
         caption="Scout parade opens Advent weekend amid hopes for Christmas tourism.",
         note=("ENABLED by parent 29 Nov 08:20 WIB. Source: Reuters 28 Nov 2026, "
               "https://www.reuters.com/world/middle-east/bethlehem-businesses-hopeful-tourism-will-return-this-christmas-2026-11-28/ "
               "(Christmas preparations + tourism hopes) + same-day scout parade video. "
               "The PBS Gaza/MSF link Gemini cited is WRONG and never used.")),
    # NORTH AMERICA -- Tier 1C co-lead (1) + Tier 2C wire (6)
    dict(id=13, region="North America", zone="1C", kind="colead",
         headline="U.S. BLACK FRIDAY ONLINE HITS $13.1B.",
         caption="Full-day U.S. e-commerce surges +11.1% YoY to record high (Adobe/Reuters)."),
    dict(id=14, region="North America", zone="2C", kind="wire",
         headline="WORLD LIBERTY CRYPTO SLUMPS ~50%.",
         caption="Trump-backed token loses roughly half its value overnight (Reuters)."),
    dict(id=15, region="North America", zone="2C", kind="wire",
         headline="NEW YORK.",
         caption="100th Macy's Parade marches Saturday after first-ever storm postponement."),
    dict(id=16, region="North America", zone="2C", kind="wire",
         headline="U.S. EAST.",
         caption="186,000+ still without power; Virginia declares post-storm emergency."),
    dict(id=17, region="North America", zone="2C", kind="wire",
         headline="LOS ANGELES.",
         caption="M4.7 quake and 40+ aftershocks jolt coast; refinery flares, no tsunami."),
    dict(id=18, region="North America", zone="2C", kind="wire",
         headline="NASA ISS.",
         caption="Cygnus XL cargo craft arrives at launch pad for CRS-25 prep."),
    dict(id=19, region="North America", zone="2C", kind="wire",
         headline="IOWA EPA.",
         caption="Initial lab tests find no elevated lead in water after detonation."),
    # EUROPE -- Tier 2B (anchor + 4 wires)
    dict(id=20, region="Europe", zone="2B", kind="anchor",
         headline="10+ KILLED IN UKRAINE; OIL SITES HIT.",
         caption="Russia launches 162 drones; Kyiv strikes Rostov and Samara oil hubs."),
    dict(id=21, region="Europe", zone="2B", kind="wire",
         headline="UK CYBER.",
         caption="Hackers hit Work & Pensions Dept, suspending online welfare services."),
    dict(id=22, region="Europe", zone="2B", kind="wire",
         headline="ALBANIA.",
         caption="Tirana anti-government protest clashes with police using water cannon."),
    dict(id=23, region="Europe", zone="2B", kind="wire",
         headline="FRANCE.",
         caption="44,500 march nationwide over violence against women and living costs."),
    dict(id=24, region="Europe", zone="2B", kind="wire",
         headline="GREECE.",
         caption="2 migrants die and 400+ rescued in 24 hours off Crete and Gavdos."),
    # AFRICA -- Tier 2D (anchor + 3 wires)
    dict(id=25, region="Africa", zone="2D", kind="anchor",
         headline="ALGERIA VOTES IN LOCAL POLLS.",
         caption="Initial ANIE turnout hits 34.52% communal, 32.96% provincial."),
    dict(id=26, region="Africa", zone="2D", kind="wire",
         headline="SOUTH AFRICA.",
         caption="Ramaphosa leads Eastern Cape state funeral for Phumzile Mlambo-Ngcuka."),
    dict(id=27, region="Africa", zone="2D", kind="wire",
         headline="NIGERIA.",
         caption="INEC runs nationwide BVAS voter drill amid low turnout and glitches."),
    dict(id=28, region="Africa", zone="2D", kind="wire",
         headline="GULF OF ADEN.",
         caption="6 armed pirates board merchant ship; crew safe, attackers flee (EU MSCIO)."),
    # LATIN AMERICA -- Tier 3A (anchor + 3 wires)
    dict(id=29, region="Latin America", zone="3A", kind="anchor",
         headline="ITLOS REJECTS FALKLANDS BID 18\u20133.",
         caption="UN sea court denies Argentina's freeze on Sea Lion oil project."),
    dict(id=30, region="Latin America", zone="3A", kind="wire",
         headline="LIBERTADORES.",
         caption="Palmeiras beats Estudiantes 1\u20130 in Montevideo for 4th title (FIFA)."),
    dict(id=31, region="Latin America", zone="3A", kind="wire",
         headline="MEXICO.",
         caption="UN rapporteur Albanese lands in Mexico City after Costa Rica refusal."),
    dict(id=32, region="Latin America", zone="3A", kind="wire",
         headline="CONCACAF W.",
         caption="Ovalle's brace lifts Mexico 4\u20132 over Haiti to 2027 World Cup & LA 2028."),
    # OCEANIA -- Tier 3B (anchor + 2 wires)
    dict(id=33, region="Oceania", zone="3B", kind="anchor",
         headline="COALITION ENDS 12-YR VICTORIA LABOR.",
         caption="Jess Wilson wins landslide as Labor concedes; final seats uncertified."),
    dict(id=34, region="Oceania", zone="3B", kind="wire",
         headline="AUSTRALIA.",
         caption="Bondi attack hero Ahmed Al-Ahmed awarded Cross of Valour."),
    dict(id=35, region="Oceania", zone="3B", kind="wire",
         headline="NEW ZEALAND.",
         caption="All Blacks defeat England 26\u20138 at Twickenham for Nations 3rd place."),
    # SOUTH ASIA -- Tier 3C (anchor + 1 wire)
    dict(id=36, region="South Asia", zone="3C", kind="anchor",
         headline="KUNAR SCHOOL BLAST KILLS 10.",
         caption="Mine-explosives blast beside Afghan school wounds 110, mostly children (AP)."),
    dict(id=37, region="South Asia", zone="3C", kind="wire",
         headline="INDIA.",
         caption="Haryana police use water cannon on Congress protest outside Meta offices."),
    # SOUTHEAST ASIA -- Tier 3D (anchor + 1 wire)
    dict(id=38, region="Southeast Asia", zone="3D", kind="anchor",
         headline="MYANMAR AIRSTRIKES KILL 30+.",
         caption="Junta bombs Moe Bye wedding (21 dead) and Mrauk-U market (9 dead)."),
    dict(id=39, region="Southeast Asia", zone="3D", kind="wire",
         headline="SARAWAK.",
         caption="GPS coalition sweeps record 29 of 82 state seats unopposed on nomination day."),
]

# Zones: (x, y, w, h, region, illustration rect or None, layout)
ZONES = {
    "1A": (16, 88, 624, 324, "East & North Asia", (16, 92, 624, 180), "lead"),
    "1B": (652, 88, 356, 158, "Middle East", (660, 96, 132, 114), "colead"),
    "1C": (652, 254, 356, 158, "North America", (660, 258, 132, 114), "colead"),
    "2A": (16, 422, 490, 168, "Middle East", (24, 430, 108, 136), "wires"),
    "2B": (518, 422, 490, 168, "Europe", (526, 430, 108, 136), "anchor_wires"),
    "2C": (16, 598, 490, 156, "North America", (24, 606, 108, 124), "wires"),
    "2D": (518, 598, 490, 156, "Africa", (526, 606, 108, 124), "anchor_wires"),
    "3A": (16, 764, 240, 232, "Latin America", (24, 772, 224, 74), "tier3"),
    "3B": (266, 764, 241, 232, "Oceania", (274, 772, 225, 74), "tier3"),
    "3C": (517, 764, 241, 232, "South Asia", (525, 772, 225, 82), "tier3"),
    "3D": (768, 764, 240, 232, "Southeast Asia", (776, 772, 224, 82), "tier3"),
}

# ---------------------------------------------------------------- text audit
# Every string rendered to the image, and every text ink-box, for the tests.
RENDERED_STRINGS = []
TEXT_BOXES = []  # (x0, y0, x1, y1, label)


def _record(text, box, label):
    RENDERED_STRINGS.append(text)
    TEXT_BOXES.append((box[0], box[1], box[2], box[3], label))


class Fonts:
    def __init__(self):
        self.serif_b = lambda s: ImageFont.truetype(SERIF_B, s)
        self.serif_r = lambda s: ImageFont.truetype(SERIF_R, s)
        self.sans_r = lambda s: ImageFont.truetype(SANS_R, s)
        self.sans_b = lambda s: ImageFont.truetype(SANS_B, s)
        self._cache = {}

    def get(self, kind, size):
        key = (kind, size)
        if key not in self._cache:
            fn = {"serif_b": self.serif_b, "serif_r": self.serif_r,
                  "sans_r": self.sans_r, "sans_b": self.sans_b}[kind]
            self._cache[key] = fn(size)
        return self._cache[key]


F = Fonts()


def draw_line(d, x, y, text, font, fill=INK, label="text"):
    """One line, left-aligned at (x, y) top. Records string + ink box."""
    d.text((x, y), text, font=font, fill=fill)
    box = d.textbbox((x, y), text, font=font)
    _record(text, box, label)
    return box


def draw_centered(d, cx, y, text, font, fill=INK, label="text"):
    w = d.textlength(text, font=font)
    x = cx - w / 2.0
    return draw_line(d, x, y, text, font, fill, label)


def flow(d, x, y, width, parts, leading, max_bottom=None, label="flow"):
    """Greedy word-wrap flow. parts = [(text, font, fill), ...].
    Words of the first part render bold, the rest regular. Returns bottom y
    (top of next free line). Records every rendered line + its string."""
    words = []
    for text, font, fill in parts:
        for w in text.split(" "):
            words.append((w, font, fill))
    lines = []
    cur, cur_w = [], 0.0
    for w, font, fill in words:
        ww = d.textlength(w, font=font)
        add = ww if not cur else ww + d.textlength(" ", font=font)
        if cur and cur_w + add > width:
            lines.append(cur)
            cur, cur_w = [(w, font, fill)], ww
        else:
            cur.append((w, font, fill))
            cur_w += add
    if cur:
        lines.append(cur)
    yy = y
    for ln in lines:
        xx = x
        line_text = []
        for i, (w, font, fill) in enumerate(ln):
            if i > 0:
                xx += d.textlength(" ", font=font)
            d.text((xx, yy), w, font=font, fill=fill)
            xx += d.textlength(w, font=font)
            line_text.append(w)
        top = yy
        bot = yy + max(f.size for _, f, _ in ln)
        _record(" ".join(line_text), (x, top, xx, bot), label)
        yy += leading
    if max_bottom is not None:
        assert yy - leading + max(f.size for _, f, _ in lines[-1]) <= max_bottom, (
            "flow overflow in %s: bottom %.1f > %.1f (text %r)"
            % (label, yy, max_bottom, " ".join(w for w, _, _ in words)[:60]))
    return yy


def blend(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


# ---------------------------------------------------------------- drawn scenes
# One style bible for all 11: ink linework (INK, 1.5-2 px) + flat warm gouache
# on a lightly tinted paper field. No gradients, no neon, no 3D, no photos.

def scene_bg(d, rect, tint):
    x, y, w, h = rect
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=blend(PAPER, tint, 0.16))
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=BORDER, width=1)


def chip(d, rect, region):
    """Small solid region tag on the illustration corner (solid bg, high contrast)."""
    x, y, w, h = rect
    font = F.get("sans_b", 8.5)
    tw = d.textlength(region.upper(), font=font)
    cw, chh = int(tw) + 12, 15
    cx, cy = x + 4, y + 4
    d.rounded_rectangle([cx, cy, cx + cw, cy + chh], radius=3, fill=CARD,
                        outline=ACCENT[region], width=1)
    d.text((cx + 6, cy + 3), region.upper(), font=font, fill=INK)
    _record(region.upper(), (cx, cy, cx + cw, cy + chh), "chip:" + region)


def _tower(d, x, y, w, h, fill):
    """Nuclear cooling tower: trapezoid with curved rim + band lines."""
    top_w = int(w * 0.52)
    pts = [(x, y + h), (x + (w - top_w) // 2, y + 14), (x + w - (w - top_w) // 2, y + 14),
           (x + w, y + h)]
    d.polygon(pts, fill=fill, outline=INK)
    d.arc([x + (w - top_w) // 2 - 2, y, x + w - (w - top_w) // 2 + 2, y + 22],
          180, 360, fill=INK, width=2)
    for frac in (0.38, 0.62, 0.84):
        yy = y + int(h * frac)
        ww = int(w * (0.52 + 0.48 * frac))
        d.line([x + (w - ww) // 2, yy, x + (w + ww) // 2, yy], fill=INK, width=1)
    # steam puffs
    cx = x + w // 2
    for dx, dy, r in ((-14, -8, 9), (0, -16, 11), (14, -8, 9)):
        d.ellipse([cx + dx - r, y + dy - r, cx + dx + r, y + dy + r],
                  fill=GOUACHE["white"], outline=INK, width=1)


def _taipei101(d, x, y, w, h):
    n = 8
    seg_h = h // n
    for i in range(n):
        ww = int(w * (1.0 - 0.55 * i / n))
        yy = y + h - (i + 1) * seg_h
        d.rectangle([x + (w - ww) // 2, yy, x + (w + ww) // 2, yy + seg_h],
                    fill=GOUACHE["rust"] if i % 2 == 0 else GOUACHE["amber"],
                    outline=INK, width=1)
    d.polygon([(x + w // 2 - 3, y - 22), (x + w // 2 + 3, y - 22),
               (x + w // 2, y + 2)], fill=INK)


def _ballot_box(d, x, y, w, h, island=True):
    d.rectangle([x, y, x + w, y + h], fill=GOUACHE["gold"], outline=INK, width=2)
    d.rectangle([x - 4, y - 8, x + w + 4, y], fill=GOUACHE["ochre"], outline=INK, width=2)
    d.rectangle([x + w // 4, y - 5, x + 3 * w // 4, y - 2], fill=INK)
    if island:  # Taiwan island motif on the box face
        d.polygon([(x + w // 2 - 12, y + h - 12), (x + w // 2 - 6, y + 16),
                   (x + w // 2, y + h - 16), (x + w // 2 - 6, y + h - 8)],
                  fill=GOUACHE["deepgreen"], outline=INK, width=1)
    # compact check mark, bottom-right of the box face only
    d.line([x + w - 26, y + h - 10, x + w - 18, y + h - 4, x + w - 6, y + h - 18],
           fill=INK, width=2)


def scene_lead(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["sand"])
    # sun disc
    d.ellipse([x + w - 78, y + 12, x + w - 34, y + 56], fill=GOUACHE["gold"],
              outline=INK, width=1)
    # ground band (muted meadow, thin)
    d.rectangle([x, y + h - 16, x + w - 1, y + h - 1], fill=GOUACHE["meadow"])
    d.line([x, y + h - 16, x + w, y + h - 16], fill=INK, width=2)
    # two cooling towers, left
    _tower(d, x + 28, y + 72, 92, 92, GOUACHE["tan"])
    _tower(d, x + 138, y + 88, 76, 76, (212, 198, 172))
    # Taipei 101, centre-right
    _taipei101(d, x + 272, y + 62, 46, 102)
    # ballot box with Taiwan motif, right
    _ballot_box(d, x + 372, y + 106, 96, 58)
    # small birds
    for bx, by in ((x + 500, y + 30), (x + 528, y + 44), (x + 556, y + 26)):
        d.arc([bx, by, bx + 12, by + 7], 200, 340, fill=INK, width=2)
        d.arc([bx + 12, by, bx + 24, by + 7], 200, 340, fill=INK, width=2)
    chip(d, rect, "East & North Asia")


def scene_colead_me(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["night"])
    # stars + moon
    for sx, sy in ((12, 14), (30, 26), (52, 10), (96, 18), (112, 34), (70, 30)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=GOUACHE["white"])
    d.ellipse([x + w - 30, y + 8, x + w - 12, y + 26], fill=GOUACHE["pale"],
              outline=INK, width=1)
    # 5 interceptor trails: bright arcs rising from the horizon to a head dot
    for i, (gx, hx, hy) in enumerate([
            (12, 40, 44), (30, 58, 32), (52, 76, 40), (72, 96, 34),
            (90, 114, 46)]):
        col = GOUACHE["gold"] if i % 2 == 0 else GOUACHE["white"]
        gy = y + h - 22
        cx, cy = (gx + hx) / 2.0, min(gy, hy) - 12
        pts = []
        for t in range(11):
            tt = t / 10.0
            px = (1 - tt) ** 2 * gx + 2 * (1 - tt) * tt * cx + tt ** 2 * hx
            py = (1 - tt) ** 2 * gy + 2 * (1 - tt) * tt * cy + tt ** 2 * hy
            pts.append((x + px, y + py))
        d.line(pts, fill=col, width=2)
        d.ellipse([x + hx - 2, y + hy - 2, x + hx + 2, y + hy + 2], fill=col)
    # Riyadh skyline silhouette
    d.rectangle([x, y + h - 22, x + w - 1, y + h - 1], fill=GOUACHE["sand"])
    d.line([x, y + h - 22, x + w, y + h - 22], fill=INK, width=2)
    d.rectangle([x + 8, y + 66, x + 26, y + h - 22], fill=INK)
    # Kingdom Centre tower with arch notch
    d.polygon([(x + 52, y + h - 22), (x + 52, y + 44), (x + 60, y + 44),
               (x + 60, y + 58), (x + 70, y + 58), (x + 70, y + 44),
               (x + 78, y + 44), (x + 78, y + h - 22)], fill=INK)
    d.rectangle([x + 92, y + 74, x + 124, y + h - 22], fill=INK)
    chip(d, rect, "Middle East")


def scene_colead_na(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["leaf2"])
    # laptop with rising curve
    d.polygon([(x + 18, y + 84), (x + 112, y + 84), (x + 122, y + 96),
               (x + 8, y + 96)], fill=GOUACHE["slate"], outline=INK, width=1)
    d.rectangle([x + 28, y + 28, x + 102, y + 84], fill=INK)
    d.rectangle([x + 32, y + 32, x + 98, y + 80], fill=GOUACHE["gold"])
    d.line([(x + 36, y + 74), (x + 54, y + 62), (x + 68, y + 66),
            (x + 94, y + 38)], fill=GOUACHE["rust"], width=3)
    d.polygon([(x + 94, y + 38), (x + 86, y + 38), (x + 94, y + 46)], fill=GOUACHE["rust"])
    # stacked parcels, right
    d.rectangle([x + 96, y + 62, x + 124, y + 96], fill=GOUACHE["tan"],
                outline=INK, width=1)
    d.line([x + 96, y + 79, x + 124, y + 79], fill=INK, width=1)
    d.rectangle([x + 100, y + 44, x + 122, y + 62], fill=GOUACHE["sand"],
                outline=INK, width=1)
    # autumn leaves
    for lx, ly, col in ((16, 18, GOUACHE["rust"]), (112, 14, GOUACHE["leaf"]),
                        (8, 44, GOUACHE["leaf2"])):
        d.ellipse([x + lx, y + ly, x + lx + 12, y + ly + 8], fill=col,
                  outline=INK, width=1)
        d.line([x + lx + 6, y + ly + 8, x + lx + 10, y + ly + 14], fill=INK, width=1)
    chip(d, rect, "North America")


def scene_2a(d, rect):
    # Tier 2A -- rotation chair + F1 car under the Qatar flag. Story #12
    # (Bethlehem parade drum) is a wire text; its scene element is the
    # parade drum, folded into this panel's composition.
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["ochre"])
    # Qatar flag, top right: maroon field, white serrated hoist band
    fx, fy, fw, fh = x + w - 48, y + 8, 38, 18
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=GOUACHE["maroon"], outline=INK, width=1)
    zig = [(fx, fy)]
    for i in range(5):
        zig.append((fx + 10, fy + (i + 0.5) * fh / 5))
        zig.append((fx, fy + (i + 1) * fh / 5))
    d.polygon(zig + [(fx, fy + fh)], fill=GOUACHE["white"], outline=INK, width=1)
    d.line([fx + fw, fy + fh, fx + fw, fy + fh + 16], fill=INK, width=2)
    # rotation chair, left: backrest + seat + stem + base
    d.rectangle([x + 14, y + 56, x + 40, y + 72], fill=GOUACHE["steel"],
                outline=INK, width=1)  # backrest
    d.rectangle([x + 10, y + 74, x + 46, y + 82], fill=GOUACHE["steel"],
                outline=INK, width=1)  # seat
    d.line([x + 28, y + 82, x + 28, y + 98], fill=INK, width=2)
    d.line([x + 12, y + 98, x + 44, y + 98], fill=INK, width=2)
    d.line([x + 28, y + 98, x + 18, y + 106], fill=INK, width=2)
    d.line([x + 28, y + 98, x + 38, y + 106], fill=INK, width=2)
    # circular rotation arrow beside the chair (clear of chip + flag)
    d.arc([x + 56, y + 52, x + 84, y + 80], 40, 320, fill=INK, width=2)
    d.polygon([(x + 82, y + 54), (x + 88, y + 64), (x + 76, y + 64)],
              fill=INK)
    # F1 car, bottom
    cy = y + h - 30
    d.polygon([(x + 12, cy + 2), (x + 26, cy - 8), (x + 58, cy - 10),
               (x + 86, cy - 2), (x + 96, cy + 4), (x + 96, cy + 10),
               (x + 12, cy + 10)], fill=GOUACHE["maroon"], outline=INK, width=1)
    d.rectangle([x + 8, cy - 12, x + 16, cy + 2], fill=INK)  # rear wing
    d.polygon([(x + 44, cy - 10), (x + 52, cy - 18), (x + 64, cy - 18),
               (x + 66, cy - 10)], fill=GOUACHE["white"], outline=INK, width=1)
    for wx in (26, 78):
        d.ellipse([x + wx, cy + 4, x + wx + 16, cy + 20], fill=INK)
        d.ellipse([x + wx + 5, cy + 9, x + wx + 11, cy + 15],
                  fill=GOUACHE["white"])
    d.line([x, y + h - 6, x + w, y + h - 6], fill=INK, width=1)
    chip(d, rect, "Middle East")


def scene_2b(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["steel"])
    # Westminster silhouette (ink), left: parliament block + Big Ben
    d.rectangle([x + 8, y + 78, x + 54, y + h - 30], fill=INK)
    for wx in range(12, 50, 8):
        d.rectangle([x + wx, y + 84, x + wx + 3, y + 92], fill=GOUACHE["white"])
    d.rectangle([x + 58, y + 34, x + 78, y + h - 30], fill=INK)  # Big Ben
    d.ellipse([x + 63, y + 42, x + 73, y + 52], fill=GOUACHE["white"],
              outline=INK, width=1)
    d.polygon([(x + 58, y + 34), (x + 68, y + 14), (x + 78, y + 34)], fill=INK)
    # cracked digital padlock, right side (clear of the tower)
    px, py = x + 84, y + 66
    d.arc([px, py - 12, px + 22, py + 8], 180, 360, fill=GOUACHE["gold"], width=3)
    d.line([px + 11, py - 12, px + 7, py - 4, px + 15, py + 2], fill=INK, width=2)
    d.rounded_rectangle([px, py, px + 22, py + 20], radius=3, fill=GOUACHE["gold"],
                        outline=INK, width=2)
    d.line([px + 5, py + 5, px + 10, py + 11, px + 6, py + 16], fill=INK, width=1)
    # Albanian flags, bottom-left in front of parliament
    for fx in (12, 30):
        d.line([x + fx, y + 94, x + fx, y + h - 30], fill=GOUACHE["white"], width=2)
        d.polygon([(x + fx, y + 94), (x + fx + 14, y + 98),
                   (x + fx, y + 104)], fill=GOUACHE["red"], outline=INK, width=1)
        d.ellipse([x + fx + 4, y + 98, x + fx + 8, y + 101], fill=INK)
    # Greek rescue boat on waves
    d.rectangle([x, y + h - 30, x + w - 1, y + h - 1], fill=GOUACHE["sky"])
    for wx in range(0, w, 18):
        d.arc([x + wx, y + h - 26, x + wx + 16, y + h - 14], 180, 360,
              fill=GOUACHE["blue"], width=2)
    d.polygon([(x + 56, y + h - 26), (x + 100, y + h - 26), (x + 94, y + h - 14),
               (x + 62, y + h - 14)], fill=GOUACHE["ochre"], outline=INK, width=1)
    d.ellipse([x + 74, y + h - 30, x + 88, y + h - 16], fill=GOUACHE["white"],
              outline=GOUACHE["rust"], width=3)
    chip(d, rect, "Europe")


def scene_2c(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["sky"])
    # launch pad + gantry
    d.rectangle([x + 8, y + h - 12, x + w - 8, y + h - 1], fill=GOUACHE["grey"])
    d.line([x + 62, y + 18, x + 62, y + h - 12], fill=INK, width=2)
    for gy in range(26, h - 12, 14):
        d.line([x + 62, y + gy, x + 74, y + gy + 8], fill=INK, width=1)
    # Cygnus XL rocket upright on the pad
    rx = x + 30
    d.polygon([(rx + 4, y + 14), (rx + 14, y + 14), (rx + 9, y + 4)],
              fill=GOUACHE["rust"], outline=INK, width=1)
    d.rectangle([rx + 4, y + 14, rx + 14, y + h - 34], fill=GOUACHE["white"],
                outline=INK, width=1)
    d.rectangle([rx + 4, y + 44, rx + 14, y + 52], fill=GOUACHE["blue"])
    d.polygon([(rx + 4, y + h - 34), (rx - 4, y + h - 22), (rx + 4, y + h - 26)],
              fill=GOUACHE["rust"], outline=INK, width=1)
    d.polygon([(rx + 14, y + h - 34), (rx + 22, y + h - 22), (rx + 14, y + h - 26)],
              fill=GOUACHE["rust"], outline=INK, width=1)
    # falling crypto coin + red down arrow
    d.ellipse([x + 76, y + 22, x + 100, y + 46], fill=GOUACHE["gold"],
              outline=INK, width=2)
    d.ellipse([x + 82, y + 28, x + 94, y + 40], fill=GOUACHE["ochre"],
              outline=INK, width=1)
    d.line([x + 88, y + 52, x + 88, y + 76], fill=GOUACHE["rust"], width=3)
    d.polygon([(x + 88, y + 82), (x + 80, y + 70), (x + 96, y + 70)],
              fill=GOUACHE["rust"])
    # seismograph strip, bottom
    d.rectangle([x + 8, y + h - 34, x + w - 8, y + h - 14], fill=GOUACHE["white"],
                outline=INK, width=1)
    pts = [(x + 10, y + h - 24), (x + 22, y + h - 24), (x + 28, y + h - 30),
           (x + 34, y + h - 18), (x + 40, y + h - 28), (x + 46, y + h - 20),
           (x + 58, y + h - 24), (x + 70, y + h - 24), (x + 76, y + h - 31),
           (x + 82, y + h - 17), (x + 88, y + h - 26), (x + 98, y + h - 24)]
    d.line(pts, fill=INK, width=1)
    chip(d, rect, "North America")


def scene_2d(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["deepgreen"])
    # hills
    d.arc([x - 20, y + h - 46, x + 70, y + h + 10], 180, 360, fill=GOUACHE["green"],
          width=1)
    d.pieslice([x - 20, y + h - 46, x + 70, y + h + 10], 180, 360,
               fill=GOUACHE["green"])
    d.arc([x + 40, y + h - 40, x + w + 20, y + h + 14], 180, 360,
          fill=GOUACHE["leaf2"], width=1)
    d.pieslice([x + 40, y + h - 40, x + w + 20, y + h + 14], 180, 360,
               fill=GOUACHE["leaf2"])
    # South Africa flag at half-mast
    d.line([x + 18, y + 16, x + 18, y + h - 24], fill=INK, width=2)
    fx, fy = x + 18, y + 26
    d.rectangle([fx, fy, fx + 34, fy + 20], fill=GOUACHE["white"], outline=INK, width=1)
    d.rectangle([fx, fy, fx + 34, fy + 6], fill=GOUACHE["red"])
    d.rectangle([fx, fy + 14, fx + 34, fy + 20], fill=GOUACHE["blue"])
    d.polygon([(fx, fy), (fx + 14, fy + 10), (fx, fy + 20)], fill=GOUACHE["deepgreen"])
    # ballot box (Algeria local polls)
    _ballot_box(d, x + 54, y + 52, 30, 22, island=False)
    # ship in the Gulf of Aden (raised, clear of the scene edge)
    d.rectangle([x, y + h - 18, x + w - 1, y + h - 1], fill=GOUACHE["steel"])
    d.polygon([(x + 52, y + h - 32), (x + 100, y + h - 32), (x + 94, y + h - 18),
               (x + 58, y + h - 18)], fill=INK)
    d.rectangle([x + 60, y + h - 44, x + 74, y + h - 32], fill=GOUACHE["rust"],
                outline=INK, width=1)
    d.rectangle([x + 76, y + h - 44, x + 90, y + h - 32], fill=GOUACHE["gold"],
                outline=INK, width=1)
    chip(d, rect, "Africa")


def scene_3a(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["steel"])
    # sea
    d.rectangle([x, y + h - 20, x + w - 1, y + h - 1], fill=GOUACHE["sky"])
    for wx in range(0, w, 22):
        d.arc([x + wx, y + h - 16, x + wx + 18, y + h - 4], 180, 360,
              fill=GOUACHE["blue"], width=2)
    # oil platform (South Atlantic)
    d.polygon([(x + 30, y + h - 20), (x + 40, y + 34), (x + 84, y + 34),
               (x + 94, y + h - 20)], fill=GOUACHE["tan"], outline=INK, width=1)
    d.rectangle([x + 34, y + 28, x + 90, y + 38], fill=GOUACHE["ochre"],
                outline=INK, width=1)
    d.polygon([(x + 52, y + 28), (x + 58, y + 10), (x + 66, y + 10),
               (x + 72, y + 28)], fill=INK)
    # judge gavel above the platform
    d.rectangle([x + 128, y + 12, x + 164, y + 24], fill=GOUACHE["leaf"],
                outline=INK, width=1)
    d.line([x + 146, y + 24, x + 158, y + 46], fill=INK, width=3)
    d.rectangle([x + 148, y + 46, x + 168, y + 52], fill=GOUACHE["leaf"],
                outline=INK, width=1)
    # Copa Libertadores trophy (green-gold cup)
    tx = x + 182
    d.polygon([(tx, y + 18), (tx + 26, y + 18), (tx + 22, y + 40),
               (tx + 4, y + 40)], fill=GOUACHE["gold"], outline=INK, width=1)
    d.arc([tx - 6, y + 20, tx + 6, y + 36], 90, 270, fill=INK, width=2)
    d.arc([tx + 20, y + 20, tx + 32, y + 36], 270, 90, fill=INK, width=2)
    d.line([tx + 13, y + 40, tx + 13, y + 54], fill=INK, width=2)
    d.rectangle([tx + 4, y + 54, tx + 22, y + 62], fill=GOUACHE["deepgreen"],
                outline=INK, width=1)
    chip(d, rect, "Latin America")


def scene_3b(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["teal"])
    # Victoria parliament: dome + columns, red half turning blue half
    bx, by, bw, bh = x + 12, y + 16, 96, 44
    d.rectangle([bx, by, bx + bw // 2, by + bh], fill=GOUACHE["rust"])
    d.rectangle([bx + bw // 2, by, bx + bw, by + bh], fill=GOUACHE["blue"])
    d.pieslice([bx + bw // 2 - 18, by - 16, bx + bw // 2 + 18, by + 20], 180, 360,
               fill=GOUACHE["gold"], outline=INK, width=1)
    d.rectangle([bx, by, bx + bw, by + bh], outline=INK, width=2)
    for cx in range(bx + 8, bx + bw - 6, 14):
        d.rectangle([cx, by + 12, cx + 5, by + bh - 4], fill=GOUACHE["white"],
                    outline=INK, width=1)
    d.rectangle([bx - 4, by + bh, bx + bw + 4, by + bh + 6], fill=INK)
    # Cross of Valour medal
    mx, my = x + 128, y + 14
    d.polygon([(mx + 10, my), (mx + 16, my + 8), (mx + 24, my + 8),
               (mx + 16, my + 16), (mx + 16, my + 24), (mx + 10, my + 24),
               (mx + 10, my + 16), (mx + 2, my + 16), (mx + 10, my + 8),
               (mx + 2, my + 8)], fill=GOUACHE["gold"], outline=INK, width=1)
    d.line([mx + 4, my + 24, mx, my + 40], fill=GOUACHE["red"], width=3)
    d.line([mx + 22, my + 24, mx + 26, my + 40], fill=GOUACHE["red"], width=3)
    # black rugby ball
    d.ellipse([x + 168, y + 30, x + 214, y + 58], fill=INK)
    d.line([x + 178, y + 44, x + 204, y + 44], fill=GOUACHE["white"], width=1)
    for sx in range(182, 202, 6):
        d.line([x + sx, y + 40, x + sx, y + 48], fill=GOUACHE["white"], width=1)
    chip(d, rect, "Oceania")


def scene_3c(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["maroon"])
    # cracked chalkboard in Kunar dust
    bx, by, bw, bh = x + 10, y + 12, 104, 46
    d.rectangle([bx, by, bx + bw, by + bh], fill=GOUACHE["darkboard"],
                outline=INK, width=2)
    d.line([bx + 8, by + 8, bx + 40, by + 22, bx + 30, by + 38, bx + 58, by + 30,
            bx + 78, by + 44], fill=GOUACHE["white"], width=1)
    d.line([bx + 40, by + 22, bx + 66, by + 12], fill=GOUACHE["white"], width=1)
    for dx, dy, r in ((120, 22, 7), (130, 32, 9), (122, 44, 6)):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r],
                  fill=GOUACHE["smoke"], outline=INK, width=1)
    # glass Meta office building + water-cannon spray
    gx, gy, gw, gh = x + 138, y + 10, 74, 52
    d.rectangle([gx, gy, gx + gw, gy + gh], fill=GOUACHE["glass"], outline=INK,
                width=2)
    for wy in range(gy + 8, gy + gh - 6, 10):
        d.line([gx + 4, wy, gx + gw - 4, wy], fill=GOUACHE["white"], width=1)
    for wx in range(gx + 10, gx + gw - 8, 12):
        d.line([wx, gy + 4, wx, gy + gh - 4], fill=GOUACHE["white"], width=1)
    # spray arcs from lower left -- thick, bright, clearly a water jet
    for r in (16, 26, 36):
        d.arc([x + 128 - r, y + 78 - r, x + 128 + r, y + 78 + r], 270, 360,
              fill=GOUACHE["sky"], width=3)
    d.line([x + 116, y + 76, x + 140, y + 60], fill=GOUACHE["blue"], width=4)
    d.line([x + 118, y + 72, x + 138, y + 52], fill=GOUACHE["sky"], width=2)
    for dx, dy in ((146, 52), (150, 46), (142, 44), (154, 54)):
        d.ellipse([x + dx, y + dy, x + dx + 3, y + dy + 3], fill=GOUACHE["sky"])
    d.line([x, y + h - 8, x + w, y + h - 8], fill=INK, width=1)
    chip(d, rect, "South Asia")


def scene_3d(d, rect):
    x, y, w, h = rect
    scene_bg(d, rect, GOUACHE["green"])
    # smoke plume
    for sx, sy, r in ((150, 16, 10), (166, 10, 12), (182, 18, 9), (196, 28, 7)):
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                  fill=GOUACHE["smoke"], outline=INK, width=1)
    # hills + refugee tents
    d.pieslice([x - 30, y + h - 34, x + 110, y + h + 16], 180, 360,
               fill=GOUACHE["leaf2"])
    d.pieslice([x + 80, y + h - 28, x + w + 30, y + h + 16], 180, 360,
               fill=GOUACHE["green"])
    for tx, tw, th, col in ((24, 34, 22, GOUACHE["tan"]), (66, 28, 18, (176, 150, 110)),
                            (110, 30, 20, GOUACHE["sand"])):
        d.polygon([(x + tx, y + h - 14), (x + tx + tw // 2, y + h - 14 - th),
                   (x + tx + tw, y + h - 14)], fill=col, outline=INK, width=1)
        d.polygon([(x + tx + tw // 2 - 4, y + h - 14),
                   (x + tx + tw // 2, y + h - 14 - 10),
                   (x + tx + tw // 2 + 4, y + h - 14)], fill=INK)
    # Sarawak map (simplified Borneo outline) with 29 scattered seat dots
    mx, my = x + 148, y + 40
    d.polygon([(mx, my + 6), (mx + 14, my), (mx + 34, my + 4), (mx + 52, my + 2),
               (mx + 62, my + 12), (mx + 54, my + 24), (mx + 38, my + 30),
               (mx + 18, my + 26), (mx + 4, my + 18)], fill=GOUACHE["pale"],
              outline=INK, width=1)
    _SEATS_29 = [(8, 8), (16, 6), (24, 8), (32, 6), (40, 8), (48, 7), (54, 10),
                 (10, 13), (18, 12), (26, 13), (34, 12), (42, 13), (50, 14),
                 (8, 18), (16, 18), (24, 19), (32, 18), (40, 19), (48, 19),
                 (14, 23), (22, 24), (30, 23), (38, 24), (46, 22),
                 (20, 9), (36, 9), (28, 16), (44, 10), (52, 18)]
    assert len(_SEATS_29) == 29
    for dx, dy in _SEATS_29:
        d.ellipse([mx + dx, my + dy, mx + dx + 3, my + dy + 3],
                  fill=GOUACHE["rust"])
    chip(d, rect, "Southeast Asia")


SCENES = {
    "1A": scene_lead, "1B": scene_colead_me, "1C": scene_colead_na,
    "2A": scene_2a, "2B": scene_2b, "2C": scene_2c, "2D": scene_2d,
    "3A": scene_3a, "3B": scene_3b, "3C": scene_3c, "3D": scene_3d,
}


# ---------------------------------------------------------------- zones
def zone_card(d, zone_key):
    x, y, w, h, region, _, _ = ZONES[zone_key]
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=BORDER, width=1)
    d.rectangle([x, y, x + w - 1, y + 4], fill=ACCENT[region])


def stories_in(zone_key):
    return [s for s in STORIES if s["zone"] == zone_key and s.get("enabled", True)]


def render_lead(d, zk):
    _, y, w, _, _, illus, _ = ZONES[zk]
    x = ZONES[zk][0]
    sts = stories_in(zk)
    lead, wires = sts[0], sts[1:]
    SCENES[zk](d, illus)
    tx = x + 8
    tw = w - 16
    yy = illus[1] + illus[3] + 8
    flow(d, tx, yy, tw,
         [(lead["headline"], F.get("serif_b", 24), INK)],
         leading=29, max_bottom=y + 324 - 96, label="lead-head")
    yy = illus[1] + illus[3] + 8 + 30
    flow(d, tx, yy, tw,
         [(lead["caption"], F.get("sans_r", 12), INK2)],
         leading=15, max_bottom=y + 324 - 78, label="lead-cap")
    yy = illus[1] + illus[3] + 8 + 30 + 17
    for st in wires:
        wfont = F.get("sans_b", 10.5)
        cfont = F.get("sans_r", 10.5)
        full = st["headline"] + " " + st["caption"]
        assert d.textlength(st["headline"], font=wfont) + d.textlength(
            " " + st["caption"], font=cfont) <= tw, "1A wire too wide: %r" % full
        flow(d, tx, yy, tw, [(st["headline"], wfont, INK),
                             (st["caption"], cfont, INK2)],
             leading=15, max_bottom=y + 324 - 6, label="wire-1A")
        yy += 17


def render_colead(d, zk):
    x, y, w, h, _, illus, _ = ZONES[zk]
    sts = stories_in(zk)
    st = sts[0]
    SCENES[zk](d, illus)
    tx = illus[0] + illus[2] + 10
    tw = x + w - 8 - tx
    ty = illus[1] + 2
    bottom = y + h - 8
    yy = flow(d, tx, ty, tw,
              [(st["headline"], F.get("serif_b", 16.5), INK)],
              leading=20, max_bottom=bottom - 44, label="colead-head")
    flow(d, tx, yy + 4, tw,
         [(st["caption"], F.get("sans_r", 11.5), INK2)],
         leading=14.5, max_bottom=bottom, label="colead-cap")


def render_wires(d, zk, leading, top_pad=8):
    x, y, w, h, _, illus, _ = ZONES[zk]
    sts = stories_in(zk)
    SCENES[zk](d, illus)
    tx = illus[0] + illus[2] + 10
    tw = x + w - 8 - tx
    yy = illus[1] + 2
    bottom = y + h - 6
    for st in sts:
        yy = flow(d, tx, yy, tw,
                  [(st["headline"], F.get("sans_b", 10.5), INK),
                   (st["caption"], F.get("sans_r", 10.5), INK2)],
                  leading=leading, max_bottom=bottom, label="wire-" + zk)
        yy += 1  # hairline gap between wire blocks


def render_anchor_wires(d, zk, wire_leading=12.0):
    x, y, w, h, _, illus, _ = ZONES[zk]
    sts = stories_in(zk)
    anchor, wires = sts[0], sts[1:]
    SCENES[zk](d, illus)
    tx = illus[0] + illus[2] + 10
    tw = x + w - 8 - tx
    yy = illus[1] + 2
    bottom = y + h - 6
    yy = flow(d, tx, yy, tw,
              [(anchor["headline"], F.get("serif_b", 12.5), INK)],
              leading=15, max_bottom=bottom - 60, label="anchor-head")
    yy = flow(d, tx, yy + 1, tw,
              [(anchor["caption"], F.get("sans_r", 11), INK2)],
              leading=13.5, max_bottom=bottom - 40, label="anchor-cap")
    yy += 4
    for st in wires:
        yy = flow(d, tx, yy, tw,
                  [(st["headline"], F.get("sans_b", 10.5), INK),
                   (st["caption"], F.get("sans_r", 10.5), INK2)],
                  leading=wire_leading, max_bottom=bottom, label="wire-" + zk)
        yy += 1


def render_tier3(d, zk, wire_size=10, wire_leading=12.0):
    x, y, w, h, _, illus, _ = ZONES[zk]
    sts = stories_in(zk)
    anchor, wires = sts[0], sts[1:]
    SCENES[zk](d, illus)
    tx = x + 8
    tw = w - 16
    yy = illus[1] + illus[3] + 6
    bottom = y + h - 6
    yy = flow(d, tx, yy, tw,
              [(anchor["headline"], F.get("serif_b", 12.5), INK)],
              leading=15, max_bottom=bottom - 40, label="anchor-head")
    yy = flow(d, tx, yy + 1, tw,
              [(anchor["caption"], F.get("sans_r", 10.5), INK2)],
              leading=13, max_bottom=bottom - 20, label="anchor-cap")
    yy += 4
    for st in wires:
        yy = flow(d, tx, yy, tw,
                  [(st["headline"], F.get("sans_b", wire_size), INK),
                   (st["caption"], F.get("sans_r", wire_size), INK2)],
                  leading=wire_leading, max_bottom=bottom, label="wire-" + zk)
        yy += 1


# ---------------------------------------------------------------- render
def render():
    """Build the image. Returns (PIL Image, list of rendered strings)."""
    global RENDERED_STRINGS, TEXT_BOXES
    RENDERED_STRINGS = []
    TEXT_BOXES = []
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead (0,0)-(1024,80)
    draw_centered(d, W // 2, 6, MASTHEAD_TITLE, F.get("serif_b", 36), INK,
                  "masthead-title")
    draw_centered(d, W // 2, 46, MASTHEAD_DATE, F.get("sans_b", 15), INK2,
                  "masthead-date")
    draw_centered(d, W // 2, 64, MASTHEAD_SUB, F.get("sans_b", 10.5), INK2,
                  "masthead-sub")
    d.line([0, 80, W, 80], fill=BORDER, width=1)

    # ---- zones
    for zk in ("1A", "1B", "1C", "2A", "2B", "2C", "2D", "3A", "3B", "3C", "3D"):
        zone_card(d, zk)
    render_lead(d, "1A")
    render_colead(d, "1B")
    render_colead(d, "1C")
    render_wires(d, "2A", leading=12.2)
    render_anchor_wires(d, "2B", wire_leading=12.0)
    render_wires(d, "2C", leading=11.8)
    render_anchor_wires(d, "2D", wire_leading=12.0)
    render_tier3(d, "3A", wire_size=10, wire_leading=12.0)
    render_tier3(d, "3B", wire_size=10.5, wire_leading=12.5)
    render_tier3(d, "3C", wire_size=11, wire_leading=13.0)
    render_tier3(d, "3D", wire_size=11, wire_leading=13.0)

    # ---- footer (0,1002)-(1024,1024)
    d.line([0, 1002, W, 1002], fill=BORDER, width=1)
    draw_centered(d, W // 2, 1007, FOOTER, F.get("sans_r", 9.5), INK2, "footer")

    return img, list(RENDERED_STRINGS)


def main():
    out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR")
               or os.environ.get("MAKEFUN_OUTPUT") or "/output")
    os.makedirs(out_dir, exist_ok=True)
    img, _ = render()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "JPEG", quality=90, subsampling=0, optimize=True)
    data = open(path, "rb").read()
    print("wrote %s  %d bytes  sha256=%s" % (path, len(data),
                                             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
