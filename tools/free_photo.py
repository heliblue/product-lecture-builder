"""무료 실사 사진 찾기 (Open Images V7: 구글 공개 데이터셋, 사람이 확인한 라벨, 사진은 CC BY 2.0)

왜: 이 환경에서 Unsplash·Pexels는 막혀 있고 위키미디어 API는 요청 제한(429). 
    Open Images 메타데이터는 storage.googleapis.com, 사진은 AWS S3(open-images-dataset)에서 받아진다(둘 다 허용 주소).
    검증·테스트 세트 약 16만 장 + 학습 세트(약 900만 장)는 필요한 라벨만 흘려 읽어 걸러 둔다(scripts: 아래 stream 설명).
    학습 세트 거르기: 라벨 CSV(2.7GB)를 curl로 흘려 grep → train_labels_sel.csv, 메타 CSV(2.7GB)도 같은 방식 → train_meta_sel.csv (디스크에 원본 저장 안 함, 약 4~6분)

사용
  python3 tools/free_photo.py 데이터폴더 "Potato" [개수]     # 라벨 이름(영어, 정확히) 검색 → 사진·출처 저장
  python3 tools/free_photo.py 데이터폴더 --find pota          # 라벨 이름 찾기
출력: content/photos/<라벨>/<ImageID>.jpg + credits.csv(작성자·원본·라이선스)
주의: CC BY 2.0 = 저작자 표시 필수 → 캡션에 "사진: 작성자(Flickr), CC BY 2.0" 한 줄. 사람 얼굴이 나온 사진은 쓰지 않는다(초상권·오해 방지).
"""
import csv, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S3 = "https://open-images-dataset.s3.amazonaws.com/{sub}/{id}.jpg"


def classes(d):
    return {r[0]: r[1] for r in csv.reader(open(d / "oidv7-class-descriptions.csv", encoding="utf-8"))}


def main(a):
    d = Path(a[0]); cl = classes(d)
    if a[1] == "--find":
        for k, v in cl.items():
            if a[2].lower() in v.lower():
                print(k, v)
        return
    name, n = a[1], int(a[2]) if len(a) > 2 else 12
    mid = next(k for k, v in cl.items() if v.lower() == name.lower())
    face = next(k for k, v in cl.items() if v == "Human face")
    lab = {}
    for f in ("oidv7-val-annotations-human-imagelabels.csv", "oidv7-test-annotations-human-imagelabels.csv"):
        for r in csv.DictReader(open(d / f, encoding="utf-8")):
            if r["Confidence"] == "1" and r["LabelName"] in (mid, face):
                lab.setdefault(r["ImageID"], set()).add(r["LabelName"])
    # 학습 세트(약 900만 장) 중 미리 걸러 둔 라벨(train_labels_sel.csv: ImageID,Source,LabelName,Confidence)
    if (d / "train_labels_sel.csv").exists():
        for r in csv.reader(open(d / "train_labels_sel.csv", encoding="utf-8")):
            if float(r[3]) == 1 and r[2] in (mid, face):
                lab.setdefault(r[0], set()).add(r[2])
    ids = [i for i, s in lab.items() if mid in s and face not in s]
    meta = {}
    ids_set = set(ids)
    for f in ("validation-images-with-rotation.csv", "test-images-with-rotation.csv"):
        for r in csv.DictReader(open(d / f, encoding="utf-8")):
            if r["ImageID"] in ids_set:
                meta[r["ImageID"]] = r
    # 학습 세트 메타(train_meta_sel.csv, 머리줄 없음, 열 순서는 검증 세트와 같음)
    if (d / "train_meta_sel.csv").exists():
        cols = ["ImageID", "Subset", "OriginalURL", "OriginalLandingURL", "License", "AuthorProfileURL", "Author", "Title"]
        for r in csv.reader(open(d / "train_meta_sel.csv", encoding="utf-8")):
            if r and r[0] in ids_set:
                meta[r[0]] = dict(zip(cols, r))
    out = ROOT / "content" / "photos" / name.replace(" ", "_")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in ids:
        m = meta.get(i)
        if not m or "by/2.0" not in m["License"]:
            continue
        p = out / f"{i}.jpg"
        try:
            urllib.request.urlretrieve(S3.format(sub=m["Subset"], id=i), p)
        except Exception as e:
            print("skip", i, e); continue
        rows.append({"ImageID": i, "작성자": m["Author"], "원본": m["OriginalLandingURL"], "라이선스": m["License"], "제목": m["Title"]})
        if len(rows) >= n:
            break
    with open(out / "credits.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["ImageID"]); w.writeheader(); w.writerows(rows)
    print(f"{name}: 후보 {len(ids)}장(얼굴 없는 것) 중 {len(rows)}장 저장 → {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
