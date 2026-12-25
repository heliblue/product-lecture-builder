"""전후 이미지 한 페이지 결과보고 만들기. 사용: python3 tools/onepage.py → report/onepage.html
이미지는 report/ba/*.jpg(tools/beforeafter.js로 생성)를 data URI로 넣어 파일 하나로 만든다."""
import base64, json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
ba = root / "report" / "ba"
full = json.load(open(root / "results" / "audit_full_final.json"))["sum"]
e2e = json.load(open(root / "results" / "e2e.json"))
size = (root / "dist" / "index.html").stat().st_size
base = (root / "baseline_R7.html").stat().st_size

def img(name):
    return "data:image/jpeg;base64," + base64.b64encode((ba / name).read_bytes()).decode()

pairs = [
    ("home", "홈", "복습이 남으면 '복습 먼저'가 주 버튼, 과정표·그림 정리"),
    ("d04_quiz", "어제 퀴즈", "'정답 확인'(답을 적어야 켜짐)과 '모르겠어요'(복습에 자동 추가) 분리"),
    ("d02_practice", "실전", "내 지시문을 적고 좋은 지시문과 나란히 비교 · 복사 버튼"),
    ("d05_last", "점검의 날 미션", "과밀 정리, 단계 기준 표시, 미션이 비면 '건너뛰고 완료'(보조 모양)"),
    ("d11_figs", "그림 사전", "그림 글자 잘림 수정(검사로 25건 발견) · 다음 화면 안내"),
    ("review", "복습", "용어 통일·간격 표시·진행 막대, 하단 '홈' 중복 제거"),
]

rows = [
    ("접근성 표준 위반(axe)", "104", full["axe"]),
    ("글자 대비 위반", "11", full["contrast"]),
    ("누르는 영역 44px 미만", "306", full["target"]),
    ("작은 글자(앱 + 그림)", "422", full["small"] + full["smallSvg"]),
    ("넘침·그림 글자 잘림", "미측정", full["overflow"]),
    ("콘솔 오류", "0", full["consoleErrors"]),
]

cards = "".join(
    f"""<figure><figcaption><b>{t}</b><span>{d}</span></figcaption>
<div class="ba"><div><img src="{img(k + '_before.jpg')}" alt="{t} 개선 전(R7)" loading="lazy"><em>전 · R7</em></div>
<div><img src="{img(k + '_after.jpg')}" alt="{t} 개선 후" loading="lazy"><em class="a">후</em></div></div></figure>"""
    for k, t, d in pairs)

trs = "".join(f"<tr><td>{n}</td><td>{b}</td><td><b>{a}</b></td></tr>" for n, b, a in rows)

html = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>말로 만드는 사람 · 전후 결과보고</title>
<meta name="claude:search" content="학습 미니앱 「말로 만드는 사람」의 UI/UX 개선 전후를 한 페이지로 비교한 결과보고. 대표 화면 6쌍을 개선 전과 후 스크린샷으로 나란히 보여 주고, 자동 검사 숫자, 독립 채점 점수, 승인할 일과 접은 일을 정리했다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#111315);--ink:light-dark(#191b1f,#eef0f3);--sub:light-dark(#5b6068,#a9afb8);--line:light-dark(#e4e6ea,#2c3036);--soft:light-dark(#f3f4f6,#1c1f23);--blue:#2b59c3;--bt:light-dark(#2b59c3,#8fb0ff)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Noto Sans KR",system-ui,sans-serif;word-break:keep-all;overflow-x:clip}}
header{{background:var(--blue);color:#fff;padding:32px 16px 28px}}
.w{{max-width:1240px;margin:0 auto;padding:0 16px}}header .w{{padding:0}}
h1{{font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 12px;font-weight:800}}
header p{{margin:0;max-width:62ch;opacity:.92}}
.k{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:20px}}
.k div{{background:rgba(255,255,255,.12);border-radius:12px;padding:12px 14px}}.k b{{display:block;font-size:28px;line-height:1.2}}.k span{{font-size:14px;opacity:.9}}
h2{{font-size:22px;margin:36px 0 12px}}
.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px}}
figure{{margin:0;border:1px solid var(--line);border-radius:16px;padding:14px;background:var(--bg)}}
figcaption{{margin-bottom:10px}}figcaption b{{display:block;font-size:17px}}figcaption span{{font-size:14px;color:var(--sub)}}
.ba{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}.ba div{{position:relative}}
.ba img{{width:100%;display:block;border-radius:10px;border:1px solid var(--line)}}
.ba em{{position:absolute;left:6px;top:6px;font-style:normal;font-size:13px;font-weight:800;background:var(--ink);color:var(--bg);border-radius:999px;padding:1px 8px}}.ba em.a{{background:var(--blue);color:#fff}}
table{{width:100%;border-collapse:collapse;font-size:15px}}td,th{{padding:8px 6px;border-bottom:1px solid var(--line);text-align:left}}td:nth-child(n+2),th:nth-child(n+2){{text-align:right;white-space:nowrap}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:24px}}
ul{{padding-left:20px;margin:0}}li{{margin:4px 0}}
.note{{background:var(--soft);border-radius:12px;padding:12px 16px;font-size:14px;color:var(--sub);margin:28px 0 40px}}
.tag{{display:inline-block;font-size:13px;font-weight:700;color:var(--bt);border:1.5px solid currentColor;border-radius:999px;padding:0 8px;margin-right:4px}}
</style></head><body>
<header><div class="w">
<h1>전수 검사 2,268개 화면 상태에서 위반 0건, 독립 채점은 82점</h1>
<p>「말로 만드는 사람」 R7 → 개선판. 기계로 재는 기준(C1~C10)은 모두 통과했고, 화면만 보고 매기는 독립 채점(C11, 목표 95)은 82점(UI만 88점)에서 멈췄다. 남은 감점의 절반은 강의 원고 영역이라 승인이 필요하다.</p>
<div class="k"><div><b>0건</b><span>axe·대비·크기·44px·넘침·오류</span></div><div><b>{e2e['pass']}/{e2e['pass'] + e2e['fail']}</b><span>기능 시나리오 통과</span></div><div><b>82 · 88</b><span>독립 채점 총점 · UI만</span></div><div><b>+{(size / base - 1) * 100:.1f}%</b><span>파일 크기(R7 대비, 기준 10%)</span></div></div>
</div></header>
<main class="w">
<h2>개선 전후 6장면</h2>
<div class="g">{cards}</div>
<div class="two">
<section><h2>자동 검사 숫자</h2><table><thead><tr><th>항목</th><th>R7</th><th>최종</th></tr></thead><tbody>{trs}</tbody></table>
<p style="font-size:14px;color:var(--sub)">R7은 빠른 검사 252개 상태, 최종은 라이트·다크 × 글자 3단계 × 폭 390/360/320 전수 {full['states']:,}개 상태.</p></section>
<section><h2>승인할 일</h2><ul>
<li><span class="tag">A1</span>개선판을 원본 아티팩트에 반영할지</li>
<li><span class="tag">A2</span>실제 사람 1명 이상 시험(지금까지 사용자 0명, AI 검수자 4명)</li>
<li><span class="tag">A3</span>원고 변경: 지시서/지시문 통일, 어려운 용어 풀이, 분류 5종 축소, D5·D15 분량, 변형 복습 문항</li>
<li><span class="tag">A4</span>개선판 사본 공유(지금은 나만 보기)</li></ul>
<h2>접은 일</h2><ul>
<li>서술형 자동 채점: 오판 위험 → 핵심 단어 일치만 참고로 표시</li>
<li>원고 직접 수정·원본 덮어쓰기: 금지 사항</li>
<li>독립 채점 95점: 4회 최고 82점, 검수자끼리 정반대 지적이 있어 사람 시험이 먼저</li></ul></section>
</div>
<p class="note">반대 근거: 실제 사용자 0명, 헤드리스 크롬 1종에서만 검사(사파리·실기기 화면낭독기 미확인), 독립 채점도 AI라 ±3점 이상 흔들림. 자세한 근거는 uiux_100k/REPORT.md.</p>
</main></body></html>"""
out = root / "report" / "onepage.html"
out.write_text(html, encoding="utf-8")
print(out, len(html.encode()), "bytes")
