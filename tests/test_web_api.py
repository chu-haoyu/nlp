import unittest

import web_app


class FakeConverter:
    def __init__(self):
        self.learned = None

    def convert(self, pinyin, top_k=5):
        return [("自然语言处理", 1.0), ("自然语言出力", 0.1)][:top_k]

    def learn_correction(self, pinyin, sentence, prev_context=""):
        self.learned = (pinyin, sentence, prev_context)
        return True


class WebApiTests(unittest.TestCase):
    def test_smart_convert_detects_chinese_and_returns_pinyin(self):
        client = web_app.app.test_client()
        response = client.post(
            "/api/smart_convert",
            json={"text": "自然语言处理"},
        )

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["ok"], True)
        self.assertEqual(data["mode"], "hanzi_to_pinyin")
        self.assertEqual(data["pinyin"], "zi ran yu yan chu li")

    def test_smart_convert_detects_pinyin_and_returns_hanzi(self):
        fake = FakeConverter()
        original = web_app.converter
        web_app.converter = fake
        try:
            client = web_app.app.test_client()
            response = client.post(
                "/api/smart_convert",
                json={"text": "zi ran yu yan chu li", "top_k": 2},
            )
        finally:
            web_app.converter = original

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["ok"], True)
        self.assertEqual(data["mode"], "pinyin_to_hanzi")
        self.assertEqual(data["results"][0]["sentence"], "自然语言处理")

    def test_to_pinyin_endpoint_converts_chinese_text(self):
        client = web_app.app.test_client()
        response = client.post(
            "/api/to_pinyin",
            json={"text": "自然语言处理"},
        )

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["ok"], True)
        self.assertEqual(data["pinyin"], "zi ran yu yan chu li")
        self.assertEqual(data["syllables"], ["zi", "ran", "yu", "yan", "chu", "li"])

    def test_learn_endpoint_stores_user_correction(self):
        fake = FakeConverter()
        original = web_app.converter
        web_app.converter = fake
        try:
            client = web_app.app.test_client()
            response = client.post(
                "/api/learn",
                json={
                    "pinyin": "meizhiyuanguolicheng",
                    "sentence": "美汁源果粒橙",
                },
            )
        finally:
            web_app.converter = original

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["ok"], True)
        self.assertEqual(fake.learned, ("meizhiyuanguolicheng", "美汁源果粒橙", ""))


if __name__ == "__main__":
    unittest.main()
