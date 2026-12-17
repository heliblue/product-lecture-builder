# 자문자답 회차 적용: python3 evolve.py N  → render.py/script.json 수정 후 렌더, versions/vNN/ 저장, rounds.json 기록
import json, subprocess, shutil, sys
from pathlib import Path
H = Path(__file__).parent
def sub(path, old, new):
    t = (H / path).read_text(); assert old in t, (path, old[:40]); (H / path).write_text(t.replace(old, new, 1))
def card(s, pic): return next(c for c in s["cards"] if c["pic"] == pic)
ROUNDS = {
 11: dict(q="4장 그림이 '빠르다'를 보여 주나?", a="화살표+정지한 혀는 속도가 안 느껴짐. 혀 잔상 3개로 위로 튀어 오르는 움직임을 보여 준다",
          change="4장 그림: 화살표 삭제, 흐린 혀 잔상 3개 + 속도선",
          code=[("render.py", '''        tongue_curl(d, 560, 330, 1.6)
        for i, yy in enumerate((380, 470, 560)): d.line([(160 + i*40, yy), (440, yy)], fill=INK, width=8)
        for x in (500, 620): d.line([(x, 300), (x, 140)], fill=INK, width=8); d.polygon([(x-22, 150), (x+22, 150), (x, 100)], fill=INK)''',
'''        for k, yy in enumerate((520, 400, 280)):  # 잔상: 아래(흐림) → 위(진함)
            col = tuple(int(255 - (255 - v) * (0.25 + 0.375 * k)) for v in RED)
            d.line([(540, yy), (550, yy + 80), (545, yy + 160)], fill=col, width=30); d.arc([460, yy + 110, 550, yy + 210], 0, 180, fill=col, width=30)
        for i, xx in enumerate((380, 700)):
            for j in range(3): d.line([(xx + j*30, 330 + j*40), (xx + j*30, 600 + j*40)], fill=INK, width=6)
        bowl(d, 540, 760, 0.9)''')]),
 12: dict(q="표지에서 다음 장으로 넘길 이유가 보이나?", a="질문만 던지고 끝나 스와이프 신호가 없음. 오른쪽 아래에 '답은 다음 장 →'를 둔다",
          change="1장(표지) 오른쪽 아래 '답은 다음 장 →' 추가, 표지 출처 줄은 2장 이후로 넘김(캡션에 전체 출처)",
          code=[("render.py", '''            d.text((90, 52), card["badge"], font=bf, fill="white")
        return c, d''', '''            d.text((90, 52), card["badge"], font=bf, fill="white")
        if card.get("next"):
            nf = font(BODY, 40); nw = d.textlength(card["next"], font=nf)
            d.rounded_rectangle([W - nw - 110, 1215, W - 50, 1295], radius=40, outline=RED, width=5)
            d.text((W - nw - 80, 1230), card["next"], font=nf, fill=RED)
        return c, d''')],
          script=lambda s: card(s, "cover").update(next="답은 다음 장 →", source="")),
}
n = int(sys.argv[1]); R = ROUNDS[n]
for path, old, new in R.get("code", []): sub(path, old, new)
if R.get("script"):
    s = json.load(open(H / "script.json")); R["script"](s); json.dump(s, open(H / "script.json", "w"), ensure_ascii=False, indent=1)
subprocess.run(["python3", str(H / "render.py")], check=True)
out = H / "versions" / f"v{n:02d}"; out.mkdir(parents=True, exist_ok=True)
for p in H.glob("0*.png"): shutil.copy(p, out / p.name)
log = json.load(open(H / "rounds.json")) if (H / "rounds.json").exists() else {}
log[str(n)] = {k: R[k] for k in ("q", "a", "change")}; json.dump(log, open(H / "rounds.json", "w"), ensure_ascii=False, indent=1)
print("round", n, "ok")
