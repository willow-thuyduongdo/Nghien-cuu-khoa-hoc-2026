"""Công cụ dựng PowerPoint: khung slide có chủ đề màu và phông thống nhất, biểu đồ gốc của PowerPoint. Dùng trong slides.py và poster.py."""
import copy
import re

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from core import ROOT

THEME = {"dk1": "191919", "lt1": "FFFFFF", "dk2": "0E3D7E", "lt2": "EAF2FC", "accent1": "257DE0", "accent2": "F47230", "accent3": "9DC8F7", "accent4": "DC3C3D", "accent5": "0E3D7E", "accent6": "C2C2C2", "hlink": "1B64BE", "folHlink": "666666"}
INK, NAVY, PALE, WHITE, BLUE, LIGHT, RED = TC.TEXT_1, TC.TEXT_2, TC.BACKGROUND_2, TC.BACKGROUND_1, TC.ACCENT_1, TC.ACCENT_3, TC.ACCENT_4
GREY = RGBColor(0x66, 0x66, 0x66)
FIG = ROOT / "reports/figures/bao-cao"


def color(obj, c):
    if isinstance(c, RGBColor):
        obj.rgb = c
    else:
        obj.theme_color = c


class Deck:
    def __init__(self, w, h, title_size=30, margin=.6, title_h=1.15):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = Inches(w), Inches(h)
        self.w, self.hh, self.m = w, h, margin
        self.theme()
        L = self.p.slide_layouts[5]  # chỉ có tiêu đề
        for ph in list(L.placeholders):
            if ph.placeholder_format.type is not None and ph.placeholder_format.idx in (10, 11):
                ph._element.getparent().remove(ph._element)
            elif ph.placeholder_format.idx == 12:
                ph.left, ph.top, ph.width, ph.height = Inches(w - margin - 1), Inches(h - .5), Inches(1), Inches(.3)
            elif ph.placeholder_format.idx == 0:
                ph.left, ph.top, ph.width, ph.height = Inches(margin), Inches(.4), Inches(w - 2 * margin), Inches(title_h)
                b = ph._element.txBody.find(qn("a:bodyPr")); b.set("anchor", "t"); b.set("lIns", "0"); b.set("tIns", "0")
                for e in list(b):
                    b.remove(e)
                ls = ph._element.txBody.find(qn("a:lstStyle"))
                for e in list(ls):
                    ls.remove(e)
                ls.append(etree.fromstring(f'<a:lvl1pPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" algn="l"><a:lnSpc><a:spcPct val="95000"/></a:lnSpc><a:defRPr sz="{title_size * 100}" b="1"><a:solidFill><a:schemeClr val="tx2"/></a:solidFill></a:defRPr></a:lvl1pPr>'))
        self.layout = L

    def theme(self):
        part = [r.target_part for r in self.p.slide_master.part.rels.values() if r.reltype.endswith("/theme")][0]
        x = part.blob.decode("utf8")
        for k, v in THEME.items():
            x = re.sub(rf"<a:{k}>.*?</a:{k}>", f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>', x, flags=re.S)
        x = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*', r"\1Arial", x)
        part._blob = x.encode("utf8")

    def slide(self, title, notes="", dark=False, number=True):
        s = self.p.slides.add_slide(self.layout)
        s.shapes.title.text = title
        if dark:
            s.background.fill.solid(); s.background.fill.fore_color.theme_color = NAVY
            s.shapes.title.text_frame.paragraphs[0].runs[0].font.color.theme_color = WHITE
        if number and not dark:
            for ph in self.layout.placeholders:
                if ph.placeholder_format.idx == 12:
                    s.shapes._spTree.append(copy.deepcopy(ph._element))
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        return s


def text(s, x, y, w, h, items, size=16, c=INK, bold=False, align=None, anchor=None, gap=6, name=None):
    """items: chuỗi hoặc danh sách; **đậm** được hỗ trợ; dòng bắt đầu bằng '- ' là gạch đầu dòng."""
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); f = b.text_frame
    f.word_wrap = True; f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    if anchor:
        f.vertical_anchor = anchor
    write(f, items, size, c, bold, align, gap)
    if name:
        b.name = name
    return b


def write(f, items, size, c, bold=False, align=None, gap=6):
    for i, t in enumerate([items] if isinstance(items, str) else items):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph()
        p.space_after = Pt(gap)
        if align:
            p.alignment = align
        if t.startswith("- "):
            t = t[2:]
            pp = p._p.get_or_add_pPr(); ind = int(size * 12700 * 1.1); pp.set("marL", str(ind)); pp.set("indent", str(-ind))
            e = etree.SubElement(pp, qn("a:buChar")); e.set("char", "•")
        for part in re.split(r"(\*\*.+?\*\*)", t):
            if part:
                r = p.add_run(); r.text = part.strip("*") if part.startswith("**") else part
                r.font.size, r.font.bold = Pt(size), bold or part.startswith("**"); color(r.font.color, c)


def card(s, x, y, w, h, fill=PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Thẻ"):
    r = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid(); color(r.fill.fore_color, fill); r.line.fill.background(); r.shadow.inherit = False; r.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        r.adjustments[0] = min(.12 / min(w, h), .5)
    return r


def stat(s, x, y, w, h, value, label, size=34, lab=14, fill=PALE, c=NAVY):
    card(s, x, y, w, h, fill)
    text(s, x + .2, y + .15, w - .4, size / 72 * 1.25, value, size, c, True)
    text(s, x + .2, y + .15 + size / 72 * 1.3, w - .4, h - size / 72 * 1.3 - .25, label, lab, INK if fill == PALE else c)


def picture(s, name, x, y, w=None, h=None, alt=""):
    k = {a: Inches(v) for a, v in (("width", w), ("height", h)) if v}
    p = s.shapes.add_picture(str(FIG / f"{name}.png"), Inches(x), Inches(y), **k)
    p._element.nvPicPr.cNvPr.set("descr", alt)
    return p


def bars(s, x, y, w, h, cats, series, fmt="0%", size=14, highlight=None, horizontal=True, legend=None, gap=55, vmax=None, vmin=0, colors=None, alt=""):
    """Biểu đồ cột gốc của PowerPoint. series: {tên: danh sách số}. highlight: vị trí cột tô đậm (một chuỗi số)."""
    cd = CategoryChartData(number_format=fmt); cd.categories = cats[::-1] if horizontal else cats
    for n, v in (list(series.items())[::-1] if horizontal else series.items()):  # cột ngang: chuỗi cuối nằm trên cùng
        cd.add_series(n, [float(i) for i in (v[::-1] if horizontal else v)])
    g = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    g._element.nvGraphicFramePr.cNvPr.set("descr", alt)
    ch = g.chart
    ch.font.size = Pt(size); ch.font.color.theme_color = INK
    ch.has_title = False
    ch.has_legend = len(series) > 1 if legend is None else legend
    if ch.has_legend:
        ch.legend.position, ch.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
        ch.legend.font.size = Pt(size)
    va, ca = ch.value_axis, ch.category_axis
    va.visible = False; va.has_major_gridlines = False; va.minimum_scale = vmin
    if vmax:
        va.maximum_scale = vmax
    ca.format.line.color.theme_color = TC.ACCENT_6; ca.has_major_gridlines = False
    ca.tick_labels.font.size = Pt(size)
    from pptx.enum.chart import XL_TICK_MARK, XL_TICK_LABEL_POSITION
    ca.major_tick_mark = XL_TICK_MARK.NONE; ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    pl = ch.plots[0]; pl.gap_width, pl.overlap = gap, -10
    pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format, dl.number_format_is_linked, dl.position, dl.show_value = fmt, False, XL_LABEL_POSITION.OUTSIDE_END, True
    dl.font.size = Pt(size)
    for i, q in enumerate(pl.series):
        q.invert_if_negative = False
        if fmt == "0.00":  # nhãn cố định dấu phẩy, không phụ thuộc ngôn ngữ của máy mở file
            for j, val in enumerate(q.values):
                tf = q.points[j].data_label.text_frame; tf.text = f"{val:.2f}".replace(".", ",")
                tf.paragraphs[0].runs[0].font.size = Pt(size); q.points[j].data_label.position = XL_LABEL_POSITION.OUTSIDE_END
        q.format.fill.solid(); q.format.fill.fore_color.theme_color = (colors or [BLUE, TC.ACCENT_2, LIGHT])[len(series) - 1 - i if horizontal else i]
        if highlight is not None and i == 0:
            n = len(cats)
            for j in range(n):
                pt = q.points[n - 1 - j if horizontal else j]
                pt.format.fill.solid(); pt.format.fill.fore_color.theme_color = BLUE if j in highlight else LIGHT
    return ch


def table(s, x, y, widths, rows, size=14, row_h=.42):
    g = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows)))
    t = g.table
    tp = g._element.graphic.graphicData.tbl.tblPr
    tp.set("bandRow", "0"); tp.set("firstRow", "1")
    sid = tp.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, r in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, v in enumerate(r):
            c = t.cell(i, j); c.margin_left = c.margin_right = Inches(.1); c.margin_top = c.margin_bottom = Inches(.05); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid(); color(c.fill.fore_color, NAVY if i == 0 else PALE if i % 2 == 0 else WHITE)
            write(c.text_frame, str(v), size, WHITE if i == 0 else INK, i == 0, gap=0)
    return t
