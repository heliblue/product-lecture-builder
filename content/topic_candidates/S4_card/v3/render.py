# S4 v4 시안 렌더(일회성). 그림 1개 + 검정 한 줄 + 빨강 한 줄 + 회색 출처, 여백 위주
import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[3] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (200, 30, 40); INK = (25, 25, 25); GRAY = (150, 150, 150); LG = (225, 225, 225); PAPER = (245, 240, 230)
S = json.load(open(HERE / "script.json"))
for _c in S["cards"]:
    for _k in ("line", "punch"): _c[_k] = _c[_k].replace("·", ", ")
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=40):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, x0=0, w=W):
    d.text((x0 + (w - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill)
def wrap(d, s, f, maxw):
    out, line = [], ""
    if " " in s and all(d.textlength(w, font=f) <= maxw for w in s.split()):
        for w in s.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) > maxw: out.append(line); line = w
            else: line = t
        return out + ([line] if line else [])
    for ch in s:
        if d.textlength(line + ch, font=f) > maxw: out.append(line); line = ch
        else: line += ch
    return out + ([line] if line else [])
def base(card):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    ctext(d, 990, card["line"], fit(d, card["line"], HEAVY, 88, W - 120), INK)
    pf = fit(d, card["punch"], HEAVY, 84, W - 120, 56)
    if d.textlength(card["punch"], font=pf) > W - 120:
        pf = font(HEAVY, 64); lines = wrap(d, card["punch"], pf, W - 120)
        for i, l in enumerate(lines[:2]): ctext(d, 1095 + i * 74, l, pf, RED)
    else: ctext(d, 1100, card["punch"], pf, RED)
    sf = font(BODY, 30); y = 1240
    for part in card["src"].split("\n"):
        for l in wrap(d, part, sf, W - 100)[:2]: ctext(d, y, l, sf, GRAY); y += 38
    d.text((W - 90, 30), f"{card['n']}/8", font=font(BODY, 30), fill=GRAY)
    return c, d
def stack(d, x, n, h=28, fill=PAPER, w=260, bottom=900):
    for i in range(n):
        y = bottom - (i + 1) * h; d.rounded_rectangle([x, y, x + w, y + h - 6], radius=9, fill=fill, outline=INK, width=4)
def bars(d, xs, vals, colors, labels, bottom=900, scale=600 / 494, w=240):
    d.line([(100, bottom), (980, bottom)], fill=INK, width=5)
    for x, v, col, lab in zip(xs, vals, colors, labels):
        h = v * scale; d.rectangle([x, bottom - h, x + w, bottom], fill=col)
        f = font(HEAVY, 64); s = f"{v}원"; d.text((x + (w - d.textlength(s, font=f)) / 2, bottom - h + 30), s, font=f, fill="white")
        f2 = font(BODY, 40); d.text((x + (w - d.textlength(lab, font=f2)) / 2, bottom + 14), lab, font=f2, fill=INK)
cards = S["cards"]; out = []
# 1 표지
c, d = base(cards[0]); stack(d, 150, 24); stack(d, 670, 18)
for x, s in [(150, "24개"), (670, "18개")]: ctext(d, 905, s, font(BODY, 40), INK, x, 260)
ctext(d, 420, "?", font(HEAVY, 260), RED, 430, 220); out.append(c)
# 2 막대
c, d = base(cards[1]); bars(d, [230, 610], [494, 573], [RED, (170, 170, 170)], ["18개 묶음", "24개 묶음"], bottom=880, scale=0.95); out.append(c)
# 3 한 그릇
c, d = base(cards[2])
for x, col, lab in [(150, RED, "18개 묶음"), (630, (170, 170, 170), "24개 묶음")]:
    d.pieslice([x, 300, x + 300, 600], 0, 180, fill=PAPER, outline=INK, width=6); d.ellipse([x + 20, 380, x + 280, 470], fill="white", outline=INK, width=4)
    ctext(d, 640, lab, font(BODY, 40), col if col == RED else INK, x, 300)
ctext(d, 760, "약 166원", font(HEAVY, 120), RED); out.append(c)
# 4 옵션 버튼
c, d = base(cards[3])
for x, lab, col in [(230, "6개", RED), (610, "10개", INK)]:
    d.rounded_rectangle([x, 140, x + 240, 230], radius=45, outline=col, width=8); ctext(d, 155, lab, font(HEAVY, 56), col, x, 240)
bars(d, [230, 610], [682, 729], [RED, (170, 170, 170)], ["", ""], bottom=900, scale=0.88); out.append(c)
# 5 선물세트 격자
c, d = base(cards[4]); k = 0
for r in range(7):
    for q in range(7):
        if k >= 43: break
        x, y = 200 + q * 98, 140 + r * 108
        if k < 36: d.rounded_rectangle([x, y, x + 80, y + 88], radius=8, fill=RED)
        else: d.rounded_rectangle([x, y, x + 80, y + 88], radius=8, outline=(170, 170, 170), width=5)
        k += 1
out.append(c)
# 6 PB 가격표
c, d = base(cards[5]); k = 0
for r in range(6):
    for q in range(6):
        x, y = 190 + q * 120, 140 + r * 128; d.rounded_rectangle([x, y, x + 100, y + 108], radius=8, outline=INK, width=4)
        if k < 19: d.rectangle([x + 54, y + 70, x + 90, y + 98], fill=INK)
        else:
            for t in range(0, 36, 12): d.line([(x + 54 + t, y + 70), (x + 60 + t, y + 70)], fill=RED, width=4); d.line([(x + 54 + t, y + 98), (x + 60 + t, y + 98)], fill=RED, width=4)
        k += 1
out.append(c)
# 7 계산법
c, d = base(cards[6])
ctext(d, 250, "가격", font(HEAVY, 130), INK); d.line([(300, 450), (780, 450)], fill=INK, width=14)
ctext(d, 480, "g", font(HEAVY, 150), INK); ctext(d, 720, "× 100", font(HEAVY, 110), RED); out.append(c)
# 8 순환형
c, d = base(cards[7]); stack(d, 150, 24, fill=LG); stack(d, 670, 18, fill=LG)
for x in (150, 670):
    d.rounded_rectangle([x + 60, 915, x + 200, 965], radius=8, fill="white", outline=INK, width=4)
    d.ellipse([x + 30, 895, x + 230, 985], outline=RED, width=8)
out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
tw, th = 360, 450; sh = Image.new("RGB", (4 * (tw + 12) + 12, 2 * (th + 12) + 12), (235, 235, 235))
for i, im in enumerate(out): sh.paste(im.resize((tw, th)), (12 + (i % 4) * (tw + 12), 12 + (i // 4) * (th + 12)))
sh.save(HERE / "한눈에보기.png")
