"""B3 샘플용(S4 낙서 도구 복사) 임시 그림(손그림 흉내 낙서). 정식 일러스트가 아니다.
이미지 생성 도구가 정해지기 전에 운영자에게 '그림이 들어간 모습'을 보여 주려는 용도.
글자·숫자·로고는 그리지 않는다(글자는 카드 아래 텍스트 영역에만).
실행: python3 draw_sample.py → illust/00.png ... 99.png
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "illust"
OUT.mkdir(exist_ok=True)
W, H = 1000, 820
LINE = (92, 62, 40)      # 고동색 연필선
PAPER = (250, 243, 230)
TAG = (255, 214, 120)    # 가격표 캐릭터(노랑)
BLUSH = (240, 150, 140)
BOX = (214, 170, 120)
BOX2 = (190, 205, 150)
SKY = (170, 200, 220)


def wob(pts, seed, amp=2.5):
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def pencil_line(d, pts, seed=0, width=5, fill=LINE, closed=False):
    if closed:
        pts = pts + [pts[0]]
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 18))
        dense += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n)]
    dense.append(pts[-1])
    for k in range(2):  # 두 번 겹쳐 그어 연필 느낌
        d.line(wob(dense, seed + k * 97), fill=fill, width=width - k * 2, joint="curve")


def hatch_fill(img, poly, color, seed=0, gap=12):
    """면을 칠하지 않고 대각선 빗금으로 채운다."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    layer = Image.new("RGB", img.size, color)
    hat = Image.new("L", img.size, 0)
    hd = ImageDraw.Draw(hat)
    r = random.Random(seed)
    for i in range(-H, W + H, gap):
        hd.line((i + r.uniform(-3, 3), H, i + H + r.uniform(-3, 3), 0), fill=200, width=7)
    base = Image.new("L", img.size, 0)
    ImageDraw.Draw(base).polygon(poly, fill=70)  # 옅은 바탕 + 빗금
    from PIL import ImageChops
    m = ImageChops.multiply(mask, ImageChops.lighter(hat, base))
    img.paste(layer, (0, 0), m)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(img, d, x0, y0, x1, y1, color=BOX, seed=0):
    hatch_fill(img, rect(x0, y0, x1, y1), color, seed)
    pencil_line(d, rect(x0, y0, x1, y1), seed, closed=True)
    pencil_line(d, [(x0 + 12, (y0 + y1) / 2), (x1 - 12, (y0 + y1) / 2)], seed + 3, width=3)


def tag(img, d, cx, cy, s=1.0, mood="smile", seed=0, arms="down"):
    """가격표 캐릭터: 오각형 꼬리표 + 구멍 + 얼굴."""
    w, h = 150 * s, 110 * s
    poly = [(cx - w / 2, cy - h / 2), (cx + w / 2 - 30 * s, cy - h / 2), (cx + w / 2, cy),
            (cx + w / 2 - 30 * s, cy + h / 2), (cx - w / 2, cy + h / 2)]
    hatch_fill(img, poly, TAG, seed, gap=10)
    pencil_line(d, poly, seed, closed=True)
    hx = cx + w / 2 - 34 * s
    d.ellipse((hx - 8 * s, cy - 8 * s, hx + 8 * s, cy + 8 * s), outline=LINE, width=4)
    # 얼굴
    ex = cx - 22 * s
    if mood == "sleep":
        for dx in (-22, 22):
            pencil_line(d, [(ex + dx * s - 10 * s, cy - 8 * s), (ex + dx * s + 10 * s, cy - 8 * s)], seed + dx, width=4)
    else:
        for dx in (-22, 22):
            d.ellipse((ex + dx * s - 7 * s, cy - 16 * s, ex + dx * s + 7 * s, cy - 2 * s), fill=LINE)
    for dx in (-40, 40):
        d.ellipse((ex + dx * s - 11 * s, cy + 4 * s, ex + dx * s + 11 * s, cy + 14 * s), fill=BLUSH)
    if mood in ("smile", "wave"):
        d.arc((ex - 14 * s, cy - 2 * s, ex + 14 * s, cy + 22 * s), 20, 160, fill=LINE, width=4)
    elif mood == "shout":
        d.ellipse((ex - 10 * s, cy + 4 * s, ex + 10 * s, cy + 26 * s), outline=LINE, width=4)
    elif mood == "sleep":
        d.ellipse((ex - 9 * s, cy + 6 * s, ex + 9 * s, cy + 24 * s), outline=LINE, width=4)
    elif mood == "grr":
        pencil_line(d, [(ex - 14 * s, cy + 14 * s), (ex + 14 * s, cy + 14 * s)], seed + 5, width=4)
        pencil_line(d, [(ex - 34 * s, cy - 26 * s), (ex - 12 * s, cy - 18 * s)], seed + 6, width=4)
        pencil_line(d, [(ex + 34 * s, cy - 26 * s), (ex + 12 * s, cy - 18 * s)], seed + 7, width=4)
    # 팔·다리
    lx, rx = cx - w / 2, cx + w / 2 - 30 * s
    if arms == "up":
        pencil_line(d, [(lx, cy), (lx - 40 * s, cy - 50 * s)], seed + 11)
        pencil_line(d, [(rx, cy + 20 * s), (rx + 30 * s, cy - 40 * s)], seed + 12)
    elif arms == "point":
        pencil_line(d, [(lx, cy + 10 * s), (lx - 30 * s, cy + 40 * s)], seed + 11)
        pencil_line(d, [(rx + 10 * s, cy + 18 * s), (rx + 90 * s, cy + 5 * s)], seed + 12)
    else:
        pencil_line(d, [(lx, cy + 10 * s), (lx - 30 * s, cy + 45 * s)], seed + 11)
        pencil_line(d, [(rx, cy + 30 * s), (rx + 25 * s, cy + 60 * s)], seed + 12)
    for dx in (-30, 20):
        pencil_line(d, [(cx + dx * s, cy + h / 2), (cx + dx * s - 6 * s, cy + h / 2 + 40 * s)], seed + dx)


def surprise(d, x, y, seed=0):
    for k in range(3):
        pencil_line(d, [(x + k * 18, y), (x + k * 18 + 10, y - 34)], seed + k, width=4, fill=(220, 160, 40))


def qmark(d, x, y, s=1.0, seed=0):
    pts = [(x + 30 * s * math.cos(a), y - 20 * s + 30 * s * math.sin(a)) for a in [math.pi * (1.1 + t / 10) for t in range(14)]]
    pencil_line(d, pts + [(x, y + 25 * s)], seed, width=7)
    d.ellipse((x - 6 * s, y + 42 * s, x + 6 * s, y + 54 * s), fill=LINE)


def canvas():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    r = random.Random(1)
    for i in range(0, W + H, 26):  # 종이 결
        d.line((i, 0, i - H, H), fill=(244, 235, 218), width=2 + r.randint(0, 2))
    pencil_line(d, [(60, 720), (940, 720)], 99, width=4)  # 선반
    return img, d


def save(img, name):
    img.save(OUT / f"{name}.png")



GERM = (160, 210, 150)
RBC = (225, 95, 85)


def germ(img, d, cx, cy, r=50, mood="smile", seed=0, wave=False):
    """세균 캐릭터: 울퉁불퉁 동그라미 + 짧은 털."""
    rr = random.Random(seed)
    poly = [(cx + (r + rr.uniform(-5, 5)) * math.cos(a / 16 * 2 * math.pi), cy + (r * 0.85 + rr.uniform(-5, 5)) * math.sin(a / 16 * 2 * math.pi)) for a in range(16)]
    hatch_fill(img, poly, GERM, seed, gap=9)
    pencil_line(d, poly, seed, closed=True, width=4)
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2
        pencil_line(d, [(cx + r * math.cos(a), cy + r * 0.85 * math.sin(a)), (cx + (r + 16) * math.cos(a), cy + (r * 0.85 + 16) * math.sin(a))], seed + k, width=3)
    s = r / 50
    for dx in (-15, 15):
        d.ellipse((cx + dx * s - 5 * s, cy - 10 * s, cx + dx * s + 5 * s, cy), fill=LINE)
    for dx in (-28, 28):
        d.ellipse((cx + dx * s - 7 * s, cy + 3 * s, cx + dx * s + 7 * s, cy + 10 * s), fill=BLUSH)
    if mood == "shout":
        d.ellipse((cx - 6 * s, cy + 4 * s, cx + 6 * s, cy + 18 * s), outline=LINE, width=3)
    elif mood == "oops":
        pencil_line(d, [(cx - 10 * s, cy + 12 * s), (cx + 10 * s, cy + 8 * s)], seed + 30, width=3)
        d.ellipse((cx + r * 0.7, cy - r * 0.9, cx + r * 0.7 + 12 * s, cy - r * 0.9 + 18 * s), fill=(120, 170, 220))
    else:
        d.arc((cx - 10 * s, cy, cx + 10 * s, cy + 16 * s), 20, 160, fill=LINE, width=3)
    if wave:
        pencil_line(d, [(cx + r, cy), (cx + r + 30 * s, cy - 35 * s)], seed + 40, width=4)


img, d = canvas()  # 00: 변기 쪽으로 손 흔들며 떠나는 세균들, 남은 하나는 당황
bowl = [(560, 520), (860, 520), (830, 640), (760, 712), (660, 712), (590, 640)]
hatch_fill(img, bowl, (225, 230, 235), 1, gap=14)
pencil_line(d, bowl, 1, closed=True)
pencil_line(d, rect(820, 330, 900, 520), 2, closed=True)
for k, (x, y) in enumerate(((640, 470), (710, 440), (780, 470))):
    germ(img, d, x, y, 30, "smile", 10 + k, wave=True)
germ(img, d, 280, 600, 70, "oops", 20)
save(img, "00")

img, d = canvas()  # 01: 낡은 종이와 돋보기 든 세균
paper = rect(500, 300, 820, 700)
hatch_fill(img, paper, (235, 220, 190), 3, gap=16)
pencil_line(d, paper, 3, closed=True)
for k in range(6):
    pencil_line(d, [(530, 360 + k * 50), (790, 360 + k * 50)], 4 + k, width=2, fill=(170, 150, 130))
germ(img, d, 300, 600, 60, "smile", 21)
d.ellipse((370, 470, 450, 550), outline=LINE, width=6)
pencil_line(d, [(370, 545), (340, 580)], 22, width=7)
save(img, "01")

img, d = canvas()  # 02: 사람 몸 윤곽, 배 부분만 세균으로 북적
pencil_line(d, [(500 - 60 * math.cos(a / 20 * 2 * math.pi) * 1, 170 + 60 * math.sin(a / 20 * 2 * math.pi)) for a in range(20)], 5, closed=True)
body = [(400, 240), (600, 240), (640, 560), (580, 712), (420, 712), (360, 560)]
pencil_line(d, body, 6, closed=True)
for k in range(14):
    r_ = random.Random(k)
    germ(img, d, 430 + r_.uniform(0, 140), 520 + r_.uniform(0, 110), 14, "smile", 30 + k)
save(img, "02")

img, d = canvas()  # 03: 거의 수평인 시소, 한쪽 세균 무리 다른 쪽 세포 무리
pencil_line(d, [(470, 712), (500, 600), (530, 712)], 7, width=5)
pencil_line(d, [(150, 610), (850, 590)], 8, width=8)
for k in range(4):
    germ(img, d, 200 + k * 60, 560 - (k % 2) * 30, 26, "smile", 40 + k)
for k in range(4):
    x = 640 + k * 55
    d.ellipse((x, 520 - (k % 2) * 30, x + 50, 560 - (k % 2) * 30), fill=RBC, outline=LINE, width=4)
save(img, "03")

img, d = canvas()  # 04: 적혈구가 줄지어 흐르고 세균이 센다
pencil_line(d, [(80, 360), (920, 300)], 9, width=4)
pencil_line(d, [(80, 520), (920, 460)], 10, width=4)
for k in range(9):
    x = 110 + k * 90
    y = 420 - k * 7
    d.ellipse((x, y - 22, x + 70, y + 22), fill=RBC, outline=LINE, width=4)
    d.ellipse((x + 22, y - 7, x + 48, y + 7), outline=(170, 60, 60), width=3)
germ(img, d, 250, 640, 50, "shout", 50)
save(img, "04")

img, d = canvas()  # 05: 저울 위 작은 세균 덩어리, 머쓱
hatch_fill(img, rect(520, 620, 820, 712), (200, 200, 200), 11)
pencil_line(d, rect(520, 620, 820, 712), 11, closed=True)
pencil_line(d, [(560, 600), (780, 600)], 12, width=6)
germ(img, d, 670, 560, 36, "smile", 51)
germ(img, d, 300, 620, 60, "oops", 52)
save(img, "05")

img, d = canvas()  # 99: 펼친 책 위에서 지우개 든 세균
book = [(200, 420), (500, 460), (800, 420), (800, 700), (500, 712), (200, 700)]
hatch_fill(img, book, (245, 240, 225), 13, gap=16)
pencil_line(d, book, 13, closed=True)
pencil_line(d, [(500, 460), (500, 712)], 14, width=4)
for k in range(4):
    pencil_line(d, [(560, 510 + k * 45), (760, 500 + k * 45)], 15 + k, width=2, fill=(170, 150, 130))
germ(img, d, 350, 330, 80, "smile", 60, wave=True)
hatch_fill(img, rect(440, 230, 520, 280), (240, 170, 180), 61)
pencil_line(d, rect(440, 230, 520, 280), 61, closed=True, width=4)
save(img, "99")
print("ok")
