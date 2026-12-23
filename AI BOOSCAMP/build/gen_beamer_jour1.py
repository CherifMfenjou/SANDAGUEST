# -*- coding: utf-8 -*-
"""Générateur du fichier LaTeX Beamer pour le JOUR 1 à partir de deck_jour1.py.
Respecte strictement la charte sobre AEFAS (aefas_beamer.sty) et l'interdiction absolue
des doubles tirets (-- / ---) et des tirets cadratins/demi-cadratins (— / –).
"""
import os
import re
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_TEX = os.path.join(
    ROOT,
    "livrables",
    "02_Presentations",
    "AIBC_Jour1_Comprendre_IA_Prompt_Engineering.tex",
)

slides_tex = []


def clean_dashes(text: str) -> str:
    if not text:
        return ""
    # Replace "--- PROMPT A : ... ---"
    text = re.sub(r"---\s*(.*?)\s*---", r"[\1]", text)
    # Replace box drawing lines
    text = re.sub(r"─+", "", text)
    # Replace time or year or number intervals: "08h00 – 08h45", "1950 – 1956", "08h00–08h45"
    text = re.sub(
        r"(\b\d{1,4}(?:h\d{0,2})?)\s*[—–-]{1,3}\s*(\d{1,4}(?:h\d{0,2})?\b)",
        r"\1 à \2",
        text,
    )
    # Single letter acronym definitions like "V — VÉRIFIER"
    text = re.sub(r"^([A-ZÉÈÀ])\s*[—–]\s*", r"\1 : ", text)
    # Replace " — " or " – " with " : "
    text = re.sub(r"\s+[—–]\s+", " : ", text)
    # Any remaining — or –
    text = text.replace("—", " : ").replace("–", " : ")
    # Any remaining -- or ---
    text = re.sub(r"-{2,}", " : ", text)
    return text


UNICODE_MAP = {
    "⊃": r"$\supset$",
    "➔": r"$\rightarrow$",
    "->": r"$\rightarrow$",
    "↔": r"$\leftrightarrow$",
    "≈": r"$\approx$",
    "≥": r"$\ge$",
    "≤": r"$\le$",
    "✓": r"\textbf{[+]}",
    "✗": r"\textbf{[x]}",
    "★": r"$\star$",
    "🔍": "",
    "🎙️": "",
    "🎙": "",
    "💡": "",
    "🛠": "",
    "⏱": "",
    "🧰": "",
    "📦": "",
    "Ω": r"$\Omega$",
    "ρ": r"$\rho$",
    "ε0": r"$\varepsilon_0$",
    "ε": r"$\varepsilon$",
    "μ0": r"$\mu_0$",
    "μ": r"$\mu$",
    "∂": r"$\partial$",
    "λ": r"$\lambda$",
    "γ": r"$\gamma$",
    "°": r"$^\circ$",
    "·": r"$\cdot$",
    "•": r"\textbullet{}",
    "\u00a0": " ",
}


def tex_escape(text: str) -> str:
    if not text:
        return ""
    text = clean_dashes(str(text))
    placeholders = {}

    def put_ph(val):
        key = f"ZXQPH{len(placeholders)}QXZ"
        placeholders[key] = val
        return key

    for k, v in UNICODE_MAP.items():
        if k in text:
            text = text.replace(k, put_ph(v))

    text = text.replace("\\", put_ph(r"\textbackslash{}"))
    text = text.replace("&", r"\&")
    text = text.replace("%", r"\%")
    text = text.replace("$", r"\$")
    text = text.replace("#", r"\#")
    text = text.replace("_", r"\_")
    text = text.replace("{", r"\{")
    text = text.replace("}", r"\}")
    text = text.replace("~", put_ph(r"\textasciitilde{}"))
    text = text.replace("^", put_ph(r"\^{}"))

    for k, v in placeholders.items():
        text = text.replace(k, v)

    text = re.sub(r"  +", " ", text)
    return text.strip()


def format_bullet_text(txt: str) -> str:
    escaped = tex_escape(txt)
    if " : " in escaped:
        head, tail = escaped.split(" : ", 1)
        if len(head) < 55 and not head.startswith("["):
            return f"\\textbf{{\\color{{aefasgreen}}{head} :}} {tail}"
    return escaped


def mock_new_deck():
    return object()


def mock_title_slide(prs, title, subtitle="", tag="", notes=None):
    t = tex_escape(title.replace("\n", " "))
    sub = tex_escape(subtitle.replace("\n", " "))
    tg = tex_escape(tag)
    slide = f"""% Slide 1 : Titre
\\begin{{frame}}[plain]
  \\vspace{{0.3cm}}
  \\begin{{columns}}[c,totalwidth=\\textwidth]
    \\begin{{column}}{{0.18\\textwidth}}
      \\includegraphics[height=1.25cm]{{logo_aefas.png}}
    \\end{{column}}
    \\begin{{column}}{{0.64\\textwidth}}
      \\centering
      {{\\scriptsize\\bfseries\\color{{aefasgrey}}ASSOCIATION DES ÉTUDIANTS DE LA FACULTÉ DES SCIENCES (AEFAS)}}\\\\[0.08cm]
      {{\\scriptsize\\color{{aefasgrey}}Université de Yaoundé I $\\cdot$ Département d'Informatique \\& Clubs Académiques}}
    \\end{{column}}
    \\begin{{column}}{{0.18\\textwidth}}
      \\raggedleft
      \\includegraphics[height=1.25cm]{{logo_uy1.png}}
    \\end{{column}}
  \\end{{columns}}
  \\vspace{{0.35cm}}
  {{\\color{{aefasgreen}}\\rule{{\\textwidth}}{{1.2pt}}}}\\\\[0.35cm]
  \\begin{{center}}
    {{\\footnotesize\\bfseries\\color{{aefasgreen}}AI BOOST CAMP : SMART STUDENT 2.0 $\\cdot$ L'IA POUR TOUS}}\\\\[0.22cm]
    {{\\Large\\bfseries\\color{{aefasblack}}{t}}}\\\\[0.25cm]
    {{\\small\\color{{aefasgrey}}{sub}}}\\\\[0.35cm]
    \\begin{{aefasbox}}[Informations pratiques de la session]
      \\centering
      \\textbf{{{tg}}}\\\\
      Public : Étudiants de toutes les filières de la Faculté des Sciences (Licence 1 à Master 2)
    \\end{{aefasbox}}
  \\end{{center}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_section_slide(prs, kicker, title, duree="", objectives=None, notes=None):
    k = tex_escape(kicker)
    t = tex_escape(title.replace("\n", " "))
    d = tex_escape(duree)
    objs = objectives or []
    items = "\n".join(f"            \\item {tex_escape(o)}" for o in objs)
    obj_block = f"\\begin{{itemize}}\\setlength\\itemsep{{2pt}}\n{items}\n          \\end{{itemize}}"
    slide = f"""% Section : {k}
\\moduleslide{{{k}}}{{{t}}}{{{d}}}{{%
{obj_block}%
}}"""
    slides_tex.append(slide)


def mock_bullets_slide(prs, title, bullets, kicker=None, notes=None, size=22):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    lines = []
    in_sub = False
    for b in bullets:
        txt, lvl = (b, 0) if isinstance(b, str) else b
        if lvl > 0 and not in_sub:
            lines.append("    \\begin{itemize}\\scriptsize\\setlength\\itemsep{2pt}")
            in_sub = True
        elif lvl == 0 and in_sub:
            lines.append("    \\end{itemize}")
            in_sub = False
        if lvl == 0:
            lines.append(f"    \\item {format_bullet_text(txt)}")
        else:
            lines.append(f"      \\item {tex_escape(txt)}")
    if in_sub:
        lines.append("    \\end{itemize}")
    body = "\n".join(lines)
    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\footnotesize
  \\begin{{itemize}}\\setlength\\itemsep{{4pt}}
{body}
  \\end{{itemize}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_two_col_slide(
    prs,
    title,
    left_title,
    left,
    right_title,
    right,
    kicker=None,
    notes=None,
    left_color=None,
    right_color=None,
    size=18,
):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    lt = tex_escape(left_title)
    rt = tex_escape(right_title)

    def fmt_list(items):
        out = []
        in_sub = False
        for it in items:
            raw = str(it)
            is_indented = raw.startswith("  ")
            s = raw.strip()
            if s.startswith("• "):
                s = s[2:].strip()
            if is_indented and not in_sub:
                out.append("          \\begin{itemize}\\scriptsize\\setlength\\itemsep{1.5pt}")
                in_sub = True
            elif not is_indented and in_sub:
                out.append("          \\end{itemize}")
                in_sub = False
            out.append(f"          \\item {format_bullet_text(s)}")
        if in_sub:
            out.append("          \\end{itemize}")
        return "\n".join(out)

    l_items = fmt_list(left)
    r_items = fmt_list(right)

    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\begin{{columns}}[T,totalwidth=\\textwidth]
    \\begin{{column}}{{0.485\\textwidth}}
      \\begin{{neutralbox}}[{lt}]
        \\begin{{itemize}}\\setlength\\itemsep{{2.5pt}}
{l_items}
        \\end{{itemize}}
      \\end{{neutralbox}}
    \\end{{column}}
    \\begin{{column}}{{0.485\\textwidth}}
      \\begin{{aefasbox}}[{rt}]
        \\begin{{itemize}}\\setlength\\itemsep{{2.5pt}}
{r_items}
        \\end{{itemize}}
      \\end{{aefasbox}}
    \\end{{column}}
  \\end{{columns}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_cards_slide(prs, title, cards, kicker=None, notes=None, size=15):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    n = len(cards)
    mid = (n + 1) // 2
    left_cards = cards[:mid]
    right_cards = cards[mid:]
    vsp = "0.03cm" if n >= 6 else "0.08cm"

    def render_card_col(card_list, use_green=False):
        blocks = []
        for idx, (ct, cb) in enumerate(card_list):
            ct_e = tex_escape(ct)
            cb_lines = [tex_escape(line) for line in cb.split("\n") if line.strip()]
            cb_e = "\\\\".join(cb_lines)
            box_env = (
                "aefasbox"
                if (idx % 2 == 0 and use_green) or (idx % 2 == 1 and not use_green)
                else "neutralbox"
            )
            blocks.append(
                f"      \\begin{{{box_env}}}[{ct_e}]\n        {cb_e}\n      \\end{{{box_env}}}"
            )
        return f"\n      \\vspace{{{vsp}}}\n".join(blocks)

    l_col = render_card_col(left_cards, use_green=True)
    r_col = render_card_col(right_cards, use_green=False)

    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\begin{{columns}}[T,totalwidth=\\textwidth]
    \\begin{{column}}{{0.485\\textwidth}}
{l_col}
    \\end{{column}}
    \\begin{{column}}{{0.485\\textwidth}}
{r_col}
    \\end{{column}}
  \\end{{columns}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_table_slide(prs, title, headers, rows, kicker=None, notes=None, col_widths=None, size=14):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    n_cols = len(headers)
    if col_widths and len(col_widths) == n_cols:
        tot = sum(col_widths)
        fracs = [cw / tot for cw in col_widths]
        col_specs = [
            f">{{\\raggedright\\arraybackslash}}p{{{f * 0.92:.3f}\\textwidth}}"
            for f in fracs
        ]
        col_spec_str = "".join(col_specs)
        tab_begin = f"\\begin{{tabular}}{{{col_spec_str}}}"
        tab_end = "\\end{tabular}"
    else:
        col_spec_str = "l" + "X" * (n_cols - 1)
        tab_begin = f"\\begin{{tabularx}}{{\\textwidth}}{{{col_spec_str}}}"
        tab_end = "\\end{tabularx}"

    hdr_cells = " & ".join(f"\\textbf{{\\color{{aefasgreen}}{tex_escape(h)}}}" for h in headers)
    row_lines = []
    total_chars = 0
    for r in rows:
        cells = []
        for j, val in enumerate(r):
            total_chars += len(str(val))
            v_parts = [tex_escape(p) for p in str(val).split("\n") if p.strip()]
            v_str = " \\newline ".join(v_parts)
            if j == 0:
                v_str = f"\\textbf{{{v_str}}}"
            cells.append(v_str)
        row_lines.append("      " + " & ".join(cells) + " \\\\")
    rows_body = "\n      \\midrule\n".join(row_lines)

    is_dense = len(rows) >= 8 or n_cols >= 5 or total_chars > 850
    font_cmd = "\\tiny" if is_dense else "\\scriptsize"
    stretch = "1.04" if is_dense else "1.12"

    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  {font_cmd}
  \\renewcommand{{\\arraystretch}}{{{stretch}}}
  \\setlength{{\\tabcolsep}}{{3.5pt}}
  {tab_begin}
      \\toprule
      {hdr_cells} \\\\
      \\midrule
{rows_body}
      \\bottomrule
  {tab_end}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_prompt_slide(prs, title, prompt, label="PROMPT", caption=None, kicker=None, notes=None, size=16):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    lab = tex_escape(label)
    p_lines = [tex_escape(line) for line in prompt.split("\n") if line.strip()]
    total_len = sum(len(x) for x in p_lines)
    line_sep = "\\\\[1pt]\n    " if (len(p_lines) >= 6 or total_len > 650) else "\\\\[2pt]\n    "
    vsp = "0.02cm" if (len(p_lines) >= 6 or total_len > 650) else "0.08cm"
    p_body = line_sep.join(p_lines)
    cap_block = ""
    if caption:
        cap_block = f"""  \\vspace{{{vsp}}}
  \\begin{{aefasbox}}[Point méthodologique à retenir]
    {tex_escape(caption)}
  \\end{{aefasbox}}"""
    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\begin{{promptbox}}[{lab}]
    {p_body}
  \\end{{promptbox}}
{cap_block}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_compare_prompt_slide(prs, title, weak, strong, kicker=None, notes=None, size=14):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    w_lines = [tex_escape(line) for line in weak.split("\n") if line.strip()]
    s_lines = [tex_escape(line) for line in strong.split("\n") if line.strip()]
    w_body = "\\\\[2pt]\n        ".join(w_lines)
    s_body = "\\\\[2pt]\n        ".join(s_lines)

    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\begin{{columns}}[T,totalwidth=\\textwidth]
    \\begin{{column}}{{0.34\\textwidth}}
      \\begin{{neutralbox}}[Prompt faible (à éviter)]
        {w_body}
      \\end{{neutralbox}}
    \\end{{column}}
    \\begin{{column}}{{0.63\\textwidth}}
      \\begin{{aefasbox}}[Prompt professionnel structuré (R-C-O-I-C-F-E)]
        {s_body}
      \\end{{aefasbox}}
    \\end{{column}}
  \\end{{columns}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_atelier_slide(
    prs,
    title,
    consignes,
    duree="",
    livrable="",
    outils="",
    kicker="ATELIER PRATIQUE",
    notes=None,
    size=18,
):
    t = tex_escape(title)
    k = tex_escape(kicker) if kicker else ""
    sub = f"\\framesubtitle{{{k}}}" if k else ""
    c_items = []
    in_sub = False
    for c in consignes:
        raw = str(c)
        is_indented = raw.startswith("  ")
        s = raw.strip()
        if s.startswith("• "):
            s = s[2:].strip()
        if is_indented and not in_sub:
            c_items.append("          \\begin{itemize}\\scriptsize\\setlength\\itemsep{1.5pt}")
            in_sub = True
        elif not is_indented and in_sub:
            c_items.append("          \\end{itemize}")
            in_sub = False
        c_items.append(f"          \\item {format_bullet_text(s)}")
    if in_sub:
        c_items.append("          \\end{itemize}")
    c_body = "\n".join(c_items)

    slide = f"""\\begin{{frame}}{{{t}}}
  {sub}
  \\begin{{columns}}[T,totalwidth=\\textwidth]
    \\begin{{column}}{{0.64\\textwidth}}
      \\begin{{neutralbox}}[Consignes étape par étape]
        \\begin{{enumerate}}\\setlength\\itemsep{{2.5pt}}
{c_body}
        \\end{{enumerate}}
      \\end{{neutralbox}}
    \\end{{column}}
    \\begin{{column}}{{0.33\\textwidth}}
      \\begin{{aefasbox}}[Durée indicative]
        \\textbf{{{tex_escape(duree)}}}
      \\end{{aefasbox}}
      \\vspace{{0.1cm}}
      \\begin{{neutralbox}}[Outils mobilisés]
        {tex_escape(outils)}
      \\end{{neutralbox}}
      \\vspace{{0.1cm}}
      \\begin{{aefasbox}}[Livrable Portfolio]
        {tex_escape(livrable)}
      \\end{{aefasbox}}
    \\end{{column}}
  \\end{{columns}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_quote_slide(prs, quote, author="", notes=None):
    q_lines = [tex_escape(line) for line in quote.split("\n") if line.strip()]
    q_body = "\\\\[0.15cm]\n      ".join(q_lines)
    auth = tex_escape(author)
    slide = f"""\\begin{{frame}}[plain]
  \\vspace{{0.8cm}}
  \\begin{{center}}
    \\includegraphics[height=1.25cm]{{logo_aefas.png}}\\hspace{{0.6cm}}\\includegraphics[height=1.25cm]{{logo_uy1.png}}\\\\[0.35cm]
    {{\\color{{aefasgreen}}\\rule{{0.75\\textwidth}}{{1.0pt}}}}\\\\[0.4cm]
    \\begin{{minipage}}{{0.85\\textwidth}}
      \\centering
      {{\\large\\bfseries\\color{{aefasblack}}
      {q_body}
      }}
    \\end{{minipage}}\\\\[0.45cm]
    {{\\color{{aefasgreen}}\\rule{{0.45\\textwidth}}{{0.6pt}}}}\\\\[0.3cm]
    \\begin{{minipage}}{{0.85\\textwidth}}
      \\begin{{aefasbox}}[Clôture du Jour 1 $\\cdot$ Cap sur le Jour 2]
        \\centering
        \\textbf{{{auth}}}
      \\end{{aefasbox}}
    \\end{{minipage}}
  \\end{{center}}
\\end{{frame}}"""
    slides_tex.append(slide)


def mock_save(prs, path):
    pass


def main():
    mock_theme = types.ModuleType("theme")
    mock_theme.ROOT = ROOT
    mock_theme.NAVY = "NAVY"
    mock_theme.NAVY2 = "NAVY2"
    mock_theme.PURPLE = "PURPLE"
    mock_theme.VIOLET = "VIOLET"
    mock_theme.GOLD = "GOLD"
    mock_theme.GOLD_L = "GOLD_L"
    mock_theme.WHITE = "WHITE"
    mock_theme.LIGHT = "LIGHT"
    mock_theme.GREY = "GREY"
    mock_theme.DARK = "DARK"
    mock_theme.RED = "RED"
    mock_theme.GREEN = "GREEN"
    mock_theme.CYAN = "CYAN"
    mock_theme.new_deck = mock_new_deck
    mock_theme.title_slide = mock_title_slide
    mock_theme.section_slide = mock_section_slide
    mock_theme.bullets_slide = mock_bullets_slide
    mock_theme.two_col_slide = mock_two_col_slide
    mock_theme.cards_slide = mock_cards_slide
    mock_theme.table_slide = mock_table_slide
    mock_theme.prompt_slide = mock_prompt_slide
    mock_theme.compare_prompt_slide = mock_compare_prompt_slide
    mock_theme.atelier_slide = mock_atelier_slide
    mock_theme.quote_slide = mock_quote_slide
    mock_theme.save = mock_save

    sys.modules["theme"] = mock_theme
    sys.path.insert(0, os.path.join(ROOT, "build"))
    import deck_jour1

    deck_jour1.build_deck()

    header = """% Présentation Beamer officielle : JOUR 1
% AI BOOST CAMP : SMART STUDENT 2.0 (AEFAS, Université de Yaoundé I, 13 novembre 2026)
% Sobriété académique aux couleurs du logo AEFAS, zéro tiret double ou cadratin.
\\documentclass[aspectratio=169,10pt]{beamer}
\\usepackage{aefas_beamer}

\\title{JOUR 1 : Comprendre l'IA \\& Maîtriser le Prompt Engineering}
\\subtitle{De l'utilisation occasionnelle à la maîtrise méthodique, critique et scientifique}
\\author{AEFAS $\\cdot$ Faculté des Sciences $\\cdot$ Université de Yaoundé I}
\\date{Vendredi 13 novembre 2026}

\\begin{document}
"""
    footer = "\n\\end{document}\n"
    full_tex = header + "\n\n".join(slides_tex) + footer
    # Final safety pass: ensure zero --, ---, —, – anywhere
    full_tex = full_tex.replace("—", " : ").replace("–", " : ")
    full_tex = re.sub(r"-{2,}", " : ", full_tex)

    os.makedirs(os.path.dirname(OUT_TEX), exist_ok=True)
    with open(OUT_TEX, "w", encoding="utf-8") as f:
        f.write(full_tex)
    print(f"Generated {OUT_TEX} with {len(slides_tex)} slides.")


if __name__ == "__main__":
    main()
