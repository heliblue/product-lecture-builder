"""게시 전 점검: script.json 하나를 보고 체크리스트(preflight.md)를 만든다.

자동으로 보는 것
1. 제휴 게시물이면 캡션 첫 2줄 안에 대가성 문구가 있는가(공정위: 사진 안 또는 본문 첫 부분)
2. 효능 단정 표현이 없는가(common.lint_text)
3. 캡션에 숫자가 있으면 '출처' 문자열이 있는가 (내용 대조 아님: 원문에 그 숫자가 있는지는 사람이 확인)
4. 그림 파일이 다 있는가(illust/ 폴더)
5. 이미지 프롬프트에 글자·로고 금지 문구가 있는가

사람이 봐야 하는 것(자동 판정 안 함): sources_needed 항목 확인, AI 이미지 라벨, 타인 IP·실존 인물 여부

사용: python3 tools/preflight.py content/golf_candidate/G1_glove/script.json
게시는 이 점검과 별개로 운영자 확인 후에만 한다.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DISCLOSURE, lint_text  # noqa: E402


def all_text(s):
    parts = [s.get("title", ""), s["cover"]["line1"], s["cover"]["punch"]]
    for it in s["items"]:
        parts += [it["setup"], it["punch"]]
    f = s["final"]
    parts += [f["setup"], f["punch"], f["aside"], f["cta"]]
    return "\n".join(parts)


def image_keys(s):
    keys = ["00"]
    split = set(s.get("split", [])) if s.get("image_mode") != "minimal" else set()
    items = s["items"]
    i = 0
    while i < len(items):
        n = items[i]["n"]
        if s.get("image_mode") == "minimal":
            i += 1
            continue
        if n in split and i + 1 < len(items):
            keys += [f"{n:02d}a", f"{n:02d}b"]
            i += 2
        else:
            keys.append(f"{n:02d}")
            i += 1
    return keys + ["99"]


def check(path):
    path = Path(path)
    s = json.loads(path.read_text(encoding="utf-8"))
    res = []  # (ok, 항목, 설명)
    cap = s.get("caption", "")
    first2 = "\n".join(cap.splitlines()[:2])
    if s.get("affiliate"):
        ok = DISCLOSURE in first2
        res.append((ok, "대가성 문구 위치", "캡션 첫 2줄 안에 있음" if ok else "캡션 첫 2줄 안에 없음 → 둘째 줄로 옮기세요"))
        res.append((True, "이미지 안 대가성 문구", "illustcard.py가 표지·마지막 장에 자동 삽입"))
    probs = lint_text(all_text(s) + "\n" + cap, affiliate=bool(s.get("affiliate")), has_source=True)
    res.append((not probs, "효능 단정 표현", "없음" if not probs else "; ".join(probs)))
    # 목록 번호(줄 맨 앞 "1.")와 카드 번호를 빼고, 캡션이나 카드 글자에 숫자가 하나라도 있으면 출처를 요구한다
    body = re.sub(r"(?m)^\s*\d+[.)]\s", "", cap + "\n" + all_text(s))
    body = re.sub(r"(?<![\d,.])\d{1,2}\s*(가지|개만|개|번)(?![\d가-힣]*원)", "", body)  # '8가지', '1번부터' 같은 항목 수는 뺀다
    has_num = bool(re.search(r"\d", body))
    has_src = "출처" in cap or "조사" in cap
    res.append((not has_num or has_src, "캡션 숫자 출처", "숫자 없음" if not has_num else ("출처 문자열 있음(원문 대조는 별도)" if has_src else "숫자가 있는데 '출처'가 없음")))
    missing = []
    for k in image_keys(s):
        if not any((path.parent / "illust" / f"{k}.{e}").exists() for e in ("png", "jpg", "jpeg", "webp")):
            missing.append(k)
    res.append((not missing, "그림 파일", "모두 있음" if not missing else f"없음: {', '.join(missing)} (prompts.md 참고)"))
    prompts = [s["cover"]["image_prompt"], s["final"]["image_prompt"]]
    if s.get("image_mode") != "minimal":  # minimal이면 항목 그림을 안 쓰므로 표지·마지막만 본다
        prompts += [it["image_prompt"] for it in s["items"]]
    bad = [i for i, p in enumerate(prompts) if not re.search(r"no text|no letters", p, re.I) or "no logos" not in p.lower()
           or re.search(r"photo ?realistic|realistic photo|photograph", p, re.I)]  # 실사풍이면 공정위 '가상인물' 표시·인스타 AI 라벨 대상
    res.append((not bad, "프롬프트 글자·로고 금지", "모두 있음" if not bad else f"{len(bad)}개 프롬프트에 빠짐"))

    md = [f"# 게시 전 점검: {s.get('title', path.parent.name)}", "",
          "자동 점검 결과입니다. 통과해도 게시는 운영자 확인 후에만 합니다.", "", "## 자동 점검", ""]
    md += [f"- [{'x' if ok else ' '}] {name}: {desc}" for ok, name, desc in res]
    md += ["", "## 사람이 확인할 것", ""]
    md += [f"- [ ] {x}" for x in s.get("sources_needed", [])]
    md += ["- [ ] 가격은 게시 직전에 다시 확인(가격은 자주 바뀜)",
           "- [ ] 실사처럼 보이는 AI 이미지면 인스타 'AI 정보' 라벨 켜기(만화풍은 대상이 아닐 수 있음)",
           "- [ ] 실존 인물·브랜드 로고·다른 작가 캐릭터가 그림에 없는지",
           "- [ ] 링크는 프로필 링크 모음에(본문 링크는 클릭 안 됨)",
           "- [ ] 캐릭터가 '써 봤더니 좋더라' 같은 실제 사용 후기처럼 말하지 않는지(가상 캐릭터의 체험담은 부당 광고 소지)",
           "- [ ] 그림이 실사풍이 아닌지(실사풍이면 공정위 '가상인물' 표시 + 인스타 'AI 정보' 라벨 필요)",
           "- [ ] 장마다 펀치 줄이 뜻 중간에서 꺾이지 않는지(꺾이면 원고에 '|'로 줄바꿈 위치 지정)"]
    if s.get("affiliate"):
        md += ["- [ ] 단가표 순위는 단가로만 정했는지(수수료 높은 상품으로 순위를 바꾸지 않음)"]
    (path.parent / "preflight.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    r = check(sys.argv[1])
    fails = [n for ok, n, _ in r if not ok]
    print(f"자동 점검 {len(r) - len(fails)}/{len(r)} 통과" + (f" — 미통과: {', '.join(fails)}" if fails else ""))
