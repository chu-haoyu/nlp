import json
import tempfile
import unittest
from pathlib import Path

from src.converter import PinyinHanziConverter


def write_tiny_model(model_dir: Path) -> Path:
    model = {
        "version": 1,
        "description": "Tiny test model.",
        "start": "<s>",
        "end": "</s>",
        "full_vocab_size": 5,
        "full_bigram_size": 6,
        "max_model_words": 5,
        "min_model_bigram_freq": 1,
        "total_unigram": 500,
        "vocab_size": 7,
        "start_count": 100,
        "max_pinyin_len": 2,
        "word_freq": {
            "没": 100,
            "志愿": 100,
            "过": 100,
            "历程": 100,
            "过程": 100,
        },
        "bigram_freq": {
            "<s>\t没": 100,
            "没\t志愿": 100,
            "志愿\t过": 100,
            "过\t历程": 100,
            "志愿\t过程": 5,
            "历程\t</s>": 100,
            "过程\t</s>": 5,
        },
        "prev_totals": {
            "<s>": 100,
            "没": 100,
            "志愿": 105,
            "过": 100,
            "历程": 100,
            "过程": 5,
        },
        "pinyin_index": {
            "mei": [{"word": "没", "freq": 100}],
            "zhi yuan": [{"word": "志愿", "freq": 100}],
            "guo": [{"word": "过", "freq": 100}],
            "li cheng": [{"word": "历程", "freq": 100}],
            "guo cheng": [{"word": "过程", "freq": 100}],
        },
    }
    model_path = model_dir / "model.json"
    model_path.write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
    return model_path


def write_context_model(model_dir: Path) -> Path:
    model = {
        "version": 1,
        "description": "Context-sensitive user memory test model.",
        "start": "<s>",
        "end": "</s>",
        "full_vocab_size": 4,
        "full_bigram_size": 4,
        "max_model_words": 4,
        "min_model_bigram_freq": 1,
        "total_unigram": 2300,
        "vocab_size": 6,
        "start_count": 1000,
        "max_pinyin_len": 2,
        "word_freq": {
            "把": 1000,
            "凳子": 800,
            "齐": 500,
        },
        "bigram_freq": {
            "<s>\t把": 1000,
            "把\t凳子": 800,
            "凳子\t齐": 500,
            "齐\t</s>": 500,
        },
        "prev_totals": {
            "<s>": 1000,
            "把": 1000,
            "凳子": 800,
            "齐": 500,
        },
        "pinyin_index": {
            "ba": [{"word": "把", "freq": 1000}],
            "deng zi": [{"word": "凳子", "freq": 800}],
            "qi": [{"word": "齐", "freq": 500}],
        },
    }
    model_path = model_dir / "model.json"
    model_path.write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
    return model_path


def write_classroom_model(model_dir: Path) -> Path:
    model = {
        "version": 1,
        "description": "Classroom context ranking test model.",
        "start": "<s>",
        "end": "</s>",
        "full_vocab_size": 8,
        "full_bigram_size": 8,
        "max_model_words": 8,
        "min_model_bigram_freq": 1,
        "total_unigram": 25000,
        "vocab_size": 10,
        "start_count": 5000,
        "max_pinyin_len": 2,
        "word_freq": {
            "这个": 10000,
            "教师": 1000,
            "教室": 800,
            "凳子": 500,
            "起": 1500,
            "齐": 200,
        },
        "bigram_freq": {
            "<s>\t这个": 5000,
            "这个\t教师": 600,
            "这个\t教室": 200,
            "教师\t凳子": 100,
            "教室\t凳子": 80,
            "凳子\t起": 60,
            "凳子\t齐": 2,
            "起\t</s>": 100,
            "齐\t</s>": 20,
        },
        "prev_totals": {
            "<s>": 5000,
            "这个": 10000,
            "教师": 1000,
            "教室": 800,
            "凳子": 500,
            "起": 1500,
            "齐": 200,
        },
        "pinyin_index": {
            "zhe ge": [{"word": "这个", "freq": 10000}],
            "jiao shi": [
                {"word": "教师", "freq": 1000},
                {"word": "教室", "freq": 800},
            ],
            "deng zi": [{"word": "凳子", "freq": 500}],
            "qi": [
                {"word": "起", "freq": 1500},
                {"word": "齐", "freq": 200},
            ],
        },
    }
    model_path = model_dir / "model.json"
    model_path.write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
    return model_path


class ConverterInnovationTests(unittest.TestCase):
    def test_proper_noun_boost_recovers_brand_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model_path = write_tiny_model(root)
            proper_nouns = root / "proper_nouns.txt"
            proper_nouns.write_text(
                "美汁源果粒橙\tmei zhi yuan guo li cheng\t40\t品牌\n",
                encoding="utf-8",
            )

            converter = PinyinHanziConverter(model_path, proper_noun_path=proper_nouns)

            self.assertEqual(converter.best("meizhiyuanguolicheng"), "美汁源果粒橙")

    def test_learned_correction_wins_on_next_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model_path = write_tiny_model(root)
            memory_path = root / "learned_corrections.jsonl"
            converter = PinyinHanziConverter(
                model_path,
                proper_noun_path=None,
                user_memory_path=memory_path,
            )

            self.assertNotEqual(converter.best("mei zhi yuan guo li cheng"), "美汁源果粒橙")

            converter.learn_correction("mei zhi yuan guo li cheng", "美汁源果粒橙")

            self.assertEqual(converter.best("meizhiyuanguolicheng"), "美汁源果粒橙")
            self.assertIn("美汁源果粒橙", memory_path.read_text(encoding="utf-8"))

    def test_learned_correction_does_not_override_strong_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model_path = write_context_model(root)
            memory_path = root / "learned_corrections.jsonl"
            memory_path.write_text(
                json.dumps(
                    {"pinyin": "deng zi qi", "sentence": "邓紫棋", "count": 1},
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            converter = PinyinHanziConverter(
                model_path,
                proper_noun_path=None,
                user_memory_path=memory_path,
            )

            results = converter.convert("ba deng zi qi", top_k=3)

            self.assertGreaterEqual(len(results), 2)
            self.assertEqual(results[0][0], "把凳子齐")
            self.assertIn("把邓紫棋", [sentence for sentence, _ in results])

    def test_classroom_context_prefers_common_sense_sentence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model_path = write_classroom_model(root)
            memory_path = root / "learned_corrections.jsonl"
            memory_path.write_text(
                json.dumps(
                    {"pinyin": "deng zi qi", "sentence": "邓紫棋", "count": 1},
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            converter = PinyinHanziConverter(
                model_path,
                proper_noun_path=None,
                user_memory_path=memory_path,
            )

            self.assertEqual(converter.best("zhegejiaoshidengziqi"), "这个教室凳子齐")
            self.assertEqual(converter.best("dengziqi"), "邓紫棋")


if __name__ == "__main__":
    unittest.main()
