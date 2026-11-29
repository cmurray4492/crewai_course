"""Render the crew's markdown report as a PDF with fpdf2.

Handles the markdown an LLM report typically uses: headings, bullet and
numbered lists, **bold** / *italic*, links, inline code and horizontal rules.
Uses the bundled DejaVu Sans fonts for full Unicode support; if they are
missing it falls back to Helvetica and transliterates to latin-1.
"""

import re
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

FONT_DIR = Path(__file__).parent / "fonts"
FONT_FILES = {
    "": "DejaVuSans.ttf",
    "B": "DejaVuSans-Bold.ttf",
    "I": "DejaVuSans-Oblique.ttf",
    "BI": "DejaVuSans-BoldOblique.ttf",
}
HEADING_SIZES = {1: 18, 2: 15, 3: 13}
BODY_SIZE = 11
LINE_HEIGHT = 6

# Used only in the Helvetica fallback, which can't encode these characters.
ASCII_REPLACEMENTS = str.maketrans(
    {
        "‘": "'", "’": "'", "“": '"', "”": '"',
        "–": "-", "—": "-", "…": "...", "•": "-",
        " ": " ",
    }
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
NUMBERED_RE = re.compile(r"^(\s*)(\d+[.)])\s+(.*)$")
RULE_RE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")


def _setup_font(pdf: FPDF) -> tuple[str, bool]:
    """Register the Unicode font if bundled; return (family, unicode_ok)."""
    if all((FONT_DIR / name).exists() for name in FONT_FILES.values()):
        for style, name in FONT_FILES.items():
            pdf.add_font("DejaVu", style, str(FONT_DIR / name))
        return "DejaVu", True
    return "helvetica", False


def _inline(text: str, unicode_ok: bool) -> str:
    """Convert inline markdown to fpdf2's markup (**bold**, __italic__)."""
    # fpdf2 treats "--" as an underline toggle, so neutralise it first.
    text = text.replace("--", "–")
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)  # links
    text = re.sub(r"`([^`]+)`", r"\1", text)  # inline code
    text = re.sub(r"(?<![*\w])\*(?!\s)([^*]+?)(?<!\s)\*(?!\*)", r"__\1__", text)
    text = re.sub(r"(?<![_\w])_(?!\s)([^_]+?)(?<!\s)_(?![_\w])", r"__\1__", text)
    # DejaVu has no emoji, which all sit outside the Basic Multilingual Plane.
    text = re.sub(r"[\U00010000-\U0010FFFF]\s?", "", text)
    if not unicode_ok:
        text = text.translate(ASCII_REPLACEMENTS)
        text = text.encode("latin-1", "replace").decode("latin-1")
    return text


def markdown_to_pdf(markdown: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    family, unicode_ok = _setup_font(pdf)
    bullet = "•" if unicode_ok else "-"

    def write(text: str, size: int = BODY_SIZE, indent: float = 0, style: str = "") -> None:
        pdf.set_font(family, style, size)
        pdf.set_x(pdf.l_margin + indent)
        pdf.multi_cell(
            0, LINE_HEIGHT if size == BODY_SIZE else size * 0.55,
            text=_inline(text, unicode_ok), markdown=True,
            new_x=XPos.LMARGIN, new_y=YPos.NEXT,
        )

    for line in markdown.splitlines():
        if not line.strip():
            pdf.ln(LINE_HEIGHT / 2)
        elif m := HEADING_RE.match(line):
            level = len(m.group(1))
            pdf.ln(2)
            # Strip bold markers: the whole heading is already bold.
            write(m.group(2).replace("**", ""), HEADING_SIZES.get(level, BODY_SIZE + 1), style="B")
            pdf.ln(1)
        elif RULE_RE.match(line):
            y = pdf.get_y() + 2
            pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            pdf.ln(5)
        elif m := BULLET_RE.match(line):
            indent = 4 + len(m.group(1).expandtabs(4)) * 2
            write(f"{bullet} {m.group(2)}", indent=indent)
        elif m := NUMBERED_RE.match(line):
            indent = 4 + len(m.group(1).expandtabs(4)) * 2
            write(f"{m.group(2)} {m.group(3)}", indent=indent)
        else:
            write(line.strip())

    return bytes(pdf.output())
