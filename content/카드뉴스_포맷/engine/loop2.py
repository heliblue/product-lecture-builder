# 루프 2(1001~2000회차) 자문자답: 루프 1에서 자동 45항목이 모두 O → "통과 기준이 너무 느슨한가?"를 묻고 기준을 강화, 새 후보를 더해 다시 1000회
import json, copy
from pathlib import Path
import engine, content, report
H = Path(__file__).resolve().parent
QA = [
 ("13. 0.5초 안에 읽히나? 13자 기준이 느슨하지 않나?", "피드에서 한 번에 읽히는 건 11자 안팎. 기준을 11자로 강화"),
 ("14. 제목 12자 '안팎'인데 14자까지 허용했나?", "9~14 → 9~12자로 강화"),
 ("20. 썸네일에서 부제도 읽히나?", "부제 글자가 80px 미만이면 안 읽힘 → 부제 80px 이상 추가"),
 ("37. 한 장 40자는 여전히 길지 않나?", "레퍼런스 카드는 장당 30자 안팎 → 32자로 강화"),
 ("38. 한 줄 15자 기준, 보조 줄은 안 봤다", "보조 줄까지 12자 이내로 강화"),
 ("49. 대비 7:1이면 충분한가?", "야외·저밝기 폰 기준 12:1로 강화"),
 ("52. 여백 30%를 겨우 넘는가?", "35% 이상으로 강화"),
]
engine.CRIT.update(t13=11, t14=(9, 12), card=32, line=12, white=0.65, contrast=12, sub_min=80, sub_check=True)
content.COVER_TITLES += ["우리 개 물 흘리는 이유", "강아지 물 흘리는 비밀?", "왜 우리 개만 흘릴까?"]
content.COVER_SUBS += ["답은 혀 모양에"]
S = content.SLOTS
S["alt"][1].append(("너네 개도 흘리지?", "혀로 물을 탁 쳐서야", "PNAS 2015 고속 촬영 · Science News 2015.12", ""))
S["col"][1].append(("왜 치냐면?", "혀 빼면 물기둥이 쑥", "PNAS 2015 · 올라온 물기둥을 입으로 무는 방식", ""))
S["speed"][1].append(("여기서 반전", "혀 빼는 힘이 중력 4배", "버지니아공대 연구팀 보도자료 2015.12 · 측정값 중력의 2~4배", ""))
S["bite"][1].append(("그럼 언제 마셔?", "무너지기 직전에 덥석", "Science News 2015.12 · PNAS 2015", ""))
S["cat"][1].append(("고양이는 어떨까?", "1초에 4번쯤 톡톡", "Reis 외 Science 2010(MIT) · 평균 약 초당 4번 · 개와 비교는 Science News 2015", "집사 친구한테 보내 줘"))
S["note"][1].append(("근데 19마리 실험", "우리 개로 확인해 봐", "Gart 외 PNAS 2015 · 요크셔테리어부터 그레이트데인까지 19마리", "건강과는 상관없어"))
S["sum"][1][1] = ("저장용 한 장 정리", "혀로 탁 → 쑥 → 덥석", "PNAS 2015 · Science 2010", "고양이는 윗면만 톡")
S["cta"][1].append(("너네 개도 볼래?", "슬로모션으로 찍어 봐", "Gart 외 PNAS 2015", "와 진짜? 계속 모아 둘게"))
prev = json.load(open(H.parent / "loop01" / "log.json"))["final"]
prev["slots"].setdefault("sum", 0)
log, snaps = engine.run(1000, seed=11, start=prev, offset=1000)
snaps = {k + 1000: v for k, v in snaps.items()}
o = report.make(2, log, snaps, 1000, "P-0011 강아지 혀 카드뉴스 · 루프 2 (1001~2000회차, 기준 강화)", H.parent / "loop02")
md = H.parent / "loop02" / "결과_루프02.md"; t = md.read_text().split("\n")
t[1:1] = ["", "## 루프 2 자문자답 (기준 강화)", ""] + [f"- 자문: {q}  → 자답: {a}" for q, a in QA]
md.write_text("\n".join(t)); print(o, log[0]["score_before"], log[-1]["score_after"], sum(l["accepted"] for l in log))
