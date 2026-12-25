"""15:30 결과보고 한 페이지(전후 비교) 생성: 장부를 읽어 숫자를 채우고 PNG·MD로 저장."""
import csv, json, pathlib, subprocess, datetime
from collections import Counter

R = pathlib.Path(__file__).resolve().parents[2]
D = R / "data/topic_rounds"
OUT = R / "loopA/x100k"
START_ROUND = 182  # 09:4x 재개 첫 라운드

ideas = {r["ID"]: r for r in csv.DictReader(open(D / "ideas.csv", encoding="utf-8-sig"))}
ev = list(csv.DictReader(open(D / "events.csv", encoding="utf-8-sig")))
st = json.load(open(D / "state.json"))
last = st["round"]
today = [i for i in ideas.values() if int(i["라운드"]) >= START_ROUND]
ids = {i["ID"] for i in today}
surv = sorted({e["ID"] for e in ev if e["ID"] in ids and e["이벤트"] == "생존확정"})
demoted = [e["ID"] for e in ev if e["이벤트"] == "재심강등" and e["시각"].startswith("2026-12-25")]
alive = [i for i in surv if i not in demoted]
swaps = [e for e in ev if e["이벤트"] == "챔피언진입" and e["ID"] in ids and "승리" in e["사유문장"]]
score = {e["ID"]: int(e["합계"]) for e in ev if e["ID"] in ids and e["이벤트"] == "생존확정" and e["합계"]}
top = sorted(alive, key=lambda i: -score.get(i, 0))[:6]
zero_run = "R186~R190 5연속 생존 0 → R192부터 spec 원문 해석 복귀"
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%H:%M")

before = [
    ("게시 묶음", "5편 (손으로)"),
    ("자동 점검 / 테스트", "없음 / 0개"),
    ("사실 재확인", "없음"),
    ("소재 장부", f"R181 · 1,976개"),
    ("챔피언", "5개 (T-1833·1845·1853·1860·1869)"),
    ("게시·클릭·매출", "0 / 0 / 0원"),
]
after = [
    ("게시 묶음", "104편 (통과 소재 전부, 20.8배)"),
    ("자동 점검 / 테스트", "위반 0건 / 28개 통과"),
    ("사실 재확인", "104편 전부 · 오류 5·조건누락 16 고침"),
    ("소재 장부", f"R{last} · {len(ideas):,}개 (+{len(today)})"),
    ("오늘 소재 라운드", f"R{START_ROUND}~R{last}: 생존 {len(alive)} (강등 {len(demoted)} 반영)"),
    ("챔피언", f"5개, 교체 {len(swaps)} (" + ", ".join(f"{s['ID']}" for s in swaps) + " 진입)"),
    ("게시·클릭·매출", "0 / 0 / 0원 (변화 없음)"),
]
weak = [
    "게시·매출 변화 0: 게시는 운영자 승인 사항이라 하지 않음",
    "원문확인 0건: 공식 사이트 다수가 네트워크 허용 목록 밖, 검색 요약 기준",
    "오늘 생존작 다수가 12~13점 턱걸이, 재심 판단 '물러짐 위험 중간~높음'",
    "그림 없음: 09:4x '이미지 중지' 지시로 렌더 중단(낱말 상자 상태)",
    "사용 한도로 12:0x~14:20 멈춤(재확인 2회 미실행)",
]
approve = [
    "A1 게시 여부 · A3 승인 큐 상위 30 · A4 시한 글(12/31 마감 2편)",
    "A10 채점 기준 신설안(국내외 '몰랐다' 근거 URL 필수) 채택 여부",
    "A11 원문 확인용 사이트 허용(korea.kr·fsc.go.kr·support.apple.com 등)",
]
selfcheck = [
    "ledger.py ingest로 라운드마다 장부 반영·커밋(append-only)",
    f"재심 {sum(1 for r in range(START_ROUND, last+1) if (D/f'review_{r:02d}.md').exists())}회: 강등 {len(demoted)}, 해석 과잉 발견·복귀",
    "14:3x 재실행: 테스트 28개 통과, 104편 자동 점검 위반 0건",
]

def li(xs): return "".join(f"<li>{x}</li>" for x in xs)
def rows(xs): return "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in xs)

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:1240px;font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;background:#f7f5f0;color:#222}}
.wrap{{padding:36px 44px}} h1{{font-size:30px;margin:0 0 4px}} .sub{{color:#666;font-size:15px;margin-bottom:22px}}
.cols{{display:flex;gap:22px}} .card{{flex:1;background:#fff;border-radius:14px;padding:18px 22px;box-shadow:0 1px 3px #0001}}
.card h2{{margin:0 0 10px;font-size:21px}} .b h2{{color:#888}} .a h2{{color:#1a6b4a}}
table{{width:100%;border-collapse:collapse;font-size:15.5px}} th{{text-align:left;width:150px;color:#555;font-weight:600;padding:7px 0;vertical-align:top}}
td{{padding:7px 0;border-bottom:1px solid #eee}} .arrow{{align-self:center;font-size:40px;color:#1a6b4a}}
.row2{{display:flex;gap:22px;margin-top:20px}} .box{{flex:1;background:#fff;border-radius:14px;padding:14px 20px;font-size:14.5px}}
.box h3{{margin:0 0 6px;font-size:17px}} ul{{margin:0;padding-left:18px;line-height:1.55}}
.w h3{{color:#b0412e}} .p h3{{color:#2d5fa8}} .s h3{{color:#1a6b4a}}
.top{{margin-top:20px;background:#fff;border-radius:14px;padding:14px 20px;font-size:14.5px}} .top h3{{margin:0 0 6px;font-size:17px}}
.foot{{color:#888;font-size:12.5px;margin-top:14px}}
</style></head><body><div class="wrap">
<h1>루프 A 결과보고: 최초 → 최종 (2026-12-25)</h1>
<div class="sub">최초 = 12/25 00시대 출발점 · 최종 = {now} KST · 브랜치 loop-a · 숫자 먼저, 약점 먼저</div>
<div class="cols"><div class="card b"><h2>최초</h2><table>{rows(before)}</table></div>
<div class="arrow">→</div><div class="card a"><h2>최종</h2><table>{rows(after)}</table></div></div>
<div class="row2"><div class="box w"><h3>약점</h3><ul>{li(weak)}</ul></div>
<div class="box p"><h3>운영자 승인 지점</h3><ul>{li(approve)}</ul></div>
<div class="box s"><h3>스스로 검증한 근거</h3><ul>{li(selfcheck)}</ul></div></div>
<div class="top"><h3>오늘 살아남은 소재 상위 (점수)</h3><ul>{li(f"{i} {score.get(i,'')}점 · {ideas[i]['주제'][:46]} ({ideas[i]['검증상태']})" for i in top)}</ul></div>
<div class="foot">접은 것: '10만배' 문자 그대로 주장(기준선 없음) · 게시·결제(되돌릴 수 없음) · 그림 생성(지시로 중지). 지시 변경: 09:4x '이미지 중지, 아이디어만 수집', {zero_run}. 상세: loopA/x100k/99_최종리포트.md</div>
</div></body></html>"""
(OUT / "결과보고_전후_1페이지.html").write_text(html, encoding="utf-8")

md = [f"# 루프 A 결과보고: 최초 → 최종 (2026-12-25, {now} KST)", "",
      "![전후 비교](결과보고_전후_1페이지.png)", "", "| 항목 | 최초 | 최종 |", "|---|---|---|"]
bd = dict(before)
for k, v in after:
    md.append(f"| {k} | {bd.get(k, '—')} | {v} |")
md += ["", "## 약점", *[f"- {x}" for x in weak], "", "## 운영자 승인 지점", *[f"- {x}" for x in approve],
       "", "## 스스로 검증한 근거", *[f"- {x}" for x in selfcheck], "",
       "## 오늘 살아남은 소재 상위", *[f"- {i} {score.get(i,'')}점 · {ideas[i]['주제']} ({ideas[i]['검증상태']})" for i in top],
       "", f"## 지시 변경·접은 것", f"- 09:4x '이미지 중지, 아이디어만 수집' → 렌더 중단, 소재 라운드 R{START_ROUND}~R{last}", f"- {zero_run}",
       "- 접은 것: '10만배' 문자 그대로 주장, 게시·결제, 그림 생성", "", "상세: `99_최종리포트.md`, 라운드 기록: `loopA/progress.md`"]
(OUT / "결과보고_전후_1페이지.md").write_text("\n".join(md) + "\n", encoding="utf-8")

js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1240,height:800}},deviceScaleFactor:2}});
await p.goto('file://{OUT}/결과보고_전후_1페이지.html');await p.screenshot({{path:'{OUT}/결과보고_전후_1페이지.png',fullPage:true}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print("ok", last, len(today), len(alive), len(demoted), len(swaps))
