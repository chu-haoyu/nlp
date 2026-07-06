from pathlib import Path

from flask import Flask, jsonify, render_template, request

from src.converter import PinyinHanziConverter
from src.pinyin_utils import hanzi_to_pinyin_list, hanzi_to_pinyin_text
from src.train_model import model_quality_summary, train


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "model.json"
CORPUS_PATH = BASE_DIR / "data" / "corpus.txt"
USER_DICT_PATH = BASE_DIR / "data" / "user_dict.txt"


def ensure_model() -> None:
    if not MODEL_PATH.exists():
        train(CORPUS_PATH, MODEL_DIR, USER_DICT_PATH)


ensure_model()
converter = PinyinHanziConverter(MODEL_PATH)
app = Flask(__name__)


def has_chinese(text: str) -> bool:
    return any("\u4e00" <= char <= "\u9fff" for char in text)


def format_hanzi_results(results):
    best_score = max(score for _, score in results)
    formatted = []
    for rank, (sentence, score) in enumerate(results, start=1):
        formatted.append(
            {
                "rank": rank,
                "sentence": sentence,
                "score": round(score, 4),
                "confidence": round(100 * pow(2.718281828, score - best_score), 2),
            }
        )
    return formatted


@app.route("/")
def index():
    summary = model_quality_summary(MODEL_DIR).splitlines()
    return render_template("index.html", model_summary=summary)


@app.route("/favicon.ico")
def favicon():
    return "", 204


@app.route("/api/convert", methods=["POST"])
def convert_api():
    payload = request.get_json(silent=True) or {}
    pinyin = str(payload.get("pinyin", "")).strip()
    top_k = int(payload.get("top_k", 5) or 5)
    top_k = max(1, min(top_k, 10))

    if not pinyin:
        return jsonify({"ok": False, "message": "请输入拼音串。", "results": []}), 400

    results = converter.convert(pinyin, top_k=top_k)
    if not results:
        return jsonify(
            {
                "ok": False,
                "message": "未找到可用候选，请检查拼音输入或扩充训练语料。",
                "results": [],
            }
        ), 200

    return jsonify({"ok": True, "message": "", "results": format_hanzi_results(results)})


@app.route("/api/to_pinyin", methods=["POST"])
def to_pinyin_api():
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()

    if not text:
        return jsonify({"ok": False, "message": "请输入中文内容。", "pinyin": "", "syllables": []}), 400

    syllables = hanzi_to_pinyin_list(text)
    if not syllables:
        return jsonify({"ok": False, "message": "未识别到可转换的中文内容。", "pinyin": "", "syllables": []}), 200

    return jsonify(
        {
            "ok": True,
            "message": "",
            "pinyin": hanzi_to_pinyin_text(text),
            "syllables": syllables,
        }
    )


@app.route("/api/smart_convert", methods=["POST"])
def smart_convert_api():
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    top_k = int(payload.get("top_k", 5) or 5)
    top_k = max(1, min(top_k, 10))

    if not text:
        return jsonify({"ok": False, "message": "请输入中文或拼音。", "mode": "", "results": []}), 400

    if has_chinese(text):
        syllables = hanzi_to_pinyin_list(text)
        if not syllables:
            return jsonify(
                {
                    "ok": False,
                    "message": "未识别到可转换的中文内容。",
                    "mode": "hanzi_to_pinyin",
                    "pinyin": "",
                    "syllables": [],
                }
            ), 200
        return jsonify(
            {
                "ok": True,
                "message": "",
                "mode": "hanzi_to_pinyin",
                "pinyin": " ".join(syllables),
                "syllables": syllables,
            }
        )

    results = converter.convert(text, top_k=top_k)
    if not results:
        return jsonify(
            {
                "ok": False,
                "message": "未找到可用候选，请检查拼音输入或扩充训练语料。",
                "mode": "pinyin_to_hanzi",
                "results": [],
            }
        ), 200
    return jsonify(
        {
            "ok": True,
            "message": "",
            "mode": "pinyin_to_hanzi",
            "results": format_hanzi_results(results),
        }
    )


@app.route("/api/learn", methods=["POST"])
def learn_api():
    payload = request.get_json(silent=True) or {}
    pinyin = str(payload.get("pinyin", "")).strip()
    sentence = str(payload.get("sentence", "")).strip()
    prev_context = str(payload.get("prev_context", "")).strip()

    if not pinyin or not sentence:
        return jsonify({"ok": False, "message": "请输入拼音和正确汉字结果。"}), 400

    if not converter.learn_correction(pinyin, sentence, prev_context=prev_context):
        return jsonify({"ok": False, "message": "学习失败，请检查输入内容。"}), 400

    return jsonify({"ok": True, "message": "已学习该结果，后续会作为候选加权参考。"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
