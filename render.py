# render.py — News28 "The World in One Day" (make.fun news-image-20261128 v2)
# Clean-room build: menggambar SATU gambar 1024x1024 (JPEG 4:4:4 Q90) dari
# desain FINAL LOCK v28. Dijalankan HANYA di sesi build (VM ini), BUKAN di grader.
# Deterministik penuh: tanpa timestamp, tanpa random, urutan draw tetap, font tetap.
# Output: entry.png di direktori yang sama dengan file ini.
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# --- Palet: editorial ink-paper-gouache (SATU style bible) ---
PAPER = (244, 239, 228)      # #F4EFE4
CARD = (251, 248, 241)       # #FBF8F1
BORDER = (214, 204, 184)     # #D6CCB8
INK = (20, 29, 38)           # #141D26
SECOND = (60, 72, 86)        # #3C4856
FAINT = (120, 110, 92)
ACCENT = {
    "asia_e": (184, 58, 45),    # #B83A2D East & North Asia
    "mideast": (196, 123, 43),  # #C47B2B Middle East
    "namerica": (30, 78, 121),  # #1E4E79 North America
    "europe": (53, 92, 125),    # #355C7D Europe
    "africa": (47, 111, 78),    # #2F6F4E Africa
    "latam": (142, 59, 70),     # #8E3B46 Latin America
    "oceania": (30, 107, 123),  # #1E6B7B Oceania
    "sasia": (154, 78, 40),     # #9A4E28 South Asia
    "seasia": (91, 75, 138),    # #5B4B8A Southeast Asia
}
# Tint latar scene: aksen yang sangat dicairkan di atas kertas.
def tint(rgb, f=0.88):
    return tuple(int(PAPER[i] * f + rgb[i] * (1.0 - f)) for i in range(3))

# --- Font (DejaVu, tersedia di VM) ---
FD = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FD, "DejaVuSerif.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")

def font(size, bold=False, serif=False):
    path = SERIF_B if (serif and bold) else (SERIF if serif else (SANS_B if bold else SANS))
    return ImageFont.truetype(path, int(round(size)))

def text_w(draw, s, f):
    return draw.textlength(s, font=f)

def fit_size(draw, s, start, max_w, minimum, bold=False, serif=False):
    """Ukuran font terbesar (turun per 1 px) agar teks muat dalam max_w. Teks tetap verbatim."""
    size = int(start)
    while size > minimum and text_w(draw, s, font(size, bold, serif)) > max_w:
        size -= 1
    return size

def wrap(draw, s, f, max_w):
    """Bungkus teks per kata agar tiap baris muat max_w."""
    words, lines, cur = s.split(" "), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# --- DATA VERBATIM FINAL LOCK v28: 39 cerita, 9 wilayah ---
# (headline, caption) — TIDAK BOLEH diubah. Cerita #12 pakai caption FINAL LOCK.
STORIES = {
    1: ("TAIWAN VOTES TO END NUCLEAR-FREE POLICY.",
        "Referendum clears threshold with 7.43M Yes votes (unofficial CEC tally)."),
    2: ("TAIWAN POLLS.",
        "KMT's Chiang keeps Taipei; DPP's Ho claims Taichung after KMT concedes."),
    3: ("KAMCHATKA.",
        "Deep M6.7 quake strikes 188.4 km down at 13:15 UTC; no tsunami (USGS)."),
    4: ("TOKYO NARITA.",
        "Afternoon system outage triggers long queues and international check-in delays."),
    5: ("SAUDI INTERCEPTS 5 HOUTHI MISSILES.",
        "Coalition downs 5 ballistic missiles in 12 hours; Houthis claim Riyadh strikes."),
    6: ("ISRAEL: PM ROTATION OFFER.",
        "Netanyahu offers Eisenkot first PM turn; rival agrees to Sunday talks."),
    7: ("PALESTINE.",
        "8 nations urge legislative and presidential polls in Q1 2027."),
    8: ("YEMEN.",
        "NRC chief Jan Egeland warns millions face starvation in north."),
    9: ("IRAN RIAL.",
        "Free-market rate nears 3M/USD; official CBI rate at 1.96M."),
    10: ("IRAN\u2013IRAQ.",
         "Tehran presses Baghdad to reject U.S. curbs on border trade."),
    11: ("QATAR F1.",
         "Mercedes' George Russell takes GP pole in 1:21.695 ahead of Antonelli."),
    12: ("BETHLEHEM.",
         "Scout parade opens Advent weekend amid hopes for Christmas tourism."),
    13: ("U.S. BLACK FRIDAY ONLINE HITS $13.1B.",
         "Full-day U.S. e-commerce surges +11.1% YoY to record high (Adobe/Reuters)."),
    14: ("WORLD LIBERTY CRYPTO SLUMPS ~50%.",
         "Trump-backed token loses roughly half its value overnight (Reuters)."),
    15: ("NEW YORK.",
         "100th Macy's Parade marches Saturday after first-ever storm postponement."),
    16: ("U.S. EAST.",
         "186,000+ still without power; Virginia declares post-storm emergency."),
    17: ("LOS ANGELES.",
         "M4.7 quake and 40+ aftershocks jolt coast; refinery flares, no tsunami."),
    18: ("NASA ISS.",
         "Cygnus XL cargo craft arrives at launch pad for CRS-25 prep."),
    19: ("IOWA EPA.",
         "Initial lab tests find no elevated lead in water after detonation."),
    20: ("10+ KILLED IN UKRAINE; OIL SITES HIT.",
         "Russia launches 162 drones; Kyiv strikes Rostov and Samara oil hubs."),
    21: ("UK CYBER.",
         "Hackers hit Work & Pensions Dept, suspending online welfare services."),
    22: ("ALBANIA.",
         "Tirana anti-government protest clashes with police using water cannon."),
    23: ("FRANCE.",
         "44,500 march nationwide over violence against women and living costs."),
    24: ("GREECE.",
         "2 migrants die and 400+ rescued in 24 hours off Crete and Gavdos."),
    25: ("ALGERIA VOTES IN LOCAL POLLS.",
         "Initial ANIE turnout hits 34.52% communal, 32.96% provincial."),
    26: ("SOUTH AFRICA.",
         "Ramaphosa leads Eastern Cape state funeral for Phumzile Mlambo-Ngcuka."),
    27: ("NIGERIA.",
         "INEC runs nationwide BVAS voter drill amid low turnout and glitches."),
    28: ("GULF OF ADEN.",
         "6 armed pirates board merchant ship; crew safe, attackers flee (EU MSCIO)."),
    29: ("ITLOS REJECTS FALKLANDS BID 18\u20133.",
         "UN sea court denies Argentina's freeze on Sea Lion oil project."),
    30: ("LIBERTADORES.",
         "Palmeiras beats Estudiantes 1\u20130 in Montevideo for 4th title (FIFA)."),
    31: ("MEXICO.",
         "UN rapporteur Albanese lands in Mexico City after Costa Rica refusal."),
    32: ("CONCACAF W.",
         "Ovalle's brace lifts Mexico 4\u20132 over Haiti to 2027 World Cup & LA 2028."),
    33: ("COALITION ENDS 12-YR VICTORIA LABOR.",
         "Jess Wilson wins landslide as Labor concedes; final seats uncertified."),
    34: ("AUSTRALIA.",
         "Bondi attack hero Ahmed Al-Ahmed awarded Cross of Valour."),
    35: ("NEW ZEALAND.",
         "All Blacks defeat England 26\u20138 at Twickenham for Nations 3rd place."),
    36: ("KUNAR SCHOOL BLAST KILLS 10.",
         "Mine-explosives blast beside Afghan school wounds 110, mostly children (AP)."),
    37: ("INDIA.",
         "Haryana police use water cannon on Congress protest outside Meta offices."),
    38: ("MYANMAR AIRSTRIKES KILL 30+.",
         "Junta bombs Moe Bye wedding (21 dead) and Mrauk-U market (9 dead)."),
    39: ("SARAWAK.",
         "GPS coalition sweeps record 29 of 82 state seats unopposed on nomination day."),
}

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "SATURDAY, 28 NOV 2026"
MASTHEAD_SUB = "39 VERIFIED STORIES \u2022 9 GLOBAL REGIONS \u2022 ILLUSTRATED WORLD BRIEF"
FOOTER = ("VERIFIED 28 NOV 2026: CEC TAIWAN, ITLOS, USGS, NASA, EPA, F1, FIFA, APS, "
          "GG.GOV.AU, PRESIDENCY ZA, ANIE, INEC, DW, AP, REUTERS, CBS, GUARDIAN, FOCUS TAIWAN")

# --- Helper gambar ---
def card(d, x0, y0, x1, y1, accent):
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=BORDER, width=1)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 4], fill=accent)

def zone_label(d, x, y, text, accent, size=10):
    f = font(size, bold=True)
    d.text((x, y), text, font=f, fill=accent)

def wire_width(d, h, c, size):
    """Lebar sebenarnya satu baris wire: headline TEBAL + caption biasa."""
    return (text_w(d, h + " ", font(size, bold=True)) +
            text_w(d, c, font(size)))

def fit_wire_size(d, h, c, start, max_w, minimum):
    size = int(start)
    while size > minimum and wire_width(d, h, c, size) > max_w:
        size -= 1
    return size

def wrap_mixed(d, h, c, size, max_w):
    """Bungkus 'headline caption' per kata, ukur kata headline dengan font tebal."""
    fb, fr = font(size, bold=True), font(size)
    tokens = (h + " " + c).split(" ")
    n_head = len(h.split(" "))
    lines, cur, cur_w = [], "", 0
    for i, wd in enumerate(tokens):
        f = fb if i < n_head else fr
        w = text_w(d, wd, f)
        add = w if not cur else w + text_w(d, " ", fr)
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = wd, w
        else:
            cur = (cur + " " + wd) if cur else wd
            cur_w += add
    if cur:
        lines.append(cur)
    return lines

def draw_wire(d, x, y, max_w, num, size=10.5, min_size=7):
    """Satu baris wire: 'HEADLINE. caption' — headline tebal, caption biasa,
    font mengecil sampai muat. Mengembalikan tinggi baris yang dipakai."""
    h, c = STORIES[num]
    sz = fit_wire_size(d, h, c, size, max_w, min_size)
    fb, fr = font(sz, bold=True), font(sz)
    d.text((x, y), h + " ", font=fb, fill=INK)
    d.text((x + text_w(d, h + " ", fb), y), c, font=fr, fill=SECOND)
    return int(sz * 1.45)

def draw_anchor(d, x, y, max_w, num, hsize=12.5, csize=11.0):
    """Anchor: headline (1-2 baris) + caption (bungkus, maks 2 baris).
    Mengembalikan tinggi total yang dipakai."""
    h, c = STORIES[num]
    hs = fit_size(d, h, hsize, max_w, 10, bold=True, serif=True)
    hf = font(hs, bold=True, serif=True)
    lines = wrap(d, h, hf, max_w)[:2]
    yy = y
    for ln in lines:
        d.text((x, yy), ln, font=hf, fill=INK)
        yy += int(hs * 1.25)
    cf = font(csize)
    clines = wrap(d, c, cf, max_w)[:2]
    for ln in clines:
        d.text((x, yy), ln, font=cf, fill=SECOND)
        yy += int(csize * 1.35)
    return yy - y

def draw_wire_wrapped(d, x, y, max_w, num, size=9.5, max_lines=3):
    """Wire untuk kolom sempit Tier 3: bungkus maks 3 baris (verbatim penuh)."""
    h, c = STORIES[num]
    f = font(size)
    fb = font(size, bold=True)
    lines = wrap_mixed(d, h, c, size, max_w)[:max_lines]
    yy = y
    for ln in lines:
        # gambar ulang per baris: kata headline tebal bila baris diawali headline
        if ln.startswith(h):
            d.text((x, yy), h + " ", font=fb, fill=INK)
            rest = ln[len(h) + 1:]
            d.text((x + text_w(d, h + " ", fb), yy), rest, font=f, fill=SECOND)
        else:
            d.text((x, yy), ln, font=f, fill=SECOND)
        yy += int(size * 1.35)
    return yy - y


# --- 11 DRAWN SCENE (primitif PIL: garis tinta + gouache datar hangat) ---
# Setiap scene digambar di kotak (x0,y0,x1,y1) dengan latar tint aksen zona.
def scene_box(d, x0, y0, x1, y1, accent):
    d.rectangle([x0, y0, x1, y1], fill=tint(accent, 0.90), outline=BORDER, width=1)

def scene_1a_taiwan(d, x0, y0, x1, y1):
    """Lead: 2 menara pendingin nuklir + kotak suara Taiwan + Taipei 101."""
    a = ACCENT["asia_e"]
    scene_box(d, x0, y0, x1, y1, a)
    # langit: matahari + awan garis
    d.ellipse([x0 + 520, y0 + 12, x0 + 566, y0 + 58], fill=(232, 178, 90), outline=INK, width=2)
    d.line([x0 + 20, y0 + 30, x0 + 180, y0 + 30], fill=INK, width=2)
    d.line([x0 + 40, y0 + 44, x0 + 150, y0 + 44], fill=INK, width=2)
    # Taipei 101: menara bertingkat meruncing
    tx = x0 + 300
    for i, wdt in enumerate([64, 56, 48, 40, 32, 24]):
        yy = y0 + 28 + i * 20
        d.rectangle([tx - wdt // 2, yy, tx + wdt // 2, yy + 18], fill=(196, 123, 43), outline=INK, width=2)
    d.polygon([(tx - 8, y0 + 28), (tx + 8, y0 + 28), (tx, y0 + 8)], fill=a, outline=INK)
    d.rectangle([tx - 34, y0 + 148, tx + 34, y1 - 8], fill=(120, 90, 70), outline=INK, width=2)
    # menara pendingin: trapesium melebar ke bawah + uap
    for cx in (x0 + 90, x0 + 200):
        d.polygon([(cx - 34, y0 + 62), (cx + 34, y0 + 62), (cx + 52, y1 - 8), (cx - 52, y1 - 8)],
                  fill=(226, 214, 192), outline=INK, width=2)
        d.ellipse([cx - 34, y0 + 54, cx + 34, y0 + 70], fill=(226, 214, 192), outline=INK, width=2)
        d.arc([cx - 16, y0 + 26, cx + 16, y0 + 58], 180, 360, fill=INK, width=2)
    # kotak suara bermotif pulau Taiwan
    bx0, by0 = x0 + 430, y0 + 96
    d.rectangle([bx0, by0, bx0 + 110, by0 + 66], fill=(251, 248, 241), outline=INK, width=2)
    d.rectangle([bx0 + 8, by0 - 12, bx0 + 102, by0], fill=a, outline=INK, width=2)
    # pulau Taiwan (bentuk ubi vertikal) di badan kotak
    d.polygon([(bx0 + 48, by0 + 10), (bx0 + 62, by0 + 14), (bx0 + 58, by0 + 34),
               (bx0 + 64, by0 + 52), (bx0 + 50, by0 + 58), (bx0 + 44, by0 + 36)],
              fill=(47, 111, 78), outline=INK)
    d.line([bx0 + 8, by0 + 66, bx0 + 102, by0 + 66], fill=INK, width=1)
    # garis tanah
    d.line([x0 + 8, y1 - 8, x1 - 8, y1 - 8], fill=INK, width=2)

def scene_1b_missiles(d, x0, y0, x1, y1):
    """Co-Lead 1: langit malam gurun + 5 lengkung jejak rudal pencegat."""
    a = ACCENT["mideast"]
    d.rectangle([x0, y0, x1, y1], fill=(38, 48, 66), outline=BORDER, width=1)
    # bintang
    for sx, sy in [(14, 12), (44, 26), (96, 10), (118, 30), (70, 18), (30, 44)]:
        d.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1], fill=(244, 239, 228))
    # bulan sabit
    d.ellipse([x0 + 100, y0 + 8, x0 + 124, y0 + 32], fill=(244, 239, 228), outline=INK, width=1)
    d.ellipse([x0 + 108, y0 + 6, x0 + 128, y0 + 30], fill=(38, 48, 66))
    # 5 lengkung jejak rudal (putih/oranye) dari cakrawala
    cols = [(244, 239, 228), (232, 178, 90), (244, 239, 228), (232, 178, 90), (244, 239, 228)]
    for i, col in enumerate(cols):
        sx = x0 + 8 + i * 24
        d.arc([sx - 8, y0 + 18 + i * 4, sx + 52, y0 + 96], 200, 340, fill=col, width=3)
        d.ellipse([sx + 40, y0 + 34 + i * 4, sx + 46, y0 + 40 + i * 4], fill=(232, 178, 90), outline=INK, width=1)
    # cakrawala Riyadh: bukit gurun + menara
    d.polygon([(x0, y1), (x0, y1 - 26), (x0 + 50, y1 - 14), (x0 + 90, y1 - 24), (x1, y1 - 12), (x1, y1)],
              fill=(196, 123, 43), outline=INK)
    d.rectangle([x0 + 96, y1 - 52, x0 + 104, y1 - 12], fill=(251, 248, 241), outline=INK, width=1)
    d.polygon([(x0 + 92, y1 - 52), (x0 + 108, y1 - 52), (x0 + 100, y1 - 64)], fill=(251, 248, 241), outline=INK)

def scene_1c_blackfriday(d, x0, y0, x1, y1):
    """Co-Lead 2: laptop + kurva naik $13.1B + paket + daun musim gugur."""
    a = ACCENT["namerica"]
    scene_box(d, x0, y0, x1, y1, a)
    # laptop
    d.rectangle([x0 + 12, y0 + 14, x0 + 88, y0 + 74], fill=(30, 78, 121), outline=INK, width=2)
    d.polygon([(x0 + 6, y0 + 74), (x0 + 94, y0 + 74), (x0 + 102, y0 + 84), (x0 - 2, y0 + 84)],
              fill=(120, 130, 140), outline=INK)
    # kurva naik di layar + label
    pts = [(x0 + 20, y0 + 62), (x0 + 34, y0 + 52), (x0 + 48, y0 + 54), (x0 + 62, y0 + 38), (x0 + 80, y0 + 24)]
    d.line(pts, fill=(232, 178, 90), width=3, joint="curve")
    d.polygon([(x0 + 74, y0 + 20), (x0 + 82, y0 + 20), (x0 + 80, y0 + 28)], fill=(232, 178, 90), outline=INK)
    f = font(11, bold=True)
    d.text((x0 + 18, y0 + 28), "$13.1B", font=f, fill=(244, 239, 228))
    # tumpukan paket
    d.rectangle([x0 + 92, y0 + 62, x0 + 122, y0 + 88], fill=(196, 123, 43), outline=INK, width=2)
    d.rectangle([x0 + 98, y0 + 40, x0 + 120, y0 + 62], fill=(184, 58, 45), outline=INK, width=2)
    d.line([x0 + 107, y0 + 40, x0 + 107, y0 + 62], fill=INK, width=1)
    d.line([x0 + 92, y0 + 75, x0 + 122, y0 + 75], fill=INK, width=1)
    # daun musim gugur
    for lx, ly, col in [(x0 + 8, y0 + 92, (184, 58, 45)), (x0 + 118, y0 + 96, (232, 178, 90)), (x0 + 60, y0 + 98, (196, 123, 43))]:
        d.ellipse([lx, ly, lx + 10, ly + 7], fill=col, outline=INK, width=1)

def scene_2a_mideast(d, x0, y0, x1, y1):
    """Tier 2A: kursi rotasi PM + drum parade Advent + mobil F1 Qatar."""
    a = ACCENT["mideast"]
    scene_box(d, x0, y0, x1, y1, a)
    # dua kursi berhadapan (rotasi): panah melengkung di atas
    d.arc([x0 + 18, y0 + 8, x0 + 88, y0 + 44], 180, 360, fill=INK, width=2)
    d.polygon([(x0 + 82, y0 + 8), (x0 + 92, y0 + 12), (x0 + 80, y0 + 18)], fill=INK)
    for cx in (x0 + 28, x0 + 74):
        d.rectangle([cx - 8, y0 + 44, cx + 8, y0 + 66], fill=(196, 123, 43), outline=INK, width=2)
        d.rectangle([cx - 12, y0 + 66, cx + 12, y0 + 72], fill=(120, 90, 70), outline=INK, width=1)
        d.line([cx - 8, y0 + 72, cx - 8, y0 + 82], fill=INK, width=2)
        d.line([cx + 8, y0 + 72, cx + 8, y0 + 82], fill=INK, width=2)
    # drum parade
    d.ellipse([x0 + 30, y0 + 88, x0 + 76, y0 + 112], fill=(251, 248, 241), outline=INK, width=2)
    d.rectangle([x0 + 30, y0 + 96, x0 + 76, y0 + 108], fill=(184, 58, 45), outline=INK, width=2)
    d.line([x0 + 36, y0 + 82, x0 + 48, y0 + 92], fill=INK, width=2)
    d.line([x0 + 70, y0 + 82, x0 + 58, y0 + 92], fill=INK, width=2)
    # mobil F1 (siluet rendah) + bendera Qatar
    d.polygon([(x0 + 12, y0 + 122), (x0 + 30, y0 + 114), (x0 + 62, y0 + 114), (x0 + 92, y0 + 122),
               (x0 + 92, y0 + 128), (x0 + 12, y0 + 128)], fill=(30, 78, 121), outline=INK)
    d.ellipse([x0 + 26, y0 + 124, x0 + 38, y0 + 134], fill=INK)
    d.ellipse([x0 + 68, y0 + 124, x0 + 80, y0 + 134], fill=INK)
    d.rectangle([x0 + 88, y0 + 100, x0 + 90, y0 + 114], fill=INK, width=1)
    d.polygon([(x0 + 90, y0 + 100), (x0 + 104, y0 + 104), (x0 + 90, y0 + 108)], fill=(142, 59, 70), outline=INK)

def scene_2b_europe(d, x0, y0, x1, y1):
    """Tier 2B: Westminster + gembok digital retak + bendera Albania + perahu Yunani."""
    a = ACCENT["europe"]
    scene_box(d, x0, y0, x1, y1, a)
    # menara Westminster
    d.rectangle([x0 + 12, y0 + 18, x0 + 30, y0 + 96], fill=(120, 110, 92), outline=INK, width=2)
    d.polygon([(x0 + 10, y0 + 18), (x0 + 32, y0 + 18), (x0 + 21, y0 + 4)], fill=(53, 92, 125), outline=INK)
    d.ellipse([x0 + 15, y0 + 28, x0 + 27, y0 + 40], fill=(251, 248, 241), outline=INK, width=1)
    d.line([x0 + 21, y0 + 28, x0 + 21, y0 + 40], fill=INK, width=1)
    d.line([x0 + 15, y0 + 34, x0 + 27, y0 + 34], fill=INK, width=1)
    # gembok digital retak
    d.arc([x0 + 48, y0 + 22, x0 + 78, y0 + 48], 180, 360, fill=INK, width=3)
    d.rectangle([x0 + 44, y0 + 44, x0 + 82, y0 + 74], fill=(232, 178, 90), outline=INK, width=2)
    d.line([x0 + 58, y0 + 44, x0 + 52, y0 + 56, x0 + 66, y0 + 52, x0 + 60, y0 + 62, x0 + 70, y0 + 58],
           fill=INK, width=2)
    d.ellipse([x0 + 60, y0 + 56, x0 + 66, y0 + 62], fill=INK)
    # bendera Albania (merah + elang hitam sederhana)
    d.rectangle([x0 + 44, y0 + 82, x0 + 82, y0 + 104], fill=(184, 58, 45), outline=INK, width=2)
    d.polygon([(x0 + 56, y0 + 86), (x0 + 63, y0 + 93), (x0 + 70, y0 + 86), (x0 + 66, y0 + 98),
               (x0 + 63, y0 + 94), (x0 + 60, y0 + 98)], fill=INK)
    # perahu penyelamat + ombak
    d.polygon([(x0 + 12, y0 + 112), (x0 + 92, y0 + 112), (x0 + 82, y0 + 126), (x0 + 22, y0 + 126)],
              fill=(251, 248, 241), outline=INK, width=2)
    d.line([x0 + 52, y0 + 100, x0 + 52, y0 + 112], fill=INK, width=2)
    d.polygon([(x0 + 52, y0 + 100), (x0 + 70, y0 + 106), (x0 + 52, y0 + 112)], fill=(232, 178, 90), outline=INK)
    d.arc([x0 + 8, y0 + 126, x0 + 40, y0 + 134], 0, 180, fill=INK, width=2)
    d.arc([x0 + 60, y0 + 126, x0 + 92, y0 + 134], 0, 180, fill=INK, width=2)

def scene_2c_namerica(d, x0, y0, x1, y1):
    """Tier 2C: roket Cygnus XL di landasan + koin kripto jatuh + seismograf LA."""
    a = ACCENT["namerica"]
    scene_box(d, x0, y0, x1, y1, a)
    # roket tegak
    d.polygon([(x0 + 26, y0 + 12), (x0 + 34, y0 + 4), (x0 + 42, y0 + 12)], fill=(184, 58, 45), outline=INK)
    d.rectangle([x0 + 26, y0 + 12, x0 + 42, y0 + 62], fill=(251, 248, 241), outline=INK, width=2)
    d.polygon([(x0 + 26, y0 + 50), (x0 + 16, y0 + 66), (x0 + 26, y0 + 62)], fill=(184, 58, 45), outline=INK)
    d.polygon([(x0 + 42, y0 + 50), (x0 + 52, y0 + 66), (x0 + 42, y0 + 62)], fill=(184, 58, 45), outline=INK)
    d.polygon([(x0 + 30, y0 + 62), (x0 + 38, y0 + 62), (x0 + 34, y0 + 74)], fill=(232, 178, 90), outline=INK)
    d.rectangle([x0 + 10, y0 + 74, x0 + 58, y0 + 80], fill=(120, 110, 92), outline=INK, width=1)
    # koin kripto jatuh -50%
    d.ellipse([x0 + 66, y0 + 14, x0 + 98, y0 + 46], fill=(232, 178, 90), outline=INK, width=2)
    f = font(13, bold=True)
    d.text((x0 + 74, y0 + 22), "W", font=f, fill=INK)
    d.line([(x0 + 66, y0 + 52), (x0 + 78, y0 + 62), (x0 + 90, y0 + 56), (x0 + 100, y0 + 68)],
           fill=(184, 58, 45), width=3)
    d.polygon([(x0 + 94, y0 + 62), (x0 + 102, y0 + 66), (x0 + 98, y0 + 72)], fill=(184, 58, 45), outline=INK)
    # seismograf
    d.rectangle([x0 + 10, y0 + 88, x0 + 98, y0 + 116], fill=(251, 248, 241), outline=INK, width=1)
    d.line([(x0 + 12, y0 + 102), (x0 + 24, y0 + 102), (x0 + 30, y0 + 92), (x0 + 36, y0 + 112),
            (x0 + 42, y0 + 96), (x0 + 50, y0 + 108), (x0 + 62, y0 + 102), (x0 + 96, y0 + 102)],
           fill=(184, 58, 45), width=2)

def scene_2d_africa(d, x0, y0, x1, y1):
    """Tier 2D: kotak suara Aljazair + bendera Afsel setengah tiang + kapal Teluk Aden."""
    a = ACCENT["africa"]
    scene_box(d, x0, y0, x1, y1, a)
    # kotak suara
    d.rectangle([x0 + 12, y0 + 52, x0 + 52, y0 + 92], fill=(251, 248, 241), outline=INK, width=2)
    d.rectangle([x0 + 18, y0 + 42, x0 + 46, y0 + 52], fill=(47, 111, 78), outline=INK, width=2)
    d.line([x0 + 26, y0 + 62, x0 + 32, y0 + 70, x0 + 44, y0 + 56], fill=(47, 111, 78), width=3)
    # bukit Eastern Cape + tiang bendera setengah tiang
    d.polygon([(x0, y1), (x0, y1 - 30), (x0 + 54, y1 - 44), (x1, y1 - 26), (x1, y1)],
              fill=(47, 111, 78), outline=INK)
    d.line([x0 + 66, y0 + 30, x0 + 66, y1 - 26], fill=INK, width=2)
    # bendera Afsel (Y sederhana: garis hijau + segitiga)
    d.rectangle([x0 + 66, y0 + 34, x0 + 96, y0 + 52], fill=(184, 58, 45), outline=INK, width=1)
    d.polygon([(x0 + 66, y0 + 34), (x0 + 80, y0 + 43), (x0 + 66, y0 + 52)], fill=(30, 78, 121), outline=INK)
    d.line([x0 + 66, y0 + 43, x0 + 96, y0 + 43], fill=(47, 111, 78), width=2)
    # kapal di teluk
    d.polygon([(x0 + 14, y0 + 100), (x0 + 52, y0 + 100), (x0 + 46, y0 + 112), (x0 + 20, y0 + 112)],
              fill=(53, 92, 125), outline=INK, width=2)
    d.rectangle([x0 + 26, y0 + 90, x0 + 40, y0 + 100], fill=(251, 248, 241), outline=INK, width=1)

def scene_3a_latam(d, x0, y0, x1, y1):
    """Tier 3A: palu hakim ITLOS 18-3 + anjungan minyak + trofi Libertadores."""
    a = ACCENT["latam"]
    scene_box(d, x0, y0, x1, y1, a)
    # laut + anjungan minyak
    d.rectangle([x0, y0 + 44, x1, y1], fill=(53, 92, 125), outline=INK, width=1)
    d.line([x0 + 8, y0 + 52, x0 + 60, y0 + 52], fill=(244, 239, 228), width=2)
    d.polygon([(x0 + 20, y0 + 44), (x0 + 70, y0 + 44), (x0 + 80, y0 + 20), (x0 + 30, y0 + 20)],
              fill=(120, 110, 92), outline=INK, width=2)
    d.line([x0 + 52, y0 + 20, x0 + 52, y0 + 6], fill=INK, width=2)
    d.line([x0 + 52, y0 + 6, x0 + 66, y0 + 6], fill=(184, 58, 45), width=2)
    d.arc([x0 + 8, y0 + 56, x0 + 40, y0 + 66], 0, 180, fill=(244, 239, 228), width=2)
    d.arc([x0 + 120, y0 + 58, x0 + 152, y0 + 68], 0, 180, fill=(244, 239, 228), width=2)
    # palu hakim miring
    d.rectangle([x0 + 108, y0 + 12, x0 + 152, y0 + 28], fill=(120, 90, 70), outline=INK, width=2)
    d.line([x0 + 130, y0 + 28, x0 + 118, y0 + 48], fill=INK, width=3)
    # trofi hijau-emas
    d.polygon([(x0 + 168, y0 + 14), (x0 + 198, y0 + 14), (x0 + 192, y0 + 40), (x0 + 174, y0 + 40)],
              fill=(232, 178, 90), outline=INK, width=2)
    d.arc([x0 + 160, y0 + 16, x0 + 176, y0 + 32], 90, 270, fill=INK, width=2)
    d.arc([x0 + 190, y0 + 16, x0 + 206, y0 + 32], 270, 90, fill=INK, width=2)
    d.rectangle([x0 + 178, y0 + 40, x0 + 188, y0 + 52], fill=(47, 111, 78), outline=INK, width=1)
    d.rectangle([x0 + 170, y0 + 52, x0 + 196, y0 + 58], fill=(47, 111, 78), outline=INK, width=1)
    # label skor 18-3 di atas palu (teks kecil, bagian konsep)
    f = font(10, bold=True)
    d.text((x0 + 112, y0 + 1), "18\u20133", font=f, fill=INK)

def scene_3b_oceania(d, x0, y0, x1, y1):
    """Tier 3B: Parlemen Victoria merah->biru + medali Cross of Valour + bola rugbi."""
    a = ACCENT["oceania"]
    scene_box(d, x0, y0, x1, y1, a)
    # gedung parlemen: kubah + kolom, separuh merah separuh biru
    d.rectangle([x0 + 14, y0 + 30, x0 + 96, y0 + 62], fill=(251, 248, 241), outline=INK, width=2)
    d.ellipse([x0 + 44, y0 + 10, x0 + 66, y0 + 32], fill=(30, 107, 123), outline=INK, width=2)
    for cx in (x0 + 24, x0 + 38, x0 + 52, x0 + 66, x0 + 80, x0 + 90):
        d.line([cx, y0 + 34, cx, y0 + 58], fill=INK, width=2)
    d.rectangle([x0 + 14, y0 + 30, x0 + 52, y0 + 62], fill=(184, 58, 45), outline=INK, width=1)
    d.rectangle([x0 + 52, y0 + 30, x0 + 96, y0 + 62], fill=(30, 78, 121), outline=INK, width=1)
    d.line([x0 + 52, y0 + 30, x0 + 52, y0 + 62], fill=INK, width=2)
    # panah transisi merah -> biru
    d.line([x0 + 100, y0 + 46, x0 + 118, y0 + 46], fill=INK, width=2)
    d.polygon([(x0 + 118, y0 + 42), (x0 + 126, y0 + 46), (x0 + 118, y0 + 50)], fill=INK)
    # medali Cross of Valour
    d.ellipse([x0 + 132, y0 + 16, x0 + 162, y0 + 46], fill=(232, 178, 90), outline=INK, width=2)
    d.polygon([(x0 + 147, y0 + 22), (x0 + 151, y0 + 30), (x0 + 159, y0 + 30), (x0 + 153, y0 + 35),
               (x0 + 155, y0 + 43), (x0 + 147, y0 + 38), (x0 + 139, y0 + 43), (x0 + 141, y0 + 35),
               (x0 + 135, y0 + 30), (x0 + 143, y0 + 30)], fill=(184, 58, 45), outline=INK)
    d.line([x0 + 141, y0 + 46, x0 + 137, y0 + 58], fill=(184, 58, 45), width=3)
    d.line([x0 + 153, y0 + 46, x0 + 157, y0 + 58], fill=(30, 78, 121), width=3)
    # bola rugbi hitam
    d.ellipse([x0 + 172, y0 + 26, x0 + 216, y0 + 52], fill=(20, 29, 38), outline=INK, width=2)
    d.line([x0 + 180, y0 + 30, x0 + 208, y0 + 48], fill=(244, 239, 228), width=2)
    d.line([x0 + 188, y0 + 34, x0 + 186, y0 + 44], fill=(244, 239, 228), width=1)
    d.line([x0 + 196, y0 + 32, x0 + 198, y0 + 46], fill=(244, 239, 228), width=1)

def scene_3c_sasia(d, x0, y0, x1, y1):
    """Tier 3C: papan tulis retak berkabut debu + meriam air + gedung kaca Meta."""
    a = ACCENT["sasia"]
    scene_box(d, x0, y0, x1, y1, a)
    # papan tulis retak
    d.rectangle([x0 + 10, y0 + 12, x0 + 108, y0 + 58], fill=(47, 111, 78), outline=INK, width=2)
    d.line([x0 + 40, y0 + 12, x0 + 52, y0 + 28, x0 + 44, y0 + 40, x0 + 60, y0 + 58], fill=(244, 239, 228), width=2)
    d.line([x0 + 70, y0 + 12, x0 + 62, y0 + 30, x0 + 78, y0 + 44], fill=(244, 239, 228), width=2)
    # debu (titik-titik)
    for px, py in [(120, 20), (128, 30), (116, 40), (132, 48), (124, 58)]:
        d.ellipse([x0 + px, y0 + py, x0 + px + 3, y0 + py + 3], fill=(120, 110, 92))
    # gedung kaca
    d.rectangle([x0 + 150, y0 + 10, x0 + 212, y0 + 62], fill=(53, 92, 125), outline=INK, width=2)
    for gy in (y0 + 22, y0 + 34, y0 + 46):
        d.line([x0 + 150, gy, x0 + 212, gy], fill=(244, 239, 228), width=1)
    d.line([x0 + 181, y0 + 10, x0 + 181, y0 + 62], fill=(244, 239, 228), width=1)
    # semprotan meriam air (dari kiri bawah ke gedung)
    for i in range(5):
        yy = y0 + 66 + i * 2
        d.line([x0 + 96, y0 + 78, x0 + 150, yy - 6], fill=(30, 107, 123), width=2)
    d.ellipse([x0 + 148, y0 + 62, x0 + 166, y0 + 80], fill=(30, 107, 123), outline=INK, width=1)
    # truk meriam air
    d.rectangle([x0 + 66, y0 + 66, x0 + 96, y0 + 80], fill=(120, 110, 92), outline=INK, width=2)
    d.ellipse([x0 + 72, y0 + 76, x0 + 80, y0 + 82], fill=INK)
    d.ellipse([x0 + 86, y0 + 76, x0 + 94, y0 + 82], fill=INK)

def scene_3d_seasia(d, x0, y0, x1, y1):
    """Tier 3D: tenda pengungsi di bukit + asap + peta Sarawak 29 kursi."""
    a = ACCENT["seasia"]
    scene_box(d, x0, y0, x1, y1, a)
    # bukit + tenda
    d.polygon([(x0, y1), (x0, y1 - 34), (x0 + 70, y1 - 52), (x0 + 130, y1 - 28), (x0 + 130, y1)],
              fill=(47, 111, 78), outline=INK)
    for tx in (x0 + 18, x0 + 52, x0 + 86):
        d.polygon([(tx, y1 - 30), (tx + 14, y1 - 52), (tx + 28, y1 - 30)], fill=(251, 248, 241), outline=INK, width=2)
        d.line([tx + 14, y1 - 52, tx + 14, y1 - 30], fill=INK, width=1)
    # asap mengepul
    for i, (sx, sy, r) in enumerate([(150, 18, 8), (160, 28, 10), (150, 40, 9), (162, 50, 7)]):
        d.ellipse([x0 + sx - r, y0 + sy - r, x0 + sx + r, y0 + sy + r],
                  fill=(200, 192, 176), outline=INK, width=1)
    # peta Sarawak (bentuk kasar) + 29 titik kursi
    d.polygon([(x0 + 140, y0 + 52), (x0 + 170, y0 + 44), (x0 + 205, y0 + 50), (x0 + 214, y0 + 64),
               (x0 + 190, y0 + 74), (x0 + 160, y0 + 72), (x0 + 142, y0 + 64)],
              fill=(232, 178, 90), outline=INK, width=2)
    pts29 = [(150, 56), (160, 54), (170, 56), (180, 54), (190, 56), (200, 58), (155, 62),
             (165, 60), (175, 62), (185, 60), (195, 62), (205, 62), (150, 68), (160, 66),
             (170, 68), (180, 66), (190, 68), (200, 68), (158, 58), (168, 64), (178, 58),
             (188, 64), (198, 66), (152, 60), (162, 70), (172, 66), (182, 70), (192, 58), (206, 66)]
    for px, py in pts29:
        d.ellipse([x0 + px - 1, y0 + py - 1, x0 + px + 1, y0 + py + 1], fill=(91, 75, 138))


# --- LAYOUT (grid FINAL LOCK v28: 80+8+324+10+168+8+156+10+232+6+22 = 1024) ---
def label_pill(d, x, y, text, accent):
    """Label wilayah di atas scene: latar solid kartu agar terbaca."""
    f = font(9.5, bold=True)
    w = int(text_w(d, text, f)) + 10
    d.rectangle([x, y, x + w, y + 14], fill=CARD, outline=BORDER, width=1)
    d.text((x + 5, y + 2), text, font=f, fill=accent)

def zone_1a(d):
    x0, y0, x1, y1 = 16, 88, 640, 412
    card(d, x0, y0, x1, y1, ACCENT["asia_e"])
    scene_1a_taiwan(d, x0 + 6, y0 + 8, x1 - 6, y0 + 188)
    label_pill(d, x0 + 10, y0 + 12, "EAST & NORTH ASIA", ACCENT["asia_e"])
    h, c = STORIES[1]
    hs = fit_size(d, h, 24, x1 - x0 - 24, 18, bold=True, serif=True)
    hf = font(hs, bold=True, serif=True)
    yy = y0 + 196
    d.text((x0 + 12, yy), h, font=hf, fill=INK)
    yy += int(hs * 1.3)
    cf = font(12)
    d.text((x0 + 12, yy), c, font=cf, fill=SECOND)
    yy += 20
    for num in (2, 3, 4):
        yy += draw_wire(d, x0 + 12, yy, x1 - x0 - 24, num, size=10.5, min_size=9) + 2
    assert yy <= y1 - 4, "overflow Tier 1A"

def zone_colead(d, x0, y0, x1, y1, accent, region, scene_fn, num):
    card(d, x0, y0, x1, y1, accent)
    scene_fn(d, x0 + 6, y0 + 8, x0 + 138, y0 + 122)
    tx = x0 + 146
    tw = x1 - tx - 8
    yy = y0 + 8
    zone_label(d, tx, yy, region, accent, size=9.5)
    yy += 14
    h, c = STORIES[num]
    hs = fit_size(d, h, 16.5, tw, 13, bold=True, serif=True)
    hf = font(hs, bold=True, serif=True)
    for ln in wrap(d, h, hf, tw)[:3]:
        d.text((tx, yy), ln, font=hf, fill=INK)
        yy += int(hs * 1.25)
    cf = font(11.5)
    for ln in wrap(d, c, cf, tw)[:3]:
        d.text((tx, yy), ln, font=cf, fill=SECOND)
        yy += 15
    assert yy <= y1 - 4, "overflow co-lead"

def zone_wire_side(d, x0, y0, x1, y1, accent, region, scene_fn, scene_h, anchor_num, wire_nums):
    """Tier 2: scene kiri + anchor + wire 1 baris di kanan."""
    card(d, x0, y0, x1, y1, accent)
    scene_fn(d, x0 + 6, y0 + 8, x0 + 114, y0 + 8 + scene_h)
    tx = x0 + 124
    tw = x1 - tx - 8
    yy = y0 + 8
    zone_label(d, tx, yy, region, accent, size=9.5)
    yy += 15
    yy += draw_anchor(d, tx, yy, tw, anchor_num, hsize=12.5, csize=11.0)
    yy += 2
    for num in wire_nums:
        yy += draw_wire(d, tx, yy, tw, num, size=10.5, min_size=7) + 1
    assert yy <= y1 - 4, "overflow zone %s" % region

def zone_tier3(d, x0, y0, x1, y1, accent, region, scene_fn, scene_h, anchor_num, wire_nums):
    """Tier 3: scene atas + anchor + wire terbungkus di bawah."""
    card(d, x0, y0, x1, y1, accent)
    scene_fn(d, x0 + 6, y0 + 8, x1 - 6, y0 + 8 + scene_h)
    tx = x0 + 8
    tw = x1 - tx - 8
    yy = y0 + 8 + scene_h + 4
    zone_label(d, tx, yy, region, accent, size=9.5)
    yy += 13
    yy += draw_anchor(d, tx, yy, tw, anchor_num, hsize=12.5, csize=11.0)
    yy += 1
    for num in wire_nums:
        yy += draw_wire_wrapped(d, tx, yy, tw, num, size=9.0)
    assert yy <= y1 - 4, "overflow zone %s" % region

def render():
    assert len(STORIES) == 39, "harus tepat 39 cerita"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Masthead 0,0 -> 1024,80
    d.rectangle([0, 0, W - 1, 79], fill=CARD, outline=BORDER, width=1)
    d.rectangle([0, 76, W - 1, 79], fill=INK)
    tf = font(36, bold=True, serif=True)
    tw = text_w(d, MASTHEAD_TITLE, tf)
    d.text(((W - tw) / 2, 4), MASTHEAD_TITLE, font=tf, fill=INK)
    df = font(15, bold=True)
    dw = text_w(d, MASTHEAD_DATE, df)
    d.text(((W - dw) / 2, 44), MASTHEAD_DATE, font=df, fill=ACCENT["asia_e"])
    sf = font(10.5)
    sw = text_w(d, MASTHEAD_SUB, sf)
    d.text(((W - sw) / 2, 63), MASTHEAD_SUB, font=sf, fill=SECOND)
    # Tier 1
    zone_1a(d)
    zone_colead(d, 652, 88, 1008, 246, ACCENT["mideast"], "MIDDLE EAST",
                scene_1b_missiles, 5)
    zone_colead(d, 652, 254, 1008, 412, ACCENT["namerica"], "NORTH AMERICA",
                scene_1c_blackfriday, 13)
    # Tier 2
    zone_wire_side(d, 16, 422, 506, 590, ACCENT["mideast"], "MIDDLE EAST",
                   scene_2a_mideast, 136, 6, (7, 8, 9, 10, 11, 12))
    zone_wire_side(d, 518, 422, 1008, 590, ACCENT["europe"], "EUROPE",
                   scene_2b_europe, 136, 20, (21, 22, 23, 24))
    zone_wire_side(d, 16, 598, 506, 754, ACCENT["namerica"], "NORTH AMERICA",
                   scene_2c_namerica, 124, 14, (15, 16, 17, 18, 19))
    zone_wire_side(d, 518, 598, 1008, 754, ACCENT["africa"], "AFRICA",
                   scene_2d_africa, 124, 25, (26, 27, 28))
    # Tier 3
    zone_tier3(d, 16, 764, 256, 996, ACCENT["latam"], "LATIN AMERICA",
               scene_3a_latam, 74, 29, (30, 31, 32))
    zone_tier3(d, 266, 764, 507, 996, ACCENT["oceania"], "OCEANIA",
               scene_3b_oceania, 74, 33, (34, 35))
    zone_tier3(d, 517, 764, 758, 996, ACCENT["sasia"], "SOUTH ASIA",
               scene_3c_sasia, 82, 36, (37,))
    zone_tier3(d, 768, 764, 1008, 996, ACCENT["seasia"], "SOUTHEAST ASIA",
               scene_3d_seasia, 82, 38, (39,))
    # Footer 0,1002 -> 1024,1024
    d.rectangle([0, 1002, W - 1, 1023], fill=CARD, outline=BORDER, width=1)
    ff = font(9.5)
    fw = text_w(d, FOOTER, ff)
    d.text(((W - fw) / 2, 1007), FOOTER, font=ff, fill=SECOND)
    return img

def main():
    img = render()
    img.save(OUT, format="JPEG", quality=90, subsampling=0)
    print("wrote %s %dx%d %d bytes" % (OUT, W, H, os.path.getsize(OUT)))

if __name__ == "__main__":
    main()
