import re
from functools import lru_cache
from typing import Iterable, List, Optional

try:
    from pypinyin import Style, lazy_pinyin
except ImportError:
    Style = None
    lazy_pinyin = None


_TONE_RE = re.compile(r"[1-5]")
_SEPARATOR_RE = re.compile(r"[\s,，;；]+")

_INITIALS = (
    "",
    "b",
    "p",
    "m",
    "f",
    "d",
    "t",
    "n",
    "l",
    "g",
    "k",
    "h",
    "j",
    "q",
    "x",
    "zh",
    "ch",
    "sh",
    "r",
    "z",
    "c",
    "s",
    "y",
    "w",
)
_FINALS = (
    "a",
    "o",
    "e",
    "ai",
    "ei",
    "ao",
    "ou",
    "an",
    "en",
    "ang",
    "eng",
    "ong",
    "i",
    "ia",
    "ie",
    "iao",
    "iu",
    "ian",
    "in",
    "iang",
    "ing",
    "iong",
    "u",
    "ua",
    "uo",
    "uai",
    "ui",
    "uan",
    "un",
    "uang",
    "ueng",
    "v",
    "ve",
    "van",
    "vn",
    "er",
)
_EXTRA_SYLLABLES = {
    "zhi",
    "chi",
    "shi",
    "ri",
    "zi",
    "ci",
    "si",
    "yi",
    "ya",
    "ye",
    "yao",
    "you",
    "yan",
    "yin",
    "yang",
    "ying",
    "yong",
    "yu",
    "yue",
    "yuan",
    "yun",
    "wu",
    "wa",
    "wo",
    "wai",
    "wei",
    "wan",
    "wen",
    "wang",
    "weng",
}
VALID_SYLLABLES = {
    initial + final
    for initial in _INITIALS
    for final in _FINALS
    if initial or final != "er"
}
VALID_SYLLABLES.update(_EXTRA_SYLLABLES)
MAX_SYLLABLE_LEN = max(len(item) for item in VALID_SYLLABLES)


def normalize_syllable(syllable: str) -> str:
    """Normalize a pinyin syllable to a tone-free ASCII-like form.

    Internally, ü is represented as v so that lv/lü/lu: are treated as the
    same syllable.
    """
    text = syllable.strip().lower()
    text = _TONE_RE.sub("", text)
    text = text.replace("u:", "v").replace("ü", "v")
    return text


def normalize_pinyin_list(syllables: Iterable[str]) -> List[str]:
    return [item for item in (normalize_syllable(s) for s in syllables) if item]


def split_continuous_pinyin(text: str) -> List[str]:
    """Split continuous pinyin into legal syllables using dynamic programming."""
    normalized = normalize_syllable(text)
    if not normalized:
        return []

    n = len(normalized)
    best: List[Optional[List[str]]] = [None] * (n + 1)
    best[0] = []
    for i in range(n):
        if best[i] is None:
            continue
        max_end = min(n, i + MAX_SYLLABLE_LEN)
        for end in range(max_end, i, -1):
            syllable = normalized[i:end]
            if syllable not in VALID_SYLLABLES:
                continue
            candidate = best[i] + [syllable]
            if best[end] is None or len(candidate) < len(best[end]):
                best[end] = candidate
    return best[n] if best[n] is not None else [normalized]


@lru_cache(maxsize=50000)
def word_to_pinyin_tuple(word: str) -> tuple:
    if lazy_pinyin is None or Style is None:
        raise SystemExit(
            "Missing dependency: pypinyin. Please run `python -m pip install -r requirements.txt`."
        )
    pinyin = lazy_pinyin(word, style=Style.NORMAL, strict=False, errors="ignore")
    return tuple(normalize_pinyin_list(pinyin))


def hanzi_to_pinyin_list(text: str) -> List[str]:
    """Convert Chinese text to tone-free pinyin syllables."""
    if lazy_pinyin is None or Style is None:
        raise SystemExit(
            "Missing dependency: pypinyin. Please run `python -m pip install -r requirements.txt`."
        )
    pinyin = lazy_pinyin(text.strip(), style=Style.NORMAL, strict=False, errors="ignore")
    return normalize_pinyin_list(pinyin)


def hanzi_to_pinyin_text(text: str, separator: str = " ") -> str:
    return separator.join(hanzi_to_pinyin_list(text))


def parse_user_pinyin(text: str) -> List[str]:
    """Parse spaced or continuous pinyin such as `yi zhi` or `yizhi`."""
    stripped = text.strip()
    if not stripped:
        return []
    if _SEPARATOR_RE.search(stripped):
        raw = _SEPARATOR_RE.split(stripped)
        output: List[str] = []
        for item in raw:
            normalized = normalize_syllable(item)
            if not normalized:
                continue
            if normalized in VALID_SYLLABLES:
                output.append(normalized)
            else:
                output.extend(split_continuous_pinyin(normalized))
        return output
    return split_continuous_pinyin(stripped)
