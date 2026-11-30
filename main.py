#!/usr/bin/env python3
"""news-image-20261129 -- one-page newspaper of Sunday 29 November 2026.

Draws a 1024x1024 PNG summing up the world's news of Sunday 29 November
2026: 46 dated stories across 13 regions, with Spain's election as the one
giant hero, the Hormuz tanker claim and Zelensky's ceasefire offer as the
two big cards below it, a world map with numbered pins, a UTC strip, a
region strip, and a DATE CHECK box.

Written from scratch for this bounty. All facts were gathered from public
news reporting of 29 November 2026 and paraphrased in our own words; all
drawings are simple geometric scenes drawn by this program.

Runtime: Python 3, no network, deterministic. Uses Pillow when available
(guarded import); otherwise falls back to a pure-stdlib renderer that draws
the same page with a tiny built-in bitmap font and writes the PNG by hand.

Output: an explicit path argument wins. With no argument the program tries,
in order, $MAKEFUN_OUTPUT_DIR/entry.png, /output/entry.png, then
output/entry.png (creating directories as needed). It never defaults to a
bare relative "entry.png" in the working directory.
"""

import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:  # pragma: no cover - grader may lack Pillow
    HAS_PIL = False

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (18, 40, 75)
NAVY_LT = (31, 62, 110)
RED = (176, 30, 36)
RED_DK = (140, 20, 26)
BLUE = (31, 78, 121)
GREEN = (46, 125, 50)
GOLD = (180, 130, 30)
GREY = (110, 110, 105)
LGREY = (225, 220, 208)
CREAM = (255, 252, 244)
SKY = (178, 214, 235)
SEA = (64, 120, 165)
SAND = (226, 205, 160)
TEAL = (0, 121, 107)

CHIP_FILL = {
    "OFFICIAL": (18, 90, 60),
    "CONFIRMED": (31, 78, 121),
    "REPORTED": (176, 110, 20),
    "CLAIM": (176, 30, 36),
}

# ---------------------------------------------------------------- data
# Each story: (number, place, headline, body, sources, chip, region)
# Headlines and bodies are our own paraphrases of the day's reporting.
# Times are UTC unless a line says otherwise.

HERO = {
    "n": 1,
    "place": "MADRID",
    "region": "Europe",
    "headline": "Spain's right wins 186 of 350 seats; Sanchez concedes",
    "seat_line": "PP 132 + UPN 2  |  Vox 52  |  Others 48  |  PSOE 116",
    "arith": "PP + ally UPN + Vox = 186 of 350 seats - a majority is 176",
    "counted": "99.7% counted - Interior Ministry - 19:00 UTC polls close",
    "why": "WHY IT MATTERS  Ends Sanchez's 8 years in power. The right bloc "
           "can govern without a deal with the Socialists. Congress meets 23 Dec.",
    "turnout": "Reports: turnout over 79%, highest since 1982",
    "sources": "Sun 29 Nov - Interior Ministry - RTE - CNN - France 24",
    "chip": "OFFICIAL",
}

BIG = [
    {
        "n": 2, "place": "STRAIT OF HORMUZ", "region": "Middle East",
        "headline": "Iran's Guards say 3 tankers hit mines in Hormuz",
        "body": "Not verified: the US says the main lanes are clear. "
                "No independent confirmation of the claim yet.",
        "sources": "Sun 29 Nov - Tasnim - Al Jazeera - CENTCOM",
        "chip": "CLAIM", "scene": "tanker",
        "flag": "3 TANKERS, IRAN SAYS",
    },
    {
        "n": 3, "place": "KYIV", "region": "Eastern Europe",
        "headline": "Zelensky offers a ceasefire on the current front line",
        "body": "\"A very big compromise,\" he says. Trump calls the "
                "offer \"progress\". About 08:00 UTC report.",
        "sources": "Sun 29 Nov - Al Jazeera - Kyiv Post",
        "chip": "CONFIRMED", "scene": "flags",
        "flag": "CEASEFIRE OFFER",
    },
]

SMALL = [
    {
        "n": 4, "place": "INNER MONGOLIA", "region": "Space",
        "headline": "Shenzhou-23 lands with Pakistan's first astronaut",
        "body": "189 days in orbit for two of the three crew.",
        "sources": "21:21 UTC landing - Xinhua - CMSA - RTHK",
        "chip": "OFFICIAL", "scene": "capsule", "flag": "LANDED 21:21 UTC",
    },
    {
        "n": 5, "place": "BERN", "region": "Europe",
        "headline": "Swiss voters ease limits on arms exports",
        "body": "54.3% yes in the national referendum.",
        "sources": "11:00 UTC polls close - swissinfo - AFP",
        "chip": "OFFICIAL", "scene": "ballot", "flag": "54.3% YES",
    },
    {
        "n": 6, "place": "JERUSALEM", "region": "Middle East",
        "headline": "Israel backs pilot deployment of Gaza stabilisation force",
        "body": "Its task: disarm Hamas. Ben-Gvir votes no.",
        "sources": "Sun 29 Nov - France 24 - CNBC - Arab News",
        "chip": "OFFICIAL", "scene": "building", "flag": "PILOT APPROVED",
    },
    {
        "n": 7, "place": "KOHLU, PAKISTAN", "region": "South Asia",
        "headline": "Gunmen kill 11 coal miners in Balochistan",
        "body": "11 dead, taken from two trucks, police say.",
        "sources": "Sun 29 Nov - Reuters - Dawn - Arab News",
        "chip": "CONFIRMED", "scene": "mine", "flag": "11 MINERS KILLED",
    },
    {
        "n": 8, "place": "WEST KORDOFAN", "region": "North Africa",
        "headline": "Drone strikes kill 14 civilians in Sudan",
        "body": "14 dead: 8 in a car, 6 in a restaurant.",
        "sources": "Sun 29 Nov - AFP - Sudan Tribune",
        "chip": "REPORTED", "scene": "drone", "flag": "14 KILLED",
    },
    {
        "n": 9, "place": "CRETE, GREECE", "region": "Europe",
        "headline": "Crete sees 2,027 migrant arrivals in one day",
        "body": "2,027 in 24 h, most this year, minister says.",
        "sources": "Sun 29 Nov - Kathimerini - AA - Greek Herald",
        "chip": "OFFICIAL", "scene": "boat", "flag": "2,027 ARRIVALS",
    },
    {
        "n": 10, "place": "SHARIATPUR", "region": "South Asia",
        "headline": "Lockdown clashes kill 2 in Bangladesh",
        "body": "2 dead as Awami League lockdown begins.",
        "sources": "Sun 29 Nov - Dhaka Tribune - TBS - ANI",
        "chip": "CONFIRMED", "scene": "street", "flag": "2 KILLED",
    },
    {
        "n": 11, "place": "BOLOGNA", "region": "Europe",
        "headline": "Italy beat Spain to win a 4th straight Davis Cup",
        "body": "2-1 final win; their 4th title in a row.",
        "sources": "About 22:00 UTC title win - ITF - Tennis Majors",
        "chip": "OFFICIAL", "scene": "tennis", "flag": "ITALY 2-1 SPAIN",
    },
    {
        "n": 12, "place": "QUITO", "region": "Latin America",
        "headline": "Ecuador votes early for mayors; Quito mayor Munoz leads",
        "body": "39.9% for Munoz; 79% of tallies counted.",
        "sources": "22:00 UTC polls close - Primicias - Vistazo - Extra",
        "chip": "CONFIRMED", "scene": "ballot", "flag": "PARTIAL COUNT",
    },
    {
        "n": 13, "place": "CAPE CANAVERAL", "region": "North America",
        "headline": "SpaceX launches Cygnus XL cargo ship to the ISS",
        "body": "About 11,000 lb of cargo; due at ISS 1 Dec.",
        "sources": "15:47 UTC launch - NASA - SpaceX - Space.com",
        "chip": "OFFICIAL", "scene": "rocket", "flag": "LAUNCHED 15:47 UTC",
    },
]

# The remaining 33 dated stories, one line each: place + short summary + source.
REST = [
    (14, "Kyiv: 101 of 140 Russian drones downed (Air Force)"),
    (15, "Ukraine: Russian strikes kill at least 3 (AP)"),
    (16, "Moscow: says it downed 1,017 drones - CLAIM (MoD)"),
    (17, "Russia: drones hit a rubber factory (Kyiv Independent)"),
    (18, "Albania: second day of street clashes (Euronews)"),
    (19, "Moldova: Gagauzia elects a governor (Moldova 1)"),
    (20, "Vatican: Pope Leo XIV opens Advent (Vatican News)"),
    (21, "Football: Arsenal 2-2 Man City (Premier League)"),
    (22, "Rugby: France beat South Africa 40-34 (AP)"),
    (23, "MotoGP: Fernandez wins in Valencia (MotoGP)"),
    (24, "Chess: Sindarov leads Gukesh 3-2 in Geneva (FIDE)"),
    (25, "Israel: Netanyahu-Eisenkot talks fail (Reuters)"),
    (26, "Riyadh: says it downed 3 missiles - CLAIM (Coalition)"),
    (27, "Pakistan: to send troops to Saudi Arabia (AP)"),
    (28, "Gulf: US says it hit Iran mine boat - CLAIM (CENTCOM)"),
    (29, "Iran: says US drone hit a fishing boat - CLAIM (Xinhua)"),
    (30, "Jordan: church attack toll rises to 10 (Petra)"),
    (31, "OPEC+: puts off 2027 quotas until June (OPEC)"),
    (32, "Formula 1: Antonelli wins Qatar Grand Prix (F1)"),
    (33, "Kazakhstan: council elections, 58.6% turnout (CEC)"),
    (34, "Libya: recalls its ambassador to Ukraine (AA)"),
    (35, "Algeria: FLN leads local election results (ANIE)"),
    (36, "DR Congo: Ebola deaths pass 6,000 (AFP)"),
    (37, "Karachi: building collapse toll rises to 16 (Dawn)"),
    (38, "India: highway crash kills 13 pilgrims (Police)"),
    (39, "Seoul: Kim-Xi summit not confirmed (Korea Times)"),
    (40, "China: rocket puts 4 satellites in orbit (Xinhua)"),
    (41, "New Zealand: Luxon holds coalition talks (Reuters)"),
    (42, "Cricket: NZ lead India by 243 runs (Cricinfo)"),
    (43, "United States: storms delay over 5,000 flights (AP)"),
    (44, "Haiti: El Salvador ultimatum to gangs (Europa Press)"),
    (45, "Brazil: storm floods Juiz de Fora (Agencia Brasil)"),
    (46, "Skiing: Shiffrin's 100th slalom podium (AP)"),
]

REGIONS = [
    ("W. Europe", 6), ("S. Europe", 4), ("E. Europe", 6),
    ("Middle East", 8), ("N. Africa", 3), ("Sub-Saharan Africa", 1),
    ("S. Asia", 5), ("E. Asia", 3), ("Central Asia", 1),
    ("Oceania", 2), ("Latin America", 3), ("N. America", 3),
    ("Global", 1),
]

UTC_STRIP = ("SUNDAY IN UTC   11:00 Swiss polls shut    15:47 Cygnus launch    "
             "19:00 Spain polls shut    21:21 Shenzhou lands    "
             "~22:00 Italy win Davis Cup    22:00 Ecuador polls shut")

DATE_CHECK = (
    "Not Sunday's news - Sat 28: Taiwan, Victoria votes - Kunar blast - "
    "Myanmar air strikes - LA quake - Libertadores final - Falklands ruling. "
    "Mon 30: Duterte trial - Houthi strikes. Time zones: the Kamchatka quake "
    "struck 01:15 local on 29 Nov (= 13:15 UTC 28 Nov) - it counts, because "
    "it was 29 Nov in Kamchatka."
)

PINS = [
    (1, "Madrid", 0.455, 0.30), (2, "Hormuz", 0.60, 0.42),
    (3, "Kyiv", 0.52, 0.24), (4, "Inner Mongolia", 0.76, 0.28),
    (5, "Bern", 0.475, 0.27), (6, "Jerusalem", 0.575, 0.40),
    (7, "Kohlu", 0.655, 0.42), (8, "W. Kordofan", 0.52, 0.52),
    (9, "Crete", 0.51, 0.36), (10, "Shariatpur", 0.70, 0.45),
    (11, "Bologna", 0.495, 0.30), (12, "Quito", 0.24, 0.60),
    (13, "Cape Canaveral", 0.20, 0.38),
]

TOTAL_STORIES = 1 + len(BIG) + len(SMALL) + len(REST)  # 46


def resolve_output(argv):
    """Pick the output path: explicit arg, then MAKEFUN_OUTPUT_DIR,
    then /output, then a local output/ directory. Never bare entry.png."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    candidates = []
    if env_dir:
        candidates.append(os.path.join(env_dir, "entry.png"))
    candidates.append("/output/entry.png")
    candidates.append(os.path.join("output", "entry.png"))
    for path in candidates:
        directory = os.path.dirname(path)
        try:
            if directory:
                os.makedirs(directory, exist_ok=True)
            return path
        except OSError:
            continue
    return candidates[-1]


def write_output(path, data):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    return path


# ---------------------------------------------------------------- PIL path
_FONTS = {}


def font(size):
    if size not in _FONTS:
        _FONTS[size] = ImageFont.load_default(size=size)
    return _FONTS[size]


def text_w(draw, s, f):
    return draw.textlength(s, font=font(f))


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines fitting max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font(f)) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, xy, s, f, fill=INK, anchor="la", stroke=0):
    if stroke:
        draw.text(xy, s, font=font(f), fill=fill, anchor=anchor,
                  stroke_width=stroke, stroke_fill=fill)
    else:
        draw.text(xy, s, font=font(f), fill=fill, anchor=anchor)


def chip_width(draw, label, size=11):
    """Pixel width of a status chip (text + padding)."""
    return int(draw.textlength(label, font=font(size))) + 12


def draw_chip(draw, x, y, label, size=11):
    """Status chip (OFFICIAL / CONFIRMED / REPORTED / CLAIM)."""
    f = font(size)
    tw = draw.textlength(label, font=f)
    pad = 6
    w = int(tw) + pad * 2
    h = size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           fill=CHIP_FILL[label])
    draw.text((x + pad, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def draw_num_badge(draw, x, y, n, d=20):
    draw.ellipse([x, y, x + d, y + d], fill=NAVY)
    s = str(n)
    f = font(12)
    tw = draw.textlength(s, font=f)
    draw.text((x + (d - tw) / 2, y + 3), s, font=f, fill=(255, 255, 255))


def draw_kicker(draw, x, y, place, region, chip=None, size=11):
    draw_text(draw, (x, y), "%s - %s" % (place, region), size,
              fill=RED_DK, stroke=1)
    if chip:
        tw = draw.textlength("%s - %s" % (place, region), font=font(size))
        draw_chip(draw, int(x + tw + 8), y - 1, chip, size=size)


# ---------------------------------------------------------------- scenes
def draw_scene(draw, box, kind):
    """A small flat drawn scene inside box (x0, y0, x1, y1).

    All coordinates are fractions of the box, so the same scene works in
    the tall hero panel, the big-card side strips and the short small-card
    strips.
    """
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0

    def X(a):
        return x0 + a * w

    def Y(b):
        return y0 + b * h

    def R(a, b, c, e, fill):
        draw.rectangle([X(a), Y(b), X(c), Y(e)], fill=fill)

    def E(a, b, c, e, fill):
        draw.ellipse([X(a), Y(b), X(c), Y(e)], fill=fill)

    def P(pts, fill):
        draw.polygon([(X(a), Y(b)) for a, b in pts], fill=fill)

    def L(a, b, c, e, fill, width=2):
        draw.line([X(a), Y(b), X(c), Y(e)], fill=fill, width=width)

    if kind == "parliament":
        R(0, 0, 1, 1, SKY)
        E(0.88, 0.05, 0.97, 0.32, (255, 214, 90))
        R(0, 0.85, 1, 1, (120, 130, 120))
        R(0.06, 0.45, 0.94, 0.85, (232, 224, 200))
        for i in range(5):
            R(0.10 + i * 0.175, 0.50, 0.13 + i * 0.175, 0.80,
              (250, 246, 232))
        P([(0.05, 0.45), (0.95, 0.45), (0.50, 0.22)], (210, 198, 168))
        E(0.46, 0.30, 0.54, 0.42, (176, 30, 36))
        R(0.915, 0.18, 0.925, 0.45, INK)
        R(0.925, 0.18, 0.985, 0.30, (198, 40, 40))
        R(0.925, 0.23, 0.985, 0.26, (255, 214, 90))
    elif kind == "tanker":
        R(0, 0, 1, 0.65, (140, 190, 220))
        R(0, 0.65, 1, 1, SEA)
        P([(0.07, 0.65), (0.93, 0.65), (0.85, 0.95), (0.15, 0.95)],
          (60, 60, 66))
        R(0.45, 0.42, 0.62, 0.65, (200, 200, 200))
        R(0.64, 0.48, 0.67, 0.65, (150, 150, 150))
        for mx, my in ((0.12, 0.18), (0.86, 0.25)):
            E(mx - 0.03, my - 0.08, mx + 0.03, my + 0.08, INK)
            L(mx - 0.05, my + 0.12, mx + 0.05, my + 0.12, INK, 2)
        E(0.86, 0.04, 0.95, 0.22, (255, 214, 90))
    elif kind == "flags":
        R(0, 0, 1, 1, SKY)
        R(0, 0.88, 1, 1, (90, 140, 80))
        for fx, c1, c2 in ((0.30, (0, 90, 160), (255, 255, 255)),
                           (0.62, (255, 210, 0), (0, 90, 160))):
            R(fx, 0.08, fx + 0.015, 0.88, INK)
            R(fx + 0.015, 0.08, fx + 0.15, 0.22, c1)
            R(fx + 0.015, 0.22, fx + 0.15, 0.32, c2)
        E(0.42, 0.48, 0.58, 0.60, (255, 255, 255))
        P([(0.42, 0.55), (0.58, 0.55), (0.50, 0.72)], (255, 255, 255))
    elif kind == "capsule":
        R(0, 0, 1, 1, (30, 34, 60))
        for sx, sy in ((0.07, 0.08), (0.85, 0.16), (0.50, 0.06)):
            E(sx, sy, sx + 0.015, sy + 0.04, (255, 255, 255))
        draw.arc([X(0.33), Y(0.02), X(0.67), Y(0.45)], 180, 360,
                 fill=(255, 120, 60), width=3)
        L(0.33, 0.24, 0.39, 0.52, (255, 120, 60), 2)
        L(0.67, 0.24, 0.61, 0.52, (255, 120, 60), 2)
        draw.rounded_rectangle([X(0.39), Y(0.50), X(0.61), Y(0.92)],
                               radius=8, fill=(220, 220, 225))
        E(0.46, 0.58, 0.54, 0.72, (40, 120, 200))
        R(0, 0.94, 1, 1, SAND)
    elif kind == "ballot":
        R(0, 0, 1, 1, (235, 228, 210))
        R(0.35, 0.25, 0.65, 0.95, (31, 78, 121))
        R(0.38, 0.15, 0.62, 0.25, (250, 246, 232))
        L(0.40, 0.55, 0.47, 0.72, (255, 255, 255), 4)
        L(0.47, 0.72, 0.60, 0.40, (255, 255, 255), 4)
        E(0.04, 0.08, 0.13, 0.28, RED)
        R(0.04, 0.16, 0.13, 0.20, (255, 255, 255))
    elif kind == "building":
        R(0, 0, 1, 1, SKY)
        R(0.08, 0.25, 0.92, 0.95, (232, 224, 200))
        for r in range(3):
            for c in range(4):
                R(0.14 + c * 0.20, 0.32 + r * 0.20, 0.26 + c * 0.20,
                  0.44 + r * 0.20, (120, 150, 190))
        R(0.49, 0.10, 0.51, 0.32, INK)
        R(0.51, 0.10, 0.64, 0.20, (0, 90, 160))
    elif kind == "mine":
        R(0, 0, 1, 1, (200, 180, 140))
        P([(0, 1), (0.33, 0.12), (0.66, 0.32), (1, 0.08), (1, 1)],
          (120, 95, 70))
        R(0.33, 0.32, 0.41, 0.90, (60, 50, 45))
        P([(0.33, 0.32), (0.41, 0.32), (0.37, 0.18)], (40, 35, 30))
        E(0.86, 0.06, 0.95, 0.24, (255, 214, 90))
    elif kind == "drone":
        R(0, 0, 1, 1, (210, 190, 150))
        R(0, 0.88, 1, 1, (150, 120, 80))
        E(0.42, 0.25, 0.58, 0.45, (70, 70, 75))
        L(0.30, 0.22, 0.70, 0.22, INK, 3)
        E(0.26, 0.18, 0.34, 0.26, INK)
        E(0.66, 0.18, 0.74, 0.26, INK)
        L(0.50, 0.45, 0.50, 0.62, INK, 2)
        E(0.48, 0.62, 0.52, 0.70, RED)
    elif kind == "boat":
        R(0, 0, 1, 1, SKY)
        R(0, 0.66, 1, 1, SEA)
        for i in range(3):
            bx = 0.06 + i * 0.30
            P([(bx, 0.66), (bx + 0.20, 0.66), (bx + 0.16, 0.92),
               (bx + 0.04, 0.92)], (90, 60, 40))
            R(bx + 0.09, 0.44, bx + 0.11, 0.66, INK)
    elif kind == "street":
        R(0, 0, 1, 1, (200, 200, 195))
        R(0, 0.85, 1, 1, (90, 90, 90))
        R(0.04, 0.10, 0.48, 0.85, (180, 170, 150))
        R(0.52, 0.20, 0.96, 0.85, (160, 150, 135))
        for i in range(3):
            E(0.10 + i * 0.14, 0.62, 0.16 + i * 0.14, 0.72, (60, 60, 70))
    elif kind == "tennis":
        R(0, 0, 1, 1, (90, 140, 80))
        R(0.05, 0.10, 0.95, 0.90, (40, 110, 160))
        L(0.50, 0.10, 0.50, 0.90, (255, 255, 255), 2)
        L(0.05, 0.50, 0.95, 0.50, (255, 255, 255), 2)
        E(0.38, 0.28, 0.44, 0.40, (255, 214, 0))
        E(0.56, 0.60, 0.62, 0.72, (255, 214, 0))
    elif kind == "rocket":
        R(0, 0, 1, 1, (20, 30, 60))
        for sx, sy in ((0.06, 0.10), (0.88, 0.08), (0.70, 0.20)):
            E(sx, sy, sx + 0.015, sy + 0.04, (255, 255, 255))
        P([(0.50, 0.08), (0.45, 0.34), (0.55, 0.34)], RED)
        R(0.45, 0.34, 0.55, 0.82, (230, 230, 235))
        E(0.48, 0.44, 0.52, 0.52, (40, 120, 200))
        P([(0.45, 0.82), (0.40, 0.94), (0.45, 0.90)], RED)
        P([(0.55, 0.82), (0.60, 0.94), (0.55, 0.90)], RED)
        P([(0.47, 0.94), (0.53, 0.94), (0.50, 1.0)], (255, 160, 40))


def draw_map(draw, box):
    """Simplified world map with 13 numbered pins."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 232, 240))
    # rough continents as flat shapes (fractions of the box)
    def poly(fracs, fill):
        pts = [(x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)) for fx, fy in fracs]
        draw.polygon(pts, fill=fill)

    land = (222, 205, 170)
    poly([(0.03, 0.18), (0.10, 0.08), (0.20, 0.10), (0.26, 0.22),
          (0.22, 0.34), (0.12, 0.38), (0.05, 0.30)], land)          # N America
    poly([(0.22, 0.52), (0.27, 0.48), (0.31, 0.56), (0.29, 0.72),
          (0.25, 0.80), (0.22, 0.66)], land)                          # S America
    poly([(0.44, 0.16), (0.50, 0.10), (0.56, 0.16), (0.55, 0.28),
          (0.48, 0.30), (0.44, 0.24)], land)                          # Europe
    poly([(0.44, 0.34), (0.52, 0.32), (0.58, 0.40), (0.56, 0.58),
          (0.50, 0.68), (0.45, 0.52)], land)                          # Africa
    poly([(0.58, 0.10), (0.70, 0.06), (0.86, 0.10), (0.92, 0.22),
          (0.84, 0.34), (0.72, 0.38), (0.66, 0.46), (0.60, 0.30)], land)
    poly([(0.84, 0.62), (0.90, 0.60), (0.93, 0.68), (0.88, 0.74),
          (0.84, 0.70)], land)                                         # Oceania
    for n, name, fx, fy in PINS:
        px, py = x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)
        r = 7
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255))
        s = str(n)
        f = font(8)
        tw = draw.textlength(s, font=f)
        draw.text((px - tw / 2, py - 5), s, font=f, fill=(255, 255, 255))



# ---------------------------------------------------------------- layout
def render_pil():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top strip ------------------------------------------------------
    d.rectangle([0, 0, W, 26], fill=NAVY)
    draw_text(d, (10, 5), "THE WORLD IN ONE DAY", 13, fill=(255, 255, 255),
              stroke=1)
    right = "46 STORIES  -  13 REGIONS  -  ALL HAPPENED OR FIRST REPORTED SUN 29 NOV 2026"
    draw_text(d, (W - 10, 5), right, 12, fill=(255, 220, 130), anchor="ra")

    # ---- masthead -------------------------------------------------------
    draw_text(d, (W // 2, 30), "Sunday 29 November 2026", 46, fill=NAVY,
              anchor="ma", stroke=1)
    sub = ("Spain swings right as the right bloc takes 186 seats  -  Iran claims "
           "three tankers hit by mines off Hormuz  -  Zelensky offers a "
           "ceasefire on the front line")
    for i, line in enumerate(wrap(d, sub, 17, W - 60)):
        draw_text(d, (W // 2, 82 + i * 20), line, 17, fill=RED_DK,
                  anchor="ma")

    # ---- UTC strip ------------------------------------------------------
    d.rectangle([0, 122, W, 142], fill=(30, 30, 30))
    draw_text(d, (W // 2, 127), UTC_STRIP, 12, fill=(255, 255, 255),
              anchor="ma")

    # ---- region strip ---------------------------------------------------
    reg = "  -  ".join("%s %d" % (name, n) for name, n in REGIONS)
    draw_text(d, (W // 2, 147), reg, 11, fill=INK, anchor="ma")
    d.line([8, 164, W - 8, 164], fill=INK, width=2)

    # ---- hero (170-364): ONE giant hero, Spain --------------------------
    hy0, hy1 = 170, 364
    # left: parliament scene + donut with the giant 186
    d.rectangle([8, hy0, 318, hy1], outline=INK, width=2, fill=CREAM)
    draw_scene(d, (10, hy0 + 2, 316, hy0 + 80), "parliament")
    d.line([8, hy0 + 80, 318, hy0 + 80], fill=INK, width=1)
    draw_text(d, (163, hy0 + 84), "SEATS IN CONGRESS - 99.7% COUNTED", 11,
              fill=GREY, anchor="ma")
    # donut: PP+UPN 134 blue, Vox 52 green, Others 48 grey, PSOE 116 red
    cx, cy, r = 163, hy0 + 144, 46
    segs = [(134, BLUE), (52, GREEN), (48, (150, 150, 145)), (116, RED)]
    start = -90.0
    for count, col in segs:
        sweep = 360.0 * count / 350.0
        d.pieslice([cx - r, cy - r, cx + r, cy + r], start, start + sweep,
                   fill=col)
        start += sweep
    d.ellipse([cx - 29, cy - 29, cx + 29, cy + 29], fill=CREAM)
    draw_text(d, (cx, cy - 16), "186", 30, fill=RED_DK, anchor="ma", stroke=1)
    draw_text(d, (cx, cy + 15), "OF 350 SEATS", 8, fill=INK, anchor="ma")

    # right: headline + seat arithmetic + WHY IT MATTERS
    x = 332
    draw_kicker(d, x, hy0 + 4, HERO["place"], HERO["region"], HERO["chip"],
                size=12)
    draw_text(d, (W - 10, hy0 + 2), "ELECTION", 12, fill=RED_DK, anchor="ra",
              stroke=1)
    hl = wrap(d, HERO["headline"], 32, W - 10 - x)
    y = hy0 + 24
    for line in hl:
        draw_text(d, (x, y), line, 32, fill=INK, stroke=1)
        y += 36
    y = hy0 + 98
    bx, bw = x, W - 10 - x
    parts = [(134, BLUE), (52, GREEN), (48, (150, 150, 145)), (116, RED)]
    px = bx
    for count, col in parts:
        seg_w = bw * count / 350.0
        d.rectangle([px, y, px + seg_w, y + 20], fill=col)
        px += seg_w
    d.rectangle([bx, y, bx + bw, y + 20], outline=INK, width=1)
    y += 24
    draw_text(d, (x, y), HERO["seat_line"], 13, fill=INK)
    y += 18
    draw_text(d, (x, y), HERO["arith"], 14, fill=RED_DK, stroke=1)
    y += 20
    draw_text(d, (x, y), HERO["sources"], 10, fill=GREY)
    y += 16
    d.rectangle([x, y, W - 10, y + 18], fill=(255, 244, 200),
                outline=GOLD, width=1)
    draw_text(d, (x + 6, y + 3),
              "WHY IT MATTERS  Ends Sanchez's 8 years in power. The right "
              "bloc governs alone; Congress meets 23 Dec.",
              11, fill=INK)

    # ---- two big cards: Hormuz + Zelensky (372-506) ---------------------
    by0, by1 = 372, 506
    cw = (W - 24) // 2
    for i, card in enumerate(BIG):
        cx0 = 8 + i * (cw + 8)
        cx1 = cx0 + cw
        d.rectangle([cx0, by0, cx1, by1], outline=INK, width=2, fill=CREAM)
        draw_scene(d, (cx0 + 2, by0 + 2, cx0 + 152, by1 - 2), card["scene"])
        draw_num_badge(d, cx0 + 6, by0 + 6, card["n"])
        fw = d.textlength(card["flag"], font=font(12)) + 12
        d.rectangle([cx1 - 8 - fw, by0 + 4, cx1 - 4, by0 + 24], fill=INK)
        draw_text(d, (cx1 - 8, by0 + 6), card["flag"], 12,
                  fill=(255, 255, 255), anchor="ra")
        tx = cx0 + 160
        tw = cx1 - 8 - tx
        draw_kicker(d, tx, by0 + 6, card["place"], card["region"],
                    card["chip"], size=11)
        hl = wrap(d, card["headline"], 18, tw)
        y = by0 + 24
        for line in hl[:2]:
            draw_text(d, (tx, y), line, 18, fill=INK, stroke=1)
            y += 20
        y += 2
        for line in wrap(d, card["body"], 11, tw)[:2]:
            draw_text(d, (tx, y), line, 11, fill=INK)
            y += 13
        draw_text(d, (tx, by1 - 14), card["sources"], 9, fill=GREY)

    # ---- ten small cards, 2 rows x 5 (514-612, 620-718) -----------------
    rows = [SMALL[:5], SMALL[5:]]
    sy0 = 514
    ch, cwid = 98, (W - 16 - 4 * 8) // 5
    for ri, row in enumerate(rows):
        y0 = sy0 + ri * (ch + 8)
        y1 = y0 + ch
        for ci, card in enumerate(row):
            x0 = 8 + ci * (cwid + 8)
            x1 = x0 + cwid
            d.rectangle([x0, y0, x1, y1], outline=INK, width=1, fill=CREAM)
            draw_scene(d, (x0 + 1, y0 + 1, x1 - 1, y0 + 28), card["scene"])
            draw_num_badge(d, x0 + 3, y0 + 3, card["n"], d=16)
            fw = d.textlength(card["flag"], font=font(9)) + 8
            d.rectangle([x1 - 4 - fw, y0 + 2, x1 - 2, y0 + 16], fill=INK)
            draw_text(d, (x1 - 4, y0 + 3), card["flag"], 9,
                      fill=(255, 255, 255), anchor="ra")
            draw_text(d, (x0 + 5, y0 + 30), card["place"], 9, fill=RED_DK,
                      stroke=1)
            cw_chip = chip_width(d, card["chip"], size=9)
            draw_chip(d, x1 - 4 - cw_chip, y0 + 29, card["chip"], size=9)
            hl = wrap(d, card["headline"], 11, cwid - 10)
            y = y0 + 44
            for line in hl[:2]:
                draw_text(d, (x0 + 5, y), line, 11, fill=INK, stroke=1)
                y += 13
            for line in wrap(d, card["body"], 10, cwid - 10)[:1]:
                draw_text(d, (x0 + 5, y), line, 10, fill=INK)
                y += 12
            draw_text(d, (x0 + 5, y1 - 12), card["sources"], 8, fill=GREY)

    # ---- ALSO ON SUNDAY: stories 14-46, 3 columns ----------------------
    ly0 = 724
    d.rectangle([0, ly0, W, ly0 + 22], fill=NAVY)
    draw_text(d, (10, ly0 + 4),
              "ALSO ON SUNDAY 29 NOVEMBER  -  33 more stories, each with its source",
              13, fill=(255, 255, 255), stroke=1)
    col_w = (W - 16) // 3
    for idx, (n, line) in enumerate(REST):
        col = idx // 11
        row = idx % 11
        x = 10 + col * col_w
        y = ly0 + 26 + row * 17
        draw_text(d, (x, y), "%d" % n, 11, fill=RED_DK, stroke=1)
        draw_text(d, (x + 20, y), line, 11, fill=INK)

    # ---- bottom band: map + DATE CHECK ----------------------------------
    by0 = 942
    d.line([8, by0 - 2, W - 8, by0 - 2], fill=INK, width=1)
    draw_text(d, (10, by0), "WHERE IT HAPPENED  -  pins = picture numbers",
              10, fill=INK, stroke=1)
    draw_map(d, (10, by0 + 14, 330, by0 + 46))
    pin_names = "  ".join("%d %s" % (n, name) for n, name, _, _ in PINS)
    for i, line in enumerate(wrap(d, pin_names, 8, 320)):
        draw_text(d, (10, by0 + 48 + i * 10), line, 8, fill=GREY)
    dx0 = 344
    d.rectangle([dx0, by0, W - 8, by0 + 62], outline=RED_DK, width=2,
                fill=(255, 240, 240))
    draw_text(d, (dx0 + 6, by0 + 2), "DATE CHECK", 11, fill=RED_DK, stroke=1)
    y = by0 + 16
    for line in wrap(d, DATE_CHECK, 10, W - 8 - dx0 - 12):
        draw_text(d, (dx0 + 6, y), line, 10, fill=INK)
        y += 12
    legend = ("HOW SURE:   OFFICIAL - an authority's word    CONFIRMED - 2+ outlets    "
              "REPORTED - witnesses or one outlet    CLAIM - one side, unverified    "
              "Times are UTC - 'Sun 29 Nov' = hour not reported - all scenes are drawn")
    draw_text(d, (W // 2, 1014), legend, 8, fill=GREY, anchor="ma")

    return img


def render_pil_bytes():
    import io
    buf = io.BytesIO()
    render_pil().save(buf, format="PNG")
    return buf.getvalue()


# ---------------------------------------------------------------- stdlib fallback
# Pure-stdlib renderer used only when Pillow is unavailable. Same stories,
# same page structure, drawn with a tiny built-in 5x7 bitmap font and
# encoded as PNG by hand (zlib + struct). Text is upper-cased ASCII.

_FONT5X7 = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

_ASCII_MAP = {
    "á": "A", "é": "E", "í": "I", "ó": "O", "ú": "U", "ñ": "N",
    "ü": "U", "ç": "C", "–": "-", "—": "-", "·": "-", "’": "'",
    "“": '"', "”": '"', "‘": "'", "…": ".", "–".encode(): "-",
}


def _ascii_upper(s):
    out = []
    for ch in s:
        if ch in _ASCII_MAP:
            out.append(_ASCII_MAP[ch])
        elif "a" <= ch <= "z":
            out.append(chr(ord(ch) - 32))
        elif ch in _FONT5X7:
            out.append(ch)
        elif ch == " ":
            out.append(" ")
        else:
            out.append(" ")
    return "".join(out)


class _RawCanvas(object):
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def rect(self, x0, y0, x1, y1, col):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i:i + 3] = bytes(col)

    def text(self, x, y, s, scale, col):
        s = _ascii_upper(s)
        cx = x
        for ch in s:
            glyph = _FONT5X7.get(ch, _FONT5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + (gx + 1) * scale,
                                  y + (gy + 1) * scale, col)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(_ascii_upper(s)) * 6 * scale

    def wrap(self, s, scale, max_w):
        s = _ascii_upper(s)
        words = s.split(" ")
        lines, cur = [], ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def _png_encode(canvas):
    import struct
    import zlib

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def render_fallback_bytes():
    c = _RawCanvas(W, H, PAPER)
    c.rect(0, 0, W, 26, NAVY)
    c.text(10, 6, "THE WORLD IN ONE DAY", 2, (255, 255, 255))
    c.text(W - 10 - c.text_w("46 STORIES - 13 REGIONS", 2), 6,
           "46 STORIES - 13 REGIONS", 2, (255, 220, 130))
    title = "SUNDAY 29 NOVEMBER 2026"
    c.text((W - c.text_w(title, 4)) // 2, 34, title, 4, NAVY)
    sub = ("SPAIN SWINGS RIGHT - IRAN CLAIMS THREE TANKERS HIT BY MINES "
           "OFF HORMUZ - ZELENSKY OFFERS A CEASEFIRE")
    y = 84
    for line in c.wrap(sub, 2, W - 40):
        c.text((W - c.text_w(line, 2)) // 2, y, line, 2, RED_DK)
        y += 18
    c.rect(0, 124, W, 144, (30, 30, 30))
    utc = "SUNDAY IN UTC 11:00 SWISS POLLS SHUT 15:47 CYGNUS LAUNCH 19:00 SPAIN POLLS SHUT"
    c.text((W - c.text_w(utc, 1)) // 2, 130, utc, 1, (255, 255, 255))
    # hero
    c.rect(8, 152, W - 8, 330, CREAM)
    c.text(20, 160, "SPAIN'S RIGHT WINS 186 OF 350 SEATS", 3, INK)
    c.text(20, 186, "SANCHEZ CONCEDES", 3, INK)
    c.text(700, 160, "186", 10, RED_DK)
    c.text(700, 240, "OF 350 SEATS", 2, INK)
    c.text(20, 224, "PP 132 + UPN 2 | VOX 52 | OTHERS 48 | PSOE 116", 2, INK)
    c.text(20, 248, "PP + ALLY UPN + VOX = 186 OF 350 - A MAJORITY IS 176", 2,
           RED_DK)
    c.text(20, 272, "99.7% COUNTED - INTERIOR MINISTRY", 2, (110, 110, 105))
    c.text(20, 296,
           "WHY IT MATTERS: ENDS SANCHEZ'S 8 YEARS IN POWER.", 2, INK)
    # big cards
    y = 342
    for card in BIG:
        c.text(12, y, "%d. %s [%s]" % (card["n"], card["headline"],
                                       card["chip"]), 2, INK)
        y += 20
        for line in c.wrap(card["body"] + " " + card["sources"], 1, W - 24):
            c.text(12, y, line, 1, INK)
            y += 11
        y += 6
    # small cards
    for card in SMALL:
        c.text(12, y, "%d. %s [%s]" % (card["n"], card["headline"],
                                       card["chip"]), 1, INK)
        y += 11
        for line in c.wrap(card["body"] + " " + card["sources"], 1, W - 24):
            c.text(12, y, line, 1, INK)
            y += 10
        y += 2
    # list 14-46 in two columns
    c.text(12, y, "ALSO ON SUNDAY 29 NOVEMBER - 33 MORE STORIES", 2, NAVY)
    y += 22
    half = (len(REST) + 1) // 2
    for col in range(2):
        yy = y
        for n, line in REST[col * half:(col + 1) * half]:
            c.text(12 + col * 512, yy, "%d. %s" % (n, line), 1, INK)
            yy += 11
    y += half * 11 + 8
    for line in c.wrap("DATE CHECK: NOT SUNDAY'S NEWS - SAT 28: TAIWAN, "
                       "VICTORIA VOTES - KUNAR BLAST - MYANMAR AIR STRIKES - "
                       "LA QUAKE - LIBERTADORES FINAL - FALKLANDS RULING. "
                       "MON 30: DUTERTE TRIAL - HOUTHI STRIKES.", 1, W - 24):
        c.text(12, y, line, 1, RED_DK)
        y += 11
    c.text(12, y, "TIME ZONES: KAMCHATKA QUAKE 01:15 LOCAL ON 29 NOV "
                  "(= 13:15 UTC 28 NOV) COUNTS - IT WAS 29 NOV IN KAMCHATKA.",
           1, RED_DK)
    y += 16
    c.text(12, y, "HOW SURE: OFFICIAL - AN AUTHORITY'S WORD. CONFIRMED - 2+ "
                  "OUTLETS. REPORTED - WITNESSES OR ONE OUTLET. CLAIM - ONE "
                  "SIDE, UNVERIFIED.", 1, (110, 110, 105))
    return _png_encode(c)


# ---------------------------------------------------------------- main
def output_candidates(argv):
    if len(argv) > 1 and argv[1]:
        return [argv[1]]
    cands = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if env_dir:
        cands.append(os.path.join(env_dir, "entry.png"))
    cands.append("/output/entry.png")
    cands.append(os.path.join("output", "entry.png"))
    return cands


def main(argv):
    if HAS_PIL:
        data = render_pil_bytes()
    else:
        data = render_fallback_bytes()
    failures = []
    for path in output_candidates(argv):
        try:
            write_output(path, data)
            print("wrote %s (%d bytes, %d stories)" % (path, len(data),
                                                       TOTAL_STORIES))
            return 0
        except OSError as exc:  # try the next candidate
            failures.append("%s: %s" % (path, exc))
    sys.stderr.write("could not write entry.png: tried %d location(s), "
                     "all failed:\n  %s\n"
                     % (len(failures), "\n  ".join(failures)))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
