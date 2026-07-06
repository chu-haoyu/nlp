import argparse
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from pypinyin import Style, lazy_pinyin


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data" / "proper_nouns.txt"
RAW_BASE = "https://raw.githubusercontent.com/thunlp/THUOCL/master/data"
SOURCE_URL = "https://github.com/thunlp/THUOCL"

CHINESE_RE = re.compile(r"^[\u4e00-\u9fff]{2,12}$")


@dataclass(frozen=True)
class SourceSpec:
    filename: str
    category: str
    limit: int
    boost: float


SOURCES = [
    SourceSpec("THUOCL_diming.txt", "THUOCL地名", 260, 30.0),
    SourceSpec("THUOCL_lishimingren.txt", "THUOCL历史名人", 180, 31.0),
    SourceSpec("THUOCL_IT.txt", "THUOCL技术术语", 180, 28.0),
    SourceSpec("THUOCL_food.txt", "THUOCL饮食", 120, 27.0),
    SourceSpec("THUOCL_car.txt", "THUOCL汽车", 100, 28.0),
    SourceSpec("THUOCL_caijing.txt", "THUOCL财经", 100, 27.0),
    SourceSpec("THUOCL_law.txt", "THUOCL法律", 80, 26.0),
    SourceSpec("THUOCL_medical.txt", "THUOCL医学", 80, 26.0),
]


def word_to_pinyin(word: str) -> str:
    return " ".join(lazy_pinyin(word, style=Style.NORMAL, strict=False, errors="ignore"))


def parse_thuocl_lines(lines: Iterable[str], spec: SourceSpec) -> List[Tuple[str, str, float, str]]:
    entries: List[Tuple[str, str, float, str]] = []
    seen = set()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if not parts:
            continue
        word = parts[0].strip()
        if word in seen or not CHINESE_RE.match(word):
            continue
        seen.add(word)
        entries.append((word, word_to_pinyin(word), spec.boost, spec.category))
        if len(entries) >= spec.limit:
            break
    return entries


def read_existing_entries(path: Path) -> Dict[str, Tuple[str, str, str, str]]:
    entries: Dict[str, Tuple[str, str, str, str]] = {}
    if not path.exists():
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split("\t")]
        if len(parts) < 2:
            continue
        word = parts[0]
        pinyin = parts[1]
        boost = parts[2] if len(parts) >= 3 and parts[2] else "30"
        category = parts[3] if len(parts) >= 4 and parts[3] else "手工词条"
        entries[word] = (word, pinyin, boost, category)
    return entries


def fetch_source(spec: SourceSpec) -> List[str]:
    url = f"{RAW_BASE}/{spec.filename}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8").splitlines()


def build_entries(output: Path, offline_dir: Path = None) -> List[Tuple[str, str, str, str]]:
    merged = read_existing_entries(output)
    for spec in SOURCES:
        if offline_dir is not None:
            source_path = offline_dir / spec.filename
            lines = source_path.read_text(encoding="utf-8").splitlines()
        else:
            lines = fetch_source(spec)
        for word, pinyin, boost, category in parse_thuocl_lines(lines, spec):
            merged.setdefault(word, (word, pinyin, f"{boost:g}", category))
    return list(merged.values())


def write_entries(path: Path, entries: List[Tuple[str, str, str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    manual = [item for item in entries if not item[3].startswith("THUOCL")]
    imported = sorted(
        [item for item in entries if item[3].startswith("THUOCL")],
        key=lambda item: (item[3], item[0]),
    )
    lines = [
        "# word\tpinyin\tboost\tcategory",
        f"# source: {SOURCE_URL}",
        "# THUOCL license: MIT; cite THUOCL in reports when using imported entries.",
    ]
    for word, pinyin, boost, category in manual + imported:
        lines.append(f"{word}\t{pinyin}\t{boost}\t{category}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Import selected THUOCL entries into proper_nouns.txt")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output proper noun lexicon path")
    parser.add_argument("--offline-dir", default="", help="Optional directory containing THUOCL_*.txt files")
    args = parser.parse_args()

    output = Path(args.output)
    offline_dir = Path(args.offline_dir) if args.offline_dir else None
    entries = build_entries(output, offline_dir)
    write_entries(output, entries)
    print(f"wrote {len(entries)} entries to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
