# Plastic-Free 21 — group presentation

SUST 1000 7T: Introduction to Sustainability Studies · Webster University Tashkent · Fall 2026

| File | What it is |
|---|---|
| `Plastic-Free-21.pptx` | The deck — 23 slides, 16:9, fully editable (native charts and tables, speaker notes on every slide) |
| `Plastic-Free-21.pdf` | PDF export for quick viewing / backup |
| `Plastic-Free-21_Speaker-Script.docx` | Printable script, grouped by presenter |
| `Plastic-Free-21_QA-Prep.docx` | 79 likely questions with answers, one section per presenter (from the report) |
| `previews/` | One image per slide |

## Running order (whole talk ≈ 15 min; each person speaks once, in order)

| Presenter | Slides | Time |
|---|---|---|
| Bekzodjon Kirgizbayev | 1 Title · 2 Our Team · 3 What We Will Cover | ≈ 1½ min |
| Samira Karimova | 4 The Problem · 5 Uzbekistan & SDG 12.5 · 6 Why Students? · 7 Why Awareness Is Not Enough | ≈ 2¾ min |
| Yasminabonu Muxamedova | 8 The Idea · 9 Launch Day · 10 Running the Challenge · 11 Plan vs Reality | ≈ 3⅓ min |
| Diyora Yunusova | 12 Results · 13 How Much Plastic Is That? · 14 A Year at This Pace · 15 Budget · 16 Did We Reach Our Goals? | ≈ 3¼ min |
| Miraziz Mirzafarov | 17 Stakeholders · 18 PF21 vs Plastic Free July · 19 Strengths & Weaknesses · 20 What We Would Do Differently · 21 Conclusion · 22 Thank you | ≈ 4 min |

≈ 14 min 40 sec of speaking (≈ 1,800 words at ≈ 125 words per minute) plus slide changes. Questions after slide 22 are answered by the whole team. Slide 23 (References) is not presented.

## Design

Dark moss green, gold headings and cream cards, matching the reference template. Fonts: Georgia (headings) and Arial (body), installed with Windows, macOS, PowerPoint and Google Slides.

## Photos

Open Images Dataset (Flickr), CC BY 2.0, colour-graded and cropped (credited on the References slide):
Mario Bollini (title) · HasGeek (team) · Ian Burt (contents) · Julien Belli (problem) · Press Now (Bukhara) · jwalsh (paper cup) ·
Abdulla Al Muhairi (bottles) · Cal America (students) · Simon Cocks (mug) · Valto Loikkanen (phone).

## Rebuilding

`source/build.js` (pptxgenjs) generates the deck from `notes.js`, `refs.js`, `img/` and `figures/`.
`source/photos.py` documents the crop and colour grade of each photo.
`source/script.py` (python-docx) builds the speaker script from the deck's speaker notes.
`source/qa.py` (python-docx) builds the Q&A preparation sheet.
