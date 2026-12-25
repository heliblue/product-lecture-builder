#!/bin/bash
# 2차 루프에서 바뀐 강의 원고(days/*.md)를 일차별 전/후로 정리 → loop2/CONTENT_CHANGES.md
cd "$(git rev-parse --show-toplevel)"
BASE=1ca4e61^
OUT=study/uiux/duet/loop2/CONTENT_CHANGES.md
{
echo "# 강의 원고 변경 목록 (승인 대기)"
echo
echo "2차 루프 금지 사항 2번은 '강의 내용의 뜻을 바꾸지 않는다. 틀린 글자·깨진 표현만 고친다'였습니다. 아래 변경 중 일부는 오탈자 수준을 넘어 미션·예시·표 내용을 바꿨습니다. 그래서 하나씩 승인받을 항목으로 모았습니다."
echo "되돌리려면 해당 일차 파일을 \`git checkout $BASE -- study/uiux/duet/days/dXX.md\` 로 되돌린 뒤 검증기와 build.py 를 다시 돌리면 됩니다."
echo
for f in $(git diff --name-only $BASE HEAD -- study/uiux/duet/days | sort); do
  echo "## $(basename $f .md)"
  echo
  echo '```diff'
  git diff -U0 $BASE HEAD -- "$f" | grep -E '^[-+][^-+]' | cut -c1-400
  echo '```'
  echo
done
} > $OUT
echo "$OUT $(grep -c '^## d' $OUT)일"
