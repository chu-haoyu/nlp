import unittest

from src.pinyin_utils import hanzi_to_pinyin_text, parse_user_pinyin


class PinyinParsingTests(unittest.TestCase):
    def test_parse_spaced_pinyin_still_works(self):
        self.assertEqual(
            parse_user_pinyin("mei zhi yuan guo li cheng"),
            ["mei", "zhi", "yuan", "guo", "li", "cheng"],
        )

    def test_parse_continuous_pinyin_into_syllables(self):
        self.assertEqual(
            parse_user_pinyin("meizhiyuanguolicheng"),
            ["mei", "zhi", "yuan", "guo", "li", "cheng"],
        )

    def test_parse_continuous_pinyin_with_tone_numbers(self):
        self.assertEqual(
            parse_user_pinyin("mei3zhi1yuan2"),
            ["mei", "zhi", "yuan"],
        )

    def test_hanzi_to_pinyin_text(self):
        self.assertEqual(
            hanzi_to_pinyin_text("自然语言处理"),
            "zi ran yu yan chu li",
        )


if __name__ == "__main__":
    unittest.main()
