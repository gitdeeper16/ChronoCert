import re, json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, KeepTogether, PageBreak, NextPageTemplate, CondPageBreak, Flowable)
from PIL import Image as PILImage

FD = "/usr/share/fonts/truetype/dejavu/"
for n, f in (("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"), ("DV-BI", "DejaVuSans-BoldOblique.ttf"),
             ("DVM", "DejaVuSansMono.ttf")):
    pdfmetrics.registerFont(TTFont(n, FD + f))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

NAVY = colors.HexColor("#1f2a5a"); INK = colors.HexColor("#1a1a2e"); GREY = colors.HexColor("#6b6f86")
PAPER = colors.HexColor("#f9f5e6"); COVER = colors.HexColor("#eef0f6"); OCH = colors.HexColor("#b7791f")
NT = colors.HexColor("#e4e7f3"); OT = colors.HexColor("#f6e7c4"); TT = colors.HexColor("#d7e8e6"); RT = colors.HexColor("#efd9d4")
ROW = colors.HexColor("#f4efdf"); LINE = colors.HexColor("#cdc5ab")

DOI = "https://doi.org/10.5281/zenodo.24852108"
OUT = "/home/claude/cc/ChronoCert_Research_Paper_v0.1.0.pdf"
HDR_L = "ChronoCert: Decoupling Certificate Lifetime and Data Shelf-Life — Baladi (2026)"
HDR_R = "Working draft (v0.1.0)"

W, H = A4
LM = RM = 22 * mm
FW = W - LM - RM

def S(name, **k):
    d = dict(fontName="DV", fontSize=9.2, leading=13.6, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5.5)
    d.update(k); return ParagraphStyle(name, **d)
sBody = S("body"); sH1 = S("H1", fontName="DV-B", fontSize=14.5, leading=18, spaceBefore=14, spaceAfter=7, alignment=TA_LEFT, textColor=INK, keepWithNext=1)
sH2 = S("H2", fontName="DV-B", fontSize=11, leading=14.5, spaceBefore=9, spaceAfter=4, alignment=TA_LEFT, textColor=INK, keepWithNext=1)
sH3 = S("H3", fontName="DV-B", fontSize=9.4, leading=13, spaceBefore=6, spaceAfter=3, alignment=TA_LEFT, textColor=NAVY, keepWithNext=1)
sCap = S("cap", fontSize=7.9, leading=11, textColor=INK, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=8)
sCell = S("cell", fontSize=7.9, leading=10.6, alignment=TA_LEFT, spaceAfter=0)
sCellB = S("cellb", fontName="DV-B", fontSize=7.9, leading=10.6, alignment=TA_LEFT, spaceAfter=0, textColor=colors.white)
sBul = S("bul", leftIndent=13, bulletIndent=3, spaceAfter=3)
sBox = S("box", fontSize=8.8, leading=12.8, spaceAfter=3)
sEq = S("eq", alignment=TA_CENTER, fontSize=9.6, leading=14, spaceAfter=4)
sRef = S("ref", fontSize=8, leading=11, leftIndent=16, firstLineIndent=-16, alignment=TA_LEFT, spaceAfter=2.6)
sCode = S("code", fontName="DVM", fontSize=7.2, leading=9.4, alignment=TA_LEFT, spaceAfter=0)

# ---------- numbering registries (filled by a first pass) ----------
TN, FN, CN = {}, {}, {}
REFS = {}
_pass = {"n": 1}
def reset_pass(n):
    _pass["n"] = n
    if n == 1: TN.clear(); FN.clear(); CN.clear()
    _pass["t"] = 0; _pass["f"] = 0

def cite(m):
    keys = [k.strip() for k in m.group(1).split(",")]
    out = []
    for k in keys:
        if k not in REFS: raise KeyError("ref " + k)
        if k not in CN: CN[k] = len(CN) + 1
        out.append(CN[k])
    out.sort()
    return "[" + ", ".join(str(x) for x in out) + "]"

def sub(t):
    t = re.sub(r"\[\[([^\]]+)\]\]", cite, t)
    t = re.sub(r"\{T:(\w+)\}", lambda m: "Table %s" % TN.get(m.group(1), "?"), t)
    t = re.sub(r"\{F:(\w+)\}", lambda m: "Figure %s" % FN.get(m.group(1), "?"), t)
    t = re.sub(r"\{E:(\d+)\}", lambda m: "Eq. (%s)" % m.group(1), t)
    t = t.replace("&&", "&amp;")
    return t

story = []
def P(t, st=sBody): story.append(Paragraph(sub(t), st))
def sp(h=4): story.append(Spacer(1, h))
class Head(Paragraph):
    pass
def H1(t, key=None):
    story.append(CondPageBreak(60 * mm)); p = Head(sub(t), sH1); p._toc = t; story.append(p)
def H1p(t):   # H1 starting a new page (appendices)
    story.append(PageBreak()); p = Head(sub(t), sH1); p._toc = t; story.append(p)
def H2(t): story.append(CondPageBreak(42 * mm)); story.append(Paragraph(sub(t), sH2))
def H3(t): story.append(CondPageBreak(30 * mm)); story.append(Paragraph(sub(t), sH3))
def BL(items, st=sBul):
    for i in items: story.append(Paragraph(sub(i), st, bulletText="•"))
def NL(items):
    for n, i in enumerate(items, 1): story.append(Paragraph(sub(i), sBul, bulletText="%d." % n))
def EQ(t, n):
    story.append(Table([[Paragraph(sub(t), sEq), Paragraph("(%d)" % n, S("en", alignment=TA_LEFT, fontSize=9.2))]],
                       colWidths=[FW - 14 * mm, 14 * mm], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
def BOX(title, text, fc=NT, ec=NAVY):
    inner = [Paragraph("<b>%s</b>" % sub(title), S("bt", fontSize=8.8, textColor=ec, spaceAfter=2, alignment=TA_LEFT))]
    for t in (text if isinstance(text, list) else [text]): inner.append(Paragraph(sub(t), sBox))
    t = Table([[inner]], colWidths=[FW], style=[("BACKGROUND", (0, 0), (-1, -1), fc), ("BOX", (0, 0), (-1, -1), 0.9, ec),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)])
    story.append(KeepTogether([t, Spacer(1, 6)]))
def CODE(lines):
    t = Table([[Paragraph("<br/>".join(l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;") for l in lines), sCode)]], colWidths=[FW],
              style=[("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f1ecda")), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])
    story.append(KeepTogether([t, Spacer(1, 6)]))

def TBL(key, caption, header, rows, widths, align=None, fs=None, hl=None):
    _pass["t"] += 1; TN[key] = _pass["t"]; n = TN[key]
    cw = [w * FW for w in widths]
    data = [[Paragraph(sub(h), sCellB) for h in header]]
    for r in rows: data.append([Paragraph(sub(str(c)), sCell) for c in r])
    st = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.4, LINE),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for i in range(1, len(data)):
        if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), ROW))
    if hl:
        for i in hl: st.append(("BACKGROUND", (0, i + 1), (-1, i + 1), OT))
    t = Table(data, colWidths=cw, style=st, repeatRows=1)
    cap = Paragraph("<b>Table %d.</b> %s" % (n, sub(caption)), sCap)
    if len(rows) <= 14: story.append(KeepTogether([t, cap]))
    else: story.extend([t, cap])

def FIG(key, file, caption, width=1.0):
    _pass["f"] += 1; FN[key] = _pass["f"]; n = FN[key]
    p = "/home/claude/cc/figs/%s.png" % file
    w, h = PILImage.open(p).size; ww = FW * width
    img = Image(p, ww, ww * h / w)
    cap = Paragraph("<b>Figure %d.</b> %s" % (n, sub(caption)), sCap)
    story.append(KeepTogether([img, cap]))

# ---------- page templates: certificate-paper background (guilloche border, corner rosettes) ----------
import math
GUI = colors.HexColor("#c9bf9d"); GUI2 = colors.HexColor("#b8c3d6")
def rosette(c, cx, cy, R, col, n=7, k=5):
    c.setStrokeColor(col); c.setLineWidth(0.35)
    for t in range(n):
        p = c.beginPath(); ph = t * math.pi / n
        for i in range(0, 361, 3):
            a = math.radians(i); r = R * (0.62 + 0.38 * math.cos(k * a + ph))
            x = cx + r * math.cos(a); y = cy + r * math.sin(a)
            (p.moveTo if i == 0 else p.lineTo)(x, y)
        c.drawPath(p, stroke=1, fill=0)
    c.circle(cx, cy, R, stroke=1, fill=0)
def guilloche_edge(c, x0, y0, x1, y1, amp, col, horizontal=True, waves=34):
    c.setStrokeColor(col); c.setLineWidth(0.3)
    for ph in (0, math.pi / 2):
        p = c.beginPath(); N = 400
        for i in range(N + 1):
            u = i / N; w = math.sin(2 * math.pi * waves * u + ph) * amp
            if horizontal: x = x0 + (x1 - x0) * u; y = y0 + w
            else: x = x0 + w; y = y0 + (y1 - y0) * u
            (p.moveTo if i == 0 else p.lineTo)(x, y)
        c.drawPath(p, stroke=1, fill=0)
def frame_art(c, m, big=False):
    x0, y0, x1, y1 = m, m, W - m, H - m
    c.setStrokeColor(NAVY); c.setLineWidth(0.9); c.rect(x0, y0, x1 - x0, y1 - y0, stroke=1, fill=0)
    c.setStrokeColor(GUI); c.setLineWidth(0.5); c.rect(x0 + 2.2 * mm, y0 + 2.2 * mm, x1 - x0 - 4.4 * mm, y1 - y0 - 4.4 * mm, stroke=1, fill=0)
    a = 1.0 * mm
    for (xa, ya, xb, yb, hz) in ((x0 + 9 * mm, y0 + 1.1 * mm, x1 - 9 * mm, y0 + 1.1 * mm, True), (x0 + 9 * mm, y1 - 1.1 * mm, x1 - 9 * mm, y1 - 1.1 * mm, True),
                                 (x0 + 1.1 * mm, y0 + 9 * mm, x0 + 1.1 * mm, y1 - 9 * mm, False), (x1 - 1.1 * mm, y0 + 9 * mm, x1 - 1.1 * mm, y1 - 9 * mm, False)):
        guilloche_edge(c, xa, ya, xb, yb, a * 0.55, GUI2, hz)
    R = 8.5 * mm if big else 5.2 * mm
    for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.setFillColor(PAPER); c.circle(cx, cy, R * 1.05, stroke=0, fill=1); rosette(c, cx, cy, R, NAVY if big else GUI)
def draw_cover(c, d):
    c.saveState(); c.setFillColor(COVER); c.rect(0, 0, W, H, fill=1, stroke=0)
    # faint certificate-chain watermark: three linked seals
    for k, (cx, cy) in enumerate(((W / 2 - 52 * mm, 27 * mm), (W / 2, 27 * mm), (W / 2 + 52 * mm, 27 * mm))):
        rosette(c, cx, cy, 11 * mm, GUI2, n=9, k=6 + k)
        if k < 2:
            c.setStrokeColor(GUI2); c.setLineWidth(1.2); c.line(cx + 12 * mm, cy, cx + 40 * mm, cy)
    frame_art(c, 8 * mm, big=True)
    c.setFont("DV", 7.5); c.setFillColor(GREY); c.setStrokeColor(LINE)
    c.drawString(LM, 14 * mm, "DOI: " + DOI); c.drawRightString(W - RM, 14 * mm, "Page %d" % d.page); c.restoreState()
def draw_body(c, d):
    c.saveState(); c.setFillColor(PAPER); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.saveState(); c.translate(W / 2, H / 2); c.setStrokeColor(colors.HexColor("#ebe4cc")); c.setLineWidth(0.3)
    for t in range(5):
        p = c.beginPath(); ph = t * math.pi / 5
        for i in range(0, 361, 3):
            a = math.radians(i); r = 62 * mm * (0.7 + 0.3 * math.cos(7 * a + ph)); (p.moveTo if i == 0 else p.lineTo)(r * math.cos(a), r * math.sin(a))
        c.drawPath(p, stroke=1, fill=0)
    c.restoreState()
    frame_art(c, 8 * mm)
    c.setFont("DV", 7.2); c.setFillColor(GREY); c.drawString(LM, H - 13.5 * mm, HDR_L); c.drawRightString(W - RM, H - 13.5 * mm, HDR_R)
    c.setStrokeColor(LINE); c.line(LM, H - 15.5 * mm, W - RM, H - 15.5 * mm); c.line(LM, 17 * mm, W - RM, 17 * mm)
    c.drawString(LM, 12.5 * mm, "DOI: " + DOI); c.drawRightString(W - RM, 12.5 * mm, "Page %d" % d.page); c.restoreState()

PAGES = {}
class Doc(BaseDocTemplate):
    def afterFlowable(self, fl):
        if isinstance(fl, Head): PAGES[fl._toc] = self.page
def make_doc():
    d = Doc(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=23 * mm, bottomMargin=23 * mm,
            title="ChronoCert: Decoupling Certificate Lifetime and Data Shelf-Life for Quantum Risk Assessment and PQC Migration Planning in TLS Chains",
            author="Samir Baladi", subject="Corrected Mosca inequality on identity and HNDL axes; TLS chain weakest link; wire-size inflation", keywords="post-quantum cryptography, Mosca inequality, X.509, TLS, certificate lifetime, harvest now decrypt later, ML-DSA")
    fr = Frame(LM, 23 * mm, FW, H - 46 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    d.addPageTemplates([PageTemplate("cover", [fr], onPage=draw_cover), PageTemplate("body", [fr], onPage=draw_body)])
    return d
RUST = colors.HexColor("#9c3d2e")
