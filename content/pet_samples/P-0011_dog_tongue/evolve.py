# 자문자답 회차 적용: python3 evolve.py 13 100 → plan.py의 ops를 차례로 적용, 회차마다 렌더·versions/vNN 저장·rounds.json 기록
# (11·12회차는 이 파일 이전 버전으로 적용됨. 기록은 rounds.json)
import json, subprocess, shutil, sys
from pathlib import Path
H = Path(__file__).parent; sys.path.insert(0, str(H)); from plan import P
def card(s, pic): return next(c for c in s["cards"] if c["pic"] == pic)
def apply(n):
    R = P[n]; s = json.load(open(H / "script.json")); code = (H / "render.py").read_text()
    for op in R["ops"]:
        k = op[0]
        if k == "style": s.setdefault("style", {})[op[1]] = op[2]
        elif k == "set": card(s, op[1])[op[2]] = op[3]
        elif k == "del": card(s, op[1]).pop(op[2], None)
        elif k == "insert": s["cards"].insert(s["cards"].index(card(s, op[1])), dict(op[2]))
        elif k == "remove": s["cards"].remove(card(s, op[1]))
        elif k == "cap":
            assert op[1] in s["caption"], (n, op[1][:30]); s["caption"] = s["caption"].replace(op[1], op[2], 1)
        elif k == "capadd":
            assert op[1] in s["caption"], (n, op[1][:30]); s["caption"] = s["caption"].replace(op[1], op[1] + op[2], 1)
        elif k == "code":
            assert op[1] in code, (n, op[1][:60]); code = code.replace(op[1], op[2], 1)
    for i, c in enumerate(s["cards"], 1): c["n"] = i
    json.dump(s, open(H / "script.json", "w"), ensure_ascii=False, indent=1); (H / "render.py").write_text(code)
    for p in H.glob("0*.png"): p.unlink()
    subprocess.run(["python3", str(H / "render.py")], check=True)
    out = H / "versions" / f"v{n:02d}"; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    for p in H.glob("0*.png"): shutil.copy(p, out / p.name)
    log = json.load(open(H / "rounds.json")); log[str(n)] = {k: R[k] for k in ("q", "a", "change")}
    json.dump(log, open(H / "rounds.json", "w"), ensure_ascii=False, indent=1)
a, b = int(sys.argv[1]), int(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
for n in range(a, b + 1): apply(n); print("round", n, "ok")
