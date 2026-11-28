#!/usr/bin/env python3
"""Draw the front page for 27 November 2026 as a 1024x1024 PNG.

Newspaper-style front page: masthead, one lead story, two more stories
and a short ALSO strip. Deterministic: same input bytes every run.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 244, 232)
INK = (17, 17, 17)
RED = (166, 25, 46)
BLUE = (0, 51, 153)
GOLD = (255, 204, 0)
GREY = (90, 86, 76)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def star(draw, cx, cy, r_outer, r_inner, fill):
    """Five-pointed star centred on (cx, cy)."""
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # side margin
    right = W - mx

    # ---- Masthead ----
    f_mast = font(SERIF, 62)
    title = "THE WORLD IN ONE IMAGE"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 26), title, font=f_mast, fill=INK)
    d.line([(mx, 104), (right, 104)], fill=INK, width=3)
    f_date = font(SANS_BOLD, 26)
    date = "FRIDAY, 27 NOVEMBER 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 116), date, font=f_date, fill=INK)
    d.line([(mx, 156), (right, 156)], fill=INK, width=3)

    # ---- Lead: EU summit ----
    f_kick = font(SANS_BOLD, 20)
    f_head = font(SERIF, 47)
    f_deck = font(SANS, 21)
    y = 172
    d.text((mx, y), "EUROPE  ·  BRUSSELS", font=f_kick, fill=RED)
    y += 30
    head = wrap(d, "EU SUMMIT FAILS ON UKRAINE CASH", f_head, 620)
    y = draw_lines(d, head, mx, y, f_head, INK, 54)
    y += 8
    deck = wrap(
        d,
        "After more than 12 hours of talks, EU leaders leave the bloc's "
        "2028-2034 budget and a \u20ac45bn loan for Ukraine undecided until "
        "December. Twenty-four states backed the loan; the deal is not done. (AP)",
        f_deck, 600,
    )
    draw_lines(d, deck, mx, y, f_deck, INK, 28)

    # EU panel: blue, circle of twelve gold stars, big figure.
    px0, py0, px1, py1 = 672, 212, right, 468
    d.rounded_rectangle([px0, py0, px1, py1], radius=10, fill=BLUE)
    cx, cy = (px0 + px1) // 2, py0 + 62
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        star(d, cx + 44 * math.cos(a), cy + 44 * math.sin(a), 9, 4, GOLD)
    f_fig = font(SANS_BOLD, 56)
    fig = "\u20ac45bn"
    fw = d.textlength(fig, font=f_fig)
    d.text(((px0 + px1 - fw) / 2, py0 + 128), fig, font=f_fig, fill=(255, 255, 255))
    f_cap = font(SANS_BOLD, 17)
    cap = "UKRAINE LOAN UNDECIDED"
    cw = d.textlength(cap, font=f_cap)
    d.text(((px0 + px1 - cw) / 2, py0 + 200), cap, font=f_cap, fill=(255, 255, 255))

    # ---- Rule ----
    d.line([(mx, 492), (right, 492)], fill=INK, width=2)

    # ---- Story 2: Gulf ----
    f_head2 = font(SERIF, 37)
    f_deck2 = font(SANS, 20)
    y = 508
    d.text((mx, y), "MIDDLE EAST  ·  THE GULF", font=f_kick, fill=RED)
    y += 30
    head2 = wrap(d, "US DISABLES SHIP IN IRAN BLOCKADE", f_head2, right - mx)
    y = draw_lines(d, head2, mx, y, f_head2, INK, 44)
    y += 6
    deck2 = wrap(
        d,
        "As Houthi attacks widen across the Gulf, Pakistan and Turkey pledge "
        "to defend Saudi Arabia under the new Mecca defence pact after talks "
        "in Islamabad on Friday. (AP)",
        f_deck2, right - mx,
    )
    draw_lines(d, deck2, mx, y, f_deck2, INK, 27)

    d.line([(mx, 678), (right, 678)], fill=INK, width=2)

    # ---- Story 3: New Zealand ----
    y = 694
    d.text((mx, y), "ASIA-PACIFIC  ·  WELLINGTON", font=f_kick, fill=RED)
    y += 30
    head3 = wrap(d, "NEW ZEALAND VOTE DEADLOCKED", f_head2, right - mx)
    y = draw_lines(d, head3, mx, y, f_head2, INK, 44)
    y += 6
    deck3 = wrap(
        d,
        "The final count leaves the ruling coalition on 65 of 130 seats, one "
        "short of a majority. The centrist Opportunity Party, new to "
        "parliament with seven seats, now decides the next government. (AP)",
        f_deck2, right - mx,
    )
    draw_lines(d, deck3, mx, y, f_deck2, INK, 27)

    # ---- ALSO strip ----
    d.line([(mx, 852), (right, 852)], fill=INK, width=2)
    y = 864
    d.text((mx, y), "ALSO", font=f_kick, fill=RED)
    f_also_h = font(SANS_BOLD, 18)
    f_also = font(SANS, 17)
    col_w = 296
    gap = 28
    cols = [
        ("U.S. STORM",
         "More than 500,000 still without power after the Thanksgiving "
         "storm batters both coasts."),
        ("UKRAINE",
         "Russia fires 155 drones overnight; defences down 110, "
         "strikes hit 27 sites, one killed."),
        ("KENYA",
         "Starvation-cult leader found guilty of manslaughter over "
         "123 deaths."),
    ]
    cy0 = 894
    for i, (h, body) in enumerate(cols):
        x = mx + i * (col_w + gap)
        d.text((x, cy0), h, font=f_also_h, fill=INK)
        blines = wrap(d, body, f_also, col_w)
        draw_lines(d, blines, x, cy0 + 26, f_also, INK, 21)

    # ---- Footer ----
    f_foot = font(SANS, 14)
    foot = "Sources: AP  ·  Reuters  ·  Kyiv Post  —  Friday 27 November 2026"
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 996), foot, font=f_foot, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
