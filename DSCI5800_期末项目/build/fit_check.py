# -*- coding: utf-8 -*-
"""Estimate whether table cells and text boxes fit their rows/boxes."""
import sys
from pptx import Presentation
EMU = 914400.0

def cjk_em(text):
    return sum(1.0 if ord(c) > 0x2E80 else 0.55 for c in text)

prs = Presentation(sys.argv[1])
SW, SH = prs.slide_width, prs.slide_height
problems = []
for i, slide in enumerate(prs.slides, 1):
    for sh in slide.shapes:
        left, top = sh.left, sh.top
        w, h = sh.width, sh.height
        if left + w > SW + 10000 or top + h > SH + 10000:
            problems.append((i, "shape out of slide", sh.name))
        if not sh.has_table:
            continue
        tbl = sh.table
        colw = [c.width / EMU for c in tbl.columns]
        total_h = 0
        for r_i, row in enumerate(tbl.rows):
            row_h = row.height / EMU
            need = row_h
            for c_i, cell in enumerate(row.cells):
                para_lines = 0
                for p in cell.text_frame.paragraphs:
                    txt = "".join(run.text for run in p.runs)
                    if not txt:
                        continue
                    pt = max((run.font.size.pt if run.font.size else 13) for run in p.runs)
                    avail = colw[c_i] - 0.2  # cell margins
                    em_w = cjk_em(txt) * pt / 72.0
                    para_lines += max(1, int(em_w / max(avail, 0.3)) + (1 if em_w % max(avail,0.3) else 0))
                line_h = 1.25 * (max((run.font.size.pt if run.font.size else 13)
                                     for p in cell.text_frame.paragraphs for run in p.runs) or 13) / 72.0
                need = max(need, para_lines * line_h + 0.12)
            if need > row_h + 0.05:
                problems.append((i, f"row {r_i} needs {need:.2f}in has {row_h:.2f}in", ""))
            total_h += max(need, row_h)
        bottom = (top / EMU) + total_h
        if bottom > SH / EMU - 0.2:
            problems.append((i, f"table bottom {bottom:.2f}in exceeds slide", ""))

print("problems:", len(problems))
for p in problems:
    print("  slide", p[0], "|", p[1], p[2])
