"""Charte graphique partagée AI BOOST CAMP — SMART STUDENT 2.0 (python-pptx).

Couleurs reprises de l'affiche officielle : bleu nuit, violet, or, blanc.
Usage :
    from theme import *
    prs = new_deck()
    title_slide(prs, "Titre", "Sous-titre", "Jour 1")
    section_slide(prs, "MODULE 1", "Introduction à l'IA générative", "1 h 15")
    bullets_slide(prs, "Titre", ["point", ("sous-point", 1), "point"], notes="notes orateur")
    two_col_slide(prs, "Titre", "Gauche", [...], "Droite", [...])
    table_slide(prs, "Titre", ["Col1","Col2"], [["a","b"],["c","d"]])
    prompt_slide(prs, "Titre", "texte du prompt", label="PROMPT", caption="...")
    compare_prompt_slide(prs, "Titre", "prompt faible", "prompt fort")
    atelier_slide(prs, "Titre", ["consigne 1", ...], duree="20 min", livrable="...")
    cards_slide(prs, "Titre", [("Titre carte","texte"), ...])  # 2 à 6 cartes
    quote_slide(prs, "citation", "auteur")
    save(prs, "chemin.pptx")
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_AEFAS = os.path.join(ROOT, "logo_aefas.png")
LOGO_UY1 = os.path.join(ROOT, "logo_uy1.png")

NAVY = RGBColor(0x0B, 0x16, 0x40)
NAVY2 = RGBColor(0x14, 0x24, 0x5E)
PURPLE = RGBColor(0x6A, 0x1B, 0x9A)
VIOLET = RGBColor(0x8E, 0x3C, 0xC8)
GOLD = RGBColor(0xF5, 0xB7, 0x00)
GOLD_L = RGBColor(0xFF, 0xD5, 0x4F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF4, 0xF1, 0xFA)
GREY = RGBColor(0x55, 0x5B, 0x6E)
DARK = RGBColor(0x1E, 0x1E, 0x2E)
RED = RGBColor(0xC6, 0x28, 0x28)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
CYAN = RGBColor(0x00, 0xB4, 0xD8)

TITLE_FONT = "Arial Black"
BODY_FONT = "Arial"
MONO_FONT = "Consolas"

W, H = Inches(13.333), Inches(7.5)
FOOTER_TEXT = "AI BOOST CAMP · SMART STUDENT 2.0 · AEFAS – Université de Yaoundé I"


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    return prs


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.5)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        # rayon d'arrondi constant (~0,12 pouce) quelle que soit la taille
        s.adjustments[0] = min(0.5, Inches(0.12) / max(1, min(w, h)))
    return s


def _text(slide, x, y, w, h, text, size=20, color=DARK, bold=False, font=BODY_FONT,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.08)
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.italic, f.name = Pt(size), bold, italic, font
        f.color.rgb = color
    return tb


def _notes(slide, notes):
    if notes:
        slide.notes_slide.notes_text_frame.text = notes


def _logos(slide, dark=True):
    try:
        slide.shapes.add_picture(LOGO_AEFAS, Inches(12.25), Inches(0.18), height=Inches(0.75))
    except Exception:
        pass


def _header(slide, title, kicker=None):
    _rect(slide, 0, 0, W, H, WHITE)
    _rect(slide, 0, 0, W, Inches(1.15), NAVY)
    _rect(slide, 0, Inches(1.15), W, Inches(0.07), GOLD)
    if kicker:
        _text(slide, Inches(0.5), Inches(0.08), Inches(11), Inches(0.35), kicker.upper(), 12, GOLD, True)
        _text(slide, Inches(0.5), Inches(0.36), Inches(11.6), Inches(0.75), title, 26, WHITE, True, TITLE_FONT,
              anchor=MSO_ANCHOR.MIDDLE)
    else:
        _text(slide, Inches(0.5), Inches(0.15), Inches(11.6), Inches(0.9), title, 28, WHITE, True, TITLE_FONT,
              anchor=MSO_ANCHOR.MIDDLE)
    _logos(slide)
    # footer
    _rect(slide, 0, Inches(7.12), W, Inches(0.38), LIGHT)
    _text(slide, Inches(0.5), Inches(7.14), Inches(10), Inches(0.32), FOOTER_TEXT, 10, GREY)
    num = len(slide.part.package.presentation_part.presentation.slides._sldIdLst)
    _text(slide, Inches(12.0), Inches(7.14), Inches(0.9), Inches(0.32), str(num), 10, PURPLE, True,
          align=PP_ALIGN.RIGHT)


def title_slide(prs, title, subtitle="", tag="", notes=None):
    s = _blank(prs)
    _rect(s, 0, 0, W, H, NAVY)
    _rect(s, 0, Inches(5.4), W, Inches(2.1), PURPLE)
    _rect(s, 0, Inches(5.35), W, Inches(0.08), GOLD)
    try:
        s.shapes.add_picture(LOGO_AEFAS, Inches(0.5), Inches(0.4), height=Inches(1.2))
        s.shapes.add_picture(LOGO_UY1, Inches(11.6), Inches(0.4), height=Inches(1.2))
    except Exception:
        pass
    _text(s, Inches(1), Inches(0.55), Inches(11.3), Inches(0.5),
          "L'AEFAS & ses clubs académiques présentent", 16, GOLD_L, True, align=PP_ALIGN.CENTER)
    _text(s, Inches(0.5), Inches(1.6), Inches(12.3), Inches(1.3), "AI BOOST CAMP", 66, GOLD, True, TITLE_FONT,
          align=PP_ALIGN.CENTER)
    _text(s, Inches(0.5), Inches(2.85), Inches(12.3), Inches(0.6), "L'INTELLIGENCE ARTIFICIELLE POUR TOUS !",
          24, WHITE, True, align=PP_ALIGN.CENTER)
    _text(s, Inches(0.8), Inches(3.6), Inches(11.7), Inches(1.6), title, 34, WHITE, True, TITLE_FONT,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        _text(s, Inches(0.8), Inches(5.55), Inches(11.7), Inches(0.9), subtitle, 20, WHITE, align=PP_ALIGN.CENTER)
    _text(s, Inches(0.8), Inches(6.5), Inches(11.7), Inches(0.6),
          tag or "SMART STUDENT 2.0 · CUTI – Université de Yaoundé I", 16, GOLD_L, True, align=PP_ALIGN.CENTER)
    _notes(s, notes)
    return s


def section_slide(prs, kicker, title, duree="", objectives=None, notes=None):
    s = _blank(prs)
    _rect(s, 0, 0, W, H, PURPLE)
    _rect(s, 0, 0, Inches(0.35), H, GOLD)
    _text(s, Inches(1), Inches(1.3), Inches(11), Inches(0.7), kicker.upper(), 26, GOLD, True)
    _text(s, Inches(1), Inches(2.0), Inches(11.3), Inches(1.8), title, 42, WHITE, True, TITLE_FONT,
          anchor=MSO_ANCHOR.TOP)
    y = Inches(4.0)
    if duree:
        _text(s, Inches(1), y - Inches(0.2), Inches(6), Inches(0.5), "⏱  " + duree, 20, GOLD_L, True)
        y += Inches(0.45)
    if objectives:
        _text(s, Inches(1), y, Inches(11.3), Inches(2.6), ["▸ " + o for o in objectives], 18, WHITE)
    try:
        s.shapes.add_picture(LOGO_AEFAS, Inches(12.0), Inches(0.3), height=Inches(1.0))
    except Exception:
        pass
    _notes(s, notes)
    return s


def bullets_slide(prs, title, bullets, kicker=None, notes=None, size=22):
    """bullets: list of str or (str, level)."""
    s = _blank(prs)
    _header(s, title, kicker)
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(11.9), Inches(5.5))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for b in bullets:
        txt, lvl = (b, 0) if isinstance(b, str) else b
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(8 if lvl == 0 else 4)
        r1 = p.add_run()
        r1.text = ("■  " if lvl == 0 else "      –  ")
        r1.font.size = Pt(size - 6 if lvl == 0 else size - 4)
        r1.font.color.rgb = GOLD if lvl == 0 else VIOLET
        r1.font.name = BODY_FONT
        # support "Gras : suite"
        if lvl == 0 and " : " in txt and len(txt.split(" : ")[0]) < 45:
            head, tail = txt.split(" : ", 1)
            r = p.add_run(); r.text = head + " : "
            r.font.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVY; r.font.name = BODY_FONT
            r = p.add_run(); r.text = tail
            r.font.size = Pt(size); r.font.color.rgb = DARK; r.font.name = BODY_FONT
        else:
            r = p.add_run(); r.text = txt
            r.font.size = Pt(size if lvl == 0 else size - 3)
            r.font.color.rgb = DARK if lvl == 0 else GREY
            r.font.name = BODY_FONT
    _notes(s, notes)
    return s


def two_col_slide(prs, title, left_title, left, right_title, right, kicker=None, notes=None,
                  left_color=NAVY, right_color=PURPLE, size=18):
    s = _blank(prs)
    _header(s, title, kicker)
    for i, (t, items, col) in enumerate([(left_title, left, left_color), (right_title, right, right_color)]):
        x = Inches(0.6 + i * 6.2)
        _rect(s, x, Inches(1.5), Inches(5.9), Inches(0.6), col, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, x, Inches(1.5), Inches(5.9), Inches(0.6), t, 20, WHITE, True, align=PP_ALIGN.CENTER,
              anchor=MSO_ANCHOR.MIDDLE)
        _rect(s, x, Inches(2.2), Inches(5.9), Inches(4.75), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, x + Inches(0.15), Inches(2.35), Inches(5.6), Inches(4.5), ["• " + it for it in items], size, DARK)
    _notes(s, notes)
    return s


def table_slide(prs, title, headers, rows, kicker=None, notes=None, col_widths=None, size=14):
    s = _blank(prs)
    _header(s, title, kicker)
    n_rows, n_cols = len(rows) + 1, len(headers)
    top = Inches(1.5)
    height = min(Inches(5.45), Inches(0.5) * n_rows)
    gt = s.shapes.add_table(n_rows, n_cols, Inches(0.5), top, Inches(12.3), height).table
    if col_widths:
        tot = sum(col_widths)
        for i, cw in enumerate(col_widths):
            gt.columns[i].width = int(Inches(12.3) * cw / tot)
    for j, h in enumerate(headers):
        c = gt.cell(0, j); c.text = h
        c.fill.solid(); c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]
        p.runs[0].font.bold = True; p.runs[0].font.size = Pt(size + 1)
        p.runs[0].font.color.rgb = GOLD; p.runs[0].font.name = BODY_FONT
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            c = gt.cell(i, j); c.text = str(val)
            c.fill.solid(); c.fill.fore_color.rgb = LIGHT if i % 2 else WHITE
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size); r.font.color.rgb = DARK; r.font.name = BODY_FONT
                    if j == 0:
                        r.font.bold = True; r.font.color.rgb = PURPLE
    _notes(s, notes)
    return s


def prompt_slide(prs, title, prompt, label="PROMPT", caption=None, kicker=None, notes=None, size=16):
    s = _blank(prs)
    _header(s, title, kicker)
    box_h = Inches(4.6) if caption else Inches(5.3)
    _rect(s, Inches(0.6), Inches(1.5), Inches(12.1), box_h, DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
    _rect(s, Inches(0.6), Inches(1.5), Inches(1.9), Inches(0.45), GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(0.6), Inches(1.5), Inches(1.9), Inches(0.45), label, 13, NAVY, True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    _text(s, Inches(0.85), Inches(2.05), Inches(11.6), box_h - Inches(0.65), prompt, size, GOLD_L, font=MONO_FONT)
    if caption:
        _text(s, Inches(0.6), Inches(6.25), Inches(12.1), Inches(0.8), "💡 " + caption, 16, PURPLE, True)
    _notes(s, notes)
    return s


def compare_prompt_slide(prs, title, weak, strong, kicker=None, notes=None, size=14):
    s = _blank(prs)
    _header(s, title, kicker)
    _rect(s, Inches(0.5), Inches(1.5), Inches(4.0), Inches(0.55), RED, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(0.5), Inches(1.5), Inches(4.0), Inches(0.55), "✗  PROMPT FAIBLE", 18, WHITE, True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(s, Inches(0.5), Inches(2.15), Inches(4.0), Inches(4.8), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(0.7), Inches(2.3), Inches(3.6), Inches(4.5), weak, size + 4, DARK, font=MONO_FONT)
    _rect(s, Inches(4.8), Inches(1.5), Inches(8.0), Inches(0.55), GREEN, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(4.8), Inches(1.5), Inches(8.0), Inches(0.55), "✓  PROMPT PROFESSIONNEL", 18, WHITE, True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(s, Inches(4.8), Inches(2.15), Inches(8.0), Inches(4.8), DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(5.0), Inches(2.3), Inches(7.6), Inches(4.5), strong, size, GOLD_L, font=MONO_FONT)
    _notes(s, notes)
    return s


def atelier_slide(prs, title, consignes, duree="", livrable="", outils="", kicker="ATELIER PRATIQUE", notes=None,
                  size=18):
    s = _blank(prs)
    _header(s, title, kicker)
    _rect(s, Inches(0.5), Inches(1.45), Inches(8.3), Inches(5.55), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, Inches(0.7), Inches(1.55), Inches(8), Inches(0.5), "🛠  CONSIGNES", 18, PURPLE, True)
    _text(s, Inches(0.7), Inches(2.05), Inches(7.9), Inches(4.9),
          [f"{i}. {c}" for i, c in enumerate(consignes, 1)], size, DARK)
    y = Inches(1.45)
    for lab, val, col in [("⏱  DURÉE", duree, NAVY), ("🧰  OUTILS", outils, PURPLE), ("📦  LIVRABLE", livrable, GOLD)]:
        if not val:
            continue
        hh = Inches(1.0) if lab.endswith("DURÉE") else Inches(2.1)
        _rect(s, Inches(9.0), y, Inches(3.8), hh, col, MSO_SHAPE.ROUNDED_RECTANGLE)
        fg = NAVY if col == GOLD else WHITE
        _text(s, Inches(9.15), y + Inches(0.08), Inches(3.5), Inches(0.4), lab, 14, fg, True)
        _text(s, Inches(9.15), y + Inches(0.45), Inches(3.5), hh - Inches(0.5), val, 15, fg)
        y += hh + Inches(0.15)
    _notes(s, notes)
    return s


def cards_slide(prs, title, cards, kicker=None, notes=None, size=15):
    s = _blank(prs)
    _header(s, title, kicker)
    n = len(cards)
    cols = 3 if n in (3, 5, 6) else (2 if n in (2, 4) else min(n, 4))
    rows = (n + cols - 1) // cols
    gw, gh = Inches(12.3), Inches(5.5)
    cw = (gw - Inches(0.25) * (cols - 1)) / cols
    ch = (gh - Inches(0.25) * (rows - 1)) / rows
    palette = [NAVY, PURPLE, VIOLET, NAVY2]
    for i, (t, body) in enumerate(cards):
        r, c = divmod(i, cols)
        x = Inches(0.5) + c * (cw + Inches(0.25))
        y = Inches(1.45) + r * (ch + Inches(0.25))
        col = palette[i % len(palette)]
        _rect(s, int(x), int(y), int(cw), int(ch), col, MSO_SHAPE.ROUNDED_RECTANGLE)
        _rect(s, int(x), int(y), int(cw), Inches(0.09), GOLD)
        _text(s, int(x + Inches(0.15)), int(y + Inches(0.15)), int(cw - Inches(0.3)), Inches(0.6), t, size + 4, GOLD,
              True)
        _text(s, int(x + Inches(0.15)), int(y + Inches(0.75)), int(cw - Inches(0.3)), int(ch - Inches(0.85)), body,
              size, WHITE)
    _notes(s, notes)
    return s


def quote_slide(prs, quote, author="", notes=None):
    s = _blank(prs)
    _rect(s, 0, 0, W, H, NAVY)
    _text(s, Inches(0.8), Inches(0.6), Inches(2), Inches(1.5), "“", 120, GOLD, True, TITLE_FONT)
    _text(s, Inches(1.3), Inches(2.0), Inches(10.7), Inches(3.2), quote, 32, WHITE, True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    if author:
        _text(s, Inches(1.3), Inches(5.4), Inches(10.7), Inches(0.6), "— " + author, 20, GOLD_L,
              align=PP_ALIGN.CENTER)
    _notes(s, notes)
    return s


def save(prs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    prs.save(path)
    print("saved", path, len(prs.slides), "slides")
