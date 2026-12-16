"""Build the Semester 8 project synopsis from the official Amity synopsis template.

Input : sem8_major/submission/templates/synopsis_format_December_2026.docx (the form as supplied)
Text  : content.py in this folder (every word that goes into the form)
Output: sem8_major/submission/source_docx/G148_Sem8_Synopsis.docx

Only word/document.xml is changed; every other part of the template (logo, styles, settings) is
copied unchanged. The PDF is exported by Word (export step in build.ps1), not printed to an image.

Run from any folder:  python build_synopsis.py
"""
import os
import re
import sys
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content as C  # noqa: E402

SUBMISSION = os.path.normpath(os.path.join(HERE, "..", ".."))
TEMPLATE = os.path.join(SUBMISSION, "templates", "synopsis_format_December_2026.docx")
OUT = os.path.join(SUBMISSION, "source_docx", "G148_Sem8_Synopsis.docx")

TEXT_W = 9360          # US Letter 12240 twips minus two 1440-twip margins (the template's page)
BORDER = ('<w:tblBorders>' + ''.join(
    '<w:%s w:val="single" w:sz="4" w:space="0" w:color="000000"/>' % side
    for side in ("top", "left", "bottom", "right", "insideH", "insideV")) + '</w:tblBorders>')


# ------------------------------------------------------------------ run and paragraph helpers
def run(text, bold=False, italic=False, sz=24, color=None, font=None):
    rpr = ""
    if font:
        rpr += '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (font, font, font)
    if bold:
        rpr += "<w:b/><w:bCs/>"
    if italic:
        rpr += "<w:i/><w:iCs/>"
    if color:
        rpr += '<w:color w:val="%s"/>' % color
    rpr += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (sz, sz)
    return '<w:r><w:rPr>%s</w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))


def rich(text, sz=24, bold=False):
    """Text with **bold** and *italic* spans -> runs. No other markup is recognised."""
    out = []
    for i, part in enumerate(re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text)):
        if not part:
            continue
        if part.startswith("**"):
            out.append(run(part[2:-2], bold=True, sz=sz))
        elif part.startswith("*"):
            out.append(run(part[1:-1], italic=True, bold=bold, sz=sz))
        else:
            out.append(run(part, bold=bold, sz=sz))
    return "".join(out)


def para(runs, jc="both", left=0, hanging=0, before=0, after=120, line=360, keep_next=False,
         tabs=None):
    ppr = "<w:pPr>"
    if keep_next:
        ppr += "<w:keepNext/>"
    if tabs:
        ppr += "<w:tabs>" + "".join('<w:tab w:val="left" w:pos="%d"/>' % t for t in tabs) + "</w:tabs>"
    ppr += '<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>' % (before, after, line)
    if left or hanging:
        ppr += '<w:ind w:left="%d" w:hanging="%d"/>' % (left, hanging)
    ppr += '<w:jc w:val="%s"/></w:pPr>' % jc
    return "<w:p>%s%s</w:p>" % (ppr, runs)


def body(text):
    return para(rich(text))


def numbered(items, sz=24, after=80):
    """1. text / 2. text with a hanging indent (manual numbers: the template has no numbering part)."""
    return "".join(para(run("%d." % i, sz=sz) + "<w:r><w:tab/></w:r>" + rich(t, sz=sz),
                        left=426, hanging=426, after=after, tabs=[426])
                   for i, t in enumerate(items, 1))


def cell(width, runs, fill=None, jc="left", span=1, keep_next=False):
    tcpr = '<w:tcPr><w:tcW w:w="%d" w:type="dxa"/>' % width
    if span > 1:
        tcpr += '<w:gridSpan w:val="%d"/>' % span
    if fill:
        tcpr += '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill
    tcpr += '<w:vAlign w:val="center"/></w:tcPr>'
    return ("<w:tc>%s<w:p><w:pPr>%s<w:spacing w:before=\"20\" w:after=\"20\" w:line=\"240\" "
            "w:lineRule=\"auto\"/><w:jc w:val=\"%s\"/></w:pPr>%s</w:p></w:tc>"
            % (tcpr, "<w:keepNext/>" if keep_next else "", jc, runs))


def table(widths, rows):
    """rows: list of (cells_xml, is_header). Fixed layout, single black borders, centred."""
    assert sum(widths) <= TEXT_W, (sum(widths), TEXT_W)
    tblpr = ('<w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/>%s'
             '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/>'
             '<w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr>' % (sum(widths), BORDER))
    grid = "<w:tblGrid>" + "".join('<w:gridCol w:w="%d"/>' % w for w in widths) + "</w:tblGrid>"
    trs = "".join("<w:tr><w:trPr><w:cantSplit/>%s</w:trPr>%s</w:tr>"
                  % ("<w:tblHeader/>" if hdr else "", cells) for cells, hdr in rows)
    return "<w:tbl>%s%s%s</w:tbl>" % (tblpr, grid, trs)


def text_table(widths, header, rows, sz=20):
    hdr = "".join(cell(w, run(h, bold=True, sz=sz), fill="D9D9D9") for w, h in zip(widths, header))
    out = [(hdr, True)]
    for r in rows:
        out.append(("".join(cell(w, rich(v, sz=sz)) for w, v in zip(widths, r)), False))
    return table(widths, out) + para("", after=60, line=240)


def pert_table(activities, n_weeks, first_w=3536):
    """Week-tick chart in the style of the Semester 7 progress reports: one row per activity,
    a blue cell with a white tick in every week the activity is scheduled. Every row but the last
    keeps with the next, so Word moves the chart to a new page instead of splitting it."""
    week_w = (TEXT_W - first_w) // n_weeks
    widths = [first_w] + [week_w] * n_weeks
    hdr = cell(first_w, run("Activity", bold=True, sz=16, color="FFFFFF"), fill="1F4E79",
               keep_next=True)
    hdr += "".join(cell(week_w, run("W%d" % w, bold=True, sz=14, color="FFFFFF"), fill="1F4E79",
                        jc="center", keep_next=True) for w in range(1, n_weeks + 1))
    rows = [(hdr, True)]
    for i, (name, weeks) in enumerate(activities):
        bad = [w for w in weeks if not 1 <= w <= n_weeks]
        assert not bad, (name, bad)
        keep = i < len(activities) - 1
        cells = cell(first_w, run(name, sz=16), keep_next=keep)
        for w in range(1, n_weeks + 1):
            if w in weeks:
                cells += cell(week_w, run("✓", bold=True, sz=16, color="FFFFFF",
                                          font="Segoe UI Symbol"), fill="2E75B6", jc="center",
                              keep_next=keep)
            else:
                cells += cell(week_w, run("", sz=16), jc="center", keep_next=keep)
        rows.append((cells, False))
    return table(widths, rows) + para("", after=60, line=240)


# ------------------------------------------------------------------ template surgery
def para_spans(xml):
    """(start, end) of every top-level-or-nested <w:p ...>...</w:p> in document order."""
    return [(m.start(), m.end()) for m in re.finditer(r"<w:p[ >].*?</w:p>|<w:p/>", xml, re.S)]


def para_text(p):
    return "".join(re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>", p, re.S))


def find_para(xml, startswith, occurrence=1):
    hits = [(s, e) for s, e in para_spans(xml) if para_text(xml[s:e]).strip().startswith(startswith)]
    if len(hits) < occurrence:
        raise SystemExit("template paragraph not found: %r" % startswith)
    return hits[occurrence - 1]


def append_to_para(xml, startswith, runs):
    s, e = find_para(xml, startswith)
    return xml[:e - len("</w:p>")] + runs + xml[e - len("</w:p>"):]


def insert_after_para(xml, startswith, new_xml):
    s, e = find_para(xml, startswith)
    return xml[:e] + new_xml + xml[e:]


def fill_team_table(xml):
    t0 = xml.index("<w:tbl>")
    t1 = xml.index("</w:tbl>", t0) + len("</w:tbl>")
    tbl = xml[t0:t1]
    tbl = append_cell_text(tbl, "Programme:-", " " + C.PROGRAMME)
    tbl = append_cell_text(tbl, "Year/Semester:-", " " + C.YEAR_SEMESTER)
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, re.S)
    data_rows = rows[2:]                         # rows 0-1 are the header rows of the form
    assert len(data_rows) >= len(C.TEAM), "the form has fewer member rows than team members"
    for row, member in zip(data_rows, C.TEAM):
        filled = row
        empties = re.findall(r"<w:p [^>]*>(?:(?!</w:p>).)*?</w:pPr></w:p>", filled, re.S)
        assert len(empties) == 4, "unexpected member-row layout"
        for p, value in zip(empties, member):
            if not value:
                continue
            new_p = p.replace("<w:rPr>", '<w:spacing w:line="272" w:lineRule="exact"/>'
                              '<w:ind w:left="102"/><w:rPr>', 1)
            new_p = new_p[:-len("</w:p>")] + run(value) + "</w:p>"
            filled = filled.replace(p, new_p, 1)
        tbl = tbl.replace(row, filled, 1)
    return xml[:t0] + tbl + xml[t1:]


def append_cell_text(tbl, label, text):
    """Append a run to the table paragraph whose text starts with label (the form splits labels
    such as 'Programme:-' over several runs, so match on the joined text)."""
    return append_to_para(tbl, label, run(text))


def build():
    with zipfile.ZipFile(TEMPLATE) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    xml = parts["word/document.xml"].decode("utf-8")

    # header block
    xml, n = re.subn(r"(<w:t>)B\. Tech \([^)<]*\)(</w:t>)", r"\g<1>B. Tech (%s)\g<2>" % C.BRANCH, xml)
    assert n == 1, "B. Tech placeholder not found"
    xml = append_to_para(xml, "Group No.:", run(C.GROUP_NO))
    xml = append_to_para(xml, "Project Title:", run(C.TITLE))
    xml = append_to_para(xml, "Area:", run(C.AREA))
    xml = append_to_para(xml, "Project Guide:", run(" " + C.GUIDE))
    xml = fill_team_table(xml)

    # sections, in the form's order; each block goes directly under its heading
    xml = insert_after_para(xml, "Abstract/Project", "".join(body(p) for p in C.ABSTRACT))
    xml = insert_after_para(xml, "Methodology to be adopted", C.methodology_xml(sys.modules[__name__]))
    xml = insert_after_para(xml, "Resource requirement", C.resources_xml(sys.modules[__name__]))
    xml = insert_after_para(xml, "Justification of the project", "".join(body(p) for p in C.JUSTIFICATION))
    xml = insert_after_para(xml, "PERT Chart/Schedule", C.schedule_xml(sys.modules[__name__]))
    # author-date list as in the Semester 7 report: alphabetical, hanging indent, no numbers
    assert C.REFERENCES == sorted(C.REFERENCES, key=str.lower), "references must be alphabetical"
    refs = "".join(para(rich(r), jc="left", left=567, hanging=567, after=100, line=264)
                   for r in C.REFERENCES)
    xml = insert_after_para(xml, "References:", refs)

    # signature block: guide's name under "Name and Signature of project guide"; date
    s, e = find_para(xml, "Signature(s) of project team")
    sig = para(run("\t" + C.GUIDE, bold=False), jc="left", after=0, line=240, tabs=[C.GUIDE_TAB])
    xml = xml[:e] + sig + xml[e:]
    xml = append_to_para(xml, "Date:", run(" " + C.DATE))

    parts["word/document.xml"] = xml.encode("utf-8")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with zipfile.ZipFile(TEMPLATE) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename.endswith("/"):
                continue                         # no folder entries (Word can refuse them)
            zout.writestr(info, parts[info.filename])
    os.replace(tmp, OUT)
    words = len(" ".join(C.ABSTRACT).split())
    print("wrote %s (abstract %d words)" % (OUT, words))
    if words < 250:
        raise SystemExit("abstract is under the form's 250-word minimum")


if __name__ == "__main__":
    build()
