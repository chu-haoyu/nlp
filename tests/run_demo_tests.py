from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.converter import PinyinHanziConverter
from src.train_model import train


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp_dir:
        model_dir = Path(tmp_dir)
        train(ROOT / "data" / "corpus.txt", model_dir, ROOT / "data" / "user_dict.txt")
        converter = PinyinHanziConverter(model_dir / "model.json")

        case_file = ROOT / "data" / "demo_cases.txt"
        failures = []
        for line in case_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            pinyin, expected = line.split("\t", 1)
            actual = converter.best(pinyin)
            status = "PASS" if actual == expected else "FAIL"
            print(f"{status}\t{pinyin}\t=> {actual}\t(expected: {expected})")
            if actual != expected:
                failures.append((pinyin, expected, actual))

        if failures:
            print(f"\nFailed cases: {len(failures)}")
            return 1
        print("\nAll demo cases passed.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
