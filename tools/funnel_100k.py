"""10만 명 결제 경로 깔때기 계산기 (2026-12-25).

각 경로마다 단계별 전환율(낮음/중간/높음)을 곱해,
결제자 100,000명에 필요한 맨 위 도달 수를 역산한다.
- src: 출처 있는 값은 URL 키, 없는 값은 '가설'.
- 결과는 data/목표10만배/funnel_result.md 로 저장.
실행: python3 tools/funnel_100k.py
"""
from pathlib import Path

TARGET = 100_000

# 출처 표 (리포트와 같은 키)
SRC = {
    "unbounce": "https://unbounce.com/landing-page-benchmarks/ (랜딩 전환 중앙값 6.6%, 2024)",
    "revenuecat": "https://www.revenuecat.com/blog/growth/subscription-app-trends-benchmarks-2026 (설치→유료 35일 중앙값: 하드 페이월 10.7%, 프리미엄 2.1%)",
    "dual": "https://www.newsis.com/view/NISX20260618_0003673686 (6세 이하 자녀 맞벌이 75.7만 가구, 2025 하반기)",
    "birth": "https://www.newsis.com/view/NISX20260225_0003525439 (2025 출생아 25만 4,500명 잠정)",
    "seoul": "https://www.newsis.com/view/NISX20231213_0002556101 (서울형 아이돌봄비 3개월 3,872명)",
}

# 경로: (이름, 시장 상한(명/가구, 없으면 None), 상한 출처, 단계 목록)
# 단계: (설명, 낮음, 중간, 높음, 출처키 또는 '가설')
PATHS = [
    ("A 감사 앨범 직판 (인스타→랜딩→결제)", 757_000, "dual", [
        ("게시물 도달→링크 클릭", 0.005, 0.01, 0.02, "가설"),
        ("랜딩→신청", 0.033, 0.066, 0.10, "unbounce(중앙값, 낮음=절반 가정)"),
        ("신청→결제", 0.05, 0.10, 0.20, "가설"),
    ]),
    ("B 쿠팡 제휴 비교 콘텐츠 (도달→클릭→24시간 내 구매)", None, "", [
        ("게시물 도달→링크 클릭", 0.005, 0.01, 0.02, "가설"),
        ("클릭→구매", 0.02, 0.05, 0.10, "가설"),
    ]),
    ("C 무료 웹도구(인계서 생성기)→유료 전환", None, "", [
        ("방문→도구 사용", 0.10, 0.20, 0.30, "가설"),
        ("사용자→유료 (프리미엄형)", 0.021, 0.021, 0.107, "revenuecat(높음=하드 페이월)"),
    ]),
    ("D 저가 디지털 템플릿 마켓 판매 (인계서·돌봄 약속서)", None, "", [
        ("마켓 노출→상세 클릭", 0.01, 0.02, 0.04, "가설"),
        ("상세→구매", 0.01, 0.03, 0.05, "가설"),
    ]),
    ("E 지자체 돌봄수당 자격 안내(검색 유입)→유료 템플릿", 757_000, "dual", [
        ("검색 방문→템플릿 클릭", 0.02, 0.05, 0.10, "가설"),
        ("클릭→구매", 0.01, 0.03, 0.05, "가설"),
    ]),
]


def need(stages, idx):
    rate = 1.0
    for s in stages:
        rate *= s[idx]
    return TARGET / rate, rate


def main():
    out = ["# 10만 명 결제 깔때기 계산 결과 (tools/funnel_100k.py 실행 결과)", "",
           f"목표 결제자: {TARGET:,}명. 각 경로의 맨 위 도달(노출·방문) 필요량을 역산.", ""]
    for name, cap, capsrc, stages in PATHS:
        out.append(f"## {name}")
        out.append("| 단계 | 낮음 | 중간 | 높음 | 근거 |")
        out.append("|---|---|---|---|---|")
        for s in stages:
            out.append(f"| {s[0]} | {s[1]:.1%} | {s[2]:.1%} | {s[3]:.1%} | {s[4]} |")
        row = []
        for i, label in ((1, "낮음"), (2, "중간"), (3, "높음")):
            n, r = need(stages, i)
            row.append(f"{label}: 전체 전환 {r:.4%} → 필요 도달 **{n:,.0f}**")
        out.append("")
        out.append("- " + "\n- ".join(row))
        if cap:
            out.append(f"- 시장 상한 {cap:,} ({SRC[capsrc].split(' ')[0]}) → 10만 명은 상한의 **{TARGET/cap:.1%}**")
        out.append("")
    out.append("## 출처")
    for k, v in SRC.items():
        out.append(f"- {k}: {v}")
    p = Path(__file__).resolve().parent.parent / "data" / "목표10만배" / "funnel_result.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
