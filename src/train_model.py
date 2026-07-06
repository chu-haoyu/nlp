import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import jieba

from .pinyin_utils import word_to_pinyin_tuple


START = "<s>"
END = "</s>"
CHINESE_RE = re.compile(r"[\u4e00-\u9fff]+")
SENT_SPLIT_RE = re.compile(r"[。！？!?；;\n\r]+")


def resource_path(relative: str) -> Path:
    return Path(__file__).resolve().parents[1] / relative


def load_user_dictionary(path: Path) -> None:
    if path.exists():
        jieba.load_userdict(str(path))


def read_corpus(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    return path.read_text(encoding="utf-8")


def iter_sentences(text: str) -> Iterable[str]:
    for part in SENT_SPLIT_RE.split(text):
        part = part.strip()
        if CHINESE_RE.search(part):
            yield part


def tokenize_sentence(sentence: str) -> List[str]:
    tokens: List[str] = []
    for token in jieba.lcut(sentence, cut_all=False):
        cleaned = "".join(CHINESE_RE.findall(token))
        if cleaned:
            tokens.append(cleaned)
    return tokens


def build_counts(text: str) -> Tuple[Counter, Counter]:
    word_freq: Counter = Counter()
    bigram_freq: Counter = Counter()

    for sentence in iter_sentences(text):
        words = tokenize_sentence(sentence)
        if not words:
            continue
        word_freq.update(words)
        seq = [START] + words + [END]
        for left, right in zip(seq, seq[1:]):
            bigram_freq[(left, right)] += 1

    return word_freq, bigram_freq


def build_pinyin_index(word_freq: Counter, max_candidates: int = 80) -> Dict[str, List[dict]]:
    grouped: Dict[str, List[Tuple[str, int]]] = defaultdict(list)
    for word, freq in word_freq.items():
        pinyin = word_to_pinyin_tuple(word)
        if not pinyin:
            continue
        key = " ".join(pinyin)
        grouped[key].append((word, int(freq)))

    index: Dict[str, List[dict]] = {}
    for key, pairs in grouped.items():
        pairs.sort(key=lambda item: (-item[1], len(item[0]), item[0]))
        index[key] = [{"word": word, "freq": freq} for word, freq in pairs[:max_candidates]]
    return index


def save_frequency_files(word_freq: Counter, bigram_freq: Counter, model_dir: Path) -> None:
    model_dir.mkdir(parents=True, exist_ok=True)

    word_lines = [
        f"{word}\t{freq}"
        for word, freq in sorted(word_freq.items(), key=lambda item: (-item[1], item[0]))
    ]
    (model_dir / "word_freq.txt").write_text("\n".join(word_lines) + "\n", encoding="utf-8")

    bigram_lines = [
        f"{left}|{right}\t{freq}"
        for (left, right), freq in sorted(
            bigram_freq.items(), key=lambda item: (-item[1], item[0][0], item[0][1])
        )
    ]
    (model_dir / "Bigram_freq.txt").write_text("\n".join(bigram_lines) + "\n", encoding="utf-8")


def prune_for_runtime(
    word_freq: Counter,
    bigram_freq: Counter,
    max_model_words: int = 80000,
    min_model_bigram_freq: int = 1,
) -> Tuple[Counter, Counter]:
    if max_model_words and len(word_freq) > max_model_words:
        kept_words = {word for word, _ in word_freq.most_common(max_model_words)}
    else:
        kept_words = set(word_freq)

    model_word_freq = Counter({word: freq for word, freq in word_freq.items() if word in kept_words})
    model_bigram_freq = Counter()
    for (left, right), freq in bigram_freq.items():
        if freq < min_model_bigram_freq:
            continue
        left_ok = left in kept_words or left == START
        right_ok = right in kept_words or right == END
        if left_ok and right_ok:
            model_bigram_freq[(left, right)] = freq

    return model_word_freq, model_bigram_freq


def save_model(
    word_freq: Counter,
    bigram_freq: Counter,
    model_dir: Path,
    max_model_words: int = 80000,
    min_model_bigram_freq: int = 1,
) -> Path:
    model_word_freq, model_bigram_freq = prune_for_runtime(
        word_freq,
        bigram_freq,
        max_model_words=max_model_words,
        min_model_bigram_freq=min_model_bigram_freq,
    )
    pinyin_index = build_pinyin_index(model_word_freq)
    max_pinyin_len = max((len(key.split()) for key in pinyin_index), default=1)
    start_count = sum(v for (left, _), v in bigram_freq.items() if left == START)
    prev_totals = Counter()
    for (left, _), freq in model_bigram_freq.items():
        prev_totals[left] += freq

    model = {
        "version": 1,
        "description": "Bigram language model for pinyin-to-Hanzi conversion.",
        "start": START,
        "end": END,
        "full_vocab_size": int(len(word_freq)),
        "full_bigram_size": int(len(bigram_freq)),
        "max_model_words": int(max_model_words or len(word_freq)),
        "min_model_bigram_freq": int(min_model_bigram_freq),
        "total_unigram": int(sum(model_word_freq.values())),
        "vocab_size": int(len(model_word_freq) + 2),
        "start_count": int(start_count),
        "max_pinyin_len": int(min(max_pinyin_len, 8)),
        "word_freq": dict(model_word_freq),
        "bigram_freq": {f"{left}\t{right}": int(freq) for (left, right), freq in model_bigram_freq.items()},
        "prev_totals": dict(prev_totals),
        "pinyin_index": pinyin_index,
    }

    model_path = model_dir / "model.json"
    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
    return model_path


def train(
    corpus_path: Path,
    model_dir: Path,
    user_dict: Path = None,
    max_model_words: int = 80000,
    min_model_bigram_freq: int = 1,
) -> Path:
    if user_dict is not None:
        load_user_dictionary(user_dict)
    text = read_corpus(corpus_path)
    word_freq, bigram_freq = build_counts(text)
    if not word_freq:
        raise ValueError("No Chinese tokens were found in the corpus.")
    save_frequency_files(word_freq, bigram_freq, model_dir)
    return save_model(
        word_freq,
        bigram_freq,
        model_dir,
        max_model_words=max_model_words,
        min_model_bigram_freq=min_model_bigram_freq,
    )


def model_quality_summary(model_dir: Path) -> str:
    model_path = model_dir / "model.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    return (
        f"全量词表规模：{model.get('full_vocab_size', len(model['word_freq']))}\n"
        f"全量 Bigram 数量：{model.get('full_bigram_size', len(model['bigram_freq']))}\n"
        f"运行时词表规模：{len(model['word_freq'])}\n"
        f"运行时 Bigram 数量：{len(model['bigram_freq'])}\n"
        f"拼音索引数量：{len(model['pinyin_index'])}\n"
        f"最大候选词拼音长度：{model['max_pinyin_len']}"
    )
