"""Build 'The Leadership Variable' research-proposal deck (python-pptx, 16:9).

usage: python3 build_deck.py <project_dir> <out.pptx>
Coordinates are px on a 1920x1080 grid (1 px = 6350 EMU); font sizes in points.
QA_FLATTEN=1 pre-blends transparent stamp colours for LibreOffice previews only.
"""
import os
import sys
from pathlib import Path

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

PROJ, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ASSETS, PHOTOS = PROJ / "assets", PROJ / "photos"
QA = os.environ.get("QA_FLATTEN") == "1"
W, H, M = 1920, 1080, 96          # canvas and side margin (96 px = 0.67 in)

C = dict(paper="EFE8DA", ink="1C1B19", gray="6E6A62", red="B3261E", navy="2B3A4F", card="E6DDCB")
HEAD, BODY, MONO = "Rockwell", "Georgia", "Courier New"
FILE_HEADER = "FILE No. 1962-10  ·  CASE: CUBAN MISSILE CRISIS  ·  RESEARCH PROPOSAL"

# metric stand-ins used only to measure text for the overflow checks
FD = Path.home() / ".fonts"
MEASURE = {
    (HEAD, True): (FD / "cmc/Arvo-700-normal.ttf", 1.10),
    (HEAD, False): (FD / "cmc/Arvo-700-normal.ttf", 1.10),
    (BODY, False): (FD / "cmc/Gelasio-400-normal.ttf", 1.03),
    (BODY, True): (FD / "cmc/Gelasio-700-normal.ttf", 1.03),
    (MONO, False): (Path("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"), 1.0),
    (MONO, True): (Path("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"), 1.0),
}
WARN = []


def E(px):
    return Emu(int(round(px * 6350)))


def tw(s, font, pt, bold=False, spc=0):
    path, k = MEASURE[(font, bold)]
    f = ImageFont.truetype(str(path), int(round(pt * 2)))
    return f.getlength(s) * k + len(s) * spc / 100 * 2


def lines_needed(text, font, pt, bold, width, spc=0):
    n, cur = 1, ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if tw(trial, font, pt, bold, spc) <= width:
            cur = trial
        else:
            n, cur = n + 1, word
    return n


def mix(fg, a, bg="EFE8DA"):
    f = [int(fg[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(bg[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x * a + y * (1 - a)):02X}" for x, y in zip(f, b))


def set_alpha(el, a):
    etree.SubElement(el, qn("a:alpha")).set("val", str(int(a * 100000)))


# ---------------------------------------------------------------- text
def R(t, font=BODY, size=16, color="ink", bold=False, italic=False, spc=0, alpha=None):
    return dict(t=t, font=font, size=size, color=C.get(color, color), bold=bold, italic=italic,
                spc=spc, alpha=alpha)


def mono(t, size=10.5, color="gray", bold=False, spc=None, alpha=None):
    return R(t.upper(), MONO, size, color, bold, spc=size * 18 if spc is None else spc, alpha=alpha)


def style_run(run, r):
    run.text = r["t"]
    f = run.font
    f.name, f.size, f.bold, f.italic = r["font"], Pt(r["size"]), r["bold"], r["italic"]
    col = r["color"]
    if QA and r["alpha"] is not None:
        col = mix(col, r["alpha"])
    f.color.rgb = RGBColor.from_string(col)
    rPr = run._r.get_or_add_rPr()
    if r["spc"]:
        rPr.set("spc", str(int(r["spc"])))
    if r["alpha"] is not None and not QA:
        set_alpha(rPr.find(qn("a:solidFill")).find(qn("a:srgbClr")), r["alpha"])


def fill_tf(tf, paras, align, anchor, line, space_after):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        if line:
            p.line_spacing = line
        if space_after:
            p.space_after = Pt(space_after)
        for r in runs:
            style_run(p.add_run(), r)


def text(slide, x, y, w, h, paras, align="left", anchor="top", line=1.15, space_after=0, name=None, check=True):
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    if name:
        tb.name = name
    fill_tf(tb.text_frame, paras, align, anchor, line, space_after)
    if check:
        need = 0
        for runs in paras:
            s = "".join(r["t"] for r in runs)
            r0 = max(runs, key=lambda r: r["size"])
            n = lines_needed(s, r0["font"], r0["size"], r0["bold"], w, r0["spc"])
            need += n * r0["size"] * 2 * (line or 1.15) * 1.02 + space_after * 2
        if need > h + 2:
            WARN.append(f"[{name or s[:30]}] needs ~{need:.0f}px, box {h}px")
    return tb


# ---------------------------------------------------------------- shapes
def no_style(s):
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, kind=MSO_SHAPE.RECTANGLE, rot=0, name=None,
         line_alpha=None):
    s = slide.shapes.add_shape(kind, E(x), E(y), E(w), E(h))
    no_style(s)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = RGBColor.from_string(C.get(fill, fill))
    else:
        s.fill.background()
    if line:
        col = C.get(line, line)
        if QA and line_alpha is not None:
            col = mix(col, line_alpha)
        s.line.color.rgb = RGBColor.from_string(col)
        s.line.width = Pt(lw)
        if line_alpha is not None and not QA:
            set_alpha(s.line._get_or_add_ln().find(qn("a:solidFill")).find(qn("a:srgbClr")), line_alpha)
    else:
        s.line.fill.background()
    s.rotation = rot
    if name:
        s.name = name
    return s


def hline(slide, x1, y1, x2, y2, color="ink", lw=0.75, arrow=False, name=None, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x1), E(y1), E(x2), E(y2))
    no_style(c)
    c.line.color.rgb = RGBColor.from_string(C.get(color, color))
    c.line.width = Pt(lw)
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    if arrow:
        te = etree.SubElement(ln, qn("a:tailEnd"))
        te.set("type", "triangle"), te.set("w", "med"), te.set("len", "med")
    if name:
        c.name = name
    return c


def pic(slide, path, x, y, w, h, rot=0, name=None):
    p = slide.shapes.add_picture(str(path), E(x), E(y), E(w), E(h))
    p.rotation = rot
    if name:
        p.name = name
    return p


def background(slide):
    pic(slide, ASSETS / "paper_texture.jpg", 0, 0, W, H, name="Paper texture")


def header(slide, n):
    text(slide, M, 70, 1300, 26, [[mono(FILE_HEADER, 9.5)]], name="File header", check=False)
    text(slide, W - M - 300, 70, 300, 26, [[mono(f"PAGE {n:02d} / 08", 9.5)]], align="right",
         name="Page number", check=False)
    hline(slide, M, 102, W - M, 102, "ink", 0.75, name="Header rule")


def heading(slide, n, title, x=M, y=128, w=1100):
    text(slide, x, y, 300, 26, [[mono(f"{n:02d} /", 11, "red", bold=True)]], name="Section number", check=False)
    text(slide, x, y + 26, w, 90, [[R(title, HEAD, 38, "ink", bold=True)]], name="Heading")


def card(slide, x, y, w, h, label=None, fill="card", border="ink", lw=1.0, label_color="gray"):
    rect(slide, x, y, w, h, fill=fill, line=border, lw=lw, name=f"Card {label or ''}")
    if label:
        text(slide, x + 18, y + 14, w - 36, 24, [[mono(label, 9.5, label_color, bold=True)]],
             name=f"Card label {label}", check=False)


def redaction(slide, x, y, w, h=20):
    rect(slide, x, y, w, h, fill="ink", name="Redaction bar")


def stamp(slide, cx, cy, label, pt=12, rot=-10, pad_x=26, pad_y=12):
    tw_ = tw(label, MONO, pt, True, pt * 25)
    w, h = tw_ + 2 * pad_x, pt * 2 * 1.25 + 2 * pad_y
    x, y = cx - w / 2, cy - h / 2
    s = rect(slide, x, y, w, h, line="red", lw=2.0, rot=rot, name=f"Stamp {label}", line_alpha=0.8)
    inner = rect(slide, x + 6, y + 6, w - 12, h - 12, line="red", lw=0.75, rot=rot, name="Stamp inner rule",
                 line_alpha=0.8)
    tf = s.text_frame
    fill_tf(tf, [[R(label, MONO, pt, "red", bold=True, spc=pt * 25, alpha=0.8)]], "center", "middle", 1.0, 0)
    inner.text_frame.text = ""
    pic(slide, ASSETS / "stamp_speckle.png", x, y, w, h, rot=rot, name="Stamp wear")
    return s


def pin(slide, cx, cy, d=18):
    rect(slide, cx - d / 2, cy - d / 2, d, d, fill="red", kind=MSO_SHAPE.OVAL, name="Pin")


def rotate_pt(dx, dy, deg):
    import math
    a = math.radians(deg)
    return dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)


def photo_path(key):
    p = ASSETS / f"photo_{key}.jpg"
    return p if p.exists() else None


def polaroid(slide, cx, cy, pw, ph, rot, key, caption, clip=True, pending=""):
    """Photo print: frame + photo (or labelled placeholder) + caption + paper clip, all sharing one rotation."""
    pad, cap = 14, 54
    fw, fh = pw + 2 * pad, ph + pad + cap
    fr = rect(slide, cx - fw / 2, cy - fh / 2, fw, fh, fill="paper", line="gray", lw=0.75, rot=rot,
              name=f"Print frame {key}")
    tf = fr.text_frame
    fill_tf(tf, [[mono(caption, 8.5, "ink", bold=True, spc=8.5 * 10)]], "center", "bottom", 1.0, 0)
    tf.margin_bottom = E(16)
    tf.margin_left = tf.margin_right = E(10)
    dx, dy = rotate_pt(0, -fh / 2 + pad + ph / 2, rot)
    pcx, pcy = cx + dx, cy + dy
    src = photo_path(key)
    if src:
        pic(slide, src, pcx - pw / 2, pcy - ph / 2, pw, ph, rot=rot, name=f"Photo {key}")
    else:
        ph_ = rect(slide, pcx - pw / 2, pcy - ph / 2, pw, ph, fill="card", line="gray", lw=0.5, rot=rot,
                   name=f"Photo placeholder {key}")
        fill_tf(ph_.text_frame, [[mono("PHOTO PENDING", 9, "gray", bold=True)], [mono(pending, 8, "gray")]],
                "center", "middle", 1.2, 0)
    if clip:
        cdx, cdy = rotate_pt(-fw / 2 + 46, -fh / 2 + 18, rot)
        pic(slide, ASSETS / "paper_clip.png", cx + cdx - 13, cy + cdy - 52, 27, 90, rot=rot + 6, name="Paper clip")
    return fr


def notes(slide, s):
    n = len(s.split())
    if not 80 <= n <= 120:
        WARN.append(f"notes length {n} words")
    slide.notes_slide.notes_text_frame.text = s


# ---------------------------------------------------------------- deck
prs = Presentation()
prs.slide_width, prs.slide_height = E(W), E(H)
BLANK = prs.slide_layouts[6]


def new_slide():
    s = prs.slides.add_slide(BLANK)
    background(s)
    return s


# 1 ─ TITLE
s = new_slide()
pic(s, ASSETS / "map_watermark.png", 386, 0, 1534, 1080, name="Map watermark")
text(s, M, 72, 900, 28, [[mono("FILE No. 1962-10  ·  RESEARCH PROPOSAL", 11)]], name="File label", check=False)
hline(s, M, 108, M + 120, 108, "red", 1.5, name="Label rule")
text(s, M, 190, 1728, 230, [[R("The Leadership Variable:", HEAD, 40, "ink", True)],
                            [R("JFK and the Cuban Missile Crisis", HEAD, 40, "ink", True)]],
     line=1.05, name="Title")
text(s, M, 418, 1200, 80, [[R("How one leader's choices overrode structural pressure toward war",
                              BODY, 18, "ink", italic=True)]], name="Subtitle")
redaction(s, M, 500, 250)
redaction(s, M + 266, 500, 140)
text(s, M, 880, 900, 110, [[mono("PREPARED BY: MIRAZIZ MIRZAFAROV", 11, "ink")],
                           [mono("WEBSTER UNIVERSITY TASHKENT", 11, "ink")],
                           [mono("[COURSE]  ·  [INSTRUCTOR]  ·  [DATE]", 11, "gray")]],
     line=1.35, name="Prepared by")
polaroid(s, 1575, 745, 300, 340, 4, "jfk", "J. F. KENNEDY · 1962", pending="JFK portrait")
stamp(s, 1150, 735, "DECLASSIFIED", pt=24, rot=-10, pad_x=34, pad_y=16)
notes(s, "Good morning. My name is Miraziz Mirzafarov, and today I am presenting the proposal for my "
         "research paper, The Leadership Variable: John F. Kennedy and the 1962 Cuban Missile Crisis. In "
         "International Relations we often explain war and peace through structure: the distribution of "
         "power, alliances and the pressure of the international system. My paper asks whether that is "
         "enough. I will argue that in October 1962 the structure of the Cold War pushed both superpowers "
         "toward war, and that the personal choices of one leader, Kennedy, were a decisive reason why "
         "that war did not happen.")

# 2 ─ CONTEXT
s = new_slide()
header(s, 2)
heading(s, 2, "The Context", w=1000)
text(s, M, 272, 960, 130, [[R("U.S. reconnaissance discovered Soviet nuclear missile sites under construction in "
                              "Cuba — ", BODY, 17), R("90 miles", BODY, 17, "red", bold=True),
                            R(" from the U.S. coast.", BODY, 17)]], line=1.3, name="Context text")
polaroid(s, 420, 560, 330, 220, -3, "u2", "U-2 PHOTO · 14 OCT 1962", pending="U-2 reconnaissance photo")
MAPW, MAPH = 597, 470
cx0, cy0 = W - M - (MAPW + 48), 150
card(s, cx0, cy0, MAPW + 48, MAPH + 104, "EXHIBIT A · MISSILE RANGE FROM CUBA")
pic(s, ASSETS / "map_ranges.png", cx0 + 24, cy0 + 46, MAPW, MAPH, name="Range map")
text(s, cx0 + 24, cy0 + MAPH + 58, MAPW, 40, [[mono("PLAN: 24 MRBM + 16 IRBM · SOURCE: NARA", 8.5)]],
     name="Map caption", check=False)
pic(s, ASSETS / "paper_clip.png", cx0 + MAPW, cy0 - 40, 27, 90, rot=8, name="Paper clip")
TX, TYc, TWc = 650, 430, 480
card(s, TX, TYc, TWc, 230, "EXHIBIT B · SOVIET TROOPS")
text(s, TX + 22, TYc + 44, 300, 80, [[R("41,900", HEAD, 34, "red", bold=True)]], name="Troops number")
text(s, TX + 22, TYc + 124, TWc - 44, 60, [[mono("BY LATE OCTOBER 1962", 9.5, "ink", bold=True)],
                                          [mono("≈ 4× THE U.S. ESTIMATE", 9.5, "ink")]], line=1.35,
     name="Troops label", check=False)
text(s, TX + 22, TYc + 194, TWc - 44, 24, [[mono("SOURCE: CIA HISTORY STAFF", 8)]], check=False)
# timeline
TY = 790
hline(s, M + 40, TY, W - M - 40, TY, "ink", 1.5, name="Timeline")
events = [("OCT 14", "U-2 flight photographs missile sites"), ("OCT 16", "Kennedy is briefed; ExComm convenes"),
          ("OCT 22", "Kennedy announces naval “quarantine”"), ("OCT 27", "“Black Saturday”: U-2 shot down over Cuba"),
          ("OCT 28", "Khrushchev agrees to withdraw missiles")]
step = (W - 2 * M - 340) / 4
for i, (d, t) in enumerate(events):
    x = M + 170 + i * step
    pin(s, x, TY, 22)
    text(s, x - 170, TY - 48, 340, 28, [[mono(d, 12, "ink", bold=True)]], align="center", name=f"Date {d}",
         check=False)
    text(s, x - 165, TY + 24, 330, 100, [[R(t, BODY, 14)]], align="center", line=1.2, name=f"Event {d}")
text(s, M, 935, W - 2 * M, 30, [[mono("— 13 DAYS —", 11, "red", bold=True, spc=11 * 40)]], align="center",
     name="13 days", check=False)
notes(s, "In October 1962 the United States discovered that the Soviet Union was secretly building nuclear "
         "missile sites in Cuba, about ninety miles from Florida. On October 14 a U-2 spy plane photographed "
         "the sites near San Cristobal, and on October 16 Kennedy was briefed and formed the Executive "
         "Committee of the National Security Council, the ExComm. The Soviet plan included medium-range "
         "missiles of about 1,100 miles and intermediate-range missiles of about 2,500 miles, so most of the "
         "United States was within reach. The crisis lasted thirteen days, and between the quarantine speech "
         "and Black Saturday the world came closer to nuclear war than ever before.")

# 3 ─ STRUCTURE VS LEADER
s = new_slide()
header(s, 3)
heading(s, 3, "Structure vs. Leader")
card(s, M, 485, 250, 150, None)
text(s, M + 16, 485, 218, 150, [[R("Soviet missiles in Cuba", BODY, 17, bold=True)]], align="center",
     anchor="middle", name="Start box")
UP, LO, BW, BH = 300, 690, 270, 130
xs = [430, 770, 1110]
paths = [(UP, "red", "STRUCTURAL LOGIC", ["Airstrikes", "Invasion of Cuba", "Likely nuclear exchange"]),
         (LO, "navy", "KENNEDY’S CHOICE", ["Naval quarantine", "Negotiation", "Missiles withdrawn"])]
for y, col, lab, boxes in paths:
    text(s, xs[0], y - 40 if y == UP else y + BH + 14, 700, 26, [[mono(lab, 11, col, bold=True)]],
         name=f"Path label {lab}", check=False)
    # elbow from start box
    hline(s, M + 250, 560, 384, 560, col, 2)
    hline(s, 384, 560, 384, y + BH / 2, col, 2)
    hline(s, 384, y + BH / 2, xs[0], y + BH / 2, col, 2, arrow=True)
    for i, b in enumerate(boxes):
        last = i == len(boxes) - 1
        card(s, xs[i], y, BW, BH, None, fill="card", border=col if last else "ink", lw=2 if last else 1)
        text(s, xs[i] + 14, y, BW - 28, BH, [[R(b, BODY, 15, col if last else "ink", bold=last)]],
             align="center", anchor="middle", name=f"Box {b}")
        if not last:
            hline(s, xs[i] + BW, y + BH / 2, xs[i + 1], y + BH / 2, col, 2, arrow=True)
EX = 1450
EW = W - M - EX
card(s, EX, 280, EW, 260, "EXHIBIT A")
text(s, EX + 20, 328, EW - 40, 140, [[R("Joint Chiefs of Staff pushed for immediate airstrikes and invasion.",
                                         BODY, 15)]], line=1.2, name="Exhibit A text")
text(s, EX + 20, 482, EW - 40, 40, [[mono("SOURCE: U.S. OFFICE OF THE HISTORIAN", 8)]], check=False)
card(s, EX, 580, EW, 370, "EXHIBIT B · 24 OCT 1962")
text(s, EX + 20, 628, EW - 40, 80, [[R("DEFCON 2 for the first and only time.", BODY, 15)]],
     line=1.2, name="Exhibit B text")
text(s, EX + 20, 718, 260, 80, [[R("1,436", HEAD, 34, "red", bold=True)]], name="Stat number")
text(s, EX + 20, 805, EW - 40, 30, [[mono("SAC BOMBERS ON ALERT", 9.5, "ink", bold=True)]], name="Stat label",
     check=False)
text(s, EX + 20, 880, EW - 40, 50, [[mono("SOURCE: NATIONAL SECURITY ARCHIVE", 8)]], check=False)
notes(s, "From a classical Realist point of view, Soviet missiles in Cuba were an intolerable shift in the "
         "balance of power in America's own hemisphere, and the structural logic pointed to force. The Joint "
         "Chiefs of Staff, led by Air Force General Curtis LeMay, pressed for air strikes followed by an "
         "invasion. On October 24 American forces went to DEFCON 2 for the first and only time in the Cold "
         "War, with 1,436 bombers on alert. We now know that almost 42,000 Soviet troops and nuclear "
         "warheads were already in Cuba. Had a more hawkish leader been in the Oval Office, an invasion "
         "could easily have led to a nuclear exchange.")

# 4 ─ RESEARCH QUESTION
s = new_slide()
header(s, 4)
heading(s, 4, "Research Question")
card(s, M, 280, 1150, 320, "RESEARCH QUESTION")
text(s, M + 30, 328, 1090, 260, [[R("To what extent did Kennedy’s individual leadership, rather than structural "
                                    "pressures, determine the peaceful resolution of the Cuban Missile Crisis?",
                                    BODY, 22)]], line=1.25, name="Question")
card(s, M, 640, 1150, 230, "HYPOTHESIS", label_color="red")
text(s, M + 30, 688, 1090, 170, [[R("Structure pushed toward escalation; Kennedy’s personal traits — caution, "
                                    "scepticism of military advice, and willingness to compromise — were decisive.",
                                    BODY, 17)]], line=1.35, name="Hypothesis")
polaroid(s, 1405, 515, 250, 300, -3, "jfk", "J. F. KENNEDY", pending="JFK portrait")
polaroid(s, 1685, 690, 250, 300, 4, "khrushchev", "N. S. KHRUSHCHEV", clip=False, pending="Khrushchev portrait")
pin(s, 1693, 516, 20)
stamp(s, 1640, 205, "TOP SECRET", pt=13, rot=-9)
notes(s, "My research question is: to what extent did Kennedy's individual leadership, rather than structural "
         "pressures, determine the peaceful resolution of the crisis? My hypothesis is that structure pushed "
         "toward escalation, but Kennedy's personal traits were decisive. First, caution: after the failed "
         "Bay of Pigs invasion in April 1961, he distrusted confident military plans. Second, scepticism: he "
         "kept asking how Moscow would respond in Berlin. Third, willingness to compromise: on October 27 "
         "Robert Kennedy secretly told Ambassador Dobrynin that the fifteen U.S. Jupiter missiles in Turkey "
         "would be removed later. They were withdrawn in April 1963, without any public link to Cuba.")

# 5 ─ THEORY
s = new_slide()
header(s, 5)
heading(s, 5, "Theoretical Framework")
cards5 = [("LEVEL 3: SYSTEM", "Classical / Structural Realism",
           ["Balance of power demands a strong response", "Explains the pressure, not the outcome"]),
          ("LEVEL 1: INDIVIDUAL", "Leadership & Political Psychology",
           ["Leaders’ beliefs and traits shape choices", "Explains why escalation was avoided"]),
          ("DECISION-MAKING", "Allison’s Models & Groupthink",
           ["How ExComm debated options", "Avoided the groupthink of the Bay of Pigs"])]
CW, GAP, CY, CH = 544, 48, 320, 470
pins = []
for i, (lab, name, pts) in enumerate(cards5):
    x = M + i * (CW + GAP)
    key = i == 1
    card(s, x, CY, CW, CH, lab, border="red" if key else "ink", lw=1.75 if key else 1,
         label_color="red" if key else "gray")
    text(s, x + 28, CY + 58, CW - 56, 128, [[R(name, HEAD, 22, "ink", True)]], line=1.1, name=f"Theory {name}")
    hline(s, x + 28, CY + 190, x + 110, CY + 190, "red", 1.5)
    text(s, x + 28, CY + 215, CW - 56, 260, [[R("— " + p, BODY, 16)] for p in pts], line=1.3, space_after=14,
         name=f"Points {name}")
    pins.append((x + CW / 2, CY))
for (x1, y1), (x2, y2) in zip(pins, pins[1:]):
    hline(s, x1, y1, x2, y2, "red", 1.0, name="Red thread")
for x, y in pins:
    pin(s, x, y, 20)
text(s, M, 830, W - 2 * M, 30, [[mono("BASED ON WALTZ’S LEVELS OF ANALYSIS (MAN, THE STATE AND WAR, 1959)", 10)]],
     name="Framework caption", check=False)
notes(s, "My framework uses Kenneth Waltz's levels of analysis. At the system level, classical and structural "
         "Realism explain the pressure: a shift in the balance of power demanded a strong response. But Realism "
         "explains the pressure, not the outcome. At the individual level, research on leadership and political "
         "psychology argues that leaders' beliefs and traits shape their choices; Byman and Pollack call this "
         "bringing the statesman back in. Decision-making theory links the two levels. Graham Allison's three "
         "models show how ExComm debated its options, and Irving Janis argues that ExComm avoided the "
         "groupthink that produced the Bay of Pigs fiasco a year earlier.")

# 6 ─ METHODOLOGY
s = new_slide()
header(s, 6)
heading(s, 6, "Methodology")
rows = [("Qualitative single case study", ""),
        ("Process tracing", " — following each decision during the 13 days"),
        ("Counterfactual analysis", " — what would a hawkish leader have done?"),
        ("Document analysis", " — ExComm tapes, Kennedy–Khrushchev letters, memoirs")]
RY, RH, RW = 300, 142, 1130
for i, (b, rest) in enumerate(rows):
    y = RY + i * RH
    hline(s, M, y, M + RW, y, "ink", 0.75)
    text(s, M, y + 34, 90, 40, [[mono(f"{i + 1:02d}", 18, "red", bold=True, spc=0)]], name=f"Row num {i + 1}",
         check=False)
    text(s, M + 110, y + 28, RW - 110, 90, [[R(b, BODY, 16, bold=True), R(rest, BODY, 16)]], line=1.25,
         name=f"Row {i + 1}")
hline(s, M, RY + 4 * RH, M + RW, RY + 4 * RH, "ink", 0.75)
polaroid(s, 1545, 400, 440, 280, 2, "excomm", "EXCOMM MEETING · 29 OCT 1962", pending="ExComm meeting photo")
card(s, 1320, 640, W - M - 1320, 230, "LIMITATIONS")
text(s, 1340, 688, W - M - 1360, 170, [[R("One case; hindsight bias; reliance on participants’ accounts.", BODY, 16)]],
     line=1.3, name="Limitations")
text(s, 1320, 896, 260, 24, [[mono("ANALYST NOTE:", 9.5)]], check=False)
redaction(s, 1320 + tw("ANALYST NOTE:", MONO, 9.5, False, 9.5 * 18) + 14, 898, 170, 18)
redaction(s, 1320 + tw("ANALYST NOTE:", MONO, 9.5, False, 9.5 * 18) + 196, 898, 100, 18)
notes(s, "Methodologically, this is a qualitative single case study. I will use process tracing, following each "
         "key decision during the thirteen days to see whether Kennedy's choices, rather than structural "
         "pressure, changed the direction of events. I will also use counterfactual analysis: what would a "
         "more hawkish leader have done with the same information? Finally, document analysis. Kennedy "
         "secretly recorded ExComm meetings, and those tapes, together with the Kennedy–Khrushchev letters and "
         "memoirs such as Robert Kennedy's Thirteen Days, are my main evidence. The limitations are clear: "
         "one case cannot prove a general rule, hindsight bias is a risk, and memoirs reflect participants' "
         "own interests.")

# 7 ─ STRUCTURE & SOURCES
s = new_slide()
header(s, 7)
heading(s, 7, "Paper Structure", w=820)
parts = ["Introduction & research question", "Literature review: leaders vs. structure", "Theory & methodology",
         "Historical context", "Analysis: Kennedy’s key decisions", "Counterfactual & conclusion"]
LY, LH = 285, 92
hline(s, M + 8, LY - 10, M + 8, LY + len(parts) * LH - 30, "red", 1.5, name="Red rule")
for i, p in enumerate(parts):
    y = LY + i * LH
    text(s, M + 34, y, 70, 40, [[mono(f"{i + 1:02d}", 15, "red", bold=True, spc=0)]], check=False)
    text(s, M + 110, y - 2, 720, 60, [[R(p, BODY, 17)]], name=f"Part {i + 1}")
SX = 990
card(s, SX, 150, W - M - SX, 800, "SOURCES")
src = [("Graham Allison & Philip Zelikow", "Essence of Decision", " (1999)"),
       ("Robert F. Kennedy", "Thirteen Days", " (1969)"),
       ("Kenneth Waltz", "Man, the State and War", " (1959)"),
       ("Irving Janis", "Victims of Groupthink", " (1972)"),
       ("Michael Dobbs", "One Minute to Midnight", " (2008)")]
FS = 14.5
paras = [[R(a, BODY, FS, bold=True), R(" — ", BODY, FS), R(t, BODY, FS, italic=True), R(y, BODY, FS)]
         for a, t, y in src]
paras.append([R("Byman & Pollack", BODY, FS, bold=True), R(" — “Let Us Now Praise Great Men,” ", BODY, FS),
              R("International Security", BODY, FS, italic=True), R(" (2001)", BODY, FS)])
paras.append([R("Primary: ", BODY, FS, bold=True),
              R("ExComm tapes (JFK Library), Kennedy–Khrushchev correspondence", BODY, FS)])
text(s, SX + 30, 205, W - M - SX - 60, 730, paras, line=1.28, space_after=14, name="Sources")
notes(s, "The paper will have six parts. After the introduction and the research question, the literature "
         "review sets out the debate between scholars who stress structure and those who stress leaders. "
         "Then I present the theory and method, give the historical context, and analyse Kennedy's key "
         "decisions: the choice of the quarantine, the handling of Black Saturday and the secret Jupiter deal. "
         "The last part is the counterfactual and the conclusion. My main secondary sources are Allison and "
         "Zelikow, Waltz, Janis, Dobbs, and Byman and Pollack. My primary sources are the ExComm tapes from "
         "the JFK Library and the Kennedy–Khrushchev correspondence.")

# 8 ─ CLOSING
s = new_slide()
pic(s, ASSETS / "map_watermark.png", 193, 0, 1534, 1080, name="Map watermark")
header(s, 8)
text(s, M, 360, W - 2 * M, 130, [[R("Thank You", HEAD, 54, "ink", True)]], align="center", name="Thank you")
text(s, M, 500, W - 2 * M, 60, [[R("Do leaders make history — or does structure?", BODY, 22, italic=True)]],
     align="center", name="Closing question")
hline(s, 680, 628, 790, 628, "ink", 0.75)
hline(s, 1130, 628, 1240, 628, "ink", 0.75)
text(s, 790, 613, 340, 30, [[mono("END OF FILE", 12, "ink", bold=True)]], align="center", name="End of file",
     check=False)
redaction(s, 860, 690, 200, 18)
stamp(s, 1370, 330, "QUESTIONS", pt=15, rot=-11)
notes(s, "To conclude: structure explains why the Cuban Missile Crisis happened and why it was so dangerous, "
         "but I expect it cannot explain why it ended peacefully. My paper will test whether one leader's "
         "caution, scepticism and readiness to compromise made the difference. If the hypothesis holds, the "
         "case shows that in moments of crisis an individual leader can override structural pressure, which "
         "remains an important lesson for International Relations today. Thank you for your attention. I am "
         "happy to take your questions and any suggestions for the paper.")

prs.save(OUT)
print("saved", OUT)
for w in WARN:
    print("WARN", w)
