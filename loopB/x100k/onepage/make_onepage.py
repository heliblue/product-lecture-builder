"""10만배 결과 한 장(전후 비교). 최초 = 첫 리포트 초안(07:24 커밋 1791f13), 최종 = 현재 파일."""
import csv,collections,subprocess,re,html,os,datetime
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
j=R('../x1_judge.csv'); src=R('../sources.csv')
c=collections.Counter(o['판정'] for o in j)
rep=open('../report.md',encoding='utf-8').read()
rank=[re.sub(r'\s*\(B-.*','',l.split('|')[2]).strip() for l in rep.splitlines() if re.match(r'^\| [1-5] \| F',l)]
first=subprocess.run(['git','show','1791f13:loopB/x100k/report.md'],capture_output=True,text=True).stdout
frank=[re.sub(r'\s*\(B-.*','',l.split('|')[2]).strip() for l in first.splitlines() if re.match(r'^\| [1-5] \| F',l)]
fsrc=subprocess.run(['git','show','1791f13:loopB/x100k/sources.csv'],capture_output=True,text=True).stdout
fsrc_n=len(list(csv.DictReader(fsrc.splitlines())))
ver=subprocess.run(['python3','verify.py'],cwd='..',capture_output=True,text=True).stdout.strip().splitlines()[-1]
fold_groups=len(re.findall(r'^\| F\d+ .*(접음|→ 접음)',rep,flags=re.M))
fold_groups=sum(1 for l in rep.split('## 8.')[1].split('## 9.')[0].splitlines() if l.startswith('| F') and ('접음' in l or '무료' in l or '다수' in l))
appr=[l.strip() for l in rep.split('## 7.')[1].split('## 8.')[0].splitlines() if re.match(r'^\d+\.',l.strip())]
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d %H:%M')
def li(xs,hi=None): return ''.join(f'<li{" class=hi" if hi and i==0 else ""}>{html.escape(x)}</li>' for i,x in enumerate(xs))
E=html.escape
page=f'''<!doctype html><html lang=ko><meta charset=utf-8><title>10만배 결과 한 장</title><style>
body{{font-family:'Noto Sans KR','Apple SD Gothic Neo',sans-serif;margin:0;background:#f5f5f2;color:#1f1f1f}}
.w{{width:1500px;margin:0 auto;padding:36px}}h1{{margin:0 0 4px;font-size:34px}}.sub{{color:#666;margin-bottom:22px}}
.grid{{display:grid;grid-template-columns:1fr 60px 1fr;gap:0;align-items:stretch}}
.card{{background:#fff;border-radius:14px;padding:24px 28px;box-shadow:0 1px 3px #0001}}.before{{border-top:6px solid #9aa0a6}}.after{{border-top:6px solid #1a73e8}}
.arrow{{display:flex;align-items:center;justify-content:center;font-size:40px;color:#1a73e8}}
h2{{margin:0 0 12px;font-size:22px}}.k{{display:flex;gap:14px;margin:10px 0 16px}}.t{{flex:1;background:#f1f3f4;border-radius:10px;padding:12px}}
.t b{{display:block;font-size:28px}}.t span{{font-size:13px;color:#555}}ol{{margin:6px 0 0 20px;padding:0}}li{{margin:4px 0}}li.hi{{font-weight:700;color:#1a73e8}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}}.note{{font-size:13px;color:#666;margin-top:14px}}
.tag{{display:inline-block;background:#e8f0fe;color:#1a57b5;border-radius:6px;padding:2px 8px;font-size:13px;margin-right:6px}}</style>
<div class=w><h1>10만배 목표 결과 — 최초 vs 최종</h1><div class=sub>기준: 결제 1건 → 결제 10만 건까지 갈 수 있는 구조 · 대상 B·C 등급 282건 · 생성 {now} KST · 브랜치 loop-b · loopB/x100k/</div>
<div class=grid><div class="card before"><h2>최초 결과 (첫 리포트 초안, 07:24)</h2>
<div class=k><div class=t><b>282</b><span>다시 거른 아이디어</span></div><div class=t><b>{fsrc_n}</b><span>출처 행</span></div><div class=t><b>21</b><span>1차 접음</span></div></div>
<b>후보 순위</b><ol>{li(frank,1)}</ol>
<div class=note>묶음 접음: 관리비(무료 공공 서비스)·중개사(경쟁 다수) 2개 · 반대 검색 4건</div></div>
<div class=arrow>→</div>
<div class="card after"><h2>최종 결과 ({now[11:]})</h2>
<div class=k><div class=t><b>{len(j)}</b><span>판정 (후보 {c['후보']} · 보류 {c['후순위']} · 접음 {c['접음']})</span></div><div class=t><b>{len(src)}</b><span>출처 행</span></div><div class=t><b>{fold_groups}</b><span>묶음 접음</span></div></div>
<b>최종 후보 순위</b><ol>{li(rank,1)}</ol>
<div class=note>바뀐 점: F5↔F1 순위 교체 · F2 범위에 문자·카톡 고지 추가 · 개인정보 동의·위탁 조건 추가 · F6 국내 교회 수 범위로 정정 · 자막·숙소 사진·전기차 충전 접음</div></div></div>
<div class=row><div class=card><h2>운영자 승인이 필요한 것</h2><ol>{li([re.sub(r'^\d+\.\s*','',a) for a in appr])}</ol></div>
<div class=card><h2>스스로 검증한 근거</h2><ul><li>검증 스크립트(verify.py): <span class=tag>{E(ver)}</span></li><li>282/282 판정, 빈 칸 0, 금지 출처(크몽·일베·틸노트·에누리·다나와) 0</li><li>순위표의 숫자마다 같은 행에 출처 링크</li><li>소업종 기본 판정 표본 4/4 일치, 보류 무작위 10건 판정 10/10 유지(이유 1건 정정)</li><li>최종 후보마다 반대 검색 1회 이상</li></ul>
<div class=note>1순위 근거: 고령자 포함 가구 713만 7천(통계청)의 0.12%면 연 10만 결제. 국내 전용 상용 서비스 미확인, 해외 Carefull 월 $12.99. 반대: 70대 이상 디지털 역량 29.4%, 종이 우편 -19.2%.</div></div></div></div></html>'''
open('onepage.html','w',encoding='utf-8').write(page)
print('ok',rank,frank,len(src),ver)
