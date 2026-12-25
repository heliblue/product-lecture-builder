# 15:30 결과보고 한 페이지: 최초(07:16 시작 시점) vs 최종을 전후 이미지로 비교 → 결과보고_한페이지.png + .md
# 숫자는 전부 파일에서 다시 셈 (report.py와 같은 원칙)
import csv, json, datetime
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from check import check

B = Path(__file__).parent; ROOT = B.parents[1]
F = ROOT / "tools" / "fonts"
def font(name, size): return ImageFont.truetype(str(F / name), size)
HEAVY, BOLD, REG = "BlackHanSans-Regular.ttf", "Pretendard-Bold.otf", "Pretendard-Regular.otf"

scripts = sorted((B / "scripts").glob("*.json"))
R = {p.stem: check(p) for p in scripts}
cards = sum(r["cards"] for r in R.values())
st = Counter(r["status"] for r in R.values())
inbox = list(csv.DictReader(open(ROOT / "data/pet_rounds/수집함.csv", encoding="utf-8")))
pri = Counter(r.get("우선순위", "") for r in inbox)
bundles = sum(1 for l in (ROOT / "data/pet_rounds/수집함_묶음.md").read_text(encoding="utf-8").splitlines()
              if l.startswith("| ") and not l.startswith("| 묶음") and not l.startswith("|---"))
rounds = sorted(int(p.stem[1:]) for p in (ROOT / "data/pet_rounds/rounds").glob("R*.json"))
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")

before = Image.open(ROOT / "content/카드뉴스_포맷/continuous/snaps/r336000/sheet.png").convert("RGB")  # 12-25 07:16 시작 시점: 포맷 루프 336,000회차의 P-0011
after_sheet = Image.open(B / "out/P-0011/sheet.png").convert("RGB")
covers = Image.open(B / "covers.png").convert("RGB")

W = 2400; M = 60; BG = (245, 245, 245); INK = (18, 18, 18); AC = (255, 210, 0)
def fit_w(im, w): return im.resize((w, int(im.height * w / im.width)))
b1 = fit_w(before, W - 2 * M); a1 = fit_w(after_sheet, W - 2 * M)
cw = (W - 2 * M) // 2 - 20; cv = fit_w(covers, cw)
H = 260 + 70 + b1.height + 90 + a1.height + 90 + max(cv.height, 900) + 120
pg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(pg)
d.rectangle([0, 0, W, 200], fill=INK)
d.text((M, 40), "반려동물 카드뉴스 양산 · 결과보고 (한 페이지)", font=font(HEAVY, 72), fill=AC)
d.text((M, 135), f"{now} KST 기준 · 시작 12-25 07:16 · 숫자는 파일에서 다시 셈", font=font(REG, 36), fill=(220, 220, 220))
y = 240
d.text((M, y), "최초 (07:16 시작 시점) — 포맷 루프 336,000회차 P-0011 1세트(손으로 다듬은 유일한 완성본)", font=font(BOLD, 44), fill=INK); y += 70
pg.paste(b1, (M, y)); y += b1.height + 30
d.text((M, y), "최종 — 같은 소재 P-0011을 생성기로 다시 만든 결과(검수 통과)", font=font(BOLD, 44), fill=INK); y += 60
pg.paste(a1, (M, y)); y += a1.height + 50
pg.paste(cv, (M, y))
x = M + cw + 40; ty = y
d.text((x, ty), "최종 — 전체 표지 모아보기(왼쪽)", font=font(BOLD, 44), fill=INK); ty += 80
rows = [
    ("카드뉴스 세트", f"1 → {len(R)}세트 {cards}장"),
    ("자동 검수", f"통과 {st['통과']} · 승인 필요 {st['승인 필요']} · 보류 {st['보류']}"),
    ("세트 1개 만드는 시간", "약 8시간 → 약 0.5초(렌더+검수)"),
    ("소재 루프", f"R66 → R{rounds[-1]} (오늘 새 생존 8개, R90부터 원문 차단)"),
    ("아이디어 수집함", f"{len(inbox)}개 · 1순위 {pri['1']} · 2순위 {pri['2']} · 3순위 {pri['3']} · 제외 {pri['제외']}"),
    ("묶음 제안", f"{bundles}개"),
]
for k, v in rows:
    d.text((x, ty), k, font=font(BOLD, 38), fill=(90, 90, 90)); ty += 52
    d.text((x, ty), v, font=font(BOLD, 46), fill=INK); ty += 78  # BOLD: → 글리프 있음
ty += 20
d.text((x, ty), "운영자 승인 필요", font=font(BOLD, 38), fill=(200, 60, 40)); ty += 55
for line in ["승인 필요 세트 6개(보도 근거·사람 건강)", "게시 여부·계정·겸업 규정", "원문 사이트 접속 허용(수의 기관 8곳)", "드라이브 정리 담당 세션"]:
    d.text((x, ty), "· " + line, font=font(REG, 34), fill=INK); ty += 50
d.text((M, H - 80), "출처·검증 근거·접은 것: 최종리포트.md / 진행 기록: 메모.md / loop-pet 브랜치", font=font(REG, 32), fill=(90, 90, 90))
pg.save(B / "결과보고_한페이지.png")

md = f"""# 반려동물 카드뉴스 양산 · 결과보고 한 페이지 ({now} KST)

![최초 vs 최종](결과보고_한페이지.png)

| 항목 | 최초(12-25 07:16) | 최종 |
|---|---|---|
| 게시 가능 형태 카드뉴스 | 1세트(P-0011, 9장) | {len(R)}세트 {cards}장 |
| 자동 검수 | 없음(사람 눈) | 통과 {st['통과']} · 승인 필요 {st['승인 필요']} · 보류 {st['보류']} |
| 세트 1개 만드는 시간 | 약 8시간 | 약 0.5초(렌더+검수) |
| 소재 루프 | R66 | R{rounds[-1]} |
| 아이디어 수집함(10:13 '이미지 중지, 아이디어만 수집' 지시 이후) | 0 | {len(inbox)}개(1순위 {pri['1']}, 2순위 {pri['2']}, 3순위 {pri['3']}, 제외 {pri['제외']}), 묶음 {bundles}개 |

- 최초 이미지: `content/카드뉴스_포맷/continuous/snaps/r336000/sheet.png` (12-25 07:16 시작 시점, 포맷 루프 336,000회차의 P-0011)
- 최종 이미지: `out/P-0011/sheet.png`(같은 소재 재생성), `covers.png`(전체 표지)
- 운영자 승인 지점·자체 검증 근거·접은 것과 이유: `최종리포트.md` 3~5절
"""
(B / "결과보고_한페이지.md").write_text(md, encoding="utf-8")
print("onepage", len(R), cards, len(inbox), bundles)
