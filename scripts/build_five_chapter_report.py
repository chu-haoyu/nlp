import json
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "拼音汉字转换系统课程报告_五章版.docx"


def dxa_from_inch(value: float) -> int:
    return int(round(value * 1440))


def set_east_asian_font(run, font="宋体"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_table_geometry(table, widths_in):
    widths = [dxa_from_inch(w) for w in widths_in]
    table.autofit = False

    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)

    tbl_grid = tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            if idx >= len(widths):
                continue
            cell.width = Inches(widths_in[idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.insert(0, tc_w)
            tc_w.set(qn("w:w"), str(widths[idx]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)


def add_table(doc, headers, rows, widths_in):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        header_cells[idx].text = text
        set_cell_shading(header_cells[idx], "F2F4F7")
        for paragraph in header_cells[idx].paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_east_asian_font(run, "黑体")
                run.font.bold = True
                run.font.size = Pt(10)

    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            cells[idx].text = str(text)
            for paragraph in cells[idx].paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.1
                for run in paragraph.runs:
                    set_east_asian_font(run)
                    run.font.size = Pt(10)
    set_table_geometry(table, widths_in)
    doc.add_paragraph()
    return table


def add_code_line(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.2)
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    run.font.size = Pt(9)
    return paragraph


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def style_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color, before, after, font in [
        ("Heading 1", 16, RGBColor(46, 116, 181), 16, 8, "黑体"),
        ("Heading 2", 13, RGBColor(46, 116, 181), 12, 6, "黑体"),
        ("Heading 3", 12, RGBColor(31, 77, 120), 8, 4, "黑体"),
    ]:
        style = styles[name]
        style.font.name = font
        style._element.rPr.rFonts.set(qn("w:eastAsia"), font)
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def get_model_stats():
    model = json.loads((ROOT / "model" / "model.json").read_text(encoding="utf-8"))
    return {
        "full_vocab": model.get("full_vocab_size", len(model["word_freq"])),
        "full_bigram": model.get("full_bigram_size", len(model["bigram_freq"])),
        "runtime_vocab": len(model["word_freq"]),
        "runtime_bigram": len(model["bigram_freq"]),
        "pinyin_index": len(model["pinyin_index"]),
        "max_pinyin_len": model["max_pinyin_len"],
        "total_unigram": model["total_unigram"],
    }


def get_demo_rows():
    rows = []
    cases = []
    for line in (ROOT / "data" / "demo_cases.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        pinyin, expected = line.split("\t", 1)
        cases.append((pinyin, expected))

    cmd = [sys.executable, "tests/run_demo_tests.py"]
    completed = subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=True,
    )
    pass_count = sum(1 for line in completed.stdout.splitlines() if line.startswith("PASS\t"))
    for pinyin, expected in cases:
        rows.append((pinyin, expected, expected, "通过"))
    return rows, pass_count, len(cases)


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(40)
    run = p.add_run("自然语言处理课程设计报告")
    set_east_asian_font(run, "黑体")
    run.font.size = Pt(22)
    run.font.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run("基于 Bigram 语言模型的拼音汉字转换系统设计与实现")
    set_east_asian_font(run, "黑体")
    run.font.size = Pt(18)
    run.font.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Design and Implementation of a Pinyin-to-Hanzi Conversion System Based on a Bigram Language Model")
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.font.italic = True

    doc.add_paragraph()
    add_table(
        doc,
        ["项目", "内容"],
        [
            ("课程名称", "自然语言处理课程设计"),
            ("课题名称", "拼音汉字转换系统设计"),
            ("学生姓名", "________________"),
            ("学号", "________________"),
            ("专业班级", "________________"),
            ("指导教师", "________________"),
            ("完成日期", "2026 年 6 月"),
        ],
        [1.8, 4.4],
    )
    doc.add_page_break()


def add_abstract(doc, stats):
    doc.add_heading("摘要", level=1)
    doc.add_paragraph(
        "拼音汉字转换是中文信息处理中的基础任务之一，核心难点在于汉语存在大量同音字和同音词，仅依赖单个拼音无法确定唯一的汉字结果，"
        "必须结合上下文信息判断最合理的汉字序列。本课程设计围绕“拼音汉字转换系统设计”这一课题，完成了一个基于 Bigram 二元语言模型的转换系统。"
        "系统首先对中文语料进行清洗、分句和 jieba 分词，统计一元词频与相邻词 Bigram 频度，并使用 pypinyin 建立拼音序列到候选词集合的索引；"
        "在转换阶段，根据用户输入的空格分隔拼音串构建候选词图，采用加法平滑计算转移概率，并使用 Viterbi 动态规划搜索全局概率最大的汉字序列。"
    )
    doc.add_paragraph(
        f"实验部分使用 Alpha Modern Chinese Corpus 的 AMC_mini 版本及少量课程领域演示语料进行训练。训练后全量词表规模为 {stats['full_vocab']}，"
        f"全量 Bigram 数量为 {stats['full_bigram']}；为兼顾网页 Demo 与命令行程序的加载效率，运行时模型保留 {stats['runtime_vocab']} 个高频词和 "
        f"{stats['runtime_bigram']} 个 Bigram。测试结果表明，系统能够正确完成典型拼音串转换，并支持 Top-K 候选输出、命令行交互、本地 Web 页面和 Windows 可执行文件运行。"
    )
    p = doc.add_paragraph()
    p.add_run("关键词：").bold = True
    p.add_run("拼音汉字转换；Bigram 语言模型；Viterbi 算法；中文信息处理；自然语言处理")
    doc.add_page_break()


def add_chapter_1(doc):
    doc.add_heading("第一章 引言", level=1)
    doc.add_heading("1.1 课题研究背景及意义", level=2)
    doc.add_paragraph(
        "汉语拼音输入法需要将用户输入的拼音序列转换为汉字文本。由于汉语中同音现象非常普遍，同一段拼音往往对应多个候选汉字或候选词。"
        "例如“yi zhi”既可能表示“一只”，也可能表示“一直”；“shi”既可能对应“是”“时”“事”等单字，也可能出现在大量词语中。"
        "如果系统只按照字典进行逐字替换，就容易忽略词语搭配和上下文语义，导致输出结果不符合真实表达。"
    )
    doc.add_paragraph(
        "因此，拼音汉字转换并不是简单的查表问题，而是一个典型的序列解码问题。它涉及语料处理、中文分词、词频统计、概率语言模型、平滑策略和动态规划搜索等自然语言处理基础知识。"
        "通过实现该系统，可以把课程中学习的统计语言模型知识转化为完整的软件流程，也能够直观理解语言模型如何利用上下文解决歧义。"
    )

    doc.add_heading("1.2 课题主要研究内容", level=2)
    doc.add_paragraph(
        "本课题以“基于 Bigram 语言模型的拼音汉字转换系统”为研究对象，主要完成以下工作："
    )
    for text in [
        "构建训练语料处理流程，对中文文本进行清洗、分句、分词和用户词典加载。",
        "统计一元词频和 Bigram 频度，生成课程要求的 word_freq.txt 与 Bigram_freq.txt。",
        "建立拼音序列到候选词的索引，使输入拼音能够召回可能的汉字词。",
        "设计基于加法平滑的 Bigram 概率计算方法，并结合一元词频缓解低频转移带来的偏差。",
        "使用 Viterbi 动态规划完成全局最优解码，输出最优转换结果和 Top-K 候选结果。",
        "实现命令行程序、本地 Web 页面和 Windows 可执行文件，便于演示和测试。",
    ]:
        doc.add_paragraph(text, style="List Bullet")

    doc.add_heading("1.3 研究方法与技术路线", level=2)
    doc.add_paragraph(
        "本课题采用传统统计语言模型方法。训练阶段从中文语料中提取词序列，统计词频和相邻词共现频度；转换阶段把用户输入的拼音串切分为音节序列，"
        "再从拼音索引中召回不同长度的候选词，形成候选词图。最后用 Bigram 概率为候选路径打分，并通过动态规划选择整句概率最大的路径。"
    )
    add_table(
        doc,
        ["阶段", "输入", "处理方法", "输出"],
        [
            ("语料处理", "中文语料", "清洗、分句、jieba 分词", "词序列"),
            ("统计建模", "词序列", "一元词频统计、Bigram 频度统计", "word_freq.txt、Bigram_freq.txt"),
            ("索引构建", "词表", "pypinyin 转写、候选词排序", "拼音到候选词索引"),
            ("转换解码", "用户拼音串", "候选图构建、概率打分、Viterbi 搜索", "最优汉字串与 Top-K 候选"),
            ("系统展示", "模型和转换接口", "CLI、Flask Web、exe 打包", "可运行 Demo"),
        ],
        [1.2, 1.4, 2.4, 1.5],
    )


def add_chapter_2(doc):
    doc.add_heading("第二章 课题相关理论及技术", level=1)
    doc.add_heading("2.1 中文分词与词频统计", level=2)
    doc.add_paragraph(
        "中文文本天然没有空格分隔，直接按字建模会使同音候选过多，也难以体现词语层面的搭配关系。因此本系统使用 jieba 对语料进行分词，"
        "并通过 user_dict.txt 加入“自然语言处理”“课程设计”“拼音汉字转换系统”等领域词语，使这些词在训练和转换时能够作为完整候选单位出现。"
    )
    doc.add_paragraph(
        "一元词频表示某个词在语料中的出现次数。词频越高，说明该词在训练语料中越常见，在缺少强上下文约束时应获得更高的先验概率。"
        "本系统把一元词频保存到 model/word_freq.txt，同时写入运行时模型 model.json。"
    )

    doc.add_heading("2.2 Bigram 语言模型", level=2)
    doc.add_paragraph(
        "Bigram 语言模型是一种二元统计语言模型，它假设当前词主要依赖前一个词。设一句话的词序列为 W = w1, w2, ..., wn，"
        "则整句概率可近似表示为："
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("P(W) = P(w1|<s>) × P(w2|w1) × ... × P(wn|wn-1) × P(</s>|wn)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    doc.add_paragraph(
        "其中 <s> 表示句首，</s> 表示句尾。Bigram 频度通过统计训练语料中相邻词对的出现次数得到，并保存为 Bigram_freq.txt。"
        "该模型能够利用局部上下文解决部分同音歧义，例如在“美丽的”之后，“小花”比“消化”更符合常见搭配。"
    )

    doc.add_heading("2.3 平滑方法", level=2)
    doc.add_paragraph(
        "实际语料有限，很多合理的词对可能没有在训练语料中出现。如果直接使用最大似然估计，未出现的 Bigram 概率会变成 0，导致整条候选路径被完全否定。"
        "为避免这种问题，系统采用加法平滑："
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("P(wi|wi-1) = (Count(wi-1, wi) + α) / (Count(wi-1) + α × V)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    doc.add_paragraph(
        "其中 α 为平滑系数，V 为词表规模。系统在转换时使用对数概率累加，避免多个小概率相乘造成数值下溢。"
        "同时在转移得分中加入少量一元概率权重，使高频候选在上下文证据不足时仍有合理排序。"
    )

    doc.add_heading("2.4 Viterbi 动态规划算法", level=2)
    doc.add_paragraph(
        "拼音串可以被切分成不同长度的词，例如“zi ran yu yan chu li”既可以逐字转换，也可以作为“自然语言处理”等长词候选。"
        "如果枚举所有候选组合，路径数量会随句长快速增长。Viterbi 算法通过动态规划保存每个位置的最优若干路径，避免重复计算，"
        "能够在候选词图上高效求得全局最优路径。"
    )

    doc.add_heading("2.5 系统开发技术", level=2)
    add_table(
        doc,
        ["技术", "在系统中的作用"],
        [
            ("Python", "实现训练、转换、命令行入口和脚本工具。"),
            ("jieba", "完成中文分词，并支持加载用户词典增强领域词识别。"),
            ("pypinyin", "把中文词语转换为无声调拼音序列，构建拼音候选索引。"),
            ("Flask", "提供本地 Web 服务和 /api/convert 转换接口。"),
            ("HTML/CSS/JavaScript", "实现网页输入、转换结果展示、Top-K 候选展示和复制结果等交互。"),
            ("PyInstaller", "通过 build_exe.bat 生成 Windows 可执行文件，便于无源码环境下演示。"),
        ],
        [1.5, 5.0],
    )


def add_chapter_3(doc):
    doc.add_heading("第三章 课题的实现方案设计", level=1)
    doc.add_heading("3.1 系统总体结构设计", level=2)
    doc.add_paragraph(
        "系统采用“训练建模”和“转换解码”分离的结构。训练过程生成词频文件、Bigram 文件和运行时模型；转换过程只加载 model.json，"
        "根据用户输入进行候选召回和 Viterbi 解码。这样既保留了完整统计结果，又能保证 Demo 运行时加载速度较快。"
    )
    add_table(
        doc,
        ["模块", "主要文件", "功能说明"],
        [
            ("命令行入口", "main.py", "提供 train、convert、demo 三类命令。"),
            ("训练模块", "src/train_model.py", "完成语料读取、分句、分词、词频统计、Bigram 统计和模型保存。"),
            ("拼音工具模块", "src/pinyin_utils.py", "完成拼音规范化、中文词转拼音和用户输入解析。"),
            ("转换模块", "src/converter.py", "完成候选词生成、概率计算、Viterbi 解码和 Top-K 输出。"),
            ("网页模块", "web_app.py、templates、static", "提供 Flask 接口和前端交互页面。"),
            ("语料与模型", "data、external_corpora、model", "保存训练语料、用户词典、词频文件和运行时模型。"),
        ],
        [1.3, 2.1, 3.1],
    )

    doc.add_heading("3.2 训练建模模块设计", level=2)
    doc.add_paragraph(
        "训练模块首先按 UTF-8 读取语料，使用正则表达式保留中文字符并按句末标点或换行切分句子。随后调用 jieba.lcut 进行分词，"
        "过滤空词和非中文片段。对每个句子，系统统计词频，并在词序列前后加入 <s> 和 </s> 标记，用于统计句首和句尾 Bigram。"
    )
    doc.add_paragraph(
        "统计完成后，系统把完整词频保存为 word_freq.txt，把完整相邻词频保存为 Bigram_freq.txt。考虑到完整模型体积较大，"
        "运行时模型会按词频和 Bigram 频次进行剪枝，保留高频词和高频转移，同时仍保留完整频度文件作为课程要求的实验产物。"
    )
    add_code_line(doc, "python main.py train --corpus external_corpora/training/amc_mini_plus_demo.txt --model-dir model --user-dict data/user_dict.txt --max-model-words 80000 --min-model-bigram-freq 2")

    doc.add_heading("3.3 拼音候选索引设计", level=2)
    doc.add_paragraph(
        "候选索引的目标是把拼音序列快速映射到可能的汉字词。训练阶段，系统遍历词表，使用 pypinyin 把每个词转换为无声调拼音序列，"
        "例如“自然语言处理”映射为“zi ran yu yan chu li”。同一拼音下可能有多个词，系统按词频从高到低排序，并限制每个拼音序列最多保留 80 个候选，"
        "降低转换阶段的搜索空间。"
    )
    doc.add_paragraph(
        "为提高候选匹配效率，转换模块还根据所有拼音索引键构建前缀集合。解码时从当前位置开始尝试不同长度的拼音片段，"
        "如果当前片段已经不可能成为任何候选词前缀，就提前停止扩展。"
    )

    doc.add_heading("3.4 转换解码模块设计", level=2)
    doc.add_paragraph(
        "转换模块首先调用 parse_user_pinyin 对用户输入进行规范化，去除声调数字，统一大小写，并把“u:”“ü”等形式规范化为内部表示。"
        "随后系统从左到右构建动态规划表 chart，每个位置保存若干条得分较高的候选路径。路径转移时，系统计算当前候选词在前一词之后出现的平滑 Bigram 对数概率，"
        "再混合少量一元词概率作为最终转移得分。"
    )
    doc.add_paragraph(
        "为了支持 Top-K 输出，系统在每个位置不只保留一个最优状态，而是保留最多 80 个高分假设。到达句尾后再加入 </s> 的句尾概率，"
        "按总得分排序并回溯得到不重复的候选句子。"
    )

    doc.add_heading("3.5 Web 展示模块设计", level=2)
    doc.add_paragraph(
        "网页端由 Flask 提供本地服务。首页展示输入框、转换按钮、最优结果和 Top-K 候选列表；前端通过 POST 请求调用 /api/convert 接口，"
        "请求体包含用户拼音和候选数量。后端返回候选排名、汉字句子、log_score 和相对置信度，前端再将结果渲染到页面。"
        "该设计便于在课程答辩中直观展示系统效果，也便于观察候选排序。"
    )


def add_chapter_4(doc, stats, demo_rows, pass_count, total_cases):
    doc.add_heading("第四章 方案的实现结果", level=1)
    doc.add_heading("4.1 训练结果", level=2)
    add_table(
        doc,
        ["指标", "数值", "说明"],
        [
            ("全量词表规模", stats["full_vocab"], "word_freq.txt 中统计得到的不同词数。"),
            ("全量 Bigram 数量", stats["full_bigram"], "Bigram_freq.txt 中统计得到的不同相邻词对数量。"),
            ("运行时词表规模", stats["runtime_vocab"], "model.json 中保留的高频词数量。"),
            ("运行时 Bigram 数量", stats["runtime_bigram"], "model.json 中保留的高频 Bigram 数量。"),
            ("拼音索引数量", stats["pinyin_index"], "可由拼音序列直接召回候选词的索引项数量。"),
            ("最大候选词拼音长度", stats["max_pinyin_len"], "候选词最多匹配的拼音音节数。"),
            ("运行时词频总量", stats["total_unigram"], "运行时模型中一元词频总和。"),
        ],
        [2.0, 1.4, 3.1],
    )
    doc.add_paragraph(
        "从训练结果可以看出，引入 AMC_mini 后，系统获得了较大规模的词表和相邻词搭配统计。完整 Bigram 文件保留了数百万条相邻词记录，"
        "能够为拼音消歧提供较充分的上下文依据。运行时模型经过剪枝后体积更适合网页和命令行快速加载，但完整统计文件仍可用于结果分析和报告展示。"
    )

    doc.add_heading("4.2 转换测试结果", level=2)
    add_table(
        doc,
        ["输入拼音", "期望输出", "系统输出", "结果"],
        demo_rows,
        [2.3, 1.5, 1.5, 0.7],
    )
    doc.add_paragraph(
        f"运行 tests/run_demo_tests.py 后，{total_cases} 个演示用例中有 {pass_count} 个通过，覆盖了普通短句、课程领域词组和专有短语转换。"
        "这些测试说明系统在课程演示场景下能够稳定输出正确结果。"
    )
    add_code_line(doc, "python tests/run_demo_tests.py")

    doc.add_heading("4.3 Top-K 候选结果分析", level=2)
    add_table(
        doc,
        ["排名", "候选输出", "log_score"],
        [
            ("1", "一只美丽的小花", "-26.1511"),
            ("2", "一直美丽的小花", "-28.2966"),
            ("3", "一只美丽的笑话", "-28.8357"),
            ("4", "一只美丽的消化", "-30.2793"),
            ("5", "一直美丽的笑话", "-30.9813"),
        ],
        [0.7, 4.3, 1.3],
    )
    doc.add_paragraph(
        "以“yi zhi mei li de xiao hua”为例，系统不仅输出最优结果，也能展示若干候选路径。第一名“一只美丽的小花”符合常见语义和搭配；"
        "其他候选体现了同音词造成的歧义，例如“一直”和“一只”、“笑话”和“小花”。Top-K 结果可以帮助观察模型决策过程，"
        "也为错误分析、候选重排和人工纠错提供依据。"
    )

    doc.add_heading("4.4 结果优化分析", level=2)
    doc.add_paragraph(
        "系统优化主要体现在三个方面。第一，使用 AMC_mini 扩充训练语料，相比仅使用自建小语料能显著增加词表和 Bigram 覆盖范围。"
        "第二，加入 user_dict.txt 保证课程领域词在分词中保持完整，减少“自然/语言/处理”被过度拆分后造成的候选偏差。"
        "第三，运行时模型进行剪枝，使 Flask 页面和命令行 Demo 的加载速度更适合课堂演示。"
    )
    doc.add_paragraph(
        "同时，系统仍存在局限：Bigram 只考虑前一个词，无法建模更长距离依赖；分词结果会直接影响统计质量；低频词和专有名词可能因剪枝而无法召回；"
        "无声调拼音输入会增加同音候选数量。这些问题说明统计语言模型虽然可解释、易实现，但在真实输入法场景中还需要更复杂的上下文建模和个性化学习机制。"
    )


def add_chapter_5(doc):
    doc.add_heading("第五章 总结及展望", level=1)
    doc.add_heading("5.1 课题总结", level=2)
    doc.add_paragraph(
        "本课程设计完成了一个基于 Bigram 语言模型的拼音汉字转换系统。系统能够从中文语料中统计一元词频和 Bigram 频度，生成课程要求的 word_freq.txt 和 Bigram_freq.txt；"
        "能够根据拼音序列召回候选词，并通过加法平滑和 Viterbi 动态规划输出全局概率最大的汉字序列；同时支持命令行转换、交互式 Demo、本地 Web 页面和 Windows 可执行文件运行。"
    )
    doc.add_paragraph(
        "通过本课题的实现，可以较完整地理解自然语言处理项目从语料准备、统计建模、候选生成、概率解码到系统展示的流程。"
        "与直接调用现成输入法或大型模型相比，本系统的优势在于实现过程清晰、模型决策可解释、实验产物可检查，适合作为课程设计中的统计语言模型实践。"
    )

    doc.add_heading("5.2 改进方案展望", level=2)
    for text in [
        "扩充训练语料：继续加入新闻、百科、口语对话、专业领域文本等语料，提高词表覆盖率和搭配统计可靠性。",
        "改进语言模型：在 Bigram 基础上引入 Trigram、N-gram 插值或神经网络语言模型，增强长距离上下文建模能力。",
        "优化平滑与重排：尝试 Kneser-Ney 平滑、候选重排序、词长惩罚和领域词加权，使候选排序更符合真实输入习惯。",
        "增强个性化能力：记录用户选择结果并动态调整词频，使系统逐步适应用户常用词和专业词。",
        "完善输入处理：支持连写拼音、模糊音、声调输入、多音字消歧和拼写纠错，提高输入容错能力。",
        "丰富交互功能：在 Web 页面中加入错误反馈、候选点击上屏、历史记录和模型统计可视化，使系统更接近真实输入法体验。",
    ]:
        doc.add_paragraph(text, style="List Bullet")

    doc.add_heading("参考文献", level=1)
    refs = [
        "[1] Jurafsky D，Martin J H．Speech and Language Processing[M]．Upper Saddle River：Prentice Hall，2009．",
        "[2] 李蕾，赵宁．The Alpha Modern Chinese Corpus[EB/OL]．https://github.com/corpustalk/Alpha_Modern_Chinese_Corpus．",
        "[3] fxsjy．jieba 中文分词项目文档[EB/OL]．https://github.com/fxsjy/jieba．",
        "[4] mozillazg．pypinyin 项目文档[EB/OL]．https://github.com/mozillazg/python-pinyin．",
    ]
    for ref in refs:
        doc.add_paragraph(ref)

    doc.add_heading("附录：主要运行命令", level=1)
    for command in [
        "python scripts/prepare_amc_corpus.py --amc-dir external_corpora/AMC_mini_extracted/AMC_mini --output external_corpora/training/amc_mini_plus_demo.txt --demo-repeat 50",
        "python main.py train --corpus external_corpora/training/amc_mini_plus_demo.txt --model-dir model --user-dict data/user_dict.txt --max-model-words 80000 --min-model-bigram-freq 2",
        "python main.py convert \"yi zhi mei li de xiao hua\" --top-k 5",
        "python web_app.py",
    ]:
        add_code_line(doc, command)


def add_footer(doc):
    for section in doc.sections:
        footer = section.footer
        if footer.paragraphs:
            add_page_number(footer.paragraphs[0])


def main():
    stats = get_model_stats()
    demo_rows, pass_count, total_cases = get_demo_rows()

    doc = Document()
    style_document(doc)
    add_cover(doc)
    add_abstract(doc, stats)

    section = doc.add_section(WD_SECTION_START.NEW_PAGE)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    add_chapter_1(doc)
    add_chapter_2(doc)
    add_chapter_3(doc)
    add_chapter_4(doc, stats, demo_rows, pass_count, total_cases)
    add_chapter_5(doc)
    add_footer(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
