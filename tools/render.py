#!/usr/bin/env python3
"""Render the news-image-20261204 entry: Friday 4 December 2026 world news.

One-page newspaper, 1024x1024. Drawn at 2x on a 2048x2048 canvas, then
downscaled to 1024x1024 with LANCZOS. Standalone (PIL only).
Deterministic: no random, no time/date, no network.

Layout follows SPEC-VARIANT.md (v6 geometry) with the coordinator brief's
4 December texts verbatim and 11 new data-bearing illustrations.

Documented deviations from the v6 spec (forced by the verbatim texts):
1. Medium summaries need 3 lines, not 2. Seven of the eight verbatim
   medium summaries are 100-118 characters; at the 10px minimum in a
   215px column they wrap to 3 lines (measured with the real Arial
   metrics). fit_lines() tries 2 lines first (11px down to 10px) and
   only then allows a 3rd line at 10px. The 10px minimum was NOT
   lowered and no text was cut. The spec's own card height formula
   already uses the real line count.
2. Medium headline 2 ("Woolworths misled shoppers with fake discounts")
   needs 3 lines even at the 15px minimum: "Woolworths misled shoppers"
   alone measures 226.0px at 15px Georgia Bold, wider than the 215px
   column. Same treatment as (1): 3 lines at 15px, no text cut, no
   size below the minimum.
3. Whitespace tightened (whitespace only; no text, font size, card
   width, banner height or wording changed) so the longer verbatim
   texts still end at y <= 1014. See the GAP_* constants below; total
   saving vs the spec numbers is 38px. Without this, final y was
   1050.52.
"""

import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

S = 2
W = 1024
H = 1024
M = 24
G = 12
RGAP = 8

# Whitespace gaps (spec value in comment; tightened value in use).
# See deviation (3) in the module docstring.
GAP_MASTHEAD = 4      # spec 6
GAP_SUBHEAD = 6       # spec 8
GAP_RULE1 = 6         # spec 8
GAP_STAT = 4          # spec 6
GAP_STAT_RULE = 4     # spec 6
TOP_PAD = 4           # spec 6 (trailing padding inside a top-3 card)
GAP_TOP3 = 4          # spec 8 (gap after the top-3 row)
MED_PAD = 4           # spec 8 (trailing padding inside a medium card)
GAP_MED_ROW = 4       # spec 8 (gap between the two medium rows)
GAP_MAP_RULE_BEFORE = 4  # spec 6
GAP_MAP_RULE_AFTER = 6   # spec 8
GAP_AFTER_MAP = 4     # spec 7
GAP_DC_RULE = 4       # spec 6
GAP_DC_SRC = 1        # spec 2

PAPER = (248, 242, 223)
INK = (25, 25, 25)
RED = (140, 29, 24)
GREEN = (30, 77, 46)
BLUE = (27, 42, 74)
YELLOW = (227, 172, 11)
MUTED = (107, 98, 82)
LINE = (200, 191, 163)
PANEL = (16, 24, 43)
MAP_BG = (217, 230, 240)
LAND = (231, 217, 180)
WHITE = (255, 255, 255)
CREAM = (255, 253, 244)

SKY = (70, 110, 180)
WAVE = (120, 140, 175)
BRIGHT_RED = (220, 60, 50)
FOOT_GREY = (200, 205, 215)
ORANGE = (230, 120, 40)
COIN_EDGE = (160, 120, 10)
DARK_BUILD = (10, 12, 18)
MID_GREEN = (60, 120, 70)

BASE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.normpath(os.path.join(BASE, "..", "..", "fonts"))
OUT_PATH = os.path.normpath(os.path.join(BASE, "..", "entry.png"))


def font_path(rel):
    p = os.path.join(FONT_DIR, rel)
    if not os.path.isfile(p):
        raise FileNotFoundError(
            "Missing required font file: %s -- do not fall back to any "
            "system font." % p)
    return p


GEORGIA_BOLD = font_path("Georgia/Georgia-Bold.ttf")
GEORGIA_ITALIC = font_path("Georgia/Georgia-Italic.ttf")
ARIAL = font_path("Arial/Arial-Regular.ttf")
ARIAL_BOLD = font_path("Arial/Arial-Bold.ttf")


def F(path, size):
    return ImageFont.truetype(path, int(round(size * S)))


def lh(font):
    a, d = font.getmetrics()
    return (a + d) / S * 1.12


def tw(font, s):
    return font.getlength(s) / S


BOXES = []


def reg(name, x, y, w, h):
    BOXES.append((name, x, y, x + w, y + h))


def check_boxes():
    bad = []
    for i in range(len(BOXES)):
        n1, x0, y0, x1, y1 = BOXES[i]
        for j in range(i + 1, len(BOXES)):
            n2, a0, b0, a1, b1 = BOXES[j]
            if x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1:
                bad.append((n1, n2))
    if bad:
        for a, b in bad:
            print("OVERLAP: %s <-> %s" % (a, b), file=sys.stderr)
        raise AssertionError(
            "check_boxes: %d overlapping text-box pairs" % len(bad))
    print("check_boxes: %d boxes, 0 overlaps" % len(BOXES))


img = Image.new("RGB", (W * S, H * S), PAPER)
dr = ImageDraw.Draw(img)


def _sc(v):
    return v * S


def rect(x, y, w, h, fill=None, outline=None, width=1):
    dr.rectangle([_sc(x), _sc(y), _sc(x + w) - 1, _sc(y + h) - 1],
                 fill=fill, outline=outline,
                 width=max(1, int(round(width * S))))


def hline(x0, x1, y, fill, width=1):
    dr.line([(_sc(x0), _sc(y)), (_sc(x1), _sc(y))], fill=fill,
            width=max(1, int(round(width * S))))


def line(x0, y0, x1, y1, fill, width=1):
    dr.line([(_sc(x0), _sc(y0)), (_sc(x1), _sc(y1))], fill=fill,
            width=max(1, int(round(width * S))))


def ell(x, y, w, h, fill=None, outline=None, width=1):
    dr.ellipse([_sc(x), _sc(y), _sc(x + w) - 1, _sc(y + h) - 1],
               fill=fill, outline=outline,
               width=max(1, int(round(width * S))))


def poly(points, fill=None, outline=None):
    dr.polygon([(px * S, py * S) for px, py in points],
               fill=fill, outline=outline)


def arc(x, y, w, h, start, end, fill, width=1):
    dr.arc([_sc(x), _sc(y), _sc(x + w) - 1, _sc(y + h) - 1], start, end,
           fill=fill, width=max(1, int(round(width * S))))


def text(x, y, s, font, fill, name=None, anchor="la"):
    dr.text((_sc(x), _sc(y)), s, font=font, fill=fill, anchor=anchor)
    if name is not None:
        w = tw(font, s)
        hh = lh(font)
        if anchor == "ma":
            reg(name, x - w / 2, y, w, hh)
        elif anchor == "ra":
            reg(name, x - w, y, w, hh)
        else:
            reg(name, x, y, w, hh)


def text_block(x, y, lines, font, fill, name, align="left"):
    step = lh(font)
    for i, ln in enumerate(lines):
        yy = y + i * step
        y1 = y + (i + 1) * step
        w = tw(font, ln)
        if align == "center":
            dr.text((_sc(x), _sc(yy)), ln, font=font, fill=fill, anchor="ma")
            BOXES.append(("%s#%d" % (name, i), x - w / 2, yy, x + w / 2, y1))
        else:
            dr.text((_sc(x), _sc(yy)), ln, font=font, fill=fill, anchor="la")
            BOXES.append(("%s#%d" % (name, i), x, yy, x + w, y1))
    return len(lines) * step


def wrap(txt, font, max_w):
    lines = []
    for para in txt.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if tw(font, trial) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = ""
                while tw(font, wd) > max_w:
                    k = 1
                    while k < len(wd) and tw(font, wd[:k + 1]) <= max_w:
                        k += 1
                    lines.append(wd[:k])
                    wd = wd[k:]
                cur = wd
        if cur or not lines:
            lines.append(cur)
    return lines


def fit_lines(txt, path, size, max_w, max_lines, min_size, name):
    """Fit text within max_lines, shrinking from size to min_size.

    If it still does not fit at min_size, allow exactly one extra line
    at min_size (documented deviation: medium summaries and one medium
    headline). Never cuts text, never goes below min_size.
    """
    sz = size
    while sz >= min_size:
        f = F(path, sz)
        lines = wrap(txt, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        sz -= 1
    f = F(path, min_size)
    lines = wrap(txt, f, max_w)
    if len(lines) <= max_lines + 1:
        return f, lines
    raise AssertionError(
        "fit failed for %s: min size %d still %d lines: %.60s"
        % (name, min_size, len(lines), txt))

# ---------------------------------------------------------------------------
# All story texts -- verbatim from the coordinator brief. Do not edit.
# ---------------------------------------------------------------------------

MASTHEAD = "Friday 4 December 2026"
SUBHEAD = ("Kim heads home from China \u00b7 India's central bank in surprise "
           "rate hike \u00b7 40 nations meet in Paris on shadow fleet")

STATS = [
    ("6%", "RBI REPO RATE\nAFTER 50BP HIKE"),
    ("40", "NATIONS AT PARIS\nSHADOW-FLEET TALKS"),
    ("670", "SHADOW-FLEET VESSELS\nBLACKLISTED BY THE EU"),
    ("2", "SPACEX FALCON 9\nLAUNCHES TODAY"),
    ("266", "PRODUCTS IN WOOLWORTHS\nFAKE-DISCOUNT CASE"),
]

# (category, colour, headline, summary, source)
TOP3 = [
    ("PYONGYANG \u00b7 DIPLOMACY", BLUE,
     "Kim heads home after historic China visit",
     "Kim Jong Un crosses back into North Korea at dawn after his first "
     "state visit to China in four decades, hailing ties at a 'new higher "
     "stage'.",
     "REUTERS \u00b7 4 DEC 2026"),
    ("MUMBAI \u00b7 MARKETS", RED,
     "India's central bank in surprise rate hike",
     "The Reserve Bank of India lifts its repo rate by 50 basis points to "
     "6% as inflation tops 6%, a bigger move than markets had expected.",
     "REUTERS \u00b7 4 DEC 2026"),
    ("PARIS \u00b7 DIPLOMACY", BLUE,
     "40 nations meet to curb Russia's shadow fleet",
     "France and Britain host 40 nations in Paris to step up boardings and "
     "inspections of tankers moving Russian oil past sanctions.",
     "AFP \u00b7 4 DEC 2026"),
]

# (category, colour, headline, summary)
MEDIUM = [
    ("GREENBELT \u00b7 JUSTICE", BLUE,
     "Bolton due to be sentenced in secrets case",
     "John Bolton is due in a Maryland court for sentencing after pleading "
     "guilty to keeping classified information."),
    ("SYDNEY \u00b7 BUSINESS", RED,
     "Woolworths misled shoppers with fake discounts",
     "The Federal Court rules the supermarket's 'Prices Dropped' deals "
     "were misleading; penalties to follow."),
    ("THE HAGUE \u00b7 JUSTICE", BLUE,
     "Duterte trial resumes with second witness",
     "The ICC trial of Rodrigo Duterte resumes with a second witness, a "
     "day after Maria Ressa left the stand."),
    ("CAPE CANAVERAL \u00b7 SPACE", GREEN,
     "SpaceX lines up two Falcon 9 launches in a day",
     "SpaceX plans two Falcon 9 launches on Friday: radar satellites from "
     "Florida and spy satellites from California."),
    ("ASUNCI\u00d3N \u00b7 BANKING", RED,
     "Paraguay starts second round of bank refunds",
     "Paraguay's central bank begins repaying more customers of collapsed "
     "Ueno Bank, whose failure toppled a president."),
    ("MANILA \u00b7 POLITICS", BLUE,
     "Sara Duterte takes the stand at her trial",
     "The Philippine vice president testifies at her trial, disputing "
     "817.87 million pesos of unexplained wealth."),
    ("KYIV \u00b7 WAR", RED,
     "Kyiv holds a day of mourning for strike victims",
     "The capital mourns those killed in this week's Russian daytime "
     "strikes on the city."),
    ("GENEVA \u00b7 SPORT", GREEN,
     "Gukesh plays game eight trailing 2.5\u20134.5",
     "Still winless, world champion D. Gukesh gets the white pieces "
     "against Javokhir Sindarov in game eight."),
]

# (number, name, lon, lat, dx, dy)
PINS = [
    (1, "Pyongyang", 125.75, 39.03, 0, 0),
    (2, "Mumbai", 72.88, 19.08, 0, 0),
    (3, "Paris", 2.35, 48.85, -14, -10),
    (4, "Washington", -77.0, 39.0, -12, -6),
    (5, "Sydney", 151.21, -33.87, 0, 0),
    (6, "The Hague", 4.3, 52.08, 14, 6),
    (7, "Cape Canaveral", -80.6, 28.39, 10, 8),
    (8, "Asunci\u00f3n", -57.64, -25.26, 0, 0),
    (9, "Manila", 120.98, 14.6, 0, 0),
    (10, "Kyiv", 30.5, 50.4, 12, -8),
]

ALSO = [
    ("Abu Dhabi", "Formula 1 season finale gets under way."),
    ("New York", "NBA Cup quarterfinals tip off."),
    ("Bengaluru", "Flipkart chief Krishnamurthy leaves after a decade."),
    ("London", "Fender and Dean track is Radio 1's song of the year."),
    ("London", "Taylor Swift on her unshared wedding dress photos."),
    ("London", "BBC weather host Schafernaker to leave after 25 years."),
    ("London", "PM: licence fee call will weigh cost of living."),
    ("Kabul", "No, the Taliban did not ban women's names, BBC finds."),
    ("Geneva", "2026 among the most extraordinary weather years."),
    ("New Delhi", "India marks Navy Day."),
    ("Washington", "Trump and Xi plan G20 meeting on 14\u201315 December."),
    ("Andorra", "Cyclist Ben O'Connor hurt in hit-and-run."),
    ("London", "Poga\u010dar up for BBC World Sports Star of the Year."),
    ("Rome", "Meloni to host Le Pen on Sunday amid EU budget fight."),
]

DC_LINES = [
    "DATE CHECK \u2014 Not 4 December: Buffett dies (1 Dec) \u00b7 Kyiv mall "
    "strike (3 Dec) \u00b7 Huang hearing (3 Dec) \u00b7 India bills pass (3 Dec)",
    "Trump pardons 63 (3 Dec) \u00b7 Turkey quake (3 Dec) \u00b7 UN famine "
    "appeal (2 Dec) \u00b7 NYC e-bikes vote (3 Dec) \u00b7 Billionaires "
    "report (3 Dec)",
]

SOURCES = ("Sources: Reuters \u00b7 BBC \u00b7 AP \u00b7 Al Jazeera \u00b7 DW \u00b7 "
           "NYT \u00b7 FT \u00b7 CNN \u2014 Every story happened, or was first "
           "reported, on Friday 4 December 2026.")


# ---------------------------------------------------------------------------
# Illustrations -- 11 new data-bearing scenes, one per card. Each draws
# strictly inside its box (x, y, w, h) in 1024 units, palette + Georgia /
# Arial only. Every text inside an illustration is registered, so
# check_boxes() also covers illustration text.
# ---------------------------------------------------------------------------

def art_kim(x, y, w, h):
    """Top 1: dawn train crossing a bridge, 40 years since the last visit."""
    rect(x, y, w, h, fill=BLUE)
    ell(x + w - 58, y + 6, 20, 20, fill=YELLOW)
    text(x + 10, y + 7, "40 YEARS", F(GEORGIA_BOLD, 17), CREAM,
         "art-kim-40")
    text(x + 10, y + 31, "FIRST STATE VISIT TO CHINA", F(ARIAL_BOLD, 9),
         WHITE, "art-kim-sub")
    rect(x + 14, y + 44, 190, 20, fill=CREAM)
    rect(x + 14, y + 56, 190, 4, fill=RED)
    for i in range(4):
        rect(x + 24 + i * 44, y + 49, 28, 8, fill=BLUE)
    for i in range(4):
        ell(x + 30 + i * 45, y + 62, 7, 7, fill=INK)
    line(x + 202, y + 44, x + 202, y + 30, INK, 1)
    poly([(x + 202, y + 30), (x + 216, y + 33), (x + 202, y + 36)],
         fill=RED)
    rect(x, y + 70, w, 6, fill=INK)
    rect(x + 60, y + 76, 6, 9, fill=INK)
    rect(x + w - 66, y + 76, 6, 9, fill=INK)


def art_rbi(x, y, w, h):
    """Top 2: rate dial pointing at 6% after a 50bp hike."""
    rect(x, y, w, h, fill=PANEL)
    text(x + 12, y + 6, "6%", F(GEORGIA_BOLD, 34), WHITE, "art-rbi-6")
    poly([(x + 12, y + 62), (x + 22, y + 62), (x + 17, y + 52)],
         fill=BRIGHT_RED)
    text(x + 26, y + 52, "+50 BP", F(ARIAL_BOLD, 12), BRIGHT_RED,
         "art-rbi-bp")
    text(x + 12, y + 68, "REPO RATE", F(ARIAL_BOLD, 10), FOOT_GREY,
         "art-rbi-cap")
    cx = x + w - 62
    cy = y + 52
    r = 28
    arc(cx - r, cy - r, 2 * r, 2 * r, 180, 360, CREAM, 2)
    for ang in (180, 225, 270, 315, 360):
        a = math.radians(ang)
        line(cx + (r - 5) * math.cos(a), cy + (r - 5) * math.sin(a),
             cx + r * math.cos(a), cy + r * math.sin(a), CREAM, 1)
    a = math.radians(315)
    line(cx, cy, cx + 26 * math.cos(a), cy + 26 * math.sin(a), YELLOW, 2)
    ell(cx - 3, cy - 3, 6, 6, fill=YELLOW)
    text(cx - 38, cy + 4, "5.5%", F(ARIAL_BOLD, 8), WHITE, "art-rbi-before")
    text(cx + 20, cy + 4, "6%", F(ARIAL_BOLD, 8), WHITE, "art-rbi-now")


def art_fleet(x, y, w, h):
    """Top 3: shadow-fleet tanker; 40 dots, one per nation in Paris."""
    rect(x, y, w, h, fill=BLUE)
    text(x + 12, y + 8, "670", F(GEORGIA_BOLD, 20), WHITE, "art-fleet-670")
    text(x + 12, y + 34, "VESSELS BLACKLISTED", F(ARIAL_BOLD, 9), WHITE,
         "art-fleet-sub")
    for rr in range(4):
        for cc in range(10):
            cx = x + w - 108 + cc * 11
            cy = y + 10 + rr * 11
            ell(cx - 2.5, cy - 2.5, 5, 5, fill=RED)
    text(x + w - 58, y + 50, "40 NATIONS", F(ARIAL_BOLD, 9), WHITE,
         "art-fleet-nat", anchor="ma")
    poly([(x + 12, y + 56), (x + 170, y + 56), (x + 188, y + 70),
          (x + 22, y + 70)], fill=INK)
    rect(x + 128, y + 44, 24, 12, fill=CREAM)
    rect(x + 44, y + 46, 10, 10, fill=RED)
    line(x + 8, y + 74, x + 196, y + 74, WAVE, 1)
    line(x + 30, y + 79, x + 170, y + 79, WAVE, 1)


def art_bolton(x, y, w, h):
    """Med 1: courthouse and gavel, sentencing day."""
    rect(x, y, w, h, fill=PANEL)
    poly([(x + 8, y + 26), (x + 52, y + 26), (x + 30, y + 12)], fill=CREAM)
    for i in range(3):
        rect(x + 12 + i * 13, y + 26, 6, 16, fill=CREAM)
    rect(x + 8, y + 42, 44, 4, fill=CREAM)
    text(x + 70, y + 8, "SENTENCING", F(ARIAL_BOLD, 10), WHITE,
         "art-bolton-1")
    poly([(x + 150, y + 14), (x + 178, y + 8), (x + 184, y + 16),
          (x + 156, y + 22)], fill=YELLOW)
    line(x + 168, y + 18, x + 196, y + 34, CREAM, 3)
    rect(x + 186, y + 38, 20, 5, fill=YELLOW)


def art_woolworths(x, y, w, h):
    """Med 2: 'Prices Dropped' tag struck through; 266 products."""
    rect(x, y, w, h, fill=GREEN)
    poly([(x + 22, y + 10), (x + 118, y + 10), (x + 118, y + 42),
          (x + 22, y + 42), (x + 10, y + 26)], fill=CREAM)
    ell(x + 21, y + 23, 6, 6, fill=GREEN)
    text(x + 36, y + 18, "PRICES DROPPED", F(ARIAL_BOLD, 9), INK,
         "art-wool-1")
    line(x + 32, y + 30, x + 116, y + 16, RED, 2)
    text(x + 140, y + 8, "266", F(GEORGIA_BOLD, 20), WHITE, "art-wool-266")
    text(x + 140, y + 34, "PRODUCTS", F(ARIAL_BOLD, 9), WHITE,
         "art-wool-sub")


def art_duterte(x, y, w, h):
    """Med 3: witness at the stand, second witness at the ICC."""
    rect(x, y, w, h, fill=BLUE)
    ell(x + 45, y + 9, 10, 10, fill=INK)
    ell(x + 38, y + 16, 24, 10, fill=INK)
    rect(x + 8, y + 24, 84, 5, fill=CREAM)
    rect(x + 12, y + 28, 76, 18, fill=CREAM)
    line(x + 78, y + 24, x + 86, y + 12, INK, 2)
    ell(x + 84, y + 9, 5, 5, fill=INK)
    text(x + 120, y + 8, "WITNESS 2", F(GEORGIA_BOLD, 16), WHITE,
         "art-dut-1")
    text(x + 120, y + 30, "SECOND WITNESS", F(ARIAL_BOLD, 9), WHITE,
         "art-dut-2")


def _rocket(bx, by, flame_h):
    """One small Falcon 9: nose, body, fins, flame, window."""
    poly([(bx, by + 8), (bx + 14, by + 8), (bx + 7, by)], fill=WHITE)
    rect(bx, by + 8, 14, 18, fill=WHITE)
    poly([(bx, by + 22), (bx - 8, by + 32), (bx, by + 26)], fill=RED)
    poly([(bx + 14, by + 22), (bx + 22, by + 32), (bx + 14, by + 26)],
         fill=RED)
    poly([(bx + 2, by + 26), (bx + 12, by + 26), (bx + 7, by + 26 + flame_h)],
         fill=ORANGE)
    ell(bx + 5, by + 13, 4, 4, fill=SKY)


def art_spacex(x, y, w, h):
    """Med 4: two Falcon 9s, one from Florida, one from California."""
    rect(x, y, w, h, fill=PANEL)
    for sx, sy in ((95, 12), (115, 28), (205, 10), (70, 46)):
        ell(x + sx - 1.5, y + sy - 1.5, 3, 3, fill=WHITE)
    text(x + 18, y + 4, "FLORIDA", F(ARIAL_BOLD, 8), WHITE, "art-sp-fl")
    text(x + 138, y + 4, "CALIFORNIA", F(ARIAL_BOLD, 8), WHITE, "art-sp-ca")
    text(x + 104, y + 4, "\u00d72", F(GEORGIA_BOLD, 16), WHITE, "art-sp-x2",
         anchor="ma")
    _rocket(x + 28, y + 8, 12)
    _rocket(x + 156, y + 8, 10)


def art_paraguay(x, y, w, h):
    """Med 5: bank building and refund coins, second round."""
    rect(x, y, w, h, fill=PANEL)
    poly([(x + 10, y + 22), (x + 86, y + 22), (x + 48, y + 10)], fill=CREAM)
    for i in range(3):
        rect(x + 16 + i * 24, y + 22, 8, 16, fill=CREAM)
    rect(x + 10, y + 38, 76, 4, fill=CREAM)
    ell(x + 168, y + 40, 24, 8, fill=YELLOW, outline=COIN_EDGE, width=1)
    ell(x + 194, y + 40, 24, 8, fill=YELLOW, outline=COIN_EDGE, width=1)
    ell(x + 181, y + 32, 24, 8, fill=YELLOW, outline=COIN_EDGE, width=1)
    text(x + 104, y + 6, "REFUNDS", F(ARIAL_BOLD, 9), WHITE, "art-par-1")
    text(x + 150, y + 6, "ROUND 2", F(GEORGIA_BOLD, 15), WHITE, "art-par-2")


def art_sara(x, y, w, h):
    """Med 6: scales of justice and the 817.87M pesos figure."""
    rect(x, y, w, h, fill=BLUE)
    text(x + 10, y + 6, "817.87M", F(GEORGIA_BOLD, 16), WHITE, "art-sara-1")
    text(x + 10, y + 28, "PESOS", F(ARIAL_BOLD, 9), WHITE, "art-sara-2")
    line(x + 160, y + 12, x + 160, y + 40, CREAM, 3)
    line(x + 128, y + 14, x + 192, y + 14, YELLOW, 3)
    line(x + 128, y + 14, x + 120, y + 30, YELLOW, 1)
    line(x + 128, y + 14, x + 136, y + 30, YELLOW, 1)
    line(x + 192, y + 14, x + 184, y + 30, YELLOW, 1)
    line(x + 192, y + 14, x + 200, y + 30, YELLOW, 1)
    poly([(x + 118, y + 30), (x + 138, y + 30), (x + 128, y + 38)],
         fill=YELLOW)
    poly([(x + 182, y + 30), (x + 202, y + 30), (x + 192, y + 38)],
         fill=YELLOW)
    rect(x + 150, y + 40, 20, 4, fill=CREAM)


def art_kyiv(x, y, w, h):
    """Med 7: a single candle before a dark Kyiv skyline, day of mourning."""
    rect(x, y, w, h, fill=PANEL)
    text(x + w / 2, y + 5, "DAY OF MOURNING", F(ARIAL_BOLD, 9), WHITE,
         "art-kyiv-1", anchor="ma")
    rect(x + 8, y + 34, 20, 18, fill=DARK_BUILD)
    rect(x + 32, y + 28, 16, 24, fill=DARK_BUILD)
    rect(x + 180, y + 32, 22, 20, fill=DARK_BUILD)
    rect(x + 206, y + 36, 18, 16, fill=DARK_BUILD)
    rect(x + 36, y + 32, 3, 4, fill=YELLOW)
    rect(x + 186, y + 36, 3, 4, fill=YELLOW)
    poly([(x + 113, y + 18), (x + 118, y + 26), (x + 108, y + 26)],
         fill=YELLOW)
    poly([(x + 113, y + 20), (x + 116, y + 26), (x + 110, y + 26)],
         fill=ORANGE)
    rect(x + 108, y + 30, 10, 16, fill=CREAM)
    ell(x + 104, y + 44, 18, 5, fill=CREAM)


def art_gukesh(x, y, w, h):
    """Med 8: chessboard, kings in play, score 2.5-4.5, game eight."""
    rect(x, y, w, h, fill=GREEN)
    for r in range(4):
        for c in range(4):
            fill = CREAM if (r + c) % 2 == 0 else INK
            rect(x + 10 + c * 11, y + 4 + r * 11, 11, 11, fill=fill)
    ell(x + 21, y + 15, 11, 11, fill=WHITE, outline=INK, width=1)
    line(x + 26, y + 17, x + 26, y + 23, INK, 1)
    line(x + 23, y + 20, x + 29, y + 20, INK, 1)
    ell(x + 32, y + 26, 11, 11, fill=INK, outline=WHITE, width=1)
    text(x + 70, y + 4, "2.5\u20134.5", F(GEORGIA_BOLD, 18), WHITE,
         "art-guk-1")
    text(x + 70, y + 28, "GAME 8", F(ARIAL_BOLD, 10), WHITE, "art-guk-2")
    text(x + 70, y + 42, "WHITE TO MOVE", F(ARIAL_BOLD, 8), WHITE,
         "art-guk-3")


TOP_ART = [art_kim, art_rbi, art_fleet]
MED_ART = [art_bolton, art_woolworths, art_duterte, art_spacex,
           art_paraguay, art_sara, art_kyiv, art_gukesh]

# ---------------------------------------------------------------------------
# Layout (SPEC-VARIANT.md section 3, with the GAP_* tightening of
# deviation (3) applied where the spec's own numbers are referenced).
# ---------------------------------------------------------------------------

def main():
    y = 14

    # 3.1 Header
    f_mast = F(GEORGIA_BOLD, 56)
    text(W / 2, y, MASTHEAD, f_mast, INK, "masthead", anchor="ma")
    y += int(lh(f_mast)) + GAP_MASTHEAD
    f_sub = F(GEORGIA_ITALIC, 15)
    assert tw(f_sub, SUBHEAD) <= W - 2 * M, "subhead too wide"
    text(W / 2, y, SUBHEAD, f_sub, RED, "subhead", anchor="ma")
    y += int(lh(f_sub)) + GAP_SUBHEAD
    hline(M, W - M, y, INK, 2)
    y += GAP_RULE1

    # 3.2 Stat strip (5 columns)
    f_num = F(GEORGIA_BOLD, 28)
    f_cap = F(ARIAL, 10)
    cw = (W - 2 * M) / 5
    for i, (num, cap) in enumerate(STATS):
        cx = M + i * cw + cw / 2
        text(cx, y, num, f_num, RED, "stat-num-%d" % i, anchor="ma")
        lines = wrap(cap, f_cap, cw - 16)
        assert len(lines) <= 2, "stat caption %d wraps to %d lines" % (
            i, len(lines))
        text_block(cx, y + int(lh(f_num)) + 4, lines, f_cap, MUTED,
                   "stat-cap-%d" % i, align="center")
    strip_h = int(lh(f_num)) + 4 + int(2 * lh(f_cap))
    y += strip_h + GAP_STAT
    hline(M, W - M, y, LINE, 1)
    y += GAP_STAT_RULE

    # 3.3 Three top cards
    ill_h = 85
    card_w = (W - 2 * M - 2 * G) / 3
    f_cat = F(ARIAL_BOLD, 11)
    f_src = F(ARIAL, 9)
    top_meas = []
    for i, (cat, color, hl, sm, src) in enumerate(TOP3):
        f_hl, hl_lines = fit_lines(hl, GEORGIA_BOLD, 22, card_w - 24, 3,
                                   15, "top-hl-%d" % i)
        f_sm, sm_lines = fit_lines(sm, ARIAL, 11, card_w - 24, 3, 10,
                                   "top-sum-%d" % i)
        ch = (ill_h + 6 + int(lh(f_cat)) + 4
              + len(hl_lines) * int(lh(f_hl)) + 4
              + len(sm_lines) * int(lh(f_sm)) + 4
              + int(lh(f_src)) + TOP_PAD)
        top_meas.append((f_hl, hl_lines, f_sm, sm_lines, ch))
    card_h = max(m[4] for m in top_meas)
    y0 = y
    for i, (cat, color, hl, sm, src) in enumerate(TOP3):
        x = M + i * (card_w + G)
        f_hl, hl_lines, f_sm, sm_lines, _ch = top_meas[i]
        rect(x, y0, card_w, card_h, fill=CREAM, outline=LINE, width=1)
        TOP_ART[i](x + 1, y0 + 1, card_w - 2, ill_h)
        ly = y0 + ill_h + 6
        text(x + 12, ly, cat, f_cat, color, "top-cat-%d" % i)
        hy = ly + int(lh(f_cat)) + 4
        text_block(x + 12, hy, hl_lines, f_hl, INK, "top-hl-%d" % i)
        sy = hy + len(hl_lines) * int(lh(f_hl)) + 4
        text_block(x + 12, sy, sm_lines, f_sm, INK, "top-sum-%d" % i)
        text(x + 12, sy + len(sm_lines) * int(lh(f_sm)) + 4, src, f_src,
             MUTED, "top-src-%d" % i)
    y = y0 + card_h + GAP_TOP3

    # 3.4 Eight medium cards (2 rows x 4)
    med_w = (W - 2 * M - 3 * G) / 4
    banner_h = 52
    f_mcat = F(ARIAL_BOLD, 10)
    med_meas = []
    for i, (cat, color, hl, sm) in enumerate(MEDIUM):
        f_hl, hl_lines = fit_lines(hl, GEORGIA_BOLD, 16, med_w - 20, 2,
                                   15, "med-hl-%d" % i)
        f_sm, sm_lines = fit_lines(sm, ARIAL, 11, med_w - 20, 2, 10,
                                   "med-sum-%d" % i)
        ch = (banner_h + 4 + int(lh(f_mcat)) + 4
              + len(hl_lines) * int(lh(f_hl)) + 4
              + len(sm_lines) * int(lh(f_sm)) + MED_PAD)
        med_meas.append((f_hl, hl_lines, f_sm, sm_lines, ch))
    for row in range(2):
        row_cards = med_meas[row * 4:(row + 1) * 4]
        row_h = max(m[4] for m in row_cards)
        for col in range(4):
            i = row * 4 + col
            cat, color, hl, sm = MEDIUM[i]
            f_hl, hl_lines, f_sm, sm_lines, _ch = med_meas[i]
            x = M + col * (med_w + G)
            rect(x, y, med_w, row_h, fill=CREAM, outline=LINE, width=1)
            MED_ART[i](x + 1, y + 1, med_w - 2, banner_h)
            rect(x, y + banner_h, med_w, 4, fill=color)
            ly = y + banner_h + 8
            text(x + 10, ly, cat, f_mcat, color, "med-cat-%d" % i)
            hy = ly + int(lh(f_mcat)) + 4
            text_block(x + 10, hy, hl_lines, f_hl, INK, "med-hl-%d" % i)
            sy = hy + len(hl_lines) * int(lh(f_hl)) + 4
            text_block(x + 10, sy, sm_lines, f_sm, INK, "med-sum-%d" % i)
        y += row_h + GAP_MED_ROW
    y -= GAP_MED_ROW

    # 3.5 Map + Also On
    y += GAP_MAP_RULE_BEFORE
    hline(M, W - M, y, LINE, 1)
    y += GAP_MAP_RULE_AFTER
    bot_y = y
    map_w = 300
    f_sec = F(ARIAL_BOLD, 12)
    text(M, y, "WHERE IT HAPPENED", f_sec, INK, "map-title")
    y_peta = y + int(lh(f_sec)) + 6
    map_h = 120
    rect(M, y_peta, map_w, map_h, fill=MAP_BG, outline=LINE, width=1)

    def mx(lon):
        return M + (lon + 170) / 360 * map_w

    def my(lat):
        return y_peta + (75 - lat) / 130 * map_h

    for clon, clat, rx, ry in ((-100, 45, 34, 16), (-60, -14, 16, 18),
                               (12, 52, 14, 9), (20, 4, 17, 20),
                               (95, 46, 42, 18), (134, -25, 14, 9)):
        ell(mx(clon) - rx, my(clat) - ry, 2 * rx, 2 * ry, fill=LAND)
    f_pin = F(ARIAL_BOLD, 10)
    for n, name, lon, lat, dx, dy in PINS:
        px = mx(lon) + dx
        py = my(lat) + dy
        ell(px - 8, py - 8, 16, 16, fill=RED, outline=WHITE, width=1)
        text(px, py - 5, str(n), f_pin, WHITE, "pin-%d" % n, anchor="ma")
    f_leg = F(ARIAL, 9)
    leg_y = y_peta + map_h + 8
    for i, (n, name, _lon, _lat, _dx, _dy) in enumerate(PINS):
        text(M + (i % 4) * (map_w / 4),
             leg_y + (i // 4) * int(lh(f_leg) + 2),
             "%d %s" % (n, name), f_leg, INK, "leg-%d" % n)
    map_block_h = (int(lh(f_sec)) + 6 + map_h + 8
                   + 3 * int(lh(f_leg) + 2))
    ax = M + map_w + G
    aw = W - M - ax
    text(ax, y, "ALSO ON FRIDAY 4 DECEMBER", f_sec, INK, "also-title")
    col_w = (aw - G) / 2
    f_city = F(ARIAL_BOLD, 10)
    f_also = F(ARIAL, 10)
    row_h = int(lh(f_also)) + 8
    first_y = y + int(lh(f_sec)) + 8
    for i, (city, txt) in enumerate(ALSO):
        col = 0 if i < 7 else 1
        rx = ax + col * (col_w + G)
        ry = first_y + (i % 7) * row_h
        w_city = tw(f_city, city + " ")
        assert w_city + tw(f_also, txt) <= col_w, \
            "also item %d too wide" % i
        text(rx, ry, city, f_city, INK, "also-city-%d" % i)
        text(rx + w_city, ry, txt, f_also, INK, "also-text-%d" % i)
    also_block_h = int(lh(f_sec)) + 8 + 7 * row_h
    y = bot_y + max(map_block_h, also_block_h) + GAP_AFTER_MAP

    # 3.6 Date Check + Sources
    hline(M, W - M, y, INK, 1)
    y += GAP_DC_RULE
    f_dc = F(ARIAL_BOLD, 9)
    assert len(DC_LINES) == 2
    for i, ln in enumerate(DC_LINES):
        assert tw(f_dc, ln) <= W - 2 * M, "date check line %d too wide" % i
        text(M, y + i * lh(f_dc), ln, f_dc, RED, "dc-%d" % i)
    y += 2 * lh(f_dc) + GAP_DC_SRC
    f_src2 = F(ARIAL, 9)
    src_lines = wrap(SOURCES, f_src2, W - 2 * M)
    assert len(src_lines) == 1, "sources must be exactly 1 line"
    text(M, y, src_lines[0], f_src2, MUTED, "sources")
    y += int(lh(f_src2))

    assert y <= 1014, "final y %.2f exceeds 1014" % y
    print("final y: %.2f" % y)

    check_boxes()
    small = img.resize((W, H), Image.LANCZOS)
    small.save(OUT_PATH, "PNG")
    size = os.path.getsize(OUT_PATH)
    assert size <= 1048576, "entry.png %d bytes exceeds 1 MiB" % size
    digest = hashlib.sha256(open(OUT_PATH, "rb").read()).hexdigest()
    print("entry.png: %s %dx%d %d bytes sha256 %s"
          % (OUT_PATH, W, H, size, digest))


if __name__ == "__main__":
    main()
