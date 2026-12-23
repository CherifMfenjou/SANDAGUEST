"""Fonctions de mise en page complémentaires pour le Jour 2 (sans modifier theme.py)."""
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from theme import (
    _blank, _header, _rect, _text, _notes,
    NAVY, NAVY2, PURPLE, VIOLET, GOLD, GOLD_L, WHITE, LIGHT, GREY, DARK, RED, GREEN, CYAN,
    TITLE_FONT, BODY_FONT, MONO_FONT
)


def filiere_case_slide(prs, title, prompt_text, trap_title, trap_points, verif_points,
                       kicker=None, notes=None, prompt_size=13, text_size=15):
    """Slide dédiée à une filière scientifique : Prompt concret à gauche + Piège IA & V.É.R.I.F. à droite."""
    s = _blank(prs)
    _header(s, title, kicker)

    # Colonne gauche : Prompt concret
    lx, lw = Inches(0.5), Inches(6.1)
    _rect(s, lx, Inches(1.45), lw, Inches(5.45), DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
    _rect(s, lx, Inches(1.45), Inches(2.5), Inches(0.42), GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, lx, Inches(1.45), Inches(2.5), Inches(0.42), "PROMPT R-C-O-I-C-F-E", 12, NAVY, True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _text(s, lx + Inches(0.18), Inches(1.98), lw - Inches(0.36), Inches(4.8),
          prompt_text, prompt_size, GOLD_L, font=MONO_FONT)

    # Colonne droite haut : Erreur typique de l'IA à repérer
    rx, rw = Inches(6.8), Inches(6.0)
    _rect(s, rx, Inches(1.45), rw, Inches(0.48), RED, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, rx, Inches(1.45), rw, Inches(0.48), "⚠  " + trap_title, 15, WHITE, True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(s, rx, Inches(1.98), rw, Inches(2.25), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, rx + Inches(0.15), Inches(2.08), rw - Inches(0.3), Inches(2.05),
          ["• " + p for p in trap_points], text_size, DARK)

    # Colonne droite bas : Réflexe V.É.R.I.F. & Outil
    _rect(s, rx, Inches(4.38), rw, Inches(0.48), GREEN, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, rx, Inches(4.38), rw, Inches(0.48), "✓  CONTRÔLE SCIENTIFIQUE & V.É.R.I.F.", 15, WHITE, True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(s, rx, Inches(4.91), rw, Inches(1.99), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    _text(s, rx + Inches(0.15), Inches(5.0), rw - Inches(0.3), Inches(1.8),
          ["• " + p for p in verif_points], text_size, DARK)

    _notes(s, notes)
    return s


def critique_case_slide(prs, title, cases, kicker=None, notes=None):
    """Affiche 2 cas d'analyse critique côte à côte (réponse IA fautive -> erreur -> correction V.É.R.I.F.).
    cases: liste de 2 tuples (badge, ai_quote, diag, fix)
    """
    s = _blank(prs)
    _header(s, title, kicker)
    for i, (badge, ai_quote, diag, fix) in enumerate(cases[:2]):
        x = Inches(0.5 + i * 6.25)
        w = Inches(5.95)
        # Bandeau titre du cas
        _rect(s, x, Inches(1.45), w, Inches(0.48), PURPLE, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, x, Inches(1.45), w, Inches(0.48), badge, 15, GOLD, True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Boîte réponse IA fautive
        _rect(s, x, Inches(2.0), w, Inches(1.65), DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, x + Inches(0.15), Inches(2.06), w - Inches(0.3), Inches(0.3),
              "🤖 Réponse brute de l'IA (FAUTIVE) :", 12, GOLD_L, True)
        _text(s, x + Inches(0.15), Inches(2.38), w - Inches(0.3), Inches(1.2),
              ai_quote, 12.5, WHITE, font=MONO_FONT)
        # Boîte Diagnostic
        _rect(s, x, Inches(3.75), w, Inches(1.45), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE, line=RED)
        _text(s, x + Inches(0.15), Inches(3.82), w - Inches(0.3), Inches(0.3),
              "✗ Diagnostic de l'erreur :", 13, RED, True)
        _text(s, x + Inches(0.15), Inches(4.12), w - Inches(0.3), Inches(1.0),
              diag, 13.5, DARK)
        # Boîte Correction V.É.R.I.F.
        _rect(s, x, Inches(5.3), w, Inches(1.6), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE, line=GREEN)
        _text(s, x + Inches(0.15), Inches(5.36), w - Inches(0.3), Inches(0.3),
              "✓ Correction par la méthode V.É.R.I.F. :", 13, GREEN, True)
        _text(s, x + Inches(0.15), Inches(5.66), w - Inches(0.3), Inches(1.18),
              fix, 13.5, DARK)
    _notes(s, notes)
    return s


def steps_slide(prs, title, steps, kicker=None, notes=None, footer_banner=None):
    """Affiche 4 à 7 étapes numérotées sous forme de bandeaux horizontaux ou grille claire.
    steps: liste de tuples (num_ou_tag, titre_etape, description)
    """
    s = _blank(prs)
    _header(s, title, kicker)
    n = len(steps)
    avail_h = Inches(4.75) if footer_banner else Inches(5.45)
    gap = Inches(0.1)
    row_h = (avail_h - gap * (n - 1)) / n
    palette = [NAVY, PURPLE, VIOLET, NAVY2]
    for i, (num, st_title, desc) in enumerate(steps):
        y = Inches(1.45) + i * (row_h + gap)
        col = palette[i % len(palette)]
        _rect(s, Inches(0.5), int(y), Inches(1.1), int(row_h), col, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, Inches(0.5), int(y), Inches(1.1), int(row_h), str(num), 18, GOLD, True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        _rect(s, Inches(1.7), int(y), Inches(11.1), int(row_h), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, Inches(1.85), int(y), Inches(3.3), int(row_h), st_title, 15, PURPLE, True,
              anchor=MSO_ANCHOR.MIDDLE)
        _text(s, Inches(5.2), int(y), Inches(7.45), int(row_h), desc, 14, DARK,
              anchor=MSO_ANCHOR.MIDDLE)
    if footer_banner:
        _rect(s, Inches(0.5), Inches(6.32), Inches(12.3), Inches(0.62), GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
        _text(s, Inches(0.7), Inches(6.32), Inches(11.9), Inches(0.62), footer_banner, 15, NAVY, True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, notes)
    return s
