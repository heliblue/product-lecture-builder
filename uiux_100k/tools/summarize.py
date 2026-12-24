import json,sys,collections
d=json.load(open(sys.argv[1]))
for key in ['contrast','small','target','overflow']:
    c=collections.Counter()
    ex={}
    for s in d['states']:
        for x in s[key]:
            k=(x['el'] if not x.get('svg') else x['el'][:40]) + (' r=%s'%x.get('ratio') if 'ratio' in x else '') + (' px=%s'%x.get('px') if 'px' in x and key!='contrast' else '') + (' %sx%s'%(x.get('w'),x.get('h')) if 'w' in x else '')
            c[k]+=1; ex.setdefault(k,s['cfg']+' '+s['name'])
    print('==',key,sum(c.values()),'unique',len(c))
    for k,n in c.most_common(int(sys.argv[2]) if len(sys.argv)>2 else 25): print(f'  {n:4} {k}  [{ex[k]}]')
c=collections.Counter();ex={}
for s in d['states']:
    for v in s['axe']:
        for t in v['targets']: k=v['id']+' '+t; c[k]+=1; ex.setdefault(k,s['cfg']+' '+s['name'])
print('== axe unique',len(c))
for k,n in c.most_common(25): print(f'  {n:4} {k} [{ex[k]}]')
print('errors',d['errors'][:5])
