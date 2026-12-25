# 묶음 산출: 표지 모아보기(covers.png), 엑셀(목록·숫자대조·캡션·대체텍스트·게시순서)
import csv, json, re
from pathlib import Path
from PIL import Image
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from check import check, LEDGER, nums

B = Path(__file__).parent
scripts = sorted((B / "scripts").glob("*.json"))
S = [json.load(open(p, encoding="utf-8")) for p in scripts]
R = {r["id"]: r for r in (check(p) for p in scripts)}

# 1) 표지 모아보기
cols, tw, th = 8, 270, 338
rows = (len(S) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 14) + 14, rows * (th + 14) + 14), (235, 235, 235))
for k, s in enumerate(S):
    im = Image.open(B / "out" / s["id"] / "01.png").resize((tw, th))
    sheet.paste(im, (14 + (k % cols) * (tw + 14), 14 + (k // cols) * (th + 14)))
sheet.save(B / "covers.png")

# 2) 게시 순서: 겨울·연말 시즌 먼저, 같은 시리즈(고양이 0원 배치 / 개 신호)는 사이 띄우기
SEASON = {"P-0125", "P-0136", "P-0041", "P-0073", "P-0156", "P-0164", "S-04", "P-0162"}
XMAS = {"P-0054", "P-0088", "P-0067", "S-05"}  # 크리스마스 소재: 1월 게시는 시기 지남 → 2027년 12월 후보로
SERIES = {"고양이 배치": {"P-0121", "P-0142", "P-0151", "P-0154", "P-0085"}, "개 신호": {"P-0156", "P-0159", "P-0001"}}
def series_of(i):
    for k, v in SERIES.items():
        if i in v: return k
    return None
ready = [s for s in S if R[s["id"]]["status"] == "통과"]
hold = [s for s in S if R[s["id"]]["status"] != "통과"]
pool = sorted(ready, key=lambda s: (s["id"] not in SEASON, s["id"]))
order, last = [], None
while pool:
    pick = next((s for s in pool if series_of(s["id"]) is None or series_of(s["id"]) != last), pool[0])
    pool.remove(pick); order.append(pick); last = series_of(pick["id"])
order += hold

# 3) 엑셀
wb = openpyxl.Workbook()
H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="222222")
def head(ws, cols, widths):
    ws.append(cols)
    for c in ws[1]: c.font, c.fill = H, HF
    for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
ws = wb.active; ws.title = "목록"
head(ws, ["게시순서", "ID", "제목", "장수", "검수", "승인 필요 사항", "장부 검증상태", "출처URL", "표지 제목"], [8, 9, 22, 6, 10, 50, 12, 60, 36])
for n, s in enumerate(order, 1):
    r = LEDGER.get(s["id"], {"검증상태": "묶음(" + ", ".join(s.get("ids", [])) + ")", "출처URL": ""}); ck = R[s["id"]]
    ws.append([n if ck["status"] == "통과" else "보류", s["id"], s["title"], ck["cards"], ck["status"], " / ".join(ck["approval"]), r.get("검증상태", ""), r.get("출처URL", ""), s["cards"][0].get("title", "")])
    fill = {"통과": "E8F5E9", "승인 필요": "FFF8E1", "보류": "FFEBEE"}[ck["status"]]
    for c in ws[ws.max_row]: c.fill = PatternFill("solid", fgColor=fill); c.alignment = Alignment(wrap_text=True, vertical="top")
ws2 = wb.create_sheet("숫자대조")
head(ws2, ["ID", "장", "칸", "원고 숫자", "장부 사실 문장에서 찾은 위치(앞뒤 20자)"], [9, 5, 8, 10, 80])
for s in S:
    fact = " ".join(LEDGER.get(i, {}).get(k, "") for i in s.get("ids", [s["id"]]) for k in ("주제", "통념", "사실", "행동", "훅", "혜택숫자"))
    for i, c in enumerate(s["cards"], 1):
        for k in ("title", "sub", "setup", "punch"):
            for n in nums(c.get(k, "")):
                j = fact.find(n)
                ctx = fact[max(0, j - 20): j + len(n) + 20] if j >= 0 else ("허용: " + s.get("allow_reason", "")) if n in s.get("allow_nums", []) else "못 찾음"
                ws2.append([s["id"], i, k, n, ctx])
ws3 = wb.create_sheet("캡션·대체텍스트")
head(ws3, ["ID", "캡션(첫 줄 훅)", "대체텍스트(장별)"], [9, 80, 80])
for s in S:
    alt = " | ".join(f"{i}장: " + " ".join(x for x in (c.get("title"), c.get("setup"), c.get("punch"), c.get("sub")) if x) for i, c in enumerate(s["cards"], 1))
    ws3.append([s["id"], s["caption"], alt])
    for c in ws3[ws3.max_row]: c.alignment = Alignment(wrap_text=True, vertical="top")
ws4 = wb.create_sheet("검수 상세")
head(ws4, ["ID", "상태", "오류", "경고"], [9, 10, 60, 60])
for s in S:
    ck = R[s["id"]]; ws4.append([s["id"], ck["status"], " / ".join(ck["errors"]), " / ".join(ck["warns"])])
wb.save(B / "카드뉴스_양산_목록.xlsx")
print(len(S), "세트,", sum(1 for s in S if R[s["id"]]["status"] == "통과"), "통과,", sum(R[s["id"]]["cards"] for s in S), "장")

# 4) 세트 폴더마다 게시 준비 파일(캡션·대체텍스트·검수 결과)
for s in S:
    o = B / "out" / s["id"]; ck = R[s["id"]]
    (o / "caption.txt").write_text(s["caption"] + "\n", encoding="utf-8")
    def _icon(c):  # 그림 속 글자도 대체텍스트에 (화면 낭독기 사용자는 그림 글자를 못 읽음)
        ic = c.get("icon") or {}; t = ic.get("t")
        if t == "big": return f"[큰 글자 '{ic.get('v')}']"
        if t == "check": return "[체크 목록: " + ", ".join(ic.get("items", [])) + "]"
        if t == "vs": return f"[비교: {ic.get('a')} 대 {ic.get('b')}]"
        if t == "phone": return f"[휴대폰 화면 '{ic.get('v')}']"
        return {"q": "[물음표 그림]", "warn": "[주의 표시]", "dog": "[강아지 얼굴 그림]", "cat": "[고양이 얼굴 그림]"}.get(t, "")
    def _alt(i, c):
        parts = [x for x in (c.get("title"), c.get("setup"), c.get("punch"), c.get("sub")) if x]
        if _icon(c): parts.insert(0, _icon(c))
        if c.get("src"): parts.append(f"(출처: {c['src']})")
        return f"{i}장: " + " ".join(parts)
    (o / "alt.txt").write_text("\n".join(_alt(i, c) for i, c in enumerate(s["cards"], 1)) + "\n", encoding="utf-8")
    (o / "check.txt").write_text(f"상태: {ck['status']}\n승인 필요: {' / '.join(ck['approval']) or '없음'}\n오류: {' / '.join(ck['errors']) or '없음'}\n경고: {' / '.join(ck['warns']) or '없음'}\n", encoding="utf-8")

# 5) 게시 일정 초안(운영자 승인 전 초안): 하루 1시간 운영 기준 주 3회(월·수·금), 시즌 소재 먼저
import datetime as _dt
start = _dt.date(2027, 1, 4)  # 첫 월요일
days, d0 = [], start
while len(days) < len([s for s in order if R[s["id"]]["status"] == "통과" and s["id"] not in XMAS]):
    if d0.weekday() in (0, 2, 4): days.append(d0)
    d0 += _dt.timedelta(days=1)
lines = ["# 게시 일정 초안 (운영자 승인 전, 게시하지 않음)", "", "- 기준: CLAUDE.md 하루 1시간 → 주 3회(월·수·금), 겨울·연말·설 소재 먼저, 같은 시리즈는 연속 배치 피함", "- 승인 필요 세트는 일정에서 뺌(아래 별도 목록)", "", "| 날짜 | 요일 | ID | 제목 |", "|---|---|---|---|"]
k = 0
for s in order:
    if R[s["id"]]["status"] != "통과" or s["id"] in XMAS: continue
    dd = days[k]; k += 1
    lines.append(f"| {dd.isoformat()} | {'월화수목금토일'[dd.weekday()]} | {s['id']} | {s['title']} |")
lines += ["", "## 2027년 12월 후보(크리스마스 소재, 1월엔 시기 지남)", ""] + [f"- {s['id']} {s['title']}" for s in order if s["id"] in XMAS]
lines += ["", "## 승인 필요(일정 밖)", ""] + [f"- {s['id']} {s['title']}: {' / '.join(R[s['id']]['approval'])}" for s in order if R[s["id"]]["status"] == "승인 필요"]
(B / "게시일정_초안.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# 6) 캡션 끝 해시태그(일반 분류어만, 사실 주장 없음) → caption.txt에 덧붙임
def tags(s):
    import importlib.util as _u  # 카드 그림과 같은 개/고양이 판단을 씀(불일치 방지)
    _sp = _u.spec_from_file_location("gen", str(B / "gen.py")); _g = _u.module_from_spec(_sp); _sp.loader.exec_module(_g)
    import json as _j
    t = s["title"] + s["caption"] + _j.dumps(s["cards"], ensure_ascii=False)
    c = sum(t.count(w) for w in ("고양이", "집사", "냥")); d = sum(t.count(w) for w in ("강아지", "산책", "개가", "개는", "개를", "개도", "견"))
    if "고양이" not in s["title"] and "강아지" not in s["title"] and c and d and min(c, d) / max(c, d) >= 0.2:
        base = ["#반려견", "#반려묘"]  # 개·고양이 둘 다 해당
    else:
        base = ["#고양이정보", "#집사"] if _g.animal_of(dict(s)) == "cat" else ["#강아지정보", "#견주"]
    return " ".join(base + ["#반려동물", "#반려생활팁", "#와진짜"])
for s in S:
    o = B / "out" / s["id"]
    (o / "caption.txt").write_text(s["caption"] + "\n\n" + tags(s) + "\n", encoding="utf-8")
print("일정", k, "건")
