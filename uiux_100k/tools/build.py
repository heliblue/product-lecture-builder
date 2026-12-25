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
import sys
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist" / "index.html"  # 검사 중엔 다른 경로로 빌드
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding="utf-8")
print(out, len(html.encode()), "bytes")
