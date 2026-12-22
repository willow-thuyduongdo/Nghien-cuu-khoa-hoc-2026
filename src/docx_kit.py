"""Công cụ dựng file Word: đoạn văn, bảng, hình, trích dẫn đánh số theo thứ tự xuất hiện. Dùng trong report_docx.py."""
import re

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from core import ROOT

FONT = "Times New Roman"


class Kit:
    def __init__(self):
        self.d, self.order, self.nt, self.nf = Document(), [], 0, 0
        R = pd.read_csv(ROOT / "docs/tong-quan/tham-khao.csv", dtype=str).fillna("").set_index("ma")
        M = pd.read_csv(ROOT / "docs/tong-quan/ma-hoa.csv").set_index("ma").muc_doc
        self.ref, self.read = R, M
        s = self.d.sections[0]
        s.page_width, s.page_height, s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(21), Cm(29.7), Cm(3), Cm(2), Cm(2.2), Cm(2.2)
        st = self.d.styles
        self.font(st["Normal"], 13)
        st["Normal"].paragraph_format.space_after, st["Normal"].paragraph_format.line_spacing = Pt(6), 1.25
        for n, size, before in ((1, 17, 18), (2, 14, 14), (3, 13, 10)):
            h = st[f"Heading {n}"]
            self.font(h, size, True)
            h.font.color.rgb, h.font.italic = RGBColor(0x0E, 0x3D, 0x7E) if n < 3 else RGBColor(0x19, 0x19, 0x19), False
            h.paragraph_format.space_before, h.paragraph_format.space_after, h.paragraph_format.keep_with_next = Pt(before), Pt(6), True
        self.font(st["Caption"], 11)
        st["Caption"].font.color.rgb, st["Caption"].font.bold, st["Caption"].font.italic = RGBColor(0x44, 0x44, 0x44), False, False
        for n in ("List Bullet", "List Number"):
            st[n].paragraph_format.space_after = Pt(3)
        from docx.enum.style import WD_STYLE_TYPE
        for n, ind in (("TOC 1", 0), ("TOC 2", .6)):
            t = st.add_style(n.lower(), WD_STYLE_TYPE.PARAGRAPH, True); t.base_style = st["Normal"]
            t.paragraph_format.space_after, t.paragraph_format.line_spacing, t.paragraph_format.left_indent = Pt(1), 1, Cm(ind)
            self.font(t, 12)
            from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
            t.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.field(p, "PAGE")
        s.different_first_page_header_footer = True

    @staticmethod
    def font(style, size, bold=None):
        style.font.name, style.font.size = FONT, Pt(size)
        if bold is not None:
            style.font.bold = bold
        rp = style.element.get_or_add_rPr()
        f = rp.get_or_add_rFonts()
        for a in ("ascii", "hAnsi", "eastAsia", "cs"):
            f.set(qn(f"w:{a}"), FONT)
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            f.attrib.pop(qn(f"w:{a}"), None)

    @staticmethod
    def field(p, code, text=""):
        for kind, t in (("begin", None), (None, code), ("separate", None), ("t", text), ("end", None)):
            r = p.add_run()
            if kind == "t":
                r.text = t
            elif kind is None:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = t; r._r.append(e)
            else:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind); r._r.append(e)

    def cite(self, codes):
        n = []
        for c in codes:
            if c not in self.ref.index:
                raise KeyError(f"không có trong danh mục: {c}")
            if c not in self.order:
                self.order.append(c)
            n.append(self.order.index(c) + 1)
        n, out, i = sorted(set(n)), [], 0
        while i < len(n):
            j = i
            while j + 1 < len(n) and n[j + 1] == n[j] + 1:
                j += 1
            out.append(str(n[i]) if j == i else f"{n[i]}, {n[j]}" if j == i + 1 else f"{n[i]}–{n[j]}")
            i = j + 1
        return "[" + ", ".join(out) + "]"

    def rich(self, p, text, size=None):
        text = re.sub(r"\[@([^\]]+)\]", lambda m: self.cite([c.strip() for c in m[1].split(",")]), text)
        for part in re.split(r"(\*\*.+?\*\*|__.+?__)", text):
            if part:
                r = p.add_run(part.strip("*") if part.startswith("**") else part[2:-2] if part.startswith("__") else part)
                r.bold, r.italic = part.startswith("**") or None, part.startswith("__") or None
                if size:
                    r.font.size = Pt(size)
        return p

    def h(self, n, t, new_page=False):
        p = self.d.add_heading(t, n)
        p.paragraph_format.page_break_before = new_page

    def p(self, t, **k):
        p = self.rich(self.d.add_paragraph(), t)
        p.alignment = k.get("align", WD_ALIGN_PARAGRAPH.JUSTIFY)
        return p

    def ul(self, items, style="List Bullet"):
        for t in items:
            self.rich(self.d.add_paragraph(style=style), t)

    def table(self, title, rows, widths, size=10.5, note=None):
        if title:
            self.nt += 1
            c = self.d.add_paragraph(style="Caption"); self.rich(c, f"**Bảng {self.nt}.** {title}")
            c.paragraph_format.keep_with_next, c.paragraph_format.space_before, c.paragraph_format.space_after = True, Pt(8), Pt(4)
        t = self.d.add_table(len(rows), len(rows[0]))
        t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        b = OxmlElement("w:tblBorders")
        for e in ("top", "bottom", "insideH"):
            x = OxmlElement(f"w:{e}")
            for k, v in (("val", "single"), ("sz", "4" if e == "insideH" else "8"), ("space", "0"), ("color", "C2C2C2" if e == "insideH" else "444444")):
                x.set(qn(f"w:{k}"), v)
            b.append(x)
        t._tbl.tblPr.append(b)
        for i, r in enumerate(rows):
            for j, v in enumerate(r):
                c = t.cell(i, j); c.width = Cm(widths[j])
                p = c.paragraphs[0]; p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(2), 1.05
                p.paragraph_format.space_before = Pt(2)
                self.rich(p, f"**{v}**" if i == 0 else str(v), size)
                if len(rows) <= 14 and i < len(rows) - 1:
                    p.paragraph_format.keep_with_next = True
            tp = t.rows[i]._tr.get_or_add_trPr()
            e = OxmlElement("w:cantSplit"); tp.append(e)
            if i == 0:
                tp.append(OxmlElement("w:tblHeader"))
                for c in t.rows[0].cells:
                    s = OxmlElement("w:shd")
                    for k, v in (("val", "clear"), ("color", "auto"), ("fill", "EAF2FC")):
                        s.set(qn(f"w:{k}"), v)
                    c._tc.get_or_add_tcPr().append(s)
        e = self.d.add_paragraph()
        if note:
            self.rich(e, note, 10)
        e.paragraph_format.space_after = Pt(6)
        if not note:
            e.paragraph_format.line_spacing = .5

    def fig(self, name, caption, alt, width=16):
        self.nf += 1
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next, p.paragraph_format.space_after = True, Pt(2)
        r = p.add_run().add_picture(str(ROOT / f"reports/figures/bao-cao/{name}.png"), width=Cm(width))
        r._inline.docPr.set("descr", alt)
        c = self.d.add_paragraph(style="Caption"); self.rich(c, f"**Hình {self.nf}.** {caption}"); c.paragraph_format.space_after = Pt(10)

    def toc(self):
        p = self.d.add_paragraph(); p.paragraph_format.page_break_before = True; p.paragraph_format.space_after = Pt(8)
        q = p.add_run("Mục lục"); q.bold, q.font.size = True, Pt(16); q.font.color.rgb = self.d.styles["Heading 1"].font.color.rgb
        self.field(self.d.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "Nhấn chuột phải, chọn Update Field để cập nhật mục lục.")

    def references(self):
        for i, c in enumerate(self.order, 1):
            r = self.ref.loc[c]
            vol = r.tap + (f"({r.so})" if r.so else "")
            tail = ", ".join(x for x in (vol, r.trang) if x)
            mark = {"toan_van": "", "tom_tat": " [T]"}.get("tom_tat" if c == "PP17" else self.read.get(c), " [P]")
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent, p.paragraph_format.space_after, p.paragraph_format.line_spacing = Cm(1), Cm(-1), Pt(3), 1
            for t, it in ((f"[{i}] {r.tac_gia} ({str(r.nam).split('.')[0]}). {r.ten}. ", None), (r.nguon, True), (f"{', ' + tail if tail else ''}. https://doi.org/{r.doi}{mark}", None)):
                q = p.add_run(t); q.italic, q.font.size = it, Pt(10)
