"""course.json을 미니앱 HTML에 넣어 index.html 생성. 사용: python3 build.py"""
import json, pathlib
here = pathlib.Path(__file__).parent
data = json.loads((here.parent / "course.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
html = (here / "template.html").read_text(encoding="utf-8").replace("/*COURSE*/", blob).replace("/*FIGS*/", (here / "figures.js").read_text(encoding="utf-8").replace("const F = ", "window.FIGS = ", 1))
(here / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html.encode()), "bytes")
# 문법 검사: 빌드가 깨진 스크립트를 만들면 바로 멈춘다 (4회차 때 백틱 하나로 앱이 안 뜬 사고 재발 방지)
import re, subprocess, tempfile, sys
js = "\n".join(re.findall(r"<script>([\s\S]*?)</script>", html))
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f: f.write(js)
r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
if r.returncode: print("문법 오류:", r.stderr[:600]); sys.exit(1)
print("문법 검사 통과")
