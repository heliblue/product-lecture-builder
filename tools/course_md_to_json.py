"""「말로 만드는 사람」 md 콘텐츠 검사기 + JSON 변환기.
사용: python3 tools/course_md_to_json.py study/uiux/duet
- SPEC.md 규칙 위반이 있으면 목록을 출력하고 종료 코드 1
- 통과하면 <폴더>/course.json 생성
"""
import sys, re, json, pathlib, yaml

TYPES = ["기본", "배경", "학습", "실전", "참고"]
SCREENS = {"scene", "key", "concept", "practice", "check"}
REQ = {"id": str, "day": int, "week": int, "week_theme": str, "type": str, "title": str, "minutes": int,
       "goal": str, "quiz": dict, "mission": str, "review": list, "next_teaser": str, "sources": list}
MAX_BLOCKS = 7

FIGS = set(); SOLO = set()  # 앱 그림 사전의 이름. app/figures.json에서 읽는다

def split_front(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m: raise ValueError("앞머리(--- … ---)가 없음")
    return yaml.safe_load(m.group(1)), m.group(2)

def parse_blocks(body, speakers, errs, where):
    lines = body.split("\n"); blocks = []; i = 0
    def push(b): blocks.append(b)
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        if ln.startswith("```"):
            lang = ln[3:].strip(); buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"): buf.append(lines[i]); i += 1
            if i >= len(lines): errs.append(f"{where}: 코드 블록이 닫히지 않음")
            if lang != "prompt": errs.append(f"{where}: 코드 블록 언어는 prompt만 허용 (지금: '{lang}')")
            push({"type": "prompt", "text": "\n".join(buf)}); i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells): rows.append(cells)
                i += 1
            widths = {len(r) for r in rows}
            if len(widths) != 1: errs.append(f"{where}: 표의 칸 수가 줄마다 다름")
            push({"type": "table", "headers": rows[0], "rows": rows[1:]}); continue
        if ln.startswith("🖼 "):
            fid, _, cap = ln[2:].strip().partition(" | ")
            if fid not in FIGS: errs.append(f"{where}: 모르는 그림 이름 '{fid}' (허용: {', '.join(sorted(FIGS))})")
            push({"type": "figure", "id": fid, "caption": cap or None}); i += 1; continue
        m = re.match(r"^- (\S+?): (.+)$", ln)
        if m and m.group(1) in speakers:
            push({"type": "dialogue", "speaker": m.group(1), "text": m.group(2)}); i += 1; continue
        if re.match(r"^- \[ \] ", ln):
            items = []
            while i < len(lines) and re.match(r"^- \[ \] ", lines[i]):
                t = lines[i][6:]; q, _, a = t.partition(" → ")
                items.append({"text": q, "answer": a or None}); i += 1
            push({"type": "checklist", "items": items}); continue
        if re.match(r"^(- |\d+\. )", ln):
            ordered = bool(re.match(r"^\d+\. ", ln)); items = []
            while i < len(lines) and (re.match(r"^(- |\d+\. )", lines[i]) or lines[i].startswith("   ")):
                if lines[i].startswith("   "): items[-1] += "\n" + lines[i].strip()
                else: items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            push({"type": "list", "ordered": ordered, "items": items}); continue
        for mark, typ in (("> ", "quote"), ("❌ ", "bad"), ("✅ ", "good"), ("💡 ", "note")):
            if ln.startswith(mark):
                push({"type": typ, "text": ln[len(mark):]}); i += 1; break
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(```|\||- |\d+\. |> |❌ |✅ |💡 |🖼 )", lines[i]):
                buf.append(lines[i]); i += 1
            push({"type": "paragraph", "text": " ".join(buf)})
    out = []
    for b in blocks:  # 그림 바로 뒤 표는 그림 카드의 글로 합친다
        if b["type"] == "table" and out and out[-1]["type"] == "figure" and "table" not in out[-1] and out[-1]["id"] not in SOLO:
            out[-1]["table"] = {"headers": b["headers"], "rows": b["rows"]}
            for r in b["rows"]:
                k = out[-1]["id"] + "/" + r[0].replace("**", "")
                if k not in FIGS: errs.append(f"{where}: 그림 '{k}'가 그림 사전에 없음")
            continue
        out.append(b)
    return out

def main(root):
    root = pathlib.Path(root); errs = []; warns = []
    fj = root / "app" / "figures.js"
    if fj.exists():
        for k in re.findall(r"^\s*'([^']+)'\s*:", fj.read_text(encoding="utf-8"), re.M):
            FIGS.add(k); FIGS.add(k.split("/")[0])
            if "/" not in k: SOLO.add(k)
    cmeta, cbody = split_front((root / "course.md").read_text(encoding="utf-8"))
    speakers = {c["name"] for c in cmeta["characters"]}
    days = []
    files = sorted((root / "days").glob("d*.md"))
    if len(files) != cmeta["days"]: errs.append(f"days/ 파일 수 {len(files)} ≠ course.md days {cmeta['days']}")
    for f in files:
        meta, body = split_front(f.read_text(encoding="utf-8")); w = f.name
        for k, t in REQ.items():
            if k not in meta: errs.append(f"{w}: 앞머리 '{k}' 없음")
            elif not isinstance(meta[k], t): errs.append(f"{w}: '{k}' 형식이 {t.__name__}가 아님")
        if "yesterday_answer" not in meta: errs.append(f"{w}: 'yesterday_answer' 없음")
        if meta.get("id") != f.stem: errs.append(f"{w}: id가 파일 이름과 다름")
        d = meta.get("day", 0)
        if meta.get("id") != f"d{d:02d}": errs.append(f"{w}: id와 day 불일치")
        if meta.get("week") != (d - 1) // 5 + 1: errs.append(f"{w}: week 값 오류")
        if meta.get("type") != TYPES[(d - 1) % 5]: errs.append(f"{w}: 요일 규칙상 type은 {TYPES[(d-1)%5]}")
        if not {"q", "a"} <= set(meta.get("quiz", {})): errs.append(f"{w}: quiz에 q·a 필요")
        parts = re.split(r"^## \[(\w+)\] (.+)$", body, flags=re.M)
        if parts[0].strip(): errs.append(f"{w}: 첫 화면 제목 전에 글이 있음")
        screens = []
        for j in range(1, len(parts), 3):
            st, title, sbody = parts[j], parts[j+1].strip(), parts[j+2]
            where = f"{w} [{st}] {title}"
            if st not in SCREENS: errs.append(f"{where}: 알 수 없는 화면 종류"); continue
            blocks = parse_blocks(sbody, speakers, errs, where)
            if st == "key":
                ks = [b for b in blocks if b["type"] == "quote"]
                if len(ks) != 1: errs.append(f"{where}: key 화면에는 '> 핵심 한 줄'이 정확히 1개")
                else: ks[0]["type"] = "key"
            if st == "scene" and not any(b["type"] == "dialogue" for b in blocks): errs.append(f"{where}: 대화가 없음")
            for b in blocks:
                if b["type"] == "paragraph" and re.match(r"^- \S+: ", b["text"]): errs.append(f"{where}: 등록되지 않은 인물 대화")
            if len(blocks) > MAX_BLOCKS: warns.append(f"{where}: 블록 {len(blocks)}개 (권장 {MAX_BLOCKS} 이하)")
            screens.append({"type": st, "title": title, "blocks": blocks})
        kinds = [s["type"] for s in screens]
        if kinds[:2] != ["scene", "key"]: errs.append(f"{w}: 화면 순서는 scene → key로 시작해야 함")
        if "practice" not in kinds: errs.append(f"{w}: practice 화면이 최소 1개 필요")
        days.append({**meta, "screens": screens})
    for a, b in zip(days, days[1:]):
        if b.get("yesterday_answer") != a["quiz"]["a"]: errs.append(f"{b['id']}: yesterday_answer가 {a['id']} 퀴즈 정답과 다름")
    if days and days[0].get("yesterday_answer") is not None: errs.append("d01: yesterday_answer는 null")
    for x in warns: print("주의 ·", x)
    if errs:
        for x in errs: print("오류 ·", x)
        sys.exit(1)
    out = {"course": {**cmeta, "intro_md": cbody.strip()}, "days": days}
    (root / "course.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    n_sc = sum(len(d["screens"]) + 1 for d in days)
    print(f"통과 · {len(days)}일 · 화면 {n_sc}개(미션 화면 포함) · {root/'course.json'}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "study/uiux/duet")
