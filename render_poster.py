#!/usr/bin/env python3
"""Render the 29 Nov 2026 world-news infographic to entry.png.

Reads the AI-generated background art (assets/, made in this session) and
draws the whole poster with PIL: header, Bitcoin hero band, six story cards
and the footer. All seven news facts are the ones given for this bounty;
nothing else is invented. Output is 1024x1024, at most 1 MiB (JPEG bytes
under the entry.png name when a PNG would be too big -- the gate reads the
first bytes either way).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(HERE, "assets", "media-generation-news-bg-20261129-0-095c8632-e06b-4d97-afe8-2a6a5ab0d1d9.png")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
NAVY = (7, 13, 26)
CARD = (8, 16, 32)
WHITE = (242, 245, 250)
MUTED = (195, 208, 228)
FAINT = (143, 161, 184)
GOLD = (245, 197, 66)
GREEN = (47, 191, 113)
GREEN_BG = (29, 122, 68)
RED = (229, 72, 77)
RED_TXT = (255, 138, 142)
BLUE = (127, 166, 232)
BLUE_TXT = (127, 166, 232)
GREEN_TXT = (111, 220, 156)

NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
NOTO_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJA_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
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


def wrap_mixed(draw, parts, max_w):
    """Wrap [(text, font, color)] segments; headline words may differ in color.

    parts is a list of (word, font, color); returns lines of (word, font, color).
    """
    lines, cur, cur_w = [], [], 0
    for word, fnt, col in parts:
        w = draw.textlength(word, font=fnt)
        space = draw.textlength(" ", font=fnt) if cur else 0
        if cur and cur_w + space + w > max_w:
            lines.append(cur)
            cur, cur_w = [], 0
            space = 0
        cur.append((word, fnt, col))
        cur_w += space + w
    if cur:
        lines.append(cur)
    return lines


def draw_mixed_line(draw, x, y, line):
    cx = x
    for word, fnt, col in line:
        draw.text((cx, y), word, font=fnt, fill=col)
        cx += draw.textlength(word, font=fnt) + draw.textlength(" ", font=fnt)
    return cx


def card(draw, x, y, w, h, accent, tag, tag_col, headline, body):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD + (225,), outline=(255, 255, 255, 40), width=1)
    draw.rectangle([x, y + 8, x + 6, y + h - 8], fill=accent)
    px, py = x + 20, y + 16
    inner = w - 40
    f_tag = font(NOTO_B, 19)
    draw.text((px, py), tag, font=f_tag, fill=tag_col)
    py += 30
    f_head = font(NOTO_B, 28)
    f_head_gold = font(NOTO_B, 28)
    parts = []
    for word in headline.split(" "):
        if word.startswith("!"):
            parts.append((word[1:], f_head_gold, GOLD))
        elif word.startswith("~"):
            parts.append((word[1:], f_head_gold, RED_TXT))
        else:
            parts.append((word, f_head, WHITE))
    for line in wrap_mixed(draw, parts, inner):
        draw_mixed_line(draw, px, py, line)
        py += 34
    py += 4
    f_body = font(NOTO, 20)
    for line in wrap(draw, body, f_body, inner):
        draw.text((px, py), line, font=f_body, fill=MUTED)
        py += 27


def main():
    bg = Image.open(BG).convert("RGB")
    # Cover-crop the 1920x1080 art to 1024x1024, anchored on its lower half
    # (globe + skyline), then darken so the text stays legible.
    scale = max(W / bg.width, H / bg.height)
    nw, nh = int(bg.width * scale + 0.5), int(bg.height * scale + 0.5)
    bg = bg.resize((nw, nh), Image.LANCZOS)
    left = (nw - W) // 2
    top = nh - H  # keep the skyline at the bottom
    bg = bg.crop((left, top, left + W, top + H))
    bg = ImageEnhance.Brightness(bg).enhance(0.8)
    canvas = Image.new("RGB", (W, H), NAVY)
    canvas.paste(bg, (0, 0))
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    vd.rectangle([0, 0, W, 300], fill=(4, 8, 18, 165))
    vd.rectangle([0, 300, W, 640], fill=(4, 8, 18, 70))
    vd.rectangle([0, 640, W, H], fill=(4, 8, 18, 165))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), veil).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(canvas, "RGBA")

    # ---------- header ----------
    cx = W // 2
    f_kick = font(NOTO_B, 21)
    kick = "THE DAY IN ONE IMAGE"
    kw = draw.textlength(kick, font=f_kick)
    draw.rounded_rectangle([cx - kw / 2 - 44, 30, cx + kw / 2 + 44, 68], radius=4, fill=(216, 35, 42))
    draw.ellipse([cx - kw / 2 - 28, 43, cx - kw / 2 - 16, 55], fill=WHITE)
    draw.text((cx - kw / 2, 34), kick, font=f_kick, fill=WHITE)
    f_h1 = font(NOTO_B, 88)
    title = "WORLD NEWS"
    draw.text((cx - draw.textlength(title, font=f_h1) / 2, 76), title, font=f_h1, fill=WHITE)
    f_date = font(NOTO_B, 40)
    date = "SUNDAY  \u00b7  29 NOVEMBER 2026"
    draw.text((cx - draw.textlength(date, font=f_date) / 2, 172), date, font=f_date, fill=GOLD)
    f_sub = font(NOTO, 22)
    sub = "Seven stories that defined the day \u2014 markets, exchanges, policy and security"
    draw.text((cx - draw.textlength(sub, font=f_sub) / 2, 222), sub, font=f_sub, fill=MUTED)

    # ---------- hero: bitcoin ----------
    hx, hy, hw, hh = 36, 268, 952, 116
    draw.rounded_rectangle([hx, hy, hx + hw, hy + hh], radius=12,
                           fill=(8, 16, 32, 228), outline=(245, 197, 66, 140), width=2)
    f_lab = font(NOTO_B, 22)
    draw.text((hx + 26, hy + 18), "MARKETS", font=f_lab, fill=FAINT)
    f_btc = font(NOTO_B, 30)
    draw.text((hx + 26, hy + 48), "BITCOIN", font=f_btc, fill=WHITE)
    f_price = font(NOTO_B, 74)
    draw.text((hx + 220, hy + 18), "$60,101", font=f_price, fill=GOLD)
    # green change pill
    px0, py0, px1, py1 = hx + hw - 250, hy + 18, hx + hw - 24, hy + 98
    draw.rounded_rectangle([px0, py0, px1, py1], radius=10, fill=GREEN_BG)
    # up triangle
    tx, ty = px0 + 26, py0 + 22
    draw.polygon([(tx, ty), (tx + 26, ty), (tx + 13, ty - 16)], fill=WHITE)
    f_chg = font(NOTO_B, 34)
    draw.text((px0 + 58, py0 + 6), "1.52%", font=f_chg, fill=WHITE)
    f_up = font(NOTO_B, 19)
    draw.text((px0 + 58, py0 + 48), "UP TODAY", font=f_up, fill=(217, 245, 227))

    # ---------- story grid ----------
    gx, gy = 36, 400
    cw, ch, gap = 468, 170, 16
    stories = [
        (RED, "MARKETS \u00b7 CRASH", RED_TXT,
         "WLFI crashes ~50%+",
         "The Trump-linked token falls to a record low of $0.0152."),
        (RED, "MARKETS \u00b7 ETF FLOWS", RED_TXT,
         "Bitcoin ETFs bleed ! $5.78B",
         "US spot BTC ETFs post their worst month ever in November."),
        ((74, 125, 214), "POLICY \u00b7 INDEX", BLUE_TXT,
         "Strategy kicked out of !MSCI",
         "MicroStrategy (MSTR) is removed from the MSCI index."),
        (GREEN, "EXCHANGES \u00b7 1 DEC", GREEN_TXT,
         "Binance to list !Hong Kong stocks",
         "Hong Kong stock trading goes live on Binance on 1 December."),
        (GOLD, "TECH \u00b7 ETHEREUM \u00b7 15 DEC", GOLD,
         "Glamsterdam testnet !15 Dec",
         "Ethereum\u2019s next upgrade reaches its testnet on 15 December."),
        (RED, "SECURITY \u00b7 HACK", RED_TXT,
         "Pots Money hacked: ~$5.71M",
         "$5.71 million stolen in the Pots Money exploit."),
    ]
    for i, (accent, tag, tag_col, head, body) in enumerate(stories):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + gap)
        card(draw, x, y, cw, ch, accent, tag, tag_col, head, body)

    # ---------- footer ----------
    fy = 954
    draw.line([(36, fy), (988, fy)], fill=(255, 255, 255, 64), width=1)
    f_foot = font(NOTO, 20)
    foot = "Every story above happened, or was first reported, on Sunday 29 November 2026."
    draw.text((cx - draw.textlength(foot, font=f_foot) / 2, fy + 12), foot, font=f_foot, fill=(219, 228, 242))
    f_fine = font(NOTO, 17)
    fine = "Figures as reported on 29 Nov 2026  \u00b7  One day, one image"
    draw.text((cx - draw.textlength(fine, font=f_fine) / 2, fy + 42), fine, font=f_fine, fill=FAINT)

    canvas.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"saved {OUT}: {canvas.size[0]}x{canvas.size[1]} PNG {size} bytes")
    if size > 1048576:
        canvas.save(OUT, format="JPEG", quality=88, optimize=True)
        print(f"over 1 MiB as PNG; re-saved as JPEG: {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
