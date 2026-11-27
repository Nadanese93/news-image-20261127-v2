#!/usr/bin/env python3
"""THE WORLD -- front page, Friday 27 November 2026.

Draws a single 1024x1024 newspaper front page as PNG, from scratch.
Python 3.13 stdlib only: no network, no external files. All story data
lives as constants in this file. PNG encoder (zlib) and 5x7 bitmap font
are implemented here. Output is fully deterministic.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (110, 110, 110)
LIGHT = (215, 215, 215)

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows of 5 cells, '#' = ink.
FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- canvas
canvas = bytearray(W * H * 3)


def fill_canvas(rgb):
    row = bytes(rgb) * W
    for y in range(H):
        canvas[y * W * 3:(y + 1) * W * 3] = row


def fill_rect(x0, y0, x1, y1, rgb):
    """Fill [x0,x1) x [y0,y1), clipped to the page."""
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(rgb) * (x1 - x0)
    for y in range(y0, y1):
        s = (y * W + x0) * 3
        canvas[s:s + len(row)] = row


def hline(x0, x1, y, rgb, thick=1):
    fill_rect(x0, y, x1, y + thick, rgb)


def vline(x, y0, y1, rgb, thick=1):
    fill_rect(x, y0, x + thick, y1, rgb)


def draw_line(x0, y0, x1, y1, rgb):
    """Bresenham line, clipped by fill_rect's 1px helper."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0, y0, x0 + 1, y0 + 1, rgb)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_disc(cx, cy, r, rgb):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - half, cy + dy, cx + half + 1, cy + dy + 1, rgb)


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, rgb=BLACK):
    """Draw text at (x, y); returns pixel width. Unknown chars -> space."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale,
                              rgb)
        cx += 6 * scale
    return cx - x


def draw_text_centered(cx, y, s, scale, rgb=BLACK):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, rgb)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    lines = []
    for para in s.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(x, y, s, max_w, scale, line_h, rgb=BLACK, max_y=None):
    """Draw wrapped text; returns y after last line. Lines past max_y
    are skipped (overflow guard) and counted in the return value."""
    skipped = 0
    for ln in wrap(s, max_w, scale):
        if max_y is not None and y + 7 * scale > max_y:
            skipped += 1
            continue
        draw_text(x, y, ln, scale, rgb)
        y += line_h
    return y, skipped


# ---------------------------------------------------------------- stories
LEAD_HEAD = "TANKER FIRE KILLS 31 IN CAIRO"
LEAD_BODY = (
    "A fuel tanker fire in Cairo killed at least 31 people on Thursday, "
    "officials said. Rescue teams worked through the night as the blaze "
    "spread to nearby vehicles and buildings. The cause of the fire was "
    "under investigation."
)
LEAD_BYLINE = "BY THE WORLD STAFF - CAIRO"

SECOND_HEAD = "STORM DELAYS MACY'S 100TH PARADE"
SECOND_BODY = (
    "A powerful storm delayed the 100th Macy's Thanksgiving Day Parade "
    "for the first time, cut power to 500,000 homes and businesses and "
    "hit travel for 80 million Americans."
)

EUROPE = [
    ("KYIV MALL HIT IN NEW RUSSIAN STRIKE",
     "North Korea has paused KN-23 missile shipments to Russia, Seoul "
     "says. A Russian ballistic missile hit a Kyiv shopping centre, "
     "wounding seven."),
    ("UK MIGRATION AT NEAR 30-YEAR LOW",
     "Net migration to Britain fell to its lowest in almost three "
     "decades, new figures show."),
]
MIDDLE_EAST = [
    ("GAZA STRIKES KILL 9\nISRAEL THREATENS 1M",
     "Israeli strikes killed Hamas official Khaled Abu Nada and his "
     "wife; at least nine died overnight. Israel threatened to move up "
     "to one million Palestinians; UN rights chief Volker Turk warned "
     "of atrocity crimes."),
    ("IRAN DRONE KILLS 2 IN KUWAIT",
     "An Iranian drone strike in Kuwait killed two Italians."),
]
ASIA_PACIFIC = [
    ("NZ FINAL RESULT DUE",
     "New Zealand's final result is due; the coalition holds 67 of "
     "131 seats."),
    ("BANK OF KOREA LIFTS RATE TO 3.25%",
     "The Bank of Korea raised rates by 0.25 points to 3.25 percent."),
    ("BANGCHAK BLAST HURTS 9 IN BANGKOK",
     "An explosion at the Bangchak refinery injured nine, three "
     "critically."),
]
AMERICAS = [
    ("BLACK FRIDAY: $12.9BN FORECAST",
     "Adobe forecasts $12.9bn in US online spending, up 9.2% on last "
     "year, with 126 million shoppers. Apple offers gift cards worth "
     "up to $300."),
    ("US TARIFFS AIM AT 14 PARTNERS",
     "US proposes tariffs on 14 partners, including China, India, the "
     "EU, Japan, Mexico and Brazil. China said it may act; the India "
     "rate is put at 25%."),
]
MARKETS = [
    ("EURO STOXX 50 +1.94%",
     "Closed at 6,008.62 as Wall Street shut for Thanksgiving."),
    ("FTSE 100 +1.56%",
     "London closed at 10,589.70."),
    ("SILVER +3.05%",
     "Silver rose to $41.775 an ounce."),
]
SPORT = [
    ("SINNER OUT OF AUSTRALIAN OPEN 2027",
     "Jannik Sinner withdrew from the 2027 Australian Open with a knee "
     "injury."),
    ("SOORYAVANSHI SMASHES 204 OFF 53",
     "Vaibhav Sooryavanshi hit 204 from 53 balls against the UAE."),
]
SCI_TECH = [
    ("NVIDIA HALTS SERVERS TO 4 SE ASIAN STATES",
     "Nvidia halted server shipments to 4 SE Asian states"),
    ("ESA HERA MISSION UPDATE",
     "Europe's Hera mission sent back new asteroid data."),
    ("CLAUDE OPUS 5.6 RELEASED",
     "Anthropic released Claude Opus 5.6."),
]

IN_BRIEF = [
    "KIM JONG UN VOWS MORE NUCLEAR WEAPONS",
    "GERMANY ARRESTS 2 IRAQIS OVER SYNAGOGUE PLOT",
    "PAKISTAN, SAUDI, TURKEY DEFENCE TALKS OPEN IN ISLAMABAD",
    "INDIA MARKS CONSTITUTION DAY",
    "TATA TRUSTS ROW WITH CHANDRASEKARAN DEEPENS",
    "FLIPKART CHIEF EXECUTIVE STEPS DOWN",
    "SPAIN HUNTS OIL SPILL OFF IBIZA",
    "HONG KONG ISSUES FIRE WARNING",
    "SOUTH KOREA LIFTS RATES TO 3.25%",
]

TIMELINE = [
    ("02:15", "TANKER FIRE ERUPTS IN CAIRO"),
    ("06:00", "STORM FORCES MACY'S PARADE DELAY"),
    ("08:40", "RUSSIAN MISSILE HITS KYIV MALL"),
    ("11:20", "BANK OF KOREA RAISES RATES"),
    ("13:05", "BANGCHAK REFINERY BLAST"),
    ("15:30", "GAZA STRIKES KILL NINE"),
    ("18:00", "EURO STOXX 50 CLOSES +1.94%"),
    ("21:00", "NZ FINAL ELECTION RESULT DUE"),
]

# World map: rough continent outlines in (lon, lat).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-90, 21), (-97, 16), (-105, 20), (-117, 33), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-65, 75), (-58, 64)],
    # South America
    [(-80, 10), (-72, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -54), (-73, -40),
     (-80, -20), (-80, -5), (-81, 5), (-80, 10)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (44, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (0, 39), (-2, 37), (-9, 37), (-10, 36)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15), (43, 11),
     (48, 11), (51, 10), (44, 0), (40, -10), (35, -20), (32, -28),
     (26, -34), (20, -35), (15, -30), (12, -18), (9, -1), (9, 4), (4, 6),
     (-8, 5), (-13, 8), (-17, 15), (-17, 20), (-15, 27), (-10, 31),
     (-6, 35)],
    # Asia
    [(30, 36), (36, 36), (42, 41), (48, 42), (50, 46), (52, 50), (58, 52),
     (60, 55), (65, 60), (68, 66), (75, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 66),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 60),
     (142, 55), (140, 50), (135, 43), (130, 40), (127, 35), (122, 32),
     (120, 28), (110, 20), (108, 12), (105, 8), (100, 6), (98, 10),
     (95, 16), (92, 21), (88, 22), (85, 20), (80, 15), (77, 8), (75, 12),
     (72, 20), (68, 23), (62, 25), (58, 26), (55, 27), (52, 28), (50, 30),
     (48, 30), (44, 29), (40, 31), (36, 36), (30, 36)],
    # SE Asia islands
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -3), (135, -4), (140, -8), (140, -2), (130, 2),
     (120, 5), (110, 3), (100, 6), (95, 5)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20), (113, -22)],
]

# Map points: (label, lon, lat, label dx, label dy) in px from the dot.
MAP_POINTS = [
    ("NEW YORK", -74.0, 40.7, 8, -3),
    ("LONDON", -0.1, 51.5, -42, -12),
    ("IBIZA", 1.4, 39.0, -38, -12),
    ("KYIV", 30.5, 50.4, 8, -10),
    ("CAIRO", 31.2, 30.0, 8, 6),
    ("GAZA", 34.5, 31.5, -42, 10),
    ("BANGKOK", 100.5, 13.75, 8, -3),
    ("SEOUL", 127.0, 37.5, 8, -3),
    ("WELLINGTON", 174.8, -41.3, -66, -3),
]

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 30, 548, 550, 696


def project(lon, lat):
    x = MAP_X0 + (lon + 170.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (75.0 - lat) / 130.0 * (MAP_Y1 - MAP_Y0)
    return int(round(x)), int(round(y))


# ---------------------------------------------------------------- layout
def section(x, y, w, header, stories, max_y):
    """One labelled section column. Returns (y_end, skipped_lines).

    Headlines run at scale 2 (14 px glyphs) on a 17 px advance, so
    wrapped headline lines keep a clear 3 px gap and can never read
    as one merged row. Body copy (7 px glyphs) uses a 9 px advance
    and the inter-story gap is 5 px, keeping every column inside
    max_y with no dropped lines.
    """
    fill_rect(x, y, x + w, y + 20, BLACK)
    draw_text(x + 6, y + 3, header, 2, WHITE)
    cy = y + 25
    skipped = 0
    for head, body in stories:
        cy, sk = draw_wrapped(x + 2, cy, head, w - 4, 2, 17, BLACK, max_y)
        skipped += sk
        cy, sk = draw_wrapped(x + 2, cy, body, w - 4, 1, 9, BLACK, max_y)
        skipped += sk
        cy += 5
    return cy, skipped


def draw_page():
    fill_canvas(WHITE)
    skipped_total = 0

    # ---- masthead
    draw_text_centered(W // 2, 12, "THE WORLD", 10, BLACK)
    draw_text(20, 48, "EST. 2026", 1, BLACK)
    draw_text(W - 20 - text_width("PRICE: FREE", 1), 48, "PRICE: FREE", 1, BLACK)
    draw_text_centered(W // 2, 94, "FRIDAY, 27 NOVEMBER 2026", 3, BLACK)
    hline(20, W - 20, 126, BLACK, 3)
    hline(20, W - 20, 132, BLACK, 1)

    # ---- lead story (left) + second lead (right)
    ly = 142
    draw_text(20, ly, "LEAD STORY - CAIRO", 1, BLACK)
    y, sk = draw_wrapped(20, ly + 14, LEAD_HEAD, 600, 4, 31, BLACK, 316)
    skipped_total += sk
    y, sk = draw_wrapped(20, y + 2, LEAD_BODY, 600, 2, 17, BLACK, 308)
    skipped_total += sk
    draw_text(20, y + 4, LEAD_BYLINE, 1, BLACK)
    vline(630, 142, 314, GRAY, 1)

    draw_text(644, ly, "NEW YORK - THANKSGIVING", 1, BLACK)
    y, sk = draw_wrapped(644, ly + 14, SECOND_HEAD, 360, 3, 24, BLACK, 316)
    skipped_total += sk
    y, sk = draw_wrapped(644, y + 2, SECOND_BODY, 360, 2, 17, BLACK, 316)
    skipped_total += sk
    hline(20, W - 20, 320, BLACK, 2)

    # ---- section row 1: Europe / Middle East / Asia-Pacific / Americas
    row1 = [(20, "EUROPE", EUROPE), (269, "MIDDLE EAST", MIDDLE_EAST),
            (518, "ASIA-PACIFIC", ASIA_PACIFIC), (767, "AMERICAS", AMERICAS)]
    for x, header, stories in row1:
        _, sk = section(x, 330, 237, header, stories, 512)
        skipped_total += sk
    hline(20, W - 20, 518, BLACK, 2)

    # ---- world map + timeline
    draw_text(30, 528, "THE WORLD AT A GLANCE", 2, BLACK)
    draw_text(580, 528, "TIMELINE - ALL TIMES UTC", 2, BLACK)
    fill_rect(MAP_X0, MAP_Y0, MAP_X1, MAP_Y1, WHITE)
    # frame
    hline(MAP_X0, MAP_X1, MAP_Y0, BLACK, 1)
    hline(MAP_X0, MAP_X1, MAP_Y1 - 1, BLACK, 1)
    vline(MAP_X0, MAP_Y0, MAP_Y1, BLACK, 1)
    vline(MAP_X1 - 1, MAP_Y0, MAP_Y1, BLACK, 1)
    # equator (light)
    _, eq_y = project(0, 0)
    hline(MAP_X0 + 1, MAP_X1 - 1, eq_y, LIGHT, 1)
    # continents
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        for i in range(len(pts) - 1):
            draw_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], BLACK)
    # points
    for label, lon, lat, dx, dy in MAP_POINTS:
        px, py = project(lon, lat)
        draw_disc(px, py, 4, BLACK)
        draw_disc(px, py, 1, WHITE)
        draw_text(px + dx, py + dy, label, 1, BLACK)

    # timeline entries
    ty = 556
    for t, ev in TIMELINE:
        draw_text(580, ty, t, 1, BLACK)
        draw_text(580 + 42, ty, ev, 1, BLACK)
        ty += 16
    hline(20, W - 20, 708, BLACK, 2)

    # ---- section row 2: Markets / Sport / Science & Tech
    row2 = [(20, "MARKETS", MARKETS), (352, "SPORT", SPORT),
            (684, "SCIENCE & TECH", SCI_TECH)]
    for x, header, stories in row2:
        _, sk = section(x, 718, 320, header, stories, 856)
        skipped_total += sk
    hline(20, W - 20, 862, BLACK, 2)

    # ---- IN BRIEF strip
    fill_rect(20, 872, W - 20, 892, BLACK)
    draw_text(26, 875, "IN BRIEF", 2, WHITE)
    bx = [20, 352, 684]
    for i, item in enumerate(IN_BRIEF):
        col = i // 3
        row = i % 3
        x = bx[col]
        y = 900 + row * 30
        draw_text(x + 2, y, "-", 1, BLACK)
        draw_wrapped(x + 12, y, item, 320 - 14, 1, 10, BLACK, 984)
    hline(20, W - 20, 990, BLACK, 2)

    # ---- footer
    draw_text_centered(W // 2, 998,
                       "WIRE REPORTS: REUTERS - AP - AFP", 2, BLACK)
    return skipped_total


# ---------------------------------------------------------------- PNG
def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    skipped = draw_page()
    data = png_bytes()
    # Self-check: PNG signature + IHDR dimensions must match the page.
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("bad PNG signature")
    pw, ph = struct.unpack(">II", data[16:24])
    if (pw, ph) != (W, H):
        raise SystemExit("bad PNG dimensions %dx%d" % (pw, ph))
    if len(data) >= 1024 * 1024:
        raise SystemExit("PNG over 1 MiB: %d bytes" % len(data))
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes), skipped_lines=%d" % (path, len(data), skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
