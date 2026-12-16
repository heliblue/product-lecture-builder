# 사용: python3 data/topic_rounds/report/fill.py HH:MM [YYYY-MM-DD]
#  → 템플릿 숫자를 장부 기준으로 채워 통합 파일 최종.md 안의 그날 날짜 구역을 넣거나 바꾼다(파일은 하나, 지난 날짜 구역은 그대로).
import csv,collections,sys
import os,subprocess
ROOT=subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip()
d=ROOT+'/data/topic_rounds/'
t=open(d+'report/최종_template.md',encoding='utf-8').read()
e=list(csv.DictReader(open(d+'events.csv',encoding='utf-8-sig')))
i=list(csv.DictReader(open(d+'ideas.csv',encoding='utf-8-sig')))
c=collections.Counter(r['이벤트'] for r in e)
codes=collections.Counter(r['사유코드'] for r in e if r['이벤트'] in('1차탈락','중복','제외','반박탈락'))
last=max(int(x['라운드']) for x in i)
g=collections.defaultdict(list)
for r in e:
  if r['이벤트'] in('1차탈락','중복','제외','1차통과') and r['G1']:
    for k in 'G1 G2 G3 G4 G5 G6'.split(): g[k].append(int(r[k]))
av={k:f"{sum(v)/len(v):.2f}" for k,v in g.items()}
cands=c['생성']; dup=c['중복']
rep={'{ROUNDS}':str(last),'{LAST}':f"{last:02d}",'{CANDS}':f"{cands:,}",'{DUP}':f"{dup:,}",'{DUPPCT}':f"{dup/cands*100:.1f}",
 '{C_DUP}':str(codes['D-DUP']),'{C_G3}':str(codes['D-G3']),'{C_G6}':str(codes['D-G6']),'{C_G4}':str(codes['D-G4']),'{C_G5}':str(codes['D-G5']),
 '{TRACKB}':str(sum(1 for x in i if x['트랙']=='B'))}
for k,v in rep.items(): t=t.replace(k,v)
t=t.replace('G1 1.70 / G2 1.06 / **G3 0.65** / G4 1.23 / G5 1.31 / **G6 0.50**',f"G1 {av['G1']} / G2 {av['G2']} / **G3 {av['G3']}** / G4 {av['G4']} / G5 {av['G5']} / **G6 {av['G6']}**")
t=t.replace('| 반박 검수 탈락 | 10건 |',f"| 반박 검수 탈락 | {c['반박탈락']}건 (events.csv 기준, 그 밖 1건은 반박 단계에서 G4·G5 재채점 탈락) |")
t=t.replace('> 상태: 초안(19:55). 21:00 종료 시 숫자를 다시 갱신한다.',f"> 상태: 최종({sys.argv[1]} KST 기준 숫자). 마지막 라운드 R{last:02d}.")
import datetime,zoneinfo
sys.path.insert(0,ROOT+'/tools'); from daysection import upsert
day=sys.argv[2] if len(sys.argv)>2 else datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Seoul')).strftime('%Y-%m-%d')
act=upsert(d+'최종.md',day,t,'주제 순환 루프 최종 보고',f"마지막 라운드 R{last:02d}, 후보 {cands:,}개, 1차통과 {c['1차통과']}건, 챔피언 {max(c['챔피언진입']-c['재심강등'],0)}개",sys.argv[1])
print(rep,av)
