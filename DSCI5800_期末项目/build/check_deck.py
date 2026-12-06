# -*- coding: utf-8 -*-
"""Structural check: overflow risk, slide count, text presence."""
import sys
from pptx import Presentation
from pptx.util import Emu

path = sys.argv[1]
prs = Presentation(path)
SW, SH = prs.slide_width, prs.slide_height
print("slides:", len(prs.slides), "size:", round(SW/914400, 2), "x", round(SH/914400, 2), "in")

def est_width_in(text, pt):
    # rough: CJK glyph ~1.0em, latin ~0.55em
    em = 0.0
    for ch in text:
        em += 1.0 if ord(ch) > 0x2E80 else 0.55
    return em * pt / 72.0

issues = []
for i, slide in enumerate(prs.slides, 1):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        box_w = shape.width / 914400.0
        box_h = shape.height / 914400.0
        lines = 0
        for p in shape.text_frame.paragraphs:
            txt = "".join(r.text for r in p.runs)
            if not txt:
                continue
            pt = max((r.font.size.pt if r.font.size else 18) for r in p.runs)
            w = est_width_in(txt, pt)
            n = max(1, int(w / max(box_w, 0.1)) + (1 if w % max(box_w,0.1) else 0))
            lines += n
        need_h = lines * 1.45 * 20 / 72.0  # crude
        if lines and need_h > box_h * 1.6:
            issues.append((i, shape.text_frame.text[:40], round(box_w,1), round(box_h,1), lines))

print("possible overflow:", len(issues))
for x in issues:
    print("  slide", x[0], "|", x[1], "| box", x[2], "x", x[3], "| est lines", x[4])

for i, slide in enumerate(prs.slides, 1):
    texts = [s.text_frame.text.replace("\n"," / ")[:60] for s in slide.shapes if s.has_text_frame and s.text_frame.text.strip()]
    print(f"  s{i:02d}:", texts[0] if texts else "(no text)")
