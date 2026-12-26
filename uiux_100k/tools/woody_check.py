# 우디디자인랩 새 무료 자료 찾기: python3 -I tools/woody_check.py
# sitemap.xml과 홈 화면에서 /free/<이름> 링크를 모아, woody_seen.txt(이미 학습한 목록)에 없는 것만 출력한다.
import re, sys, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
seen = {l.strip() for l in (ROOT / 'woody_seen.txt').read_text(encoding='utf-8').splitlines() if l.strip()}
found, errs = set(), []
for u in ('https://woodydesignlab.com/sitemap.xml', 'https://woodydesignlab.com/', 'https://woodydesignlab.com/free'):
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf-8', 'ignore')
        found |= set(re.findall(r'/free/([a-z0-9][a-z0-9_-]*)', t))
    except Exception as e:
        errs.append(f'{u}: {e}')
new = sorted(found - seen)
print('찾은 자료:', ', '.join(sorted(found)) or '없음')
print('새 자료:', ', '.join(new) or '없음')
for e in errs: print('접속 실패:', e)
sys.exit(2 if errs and not found else 0)
