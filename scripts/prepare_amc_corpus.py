import argparse
from pathlib import Path


AMC_FILES = [
    "AMC_nonfictions_100K.txt",
    "AMC_fictions_100K.txt",
    "AMC_scientific_articles_100K.txt",
    "AMC_conversations_100K.txt",
]


def append_file(src: Path, dst, line_limit: int = 0) -> int:
    count = 0
    with src.open("r", encoding="utf-8", errors="ignore") as reader:
        for line in reader:
            line = line.strip()
            if not line:
                continue
            dst.write(line + "\n")
            count += 1
            if line_limit and count >= line_limit:
                break
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="合并 AMC_mini 与课程 Demo 语料")
    parser.add_argument("--amc-dir", required=True, help="AMC_mini 解压后的目录")
    parser.add_argument("--demo-corpus", default="data/corpus.txt", help="课程 Demo 语料")
    parser.add_argument("--output", default="external_corpora/training/amc_mini_plus_demo.txt")
    parser.add_argument("--demo-repeat", type=int, default=50, help="Demo 语料重复次数")
    parser.add_argument("--line-limit-per-file", type=int, default=0, help="每个 AMC 文件最多读取行数，0 表示不限制")
    args = parser.parse_args()

    amc_dir = Path(args.amc_dir)
    demo_corpus = Path(args.demo_corpus)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    with output.open("w", encoding="utf-8", newline="\n") as writer:
        for name in AMC_FILES:
            src = amc_dir / name
            if not src.exists():
                raise FileNotFoundError(f"缺少 AMC 文件：{src}")
            total += append_file(src, writer, args.line_limit_per_file)

        if demo_corpus.exists():
            for _ in range(args.demo_repeat):
                total += append_file(demo_corpus, writer)

    print(f"合并完成：{output}")
    print(f"总行数：{total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
