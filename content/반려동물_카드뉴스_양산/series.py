from srcjoin import join_srcs
# 시리즈 묶음: 이미 검수된 세트들의 '저장용 한 장 정리'를 모아 새 세트 원고 생성 (새 사실 없음)
import json, sys
from pathlib import Path
B = Path(__file__).parent
def make(sid, title, badge, cover_title, sub, ids, cta_setup, cta_punch):
    cards = [{"kind": "cover", "badge": badge, "icon": {"t": "big", "v": f"{len(ids)}가지"}, "title": cover_title, "sub": sub}]
    srcs = []
    for i in ids:
        s = json.load(open(B / "scripts" / f"{i}.json", encoding="utf-8"))
        summ = next(c for c in s["cards"] if c.get("setup") == "저장용 한 장 정리")
        src = join_srcs([c["src"] for c in s["cards"] if c.get("src")])  # 요약 장은 세트 전체 근거를 담으므로 출처도 전부
        cards.append({"setup": s["cards"][0]["title"], "punch": summ["punch"], "icon": summ.get("icon"), "src": src})
        srcs.append(src)
    cards.append({"setup": cta_setup, "punch": cta_punch, "sub": "카드마다 자세한 편이 있어, 저장해 둬"})
    out = {"id": sid, "ids": ids, "allow_nums": [str(len(ids))], "allow_reason": "묶은 항목 수", "title": title, "tier": "S", "approval": [], "caption": f"{title}: " + " / ".join(json.load(open(B / 'scripts' / f'{i}.json', encoding='utf-8'))['title'] for i in ids) + ". 각 항목 출처: " + ", ".join(dict.fromkeys(x for x in srcs if x)) + ".", "cards": cards}
    json.dump(out, open(B / "scripts" / f"{sid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sid
SERIES = [
 ("S-01", "안 사도 되는 반려템", "혜택", "사기 전에 잠깐, 안 사도 되는 반려템?", "집에 있는 걸로 먼저", ["P-0085", "P-0136", "P-0162", "P-0166", "P-0168"], "너네 집에 이미 있는 거 뭐야?", "사기 전에 이 카드 다시 보기"),
 ("S-02", "고양이 0원 배치", "고양이 집", "위치만 바꾸는 0원 고양이 집?", "돈 안 드는 배치 4가지", ["P-0121", "P-0142", "P-0151", "P-0154"], "너네 집 배치는 몇 개 맞아?", "오늘 하나만 옮겨 봐"),
 ("S-03", "개가 보내는 신호", "그거 알아?", "우리 개가 보내는 신호, 읽고 있어?", "하품, 털기, 그리고", ["P-0156", "P-0159", "P-0141", "P-0001"], "너네 개는 어떤 신호를 자주 보내?", "오늘 하나만 지켜봐"),
 ("S-04", "겨울 반려 안전", "겨울 체크", "겨울에만 챙길 반려 안전, 알고 있어?", "추울 때 바로 쓰는 것", ["P-0125", "P-0136", "P-0041", "P-0162"], "올겨울 몇 개 챙겼어?", "추운 날 이 카드 다시 보기"),
 ("S-05", "연말 반려 주의", "연말 주의", "연말 파티, 반려동물은 괜찮을까?", "트리, 초콜릿, 화분, 사진", ["P-0088", "P-0054", "P-0067", "P-0156"], "연말에 같이 지내는 집이라면", "오늘 집 한 바퀴만 점검해"),
 ("S-06", "폰에 저장해 둘 것", "미리 알기", "반려 가구, 폰에 미리 저장해 둔 것 있어?", "번호, 사진, 기본값", ["P-0097", "P-0137", "P-0152", "P-0027"], "지금 몇 개 저장돼 있어?", "오늘 하나씩 저장해 둬"),
]
if __name__ == "__main__":
    for a in SERIES: print(make(*a))
