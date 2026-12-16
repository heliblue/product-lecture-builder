# 연말 선물 편 시안 렌더(일회성, 운영자 OK 전)
import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[2] / "tools" / "fonts"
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
def base(card, ad=False):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    ctext(d, 975, card["line"], fit(d, card["line"], HEAVY, 92, W - 110), INK)
    ctext(d, 1085, card["punch"], fit(d, card["punch"], HEAVY, 96, W - 110), RED)
    sf = font(BODY, 26); y = 1212
    for l in wrap(d, card["source"], sf, W - 100)[:3]: ctext(d, y, l, sf, GRAY); y += 34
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
def report(d, stamp, marks):
    d.rectangle([240, 170, 840, 860], fill=PAPER, outline=INK, width=5)
    for i in range(6):
        y = 290 + i * 95; d.line([400, y, 780, y], fill=INK, width=3)
        cx, cy = 340, y - 22; d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill="white", outline=INK, width=4)
        if marks[i] == "v": d.line([cx - 13, cy, cx - 3, cy + 12, cx + 15, cy - 12], fill=INK, width=6)
        elif marks[i] == "-": d.line([cx - 13, cy, cx + 13, cy], fill=INK, width=6)
    d.ellipse([635, 145, 805, 315], fill="white", outline=RED, width=8)
    f = fit(d, stamp, HEAVY, 60, 140); ctext(d, 230 - f.size * 0.6, stamp, f, RED, 720)
out = []
# 1 선물상자 + 뒤집힌 빨강 가격표
c, d = base(cards[0], ad=True)
d.rectangle([300, 440, 780, 860], fill=PAPER, outline=INK, width=5); d.rectangle([270, 360, 810, 440], fill=PAPER, outline=INK, width=5)
d.rectangle([515, 360, 565, 860], outline=INK, width=4)
d.ellipse([440, 290, 540, 365], outline=INK, width=5); d.ellipse([540, 290, 640, 365], outline=INK, width=5)
d.line([600, 330, 700, 250], fill=INK, width=4)
d.polygon([(690, 230), (830, 230), (830, 360), (690, 360), (650, 295)], fill=RED, outline=INK, width=4)
ctext(d, 245, "?", font(HEAVY, 90), "white", 750); out.append(c)
# 2 크림 단지 2개
c, d = base(cards[1])
d.rounded_rectangle([580, 480, 900, 840], radius=20, fill="white", outline=INK, width=5); d.rectangle([565, 420, 915, 480], fill="white", outline=INK, width=5)
ctext(d, 610, "456원", font(HEAVY, 64), INK, 740)
d.rounded_rectangle([200, 600, 540, 840], radius=20, fill=PAPER, outline=INK, width=5); d.rectangle([185, 530, 555, 600], fill=PAPER, outline=INK, width=5)
d.rectangle([260, 650, 480, 790], fill=RED); ctext(d, 680, "66원", font(HEAVY, 72), "white", 370)
d.line([160, 840, 940, 840], fill=INK, width=4); ctext(d, 870, "1mL당", font(BODY, 34), GRAY, 540); out.append(c)
# 3 텀블러
c, d = base(cards[2])
d.rounded_rectangle([400, 330, 680, 850], radius=30, fill=PAPER, outline=INK, width=5); d.line([400, 480, 680, 480], fill=INK, width=4)
d.rounded_rectangle([385, 240, 695, 330], radius=12, fill=RED, outline=INK, width=5); d.rounded_rectangle([480, 190, 600, 245], radius=20, outline=INK, width=5)
d.line([700, 285, 760, 285], fill=INK, width=4); d.text((775, 255), "밀폐", font=font(HEAVY, 56), fill=INK); out.append(c)
# 4 선물세트 상자 + 36/43 스티커
c, d = base(cards[3])
d.polygon([(240, 430), (840, 430), (900, 280), (300, 280)], fill="white", outline=INK, width=5)
d.rectangle([240, 430, 840, 840], fill=PAPER, outline=INK, width=5)
for x in (440, 640): d.line([x, 430, x, 840], fill=INK, width=4)
d.rounded_rectangle([305, 520, 375, 800], radius=14, fill="white", outline=INK, width=4); d.rectangle([325, 480, 355, 520], fill="white", outline=INK, width=4)
for y in (680, 560): d.rounded_rectangle([480, y, 600, y + 115], radius=10, fill="white", outline=INK, width=4)
d.rounded_rectangle([680, 620, 800, 800], radius=18, fill="white", outline=INK, width=4); d.rectangle([695, 590, 785, 625], fill="white", outline=INK, width=4)
d.ellipse([695, 315, 865, 485], fill=RED, outline=INK, width=4); ctext(d, 368, "36/43", font(HEAVY, 52), "white", 780); out.append(c)
# 5 종이비행기
c, d = base(cards[4], ad=True)
d.polygon([(230, 700), (850, 320), (520, 640)], fill=RED, outline=INK, width=5)
d.polygon([(520, 640), (850, 320), (560, 820)], fill=PAPER, outline=INK, width=5)
for i in range(4): x = 110 + i * 28; d.line([x, 770 - i * 18, x + 14, 770 - i * 18 - 9], fill=INK, width=4)
out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (5 * 270 + 60, 338 + 20), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + i * 280, 10))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
