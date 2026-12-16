# 2번째 게시물(캡슐세제) 시안 렌더(일회성, 운영자 OK 전). 첫 게시물과 같은 그림체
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
def report(d, stamp, marks, rows=6):
    d.rectangle([240, 170, 840, 860 if rows == 6 else 480], fill=PAPER, outline=INK, width=5)
    for i in range(rows):
        y = 290 + i * 95; d.line([400, y, 780, y], fill=INK, width=3)
        cx, cy = 340, y - 22; d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill="white", outline=INK, width=4)
        if marks[i] == "v": d.line([cx - 13, cy, cx - 3, cy + 12, cx + 15, cy - 12], fill=INK, width=6)
        elif marks[i] == "-": d.line([cx - 13, cy, cx + 13, cy], fill=INK, width=6)
    d.ellipse([635, 145, 805, 315], fill="white", outline=RED, width=8)
    f = fit(d, stamp, HEAVY, 60, 140); ctext(d, 230 - f.size * 0.6, stamp, f, RED, 720)
out = []
# 1 표지: 큰 캡슐
c, d = base(cards[0], ad=True); capsule(d, 540, 540, 560, 430); out.append(c)
# 2 성적표 A
c, d = base(cards[1]); report(d, "157원", "vvvvvv"); out.append(c)
# 3 성적표 B
c, d = base(cards[2]); report(d, "보통", "--", rows=2); out.append(c)
# 4 막대
c, d = base(cards[3]); sc = 560 / 950
for gx, lab, lo, hi in [(160, "4kg", 157, 950), (600, "7kg", 314, 950)]:
    for j, (val, nm) in enumerate([(lo, "최저"), (hi, "최고")]):
        x = gx + 40 + j * 150; h = val * sc; red = (lab == "7kg" and j == 0)
        d.rectangle([x, 850 - h, x + 110, 850], fill=RED if red else PAPER, outline=INK, width=4)
        ctext(d, 850 - h - 64, f"{val}원", font(HEAVY, 48), RED if red else INK, x + 55)
        ctext(d, 860, nm, font(BODY, 30), GRAY, x + 55)
    ctext(d, 900, lab, font(BODY, 40), INK, gx + 135 + 40)
d.line([140, 850, 940, 850], fill=INK, width=4); out.append(c)
# 5 비커 + 온도계
c, d = base(cards[4])
d.rounded_rectangle([360, 250, 720, 840], radius=30, fill=PAPER, outline=INK, width=5)
d.rectangle([363, 245, 717, 300], fill="white"); d.line([360, 250, 330, 225], fill=INK, width=5); d.line([720, 250, 720, 300], fill=INK, width=5); d.line([360, 250, 360, 300], fill=INK, width=5)
d.line([366, 420, 714, 420], fill=INK, width=3)
for i in range(3): d.arc([400 + i * 100, 400, 460 + i * 100, 440], 200, 340, fill=INK, width=3)
capsule(d, 540, 720, 200, 150, red_left=False, lw=4)
d.rounded_rectangle([800, 300, 840, 790], radius=20, fill="white", outline=INK, width=4)
d.ellipse([785, 760, 855, 830], fill=RED, outline=INK, width=4); d.rectangle([810, 700, 830, 775], fill=RED)
for y in range(340, 760, 60): d.line([840, y, 860, y], fill=INK, width=3)
ctext(d, 660, "8도", font(HEAVY, 56), INK, 940); out.append(c)
# 6 곱셈식
c, d = base(cards[5])
for cx in (300, 780): d.ellipse([cx - 130, 370, cx + 130, 630], fill=PAPER, outline=INK, width=6)
capsule(d, 300, 500, 150, 110, red_left=False, lw=4)
ctext(d, 455, "알 수", font(HEAVY, 72), INK, 780); ctext(d, 400, "×", font(HEAVY, 150), RED, 540)
ctext(d, 660, "한 알 값", font(BODY, 36), INK, 300); ctext(d, 660, "넣는 알 수", font(BODY, 36), INK, 780); out.append(c)
# 7 종이비행기
c, d = base(cards[6], ad=True)
d.polygon([(250, 700), (840, 320), (560, 600)], fill=PAPER, outline=INK, width=5)
d.polygon([(560, 600), (840, 320), (600, 780)], fill=RED, outline=INK, width=5)
d.polygon([(560, 600), (600, 780), (520, 650)], fill=PAPER, outline=INK, width=5)
for i in range(6): x = 90 + i * 28; d.line([x, 840 - i * 22, x + 14, 840 - i * 22 - 11], fill=INK, width=4)
d.rectangle([380, 470, 500, 610], fill=PAPER, outline=INK, width=4)
for i in range(3): d.line([400, 510 + i * 30, 480, 510 + i * 30], fill=INK, width=3)
out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (4 * 270 + 50, 2 * 338 + 30), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + (i % 4) * 280, 10 + (i // 4) * 348))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
