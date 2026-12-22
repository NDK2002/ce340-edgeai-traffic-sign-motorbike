#!/usr/bin/env python3
"""Render kich_ban_thuyet_trinh_10_phut.md into a clean Word (.docx) printable script."""

from __future__ import annotations

import re
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt, RGBColor

TOOLS_DIR = Path(__file__).resolve().parent
REPORTS_DIR = TOOLS_DIR.parent
MD_PATH = REPORTS_DIR / "kich_ban_thuyet_trinh_10_phut.md"
DOCX_PATH = REPORTS_DIR / "Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx"

INLINE_TOKEN_RE = re.compile(
    r"(\*\*\*[^*]+\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))"
)


def strip_link(md_link: str) -> str:
    m = re.match(r"^\[([^\]]+)\]\([^)]+\)$", md_link)
    return m.group(1) if m else md_link


def add_formatted_runs(
    p: docx.text.paragraph.Paragraph,
    text: str,
    base_size_pt: float = 11.5,
    default_bold: bool = False,
    default_italic: bool = False,
    color_rgb: RGBColor | None = None,
) -> None:
    text = text.replace("&amp;", "&")
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos : m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size_pt)
            if default_bold:
                r.bold = True
            if default_italic:
                r.italic = True
            if color_rgb:
                r.font.color.rgb = color_rgb

        tok = m.group(0)
        if tok.startswith("***") and tok.endswith("***"):
            inner = tok[3:-3]
            add_formatted_runs(
                p, inner, base_size_pt, default_bold=True, default_italic=True, color_rgb=color_rgb
            )
        elif tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            add_formatted_runs(
                p, inner, base_size_pt, default_bold=True, default_italic=default_italic, color_rgb=color_rgb
            )
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            add_formatted_runs(
                p, inner, base_size_pt, default_bold=default_bold, default_italic=True, color_rgb=color_rgb
            )
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(9.5, base_size_pt - 1.0))
            if default_bold:
                r.bold = True
            if default_italic:
                r.italic = True
            if color_rgb:
                r.font.color.rgb = color_rgb
        elif tok.startswith("["):
            label = strip_link(tok)
            add_formatted_runs(
                p, label, base_size_pt, default_bold=default_bold, default_italic=default_italic, color_rgb=color_rgb
            )
        pos = m.end()

    if pos < len(text):
        r = p.add_run(text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(base_size_pt)
        if default_bold:
            r.bold = True
        if default_italic:
            r.italic = True
        if color_rgb:
            r.font.color.rgb = color_rgb


def set_cell_shading(cell: docx.table._Cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def build_docx(md_path: Path = MD_PATH, out_path: Path = DOCX_PATH) -> None:
    if out_path.exists():
        doc = docx.Document(str(out_path))
        body = doc._element.body
        for child in list(body):
            if not child.tag.endswith("sectPr"):
                body.remove(child)
    else:
        doc = docx.Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.59)
    sec.page_height = Cm(27.94)
    sec.top_margin = Cm(1.91)
    sec.bottom_margin = Cm(1.91)
    sec.left_margin = Cm(2.03)
    sec.right_margin = Cm(2.03)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11.5)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Title (# ...)
        if stripped.startswith("# "):
            p = doc.add_paragraph(style="Title")
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(stripped[2:].strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(16)
            r.bold = True
            r.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)
            i += 1
            continue

        # Heading 2 (## ...)
        if stripped.startswith("## "):
            p = doc.add_paragraph(style="Heading 2")
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(stripped[3:].strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(12.5)
            r.bold = True
            r.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|\s*[:-]", lines[i + 1].strip()):
            table_rows: list[list[str]] = []
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            table_rows.append(headers)
            align_cells = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            col_aligns = []
            for ac in align_cells:
                if ac.startswith(":") and ac.endswith(":"):
                    col_aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
                elif ac.endswith(":"):
                    col_aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
                else:
                    col_aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                row_vals = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                table_rows.append(row_vals)
                i += 1

            n_cols = len(headers)
            tbl = doc.add_table(rows=len(table_rows), cols=n_cols)
            tbl.style = "Table Grid"
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

            # Column widths tuned for 6-column schedule table (total ~17.5 cm)
            if n_cols == 6:
                widths = [Cm(1.1), Cm(3.4), Cm(3.6), Cm(1.7), Cm(1.7), Cm(6.0)]
            elif n_cols == 5:
                widths = [Cm(1.3), Cm(4.2), Cm(2.0), Cm(2.0), Cm(8.0)]
            else:
                w = Cm(17.5 / max(n_cols, 1))
                widths = [w] * n_cols

            for r_idx, row_vals in enumerate(table_rows):
                row_cells = tbl.rows[r_idx].cells
                for c_idx in range(min(n_cols, len(row_vals))):
                    cell = row_cells[c_idx]
                    cell.width = widths[c_idx]
                    p = cell.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else col_aligns[c_idx]
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    if r_idx == 0:
                        set_cell_shading(cell, "0B3D91")
                        add_formatted_runs(
                            p,
                            row_vals[c_idx],
                            base_size_pt=10.0,
                            default_bold=True,
                            color_rgb=RGBColor(0xFF, 0xFF, 0xFF),
                        )
                    else:
                        if r_idx % 2 == 0:
                            set_cell_shading(cell, "F4F7FC")
                        add_formatted_runs(p, row_vals[c_idx], base_size_pt=9.5)
            continue

        # Blockquote (> ...)
        if stripped.startswith(">"):
            content = stripped[1:].strip()
            if not content:
                i += 1
                continue
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, content, base_size_pt=11.0)
            i += 1
            continue

        # Bullet list (- ... or * ...) with indentation levels
        m_bul = re.match(r"^(\s*)[-*]\s+(.+)$", raw)
        if m_bul:
            indent_spaces = len(m_bul.group(1))
            item_txt = m_bul.group(2).strip()
            level = min(2, indent_spaces // 2)
            style_name = "List Bullet" if level == 0 else ("List Bullet 2" if "List Bullet 2" in doc.styles else "List Bullet")
            p = doc.add_paragraph(style=style_name)
            if level >= 2:
                p.paragraph_format.left_indent = Cm(1.5)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            add_formatted_runs(p, item_txt, base_size_pt=11.0)
            i += 1
            continue

        # Normal paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        add_formatted_runs(p, stripped, base_size_pt=11.5)
        i += 1

    doc.save(str(out_path))
    print(f"[DOCX] Generated {out_path} ({out_path.stat().st_size:,} B)")


if __name__ == "__main__":
    build_docx()
