"""C9 콘텐츠 무결성 검사. 사용: python3 tools/content_check.py"""
import json, re, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((root / "src" / "course.json").read_text(encoding="utf-8"))
figs = set(re.findall(r"^\s*'([^']+)':\s*\(\)", (root / "src" / "app" / "figures.js").read_text(encoding="utf-8"), re.M))
issues = []
def texts(o, where):
    if isinstance(o, str): yield where, o
    elif isinstance(o, list):
        for i, x in enumerate(o): yield from texts(x, f"{where}[{i}]")
    elif isinstance(o, dict):
        for k, v in o.items(): yield from texts(v, f"{where}.{k}")
for d in C["days"]:
    w = d["id"]
    for s in d["sources"]:
        if not isinstance(s, str): issues.append(f"{w}: 문자열 아닌 출처 {s}")
    for where, t in texts(d, w):
        if t.count("**") % 2: issues.append(f"{where}: 짝 안 맞는 ** · {t[:40]}")
        if re.search(r"앱 구현|TODO|FIXME|개발자용|구현 메모", t): issues.append(f"{where}: 개발자 메모 노출 · {t[:40]}")
        if "연초록" in t: issues.append(f"{where}: 그림과 다른 색 이름(연초록)")
        if t.count("(") != t.count(")") and not where.endswith(".id"): issues.append(f"{where}: 괄호 짝 안 맞음 · {t[:50]}")
        if t.count("“") != t.count("”"): issues.append(f"{where}: 따옴표 짝 안 맞음 · {t[:50]}")
    for si, sc in enumerate(d["screens"]):
        for b in sc["blocks"]:
            if b["type"] == "figure":
                key = b["id"]
                if b.get("table"):
                    for r in b["table"]["rows"]:
                        k = key + "/" + r[0].replace("**", "")
                        if k not in figs: issues.append(f"{w}: 그림 없음 {k}")
                elif key not in figs: issues.append(f"{w}: 그림 없음 {key}")
            if b["type"] == "checklist":
                for it in b["items"]:
                    a = it.get("answer")
                    if a is not None and (len(a) < 2 or a[0] in ")]," or it["text"].rstrip().endswith(("(", "예:"))): issues.append(f"{w}: 체크 항목이 정답으로 잘못 쪼개짐 · {it['text'][-20:]} → {a}")
    if not d["quiz"].get("q") or not d["quiz"].get("a"): issues.append(f"{w}: 퀴즈 빈칸")
print(f"콘텐츠 검사: 20일 · 문제 {len(issues)}건")
for i in issues: print(" -", i)
(root / "results").mkdir(exist_ok=True)
(root / "results" / "content.json").write_text(json.dumps({"issues": issues}, ensure_ascii=False, indent=1), encoding="utf-8")
sys.exit(1 if issues else 0)
