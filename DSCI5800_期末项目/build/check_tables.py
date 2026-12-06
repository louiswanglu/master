from pptx import Presentation
import sys
prs = Presentation(sys.argv[1])
for i, slide in enumerate(prs.slides, 1):
    for sh in slide.shapes:
        if sh.has_table:
            t = sh.table
            rows = len(t.rows); cols = len(t.columns)
            print(f"slide {i}: table {rows}x{cols}, w={round(sh.width/914400,2)}in h={round(sh.height/914400,2)}in")
            for r in range(rows):
                cells = [t.cell(r,c).text for c in range(cols)]
                longest = max(len(x) for x in cells)
                print("   ", [c[:28] for c in cells], "| longest", longest)
