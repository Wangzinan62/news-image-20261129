#!/usr/bin/env python3
"""Draw a broadsheet front page: The World in One Picture, 29 November 2026.

Pure PIL drawing -- no AI-generated imagery, so every glyph stays crisp.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (246, 241, 229)   # #f6f1e5
INK = (22, 24, 29)        # #16181d
RED = (179, 49, 42)       # #b3312a
NAVY = (36, 66, 92)       # #24425c
GREY = (90, 86, 76)
DARKBAND = (22, 24, 29)

FONT_DIR = "/usr/share/fonts/truetype/noto"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_BLACK = "NotoSerif-Black.ttf"
SANS_BLACK = "NotoSans-Black.ttf"
SANS_BOLD = "NotoSans-Bold.ttf"

MARGIN = 40
CONTENT_W = W - 2 * MARGIN


def text_w(draw, text, fnt):
    return draw.textbbox((0, 0), text, font=fnt)[2]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill):
    x = (W - text_w(draw, text, fnt)) // 2
    draw.text((x, y), text, font=fnt, fill=fill)
    return y + draw.textbbox((0, 0), text, font=fnt)[3]


def rule(draw, y, color=INK, width=2):
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=color, width=width)


def kicker(draw, x, y, text, fnt):
    draw.text((x, y), text, font=fnt, fill=RED)
    return y + draw.textbbox((0, 0), text, font=fnt)[3]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    y = 30
    mast = "THE WORLD IN ONE PICTURE"
    mf = font(SANS_BOLD, 26)
    # letter-spaced by drawing with manual gaps
    total = sum(text_w(d, ch, mf) + 6 for ch in mast) - 6
    x = (W - total) // 2
    for ch in mast:
        d.text((x, y), ch, font=mf, fill=NAVY)
        x += text_w(d, ch, mf) + 6
    y += 40
    rule(d, y, color=NAVY, width=2)
    y += 12

    # ---- Date -----------------------------------------------------------
    y = draw_centered(d, y, "SUNDAY", font(SERIF_BLACK, 88), INK) - 6
    y = draw_centered(d, y + 4, "29 NOVEMBER 2026", font(SERIF_BLACK, 50), INK)
    y += 16
    rule(d, y, width=3)
    y += 18

    # ---- Lead story -----------------------------------------------------
    y = kicker(d, MARGIN, y, "POLITICS", font(SANS_BLACK, 22))
    y += 8
    head_f = font(SANS_BLACK, 50)
    head = "SPAIN'S RIGHT WINS SNAP VOTE"
    # shrink until it fits one line
    while text_w(d, head, head_f) > CONTENT_W and head_f.size > 34:
        head_f = font(SANS_BLACK, head_f.size - 2)
    d.text((MARGIN, y), head, font=head_f, fill=INK)
    y += head_f.size + 14

    deck_f = font(SANS_BOLD, 22)
    deck = ("Sánchez concedes as the People's Party and Vox take 187 seats "
            "on record turnout, with housing costs deciding the vote.")
    for line in wrap(d, deck, deck_f, CONTENT_W):
        d.text((MARGIN, y), line, font=deck_f, fill=INK)
        y += 28
    y += 10

    # ---- Illustration: ballot box with Spain-flag stripes --------------
    ill_h = 104
    box_x0, box_y0 = MARGIN, y
    box_x1, box_y1 = W - MARGIN, y + ill_h
    d.rectangle([box_x0, box_y0, box_x1, box_y1], outline=INK, width=2)
    # Spain flag: red / yellow / red horizontal stripes
    stripe_h = ill_h // 3
    d.rectangle([box_x0 + 2, box_y0 + 2, box_x1 - 2, box_y0 + stripe_h],
                fill=(200, 40, 30))
    d.rectangle([box_x0 + 2, box_y0 + stripe_h, box_x1 - 2,
                 box_y0 + 2 * stripe_h], fill=(245, 200, 40))
    d.rectangle([box_x0 + 2, box_y0 + 2 * stripe_h, box_x1 - 2, box_y1 - 2],
                fill=(200, 40, 30))
    # ballot box in the centre, on top of the flag
    bx0, by0, bx1, by1 = 432, box_y0 + 34, 592, box_y1 - 12
    d.rectangle([bx0, by0, bx1, by1], fill=INK)
    d.rectangle([bx0 - 14, by0 - 12, bx1 + 14, by0 + 6], fill=INK)
    d.rectangle([bx0 + 62, by0 - 6, bx1 - 62, by0 + 2], fill=PAPER)
    # ballot paper sticking out of the slot (kept inside the band so it
    # never overlaps the deck text above)
    d.rectangle([bx0 + 58, by0 - 34, bx1 - 58, by0 - 4], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([(bx0 + 68, by0 - 22), (bx0 + 76, by0 - 14), (bx1 - 66, by0 - 30)],
           fill=RED, width=4)
    # caption labels on the flag band
    lab_f = font(SANS_BLACK, 20)
    d.text((box_x0 + 18, box_y0 + ill_h - 34), "MADRID", font=lab_f,
           fill=(255, 255, 255))
    d.text((box_x1 - 18 - text_w(d, "187 SEATS", lab_f), box_y0 + ill_h - 34),
           "187 SEATS", font=lab_f, fill=(255, 255, 255))
    y = box_y1 + 14
    rule(d, y, width=2)
    y += 10

    # ---- Five small blocks (3 + 2 grid) ----------------------------------
    # Top row: three narrow columns; bottom row: two wide columns holding
    # the longest headlines (WAR, SPORT). Row heights are computed from the
    # actual wrapped line counts so nothing is ever clipped.
    blocks = [
        ("ECONOMY", "SPACEX–TESLA MERGER NEARS",
         "The deal to combine Musk's empire could be the biggest ever and "
         "may land before year's end.", "chart"),
        ("SPACE", "SHENZHOU-23 HEADS HOME",
         "China's capsule undocks from Tiangong carrying the first "
         "Pakistani in orbit — and Hong Kong's first astronaut.", "rocket"),
        ("HEALTH", "WHO: MEASLES IS BACK",
         "Health agency sounds the alarm as the global measles fight "
         "falters.", "cross"),
        ("WAR", "IRAN USED STARLINK IN U.S. ATTACKS, REPORT SAYS",
         "Guardian report says Tehran routed strikes on US forces via "
         "Musk's satellites; Musk said to be enraged.", "sat"),
        ("SPORT", "ITALY WIN FOURTH STRAIGHT DAVIS CUP",
         "Musetti and Vavassori beat Alcaraz and Granollers 6–2, 7–5 in "
         "the deciding doubles in Bologna.", "ball"),
    ]

    gutter = 16
    top_w = (CONTENT_W - 2 * gutter) // 3
    bot_w = (CONTENT_W - gutter) // 2
    icon_r = 13

    def draw_icon(cx, cy, kind):
        if kind == "sat":
            d.ellipse([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                      outline=NAVY, width=3)
            d.rectangle([cx - 12, cy - 4, cx + 12, cy + 4], fill=NAVY)
            d.line([(cx - 22, cy - 16), (cx - 8, cy - 5)], fill=NAVY, width=3)
            d.line([(cx + 8, cy + 5), (cx + 22, cy + 16)], fill=NAVY, width=3)
        elif kind == "chart":
            d.line([(cx - 20, cy + 16), (cx - 6, cy + 2), (cx + 6, cy + 8),
                    (cx + 20, cy - 14)], fill=NAVY, width=4)
            d.line([(cx + 20, cy - 14), (cx + 20, cy - 4)], fill=NAVY, width=3)
            d.line([(cx + 20, cy - 14), (cx + 10, cy - 14)], fill=NAVY, width=3)
        elif kind == "rocket":
            d.polygon([(cx, cy - 24), (cx + 10, cy + 4), (cx - 10, cy + 4)],
                      fill=NAVY)
            d.rectangle([cx - 10, cy + 4, cx + 10, cy + 12], fill=NAVY)
            d.polygon([(cx - 4, cy + 12), (cx + 4, cy + 12), (cx, cy + 24)],
                      fill=RED)
        elif kind == "cross":
            d.ellipse([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                      outline=NAVY, width=3)
            d.line([(cx - 7, cy), (cx + 7, cy)], fill=RED, width=4)
            d.line([(cx, cy - 7), (cx, cy + 7)], fill=RED, width=4)
        elif kind == "ball":
            d.ellipse([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                      outline=NAVY, width=3)
            d.arc([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                  start=300, end=60, fill=NAVY, width=3)
            d.arc([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                  start=120, end=240, fill=NAVY, width=3)

    def block_lines(w, head, deck):
        hl = wrap(d, head, font(SANS_BLACK, 34), w - 8)
        dl = wrap(d, deck, font(SANS_BOLD, 17), w - 8)
        return hl, dl

    def block_h(hl, dl):
        return 24 + len(hl) * 36 + len(dl) * 20 + 6

    def draw_block(x0, y0, w, kick, head_lines, deck_lines, icon):
        kf = font(SANS_BLACK, 17)
        d.text((x0, y0), kick, font=kf, fill=RED)
        # small icon sits beside the kicker, clear of the headline below
        draw_icon(x0 + w - icon_r - 2, y0 + 10, icon)
        by = y0 + 24
        hf = font(SANS_BLACK, 34)
        for line in head_lines:
            d.text((x0, by), line, font=hf, fill=INK)
            by += 36
        df = font(SANS_BOLD, 17)
        for line in deck_lines:
            d.text((x0, by), line, font=df, fill=GREY)
            by += 20

    top = blocks[:3]
    bot = blocks[3:]
    top_lines = [block_lines(top_w, h, dc) for _, h, dc, _ in top]
    bot_lines = [block_lines(bot_w, h, dc) for _, h, dc, _ in bot]
    top_h = max(block_h(hl, dl) for hl, dl in top_lines)
    bot_h = max(block_h(hl, dl) for hl, dl in bot_lines)
    for j, (kick, head, deck, icon) in enumerate(top):
        gx = MARGIN + j * (top_w + gutter)
        hl, dl = top_lines[j]
        draw_block(gx, y, top_w, kick, hl, dl, icon)
    y += top_h + 8
    for j, (kick, head, deck, icon) in enumerate(bot):
        gx = MARGIN + j * (bot_w + gutter)
        hl, dl = bot_lines[j]
        draw_block(gx, y, bot_w, kick, hl, dl, icon)
    y += bot_h

    # ---- Bottom ticker band ----------------------------------------------
    band_h = 62
    band_y0 = H - band_h
    d.rectangle([0, band_y0, W, H], fill=DARKBAND)
    tick = ("ALSO TODAY · 6.2 quake hits Russia's Kamchatka Peninsula · "
            "United Fidelity Bank seized in biggest US bank failure since "
            "2024 · Afghanistan school blast kills 7 pupils, 90+ hurt")
    tf = font(SANS_BOLD, 18)
    tlines = wrap(d, tick, tf, W - 48)
    ty = band_y0 + (band_h - len(tlines) * 22) // 2
    for line in tlines:
        tw = text_w(d, line, tf)
        d.text(((W - tw) // 2, ty), line, font=tf, fill=(246, 241, 229))
        ty += 22

    img.save(OUT, "PNG", optimize=True)
    print("saved", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
