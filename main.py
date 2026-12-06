#!/usr/bin/env python3
"""Sunday 6 December 2026: one 1024x1024 newspaper front page.

Draws the day's world news (40 dated stories, 7 regions) with a 5x7 bitmap
font and flat vector illustrations. Stdlib only (math, os, struct, sys,
zlib). Deterministic: no clock, no randomness, no network.

Usage: python3 main.py [output.png]
  Default output is entry.png in the current directory, or
  $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font (5x7)
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".....", ".##..", ".....", ".##..", ".....", "....."),
    ";": (".....", ".....", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "·": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
}

MISSING = set()  # characters rendered as '?' (checker reads this)


def text_w(s, scale):
    """Pixel width of s at the given scale (6 px advance per char)."""
    return len(s) * 6 * scale


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            if cur == "":
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur = cur + " " + w
            else:
                lines.append(cur)
                cur = w
        if cur != "":
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- colours
PAPER = (246, 241, 229)
INK = (22, 36, 62)
RED = (176, 30, 40)
GREEN = (30, 122, 52)
SLATE = (51, 65, 85)
GREY = (122, 118, 106)
RULE = (180, 172, 152)
SKY = (168, 205, 225)
SKYDARK = (110, 160, 195)
SEA = (46, 110, 158)
SAND = (214, 186, 130)
CREAM = (250, 246, 238)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
ORANGE = (224, 122, 40)
YELLOW = (240, 196, 60)
BROWN = (122, 82, 52)
OLIVE = (96, 110, 60)


class Canvas:
    def __init__(self, w=W, h=H, bg=PAPER):
        self.w = w
        self.h = h
        self.clip = None  # (x0, y0, x1, y1) or None
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set_clip(self, x, y, w, h):
        self.clip = (x, y, x + w, y + h)

    def clear_clip(self):
        self.clip = None

    def set(self, x, y, c):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x < cx1 and cy0 <= y < cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0 = max(x0, cx0)
            y0 = max(y0, cy0)
            x1 = min(x1, cx1)
            y1 = min(y1, cy1)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def box(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.hline(cx - dx, cy + dy, 2 * dx + 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / float(by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / float(cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / float(cy - ay)
            xb = ax + (cx - ax) * t2
            xlo, xhi = int(min(xa, xb)), int(max(xa, xb))
            self.hline(xlo, y, xhi - xlo + 1, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                MISSING.add(ch)
                g = FONT["?"]
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, s, cx, y, scale, c):
        self.text(s, cx - text_w(s, scale) // 2, y, scale, c)


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- data
# Pill: O = OFFICIAL (green), R = REPORTED (slate), C = CLAIM (red).
PILL = {"O": ("OFFICIAL", GREEN), "R": ("REPORTED", SLATE), "C": ("CLAIM", RED)}

HEROES = [
    {"n": 1, "region": "MIDDLE EAST", "pill": "R",
     "kicker": "GAZA · MIDDLE EAST",
     "head": "Israel kills Hamas military chief in Gaza",
     "sum": "Overnight strike on Gaza City flat; 4 killed, 9 hurt. Sbeih is "
            "the 5th wing chief since Oct 2023; Hamas confirmed it.",
     "src": "Reuters, 6 Dec", "banner": "5TH CHIEF KILLED",
     "motif": "blast"},
    {"n": 2, "region": "ASIA", "pill": "O",
     "kicker": "REKO DIQ · ASIA",
     "head": "Barrick halts Reko Diq mine",
     "sum": "Attack began Fri night; 7 militants and 1 soldier killed, "
            "1,300+ evacuated. Barrick: all work halted, no restart date.",
     "src": "AP, 6 Dec", "banner": "8 HOSTAGES KILLED",
     "motif": "mine"},
    {"n": 3, "region": "AFRICA", "pill": "R",
     "kicker": "BANJUL · AFRICA",
     "head": "Gambia count: Barrow leads with 49.9%",
     "sum": "Voted Sat; at 10:00 GMT Sun, 64.2% counted: Barrow 164,694 "
            "(49.9%), Darboe 92,204 (27.9%). Declaration due today.",
     "src": "Alkamba Times, 6 Dec", "banner": "BARROW 49.9%",
     "motif": "ballot"},
]

CARDS = [
    {"n": 4, "region": "MIDDLE EAST", "pill": "R",
     "head": "Eisenkot faces Sunday deadline",
     "sum": "Mandate ends midnight; Yashar now 27 seats, level with Likud.",
     "src": "Reuters", "banner": "DEADLINE MIDNIGHT", "motif": "knesset"},
    {"n": 5, "region": "ASIA", "pill": "R",
     "head": "China satellite missile test",
     "sum": "Reuters: satellite fired a projectile at a ground missile.",
     "src": "Reuters", "banner": "SAT TEST", "motif": "satellite"},
    {"n": 6, "region": "OCEANIA", "pill": "O",
     "head": "Shark kills surfer, 22",
     "sum": "Davies, 22, at Handkerchief Beach; 30 km shut.",
     "src": "NSW Police", "banner": "22, KILLED", "motif": "shark"},
    {"n": 7, "region": "MIDDLE EAST", "pill": "R",
     "head": "Rain floods 12 Gaza tent camps",
     "sum": "Heavy rain swamps camps for 4,000+ displaced.",
     "src": "6 Dec reports", "banner": "12 CAMPS FLOODED", "motif": "flood"},
    {"n": 8, "region": "OCEANIA", "pill": "R",
     "head": "Under-16 ban hits 1.5M",
     "sum": "Age ban for under-16s sweeps up 1.5M accounts.",
     "src": "6 Dec reports", "banner": "1.5M ACCOUNTS", "motif": "ban"},
    {"n": 9, "region": "EUROPE", "pill": "R",
     "head": "3 migrants dead in Channel",
     "sum": "Three dead in two days on the Channel crossing route.",
     "src": "6 Dec reports", "banner": "3 DEAD", "motif": "boat"},
    {"n": 10, "region": "LATIN AMERICA", "pill": "O",
     "head": "Ecuador floods: 1 dead, 3 lost",
     "sum": "Torrential rain and landslides as El Nino intensifies.",
     "src": "6 Dec reports", "banner": "1 DEAD, 3 LOST", "motif": "slide"},
    {"n": 11, "region": "NORTH AMERICA", "pill": "O",
     "head": "US stocks go 23-hour tonight",
     "sum": "Trading runs 23 hours a day, 5 days a week, from 9 p.m. ET.",
     "src": "6 Dec reports", "banner": "23 HOURS", "motif": "stocks"},
    {"n": 12, "region": "ASIA", "pill": "O",
     "head": "Modi at police chiefs' meet",
     "sum": "61st DGP/IGP conference opens at IISER Tirupati, Andhra.",
     "src": "6 Dec reports", "banner": "61ST MEETING", "motif": "podium"},
    {"n": 13, "region": "NORTH AMERICA", "pill": "R",
     "head": "Subway attack kills chef",
     "sum": "Chinese chef dies after attack; a 12-year-old is charged.",
     "src": "6 Dec reports", "banner": "BOY, 12, CHARGED", "motif": "subway"},
]

# (number, text, source, pill) — ALSO text must stay short: the full line
# "N. text - SRC" plus a pill square must fit in 330 px at scale 1.
ALSO = [
    (14, "Saudi downs 2 Houthi drones over Riyadh", "Arab News", "R"),
    (15, "Doha: Saudi, Egypt, Pakistan, Turkey", "Arab News", "O"),
    (16, "Syria waits for new Israeli govt", "Arab News", "O"),
    (17, "Hezbollah protests on; Beirut shut", "Arab News", "R"),
    (18, "Houthis threaten Riyadh tower, Aramco HQ", "Horizon", "C"),
    (19, "France halves tourist visas for Russians", "Horizon", "R"),
    (20, "Hezbollah launches political campaign", "Horizon", "R"),
    (21, "Iran hints at doctrine shift", "6 Dec reports", "R"),
    (22, "Iran opens Gulf dialogue", "6 Dec reports", "R"),
    (23, "CIA: Ukraine war won't end soon", "AA briefing", "R"),
    (24, "OpenAI, Anthropic flag encryption", "6 Dec reports", "R"),
    (25, "ICC: Duterte ran Davao police", "6 Dec reports", "R"),
    (26, "India court to review election law", "6 Dec reports", "O"),
    (27, "India ranked 52nd in governance", "6 Dec reports", "R"),
    (28, "Ubatuba orange storm warning for Sunday", "INMET", "O"),
    (29, "Bangkok: avoid procession rehearsal", "6 Dec reports", "O"),
    (30, "Thailand warns of high tides, Dec 8-17", "DDPM", "O"),
    (31, "Violent protests and riots in PNG", "6 Dec reports", "R"),
    (32, "India's mehndi joins UNESCO list", "6 Dec reports", "O"),
    (33, "US probes F-16 friendly fire", "6 Dec reports", "R"),
    (34, "UK: 600,000 Russian troops killed", "6 Dec reports", "R"),
    (35, "Trump warns of 300% tariffs", "6 Dec reports", "R"),
    (36, "Taiwan PM refuses signature", "6 Dec reports", "R"),
    (37, "Nature: GenAI ethics in farm study", "6 Dec reports", "R"),
    (38, "Thai opposition readies censure bid", "6 Dec reports", "R"),
    (39, "Thai DSI to finalise Kanjompalang", "6 Dec reports", "R"),
    (40, "Two more Hamas operatives killed in Gaza", "IDF", "R"),
]

TIMELINE = [
    ("00:08", "NSW Police confirm shark remains"),
    ("03:00", "Gambia count: Barrow 49.0%"),
    ("06:30", "Barrow wins Kiang Central"),
    ("08:04", "Israel: Hamas chief killed"),
    ("08:53", "Barrick suspends Reko Diq"),
    ("10:00", "Gambia: Barrow 49.9%, 64% in"),
]

KPI = [
    ("5TH", "HAMAS CHIEF KILLED"),
    ("8", "HOSTAGES KILLED"),
    ("49.9%", "BARROW LEADS"),
    ("1.5M", "UNDER-16 ACCOUNTS"),
    ("12", "TENT CAMPS FLOODED"),
    ("300%", "TARIFF THREAT"),
]

REGIONS = [
    ("MIDDLE EAST", 12), ("ASIA", 12), ("AFRICA", 1), ("OCEANIA", 3),
    ("EUROPE", 4), ("NORTH AMERICA", 6), ("LATIN AMERICA", 2),
]

DATE_CHECK = ("DATE CHECK - LEFT OUT (NOT 6 DEC): Hasan executed Sat 5 Dec - "
              "Hormuz 5 tankers claim Sat 5 Dec - Kaniv dam hit, 12 killed, "
              "Dec 5 - Papua 62 dead, Fri 4 Dec - Bitcoin under $42,000, Fri "
              "4 Dec - Nvidia 10-Q delayed, Fri 4 Dec - Spain PP-Vox win, "
              "30 Nov - China tunnel fire, 26 killed, Fri 4 Dec")

HOW_SURE = ("HOW SURE: OFFICIAL = on the record - REPORTED = wires / outlets "
            "- CLAIM = one side's account, unverified")

DATE_NOTE = ("DATE NOTE: Gambia voted Sat 5 Dec - only the count is today's "
             "story. Reko Diq attack ran 4-5 Dec - only the suspension is "
             "today's story. NOT YET: Abu Dhabi GP (13:00 UTC) - Eisenkot's "
             "answer (midnight) - Gambia declaration.")

# Numbered map: 32x16 land grid ('#' = land). Pins 1-13 below.
MAP_GRID = [
    "................................",
    "................................",
    ".#######......####..##########..",
    ".########.....####..##########..",
    ".#######......###...#########...",
    "..######...........####..#####..",
    "...............#####..####......",
    "...............#######.###......",
    "........###....######...........",
    "........####...######...........",
    ".........###....####.....###....",
    ".........##.....###.....####....",
    "..........#..............##.....",
    "................................",
    "................................",
    "................................",
]

# (story number, map x, map y) in poster pixels; map grid origin (22, 760),
# cell 9x8 px. Pins were spread by hand so no two 14 px dots overlap.
PINS = [
    (1, 211, 800), (2, 251, 796), (3, 152, 816), (4, 193, 784),
    (5, 274, 788), (6, 287, 852), (7, 188, 812), (8, 58, 784),
    (9, 229, 812), (10, 80, 784), (11, 161, 780), (12, 98, 836),
    (13, 112, 848),
]


# ---------------------------------------------------------------- motifs
def banner(cv, x, y, w, text):
    """Dark data banner strip with centred cream text (scale 1)."""
    cv.rect(x, y, w, 16, INK)
    cv.text_centred(text, x + w // 2, y + 5, 1, CREAM)


def motif(cv, name, x, y, w, h):
    """Flat vector illustration inside box (x, y, w, h)."""
    if name == "blast":
        cv.rect(x, y, w, h, SLATE)
        bw = 40
        for fx in (0.03, 0.30, 0.55, 0.78):
            cv.rect(x + int(w * fx), y + h - 46, bw, 46, INK)
        cx, cy = x + w // 2, y + 52
        for ang in range(0, 360, 30):
            a = math.radians(ang)
            cv.line(cx, cy, cx + int(46 * math.cos(a)),
                    cy + int(46 * math.sin(a)), YELLOW)
        cv.circle(cx, cy, 18, ORANGE)
        cv.circle(cx, cy, 10, YELLOW)
        cv.circle(x + int(w * 0.19), y + 24, 4, WHITE)
        cv.circle(x + int(w * 0.78), y + 18, 3, WHITE)
    elif name == "mine":
        cv.rect(x, y, w, h, SAND)
        cv.tri(x + 30, y + h - 30, x + w // 2, y + 16, x + w - 30, y + h - 30,
               BROWN)
        cv.rect(x + w // 2 - 16, y + h - 52, 32, 22, BLACK)
        cv.rect(x + 24, y + h - 34, 70, 16, RED)
        cv.rect(x + 100, y + h - 40, 46, 22, RED)
        cv.circle(x + 40, y + h - 14, 7, BLACK)
        cv.circle(x + 76, y + h - 14, 7, BLACK)
        cv.circle(x + 114, y + h - 14, 7, BLACK)
        cv.circle(x + 132, y + h - 14, 7, BLACK)
        cv.circle(x + w - 40, y + 22, 12, YELLOW)
    elif name == "ballot":
        cv.rect(x, y, w, h, GREEN)
        bx = x + int(w * 0.10)
        cv.rect(bx, y + 46, 110, 64, CREAM)
        cv.rect(bx + 30, y + 38, 50, 10, INK)
        dx = x + int(w * 0.62)
        cv.rect(dx, y + 30, 70, 80, YELLOW)
        cv.circle(dx + 35, y + 70, 22, RED)
        cv.rect(dx, y + 30, 70, 10, GREEN)
        cv.rect(dx, y + 100, 70, 10, RED)
        cv.text("49.9%", bx + 12, y + 70, 2, INK)
    elif name == "knesset":
        cv.rect(x, y, w, h, SKY)
        bx = x + int(w * 0.09)
        bw = int(w * 0.82)
        cv.rect(bx, y + 60, bw, 50, CREAM)
        cv.circle(x + w // 2, y + 60, 34, CREAM)
        cv.rect(x + w // 2 - 34, y + 60, 68, 8, INK)
        px = bx + 16
        while px < bx + bw - 10:
            cv.rect(px, y + 66, 8, 44, SLATE)
            px += 34
        cv.circle(x + w - 44, y + 30, 20, WHITE)
        cv.line(x + w - 44, y + 30, x + w - 44, y + 14, INK)
        cv.line(x + w - 44, y + 30, x + w - 30, y + 30, INK)
    elif name == "satellite":
        cv.rect(x, y, w, h, BLACK)
        for fx, fy in ((0.09, 20), (0.28, 44), (0.62, 16), (0.81, 52),
                       (0.47, 30)):
            cv.circle(x + int(w * fx), y + fy, 2, WHITE)
        cv.line(x + 20, y + h - 20, x + w - 30, y + 30, SKYDARK)
        cx = x + w // 2
        cv.rect(cx - 30, y + 44, 60, 24, CREAM)
        cv.rect(cx - 66, y + 50, 34, 12, SKY)
        cv.rect(cx + 32, y + 50, 34, 12, SKY)
        cv.line(cx, y + 68, cx + 60, y + 100, YELLOW)
        cv.circle(cx + 62, y + 102, 5, ORANGE)
    elif name == "shark":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + h - 44, w, 44, SEA)
        fx = x + int(w * 0.40)
        cv.tri(fx, y + h - 44, fx + 30, y + h - 96, fx + 60, y + h - 44,
               SLATE)
        cv.rect(x + int(w * 0.62), y + h - 30, 70, 8, YELLOW)
        for wx in range(x + 10, x + w - 10, 40):
            cv.line(wx, y + h - 30, wx + 18, y + h - 38, WHITE)
        cv.circle(x + int(w * 0.13), y + 26, 14, YELLOW)
    elif name == "flood":
        cv.rect(x, y, w, h, SLATE)
        for rx in range(x + 12, x + w - 8, 26):
            cv.line(rx, y + 8, rx - 6, y + 34, SKY)
        for fx in (0.09, 0.38, 0.66):
            tx = x + int(w * fx)
            cv.tri(tx, y + h - 30, tx + 34, y + 44, tx + 68, y + h - 30,
                   SAND)
        cv.rect(x, y + h - 30, w, 30, SEA)
        for wx in range(x + 8, x + w - 8, 34):
            cv.line(wx, y + h - 18, wx + 14, y + h - 24, WHITE)
    elif name == "ban":
        cv.rect(x, y, w, h, CREAM)
        cv.rect(x + w // 2 - 40, y + 12, 80, h - 24, INK)
        cv.text("16", x + w // 2 - 24, y + h // 2 - 8, 3, WHITE)
        cv.line(x + w // 2 - 34, y + 18, x + w // 2 + 34, y + h - 18, RED)
        cv.line(x + w // 2 + 34, y + 18, x + w // 2 - 34, y + h - 18, RED)
    elif name == "boat":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + h - 40, w, 40, SEA)
        cv.tri(x + 60, y + h - 74, x + 130, y + h - 74, x + 130, y + h - 40,
               BROWN)
        cv.rect(x + 50, y + h - 76, 100, 10, BROWN)
        for wx in range(x + 10, x + w - 10, 36):
            cv.line(wx, y + h - 26, wx + 16, y + h - 32, WHITE)
        cv.circle(x + w - 34, y + 24, 12, YELLOW)
    elif name == "slide":
        cv.rect(x, y, w, h, SKY)
        cv.tri(x, y + h, x + w // 2, y + 10, x + w, y + h, OLIVE)
        cv.tri(x + 30, y + h, x + w // 2 + 20, y + 60, x + w - 20, y + h,
               BROWN)
        for rx in range(x + 10, x + w - 6, 24):
            cv.line(rx, y + 6, rx - 5, y + 28, WHITE)
        cv.circle(x + w - 40, y + h - 24, 6, INK)
        cv.circle(x + w - 60, y + h - 16, 5, INK)
    elif name == "stocks":
        cv.rect(x, y, w, h, CREAM)
        cv.circle(x + 46, y + 46, 30, WHITE)
        cv.circle(x + 46, y + 46, 30, INK, fill=False)
        cv.line(x + 46, y + 46, x + 46, y + 24, INK)
        cv.line(x + 46, y + 46, x + 62, y + 52, INK)
        pts = [(x + int(w * 0.31), y + h - 30),
               (x + int(w * 0.44), y + h - 52),
               (x + int(w * 0.56), y + h - 44),
               (x + int(w * 0.69), y + h - 66),
               (x + int(w * 0.81), y + h - 58),
               (x + int(w * 0.94), y + 22)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], GREEN)
        cv.tri(pts[-1][0] - 8, pts[-1][1] + 8, pts[-1][0] + 8,
               pts[-1][1] + 8, pts[-1][0], pts[-1][1] - 8, GREEN)
    elif name == "podium":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x + int(w * 0.09), y + 70, 90, 40, BROWN)
        cv.rect(x + int(w * 0.59), y + 70, 90, 40, BROWN)
        cx = x + w // 2
        cv.rect(cx - 40, y + 56, 80, 54, INK)
        cv.rect(cx - 40, y + 56, 80, 8, ORANGE)
        cv.rect(cx - 40, y + 82, 80, 8, WHITE)
        cv.rect(cx - 40, y + 102, 80, 8, GREEN)
        cv.line(cx - 10, y + 56, cx - 20, y + 40, BLACK)
        cv.line(cx + 10, y + 56, cx + 20, y + 40, BLACK)
    elif name == "subway":
        cv.rect(x, y, w, h, SLATE)
        cv.circle(x + w // 2, y + h, 90, BLACK)
        cv.rect(x + 60, y + 44, w - 120, 46, YELLOW)
        for wx in range(x + 72, x + w - 72, 34):
            cv.rect(wx, y + 54, 22, 20, SKY)
        cv.rect(x, y + h - 14, w, 14, BROWN)
        cv.line(x + 20, y + h - 7, x + w - 20, y + h - 7, WHITE)

# ---------------------------------------------------------------- layout
MX = 16          # left margin; content runs 16..1008 (992 px wide)
CW = 992


def pill(cv, x, y, key):
    """Status pill: coloured rect with white label; returns width used."""
    label, color = PILL[key]
    w = len(label) * 6 + 10
    cv.rect(x, y, w, 11, color)
    cv.text(label, x + 5, y + 2, 1, WHITE)
    return w


def draw_hero(cv, h, x, y):
    w = 320
    cv.set_clip(x, y, w, 120)
    motif(cv, h["motif"], x, y, w, 120)
    cv.clear_clip()
    banner(cv, x, y + 104, w, h["banner"])
    cv.box(x, y, w, 120, INK)
    cv.text(h["kicker"], x, y + 126, 1, RED)
    yy = y + 138
    for line in wrap(h["head"], 26):
        cv.text(line, x, yy, 2, INK)
        yy += 16
    yy = y + 174
    for line in wrap(h["sum"], 53):
        cv.text(line, x, yy, 1, INK)
        yy += 9
    cv.text(h["src"], x, y + 206, 1, GREY)
    pw = pill(cv, x + w - (len(PILL[h["pill"]][0]) * 6 + 10), y + 204,
              h["pill"])
    return pw


def draw_card(cv, c, x, y):
    w = 192
    cv.set_clip(x, y, w, 62)
    motif(cv, c["motif"], x, y, w, 62)
    cv.clear_clip()
    banner(cv, x, y + 46, w, c["banner"])
    cv.box(x, y, w, 62, INK)
    cv.text(c["region"], x, y + 66, 1, RED)
    yy = y + 78
    for line in wrap(c["head"], 16):
        cv.text(line, x, yy, 2, INK)
        yy += 16
    yy = y + 112
    for line in wrap(c["sum"], 32):
        cv.text(line, x, yy, 1, INK)
        yy += 9
    cv.text(c["src"], x, y + 132, 1, GREY)
    pill(cv, x + w - (len(PILL[c["pill"]][0]) * 6 + 10), y + 130, c["pill"])


def draw_map(cv, x, y):
    # Land grid: 32 cols x 16 rows, cell 9x8 px, origin (x+6, y+16).
    gx, gy = x + 6, y + 16
    for r, row in enumerate(MAP_GRID):
        for col, ch in enumerate(row):
            if ch == "#":
                cv.rect(gx + col * 9, gy + r * 8, 9, 8, SEA)
    for n, px, py in PINS:
        cv.circle(px, py, 7, RED)
        cv.circle(px, py, 7, INK, fill=False)
        label = str(n)
        cv.text(label, px - (3 if len(label) == 1 else 6), py - 3, 1, WHITE)


def build():
    cv = Canvas()

    # Kicker bar
    cv.rect(MX, 10, CW, 22, INK)
    cv.text_centred(
        "THE WORLD IN ONE DAY · 40 STORIES · 7 REGIONS · EVERY ONE DATED "
        "6 DECEMBER 2026", 512, 17, 2, CREAM)

    # Masthead
    cv.text_centred("SUNDAY 6 DECEMBER 2026", 512, 38, 7, INK)
    cv.text_centred("Hamas chief killed · Reko Diq halted · Barrow leads "
                    "Gambia", 512, 96, 2, RED)
    cv.hline(MX, 118, CW, INK)

    # UTC timeline strip (two rows of three events)
    cv.box(MX, 124, CW, 36, INK)
    row1 = "  ·  ".join("%s %s" % (t, s) for t, s in TIMELINE[:3])
    row2 = "  ·  ".join("%s %s" % (t, s) for t, s in TIMELINE[3:])
    cv.text_centred(row1, 512, 130, 1, INK)
    cv.text_centred(row2, 512, 144, 1, INK)

    # KPI strip: 6 numbers
    colw = CW // 6
    for i, (num, lab) in enumerate(KPI):
        cx = MX + i * colw + colw // 2
        cv.text_centred(num, cx, 170, 3, RED)
        cv.text_centred(lab, cx, 194, 1, INK)
        if i:
            cv.vline(MX + i * colw, 168, 34, RULE)
    cv.hline(MX, 206, CW, INK)

    # Heroes
    for i, h in enumerate(HEROES):
        draw_hero(cv, h, MX + i * 336, 212)
    cv.hline(MX, 434, CW, INK)

    # Cards: 2 rows of 5
    for r in range(2):
        for i in range(5):
            c = CARDS[r * 5 + i]
            draw_card(cv, c, MX + i * 200, 442 + r * 150)

    # Map (left) + ALSO list (right)
    cv.text("THE WORLD - STORIES 1-13", MX, 744, 1, INK)
    draw_map(cv, MX, 744)
    cv.text("ALSO TODAY - 14-40", 330, 744, 2, INK)
    # Region legend under the map: two columns (4 + 3 items), 9 px leading.
    # Column width 152 px fits the longest label ("NORTH AMERICA 6", 96 px).
    leg_y = 898
    for i, (name, cnt) in enumerate(REGIONS):
        if i < 4:
            lx, ly = MX, leg_y + i * 9
        else:
            lx, ly = MX + 152, leg_y + (i - 4) * 9
        cv.text("%s %d" % (name, cnt), lx, ly, 1, INK)
    # ALSO columns: left 14-27, right 28-40
    for col, items in ((0, ALSO[:14]), (1, ALSO[14:])):
        ax = 330 + col * 346
        yy = 764
        for n, text, src, p in items:
            line = "%d. %s - %s" % (n, text, src)
            cv.text(line, ax, yy, 1, INK)
            pw = len(PILL[p][0])  # single-letter square
            px = ax + text_w(line, 1) + 4
            cv.rect(px, yy - 1, 9, 9, PILL[p][1])
            cv.text(PILL[p][0][0], px + 2, yy + 1, 1, WHITE)
            yy += 12

    # DATE CHECK box
    cv.box(MX, 936, CW, 36, INK)
    yy = 941
    for line in wrap(DATE_CHECK, 163):
        cv.text(line, MX + 6, yy, 1, INK)
        yy += 9

    # Footer: HOW SURE + DATE NOTE
    cv.text(HOW_SURE, MX, 978, 1, INK)
    yy = 990
    for line in wrap(DATE_NOTE, 163):
        cv.text(line, MX, yy, 1, GREY)
        yy += 9

    return cv


def main(argv):
    if len(argv) > 1:
        out = argv[1]
    else:
        outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
        out = os.path.join(outdir, "entry.png") if outdir else "entry.png"
    cv = build()
    n = write_png(cv, out)
    print("wrote %s (%d bytes)" % (out, n))
    if MISSING:
        print("MISSING CHARS: %s" % sorted(MISSING))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
