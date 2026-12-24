import csv,re,collections
ok=True
r=list(csv.DictReader(open('x1_judge.csv',encoding='utf-8-sig')))
p=list(csv.DictReader(open('pool_BC.csv',encoding='utf-8-sig')))
codes={'후보','후순위','접음','제외'};vals={'◎','○','△','✕','—'}
blank=sum(1 for o in r for k in ('X1모수','X2반복','X3사람손','X4규모위험','X5무광고','판정','이유') if not o[k])
bad=sum(1 for o in r if o['판정'] not in codes or any(o[k] not in vals for k in ('X1모수','X2반복','X3사람손','X4규모위험','X5무광고')))
c=collections.Counter(o['판정'] for o in r)
print(f"V1 행수 {len(r)}/{len(p)}, 빈칸 {blank}, 잘못된 코드 {bad}");ok&=len(r)==len(p)==282 and blank==0 and bad==0
t=open('report.md',encoding='utf-8').read()
sec=t.split('## 4.')[1].split('## 5.')[0]
rows=[l for l in sec.splitlines() if l.startswith('| ') and re.search(r'\d',l) and not l.startswith('| 순위') and not l.startswith('|---')]
miss=[l[:40] for l in rows if 'http' not in l]
print(f"V2 4절 숫자 행 {len(rows)}, URL 없는 행 {len(miss)}",miss);ok&=not miss
s6=t.split('## 6.')[1].split('## 7.')[0]
m=[l[:30] for l in s6.splitlines() if '기본 판정 표본' in l and l.count('http')<4];print('V2 6절 표본행 URL 4개 이상:',not m);ok&=not m
src=list(csv.DictReader(open('sources.csv',encoding='utf-8-sig')))
nourl=[s['지표'] for s in src if 'http' not in s['출처URL']];print(f"V3 sources {len(src)}행, URL 없는 행 {len(nourl)}");ok&=not nourl
bk=('kmong.com','ilbe.com','tilnote.io','enuri','danawa')
hit=[u for u in re.findall(r'https?://[^\s)\]]+',t+open('sources.csv').read()) if any(b in u for b in bk)];print('금지 출처',len(hit));ok&=not hit
exp="후보 49, 후순위 211, 접음 21, 제외 1"
print('V5 재집계',dict(c),'리포트 표기 일치:',exp in t and c['후보']==49 and c['후순위']==211 and c['접음']==21 and c['제외']==1)
ok&=c['후보']==49 and c['후순위']==211 and c['접음']==21
x4=sum(1 for o in r if o['판정']=='접음' and o['X4규모위험']=='✕');x3=sum(1 for o in r if o['판정']=='접음' and o['X3사람손']=='✕')
print(f"V5 접음 내역 X4 {x4} / X3 {x3}");ok&=(x4,x3)==(20,1)
print('전체 통과' if ok else '실패 있음')
