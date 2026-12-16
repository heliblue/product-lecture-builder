# 사이드미러 열선 샘플(제휴, 운영자 OK 전)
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

def mirror(d, cx, cy, s=1.0, frost=False):
    pts=[(cx-230*s,cy-150*s),(cx+190*s,cy-170*s),(cx+230*s,cy+130*s),(cx-200*s,cy+160*s)]
    d.rounded_rectangle([cx-260*s,cy-200*s,cx+260*s,cy+200*s],radius=int(120*s),fill=PAPER,outline=INK,width=7)
    d.rounded_rectangle([cx-215*s,cy-155*s,cx+215*s,cy+155*s],radius=int(90*s),fill="white",outline=INK,width=4)
    d.polygon([(cx+200*s,cy+120*s),(cx+330*s,cy+260*s),(cx+260*s,cy+300*s),(cx+150*s,cy+170*s)],fill=PAPER,outline=INK,width=6)
    if frost:
        import random; random.seed(3)
        for _ in range(60):
            x=cx+random.uniform(-190,190)*s; y=cy+random.uniform(-130,130)*s; r=random.uniform(4,10)*s
            d.line([x-r,y,x+r,y],fill=GRAY,width=3); d.line([x,y-r,x,y+r],fill=GRAY,width=3)
def draw(card, d):
    p=card["pic"]
    if p=="frost":
        mirror(d,500,480,1.05,frost=True)
        d.rounded_rectangle([700,330,860,420],radius=40,fill=PAPER,outline=INK,width=6)
        for i in range(4): d.rounded_rectangle([700+i*38,250,736+i*38,350],radius=18,fill=PAPER,outline=INK,width=5)
        d.line([640,300,700,300],fill=RED,width=8); d.line([630,360,690,360],fill=RED,width=8)
    elif p=="button":
        d.rounded_rectangle([290,260,790,760],radius=90,fill=RED,outline=INK,width=8)
        d.rectangle([400,420,680,600],outline="white",width=10)
        for x in (470,540,610):
            d.line([x,560,x,380],fill="white",width=9); d.polygon([(x-22,390),(x+22,390),(x,350)],fill="white")
    elif p=="wire":
        d.rounded_rectangle([230,230,850,770],radius=110,fill=PAPER,outline=INK,width=7)
        pts=[]; x0,x1=300,780
        for i in range(7):
            y=300+i*65; pts += [(x0,y),(x1,y)] if i%2==0 else [(x1,y),(x0,y)]
        d.line(pts,fill=RED,width=9,joint="curve")
        d.rounded_rectangle([230,230,850,770],radius=110,outline=INK,width=7)
    elif p=="touch":
        mirror(d,470,500,0.95)
        d.rounded_rectangle([700,560,780,860],radius=40,fill=PAPER,outline=INK,width=6)
        d.ellipse([690,520,790,620],fill=PAPER,outline=INK,width=6)
        for i in range(3): d.arc([560+i*45,250,620+i*45,370],200,340,fill=RED,width=7)
    elif p=="manual":
        d.polygon([(160,300),(540,340),(540,840),(160,800)],fill=PAPER,outline=INK)
        d.polygon([(540,340),(920,300),(920,800),(540,840)],fill=PAPER,outline=INK)
        d.line([(160,300),(540,340),(920,300),(920,800),(540,840),(160,800),(160,300)],fill=INK,width=7); d.line([540,340,540,840],fill=INK,width=6)
        for i in range(7):
            y=400+i*55; d.line([210,y,490,y+18],fill=GRAY,width=5)
            if i!=4: d.line([590,y+18,870,y],fill=GRAY,width=5)
        d.line([590,638,870,620],fill=RED,width=26)
out=[]
for card in cards:
    c,d=base(card,ad=True); draw(card,d); out.append(c)
for i,im in enumerate(out,1): im.save(HERE/f"{i:02d}.png")
sheet=Image.new("RGB",(5*270+60,358),"white")
for i,im in enumerate(out): sheet.paste(im.resize((270,338)),(10+i*280,10))
sheet.save(HERE/"한눈에보기.png"); print("ok",len(out))
