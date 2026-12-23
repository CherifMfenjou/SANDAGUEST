#!/usr/bin/env python3
"""Moteur de génération LaTeX sobre et professionnel aux couleurs du logo AEFAS
Utilise le package aefas_doc.sty. Garantit ZÉRO occurrence de --, ---, —, –.
"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIV = os.path.join(ROOT, "livrables")

NAVY = "006B00"
NAVY2 = "004D00"
PURPLE = "006B00"
VIOLET = "006B00"
GOLD = "006B00"
GOLD_L = "F2F7F2"
LIGHT = "F6F6F6"
GREY = "5A5A5A"
DARK = "141414"
WHITE = "FFFFFF"
RED = "5A5A5A"
RED_L = "F6F6F6"
GREEN = "006B00"
GREEN_L = "F2F7F2"
BLUE_L = "F2F7F2"


def clean_dashes(text: str) -> str:
    """Élimine tous les doubles tirets (--, ---) et tirets cadratins/demi-cadratins (—, –)."""
    if not text:
        return ""
    s = str(text)
    # Horaires et plages de nombres : 08h00 – 08h45, 08h00–08h15, 15–20, 13–14
    s = re.sub(r"(\d+\s*(?:h\s*\d*)?)\s*(?:---|--|—|–)\s*(\d+)", r"\1 à \2", s)
    s = re.sub(r"(J[+-]?\d+)\s*(?:---|--|—|–|→|->)\s*(J[+-]?\d+)", r"\1 à \2", s)
    # Remplacement général des tirets longs entourés d'espaces ou collés
    s = re.sub(r"\s*(?:---|--|—|–)\s*", " : ", s)
    # Nettoyage des deux-points doubles éventuels
    s = re.sub(r":\s*:", ":", s)
    # Flèches unicode
    s = s.replace("→", r"$\rightarrow$").replace("->", r"$\rightarrow$")
    s = s.replace("≥", r"$\ge$").replace("≤", r"$\le$").replace(">=", r"$\ge$").replace("<=", r"$\le$")
    # Suppression des emojis / pictos éventuels pour sobriété LaTeX
    s = s.replace("📁", "[Dossier]").replace("├──", "+").replace("└──", "+").replace("▶", "")
    return s


def _escape_plain(txt: str) -> str:
    """Échappe les caractères spéciaux LaTeX sur un segment de texte brut."""
    txt = clean_dashes(txt)
    # Protéger les commandes math déjà insérées par clean_dashes
    math_tokens = []
    def _save_math(m):
        math_tokens.append(m.group(0))
        return f"@@MATH{len(math_tokens)-1}@@"
    txt = re.sub(r"\$[^$]+\$", _save_math, txt)

    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for old, new in replacements:
        txt = txt.replace(old, new)

    for idx, mtok in enumerate(math_tokens):
        txt = txt.replace(f"@@MATH{idx}@@", mtok)
    return txt


_MD_TOK = re.compile(r"(\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|\*[^*\n]+\*)")


def tex_rich(text: str) -> str:
    """Convertit le balisage léger (**gras**, __italique__, *italique*, `code`) en LaTeX."""
    if not text:
        return ""
    text = clean_dashes(str(text))
    out = []
    for part in _MD_TOK.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            inner = part[2:-2]
            out.append(r"\textbf{" + tex_rich(inner) + "}")
        elif part.startswith("__") and part.endswith("__"):
            inner = part[2:-2]
            out.append(r"\textit{" + tex_rich(inner) + "}")
        elif part.startswith("`") and part.endswith("`"):
            inner = part[1:-1]
            out.append(r"\texttt{" + _escape_plain(inner) + "}")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            inner = part[1:-1]
            out.append(r"\textit{" + _escape_plain(inner) + "}")
        else:
            out.append(_escape_plain(part))
    return "".join(out)


class Doc:
    """Générateur de document LaTeX compatible avec l'API de org_docx.Doc."""

    def __init__(self, short_title, landscape=False, margins=(1.8, 1.8, 1.6, 1.6), body_size=10.5):
        Doc.last_instance = self
        self.short_title = clean_dashes(short_title)
        self.landscape = landscape
        self.lines = []
        self._init_preamble()

    def _init_preamble(self):
        self.lines.append("% Document généré pour AI BOOST CAMP : SMART STUDENT 2.0 (AEFAS UY1)")
        self.lines.append(r"\documentclass[10pt,a4paper]{article}")
        self.lines.append(r"\usepackage{aefas_doc}")
        if self.landscape:
            self.lines.append(
                r"\geometry{a4paper,landscape,top=2.1cm,bottom=1.8cm,left=1.5cm,right=1.5cm,headheight=1.0cm}"
            )
        self.lines.append(r"\renewcommand{\aefasdoctitle}{" + _escape_plain(self.short_title) + "}")
        self.lines.append(r"\begin{document}")

    def raw(self, tex_str: str):
        self.lines.append(clean_dashes(tex_str))

    def cover(self, kicker, title, subtitle="", meta=None, tagline=True):
        t_str = _escape_plain(title)
        sub_str = _escape_plain(subtitle) if subtitle else _escape_plain(kicker)
        tag_str = "Comprendre. Interagir. Créer. Innover. $\\cdot$ CUTI, Université de Yaoundé I (13 et 14 novembre 2026)"
        self.lines.append(f"\\aefascover{{{t_str}}}{{{sub_str}}}{{{tag_str}}}")
        if meta:
            self.kv_table(meta)

    def space(self, pt=6):
        self.lines.append(r"\vspace{4pt}")

    def page_break(self):
        self.lines.append(r"\newpage")

    def h1(self, text, page_break=False):
        if page_break:
            self.page_break()
        clean_t = re.sub(r"^[IVXLCDM]+\.\s*", "", clean_dashes(text))
        self.lines.append(r"\section{" + _escape_plain(clean_t) + "}")

    def h2(self, text):
        clean_t = re.sub(r"^\d+(\.\d+)?\.?\s*", "", clean_dashes(text))
        self.lines.append(r"\subsection{" + _escape_plain(clean_t) + "}")

    def h3(self, text):
        self.lines.append(r"\subsubsection*{" + _escape_plain(text) + "}")

    def para(self, text, size=None, color=None, bold=False, italic=False, align=None, after=None):
        content = tex_rich(text)
        if bold:
            content = r"\textbf{" + content + "}"
        if italic:
            content = r"\textit{" + content + "}"
        if align == "center":
            self.lines.append(r"\begin{center}" + content + r"\end{center}")
        else:
            self.lines.append(content + "\n")

    def bullets(self, items, style="List Bullet", size=None):
        self.lines.append(r"\begin{itemize}")
        for it in items:
            if isinstance(it, tuple):
                it = it[0]
            it_clean = re.sub(r"^[•\-]\s*", "", str(it).strip())
            self.lines.append(r"  \item " + tex_rich(it_clean))
        self.lines.append(r"\end{itemize}")

    def numbered(self, items, size=None):
        self.lines.append(r"\begin{enumerate}")
        for it in items:
            self.lines.append(r"  \item " + tex_rich(str(it).strip()))
        self.lines.append(r"\end{enumerate}")

    def banner(self, text, bg=PURPLE, fg=WHITE, size=12, sub=None):
        t = _escape_plain(text)
        self.lines.append(r"\begin{aefasbox}[{{" + t + r"}}]")
        if sub:
            self.lines.append(r"{\small\color{aefasgrey} " + tex_rich(sub) + "}")
        else:
            self.lines.append(r"{\small\color{aefasgrey} Séquence officielle du programme AI BOOST CAMP : SMART STUDENT 2.0}")
        self.lines.append(r"\end{aefasbox}")

    def box(self, title, lines, bg=LIGHT, border=PURPLE, title_color=PURPLE, size=None, mono=False, icon=""):
        t = _escape_plain(title) if title else "Note importante"
        self.lines.append(r"\begin{aefasbox}[{{" + t + r"}}]")
        if isinstance(lines, str):
            lines = lines.split("\n")
        bullet_items = []
        for ln in lines:
            ln_s = ln.strip()
            if not ln_s:
                continue
            if ln_s.startswith("•") or ln_s.startswith("- "):
                bullet_items.append(re.sub(r"^[•\-]\s*", "", ln_s))
            else:
                if bullet_items:
                    self.bullets(bullet_items)
                    bullet_items = []
                if mono:
                    self.lines.append(r"{\ttfamily\footnotesize " + _escape_plain(ln_s) + r"}\par")
                else:
                    self.lines.append(tex_rich(ln_s) + r"\par")
        if bullet_items:
            self.bullets(bullet_items)
        self.lines.append(r"\end{aefasbox}")

    def prompt(self, text, label="PROMPT À TAPER", size=8.8):
        lbl = _escape_plain(label)
        self.lines.append(r"\begin{promptbox}[{{" + lbl + r"}}]")
        for k, ln in enumerate(str(text).strip("\n").split("\n")):
            esc = _escape_plain(ln) if ln.strip() else "~"
            self.lines.append(esc + (r"\\" if k < len(str(text).strip("\n").split("\n")) - 1 else ""))
        self.lines.append(r"\end{promptbox}")

    def kv_table(self, pairs, widths=(4.5, None), size=10):
        self.lines.append(r"\begin{center}")
        self.lines.append(r"\renewcommand{\arraystretch}{1.22}")
        self.lines.append(r"\begin{tabularx}{\textwidth}{>{\columncolor{aefaslightgrey}\bfseries\color{aefasgreen}}p{4.6cm} X}")
        self.lines.append(r"\toprule")
        for k, v in pairs:
            k_tex = tex_rich(k)
            v_tex = tex_rich(v).replace("\n", r"\newline ")
            self.lines.append(f"{k_tex} & {v_tex} \\\\ \\midrule")
        if self.lines[-1].endswith(r"\midrule"):
            self.lines[-1] = self.lines[-1][:-8] + r"\bottomrule"
        self.lines.append(r"\end{tabularx}")
        self.lines.append(r"\end{center}")

    def table(self, headers, rows, widths=None, header_bg=NAVY, header_fg=GOLD, size=9.5, zebra=True,
              first_col_color=PURPLE, first_col_bold=True, align_center_cols=(), row_colors=None):
        ncols = len(headers)
        if widths and len(widths) == ncols:
            total_w = sum(widths)
            fracs = [w / total_w for w in widths]
            col_specs = []
            for j, f in enumerate(fracs):
                # Laisser un léger espace pour tabcolsep
                w_expr = f"{f * 0.91:.3f}\\textwidth"
                if j == 0 and first_col_bold:
                    col_specs.append(f">{{\\bfseries\\raggedright\\arraybackslash}}p{{{w_expr}}}")
                else:
                    col_specs.append(f">{{\\raggedright\\arraybackslash}}p{{{w_expr}}}")
            spec_str = " ".join(col_specs)
        else:
            spec_str = " ".join(["X"] * ncols)

        font_cmd = r"\scriptsize\renewcommand{\arraystretch}{1.02}" if (size and size <= 8.8) else r"\footnotesize\renewcommand{\arraystretch}{1.22}"
        self.lines.append(r"\vspace{2pt}")
        self.lines.append("{" + font_cmd)
        self.lines.append(r"\begin{tabularx}{\textwidth}{" + spec_str + "}")
        self.lines.append(r"\toprule")
        self.lines.append(r"\rowcolor{aefasgreen}")
        hdr_cells = [r"\textcolor{white}{\textbf{" + _escape_plain(h) + "}}" for h in headers]
        self.lines.append(" & ".join(hdr_cells) + r" \\ \midrule")

        for i, row in enumerate(rows):
            row_prefix = r"\rowcolor{aefaslightgrey} " if (zebra and i % 2 == 1) else ""
            cells = []
            for j, val in enumerate(row):
                lines_cell = [tex_rich(ln.strip()) for ln in str(val).split("\n") if ln.strip()]
                cell_str = r" \newline ".join(lines_cell) if lines_cell else "~"
                if j == 0 and first_col_bold and not cell_str.startswith(r"\textbf"):
                    cell_str = r"\textbf{\color{aefasgreen}" + cell_str + "}"
                cells.append(cell_str)
            self.lines.append(row_prefix + " & ".join(cells) + r" \\ \midrule")

        if self.lines[-1].endswith(r"\midrule"):
            self.lines[-1] = self.lines[-1][:-8] + r"\bottomrule"
        self.lines.append(r"\end{tabularx}\par}")
        self.lines.append(r"\vspace{3pt}")

    def save(self, path, pdf=True):
        base = os.path.splitext(path)[0]
        tex_path = base + ".tex"
        os.makedirs(os.path.dirname(tex_path), exist_ok=True)
        full_tex = "\n".join(self.lines + [r"\end{document}", ""])
        # Ultime passe de sécurité anti-tirets
        full_tex = clean_dashes(full_tex)
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(full_tex)
        print("Saved TeX:", os.path.relpath(tex_path, ROOT))
        if pdf:
            compile_tex(tex_path)


def compile_tex(tex_path: str):
    out_dir = os.path.dirname(tex_path)
    env = os.environ.copy()
    env["TEXINPUTS"] = f".:{os.path.join(ROOT, 'build')}:{ROOT}:"
    for _ in range(2):
        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-output-directory", out_dir, tex_path],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        if res.returncode != 0:
            print(f"ERROR compiling {tex_path}:\n" + "\n".join(res.stdout.splitlines()[-30:]))
            raise RuntimeError(f"LaTeX compilation failed for {tex_path}")
    # Nettoyage des fichiers auxiliaires
    base = os.path.splitext(tex_path)[0]
    for ext in (".aux", ".log", ".out"):
        if os.path.exists(base + ext):
            os.remove(base + ext)
    print("  -> Compiled PDF:", os.path.relpath(base + ".pdf", ROOT))
