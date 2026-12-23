"""Build the defense slides in ``04_DEFENSE``: ``presentation.pptx`` and ``presentation.pdf``.

Every slide is described once, as boxes in inches on a 13.33 x 7.5 page. One
writer turns the boxes into an editable PowerPoint file; the other writes the
same boxes as HTML, which Chrome prints to PDF.

Needs ``python-pptx`` (not part of the project requirements) and Google Chrome::

    03_CODE/.venv/bin/python 07_EXTRA/build_slides.py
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

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "04_DEFENSE"
FIG = ROOT / "01_REPORT" / "figures"
ARCH = ROOT / "02_DOCUMENTATION" / "architecture_diagrams"
SHOTS = ROOT / "07_EXTRA" / "screenshots"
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


SLIDES = [
    dict(boxes=[
        text(0.9, 2.0, 11.5, 1.6, ["Multi-modal Recommendation", "with Text and Images"], 44, INK, True),
        text(0.9, 4.0, 11.5, 0.6, "Project 18: recommending products that nobody has bought yet", 22, MUTED),
        text(0.9, 5.5, 11.5, 1.1, ["Rabah Messai, Souhil Cheurfi, Zinedine Sassi",
                                   "Machine Learning 2026-2027, Prof. A. Moussaoui, Ferhat Abbas University, Sétif 1"], 18, INK),
    ], notes="Speaker 1. Introduce the group and the topic in one sentence."),
    slide("New products get most of the future purchases",
          text(0.7, 1.9, 4.6, 1.5, "56 %", 88, GREEN, True),
          text(0.7, 3.6, 4.6, 1.5, "of test purchases are for products that had no review when the models were trained", 20, MUTED),
          text(6.1, 1.9, 6.5, 4.6, ["Collaborative filtering learns from past buyers.",
                                    "A new product has none, so it is never recommended, and it stays unknown.",
                                    "But it has a description and a picture. A customer can judge it from these. Can a model?"], 23),
          notes="Speaker 1. 1,047 of the 1,855 test interactions are on 58 new products. Explain cold start with one example, such as a perfume released yesterday."),
    slide("The data: Amazon Luxury Beauty, split by date",
          image(FIG / "dataset.png", 0.6, 1.6, 12.1, 3.9),
          text(0.7, 5.7, 11.9, 1.3, ["18,559 reviews, 1,833 users, 838 products; 98.8 % of the matrix is empty.",
                                     "We train on the past and test on the most recent 10 %. A random split would leak the future."], 19),
          notes="Speaker 1. Mention cleaning: products need text and picture, one review per user and product, 5-core. 39 % of reviews go to the top 10 % of products."),
    slide("The two-tower model reads text and pictures",
          image(ARCH / "model.png", 0.6, 1.55, 12.1, 4.5),
          text(0.7, 6.2, 11.9, 0.9, "MiniLM and CLIP stay frozen. A learned gate weights the three sources for each product.", 19),
          notes="Speaker 2. Item tower: three projections and a gate. User tower: mean content of past products. ID dropout hides the ID part at random, so content learns to rank alone."),
    slide("BPR-MF re-orders known products only",
          text(0.7, 1.7, 5.7, 4.8, ["On known products, a collaborative model is stronger than content.",
                                    "Adding the two scores pushes new products out of the list.",
                                    "So we sort known products again among themselves, and new products keep their places."], 22),
          table(7.0, 1.9, [1.2, 2.2, 2.2], [["Place", "Before", "After"], ["1", "known A", "known C"],
                                            ["2", "new X", "new X"], ["3", "known B", "known A"], ["4", "known C", "known B"]],
                0.62, 19, {(2, 1), (2, 2)}),
          notes="Speaker 2. Walk through the small example: X stays in place 2. The weight alpha = 2 was chosen on validation."),
    slide("The protocol is the same for every model",
          text(0.7, 1.7, 11.9, 4.8, ["Every setting is chosen on validation, never on test.",
                                     "All products are ranked, without sampling, and past purchases are removed.",
                                     "Recall@20 and nDCG@20 are reported for all, known and new products.",
                                     "Three random seeds, and a paired bootstrap over the 732 test users.",
                                     "Baselines: Popularity, Item-kNN, BPR-MF, text kNN and image kNN."], 23),
          notes="Speaker 1. No RMSE because no model predicts a rating."),
    slide("Only content models reach new products",
          image(FIG / "results.png", 0.5, 1.5, 7.6, 5.5),
          text(8.4, 1.8, 4.3, 5.0, ["Collaborative models score exactly 0 on new products.",
                                    "Two-tower + BPR, chosen on validation: 0.108 overall, against 0.082 for BPR-MF.",
                                    "Content tower + BPR (no ID embeddings): 0.131, level with BPR-MF on known products.",
                                    "It ties on validation and we built it after seeing test results, so this gain must be confirmed."], 19),
          notes="Speaker 1. Be open: the last model ties on validation (0.073 vs 0.074) and we built it after seeing the ablation on test. Its gain has to be confirmed."),
    slide("Text and pictures complete each other",
          image(FIG / "modalities.png", 0.5, 1.6, 7.6, 4.9),
          text(8.4, 1.8, 4.3, 5.0, ["On new products: text 0.064, image 0.054, both 0.086.",
                                    "ID embeddings hurt: 0.119 falls to 0.075. Nine purchases per user are too few for 128 free parameters.",
                                    "Shuffling the pictures lowers the score, so the model does use them."], 20),
          notes="Speaker 2. This is the ablation required by the brief. Overfitting is our explanation for the ID result; we did not prove it."),
    slide("How we fuse matters less than fusing",
          table(0.7, 1.8, [4.6, 2.3, 2.3, 2.3], [["Fusion strategy", "All", "Known", "New"],
                                                 ["Learned gate", "0.074", "0.084", "0.065"], ["Early: concatenation", "0.074", "0.083", "0.067"],
                                                 ["Equal average", "0.075", "0.083", "0.067"], ["Late: average of scores", "0.071", "0.086", "0.054"]], 0.62, 20),
          text(0.7, 5.35, 11.9, 1.5, ["The first three are equal within the noise. The gate is still useful: we can read which source it trusts.",
                                      "Two-tower model without re-ranking. Test Recall@20, mean of three seeds."], 20),
          notes="Speaker 2. The brief asks to compare early, late and hybrid fusion. Late fusion loses on new products."),
    slide("Accuracy and fair exposure pull in opposite directions",
          image(FIG / "exposure.png", 0.5, 1.5, 7.6, 5.4),
          text(8.4, 1.8, 4.3, 5.0, ["BPR-MF never shows 61 % of the catalogue, and its products are twice as popular as what users really buy.",
                                    "Text + image alone shows 82 %.",
                                    "Re-ranking gains accuracy but brings back part of the bias (55 %)."], 20),
          notes="Speaker 3. Mean popularity: users' own choices 36, BPR-MF 75, content tower + BPR 66. Also mention ethics: page quality bias, CLIP stereotypes, privacy."),
    slide("Demo",
          image(SHOTS / "demo_known_user.png", 0.5, 1.4, 7.4, 5.8),
          text(8.4, 1.8, 4.3, 5.0, ["Known user: BPR-MF and our model side by side.",
                                    "New visitor: pick a few products, no account needed.",
                                    "Similar products: Faiss search.",
                                    "localhost:8000/#known=1248"], 21),
          notes="All speakers. Start the demo before the defense: python -m src.demo.app. Open #known=1248, then #visitor=0,12, then let the professor pick products. User 1248 is a clear example, chosen on purpose; over all users our top 10 has a hit for 138 of 732, BPR-MF for 87."),
    slide("What limits these results",
          text(0.7, 1.7, 11.9, 5.0, ["The 5-core filter guarantees that a new product gets reviews later, so scores on new products are optimistic for every model.",
                                     "In the raw data, 8 shades of one nail polish share the same reviews. After merging such variants, the test conclusions hold.",
                                     "The date of the cut matters: moving it by three weeks makes BPR-MF win on validation.",
                                     "One category, 732 test users, and offline evaluation only."], 23),
          notes="Speaker 3. After merging: content tower + BPR 0.121, BPR-MF 0.077 on test; 0.330 against 0.345 on validation."),
    slide("Conclusion",
          text(0.7, 1.7, 11.9, 5.0, ["Text and pictures let a model recommend products that collaborative filtering cannot see.",
                                     "With re-ranking, it does so while staying close to BPR-MF on known products.",
                                     "On sparse data, the simpler model without ID embeddings did better on test.",
                                     "Next: other categories and dates, no 5-core filter, and an explicit choice between accuracy and exposure."], 23),
          notes="Speaker 3. Thank the audience and invite questions."),
]


def write_pptx(path: Path, slides: list = SLIDES, title: str = "Multi-modal Recommendation with Text and Images") -> None:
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


def write_pdf(path: Path, slides: list = SLIDES) -> None:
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


if __name__ == "__main__":
    write_pptx(OUT / "presentation.pptx")
    write_pdf(OUT / "presentation.pdf")
    print(f"{len(SLIDES)} slides written in {OUT}")
