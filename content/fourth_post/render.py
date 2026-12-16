# 전기주전자 쉬운 버전(비제휴, 일회성, 운영자 OK 전)
import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[1] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (229, 57, 53); INK = (25, 25, 25); GRAY = (150, 150, 150); PAPER = (250, 247, 240)
cards = json.load(open(HERE / "script.json"))["cards"]; N = len(cards)
for c in cards:
    for k in ("line", "punch"): c[k] = c[k].replace("·", ", ").replace("℃", "도")
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, cx=W / 2): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def wrap(d, s, f, maxw):
    out, line = [], ""
    for w in s.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]
def adband(d):
    d.rectangle([80, 40, 640, 102], fill=INK); d.text((98, 50), "광고 | 쿠팡 파트너스 수수료 받음", font=font(BODY, 36), fill="white")
def base(card, ad=True):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    ctext(d, 960, card["line"], fit(d, card["line"], BODY, 72, W - 120), INK)
    ctext(d, 1065, card["punch"], fit(d, card["punch"], HEAVY, 100, W - 100), RED)
    sf = font(BODY, 28); y = 1235
    for l in wrap(d, card["source"], sf, W - 100)[:1]: ctext(d, y, l, sf, GRAY); y += 34
    d.text((W - 140, 50), f"{card['n']}/{N}", font=font(BODY, 30), fill=GRAY)
    if ad: adband(d)
    return c, d
def capsule(d, cx, cy, w, h, red_left=True, lw=6):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; r = min(w, h) * 0.4
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=PAPER, outline=INK, width=lw)
    a, b = x0 + w / 3, x0 + 2 * w / 3
    if red_left:
        m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m); md.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
        md.rectangle([a, 0, W, H], fill=0); d._image.paste(RED, mask=m)
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=INK, width=lw)
    for x in (a, b): d.line([x, y0 + lw, x, y1 - lw], fill=INK, width=max(3, lw - 1))
def report(d, stamp, marks, rows=6):
    d.rectangle([240, 170, 840, 860 if rows == 6 else 480], fill=PAPER, outline=INK, width=5)
    for i in range(rows):
        y = 290 + i * 95; d.line([400, y, 780, y], fill=INK, width=3)
        cx, cy = 340, y - 22; d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill="white", outline=INK, width=4)
        if marks[i] == "v": d.line([cx - 13, cy, cx - 3, cy + 12, cx + 15, cy - 12], fill=INK, width=6)
        elif marks[i] == "-": d.line([cx - 13, cy, cx + 13, cy], fill=INK, width=6)
    d.ellipse([635, 145, 805, 315], fill="white", outline=RED, width=8)
    f = fit(d, stamp, HEAVY, 60, 140); ctext(d, 230 - f.size * 0.6, stamp, f, RED, 720)
def kettle(d, cx, top, s=1.0, light=False):
    X = lambda v: cx + (v - 540) * s; Y = lambda v: top + (v - 330) * s
    d.polygon([(X(380), Y(330)), (X(700), Y(330)), (X(750), Y(860)), (X(330), Y(860))], fill=PAPER, outline=INK, width=6)
    d.arc([X(700), Y(420), X(860), Y(780)], 270, 90, fill=INK, width=int(10 * s) + 2)
    d.polygon([(X(380), Y(380)), (X(280), Y(320)), (X(300), Y(300)), (X(395), Y(345))], fill=PAPER, outline=INK, width=5)
    d.rounded_rectangle([X(290), Y(860), X(790), Y(930)], radius=20, fill=PAPER, outline=INK, width=6)
    d.rectangle([X(500), Y(450), X(580), Y(820)], outline=INK, width=4)
    if light: d.ellipse([X(515), Y(875), X(565), Y(915)], fill=RED, outline=INK, width=3)
    else: d.line([X(505), Y(600), X(575), Y(600)], fill=RED, width=8)
def draw(card, d):
    p = card["pic"]
    if p == "kettle":
        kettle(d, 540, 230, 0.8)
        for i in range(3): d.arc([300 + i * 40, 120, 360 + i * 40, 220], 200, 340, fill=INK, width=4)
    elif p == "bars":
        sc = 500 / 111
        for x, val, red, lab in ((320, 104, False, "제일 적게"), (620, 111, True, "제일 많이")):
            h = val * sc; d.rectangle([x, 840 - h, x + 140, 840], fill=RED if red else PAPER, outline=INK, width=5)
            ctext(d, 855, lab, font(BODY, 36), GRAY, x + 70); ctext(d, 840 - h - 70, f"{val}Wh", font(HEAVY, 52), RED if red else INK, x + 70)
        d.line([230, 840, 860, 840], fill=INK, width=5)
    elif p == "thermo":
        d.rounded_rectangle([500, 180, 580, 780], radius=40, fill=PAPER, outline=INK, width=6)
        d.rectangle([512, 300, 568, 790], fill=RED); d.ellipse([455, 745, 625, 915], fill=RED, outline=INK, width=6)
        for y, t in ((700, "15도"), (300, "95도")): d.line([580, y, 610, y], fill=INK, width=4); d.text((630, y - 28), t, font=font(HEAVY, 52), fill=INK)
    elif p == "base":
        kettle(d, 540, 160, 0.55)
        d.rounded_rectangle([200, 560, 880, 820], radius=60, fill=PAPER, outline=INK, width=6)
        d.rounded_rectangle([290, 640, 490, 740], radius=40, fill="white", outline=INK, width=5); ctext(d, 663, "끓임", font(HEAVY, 46), INK, 390)
        d.rounded_rectangle([590, 640, 790, 740], radius=40, fill=RED, outline=INK, width=5); ctext(d, 663, "보온", font(HEAVY, 46), "white", 690)
    elif p == "kettle2":
        kettle(d, 540, 260, 0.7, light=True)
out = []
for i, card in enumerate(cards):
    c, d = base(card, ad=False); draw(card, d)
    if i == len(cards) - 1: ctext(d, 40, "다음 편: 김서림 방지제", font(BODY, 34), INK)
    out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (5 * 270 + 60, 358), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + i * 280, 10))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
