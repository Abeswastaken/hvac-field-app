"""Master offline copy: landscape cover and linked contents, then every sheet, with bookmarks and master page
numbers stamped bottom right (the sheets keep that corner of the footer free)."""
import os

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, NameObject, NullObject, NumberObject
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas as rl_canvas

from layout import GREY, ML, MR, PH, PW, RULE

PARTS = (("troubleshooting", "Troubleshooting"), ("closeout", "Close-out"))
MASTER_NAME = "MASTER-field-checklists.pdf"


def build_front(path, entries, build_date):
    """Cover (page 1) and contents (page 2). Returns link rects for the contents page."""
    c = rl_canvas.Canvas(path, pagesize=(PW, PH))
    c.setTitle("Field checklists - master offline copy")
    x0, x1 = ML + 20, PW - MR - 20
    c.setFont("DVB", 24)
    c.drawString(x0, PH - 90, "Field checklists")
    c.setFont("DV", 15)
    c.drawString(x0, PH - 114, "Master offline copy")
    c.setLineWidth(1.4)
    c.line(x0, PH - 126, x1, PH - 126)
    c.setFont("DV", 9.5)
    c.drawString(x0, PH - 145, f"Built {build_date}. {len(entries)} base checklists, fill in by hand.")
    y = PH - 178
    c.setFont("DVB", 10)
    c.drawString(x0, y, "Checklists in this copy")
    y -= 16
    for e in entries:
        c.setFont("DV", 9)
        c.drawString(x0 + 8, y, e["title"])
        c.setFillColor(GREY)
        c.drawRightString(x0 + 470, y, f"FA-{e['id']} v{e['version']}  ·  {e['n']} pages")
        c.setFillColor(colors.black)
        y -= 13.5
    y -= 12
    c.setFont("DVB", 10)
    c.drawString(x0, y, "How to use")
    y -= 15
    howto = [
        "Each checklist is the troubleshooting sheet: it covers every reading and check of the Operational and Comprehensive",
        "checks. Fill what applies and mark lines not checked n/a. CLOSE-OUT (steps, findings) is always at the end.",
        "Circled numbers 1-5 mark refrigeration test points; P1, P2... mark static pressure ports.",
        "A line or section marked with a tag in brackets, like (3-ph), applies only when the tag holds; each sheet's tag",
        "legend is on its first page.",
        "These are plain checklists. Normal values, sources and their status (verified, secondary, unverified...) are in",
        "the app and references.json, not on paper. The nameplate / IOM governs.",
    ]
    c.setFont("DV", 9)
    for ln in howto:
        c.drawString(x0 + 8, y, ln)
        y -= 12.5
    c.setFont("DV", 7)
    c.setFillColor(GREY)
    c.drawString(x0, 26, "Each checklist is also provided as its own PDF.")
    c.setFillColor(colors.black)
    c.showPage()
    # contents
    c.setFont("DVB", 16)
    c.drawString(x0, PH - 60, "Contents")
    c.setLineWidth(1.2)
    c.line(x0, PH - 70, x1, PH - 70)
    links = []
    y = PH - 94
    for e in entries:
        c.setFont("DVB", 10)
        title = e["title"]
        c.drawString(x0, y, title)
        pg = str(e["start"] + 1)
        c.drawRightString(x1, y, pg)
        tw = pdfmetrics.stringWidth(title, "DVB", 10)
        pw = pdfmetrics.stringWidth(pg, "DVB", 10)
        c.setFont("DV", 10)
        c.setFillColor(RULE)
        dx0, dx1 = x0 + tw + 6, x1 - pw - 6
        dw = pdfmetrics.stringWidth(". ", "DV", 10)
        if dx1 > dx0:
            c.drawString(dx0, y, ". " * int((dx1 - dx0) / dw))
        c.setFillColor(colors.black)
        links.append(((x0 - 2, y - 3, x1 + 2, y + 11), e["start"]))
        y -= 13.5
        x = x0 + 14
        c.setFont("DV", 8.5)
        for pid, ptitle in PARTS:
            if pid not in e["parts"]:
                continue
            txt = f"{ptitle} p. {e['parts'][pid] + 1}"
            w = pdfmetrics.stringWidth(txt, "DV", 8.5)
            c.setFillColor(colors.HexColor("#1F4E8C"))
            c.drawString(x, y, txt)
            links.append(((x - 1, y - 3, x + w + 1, y + 9), e["parts"][pid]))
            x += w + 18
        c.setFillColor(colors.black)
        y -= 19.5
    c.setFont("DV", 7)
    c.setFillColor(GREY)
    c.drawString(x0, 26, "Entries are links. Page numbers are master page numbers (bottom right of each page).")
    c.showPage()
    c.save()
    return links


def build_stamps(path, n_total, first):
    c = rl_canvas.Canvas(path, pagesize=(PW, PH))
    for i in range(n_total):
        if i >= first:
            c.setFont("DVB", 7.5)
            c.drawRightString(PW - MR, 8.5, f"Master page {i + 1}")
        c.showPage()
    c.save()


def build_master(out_dir, built, build_date, scratch):
    """built: [(template, pdf path, pages, anchors)] in index order."""
    entries, start = [], 2
    for t, path, n, anchors in built:
        parts = {k: start + v - 1 for k, v in anchors.items() if k in dict(PARTS)}
        entries.append({"id": t["id"], "title": t["title"], "version": t.get("version", ""), "start": start,
                        "parts": parts, "path": path, "n": n})
        start += n
    front = os.path.join(scratch, "_front.pdf")
    links = build_front(front, entries, build_date)
    w = PdfWriter()
    w.append(PdfReader(front))
    for e in entries:
        w.append(PdfReader(e["path"]), import_outline=False)
    total = len(w.pages)
    stamps = os.path.join(scratch, "_stamps.pdf")
    build_stamps(stamps, total, 1)
    sr = PdfReader(stamps)
    for i in range(1, total):
        w.pages[i].merge_page(sr.pages[i])
    toc = w.pages[1]
    annots = toc.get("/Annots")
    annots = annots.get_object() if annots is not None else ArrayObject()
    for rect, target in links:
        # local GoTo destinations point at the page object itself, or Acrobat ignores the link
        link = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
            NameObject("/Border"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),
            NameObject("/Dest"): ArrayObject([w.pages[target].indirect_reference, NameObject("/XYZ"),
                                             NullObject(), NullObject(), NullObject()]),
        })
        annots.append(w._add_object(link))
    toc[NameObject("/Annots")] = annots
    w.add_outline_item("Cover", 0)
    w.add_outline_item("Contents", 1)
    for e in entries:
        par = w.add_outline_item(e["title"], e["start"])
        for pid, ptitle in PARTS:
            if pid in e["parts"]:
                w.add_outline_item(ptitle, e["parts"][pid], parent=par)
    w.add_metadata({"/Title": "Field checklists - master offline copy", "/Subject": f"Built {build_date}"})
    out = os.path.join(out_dir, MASTER_NAME)
    with open(out, "wb") as fh:
        w.write(fh)
    return out, entries, total
