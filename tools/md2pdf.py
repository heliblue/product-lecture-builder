"""마크다운 여러 개를 하나의 PDF로 합친다.
사용: python3 tools/md2pdf.py 출력.pdf "제목" a.md b.md ...
필요: pip install markdown, 나눔 폰트, Playwright(Chromium)
"""
import sys, subprocess, tempfile, os, html, datetime
import markdown

out, title, files = sys.argv[1], sys.argv[2], sys.argv[3:]
css = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: 'NanumGothic','NanumSquareRound',sans-serif; font-size: 11pt; line-height: 1.65; color:#222; }
h1 { font-size: 19pt; border-bottom: 3px solid #2b59c3; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 14.5pt; color:#2b59c3; margin-top: 22px; }
h3 { font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.8pt; page-break-inside: avoid; }
th, td { border: 1px solid #ccd; padding: 6px 8px; vertical-align: top; }
th { background: #eef2fb; }
pre { background: #f5f6f8; border-left: 4px solid #2b59c3; padding: 10px 12px; white-space: pre-wrap; font-family: 'NanumGothicCoding',monospace; font-size: 9.8pt; page-break-inside: avoid; }
code { font-family: 'NanumGothicCoding',monospace; background:#f0f1f4; padding: 0 3px; }
pre code { background: none; padding: 0; }
blockquote { margin: 10px 0; padding: 8px 12px; background: #fff8e6; border-left: 4px solid #f0a500; }
a { color: #2b59c3; text-decoration: none; }
.chapter { page-break-before: always; }
.cover { height: 240mm; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 28pt; border: none; }
.cover p { font-size: 12pt; color: #555; }
.toc li { margin: 6px 0; }
"""
parts, toc = [], []
for f in files:
    text = open(f, encoding="utf-8").read()
    first = next((l[2:] for l in text.splitlines() if l.startswith("# ")), os.path.basename(f))
    toc.append(f"<li>{html.escape(first)}</li>")
    parts.append('<section class="chapter">' + markdown.markdown(text, extensions=["tables", "fenced_code"]) + "</section>")
cover = (f'<div class="cover"><h1>{html.escape(title)}</h1>'
         f'<p>{datetime.date.today():%Y-%m-%d}</p><ol class="toc">{"".join(toc)}</ol></div>')
doc = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head><body>{cover}{"".join(parts)}</body></html>'

tmp = tempfile.mkdtemp()
hp = os.path.join(tmp, "doc.html")
open(hp, "w", encoding="utf-8").write(doc)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{hp}');await p.pdf({{path:{os.path.abspath(out)!r},format:'A4',printBackground:true,
displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#888"><span class=pageNumber></span> / <span class=totalPages></span></div>',
margin:{{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'}}}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print(out)
