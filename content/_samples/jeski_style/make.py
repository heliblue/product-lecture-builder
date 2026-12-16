# 이제석식 기법(사물 재해석·병치·한 줄 카피·여백)을 우리 주제에 적용한 시안. 작품을 베끼지 않고 기법만 차용.
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
F = Path(__file__).resolve().parents[3] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (200, 30, 40); INK = (25, 25, 25); GRAY = (150, 150, 150)
def font(p, s): return ImageFont.truetype(p, s)
def ctext(d, y, s, fnt, fill):
    w = d.textlength(s, font=fnt); d.text(((W - w) / 2, y), s, font=fnt, fill=fill)
def dashed_rect(d, box, color, width=8, dash=34, gap=22):
    x0, y0, x1, y1 = box
    for (a, b, horiz, fixed) in [(x0, x1, True, y0), (x0, x1, True, y1), (y0, y1, False, x0), (y0, y1, False, x1)]:
        p = a
        while p < b:
            q = min(p + dash, b)
            d.line([(p, fixed), (q, fixed)] if horiz else [(fixed, p), (fixed, q)], fill=color, width=width)
            p += dash + gap
out = Path(__file__).parent

# 1) 경량칸막이: 벽 위에 점선 문 하나. 사물 재해석
c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
d.rectangle([0, 0, W, 980], fill=(232, 228, 220))
for y in range(60, 980, 120): d.line([(0, y), (W, y)], fill=(215, 210, 200), width=3)
dashed_rect(d, (330, 260, 750, 980), RED, width=10)
d.ellipse([690, 600, 720, 630], fill=RED)
ctext(d, 1040, "벽인 줄 알았지?", font(HEAVY, 96), INK)
ctext(d, 1160, "발로 차면 열리는 옆집 쪽 비상문", font(BODY, 44), RED)
c.save(out / "jeski_B8.png")

# 2) 근일점: 한겨울 지구 바로 옆 태양. 병치(추위 vs 거리)
c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
d.ellipse([-520, 120, 380, 1020], fill=(255, 170, 40))
d.ellipse([470, 470, 670, 670], fill=(70, 130, 210))
d.rectangle([470, 600, 670, 640], fill=RED)  # 목도리
for x, y in [(760, 380), (850, 520), (780, 700), (900, 800)]:
    d.line([(x - 22, y), (x + 22, y)], fill=GRAY, width=6); d.line([(x, y - 22), (x, y + 22)], fill=GRAY, width=6)
ctext(d, 1060, "제일 추운 날", font(HEAVY, 96), INK)
ctext(d, 1180, "태양은 제일 가까이 있다", font(BODY, 48), RED)
c.save(out / "jeski_B1.png")

# 3) 수습 90%: 숫자 하나를 지우는 손글씨. 반전
c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
ctext(d, 260, "90%", font(HEAVY, 380), INK)
d.line([(170, 470), (910, 400)], fill=RED, width=26)
ctext(d, 720, "전액", font(HEAVY, 200), RED)
ctext(d, 1060, "수습이라도", font(HEAVY, 96), INK)
ctext(d, 1180, "1년 미만 계약이면 감액 불가", font(BODY, 44), GRAY)
c.save(out / "jeski_J1.png")

# 한눈에보기
imgs = [Image.open(out / n) for n in ["jeski_B8.png", "jeski_B1.png", "jeski_J1.png"]]
s = Image.new("RGB", (W * 3 + 80, H + 40), (240, 240, 240))
for i, im in enumerate(imgs): s.paste(im, (20 + i * (W + 20), 20))
s.resize((s.width // 2, s.height // 2)).save(out / "한눈에보기.png")

# 4) S4 즉석밥: 수치 비례 시각 변형(차용 #2) + 순환형 마지막 장(#14). 수치는 S4 원고의 출처값(2024.12 소비자단체 모니터링)만 사용
def stack(d, x, n, h, color):
    for i in range(n):
        y = 960 - (i + 1) * h
        d.rounded_rectangle([x, y, x + 260, y + h - 6], radius=10, fill=color, outline=INK, width=4)
c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
stack(d, 170, 24, 30, (245, 240, 230)); stack(d, 650, 18, 30, (245, 240, 230))
ctext_x = lambda s, x, y, fnt, fill: d.text((x + 130 - d.textlength(s, font=fnt) / 2, y), s, font=fnt, fill=fill)
ctext_x("24개 · 573원", 170, 975, font(BODY, 40), INK); ctext_x("18개 · 494원", 650, 975, font(BODY, 40), RED)
ctext(d, 80, "높이 쌓을수록 쌀까?", font(HEAVY, 92), INK)
ctext(d, 1080, "작은 묶음이 더 쌌다", font(HEAVY, 88), RED)
ctext(d, 1200, "즉석밥 210g, 100g당 가격 · 2024.12 소비자단체 조사 당시", font(BODY, 34), GRAY)
c.save(out / "jeski_S4_cover.png")
c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
stack(d, 170, 24, 30, (235, 235, 235)); stack(d, 650, 18, 30, (235, 235, 235))
d.ellipse([560, 330, 1000, 1020], outline=RED, width=14)
ctext(d, 80, "다시 첫 장으로", font(HEAVY, 92), INK)
ctext(d, 1080, "이제 높이 말고", font(HEAVY, 80), INK)
ctext(d, 1190, "가격표 구석 숫자부터", font(HEAVY, 80), RED)
c.save(out / "jeski_S4_final.png")
imgs = [Image.open(out / n) for n in ["jeski_B8.png", "jeski_B1.png", "jeski_J1.png", "jeski_S4_cover.png", "jeski_S4_final.png"]]
s = Image.new("RGB", (W * 5 + 120, H + 40), (240, 240, 240))
for i, im in enumerate(imgs): s.paste(im, (20 + i * (W + 20), 20))
s.resize((s.width // 3, s.height // 3)).save(out / "한눈에보기.png")
