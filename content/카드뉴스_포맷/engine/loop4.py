# 루프 4(3001~4000회차): 운영자 "카드뉴스 내용은 그대로, 점검 요소가 100점에 가까워질 때까지"
# → 문구·훅 변수는 잠그고 디자인(이미지 형태·컬러·구도)만 1000회, 디자인 기준을 한 단계 더 엄격하게. 게시 전 준비물은 ../게시준비/
import json
from pathlib import Path
import engine, content, report, manual
exec(open(Path(__file__).with_name("loop3.py")).read().split("\nprev = json.load")[0])
H = Path(__file__).resolve().parent
QA4 = [
 ("내용을 그대로 두고 점수를 더 올릴 수 있나?", "자동 항목은 모두 O. 남은 X는 게시·측정·운영 항목 → 게시준비/ 폴더에 운영자가 바로 쓸 준비물(게시계획·측정 양식·릴스 대본·스레드 원고·프로필·DM 안·수익 경로·겸업 확인표)을 만들고 '준비 포함' 점수를 따로 셈"),
 ("53. 가장자리 64px면 충분한가?", "폰 둥근 모서리·피드 잘림 고려 80px로 강화"),
 ("52. 여백 35%를 겨우 넘나?", "40%로 강화(디자인만으로 확보)"),
 ("48. 출처 글씨 28px면 읽히나?", "30px 이상으로 강화"),
]
engine.CRIT.update(white=0.60)
_old = engine.score
def score4(s):
    r = _old(s); r[53] = r[53] and s["margin"] >= 80; r[48] = r[48] and s["src_size"] >= 30; return r
engine.score = score4
def phase4(n): return "이미지 형태" if n <= 300 else "컬러" if n <= 600 else "구도"
engine.phase_of = phase4
_ops = engine.ops_for
def ops4(ph):
    O = _ops(ph)
    if ph == "이미지 형태": O = [o for o in O if o[0] != "src_size"] + [("src_size", [28, 30, 32]), ("margin", [64, 80, 96])]
    return O
engine.ops_for = ops4
prev = json.load(open(H.parent / "loop03" / "log.json"))["final"]
print("시작 X:", [k for k, v in engine.score(prev).items() if not v])
log, snaps = engine.run(1000, seed=17, start=prev, offset=3000)
snaps = {k + 3000: v for k, v in snaps.items()}
o = report.make(4, log, snaps, 3000, "P-0011 강아지 혀 카드뉴스 · 루프 4 (3001~4000회차, 내용 고정·디자인 강화·게시 준비)", H.parent / "loop04")
md = H.parent / "loop04" / "결과_루프04.md"; t = md.read_text().split("\n")
t[1:1] = ["", "## 루프 4 자문자답", ""] + [f"- 자문: {q}  → 자답: {a}" for q, a in QA4]
md.write_text("\n".join(t)); print(o, log[0]["score_before"], log[-1]["score_after"], [(l["n"], l["var"], l["after"]) for l in log if l["accepted"]], [k for k, v in engine.score(log and json.load(open(H.parent / "loop04" / "log.json"))["final"]).items() if not v])
