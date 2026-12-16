#!/bin/bash
# 한도로 멈추면 10분마다 다시 깨운다. DONE 파일이 생기면 끝난다.
# 사용: 프로젝트 폴더에서  bash run_loop.sh
# 먼저 할 일: 프롬프트 파일을 프로젝트 폴더에 PROMPT_START.md 로 저장

OUT_DIR="data/biz_rounds"

while [ ! -f "$OUT_DIR/DONE" ]; do
  if [ -f "$OUT_DIR/state.json" ]; then
    MSG="$OUT_DIR/PROMPT.md 를 읽고 <resume> 규칙대로 이어서 해. 질문하지 마."
  else
    MSG="PROMPT_START.md 를 읽고 그대로 실행해. 질문하지 마."
  fi
  echo "[$(TZ=Asia/Seoul date '+%F %H:%M')] 세션 시작"
  claude -p "$MSG"
  echo "[$(TZ=Asia/Seoul date '+%F %H:%M')] 세션 종료, 10분 뒤 다시 확인"
  sleep 600
done
echo "완료: $OUT_DIR/최종.md"
