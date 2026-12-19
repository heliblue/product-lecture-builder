"""course.json을 미니앱 HTML에 넣어 index.html 생성. 사용: python3 build.py"""
import json, pathlib
here = pathlib.Path(__file__).parent
data = json.loads((here.parent / "course.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
html = (here / "template.html").read_text(encoding="utf-8").replace("/*COURSE*/", blob).replace("/*FIGS*/", (here / "figures.js").read_text(encoding="utf-8").replace("const F = ", "window.FIGS = ", 1))
(here / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html.encode()), "bytes")
