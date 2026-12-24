"""md 콘텐츠 → course.json → dist/index.html. 사용: python3 tools/build.py"""
import json, pathlib, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = root / "src"
r = subprocess.run([sys.executable, str(root / "tools" / "course_md_to_json.py"), str(src)])
if r.returncode: sys.exit(r.returncode)
data = json.loads((src / "course.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
figs = (src / "app" / "figures.js").read_text(encoding="utf-8").replace("const F = ", "window.FIGS = ", 1)
html = (src / "app" / "template.html").read_text(encoding="utf-8").replace("/*COURSE*/", blob).replace("/*FIGS*/", figs)
(root / "dist").mkdir(exist_ok=True)
(root / "dist" / "index.html").write_text(html, encoding="utf-8")
print("dist/index.html", len(html.encode()), "bytes")
