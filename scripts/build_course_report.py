from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "基于Bigram语言模型的拼音汉字转换系统课程设计报告.docx"


FULL_VOCAB = "319053"
FULL_BIGRAM = "4107961"
RUNTIME_VOCAB = "80000"
RUNTIME_BIGRAM = "855562"
PINYIN_INDEX = "59074"
MAX_PINYIN_LEN = "8"
TRAIN_LINES = "404450"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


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


def set_table_width(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            if idx < len(row.cells):
                row.cells[idx].width = Inches(width)
                row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = text
        for p in hdr[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
    for row_data in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row_data):
            cells[i].text = str(text)
            for p in cells[i].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    run.font.size = Pt(10)
    set_table_width(table, widths)
    doc.add_paragraph()
    return table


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


def set_east_asian_font(run, font="宋体"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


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
    normal.paragraph_format.line_spacing = 1.15

    for name, size, color in [
        ("Heading 1", 16, RGBColor(46, 116, 181)),
        ("Heading 2", 13, RGBColor(46, 116, 181)),
        ("Heading 3", 12, RGBColor(31, 77, 120)),
    ]:
        style = styles[name]
        style.font.name = "黑体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(42)
    run = p.add_run("自然语言处理课程设计论文报告")
    set_east_asian_font(run, "黑体")
    run.font.size = Pt(22)
    run.font.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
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
    rows = [
        ("课程名称", "自然语言处理课程设计"),
        ("选题名称", "拼音汉字转换系统设计"),
        ("学生姓名", "________________"),
        ("学号", "________________"),
        ("专业班级", "________________"),
        ("指导教师", "________________"),
        ("完成日期", "2026 年 6 月"),
    ]
    table = add_table(doc, ["项目", "内容"], rows, [1.8, 4.4])
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    run = p.add_run("说明：姓名、学号、班级和教师信息请按实际情况填写。")
    set_east_asian_font(run)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(85, 85, 85)
    doc.add_page_break()


def add_abstract(doc):
    doc.add_heading("摘  要", level=1)
    doc.add_paragraph(
        "拼音汉字转换是中文信息处理中的基础任务之一，其核心难点在于同音字、同音词数量多，"
        "仅依靠单个拼音无法确定唯一汉字，需要利用上下文信息选择最合理的汉字序列。"
        "本课程设计实现了一个基于 Bigram 二元语言模型的拼音汉字转换系统。系统首先对中文语料进行清洗和分词，"
        "统计一元词频与相邻词 Bigram 频度，并建立拼音序列到候选词的索引；在转换阶段，系统根据输入拼音串构建候选词图，"
        "采用加法平滑计算转移概率，并使用 Viterbi 动态规划算法寻找全局概率最大的汉字序列。"
    )
    doc.add_paragraph(
        "实验使用 Alpha Modern Chinese Corpus 的 AMC_mini 版本作为主要训练语料，并合入少量课程领域演示语料。"
        "训练后全量词表规模为 319053，Bigram 数量为 4107961；为了保证网页 Demo 和命令行程序的加载效率，"
        "运行时模型保留 80000 个高频词和 855562 个高频 Bigram。测试结果表明，系统能够正确完成课程要求中的典型拼音串转换，"
        "并支持 Top-K 候选输出和网页交互展示。"
    )
    doc.add_paragraph(
        "在基础 Bigram + Viterbi 框架之上，系统进一步增加了三项实用增强：一是支持无空格连续拼音自动切分，"
        "使输入形式更接近真实拼音输入法；二是引入专有名词词典增强机制，提高品牌名、机构名和课程术语等低频词的召回能力；"
        "三是在网页端加入人工纠错学习功能，把用户确认的正确结果保存为高优先级候选，提升系统的可扩展性和个性化能力。"
    )
    p = doc.add_paragraph()
    p.add_run("关键词：").bold = True
    p.add_run("拼音汉字转换；Bigram 语言模型；Viterbi 算法；连续拼音切分；纠错学习")
    doc.add_page_break()


def add_body(doc):
    doc.add_heading("1 绪论", level=1)
    doc.add_heading("1.1 研究背景", level=2)
    doc.add_paragraph(
        "汉语拼音输入法需要将用户输入的拼音序列转换为汉字文本。由于汉语中存在大量同音字和同音词，"
        "例如“yi zhi”既可能对应“一只”，也可能对应“一直”，系统必须结合前后词搭配关系判断最可能的输出。"
        "因此，拼音汉字转换不仅是字典查询问题，更是一个需要语言模型参与的序列解码问题。"
    )
    doc.add_paragraph(
        "本设计选取传统统计语言模型路线，主要原因是其原理清晰、实现可解释、实验结果便于量化展示，"
        "非常适合作为自然语言处理课程设计项目。与直接调用现成输入法或大型模型相比，Bigram 模型能够完整体现"
        "语料预处理、分词、频度统计、概率建模、平滑和动态规划解码等 NLP 基础流程。"
    )

    doc.add_heading("1.2 设计目标", level=2)
    add_table(
        doc,
        ["目标", "具体要求", "实现情况"],
        [
            ("一元词频统计", "输出词与频数对照文件 word_freq.txt", "已实现，文件约 3.7 MB"),
            ("Bigram 频度统计", "输出相邻词二元组与频数文件 Bigram_freq.txt", "已实现，文件约 69 MB"),
            ("拼音汉字转换", "输入空格分隔拼音串，输出最可能汉字串", "已实现命令行和网页 Demo"),
            ("连续拼音输入", "支持 meizhiyuanguolicheng 等无空格输入", "已实现动态规划音节切分"),
            ("专名增强", "提高品牌名、机构名、课程术语转换能力", "已实现 proper_nouns.txt 候选增强"),
            ("纠错学习", "用户可提交正确结果并影响后续转换", "已实现网页端人工纠错学习"),
            ("结果展示", "支持 Demo 展示和可执行程序运行", "已实现命令行、Web 页面和 Windows exe"),
        ],
        [1.5, 2.8, 2.0],
    )

    doc.add_heading("2 语料来源与预处理", level=1)
    doc.add_heading("2.1 训练语料来源", level=2)
    doc.add_paragraph(
        "本实验主要采用 Alpha Modern Chinese Corpus 的 AMC_mini 版本作为训练语料。该语料库由现代汉语句子组成，"
        "包含非虚构文本、小说、学术文章和对话四类文本，每类约 10 万句，总计约 40 万句。"
        "该语料库说明中明确指出其适用于研究和教育目的，本课程设计属于教学实验用途。"
    )
    doc.add_page_break()
    add_table(
        doc,
        ["语料文件", "文本类型", "句子规模", "项目中文件大小"],
        [
            ("AMC_nonfictions_100K.txt", "非虚构文本", "约 100000 句", "约 21.2 MB"),
            ("AMC_fictions_100K.txt", "小说文本", "约 100000 句", "约 12.2 MB"),
            ("AMC_scientific_articles_100K.txt", "学术文章", "约 100000 句", "约 17.8 MB"),
            ("AMC_conversations_100K.txt", "对话文本", "约 100000 句", "约 4.5 MB"),
            ("data/corpus.txt", "课程演示领域语料", "重复合入 50 次", "用于增强演示稳定性"),
        ],
        [2.3, 1.4, 1.4, 1.4],
    )
    doc.add_paragraph(
        "最终合并训练文件为 external_corpora/training/amc_mini_plus_demo.txt，行数为 404450，"
        "文件大小约 56.5 MB。合入少量课程领域语料并重复 50 次，是为了保证“自然语言处理”“课程设计”等课程相关词组"
        "在分词、候选生成和解码阶段具有足够权重。"
    )

    doc.add_heading("2.2 预处理方法", level=2)
    add_table(
        doc,
        ["步骤", "处理内容", "目的"],
        [
            ("文本读取", "按 UTF-8 读取 AMC_mini 四类文本和课程演示语料", "获得统一训练输入"),
            ("句子切分", "按中文句末标点、换行等边界划分句子", "避免跨句统计不合理 Bigram"),
            ("中文过滤", "保留中文字符序列，过滤非中文符号", "减少噪声对词频统计的影响"),
            ("中文分词", "使用 jieba 分词，并加载 user_dict.txt 用户词典", "保证领域词被作为完整词处理"),
            ("拼音索引", "使用 pypinyin 将词转换为无声调拼音序列", "建立拼音到候选词的映射"),
            ("输入标准化", "去除声调数字，兼容空格、逗号、分号和连续拼音", "提高用户输入容错性"),
        ],
        [1.1, 3.2, 2.0],
    )

    doc.add_heading("3 模型与算法设计", level=1)
    doc.add_heading("3.1 Bigram 语言模型", level=2)
    doc.add_paragraph(
        "设候选汉字词序列为 W = w1, w2, ..., wn。Bigram 模型假设当前词主要依赖前一个词，"
        "因此整句概率可以近似表示为："
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("P(W) = P(w1|<s>) × P(w2|w1) × ... × P(wn|w(n-1)) × P(</s>|wn)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    doc.add_paragraph(
        "其中 <s> 表示句首，</s> 表示句尾。Bigram 概率由训练语料中的相邻词频度估计。"
        "为了避免未出现过的二元词组概率为 0，系统采用加法平滑："
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("P(wi|wi-1) = (Count(wi-1, wi) + α) / (Count(wi-1) + α × V)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)

    doc.add_heading("3.2 候选词生成", level=2)
    doc.add_paragraph(
        "训练阶段系统为每个词生成拼音序列，并建立 pinyin_index。例如词语“自然语言处理”对应拼音序列"
        "“zi ran yu yan chu li”。转换时，系统从输入拼音当前位置开始，尝试匹配不同长度的拼音片段，"
        "找出所有可能候选词，由此形成一个候选词图。"
    )

    doc.add_heading("3.3 Viterbi 动态规划解码", level=2)
    doc.add_paragraph(
        "直接枚举所有候选词组合会产生指数级复杂度。系统使用 Viterbi 动态规划算法，在每个拼音位置保存若干条得分最高的路径，"
        "并记录前驱节点。到达句尾后，再根据回溯指针恢复概率最大的汉字序列。该方法相比局部贪心选择更可靠，"
        "能够在全句范围内寻找整体概率最优结果。"
    )
    add_table(
        doc,
        ["阶段", "输入", "输出"],
        [
            ("训练统计", "中文句子语料", "word_freq.txt、Bigram_freq.txt"),
            ("索引构建", "词表与 pypinyin 转写结果", "拼音序列到候选词列表"),
            ("候选生成", "用户输入的拼音串", "候选词图"),
            ("动态规划", "候选词图和 Bigram 概率", "最优汉字序列及 Top-K 候选"),
        ],
        [1.3, 2.4, 2.6],
    )

    doc.add_heading("3.4 连续拼音切分与候选增强", level=2)
    doc.add_paragraph(
        "原始版本要求用户输入以空格分隔的拼音，例如“mei zhi yuan guo li cheng”。为了更接近真实输入法使用习惯，"
        "新版系统在 src/pinyin_utils.py 中维护合法拼音音节表，并使用动态规划算法把连续字符串切分为合法音节序列。"
        "例如输入“meizhiyuanguolicheng”后，系统会优先切分为“mei / zhi / yuan / guo / li / cheng”，"
        "再进入候选词召回和 Viterbi 解码流程。该设计提高了系统易用性，也体现了输入预处理在 NLP 系统中的重要作用。"
    )
    doc.add_paragraph(
        "仅依靠通用语料训练出的 Bigram 模型时，品牌名、机构名、景点名等专有名词往往频率较低，容易被拆解为常见词组合。"
        "因此系统新增 data/proper_nouns.txt，文件中保存“词语、拼音、加权分、类别”四类信息。"
        "解码时这些专有名词会作为额外候选加入候选图，并在转移得分中获得 boost 加权。例如“美汁源果粒橙”"
        "可以作为完整候选参与解码，从而避免被误拆为“没志愿过历程”等不自然结果。"
    )
    doc.add_paragraph(
        "系统还实现了用户纠错学习机制。用户在网页端输入拼音后，如果发现系统输出不符合预期，可以填写正确汉字结果并点击“学习”。"
        "后端 /api/learn 接口会调用 converter.learn_correction，将拼音和正确结果写入 data/learned_corrections.jsonl。"
        "再次遇到相同拼音时，学习结果会作为高优先级候选加入解码过程。该机制不改变原有 Bigram 模型文件，"
        "而是在运行时对候选集合进行增量扩展，便于演示个性化输入法的基本思想。"
    )

    doc.add_heading("4 系统实现", level=1)
    doc.add_heading("4.1 项目结构", level=2)
    add_table(
        doc,
        ["文件或目录", "作用"],
        [
            ("main.py", "命令行入口，支持 train、convert、demo 三类命令"),
            ("web_app.py", "Flask 网页后端，提供首页、/api/convert 和 /api/learn 接口"),
            ("src/train_model.py", "语料读取、分词、词频统计、Bigram 统计和模型保存"),
            ("src/converter.py", "候选生成、专名增强、纠错学习、Bigram 概率计算和 Viterbi 解码"),
            ("src/pinyin_utils.py", "拼音标准化、连续拼音切分和中文词转拼音工具"),
            ("scripts/*", "合并 AMC_mini 语料、导入专名词典并生成课程报告"),
            ("data/proper_nouns.txt、data/learned_corrections.jsonl", "专有名词增强词典与网页端纠错学习记录"),
            ("templates/index.html、static/*", "网页界面与前端交互逻辑"),
            ("tests/*", "连续拼音、候选增强和 Web API 的单元测试"),
            ("model/*", "训练生成的词频文件、Bigram 文件和运行时模型"),
        ],
        [2.4, 4.0],
    )

    doc.add_heading("4.2 网页交互设计", level=2)
    doc.add_paragraph(
        "系统提供一个本地 Web 页面，用户在输入框中输入空格分隔的拼音串，点击“转换”按钮后，"
        "前端通过 POST 请求调用 /api/convert 接口。后端返回最优汉字结果、Top-K 候选、log_score 和相对置信度，"
        "前端再将结果渲染到页面。网页同时展示模型方法、训练产物和模型规模，便于课程答辩时说明系统内部原理。"
    )
    doc.add_paragraph(
        "新版网页进一步增加“人工纠错学习”区域。用户可以直接填写正确结果，也可以在候选列表中点击“学习”按钮。"
        "前端 static/app.js 会把当前拼音和正确汉字通过 JSON 提交到 /api/learn；后端校验输入后写入学习文件，"
        "并立即刷新转换结果。该功能使系统从一次性静态模型扩展为可持续改进的交互系统。"
    )
    add_table(
        doc,
        ["接口", "方法", "输入字段", "功能"],
        [
            ("/", "GET", "无", "返回网页首页"),
            ("/api/convert", "POST", "pinyin、top_k", "输出最优结果和 Top-K 候选"),
            ("/api/learn", "POST", "pinyin、sentence", "保存人工纠错结果并更新运行时候选"),
        ],
        [1.2, 0.9, 1.8, 2.4],
    )

    doc.add_heading("5 实验结果与分析", level=1)
    doc.add_heading("5.1 训练结果", level=2)
    add_table(
        doc,
        ["指标", "数值", "说明"],
        [
            ("训练文件行数", TRAIN_LINES, "AMC_mini 四类文本加课程演示语料"),
            ("全量词表规模", FULL_VOCAB, "word_freq.txt 中统计得到的不同词数量"),
            ("全量 Bigram 数量", FULL_BIGRAM, "Bigram_freq.txt 中统计得到的不同相邻词对数量"),
            ("运行时词表规模", RUNTIME_VOCAB, "为提高 Demo 加载速度保留的高频词数量"),
            ("运行时 Bigram 数量", RUNTIME_BIGRAM, "运行时模型保留的高频 Bigram 数量"),
            ("拼音索引数量", PINYIN_INDEX, "可由拼音直接召回候选词的索引项数量"),
            ("最大候选词拼音长度", MAX_PINYIN_LEN, "候选词最长拼音片段长度"),
        ],
        [2.1, 1.5, 2.8],
    )
    doc.add_paragraph(
        "从结果可以看出，使用 AMC_mini 后，模型规模明显大于最初自建小语料版本。"
        "完整 Bigram 统计文件保留了 4107961 个相邻词对，能够为拼音消歧提供更充分的上下文信息。"
        "考虑到课程 Demo 的运行效率，系统将运行时模型剪枝到 80000 个高频词和 855562 个 Bigram，"
        "同时仍保留完整 word_freq.txt 和 Bigram_freq.txt 作为实验统计结果。"
    )

    doc.add_page_break()
    doc.add_heading("5.2 转换样例测试", level=2)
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
        [2.2, 1.5, 1.5, 0.8],
    )
    doc.add_paragraph(
        "上述测试样例均来自 data/demo_cases.txt，运行 tests/run_demo_tests.py 后 6 个样例全部通过。"
        "这说明系统在课程设计要求的典型输入上能够稳定输出正确结果。"
    )

    doc.add_heading("5.3 Top-K 候选分析", level=2)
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
        [0.8, 3.5, 1.5],
    )
    doc.add_paragraph(
        "以“yi zhi mei li de xiao hua”为例，系统能够输出多个候选结果。排名第一的“一只美丽的小花”最符合语义和搭配习惯；"
        "“一直美丽的小花”虽然局部词频可能较高，但整体搭配概率低于第一名；“笑话”“消化”等候选体现了同音词歧义。"
        "Top-K 输出便于观察模型决策过程，也便于后续进行错误分析和人工修正。"
    )

    doc.add_page_break()
    doc.add_heading("5.4 新增功能测试", level=2)
    add_table(
        doc,
        ["测试内容", "测试输入", "预期结果", "验证方式"],
        [
            ("连续拼音切分", "meizhiyuanguolicheng", "切分为 mei zhi yuan guo li cheng", "tests/test_pinyin_utils.py"),
            ("专有名词增强", "meizhiyuanguolicheng", "优先输出美汁源果粒橙", "tests/test_converter_innovations.py"),
            ("纠错学习", "学习：mei zhi yuan guo li cheng -> 美汁源果粒橙", "下次转换优先输出学习结果", "tests/test_converter_innovations.py"),
            ("Web 学习接口", "POST /api/learn", "返回 ok=True 并记录学习内容", "tests/test_web_api.py"),
        ],
        [1.35, 2.0, 2.0, 1.45],
    )
    doc.add_paragraph(
        "这些测试说明，新增功能不是单纯的界面展示，而是已经接入转换链路。连续拼音切分解决输入形式限制；"
        "专有名词增强解决低频专名召回不足；纠错学习使系统能够吸收用户反馈。三者共同提升了项目的实用性和答辩展示效果。"
    )

    doc.add_heading("5.5 误差来源与局限性", level=2)
    doc.add_paragraph(
        "本系统仍存在一定局限。第一，Bigram 模型只考虑前一个词，长距离上下文建模能力有限；第二，jieba 分词结果会直接影响词频与 Bigram 统计；"
        "第三，运行时模型为了效率进行了剪枝，仍可能存在部分低频词召回不足的问题；第四，连续拼音切分主要依赖合法音节表，"
        "遇到多种合法切分时仍可能需要上下文进一步消歧；第五，人工纠错学习目前只按完整拼音串记忆，没有进一步学习用户的长期词频偏好。"
        "这些问题也是统计语言模型输入法在真实场景中需要进一步优化的方向。"
    )

    doc.add_heading("6 总结与展望", level=1)
    doc.add_paragraph(
        "本课程设计完成了一个基于 Bigram 语言模型的拼音汉字转换系统。系统能够从中文语料中统计一元词频和 Bigram 频度，"
        "生成课程要求的 word_freq.txt 与 Bigram_freq.txt 文件；能够根据用户输入的拼音串生成候选词图，并通过 Viterbi 动态规划输出概率最大的汉字序列；"
        "同时提供命令行 Demo、Windows 可执行文件和本地 Web 页面，展示效果直观。新版系统还增加了无空格连续拼音切分、"
        "专有名词词典增强和人工纠错学习，使项目从基础课程实验进一步扩展为更接近实际输入法的交互式系统。"
    )
    doc.add_paragraph(
        "后续可从以下方面继续改进：扩大现代汉语语料规模并加入新闻、百科、口语等更多领域文本；引入 Trigram 或神经网络语言模型以增强上下文建模能力；"
        "将当前纠错学习从完整句记忆扩展为词级用户词频更新；改进多音字处理和声调输入支持；在网页端加入错误样例导出和模型重新训练功能。"
        "这些改进将进一步提升系统的实用性和泛化能力。"
    )

    doc.add_heading("参考文献", level=1)
    refs = [
        "Lei Lei, Ning Zhao. The Alpha Modern Chinese Corpus. https://github.com/corpustalk/Alpha_Modern_Chinese_Corpus",
        "jieba 中文分词项目文档. https://github.com/fxsjy/jieba",
        "pypinyin 项目文档. https://github.com/mozillazg/python-pinyin",
        "Daniel Jurafsky, James H. Martin. Speech and Language Processing.",
    ]
    for ref in refs:
        doc.add_paragraph(ref, style="List Number")

    doc.add_heading("附录：主要运行命令", level=1)
    commands = [
        "python scripts/prepare_amc_corpus.py --amc-dir external_corpora/AMC_mini_extracted/AMC_mini --output external_corpora/training/amc_mini_plus_demo.txt --demo-repeat 50",
        "python main.py train --corpus external_corpora/training/amc_mini_plus_demo.txt --model-dir model --user-dict data/user_dict.txt --max-model-words 80000 --min-model-bigram-freq 2",
        "python main.py convert \"yi zhi mei li de xiao hua\" --top-k 5",
        "python main.py convert \"meizhiyuanguolicheng\" --top-k 3",
        "python -m unittest tests.test_pinyin_utils tests.test_converter_innovations tests.test_web_api",
        "python web_app.py",
    ]
    for cmd in commands:
        p = doc.add_paragraph()
        run = p.add_run(cmd)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(9)


def add_headers_footers(doc):
    # Kept intentionally simple for broad Word compatibility on lab machines.
    return


def main():
    doc = Document()
    style_document(doc)
    add_cover(doc)
    add_abstract(doc)
    add_body(doc)
    add_headers_footers(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
