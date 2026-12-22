#!/usr/bin/env python3
"""Build and synchronize the CE340 Group 007 slide deck from a single JSON spec.

Single-source-of-truth workflow for ``Slide Báo cáo Đồ án CE340 Nhóm 007.pptx``:
  1. Edit content/tables/figures/notes in ``06_reports_slides/tools/slides_spec.json``
     (or edit ``kich_ban_thuyet_trinh_10_phut.md`` and pass ``--sync-notes``).
  2. Run:
        python 06_reports_slides/tools/build_slides.py
     to regenerate:
       - ``06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx``
       - ``Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx``
       - ``Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pdf``
  3. If someone edits the ``.pptx`` directly in PowerPoint, run:
        python 06_reports_slides/tools/build_slides.py --extract
     to pull those changes back into ``slides_spec.json`` (mapping media by SHA-256).

Useful flags:
  --sync-notes       Sync Speaker Notes for Slides 1..15 from kich_ban_thuyet_trinh_10_phut.md
                     (use with --save-spec to also persist synced notes into slides_spec.json)
  --rebuild-figures  Re-run generate_week8_figures.py & build_final_model_panel.py before building
  --no-pdf           Skip PowerPoint COM PDF export
  --no-sync          Only write the primary PPTX (do not copy/export to Nộp đồ án cuối kỳ/)
  --no-video         Use poster image on Slide 13 instead of embedding the 48 MB MP4 (fast preview)
  --output PATH      Write built PPTX to a custom path (implies --no-sync --no-pdf unless forced)
  --check            Verify all referenced assets exist and check sync status without modifying files
  --extract          Extract slides_spec.json from the current PPTX
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent
REPORTS_DIR = TOOLS_DIR.parent
REPO_ROOT = REPORTS_DIR.parent

DEFAULT_SPEC = TOOLS_DIR / "slides_spec.json"
DEFAULT_TEMPLATE = TOOLS_DIR / "uit_slide_template.pptx"
FALLBACK_TEMPLATE = REPO_ROOT.parent / "5. Mẫu Slide báo cáo.pptx"

PRIMARY_PPTX = REPORTS_DIR / "Slide Báo cáo Đồ án CE340 Nhóm 007.pptx"
SUBMISSION_SLIDE_DIR = REPO_ROOT / "Nộp đồ án cuối kỳ" / "02 Trình bày" / "Slide"
SUBMISSION_PPTX = SUBMISSION_SLIDE_DIR / "Slide Báo cáo Đồ án CE340 Nhóm 007.pptx"
SUBMISSION_PDF = SUBMISSION_SLIDE_DIR / "Slide Báo cáo Đồ án CE340 Nhóm 007.pdf"
SCRIPT_MD = REPORTS_DIR / "kich_ban_thuyet_trinh_10_phut.md"
DEFAULT_VIDEO = (
    REPO_ROOT / "Nộp đồ án cuối kỳ" / "03 Sản phẩm" / "03 Video demo" / "Demo_CE340_Nhom007.mp4"
)
DEFAULT_VIDEO_POSTER = REPORTS_DIR / "figures" / "fig_demo_video_poster.png"

# Known media fallbacks (when an embedded blob was re-encoded slightly differently)
MEDIA_FALLBACK_BY_SLIDE: dict[int, str] = {
    8: "02_augmentation/preview_samples/_grid_overview.jpg",
    17: "06_reports_slides/figures/fig_slide17_external_error_strip.png",
}

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
MEDIA_RELTYPE = "http://schemas.microsoft.com/office/2007/relationships/media"

ALIGN_MAP = {
    "LEFT": PP_ALIGN.LEFT,
    "CENTER": PP_ALIGN.CENTER,
    "RIGHT": PP_ALIGN.RIGHT,
    "JUSTIFY": PP_ALIGN.JUSTIFY,
}
ANCHOR_MAP = {
    "TOP": MSO_ANCHOR.TOP,
    "MIDDLE": MSO_ANCHOR.MIDDLE,
    "BOTTOM": MSO_ANCHOR.BOTTOM,
}
SHAPE_ENUM_MAP = {m.name: m for m in MSO_AUTO_SHAPE_TYPE}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_rgb(hex_str: str | None) -> RGBColor | None:
    if not hex_str or hex_str.startswith("THEME:"):
        return None
    clean = hex_str.lstrip("#").strip()
    if len(clean) != 6:
        return None
    return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def enum_name(val: Any) -> str | None:
    if val is None:
        return None
    return val.name if hasattr(val, "name") else str(val).split()[0].split(".")[-1]


def color_to_hex(color_obj: Any) -> str | None:
    if color_obj is None:
        return None
    try:
        if color_obj.type is not None and color_obj.rgb is not None:
            return str(color_obj.rgb)
    except Exception:
        pass
    return None


def fill_to_dict(fill: Any) -> dict[str, Any] | None:
    try:
        if fill.type == MSO_FILL.SOLID:
            c = color_to_hex(fill.fore_color)
            return {"type": "solid", "color": c} if c else None
        if fill.type == MSO_FILL.BACKGROUND:
            return {"type": "none"}
    except Exception:
        pass
    return None


def line_to_dict(line: Any) -> dict[str, Any] | None:
    try:
        if line.fill.type == MSO_FILL.BACKGROUND:
            return {"type": "none"}
        c = color_to_hex(line.color)
        w = round(line.width.pt, 2) if line.width else None
        if c or w:
            out: dict[str, Any] = {}
            if c:
                out["color"] = c
            if w is not None:
                out["width_pt"] = w
            return out
    except Exception:
        pass
    return None


def apply_fill(shape_or_cell: Any, spec: dict[str, Any] | None) -> None:
    if not spec:
        return
    ftype = spec.get("type")
    if ftype == "none":
        shape_or_cell.fill.background()
    elif ftype == "solid":
        rgb = parse_rgb(spec.get("color"))
        if rgb is not None:
            shape_or_cell.fill.solid()
            shape_or_cell.fill.fore_color.rgb = rgb


def apply_line(shape: Any, spec: dict[str, Any] | None) -> None:
    if not spec:
        return
    if spec.get("type") == "none":
        shape.line.fill.background()
        return
    rgb = parse_rgb(spec.get("color"))
    if rgb is not None:
        shape.line.color.rgb = rgb
    if spec.get("width_pt") is not None:
        shape.line.width = Pt(spec["width_pt"])


def remove_shape(shape: Any) -> None:
    sp = shape._element
    parent = sp.getparent()
    if parent is not None:
        parent.remove(sp)


def build_repo_media_index() -> dict[str, str]:
    """Map SHA-256 -> repo-relative POSIX path for images and videos."""
    index: dict[str, str] = {}
    search_dirs = [
        REPORTS_DIR / "figures",
        REPO_ROOT / "04_tinyml_optimization" / "figures",
        REPO_ROOT / "02_augmentation" / "preview_samples",
        REPO_ROOT / "Nộp đồ án cuối kỳ" / "03 Sản phẩm" / "03 Video demo",
    ]
    for base in search_dirs:
        if not base.exists():
            continue
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.mp4"):
            for p in base.rglob(ext):
                rel = p.relative_to(REPO_ROOT).as_posix()
                index.setdefault(sha256_file(p), rel)
    return index


# ---------------------------------------------------------------------------
# Extract PPTX -> slides_spec.json
# ---------------------------------------------------------------------------
def extract_text_frame(tf: Any) -> dict[str, Any]:
    paras = []
    for p in tf.paragraphs:
        runs = []
        for child in p._p:
            tag = etree.QName(child).localname
            if tag == "br":
                runs.append({"br": True})
            elif tag == "r":
                t_el = child.find(f"{{{A_NS}}}t")
                txt = t_el.text if (t_el is not None and t_el.text is not None) else ""
                rdict: dict[str, Any] = {"text": txt}
                rPr = child.find(f"{{{A_NS}}}rPr")
                if rPr is not None:
                    if rPr.get("b") is not None:
                        rdict["bold"] = rPr.get("b") in ("1", "true")
                    if rPr.get("i") is not None:
                        rdict["italic"] = rPr.get("i") in ("1", "true")
                    if rPr.get("sz") is not None:
                        rdict["size_pt"] = round(int(rPr.get("sz")) / 100.0, 2)
                    latin = rPr.find(f"{{{A_NS}}}latin")
                    if latin is not None and latin.get("typeface"):
                        rdict["font"] = latin.get("typeface")
                    srgb = rPr.find(f"./{{{A_NS}}}solidFill/{{{A_NS}}}srgbClr")
                    if srgb is not None and srgb.get("val"):
                        rdict["color"] = srgb.get("val")
                runs.append(rdict)
        pdict: dict[str, Any] = {"runs": runs}
        if not runs and p.text:
            pdict["text"] = p.text
        if p.alignment is not None:
            pdict["align"] = enum_name(p.alignment)
        if p.level:
            pdict["level"] = p.level
        if p.space_before is not None:
            pdict["space_before_pt"] = round(p.space_before.pt, 2)
        if p.space_after is not None:
            pdict["space_after_pt"] = round(p.space_after.pt, 2)
        if p.line_spacing is not None:
            pdict["line_spacing"] = (
                round(p.line_spacing, 3) if isinstance(p.line_spacing, float) else p.line_spacing
            )
        paras.append(pdict)

    out: dict[str, Any] = {"paragraphs": paras}
    if tf.word_wrap is not None:
        out["word_wrap"] = bool(tf.word_wrap)
    if tf.vertical_anchor is not None:
        out["anchor"] = enum_name(tf.vertical_anchor)
    margins = [
        round(m.inches, 4) if m is not None else None
        for m in (tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom)
    ]
    if any(m is not None for m in margins):
        out["margins"] = margins
    bodyPr = tf._txBody.find(f"{{{A_NS}}}bodyPr")
    if bodyPr is not None:
        naf = bodyPr.find(f"{{{A_NS}}}normAutofit")
        if naf is not None:
            af: dict[str, Any] = {"type": "norm"}
            if naf.get("fontScale"):
                af["font_scale"] = int(naf.get("fontScale"))
            if naf.get("lnSpcReduction"):
                af["ln_spc_reduction"] = int(naf.get("lnSpcReduction"))
            out["autofit"] = af
    return out


def extract_cell_borders(tc: Any) -> dict[str, Any] | None:
    tcPr = tc.tcPr
    if tcPr is None:
        return None
    borders: dict[str, Any] = {}
    for side in ("lnL", "lnR", "lnT", "lnB"):
        el = tcPr.find(f"{{{A_NS}}}{side}")
        if el is None:
            continue
        w = el.get("w")
        clr_el = el.find(f".//{{{A_NS}}}srgbClr")
        if clr_el is not None:
            borders[side] = {
                "color": clr_el.get("val"),
                "width_pt": round(int(w) / 12700.0, 2) if w else 0.75,
            }
    return borders or None


def extract_pptx_to_spec(pptx_path: Path, spec_path: Path) -> dict[str, Any]:
    prs = Presentation(pptx_path)
    media_index = build_repo_media_index()
    slides_out: list[dict[str, Any]] = []

    for idx, slide in enumerate(prs.slides, 1):
        shapes_out: list[dict[str, Any]] = []
        for sh in slide.shapes:
            box = [
                round(sh.left.inches, 4),
                round(sh.top.inches, 4),
                round(sh.width.inches, 4),
                round(sh.height.inches, 4),
            ]
            item: dict[str, Any] = {
                "name": sh.name,
                "box": box,
            }

            if sh.is_placeholder:
                ph_idx = sh.placeholder_format.idx
                item["kind"] = "placeholder"
                item["placeholder_idx"] = ph_idx
                # Detect slidenum field
                has_slidenum = sh._element.find(f".//{{{A_NS}}}fld[@type='slidenum']") is not None
                if has_slidenum or ph_idx == 12:
                    item["slidenum"] = True
                elif sh.has_text_frame:
                    item["text_frame"] = extract_text_frame(sh.text_frame)

            elif sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                item["kind"] = "auto_shape"
                item["shape_type"] = enum_name(sh.auto_shape_type)
                if len(sh.adjustments):
                    item["adjustments"] = [round(a, 4) for a in sh.adjustments]
                f = fill_to_dict(sh.fill)
                if f:
                    item["fill"] = f
                ln = line_to_dict(sh.line)
                if ln:
                    item["line"] = ln
                if sh.has_text_frame and (
                    sh.text_frame.text.strip()
                    or any(r.text for p in sh.text_frame.paragraphs for r in p.runs)
                ):
                    item["text_frame"] = extract_text_frame(sh.text_frame)

            elif sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
                item["kind"] = "textbox"
                f = fill_to_dict(sh.fill)
                if f and f.get("type") != "none":
                    item["fill"] = f
                ln = line_to_dict(sh.line)
                if ln and ln.get("type") != "none":
                    item["line"] = ln
                if sh.has_text_frame:
                    item["text_frame"] = extract_text_frame(sh.text_frame)

            elif sh.shape_type == MSO_SHAPE_TYPE.TABLE:
                t = sh.table
                item["kind"] = "table"
                tblPr = t._tbl.tblPr
                style_el = tblPr.find(f"{{{A_NS}}}tableStyleId")
                if style_el is not None and style_el.text:
                    item["style_id"] = style_el.text
                item["col_widths"] = [round(c.width.inches, 4) for c in t.columns]
                item["row_heights"] = [round(r.height.inches, 4) for r in t.rows]
                merges = []
                rows_data = []
                for r_i, row in enumerate(t.rows):
                    row_cells = []
                    for c_i, cell in enumerate(row.cells):
                        if cell.is_merge_origin:
                            merges.append([r_i, c_i, cell.span_height, cell.span_width])
                        if cell.is_spanned:
                            row_cells.append({"spanned": True})
                            continue
                        cd: dict[str, Any] = {"text_frame": extract_text_frame(cell.text_frame)}
                        cf = fill_to_dict(cell.fill)
                        if cf:
                            cd["fill"] = cf
                        if cell.vertical_anchor is not None:
                            cd["anchor"] = enum_name(cell.vertical_anchor)
                        cmargins = [
                            round(m.inches, 4) if m is not None else None
                            for m in (
                                cell.margin_left,
                                cell.margin_right,
                                cell.margin_top,
                                cell.margin_bottom,
                            )
                        ]
                        if any(m is not None for m in cmargins):
                            cd["margins"] = cmargins
                        cb = extract_cell_borders(cell._tc)
                        if cb:
                            cd["borders"] = cb
                        row_cells.append(cd)
                    rows_data.append(row_cells)
                if merges:
                    item["merges"] = merges
                item["rows"] = rows_data

            elif sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                item["kind"] = "picture"
                blob_hash = hashlib.sha256(sh.image.blob).hexdigest()
                rel_path = media_index.get(blob_hash) or MEDIA_FALLBACK_BY_SLIDE.get(idx)
                if not rel_path:
                    # Save unmatched image cleanly under 06_reports_slides/figures/
                    fallback_name = f"fig_slide{idx:02d}_{re.sub(r'[^a-zA-Z0-9]+', '_', sh.name).strip('_').lower()}.{sh.image.ext}"
                    out_img = REPORTS_DIR / "figures" / fallback_name
                    out_img.write_bytes(sh.image.blob)
                    rel_path = out_img.relative_to(REPO_ROOT).as_posix()
                item["image"] = rel_path
                ln = line_to_dict(sh.line)
                if ln and ln.get("type") != "none":
                    item["line"] = ln

            elif sh.shape_type == MSO_SHAPE_TYPE.MEDIA:
                item["kind"] = "video"
                video_rel = DEFAULT_VIDEO.relative_to(REPO_ROOT).as_posix()
                poster_rel = DEFAULT_VIDEO_POSTER.relative_to(REPO_ROOT).as_posix()
                # Try matching actual embedded media blobs by SHA-256
                for rel in slide.part.rels.values():
                    if not rel.is_external and hasattr(rel.target_part, "blob"):
                        h = hashlib.sha256(rel.target_part.blob).hexdigest()
                        if h in media_index:
                            matched = media_index[h]
                            if matched.endswith(".mp4"):
                                video_rel = matched
                            elif matched.endswith((".png", ".jpg", ".jpeg")):
                                poster_rel = matched
                item["video"] = video_rel
                item["poster"] = poster_rel
                ln = line_to_dict(sh.line)
                if ln and ln.get("type") != "none":
                    item["line"] = ln

            else:
                continue

            shapes_out.append(item)

        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text

        slides_out.append(
            {
                "slide": idx,
                "layout": slide.slide_layout.name,
                "shapes": shapes_out,
                "notes": notes,
            }
        )

    spec = {
        "schema_version": 1,
        "template": DEFAULT_TEMPLATE.relative_to(REPO_ROOT).as_posix(),
        "slide_width_in": round(prs.slide_width.inches, 6),
        "slide_height_in": round(prs.slide_height.inches, 6),
        "slides": slides_out,
    }
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return spec


# ---------------------------------------------------------------------------
# Parse Speaker Notes from kich_ban_thuyet_trinh_10_phut.md
# ---------------------------------------------------------------------------
def parse_notes_from_script_md(md_path: Path) -> dict[int, str]:
    """Parse Slide 1..15 speaker notes from kich_ban_thuyet_trinh_10_phut.md."""
    text = md_path.read_text(encoding="utf-8")
    pattern = re.compile(r"^##\s+Slide\s+(\d+)\s+[—-]\s+(.+)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    notes_by_slide: dict[int, str] = {}

    for i, m in enumerate(matches):
        slide_num = int(m.group(1))
        header_info = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        # Cut off if a section divider or Slide 16-20 summary appears
        body = re.split(r"\n---\s*\n|\n##\s+Slide\s+16", body, maxsplit=1)[0].strip()
        # Strip simple markdown bold/italic wrappers for clean speaker notes
        clean_body = re.sub(r"\*\*(.+?)\*\*", r"\1", body)
        clean_body = re.sub(r"`([^`]+)`", r"\1", clean_body)
        clean_body = clean_body.replace("$r = S \\times (q - Z)$", "r = S × (q - Z)")
        notes_by_slide[slide_num] = f"[Slide {slide_num} — {header_info}]\n\n{clean_body}"

    return notes_by_slide


# ---------------------------------------------------------------------------
# Build PPTX from slides_spec.json
# ---------------------------------------------------------------------------
def apply_text_frame(tf: Any, spec: dict[str, Any], clear_existing: bool = True) -> None:
    if clear_existing:
        tf.clear()
    if "word_wrap" in spec:
        tf.word_wrap = spec["word_wrap"]
    if "anchor" in spec and spec["anchor"] in ANCHOR_MAP:
        tf.vertical_anchor = ANCHOR_MAP[spec["anchor"]]
    if "margins" in spec:
        ml, mr, mt, mb = spec["margins"]
        if ml is not None:
            tf.margin_left = Inches(ml)
        if mr is not None:
            tf.margin_right = Inches(mr)
        if mt is not None:
            tf.margin_top = Inches(mt)
        if mb is not None:
            tf.margin_bottom = Inches(mb)

    bodyPr = tf._txBody.find(f"{{{A_NS}}}bodyPr")
    if bodyPr is not None and "autofit" in spec:
        for old_af in list(bodyPr):
            if etree.QName(old_af).localname in ("noAutofit", "normAutofit", "spAutoFit"):
                bodyPr.remove(old_af)
        af = spec["autofit"]
        if af.get("type") == "norm":
            attribs = {}
            if "font_scale" in af:
                attribs["fontScale"] = str(af["font_scale"])
            if "ln_spc_reduction" in af:
                attribs["lnSpcReduction"] = str(af["ln_spc_reduction"])
            etree.SubElement(bodyPr, f"{{{A_NS}}}normAutofit", **attribs)

    paragraphs = spec.get("paragraphs", [])
    for p_i, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if p_i == 0 else tf.add_paragraph()
        if "align" in pspec and pspec["align"] in ALIGN_MAP:
            p.alignment = ALIGN_MAP[pspec["align"]]
        if "level" in pspec:
            p.level = int(pspec["level"])
        if pspec.get("space_before_pt") is not None:
            p.space_before = Pt(pspec["space_before_pt"])
        if pspec.get("space_after_pt") is not None:
            p.space_after = Pt(pspec["space_after_pt"])
        if pspec.get("line_spacing") is not None:
            p.line_spacing = pspec["line_spacing"]

        runs = pspec.get("runs", [])
        if not runs and "text" in pspec:
            p.text = pspec["text"]
        else:
            for rspec in runs:
                if rspec.get("br"):
                    br = etree.SubElement(p._p, f"{{{A_NS}}}br")
                    etree.SubElement(br, f"{{{A_NS}}}rPr", lang="vi-VN")
                    continue
                r = p.add_run()
                r.text = rspec.get("text", "")
                if rspec.get("font"):
                    r.font.name = rspec["font"]
                if rspec.get("size_pt") is not None:
                    r.font.size = Pt(rspec["size_pt"])
                if "bold" in rspec:
                    r.font.bold = rspec["bold"]
                if "italic" in rspec:
                    r.font.italic = rspec["italic"]
                rgb = parse_rgb(rspec.get("color"))
                if rgb is not None:
                    r.font.color.rgb = rgb


def apply_cell_borders(cell: Any, borders: dict[str, Any]) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    side_order = ("lnL", "lnR", "lnT", "lnB")
    for side in side_order:
        old = tcPr.find(f"{{{A_NS}}}{side}")
        if old is not None:
            tcPr.remove(old)
    insert_pos = 0
    for side in side_order:
        if side not in borders:
            continue
        bspec = borders[side]
        w_emu = str(int(round(bspec.get("width_pt", 0.75) * 12700)))
        ln = etree.Element(f"{{{A_NS}}}{side}", w=w_emu, cap="flat", cmpd="sng", algn="ctr")
        sf = etree.SubElement(ln, f"{{{A_NS}}}solidFill")
        etree.SubElement(sf, f"{{{A_NS}}}srgbClr", val=bspec.get("color", "D0D7E2").lstrip("#"))
        tcPr.insert(insert_pos, ln)
        insert_pos += 1


def set_slidenum_placeholder(ph: Any, slide_number: int) -> None:
    """Populate a slide-number placeholder with a proper OOXML slidenum field."""
    txBody = ph._element.find(f"{{{P_NS}}}txBody")
    if txBody is None:
        ph.text = str(slide_number)
        return
    for p_el in list(txBody.findall(f"{{{A_NS}}}p")):
        txBody.remove(p_el)
    p_el = etree.SubElement(txBody, f"{{{A_NS}}}p")
    pPr = etree.SubElement(p_el, f"{{{A_NS}}}pPr", marL="0", lvl="0", indent="0", algn="ctr", rtl="0")
    etree.SubElement(pPr, f"{{{A_NS}}}buNone")
    fld = etree.SubElement(
        p_el,
        f"{{{A_NS}}}fld",
        id="{00000000-1234-1234-1234-123412341234}",
        type="slidenum",
    )
    rPr = etree.SubElement(fld, f"{{{A_NS}}}rPr", lang="vi-VN", sz="950")
    sf = etree.SubElement(rPr, f"{{{A_NS}}}solidFill")
    etree.SubElement(sf, f"{{{A_NS}}}srgbClr", val="333333")
    etree.SubElement(rPr, f"{{{A_NS}}}latin", typeface="Arial")
    t = etree.SubElement(fld, f"{{{A_NS}}}t")
    t.text = str(slide_number)
    etree.SubElement(p_el, f"{{{A_NS}}}endParaRPr")


def ensure_p14_media_embed(slide: Any, movie_shape: Any) -> None:
    """Ensure PowerPoint 2010+ p14:media embed element exists on video shape."""
    nvPr = movie_shape._element.find(f".//{{{P_NS}}}nvPr")
    if nvPr is None:
        return
    extLst = nvPr.find(f"{{{P_NS}}}extLst")
    if extLst is not None and extLst.find(f".//{{{P14_NS}}}media") is not None:
        return
    # Find the media relationship rId
    media_rid = None
    for rid, rel in slide.part.rels.items():
        if rel.reltype == MEDIA_RELTYPE:
            media_rid = rid
            break
    if not media_rid:
        return
    if extLst is None:
        extLst = etree.SubElement(nvPr, f"{{{P_NS}}}extLst")
    ext = etree.SubElement(extLst, f"{{{P_NS}}}ext", uri="{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}")
    p14_media = etree.SubElement(ext, f"{{{P14_NS}}}media")
    p14_media.set(f"{{{R_NS}}}embed", media_rid)


def ensure_video_fullscreen_timing(slide: Any, movie_shape: Any, full_screen: bool = True) -> None:
    """Attach PowerPoint click-to-play timing XML with Play Full Screen enabled."""
    spid = str(movie_shape.shape_id)
    full_scrn_attr = ' fullScrn="1"' if full_screen else ""
    timing_xml = (
        f'<p:timing xmlns:p="{P_NS}">'
        '<p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        "<p:childTnLst>"
        f"<p:video{full_scrn_attr}>"
        '<p:cMediaNode vol="80000">'
        '<p:cTn id="2" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
        "</p:cMediaNode></p:video>"
        '<p:seq concurrent="1" nextAc="seek">'
        '<p:cTn id="3" restart="whenNotActive" fill="hold" evtFilter="cancelBubble" nodeType="interactiveSeq">'
        f'<p:stCondLst><p:cond evt="onClick" delay="0"><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cond></p:stCondLst>'
        '<p:endSync evt="end" delay="0"><p:rtn val="all"/></p:endSync>'
        '<p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        '<p:childTnLst><p:par><p:cTn id="5" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        '<p:childTnLst><p:par><p:cTn id="6" presetID="2" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="clickEffect">'
        '<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        '<p:childTnLst><p:cmd type="call" cmd="togglePause"><p:cBhvr>'
        '<p:cTn id="7" dur="1" fill="hold"/>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
        "</p:cBhvr></p:cmd></p:childTnLst>"
        "</p:cTn></p:par></p:childTnLst>"
        "</p:cTn></p:par></p:childTnLst>"
        "</p:cTn></p:par></p:childTnLst>"
        "</p:cTn>"
        f'<p:nextCondLst><p:cond evt="onClick" delay="0"><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cond></p:nextCondLst>'
        "</p:seq>"
        "</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"
    )
    sld = slide._element
    old = sld.find(f"{{{P_NS}}}timing")
    if old is not None:
        sld.remove(old)
    t_el = etree.fromstring(timing_xml.encode("utf-8"))
    ext = sld.find(f"{{{P_NS}}}extLst")
    if ext is not None:
        sld.insert(list(sld).index(ext), t_el)
    else:
        sld.append(t_el)


def load_clean_template(template_path: Path) -> Presentation:
    prs = Presentation(template_path)
    # Remove any example slides if loading the raw UIT template
    xml_slides = prs.slides._sldIdLst
    for sldId in list(xml_slides):
        rId = sldId.rId
        prs.part.drop_rel(rId)
        xml_slides.remove(sldId)
    return prs


def build_pptx_from_spec(
    spec: dict[str, Any],
    output_path: Path,
    embed_video: bool = True,
    synced_notes: dict[int, str] | None = None,
) -> None:
    tpl_path = REPO_ROOT / spec.get("template", DEFAULT_TEMPLATE.relative_to(REPO_ROOT).as_posix())
    if not tpl_path.exists():
        tpl_path = FALLBACK_TEMPLATE
    if not tpl_path.exists():
        raise FileNotFoundError(f"Slide template not found: {tpl_path}")

    prs = load_clean_template(tpl_path)
    layout_by_name = {lay.name: lay for lay in prs.slide_layouts}

    for slide_spec in spec["slides"]:
        slide_num = int(slide_spec["slide"])
        layout_name = slide_spec["layout"]
        if layout_name not in layout_by_name:
            raise KeyError(f"Layout '{layout_name}' not found in template {tpl_path.name}")

        slide = prs.slides.add_slide(layout_by_name[layout_name])

        # Determine which placeholders are actually used on this slide
        used_ph_idxs = {
            sh["placeholder_idx"]
            for sh in slide_spec["shapes"]
            if sh.get("kind") == "placeholder"
        }
        # Remove unused template placeholders so no empty prompt boxes remain
        for ph in list(slide.placeholders):
            if ph.placeholder_format.idx not in used_ph_idxs:
                remove_shape(ph)

        ph_map = {ph.placeholder_format.idx: ph for ph in slide.placeholders}

        for sh_spec in slide_spec["shapes"]:
            kind = sh_spec["kind"]
            left, top, width, height = (Inches(v) for v in sh_spec["box"])

            if kind == "placeholder":
                ph_idx = sh_spec["placeholder_idx"]
                ph = ph_map.get(ph_idx)
                if ph is None:
                    # python-pptx add_slide() omits ftr/sldNum placeholders; render faithfully as textbox
                    tb = slide.shapes.add_textbox(left, top, width, height)
                    tb.name = sh_spec.get("name", tb.name)
                    if sh_spec.get("slidenum"):
                        tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                        tb.text_frame.margin_left = tb.text_frame.margin_right = Inches(0)
                        tb.text_frame.margin_top = tb.text_frame.margin_bottom = Inches(0)
                        p = tb.text_frame.paragraphs[0]
                        p.alignment = PP_ALIGN.CENTER
                        r = p.add_run()
                        r.text = str(slide_num)
                        r.font.name = "Arial"
                        r.font.size = Pt(9.5)
                        r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
                    elif "text_frame" in sh_spec:
                        tf_spec = sh_spec["text_frame"]
                        apply_text_frame(tb.text_frame, tf_spec)
                        if ph_idx == 11:
                            for p in tb.text_frame.paragraphs:
                                for r in p.runs:
                                    if r.font.name is None:
                                        r.font.name = "Arial"
                                    if r.font.size is None:
                                        r.font.size = Pt(11)
                                    if color_to_hex(r.font.color) is None:
                                        r.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
                    continue
                ph.left, ph.top, ph.width, ph.height = left, top, width, height
                if sh_spec.get("slidenum"):
                    set_slidenum_placeholder(ph, slide_num)
                elif "text_frame" in sh_spec:
                    apply_text_frame(ph.text_frame, sh_spec["text_frame"])

            elif kind == "auto_shape":
                st_enum = SHAPE_ENUM_MAP.get(
                    sh_spec.get("shape_type", "ROUNDED_RECTANGLE"),
                    MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                )
                sh = slide.shapes.add_shape(st_enum, left, top, width, height)
                sh.name = sh_spec.get("name", sh.name)
                for adj_i, adj_val in enumerate(sh_spec.get("adjustments", [])):
                    if adj_i < len(sh.adjustments):
                        sh.adjustments[adj_i] = adj_val
                apply_fill(sh, sh_spec.get("fill"))
                if "line" in sh_spec:
                    apply_line(sh, sh_spec["line"])
                else:
                    sh.line.fill.background()
                if "text_frame" in sh_spec:
                    apply_text_frame(sh.text_frame, sh_spec["text_frame"])

            elif kind == "textbox":
                tb = slide.shapes.add_textbox(left, top, width, height)
                tb.name = sh_spec.get("name", tb.name)
                apply_fill(tb, sh_spec.get("fill"))
                apply_line(tb, sh_spec.get("line"))
                if "text_frame" in sh_spec:
                    apply_text_frame(tb.text_frame, sh_spec["text_frame"])

            elif kind == "table":
                rows_data = sh_spec["rows"]
                n_rows = len(rows_data)
                n_cols = len(sh_spec["col_widths"])
                gframe = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
                gframe.name = sh_spec.get("name", gframe.name)
                tbl = gframe.table

                if sh_spec.get("style_id"):
                    tblPr = tbl._tbl.tblPr
                    style_el = tblPr.find(f"{{{A_NS}}}tableStyleId")
                    if style_el is None:
                        style_el = etree.SubElement(tblPr, f"{{{A_NS}}}tableStyleId")
                    style_el.text = sh_spec["style_id"]

                for c_i, cw in enumerate(sh_spec["col_widths"]):
                    tbl.columns[c_i].width = Inches(cw)
                for r_i, rh in enumerate(sh_spec["row_heights"]):
                    tbl.rows[r_i].height = Inches(rh)

                for m_r, m_c, span_h, span_w in sh_spec.get("merges", []):
                    tbl.cell(m_r, m_c).merge(tbl.cell(m_r + span_h - 1, m_c + span_w - 1))

                for r_i, row in enumerate(rows_data):
                    for c_i, cspec in enumerate(row):
                        if cspec.get("spanned"):
                            continue
                        cell = tbl.cell(r_i, c_i)
                        if "borders" in cspec:
                            apply_cell_borders(cell, cspec["borders"])
                        apply_fill(cell, cspec.get("fill"))
                        if cspec.get("anchor") in ANCHOR_MAP:
                            cell.vertical_anchor = ANCHOR_MAP[cspec["anchor"]]
                        if "margins" in cspec:
                            ml, mr, mt, mb = cspec["margins"]
                            if ml is not None:
                                cell.margin_left = Inches(ml)
                            if mr is not None:
                                cell.margin_right = Inches(mr)
                            if mt is not None:
                                cell.margin_top = Inches(mt)
                            if mb is not None:
                                cell.margin_bottom = Inches(mb)
                        if "text_frame" in cspec:
                            apply_text_frame(cell.text_frame, cspec["text_frame"])

            elif kind == "picture":
                img_path = REPO_ROOT / sh_spec["image"]
                if not img_path.exists():
                    raise FileNotFoundError(f"Slide {slide_num}: missing image {img_path}")
                pic = slide.shapes.add_picture(str(img_path), left, top, width, height)
                pic.name = sh_spec.get("name", pic.name)
                apply_line(pic, sh_spec.get("line"))

            elif kind == "video":
                video_path = REPO_ROOT / sh_spec["video"]
                poster_path = REPO_ROOT / sh_spec["poster"]
                if not poster_path.exists():
                    raise FileNotFoundError(f"Slide {slide_num}: missing poster {poster_path}")
                if embed_video and video_path.exists():
                    mov = slide.shapes.add_movie(
                        str(video_path),
                        left,
                        top,
                        width,
                        height,
                        poster_frame_image=str(poster_path),
                        mime_type="video/mp4",
                    )
                    mov.name = sh_spec.get("name", mov.name)
                    ensure_p14_media_embed(slide, mov)
                    ensure_video_fullscreen_timing(slide, mov, full_screen=sh_spec.get("full_screen", True))
                    apply_line(mov, sh_spec.get("line"))
                else:
                    pic = slide.shapes.add_picture(str(poster_path), left, top, width, height)
                    pic.name = sh_spec.get("name", pic.name)
                    apply_line(pic, sh_spec.get("line"))

        # Speaker notes
        note_text = slide_spec.get("notes", "")
        if synced_notes and slide_num in synced_notes:
            note_text = synced_notes[slide_num]
        if note_text:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = note_text

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))


# ---------------------------------------------------------------------------
# Sync pipeline: Figures + Copy PPTX + Export PDF via PowerPoint COM
# ---------------------------------------------------------------------------
def rebuild_figures() -> None:
    scripts = [
        REPORTS_DIR / "generate_week8_figures.py",
        TOOLS_DIR / "build_final_model_panel.py",
    ]
    for sc in scripts:
        if not sc.exists():
            print(f"[WARN] Figure script missing: {sc}")
            continue
        print(f"[FIG] Running {sc.relative_to(REPO_ROOT)} ...")
        subprocess.run([sys.executable, str(sc)], check=True, cwd=str(REPO_ROOT))


def export_pdf_powerpoint_com(pptx_path: Path, pdf_path: Path) -> bool:
    """Export PPTX to PDF on Windows using installed Microsoft PowerPoint COM."""
    if sys.platform != "win32":
        print("[WARN] PowerPoint COM PDF export is only supported on Windows.")
        return False
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    ps_script = (
        "$ErrorActionPreference = 'Stop'; "
        "$ppt = New-Object -ComObject PowerPoint.Application; "
        "try { "
        f"  $pres = $ppt.Presentations.Open('{str(pptx_path.resolve())}', $true, $false, $false); "
        f"  $pres.SaveAs('{str(pdf_path.resolve())}', 32); "
        "  $pres.Close(); "
        "} finally { "
        "  $ppt.Quit(); "
        "  [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null; "
        "}"
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(f"[WARN] PowerPoint COM PDF export failed:\n{res.stderr.strip()}")
        return False
    return pdf_path.exists()


def check_sync_status(spec_path: Path) -> int:
    ok = True
    if not spec_path.exists():
        print(f"[FAIL] Spec file missing: {spec_path}")
        return 1
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    print(f"[OK] Loaded spec: {spec_path.relative_to(REPO_ROOT)} ({len(spec['slides'])} slides)")

    tpl = REPO_ROOT / spec.get("template", DEFAULT_TEMPLATE.relative_to(REPO_ROOT).as_posix())
    if tpl.exists():
        print(f"[OK] Template: {tpl.relative_to(REPO_ROOT)}")
    else:
        print(f"[FAIL] Missing template: {tpl}")
        ok = False

    missing_assets = []
    for s in spec["slides"]:
        for sh in s["shapes"]:
            for key in ("image", "video", "poster"):
                if key in sh:
                    p = REPO_ROOT / sh[key]
                    if not p.exists():
                        missing_assets.append(f"Slide {s['slide']:02d} ({key}): {sh[key]}")
    if missing_assets:
        for m in missing_assets:
            print(f"[FAIL] Missing asset: {m}")
        ok = False
    else:
        print("[OK] All referenced images, poster, and video exist.")

    if PRIMARY_PPTX.exists() and SUBMISSION_PPTX.exists():
        h1 = sha256_file(PRIMARY_PPTX)
        h2 = sha256_file(SUBMISSION_PPTX)
        if h1 == h2:
            print(f"[OK] Primary & Submission PPTX match (SHA-256: {h1[:16]}...)")
        else:
            print(f"[WARN] Primary & Submission PPTX differ ({h1[:12]} vs {h2[:12]})")
            ok = False
    else:
        print("[WARN] Primary or Submission PPTX not found.")
        ok = False

    if SUBMISSION_PDF.exists():
        print(f"[OK] Submission PDF exists ({SUBMISSION_PDF.stat().st_size:,} B)")
    else:
        print("[WARN] Submission PDF missing.")
        ok = False

    return 0 if ok else 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Build & sync CE340 Group 007 slides.")
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC, help="Path to slides_spec.json")
    parser.add_argument("--extract", action="store_true", help="Extract slides_spec.json from primary PPTX")
    parser.add_argument("--source", type=Path, default=PRIMARY_PPTX, help="Source PPTX for --extract")
    parser.add_argument("--output", type=Path, default=None, help="Custom output PPTX path")
    parser.add_argument("--sync-notes", action="store_true", help="Sync Slides 1..15 notes from kich_ban_thuyet_trinh_10_phut.md")
    parser.add_argument("--save-spec", action="store_true", help="Persist --sync-notes changes back to slides_spec.json")
    parser.add_argument("--rebuild-figures", action="store_true", help="Regenerate figures from CSV before building slides")
    parser.add_argument("--no-video", action="store_true", help="Use poster image on Slide 13 instead of embedding MP4")
    parser.add_argument("--no-sync", action="store_true", help="Do not copy PPTX to Nộp đồ án cuối kỳ/")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF export via PowerPoint COM")
    parser.add_argument("--check", action="store_true", help="Check assets and sync status only")
    args = parser.parse_args()

    if args.check:
        return check_sync_status(args.spec)

    if args.extract:
        spec = extract_pptx_to_spec(args.source, args.spec)
        print(f"[EXTRACT] Wrote {len(spec['slides'])} slides -> {args.spec.relative_to(REPO_ROOT)}")
        return 0

    if args.rebuild_figures:
        rebuild_figures()

    if not args.spec.exists():
        print(f"[ERROR] Spec file not found: {args.spec}. Run with --extract first.")
        return 1

    spec = json.loads(args.spec.read_text(encoding="utf-8"))

    synced_notes: dict[int, str] | None = None
    if args.sync_notes:
        if not SCRIPT_MD.exists():
            raise FileNotFoundError(f"Defense script not found: {SCRIPT_MD}")
        synced_notes = parse_notes_from_script_md(SCRIPT_MD)
        print(f"[NOTES] Parsed {len(synced_notes)} slide notes from {SCRIPT_MD.name}")
        if args.save_spec:
            for s in spec["slides"]:
                if s["slide"] in synced_notes:
                    s["notes"] = synced_notes[s["slide"]]
            args.spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[SPEC] Saved synced notes -> {args.spec.relative_to(REPO_ROOT)}")

    out_pptx = args.output if args.output is not None else PRIMARY_PPTX
    print(f"[BUILD] Generating {out_pptx} (video={'on' if not args.no_video else 'off'}) ...")
    build_pptx_from_spec(spec, out_pptx, embed_video=not args.no_video, synced_notes=synced_notes)
    h_out = sha256_file(out_pptx)
    print(f"[BUILD] Done: {out_pptx.stat().st_size:,} B | SHA-256: {h_out[:16]}...")

    # If custom --output was given, stop unless user explicitly wants sync
    if args.output is not None:
        return 0

    if not args.no_sync:
        SUBMISSION_SLIDE_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out_pptx, SUBMISSION_PPTX)
        h_sub = sha256_file(SUBMISSION_PPTX)
        assert h_out == h_sub, "SHA-256 mismatch after copy!"
        print(f"[SYNC] Copied -> {SUBMISSION_PPTX.relative_to(REPO_ROOT)} (SHA-256 verified)")

    if not args.no_pdf and not args.no_sync:
        print(f"[PDF] Exporting via PowerPoint COM -> {SUBMISSION_PDF.relative_to(REPO_ROOT)} ...")
        if export_pdf_powerpoint_com(out_pptx, SUBMISSION_PDF):
            print(f"[PDF] Done: {SUBMISSION_PDF.stat().st_size:,} B")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
