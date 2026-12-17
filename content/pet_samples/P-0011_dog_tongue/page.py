# 회차별 버전을 한 페이지로: 바뀐 곳에 빨간 동그라미 + 주석. python3 page.py 10 12 → 진화_한페이지.png
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
H = Path(__file__).parent; F = H.parents[2] / "tools" / "fonts"
BODY, BOLD, HEAVY = str(F / "Pretendard-Regular.otf"), str(F / "Pretendard-Bold.otf"), str(F / "BlackHanSans-Regular.ttf")
RED, INK, GRAY = (229, 57, 53), (25, 25, 25), (120, 120, 120)
a, b = int(sys.argv[1]), int(sys.argv[2])
log = json.load(open(H / "rounds.json"))
S = 0.26; TW, TH = int(1080 * S), int(1350 * S); GAP = 16; M = 40
def cards(n): return sorted((H / "versions" / f"v{n:02d}").glob("0*.png"))
ncard = max(len(cards(n)) for n in range(a, b + 1)); PW = M * 2 + ncard * TW + (ncard - 1) * GAP
f = lambda p, s: ImageFont.truetype(p, s)
def wrap(d, s, fn, w):
    out, line = [], ""
    for ch in s:
        if d.textlength(line + ch, font=fn) > w: out.append(line); line = ch
        else: line += ch
    return out + [line]
rows = []
for n in range(a, b + 1):
    cur = cards(n); prev = {p.name: p for p in cards(n - 1)} if n > a else {}
    row = Image.new("RGB", (PW, TH + 400), "white"); d = ImageDraw.Draw(row)
    title = f"v{n:02d}" + ("  (기준)" if n == a else f"  {n}회차")
    d.text((M, 10), title, font=f(HEAVY, 44), fill=RED if n > a else INK)
    y0 = 80; marks = []
    for i, p in enumerate(cur):
        im = Image.open(p).convert("RGB"); x = M + i * (TW + GAP)
        row.paste(im.resize((TW, TH)), (x, y0)); d.rectangle([x, y0, x + TW, y0 + TH], outline=(220, 220, 220), width=2)
        if n > a:
            q = prev.get(p.name)
            box = (0, 0, 1080, 1350) if q is None else ImageChops.difference(im, Image.open(q).convert("RGB")).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
            if box:
                x0, y1, x1, y2 = [v * S for v in box]; pad = 14
                d.ellipse([x + x0 - pad, y0 + y1 - pad, x + x1 + pad, y0 + y2 + pad], outline=RED, width=5)
                marks.append(i + 1)
                cx, cy = x + x1 + pad - 6, y0 + y1 - pad
                d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=RED); d.text((cx - 9, cy - 16), str(len(marks)), font=f(BOLD, 28), fill="white")
    ty = y0 + TH + 20
    if n == a:
        d.text((M, ty), "10회전까지 끝난 상태. 아래부터 회차마다 바뀐 곳에 빨간 동그라미, 번호는 주석 번호", font=f(BODY, 30), fill=GRAY); ty += 50
    else:
        L = log[str(n)]
        for lab, key, fn, col in (("질문", "q", BOLD, INK), ("답", "a", BODY, INK), ("바꾼 것", "change", BOLD, RED)):
            for j, line in enumerate(wrap(d, f"{lab}: {L[key]}", f(fn, 30), PW - 2 * M)):
                d.text((M, ty), line, font=f(fn, 30), fill=col); ty += 42
        d.text((M, ty), "동그라미: " + ", ".join(f"{k}번 장" for k in marks) if marks else "그림 변화 없음", font=f(BODY, 26), fill=GRAY); ty += 40
    rows.append(row.crop((0, 0, PW, ty + 20)))
head = Image.new("RGB", (PW, 130), "white"); hd = ImageDraw.Draw(head)
hd.text((M, 30), f"P-0011 강아지 혀 카드뉴스 · 자문자답 진화 (v{a:02d} → v{b:02d})", font=f(BOLD, 52), fill=INK)
page = Image.new("RGB", (PW, 130 + sum(r.height + 30 for r in rows)), (245, 245, 245)); page.paste(head, (0, 0)); y = 130
for r in rows: page.paste(r, (0, y)); y += r.height + 30
page.save(H / "진화_한페이지.png"); print(page.size)
