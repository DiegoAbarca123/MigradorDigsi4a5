"""Salida del informe: Markdown, HTML (imprimible) y Word (.docx)."""
from __future__ import annotations

import html
import io
import re

from .teax_report import Report, Table

_INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")


# --------------------------------------------------------------------------- Markdown
def to_markdown(rep: Report) -> str:
    out = [f"# {rep.title}", "", f"- **A:** {rep.name_a}", f"- **B:** {rep.name_b}", f"- Generado: {rep.generated}", ""]
    for i, sec in enumerate(rep.sections, 1):
        out += [f"## {i}. {sec.title}", ""]
        for kind, val in sec.blocks:
            if kind == "h3":
                out += [f"### {val}", ""]
            elif kind in ("p", "note"):
                out += [f"_{val}_" if kind == "note" else str(val), ""]
            elif kind == "ul":
                out += [f"- {x}" for x in val] + [""]
            elif kind == "table":
                t: Table = val
                cell = lambda c: str(c).replace("|", "\\|").replace("\n", "<br>")
                out += ["| " + " | ".join(t.headers) + " |", "|" + "---|" * len(t.headers)]
                out += ["| " + " | ".join(cell(c) for c in r) + " |" for r in t.rows] + [""]
    return "\n".join(out)


# --------------------------------------------------------------------------- HTML
def _inline_html(text: str) -> str:
    parts = []
    for tok in _INLINE.split(str(text)):
        if tok.startswith("**") and tok.endswith("**"):
            parts.append(f"<b>{html.escape(tok[2:-2])}</b>")
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 1:
            parts.append(f"<i>{html.escape(tok[1:-1])}</i>")
        else:
            parts.append(html.escape(tok).replace("&lt;br&gt;", "<br>").replace("  \n", "<br>"))
    return "".join(parts)


CSS = """
:root{--fg:#1d2433;--muted:#5b6475;--line:#d9dee7;--head:#eef2f7;--acc:#0b6e99;--diff:#fff4e5;--bg:#fff}
@media (prefers-color-scheme: dark){:root{--fg:#e6e9ef;--muted:#a3abb9;--line:#3a4252;--head:#252b36;--acc:#5cc2ec;--diff:#3d3020;--bg:#161a21}}
body{font:14px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--fg);background:var(--bg);max-width:1200px;margin:0 auto;padding:24px 16px}
h1{font-size:24px;margin:0 0 8px}h2{font-size:19px;margin:32px 0 10px;padding-bottom:4px;border-bottom:2px solid var(--acc)}
h3{font-size:15px;margin:20px 0 8px}.meta{color:var(--muted);margin-bottom:16px}.note{color:var(--muted);font-style:italic}
table{border-collapse:collapse;width:100%;margin:8px 0 16px;font-size:12.5px}th,td{border:1px solid var(--line);padding:5px 7px;text-align:left;vertical-align:top}
th{background:var(--head)}tr.diff td{background:var(--diff)}td.flag{text-align:center;font-weight:bold;width:24px}
.wrap{overflow-x:auto}nav ol{columns:2;color:var(--acc)}nav a{color:inherit;text-decoration:none}
@media print{body{max-width:none}h2{break-after:avoid}tr{break-inside:avoid}}
"""


def to_html(rep: Report) -> str:
    h = [f"<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
         f"<title>{html.escape(rep.title)}</title><style>{CSS}</style></head><body>",
         f"<h1>{html.escape(rep.title)}</h1>",
         f"<div class='meta'><b>A:</b> {html.escape(rep.name_a)}<br><b>B:</b> {html.escape(rep.name_b)}<br>Generado: {rep.generated}</div>",
         "<nav><ol>" + "".join(f"<li><a href='#s{i}'>{html.escape(s.title)}</a></li>" for i, s in enumerate(rep.sections, 1)) + "</ol></nav>"]
    for i, sec in enumerate(rep.sections, 1):
        h.append(f"<h2 id='s{i}'>{i}. {html.escape(sec.title)}</h2>")
        for kind, val in sec.blocks:
            if kind == "h3":
                h.append(f"<h3>{html.escape(str(val))}</h3>")
            elif kind == "p":
                h.append(f"<p>{_inline_html(val)}</p>")
            elif kind == "note":
                h.append(f"<p class='note'>{_inline_html(val)}</p>")
            elif kind == "ul":
                h.append("<ul>" + "".join(f"<li>{_inline_html(x)}</li>" for x in val) + "</ul>")
            elif kind == "table":
                t: Table = val
                flag_col = t.headers[-1] == ""
                rows = []
                for r in t.rows:
                    cls = " class='diff'" if flag_col and r[-1] == "≠" else ""
                    cells = "".join(f"<td{' class=flag' if flag_col and j == len(r) - 1 else ''}>{_inline_html(c)}</td>"
                                    for j, c in enumerate(r))
                    rows.append(f"<tr{cls}>{cells}</tr>")
                h.append("<div class='wrap'><table><thead><tr>" + "".join(f"<th>{html.escape(x)}</th>" for x in t.headers)
                         + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
    h.append("</body></html>")
    return "\n".join(h)


# --------------------------------------------------------------------------- Word
def _add_runs(par, text: str) -> None:
    lines = str(text).replace("<br>", "\n").split("  \n")
    for li, line in enumerate(lines):
        if li:
            par.add_run().add_break()
        for tok in _INLINE.split(line):
            if tok.startswith("**") and tok.endswith("**"):
                par.add_run(tok[2:-2]).bold = True
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 1:
                par.add_run(tok[1:-1]).italic = True
            elif tok:
                par.add_run(tok)


def to_docx(rep: Report) -> bytes:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sect = doc.sections[0]
    sect.orientation = WD_ORIENT.LANDSCAPE
    sect.page_width, sect.page_height = sect.page_height, sect.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sect, side, Cm(1.6))
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)

    doc.add_heading(rep.title, 0)
    meta = doc.add_paragraph()
    _add_runs(meta, f"**A:** {rep.name_a}  \n**B:** {rep.name_b}  \nGenerado: {rep.generated}")

    def shade(cell, color: str) -> None:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), color)
        tcPr.append(shd)

    for i, sec in enumerate(rep.sections, 1):
        doc.add_heading(f"{i}. {sec.title}", 1)
        for kind, val in sec.blocks:
            if kind == "h3":
                doc.add_heading(str(val), 2)
            elif kind in ("p", "note"):
                par = doc.add_paragraph()
                _add_runs(par, val)
                if kind == "note":
                    for r in par.runs:
                        r.italic = True
                        r.font.color.rgb = RGBColor(0x5B, 0x64, 0x75)
            elif kind == "ul":
                for x in val:
                    _add_runs(doc.add_paragraph(style="List Bullet"), x)
            elif kind == "table":
                t: Table = val
                tbl = doc.add_table(rows=1, cols=len(t.headers))
                tbl.style = "Table Grid"
                for j, hdr in enumerate(t.headers):
                    c = tbl.rows[0].cells[j]
                    c.text = ""
                    c.paragraphs[0].add_run(hdr).bold = True
                    shade(c, "DCE6F0")
                flag_col = t.headers[-1] == ""
                for r in t.rows:
                    cells = tbl.add_row().cells
                    for j, val_ in enumerate(r):
                        cells[j].text = ""
                        _add_runs(cells[j].paragraphs[0], val_)
                        if flag_col and r[-1] == "≠":
                            shade(cells[j], "FFF4E5")
                for row in tbl.rows:
                    for c in row.cells:
                        for par in c.paragraphs:
                            for run in par.runs:
                                run.font.size = Pt(8.5)
                doc.add_paragraph()
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
