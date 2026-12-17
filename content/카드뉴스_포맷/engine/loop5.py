# 루프 5(4001~5000회차): 운영자 "13번부터 76번까지 중점 점검 개선". 내용(문구)은 그대로.
# 자문: 루프 4 최종 카드를 실제 크기로 보고 13~76번을 다시 따져 보니, 자동 측정이 놓친 결함 4개 → 측정을 실제 글자 배치 기준으로 바꾸고 1000회
import json
from pathlib import Path
from PIL import Image, ImageDraw
import engine, content, report, render
exec(open(Path(__file__).with_name("loop4.py")).read().split("\nprev = json.load")[0])
H = Path(__file__).resolve().parent
QA5 = [
 ("46. 소리 내어 읽어 걸리는 곳? 5장 '물기둥 무너지기 직전 / 덥석'이 줄바꿈으로 '덥석'만 따로 떨어짐", "고아 단어(3글자 이하가 혼자 한 줄) 검사를 실제 글자 폭으로 측정 → 강조 문구를 한 줄에 맞추는 '글자 맞춤' 변수 추가(최소 80px)"),
 ("48. 출처가 두 줄로 넘쳐 6장이 지저분함", "출처는 한 줄 원칙 → 같은 출처의 짧은 표기(원문 정보는 캡션에 그대로) 변수 추가"),
 ("69. 캡션 첫 줄이 정말 두 번째 훅인가? '우리 강아지가 물을 흘리는 이유'는 표지 제목과 같은 말", "단어 겹침 50% 이상이면 X로 측정 변경 → 다른 각도 첫 줄('혀가 국자가 아니라고?') 후보"),
 ("45·58. 계정 아이디가 상단 띠와 하단에 두 번", "같은 말 반복 → 하단은 시리즈 이름만 두는 변수 추가(58은 상단 띠로 충족)"),
]
engine.SHORT_SRC.update({"cat": "Science 2010 · 평균 약 초당 4번", "speed": "버지니아공대 2015 · 측정 2~4배", "col": "PNAS 2015", "note": "PNAS 2015 · Dogster(수의사 감수)", "alt": "PNAS 2015 · Science News 2015"})
_D = ImageDraw.Draw(Image.new("RGB", (10, 10)))
def words(x): return set(w for w in x.replace("?", " ").replace(".", " ").split() if len(w) > 1)
_s4 = engine.score
def score5(s):
    r = _s4(s); cs = engine.cards(s); maxw = 1080 - 2 * s["margin"]
    def orphan(c):
        f = render.font(render.HEAVY, render.body_size_for(_D, c, s, maxw)); ls = render.wrap(_D, c["body"], f, maxw)
        return any(len(l.replace(" ", "")) <= 3 for l in ls[1:])
    r[46] = not any(orphan(c) for c in cs[1:])
    r[48] = r[48] and all(len(render.wrap(_D, "출처: " + render.src_for(c, s), render.font(render.REG, s["src_size"]), maxw)) == 1 for c in cs if c["source"])
    title = engine.COVER_TITLES[s["cover_title"]]; first = engine.CAP_FIRST[s["cap_first"]]
    ov = len(words(first) & words(title)) / max(1, len(words(title)))
    r[69] = r[69] and ov < 0.5
    r[45] = r[45] and not (s["header"] and s["footer"] and s.get("footer_mode", "both") == "both")
    return r
engine.score = score5
def phase5(n): return "이미지 형태" if n <= 300 else "캡션" if n <= 600 else "컬러" if n <= 800 else "구도"
engine.phase_of = phase5
_o4 = engine.ops_for
def ops5(ph):
    if ph == "캡션": return [("cap_first", [0, 1]), ("cap_tags", [0, 1, 2]), ("cap_q", [0, 1]), ("cap_op", [0, 1])]
    O = _o4(ph)
    if ph == "이미지 형태": O += [("body_fit", [True, False]), ("footer_mode", ["both", "series"]), ("src_short", [True, False])]
    return O
engine.ops_for = ops5
engine.LABEL.update(body_fit="강조 문구 글자 맞춤(고아 단어 방지)", footer_mode="하단 표기(시리즈만/아이디 포함)", src_short="출처 한 줄 표기")
prev = json.load(open(H.parent / "loop04" / "log.json"))["final"]
prev.setdefault("body_fit", False); prev.setdefault("footer_mode", "both"); prev.setdefault("src_short", False)
print("시작 X:", [k for k, v in engine.score(prev).items() if not v])
log, snaps = engine.run(1000, seed=19, start=prev, offset=4000)
snaps = {k + 4000: v for k, v in snaps.items()}
o = report.make(5, log, snaps, 4000, "P-0011 강아지 혀 카드뉴스 · 루프 5 (4001~5000회차, 13~76번 중점 점검)", H.parent / "loop05")
md = H.parent / "loop05" / "결과_루프05.md"; t = md.read_text().split("\n")
t[1:1] = ["", "## 루프 5 자문자답 (13~76번 중점)", ""] + [f"- 자문: {q}  → 자답: {a}" for q, a in QA5]
md.write_text("\n".join(t))
fin = json.load(open(H.parent / "loop05" / "log.json"))["final"]
print(o, log[0]["score_before"], log[-1]["score_after"], [(l["n"], l["var"], l["after"]) for l in log if l["accepted"]], "끝 X:", [k for k, v in engine.score(fin).items() if not v])
