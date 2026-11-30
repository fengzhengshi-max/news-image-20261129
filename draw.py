#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news front page (1024x1024 PNG).

One core takeaway: Spain swings right. Everything else supports it:
five supporting stories plus an in-brief column, across Europe, the
Gulf, Ukraine, Gaza, Africa and space. Every fact was checked against
Reuters, Al Jazeera, AFP, EFE or Xinhua reporting of 29 Nov 2026.

Deterministic: fixed palette, fixed fonts, no timestamps, no random
input. Running this twice must produce byte-identical output.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (247, 242, 231)
INK = (25, 25, 25)
RED = (179, 38, 30)
BLUE = (31, 78, 121)
GREY = (90, 86, 78)
LIGHT_LINE = (196, 188, 172)
DARK_BAND = (26, 26, 26)
GOLD = (176, 132, 40)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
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


def draw_text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
def icon_mine(d, cx, cy, r, color):
    """Naval mine: spiky circle over two wave lines."""
    import math
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    for k in range(8):
        a = math.pi * k / 4
        x0 = cx + int((r - 2) * math.cos(a))
        y0 = cy + int((r - 2) * math.sin(a))
        x1 = cx + int((r + 9) * math.cos(a))
        y1 = cy + int((r + 9) * math.sin(a))
        d.line([(x0, y0), (x1, y1)], fill=color, width=4)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=PAPER)


def icon_pause(d, cx, cy, r, color):
    """Ceasefire: two pause bars inside a ring."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
    bw, bh = 9, int(r * 1.1)
    d.rectangle([cx - 15, cy - bh // 2, cx - 15 + bw, cy + bh // 2], fill=color)
    d.rectangle([cx + 15 - bw, cy - bh // 2, cx + 15, cy + bh // 2], fill=color)


def icon_shield(d, cx, cy, r, color):
    """Shield with a check mark."""
    pts = [(cx, cy - r), (cx + r, cy - r + 8), (cx + r, cy + 2),
           (cx, cy + r + 4), (cx - r, cy + 2), (cx - r, cy - r + 8)]
    d.polygon(pts, outline=color, width=4)
    d.line([(cx - 13, cy), (cx - 3, cy + 10), (cx + 15, cy - 12)],
           fill=color, width=5, joint="curve")


def icon_virus(d, cx, cy, r, color):
    """Virus: circle with spikes and inner dots."""
    import math
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    for k in range(10):
        a = math.pi * k / 5
        x0 = cx + int((r - 1) * math.cos(a))
        y0 = cy + int((r - 1) * math.sin(a))
        x1 = cx + int((r + 8) * math.cos(a))
        y1 = cy + int((r + 8) * math.sin(a))
        d.line([(x0, y0), (x1, y1)], fill=color, width=4)
        d.ellipse([x1 - 3, y1 - 3, x1 + 3, y1 + 3], fill=color)
    d.ellipse([cx - 8, cy - 5, cx - 1, cy + 2], fill=PAPER)
    d.ellipse([cx + 2, cy + 3, cx + 9, cy + 10], fill=PAPER)


def icon_rocket(d, cx, cy, r, color):
    """Rocket climbing up-right with a flame."""
    d.polygon([(cx - 4, cy - r - 6), (cx + 12, cy - 2),
               (cx + 4, cy + 12), (cx - 10, cy + 2)], fill=color)
    d.polygon([(cx - 10, cy + 2), (cx - 20, cy + 12), (cx - 4, cy + 10)],
              fill=color)
    d.polygon([(cx + 4, cy + 12), (cx + 14, cy + 22), (cx - 2, cy + 16)],
              fill=color)
    d.polygon([(cx - 6, cy + 14), (cx - 12, cy + 26), (cx + 2, cy + 18)],
              fill=RED)
    d.ellipse([cx - 2, cy - r + 2, cx + 6, cy - r + 10], fill=PAPER)


def icon_ballot(d, cx, cy, r, color):
    """Ballot box with a slip going in."""
    d.rectangle([cx - r, cy - 4, cx + r, cy + r], outline=color, width=4)
    d.line([(cx - r - 4, cy - 4), (cx + r + 4, cy - 4)], fill=color, width=4)
    d.polygon([(cx - 8, cy - 22), (cx + 10, cy - 22),
               (cx + 4, cy - 6), (cx - 2, cy - 6)], fill=RED)
    d.line([(cx - r + 8, cy + 8), (cx - r + 16, cy + 16),
            (cx + r - 6, cy - 6)], fill=color, width=4, joint="curve")


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36                      # side margin
    right = W - mx

    # ---- masthead ------------------------------------------------------
    hline(d, mx, right, 26, fill=RED, width=5)
    mast = font(SERIF_B, 56)
    title = "THE WORLD IN ONE PAGE"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 40), title, font=mast, fill=INK)
    date_f = font(SANS_B, 21)
    d.text((mx, 112), "SUNDAY  ·  29 NOVEMBER 2026", font=date_f, fill=RED)
    tag = "ONE DAY  ·  SIX STORIES"
    d.text((right - d.textlength(tag, font=date_f), 112), tag,
           font=date_f, fill=BLUE)
    hline(d, mx, right, 146, fill=INK, width=2)
    hline(d, mx, right, 150, fill=INK, width=1)

    # ---- lead: Spain ----------------------------------------------------
    y = 168
    kick = font(SANS_B, 21)
    d.text((mx, y), "SPAIN  ·  ELECTION", font=kick, fill=RED)
    icon_ballot(d, right - 34, y + 52, 30, BLUE)
    y += 30
    head = font(SERIF_B, 74)
    d.text((mx, y), "Spain swings right", font=head, fill=INK)
    y += 92
    stand = font(SERIF, 26)
    stand_lines = wrap(
        d,
        "S\u00e1nchez concedes as the PP and far-right Vox win a combined "
        "majority, ending eight years of Socialist rule.",
        stand, right - mx - 110)
    y = draw_text_block(d, mx, y, stand_lines, stand, INK, 34)
    hline(d, mx, right, y + 14, fill=LIGHT_LINE, width=1)

    # ---- numbers strip --------------------------------------------------
    band_y = y + 26
    band_h = 74
    d.rectangle([mx, band_y, right, band_y + band_h], fill=DARK_BAND)
    stats = [
        ("134", "PP SEATS IN SPAIN"),
        ("53", "VOX SEATS, UP FROM 33"),
        ("6,025", "EBOLA DEATHS, DR CONGO"),
        ("3", "TANKERS HIT MINES"),
    ]
    num_f = font(SERIF_B, 34)
    lab_f = font(SANS_B, 14)
    col_w = (right - mx) / 4
    for i, (num, lab) in enumerate(stats):
        cx = mx + col_w * i
        d.text((cx + 16, band_y + 8), num, font=num_f, fill=(255, 255, 255))
        d.text((cx + 16, band_y + 48), lab, font=lab_f, fill=(200, 190, 170))
        if i:
            d.line([(cx, band_y + 10), (cx, band_y + band_h - 10)],
                   fill=(90, 86, 78), width=1)

    # ---- story grid -----------------------------------------------------
    grid_y = band_y + band_h + 22
    grid_bottom = 962
    gap = 16
    cols, rows = 3, 2
    cell_w = (right - mx - gap * (cols - 1)) // cols
    cell_h = (grid_bottom - grid_y - gap * (rows - 1)) // rows

    cells = [
        ("HORMUZ  ·  CONFLICT", "Three tankers hit mines",
         "Iran says three tankers struck mines in the Strait; US forces "
         "sank an Iranian boat laying mines.",
         icon_mine, RED),
        ("UKRAINE  ·  WAR", "Front-line ceasefire offer",
         "Kyiv offers a halt on the contact line \u2014 a \u201cvery big "
         "compromise\u201d \u2014 and no annexation deal.",
         icon_pause, BLUE),
        ("GAZA  ·  MIDDLE EAST", "Israel lets Gaza force in",
         "The cabinet approves a pilot stabilisation force to disarm "
         "Hamas, under the US-backed peace plan.",
         icon_shield, BLUE),
        ("HEALTH  ·  DR CONGO", "Ebola deaths pass 6,000",
         "The toll reaches 6,025 in the worst outbreak on record, with "
         "12,254 cases across eight provinces.",
         icon_virus, RED),
        ("SPACE  ·  CHINA", "Shenzhou-23 heads home",
         "The capsule undocks from China\u2019s space station with three "
         "crew, including a Pakistani astronaut.",
         icon_rocket, BLUE),
        ("IN BRIEF", None,
         "France 40\u201334 South Africa to win the first Nations "
         "Championship.  ·  Pakistan to send troops to help Saudi Arabia "
         "against the Houthis.  ·  Duterte faces the ICC on Monday over "
         "his drug war.",
         None, None),
    ]

    kick_f = font(SANS_B, 16)
    head_f = font(SERIF_B, 25)
    sum_f = font(SANS, 17)

    for idx, (kicker, headline, summary, icon, color) in enumerate(cells):
        cx0 = mx + (idx % cols) * (cell_w + gap)
        cy0 = grid_y + (idx // cols) * (cell_h + gap)
        d.rectangle([cx0, cy0, cx0 + cell_w, cy0 + cell_h],
                    outline=LIGHT_LINE, width=1)
        px, py = cx0 + 14, cy0 + 14
        if icon is not None:
            # Icon occupies its own 44px row; kicker sits to its right,
            # headline starts below so nothing ever overlaps.
            icon(d, px + 18, py + 18, 15, color)
            tx, ty = px + 46, py + 10
        else:
            tx, ty = px, py + 10
        d.text((tx, ty), kicker, font=kick_f, fill=RED)
        ty = py + 52
        if headline is not None:
            hlines = wrap(d, headline, head_f, cell_w - 28)
            ty = draw_text_block(d, px, ty, hlines, head_f, INK, 30)
            ty += 6
        else:
            ty += 2
        slines = wrap(d, summary, sum_f, cell_w - 28)
        draw_text_block(d, px, ty, slines, sum_f, (52, 52, 52), 23)

    # ---- footer ---------------------------------------------------------
    fy = 978
    foot = font(SANS, 15)
    line1 = "All events of Sunday 29 November 2026"
    tw = d.textlength(line1, font=foot)
    d.text(((W - tw) / 2, fy), line1, font=foot, fill=GREY)
    line2 = "Sources: Reuters  ·  Al Jazeera  ·  AFP  ·  EFE  ·  Xinhua"
    tw = d.textlength(line2, font=foot)
    d.text(((W - tw) / 2, fy + 20), line2, font=foot, fill=GREY)

    img.save(OUT, format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    build()
