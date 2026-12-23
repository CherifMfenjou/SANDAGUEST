"""Bibliothèque de mise en forme DOCX (python-docx) pour les documents d'organisation
AI BOOST CAMP — SMART STUDENT 2.0. Charte : bleu nuit #0B1640, violet #6A1B9A, or #F5B700.

Conventions de texte : dans para()/bullets(), **gras** et __italique__ sont interprétés.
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
LIV = os.path.join(ROOT, "livrables")
LOGO_AEFAS = os.path.join(ROOT, "logo_aefas.png")
LOGO_UY1 = os.path.join(ROOT, "logo_uy1.png")

NAVY = "0B1640"
NAVY2 = "14245E"
PURPLE = "6A1B9A"
VIOLET = "8E3CC8"
GOLD = "F5B700"
GOLD_L = "FFF4CC"
LIGHT = "F4F1FA"
GREY = "555B6E"
DARK = "1E1E2E"
WHITE = "FFFFFF"
RED = "C62828"
RED_L = "FDECEA"
GREEN = "2E7D32"
GREEN_L = "E8F5E9"
BLUE_L = "E8EAF6"

BODY_FONT = "Calibri"
MONO_FONT = "Liberation Mono"
EVENT = "AI BOOST CAMP · SMART STUDENT 2.0"
FOOTER = "AEFAS – Faculté des Sciences – Université de Yaoundé I · CUTI · 13–14 novembre 2026"


def rgb(h):
    return RGBColor.from_string(h)


# --------------------------------------------------------------------------- XML utils
def _shade(el_pr, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    el_pr.append(shd)


def shade_cell(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    _shade(tcPr, color)


def cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("start", left), ("end", right),
                 ("left", left), ("right", right)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)


def cell_borders(cell, color=None, size=4, sides=("top", "left", "bottom", "right"), val="single"):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for s in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{s}")
        if s in sides and color:
            e.set(qn("w:val"), val)
            e.set(qn("w:sz"), str(size))
            e.set(qn("w:color"), color)
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    tcPr.append(b)


def table_borders(table, color="D0C8E0", size=4, inside=True):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{s}")
        if s.startswith("inside") and not inside:
            e.set(qn("w:val"), "nil")
        else:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(size))
            e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def no_borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{s}")
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def para_border(p, side="bottom", color=GOLD, size=12, space=2):
    pPr = p._p.get_or_add_pPr()
    pb = pPr.find(qn("w:pBdr"))
    if pb is None:
        pb = OxmlElement("w:pBdr")
        pPr.append(pb)
    e = OxmlElement(f"w:{side}")
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(size))
    e.set(qn("w:space"), str(space))
    e.set(qn("w:color"), color)
    pb.append(e)


def para_shade(p, color):
    _shade(p._p.get_or_add_pPr(), color)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    e.set(qn("w:val"), "true")
    trPr.append(e)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    e.set(qn("w:val"), "true")
    trPr.append(e)


def keep_next(p):
    p.paragraph_format.keep_with_next = True


def add_field(run, instr):
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "1"
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2, t, f3):
        run._r.append(e)


def set_col_widths(table, widths_cm):
    table.autofit = False
    tbl = table._tbl
    grid = tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths_cm):
            gc.set(qn("w:w"), str(int(widths_cm[i] * 567)))
    for row in table.rows:
        for i, c in enumerate(row.cells):
            if i < len(widths_cm):
                c.width = Cm(widths_cm[i])
    # fixed layout
    tblPr = tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)


# --------------------------------------------------------------------------- runs
_TOK = re.compile(r"(\*\*.+?\*\*|__.+?__)")


def add_rich(p, text, size=None, color=None, bold=False, italic=False, font=None):
    for part in _TOK.split(text):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("__") and part.endswith("__"):
            part, i = part[2:-2], True
        r = p.add_run(part)
        r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = rgb(color)
        if font:
            r.font.name = font
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font)
    return p


# --------------------------------------------------------------------------- document
class Doc:
    def __init__(self, short_title, landscape=False, margins=(1.8, 1.8, 1.6, 1.6), body_size=10.5):
        self.d = Document()
        self.body_size = body_size
        self.short_title = short_title
        sec = self.d.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        if landscape:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        sec.top_margin, sec.bottom_margin = Cm(margins[0] + 0.9), Cm(margins[1])
        sec.left_margin, sec.right_margin = Cm(margins[2]), Cm(margins[3])
        sec.header_distance, sec.footer_distance = Cm(0.7), Cm(0.7)
        self.width_cm = (sec.page_width - sec.left_margin - sec.right_margin) / 360000
        self._styles()
        self._header_footer(sec)

    # ---------------- styles
    def _styles(self):
        st = self.d.styles
        n = st["Normal"]
        n.font.name = BODY_FONT
        n.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        n.font.size = Pt(self.body_size)
        n.font.color.rgb = rgb(DARK)
        n.paragraph_format.space_after = Pt(4)
        n.paragraph_format.line_spacing = 1.1
        spec = {"Heading 1": (17, NAVY, 16, 6), "Heading 2": (13.5, PURPLE, 12, 4),
                "Heading 3": (11.5, NAVY2, 8, 3)}
        for name, (sz, col, before, after) in spec.items():
            s = st[name]
            s.font.name = BODY_FONT
            rpr = s.element.get_or_add_rPr()
            rpr.get_or_add_rFonts().set(qn("w:ascii"), BODY_FONT)
            rpr.get_or_add_rFonts().set(qn("w:hAnsi"), BODY_FONT)
            rpr.get_or_add_rFonts().set(qn("w:eastAsia"), BODY_FONT)
            s.font.size = Pt(sz)
            s.font.bold = True
            s.font.italic = False
            s.font.color.rgb = rgb(col)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.keep_with_next = True
        for ln in ("List Bullet", "List Bullet 2", "List Number"):
            s = st[ln]
            s.font.name = BODY_FONT
            s.font.size = Pt(self.body_size)
            s.paragraph_format.space_after = Pt(2)

    def _header_footer(self, sec):
        hdr = sec.header
        hp = hdr.paragraphs[0]
        t = hdr.add_table(1, 3, Cm(self.width_cm))
        no_borders(t)
        set_col_widths(t, [2.2, self.width_cm - 4.4, 2.2])
        c0, c1, c2 = t.rows[0].cells
        c0.paragraphs[0].add_run().add_picture(LOGO_AEFAS, height=Cm(1.15))
        c2.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        c2.paragraphs[0].add_run().add_picture(LOGO_UY1, height=Cm(1.2))
        for c in (c0, c1, c2):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c1.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(p, "AI BOOST CAMP", 12, NAVY, bold=True)
        add_rich(p, "  ·  SMART STUDENT 2.0", 12, PURPLE, bold=True)
        p2 = c1.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(p2, self.short_title, 8.5, GREY)
        for pp in (p, p2):
            pp.paragraph_format.space_after = Pt(0)
        # gold rule under header
        para_border(hp, "bottom", GOLD, 18, 1)
        hp.paragraph_format.space_after = Pt(0)
        hdr._element.remove(hp._p)
        hdr._element.append(hp._p)
        hp.paragraph_format.line_spacing = Pt(4)
        # footer
        fp = sec.footer.paragraphs[0]
        para_border(fp, "top", PURPLE, 6, 4)
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(fp, FOOTER + "   |   Page ", 8, GREY)
        r = fp.add_run(); r.font.size = Pt(8); r.font.color.rgb = rgb(PURPLE); r.bold = True
        add_field(r, "PAGE")
        add_rich(fp, " / ", 8, GREY)
        r = fp.add_run(); r.font.size = Pt(8); r.font.color.rgb = rgb(PURPLE); r.bold = True
        add_field(r, "NUMPAGES")

    # ---------------- blocks
    def cover(self, kicker, title, subtitle="", meta=None, tagline=True):
        t = self.d.add_table(1, 1)
        no_borders(t)
        c = t.rows[0].cells[0]
        shade_cell(c, NAVY)
        cell_margins(c, 260, 260, 300, 300)
        p = c.paragraphs[0]
        add_rich(p, kicker.upper(), 10, GOLD, bold=True)
        p = c.add_paragraph(); p.paragraph_format.space_before = Pt(6)
        add_rich(p, "AI BOOST CAMP", 30, GOLD, bold=True)
        p.paragraph_format.space_after = Pt(0)
        p = c.add_paragraph()
        add_rich(p, "L'INTELLIGENCE ARTIFICIELLE POUR TOUS ! · SMART STUDENT 2.0", 11, WHITE, bold=True)
        p = c.add_paragraph(); p.paragraph_format.space_before = Pt(10)
        add_rich(p, title, 20, WHITE, bold=True)
        if subtitle:
            p = c.add_paragraph()
            add_rich(p, subtitle, 11.5, "D9CCF0", italic=True)
        bar = self.d.add_table(1, 1); no_borders(bar)
        bc = bar.rows[0].cells[0]; shade_cell(bc, GOLD)
        bp = bc.paragraphs[0]; bp.paragraph_format.space_after = Pt(0)
        add_rich(bp, "Comprendre. Interagir. Créer. Innover.", 10, NAVY, bold=True)
        bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if meta:
            self.space(4)
            self.kv_table(meta)
        self.space(4)

    def space(self, pt=6):
        p = self.d.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(pt)
        return p

    def h1(self, text, page_break=False):
        if page_break:
            self.page_break()
        p = self.d.add_heading(text, level=1)
        para_border(p, "bottom", GOLD, 12, 3)
        return p

    def h2(self, text):
        return self.d.add_heading(text, level=2)

    def h3(self, text):
        return self.d.add_heading(text, level=3)

    def para(self, text, size=None, color=None, bold=False, italic=False, align=None, after=None):
        p = self.d.add_paragraph()
        add_rich(p, text, size, color, bold, italic)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "justify":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        return p

    def bullets(self, items, style="List Bullet", size=None):
        for it in items:
            lvl = 0
            if isinstance(it, tuple):
                it, lvl = it
            p = self.d.add_paragraph(style="List Bullet 2" if (lvl and style == "List Bullet") else style)
            add_rich(p, it, size)
        return p

    def numbered(self, items, size=None):
        for i, it in enumerate(items, 1):
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(2)
            add_rich(p, f"{i}.", size, PURPLE, bold=True)
            add_rich(p, "\u00a0" + "\t" if False else " " + it, size)
        return p

    def page_break(self):
        p = self.d.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)
        p.paragraph_format.space_after = Pt(0)

    def table(self, headers, rows, widths=None, header_bg=NAVY, header_fg=GOLD, size=9.5, zebra=True,
              first_col_color=PURPLE, first_col_bold=True, align_center_cols=(), row_colors=None):
        t = self.d.add_table(rows=1 + len(rows), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_borders(t, "C9BFDD", 4)
        hr = t.rows[0]
        repeat_header(hr)
        for j, h in enumerate(headers):
            c = hr.cells[j]
            shade_cell(c, header_bg)
            cell_margins(c)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            add_rich(p, h, size + 0.5, header_fg, bold=True)
        for i, row in enumerate(rows, 1):
            r = t.rows[i]
            cant_split(r)
            for j, val in enumerate(row):
                c = r.cells[j]
                bg = None
                if row_colors and row_colors.get(i - 1):
                    bg = row_colors[i - 1]
                elif zebra and i % 2 == 0:
                    bg = LIGHT
                if bg:
                    shade_cell(c, bg)
                cell_margins(c)
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                lines = str(val).split("\n")
                for k, line in enumerate(lines):
                    p = c.paragraphs[0] if k == 0 else c.add_paragraph()
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    if j in align_center_cols:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    if j == 0 and first_col_color:
                        add_rich(p, line, size, first_col_color, bold=first_col_bold)
                    else:
                        add_rich(p, line, size)
        if widths:
            set_col_widths(t, widths)
        self.space(4)
        return t

    def kv_table(self, pairs, widths=(4.5, None), size=10):
        w2 = widths[1] or (self.width_cm - widths[0])
        t = self.d.add_table(rows=len(pairs), cols=2)
        table_borders(t, "C9BFDD", 4)
        for i, (k, v) in enumerate(pairs):
            a, b = t.rows[i].cells
            shade_cell(a, LIGHT)
            cell_margins(a); cell_margins(b)
            p = a.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            add_rich(p, k, size, PURPLE, bold=True)
            p = b.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            add_rich(p, v, size)
        set_col_widths(t, [widths[0], w2])
        self.space(4)
        return t

    def box(self, title, lines, bg=LIGHT, border=PURPLE, title_color=PURPLE, size=None, mono=False,
            icon=""):
        t = self.d.add_table(1, 1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.rows[0].cells[0]
        shade_cell(c, bg)
        cell_borders(c, border, 18, sides=("left",))
        cell_margins(c, 100, 100, 180, 140)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        if title:
            add_rich(p, (icon + " " if icon else "") + title, (size or self.body_size) + 0.5, title_color,
                     bold=True)
            first = False
        else:
            first = True
        if isinstance(lines, str):
            lines = lines.split("\n")
        for line in lines:
            q = p if first else c.add_paragraph()
            first = False
            q.paragraph_format.space_after = Pt(1.5)
            q.paragraph_format.line_spacing = 1.05
            if mono:
                add_rich(q, line, (size or 9), DARK, font=MONO_FONT)
            elif line.startswith("• ") or line.startswith("- "):
                q.paragraph_format.left_indent = Cm(0.45)
                q.paragraph_format.first_line_indent = Cm(-0.35)
                add_rich(q, "• ", size, border, bold=True)
                add_rich(q, line[2:], size)
            else:
                add_rich(q, line, size)
        set_col_widths(t, [self.width_cm])
        self.space(5)
        return t

    def prompt(self, text, label="PROMPT À TAPER", size=8.8):
        t = self.d.add_table(2, 1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        no_borders(t)
        a = t.rows[0].cells[0]
        b = t.rows[1].cells[0]
        shade_cell(a, NAVY)
        shade_cell(b, "F7F5FB")
        cell_borders(b, NAVY, 6)
        cell_margins(a, 30, 30, 140, 140)
        cell_margins(b, 90, 90, 160, 140)
        p = a.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_rich(p, "▶ " + label, 8, GOLD, bold=True)
        for k, line in enumerate(text.strip("\n").split("\n")):
            q = b.paragraphs[0] if k == 0 else b.add_paragraph()
            q.paragraph_format.space_after = Pt(0.5)
            q.paragraph_format.line_spacing = 1.0
            add_rich(q, line if line else " ", size, DARK, font=MONO_FONT)
        cant_split(t.rows[0])
        keep_next(a.paragraphs[0])
        set_col_widths(t, [self.width_cm])
        self.space(5)
        return t

    def banner(self, text, bg=PURPLE, fg=WHITE, size=12, sub=None):
        t = self.d.add_table(1, 1)
        no_borders(t)
        c = t.rows[0].cells[0]
        shade_cell(c, bg)
        cell_margins(c, 80, 80, 180, 180)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_rich(p, text, size, fg, bold=True)
        if sub:
            q = c.add_paragraph(); q.paragraph_format.space_after = Pt(0)
            add_rich(q, sub, size - 2.5, GOLD if bg != GOLD else NAVY)
        set_col_widths(t, [self.width_cm])
        self.space(4)
        return t

    def save(self, path, pdf=True):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.d.save(path)
        print("saved", os.path.relpath(path, ROOT))
        if pdf:
            to_pdf(path)


def to_pdf(path):
    out = os.path.dirname(path)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("  -> pdf", os.path.relpath(os.path.splitext(path)[0] + ".pdf", ROOT))
