from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "拼音汉字转换系统课程设计报告_五章详细版.docx"

FULL_VOCAB = "319053"
FULL_BIGRAM = "4107961"
RUNTIME_VOCAB = "80000"
RUNTIME_BIGRAM = "855562"
PINYIN_INDEX = "59074"
MAX_PINYIN_LEN = "8"
TRAIN_LINES = "404450"
TRAIN_SIZE = "约 56.5 MB"
TOTAL_UNIGRAM = "9131460"
START_COUNT = "440094"
WORD_FREQ_SIZE = "约 3.7 MB"
BIGRAM_FREQ_SIZE = "约 69.1 MB"
MODEL_SIZE = "约 31.2 MB"


def set_run_font(run, font="宋体", size=None, bold=None, color=None):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def style_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for name, size, color in [
        ("Heading 1", 16, RGBColor(46, 116, 181)),
        ("Heading 2", 13, RGBColor(46, 116, 181)),
        ("Heading 3", 12, RGBColor(31, 77, 120)),
    ]:
        style = doc.styles[name]
        style.font.name = "黑体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color


def para(doc, text="", style=None, first_line=True):
    p = doc.add_paragraph(style=style)
    if text:
        run = p.add_run(text)
        set_run_font(run)
    if first_line:
        p.paragraph_format.first_line_indent = Pt(22)
    return p


def code_para(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, "Consolas", 9)
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.first_line_indent = Pt(0)
    return p


def formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    return p


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.text = header
        set_cell_margins(cell)
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_run_font(run, "黑体", 10, True)

    for row_data in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row_data):
            cells[idx].text = str(value)
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent = Pt(0)
                for run in p.runs:
                    set_run_font(run, size=9.3)

    if widths:
        table.autofit = False
        for row in table.rows:
            for idx, width in enumerate(widths):
                if idx < len(row.cells):
                    row.cells[idx].width = Inches(width)
    doc.add_paragraph()
    return table


def add_figure(doc, image_name, caption, width=6.2):
    image_path = ROOT / "output" / "report_assets" / image_name
    if not image_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    cap_run = cap.add_run(caption)
    set_run_font(cap_run, "宋体", 9.5, False, RGBColor(85, 85, 85))


def cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(42)
    run = p.add_run("自然语言处理课程设计报告")
    set_run_font(run, "黑体", 22, True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run("拼音汉字转换系统设计与实现")
    set_run_font(run, "黑体", 18, True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Design and Implementation of a Pinyin-to-Hanzi Conversion System")
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.font.italic = True

    doc.add_paragraph()
    rows = [
        ("课程名称", "自然语言处理课程设计"),
        ("课题名称", "拼音汉字转换系统设计"),
        ("学生姓名", "________________"),
        ("学号", "________________"),
        ("专业班级", "________________"),
        ("指导教师", "________________"),
        ("完成日期", "2026 年 6 月"),
    ]
    table = add_table(doc, ["项目", "内容"], rows, [1.8, 4.4])
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("说明：姓名、学号、班级和指导教师信息请按实际情况填写。")
    set_run_font(run, size=10, color=RGBColor(85, 85, 85))
    doc.add_page_break()


def abstract(doc):
    doc.add_heading("摘  要", level=1)
    para(
        doc,
        "拼音汉字转换是中文信息处理中的基础任务之一，也是拼音输入法、中文人机交互和智能文本输入系统中的重要组成部分。"
        "由于汉语存在大量同音字、同音词，单个拼音往往对应多个候选汉字或词语，因此系统必须结合上下文信息完成消歧。"
        "本课程设计围绕“拼音汉字转换系统设计”课题，完成了一个基于统计语言模型的拼音汉字转换系统。"
    )
    para(
        doc,
        "系统以 Alpha Modern Chinese Corpus 的 AMC_mini 语料和课程演示语料为训练数据，经过文本清洗、中文分词、"
        "一元词频统计、Bigram 频度统计和拼音候选索引构建，形成可用于转换阶段的运行时模型。转换时，系统根据用户输入的拼音串生成候选词图，"
        "结合加法平滑后的 Bigram 概率和一元词概率进行路径评分，并使用 Viterbi 动态规划算法寻找全局最优汉字序列。"
    )
    para(
        doc,
        f"实验中最终训练文件共 {TRAIN_LINES} 行，大小 {TRAIN_SIZE}；训练后全量词表规模为 {FULL_VOCAB}，全量 Bigram 数量为 {FULL_BIGRAM}。"
        f"为兼顾网页演示效率，运行时模型保留 {RUNTIME_VOCAB} 个高频词和 {RUNTIME_BIGRAM} 个高频 Bigram。"
        "系统同时实现命令行转换、交互式 Demo、Web 页面、连续拼音输入、专有名词增强、人工纠错学习和 Windows 可执行文件。"
        "测试结果表明，系统能够正确完成课程设计要求中的典型拼音串转换，并能输出 Top-K 候选供分析。"
    )
    p = doc.add_paragraph()
    p.add_run("关键词：").bold = True
    p.add_run("拼音汉字转换；Bigram 语言模型；Viterbi 算法；Web 交互；自然语言处理")
    doc.add_page_break()


def chapter1(doc):
    doc.add_heading("第一章 引言", level=1)
    doc.add_heading("1.1 课题研究背景", level=2)
    para(
        doc,
        "中文输入与英文输入存在明显差异。英文输入通常直接由键盘字母组成单词，而中文输入需要先输入拼音、笔画或语音等中间形式，"
        "再由系统转换成汉字。拼音输入由于学习成本低、使用范围广，是中文输入中最常见的方式之一。"
        "然而，拼音与汉字并不是一一对应关系，例如“shi”可以对应“是、时、事、十、使”等多个汉字，"
        "“yi zhi”既可能对应“一只”，也可能对应“一直、意志、一支”等不同词语。"
    )
    para(
        doc,
        "因此，拼音汉字转换并不是简单的字典查询任务，而是一个典型的自然语言处理序列解码问题。系统需要根据输入拼音召回多个候选词，"
        "再依据上下文搭配关系选择最自然的汉字序列。该任务能够综合体现中文分词、语料统计、语言模型、概率平滑、动态规划和候选排序等课程知识点，"
        "适合作为自然语言处理课程设计课题。"
    )

    doc.add_heading("1.2 课题研究意义", level=2)
    para(
        doc,
        "从理论意义看，本课题能够帮助理解统计语言模型在中文信息处理中的作用。通过从真实中文语料中统计一元词频和 Bigram 频度，"
        "可以观察语言中词语出现频率和相邻搭配规律，并将这些统计规律转化为可计算的概率模型。"
        "系统最终通过 Viterbi 算法在候选路径中寻找最优结果，体现了序列建模和动态规划的思想。"
    )
    para(
        doc,
        "从应用意义看，拼音汉字转换是输入法系统的核心功能。虽然成熟输入法通常使用更复杂的语言模型和用户画像，"
        "但本项目实现的 Bigram 模型已经能够完成基本拼音消歧，并通过 Web 页面、Top-K 候选、专有名词增强和纠错学习等功能，"
        "展示一个完整可运行的输入法原型。"
    )

    doc.add_heading("1.3 主要研究内容", level=2)
    add_table(
        doc,
        ["研究内容", "具体说明"],
        [
            ("语料获取与预处理", "使用 AMC_mini 现代汉语语料和课程演示语料，完成文本清洗、句子切分和中文分词。"),
            ("词频与 Bigram 统计", "统计一元词频和相邻词 Bigram 频度，输出 word_freq.txt 和 Bigram_freq.txt。"),
            ("语言模型构建", "使用加法平滑计算 Bigram 条件概率，并构建拼音到候选词的索引。"),
            ("拼音汉字转换", "根据输入拼音生成候选词图，使用 Viterbi 动态规划寻找最优汉字序列。"),
            ("Web 页面实现", "使用 Flask、HTML、CSS 和 JavaScript 实现浏览器端转换展示。"),
            ("功能增强与测试", "支持连续拼音输入、专有名词增强、纠错学习，并通过样例测试和单元测试验证。"),
        ],
        [1.8, 4.5],
    )

    doc.add_heading("1.4 研究方法", level=2)
    para(
        doc,
        "本课题采用语料驱动的统计建模方法。首先从真实语料中统计词频和相邻词频度，然后将拼音输入转换为候选词图，"
        "最后利用 Bigram 概率对候选路径进行评分。为了避免未登录词对概率为 0，系统采用加法平滑；为了避免枚举所有路径导致复杂度过高，"
        "系统采用 Viterbi 动态规划进行近似最优搜索。"
    )
    formula(doc, "W* = argmax P(W | P)")
    para(
        doc,
        "其中 P 表示输入拼音序列，W 表示候选汉字词序列。系统的核心目标就是在所有可能的候选汉字序列中寻找概率最高的结果。"
    )


def chapter2(doc):
    doc.add_heading("第二章 课题相关理论及技术", level=1)
    doc.add_heading("2.1 中文分词技术", level=2)
    para(
        doc,
        "中文文本不像英文那样天然以空格分隔词语，因此在进行词频统计和 Bigram 统计前，需要先完成中文分词。"
        "本系统使用 jieba 分词工具将句子切分为词序列，并通过 user_dict.txt 加入“自然语言处理”“拼音汉字转换系统”“课程设计”等领域词，"
        "减少重要短语被错误拆分的情况。分词结果直接决定一元词频和 Bigram 统计单位，因此分词质量会影响最终转换结果。"
    )

    doc.add_heading("2.2 一元词频与 Bigram 语言模型", level=2)
    para(
        doc,
        "一元词频记录词语在训练语料中的出现次数，反映词语本身的常见程度。Bigram 语言模型记录相邻两个词共同出现的频度，"
        "反映词语之间的上下文搭配关系。对于一个候选词序列 W = w1, w2, ..., wn，Bigram 模型假设当前词主要依赖前一个词。"
    )
    formula(doc, "P(W) = P(w1|<s>) × P(w2|w1) × ... × P(wn|w(n-1)) × P(</s>|wn)")
    para(
        doc,
        "其中 <s> 表示句首，</s> 表示句尾。训练时，系统会在每个句子的分词序列前后加入这两个标记，"
        "从而统计句首词和句尾词的概率。该模型虽然只考虑相邻词，但具有实现简单、速度快、可解释性强等优点。"
    )

    doc.add_heading("2.3 平滑方法", level=2)
    para(
        doc,
        "如果某个词对在训练集中没有出现，直接使用最大似然估计会使其概率为 0。一旦某条候选路径出现一个概率为 0 的转移，"
        "整条路径的概率也会变为 0，这会导致模型无法处理训练语料中未见过但实际合理的组合。"
        "因此系统采用加法平滑，为未见过的 Bigram 分配一个很小但非零的概率。"
    )
    formula(doc, "P(wi|wi-1) = (Count(wi-1, wi) + α) / (Count(wi-1) + α × V)")
    para(
        doc,
        "其中 Count(wi-1, wi) 表示词对出现次数，Count(wi-1) 表示前一个词作为历史词出现的总次数，V 表示词表规模，α 为平滑系数。"
        "本系统默认 α = 0.1。"
    )

    doc.add_heading("2.4 Viterbi 动态规划算法", level=2)
    para(
        doc,
        "拼音输入串可能对应大量候选词组合。如果直接枚举所有组合，复杂度会随句子长度迅速增长。"
        "Viterbi 算法通过动态规划在每个位置保留若干条得分最高的部分路径，并记录前驱信息，最终从句尾回溯得到最优路径。"
    )
    add_table(
        doc,
        ["结构或变量", "含义"],
        [
            ("chart[i]", "到达第 i 个拼音位置时保留的候选路径集合"),
            ("Hypothesis.score", "当前路径累计对数概率"),
            ("Hypothesis.word", "当前路径最后一个词"),
            ("prev_index / prev_rank", "用于回溯最优路径的前驱位置和路径编号"),
            ("top_k", "最终需要输出的候选数量"),
        ],
        [2.1, 4.2],
    )

    doc.add_heading("2.5 拼音处理与候选索引技术", level=2)
    para(
        doc,
        "系统使用 pypinyin 将中文词语转换为无声调拼音序列，并建立 pinyin_index。转换阶段根据输入拼音片段查询该索引，"
        "即可快速召回可能的候选词。为了支持连续拼音输入，系统在 pinyin_utils.py 中维护合法拼音音节表，"
        "使用动态规划将 meizhiyuanguolicheng 等连续字符串切分为 mei / zhi / yuan / guo / li / cheng。"
    )

    doc.add_heading("2.6 Web 技术与系统工具", level=2)
    add_table(
        doc,
        ["技术或工具", "在系统中的作用"],
        [
            ("Python", "实现训练、转换、测试和脚本处理逻辑"),
            ("jieba", "完成中文分词"),
            ("pypinyin", "完成中文词到拼音序列的转换"),
            ("Flask", "实现本地 Web 后端和 API 接口"),
            ("HTML/CSS/JavaScript", "实现网页界面、结果展示和前端交互"),
            ("python-docx", "生成课程设计报告文档"),
            ("PyInstaller", "将命令行程序打包为 Windows 可执行文件"),
        ],
        [1.7, 4.6],
    )


def chapter3(doc):
    doc.add_heading("第三章 课题的实现方案设计", level=1)
    doc.add_heading("3.1 系统总体架构", level=2)
    para(
        doc,
        "系统采用“训练阶段”和“转换阶段”分离的设计。训练阶段负责从语料中统计词频、Bigram 和拼音索引，并保存模型文件；"
        "转换阶段加载已经训练好的 model.json，根据用户输入执行候选生成、概率评分和 Viterbi 解码。"
        "Web 页面和命令行程序共享同一个转换器，因此两种使用方式的核心结果保持一致。"
    )
    add_table(
        doc,
        ["阶段", "输入", "核心处理", "输出"],
        [
            ("训练阶段", "AMC_mini + 课程演示语料", "清洗、分词、词频统计、Bigram 统计、拼音索引构建", "word_freq.txt、Bigram_freq.txt、model.json"),
            ("命令行转换", "拼音串", "候选生成、概率评分、Viterbi 解码", "最优汉字串或 Top-K 候选"),
            ("网页转换", "浏览器表单输入", "调用 Flask API，返回 JSON 并渲染页面", "网页结果区、候选列表和学习反馈"),
            ("增强处理", "专名词典和纠错记录", "向候选集合补充额外候选", "更完整的候选召回结果"),
        ],
        [1.2, 1.6, 2.45, 1.7],
    )

    doc.add_heading("3.2 语料准备与预处理设计", level=2)
    para(
        doc,
        "训练语料主要来自 Alpha Modern Chinese Corpus 的 AMC_mini 版本。该语料包含非虚构文本、小说文本、学术文章和对话文本四类，"
        "每类约 10 万句，总规模约 40 万句。项目还合入少量课程演示领域语料，用于增强“自然语言处理”“课程设计”等课程相关短语的稳定性。"
    )
    add_table(
        doc,
        ["语料文件", "文本类型", "句子规模", "项目中文件大小"],
        [
            ("AMC_nonfictions_100K.txt", "非虚构文本", "约 100000 句", "约 21.2 MB"),
            ("AMC_fictions_100K.txt", "小说文本", "约 100000 句", "约 12.2 MB"),
            ("AMC_scientific_articles_100K.txt", "学术文章", "约 100000 句", "约 17.8 MB"),
            ("AMC_conversations_100K.txt", "对话文本", "约 100000 句", "约 4.5 MB"),
            ("data/corpus.txt", "课程演示语料", "重复合入 50 次", "增强课程相关词稳定性"),
        ],
        [2.2, 1.25, 1.3, 1.45],
    )
    para(
        doc,
        f"最终合并训练文件为 external_corpora/training/amc_mini_plus_demo.txt，共 {TRAIN_LINES} 行，文件大小 {TRAIN_SIZE}。"
        "预处理步骤包括句子切分、中文过滤、jieba 分词、用户词典加载和拼音转写。"
    )
    add_table(
        doc,
        ["步骤", "处理内容", "设计目的"],
        [
            ("句子切分", "按句末标点和换行切分", "避免跨句统计不合理 Bigram"),
            ("中文过滤", "提取中文字符片段", "减少数字、英文和符号噪声"),
            ("jieba 分词", "将句子切分为词序列", "确定一元词和 Bigram 的统计单位"),
            ("用户词典", "加入课程领域词", "提高领域词召回和转换稳定性"),
            ("拼音转写", "使用 pypinyin 转为无声调拼音", "构建拼音到候选词的索引"),
        ],
        [1.2, 2.35, 2.75],
    )

    doc.add_heading("3.3 模型训练模块设计", level=2)
    para(
        doc,
        "训练模块位于 src/train_model.py，主要负责语料读取、分词、词频统计、Bigram 统计、拼音索引构建和模型保存。"
        "训练时系统会在每个句子的分词结果前后加入 <s> 和 </s>，这样不仅能统计普通词对，也能学习句首词和句尾词的分布。"
    )
    add_table(
        doc,
        ["实现环节", "主要数据结构", "说明"],
        [
            ("一元词频", "Counter[word]", "统计每个词出现次数，输出 word_freq.txt"),
            ("Bigram 频度", "Counter[(prev, word)]", "统计相邻词对出现次数，输出 Bigram_freq.txt"),
            ("前驱总数", "prev_totals[prev]", "记录条件概率分母"),
            ("拼音索引", "dict[pinyin_key] -> candidates", "根据拼音召回候选词"),
            ("模型剪枝", "高频词与高频 Bigram", "降低运行时模型体积，提高网页加载速度"),
        ],
        [1.3, 2.2, 2.8],
    )

    doc.add_heading("3.4 转换模块设计", level=2)
    para(
        doc,
        "转换模块位于 src/converter.py。系统加载 model.json 后，首先对用户输入进行标准化，随后按照拼音序列从左到右生成候选词图。"
        "对于每个候选词，系统计算从前一个词转移到当前词的概率得分，并将得分累加到当前路径中。"
        "为了输出多个可能结果，系统支持 Top-K 候选。"
    )
    doc.add_page_break()
    add_table(
        doc,
        ["步骤", "处理内容", "示例"],
        [
            ("输入解析", "把用户输入转换为拼音列表", "yi zhi mei li de xiao hua"),
            ("候选召回", "匹配不同长度的拼音片段", "yi zhi -> 一只、一直、意志"),
            ("路径扩展", "把候选词接到已有路径后面", "<s> -> 一只 -> 美丽"),
            ("概率累加", "累加 Bigram 与一元词对数概率", "score += log P(word|prev)"),
            ("路径回溯", "根据前驱指针恢复完整句子", "一只美丽的小花"),
        ],
        [1.15, 2.55, 2.7],
    )

    doc.add_heading("3.5 连续拼音、专名词典与纠错学习设计", level=2)
    para(
        doc,
        "为了提升系统实用性，最终系统不只支持空格分隔拼音，还支持连续拼音输入。连续拼音切分使用合法拼音音节表和动态规划方法，"
        "在保证音节合法的前提下寻找可行切分。专有名词词典 data/proper_nouns.txt 用于补充低频品牌名、机构名和课程术语候选，"
        "例如“美汁源果粒橙”“北京大学”“自然语言处理”等。"
    )
    para(
        doc,
        "网页端人工纠错学习用于记录用户确认的正确结果。用户输入拼音后，如果系统输出不符合预期，可以填写正确汉字结果并点击学习。"
        "后端将学习记录写入 data/learned_corrections.jsonl，下次遇到相同拼音时，该记录会作为额外候选参与解码。"
        "这些增强功能并不替代 Bigram 模型，而是补充候选集合，使模型排序时拥有更完整的候选空间。"
    )

    doc.add_heading("3.6 Web 页面模块设计", level=2)
    para(
        doc,
        "Web 页面是系统的重要展示模块。后端由 Flask 实现，前端由 HTML、CSS 和 JavaScript 实现。"
        "用户在浏览器中输入拼音并选择候选数量后，前端通过 fetch 向 /api/convert 发送 JSON 请求；后端调用转换器得到候选列表，"
        "再以 JSON 返回给前端展示。"
    )
    add_figure(doc, "01_web_home.png", "图3-1 Web 页面初始界面实际运行截图", 6.2)
    add_table(
        doc,
        ["组成部分", "对应文件", "主要作用"],
        [
            ("后端服务", "web_app.py", "启动 Flask，加载模型，提供首页、转换和学习接口"),
            ("页面结构", "templates/index.html", "提供输入框、结果区域、候选列表和信息面板"),
            ("页面样式", "static/styles.css", "控制页面布局、按钮和候选结果显示效果"),
            ("前端交互", "static/app.js", "监听用户操作，发送请求，渲染结果，支持复制与学习"),
            ("运行模型", "model/model.json", "保存运行时词频、Bigram、拼音索引和模型参数"),
        ],
        [1.2, 2.0, 3.0],
    )
    add_table(
        doc,
        ["接口", "方法", "输入字段", "返回字段", "功能"],
        [
            ("/", "GET", "无", "HTML 页面", "返回用户操作界面"),
            ("/api/convert", "POST", "pinyin、top_k", "ok、message、results", "完成拼音汉字转换"),
            ("/api/learn", "POST", "pinyin、sentence", "ok、message", "保存人工纠错学习结果"),
            ("/favicon.ico", "GET", "无", "空响应", "避免浏览器 404 噪声"),
        ],
        [1.0, 0.7, 1.35, 1.4, 1.75],
    )
    para(
        doc,
        "接口返回结果采用 JSON 格式，便于前端 JavaScript 解析。/api/convert 返回的 results 是候选列表，"
        "每个候选包含排名、汉字结果、模型得分和相对置信度。score 表示模型内部累计对数概率，confidence 则是为了网页展示而计算的相对可信程度。"
        "这种设计既保留了模型分析所需的数值信息，也让普通用户能够直观看到候选之间的差距。"
    )
    add_table(
        doc,
        ["字段", "含义", "网页展示方式"],
        [
            ("ok", "请求是否成功", "决定显示结果还是错误提示"),
            ("message", "提示信息", "用于显示空输入或无候选情况"),
            ("sentence", "候选汉字串", "显示在最优结果区和候选列表"),
            ("score", "累计对数概率", "用于分析模型内部排序依据"),
            ("confidence", "相对置信度", "以百分比形式展示候选可信程度"),
        ],
        [1.15, 2.2, 2.95],
    )


def chapter4(doc):
    doc.add_heading("第四章 方案的实现结果", level=1)
    doc.add_heading("4.1 实验环境与模型训练结果", level=2)
    add_table(
        doc,
        ["项目", "真实数据或设置"],
        [
            ("编程语言", "Python 3.x"),
            ("主要依赖", "jieba、pypinyin、Flask、python-docx"),
            ("训练语料", "AMC_mini 四类文本 + 课程演示领域语料"),
            ("训练文件行数", TRAIN_LINES),
            ("训练文件大小", TRAIN_SIZE),
            ("一元词总频次", TOTAL_UNIGRAM),
            ("句首统计次数", START_COUNT),
            ("平滑系数", "α = 0.1"),
            ("运行模型最大保留词数", RUNTIME_VOCAB),
            ("Bigram 最低保留频次", "2"),
        ],
        [2.1, 4.2],
    )
    add_table(
        doc,
        ["训练产物", "真实规模", "说明"],
        [
            ("model/word_freq.txt", WORD_FREQ_SIZE, f"全量词表规模 {FULL_VOCAB}"),
            ("model/Bigram_freq.txt", BIGRAM_FREQ_SIZE, f"全量 Bigram 数量 {FULL_BIGRAM}"),
            ("model/model.json", MODEL_SIZE, f"运行时保留 {RUNTIME_VOCAB} 个高频词和 {RUNTIME_BIGRAM} 个 Bigram"),
            ("拼音索引", PINYIN_INDEX, "可由拼音直接召回候选词的索引项数量"),
            ("最大候选词拼音长度", MAX_PINYIN_LEN, "候选词最长拼音片段长度"),
        ],
        [2.0, 1.5, 2.8],
    )
    para(
        doc,
        "从训练结果可以看出，使用 AMC_mini 后模型规模明显大于早期小语料版本。全量 Bigram 数量超过 410 万，"
        "能够学习到较丰富的相邻词搭配。运行时模型经过剪枝后体积约 31.2 MB，适合网页服务启动时加载并常驻内存。"
    )

    doc.add_heading("4.2 转换样例结果", level=2)
    add_table(
        doc,
        ["输入拼音", "期望输出", "系统输出", "结果"],
        [
            ("yi zhi mei li de xiao hua", "一只美丽的小花", "一只美丽的小花", "通过"),
            ("jin tian de tian qi hen hao", "今天的天气很好", "今天的天气很好", "通过"),
            ("wo ai zi ran yu yan chu li", "我爱自然语言处理", "我爱自然语言处理", "通过"),
            ("bei jing shi zhong guo de shou du", "北京是中国的首都", "北京是中国的首都", "通过"),
            ("pin yin han zi zhuan huan xi tong", "拼音汉字转换系统", "拼音汉字转换系统", "通过"),
            ("ke cheng she ji", "课程设计", "课程设计", "通过"),
        ],
        [2.0, 1.45, 1.45, 0.75],
    )
    para(
        doc,
        "上述样例来自 data/demo_cases.txt。运行 tests/run_demo_tests.py 后，6 个样例全部通过。"
        "这些样例覆盖普通句子、课程领域词、地名句式和课题相关短语，说明系统在课程设计要求的典型输入上具有稳定输出能力。"
    )
    add_figure(doc, "02_web_convert_spaced.png", "图4-1 空格拼音转换结果实际运行截图", 6.2)

    doc.add_heading("4.3 Top-K 候选结果分析", level=2)
    add_table(
        doc,
        ["排名", "候选输出", "log_score", "分析"],
        [
            ("1", "一只美丽的小花", "-26.1511", "语义和搭配最自然"),
            ("2", "一直美丽的小花", "-28.2966", "同音词“一直”造成歧义"),
            ("3", "一只美丽的笑话", "-28.8357", "“笑话”与“小花”同音近似"),
            ("4", "一只美丽的消化", "-30.2793", "候选存在但语义不合理"),
            ("5", "一直美丽的笑话", "-30.9813", "多处同音歧义叠加"),
        ],
        [0.65, 1.8, 1.0, 2.6],
    )
    para(
        doc,
        "Top-K 结果表明，系统不是简单进行固定替换，而是在多个可能序列之间比较整体概率。"
        "第一名“一只美丽的小花”在语义和搭配上最自然，因此分数最高。其他候选虽然读音相近，但上下文搭配较弱，因此排序靠后。"
    )

    doc.add_heading("4.4 Web 页面与增强功能结果", level=2)
    para(
        doc,
        "Web 页面能够展示最优结果、Top-K 候选、相对置信度、模型方法和训练产物。后端返回的 score 是累计对数概率，"
        "confidence 是基于第一名候选计算的相对置信度，便于用户直观理解不同候选之间的差距。"
        "页面还支持复制结果和人工纠错学习，使系统更适合演示和交互。"
    )
    add_figure(doc, "03_web_convert_continuous.png", "图4-2 连续拼音与专有名词转换结果实际运行截图", 6.2)
    add_table(
        doc,
        ["功能", "实现结果", "说明"],
        [
            ("网页转换", "可在浏览器输入拼音并查看结果", "通过 Flask + fetch 完成前后端交互"),
            ("Top-K 展示", "显示多个候选及相对置信度", "便于分析模型排序依据"),
            ("连续拼音", "支持 meizhiyuanguolicheng 等输入", "先切分音节，再进入转换流程"),
            ("专名增强", "可补充品牌名、机构名和课程术语", "通过 proper_nouns.txt 加入额外候选"),
            ("纠错学习", "可保存用户确认的正确结果", "通过 /api/learn 写入 learned_corrections.jsonl"),
        ],
        [1.4, 2.4, 2.5],
    )

    doc.add_heading("4.5 测试结果", level=2)
    add_table(
        doc,
        ["测试类型", "测试命令", "真实结果"],
        [
            ("演示样例测试", "python tests/run_demo_tests.py", "6 个样例全部 PASS"),
            ("拼音解析测试", "python -m unittest tests.test_pinyin_utils", "通过"),
            ("候选增强测试", "python -m unittest tests.test_converter_innovations", "通过"),
            ("Web API 测试", "python -m unittest tests.test_web_api", "通过"),
            ("综合单元测试", "python -m unittest tests.test_pinyin_utils tests.test_converter_innovations tests.test_web_api", "Ran 6 tests，OK"),
        ],
        [1.4, 3.0, 1.9],
    )
    add_figure(doc, "04_test_output.png", "图4-3 演示样例与单元测试运行结果截图", 6.2)

    doc.add_heading("4.6 结果优化与误差分析", level=2)
    add_table(
        doc,
        ["问题类型", "原因", "优化方案"],
        [
            ("候选词缺失", "低频词被剪枝或语料未覆盖", "扩大语料，加入专有名词词典和用户词典"),
            ("同音词歧义", "无声调拼音导致候选过多", "支持声调输入或模糊音设置"),
            ("上下文不足", "Bigram 只依赖前一个词", "引入 Trigram 或神经语言模型"),
            ("分词误差", "jieba 分词不一定符合任务需求", "扩充领域词典或人工修正分词"),
            ("个性化不足", "用户偏好没有充分建模", "完善纠错学习和用户历史短语权重"),
        ],
        [1.2, 2.45, 2.55],
    )
    para(
        doc,
        "总体来看，当前系统已经能够完成课程设计所要求的基本转换任务，并通过网页和增强机制提升了实用性。"
        "误差主要来自语料覆盖、同音歧义和 Bigram 上下文长度限制，这些问题也为后续优化提供了明确方向。"
    )


def chapter5(doc):
    doc.add_heading("第五章 总结及展望", level=1)
    doc.add_heading("5.1 主要研究成果", level=2)
    para(
        doc,
        "本课程设计完成了一个较完整的拼音汉字转换系统。系统从真实中文语料出发，完成了文本清洗、中文分词、一元词频统计、"
        "Bigram 频度统计、拼音候选索引构建、概率评分和 Viterbi 动态规划解码。项目输出 word_freq.txt 和 Bigram_freq.txt，"
        "满足选题中对一元词频和 Bigram 频度统计的要求。"
    )
    para(
        doc,
        "系统还提供了命令行转换、交互式 Demo、本地 Web 页面和 Windows 可执行文件。Web 页面能够展示最优结果、Top-K 候选、"
        "相对置信度和模型信息，使系统更适合课程答辩展示。连续拼音切分、专有名词增强和纠错学习进一步改善了输入体验和候选召回能力。"
    )

    doc.add_heading("5.2 不足之处", level=2)
    para(
        doc,
        "当前系统仍然存在一定不足。首先，Bigram 模型只考虑前一个词，无法充分利用更长距离上下文。其次，运行时模型经过剪枝后，"
        "仍可能遗漏部分低频词。再次，系统主要使用无声调拼音，面对同音词密集的输入时仍可能出现歧义。最后，纠错学习目前主要记录完整拼音串和结果，"
        "还没有形成更细粒度的用户词频更新机制。"
    )

    doc.add_heading("5.3 改进展望", level=2)
    para(
        doc,
        "后续可以从以下几个方面进行改进：第一，引入 Trigram 或神经语言模型，提高长距离上下文建模能力；第二，继续扩大训练语料规模，"
        "加入新闻、百科、口语对话等多领域文本，提高泛化能力；第三，支持声调、模糊音和拼写纠错，使输入更加灵活；"
        "第四，完善用户词典编辑和个性化学习机制，使用户反馈能够影响词级概率；第五，在网页端增加语料上传、重新训练、错误样例导出和准确率评估功能，"
        "使系统从演示型项目进一步扩展为可持续优化的输入法实验平台。"
    )


def references_and_appendix(doc):
    doc.add_heading("参考文献", level=1)
    refs = [
        "Lei Lei, Ning Zhao. The Alpha Modern Chinese Corpus. https://github.com/corpustalk/Alpha_Modern_Chinese_Corpus",
        "jieba 中文分词项目文档. https://github.com/fxsjy/jieba",
        "pypinyin 项目文档. https://github.com/mozillazg/python-pinyin",
        "Pallets Projects. Flask Documentation. https://flask.palletsprojects.com/",
        "Daniel Jurafsky, James H. Martin. Speech and Language Processing.",
        "Christopher D. Manning, Hinrich Schütze. Foundations of Statistical Natural Language Processing.",
    ]
    for ref in refs:
        p = doc.add_paragraph(style="List Number")
        p.add_run(ref)

    doc.add_heading("附录", level=1)
    doc.add_heading("附录 A：主要运行命令", level=2)
    commands = [
        "python scripts/prepare_amc_corpus.py --amc-dir external_corpora/AMC_mini_extracted/AMC_mini --output external_corpora/training/amc_mini_plus_demo.txt --demo-repeat 50",
        "python main.py train --corpus external_corpora/training/amc_mini_plus_demo.txt --model-dir model --user-dict data/user_dict.txt --max-model-words 80000 --min-model-bigram-freq 2",
        "python main.py convert \"yi zhi mei li de xiao hua\" --top-k 5",
        "python main.py convert \"meizhiyuanguolicheng\" --top-k 3",
        "python web_app.py",
        "python tests/run_demo_tests.py",
        "python -m unittest tests.test_pinyin_utils tests.test_converter_innovations tests.test_web_api",
    ]
    for cmd in commands:
        code_para(doc, cmd)

    doc.add_heading("附录 B：主要项目文件", level=2)
    add_table(
        doc,
        ["文件或目录", "说明"],
        [
            ("main.py", "命令行入口，支持 train、convert、demo"),
            ("web_app.py", "Flask Web 后端，提供转换和学习接口"),
            ("src/train_model.py", "训练模块，完成词频、Bigram 和模型保存"),
            ("src/converter.py", "转换模块，完成候选生成和 Viterbi 解码"),
            ("src/pinyin_utils.py", "拼音标准化、连续拼音切分和中文转拼音"),
            ("data/proper_nouns.txt", "专有名词增强词典"),
            ("data/learned_corrections.jsonl", "人工纠错学习记录"),
            ("templates/index.html、static/*", "网页界面、样式和前端交互"),
            ("model/word_freq.txt、Bigram_freq.txt、model.json", "训练得到的统计文件和运行时模型"),
        ],
        [2.55, 3.75],
    )


def main():
    doc = Document()
    style_document(doc)
    cover(doc)
    abstract(doc)
    chapter1(doc)
    doc.add_page_break()
    chapter2(doc)
    doc.add_page_break()
    chapter3(doc)
    doc.add_page_break()
    chapter4(doc)
    doc.add_page_break()
    chapter5(doc)
    references_and_appendix(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
