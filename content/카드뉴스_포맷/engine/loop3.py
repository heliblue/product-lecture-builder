# 루프 3(2001~3000회차) 자문자답: 루프 2 최종 그림을 직접 보니 요약 장 '→'가 □(빈칸)로 찍힘 → 오탈자 항목(44)을 '폰트에 없는 글자' 자동 검사로 바꿈.
# 운영자 "100점까지" → 남은 X 중 게시 전에 정직하게 O로 만들 수 있는 것(3·12)을 고치고, 나머지는 사유를 남김
import json
from pathlib import Path
import engine, content, report, manual
exec(open(Path(__file__).with_name("loop2.py")).read().split("\nprev = json.load")[0])  # 루프 2 기준·후보 그대로 이어받음
H = Path(__file__).resolve().parent
QA3 = [
 ("44. 오탈자 0인가? 루프 2 요약 장에 '→'가 빈칸으로 찍혔다", "글자는 맞아도 폰트에 없는 기호는 오탈자와 같다 → 카드 글자를 폰트에 대 보는 자동 검사로 바꿈"),
 ("3. 모르면 손해 감각이 없나?", "수의사 감수 글(Dogster): 흘림이 갑자기 심해지면 입안·치아 문제 신호 → '평소 흘림은 정상, 갑자기 심해지면 수의사' = 모르면 놓치는 신호. 반대 근거 장 보조 줄 후보로 추가"),
 ("12. 계정 정체성과 일치하나?", "정체성이 없어서 X였음 → 계정_정체성_초안.md 작성(운영자 확정 전). 카드는 초안과 일치"),
 ("5. 검색 수요(네이버 트렌드)?", "트렌드는 로그인·도구 없이 못 봄. 국내 반려 블로그 글은 있으나 수요 수치 아님 → X 유지"),
 ("6·64·76·99·100, 77~91·94", "시점 무관 소재, DM 자동발송·음악은 게시 때, 수익 경로 없음, 겸업 규정은 운영자 확인, 게시·측정 항목은 게시 전이라 X 유지(게시는 운영자 확인 후)"),
]
engine.CRIT.update(glyph=True, loss_signal=True)
S = content.SLOTS
S["sum"][1].append(("저장용 한 장 정리", "혀로 탁, 쑥, 덥석", "PNAS 2015 · Science 2010", "고양이는 윗면만 톡"))
S["note"][1].append(("근데 19마리 실험", "우리 개로 확인해 봐", "Gart 외 PNAS 2015 · 수의사 감수 Dogster", "흘림이 갑자기 심하면 수의사"))
manual.MANUAL.pop(3, None)  # 3번은 자동 측정으로 옮김(카드에 수의사 신호 문구가 있는지)
manual.MANUAL[12] = ("O", "계정_정체성_초안.md(시리즈 '반려동물 와 진짜?', 출처·반대 근거·작은 행동 약속)와 일치. 운영자 확정 전 조건부")
manual.MANUAL[5] = ("X", "네이버 트렌드는 도구 없이 확인 못 함. 국내 반려 블로그 글은 있음(수요 수치 아님)")
prev = json.load(open(H.parent / "loop02" / "log.json"))["final"]
print("시작 X:", [k for k, v in engine.score(prev).items() if not v])
log, snaps = engine.run(1000, seed=13, start=prev, offset=2000)
snaps = {k + 2000: v for k, v in snaps.items()}
o = report.make(3, log, snaps, 2000, "P-0011 강아지 혀 카드뉴스 · 루프 3 (2001~3000회차, 글리프 검사·100점 개선)", H.parent / "loop03")
md = H.parent / "loop03" / "결과_루프03.md"; t = md.read_text().split("\n")
t[1:1] = ["", "## 루프 3 자문자답", ""] + [f"- 자문: {q}  → 자답: {a}" for q, a in QA3]
md.write_text("\n".join(t)); print(o, log[0]["score_before"], log[-1]["score_after"], [(l["n"], l["var"], l["after"]) for l in log if l["accepted"]])
