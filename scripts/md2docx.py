#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Markdown → docx（中文课程报告排版）

按中文课程报告的常用规范输出：A4 页面；正文宋体小四、西文与数字 Times New Roman 小四，
首行缩进 2 字符、1.5 倍行距、两端对齐；一级标题三号黑体、二级标题四号黑体、三级标题小四宋体加粗；
表格为三线表（表题在上、表头跨页重复、五号字）；图片居中、题注在下；页脚页码；可选页眉。

支持的 Markdown 子集：
    # 标题 | ## 章节 | ### 小节 | #### 三级标题 | 段落 | **加粗** | `行内代码`
    - 无序列表 | 1. 有序列表 | | 管道表格 | | > 居中信息行 | ![图题](图片) | --- 分隔线

用法：
    python scripts/md2docx.py in.md out.docx
    python scripts/md2docx.py in.md out.docx --header "页眉文字"
    python scripts/md2docx.py in.md out.docx --template 模板.docx

依赖：python-docx
"""
import argparse
import re
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

EA_BODY = "宋体"
EA_HEAD = "黑体"
LATIN = "Times New Roman"
BLACK = RGBColor(0, 0, 0)
BODY_SIZE = 12  # 小四
TABLE_SIZE = 10.5  # 五号
CAPTION_SIZE = 10.5

_TBLPR_ORDER = [
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
    "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
    "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
    "tblPrChange",
]


def set_run_font(run, east=EA_BODY, latin=LATIN, size=BODY_SIZE, bold=None, color=BLACK):
    """显式写入中西文字体，避免主题字体回退。"""
    run.font.name = latin
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), latin)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:hint"), "eastAsia")


def set_style_font(style, east, size, bold=False, latin=LATIN):
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:cs"), latin)
    rfonts.set(qn("w:hint"), "eastAsia")


def clear_body(doc):
    body = doc.element.body
    for child in list(body):
        if child.tag.endswith("}sectPr"):
            continue
        body.remove(child)


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    set_run_font(run, size=9)


def setup_document(doc, header_text=None):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.5)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)

    normal = doc.styles["Normal"]
    set_style_font(normal, EA_BODY, BODY_SIZE)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    title = doc.styles["Title"]
    set_style_font(title, EA_HEAD, 22, bold=True)
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(6)
    title.paragraph_format.space_after = Pt(12)
    tpPr = title.element.get_or_add_pPr()
    for pbdr in tpPr.findall(qn("w:pBdr")):
        tpPr.remove(pbdr)

    for name, east, size, bold in (
        ("Heading 1", EA_HEAD, 16, False),
        ("Heading 2", EA_HEAD, 14, False),
        ("Heading 3", EA_BODY, 12, True),
    ):
        st = doc.styles[name]
        set_style_font(st, east, size, bold=bold)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 6)
        st.paragraph_format.space_after = Pt(6 if name == "Heading 1" else 3)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.keep_with_next = True

    if header_text:
        hp = sec.header.paragraphs[0]
        hp.text = ""
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = hp.add_run(header_text)
        set_run_font(r, size=9)

    fp = sec.footer.paragraphs[0]
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("第 ")
    set_run_font(r, size=9)
    add_page_field(fp)
    r = fp.add_run(" 页")
    set_run_font(r, size=9)


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def add_runs(paragraph, text, size=BODY_SIZE, bold=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            set_run_font(run, size=size, bold=True)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, size=size)
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=size, bold=bold)


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells, buf, i = [], "", 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            buf += "|"
            i += 2
            continue
        if line[i] == "|":
            cells.append(buf.strip())
            buf = ""
        else:
            buf += line[i]
        i += 1
    cells.append(buf.strip())
    return cells


def is_sep(line):
    s = line.strip()
    if not s.startswith("|"):
        return False
    return bool(re.fullmatch(r"\|?[\s:|-]+\|?", s)) and "-" in s


def visual_len(text):
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in text)


def _insert_tblpr(tblPr, element):
    """按 OOXML 顺序插入 tblPr 子元素。"""
    tag = element.tag.split("}")[-1]
    idx = _TBLPR_ORDER.index(tag) if tag in _TBLPR_ORDER else len(_TBLPR_ORDER)
    for child in tblPr:
        ctag = child.tag.split("}")[-1]
        cidx = _TBLPR_ORDER.index(ctag) if ctag in _TBLPR_ORDER else len(_TBLPR_ORDER)
        if cidx > idx:
            child.addprevious(element)
            return
    tblPr.append(element)


def _cell_bottom_border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.insert(0, borders)
    for old in borders.findall(qn("w:bottom")):
        borders.remove(old)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "0")
    bottom.set(qn("w:color"), "000000")
    borders.append(bottom)


def style_three_line(table):
    tblPr = table._tbl.tblPr
    for el in tblPr.findall(qn("w:tblStyle")):
        tblPr.remove(el)
    for el in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(el)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        if edge in ("top", "bottom"):
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "12")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
        else:
            el.set(qn("w:val"), "none")
            el.set(qn("w:sz"), "0")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "auto")
        borders.append(el)
    _insert_tblpr(tblPr, borders)
    for cell in table.rows[0].cells:
        _cell_bottom_border(cell)
    for row in table.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:shd")):
                tcPr.remove(old)
    look = tblPr.find(qn("w:tblLook"))
    if look is not None:
        look.set(qn("w:val"), "0000")
        look.set(qn("w:firstRow"), "0")
        look.set(qn("w:lastRow"), "0")
        look.set(qn("w:firstColumn"), "0")
        look.set(qn("w:lastColumn"), "0")
        look.set(qn("w:noHBand"), "1")
        look.set(qn("w:noVBand"), "1")


def add_table(doc, rows, widths=None):
    header, body = rows[0], rows[1:]
    ncol = len(header)
    table = doc.add_table(rows=1 + len(body), cols=ncol)
    table.autofit = False
    style_three_line(table)

    trpr = table.rows[0]._tr.get_or_add_trPr()
    trpr.append(trpr.makeelement(qn("w:tblHeader"), {qn("w:val"): "true"}))

    def fill(cell, text, is_header=False):
        p = cell.paragraphs[0]
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(0)
        pf.right_indent = Pt(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        add_runs(p, text, size=TABLE_SIZE, bold=is_header)

    for j, text in enumerate(header):
        fill(table.rows[0].cells[j], text, is_header=True)
    for i, row in enumerate(body, start=1):
        tr = table.rows[i]._tr
        tr.get_or_add_trPr().append(tr.get_or_add_trPr().makeelement(qn("w:cantSplit"), {}))
        for j in range(ncol):
            fill(table.rows[i].cells[j], row[j] if j < len(row) else "")

    if widths and len(widths) == ncol:
        weights = [max(float(w), 1.0) for w in widths]
    else:
        weights = []
        for j in range(ncol):
            lens = [visual_len(header[j])] + [visual_len(r[j]) if j < len(r) else 0 for r in body]
            w = max(8, min(sorted(lens)[int(len(lens) * 0.9)] if lens else 8, 40))
            if j == 0:
                w = max(w, 12)
            weights.append(w)
    total = sum(weights)
    sec = doc.sections[0]
    usable = sec.page_width - sec.left_margin - sec.right_margin
    for j, w in enumerate(weights):
        width = int(usable * w / total)
        table.columns[j].width = width
        for cell in table.columns[j].cells:
            cell.width = width


def add_caption(doc, text, keep_with_next=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(6)
    pf.space_after = Pt(3 if keep_with_next else 6)
    pf.keep_with_next = keep_with_next
    r = p.add_run(text)
    set_run_font(r, size=CAPTION_SIZE)
    return p


def add_image(doc, alt, target, base_dir):
    img_path = (Path(base_dir) / target).resolve()
    usable = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    width = min(usable, Cm(14.5))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(6)
    pf.space_after = Pt(0)
    pf.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=width)
    add_caption(doc, alt.strip(), keep_with_next=False)


def convert(md_path, out_path, template=None, header_text=None):
    lines = Path(md_path).read_text(encoding="utf-8").splitlines()
    doc = docx.Document(template) if template else docx.Document()
    clear_body(doc)
    setup_document(doc, header_text)
    base_dir = Path(md_path).resolve().parent

    i, n = 0, len(lines)
    first_h1 = True
    after_table = False
    pending_widths = None
    pending_break = False
    IMG = re.compile(r"^!\[(.*?)\]\((.+?)\)\s*$")

    def place(p):
        nonlocal pending_break
        if pending_break and p is not None:
            p.paragraph_format.page_break_before = True
            pending_break = False
        return p

    while i < n:
        line = lines[i]
        s = line.strip()

        if not s or s == "---":
            i += 1
            continue

        if s.startswith("<!--") and s.endswith("-->"):
            inner = s[4:-3].strip()
            if inner.startswith("widths:"):
                pending_widths = [float(x) for x in inner[len("widths:"):].split(",") if x.strip()]
            elif inner == "pagebreak":
                pending_break = True
            i += 1
            continue

        # 表题（仅在紧跟表格时生效；允许中间隔空行或 <!-- --> 注释）
        if re.match(r"^表\s*\d", s):
            j = i + 1
            while j < n and (not lines[j].strip() or lines[j].strip().startswith("<!--")):
                j += 1
            if j < n and lines[j].strip().startswith("|"):
                place(add_caption(doc, s, keep_with_next=True))
                i += 1
                continue

        if s.startswith("|") and i + 1 < n and is_sep(lines[i + 1]):
            rows = [split_row(s)]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows, pending_widths)
            pending_widths = None
            after_table = True
            continue

        m = IMG.match(s)
        if m:
            add_image(doc, m.group(1), m.group(2), base_dir)
            after_table = False
            i += 1
            continue

        if s.startswith("# "):
            text = s[2:].strip()
            if first_h1:
                p = doc.add_paragraph(text, style="Title")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                first_h1 = False
            else:
                p = place(doc.add_paragraph(text, style="Heading 1"))
            i += 1
            continue
        if s.startswith("## "):
            p = place(doc.add_paragraph(s[3:].strip(), style="Heading 1"))
            i += 1
            continue
        if s.startswith("### "):
            p = place(doc.add_paragraph(s[4:].strip(), style="Heading 2"))
            i += 1
            continue
        if s.startswith("#### "):
            p = place(doc.add_paragraph(s[5:].strip(), style="Heading 3"))
            i += 1
            continue

        if s.startswith(">"):
            text = s.lstrip(">").strip()
            p = place(doc.add_paragraph())
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.first_line_indent = Pt(0)
            pf.space_after = Pt(2)
            add_runs(p, text)
            i += 1
            continue

        if re.match(r"^[-*] ", s):
            p = place(doc.add_paragraph(style="List Bullet"))
            pf = p.paragraph_format
            pf.first_line_indent = Pt(0)
            pf.line_spacing = 1.5
            pf.space_after = Pt(0)
            add_runs(p, s[2:].strip())
            i += 1
            continue
        if re.match(r"^\d+\. ", s):
            num = re.match(r"^(\d+)\.", s).group(1)
            p = place(doc.add_paragraph())
            pf = p.paragraph_format
            pf.left_indent = Pt(24)
            pf.first_line_indent = Pt(-24)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.5
            r = p.add_run(f"{num}. ")
            set_run_font(r)
            add_runs(p, re.sub(r"^\d+\.\s*", "", s))
            i += 1
            continue

        buf = [s]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", "|", ">", "- ", "* ", "![", "<!--"))
                or re.match(r"^\d+\. ", nxt)
                or nxt == "---"
            ):
                break
            buf.append(nxt)
            i += 1
        p = place(doc.add_paragraph())
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.line_spacing = 1.5
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if after_table:
            pf.space_before = Pt(6)
            after_table = False
        # 段首空两格：用两个全角空格，Word / WPS 里可见，不依赖首行缩进设置
        add_runs(p, "\u3000\u3000" + " ".join(buf))

    doc.save(out_path)
    print(f"已生成 {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--template", default=None)
    ap.add_argument("--header", default=None)
    a = ap.parse_args()
    convert(a.src, a.out, a.template, a.header)
