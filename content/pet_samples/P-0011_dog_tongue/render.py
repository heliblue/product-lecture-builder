# P-0011 강아지 혀 샘플(제휴 없음, 운영자 OK 전). fifth_post_mirror 형식 재사용
import json, math
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[2] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (229, 57, 53); INK = (25, 25, 25); GRAY = (150, 150, 150); PAPER = (250, 247, 240); BLUE = (120, 170, 220)
cards = json.load(open(HERE / "script.json"))["cards"]; N = len(cards)
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, cx=W / 2): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def base(card):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    if card.get("cover"):  # 썸네일(표지): 굵은 글씨 2줄, 피드에서 읽히는 크기
        ctext(d, 900, card["line"], fit(d, card["line"], HEAVY, 120, W - 100), INK)
        ctext(d, 1050, card["punch"], fit(d, card["punch"], HEAVY, 150, W - 100), RED)
        ctext(d, 1250, card["source"], fit(d, card["source"], BODY, 28, W - 100, 20), GRAY)
        d.text((W - 140, 50), f"{card['n']}/{N}", font=font(BODY, 30), fill=GRAY)
        if card.get("badge"):
            bf = font(HEAVY, 64); bw = d.textlength(card["badge"], font=bf)
            d.rounded_rectangle([60, 40, 60 + bw + 60, 140], radius=50, fill=RED)
            d.text((90, 52), card["badge"], font=bf, fill="white")
        if card.get("next"):
            nf = font(BODY, 40); nw = d.textlength(card["next"], font=nf)
            d.rounded_rectangle([W - nw - 110, 1215, W - 50, 1295], radius=40, outline=RED, width=5)
            d.text((W - nw - 80, 1230), card["next"], font=nf, fill=RED)
        return c, d
    ctext(d, 960, card["line"], fit(d, card["line"], BODY, 64, W - 120), INK)
    ctext(d, 1060, card["punch"], fit(d, card["punch"], HEAVY, 110, W - 100), RED)
    if card.get("sub"): ctext(d, 1180, card["sub"], fit(d, card["sub"], BODY, 40, W - 120, 24), INK)
    ctext(d, 1240, card["source"], fit(d, card["source"], BODY, 28, W - 100, 20), GRAY)
    d.text((W - 140, 50), f"{card['n']}/{N}", font=font(BODY, 30), fill=GRAY)
    return c, d
def arc(d, box, a0, a1, w=7, fill=INK): d.arc(box, a0, a1, fill=fill, width=w)
def dog(d, cx, cy, s=1.0):
    # 옆모습 머리(오른쪽 보는) 라인아트
    d.ellipse([cx-170*s, cy-150*s, cx+110*s, cy+120*s], fill=PAPER, outline=INK, width=7)
    d.rounded_rectangle([cx+40*s, cy-20*s, cx+250*s, cy+90*s], radius=int(50*s), fill=PAPER, outline=INK, width=7)
    d.ellipse([cx+215*s, cy-15*s, cx+265*s, cy+30*s], fill=INK)                       # 코
    d.ellipse([cx+20*s, cy-60*s, cx+50*s, cy-30*s], fill=INK)                        # 눈
    d.polygon([(cx-120*s,cy-120*s),(cx-40*s,cy-140*s),(cx-60*s,cy+40*s),(cx-140*s,cy+10*s)], fill=(230,220,200), outline=INK, width=6)  # 귀
    d.line([(cx+90*s, cy+70*s), (cx+240*s, cy+70*s)], fill=INK, width=5)            # 입선
def bowl(d, cx, cy, s=1.0):
    d.ellipse([cx-220*s, cy-40*s, cx+220*s, cy+40*s], fill=BLUE, outline=INK, width=6)
    d.polygon([(cx-220*s,cy),(cx+220*s,cy),(cx+170*s,cy+130*s),(cx-170*s,cy+130*s)], fill=PAPER, outline=INK, width=6)
    d.ellipse([cx-220*s, cy-40*s, cx+220*s, cy+40*s], fill=BLUE, outline=INK, width=6)
def tongue_curl(d, x, y, s=1.0):
    # 아래로 내려가 뒤(왼쪽)로 말린 혀 = J자를 뒤집은 국자 반대
    pts = [(x, y), (x+10*s, y+80*s), (x+5*s, y+160*s)]
    d.line(pts, fill=RED, width=int(26*s), joint="curve")
    arc(d, [x-80*s, y+110*s, x+10*s, y+210*s], 0, 180, int(26*s), RED)
def drops(d, pts, r=16):
    for x, y in pts: d.ellipse([x-r, y-r*1.4, x+r, y+r], fill=BLUE, outline=INK, width=4)
SPL = [(330,560),(260,620),(390,500),(800,560),(870,620),(760,500),(300,760),(850,760),(450,450),(700,450)]
def pic(card, c, d):
    p = card["pic"]
    if p == "hit":
        bowl(d, 540, 640, 1.2); tongue_curl(d, 560, 360, 1.1)
        for r in (60, 110, 160): d.arc([540-r*1.6, 600-r*0.3, 540+r*1.6, 600+r*0.3], 180, 360, fill=INK, width=4)
        drops(d, [(380,470),(700,470),(330,540),(760,540)], 20)
        d.text((640, 300), "탁!", font=font(HEAVY, 120), fill=RED)
    elif p == "cat":
        cx, cy = 420, 330
        d.polygon([(cx-150,cy-60),(cx-110,cy-210),(cx-40,cy-110)], fill=PAPER, outline=INK, width=7)
        d.polygon([(cx+150,cy-60),(cx+110,cy-210),(cx+40,cy-110)], fill=PAPER, outline=INK, width=7)
        d.ellipse([cx-170, cy-140, cx+170, cy+170], fill=PAPER, outline=INK, width=7)
        for ex in (-70, 70): d.arc([cx+ex-25, cy-10, cx+ex+25, cy+30], 200, 340, fill=INK, width=7)
        d.polygon([(cx-15,cy+50),(cx+15,cy+50),(cx,cy+70)], fill=INK)
        for sgn in (-1, 1):
            for dy in (-10, 20): d.line([(cx+sgn*60, cy+70), (cx+sgn*200, cy+70+dy)], fill=INK, width=4)
        d.rounded_rectangle([cx-18, cy+110, cx+18, cy+300], radius=18, fill=RED)
        bowl(d, cx, 700, 1.0)
        d.text((700, 380), "톡", font=font(HEAVY, 110), fill=RED); d.text((780, 520), "톡", font=font(HEAVY, 110), fill=RED)
    elif p == "cover":
        dog(d, 360, 290, 1.0); tongue_curl(d, 560, 370, 0.9); bowl(d, 560, 720, 1.0)
        d.text((820, 160), "?", font=font(HEAVY, 220), fill=RED)
        drops(d, [(330,560),(260,640),(800,560),(870,640),(300,780),(830,780)], 24)
        d.ellipse([170, 830, 950, 880], fill=(225, 238, 250))  # 바닥 물웅덩이
    elif p == "bite":
        dog(d, 380, 250, 1.1)
        d.rounded_rectangle([600, 360, 680, 700], radius=40, fill=BLUE, outline=INK, width=5); bowl(d, 640, 720)
        for dx in (-40, 40): d.line([(640+dx*3, 330), (640+dx, 370)], fill=RED, width=10)
    elif p == "splash":
        bowl(d, 540, 640, 1.1); tongue_curl(d, 560, 330, 1.0); drops(d, SPL, 22)
    elif p == "drink":
        dog(d, 380, 300); tongue_curl(d, 560, 380, 0.9); bowl(d, 560, 700)
        d.text((720, 140), "?", font=font(HEAVY, 200), fill=RED)
    elif p == "curl":
        # 왼쪽: 국자(X), 오른쪽: 말린 혀(O)
        d.line([(170, 300), (330, 520)], fill=INK, width=10); d.ellipse([290, 480, 420, 600], outline=INK, width=10)
        d.line([(160, 260), (440, 640)], fill=RED, width=16); d.line([(440, 260), (160, 640)], fill=RED, width=16)
        ctext(d, 700, "국자", font(BODY, 48), GRAY, cx=300)
        tongue_curl(d, 760, 260, 1.5)
        ctext(d, 700, "실제 혀", font(BODY, 48), RED, cx=760)
    elif p == "column":
        bowl(d, 540, 720)
        d.rounded_rectangle([500, 330, 580, 700], radius=40, fill=BLUE, outline=INK, width=5)  # 물기둥
        tongue_curl(d, 560, 190, 0.9)
        for yy in (250, 300): d.line([(650, yy+60), (650, yy)], fill=INK, width=6); d.polygon([(635, yy+5), (665, yy+5), (650, yy-20)], fill=INK)
        ctext(d, 820, "", font(BODY, 30), INK)
    elif p == "speed":
        for k, yy in enumerate((520, 400, 280)):  # 잔상: 아래(흐림) → 위(진함)
            col = tuple(int(255 - (255 - v) * (0.25 + 0.375 * k)) for v in RED)
            d.line([(540, yy), (550, yy + 80), (545, yy + 160)], fill=col, width=30); d.arc([460, yy + 110, 550, yy + 210], 0, 180, fill=col, width=30)
        for i, xx in enumerate((380, 700)):
            for j in range(3): d.line([(xx + j*30, 330 + j*40), (xx + j*30, 600 + j*40)], fill=INK, width=6)
        bowl(d, 540, 760, 0.9)
    elif p == "phone":
        d.rounded_rectangle([340, 120, 740, 860], radius=50, fill="white", outline=INK, width=9)
        d.rounded_rectangle([370, 190, 710, 760], radius=16, fill=PAPER, outline=INK, width=4)
        dog(d, 470, 380, 0.6); tongue_curl(d, 580, 430, 0.6); bowl(d, 580, 640, 0.6)
        d.rounded_rectangle([390, 205, 560, 255], radius=20, fill=RED); d.text((405, 210), "SLO-MO", font=font(BODY, 30), fill="white")
        d.ellipse([515, 790, 565, 840], outline=INK, width=6)
for card in cards:
    c, d = base(card); pic(card, c, d); c.save(HERE / f"{card['n']:02d}.png")
ims = [Image.open(HERE / f"{i:02d}.png").resize((360, 450)) for i in range(1, N + 1)]
sheet = Image.new("RGB", (360 * N + 20 * (N + 1), 490), (235, 235, 235))
for i, im in enumerate(ims): sheet.paste(im, (20 + i * 380, 20))
sheet.save(HERE / "한눈에보기.png")
