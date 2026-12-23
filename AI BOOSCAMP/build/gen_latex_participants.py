"""Convertisseur et générateur LaTeX complet pour :
- livrables/04_Supports_Participants/ (5 fichiers .tex/.pdf + .csv + .md)
- livrables/05_Evaluation/ (3 fichiers .tex/.pdf + .xlsx)

Utilise le style institutionnel sobre `build/aefas_doc.sty` (couleurs AEFAS #006B00, #141414, #5A5A5A)
et garantit ZÉRO occurrence de `--`, `---`, `—` ou `–`.
"""
import os
import re
import glob
import shutil
import subprocess
import sys
import types
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_DIR = os.path.join(ROOT, "build")
sys.path.insert(0, BUILD_DIR)


# Mock docx, qrcode et openpyxl pour ne dépendre que de la bibliothèque standard Python
class _DummyMod(types.ModuleType):
    def __getattr__(self, name):
        return _DummyMod(name)

    def __call__(self, *args, **kwargs):
        return _DummyMod("call")


for mod_name in (
    "docx",
    "docx.enum",
    "docx.enum.section",
    "docx.enum.table",
    "docx.enum.text",
    "docx.oxml",
    "docx.oxml.ns",
    "docx.shared",
    "qrcode",
    "qrcode.constants",
    "openpyxl",
    "openpyxl.styles",
    "openpyxl.utils",
):
    sys.modules[mod_name] = _DummyMod(mod_name)

import docs_kit


# ============================================================================
# 1. NETTOYAGE STRICT DES TIRETS DOUBLES / CADRATINS / DEMI-CADRATINS
# ============================================================================
def clean_dashes(text: str) -> str:
    if not text:
        return ""
    s = str(text)
    # Cas particulier du prompt P36 : "par ---."
    s = s.replace("par ---.", "par une barre oblique triple ///.")
    s = s.replace("par ---", "par ///")
    # Cellule contenant uniquement un tiret cadratin
    if s.strip() in ("—", "–", "--", "---"):
        return "Pause / Sans objet"
    # Intervalles horaires : 08h00 – 08h45 -> 08h00 à 08h45
    s = re.sub(r"(\d{1,2}\s*h\s*\d{0,2})\s*(?:---|--|—|–|-)\s*(\d{1,2}\s*h\s*\d{0,2})", r"\1 à \2", s)
    # Chronométrage : 0:00 – 0:30 -> 0:00 à 0:30
    s = re.sub(r"(\d+:\d+)\s*(?:---|--|—|–|-)\s*(\d+:\d+)", r"\1 à \2", s)
    # Dates : 13–14 novembre -> 13 et 14 novembre
    s = re.sub(r"\b13\s*(?:---|--|—|–|-)\s*14\b", "13 et 14", s)
    # Niveaux : L1–M2, L1–L3 -> L1 à M2, L1 à L3
    s = re.sub(r"\b(L\d)\s*(?:---|--|—|–|-)\s*(L\d|M\d)\b", r"\1 à \2", s)
    # Numéros de prompts : P01 – P06 -> P01 à P06
    s = re.sub(r"\b(P\d+)\s*(?:---|--|—|–|-)\s*(P\d+)\b", r"\1 à \2", s)
    # Modules : M6–M7, M8–M11 -> M6 à M7, M8 à M11
    s = re.sub(r"\b(M\d+)\s*(?:---|--|—|–|-)\s*(M\d+)\b", r"\1 à \2", s)
    # Gems 1 – 3 -> Gems 1 à 3
    s = re.sub(r"\b(Gems?\s*\d+)\s*(?:---|--|—|–|-)\s*(\d+)\b", r"\1 à \2", s)
    # Mois : Janv.–Fév., Déc.–Mars, mars–juin, août–novembre
    s = re.sub(
        r"\b(Janv\.|Fév\.|Mars|Avr\.|Mai|Juin|Juil\.|Août|Sept\.|Oct\.|Nov\.|Déc\.|mars|août)\s*(?:---|--|—|–)\s*(Fév\.|Mars|Avr\.|Mai|Juin|Juil\.|Août|Sept\.|Oct\.|Nov\.|Déc\.|juin|novembre)",
        r"\1 à \2",
        s,
    )
    # Plages numériques avec demi-cadratin : 8–10, 2–3, 1120–1145, 26–30
    s = re.sub(r"(\d+)\s*(?:—|–|--)\s*(\d+)", r"\1 à \2", s)
    # "syn- à tardi-tectoniques" est déjà avec trait d'union simple, on le préserve
    # Remplacement des séparateurs — ou – entourés d'espaces ou collés
    s = re.sub(r"\s*(?:---|--|—|–)\s*", " : ", s)
    # Nettoyage des ": :" éventuels
    s = re.sub(r":\s*:", ":", s)
    return s


# ============================================================================
# 2. CONVERSION TEXTE RICHE / MATH / UNICODE -> LATEX
# ============================================================================
UNICODE_MAP = {
    "☐": r"$\square$",
    "🟢": "",
    "🟡": "",
    "🔴": "",
    "📁": "",
    "⏱": "",
    "▌": "",
    "•": r"\textbullet{} ",
    "→": r"$\rightarrow$",
    "↔": r"$\leftrightarrow$",
    "≥": r"$\ge$",
    "≤": r"$\le$",
    "≠": r"$\neq$",
    "≈": r"$\approx$",
    "×": r"$\times$",
    "±": r"$\pm$",
    "∞": r"$\infty$",
    "√": r"$\sqrt{}$",
    "‰": r"\textperthousand{}",
    "°C": r"$^\circ\text{C}$",
    "°": r"$^\circ$",
    "¹": r"$^1$",
    "²": r"$^2$",
    "³": r"$^3$",
    "⁴": r"$^4$",
    "ⁿ": r"$^n$",
    "⁺": r"$^+$",
    "⁻": r"$^-$",
    "₀": r"$_0$",
    "₁": r"$_1$",
    "₂": r"$_2$",
    "₃": r"$_3$",
    "₄": r"$_4$",
    "₆": r"$_6$",
    "ₘ": r"$_m$",
    "ₐ": r"$_a$",
    "ₓ": r"$_x$",
    "α": r"$\alpha$",
    "β": r"$\beta$",
    "γ": r"$\gamma$",
    "Δ": r"$\Delta$",
    "δ": r"$\delta$",
    "η": r"$\eta$",
    "Θ": r"$\Theta$",
    "λ": r"$\lambda$",
    "μ": r"$\mu$",
    "ρ": r"$\rho$",
    "τ": r"$\tau$",
    "χ": r"$\chi$",
    "ω": r"$\omega$",
    "ℝ": r"$\mathbb{R}$",
    "…": r"\dots{}",
    "·": r"$\cdot$",
    "\u202f": " ",
    "\u00a0": "~",
}


def _escape_plain_chunk(chunk: str, in_code: bool = False) -> str:
    """Échappe un segment de texte hors mode mathématique."""
    if not chunk:
        return ""
    # Remplacer les séquences combinées fréquentes avant le remplacement caractère par caractère
    chunk = chunk.replace("10⁻⁴", r"$10^{-4}$")
    chunk = chunk.replace("10ⁿ", r"$10^n$")
    chunk = chunk.replace("cm⁻¹", r"$\text{cm}^{-1}$")
    chunk = chunk.replace("mol·L⁻¹", r"$\text{mol}\cdot\text{L}^{-1}$")
    chunk = chunk.replace("UFC·mL⁻¹", r"$\text{UFC}\cdot\text{mL}^{-1}$")
    chunk = chunk.replace("UFC·g⁻¹", r"$\text{UFC}\cdot\text{g}^{-1}$")
    chunk = chunk.replace("m³/s", r"$\text{m}^3/\text{s}$")
    chunk = chunk.replace("kWh/m²/j", r"$\text{kWh/m}^2\text{/j}$")
    chunk = chunk.replace("___", r"\rule{0.9cm}{0.4pt}")

    # Protéger les remplacements math issus de ci-dessus en découpant par $...$
    parts = re.split(r"(\$.+?\$)", chunk)
    out = []
    for p in parts:
        if p.startswith("$") and p.endswith("$"):
            out.append(p)
            continue
        # Échappement des caractères spéciaux LaTeX
        res = []
        i = 0
        while i < len(p):
            if p[i:i+2] == "°C":
                res.append(UNICODE_MAP["°C"])
                i += 2
                continue
            ch = p[i]
            if ch in UNICODE_MAP:
                res.append(UNICODE_MAP[ch])
            elif ch == "\\":
                res.append(r"\textbackslash{}")
            elif ch == "&":
                res.append(r"\&")
            elif ch == "%":
                res.append(r"\%")
            elif ch == "$":
                res.append(r"\$")
            elif ch == "#":
                res.append(r"\#")
            elif ch == "_":
                res.append(r"\_")
            elif ch == "{":
                res.append(r"\{")
            elif ch == "}":
                res.append(r"\}")
            elif ch == "~":
                res.append(r"\textasciitilde{}")
            elif ch == "^":
                res.append(r"\textasciicircum{}")
            else:
                res.append(ch)
            i += 1
        out.append("".join(res))
    return "".join(out)


_RICH_TOKEN = re.compile(r"(\*\*.+?\*\*|__.+?__|`.+?`|\*[^*\s][^*]*?\*)")


def _format_non_math(text: str) -> str:
    """Interprète **gras**, __italique__, *italique*, `code` hors mode math."""
    out = []
    for tok in _RICH_TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            inner = _format_non_math(tok[2:-2])
            out.append(r"\textbf{" + inner + "}")
        elif tok.startswith("__") and tok.endswith("__") and len(tok) > 4:
            inner = _format_non_math(tok[2:-2])
            out.append(r"\textit{" + inner + "}")
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            inner = _escape_plain_chunk(tok[1:-1], in_code=True)
            out.append(r"\texttt{" + inner + "}")
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            inner = _format_non_math(tok[1:-1])
            out.append(r"\textit{" + inner + "}")
        else:
            out.append(_escape_plain_chunk(tok))
    return "".join(out)


def _split_math_and_format(s: str) -> str:
    parts = re.split(r"(\$\$.+?\$\$|\$[^$]+?\$)", s, flags=re.DOTALL)
    out = []
    for p in parts:
        if not p:
            continue
        if (p.startswith("$$") and p.endswith("$$")) or (p.startswith("$") and p.endswith("$")):
            mp = p.replace("·", r"\cdot ")
            out.append(mp)
        else:
            out.append(_format_non_math(p))
    return "".join(out)


def latex_rich(text: str) -> str:
    """Convertit un texte riche (avec éventuel mode math $...$ ou $$...$$ et blocs ```python) en LaTeX."""
    if text is None:
        return ""
    s = clean_dashes(str(text))
    # Éviter que "0,00 $" ne soit pris pour un délimiteur mathématique
    s = s.replace("0,00 $", "0,00 USD")

    # Gérer les blocs de code ```python ... ``` éventuels (ex: INFO-01)
    if "```" in s:
        code_Blocks = re.split(r"(```[a-zA-Z]*\n.*?\n```)", s, flags=re.DOTALL)
        if len(code_Blocks) > 1:
            res_blocks = []
            for cb in code_Blocks:
                if cb.startswith("```") and cb.endswith("```"):
                    lines = cb.strip("`").split("\n")
                    if lines and lines[0].strip() in ("python", "text", "bash"):
                        lines = lines[1:]
                    code_lines = []
                    for ln in lines:
                        esc = _escape_plain_chunk(ln, in_code=True)
                        n_spaces = len(ln) - len(ln.lstrip(" "))
                        indent = (r"\hspace*{0.45em}" * n_spaces) if n_spaces > 0 else ""
                        code_lines.append(indent + r"\texttt{" + esc + "}")
                    res_blocks.append(
                        "\n\\par\\smallskip{\\footnotesize\\ttfamily\\noindent\n"
                        + "\\\\\n".join(code_lines)
                        + "\\par}\\smallskip\n"
                    )
                else:
                    res_blocks.append(latex_rich(cb.replace("```", "")))
            return "".join(res_blocks)
        else:
            s = s.replace("```", "")

    # Remplacer \quad \text{avec la condition initiale } dans MATH-02 pour permettre le retour à la ligne
    s = s.replace(r"\quad \text{avec la condition initiale }", r"$, avec la condition initiale $")

    # Gérer **...** qui englobent éventuellement du math $...$
    chunks = re.split(r"(\*\*.+?\*\*)", s)
    out = []
    for ch in chunks:
        if not ch:
            continue
        if ch.startswith("**") and ch.endswith("**") and len(ch) > 4:
            out.append(r"\textbf{" + _split_math_and_format(ch[2:-2]) + "}")
        else:
            out.append(_split_math_and_format(ch))
    return "".join(out)


def latex_prompt_line(line: str) -> str:
    """Formate une ligne de boîte de prompt en mettant en valeur [VARIABLES]."""
    s = clean_dashes(line)
    s = s.replace("0,00 $", "0,00 USD")
    parts = re.split(r"(\[[^\]]+\])", s)
    out = []
    for p in parts:
        if not p:
            continue
        esc = _escape_plain_chunk(p, in_code=True)
        if p.startswith("[") and p.endswith("]"):
            out.append(r"\textbf{\textcolor{aefasgreen}{" + esc + "}}")
        else:
            out.append(esc)
    return "".join(out)


# ============================================================================
# 3. MODÈLE DE DOCUMENT LATEX REMPLAÇANT PYTHON-DOCX DANS DOCS_KIT
# ============================================================================
class FakeRun:
    def __init__(self, para, text=""):
        self.para = para
        self.text = text
        self.bold = False
        self.italic = False
        self.picture = None

    def add_picture(self, path, width=None, height=None):
        self.picture = os.path.basename(path)
        self.para.pictures.append(self.picture)


class FakeFormat:
    def __init__(self):
        self.space_after = 0
        self.space_before = 0
        self.line_spacing = 1.0
        self.left_indent = 0
        self.first_line_indent = 0
        self.keep_with_next = False


class FakeParagraph:
    def __init__(self, text=""):
        self.chunks = []
        if text:
            self.chunks.append((text, False, False))
        self.runs = [FakeRun(self, text)]
        self.pictures = []
        self.paragraph_format = FakeFormat()
        self.alignment = None

    @property
    def text(self):
        return "".join(c[0] for c in self.chunks)

    @text.setter
    def text(self, val):
        self.chunks = [(val, False, False)]
        self.runs = [FakeRun(self, val)]

    def add_run(self, text=""):
        r = FakeRun(self, text)
        self.runs.append(r)
        if text:
            self.chunks.append((text, False, False))
        return r

    def render_latex(self) -> str:
        out = []
        for pic in self.pictures:
            out.append(r"\begin{center}\includegraphics[width=3.0cm]{" + pic + r"}\end{center}")
        # Si `.text` a été assigné directement et `.runs[0].bold` activé (comme dans part2_cahier.py)
        if len(self.chunks) == 1 and self.runs and self.runs[0].bold and not self.chunks[0][1]:
            txt = self.chunks[0][0]
            out.append(r"\textbf{" + latex_rich(txt) + "}")
        else:
            buf = []
            for txt, b, it in self.chunks:
                r_txt = latex_rich(txt)
                if b and it:
                    r_txt = r"\textbf{\textit{" + r_txt + "}}"
                elif b:
                    r_txt = r"\textbf{" + r_txt + "}"
                elif it:
                    r_txt = r"\textit{" + r_txt + "}"
                buf.append(r_txt)
            if buf:
                s = "".join(buf)
                if self.pictures:
                    s = r"\begin{center}\footnotesize " + s + r"\end{center}"
                out.append(s)
        return "\n".join(out)


class FakeCell:
    def __init__(self, text=""):
        self.paragraphs = [FakeParagraph(text)]
        self.vertical_alignment = None
        self.width = None

    def add_paragraph(self, text=""):
        p = FakeParagraph(text)
        self.paragraphs.append(p)
        return p

    def render_latex(self, bold_default=False, center=False) -> str:
        rendered = [p.render_latex() for p in self.paragraphs if p.render_latex().strip()]
        content = r" \newline ".join(rendered)
        if bold_default and content and not content.startswith(r"\textbf{"):
            content = r"\textbf{" + content + "}"
        if center and content:
            content = r"{\centering " + content + r"\par}"
        return content


class FakeRow:
    def __init__(self, n_cols, vals=None):
        self.cells = [FakeCell(vals[i] if vals and i < len(vals) else "") for i in range(n_cols)]
        self.height_cm = None


class FakeTable:
    def __init__(self, headers, rows, widths=None, zebra=True, bold_first_col=False,
                 align_center_cols=(), is_custom_2col=False, height_cm=None):
        self.headers = list(headers) if headers else []
        self.ncol = len(self.headers) if self.headers else (len(rows[0]) if rows else 2)
        self.rows = []
        self.widths = widths
        self.zebra = zebra
        self.bold_first_col = bold_first_col
        self.align_center_cols = tuple(align_center_cols)
        self.is_custom_2col = is_custom_2col
        self.height_cm = height_cm

        if self.headers:
            self.rows.append(FakeRow(self.ncol, self.headers))
        for r in rows:
            row_obj = FakeRow(self.ncol, [str(x) for x in r])
            row_obj.height_cm = height_cm
            self.rows.append(row_obj)

    def render_latex(self) -> str:
        # Cas spécial du bandeau 2 colonnes avec QR code dans part1_guide_charte.py
        if self.is_custom_2col and len(self.rows) == 1 and self.ncol == 2:
            left_c = self.rows[0].cells[0]
            right_c = self.rows[0].cells[1]
            left_lines = [p.render_latex() for p in left_c.paragraphs if p.render_latex().strip()]
            right_lines = [p.render_latex() for p in right_c.paragraphs if p.render_latex().strip()]
            return (
                "\\begin{aefasbox}[POURQUOI ACTIVER L'OFFRE ÉTUDIANTE GOOGLE AI PLUS ?]\n"
                "\\begin{minipage}[c]{0.73\\textwidth}\n"
                + "\n\n\\vspace{2pt}\n".join(left_lines[1:] if left_lines else [])
                + "\n\\end{minipage}\\hfill\n"
                "\\begin{minipage}[c]{0.24\\textwidth}\n"
                + "\n".join(right_lines)
                + "\n\\end{minipage}\n"
                "\\end{aefasbox}\n\\vspace{4pt}\n"
            )

        # Calcul des largeurs relatives p{...}
        total_w = sum(self.widths) if self.widths else float(self.ncol)
        # Laisser de l'espace pour \tabcolsep (environ 2 * ncol * 6pt)
        usable_factor = max(0.76, 0.96 - 0.022 * self.ncol)
        col_specs = []
        for i in range(self.ncol):
            w_frac = (self.widths[i] / total_w) * usable_factor if self.widths else (usable_factor / self.ncol)
            col_specs.append(f">{{\\raggedright\\arraybackslash}}p{{{w_frac:.3f}\\textwidth}}")
        spec_str = "|" + "|".join(col_specs) + "|"

        lines = []
        lines.append("{\\footnotesize")
        lines.append("\\renewcommand{\\arraystretch}{1.28}")
        lines.append(f"\\begin{{longtable}}{{{spec_str}}}")
        lines.append("\\hline")

        start_idx = 0
        if self.headers:
            hdr_cells = []
            for i in range(self.ncol):
                h_txt = latex_rich(self.headers[i]).replace("\n", " ")
                hdr_cells.append(r"\cellcolor{aefasgreen}\textcolor{white}{\textbf{" + h_txt + "}}")
            lines.append(" & ".join(hdr_cells) + r" \\ \hline")
            lines.append("\\endfirsthead")
            lines.append("\\hline")
            lines.append(" & ".join(hdr_cells) + r" \\ \hline")
            lines.append("\\endhead")
            start_idx = 1

        for r_idx, row_obj in enumerate(self.rows[start_idx:]):
            row_cells = []
            bg = r"\rowcolor{aefasgreenlight} " if (self.zebra and r_idx % 2 == 1) else ""
            for c_idx, cell_obj in enumerate(row_obj.cells):
                c_str = cell_obj.render_latex(
                    bold_default=(self.bold_first_col and c_idx == 0),
                    center=(c_idx in self.align_center_cols),
                )
                # Ajouter de la hauteur pour les tableaux à remplir (blank_table)
                if self.height_cm and self.height_cm >= 0.72 and c_idx == self.ncol - 1 and not c_str.strip():
                    vspace_mm = max(4.0, (self.height_cm - 0.45) * 8.5)
                    c_str = f"\\vspace{{{vspace_mm:.1f}mm}}"
                row_cells.append(c_str)
            lines.append(bg + " & ".join(row_cells) + r" \\ \hline")

        lines.append("\\end{longtable}")
        lines.append("}\\vspace{2pt}")
        return "\n".join(lines)


class LatexDoc:
    def __init__(self, header_title, landscape=False, margins_cm=1.8):
        short_hdr = clean_dashes(header_title).split(":")[0].split("+")[0].split("(")[0].strip()
        if len(short_hdr) > 34:
            short_hdr = short_hdr[:34].rsplit(" ", 1)[0]
        self.header_title = short_hdr
        self.blocks = []
        self.tables = []

    def add_table(self, nrows, ncols):
        t = FakeTable([], [[""] * ncols for _ in range(nrows)], is_custom_2col=(nrows == 1 and ncols == 2))
        self.tables.append(t)
        self.blocks.append(t)
        return t

    def add_page_break(self):
        self.blocks.append("\\newpage\n")

    def render_full_tex(self) -> str:
        out = [
            "% Document généré automatiquement pour AI BOOST CAMP : SMART STUDENT 2.0",
            "\\documentclass[10pt,a4paper]{article}",
            "\\usepackage{aefas_doc}",
            "\\usepackage{amsmath,amssymb}",
            "\\usepackage{textcomp}",
            "\\graphicspath{{./}{../../build/}{../../}}",
            f"\\renewcommand{{\\aefasdoctitle}}{{{latex_rich(self.header_title)}}}",
            "\\begin{document}",
            "",
        ]
        for b in self.blocks:
            if isinstance(b, FakeTable):
                out.append(b.render_latex())
            elif isinstance(b, FakeParagraph):
                out.append(b.render_latex())
            else:
                out.append(str(b))
        out.append("\n\\end{document}\n")
        full = "\n".join(out)
        # Passe finale de sécurité : zéro --, ---, —, –
        full = full.replace("—", " : ").replace("–", " à ")
        while "---" in full or "--" in full:
            full = full.replace("---", " : ").replace("--", " : ")
        return full


# ============================================================================
# 4. FONCTIONS MONKEY-PATCHÉES POUR DOCS_KIT
# ============================================================================
def mp_new_doc(header_title, landscape=False, margins_cm=1.8):
    return LatexDoc(header_title, landscape=landscape, margins_cm=margins_cm)


def mp_usable_cm(doc):
    return 17.0


def mp_set_col_widths(tbl, widths_cm):
    tbl.widths = widths_cm


def mp_no_borders(tbl):
    pass


def mp_shade_cell(cell, fill):
    pass


def mp_cell_borders(cell, **kw):
    pass


def mp_cell_margins(cell, *args, **kw):
    pass


def mp_keep_row_together(row):
    pass


def mp_spacer(doc, pt=6):
    doc.blocks.append(f"\\vspace{{{max(2, int(pt // 2))}pt}}")


def mp_page_break(doc):
    doc.blocks.append("\\newpage")


def mp_rich(p, text, size=None, color=None, bold=False, italic=False, font=None):
    if isinstance(p, FakeParagraph):
        p.chunks.append((text, bold, italic))
    return p


def mp_cover(doc, title, subtitle, kind="Support participant", extra=None, compact=False):
    t_str = latex_rich(title)
    sub_str = latex_rich(subtitle or "")
    ext_str = latex_rich(f"{kind} · {extra}" if extra else kind)
    doc.blocks.append(f"\\aefascover{{{t_str}}}{{{sub_str}}}{{{ext_str}}}")


def mp_h1(doc, text, page_break=False):
    if page_break:
        doc.blocks.append("\\newpage")
    # Supprimer un éventuel numéro initial "1. " car \section numérote déjà, ou utiliser \section*
    t_str = latex_rich(text)
    doc.blocks.append(f"\\section*{{{t_str}}}\n\\addcontentsline{{toc}}{{section}}{{{t_str}}}")


def mp_h2(doc, text):
    t_str = latex_rich(text)
    doc.blocks.append(f"\\subsection*{{{t_str}}}")


def mp_h3(doc, text):
    t_str = latex_rich(text)
    doc.blocks.append(f"\\subsubsection*{{{t_str}}}")


def mp_para(doc, text, size=None, color=None, bold=False, italic=False, align=None, after=None, before=None):
    if "```" in str(text):
        t_str = latex_rich(str(text))
    else:
        chunks = [latex_rich(c) for c in str(text).split("\n") if c.strip()]
        t_str = "\\par\\vspace{2pt}\n".join(chunks)
    if bold and italic:
        t_str = f"\\textbf{{\\textit{{{t_str}}}}}"
    elif bold:
        t_str = f"\\textbf{{{t_str}}}"
    elif italic:
        t_str = f"\\textit{{{t_str}}}"
    if align == "center":
        t_str = f"\\begin{{center}}{t_str}\\end{{center}}"
    elif align == "right":
        t_str = f"\\begin{{flushright}}{t_str}\\end{{flushright}}"
    doc.blocks.append(t_str + "\n")


def mp_bullets(doc, items, numbered=False, size=None, after=2):
    env = "enumerate" if numbered else "itemize"
    lines = [f"\\begin{{{env}}}"]
    for it in items:
        if isinstance(it, tuple):
            txt, _ = it
            lines.append(f"  \\item {latex_rich(txt)}")
        else:
            lines.append(f"  \\item {latex_rich(it)}")
    lines.append(f"\\end{{{env}}}")
    doc.blocks.append("\n".join(lines))


def mp_numbered(doc, items, size=None, start=1, color=None):
    lines = ["\\begin{enumerate}"]
    for it in items:
        lines.append(f"  \\item {latex_rich(it)}")
    lines.append("\\end{enumerate}")
    doc.blocks.append("\n".join(lines))


def mp_checklist(doc, items, size=9.5, box="☐"):
    lines = ["\\begin{itemize}[label=\\textcolor{aefasgreen}{$\\square$}]"]
    for it in items:
        lines.append(f"  \\item {latex_rich(it)}")
    lines.append("\\end{itemize}")
    doc.blocks.append("\n".join(lines))


def mp_prompt_box(doc, text, label="PROMPT", meta=None, size=8.8):
    lbl = latex_rich(f"{label} ({meta})" if meta else label)
    body_lines = []
    for raw_ln in str(text).strip("\n").split("\n"):
        if not raw_ln.strip():
            body_lines.append("\\vspace{3pt}")
        else:
            body_lines.append(latex_prompt_line(raw_ln) + "\\par")
    box_tex = (
        f"\\begin{{promptbox}}[{{{lbl}}}]\n"
        + "\n".join(body_lines)
        + "\n\\end{promptbox}\n"
    )
    doc.blocks.append(box_tex)


def mp_callout(doc, text, kind="info", title=None, items=None, size=9.5):
    default_titles = {
        "info": "À RETENIR",
        "tip": "ASTUCE MÉTHODOLOGIQUE",
        "warn": "POINT DE VIGILANCE",
        "ok": "BONNE PRATIQUE & CORRIGÉ",
        "purple": "ESSENTIEL SMART STUDENT 2.0",
    }
    t_str = latex_rich(title or default_titles.get(kind, "NOTE"))
    parts = [f"\\begin{{aefasbox}}[{{{t_str}}}]"]
    if text:
        if "```" in str(text):
            parts.append(latex_rich(str(text)) + "\\par\\vspace{2pt}")
        else:
            for chunk in str(text).split("\n"):
                if chunk.strip():
                    parts.append(latex_rich(chunk) + "\\par\\vspace{2pt}")
    if items:
        parts.append("\\begin{itemize}")
        for it in items:
            parts.append(f"  \\item {latex_rich(it)}")
        parts.append("\\end{itemize}")
    parts.append("\\end{aefasbox}\n")
    doc.blocks.append("\n".join(parts))


def mp_atelier(doc, title, duree=None, objectif=None, consignes=(), livrable=None, outil=None):
    meta_parts = []
    if duree:
        meta_parts.append(f"Durée : {duree}")
    if outil:
        meta_parts.append(f"Outil : {outil}")
    meta_str = " $\\cdot$ ".join(latex_rich(m) for m in meta_parts)
    hdr = latex_rich(title)
    if meta_str:
        hdr = f"{hdr} ({meta_str})"
    parts = [f"\\begin{{aefasbox}}[{{FICHE D'ATELIER : {hdr}}}]"]
    if objectif:
        parts.append(f"\\textbf{{Objectif :}} {latex_rich(objectif)}\\par\\vspace{{2pt}}")
    if consignes:
        parts.append("\\textbf{Consignes :}")
        parts.append("\\begin{enumerate}")
        for c in consignes:
            parts.append(f"  \\item {latex_rich(c)}")
        parts.append("\\end{enumerate}")
    if livrable:
        parts.append(f"\\textbf{{\\textcolor{{aefasgreen}}{{Livrable (Portfolio) :}}}} {latex_rich(livrable)}")
    parts.append("\\end{aefasbox}\n")
    doc.blocks.append("\n".join(parts))


def mp_table(doc, headers, rows, widths=None, size=8.8, header_fill=None, zebra=True,
             bold_first_col=False, header_color=None, align_center_cols=()):
    t = FakeTable(
        headers,
        rows,
        widths=widths,
        zebra=zebra,
        bold_first_col=bold_first_col,
        align_center_cols=align_center_cols,
    )
    doc.tables.append(t)
    doc.blocks.append(t)
    return t


def mp_blank_table(doc, headers, n_rows=4, widths=None, height_cm=0.9, first_col=None,
                   size=8.8, header_fill=None):
    rows = []
    for i in range(n_rows):
        r = [""] * len(headers)
        if first_col and i < len(first_col):
            r[0] = first_col[i]
        rows.append(r)
    t = FakeTable(
        headers,
        rows,
        widths=widths,
        zebra=False,
        bold_first_col=bool(first_col),
        height_cm=height_cm,
    )
    doc.tables.append(t)
    doc.blocks.append(t)
    return t


def mp_lines(doc, n=4, label=None):
    parts = []
    if label:
        parts.append(f"\\textit{{\\textcolor{{aefasgrey}}{{{latex_rich(label)}}}}}\\par\\vspace{{4pt}}")
    for _ in range(n):
        parts.append("\\noindent\\textcolor{aefasborder}{\\dotfill}\\par\\vspace{10pt}")
    doc.blocks.append("\n".join(parts))


def mp_signature_block(doc, labels=("Nom et prénom", "Filière / niveau", "Date", "Signature")):
    w = 17.0 / len(labels)
    t = FakeTable(
        list(labels),
        [[""] * len(labels)],
        widths=[w] * len(labels),
        zebra=False,
        height_cm=1.3,
    )
    doc.tables.append(t)
    doc.blocks.append(t)
    return t


GENERATED_TEX_PATHS = []


def mp_save(doc, path):
    tex_path = os.path.splitext(path)[0] + ".tex"
    os.makedirs(os.path.dirname(tex_path), exist_ok=True)
    tex_content = doc.render_full_tex()
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex_content)
    print("TEX  :", os.path.relpath(tex_path, ROOT))
    GENERATED_TEX_PATHS.append(tex_path)
    return tex_path


def apply_monkey_patch():
    docs_kit.new_doc = mp_new_doc
    docs_kit.usable_cm = mp_usable_cm
    docs_kit.set_col_widths = mp_set_col_widths
    docs_kit.no_borders = mp_no_borders
    docs_kit.shade_cell = mp_shade_cell
    docs_kit.cell_borders = mp_cell_borders
    docs_kit.cell_margins = mp_cell_margins
    docs_kit.keep_row_together = mp_keep_row_together
    docs_kit.spacer = mp_spacer
    docs_kit.page_break = mp_page_break
    docs_kit.rich = mp_rich
    docs_kit.cover = mp_cover
    docs_kit.h1 = mp_h1
    docs_kit.h2 = mp_h2
    docs_kit.h3 = mp_h3
    docs_kit.para = mp_para
    docs_kit.bullets = mp_bullets
    docs_kit.numbered = mp_numbered
    docs_kit.checklist = mp_checklist
    docs_kit.prompt_box = mp_prompt_box
    docs_kit.callout = mp_callout
    docs_kit.atelier = mp_atelier
    docs_kit.table = mp_table
    docs_kit.blank_table = mp_blank_table
    docs_kit.lines = mp_lines
    docs_kit.signature_block = mp_signature_block
    docs_kit.save = mp_save


def fix_xlsx_and_md_and_qr():
    """Met à jour le QR code, le fichier Excel en vert AEFAS sans tirets, et le .md sans --/—/–."""
    # 1. Copier qr_google_ai_student.png dans 04_Supports_Participants pour inclusion directe
    qr_path = os.path.join(BUILD_DIR, "qr_google_ai_student.png")
    qr_dest = os.path.join(docs_kit.OUT_PART, "qr_google_ai_student.png")
    if os.path.exists(qr_path):
        shutil.copyfile(qr_path, qr_dest)

    # 2. Nettoyage de instructions_demo_colab_module9.md et donnees_exemple_module9.csv
    md_path = os.path.join(docs_kit.OUT_PART, "instructions_demo_colab_module9.md")
    if os.path.exists(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            md_txt = f.read()
        md_txt = re.sub(r"^---+\s*$", "***", md_txt, flags=re.MULTILINE)
        md_txt = clean_dashes(md_txt)
        md_txt = md_txt.replace("—", " : ").replace("–", " à ").replace("--", " ")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_txt)
        print("MD nettoyé :", os.path.relpath(md_path, ROOT))

    csv_path = os.path.join(docs_kit.OUT_PART, "donnees_exemple_module9.csv")
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8") as f:
            csv_txt = f.read()
        csv_txt = clean_dashes(csv_txt)
        with open(csv_path, "w", encoding="utf-8") as f:
            f.write(csv_txt)
        print("CSV vérifié :", os.path.relpath(csv_path, ROOT))

    # 3. Mettre à jour AIBC_Quiz_Google_Forms.xlsx (archive ZIP XML) aux couleurs AEFAS (#006B00) et sans —/–/--
    xlsx_path = os.path.join(docs_kit.OUT_EVAL, "AIBC_Quiz_Google_Forms.xlsx")
    if os.path.exists(xlsx_path):
        tmp_xlsx = xlsx_path + ".tmp"
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_xlsx, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "xl/styles.xml":
                    txt = data.decode("utf-8")
                    txt = (
                        txt.replace("0B1640", "006B00")
                        .replace("6A1B9A", "004D00")
                        .replace("F4F1FA", "F2F7F2")
                        .replace("1E1E2E", "141414")
                        .replace("BFBFD9", "CCCCCC")
                    )
                    data = txt.encode("utf-8")
                elif item.filename == "xl/sharedStrings.xml" or item.filename.startswith("xl/worksheets/sheet"):
                    txt = data.decode("utf-8")
                    # Nettoyer uniquement le texte à l'intérieur des balises <t ...>...</t>
                    txt = re.sub(
                        r"(<t[^>]*>)(.*?)(</t>)",
                        lambda m: m.group(1) + clean_dashes(m.group(2)) + m.group(3),
                        txt,
                        flags=re.DOTALL,
                    )
                    data = txt.encode("utf-8")
                zout.writestr(item, data)
        os.replace(tmp_xlsx, xlsx_path)
        print("XLSX sobre AEFAS :", os.path.relpath(xlsx_path, ROOT))


def compile_all_tex():
    env = os.environ.copy()
    env["TEXINPUTS"] = f".:{BUILD_DIR}:{ROOT}:"
    for tex_path in GENERATED_TEX_PATHS:
        work_dir = os.path.dirname(tex_path)
        tex_name = os.path.basename(tex_path)
        for pass_num in (1, 2):
            res = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_name],
                cwd=work_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
            )
            if res.returncode != 0:
                print(f"ERREUR pdflatex (passe {pass_num}) sur {tex_name}:")
                print("\n".join(res.stdout.splitlines()[-40:]))
                sys.exit(1)
        pdf_path = os.path.splitext(tex_path)[0] + ".pdf"
        print("PDF  :", os.path.relpath(pdf_path, ROOT))

        # Nettoyage des fichiers auxiliaires LaTeX
        base = os.path.splitext(tex_path)[0]
        for ext in (".aux", ".log", ".out", ".toc"):
            if os.path.exists(base + ext):
                os.remove(base + ext)

    # Suppression des anciens fichiers .docx dans 04_Supports_Participants et 05_Evaluation
    for folder in (docs_kit.OUT_PART, docs_kit.OUT_EVAL):
        for docx_file in glob.glob(os.path.join(folder, "*.docx")):
            os.remove(docx_file)
            print("Supprimé ancien DOCX :", os.path.relpath(docx_file, ROOT))


def main():
    apply_monkey_patch()

    import part1_guide_charte
    import part2_cahier
    import part3_prompts
    import part4_corpus
    import part5_eval

    part1_guide_charte.make_qr_code = lambda url, out_path: out_path
    part5_eval.build_quiz_excel = lambda: None

    # S'assurer que nos fonctions monkey-patchées sont utilisées dans chaque module importé
    for mod in (part1_guide_charte, part2_cahier, part3_prompts, part4_corpus, part5_eval):
        for attr in dir(docs_kit):
            if hasattr(mod, attr) and callable(getattr(docs_kit, attr)):
                setattr(mod, attr, getattr(docs_kit, attr))

    part1_guide_charte.build_guide_activation()
    part1_guide_charte.build_charte()
    part2_cahier.build_cahier()
    part3_prompts.build_bibliotheque_prompts()
    part4_corpus.build_corpus_exercices()
    part5_eval.build_quiz_docx()
    part5_eval.build_grilles_evaluation()
    part5_eval.build_questionnaire_satisfaction()

    fix_xlsx_and_md_and_qr()
    compile_all_tex()


if __name__ == "__main__":
    main()
