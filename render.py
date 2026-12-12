#!/usr/bin/env python3
"""Render the daily US market summary card (business template, 1080x1480 PNG).

Same visual style as the A-share daily card (a-share-daily/render.py):
deep navy + gold header, Noto Sans CJK, up red / down green.
US edition drops the A-share-only sections (turnover, sectors, property).

Usage: python3 render.py data.json out.png
data.json schema:
{
  "date": "2026-12-09", "weekday": "星期三", "session": "早间版",
  "as_of": "08:00",
  "indices": [{"name": "纳斯达克综合指数", "close_label": "12/8收盘",
               "value": "24,026.10", "change_pct": 0.84}, ... 3 items],
  "gold": [{"label": "沪金 Au9999", "value": "810.42 元/克", "change_pct": -0.28},
           {"label": "伦敦金现", "value": "3,770.54 美元/盎司", "change_pct": 0.31}],
  "fx": [{"label": "美元兑人民币", "value": "6.6766", "change_pct": 0.04}],
  "news": ["要闻一句话。", "要闻二句话。"],
  "note": "数据为上一个美股交易日（12月8日）收盘",
  "source": "新华社/路透/美联社 · 金价68/Finnhub"
}
Missing fields render as "—". Change colour: up red, down green.
"""
import json
import sys
from PIL import Image, ImageDraw, ImageFont

REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_IDX = 2  # Noto Sans CJK SC inside the .ttc

W, H = 1080, 1480
MARGIN = 56
NAVY = (15, 42, 74)
NAVY_DARK = (10, 30, 54)
GOLD = (201, 162, 39)
INK = (24, 34, 48)
GRAY = (90, 107, 127)
LIGHT_BG = (242, 246, 250)
CARD_BORDER = (227, 234, 242)
RED = (210, 59, 46)
RED_BG = (253, 236, 234)
GREEN = (28, 154, 91)
GREEN_BG = (230, 244, 236)
WHITE = (255, 255, 255)
SUB_BLUE = (169, 195, 222)


def font(path, size):
    return ImageFont.truetype(path, size, index=FONT_IDX)


def wrap(draw, s, f, max_w):
    """Wrap CJK text by measured width."""
    lines, cur = [], ""
    for ch in s:
        if draw.textlength(cur + ch, font=f) <= max_w:
            cur += ch
        else:
            if cur:
                lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    # Don't leave a lone closing punctuation at the start of a line:
    # move it back to the end of the previous line.
    closing = set("。，、；：！？％%”’）】》")
    fixed = []
    for ln in lines:
        if fixed and ln and ln[0] in closing:
            fixed[-1] += ln[0]
            ln = ln[1:]
        if ln:
            fixed.append(ln)
    return fixed


def chg_parts(pct):
    """Return (text, colour, background) for a change_pct value."""
    if pct is None:
        return "—", GRAY, LIGHT_BG
    txt = f"{'+' if pct > 0 else ''}{pct:.2f}%"
    if pct > 0:
        return txt, RED, RED_BG
    if pct < 0:
        return txt, GREEN, GREEN_BG
    return txt, GRAY, LIGHT_BG


def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]

    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # ---- Header ----
    d.rectangle([0, 0, W, 212], fill=NAVY)
    d.rectangle([0, 212, W, 218], fill=GOLD)
    date = data.get("date", "")
    month, day = "", ""
    if date and len(date.split("-")) == 3:
        _, month, day = date.split("-")
        month, day = str(int(month)), str(int(day))
    f_title = font(BOLD, 62)
    d.text((MARGIN, 46), f"美股日报 · {month}月{day}日早间版" if month else "美股日报",
           font=f_title, fill=WHITE)
    f_sub = font(REG, 30)
    session = data.get("session", "早间版")
    as_of = data.get("as_of", "")
    sub = f"{date} {data.get('weekday', '')} · {session}"
    if as_of:
        sub += f"（截至 {as_of}）"
    d.text((MARGIN, 132), sub, font=f_sub, fill=SUB_BLUE)

    # ---- Indices (3 across) ----
    y = 258
    f_label = font(BOLD, 30)
    d.text((MARGIN, y), "主要指数", font=f_label, fill=NAVY)
    d.line([(MARGIN, y + 46), (W - MARGIN, y + 46)], fill=CARD_BORDER, width=2)

    indices = data.get("indices", [])[:3]
    bw, bh, gap = 309, 196, 20
    y0 = y + 66
    f_name = font(REG, 26)
    f_val = font(BOLD, 36)
    f_chg = font(BOLD, 26)
    f_close = font(REG, 22)
    for i, idx in enumerate(indices):
        cx = MARGIN + i * (bw + gap)
        cy = y0
        d.rounded_rectangle([cx, cy, cx + bw, cy + bh], radius=16,
                            fill=WHITE, outline=CARD_BORDER, width=2)
        d.text((cx + 24, cy + 18), idx.get("name", "—"), font=f_name, fill=GRAY)
        d.text((cx + 24, cy + 56), idx.get("value", "—"), font=f_val, fill=INK)
        pct = idx.get("change_pct")
        chg_txt, col, bg = chg_parts(pct)
        pw = d.textlength(chg_txt, font=f_chg) + 26
        px = cx + 24
        py = cy + 108
        d.rounded_rectangle([px, py, px + pw, py + 46], radius=23, fill=bg)
        d.text((px + 13, py + 7), chg_txt, font=f_chg, fill=col)
        close_label = idx.get("close_label", "")
        if close_label:
            d.text((cx + 24, cy + 162), close_label, font=f_close, fill=GRAY)

    # ---- Gold ----
    gy = y0 + bh + 40
    d.text((MARGIN, gy), "黄金", font=f_label, fill=NAVY)
    d.line([(MARGIN, gy + 46), (W - MARGIN, gy + 46)], fill=CARD_BORDER, width=2)
    gold = data.get("gold", [])[:2]
    gw, gh = 475, 148
    f_glabel = font(REG, 26)
    f_gval = font(BOLD, 36)
    f_gchg = font(BOLD, 26)
    for i, g in enumerate(gold):
        gx = MARGIN + i * (gw + gap)
        gyb = gy + 66
        d.rounded_rectangle([gx, gyb, gx + gw, gyb + gh], radius=16, fill=LIGHT_BG)
        d.text((gx + 24, gyb + 18), g.get("label", ""), font=f_glabel, fill=GRAY)
        d.text((gx + 24, gyb + 56), g.get("value", "—"), font=f_gval, fill=NAVY)
        pct = g.get("change_pct")
        chg_txt, col, _ = chg_parts(pct)
        d.text((gx + 24, gyb + 104), chg_txt, font=f_gchg, fill=col)

    # ---- FX ----
    fy = gy + 66 + gh + 40
    d.text((MARGIN, fy), "汇率", font=f_label, fill=NAVY)
    d.line([(MARGIN, fy + 46), (W - MARGIN, fy + 46)], fill=CARD_BORDER, width=2)
    fx = data.get("fx", [])[:2]
    for i, g in enumerate(fx):
        gx = MARGIN + i * (gw + gap)
        gyb = fy + 66
        d.rounded_rectangle([gx, gyb, gx + gw, gyb + gh], radius=16, fill=LIGHT_BG)
        d.text((gx + 24, gyb + 18), g.get("label", ""), font=f_glabel, fill=GRAY)
        d.text((gx + 24, gyb + 56), g.get("value", "—"), font=f_gval, fill=NAVY)
        pct = g.get("change_pct")
        chg_txt, col, _ = chg_parts(pct)
        d.text((gx + 24, gyb + 104), chg_txt, font=f_gchg, fill=col)

    # ---- News ----
    ny = fy + 66 + gh + 40
    d.text((MARGIN, ny), "今日要闻", font=f_label, fill=NAVY)
    d.line([(MARGIN, ny + 46), (W - MARGIN, ny + 46)], fill=CARD_BORDER, width=2)
    f_news = font(REG, 28)
    yy = ny + 66
    for item in data.get("news", [])[:2]:
        lines = wrap(d, item, f_news, W - 2 * MARGIN - 30)[:2]
        for j, ln in enumerate(lines):
            prefix = "•  " if j == 0 else "    "
            d.text((MARGIN, yy), prefix + ln, font=f_news, fill=INK)
            yy += 42
        yy += 10

    # ---- Footer: note + source ----
    d.line([(MARGIN, H - 108), (W - MARGIN, H - 108)], fill=CARD_BORDER, width=2)
    f_note = font(REG, 22)
    note = data.get("note", "")
    if note:
        d.text((MARGIN, H - 88), note, font=f_note, fill=GRAY)
    f_foot = font(REG, 20)
    d.text((MARGIN, H - 56),
           f"来源：{data.get('source', '—')} · 仅供参考，不构成投资建议",
           font=f_foot, fill=GRAY)

    img.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
