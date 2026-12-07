#!/usr/bin/env python3
"""Draw a one-page newspaper front page for Monday 7 December 2026.

Renders entry.png (1024x1024) next to this script. Fully deterministic:
no clocks and no unseeded randomness; the star field comes from a fixed
linear congruential generator written out below.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 16
CONTENT_W = W - 2 * MARGIN

CREAM = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 48, 77)
TEAL = (14, 124, 123)
RED = (192, 57, 43)
GOLD = (201, 148, 42)
CARD = (255, 255, 252)
BORDER = (214, 207, 188)
MUTED = (96, 96, 96)
SEAT_OFF = (198, 204, 214)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_B = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured in pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text_block(draw, x, y, text, fnt, max_w, line_h, fill=INK):
    lines = wrap(draw, text, fnt, max_w)
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=fnt, fill=fill)
    return y + len(lines) * line_h


def centered(draw, cx, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def card(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=CARD,
                           outline=BORDER, width=2)


def panel(draw, x, y, w, h, fill):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=fill)


# ---------------------------------------------------------------- illustrations

def ill_parliament(draw, x, y, w, h):
    """Semicircle of 120 Knesset seats; the leading bloc's 47 in teal."""
    panel(draw, x, y, w, h, (224, 233, 243))
    cx = x + w / 2
    cy = y + h - 62
    arcs = [(34, 14), (58, 20), (82, 25), (106, 29), (128, 32)]
    seat = 0
    for radius, count in arcs:
        for i in range(count):
            ang = math.pi - (i + 0.5) * math.pi / count
            px = cx + radius * math.cos(ang)
            py = cy - radius * math.sin(ang) * 0.82
            colour = TEAL if seat < 47 else SEAT_OFF
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=colour)
            seat += 1
    draw.rectangle([cx - 16, cy - 4, cx + 16, cy + 10], fill=NAVY)
    draw.rectangle([cx - 22, cy + 10, cx + 22, cy + 15], fill=NAVY)
    draw.text((x + 14, y + h - 54), "47", font=font(SANS_B, 40), fill=TEAL)
    small = font(SANS_B, 17)
    draw.text((x + 78, y + h - 46), "of 120 seats", font=small, fill=NAVY)
    draw.text((x + 78, y + h - 26), "61 = majority", font=small, fill=MUTED)


def ill_gambia(draw, x, y, w, h):
    """Vote bars for the top two, a marble drum, and the count totals."""
    panel(draw, x, y, w, h, (232, 241, 229))
    lab = font(SANS_B, 17)
    bx = x + 12
    max_bar = 104
    rows = [("Barrow", 309774, "39.25%", TEAL), ("Darboe", 272222, "34.50%", GOLD)]
    ry = y + 12
    for name, votes, pct, colour in rows:
        draw.text((bx, ry), name, font=lab, fill=INK)
        bw = max_bar * votes / 309774
        draw.rounded_rectangle([bx, ry + 22, bx + bw, ry + 38], radius=3, fill=colour)
        draw.text((bx + bw + 6, ry + 20), pct, font=lab, fill=INK)
        ry += 48
    cap = font(SANS_B, 16)
    draw.text((bx, y + h - 38), "789,161 valid votes", font=cap, fill=NAVY)
    draw.text((bx, y + h - 20), "1,146,474 registered", font=cap, fill=MUTED)
    # marble drum, right side
    dx, dy = x + w - 46, y + 58
    draw.rounded_rectangle([dx - 27, dy - 36, dx + 27, dy + 36], radius=8,
                           fill=(240, 244, 238), outline=NAVY, width=3)
    draw.rectangle([dx - 12, dy - 43, dx + 12, dy - 35], fill=NAVY)
    marbles = [(-14, 20, TEAL), (0, 24, GOLD), (14, 18, RED), (-6, 9, GOLD),
               (8, 7, TEAL), (-14, -1, RED), (2, -3, TEAL)]
    for mx, my, colour in marbles:
        draw.ellipse([dx + mx - 6, dy + my - 6, dx + mx + 6, dy + my + 6], fill=colour)


def ill_f1(draw, x, y, w, h):
    panel(draw, x, y, w, h, (246, 231, 224))
    gy = y + h - 34
    draw.line([x + 8, gy + 16, x + w - 8, gy + 16], fill=MUTED, width=3)
    draw.polygon([(x + 10, gy), (x + 30, gy - 14), (x + 56, gy - 16),
                  (x + 68, gy - 28), (x + 84, gy - 28), (x + 94, gy - 14),
                  (x + 112, gy - 9), (x + 114, gy)], fill=RED)
    draw.polygon([(x + 64, gy - 28), (x + 73, gy - 40), (x + 87, gy - 40),
                  (x + 89, gy - 28)], fill=NAVY)
    draw.rectangle([x + 12, gy - 30, x + 23, gy - 14], fill=NAVY)
    draw.rectangle([x + 104, gy - 7, x + 116, gy], fill=NAVY)
    for wx in (x + 33, x + 94):
        draw.ellipse([wx - 12, gy - 7, wx + 12, gy + 17], fill=(30, 30, 30))
        draw.ellipse([wx - 4, gy + 1, wx + 4, gy + 9], fill=(170, 170, 170))
    fx, fy = x + w - 36, y + 10
    draw.line([fx, fy, fx, fy + 36], fill=INK, width=3)
    sq = 7
    for r in range(3):
        for c in range(4):
            colour = INK if (r + c) % 2 == 0 else (255, 255, 255)
            draw.rectangle([fx + 2 + c * sq, fy + r * sq,
                            fx + 2 + (c + 1) * sq, fy + (r + 1) * sq], fill=colour)


def ill_tanker(draw, x, y, w, h):
    panel(draw, x, y, w, h, (224, 238, 248))
    draw.ellipse([x + w - 40, y + 10, x + w - 12, y + 38], fill=(240, 170, 60))
    wy = y + h - 38
    draw.polygon([(x + 10, wy), (x + 114, wy), (x + 102, wy + 17), (x + 22, wy + 17)],
                 fill=NAVY)
    draw.rectangle([x + 92, wy - 22, x + 110, wy], fill=(245, 245, 245), outline=NAVY)
    draw.rectangle([x + 96, wy - 18, x + 106, wy - 11], fill=NAVY)
    for i, colour in enumerate([(200, 90, 60), (70, 140, 170), (220, 170, 70)]):
        draw.rectangle([x + 16 + i * 23, wy - 13, x + 37 + i * 23, wy], fill=colour)
    for row in range(2):
        pts = []
        for px in range(x + 6, x + w - 6, 4):
            pts.append((px, wy + 22 + row * 8 + 3 * math.sin((px - x) / 9.0 + row)))
        draw.line(pts, fill=TEAL, width=3)


def ill_jobs(draw, x, y, w, h):
    panel(draw, x, y, w, h, (241, 238, 226))
    draw.text((x + 12, y + 10), "4.0%", font=font(SANS_B, 30), fill=NAVY)
    draw.text((x + 14, y + 42), "jobless rate", font=font(SANS_B, 15), fill=MUTED)
    axis_y = y + h - 34
    draw.line([x + 10, axis_y, x + w - 10, axis_y], fill=INK, width=3)
    draw.rectangle([x + 24, axis_y - 40, x + 50, axis_y], fill=(160, 165, 175))
    draw.rectangle([x + 68, axis_y, x + 94, axis_y + 7], fill=RED)
    small = font(SANS_B, 15)
    draw.text((x + 54, axis_y - 40), "+90k", font=small, fill=MUTED)
    draw.text((x + 70, axis_y + 11), "-6k", font=small, fill=RED)


def ill_london(draw, x, y, w, h):
    panel(draw, x, y, w, h, (230, 236, 248))
    gy = y + h - 14
    for bx, bh, bw in [(8, 46, 18), (30, 64, 16), (96, 54, 18)]:
        draw.rectangle([x + bx, gy - bh, x + bx + bw, gy], fill=NAVY)
    draw.pieslice([x + 52, gy - 70, x + 80, gy - 42], start=180, end=360, fill=TEAL)
    draw.rectangle([x + 54, gy - 50, x + 78, gy], fill=TEAL)
    draw.line([x + 66, gy - 70, x + 66, gy - 79], fill=TEAL, width=3)
    fx = x + 88
    draw.line([fx, y + 12, fx, y + 54], fill=INK, width=3)
    draw.rectangle([fx + 2, y + 12, fx + 30, y + 25], fill=(45, 110, 190))
    draw.rectangle([fx + 2, y + 25, fx + 30, y + 38], fill=(240, 200, 60))


def ill_phone(draw, x, y, w, h):
    panel(draw, x, y, w, h, (243, 233, 241))
    px, py, pw, ph = x + 38, y + 14, 50, 102
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=9, fill=(35, 35, 40))
    draw.rounded_rectangle([px + 5, py + 10, px + pw - 5, py + ph - 14], radius=5,
                           fill=(225, 235, 245))
    draw.ellipse([px + pw / 2 - 3, py + ph - 10, px + pw / 2 + 3, py + ph - 4],
                 fill=(150, 150, 150))
    num = font(SANS_B, 30)
    tw = draw.textlength("16", font=num)
    draw.text((px + pw / 2 - tw / 2, py + 32), "16", font=num, fill=NAVY)
    cx, cy, r = px + pw / 2, py + 48, 31
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=6)
    draw.line([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              fill=RED, width=6)


def ill_gaia(draw, x, y, w, h):
    panel(draw, x, y, w, h, (16, 24, 48))
    state = 123456789

    def rnd(mod):
        nonlocal state
        state = (1103515245 * state + 12345) % (2 ** 31)
        return state % mod

    for _ in range(80):
        sx = x + 6 + rnd(w - 12)
        sy = y + 6 + rnd(h - 12)
        r = 1 + rnd(2)
        colour = (255, 240, 200) if rnd(4) == 0 else (220, 230, 255)
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=colour)
    cx, cy = x + 46, y + 56
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = 28 if i % 2 == 0 else 9
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=(255, 214, 110))
    sx, sy = x + w - 36, y + h - 44
    draw.rectangle([sx - 8, sy - 6, sx + 8, sy + 6], fill=(200, 205, 215))
    draw.rectangle([sx - 27, sy - 4, sx - 10, sy + 4], fill=(90, 130, 200))
    draw.rectangle([sx + 10, sy - 4, sx + 27, sy + 4], fill=(90, 130, 200))


# ---------------------------------------------------------------- stories

def story_text(draw, x, y, w, headline, h_size, body, source, accent,
               body_lh=22):
    """Headline, body copy and source line in a card's text column."""
    hf = font(SERIF_B, h_size)
    bf = font(SANS, 20)
    sf = font(SANS_B, 17)
    draw.rectangle([x, y + 2, x + 5, y + h_size + 4], fill=accent)
    tx = x + 14
    ty = text_block(draw, tx, y, headline, hf, w - 14, int(h_size * 1.14))
    ty = text_block(draw, tx, ty + 4, body, bf, w - 14, body_lh)
    draw.text((tx, ty + 5), source, font=sf, fill=accent)
    return ty + 5 + 21


def main():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)

    # ---- masthead
    draw.rectangle([MARGIN, 10, W - MARGIN, 15], fill=NAVY)
    centered(draw, W / 2, 20, "The Monday Brief", font(SERIF_B, 40), NAVY)
    centered(draw, W / 2, 66, "MONDAY 7 DECEMBER 2026", font(SANS_B, 25), RED)
    draw.rectangle([MARGIN, 100, W - MARGIN, 103], fill=NAVY)
    draw.rectangle([MARGIN, 106, W - MARGIN, 108], fill=GOLD)

    # ---- lead: Israel / Eisenkot
    ly = 116
    lh = 196
    card(draw, MARGIN, ly, CONTENT_W, lh)
    ill_parliament(draw, MARGIN + 10, ly + 10, 284, lh - 20)
    story_text(
        draw, MARGIN + 306, ly + 14, CONTENT_W - 322,
        "Eisenkot Forms a Government", 44,
        "Gadi Eisenkot told President Isaac Herzog late Sunday he had formed a "
        "government, hours before the midnight deadline. A Knesset confidence "
        "vote is due within seven days, possibly Wednesday; his bloc holds 47 "
        "of 120 seats and needs only a plurality, not 61. He would succeed "
        "Benjamin Netanyahu as Israel's 15th prime minister.",
        "Le Monde / AP · 7 Dec 2026", TEAL, body_lh=21)

    # ---- second story: Gambia final result
    gy = ly + lh + 8
    gh = 160
    card(draw, MARGIN, gy, CONTENT_W, gh)
    ill_gambia(draw, MARGIN + 10, gy + 10, 300, gh - 20)
    story_text(
        draw, MARGIN + 322, gy + 12, CONTENT_W - 338,
        "Barrow Wins a Third Term in Gambia", 31,
        "Barrow won 309,774 votes (39.25%) to Darboe's 272,222 (34.50%); "
        "Bensouda took 104,499 (13.24%), Gibba 89,594 (11.35%). Turnout was "
        "68.8%; Darboe and Bensouda conceded as voters cast marbles into "
        "candidate drums.",
        "IEC via Reuters / BBC · 7 Dec 2026", TEAL, body_lh=21)

    # ---- supporting grid, two columns by three rows
    grid_y = gy + gh + 8
    col_w = (CONTENT_W - 10) // 2
    row_h = 150
    stories = [
        (ill_f1, "Norris Dropped to Fifth",
         "Verstappen passed Piastri on lap 57, 1.672s clear; champion "
         "Antonelli 3rd. A 5s penalty: Norris 5th, Red Bull 3rd, 485–484.",
         "FIA via PlanetF1/Crash.net · 7 Dec 2026", RED),
        (ill_tanker, "Oil Jumps on Tanker Attacks",
         "Brent +1.55% to $93.05, WTI +1.53% to $84.42 after 5–6 tanker "
         "attacks off the UAE. Hormuz flow: 53% of pre-war level (Kpler).",
         "Reuters / WSJ · 7 Dec 2026", NAVY),
        (ill_jobs, "Weak Jobs Open Fed Week",
         "November payrolls fell 6,000 versus +90,000 expected; jobless rate "
         "4.0%. Fed decides Wednesday; Nvidia fell 7.8% Friday.",
         "BLS via Reuters/ING · 7 Dec 2026", GOLD),
        (ill_london, "Zelensky in London Monday",
         "Zelensky reached London Monday to meet PM Andy Burnham at a Crimea "
         "summit. Russian strikes on Kryvyi Rih killed 1, wounded 6.",
         "Reuters / RFE-RL · 7 Dec 2026", TEAL),
        (ill_phone, "Meta Deletes 1.54M Accounts",
         "Meta deleted 1,536,000 under-16 accounts in year one — 1,059,000 "
         "Instagram, 477,000 Facebook. Most teens still log on.",
         "Reuters · 7 Dec 2026", RED),
        (ill_gaia, "Gaia Opens 2 Billion Stars",
         "ESA released half of Gaia's 11-year dataset: about 2 billion stars, "
         "the largest share of its catalogue ever made public.",
         "ESA · 6 Dec 2026", NAVY),
    ]
    for idx, (illus, headline, body, source, accent) in enumerate(stories):
        cx = MARGIN + (idx % 2) * (col_w + 10)
        cy = grid_y + (idx // 2) * (row_h + 8)
        card(draw, cx, cy, col_w, row_h)
        illus(draw, cx + 8, cy + 8, 126, row_h - 16)
        story_text(draw, cx + 144, cy + 10, col_w - 156, headline, 25, body,
                   source, accent, body_lh=21)

    # ---- background strip
    by = grid_y + 3 * row_h + 2 * 8 + 8
    bh = 40
    draw.rounded_rectangle([MARGIN, by, W - MARGIN, by + bh], radius=8,
                           fill=(240, 236, 224), outline=BORDER, width=2)
    lab = font(SANS_B, 16)
    draw.text((MARGIN + 12, by + 5), "BACK-", font=lab, fill=RED)
    draw.text((MARGIN + 12, by + 22), "GROUND", font=lab, fill=RED)
    bf = font(SANS, 17)
    col_x = MARGIN + 100
    col_w2 = (CONTENT_W - 100 - 24) // 2
    text_block(draw, col_x, by + 4,
               "Reko Diq: 2,000kg bomb at Pakistan mine; 24+ hostages, 1,000+ "
               "freed, 9 dead. Reuters/AP · 6 Dec 2026",
               bf, col_w2, 19)
    text_block(draw, col_x + col_w2 + 24, by + 4,
               "Texas: Nidal Hasan executed by firing squad — first US "
               "military execution since 1961. AP · 5 Dec 2026",
               bf, col_w2, 19)

    # ---- footer
    centered(draw, W / 2, by + bh + 4,
             "World · Markets · Sport · Science — sources printed with each story · "
             "illustrations drawn in code, no photographs",
             font(SANS, 14), MUTED)

    img.save(OUT, format="PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
