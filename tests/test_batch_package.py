"""batch_package 자동 점검 테스트: 지어낸 숫자, 장당 숫자, 효능 표현, 반대 근거"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batch_package as bp  # noqa: E402

ROW = {"주제": "우유", "통념": "", "사실": "72명 실험, 음료 7개", "행동": "", "혜택숫자": "", "훅": "",
       "적용대상": "", "출처URL": "https://example.org"}


def script(cards=None, caption="본문", counter="반대로 볼 점"):
    base = [{"line": "매울 땐", "punch": "우유", "src": "x"} for _ in range(5)]
    return {"id": "T-0", "title": "t", "cards": cards or base, "caption": caption, "counter": counter}


class CheckTest(unittest.TestCase):
    def test_clean_passes(self):
        self.assertEqual(bp.check(script(), ROW), [])

    def test_invented_number_flagged(self):
        c = [{"line": "음료", "punch": "50개", "src": ""}] + script()["cards"][1:]
        self.assertTrue(any("지어낸 숫자" in p for p in bp.check(script(c), ROW)))

    def test_ledger_number_ok(self):
        c = [{"line": "음료", "punch": "7개", "src": ""}] + script()["cards"][1:]
        self.assertEqual(bp.check(script(c), ROW), [])

    def test_two_numbers_per_card(self):
        c = [{"line": "72명이", "punch": "7개 마셨어", "src": ""}] + script()["cards"][1:]
        self.assertTrue(any("장당" in p for p in bp.check(script(c), ROW)))

    def test_range_counts_as_one(self):
        row = dict(ROW, 사실="10~15분 누르기")
        c = [{"line": "콧볼을", "punch": "10~15분", "src": ""}] + script()["cards"][1:]
        self.assertEqual(bp.check(script(c), row), [])

    def test_formula_reversal_big_flagged(self):
        c = script()["cards"][:4] + [{"big": "반전", "line": "근데", "punch": "우유", "src": "x"}]
        self.assertTrue(any("'반전'" in p for p in bp.check(script(c), ROW)))

    def test_non_source_src_flagged(self):
        c = [{"line": "매울 땐", "punch": "우유", "src": "오늘 바로"}] + script()["cards"][1:]
        self.assertTrue(any("출처 자리" in p for p in bp.check(script(c), ROW)))

    def test_illust_dropin_replaces_box(self):
        import tempfile
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "01.png"
            Image.new("RGB", (800, 640), (0, 128, 0)).save(p)
            im, _ = bp.card({"big": "우유", "line": "매울 땐", "punch": "우유", "src": "x"}, 1, 5, "", p)
            self.assertEqual(im.getpixel((540, 520)), (0, 128, 0))

    def test_edge_overflow_detected(self):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (bp.W, bp.H), "white")
        self.assertFalse(bp.edge_ink(im))
        ImageDraw.Draw(im).rectangle([0, 1000, 30, 1050], fill="black")
        self.assertTrue(bp.edge_ink(im))

    def test_work_memo_leak_flagged(self):
        self.assertTrue(any("작업 메모" in p for p in bp.check(script(counter="장부에 있던 예시는 뺐어요"), ROW)))

    def test_caption_hides_internal_label(self):
        row = dict(ROW, 검증상태="2차출처")
        cap = bp.caption_text(script(), row)
        self.assertNotIn("2차출처", cap)
        self.assertIn("출처(원문을 인용한 자료):", cap)

    def test_efficacy_flagged(self):
        self.assertTrue(any("효능" in p for p in bp.check(script(caption="이거 하면 피부가 좋아진다"), ROW)))

    def test_counter_required(self):
        self.assertTrue(any("반대로" in p for p in bp.check(script(counter=" "), ROW)))

    def test_emergency_number_allowed(self):
        self.assertEqual(bp.check(script(caption="급하면 119"), ROW), [])

    def test_caption_has_counter_and_sources(self):
        txt = bp.caption_text(script(), ROW)
        self.assertIn("반대로 볼 점", txt)
        self.assertIn("https://example.org", txt)


if __name__ == "__main__":
    unittest.main()
