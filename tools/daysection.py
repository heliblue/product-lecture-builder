"""통합 파일(파일 하나) 안에 날짜 구역을 넣거나 바꾼다.

사용: python3 tools/daysection.py <통합파일.md> <YYYY-MM-DD> <본문.md> --title "제목" [--memo "메모"] [--time HH:MM]

- 통합 파일이 없으면 만든다. 맨 위에 '갱신 기록' 표(일시·날짜 구역·메모)를 두고, 갱신할 때마다 한 줄을 맨 위에 더한다.
- 날짜 구역은 <!-- day:YYYY-MM-DD --> ... <!-- /day:YYYY-MM-DD --> 로 감싼다. 최신 날짜가 위.
  같은 날짜 구역이 이미 있으면 그 구역만 바꾸고, 지난 날짜 구역은 건드리지 않는다.
- 본문의 첫 '# 제목'은 '## YYYY-MM-DD · 제목'으로, 나머지 제목은 한 단계씩 내린다.
"""
import argparse, datetime, os, re, zoneinfo

LOG_HEAD = '## 갱신 기록\n\n| 일시(KST) | 날짜 구역 | 메모 |\n|---|---|---|\n'


def demote(body, date):
    out, first = [], True
    for line in body.strip('\n').split('\n'):
        m = re.match(r'^(#+) (.*)$', line)
        if m:
            if first and m.group(1) == '#':
                line = f'## {date} · {m.group(2)}'
            else:
                line = '#' + line
            first = False
        out.append(line)
    if not out or not out[0].startswith(f'## {date}'):
        out.insert(0, f'## {date}\n')
    return '\n'.join(out)


def upsert(path, date, body, title, memo='', hhmm=None):
    now = datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Seoul'))
    stamp = f"{now.strftime('%Y-%m-%d')} {hhmm or now.strftime('%H:%M')}"
    if os.path.exists(path):
        doc = open(path, encoding='utf-8').read()
    else:
        doc = (f'# {title} (통합본)\n\n> 파일 하나에 날짜별로 쌓는다. 최신 날짜가 위. 같은 날 다시 쓰면 그날 구역만 바꾼다.\n\n'
               + LOG_HEAD + '\n<!-- 일자별 시작 -->\n')
    block = f'<!-- day:{date} -->\n{demote(body, date)}\n<!-- /day:{date} -->\n'
    pat = re.compile(rf'<!-- day:{re.escape(date)} -->.*?<!-- /day:{re.escape(date)} -->\n?', re.S)
    if pat.search(doc):
        doc = pat.sub(lambda _: block, doc, count=1)
        action = '갱신'
    else:
        days = re.findall(r'<!-- day:(\d{4}-\d{2}-\d{2}) -->', doc)
        later = [d for d in days if d > date]
        if later:  # 더 최신 날짜 구역들 뒤(= 그보다 아래)에 넣는다
            end = f'<!-- /day:{min(later)} -->\n'
            k = doc.index(end) + len(end)
            doc = doc[:k] + '\n' + block + doc[k:]
        else:
            k = doc.index('<!-- 일자별 시작 -->\n') + len('<!-- 일자별 시작 -->\n')
            doc = doc[:k] + '\n' + block + doc[k:]
        action = '추가'
    row = f'| {stamp} | {date} {action} | {memo} |\n'
    k = doc.index(LOG_HEAD) + len(LOG_HEAD)
    doc = doc[:k] + row + doc[k:]
    doc = re.sub(r'\n{3,}', '\n\n', doc)
    open(path, 'w', encoding='utf-8').write(doc)
    return action


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('path'); ap.add_argument('date'); ap.add_argument('body')
    ap.add_argument('--title', required=True); ap.add_argument('--memo', default=''); ap.add_argument('--time')
    a = ap.parse_args()
    print(upsert(a.path, a.date, open(a.body, encoding='utf-8').read(), a.title, a.memo, a.time))
