import os
# 원고 자동 검수: 금지어, 숫자 대조(장부 사실 문장), 글리프, 글자 수, 출처, 마지막 장 CTA
import csv, json, re, sys
from pathlib import Path
from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[2]
LEDGER = {r["ID"]: r for r in csv.DictReader(open(ROOT / "data/pet_rounds/ideas.csv", encoding="utf-8-sig"))}
F = ROOT / "tools" / "fonts"
FONTS = [ImageFont.truetype(str(F / n), 60) for n in ("BlackHanSans-Regular.ttf", "Pretendard-Bold.otf", "Pretendard-Regular.otf")]
COMMON = set("""정리 저장용 너네 오늘 그래서 댓글로 이렇게 근데 알아 친구한테 보내 있어 알려 바로 반전 알았지 개는 견주 전에 지금 되지 같이 반응 개도 실험 따로 하는 이건 우리 거지 공유해 같은 기준 안내 번호 번만 계속 얼마나 하지 있는 수의사 영상 알고 결과 보기 초만 좋아 체크 어때 보면 내는 동네 하나 이러면 아직 볼래 평소 옮겨 미국켄넬클럽 미국수의사회 고양이 강아지 집사 줬어 이야 그래 생각했지 해도 봐줘 모아 자랑해 확인해 확인 사진 찍어 찍을 할까 해봐 있으면 없어 이런 그럴 때는 그럼 언제 왜냐면 왜냐하면 하나만 들어 몰라 아니 맞아 연구 조사 하면 됐어 해요 돼요 되나 나와 넣어 날까 할래 둘게 둬요 줘요 주세요 갔어 줄게 해줘 보여 볼까 그거 필요 정도 참고 처음 다음 사람 알아봐""".split())
BANNED = ["좋아진다", "좋아져", "예방된", "예방해", "치료된", "치료해", "낫는", "나아진", "완치", "효과가 있", "효과 있", "개선된", "개선돼", "무조건", "100%", "확실히", "반드시 낫"]

def missing_glyphs(s, k):
    if k == "caption": return []
    fs = [FONTS[0]] if k in ("title", "punch", "badge", "icon") else [FONTS[1]] if k in ("setup", "sub") else [FONTS[2]]
    bad = set()
    for ch in set(s):
        if ch.isspace(): continue
        for f in fs:
            try:
                if f.getmask(ch).getbbox() is None and ch not in " ": bad.add(ch)
            except Exception: bad.add(ch)
    return sorted(bad)

def nums(s): return re.findall(r"\d+(?:[.,]\d+)?", s)

def check(path):
    s = json.load(open(path, encoding="utf-8")); r = LEDGER.get(s["id"], {})
    ids = s.get("ids", [s["id"]])
    ref = " ".join(LEDGER.get(i, {}).get(k, "") for i in ids for k in ("주제", "통념", "사실", "행동", "훅", "혜택숫자")) + " " + " ".join(s.get("allow_nums", []))
    refn = set(nums(ref)) | {n.replace(",", "") for n in nums(ref)} | set(re.findall(r"\d+", ref))
    out = {"id": s["id"], "title": s.get("title"), "cards": len(s["cards"]), "errors": [], "warns": [], "approval": s.get("approval", [])}
    texts = []
    for i, c in enumerate(s["cards"], 1):
        for k in ("title", "sub", "setup", "punch", "badge", "src"):
            v = c.get(k)
            if v: texts.append((i, "title" if (k == "sub" and c.get("kind") == "cover") else k, v))
        ic = c.get("icon") or {}
        for k in ("v", "a", "b"):
            if ic.get(k): texts.append((i, "icon", str(ic[k])))
        for it in ic.get("items", []): texts.append((i, "icon", it))
    texts.append((0, "caption", s.get("caption", "")))
    for i, k, v in texts:
        for b in BANNED:
            if b in v: out["errors"].append(f"{i}장 {k}: 금지어 '{b}'")
        for n in nums(v):
            if k == "src": continue
            if not re.search(r"(?<!\d)" + re.escape(n) + r"(?!\d)", ref) and n.replace(",", "") not in refn and n not in s.get("allow_nums", []):
                out["errors"].append(f"{i}장 {k}: 숫자 '{n}'이 장부 사실 문장에 없음")
        if k not in ("src", "caption"):
            for w in re.findall(r"[A-Za-z][A-Za-z.]+", v):
                if w.lower() not in ref.lower() and w not in ("OK", "ON", "kcal", "kg", "g", "X", "vs"):
                    out["errors"].append(f"{i}장 {k}: 영문 단어 '{w}'가 장부에 없음(근거 밖 내용 의심)")
        mg = missing_glyphs(v, k)
        if mg: out["errors"].append(f"{i}장 {k}: 폰트에 없는 글자 {mg}")
        if k == "punch" and len(v) > 22: out["warns"].append(f"{i}장 punch {len(v)}자(22자 초과, 글자 작아짐)")
        if k == "title" and len(v) > 24: out["warns"].append(f"표지 제목 {len(v)}자(24자 초과)")
    refall = ref + " " + " ".join(c.get("src", "") for c in s["cards"])
    rare = set()
    for c in s["cards"]:
        for k in ("setup", "punch", "sub"):
            for w in re.findall(r"[가-힣]{2,}", c.get(k, "")):
                if w[:2] not in refall and w not in COMMON and w[:2] not in {x[:2] for x in COMMON}: rare.add(w)
    out["offledger"] = sorted(rare)
    if not any(c.get("src") for c in s["cards"]): out["errors"].append("출처 줄이 있는 장이 없음")
    if s["cards"][0].get("kind") != "cover": out["errors"].append("1장이 표지가 아님")
    if not s["cards"][0].get("badge"): out["warns"].append("표지 배지 없음")
    if "?" not in s["cards"][0].get("title", ""): out["warns"].append("표지 제목에 물음표 없음(훅)")
    last = s["cards"][-1]
    if last.get("src"): out["warns"].append("마지막 장에 출처(행동 유도 1개 원칙)")
    if r.get("검증상태", "").startswith("보도") and not s.get("approval"): out["errors"].append("보도 근거인데 승인 항목 없음")
    # 묶음 세트: 구성 세트의 승인 항목을 물려받음 (승인 안 된 근거가 묶음으로 우회 통과하지 않게)
    if len(ids) > 1:
        import os
        for i in ids:
            sp = os.path.join(os.path.dirname(os.path.abspath(path)), f"{i}.json")
            if os.path.exists(sp):
                for a in json.load(open(sp, encoding="utf-8")).get("approval", []):
                    out["approval"] = out["approval"] + [f"{i}에서 물려받음: {a}"]
            if LEDGER.get(i, {}).get("검증상태", "").startswith("보도") and not out["approval"]:
                out["errors"].append(f"{i} 보도 근거인데 승인 항목 없음")
    # 묶음 세트: 요약 장 출처가 원 세트의 출처를 모두 담는지 (첫 출처만 가져와 근거가 엇갈리는 것 방지)
    if len(ids) > 1:
        import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from srcjoin import split_src
        for i, c in zip(ids, s["cards"][1:]):
            sp = os.path.join(os.path.dirname(os.path.abspath(path)), f"{i}.json")
            if not os.path.exists(sp): continue
            need = {t for c2 in json.load(open(sp, encoding="utf-8"))["cards"] if c2.get("src") for t in split_src(c2["src"])}
            have = c.get("src", "")
            miss = [t for t in need if t not in have]
            if miss: out["errors"].append(f"{i} 요약 장 출처 누락: {', '.join(miss)}")
    out["status"] = "보류" if out["errors"] else ("승인 필요" if out["approval"] else "통과")
    return out

if __name__ == "__main__":
    res = [check(p) for p in sys.argv[1:]]
    for o in res:
        print(o["id"], o["status"], len(o["errors"]), "err", len(o["warns"]), "warn")
        for e in o["errors"]: print("  E", e)
        for w in o["warns"]: print("  W", w)
    json.dump(res, open(Path(__file__).parent / "check_result.json", "w"), ensure_ascii=False, indent=1)
