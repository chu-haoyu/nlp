import argparse
import sys
from pathlib import Path

from src.converter import PinyinHanziConverter
from src.train_model import model_quality_summary, train


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CORPUS = BASE_DIR / "data" / "corpus.txt"
DEFAULT_USER_DICT = BASE_DIR / "data" / "user_dict.txt"
DEFAULT_MODEL_DIR = BASE_DIR / "model"
DEFAULT_MODEL = DEFAULT_MODEL_DIR / "model.json"


def ensure_model(args) -> Path:
    model_path = Path(args.model) if args.model else DEFAULT_MODEL
    if model_path.exists():
        return model_path
    print("未发现模型文件，正在使用默认语料自动训练...")
    train(DEFAULT_CORPUS, DEFAULT_MODEL_DIR, DEFAULT_USER_DICT)
    return DEFAULT_MODEL


def cmd_train(args) -> None:
    corpus = Path(args.corpus)
    model_dir = Path(args.model_dir)
    user_dict = Path(args.user_dict) if args.user_dict else None
    model_path = train(
        corpus,
        model_dir,
        user_dict,
        max_model_words=args.max_model_words,
        min_model_bigram_freq=args.min_model_bigram_freq,
    )
    print(f"训练完成：{model_path}")
    print(f"一元词频文件：{model_dir / 'word_freq.txt'}")
    print(f"Bigram频度文件：{model_dir / 'Bigram_freq.txt'}")
    print(model_quality_summary(model_dir))


def cmd_convert(args) -> None:
    model_path = ensure_model(args)
    converter = PinyinHanziConverter(model_path)
    results = converter.convert(args.pinyin, top_k=args.top_k)
    if not results:
        print("未找到可用候选，请检查拼音输入或扩充训练语料。")
        return
    for index, (sentence, score) in enumerate(results, start=1):
        if args.top_k == 1:
            print(sentence)
        else:
            print(f"{index}. {sentence}\tlog_score={score:.4f}")


def cmd_demo(args) -> None:
    model_path = ensure_model(args)
    converter = PinyinHanziConverter(model_path)
    print("拼音汉字转换系统 Demo")
    print("输入空行或 q 退出。示例：yi zhi mei li de xiao hua")
    while True:
        try:
            pinyin = input("请输入拼音串> ").strip()
        except EOFError:
            print()
            break
        if not pinyin or pinyin.lower() in {"q", "quit", "exit"}:
            break
        results = converter.convert(pinyin, top_k=args.top_k)
        if not results:
            print("输出：未找到可用候选")
            continue
        print("输出：")
        for index, (sentence, score) in enumerate(results, start=1):
            if args.top_k == 1:
                print(sentence)
            else:
                print(f"{index}. {sentence}\tlog_score={score:.4f}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="基于 Bigram 语言模型的拼音汉字转换系统",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    train_parser = subparsers.add_parser("train", help="训练模型并输出词频文件")
    train_parser.add_argument("--corpus", default=str(DEFAULT_CORPUS), help="中文训练语料路径")
    train_parser.add_argument("--model-dir", default=str(DEFAULT_MODEL_DIR), help="模型输出目录")
    train_parser.add_argument("--user-dict", default=str(DEFAULT_USER_DICT), help="jieba 用户词典路径")
    train_parser.add_argument("--max-model-words", type=int, default=80000, help="运行时模型保留的最高频词数量")
    train_parser.add_argument("--min-model-bigram-freq", type=int, default=1, help="运行时模型保留 Bigram 的最低频次")
    train_parser.set_defaults(func=cmd_train)

    convert_parser = subparsers.add_parser("convert", help="转换单条拼音输入")
    convert_parser.add_argument("pinyin", help="空格分隔的拼音串")
    convert_parser.add_argument("--model", default=str(DEFAULT_MODEL), help="模型 JSON 路径")
    convert_parser.add_argument("--top-k", type=int, default=1, help="输出候选个数")
    convert_parser.set_defaults(func=cmd_convert)

    demo_parser = subparsers.add_parser("demo", help="进入交互式 Demo")
    demo_parser.add_argument("--model", default=str(DEFAULT_MODEL), help="模型 JSON 路径")
    demo_parser.add_argument("--top-k", type=int, default=3, help="输出候选个数")
    demo_parser.set_defaults(func=cmd_demo)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
