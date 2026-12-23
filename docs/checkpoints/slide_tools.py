"""Tools to write slides as an editable PowerPoint file and a matching PDF.

Every slide is described once, as boxes in inches on a 13.33 x 7.5 page. One
writer turns the boxes into a ``.pptx`` file; the other writes the same boxes as
HTML, which Chrome prints to PDF. Needs ``python-pptx`` (not part of the project
requirements) and Google Chrome.
"""

from __future__ import annotations

import html
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

DOCS = Path(__file__).resolve().parent.parent
FIG = DOCS / "figures"
ARCH = DOCS / "diagrams"
SHOTS = DOCS / "screenshots"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

INK, MUTED, GREEN, BLUE, ORANGE, LINE = "1C2321", "5F6B67", "1F7A4D", "257DE0", "C2540A", "D9DFDC"
W, H = 13.333, 7.5


def text(x, y, w, h, paras, size=20, color=INK, bold=False, align="left", anchor="top"):
    """A text box; ``paras`` is a string or a list of strings (one per paragraph)."""
    paras = [paras] if isinstance(paras, str) else paras
    return dict(kind="text", x=x, y=y, w=w, h=h, paras=paras, size=size, color=color,
                bold=bold, align=align, anchor=anchor)


def image(path, x, y, w, h):
    """A picture fitted in a box and centred."""
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    return dict(kind="image", path=path, x=x + (w - iw * k) / 2, y=y + (h - ih * k) / 2, w=iw * k, h=ih * k)


def table(x, y, widths, rows, row_h=0.5, size=17, strong=()):
    """A table; ``strong`` lists the (row, column) cells to emphasise."""
    return dict(kind="table", x=x, y=y, widths=widths, rows=rows, row_h=row_h, size=size, strong=set(strong))


def slide(title, *boxes, notes=""):
    """A content slide with its title."""
    return dict(boxes=[text(0.7, 0.45, 11.9, 0.95, title, 30, INK, True, anchor="middle"), *boxes], notes=notes)


def write_pptx(path: Path, slides: list, title: str) -> None:
    """Write the editable PowerPoint file."""
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    for n, s in enumerate(slides, 1):
        # layout 5 is "Title Only": the first box fills the real title placeholder
        sl = prs.slides.add_slide(prs.slide_layouts[5])
        for j, b in enumerate(s["boxes"]):
            pos = [Inches(b[k]) for k in ("x", "y")]
            if b["kind"] == "image":
                sl.shapes.add_picture(str(b["path"]), *pos, Inches(b["w"]), Inches(b["h"]))
            elif b["kind"] == "table":
                rows, widths = b["rows"], b["widths"]
                shape = sl.shapes.add_table(len(rows), len(widths), *pos, Inches(sum(widths)), Inches(b["row_h"] * len(rows)))
                t = shape.table
                t.horz_banding = False
                for c, w in enumerate(widths):
                    t.columns[c].width = Inches(w)
                for r, row in enumerate(rows):
                    t.rows[r].height = Inches(b["row_h"])
                    for c, v in enumerate(row):
                        cell = t.cell(r, c)
                        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor.from_string("EEF3F0" if r == 0 else "FFFFFF")
                        run = cell.text_frame.paragraphs[0].add_run()
                        run.text = v
                        run.font.size, run.font.name = Pt(b["size"]), "Arial"
                        run.font.bold = r == 0 or (r, c) in b["strong"]
                        run.font.color.rgb = RGBColor.from_string(GREEN if (r, c) in b["strong"] else INK)
            else:
                box = sl.shapes.title if j == 0 else sl.shapes.add_textbox(*pos, Inches(b["w"]), Inches(b["h"]))
                box.left, box.top, box.width, box.height = *pos, Inches(b["w"]), Inches(b["h"])
                tf = box.text_frame
                tf.word_wrap = True
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE if b["anchor"] == "middle" else MSO_ANCHOR.TOP
                for i, p in enumerate(b["paras"]):
                    par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    par.alignment = PP_ALIGN.LEFT
                    par.line_spacing = 1.1
                    if i and j:
                        par.space_before = Pt(b["size"] * 0.7)
                    run = par.add_run()
                    run.text = p
                    run.font.size, run.font.bold, run.font.name = Pt(b["size"]), b["bold"], "Arial"
                    run.font.color.rgb = RGBColor.from_string(b["color"])
        num = sl.shapes.add_textbox(Inches(12.2), Inches(7.0), Inches(0.7), Inches(0.3))
        num.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        run = num.text_frame.paragraphs[0].add_run()
        run.text = str(n)
        run.font.size, run.font.name = Pt(12), "Arial"
        run.font.color.rgb = RGBColor.from_string(MUTED)
        sl.notes_slide.notes_text_frame.text = s["notes"]
    prs.core_properties.title = title
    prs.core_properties.author = "Rabah Messai, Souhil Cheurfi, Zinedine Sassi"
    prs.save(path)


def write_pdf(path: Path, slides: list) -> None:
    """Write the same slides as HTML and print them to PDF with Chrome."""
    out = []
    for n, s in enumerate(slides, 1):
        parts = []
        for j, b in enumerate(s["boxes"]):
            at = f"left:{b['x']}in;top:{b['y']}in;"
            if b["kind"] == "image":
                parts.append(f"<img style='{at}width:{b['w']}in;height:{b['h']}in' src='{b['path'].as_uri()}'>")
            elif b["kind"] == "table":
                rows = "".join("<tr>" + "".join(
                    f"<td class='{'h' if r == 0 else ''} {'s' if (r, c) in b['strong'] else ''}' "
                    f"style='width:{b['widths'][c]}in;height:{b['row_h']}in'>{html.escape(v)}</td>"
                    for c, v in enumerate(row)) + "</tr>" for r, row in enumerate(b["rows"]))
                parts.append(f"<table style='{at}font-size:{b['size']}pt;width:{sum(b['widths'])}in'>{rows}</table>")
            else:
                gap = b["size"] * 0.7 if j else 0
                ps = "".join(f"<p style='margin:{gap if i else 0}pt 0 0'>{html.escape(p)}</p>" for i, p in enumerate(b["paras"]))
                flex = "display:flex;flex-direction:column;justify-content:center;" if b["anchor"] == "middle" else ""
                parts.append(f"<div class='t' style='{at}width:{b['w']}in;height:{b['h']}in;font-size:{b['size']}pt;"
                             f"color:#{b['color']};font-weight:{700 if b['bold'] else 400};{flex}'>{ps}</div>")
        out.append(f"<section>{''.join(parts)}<div class='n'>{n}</div></section>")
    css = (f"@page{{size:{W}in {H}in;margin:0}}body{{margin:0;font-family:Arial,sans-serif}}"
           f"section{{position:relative;width:{W}in;height:{H}in;overflow:hidden;break-after:page;background:#fff}}"
           "section>*{position:absolute}.t{line-height:1.2}"
           f".n{{right:.45in;bottom:.2in;font-size:12pt;color:#{MUTED}}}"
           f"table{{border-collapse:collapse;color:#{INK}}}td{{border:1px solid #{LINE};padding:0 .1in;box-sizing:border-box}}"
           f".h{{background:#EEF3F0;font-weight:700}}.s{{color:#{GREEN};font-weight:700}}")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "slides.html"
        page.write_text(f"<!DOCTYPE html><meta charset='utf-8'><title>Multi-modal Recommendation</title><style>{css}</style>{''.join(out)}")
        subprocess.run([CHROME, "--headless", f"--user-data-dir={tmp}/chrome", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--print-to-pdf={path}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)

