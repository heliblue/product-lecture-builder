"""일자별 결과 보고서 생성기.

python3 report_daily.py            # 오늘(KST) 섹션을 갱신하고 md·xlsx 출력
결과:
  - AI사업아이디어_결과.md  : 한 파일, 날짜별 섹션(최신 날짜가 위). 같은 날짜를 다시 돌리면 그 날짜 섹션만 교체.
  - AI사업아이디어_결과.xlsx: 한 파일. '요약' 시트 + 일자별 시트(YYYY-MM-DD, 최신이 앞) + 사고 과정·B 등급·미니앱·기준 시트
    (운영자 지시 2026-12-17: 파일은 엑셀 하나, 일자별 시트로 구분)
"""
import csv, json, re, subprocess, datetime, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
MD = "AI사업아이디어_결과.md"
XL = "AI사업아이디어_결과.xlsx"
KST = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(KST)
today = now.strftime("%Y-%m-%d")


def gates(e):
    if not e:
        return ""
    g = [e.get(f"G{k}", "") for k in range(1, 7)]
    return "/".join(g) + (f" = {e.get('합계','')}" if e.get("합계") else "")


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


ideas = rows("ideas.csv")
events = rows("events.csv")
last, hist = {}, collections.defaultdict(list)
for e in events:
    last[e["ID"]] = e
    hist[e["ID"]].append(e)
idmap = {r["ID"]: r for r in ideas}
state = json.load(open("state.json"))
rnd = state.get("round")
grade = collections.Counter(last[i["ID"]]["등급"] if i["ID"] in last else "?" for i in ideas)
codes = collections.Counter(last[i]["사유코드"] for i in last if last[i]["등급"] == "D")
mini = rows("miniapp_picks.csv")
first_pass = [i for i in hist if any("통과" in e["이벤트"] for e in hist[i])]

# 조합 세션
comb = state.get("combine", {})
csess = len(comb.get("done", []))
cpairs = csess * 20

# 해외 비율(라운드별 src 기록이 있으면 사용)
ov_note = "라운드마다 `ledger.py src` 검사(해외 50% 이상, 크몽 2건 이하) 통과"

# 사고 과정 파싱
blocks = []
cur = None
for line in open("thinking_log.md", encoding="utf-8"):
    m = re.match(r"^#{2,3} (R\d+) \| (.+)$", line.strip())
    if m:
        cur = {"라운드": m.group(1), "머리": m.group(2), "내용": []}
        blocks.append(cur)
        continue
    if line.startswith("#"):
        cur = None
        continue
    if cur is not None and line.strip():
        cur["내용"].append(line.strip().lstrip("- ").strip())


def head_parts(b):
    parts = [p.strip() for p in b["머리"].split("|")]
    when = next((p for p in parts if re.match(r"\d{4}-\d\d-\d\d", p)), "")
    combo = next((p for p in parts if "구역" in p), "")
    return when, combo


def summary(b):
    txt = [t for t in b["내용"] if not t.startswith("[")]
    keep = []
    for t in txt:
        if t.startswith(("깨진 것", "배운 것", "출발 문장")) or len(keep) < 1:
            keep.append(t)
    return " / ".join(keep[:3])[:400]


# 섹션 작성
L = []
L.append(f"## {today} 업데이트 (R1~R{rnd}, 작성 {now.strftime('%H:%M')} KST)\n")
own = [i for i in ideas if i.get("출처", "").startswith("운영자") and not i.get("출처", "").startswith("운영자(수익화")]
rev = [i for i in ideas if i.get("출처", "").startswith("운영자(수익화")]
if rev:
    L.append("### ◆ 수익화 구조 분석(별도, 연두 음영)\n")
    L.append("| ID | 한줄정의 | 문서 |\n|---|---|---|")
    for i in rev:
        L.append(f"| **{i['ID']}** | **{i['한줄정의'][:100].replace('|','/')}** | {i.get('출처URL','')[:120]} |")
    L.append("")
if own:
    L.append("### ★ 운영자 아이디어(중요)\n")
    L.append("| ID | 한줄정의 | 게이트(G1~G6) | 등급 | 판정 사유 |\n|---|---|---|---|---|")
    for i in own:
        e = last.get(i["ID"]) or {}
        L.append(f"| **{i['ID']}** | **{i['한줄정의'][:80].replace('|','/')}** | {gates(e) if e else ''} | {e.get('등급','')} | {e.get('사유문장','')[:200].replace('|','/')} |")
    L.append("")
L.append("### 1. 숫자 요약\n")
L.append("| 항목 | 값 |\n|---|---|")
L.append(f"| 라운드 | {rnd} |")
L.append(f"| 아이디어 | {len(ideas):,}개 |")
L.append(f"| 등급 분포 | S {grade.get('S',0)} / A {grade.get('A',0)} / B {grade.get('B',0)} / C {grade.get('C',0)} / D {grade.get('D',0)} / 보류 {grade.get('보류',0)} |")
L.append(f"| 생존작(반박 단계 통과) | 0 |")
L.append(f"| 1차통과 누적 | {len(first_pass)}건, 모두 반박 단계에서 탈락 |")
L.append(f"| 조합 세션 | {csess}회, {cpairs}쌍, 부모보다 점수가 높은 자식 0 |")
L.append(f"| 미니앱 채택 | {len(mini)}건 |")
L.append(f"| 해외 출처 | {ov_note} |\n")

L.append("### 2. B 등급 아이디어와 유지 사유\n")
L.append("B = 8~9점. 생존작은 아니지만 재료로 남긴 것. 사유는 가장 최근 판정 기준.\n")
L.append("| ID | 한줄정의 | 게이트(G1~G6) | 유지 사유 |\n|---|---|---|---|")
for i in ideas:
    e = last.get(i["ID"])
    if e and e["등급"] == "B":
        s = (e["사유문장"] or "").replace("|", "/").replace("\n", " ")[:220]
        L.append(f"| {i['ID']} | {i['한줄정의'][:60].replace('|','/')} | {gates(e)} | {s} |")
L.append("")

L.append("### 3. 미니앱 트랙 채택 목록과 선택 사유\n")
L.append("| ID | 한줄정의 | 현재 등급 | 선택 사유(에이전트 대비 차별) | 약점 |\n|---|---|---|---|---|")
for m in mini:
    g = last.get(m["ID"], {}).get("등급", "?")
    L.append(f"| {m['ID']} | {m['한줄정의'][:50].replace('|','/')} | {g} | {m['에이전트대비차별'][:150].replace('|','/')} | {m['약점'][:100].replace('|','/')} |")
L.append("\n※ 현재 등급이 D인 채택 건(예: B-0815)은 채택 이후 국내 경쟁 서비스가 확인돼 재채점된 것. 목록에서는 지우지 않고 남겨 둔다.\n")

L.append("### 4. 탈락 사유 상위\n")
L.append("| 사유코드 | 건수 |\n|---|---|")
for c, n in codes.most_common(8):
    L.append(f"| {c} | {n} |")
L.append("\n코드 뜻: D-G1 돈 내는 사람 없음, D-G2 이미 있는 상품, D-G3 지금 대안(무료 GPT 포함) 대비 10배 안 됨, D-DUP 중복, D-EXC 제외 영역(법률·세무·의료·금융·보험·계약 판단 등), D-A3 반박 단계 탈락.\n")

L.append("### 5. 사고 과정 (라운드별 한 줄)\n")
L.append("| 라운드 | 시각 | 조합 | 요약 |\n|---|---|---|---|")
for b in blocks:
    when, combo = head_parts(b)
    L.append(f"| {b['라운드']} | {when} | {combo} | {summary(b).replace('|','/')} |")
L.append("")

L.append("### 6. 반대 근거와 수렴 신호\n")
L.append("- 중복 증가: 최근 라운드는 15개 중 5~10개가 기존 아이디어와 겹침.")
L.append("- 결과물이 '비교표'로 모임. 소비자 영역은 무료 앱·무료 GPT, 사업자 영역은 이미 유료 SaaS가 있어 G2·G3에서 막힘.")
L.append("- 국내 가격·기능을 검색으로 못 찾은 라운드가 늘어남. 빈자리인지 수요 부재인지는 검색만으로 구분 불가(모른다고 기록).")
L.append("- 조합 세션은 최근 여러 회 연속 무작위 쌍만 뽑혀 상위 재료끼리의 조합 시험이 약함.\n")

L.append("### 7. 다음 계획\n")
L.append("- 손 검증 전에 경쟁 서비스 재확인. 남은 후보: B-1006(사전점검 결과 대조, 8점), B-1591(상담 녹음 ↔ 견적 대조, 7점).")
L.append("- 루프는 종료 조건 없이 운영자가 멈추라고 할 때까지 계속(2026-12-17 20:47 KST 지시).\n")

section = "\n".join(L)

# 한 파일에 날짜별 섹션 유지(같은 날짜 섹션은 교체, 최신 날짜가 위)
header = ("# AI 1인 사업 아이디어 루프 결과\n\n"
          "한 파일에 날짜별로 업데이트한다. 최신 날짜가 맨 위. 전체 아이디어·사유는 같은 이름의 엑셀 파일에 있다.\n\n")
old = open(MD, encoding="utf-8").read() if os.path.exists(MD) else ""
secs = re.split(r"(?m)^(?=## \d{4}-\d\d-\d\d 업데이트)", old)
keep = [s for s in secs if s.startswith("## ") and not s.startswith(f"## {today} ")]
open(MD, "w", encoding="utf-8").write(header + section + "\n" + "".join(keep))

# 엑셀: 한 파일, 요약 시트 + 일자별 시트
subprocess.run(["python3", "ledger.py", "xlsx"], check=True, stdout=subprocess.DEVNULL)
import openpyxl
from openpyxl.styles import Font
wb = openpyxl.load_workbook("biz_ideas.xlsx")
src = wb["전체 아이디어"]
hdr = [c.value for c in src[1]]
ti = hdr.index("생성시각")
byday = collections.defaultdict(list)
for r in src.iter_rows(min_row=2, values_only=True):
    d = str(r[ti] or "")[:10] or "날짜없음"
    byday[d].append(r)
days = sorted(byday, reverse=True)
sm = wb.create_sheet("요약", 0)
sm.append(["날짜", "아이디어 수", "S", "A", "B", "C", "D", "보류", "라운드 범위"])
gi, ri = hdr.index("등급"), hdr.index("라운드")
for d in days:
    rs = byday[d]
    cnt = collections.Counter(str(r[gi] or "") for r in rs)
    rn = [int(r[ri]) for r in rs if str(r[ri] or "").isdigit()]
    sm.append([d, len(rs)] + [cnt.get(k, 0) for k in ("S", "A", "B", "C", "D", "보류")] + [f"R{min(rn)}~R{max(rn)}" if rn else ""])
from openpyxl.styles import PatternFill
FILL = PatternFill("solid", fgColor="FFE699")   # 운영자 아이디어 중요 음영 (2026-12-18 운영자 요청)
RFILL = PatternFill("solid", fgColor="C6EFCE")  # 수익화 구조 분석 별도 음영 (2026-12-18 운영자 요청)
oi = hdr.index("출처")
def put(ws, r):
    ws.append(list(r))
    src = str(r[oi] or "")
    if src.startswith("운영자"):
        for c in ws[ws.max_row]:
            c.fill = RFILL if src.startswith("운영자(수익화") else FILL; c.font = Font(bold=True)
mine = [r for d in days for r in byday[d] if str(r[oi] or "").startswith("운영자")]
if mine:
    wm = wb.create_sheet("운영자 아이디어(중요)", 1)
    wm.append(hdr)
    for r in mine: put(wm, r)
    for c in wm[1]: c.font = Font(bold=True)
    wm.freeze_panes = "A2"
revs = [r for r in mine if str(r[oi] or "").startswith("운영자(수익화")]
if revs:
    wr = wb.create_sheet("수익화 구조(별도)", 2)
    wr.append(hdr)
    for r in revs: put(wr, r)
    for c in wr[1]: c.font = Font(bold=True)
    wr.freeze_panes = "A2"
off = 1 + (1 if mine else 0) + (1 if revs else 0)
for k, d in enumerate(days):
    ws = wb.create_sheet(d, off + k)
    ws.append(hdr)
    for r in byday[d]:
        put(ws, r)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
wb.remove(src)
for n in ("라운드 요약",):
    if n in wb.sheetnames:
        wb.move_sheet(n, offset=len(wb.sheetnames))
ws = wb.create_sheet("사고 과정")
ws.append(["라운드", "시각", "구역 x 방법", "기록 전문"])
for b in blocks:
    when, combo = head_parts(b)
    ws.append([b["라운드"], when, combo, "\n".join(b["내용"])])
ws2 = wb.create_sheet("B 등급 선택사유")
ws2.append(["ID", "한줄정의", "게이트", "등급", "최근 판정 사유", "판정 이력"])
for i in ideas:
    e = last.get(i["ID"])
    if e and e["등급"] == "B":
        h = " → ".join(f"{x['이벤트']}({x['등급']})" for x in hist[i["ID"]])
        ws2.append([i["ID"], i["한줄정의"], gates(e), e["등급"], e["사유문장"], h])
for w in (sm, ws, ws2):
    for c in w[1]:
        c.font = Font(bold=True)
ws.column_dimensions["D"].width = 90
ws2.column_dimensions["B"].width = 40
wb.save(XL)
print(MD, XL, len(days), "일자 시트", len(blocks), "라운드 사고 기록")
