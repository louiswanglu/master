# -*- coding: utf-8 -*-
"""Convert build/report.html (the rendered report) into a single Markdown file.

Mirrors what the PDF shows, mapping the report's own HTML conventions:
  div.cover      -> title block + metadata table
  div.sec        -> page-break marker (horizontal rule)
  h1..h5         -> # .. #####
  p.cap          -> italic caption line right above its table
  div.sp         -> blockquote (verbatim system prompt box)
  div.turn       -> "Turn N" heading + speaker labels
  table          -> GitHub pipe table
"""
import os
import re

import lxml.html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

IN_HTML = os.path.join(HERE, "report.html")
OUT_MD = os.path.join(ROOT, "submission", "DSCI5800_王_路_期末项目.md")

TICK = chr(96)


def inline(el):
    """Render an element's children as inline Markdown."""
    out = []

    def walk(node):
        if node.text:
            out.append(esc(node.text))
        for child in node:
            tag = child.tag if isinstance(child.tag, str) else ""
            if tag == "br":
                out.append("<br>")
            elif tag in ("b", "strong"):
                out.append("**" + inline(child).strip() + "**")
            elif tag in ("i", "em"):
                out.append("*" + inline(child).strip() + "*")
            elif tag == "code":
                out.append(TICK + (child.text_content() or "") + TICK)
            else:
                out.append(inline(child))
            if child.tail:
                out.append(esc(child.tail))

    walk(el)
    return "".join(out)


def esc(s):
    s = s.replace("\n", " ").replace("\r", " ")
    if "|" in s:
        s = s.replace("|", "\\|")
    return s


def squeeze(s):
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def cell(md):
    md = squeeze(md).replace("\n", "<br>")
    return md.strip().replace("\\|", "\\|")


def table(el):
    rows = []
    for tr in el.iter("tr"):
        kinds, cells = [], []
        for c in tr:
            if isinstance(c.tag, str) and c.tag in ("td", "th"):
                kinds.append(c.tag)
                cells.append(cell(inline(c)))
        if cells:
            rows.append((kinds, cells))
    if not rows:
        return ""
    if not any("th" in k for k, _ in rows):
        # header-less key/value table (the cover metadata): render as lines
        out = []
        for _, cells in rows:
            if len(cells) >= 2:
                out.append("- **" + cells[0] + "**：" + " ".join(cells[1:]))
            else:
                out.append("- " + cells[0])
        return "\n".join(out)
    ncol = max(len(c) for _, c in rows)
    if rows[0][0] and all(t == "th" for t in rows[0][0]):
        head = rows[0][1]
        body = [c for _, c in rows[1:]]
    else:
        head = [""] * ncol
        body = [c for _, c in rows]
    head = head + [""] * (ncol - len(head))
    lines = ["| " + " | ".join(head) + " |",
             "|" + "|".join([" --- "] * ncol) + "|"]
    for c in body:
        c = c + [""] * (ncol - len(c))
        lines.append("| " + " | ".join(c) + " |")
    return "\n".join(lines)


def blockquote(inner_md):
    lines = inner_md.split("\n")
    return "\n".join(("> " + ln) if ln.strip() else ">" for ln in lines)


def render(el):
    tag = el.tag if isinstance(el.tag, str) else ""
    cls = (el.get("class") or "").split()

    if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
        lvl = int(tag[1])
        return ["#" * lvl + " " + squeeze(inline(el))]

    if tag == "p":
        txt = squeeze(inline(el))
        if "cap" in cls:
            return ["*" + txt + "*"] if txt else []
        return [txt] if txt else []

    if tag == "pre":
        body = el.text_content().rstrip("\n")
        fence = TICK * 3
        return [fence, body, fence]

    if tag == "table":
        return [table(el)]

    if tag in ("ol", "ul"):
        return [render_list(el)]

    if tag == "div":
        if "cover" in cls:
            return [render_cover(el)]
        if "sp" in cls:
            return [blockquote(render_children(el))]
        if "turn" in cls:
            return [render_turn(el)]
        if "ai" in cls:
            return [render_ai(el)]
        return [render_children(el)]

    txt = squeeze(inline(el))
    return [txt] if txt else []


def render_children(container):
    parts = []
    if container.text and container.text.strip():
        parts.append(squeeze(container.text))
    for child in container:
        if not isinstance(child.tag, str):
            continue
        parts.extend(render(child))
    return "\n\n".join(p for p in parts if p.strip())


def render_list(el):
    ordered = el.tag == "ol"
    start = int(el.get("start") or 1)
    items, n = [], start
    for li in el:
        if not (isinstance(li.tag, str) and li.tag == "li"):
            continue
        txt = squeeze(inline(li))
        items.append(("%d. " % n if ordered else "- ") + txt)
        n += 1
    return "\n".join(items)


def render_turn(el):
    parts = []
    for child in el:
        if not isinstance(child.tag, str):
            continue
        cls = (child.get("class") or "").split()
        if "h" in cls:
            parts.append("### " + squeeze(child.text_content()))
        elif "user" in cls:
            parts.extend(render_user(child))
        elif "ai" in cls:
            parts.append(render_ai(child))
        elif child.tag == "p":
            parts.append(squeeze(inline(child)))
        else:
            parts.extend(render(child))
    return "\n\n".join(p for p in parts if p.strip())


def render_user(el):
    """The student bubble: keep its bold label, drop the redundant emphasis."""
    parts = []
    if el.text and el.text.strip():
        parts.append(squeeze(el.text))
    for child in el:
        if not isinstance(child.tag, str):
            continue
        if child.tag in ("b", "strong") and not parts:
            parts.append("**" + squeeze(child.text_content()) + "**")
            if child.tail and child.tail.strip():
                parts.append(squeeze(child.tail))
            continue
        parts.append(squeeze(inline(child)))
    return parts


def render_ai(el):
    label, rest = "", []
    if el.text and el.text.strip():
        rest.append(squeeze(el.text))
    for i, child in enumerate(el):
        if not isinstance(child.tag, str):
            continue
        if child.tag == "b" and i == 0 and not label:
            label = squeeze(child.text_content())
            if child.tail and child.tail.strip():
                rest.append(squeeze(child.tail))
            continue
        rest.extend(render(child))
    body = "\n\n".join(p for p in rest if p.strip())
    return ("**" + label + "**\n\n" + body).strip() if label else body


def _lines_of(el):
    raw = lxml.html.tostring(el, encoding="unicode")
    raw = re.sub(r"<[^>]+>", "|", raw).strip("|")
    return " ".join(x.strip() for x in raw.split("|") if x.strip())


def render_cover(el):
    parts = []
    title, sub = "", ""
    for child in el:
        if not isinstance(child.tag, str):
            continue
        cls = (child.get("class") or "").split()
        if "cover-title" in cls:
            title = _lines_of(child)
        elif "cover-sub" in cls:
            sub = _lines_of(child)
    if title:
        parts.append("# " + title)
    if sub:
        parts.append("## " + sub)
    for child in el:
        if not isinstance(child.tag, str):
            continue
        if child.tag == "table":
            parts.append(table(child))
        elif child.tag == "p":
            t = squeeze(inline(child))
            if t:
                parts.append(t)
    return "\n\n".join(p for p in parts if p.strip())


def build():
    doc = lxml.html.parse(IN_HTML)
    root = doc.getroot()
    t = root.find(".//title")
    doctitle = (t.text_content() if t is not None else "").strip()

    blocks, first = [], False
    for el in root.body:
        if not isinstance(el.tag, str):
            continue
        cls = (el.get("class") or "").split()
        if "cover" in cls:
            blocks.append(render_cover(el))
        elif "sec" in cls:
            if first:
                blocks.append("---")
            first = True
            blocks.append(render_children(el))
        else:
            blocks.extend(render(el))

    md = "\n\n".join(b.strip("\n") for b in blocks if b.strip())
    md = re.sub(r"\n{3,}", "\n\n", md)
    header = "<!-- %s -->\n\n" % doctitle if doctitle else ""
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(header + md + "\n")
    print("written", OUT_MD, len(md), "chars")


if __name__ == "__main__":
    build()
