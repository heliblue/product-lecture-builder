# P-0011 강아지 혀 샘플(제휴 없음, 운영자 OK 전). fifth_post_mirror 형식 재사용
import json, math
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[2] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (229, 57, 53); INK = (25, 25, 25); GRAY = (150, 150, 150); PAPER = (250, 247, 240); BLUE = (95, 150, 215)
_S = json.load(open(HERE / "script.json")); cards = _S["cards"]; N = len(cards)
ST = dict(gray=[150,150,150], src_size=28, line_size=64, punch_size=110, cover_line_size=120, cover_punch_size=150,
          pagenum=True, next_size=40, badge_size=64, bowl_shadow=False, eye_shine=False, nose_shine=False, ripple_w=4,
          col_arrow="small", col_ssuk=False, bite_text="", bite_marks=True, cat_column=False, cat_tok_size=110, tak_size=120,
          phone_zoom=False, puddle=[225,238,250], src_prefix="", punch_hl=False, cover_qmark=True, drop_w=4, ear=[230,220,200],
          line_color=[25,25,25], speed_lines=3, src_color=None)
ST.update(_S.get("style", {})); GRAY = tuple(ST["gray"])
def src_text(s): return (ST["src_prefix"] + s) if s and ST["src_prefix"] and not s.startswith(ST["src_prefix"]) else s
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, cx=W / 2): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def base(card):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    if card.get("cover"):  # 썸네일(표지): 굵은 글씨 2줄, 피드에서 읽히는 크기
        ctext(d, 900, card["line"], fit(d, card["line"], HEAVY, ST["cover_line_size"], W - 100), tuple(ST["line_color"]))
        pf = fit(d, card["punch"], HEAVY, ST["cover_punch_size"], W - 100)
        if card.get("hl", ST["punch_hl"]): hl(d, card["punch"], pf, 1050)
        ctext(d, 1050, card["punch"], pf, RED)
        if card.get("source"): ctext(d, 1250, src_text(card["source"]), fit(d, src_text(card["source"]), BODY, ST["src_size"], W - 100, 20), GRAY)
        common(card, d)
        if card.get("next"):
            nf = font(BODY, ST["next_size"]); nw = d.textlength(card["next"], font=nf); hh = ST["next_size"] * 2
            d.rounded_rectangle([W - nw - 110, 1295 - hh, W - 50, 1295], radius=hh // 2, fill=INK)
            d.text((W - nw - 80, 1295 - hh + ST["next_size"] * 0.38), card["next"], font=nf, fill="white")
        return c, d
    ctext(d, 960, card["line"], fit(d, card["line"], BODY, ST["line_size"], W - 120), tuple(ST["line_color"]))
    pf = fit(d, card["punch"], HEAVY, ST["punch_size"], W - 100)
    if card.get("hl", ST["punch_hl"]): hl(d, card["punch"], pf, 1060)
    ctext(d, 1060, card["punch"], pf, RED)
    if card.get("sub"): ctext(d, 1180, card["sub"], fit(d, card["sub"], BODY, 40, W - 120, 24), INK)
    if card.get("source"): ctext(d, 1240, src_text(card["source"]), fit(d, src_text(card["source"]), BODY, ST["src_size"], W - 100, 20), GRAY)
    common(card, d)
    return c, d
def hl(d, s, f, y):
    w = d.textlength(s, font=f); h = f.size
    d.rectangle([W / 2 - w / 2 - 12, y + h * 0.45, W / 2 + w / 2 + 12, y + h * 1.05], fill=(255, 236, 140))
def common(card, d):
    if ST["pagenum"]: d.text((W - 140, 50), f"{card['n']}/{N}", font=font(BODY, 30), fill=GRAY)
    if card.get("badge"):
        bs = ST["badge_size"]; bf = font(HEAVY, bs); bw = d.textlength(card["badge"], font=bf)
        d.rounded_rectangle([60, 40, 60 + bw + 60, 40 + bs * 1.56], radius=bs * 0.78, fill=RED)
        d.text((90, 40 + bs * 0.19), card["badge"], font=bf, fill="white")
def arc(d, box, a0, a1, w=7, fill=INK): d.arc(box, a0, a1, fill=fill, width=w)
def dog(d, cx, cy, s=1.0):
    # 옆모습 머리(오른쪽 보는) 라인아트
    d.ellipse([cx-170*s, cy-150*s, cx+110*s, cy+120*s], fill=PAPER, outline=INK, width=7)
    d.rounded_rectangle([cx+40*s, cy-20*s, cx+250*s, cy+90*s], radius=int(50*s), fill=PAPER, outline=INK, width=7)
    d.ellipse([cx+215*s, cy-15*s, cx+265*s, cy+30*s], fill=INK)                       # 코
    d.ellipse([cx+20*s, cy-60*s, cx+50*s, cy-30*s], fill=INK)                        # 눈
    d.polygon([(cx-120*s,cy-120*s),(cx-40*s,cy-140*s),(cx-60*s,cy+40*s),(cx-140*s,cy+10*s)], fill=tuple(ST["ear"]), outline=INK, width=6)  # 귀
    if ST["eye_shine"]: d.ellipse([cx+36*s, cy-55*s, cx+45*s, cy-46*s], fill="white")
    if ST["nose_shine"]: d.ellipse([cx+228*s, cy-8*s, cx+242*s, cy+4*s], fill="white")
    d.line([(cx+90*s, cy+70*s), (cx+240*s, cy+70*s)], fill=INK, width=5)            # 입선
    d.arc([cx+60*s, cy+40*s, cx+110*s, cy+80*s], 20, 110, fill=INK, width=5)       # 입꼬리
def bowl(d, cx, cy, s=1.0):
    if ST["bowl_shadow"]: d.ellipse([cx-210*s, cy+110*s, cx+210*s, cy+160*s], fill=(230, 230, 230))
    d.ellipse([cx-220*s, cy-40*s, cx+220*s, cy+40*s], fill=BLUE, outline=INK, width=6)
    d.polygon([(cx-220*s,cy),(cx+220*s,cy),(cx+170*s,cy+130*s),(cx-170*s,cy+130*s)], fill=PAPER, outline=INK, width=6)
    d.ellipse([cx-220*s, cy-40*s, cx+220*s, cy+40*s], fill=BLUE, outline=INK, width=6)
def tongue_curl(d, x, y, s=1.0):
    # 아래로 내려가 뒤(왼쪽)로 말린 혀 = J자를 뒤집은 국자 반대
    pts = [(x, y), (x+10*s, y+80*s), (x+5*s, y+160*s)]
    d.line(pts, fill=RED, width=int(26*s), joint="curve")
    arc(d, [x-80*s, y+110*s, x+10*s, y+210*s], 0, 180, int(26*s), RED)
def drops(d, pts, r=16):
    for x, y in pts: d.ellipse([x-r, y-r*1.4, x+r, y+r], fill=BLUE, outline=INK, width=ST["drop_w"])
SPL = [(330,560),(260,620),(390,500),(800,560),(870,620),(760,500),(300,760),(850,760),(450,450),(700,450)]
def pic(card, c, d):
    p = card["pic"]
    if p == "hit":
        bowl(d, 540, 640, 1.2); tongue_curl(d, 560, 410, 1.1)
        for r in (60, 110, 160): d.arc([540-r*1.6, 600-r*0.3, 540+r*1.6, 600+r*0.3], 180, 360, fill=INK, width=ST["ripple_w"])
        drops(d, [(380,500),(720,500)], 22)
        d.text((640, 300), "탁!", font=font(HEAVY, ST["tak_size"]), fill=INK)
    elif p == "cat":
        cx, cy = 420, 330
        d.polygon([(cx-150,cy-60),(cx-110,cy-210),(cx-40,cy-110)], fill=PAPER, outline=INK, width=7)
        d.polygon([(cx+150,cy-60),(cx+110,cy-210),(cx+40,cy-110)], fill=PAPER, outline=INK, width=7)
        d.polygon([(cx-125,cy-80),(cx-108,cy-170),(cx-65,cy-115)], fill=(245,200,200)); d.polygon([(cx+125,cy-80),(cx+108,cy-170),(cx+65,cy-115)], fill=(245,200,200))
        d.ellipse([cx-170, cy-140, cx+170, cy+170], fill=PAPER, outline=INK, width=7)
        for ex in (-70, 70): d.arc([cx+ex-25, cy-10, cx+ex+25, cy+30], 200, 340, fill=INK, width=7)
        d.polygon([(cx-15,cy+50),(cx+15,cy+50),(cx,cy+70)], fill=INK)
        for sgn in (-1, 1):
            for dy in (-10, 20): d.line([(cx+sgn*60, cy+70), (cx+sgn*200, cy+70+dy)], fill=INK, width=4)
        d.rounded_rectangle([cx-18, cy+110, cx+18, cy+300], radius=18, fill=RED)
        if ST["cat_column"]: d.rounded_rectangle([cx-10, cy+300, cx+10, 662], radius=8, fill=BLUE, outline=INK, width=3)
        bowl(d, cx, 700, 1.0)
        tk = ST["cat_tok_size"]; d.text((700, 380), "톡", font=font(HEAVY, tk), fill=INK); d.text((780, 520), "톡", font=font(HEAVY, tk), fill=INK)
    elif p == "cover":
        dog(d, 360, 290, 1.0); tongue_curl(d, 560, 370, 1.2); bowl(d, 560, 660, 1.0)
        if ST["cover_qmark"]: d.text((800, 190), "?", font=font(HEAVY, 260), fill=RED)
        drops(d, [(330,560),(260,640),(800,560),(870,640),(300,780),(830,780)], 24)
        d.ellipse([120, 800, 1000, 890], fill=tuple(ST["puddle"]))  # 바닥 물웅덩이
    elif p == "bite":
        dog(d, 400, 260, 0.95)
        d.rounded_rectangle([600, 360, 680, 700], radius=40, fill=BLUE, outline=INK, width=5); bowl(d, 640, 720)
        if ST["bite_marks"]:
            for dx in (-40, 40): d.line([(640+dx*3, 330), (640+dx, 370)], fill=RED, width=10)
        if ST["bite_text"]: d.text((790, 330), ST["bite_text"], font=font(HEAVY, 100), fill=INK)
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
        if ST["col_arrow"] == "big":
            d.line([(700, 520), (700, 260)], fill=INK, width=14); d.polygon([(668, 275), (732, 275), (700, 215)], fill=INK)
        else:
            for yy in (250, 300): d.line([(650, yy+60), (650, yy)], fill=INK, width=6); d.polygon([(635, yy+5), (665, yy+5), (650, yy-20)], fill=INK)
        if ST["col_ssuk"]: d.text((780, 380), "쑥", font=font(HEAVY, 100), fill=INK)
        ctext(d, 820, "", font(BODY, 30), INK)
    elif p == "speed":
        for k, yy in enumerate((520, 400, 280)):  # 잔상: 아래(흐림) → 위(진함)
            col = tuple(int(255 - (255 - v) * (0.4 + 0.3 * k)) for v in RED)
            d.line([(540, yy), (550, yy + 80), (545, yy + 160)], fill=col, width=30); d.arc([460, yy + 110, 550, yy + 210], 0, 180, fill=col, width=30)
        for i, xx in enumerate((380, 700)):
            for j in range(ST["speed_lines"]): d.line([(xx + j*30, 330 + j*40), (xx + j*30, 600 + j*40)], fill=INK, width=6)
        bowl(d, 540, 760, 0.9)
    elif p == "note":
        d.rounded_rectangle([300, 140, 780, 820], radius=30, fill=PAPER, outline=INK, width=8)
        d.rounded_rectangle([440, 110, 640, 180], radius=20, fill=INK)
        for k, yy in enumerate((300, 420, 540, 660)):
            d.line([(370, yy), (710 if k % 2 == 0 else 620, yy)], fill=GRAY, width=10)
        d.text((470, 470), "19", font=font(HEAVY, 220), fill=RED)
    elif p == "comment":
        d.rounded_rectangle([200, 220, 880, 680], radius=80, fill=PAPER, outline=INK, width=8)
        d.polygon([(330, 670), (300, 820), (450, 678)], fill=PAPER, outline=INK, width=8); d.line([(334, 676), (446, 676)], fill=PAPER, width=10)
        d.text((470, 300), "?", font=font(HEAVY, 260), fill=RED)
    elif p == "phone":
        d.rounded_rectangle([340, 120, 740, 860], radius=50, fill="white", outline=INK, width=9)
        d.rounded_rectangle([370, 190, 710, 760], radius=16, fill=PAPER, outline=INK, width=4)
        if ST["phone_zoom"]:
            tongue_curl(d, 560, 300, 1.6); bowl(d, 540, 660, 0.6)
        else:
            dog(d, 470, 380, 0.6); tongue_curl(d, 580, 430, 0.6); bowl(d, 580, 640, 0.6)
        d.rounded_rectangle([390, 205, 560, 255], radius=20, fill=RED); d.text((405, 210), "슬로모션", font=font(BODY, 30), fill="white")
        d.ellipse([515, 790, 565, 840], outline=INK, width=6)
        d.ellipse([650, 215, 680, 245], fill=RED)
for card in cards:
    c, d = base(card); pic(card, c, d); c.save(HERE / f"{card['n']:02d}.png")
ims = [Image.open(HERE / f"{i:02d}.png").resize((360, 450)) for i in range(1, N + 1)]
sheet = Image.new("RGB", (360 * N + 20 * (N + 1), 490), (235, 235, 235))
for i, im in enumerate(ims): sheet.paste(im, (20 + i * 380, 20))
sheet.save(HERE / "한눈에보기.png")
