#!/bin/bash
# 사용: step.sh <workflow output file>  → 라운드 JSON 저장, 장부 반영, 커밋, 다음 조합 출력
set -e
cd "$(git rev-parse --show-toplevel)"
R=$(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));r=d.get('result',d);print(r['round'])" "$1")
F=data/biz_rounds/rounds/R$(printf %02d $R).json
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));r=d.get('result',d);json.dump(r,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)" "$1" "$F"
python3 data/biz_rounds/ledger.py ingest "$F"
git add -A data/biz_rounds && git commit -qm "사업 아이디어 루프 R$R 장부 반영

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01SYRRnTqeqpR6jLvZzvZjmi
git push -q -u origin HEAD || true
echo "NEXT:"; python3 data/biz_rounds/ledger.py next
TZ=Asia/Seoul date +%H:%M
