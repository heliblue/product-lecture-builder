# 30분마다: 그 시각까지 끝난 회차를 천 단위로 내린 회차(예: 92,356 → 92,000)의 상태로 카드 이미지를 만들고, 누적 합산 페이지(연속_합산.png)에 한 줄 추가
import json, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
exec(open(Path(__file__).with_name("loop6.py")).read().split("\nprev = json.load")[0])
C = Path(__file__).resolve().parent.parent / "continuous"; st = sorted((C / "states").glob("s*.json"))
last = json.load(open(st[-1])); N = last["n"]; kst = time.strftime("%H:%M", time.gmtime(time.time() + 9 * 3600))
out = C / "snaps" / f"r{N:06d}"; files = render.render(last["state"], out)
done = json.load(open(C / "snaps.json")) if (C / "snaps.json").exists() else []
prevN = done[-1]["n"] if done else 6000
acc = [json.loads(l) for l in open(C / "accepted.jsonl")] if (C / "accepted.jsonl").exists() else []
blk = [a for a in acc if prevN < a["n"] <= N]
prog = [json.loads(l) for l in open(C / "progress.jsonl")] if (C / "progress.jsonl").exists() else []
x_now = prog[-1]["x"] if prog else []
done.append(dict(n=N, kst=kst, changes=[f"{a['n']:,}회 {a['var']}: {a['before']} → {a['after']}" for a in blk], rejected=(N - prevN) - len(blk), x=x_now))
json.dump(done, open(C / "snaps.json", "w"), ensure_ascii=False, indent=1)
# 누적 합산 페이지
F = render.F; f = lambda p, s: ImageFont.truetype(str(F / p), s)
S = 0.2; TW, TH = int(1080 * S), int(1350 * S); G = 12; M = 36; LW = 200; RED = (229, 57, 53)
rows = []; prev_dir = Path(__file__).resolve().parent.parent / "loop06" / "snaps" / "r6000"
for i, d in enumerate(done):
    cur = sorted((C / "snaps" / f"r{d['n']:06d}").glob("0*.png")); pd = prev_dir if i == 0 else C / "snaps" / f"r{done[i-1]['n']:06d}"
    notes = d["changes"] or [f"바뀐 것 없음 — {d['rejected']:,}개 제안 모두 기각(점검표 자동 항목이 이미 모두 O라 더 오를 점수가 없음)"]
    PW = M * 2 + LW + len(cur) * (TW + G); img = Image.new("RGB", (PW, 80 + TH + 20 + 34 * len(notes) + 30), "white"); dr = ImageDraw.Draw(img)
    dr.text((M, 16), f"{d['n']:,}회차  ({d['kst']} KST 기준, 천 단위 내림) · 이번 구간 채택 {len(d['changes'])} / 기각 {d['rejected']:,}", font=f("Pretendard-Bold.otf", 34), fill=RED)
    dr.rounded_rectangle([M, 80, M + LW - 16, 80 + TH], radius=18, fill=RED)
    lab = f"{d['n']//1000:,}천"; lf = f("BlackHanSans-Regular.ttf", 56)
    dr.text((M + (LW - 16 - dr.textlength(lab, font=lf)) / 2, 80 + TH / 2 - 56), lab, font=lf, fill="white")
    dr.text((M + (LW - 16 - dr.textlength("회차", font=f("BlackHanSans-Regular.ttf", 40))) / 2, 80 + TH / 2 + 10), "회차", font=f("BlackHanSans-Regular.ttf", 40), fill="white")
    for j, p in enumerate(cur):
        im = Image.open(p).convert("RGB"); x = M + LW + j * (TW + G); img.paste(im.resize((TW, TH)), (x, 80))
        q = pd / p.name
        box = ImageChops.difference(im, Image.open(q).convert("RGB")).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox() if q.exists() else (0, 0, 1080, 1350)
        if box: x0, y0, x1, y1 = [v * S for v in box]; dr.ellipse([x + x0 - 10, 80 + y0 - 10, x + x1 + 10, 80 + y1 + 10], outline=RED, width=4)
    ty = 80 + TH + 16
    for nl in notes: dr.text((M, ty), "· " + nl, font=f("Pretendard-Regular.otf", 24), fill=(60, 60, 60)); ty += 34
    rows.append(img)
W = max(r.width for r in rows); head = 110
page = Image.new("RGB", (W, head + sum(r.height + 14 for r in rows)), (240, 240, 240)); hd = ImageDraw.Draw(page)
hd.rectangle([0, 0, W, head], fill="white"); hd.text((M, 20), "P-0011 강아지 혀 카드뉴스 · 연속 회차(30분마다, 천 단위 회차)", font=f("Pretendard-Bold.otf", 42), fill=(25, 25, 25))
hd.text((M, 72), "기준 이미지 = 6,000회차(루프 6 끝). 빨간 동그라미 = 앞 컷과 달라진 곳", font=f("Pretendard-Regular.otf", 24), fill=(100, 100, 100))
y = head
for r in rows: page.paste(r, (0, y)); y += r.height + 14
page.save(C / "연속_합산.png"); print(N, kst, len(blk), x_now)
