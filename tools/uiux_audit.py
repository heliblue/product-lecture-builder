"""스터디 PDF/HTML 자가 점검: 색 대비(WCAG 2.x 공식)와 휴대폰에서 실제 글자 크기 계산.
사용: python3 tools/uiux_audit.py
"""
def lum(hexc):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)

def check(name, pairs):
    print(f"\n[{name}] 색 대비 (기준: 본문 4.5:1, 큰 글씨 3:1)")
    for label, fg, bg, large in pairs:
        r = ratio(fg, bg); need = 3 if large else 4.5
        print(f"  {'통과' if r >= need else '미달'}  {r:4.1f}:1  {label} ({fg} on {bg})")

check("v1 스토리판", [
    ("본문", "#222222", "#ffffff", False),
    ("부제·설명 회색", "#777777", "#ffffff", False),
    ("작은 캡션", "#888888", "#ffffff", False),
    ("하나 아바타 이름(흰 글자/주황)", "#ffffff", "#f0a500", False),
    ("도윤 아바타 이름(흰 글자/파랑)", "#ffffff", "#2b59c3", False),
    ("해보기 제목(주황 글자)", "#c47f00", "#fff8e6", False),
    ("다음 화(파랑 글자)", "#2b59c3", "#ffffff", False),
])
check("v2 모바일판", [
    ("본문", "#1a1a1a", "#ffffff", False),
    ("부제·설명 회색", "#555555", "#ffffff", False),
    ("하나 아바타 이름(진한 글자/주황)", "#1a1a1a", "#f5b52e", False),
    ("도윤 아바타 이름(흰 글자/파랑)", "#ffffff", "#2b59c3", False),
    ("해보기 제목(갈색 글자)", "#8a5300", "#fff6dd", False),
    ("다음 화(파랑 글자)", "#2b59c3", "#ffffff", False),
    ("말풍선 글자", "#1a1a1a", "#eaf0fc", False),
])

print("\n[휴대폰에서 보이는 본문 크기] 폰 화면 폭 390px(아이폰 기본 크기) 기준, 확대 안 했을 때")
a4_px = 794 - 2 * 53   # A4 폭 794px - 좌우 여백 14mm
v1 = 16 * 390 / 794    # 12pt = 16px, A4 전체 폭이 390px로 줄어듦
print(f"  v1 (A4 문서, 본문 12pt): 약 {v1:.1f}px")
print(f"  v2 (폰 크기 페이지 390px, 본문 18px): 18.0px")
print("  참고: iOS 기본 본문 글자 17pt (Apple HIG Typography)")
