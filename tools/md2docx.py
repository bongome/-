"""Сборка пояснительной записки (DOCX) из Markdown-частей.

Читает docs/part*.md по порядку и формирует документ:
Times New Roman 14 пт, интервал 1,5, поля 2 см, нумерация страниц,
таблицы и рисунки с подписями.

Использование:  python tools/md2docx.py
Результат:      docs/Авиакасса_курсовой_проект.docx
"""

import glob
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(DOCS, "Авиакасса_курсовой_проект.docx")

FONT = "Times New Roman"
SIZE = Pt(14)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = tcBorders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            tcBorders.append(element)
        for key, value in kwargs.items():
            element.set(qn(key), value)


def add_page_number(doc):
    section = doc.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    run.font.name = FONT
    run.font.size = Pt(12)


def style_run(run, bold=False, italic=False, size=SIZE, color=None):
    run.font.name = FONT
    run.font.size = size
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def add_rich_text(paragraph, text, size=SIZE):
    """Добавляет текст с поддержкой **жирного** выделения."""
    parts = re.split(r"(\*\*.+?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            style_run(run, bold=True, size=size)
        elif part:
            run = paragraph.add_run(part)
            style_run(run, size=size)


def base_paragraph(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(0)
    return p


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18 if level == 1 else 12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        style_run(run, bold=True, size=Pt(16))
        run.font.all_caps = True
    elif level == 2:
        run = p.add_run(text)
        style_run(run, bold=True, size=Pt(14))
    else:
        run = p.add_run(text)
        style_run(run, bold=True, italic=True, size=Pt(14))
    return p


def add_table(doc, rows):
    table = doc.add_table(rows=0, cols=len(rows[0]))
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cell = cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(value.strip())
            style_run(run, bold=(i == 0), size=Pt(12))
            if i == 0:
                shading = OxmlElement("w:shd")
                shading.set(qn("w:fill"), "D9ECFF")
                cell._tc.get_or_add_tcPr().append(shading)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_image(doc, path, caption):
    if not os.path.exists(path):
        p = base_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
        run = p.add_run(f"[рисунок не найден: {path}]")
        style_run(run, italic=True, size=Pt(12))
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(15))
    if caption:
        cap = base_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
        r = cap.add_run(caption)
        style_run(r, size=Pt(12))


def parse_and_build():
    doc = Document()
    # Поля 2 см
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)
    add_page_number(doc)

    parts = sorted(glob.glob(os.path.join(DOCS, "part*.md")))
    lines = []
    for part in parts:
        with open(part, encoding="utf-8") as f:
            lines.extend(f.read().splitlines())

    i = 0
    in_code = False
    code_buf = []
    table_buf = []

    def flush_code():
        if code_buf:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.left_indent = Cm(0.5)
            run = p.add_run("\n".join(code_buf))
            run.font.name = "Courier New"
            run.font.size = Pt(10)
            code_buf.clear()

    def flush_table():
        if table_buf:
            add_table(doc, table_buf)
            table_buf.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Блоки кода (отступ 4 пробела)
        if line.startswith("    ") and stripped:
            flush_table()
            code_buf.append(line[4:])
            i += 1
            continue
        flush_code()

        # Таблицы
        if stripped.startswith("|") and stripped.endswith("|"):
            table_buf.append([c for c in stripped.strip("|").split("|")])
            i += 1
            continue
        flush_table()

        # Заголовки
        if stripped.startswith("# "):
            add_heading(doc, stripped[2:], 1)
        elif stripped.startswith("## "):
            add_heading(doc, stripped[3:], 2)
        elif stripped.startswith("### "):
            add_heading(doc, stripped[4:], 3)
        # Рисунки
        elif stripped.startswith("!["):
            m = re.match(r"!\[(.+?)\]\((.+?)\)", stripped)
            if m:
                add_image(doc, os.path.join(ROOT, m.group(2)), m.group(1))
        # Пустые строки
        elif not stripped:
            pass
        # Списки
        elif re.match(r"^(\d+\.|[-*])\s", stripped):
            p = base_paragraph(doc, space_after=3)
            p.paragraph_format.left_indent = Cm(1)
            add_rich_text(p, stripped)
        # Обычный текст
        else:
            p = base_paragraph(doc)
            add_rich_text(p, stripped)
        i += 1

    flush_code()
    flush_table()
    doc.save(OUT)
    print("Сохранено:", OUT)


if __name__ == "__main__":
    parse_and_build()
