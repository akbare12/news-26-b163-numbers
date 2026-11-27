#!/usr/bin/env python3
"""Render the news-image-20261126 entry (layout V159) for trial account b163.

One 1024x1024 PNG summing up Thursday 26 November 2026 world news.
Drawn fresh with Pillow at build time; main.py only copies entry.png.
All geometry is fixed; the script asserts its own layout rules before saving:
art-vs-text zero overlap, map panel vs cards/text zero overlap, deck max
2 lines, DATE CHECK exactly 7 items, ALSO items unique, pins on land
pixels (checked against a land mask), pins inside the panel, pin-pin
distance >= 2*radius+2, and every text box fully inside its parent box.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines that each fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, font, fill, lh, max_w=None):
    """Draw lines, return bbox of the drawn block."""
    top = y
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    w = 0
    for ln in lines:
        w = max(w, draw.textlength(ln, font=font))
    return (x, top, x + w, y)


def rects_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def rect_inside(inner, outer):
    return (inner[0] >= outer[0] and inner[1] >= outer[1]
            and inner[2] <= outer[2] and inner[3] <= outer[3])


# ---------------------------------------------------------------- palette
CREAM = (247, 243, 234)
NAVY = (20, 38, 74)
NAVY2 = (28, 52, 96)
GOLD = (201, 162, 39)
INK = (24, 24, 24)
MUTED = (84, 84, 84)
WHITE = (255, 255, 255)
HERO1_BG = (253, 233, 184)
HERO2_BG = (220, 233, 245)
HERO3_BG = (221, 240, 221)
CARD_BG = (255, 255, 255)
MAP_BG = (214, 234, 248)
LAND = (111, 162, 135)
LAND_DK = (88, 138, 112)
PIN = (192, 57, 43)
DATE_BG = (253, 236, 234)
RED = (178, 34, 34)

# ---------------------------------------------------------------- data
MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "THURSDAY 26 NOVEMBER 2026"
MASTHEAD_SUB = "NEWS-IMAGE 2026  |  $100 TOP 50  |  50 STORIES, 12 MAP PINS"

TIMELINE = [
    ("08:30 ET", "NBC airs 2025 parade rerun"),
    ("10:00", "NYC high-wind warning begins"),
    ("UKMTO 222-26", "Blast 50 nm west of Dubai"),
    ("MORNING", "Kharkiv couple, 37 and 38, killed"),
    ("MIDDAY", "STOXX 600 +1.6%, markets rebound"),
    ("EVENING", "Gold $3,572/oz, down 0.2%"),
]

HERO1 = {
    "kicker": "HERO 1  |  NEW YORK  |  [C]",
    "head": ["MACY'S 100TH PARADE POSTPONED",
             "— FIRST TIME EVER FOR WEATHER"],
    "deck": ("100th parade delayed to Sat 28 Nov, 08:30 ET. Balloons deflated "
             "Wed; gusts hit 60 mph. NBC airs 2025 rerun Thu 08:30. [C]"),
    "why": ("WHY IT MATTERS: America's most-watched parade, halted by "
            "weather for the first time in a century."),
    "badge": "100TH",
}

HERO2 = {
    "kicker": "HERO 2  |  STRAIT OF HORMUZ  |  [CL]",
    "head": ["IRGC CLAIMS 2 TANKERS",
             "HIT BY MINES IN HORMUZ"],
    "deck": ("IRGC claims 2 tankers hit mines in the Strait; 2M-barrel "
             "supertanker among them. [CL]"),
    "why": ("WHY IT MATTERS: War widens at the world's busiest oil "
            "chokepoint."),
    "badge": "2M",
}

HERO3 = {
    "kicker": "HERO 3  |  TRADE  |  [C]",
    "head": ["GLOBAL MARKETS REBOUND",
             "AS TARIFFS LAND SOFT"],
    "deck": ("STOXX 600 +1.6%, MSCI +0.4% as tariffs land softer than "
             "feared. China 20%, EU 15%. [C]"),
    "why": ("WHY IT MATTERS: Tariffs hit 14 partners — but markets bet "
            "the worst is priced in."),
    "badge": "+1.6%",
}

# (region, tag, headline, deck, accent)
CARDS = [
    ("GAZA", "[C]", "Hamas education deputy killed in Gaza strike",
     "Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed.",
     (178, 34, 34)),
    ("KYIV", "[C]", "Russian missile hits Kyiv mall; 7 hurt",
     "Ballistic strike hits Desnianskyi mall; 113 drones overnight.",
     (41, 84, 160)),
    ("BOGOR", "[C]", "Bogor mine flood: 13 dead, 13 missing",
     "Illegal gold mine floods 100 m down after heavy rain.",
     (30, 120, 90)),
    ("ISRAEL", "[R]", "Judge urges bribery charge dropped",
     "Court urges prosecutors to drop Case 4000, the sole bribery count.",
     (120, 90, 30)),
    ("N. KOREA", "[C]", "Kim tours nuclear plant, urges tactical nukes",
     "Kim presses wider use of tactical nuclear weapons.",
     (90, 40, 130)),
    ("SPACE", "[C]", "FCC clears 1m SpaceX orbital data satellites",
     "First US nod for space data centres; approved 25 Nov.",
     (20, 90, 140)),
    ("BRITAIN", "[C]", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show.",
     (150, 30, 90)),
    ("RUSSIA", "[R]", "Russia approves record military budget",
     "Biggest post-Soviet defence budget passes as war grinds on.",
     (160, 40, 40)),
    ("BANGKOK", "[C]", "Bangkok oil depot blast hurts 7",
     "Blast at Bangkok oil depot; fire out in 30 minutes.",
     (200, 120, 20)),
    ("GERMANY", "[C]", "2 held over German synagogue plot",
     "Iraqi suspects held in Cologne and Heidelberg over March plot.",
     (60, 60, 60)),
]

# ALSO: (tag, sentence) — every item a complete sentence, distinct story.
ALSO = [
    ("[C]", "US Bitcoin ETFs post record $4.94bn Nov outflows."),
    ("[R]", "Kushner calls Putin a \u201cgrandmaster of politics\u201d."),
    ("[R]", "Nvidia halts AI server shipments to 4 countries."),
    ("[C]", "Malaysia sues Google for $146m over harmful content."),
    ("[C]", "Congo Ebola outbreak: 12,021 cases, 5,904 dead."),
    ("[C]", "ECB picks Pablo Hern\u00e1ndez de Cos as its new chief."),
    ("[C]", "NFL Thanksgiving: Bears 39-35 Lions; Eagles 39-38 Cowboys; Bills 13-10 Chiefs."),
    ("[C]", "Philadelphia parade, oldest in the US, goes TV-only."),
    ("[C]", "NYC Mayor Mamdani skips parade after foot surgery."),
    ("[C]", "OPEC+ to meet 29 Nov to decide 2027 output."),
    ("[CL]", "UKMTO Warning 223-26: tanker hit 18 nm east of Khasab, 25 Nov."),
    ("[CL]", "Musk pledges 2 SpaceX shares per child."),
    ("[C]", "Poundland enters administration; 11,000 jobs at risk."),
    ("[C]", "Belarus offers to fly Zelensky to Moscow; he declines."),
    ("[C]", "Merz warns Russia's ambitions go beyond Ukraine."),
    ("[C]", "Copernicus confirms longest stretch above 2\u00b0C warming."),
    ("[C]", "Eisenkot seals first Israel coalition deal."),
    ("[C]", "UK airbases on alert over drone threat."),
    ("[C]", "Norse Atlantic halts flights, warns of bankruptcy."),
    ("[C]", "Estonia decides to close its border."),
    ("[R]", "Ukraine drones damage 5 jets at Savasleyka base."),
    ("[C]", "18 wounded in Kryvyi Rih strike."),
    ("[R]", "Cargo ship near Odesa reportedly hit."),
    ("[C]", "UN rights chief warns of atrocity risk in Gaza."),
    ("[C]", "Subkhankulovo pump station burns in Russia."),
    ("[C]", "Two Italians killed in Iranian drone attack in Kuwait."),
    ("[C]", "Guinea-Bissau delays elections to November 2028."),
    ("[C]", "Bank of Korea raises rate 0.25pp to 3.25%."),
    ("[C]", "Spain votes 29 Nov 2026."),
    ("[C]", "Paul Mackenzie convicted of terrorism charges in Mombasa."),
    ("[C]", "Diesel tanker sinks off Ibiza, 1 dead."),
    ("[C]", "Nvidia -3.91% to $149.30, $2.3tn off peak."),
    ("[C]", "S&P futures +0.5% as Wall St shuts."),
    ("[C]", "Indonesia faces 18% tariff in US salvo."),
    ("[C]", "EU faces 15%; Vietnam up to 35% if talks fail."),
    ("[C]", "Brent Wed +3.5% to $94.61 before Thu dip."),
    ("[C]", "WTI $83.32, +0.2% Thu."),
]

DATE_CHECK = [
    "COP31 failed 22 Nov",
    "Shenzhou-24 launched 25 Nov",
    "Cairo tanker 31 killed 25 Nov",
    "Cartagena hostages freed 25 Nov",
    "Australia\u2013Solomon pact 25 Nov",
    "UK energy +26% 25 Nov",
    "Huawei convicted 24 Nov",
]

FOOTER = ("Sources: Reuters  |  AP  |  BBC  |  CNN  |  UKMTO  |  ONS  |  FCC  |  KCNA   "
          "—   All stories happened or were first reported on Thursday 26 November 2026.   "
          "Entry: news-image-20261126  |  b163  |  Layout V159")

# ---------------------------------------------------------------- map data
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
     (-79, 9), (-80, 13), (-84, 16), (-87, 21), (-90, 21), (-91, 19),
     (-96, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25),
     (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44),
     (-60, 47), (-55, 47), (-60, 52), (-65, 58), (-68, 55), (-75, 62),
     (-80, 66), (-85, 66), (-90, 69), (-95, 69), (-110, 68), (-125, 70),
     (-140, 70), (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-20, 74), (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-60, 70)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-52, -32),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-52, 4), (-55, 6), (-60, 8), (-62, 9), (-68, 11),
     (-72, 12), (-75, 10), (-77, 7)],
    # Africa
    [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 27), (37, 22),
     (39, 18), (41, 15), (43, 11), (48, 11), (51, 10), (44, 5), (41, 0),
     (40, -5), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
     (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (9, -4),
     (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    # Eurasia (Europe + Asia incl. Arabia, India, SE Asia mainland, Korea)
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (0, 51),
     (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (12, 65),
     (18, 69), (25, 71), (32, 70), (40, 68), (45, 68), (55, 69), (65, 69),
     (75, 72), (85, 74), (95, 76), (105, 77), (115, 73), (125, 72),
     (135, 72), (145, 72), (155, 70), (162, 66), (170, 66), (178, 65),
     (178, 62), (170, 60), (162, 58), (158, 52), (155, 58), (150, 60),
     (142, 59), (142, 55), (140, 48), (138, 44), (135, 43), (130, 42),
     (127, 40), (122, 38), (120, 35), (122, 30), (120, 27), (115, 22),
     (110, 20), (108, 18), (105, 10), (103, 8), (100, 7), (98, 10),
     (95, 15), (92, 21), (90, 22), (86, 20), (82, 17), (80, 13), (77, 8),
     (75, 12), (72, 20), (68, 23), (65, 25), (61, 25), (58, 26), (56, 26),
     (54, 24), (52, 25), (50, 26), (48, 29), (47, 30), (44, 29), (42, 27),
     (40, 24), (39, 21), (38, 18), (35, 28), (36, 36), (33, 36), (30, 36),
     (27, 37), (23, 36), (22, 37), (19, 40), (19, 42), (15, 44), (13, 45),
     (10, 44), (8, 44), (7, 44), (3, 43), (0, 40), (-2, 37), (-6, 36),
     (-9, 37)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37), (141, 39),
     (141, 41), (143, 42), (145, 44), (142, 45), (140, 40), (138, 37)],
    # Korea peninsula (bulge the Eurasia outline misses)
    [(126.5, 41), (128, 40), (129, 38), (128.5, 36), (127, 34.5),
     (125.5, 34.8), (124, 36.5), (124.5, 38.5), (125.5, 40)],
    # Sumatra
    [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (106, -6), (104, -4),
     (101, -1), (97, 3)],
    # Borneo
    [(109, 1), (111, 3), (113, 4), (116, 6), (118, 2), (117, -2), (115, -4),
     (112, -3), (110, 0)],
    # New Guinea
    [(131, -1), (134, -2), (137, -3), (140, -4), (143, -6), (146, -8),
     (148, -9), (147, -8), (141, -7), (136, -4), (132, -2)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (48, -20), (45, -25), (43, -22)],
    # Philippines
    [(120, 18), (122, 17), (121, 14), (122, 11), (124, 10), (126, 8),
     (124, 12), (121, 16)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40),
     (172, -43), (168, -46)],
]
# Java spine (lon, lat) — drawn as a thick line so the island reads clearly.
JAVA_SPINE = [(105.5, -6.0), (108.0, -6.6), (110.5, -6.9), (113.0, -7.4),
              (114.4, -7.8)]

# Map geometry: drawing area inside the map panel; legend sits below it.
MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 14, 660, 346, 800
MAP_LON0, MAP_LON1, MAP_LAT0, MAP_LAT1 = -168, 192, -58, 84
PIN_R = 6
# (number, lon, lat, legend label, dx, dy) — dx/dy shift the drawn pin
# from its geographic anchor, joined by a leader line. Needed for the
# close pairs: NYC/Washington, Gaza/Jerusalem, Kyiv/Moscow, Hormuz/Dubai.
PINS = [
    ("01", -76.0, 39.0, "New York \u00b7 Macy's", 0, 0),
    ("02", -0.1, 51.5, "London \u00b7 UK migration", 0, 0),
    ("03", 30.5, 50.4, "Kyiv \u00b7 Mall missile", 0, 0),
    ("04", 35.8, 31.8, "Gaza \u00b7 Hamas official", 0, 0),
    ("05", 56.5, 26.5, "Hormuz \u00b7 Tanker mines", 0, 0),
    ("06", 100.5, 13.7, "Bangkok \u00b7 Oil depot blast", 0, 0),
    ("07", 125.7, 39.0, "Pyongyang \u00b7 Kim nuclear tour", 0, 0),
    ("08", 106.8, -6.6, "Bogor \u00b7 Mine flood", 0, 0),
    ("09", -77.0, 38.9, "Washington \u00b7 FCC satellites", -16, 0),
    ("10", 37.6, 55.7, "Moscow \u00b7 Russia budget", 20, -6),
    ("11", 35.7, 31.8, "Jerusalem \u00b7 Netanyahu case", 0, 18),
    ("12", 55.3, 26.0, "Dubai \u00b7 UKMTO 222-26", 16, 0),
]


def map_xy(lon, lat):
    x = MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0) * (MAP_Y1 - MAP_Y0)
    return (x, y)


# ---------------------------------------------------------------- render
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    text_rects = []   # (bbox, parent_box, label)
    art_rects = []    # (bbox, label)
    section_rects = []  # (bbox, label)

    def note_text(bbox, parent, label):
        text_rects.append((bbox, parent, label))

    def note_art(bbox, label):
        art_rects.append((bbox, label))

    # ---- masthead (8..66) ----
    mast = (10, 8, 1014, 66)
    section_rects.append((mast, "masthead"))
    d.rectangle(mast, fill=NAVY)
    d.rectangle((10, 62, 1014, 66), fill=GOLD)
    bb = draw_lines(d, [MASTHEAD_TITLE], 22, 14, F(30, True), WHITE, 34)
    note_text(bb, mast, "masthead title")
    bb = draw_lines(d, [MASTHEAD_DATE], 640, 14, F(16, True), (255, 214, 90), 20)
    note_text(bb, mast, "masthead date")
    bb = draw_lines(d, [MASTHEAD_SUB], 640, 36, F(9, False), (200, 210, 230), 12)
    note_text(bb, mast, "masthead sub")

    # ---- timeline strip (70..96) ----
    tl = (10, 70, 1014, 96)
    section_rects.append((tl, "timeline"))
    d.rectangle(tl, fill=(232, 226, 208))
    slot_w = (tl[2] - tl[0]) / len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        x = tl[0] + 8 + i * slot_w
        bb1 = draw_lines(d, [when], x, 74, F(9, True), NAVY, 11)
        note_text(bb1, tl, "timeline when %d" % i)
        bb2 = draw_lines(d, [what], x, 85, F(8, False), INK, 10)
        note_text(bb2, tl, "timeline what %d" % i)

    # ---- hero 1 full width (100..252) ----
    h1 = (10, 100, 1014, 252)
    section_rects.append((h1, "hero1"))
    d.rectangle(h1, fill=HERO1_BG)
    d.rectangle((10, 100, 1014, 104), fill=GOLD)
    art1 = (18, 110, 288, 244)
    note_art(art1, "hero1 art")
    # balloon scene: sky, balloon, basket, street
    d.rectangle(art1, fill=(168, 205, 235))
    d.ellipse((48, 118, 258, 208), fill=(214, 48, 49))
    d.ellipse((98, 118, 208, 208), fill=(240, 120, 60))
    d.ellipse((128, 118, 178, 208), fill=(255, 214, 90))
    d.line((120, 208, 138, 232), fill=INK, width=2)
    d.line((186, 208, 168, 232), fill=INK, width=2)
    d.rectangle((132, 230, 174, 242), fill=(120, 72, 20))
    d.rectangle((18, 242, 288, 244), fill=(90, 90, 90))
    d.ellipse((30, 128, 70, 148), fill=WHITE)
    d.ellipse((220, 126, 268, 146), fill=WHITE)
    bb = draw_lines(d, [HERO1["badge"]], 940, 110, F(16, True), RED, 20)
    note_text(bb, h1, "hero1 badge")
    tx = 306
    bb = draw_lines(d, [HERO1["kicker"]], tx, 108, F(11, True), RED, 14)
    note_text(bb, h1, "hero1 kicker")
    bb = draw_lines(d, HERO1["head"], tx, 126, F(23, True), NAVY, 28)
    note_text(bb, h1, "hero1 head")
    deck_lines = wrap(d, HERO1["deck"], F(13, False), 1014 - 16 - tx)
    assert len(deck_lines) <= 2, "hero1 deck lines %d" % len(deck_lines)
    bb = draw_lines(d, deck_lines, tx, 186, F(13, False), INK, 17)
    note_text(bb, h1, "hero1 deck")
    why_lines = wrap(d, HERO1["why"], F(11, True), 1014 - 16 - tx)
    assert len(why_lines) <= 2, "hero1 why lines %d" % len(why_lines)
    bb = draw_lines(d, why_lines, tx, 222, F(11, True), NAVY2, 14)
    note_text(bb, h1, "hero1 why")

    # ---- heroes 2 and 3 side by side (256..392) ----
    def draw_small_hero(box, hero, bg, art_kind):
        section_rects.append((box, "hero23"))
        d.rectangle(box, fill=bg)
        d.rectangle((box[0], box[1], box[2], box[1] + 4), fill=GOLD)
        ax0, ay0, ax1, ay1 = box[0] + 8, box[1] + 12, box[0] + 138, box[3] - 8
        note_art((ax0, ay0, ax1, ay1), "small hero art")
        if art_kind == "tanker":
            d.rectangle((ax0, ay0, ax1, ay1), fill=(120, 160, 190))
            d.rectangle((ax0 + 8, ay0 + 62, ax1 - 8, ay1 - 22), fill=(60, 60, 60))
            d.rectangle((ax0 + 8, ay0 + 62, ax1 - 8, ay0 + 74), fill=(192, 57, 43))
            d.rectangle((ax0 + 52, ay0 + 34, ax0 + 78, ay0 + 62), fill=(40, 40, 40))
            d.ellipse((ax0 + 20, ay0 + 8, ax0 + 46, ay0 + 34), fill=(240, 120, 60))
            d.ellipse((ax0 + 84, ay0 + 14, ax0 + 104, ay0 + 34), fill=(255, 200, 90))
            d.rectangle((ax0, ay1 - 22, ax1, ay1), fill=(40, 90, 130))
        else:  # chart
            d.rectangle((ax0, ay0, ax1, ay1), fill=(200, 228, 200))
            base = ay1 - 14
            bars = [18, 26, 22, 38, 52, 66]
            bw = (ax1 - ax0 - 16) // len(bars)
            for i, bh in enumerate(bars):
                x0 = ax0 + 8 + i * bw
                d.rectangle((x0, base - bh, x0 + bw - 4, base), fill=(30, 120, 90))
            d.line((ax0 + 6, ay0 + 30, ax1 - 6, ay0 + 10), fill=RED, width=3)
            d.line((ax0, base, ax1, base), fill=INK, width=2)
        tx2 = box[0] + 148
        tw = box[2] - 8 - tx2
        bb = draw_lines(d, [hero["kicker"]], tx2, box[1] + 10, F(10, True), RED, 13)
        note_text(bb, box, "small hero kicker")
        bb = draw_lines(d, hero["head"], tx2, box[1] + 28, F(15, True), NAVY, 19)
        note_text(bb, box, "small hero head")
        deck_lines = wrap(d, hero["deck"], F(11, False), tw)
        assert len(deck_lines) <= 2, "small hero deck %d" % len(deck_lines)
        bb = draw_lines(d, deck_lines, tx2, box[1] + 70, F(11, False), INK, 14)
        note_text(bb, box, "small hero deck")
        why_lines = wrap(d, hero["why"], F(10, True), tw)
        assert len(why_lines) <= 2, "small hero why %d" % len(why_lines)
        bb = draw_lines(d, why_lines, tx2, box[1] + 102, F(10, True), NAVY2, 13)
        note_text(bb, box, "small hero why")
        bb = draw_lines(d, [hero["badge"]], box[2] - 70, box[1] + 8,
                        F(13, True), RED, 16)
        note_text(bb, box, "small hero badge")

    draw_small_hero((10, 256, 507, 392), HERO2, HERO2_BG, "tanker")
    draw_small_hero((517, 256, 1014, 392), HERO3, HERO3_BG, "chart")

    # ---- 10 cards, 5 cols x 2 rows (396..632) ----
    cards_box = (10, 396, 1014, 632)
    section_rects.append((cards_box, "cards"))
    gap = 6
    cw = (cards_box[2] - cards_box[0] - gap * 4) // 5
    ch = 114
    for idx, (region, tag, head, deck, accent) in enumerate(CARDS):
        r, c = divmod(idx, 5)
        x0 = cards_box[0] + c * (cw + gap)
        y0 = cards_box[1] + r * (ch + 8)
        box = (x0, y0, x0 + cw, y0 + ch)
        section_rects.append((box, "card %d" % idx))
        d.rectangle(box, fill=CARD_BG)
        d.rectangle((x0, y0, x0 + cw, y0 + 4), fill=accent)
        d.rectangle((x0, y0, x0 + cw, y0 + 18), outline=(210, 210, 210))
        bb = draw_lines(d, [region], x0 + 8, y0 + 6, F(10, True), accent, 12)
        note_text(bb, box, "card tag %d" % idx)
        bb = draw_lines(d, [tag], x0 + cw - 34, y0 + 6, F(10, True), RED, 12)
        note_text(bb, box, "card taglit %d" % idx)
        head_lines = wrap(d, head, F(12, True), cw - 16)
        assert len(head_lines) <= 2, "card %d head %d lines" % (idx, len(head_lines))
        bb = draw_lines(d, head_lines, x0 + 8, y0 + 22, F(12, True), INK, 15)
        note_text(bb, box, "card head %d" % idx)
        deck_lines = wrap(d, deck, F(10, False), cw - 16)
        assert len(deck_lines) <= 2, "card %d deck %d lines" % (idx, len(deck_lines))
        bb = draw_lines(d, deck_lines, x0 + 8, y0 + 54, F(10, False), MUTED, 12)
        note_text(bb, box, "card deck %d" % idx)
        # mini art strip at the card foot: simple geometric scene, no text.
        art = (x0 + 8, y0 + 84, x0 + cw - 8, y0 + 106)
        note_art(art, "card art %d" % idx)
        d.rectangle(art, fill=(238, 238, 230))
        cx = (art[0] + art[2]) // 2
        cy = (art[1] + art[3]) // 2
        kind = idx % 5
        if kind == 0:
            d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=accent)
        elif kind == 1:
            d.polygon([(cx, cy - 10), (cx + 10, cy + 8), (cx - 10, cy + 8)],
                      fill=accent)
        elif kind == 2:
            d.rectangle((cx - 9, cy - 6, cx + 9, cy + 6), fill=accent)
        elif kind == 3:
            d.line((cx - 10, cy + 8, cx, cy - 10), fill=accent, width=3)
            d.line((cx, cy - 10, cx + 10, cy + 8), fill=accent, width=3)
        else:
            d.ellipse((cx - 10, cy - 5, cx - 1, cy + 5), fill=accent)
            d.ellipse((cx + 1, cy - 5, cx + 10, cy + 5), fill=accent)

    # ---- map panorama (636..892) left, ALSO (636..892) right ----
    map_box = (10, 636, 360, 892)
    also_box = (368, 636, 1014, 892)
    section_rects.append((map_box, "map panel"))
    section_rects.append((also_box, "also panel"))
    d.rectangle(map_box, fill=MAP_BG)
    d.rectangle(also_box, fill=CARD_BG)
    d.rectangle((10, 636, 596, 640), fill=NAVY)
    d.rectangle((604, 636, 1014, 640), fill=NAVY)
    bb = draw_lines(d, ["WHERE IT HAPPENED — WORLD MAP"], 18, 644,
                    F(11, True), NAVY, 14)
    note_text(bb, map_box, "map title")
    bb = draw_lines(d, ["ALSO ON 26 NOVEMBER"], 378, 644, F(11, True), NAVY, 14)
    note_text(bb, also_box, "also title")

    # land mask for the pin-on-land check (same shapes, same projection)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for poly in CONTINENTS:
        md.polygon([map_xy(lon, lat) for lon, lat in poly], fill=255)
    java_pts = [map_xy(lon, lat) for lon, lat in JAVA_SPINE]
    md.line(java_pts, fill=255, width=7)
    # draw land on the visible image too
    for poly in CONTINENTS:
        d.polygon([map_xy(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_DK)
    d.line(java_pts, fill=LAND, width=7)
    d.line(java_pts, fill=LAND_DK, width=1)
    # graticule hint: equator
    eq_y = map_xy(0, 0)[1]
    d.line((MAP_X0, eq_y, MAP_X1, eq_y), fill=(160, 190, 210), width=1)

    # pins: red circles, white 2-digit numbers, 7px bold; offset pins get
    # a leader line from their geographic anchor to the drawn circle.
    # Leaders first so every pin circle draws on top of every line.
    pin_xy = {}
    for num, lon, lat, label, dx, dy in PINS:
        ax, ay = map_xy(lon, lat)
        pin_xy[num] = (ax + dx, ay + dy)
        if dx or dy:
            d.line((ax, ay, ax + dx, ay + dy), fill=(110, 110, 110), width=1)
    for num, lon, lat, label, dx, dy in PINS:
        px, py = pin_xy[num]
        d.ellipse((px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R),
                  fill=PIN, outline=WHITE, width=1)
        tw = d.textlength(num, font=F(7, True))
        th = F(7, True).getbbox(num)[3]
        d.text((px - tw / 2, py - th / 2 - 1), num, font=F(7, True),
               fill=WHITE)
    # pin guide legend, two columns below the map drawing area
    bb = draw_lines(d, ["PIN GUIDE"], 18, 802, F(9, True), NAVY, 12)
    note_text(bb, map_box, "pin guide title")
    for ci in range(2):
        lx = 18 if ci == 0 else 190
        ly = 816
        for num, lon, lat, label, dx, dy in PINS[ci * 6:(ci + 1) * 6]:
            d.ellipse((lx, ly + 2, lx + 12, ly + 14), fill=PIN)
            tw = d.textlength(num, font=F(7, True))
            d.text((lx + 6 - tw / 2, ly + 3), num, font=F(7, True), fill=WHITE)
            bb = draw_lines(d, [label], lx + 17, ly + 2, F(8, False), INK, 12)
            note_text(bb, map_box, "pin legend %s" % num)
            ly += 12

    # ---- ALSO: four columns, balanced by wrapped lines (8px font) ----
    also_font = F(8, False)
    also_lh, also_gap, also_y0 = 10, 2, 660
    col_w = 151
    col_x = [376, 535, 694, 853]
    also_lines = []
    for tag, sent in ALSO:
        lines = wrap(d, tag + " " + sent, also_font, col_w)
        assert len(lines) <= 4, "also item wraps %d lines: %s" % (len(lines), sent)
        also_lines.append(lines)
    total_lines = sum(len(ls) for ls in also_lines)
    target = total_lines / 4.0
    chunks, cur, cur_lines = [], [], 0
    for i, lines in enumerate(also_lines):
        if cur and cur_lines + len(lines) > target and len(chunks) < 3:
            chunks.append(cur)
            cur, cur_lines = [], 0
        cur.append(i)
        cur_lines += len(lines)
    chunks.append(cur)
    assert len(chunks) == 4, "also chunks %d" % len(chunks)
    for ci, idxs in enumerate(chunks):
        y = also_y0
        for i in idxs:
            bb = draw_lines(d, also_lines[i], col_x[ci], y, also_font, INK, also_lh)
            note_text(bb, also_box, "also %d" % i)
            y += len(also_lines[i]) * also_lh + also_gap

    # ---- DATE CHECK (896..946): exactly 7 items, 2 lines ----
    dc_box = (10, 896, 1014, 946)
    section_rects.append((dc_box, "date check"))
    d.rectangle(dc_box, fill=DATE_BG)
    d.rectangle(dc_box, outline=RED, width=2)
    assert len(DATE_CHECK) == 7, "DATE CHECK must be exactly 7, got %d" % len(DATE_CHECK)
    bb = draw_lines(d, ["DATE CHECK — NOT 26 NOV, LEFT OUT ON PURPOSE:"],
                    20, 902, F(10, True), RED, 13)
    note_text(bb, dc_box, "date check label")
    line1 = "  \u00b7  ".join(DATE_CHECK[:4])
    line2 = "  \u00b7  ".join(DATE_CHECK[4:])
    bb = draw_lines(d, [line1], 20, 918, F(10, False), INK, 13)
    note_text(bb, dc_box, "date check line1")
    bb = draw_lines(d, [line2], 20, 933, F(10, False), INK, 13)
    note_text(bb, dc_box, "date check line2")

    # ---- footer (950..1016) ----
    ft_box = (10, 950, 1014, 1016)
    section_rects.append((ft_box, "footer"))
    d.rectangle(ft_box, fill=NAVY)
    flines = wrap(d, FOOTER, F(9, False), 994)
    assert len(flines) <= 2, "footer wraps %d lines" % len(flines)
    bb = draw_lines(d, flines, 20, 960, F(9, False), (210, 220, 235), 12)
    note_text(bb, ft_box, "footer")

    # ---------------------------------------------------------------- asserts
    # 1. text inside its parent box, every side
    for bbox, parent, label in text_rects:
        assert rect_inside(bbox, parent), \
            "text outside parent %s: %s vs %s" % (label, bbox, parent)
    # 2. art vs text: zero intersection (incl. titles)
    for ab, alabel in art_rects:
        for tb, _parent, tlabel in text_rects:
            assert not rects_overlap(ab, tb), \
                "art/text overlap: %s vs %s" % (alabel, tlabel)
    # 3. sections do not overlap each other
    for i in range(len(section_rects)):
        for j in range(i + 1, len(section_rects)):
            a, an = section_rects[i]
            b, bn = section_rects[j]
            if an.startswith("card ") or bn.startswith("card "):
                continue  # cards are children of the cards box
            assert not rects_overlap(a, b), "section overlap: %s vs %s" % (an, bn)
    # 4. map panel vs every card box: zero intersection
    for a, an in section_rects:
        if an.startswith("card "):
            assert not rects_overlap(a, map_box), "map vs card overlap: %s" % an
    # 5. pins: anchor AND drawn centre on land pixels (mask check),
    #    drawn centre inside panel with margin
    for num, lon, lat, label, dx, dy in PINS:
        ax, ay = map_xy(lon, lat)
        px, py = ax + dx, ay + dy
        for cx, cy, what in ((ax, ay, "anchor"), (px, py, "centre")):
            ix, iy = int(round(cx)), int(round(cy))
            assert mask.getpixel((ix, iy)) == 255, \
                "pin %s %s (%s) not on land at (%d,%d)" % (num, what, label, ix, iy)
        assert (MAP_X0 + PIN_R + 2 <= px <= MAP_X1 - PIN_R - 2
                and MAP_Y0 + PIN_R + 2 <= py <= MAP_Y1 - PIN_R - 2), \
            "pin %s outside panel margin" % num
    # 6. pin vs pin: centre distance >= 2*radius + 2
    nums = list(pin_xy.keys())
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            ax, ay = pin_xy[nums[i]]
            bx, by = pin_xy[nums[j]]
            dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
            assert dist >= 2 * PIN_R + 2, \
                "pins %s/%s too close: %.1f" % (nums[i], nums[j], dist)
    # 7. ALSO duplicate scan: no repeated story (normalised first 12 chars
    #    of the sentence after the tag must be unique; also no hero repeat)
    keys = []
    for tag, sent in ALSO:
        k = sent.lower().strip()[:24]
        assert k not in keys, "duplicate ALSO story: %s" % sent
        keys.append(k)
    hero_words = ["macy", "hormuz", "tariff"]
    for tag, sent in ALSO:
        low = sent.lower()
        assert not any(w in low for w in
                       ["macy's parade postponed", "irgc claims 2 tankers",
                        "global markets rebound"]), \
            "ALSO repeats a hero: %s" % sent
    # 7b. story counts: 3 heroes + 10 cards + 37 ALSO = 50 stories; 12 pins
    assert len(ALSO) == 37, "ALSO must be 37, got %d" % len(ALSO)
    assert len(PINS) == 12, "pins must be 12, got %d" % len(PINS)
    assert 3 + 10 + len(ALSO) == 50, "total stories must be 50"
    assert "50 STORIES" in MASTHEAD_SUB and "12 MAP PINS" in MASTHEAD_SUB, \
        "masthead counts wrong: %s" % MASTHEAD_SUB
    # 8. required phrases present in the drawn text
    all_text = " ".join([HERO1["deck"], HERO2["deck"], HERO3["deck"]]
                        + [c[3] for c in CARDS]
                        + [s for _t, s in ALSO])
    assert "outflows" in all_text and "$4.94bn" in all_text, "bitcoin line wrong"
    assert "grandmaster of politics" in all_text, "kushner quote wrong"
    for banned in ("significant figure", "Bangchak", "AWACS",
                   "Brazil wins WTO", "Australia passes new gas law",
                   "third senior Hamas official"):
        assert banned not in all_text, "banned phrase present: %s" % banned
    assert "186" not in all_text and "161" not in all_text \
        and "720" not in all_text, "stale 22 Nov number"
    dc_text = " ".join(DATE_CHECK)
    assert "Trump tariffs" not in dc_text and "Ras Tanura" not in dc_text \
        and "Riyadh" not in dc_text, "DATE CHECK has a forbidden item"
    assert "Ras Tanura" not in all_text, "Ras Tanura used more than 0x"
    assert all_text.count("Philadelphia") == 1, "Philadelphia must appear 1x"

    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("entry.png sha256:", hashlib.sha256(data).hexdigest())
    print("entry.png bytes:", len(data))
    print("entry.png size:", img.size)
    print("stories: heroes 3 + cards 10 + also 37 = 50; timeline 6 + datecheck 7 extra")
    print("pins:", len(PINS), "all anchors+centres on land; pin-pin min dist OK")
    print("asserts: PASS")


if __name__ == "__main__":
    main()
