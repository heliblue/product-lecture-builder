# 사용: python3 data/topic_rounds/hourly_log.py "메모"
# 시간별_기록.csv(파일 하나)에 지금 시각(KST) 한 줄을 덧붙인다. 누적값은 장부(events.csv·ideas.csv)에서 계산하고,
# 직전 줄과의 차이를 '이번' 열에 적는다. 행은 지우지 않는다(append-only).
import csv, os, sys, subprocess, datetime, zoneinfo, collections
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
D = ROOT + '/data/topic_rounds/'
F = D + '시간별_기록.csv'
COLS = ['일시', '날짜', '시각', '누적라운드', '이번라운드', '누적후보', '이번후보', '누적1차통과', '이번1차통과', '챔피언', '메모']
e = list(csv.DictReader(open(D + 'events.csv', encoding='utf-8-sig')))
i = list(csv.DictReader(open(D + 'ideas.csv', encoding='utf-8-sig')))
c = collections.Counter(r['이벤트'] for r in e)
now = datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Seoul'))
cur = {'누적라운드': max((int(x['라운드']) for x in i), default=0), '누적후보': c['생성'],
       '누적1차통과': c['1차통과'], '챔피언': max(c['챔피언진입'] - c['재심강등'], 0)}
rows = list(csv.DictReader(open(F, encoding='utf-8-sig'))) if os.path.exists(F) else []
last = rows[-1] if rows else {}
def d(k): return cur[k] - int(last.get(k) or 0) if last else cur[k]
row = {'일시': now.strftime('%Y-%m-%d %H:%M'), '날짜': now.strftime('%Y-%m-%d'), '시각': now.strftime('%H:%M'),
       **cur, '이번라운드': d('누적라운드'), '이번후보': d('누적후보'), '이번1차통과': d('누적1차통과'),
       '메모': sys.argv[1] if len(sys.argv) > 1 else ''}
new = not os.path.exists(F)
with open(F, 'a', encoding='utf-8-sig' if new else 'utf-8', newline='') as fh:
    w = csv.DictWriter(fh, COLS)
    if new: w.writeheader()
    w.writerow(row)
print(row)
