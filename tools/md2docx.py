# Сборка пояснительной записки (DOCX) из Markdown-частей.
# Форматирование по ГОСТ 2.301-68:
#   — формат А4 (210 x 297 мм), ориентация книжная;
#   — поля: левое 30 мм, правое 15 мм, верхнее 20 мм, нижнее 20 мм;
#   — основной текст: Times New Roman, 14 пт, выравнивание по ширине,
#     межстрочный интервал 1,5, абзацный отступ 1,5 см, интервалы до/после 0 пт,
#     запрет висячих строк;
#   — заголовки 1–3 уровня: 14 пт, полужирный (пункты — обычное начертание),
#     выравнивание по ширине, интервал 1,5, абзацный отступ 1,5 см,
#     не отрывать от следующего, не разрывать абзац.

import glob
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(DOCS, "Авиакасса_курсовой_проект.docx")

FONT = "Times New Roman"
SIZE = Pt(14)
FIRST_INDENT = Cm(1.5)   # абзацный отступ по ГОСТ


def add_page_number(doc):
    # Номер страницы в центре нижнего поля
    p = doc.sections[0].footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    run.font.name = FONT
    run.font.size = Pt(12)


def _no_widows(p):
    # Запрет висячих строк (код off в XML)
    pPr = p._p.get_or_add_pPr()
    pPr.append(OxmlElement("w:widowControl"))


def body_paragraph(doc):
    # Абзац основного текста по ГОСТ 2.301-68
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.first_line_indent = FIRST_INDENT
    _no_widows(p)
    return p


def heading_paragraph(doc, text, bold=True, keep_next=True):
    # Заголовки: по ГОСТ те же параметры, но без абзацного отступа для числа,
    # полужирный (пункты — обычное), не отрывать от следующего абзаца
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.first_line_indent = FIRST_INDENT
    if keep_next:
        pf.keep_with_next = True
        pf.keep_together = True   # не разрывать абзац
    _no_widows(p)
    run = p.add_run(text)
    run.font.name = FONT
    run.font.size = SIZE
    run.bold = bold
    return p


def add_rich_text(p, text):
    # Поддержка **жирного** в тексте
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = p.add_run(part[2:-2]); run.bold = True
        else:
            run = p.add_run(part)
        run.font.name = FONT
        run.font.size = SIZE


def add_table(doc, rows):
    table = doc.add_table(rows=0, cols=len(rows[0]))
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cell = cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            pf = p.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            pf.first_line_indent = Cm(0)
            run = p.add_run(value.strip())
            run.font.name = FONT
            run.font.size = Pt(12)
            run.bold = (i == 0)
    doc.add_paragraph()


def add_image(doc, path, caption):
    if not os.path.exists(path):
        p = body_paragraph(doc)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"[рисунок не найден: {path}]")
        run.font.name = FONT
        run.font.size = Pt(12)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(15))
    if caption:
        cap = body_paragraph(doc)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.font.name = FONT
        r.font.size = Pt(12)


def parse_and_build():
    doc = Document()
    # Формат А4 и поля по ГОСТ 2.301-68
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.left_margin = Mm(30)
    section.right_margin = Mm(15)
    add_page_number(doc)

    lines = []
    for part in sorted(glob.glob(os.path.join(DOCS, "part*.md"))):
        with open(part, encoding="utf-8") as f:
            lines.extend(f.read().splitlines())

    i, code_buf, table_buf = 0, [], []

    def flush_code():
        if not code_buf:
            return
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_after = Pt(6)
        pf.first_line_indent = Cm(0)
        p.add_run("\n".join(code_buf)).font.name = "Courier New"
        for run in p.runs:
            run.font.size = Pt(10)
        code_buf.clear()

    def flush_table():
        if table_buf:
            add_table(doc, table_buf)
            table_buf.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if line.startswith("    ") and stripped:   # блок кода
            flush_table()
            code_buf.append(line[4:])
            i += 1
            continue
        flush_code()

        if stripped.startswith("|") and stripped.endswith("|"):   # таблица
            table_buf.append([c for c in stripped.strip("|").split("|")])
            i += 1
            continue
        flush_table()

        if stripped.startswith("# "):
            heading_paragraph(doc, stripped[2:], bold=True)
        elif stripped.startswith("## "):
            heading_paragraph(doc, stripped[3:], bold=True)
        elif stripped.startswith("### "):
            # Пункт — обычное начертание по ГОСТ
            heading_paragraph(doc, stripped[4:], bold=False)
        elif stripped.startswith("#### "):
            heading_paragraph(doc, stripped[5:], bold=False)
        elif stripped.startswith("!["):
            m = re.match(r"!\[(.+?)\]\((.+?)\)", stripped)
            if m:
                add_image(doc, os.path.join(ROOT, m.group(2)), m.group(1))
        elif not stripped:
            pass
        elif re.match(r"^(\d+\.|[-*])\s", stripped):   # перечисления
            p = body_paragraph(doc)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(0.5)
            add_rich_text(p, stripped)
        else:
            p = body_paragraph(doc)
            add_rich_text(p, stripped)
        i += 1

    flush_code()
    flush_table()
    doc.save(OUT)
    print("Сохранено:", OUT)


if __name__ == "__main__":
    parse_and_build()
