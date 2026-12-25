# 나눠 돌린 전수 검사 결과 합치기: python3 tools/merge.py out.json a.json b.json
import json,sys
out,*ins=sys.argv[1:]; st=[];er=[]
for f in ins: d=json.load(open(f)); st+=d['states']; er+=d.get('errors',[])
s={'states':len(st),'axe':0,'contrast':0,'small':0,'smallSvg':0,'target':0,'overflow':0,'consoleErrors':len(er),'byRule':{}}
for x in st:
  for v in x['axe']: s['axe']+=v['n']; s['byRule']['axe:'+v['id']]=s['byRule'].get('axe:'+v['id'],0)+v['n']
  s['contrast']+=len(x['contrast']); s['small']+=sum(1 for y in x['small'] if not y.get('svg')); s['smallSvg']+=sum(1 for y in x['small'] if y.get('svg')); s['target']+=len(x['target']); s['overflow']+=len(x['overflow'])
json.dump({'sum':s,'states':st,'errors':er},open(out,'w'),ensure_ascii=False); print(json.dumps(s,ensure_ascii=False))
