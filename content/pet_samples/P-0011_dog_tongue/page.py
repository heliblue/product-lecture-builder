# 회차별 버전을 한 페이지로: 바뀐 곳에 빨간 동그라미 + 번호 + 주석
#   python3 page.py           → 진화_100회.html (1~100회차 전체, 그림 내장 한 페이지)
#   python3 page.py 10 12     → 진화_한페이지.png (구간 PNG)
import json, sys, base64, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
H = Path(__file__).parent; F = H.parents[2] / "tools" / "fonts"
BODY, BOLD, HEAVY = str(F / "Pretendard-Regular.otf"), str(F / "Pretendard-Bold.otf"), str(F / "BlackHanSans-Regular.ttf")
RED, INK, GRAY = (229, 57, 53), (25, 25, 25), (120, 120, 120)
log = json.load(open(H / "rounds.json"))
S = 0.26; TW, TH = int(1080 * S), int(1350 * S); GAP = 16; M = 40
f = lambda p, s: ImageFont.truetype(p, s)
def cards(n): return sorted((H / "versions" / f"v{n:02d}").glob("0*.png"))
def wrap(d, s, fn, w):
    out, line = [], ""
    for ch in s:
        if d.textlength(line + ch, font=fn) > w: out.append(line); line = ch
        else: line += ch
    return out + [line]
def row(n, base, PW):
    cur = cards(n); prev = {p.name: p for p in cards(n - 1)} if not base else {}
    img = Image.new("RGB", (PW, TH + 420), "white"); d = ImageDraw.Draw(img)
    d.text((M, 10), f"v{n:02d}" + ("  (기준: 10회차까지 끝난 상태)" if base else f"  {n}회차"), font=f(HEAVY, 44), fill=INK if base else RED)
    y0 = 80; marks = []
    for i, p in enumerate(cur):
        im = Image.open(p).convert("RGB"); x = M + i * (TW + GAP)
        img.paste(im.resize((TW, TH)), (x, y0)); d.rectangle([x, y0, x + TW, y0 + TH], outline=(220, 220, 220), width=2)
        if base: continue
        q = prev.get(p.name)
        box = (0, 0, 1080, 1350) if q is None else ImageChops.difference(im, Image.open(q).convert("RGB")).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
        if box:
            x0, y1, x1, y2 = [v * S for v in box]; pad = 14
            d.ellipse([x + x0 - pad, y0 + y1 - pad, x + x1 + pad, y0 + y2 + pad], outline=RED, width=5)
            marks.append(i + 1); cx, cy = x + x1 + pad - 6, y0 + y1 - pad
            d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=RED); d.text((cx - 9, cy - 16), str(len(marks)), font=f(BOLD, 28), fill="white")
    ty = y0 + TH + 20
    if not base:
        L = log[str(n)]
        for lab, key, fn, col in (("질문", "q", BOLD, INK), ("답", "a", BODY, INK), ("바꾼 것", "change", BOLD, RED)):
            for line in wrap(d, f"{lab}: {L[key]}", f(fn, 30), PW - 2 * M): d.text((M, ty), line, font=f(fn, 30), fill=col); ty += 42
        note = ("동그라미: " + ", ".join(f"①②③④⑤⑥⑦⑧⑨"[k] + f" {m}번 장" for k, m in enumerate(marks))) if marks else "그림 변화 없음(캡션만 수정)"
        d.text((M, ty), note, font=f(BODY, 26), fill=GRAY); ty += 40
    return img.crop((0, 0, PW, ty + 20))
PW = M * 2 + 8 * TW + 7 * GAP
if len(sys.argv) > 2:
    a, b = int(sys.argv[1]), int(sys.argv[2]); rows = [row(n, n == a, PW) for n in range(a, b + 1)]
    page = Image.new("RGB", (PW, sum(r.height + 30 for r in rows)), (245, 245, 245)); y = 0
    for r in rows: page.paste(r, (0, y)); y += r.height + 30
    page.save(H / "진화_한페이지.png"); print(page.size); sys.exit()
def b64(im, q=72):
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True); return base64.b64encode(buf.getvalue()).decode()
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
parts = []
for k in range(1, 11):
    sheet = next((H / "versions").glob(f"v{k:02d}_*.png")); L = log[str(k)]
    im = Image.open(sheet).convert("RGB"); im = im.resize((PW, int(im.height * PW / im.width)))
    parts.append(f'<section id="r{k}"><h2>{k}회차 <small>(1~10회차는 한눈에보기만 저장돼 동그라미 없음)</small></h2><img loading="lazy" src="data:image/jpeg;base64,{b64(im)}">'
                 f'<p><b>질문</b> {esc(L["q"])}</p><p><b>답</b> {esc(L["a"])}</p><p class="ch"><b>바꾼 것</b> {esc(L["change"])}</p></section>')
for n in range(10, 101):
    parts.append(f'<section id="r{n}"><img loading="lazy" src="data:image/jpeg;base64,{b64(row(n, n == 10, PW))}"></section>')
final = Image.open(H / "한눈에보기.png").convert("RGB")
nav = " ".join(f'<a href="#r{k}">{k}</a>' for k in [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100])
html = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>카드뉴스 100회 진화</title><style>
:root{{--bg:#f3f3f3;--card:#fff;--ink:#191919;--red:#e53935;--muted:#666}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#1b1b1b;--card:#262626;--ink:#eee;--red:#ff6b66;--muted:#aaa}}}}
:root[data-theme="dark"]{{--bg:#1b1b1b;--card:#262626;--ink:#eee;--red:#ff6b66;--muted:#aaa}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:Pretendard,system-ui,sans-serif;line-height:1.55}}
main{{max-width:1100px;margin:0 auto;padding:16px}} h1{{font-size:1.5rem;margin:.4em 0}} nav{{position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:2}}
nav a{{color:var(--red);margin-right:10px;font-weight:700;text-decoration:none}} section{{background:var(--card);border-radius:12px;padding:12px;margin:14px 0;overflow:hidden}}
section img{{width:100%;height:auto;display:block;border-radius:6px}} h2{{font-size:1.1rem;margin:.2em 0 .5em}} small{{color:var(--muted);font-weight:400}} .ch{{color:var(--red)}} p{{margin:.3em 0}}
</style></head><body><main><h1>P-0011 강아지 혀 카드뉴스 · 자문자답 100회 진화</h1>
<p>회차마다 질문(자문) → 답(자답) → 바꾼 것. 11회차부터는 앞 버전과 그림을 자동 비교해 바뀐 곳에 빨간 동그라미와 번호를 쳤습니다. 게시 전 샘플입니다.</p>
<nav>{nav}</nav>
<section><h2>최종(v100)</h2><img src="data:image/jpeg;base64,{b64(final.resize((PW, int(final.height * PW / final.width))), 80)}"></section>
{"".join(parts)}</main></body></html>'''
(H / "진화_100회.html").write_text(html); print(len(html) // 1024, "KB")
