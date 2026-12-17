# 루프 6(5001~6000회차): 13~76번 중점 2차. 추정치로 재던 디자인 항목을 실제 렌더 픽셀로 재고, 강조·CTA 개수를 엄격히 셈
import json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import engine, content, report, render
exec(open(Path(__file__).with_name("loop5.py")).read().split("\nprev = json.load")[0])
H = Path(__file__).resolve().parent
QA6 = [
 ("52·53·56. 여백·안전 영역·그림-글 겹침을 '추정 공식'으로 쟀다. 실제 그림과 맞나?", "실제 렌더 픽셀로 측정: 바탕색 픽셀 40% 이상, 상단 띠 밖 내용은 가장자리 80px 안, 글 상자와 그림 상자가 겹치지 않음"),
 ("43. 강조가 장당 1곳뿐인가? 표지는 노란 배지 + 노란 부제 = 2곳", "배지를 채움 대신 테두리로 바꾸는 변수 추가 → 노란 채움은 강조 문구 1곳만"),
 ("67. 마지막 장 CTA 1개? '저장' 배지 + '찍어 봐' = 2개", "마지막 장 '저장' 배지를 끄는 변수 추가(저장 유도는 8장 '저장용 한 장 정리'가 맡음)"),
]
_cache = {}
def px(s, cs):
    key = hashlib.md5(json.dumps(s, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    if key in _cache: return _cache[key]
    out = Path("/tmp/claude-0/s/991407829236/scratchpad/px") / key; files = render.render(s, out)
    bg = np.array(engine.PALETTES[s["palette"]][0]); ws, safe = [], True
    for f in files:
        a = np.asarray(Image.open(f).convert("RGB")).astype(int); diff = np.abs(a - bg).sum(2) > 30
        body = diff[112 if s["header"] else 0:, :]  # 상단 띠(0~111px)는 가장자리까지 채우는 디자인이라 제외
        ws.append(1 - body.mean())
        ys, xs = np.nonzero(body)
        if len(xs) and (xs.min() < s["margin"] - 2 or xs.max() > 1080 - s["margin"] + 2): safe = False
    _cache[key] = (min(ws), safe); return _cache[key]
_s5 = engine.score
def score6(s):
    r = _s5(s); cs = engine.cards(s)
    w, safe = px(s, cs)
    r[52] = w >= 0.40; r[53] = r[53] and safe
    r[43] = s.get("badge_style") == "outline" or not any(c["badge"] for c in cs)
    r[67] = r[67] and not cs[-1]["badge"]
    return r
engine.score = score6
def phase6(n): return "이미지 형태" if n <= 500 else "구도"
engine.phase_of = phase6
_o5 = engine.ops_for
def ops6(ph):
    O = _o5(ph)
    if ph == "이미지 형태": O += [("badge_style", ["fill", "outline"]), ("cta_badge", [True, False])]
    return O
engine.ops_for = ops6
engine.LABEL.update(badge_style="배지 모양(채움/테두리)", cta_badge="마지막 장 '저장' 배지")
prev = json.load(open(H.parent / "loop05" / "log.json"))["final"]
prev.setdefault("badge_style", "fill"); prev.setdefault("cta_badge", True)
print("시작 X:", [k for k, v in engine.score(prev).items() if not v], px(prev, None))
log, snaps = engine.run(1000, seed=23, start=prev, offset=5000)
snaps = {k + 5000: v for k, v in snaps.items()}
o = report.make(6, log, snaps, 5000, "P-0011 강아지 혀 카드뉴스 · 루프 6 (5001~6000회차, 13~76번 중점 2차·픽셀 측정)", H.parent / "loop06")
md = H.parent / "loop06" / "결과_루프06.md"; t = md.read_text().split("\n")
t[1:1] = ["", "## 루프 6 자문자답 (13~76번 중점 2차)", ""] + [f"- 자문: {q}  → 자답: {a}" for q, a in QA6]
md.write_text("\n".join(t))
fin = json.load(open(H.parent / "loop06" / "log.json"))["final"]
print(o, log[0]["score_before"], log[-1]["score_after"], [(l["n"], l["var"], l["after"]) for l in log if l["accepted"]], "끝 X:", [k for k, v in engine.score(fin).items() if not v], px(fin, None))
