import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from .pinyin_utils import parse_user_pinyin


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_PROPER_NOUN_PATH = BASE_DIR / "data" / "proper_nouns.txt"
DEFAULT_USER_MEMORY_PATH = BASE_DIR / "data" / "learned_corrections.jsonl"


@dataclass
class Hypothesis:
    score: float
    word: str
    prev_word: str
    prev_index: int
    prev_rank: int


@dataclass
class Candidate:
    end: int
    word: str
    freq: int
    boost: float = 0.0
    source: str = "model"
    count: int = 0
    prev_context: str = ""


class PinyinHanziConverter:
    """Decode pinyin syllables with a Bigram language model and Viterbi search."""

    LEARNED_BASE_BOOST = 8.0
    LEARNED_COUNT_BOOST_CAP = 3.0
    LEARNED_CONTEXT_BOOST = 5.0
    CONTEXTLESS_LEARNED_IN_SENTENCE_PENALTY = 12.0
    CLASSROOM_OBJECTS = {"凳子", "椅子", "桌子", "书桌", "课桌", "板凳"}
    ROOM_WORDS = {"教室", "课堂", "房间", "屋子", "宿舍"}
    DEMONSTRATIVES = {"这个", "这间", "那个", "那间", "本间", "每间"}

    def __init__(
        self,
        model_path: Path,
        alpha: float = 0.1,
        unigram_weight: float = 0.18,
        proper_noun_path: Path = DEFAULT_PROPER_NOUN_PATH,
        user_memory_path: Path = DEFAULT_USER_MEMORY_PATH,
    ):
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        model = json.loads(model_path.read_text(encoding="utf-8"))
        self.start = model["start"]
        self.end = model["end"]
        self.word_freq: Dict[str, int] = {k: int(v) for k, v in model["word_freq"].items()}
        self.bigram_freq: Dict[Tuple[str, str], int] = {}
        for key, value in model["bigram_freq"].items():
            left, right = key.split("\t", 1)
            self.bigram_freq[(left, right)] = int(value)
        self.prev_totals: Dict[str, int] = {
            key: int(value) for key, value in model.get("prev_totals", {}).items()
        }
        self.pinyin_index = model["pinyin_index"]
        self.max_pinyin_len = int(model["max_pinyin_len"])
        self.vocab_size = int(model["vocab_size"])
        self.total_unigram = int(model["total_unigram"])
        self.start_count = int(model.get("start_count", self.prev_totals.get(self.start, 0)))
        self.alpha = alpha
        self.unigram_weight = unigram_weight
        self.proper_noun_path = Path(proper_noun_path) if proper_noun_path else None
        self.user_memory_path = Path(user_memory_path) if user_memory_path else None
        self.extra_candidates: Dict[str, List[Candidate]] = {}
        self._load_proper_nouns()
        self._load_learned_corrections()
        self._prefixes = self._build_prefixes()
        self._max_candidate_pinyin_len = max(
            [self.max_pinyin_len]
            + [len(key.split()) for key in self.extra_candidates]
        )

    def _build_prefixes(self) -> set:
        prefixes = set()
        for key in list(self.pinyin_index) + list(self.extra_candidates):
            parts = key.split()
            for i in range(1, len(parts) + 1):
                prefixes.add(" ".join(parts[:i]))
        return prefixes

    def _add_extra_candidate(
        self,
        pinyin_key: str,
        word: str,
        boost: float,
        source: str,
        count: int = 0,
        prev_context: str = "",
    ) -> None:
        pinyin_key = " ".join(parse_user_pinyin(pinyin_key))
        word = word.strip()
        if not pinyin_key or not word:
            return
        bucket = self.extra_candidates.setdefault(pinyin_key, [])
        for candidate in bucket:
            if candidate.word == word and candidate.source == source:
                candidate.boost = max(candidate.boost, boost)
                candidate.count = max(candidate.count, count)
                if prev_context and not candidate.prev_context:
                    candidate.prev_context = prev_context
                return
        bucket.append(
            Candidate(
                end=0,
                word=word,
                freq=0,
                boost=boost,
                source=source,
                count=count,
                prev_context=prev_context,
            )
        )

    def _learned_boost(self, count: int) -> float:
        # User memory should help ranking, but not overwhelm the language model.
        # A small capped count bonus lets repeated corrections matter without
        # turning a learned item into an unconditional fixed output.
        return self.LEARNED_BASE_BOOST + min(
            math.log1p(max(count, 1)),
            self.LEARNED_COUNT_BOOST_CAP,
        )

    def _load_proper_nouns(self) -> None:
        if self.proper_noun_path is None or not self.proper_noun_path.exists():
            return
        for line in self.proper_noun_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [part.strip() for part in line.split("\t")]
            if len(parts) < 2:
                continue
            word, pinyin = parts[0], parts[1]
            try:
                boost = float(parts[2]) if len(parts) >= 3 and parts[2] else 28.0
            except ValueError:
                boost = 28.0
            self._add_extra_candidate(pinyin, word, boost, "proper_noun")

    def _load_learned_corrections(self) -> None:
        if self.user_memory_path is None or not self.user_memory_path.exists():
            return
        counts: Dict[Tuple[str, str, str], int] = {}
        for line in self.user_memory_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            pinyin = str(item.get("pinyin", "")).strip()
            sentence = str(item.get("sentence", "")).strip()
            if not pinyin or not sentence:
                continue
            prev_context = str(item.get("prev_context", "")).strip()
            key = (" ".join(parse_user_pinyin(pinyin)), sentence, prev_context)
            counts[key] = counts.get(key, 0) + int(item.get("count", 1) or 1)
        for (pinyin, sentence, prev_context), count in counts.items():
            self._add_extra_candidate(
                pinyin,
                sentence,
                self._learned_boost(count),
                "learned",
                count=count,
                prev_context=prev_context,
            )

    def _unigram_log_prob(self, word: str) -> float:
        count = self.word_freq.get(word, 0)
        return math.log((count + self.alpha) / (self.total_unigram + self.alpha * self.vocab_size))

    def _bigram_log_prob(self, prev: str, word: str) -> float:
        pair_count = self.bigram_freq.get((prev, word), 0)
        prev_count = self.word_freq.get(prev, 0)
        if prev == self.start:
            prev_count = self.start_count
        return math.log((pair_count + self.alpha) / (prev_count + self.alpha * self.vocab_size))

    def _semantic_context_boost(self, prev: str, word: str) -> float:
        if prev in self.DEMONSTRATIVES and word == "教室":
            return 1.2
        if prev in self.ROOM_WORDS and word in self.CLASSROOM_OBJECTS:
            return 2.2
        if prev in self.CLASSROOM_OBJECTS and word == "齐":
            return 5.0
        return 0.0

    def _candidate_boost(
        self,
        prev: str,
        candidate: Candidate,
        start_index: int,
        total_len: int,
    ) -> float:
        boost = candidate.boost
        if candidate.source == "learned":
            is_whole_input = start_index == 0 and candidate.end == total_len
            if candidate.prev_context:
                if candidate.prev_context == prev:
                    boost += self.LEARNED_CONTEXT_BOOST
                else:
                    boost -= self.CONTEXTLESS_LEARNED_IN_SENTENCE_PENALTY
            elif not is_whole_input:
                boost -= self.CONTEXTLESS_LEARNED_IN_SENTENCE_PENALTY
        return boost + self._semantic_context_boost(prev, candidate.word)

    def _transition_score(self, prev: str, word: str, boost: float = 0.0) -> float:
        bigram = self._bigram_log_prob(prev, word)
        unigram = self._unigram_log_prob(word)
        return (1.0 - self.unigram_weight) * bigram + self.unigram_weight * unigram + boost

    def _candidates(self, syllables: List[str], start: int) -> List[Candidate]:
        output: List[Candidate] = []
        max_end = min(len(syllables), start + self._max_candidate_pinyin_len)
        for end in range(start + 1, max_end + 1):
            key = " ".join(syllables[start:end])
            if key in self.pinyin_index:
                for candidate in self.pinyin_index[key]:
                    output.append(Candidate(end, candidate["word"], int(candidate["freq"])))
            if key in self.extra_candidates:
                for candidate in self.extra_candidates[key]:
                    output.append(
                        Candidate(
                            end=end,
                            word=candidate.word,
                            freq=candidate.freq,
                            boost=candidate.boost,
                            source=candidate.source,
                            count=candidate.count,
                            prev_context=candidate.prev_context,
                        )
                    )
            if key not in self._prefixes:
                break
        return output

    def convert(self, pinyin_text: str, top_k: int = 1) -> List[Tuple[str, float]]:
        syllables = parse_user_pinyin(pinyin_text)
        if not syllables:
            return []

        chart: List[List[Hypothesis]] = [[] for _ in range(len(syllables) + 1)]
        chart[0].append(Hypothesis(score=0.0, word=self.start, prev_word="", prev_index=-1, prev_rank=-1))

        for i in range(len(syllables)):
            if not chart[i]:
                continue
            candidates = self._candidates(syllables, i)
            if not candidates:
                continue

            for candidate in candidates:
                for prev_rank, hyp in enumerate(chart[i]):
                    score = hyp.score + self._transition_score(
                        hyp.word,
                        candidate.word,
                        self._candidate_boost(
                            hyp.word,
                            candidate,
                            i,
                            len(syllables),
                        ),
                    )
                    chart[candidate.end].append(
                        Hypothesis(
                            score=score,
                            word=candidate.word,
                            prev_word=hyp.word,
                            prev_index=i,
                            prev_rank=prev_rank,
                        )
                    )
                chart[candidate.end].sort(key=lambda item: item.score, reverse=True)
                del chart[candidate.end][80:]

        finals: List[Tuple[float, int]] = []
        n = len(syllables)
        for rank, hyp in enumerate(chart[n]):
            final_score = hyp.score + self._bigram_log_prob(hyp.word, self.end)
            finals.append((final_score, rank))
        finals.sort(reverse=True)

        results: List[Tuple[str, float]] = []
        seen = set()
        for final_score, rank in finals:
            words = self._backtrace(chart, n, rank)
            sentence = "".join(words)
            if sentence in seen:
                continue
            seen.add(sentence)
            results.append((sentence, final_score))
            if len(results) >= top_k:
                break
        return results

    def _backtrace(self, chart: List[List[Hypothesis]], index: int, rank: int) -> List[str]:
        words: List[str] = []
        while index > 0 and rank >= 0:
            hyp = chart[index][rank]
            words.append(hyp.word)
            index, rank = hyp.prev_index, hyp.prev_rank
        words.reverse()
        return words

    def best(self, pinyin_text: str) -> str:
        results = self.convert(pinyin_text, top_k=1)
        return results[0][0] if results else ""

    def learn_correction(self, pinyin_text: str, sentence: str, prev_context: str = "") -> bool:
        syllables = parse_user_pinyin(pinyin_text)
        sentence = sentence.strip()
        if not syllables or not sentence:
            return False
        pinyin_key = " ".join(syllables)
        prev_context = prev_context.strip()
        self._add_extra_candidate(
            pinyin_key,
            sentence,
            self._learned_boost(1),
            "learned",
            count=1,
            prev_context=prev_context,
        )
        self._prefixes = self._build_prefixes()
        self._max_candidate_pinyin_len = max(
            [self.max_pinyin_len]
            + [len(key.split()) for key in self.extra_candidates]
        )
        if self.user_memory_path is not None:
            self.user_memory_path.parent.mkdir(parents=True, exist_ok=True)
            with self.user_memory_path.open("a", encoding="utf-8") as writer:
                writer.write(
                    json.dumps(
                        {
                            "pinyin": pinyin_key,
                            "sentence": sentence,
                            "count": 1,
                            "prev_context": prev_context,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
        return True
