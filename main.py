#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Saturday 5 December 2026.

A make.fun news-image entry. Pure Python 3.13 standard library only:
draws a newspaper front page with 50+ real stories from 5 December 2026
and writes it as a deterministic PNG to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png). No network at run time.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (178, 34, 34)
NAVY = (30, 58, 95)
GREY = (96, 92, 84)
SKY = (176, 208, 224)
SEA = (46, 92, 128)
SUN = (232, 196, 90)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 pixel font, authored here. Each glyph is 7 rows of 5 cells.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", "  #  "),
    ",": ("     ", "     ", "     ", "     ", "     ", "  #  ", " #   "),
    ":": ("     ", "  #  ", "     ", "     ", "     ", "  #  ", "     "),
    ";": ("     ", "  #  ", "     ", "     ", "     ", "  #  ", " #   "),
    "'": ("  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    "/": ("    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
}


def glyph_rows(ch):
    return FONT.get(ch, FONT[" "])


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def fill_triangle(self, a, b, c, color):
        xs = [a[0], b[0], c[0]]
        ys = [a[1], b[1], c[1]]
        x0, x1 = max(0, min(xs)), min(self.w - 1, max(xs))
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))

        def edge(p, q, x, y):
            return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])

        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                d1 = edge(a, b, xx, yy)
                d2 = edge(b, c, xx, yy)
                d3 = edge(c, a, xx, yy)
                if (d1 >= 0 and d2 >= 0 and d3 >= 0) or \
                   (d1 <= 0 and d2 <= 0 and d3 <= 0):
                    self.set(xx, yy, color)

    # -- text -----------------------------------------------------------
    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text(self, s, x, y, scale, color):
        s = s.upper()  # the 5x7 font carries capitals only
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for ry, row in enumerate(rows):
                for rx, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + rx * scale, y + ry * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, s, y, scale, color, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = self.text_w(s, scale)
        self.text(s, x0 + (x1 - x0 - w) // 2, y, scale, color)

    def wrap(self, s, max_chars):
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            elif cur:
                cur = cur + " " + wd
            else:
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- png
def write_png(path, px, w, h):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += px[y * w * 3:(y + 1) * w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- content
LEAD_HEADLINE = ["F-16 DOWN NEAR", "STRAIT OF HORMUZ", "PILOT RESCUED"]
LEAD_DECK = (
    "A U.S. FIGHTER JET WENT DOWN NEAR THE STRAIT OF HORMUZ ON FRIDAY "
    "AND ITS PILOT WAS RESCUED BY A DRONE BOAT. PRESIDENT TRUMP SAID THE "
    "PILOT IS IN GREAT SHAPE, BUT THAT NOBODY KNOWS EXACTLY WHAT "
    "HAPPENED TO THE PLANE. A U.S. OFFICIAL SAID THE JET WAS LIKELY "
    "SHOT DOWN BY A SURFACE-TO-AIR MISSILE."
)

FEATURES = [
    ("U.S.", "BOLTON JAILED", "FOR 6 MONTHS",
     "Ex-Trump adviser sentenced for keeping classified files. Fined $2.25M."),
    ("INDONESIA", "PAPUA UNREST", "KILLS 64",
     "Two days of riots leave 64 dead and thousands displaced, police say."),
    ("TECH", "HUANG GRILLED", "ON CHINA CHIPS",
     "Nvidia chief pressed in the Senate over smuggled chips; 'willful blindness' charge."),
    ("CHINA", "TUNNEL FIRE", "KILLS 26",
     "Blaze in a traffic tunnel in China kills 26, state media report."),
    ("VENEZUELA", "GONZALEZ BACK", "FROM EXILE",
     "Opposition leader returns after two years in Spain; crowds greet him in Caracas."),
    ("HONG KONG", "CHOI MURDER:", "THREE GUILTY",
     "Jury convicts ex-husband and two relatives; judge calls killing 'butchery'."),
]

# Briefs: (section, headline). One line each, all real stories reported
# on Saturday 5 December 2026.
BRIEFS = [
    ("WORLD", "UK, FRANCE CALL KREMLIN TAPE A FAKE"),
    ("WORLD", "KYIV HIT: 2 DEAD, 17 HURT IN STRIKES"),
    ("WORLD", "SAROV BLAST KILLS 5 AT NUCLEAR SITE"),
    ("WORLD", "CUBA DENOUNCES LEAFLET DROP OVER HAVANA"),
    ("WORLD", "HOSTAGES SEIZED AT BARRICK MINE"),
    ("WORLD", "ICC HEARS DUTERTE DEATH-SQUAD TESTIMONY"),
    ("WORLD", "TUNISIA BOAT SINKS: 23 MIGRANTS DEAD"),
    ("WORLD", "ETHIOPIA BACKS PRESIDENTIAL SYSTEM"),
    ("WORLD", "GERMANY SUMMONS RUSSIAN AMBASSADOR"),
    ("WORLD", "TAYBEH LIGHTS TREE AFTER CHURCH ARSON"),
    ("WORLD", "ISRAEL KILLS SIX GUNMEN IN SOUTH SYRIA"),
    ("WORLD", "ARGENTINA CHEMICAL PLANT FIRE RAGES"),
    ("U.S.", "TRUMP SEEKS $1.5TN DEFENCE BUDGET"),
    ("U.S.", "F-16 PILOT 'IN GREAT SHAPE', TRUMP SAYS"),
    ("U.S.", "IRAN READY FOR DIALOGUE WITH U.S."),
    ("U.S.", "U.S. DESTROYS SECOND IRANIAN SEA DRONE"),
    ("U.S.", "COURT CLEARS FORT HOOD EXECUTION"),
    ("U.S.", "JUDGE BLOCKS REFUGEE DETENTION POLICY"),
    ("U.S.", "TRUMP PARDONS BILLIE HOLIDAY"),
    ("U.S.", "PUTIN TO SKIP G20 SUMMIT IN FLORIDA"),
    ("U.S.", "U.S. TROOPS FACE NEW RULES IN JAPAN"),
    ("U.S.", "TRUMP NAMES ACTING FDA CHIEF"),
    ("BUSINESS & TECH", "TSMC ADDS $10BN TO ARIZONA PLANT"),
    ("BUSINESS & TECH", "TESLA FSD LAUNCHES IN CHINA"),
    ("BUSINESS & TECH", "BITCOIN SLIPS BELOW $50,000"),
    ("BUSINESS & TECH", "U.S. STOCKS FALL AS TECH SELLS OFF"),
    ("BUSINESS & TECH", "OPENAI REVENUE GROWTH STALLS"),
    ("BUSINESS & TECH", "CLOUDFLARE SPEEDS POST-QUANTUM MOVE"),
    ("BUSINESS & TECH", "WHITE HOUSE SETS AI SAFETY DEADLINES"),
    ("BUSINESS & TECH", "MINIMAX UNVEILS M4 ON HUAWEI CHIPS"),
    ("BUSINESS & TECH", "INDIA CENTRAL BANK LIFTS RATE TO 6%"),
    ("BUSINESS & TECH", "KING CHARLES SETS OUT AI PRINCIPLES"),
    ("BUSINESS & TECH", "CHINA-LINKED HACK HIT CIA, FBI SYSTEMS"),
    ("BUSINESS & TECH", "SPICEJET SEEKS PAUSE ON FLIGHTS"),
    ("SPORT & CULTURE", "GUKESH DRAWS GAME 9, TRAILS 5.5-3.5"),
    ("SPORT & CULTURE", "PRETORIUS, 20, MAKES CRICKET HISTORY"),
    ("SPORT & CULTURE", "INDIA BEAT NEPAL BY 10 WICKETS"),
    ("SPORT & CULTURE", "TROTT TO COACH BANGLADESH"),
    ("SPORT & CULTURE", "FABREGAS JOINS HALL OF FAME"),
    ("SPORT & CULTURE", "PALLISTER'S TREBLE IN BEIJING"),
    ("SPORT & CULTURE", "EHIOGHAE, 15, SETS U-20 200M MARK"),
    ("SPORT & CULTURE", "BAYERN 1-0 PADERBORN; PSG WIN 2-0"),
    ("SPORT & CULTURE", "DRAKE ANNOUNCES FORTNITE CONCERT"),
    ("SPORT & CULTURE", "THE ODYSSEY LEADS CRITICS CHOICE NODS"),
]


# ---------------------------------------------------------------- drawing
def draw_masthead(c):
    c.hline(24, 8, W - 48, INK, 3)
    c.text_center("THE WORLD TODAY", 16, 7, INK)
    c.text_center("SATURDAY, 5 DECEMBER 2026", 74, 3, RED)
    c.text_center("THE DAY IN FULL - WORLD - POLITICS - BUSINESS - TECH - SPORT - CULTURE",
                  96, 1, GREY)
    c.hline(24, 110, W - 48, INK, 4)


def draw_lead(c):
    x0, y0 = 24, 124
    c.text("LEAD - MIDDLE EAST", x0, y0, 1, RED)
    y = y0 + 16
    for line in LEAD_HEADLINE:
        c.text(line, x0, y, 4, INK)
        y += 30
    y += 6
    for line in c.wrap(LEAD_DECK, 56):
        c.text(line, x0, y, 2, INK)
        y += 17
    # illustration: jet over the strait, right panel
    ix0, iy0, iw, ih = 716, 124, 284, 176
    c.rect(ix0, iy0, iw, ih, SKY)
    c.fill_circle(ix0 + 232, iy0 + 34, 20, SUN)
    c.rect(ix0, iy0 + 116, iw, ih - 116, SEA)
    for wy in (iy0 + 128, iy0 + 148, iy0 + 168):
        for wx in range(ix0 + 8, ix0 + iw - 8, 26):
            c.hline(wx, wy, 16, WHITE, 2)
    # jet silhouette, nose to the right
    jet = (52, 58, 64)
    c.fill_triangle((ix0 + 30, iy0 + 62), (ix0 + 210, iy0 + 44),
                    (ix0 + 40, iy0 + 84), jet)
    c.fill_triangle((ix0 + 120, iy0 + 66), (ix0 + 150, iy0 + 18),
                    (ix0 + 168, iy0 + 62), jet)
    c.fill_triangle((ix0 + 60, iy0 + 60), (ix0 + 78, iy0 + 30),
                    (ix0 + 92, iy0 + 60), jet)
    # rescue boat
    c.rect(ix0 + 196, iy0 + 140, 62, 10, INK)
    c.vline(ix0 + 226, iy0 + 122, 20, INK, 2)
    c.fill_triangle((ix0 + 228, iy0 + 122), (ix0 + 228, iy0 + 138),
                    (ix0 + 248, iy0 + 138), RED)
    c.text("STRAIT OF HORMUZ", ix0 + 10, iy0 + 156, 1, WHITE)
    c.rect(ix0, iy0, iw, 2, INK)
    c.rect(ix0, iy0 + ih - 2, iw, 2, INK)
    c.rect(ix0, iy0, 2, ih, INK)
    c.rect(ix0 + iw - 2, iy0, 2, ih, INK)


def draw_features(c):
    y0 = 322
    cw, ch = 322, 88
    gap = 8
    for i, (kick, h1, h2, summ) in enumerate(FEATURES):
        col = i % 3
        row = i // 3
        x = 24 + col * (cw + gap)
        y = y0 + row * (ch + gap)
        c.rect(x, y, cw, 2, RED)
        c.text(kick, x + 4, y + 8, 1, RED)
        c.text(h1, x + 4, y + 22, 2, INK)
        c.text(h2, x + 4, y + 38, 2, INK)
        for j, line in enumerate(c.wrap(summ, 49)):
            c.text(line, x + 4, y + 58 + j * 10, 1, INK)


def draw_briefs(c):
    y0 = 530
    c.text("THE DAY IN BRIEF", 24, 508, 2, NAVY)
    c.hline(24, 528, W - 48, NAVY, 2)
    cols = [("WORLD", []), ("U.S.", []), ("BUSINESS & TECH", []),
            ("SPORT & CULTURE", [])]
    for section, head in BRIEFS:
        for name, lst in cols:
            if name == section:
                lst.append(head)
    x_cols = [24, 524]
    for ci in range(2):
        x = x_cols[ci]
        y = y0
        for name, lst in cols[ci * 2:ci * 2 + 2]:
            c.text(name, x, y, 1, RED)
            y += 13
            for head in lst:
                c.text("- " + head, x, y, 2, INK)
                y += 18
            y += 8


def draw_footer(c):
    c.hline(24, 982, W - 48, INK, 2)
    c.text("MARKETS: U.S. STOCKS FALL AS TECH SELLS OFF - NASDAQ UP ON THE WEEK - "
           "BITCOIN BELOW $50,000", 24, 992, 1, GREY)
    c.text("WORLD SOIL DAY - 5 DECEMBER 2026 - THE WORLD TODAY - ONE DAY, EVERY STORY",
           24, 1004, 1, GREY)


def draw_page(c):
    draw_masthead(c)
    draw_lead(c)
    draw_features(c)
    draw_briefs(c)
    draw_footer(c)


def story_count():
    return 1 + len(FEATURES) + len(BRIEFS)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    c = Canvas(W, H, PAPER)
    draw_page(c)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, c.px, W, H)
    print("wrote %s (%d bytes, %dx%d, %d stories)"
          % (path, size, W, H, story_count()))


if __name__ == "__main__":
    main()
