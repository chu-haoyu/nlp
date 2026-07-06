# 基于 Bigram 语言模型的拼音汉字转换系统

本项目对应自然语言处理课程设计选题“拼音汉字转换系统设计”。系统基于中文语料训练词频与 Bigram 语言模型，使用拼音索引召回候选词，并通过 Viterbi 动态规划寻找整体概率较高的汉字结果。

最终版支持：

1. 一元词频统计，输出 `model/word_freq.txt`
2. Bigram 频度统计，输出 `model/Bigram_freq.txt`
3. 拼音转汉字
4. 中文转拼音
5. 单输入框自动识别中文或拼音
6. Top-K 候选输出
7. 无空格连续拼音自动切分
8. 专有名词词典增强
9. 上下文加权的用户学习
10. 本地 Web 页面展示

## 算法流程

```text
中文语料
  -> 文本清洗
  -> jieba 分词
  -> 一元词频统计
  -> Bigram 频度统计
  -> 建立拼音序列到候选词的索引
  -> 用户输入中文或拼音
  -> 若包含中文，调用 pypinyin 输出拼音
  -> 若为拼音，进行拼音切分和候选召回
  -> 专有名词与用户学习候选增强
  -> Bigram 概率 + 加法平滑
  -> Viterbi 动态规划解码
  -> 输出 Top-K 汉字候选
```

## 安装依赖

```bash
python -m pip install -r requirements.txt
```

## 双击运行

在 Windows 下可以直接双击项目根目录中的：

```bat
run_web.bat
```

也可以双击上级目录中的：

```bat
双击运行-拼音汉字转换系统.bat
```

脚本会自动进入项目目录、检查依赖、启动 Flask 服务，并打开浏览器页面：

```text
http://127.0.0.1:5000
```

## 命令行运行

```bash
python web_app.py
```

打开浏览器：

```text
http://127.0.0.1:5000
```

## 网页功能

网页只有一个主输入框：

- 输入中文：自动转换成拼音。
- 输入拼音：自动转换成汉字。

示例：

```text
自然语言处理 -> zi ran yu yan chu li
zi ran yu yan chu li -> 自然语言处理
zhegejiaoshidengziqi -> 这个教室凳子齐
dengziqi -> 邓紫棋
```

网页还支持：

- Top-K 候选结果显示
- 结果复制
- 人工纠错学习
- 模型规模展示
- 专有名词增强转换

## 训练模型

使用小规模演示语料训练：

```bash
python main.py train --corpus data/corpus.txt --model-dir model --user-dict data/user_dict.txt
```

训练后生成：

- `model/word_freq.txt`
- `model/Bigram_freq.txt`
- `model/model.json`

## 使用大语料训练

本项目训练语料使用 Alpha Modern Chinese Corpus 的 `AMC_mini` 版本，并结合课程演示语料进行增强。语料来源：

```text
https://github.com/corpustalk/Alpha_Modern_Chinese_Corpus/releases
```

合并语料命令：

```bash
python scripts/prepare_amc_corpus.py --amc-dir external_corpora/AMC_mini_extracted/AMC_mini --output external_corpora/training/amc_mini_plus_demo.txt --demo-repeat 50
```

训练大语料模型：

```bash
python main.py train --corpus external_corpora/training/amc_mini_plus_demo.txt --model-dir model --user-dict data/user_dict.txt --max-model-words 80000 --min-model-bigram-freq 2
```

说明：

- `word_freq.txt` 和 `Bigram_freq.txt` 保留统计结果。
- `model.json` 是运行时模型，保留高频词、Bigram 和拼音索引。
- 仓库中已保留训练好的模型文件，方便直接运行。

## 核心模块

- `main.py`：命令行入口，支持训练、转换和演示。
- `web_app.py`：Flask Web 服务，提供页面和 API。
- `src/train_model.py`：语料清洗、分词、词频统计、Bigram 统计和模型保存。
- `src/converter.py`：候选生成、Bigram 评分、Viterbi 解码、专有名词和用户学习加权。
- `src/pinyin_utils.py`：拼音规范化、连续拼音切分、中文转拼音。
- `templates/index.html`：网页结构。
- `static/app.js`：前端交互逻辑。
- `static/styles.css`：网页样式。

## 用户学习机制

用户纠错记录保存在：

```text
data/learned_corrections.jsonl
```

学习结果不会无条件固定输出，而是作为候选加权参考参与 Viterbi 解码。系统仍会结合上下文进行排序。例如：

- 单独输入 `dengziqi` 时，学习记录可以帮助输出“邓紫棋”。
- 输入 `zhegejiaoshidengziqi` 时，系统会结合“教室、凳子、齐”的上下文，输出“这个教室凳子齐”。

## 测试

运行全部单元测试：

```bash
python -m unittest discover -s tests
```

课程演示样例测试：

```bash
python tests/run_demo_tests.py
```

## 可执行文件打包

在 Windows 下运行：

```bat
build_exe.bat
```

生成结果位于：

```text
dist/pinyin_hanzi_converter.exe
```

## 课程设计亮点

- 使用真实中文语料训练统计语言模型。
- 输出一元词频文件和 Bigram 频度文件，符合课程设计要求。
- 使用 Viterbi 动态规划寻找整体概率较高的路径。
- 使用加法平滑降低未见 Bigram 的影响。
- 支持中文转拼音和拼音转汉字的双向转换。
- 支持单输入框自动判断输入类型，交互更实用。
- 支持专有名词增强和上下文加权学习。
- Web 页面可直接演示系统效果，便于答辩展示。
