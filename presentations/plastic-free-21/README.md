# Plastic-Free 21 — group presentation

SUST 1000 7T: Introduction to Sustainability Studies · Webster University Tashkent · Fall 2026

| File | What it is |
|---|---|
| `Plastic-Free-21.pptx` | The deck — 22 slides, 16:9, fully editable (native charts and tables, speaker notes on every slide) |
| `Plastic-Free-21.pdf` | PDF export for quick viewing / backup |
| `Plastic-Free-21_Speaker-Script.docx` | Printable script, grouped by presenter |
| `previews/` | One image per slide |

## Running order (≈ 4 min per person, 1 slide ≈ 1 min)

| Presenter | Slides |
|---|---|
| Bekzodjon Kirgizbayev | 1 Title · 2 Our Team |
| Samira Karimova | 3 The Problem · 4 Uzbekistan & SDG 12.5 · 5 Why Students? · 6 Why Awareness Is Not Enough |
| Yasminabonu Muxamedova | 7 The Idea · 8 Launch Day · 9 Running the Challenge · 10 Plan vs Reality |
| Diyora Yunusova | 11 Results · 12 How Much Plastic Is That? · 13 A Year at This Pace · 14 Budget |
| Miraziz Mirzafarov | 15 Goals · 16 Stakeholders · 17 PF21 vs Plastic Free July · 18 Strengths & Weaknesses |
| Bekzodjon Kirgizbayev | 19 What We Would Do Differently · 20 Conclusion · 21 Thank you |

Slide 22 (References) is not presented.

## Design

Dark moss green, gold headings and cream cards, matching the reference template. Fonts: Georgia (headings) and Arial (body), installed with Windows, macOS, PowerPoint and Google Slides.

## Photos

Open Images Dataset (Flickr), CC BY 2.0, colour-graded and cropped (credited on the References slide):
Mario Bollini (title) · HasGeek (team) · Julien Belli (problem) · Press Now (Bukhara) · jwalsh (paper cup) ·
Abdulla Al Muhairi (bottles) · Cal America (students) · Simon Cocks (mug) · Valto Loikkanen (phone).

## Rebuilding

`source/build.js` (pptxgenjs) generates the deck from `notes.js`, `refs.js`, `img/` and `figures/`.
`source/photos.py` documents the crop and colour grade of each photo.
