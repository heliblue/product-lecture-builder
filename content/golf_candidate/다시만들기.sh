#!/usr/bin/env bash
# 골프 후보 산출물을 한 번에 다시 만든다(저장소 루트에서 실행: bash content/golf_candidate/다시만들기.sh)
set -e
G=content/golf_candidate
python3 tools/compare.py $G/장갑_단가비교.csv --affiliate
python3 tools/compare.py $G/장갑_단가비교.csv --affiliate --ship-known --out $G/장갑_단가비교_배송비확인
python3 tools/compare.py $G/골프공_단가비교.csv --affiliate --ship-known \
  --note "로스트볼과 새 공이 섞인 표라 게시용 아님. 로스트볼_단가비교·새공_단가비교를 쓸 것"
python3 tools/compare.py $G/로스트볼_단가비교.csv --affiliate --ship-known \
  --note "등급(A+/A/A-)은 판매처마다 기준이 다르고 외관(스크래치·광택) 기준입니다. 성능은 비교하지 않았습니다." \
  --note "1위 상품 페이지에 '취소되었습니다' 문구가 보여 판매 중인지 게시 전 재확인 필요"
python3 tools/compare.py $G/새공_단가비교.csv --affiliate --ship-known
python3 tools/compare.py $G/티_단가비교.csv --affiliate --ship-known \
  --note "소재·길이가 달라 같은 물건 비교는 아님. 같은 제품(미래티 83mm) 묶음 크기 비교만 성립"
for d in G1_glove G2_winter G3_companion G4_shipping; do
  python3 tools/illustcard.py $G/$d/script.json
  python3 tools/threads.py $G/$d/script.json
  python3 tools/preflight.py $G/$d/script.json
done
