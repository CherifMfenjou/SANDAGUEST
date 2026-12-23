"""Boîte à outils python-docx partagée pour les supports participants et l'évaluation
AI BOOST CAMP — SMART STUDENT 2.0.

Charte : bleu nuit #0B1640, violet #6A1B9A, violet clair #8E3CC8, or #F5B700, fond clair #F4F1FA.

Usage minimal :
    from docs_kit import *
    doc = new_doc("Titre court pour l'en-tête")
    cover(doc, "TITRE", "Sous-titre", "Document participant")
    h1(doc, "Module 1 — ..."); h2(doc, "..."); para(doc, "texte avec **gras**")
    bullets(doc, ["a", "b"]); prompt_box(doc, "texte du prompt", "PROMPT")
    callout(doc, "texte", kind="tip"); table(doc, ["A", "B"], [["1", "2"]])
    blank_table(doc, ["Col1", "Col2"], n_rows=4); lines(doc, 5)
    save(doc, "chemin.docx")  # puis to_pdf([...])
"""
import os
import re
import subprocess

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor, Emu

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_AEFAS = os.path.join(ROOT, "logo_aefas.png")
LOGO_UY1 = os.path.join(ROOT, "logo_uy1.png")
OUT_PART = os.path.join(ROOT, "livrables", "04_Supports_Participants")
OUT_EVAL = os.path.join(ROOT, "livrables", "05_Evaluation")

NAVY = "0B1640"
NAVY2 = "14245E"
PURPLE = "6A1B9A"
VIOLET = "8E3CC8"
GOLD = "F5B700"
LIGHT = "F4F1FA"
GOLD_L = "FFF4CC"
GREY = "555B6E"
DARK = "1E1E2E"
RED = "C62828"
RED_L = "FDECEA"
GREEN = "2E7D32"
GREEN_L = "E8F5E9"
BLUE_L = "E8EEFB"
WHITE = "FFFFFF"

BODY_FONT = "Arial"
TITLE_FONT = "Arial Black"
MONO_FONT = "Consolas"

EVENT_LINE = "AI BOOST CAMP · SMART STUDENT 2.0"
FOOTER_TEXT = "AI BOOST CAMP · SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I · CUTI, 13–14 novembre 2026"


def rgb(hexstr):
    return RGBColor.from_string(hexstr)


# ---------------------------------------------------------------- XML helpers
def _shade(el_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    el_pr.append(shd)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    _shade(tcPr, fill)


def cell_borders(cell, **kw):
    """kw: top/bottom/left/right = (size_eighths, color) or None to hide."""
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcPr.append(b)
    for side in ("top", "left", "bottom", "right"):
        if side not in kw:
            continue
        e = OxmlElement(f"w:{side}")
        v = kw[side]
        if v is None:
            e.set(qn("w:val"), "nil")
        else:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(v[0]))
            e.set(qn("w:color"), v[1])
            e.set(qn("w:space"), "0")
        b.append(e)


def cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    tcPr.append(m)


def table_borders(tbl, color="BFBFD9", size=4, inside=True):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    sides = ["top", "left", "bottom", "right"] + (["insideH", "insideV"] if inside else [])
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        e = OxmlElement(f"w:{side}")
        if side in sides:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(size))
            e.set(qn("w:color"), color)
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def no_borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def set_col_widths(tbl, widths_cm):
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    grid = tbl._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths_cm):
            gc.set(qn("w:w"), str(int(widths_cm[i] * 567)))
    for row in tbl.rows:
        for i, c in enumerate(row.cells):
            if i < len(widths_cm):
                c.width = Cm(widths_cm[i])


def row_height(row, cm, exact=False):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(cm * 567)))
    h.set(qn("w:hRule"), "exact" if exact else "atLeast")
    trPr.append(h)


def keep_row_together(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    trPr.append(e)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    trPr.append(e)


def para_shading(p, fill):
    pPr = p._p.get_or_add_pPr()
    _shade(pPr, fill)


def para_border_bottom(p, color=GOLD, size=12, space=2):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    e = OxmlElement("w:bottom")
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(size))
    e.set(qn("w:space"), str(space))
    e.set(qn("w:color"), color)
    bdr.append(e)
    pPr.append(bdr)


def keep_with_next(p, on=True):
    p.paragraph_format.keep_with_next = on


def add_field(run, instr):
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "1"
    f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2, t, f3):
        run._r.append(e)


# ---------------------------------------------------------------- text helpers
_TOKEN = re.compile(r"(\*\*.+?\*\*|__.+?__|`.+?`)")


def rich(p, text, size=None, color=None, bold=False, italic=False, font=None):
    """Ajoute du texte à un paragraphe en interprétant **gras**, __italique__, `mono`."""
    for part in _TOKEN.split(text):
        if not part:
            continue
        b, i, f = bold, italic, font
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("__") and part.endswith("__"):
            part, i = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, f = part[1:-1], MONO_FONT
        r = p.add_run(part)
        r.bold = b
        r.italic = i
        if f:
            r.font.name = f
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), f)
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = rgb(color)
    return p


def _style_font(style, name, size=None, color=None, bold=None):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rf = rpr.get_or_add_rFonts()
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), name)
    if size:
        style.font.size = Pt(size)
    if color:
        style.font.color.rgb = rgb(color)
    if bold is not None:
        style.font.bold = bold


# ---------------------------------------------------------------- document
def new_doc(header_title, landscape=False, margins_cm=1.8):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    sec.top_margin = Cm(2.6)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = sec.right_margin = Cm(margins_cm)
    sec.header_distance = Cm(0.7)
    sec.footer_distance = Cm(0.7)

    st = doc.styles
    _style_font(st["Normal"], BODY_FONT, 10, DARK)
    st["Normal"].paragraph_format.space_after = Pt(4)
    st["Normal"].paragraph_format.line_spacing = 1.12
    for name, size, color in (("Heading 1", 15, WHITE), ("Heading 2", 12.5, PURPLE), ("Heading 3", 11, NAVY)):
        s = st[name]
        _style_font(s, BODY_FONT, size, color, True)
        s.font.italic = False
        s.paragraph_format.keep_with_next = True
    st["Heading 1"].paragraph_format.space_before = Pt(6)
    st["Heading 1"].paragraph_format.space_after = Pt(8)
    st["Heading 2"].paragraph_format.space_before = Pt(10)
    st["Heading 2"].paragraph_format.space_after = Pt(4)
    st["Heading 3"].paragraph_format.space_before = Pt(8)
    st["Heading 3"].paragraph_format.space_after = Pt(3)
    for name in ("List Bullet", "List Number"):
        _style_font(st[name], BODY_FONT, 10, DARK)
        st[name].paragraph_format.space_after = Pt(2)

    _header(doc, sec, header_title)
    _footer(sec)
    return doc


def _header(doc, sec, title):
    hdr = sec.header
    hdr.is_linked_to_previous = False
    p0 = hdr.paragraphs[0]
    usable = sec.page_width - sec.left_margin - sec.right_margin
    t = hdr.add_table(1, 3, usable)
    no_borders(t)
    w = usable / 567 / 1  # emu->? (unused)
    wcm = (sec.page_width - sec.left_margin - sec.right_margin) / 360000
    set_col_widths(t, [2.2, wcm - 4.4, 2.2])
    c0, c1, c2 = t.rows[0].cells
    for c in (c0, c1, c2):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    c0.paragraphs[0].add_run().add_picture(LOGO_AEFAS, height=Cm(1.15))
    c0.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    pr = c2.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pr.add_run().add_picture(LOGO_UY1, height=Cm(1.25))
    pc = c1.paragraphs[0]
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(0)
    r = pc.add_run(EVENT_LINE)
    r.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = rgb(NAVY)
    p2 = c1.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(0)
    r = p2.add_run(title)
    r.font.size = Pt(8.5)
    r.font.color.rgb = rgb(PURPLE)
    # move table before the empty paragraph and put a gold rule under
    hdr._element.remove(t._tbl)
    p0._p.addprevious(t._tbl)
    p0.paragraph_format.space_after = Pt(0)
    para_border_bottom(p0, GOLD, 12, 1)
    p0.add_run().font.size = Pt(2)


def _footer(sec):
    ftr = sec.footer
    ftr.is_linked_to_previous = False
    p = ftr.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(FOOTER_TEXT + "   |   page ")
    r.font.size = Pt(7.5)
    r.font.color.rgb = rgb(GREY)
    r2 = p.add_run()
    r2.font.size = Pt(7.5)
    r2.font.color.rgb = rgb(GREY)
    add_field(r2, "PAGE")
    r3 = p.add_run(" / ")
    r3.font.size = Pt(7.5)
    r3.font.color.rgb = rgb(GREY)
    r4 = p.add_run()
    r4.font.size = Pt(7.5)
    r4.font.color.rgb = rgb(GREY)
    add_field(r4, "NUMPAGES")


def usable_cm(doc):
    s = doc.sections[-1]
    return (s.page_width - s.left_margin - s.right_margin) / 360000


# ---------------------------------------------------------------- blocks
def cover(doc, title, subtitle, kind="Support participant", extra=None, compact=False):
    """Bandeau de titre (tableau 1 cellule bleu nuit)."""
    t = doc.add_table(1, 1)
    set_col_widths(t, [usable_cm(doc)])
    c = t.rows[0].cells[0]
    shade_cell(c, NAVY)
    cell_borders(c, left=(36, GOLD), top=None, bottom=None, right=None)
    cell_margins(c, 160 if compact else 260, 160 if compact else 260, 280, 200)
    p = c.paragraphs[0]
    rich(p, kind.upper(), 9, GOLD, bold=True)
    p.paragraph_format.space_after = Pt(2)
    p = c.add_paragraph()
    rich(p, title, 17 if compact else 22, WHITE, bold=True)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    if subtitle:
        p = c.add_paragraph()
        rich(p, subtitle, 10.5 if compact else 12, "D9CCF0")
        p.paragraph_format.space_after = Pt(2)
    if extra:
        p = c.add_paragraph()
        rich(p, extra, 8.5, "C9C9E0", italic=True)
        p.paragraph_format.space_after = Pt(0)
    spacer(doc, 4)
    return t


def spacer(doc, pt=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    r = p.add_run()
    r.font.size = Pt(1)
    p.paragraph_format.line_spacing = Pt(pt)
    return p


def h1(doc, text, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    para_shading(p, NAVY)
    rich(p, "  " + text)
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for side, col, sz in (("left", GOLD, 36), ("top", NAVY, 6), ("bottom", NAVY, 6)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "4")
        e.set(qn("w:color"), col)
        bdr.append(e)
    pPr.append(bdr)
    return p


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    rich(p, text)
    para_border_bottom(p, GOLD, 8, 1)
    return p


def h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    rich(p, text)
    return p


def para(doc, text, size=None, color=None, bold=False, italic=False, align=None, after=None, before=None):
    p = doc.add_paragraph()
    rich(p, text, size, color, bold, italic)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    return p


def bullets(doc, items, numbered=False, size=None, after=2):
    style = "List Number" if numbered else "List Bullet"
    out = []
    for it in items:
        level = 0
        if isinstance(it, tuple):
            it, level = it
        p = doc.add_paragraph(style=style)
        if level:
            p.paragraph_format.left_indent = Cm(0.63 + 0.6 * level)
        rich(p, it, size)
        p.paragraph_format.space_after = Pt(after)
        out.append(p)
    return out


def numbered(doc, items, size=None, start=1, color=PURPLE):
    """Liste numérotée manuelle (numéros colorés, sans dépendre des styles Word)."""
    for i, it in enumerate(items, start):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{i}.\t")
        r.bold = True
        r.font.color.rgb = rgb(color)
        if size:
            r.font.size = Pt(size)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(0.7))
        rich(p, it, size)


def _box(doc, fill, border_left=None, width=None):
    t = doc.add_table(1, 1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(t, [width or usable_cm(doc)])
    c = t.rows[0].cells[0]
    shade_cell(c, fill)
    if border_left:
        cell_borders(c, left=(30, border_left), top=None, bottom=None, right=None)
    else:
        cell_borders(c, left=None, top=None, bottom=None, right=None)
    cell_margins(c, 110, 110, 180, 160)
    return t, c


def prompt_box(doc, text, label="PROMPT", meta=None, size=8.8):
    """Encadré de prompt : fond bleu nuit, police Consolas blanche, [VARIABLES] en or."""
    t, c = _box(doc, NAVY, GOLD)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    rich(p, "▌" + label, 7.5, GOLD, bold=True)
    if meta:
        rich(p, "   " + meta, 7.5, "B9B4D9")
    for line in text.strip("\n").split("\n"):
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(1)
        q.paragraph_format.line_spacing = 1.05
        for part in re.split(r"(\[[^\]]+\])", line):
            if not part:
                continue
            r = q.add_run(part)
            r.font.name = MONO_FONT
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), MONO_FONT)
            r.font.size = Pt(size)
            if part.startswith("[") and part.endswith("]"):
                r.font.color.rgb = rgb(GOLD)
                r.bold = True
            else:
                r.font.color.rgb = rgb("F2F2F7")
    keep_row_together(t.rows[0])
    spacer(doc, 5)
    return t


KINDS = {
    "info": (BLUE_L, NAVY, "À RETENIR"),
    "tip": (GOLD_L, GOLD, "ASTUCE"),
    "warn": (RED_L, RED, "ATTENTION"),
    "ok": (GREEN_L, GREEN, "BONNE PRATIQUE"),
    "purple": (LIGHT, PURPLE, "ESSENTIEL"),
}


def callout(doc, text, kind="info", title=None, items=None, size=9.5):
    fill, border, default_title = KINDS[kind]
    t, c = _box(doc, fill, border)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rich(p, (title or default_title).upper(), 8, border if kind != "tip" else "8A6500", bold=True)
    if text:
        for chunk in text.split("\n"):
            q = c.add_paragraph()
            q.paragraph_format.space_after = Pt(2)
            rich(q, chunk, size)
    for it in items or []:
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(1)
        q.paragraph_format.left_indent = Cm(0.45)
        q.paragraph_format.first_line_indent = Cm(-0.35)
        rich(q, "• " + it, size)
    keep_row_together(t.rows[0])
    spacer(doc, 5)
    return t


def table(doc, headers, rows, widths=None, size=8.8, header_fill=NAVY, zebra=True, bold_first_col=False,
          header_color=WHITE, align_center_cols=()):
    ncol = len(headers) if headers else len(rows[0])
    t = doc.add_table((1 if headers else 0) + len(rows), ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(t)
    if widths is None:
        widths = [usable_cm(doc) / ncol] * ncol
    set_col_widths(t, widths)
    ri = 0
    if headers:
        hr = t.rows[0]
        repeat_header(hr)
        for i, h in enumerate(headers):
            c = hr.cells[i]
            shade_cell(c, header_fill)
            cell_margins(c, 60, 60, 90, 90)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            rich(p, h, size, header_color, bold=True)
        ri = 1
    for k, row in enumerate(rows):
        tr = t.rows[ri + k]
        keep_row_together(tr)
        for i, val in enumerate(row):
            c = tr.cells[i]
            cell_margins(c, 50, 50, 90, 90)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if zebra and k % 2 == 1:
                shade_cell(c, LIGHT)
            lines_ = str(val).split("\n")
            for j, ln in enumerate(lines_):
                p = c.paragraphs[0] if j == 0 else c.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                if i in align_center_cols:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                rich(p, ln, size, bold=(bold_first_col and i == 0))
    spacer(doc, 5)
    return t


def blank_table(doc, headers, n_rows=4, widths=None, height_cm=0.9, first_col=None, size=8.8,
                header_fill=PURPLE):
    """Tableau à remplir : en-têtes colorés, lignes vides (option : première colonne pré-remplie)."""
    rows = []
    for i in range(n_rows):
        r = [""] * len(headers)
        if first_col and i < len(first_col):
            r[0] = first_col[i]
        rows.append(r)
    t = table(doc, headers, rows, widths, size=size, header_fill=header_fill, zebra=False,
              bold_first_col=bool(first_col))
    for tr in t.rows[1:]:
        row_height(tr, height_cm)
    return t


def lines(doc, n=4, label=None):
    """Lignes d'écriture pointillées."""
    if label:
        para(doc, label, 9, GREY, italic=True, after=0)
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(20)
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        e = OxmlElement("w:bottom")
        e.set(qn("w:val"), "dotted")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "1")
        e.set(qn("w:color"), "9A9AB8")
        bdr.append(e)
        pPr.append(bdr)
    spacer(doc, 4)


def checklist(doc, items, size=9.5, box="☐"):
    for it in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(box + "  ")
        r.font.color.rgb = rgb(PURPLE)
        r.font.size = Pt(size + 1)
        rich(p, it, size)


def atelier(doc, title, duree=None, objectif=None, consignes=(), livrable=None, outil=None):
    """En-tête de fiche d'atelier : bandeau violet + consignes."""
    t = doc.add_table(1, 1)
    set_col_widths(t, [usable_cm(doc)])
    c = t.rows[0].cells[0]
    shade_cell(c, PURPLE)
    cell_borders(c, left=(30, GOLD), top=None, bottom=None, right=None)
    cell_margins(c, 90, 90, 180, 160)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    rich(p, "FICHE D'ATELIER  ", 8, GOLD, bold=True)
    meta = " · ".join(x for x in (duree and f"⏱ {duree}", outil and f"Outil : {outil}") if x)
    if meta:
        rich(p, meta, 8, "E8DDF5")
    q = c.add_paragraph()
    q.paragraph_format.space_after = Pt(0)
    rich(q, title, 12.5, WHITE, bold=True)
    keep_row_together(t.rows[0])
    t.rows[0].cells[0].paragraphs[-1].paragraph_format.keep_with_next = True
    spacer(doc, 3)
    if objectif:
        para(doc, f"**Objectif :** {objectif}", 9.5, after=2)
    if consignes:
        para(doc, "**Consignes :**", 9.5, after=1)
        numbered(doc, list(consignes), 9.5)
    if livrable:
        para(doc, f"**Livrable (portfolio) :** {livrable}", 9.5, after=4, color=PURPLE)


def image(doc, path, width_cm=None, height_cm=None, align="center"):
    p = doc.add_paragraph()
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kw = {}
    if width_cm:
        kw["width"] = Cm(width_cm)
    if height_cm:
        kw["height"] = Cm(height_cm)
    p.add_run().add_picture(path, **kw)
    return p


def page_break(doc):
    doc.add_page_break()


def signature_block(doc, labels=("Nom et prénom", "Filière / niveau", "Date", "Signature")):
    t = doc.add_table(2, len(labels))
    table_borders(t, "9A9AB8", 4)
    w = usable_cm(doc) / len(labels)
    set_col_widths(t, [w] * len(labels))
    for i, lab in enumerate(labels):
        c = t.rows[0].cells[i]
        shade_cell(c, LIGHT)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        rich(p, lab, 8.5, PURPLE, bold=True)
    row_height(t.rows[1], 1.4)
    spacer(doc, 4)
    return t


# ---------------------------------------------------------------- output
def save(doc, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.core_properties.author = "AEFAS – AI BOOST CAMP"
    doc.core_properties.title = os.path.splitext(os.path.basename(path))[0]
    doc.save(path)
    print("DOCX :", os.path.relpath(path, ROOT))
    return path


def to_pdf(paths):
    by_dir = {}
    for p in paths:
        by_dir.setdefault(os.path.dirname(p), []).append(p)
    for d, files in by_dir.items():
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, *files],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for f in files:
            print("PDF  :", os.path.relpath(os.path.splitext(f)[0] + ".pdf", ROOT))
