# Builds the speaker script (.docx) from the PowerPoint speaker notes.
import sys, re
from pptx import Presentation
from docx import Document
from docx.shared import Pt, RGBColor
deck = sys.argv[1] if len(sys.argv) > 1 else 'Plastic-Free-21.pptx'
out = sys.argv[2] if len(sys.argv) > 2 else 'Plastic-Free-21_Speaker-Script.docx'
p = Presentation(deck)
DARK, OLIVE = RGBColor(0x2A, 0x41, 0x27), RGBColor(0x5E, 0x66, 0x30)
FULL = {'BEKZODJON': 'Bekzodjon Kirgizbayev', 'SAMIRA': 'Samira Karimova', 'YASMINABONU': 'Yasminabonu Muxamedova',
        'DIYORA': 'Diyora Yunusova', 'MIRAZIZ': 'Miraziz Mirzafarov'}
slides = []
for i, s in enumerate(p.slides, 1):
    title = next((sh.text_frame.text.replace('\n', ' ') for sh in s.shapes
                  if sh.has_text_frame and (sh.is_placeholder or sh.name == 'Title')), '')
    note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
    head, *body = note.split('\n')
    m = re.match(r'([A-Z]+) \((≈[^)]*)\)', head)
    if not m: continue  # references slide: not presented
    slides.append((i, title, m.group(1), m.group(2), head[m.end():].strip(' ,'), body))
doc = Document()
st = doc.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(12)
doc.add_heading('Plastic-Free 21 — Speaker Script', 0)
order, cur = [], None
for i, t, who, tm, extra, body in slides:
    if who != cur:
        order.append([who, []]); cur = who
    order[-1][1].append(i)
def secs(tm):  # '≈1 min 15 sec' -> 75
    m = re.search(r'(\d+) min', tm); sc = re.search(r'(\d+) sec', tm)
    return (int(m.group(1)) * 60 if m else 0) + (int(sc.group(1)) if sc else 0)
mins = {w: 0 for w in FULL}
for i, t, who, tm, extra, body in slides: mins[who] += secs(tm)
total = sum(mins.values())
intro = doc.add_paragraph()
intro.add_run(f'Whole talk ≈ 15 minutes: ≈{total // 60} min {total % 60:02d} sec of speaking plus slide changes and handovers '
              f'(at a calm ≈125 words per minute). Questions come after that. {len(p.slides)} slides · 5 presenters · '
              'each person speaks once, in order. The same text is in the PowerPoint speaker notes '
              '(View → Notes, or Presenter View).').italic = True
for who, nums in order:
    doc.add_heading(f'{FULL[who]} — slides {nums[0]}–{nums[-1]}  (≈{mins[who] // 60} min {mins[who] % 60:02d} sec)', 1)
    for i, t, w, tm, extra, body in slides:
        if w != who: continue
        h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(10)
        r = h.add_run(f'Slide {i} · {t}'); r.bold = True; r.font.size = Pt(13); r.font.color.rgb = DARK
        r = h.add_run(f'   {tm}' + (f' — {extra}' if extra else '')); r.font.size = Pt(11); r.font.color.rgb = OLIVE
        for line in body:
            if line.strip():
                doc.add_paragraph(line).paragraph_format.space_after = Pt(4)
doc.add_heading('Running order', 1)
for who, nums in order:
    doc.add_paragraph(f'{FULL[who]}: slides {nums[0]}–{nums[-1]}', style='List Bullet')
doc.add_paragraph('Slide 23 (References) is not presented — show it only if asked about sources.', style='List Bullet')
doc.save(out)
print('wrote', out, [(w, n) for w, n in order])
