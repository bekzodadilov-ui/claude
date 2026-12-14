// Plastic-Free 21 — deck generator (pptxgenjs)
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.SKILL_DIR + "/scripts/apply_theme.js");
const NOTES = require("./notes.js");

const IMG = path.join(__dirname, "img");
const MEDIA = path.join(__dirname, "figures"); // image2.png / image3.png from GROUPPROJECTSUST.docx
const OUT = process.argv[2] || path.join(__dirname, "..", "Plastic-Free-21.pptx");

// ---------- palette (sampled from the reference) ----------
const DARK = "2A4127";   // deep forest (title / dark slides, highlighted cards)
const MOSS = "577144";   // content background
const CREAM = "FAF0B3";  // cards
const GOLD = "F6DE6C";   // titles, hero numbers on green
const INK = "26361C";    // text on cream
const OLIVE = "5E6630";  // secondary text on cream
const OFF = "F4F1EA";    // body text on green
const MUTED = "D3DBC2";  // footer / captions on green
const TERRA = "D9734E";  // single most important number
const SAGE = "A9BE8C";   // chart secondary
const QUAD = "4C653B";   // matrix panels

const W = 13.333, H = 7.5, M = 0.6, CW = W - 2 * M;
const HEAD = "Georgia", BODY = "Arial";

const THEME = {
  name: "Plastic-Free 21",
  headFontFace: HEAD, bodyFontFace: BODY,
  colors: { dk1: INK, lt1: "FFFFFF", dk2: DARK, lt2: CREAM, accent1: MOSS, accent2: GOLD, accent3: TERRA,
            accent4: SAGE, accent5: OLIVE, accent6: "8FA36F", hlink: "2E7D5B", folHlink: "5E6630" },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.title = "21 Days Without Single-Use Plastic";
pres.author = "SUST 1000 7T team";
pres.subject = "Plastic-Free 21 — evaluation of a Telegram challenge";

// ---------- layouts ----------
const titlePh = (color) => ({ placeholder: { options: { name: "title", type: "title", x: M, y: 0.42, w: CW, h: 0.85,
  fontFace: HEAD, fontSize: 36, bold: true, color, valign: "middle", align: "left", margin: 0 }, text: "" } });
const slideNum = { x: W - M - 0.8, y: 6.98, w: 0.8, h: 0.3, fontFace: BODY, fontSize: 11, color: MUTED, align: "right" };
pres.defineSlideMaster({ title: "Dark - no footer", background: { color: DARK }, objects: [] });
pres.defineSlideMaster({ title: "Content", background: { color: MOSS }, objects: [titlePh(GOLD)], slideNumber: slideNum });
pres.defineSlideMaster({ title: "Content dark", background: { color: DARK }, objects: [titlePh(GOLD)], slideNumber: slideNum });
pres.defineSlideMaster({ title: "References", background: { color: MOSS }, objects: [titlePh(GOLD)] });

// ---------- helpers ----------
let n = 0;
function newSlide(master, section) {
  n += 1;
  if (section) pres.addSection({ title: section });
  const s = pres.addSlide({ masterName: master, sectionTitle: currentSection });
  if (NOTES[n]) s.addNotes(NOTES[n]);
  return s;
}
let currentSection = "";
function section(t) { currentSection = t; pres.addSection({ title: t }); }
const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: BODY, margin: 0, valign: "top", color: OFF }, o));
function title(s, text, size) { s.addText(text, { placeholder: "title", fontSize: size || 36 }); }
function footer(s, name) {
  T(s, "Presenter: " + name, { x: M, y: 6.98, w: 6, h: 0.3, fontSize: 11, color: MUTED, valign: "middle", objectName: "Presenter" });
}
function card(s, x, y, w, h, fill, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h, rectRadius: 0.16,
    fill: { color: fill || CREAM }, line: { type: "none" } }, o));
}
function circle(s, x, y, d, fill, text, tcolor, size, o = {}) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  if (text !== undefined) T(s, text, Object.assign({ x, y, w: d, h: d, align: "center", valign: "middle",
    fontFace: HEAD, bold: true, fontSize: size || 18, color: tcolor }, o));
}
function ring(s, x, y, d, color, transp) { // subtle recurring motif
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { type: "none" },
    line: { color: color || GOLD, width: 0.75, transparency: transp == null ? 55 : transp }, objectName: "Motif ring" });
}
function pill(s, x, y, w, h, text, fill, color, size, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: h / 2, fill: { color: fill }, line: { type: "none" } });
  T(s, text, Object.assign({ x: x + 0.2, y, w: w - 0.4, h, align: "center", valign: "middle", fontSize: size || 14,
    bold: true, color }, o));
}
function check(s, x, y, d, fill) { // ✓ drawn with lines
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  s.addShape(pres.shapes.LINE, { x: x + d * 0.27, y: y + d * 0.5, w: d * 0.17, h: d * 0.17, line: { color: "FFFFFF", width: 3 } });
  s.addShape(pres.shapes.LINE, { x: x + d * 0.44, y: y + d * 0.31, w: d * 0.3, h: d * 0.36, flipV: true, line: { color: "FFFFFF", width: 3 } });
}
function cross(s, x, y, d, fill) { // × drawn with lines
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  const a = d * 0.32, b = d * 0.36;
  s.addShape(pres.shapes.LINE, { x: x + a, y: y + a, w: b, h: b, line: { color: "FFFFFF", width: 3 } });
  s.addShape(pres.shapes.LINE, { x: x + a, y: y + a, w: b, h: b, flipV: true, line: { color: "FFFFFF", width: 3 } });
}
function bg(s, file, alt) { s.addImage({ path: path.join(IMG, file), x: 0, y: 0, w: W, h: H, altText: alt }); }
function figure(s, file, pxW, pxH, x, y, w, captionLines) {
  const pad = 0.14, iw = w - 2 * pad, ih = iw * pxH / pxW; // keep aspect ratio
  card(s, x, y, w, ih + 2 * pad, "FFFFFF", { rectRadius: 0.12 });
  s.addImage({ path: path.join(MEDIA, file), x: x + pad, y: y + pad, w: iw, h: ih, altText: captionLines[0] });
  const cy = y + ih + 2 * pad + 0.12;
  T(s, [
    { text: captionLines[0], options: { breakLine: true, fontSize: 12, color: OFF } },
    { text: "Names and photos blurred for privacy.", options: { fontSize: 12, italic: true, color: MUTED } },
  ], { x, y: cy, w, h: 0.5 });
  return cy + 0.5;
}

// =====================================================================
// 1 — Title (Bekzodjon)
section("Introduction — Bekzodjon");
let s = newSlide("Dark - no footer");
bg(s, "s01_title.jpg", "Photo: plastic waste");
ring(s, -1.3, 5.2, 3.4, GOLD, 60);
T(s, [{ text: "SUST 1000 7T: Introduction to Sustainability Studies", options: { breakLine: true } },
  { text: "Instructor: Hikoyat Salimova  ·  Fall 2026" }],
  { x: M, y: 0.5, w: 7.2, h: 0.5, fontSize: 13, italic: true, color: MUTED });
s.addText([
  { text: "21 Days", options: { fontSize: 100, bold: true, color: GOLD, breakLine: true } },
  { text: "Without Single-Use Plastic", options: { fontSize: 36, italic: true, bold: false, color: OFF } },
], { x: M, y: 1.15, w: 7.2, h: 2.55, fontFace: HEAD, margin: 0, valign: "top", isTextBox: true, lineSpacingMultiple: 0.95, objectName: "Title" });
T(s, "An Evaluation of a Telegram Challenge for Students at Webster University Tashkent",
  { x: M, y: 3.85, w: 5.9, h: 0.9, fontSize: 19, color: OFF });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 5.25, w: 6.9, h: 1.45, rectRadius: 0.2,
  fill: { color: MOSS, transparency: 25 }, line: { color: GOLD, width: 0.75, transparency: 50 } });
T(s, [
  { text: "Team", options: { bold: true, color: GOLD, fontSize: 14, breakLine: true } },
  { text: ["Bekzodjon Kirgizbayev (Team Leader)", "Samira Karimova", "Yasminabonu Muxamedova", "Diyora Yunusova", "Miraziz Mirzafarov"].map((t) => t.replace(/ /g, "\u00A0")).join(" · "),
    options: { fontSize: 14, color: OFF } },
], { x: M + 0.3, y: 5.38, w: 6.35, h: 1.2, paraSpaceAfter: 4 });

// 2 — Our team (Bekzodjon)
s = newSlide("Content");
s.addImage({ path: path.join(IMG, "s02_team.jpg"), x: 0, y: 0, w: W, h: 3.6, altText: "Photo: students sitting on campus stairs" });
title(s, "Our Team");
T(s, "Five students, five parts of the project — presented in this order.", { x: M, y: 1.3, w: 8, h: 0.45, fontSize: 17, italic: true, color: OFF });
const team = [
  ["Bekzodjon", "Kirgizbayev", "Team leader", "Slides 1–3"],
  ["Samira", "Karimova", "Problem research & sources", "Slides 4–7"],
  ["Yasminabonu", "Muxamedova", "Prepared and ran the challenge", "Slides 8–11"],
  ["Diyora", "Yunusova", "Check-in records & results", "Slides 12–16"],
  ["Miraziz", "Mirzafarov", "Problem analysis, Plastic Free July comparison, stakeholders", "Slides 17–21"],
];
{
  const gap = 0.25, cw = (CW - 4 * gap) / 5, y = 3.35, h = 3.25;
  team.forEach((t, i) => {
    const x = M + i * (cw + gap), lead = i === 0;
    card(s, x, y, cw, h, lead ? DARK : CREAM);
    circle(s, x + 0.2, y - 0.36, 0.72, lead ? GOLD : DARK, "0" + (i + 1), lead ? INK : CREAM, 18);
    T(s, [
      { text: t[0], options: { breakLine: true } }, { text: t[1] },
    ], { x: x + 0.2, y: y + 0.5, w: cw - 0.4, h: 0.85, fontFace: HEAD, bold: true, fontSize: 18, color: lead ? GOLD : INK });
    T(s, t[2], { x: x + 0.2, y: y + 1.45, w: cw - 0.4, h: 1.15, fontSize: 15, color: lead ? OFF : INK });
    T(s, t[3], { x: x + 0.2, y: y + h - 0.5, w: cw - 0.4, h: 0.3, fontSize: 14, italic: true, color: lead ? MUTED : OLIVE });
  });
}
footer(s, "Bekzodjon Kirgizbayev");

// 3 — What we will cover (Bekzodjon)
s = newSlide("Content");
s.addImage({ path: path.join(IMG, "s03_contents.jpg"), x: W - 4.6, y: 0, w: 4.6, h: H, altText: "Photo: a mountain of plastic rubbish" });
title(s, "What We Will Cover");
{
  const parts = [
    ["The Problem", "Plastic waste, Uzbekistan, why students", "Samira", "Karimova"],
    ["The Challenge", "The idea, launch day, running it on Telegram", "Yasminabonu", "Muxamedova"],
    ["Results", "Check-ins, plastic avoided, budget, goals", "Diyora", "Yunusova"],
    ["Analysis & Lessons", "Stakeholders, Plastic Free July, lessons learned", "Miraziz", "Mirzafarov"],
  ];
  const rw = 7.75, rh = 1.08, gap = 0.26, y0 = 1.55;
  parts.forEach((p, i) => {
    const y = y0 + i * (rh + gap);
    card(s, M, y, rw, rh, CREAM);
    circle(s, M + 0.25, y + (rh - 0.68) / 2, 0.68, DARK, "0" + (i + 1), GOLD, 18);
    T(s, [
      { text: p[0], options: { fontFace: HEAD, bold: true, fontSize: 20, breakLine: true } },
      { text: p[1], options: { fontSize: 15, color: OLIVE } },
    ], { x: M + 1.18, y: y + 0.08, w: 4.45, h: rh - 0.16, color: INK, valign: "middle", paraSpaceAfter: 2 });
    s.addShape(pres.shapes.LINE, { x: M + 5.75, y: y + 0.22, w: 0, h: rh - 0.44, line: { color: OLIVE, width: 0.75, transparency: 50 } });
    T(s, [
      { text: p[2], options: { bold: true, breakLine: true } },
      { text: p[3] },
    ], { x: M + 5.95, y: y + 0.08, w: rw - 6.1, h: rh - 0.16, fontSize: 15, italic: true, color: INK, valign: "middle" });
  });
}
footer(s, "Bekzodjon Kirgizbayev");

// =====================================================================
// 4 — The problem (Samira)
section("The problem — Samira");
s = newSlide("Content");
bg(s, "s03_problem.jpg", "Photo: open dump with plastic waste");
title(s, "The Problem: Single-Use Plastic");
T(s, "Plastic waste doubled between 2000 and 2019 — and recycling is not the answer.", { x: M, y: 1.3, w: CW, h: 0.45, fontSize: 18, italic: true, color: OFF });
{
  const stats = [
    ["353", " Mt", "plastic waste in 2019 — doubled since 2000", "OECD, 2022", INK],
    ["9%", "", "of plastic waste was recycled", "OECD, 2022", TERRA],
    ["22%", "", "was mismanaged", "OECD, 2022", INK],
    ["5", " trillion", "plastic bags used every year", "UNEP, 2018", INK],
  ];
  const gap = 0.3, cw = (CW - 3 * gap) / 4, y = 2.25, h = 3.75;
  stats.forEach((st, i) => {
    const x = M + i * (cw + gap);
    card(s, x, y, cw, h, CREAM);
    s.addText([
      { text: st[0], options: { fontSize: i === 1 ? 72 : 60, bold: true, color: st[4] } },
      { text: st[1], options: { fontSize: 26, bold: true, color: st[4] } },
    ], { x: x + 0.25, y: y + 0.35, w: cw - 0.4, h: 1.25, fontFace: HEAD, margin: 0, valign: "bottom", isTextBox: true });
    T(s, st[2], { x: x + 0.25, y: y + 1.85, w: cw - 0.45, h: 1.1, fontSize: 18, color: INK });
    T(s, "(" + st[3] + ")", { x: x + 0.25, y: y + h - 0.6, w: cw - 0.45, h: 0.35, fontSize: 13, italic: true, color: OLIVE });
  });
}
footer(s, "Samira Karimova");

// 5 — Uzbekistan & SDG 12.5 (Samira)
s = newSlide("Content");
title(s, "Closer to Home: Uzbekistan & SDG 12.5", 34);
ring(s, 11.7, -1.5, 2.6);
{
  const y = 1.6, h = 4.95;
  // Uzbekistan card
  card(s, M, y, 4.05, h, CREAM);
  pill(s, M + 0.3, y + 0.3, 1.9, 0.42, "UZBEKISTAN", DARK, GOLD, 13);
  T(s, "14.8 Mt", { x: M + 0.3, y: y + 0.85, w: 3.5, h: 0.9, fontFace: HEAD, bold: true, fontSize: 50, color: INK, valign: "bottom" });
  T(s, "of urban waste in 2024", { x: M + 0.3, y: y + 1.8, w: 3.5, h: 0.4, fontSize: 17, color: INK });
  T(s, "6.1%", { x: M + 0.3, y: y + 2.3, w: 3.5, h: 0.95, fontFace: HEAD, bold: true, fontSize: 60, color: TERRA, valign: "bottom" });
  T(s, "of it was processed", { x: M + 0.3, y: y + 3.3, w: 3.5, h: 0.4, fontSize: 17, color: INK });
  T(s, "(National Committee on Ecology and Climate Change, 2025)", { x: M + 0.3, y: y + 3.95, w: 3.5, h: 0.6, fontSize: 12, italic: true, color: OLIVE });
  // SDG card
  const x2 = M + 4.35;
  card(s, x2, y, 4.0, h, DARK);
  T(s, "SDG 12.5", { x: x2 + 0.3, y: y + 0.3, w: 3.4, h: 0.75, fontFace: HEAD, bold: true, fontSize: 38, color: GOLD });
  T(s, "By 2030, substantially reduce waste through prevention, reduction, recycling and reuse", { x: x2 + 0.3, y: y + 1.15, w: 3.45, h: 1.55, fontSize: 18, color: OFF });
  T(s, "(United Nations General Assembly, 2015)", { x: x2 + 0.3, y: y + 2.7, w: 3.45, h: 0.35, fontSize: 12, italic: true, color: MUTED });
  s.addShape(pres.shapes.LINE, { x: x2 + 0.3, y: y + 3.2, w: 3.4, h: 0, line: { color: GOLD, width: 0.75, transparency: 40 } });
  T(s, [
    { text: "National policy (PP-4291)", options: { bold: true, color: GOLD, breakLine: true } },
    { text: "Strategy for solid household waste 2019–2028 — yet most waste remains unprocessed", options: { color: OFF } },
  ], { x: x2 + 0.3, y: y + 3.35, w: 3.45, h: 1.45, fontSize: 15 });
  // photo
  s.addImage({ path: path.join(IMG, "s04_bukhara.png"), x: W - M - 3.7, y: y, w: 3.7, h: 4.55, altText: "Bukhara, Uzbekistan" });
  T(s, "Bukhara, Uzbekistan", { x: W - M - 3.7, y: y + 4.62, w: 3.7, h: 0.3, fontSize: 12, italic: true, color: MUTED, align: "right" });
}
footer(s, "Samira Karimova");

// 6 — Why students? (Samira)
s = newSlide("Content");
s.addImage({ path: path.join(IMG, "s05_cup.jpg"), x: W - 5.2, y: 0, w: 5.2, h: H, altText: "Photo: coffee in a single-use paper cup" });
title(s, "Why Students?");
T(s, "Students use single-use plastic almost every day.", { x: M, y: 1.45, w: 7.4, h: 1.0, fontFace: HEAD, italic: true, fontSize: 28, color: OFF });
{
  const items = ["Coffee cups", "Takeout containers", "Bottled water", "Plastic bags"];
  items.forEach((t, i) => {
    const x = M + (i % 2) * 3.55, y = 2.65 + Math.floor(i / 2) * 0.85;
    pill(s, x, y, 3.3, 0.62, t, CREAM, INK, 17);
  });
  card(s, M, 4.6, 6.85, 1.55, DARK);
  T(s, [
    { text: "Our target audience", options: { bold: true, color: GOLD, fontSize: 17, breakLine: true } },
    { text: "Students and professors at Webster University Tashkent — they buy drinks and food on campus every day.", options: { fontSize: 17, color: OFF } },
  ], { x: M + 0.3, y: 4.8, w: 6.3, h: 1.25, paraSpaceAfter: 6 });
}
T(s, "Actually, “we” all do it.", { x: W - 5.0, y: 6.3, w: 4.4, h: 0.5, fontFace: HEAD, italic: true, fontSize: 20, color: GOLD, align: "right" });
footer(s, "Samira Karimova");

// 7 — Why awareness is not enough (Samira)
s = newSlide("Content");
title(s, "Why Awareness Is Not Enough");
ring(s, 11.7, -1.5, 2.6);
T(s, "Prompts, feedback and commitment work better than information campaigns.", { x: M, y: 1.3, w: CW, h: 0.45, fontSize: 18, italic: true, color: OFF });
{
  const cols = [
    ["Habit & convenience", "drive most single-use plastic use", "Heidbreder et al., 2019"],
    ["A specific commitment", "increases pro-environmental behaviour", "Lokhorst et al., 2013"],
    ["Repetition in a stable context", "forms habits → so we used a daily cue at the same time", "Lally et al., 2010"],
  ];
  const gap = 0.35, cw = (CW - 2 * gap) / 3, y = 2.35, h = 3.3;
  cols.forEach((c, i) => {
    const x = M + i * (cw + gap);
    card(s, x, y, cw, h, CREAM);
    circle(s, x + 0.3, y - 0.36, 0.72, DARK, "0" + (i + 1), CREAM, 18);
    T(s, c[0], { x: x + 0.3, y: y + 0.55, w: cw - 0.6, h: 0.85, fontFace: HEAD, bold: true, fontSize: 21, color: INK, valign: "top" });
    T(s, c[1], { x: x + 0.3, y: y + 1.45, w: cw - 0.6, h: 1.15, fontSize: 18, color: INK });
    T(s, "(" + c[2] + ")", { x: x + 0.3, y: y + h - 0.55, w: cw - 0.6, h: 0.35, fontSize: 13, italic: true, color: OLIVE });
  });
  card(s, M, 5.95, CW, 0.72, DARK, { rectRadius: 0.36 });
  T(s, [
    { text: "Inspired by Plastic Free July", options: { bold: true, color: GOLD } },
    { text: "   ·   Run on Telegram — students’ main messenger, nothing new to learn", options: { color: OFF } },
  ], { x: M + 0.35, y: 5.95, w: CW - 0.7, h: 0.72, fontSize: 17, valign: "middle", align: "center" });
}
footer(s, "Samira Karimova");

// =====================================================================
// 8 — The idea (Yasminabonu)
section("The challenge — Yasminabonu");
s = newSlide("Content");
title(s, "The Idea: One Item. One Tap. Every Evening.", 34);
ring(s, 11.7, -1.5, 2.6);
{
  const y = 1.65;
  // left: chips
  T(s, "Pick ONE to give up", { x: M, y, w: 3.4, h: 0.4, fontSize: 17, bold: true, color: GOLD });
  ["Paper cups", "Takeaway containers", "Plastic bottles", "Plastic bags"].forEach((t, i) => {
    pill(s, M, y + 0.6 + i * 0.92, 3.4, 0.66, t, CREAM, INK, 17);
  });
  T(s, "…instead of a full lifestyle change", { x: M, y: y + 4.35, w: 3.4, h: 0.4, fontSize: 15, italic: true, color: MUTED });
  // center: Telegram-style poll mock
  const px = 4.35, pw = 4.15, ph = 4.95;
  card(s, px, y - 0.05, pw, ph, "1F2B24", { rectRadius: 0.3 });
  T(s, "Plastic-Free 21 | WUT", { x: px + 0.35, y: y + 0.2, w: pw - 0.7, h: 0.35, fontSize: 14, bold: true, color: GOLD });
  T(s, "Daily poll · every evening", { x: px + 0.35, y: y + 0.55, w: pw - 0.7, h: 0.3, fontSize: 12, color: MUTED });
  T(s, "How many single-use items did you avoid today?", { x: px + 0.35, y: y + 1.0, w: pw - 0.7, h: 0.95, fontSize: 18, bold: true, color: OFF });
  ["1 item", "2 items", "3 or more items", "Not today"].forEach((t, i) => {
    const oy = y + 2.1 + i * 0.66;
    s.addShape(pres.shapes.OVAL, { x: px + 0.38, y: oy + 0.1, w: 0.3, h: 0.3, fill: { type: "none" }, line: { color: GOLD, width: 1.5 } });
    T(s, t, { x: px + 0.85, y: oy, w: pw - 1.2, h: 0.5, fontSize: 17, color: OFF, valign: "middle" });
  });
  // right: prize + goals
  const rx = 8.85, rw = W - M - rx;
  card(s, rx, y - 0.05, rw, 1.95, DARK);
  T(s, "PRIZE", { x: rx + 0.3, y: y + 0.12, w: 2, h: 0.3, fontSize: 13, bold: true, color: MUTED, charSpacing: 2 });
  T(s, "400,000 UZS", { x: rx + 0.3, y: y + 0.42, w: rw - 0.5, h: 0.65, fontFace: HEAD, bold: true, fontSize: 32, color: GOLD });
  T(s, "shared by everyone who checks in every day", { x: rx + 0.3, y: y + 1.1, w: rw - 0.5, h: 0.65, fontSize: 15, color: OFF });
  card(s, rx, y + 2.1, rw, 2.8, CREAM);
  T(s, "Our 3 goals", { x: rx + 0.3, y: y + 2.25, w: rw - 0.5, h: 0.4, fontFace: HEAD, bold: true, fontSize: 18, color: INK });
  const goals = ["At least 30 students or professors register", "Most check in every day for 21\u00A0days", "Report total items avoided and their approximate weight"];
  goals.forEach((g, i) => {
    const gy = y + 2.75 + i * 0.7;
    circle(s, rx + 0.3, gy + 0.03, 0.36, DARK, String(i + 1), CREAM, 13);
    T(s, g, { x: rx + 0.8, y: gy, w: rw - 1.0, h: 0.66, fontSize: 14, color: INK });
  });
}
footer(s, "Yasminabonu Muxamedova");

// 9 — Launch day (Yasminabonu)
s = newSlide("Content");
title(s, "Launch Day — 14 November 2026");
ring(s, 11.7, -1.5, 2.6);
{
  const steps = [
    ["Channel “Plastic-Free 21 | WUT”", "created by the team"],
    ["56 subscribers", "invited before the launch"],
    ["Launch post at 16:44", "rules, prize, how to join · 55 views"],
    ["Personal DMs", "people replied “Yes, I’m in”"],
    ["12 registered", "first sign-ups within an hour"],
  ];
  const x0 = M + 0.14, y0 = 1.8, step = 0.98;
  s.addShape(pres.shapes.LINE, { x: x0, y: y0 + 0.15, w: 0, h: step * 4, line: { color: GOLD, width: 1.5, transparency: 30 } });
  steps.forEach((st, i) => {
    const y = y0 + i * step, last = i === steps.length - 1;
    circle(s, x0 - (last ? 0.2 : 0.14), y + (last ? -0.05 : 0.01), last ? 0.4 : 0.28, last ? GOLD : CREAM);
    T(s, st[0], { x: x0 + 0.4, y: y - 0.08, w: 3.9, h: 0.42, fontSize: last ? 20 : 17, bold: true, color: last ? GOLD : OFF, fontFace: last ? HEAD : BODY });
    T(s, st[1], { x: x0 + 0.4, y: y + 0.33, w: 3.9, h: 0.4, fontSize: 14, color: MUTED });
  });
  figure(s, "image3.png", 2045, 970, 5.0, 1.75, W - M - 5.0, ["Figure 1. Launch post (a) and registrations by direct message (b, c)"]);
}
footer(s, "Yasminabonu Muxamedova");

// 10 — Running the challenge (Yasminabonu)
s = newSlide("Content");
title(s, "Running the Challenge");
ring(s, 11.7, -1.5, 2.6);
{
  const items = [
    [{ text: "Daily poll in two places: ", options: { bold: true, color: GOLD } }, { text: "anonymous in the channel, visible votes in the discussion group" }],
    [{ text: "Only the 12 registered participants’ group votes counted ", options: {} }, { text: "— they were told on day 1", options: { color: MUTED } }],
    [{ text: "7 polls, 14–20 November", options: { bold: true } }],
    [{ text: "Votes dropped before final exams ", options: {} }, { text: "→ stopped after 7\u00A0days, not 21", options: { bold: true, color: GOLD } }],
    [{ text: "21 November: ", options: { bold: true, color: GOLD } }, { text: "results post — 2 finishers × 200,000\u00A0UZS" }],
  ];
  items.forEach((it, i) => {
    const y = 1.65 + i * 0.98;
    circle(s, M, y + 0.06, 0.4, CREAM, String(i + 1), INK, 14);
    T(s, it, { x: M + 0.6, y, w: 5.75, h: 0.85, fontSize: 17, color: OFF });
  });
  const fx = 7.25, fw = W - M - fx;
  const end = figure(s, "image2.png", 1208, 432, fx, 1.7, fw, ["Figure 2. Results post, 21 November 2026"]);
  const stats = [["7", "daily polls"], ["7", "days, not 21"], ["2", "finishers"]];
  const gap = 0.2, sw = (fw - 2 * gap) / 3, sy = end + 0.3;
  stats.forEach((st, i) => {
    const x = fx + i * (sw + gap);
    card(s, x, sy, sw, 1.45, DARK);
    T(s, st[0], { x, y: sy + 0.12, w: sw, h: 0.75, fontFace: HEAD, bold: true, fontSize: 40, color: GOLD, align: "center", valign: "middle" });
    T(s, st[1], { x, y: sy + 0.9, w: sw, h: 0.4, fontSize: 14, color: OFF, align: "center" });
  });
}
footer(s, "Yasminabonu Muxamedova");

// 11 — Plan vs reality (Yasminabonu)
s = newSlide("Content");
title(s, "Plan vs Reality");
ring(s, 11.7, -1.5, 2.6);
{
  const hdr = (t) => ({ text: t, options: { bold: true, color: GOLD, fill: { color: DARK }, fontFace: BODY } });
  const rows = [
    ["Registration", "Google Form", "Telegram DMs", "Faster, more personal"],
    ["Daily check-in", "Google Form every evening", "One-tap poll (channel + group)", "Fewer steps, stays in Telegram, verifiable"],
    ["Incentive", "None", "400,000 UZS for daily check-ins", "Encourage daily check-ins"],
    ["Promotion", "1 week in class chats before start", "Channel post + invites on launch day", "Not carried out"],
    ["Daily content", "Tip/reminder every day", "Daily poll only", "Poll served as the reminder"],
    ["Duration", "21 days", "7 days (14–20 Nov)", "Votes fell before final exams"],
  ];
  const data = [["Element", "Planned", "What we did", "Why"].map(hdr)].concat(rows.map((r) => r.map((c, j) => ({
    text: c, options: { bold: j === 0 || j === 2, color: j === 2 ? INK : INK } }))));
  s.addTable(data, { x: M, y: 1.6, w: CW, colW: [2.0, 3.05, 3.5, 3.58], rowH: [0.55, 0.72, 0.72, 0.72, 0.72, 0.72, 0.72],
    fontFace: BODY, fontSize: 15, color: INK, fill: { color: CREAM }, valign: "middle",
    border: { type: "solid", pt: 3, color: MOSS }, margin: [0.06, 0.14, 0.06, 0.14] });
}
footer(s, "Yasminabonu Muxamedova");

// =====================================================================
// 12 — Results (Diyora)
section("Results — Diyora");
s = newSlide("Content");
title(s, "Results: 14–20 November");
ring(s, 11.7, -1.5, 2.6);
{
  const y = 1.6;
  card(s, M, y, 3.55, 2.65, CREAM);
  T(s, "104", { x: M + 0.3, y: y + 0.2, w: 3.0, h: 1.25, fontFace: HEAD, bold: true, fontSize: 84, color: TERRA, valign: "bottom" });
  T(s, [{ text: "single-use items skipped", options: { breakLine: true } }, { text: "(self-reported)", options: { italic: true, color: OLIVE, fontSize: 14 } }],
    { x: M + 0.3, y: y + 1.55, w: 3.0, h: 0.95, fontSize: 17, color: INK });
  const x2 = M + 3.8;
  card(s, x2, y, 3.35, 2.65, CREAM);
  T(s, "12", { x: x2 + 0.3, y: y + 0.2, w: 2.8, h: 1.25, fontFace: HEAD, bold: true, fontSize: 66, color: INK, valign: "bottom" });
  T(s, [{ text: "registered", options: { breakLine: true } }, { text: "21.4% of subscribers", options: { color: OLIVE, fontSize: 15 } }],
    { x: x2 + 0.3, y: y + 1.55, w: 2.8, h: 0.95, fontSize: 17, color: INK });
  const small = [["59", "check-ins of 84 possible"], ["1.76", "items per check-in (8.7 per participant)"], ["2", "finishers (16.7%)"]];
  const gap = 0.25, sw = (7.15 - 2 * gap) / 3, sy = y + 2.9;
  small.forEach((st, i) => {
    const x = M + i * (sw + gap);
    card(s, x, sy, sw, 2.05, CREAM);
    T(s, st[0], { x: x + 0.22, y: sy + 0.18, w: sw - 0.35, h: 0.8, fontFace: HEAD, bold: true, fontSize: 40, color: INK, valign: "bottom" });
    T(s, st[1], { x: x + 0.22, y: sy + 1.08, w: sw - 0.35, h: 0.85, fontSize: 14, color: INK });
  });
  // doughnut
  const cx = 8.15, cw2 = W - M - cx;
  card(s, cx, y, cw2, 4.95, DARK);
  T(s, "Check-ins made", { x: cx + 0.3, y: y + 0.2, w: cw2 - 0.6, h: 0.4, fontFace: HEAD, bold: true, fontSize: 20, color: GOLD });
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Check-ins", labels: ["Made", "Missed"], values: [59, 25] }], {
    x: cx + 0.35, y: y + 0.7, w: cw2 - 0.7, h: 3.65, holeSize: 66, chartColors: [GOLD, SAGE],
    showValue: true, showPercent: false, showLegend: true, legendPos: "b", legendColor: OFF, legendFontSize: 14, legendFontFace: BODY,
    dataLabelColor: INK, dataLabelFontSize: 14, dataLabelFontFace: BODY, dataLabelFontBold: true, dataLabelPosition: "ctr",
    dataBorder: { pt: 1.5, color: DARK }, showTitle: false, firstSliceAng: 0,
  });
  T(s, "70.2%", { x: cx + 0.35, y: y + 1.92, w: cw2 - 0.7, h: 0.6, fontFace: HEAD, bold: true, fontSize: 28, color: GOLD, align: "center", valign: "middle" });
  T(s, "59 of 84", { x: cx + 0.35, y: y + 2.5, w: cw2 - 0.7, h: 0.35, fontSize: 14, color: OFF, align: "center" });
}
footer(s, "Diyora Yunusova");

// 13 — How much plastic (Diyora)
s = newSlide("Content");
title(s, "How Much Plastic Is That?");
ring(s, 11.7, -1.5, 2.6);
{
  const y = 1.6;
  card(s, M, y, 4.1, 2.75, CREAM);
  T(s, "Estimated plastic avoided", { x: M + 0.3, y: y + 0.25, w: 3.6, h: 0.35, fontSize: 15, bold: true, color: OLIVE });
  T(s, "≈ 1.2\u00A0kg", { x: M + 0.3, y: y + 0.6, w: 3.7, h: 1.25, fontFace: HEAD, bold: true, fontSize: 66, color: TERRA, valign: "middle" });
  T(s, "range 0.01–3.1\u00A0kg", { x: M + 0.3, y: y + 1.95, w: 3.6, h: 0.4, fontSize: 17, color: INK });
  card(s, M, y + 3.0, 4.1, 1.95, DARK);
  T(s, [
    { text: "How we estimated", options: { bold: true, color: GOLD, breakLine: true } },
    { text: "104 items × 11.87 g (equal mix of the 4 items) = 1.23 kg", options: { color: OFF } },
  ], { x: M + 0.3, y: y + 3.2, w: 3.55, h: 1.6, fontSize: 16, paraSpaceAfter: 6 });
  const cx = 5.1, cwid = W - M - cx;
  T(s, "Plastic in one item (g)", { x: cx, y: y, w: cwid, h: 0.4, fontFace: HEAD, bold: true, fontSize: 20, color: GOLD });
  s.addChart(pres.charts.BAR, [{ name: "Plastic (g)", labels: ["Paper cup (PE lining only)", "Plastic bag (HDPE)", "Bottle 0.5 L (PET)", "Takeaway container (PP)"], values: [0.1, 8.12, 9.25, 30] }], {
    x: cx - 0.1, y: y + 0.5, w: cwid + 0.1, h: 3.6, barDir: "bar", chartColors: [CREAM], barGapWidthPct: 45,
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: OFF, dataLabelFontSize: 15, dataLabelFontFace: BODY, dataLabelFormatCode: 'General" g"',
    catAxisLabelColor: OFF, catAxisLabelFontSize: 15, catAxisLabelFontFace: BODY, catAxisLineShow: false,
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, valAxisMaxVal: 34, valAxisMinVal: 0,
    showLegend: false, showTitle: false,
  });
  T(s, "Sources: container — The Incubation Network (2022); bottle — IBWA (2015); bag — Edwards & Fry (2011); cup — UNEP (2021). The poll did not record which item was skipped.",
    { x: cx, y: y + 4.25, w: cwid, h: 0.7, fontSize: 12, italic: true, color: MUTED });
}
footer(s, "Diyora Yunusova");

// 14 — A year at this pace (Diyora)
s = newSlide("Content");
s.addImage({ path: path.join(IMG, "s13_bottles.jpg"), x: W - 5.6, y: 0, w: 5.6, h: H, altText: "Photo: plastic water bottles" });
title(s, "A Year at This Pace");
T(s, "In absolute terms, 1.2\u00A0kg is small. But the group skipped about 15\u00A0items a day.", { x: M, y: 1.3, w: 7.6, h: 0.8, fontSize: 18, italic: true, color: OFF });
{
  const x = M, w = 7.0;
  card(s, x, 2.3, w, 1.55, CREAM);
  T(s, "7 DAYS · 12 PARTICIPANTS", { x: x + 0.3, y: 2.45, w: w - 0.6, h: 0.3, fontSize: 13, bold: true, color: OLIVE, charSpacing: 1 });
  T(s, [{ text: "104 items" }, { text: "   ≈ 1.2\u00A0kg", options: { color: OLIVE } }],
    { x: x + 0.3, y: 2.8, w: w - 0.6, h: 0.85, fontFace: HEAD, bold: true, fontSize: 38, color: INK, valign: "middle" });
  s.addShape(pres.shapes.DOWN_ARROW, { x: x + 0.55, y: 3.98, w: 0.45, h: 0.55, fill: { color: GOLD }, line: { type: "none" } });
  T(s, "same pace, for a full year", { x: x + 1.2, y: 4.02, w: 4.5, h: 0.45, fontSize: 15, italic: true, color: MUTED, valign: "middle" });
  card(s, x, 4.65, w, 1.75, CREAM);
  T(s, "1 YEAR AT ~15 ITEMS PER DAY", { x: x + 0.3, y: 4.8, w: w - 0.6, h: 0.3, fontSize: 13, bold: true, color: OLIVE, charSpacing: 1 });
  T(s, "~5,400 items", { x: x + 0.3, y: 5.15, w: 3.6, h: 1.05, fontFace: HEAD, bold: true, fontSize: 34, color: INK, valign: "middle" });
  T(s, "≈\u00A064\u00A0kg", { x: x + 3.95, y: 5.1, w: w - 4.25, h: 1.1, fontFace: HEAD, bold: true, fontSize: 52, color: TERRA, valign: "middle", align: "right" });
  T(s, "Illustration only — the check-in rate fell during the week.", { x, y: 6.48, w, h: 0.35, fontSize: 13, italic: true, color: MUTED });
}
footer(s, "Diyora Yunusova");

// 15 — Budget (Diyora)
s = newSlide("Content");
title(s, "Budget");
ring(s, 11.7, -1.5, 2.6);
{
  const hdr = (t, al) => ({ text: t, options: { bold: true, color: GOLD, fill: { color: DARK }, align: al || "left" } });
  const rows = [
    ["Telegram channel & discussion group", "Free platform", "0"],
    ["Posts, polls & infographic", "Made by the team", "0"],
    ["Prize", "2 finishers × 200,000\u00A0UZS", "400,000"],
  ];
  const data = [[hdr("Item"), hdr("Description"), hdr("Cost (UZS)", "right")]]
    .concat(rows.map((r) => [{ text: r[0], options: { bold: true } }, { text: r[1] }, { text: r[2], options: { align: "right" } }]))
    .concat([[{ text: "Total", options: { bold: true, color: GOLD, fill: { color: DARK } } }, { text: "", options: { fill: { color: DARK } } },
      { text: "400,000 UZS", options: { bold: true, color: GOLD, fill: { color: DARK }, align: "right" } }]]);
  s.addTable(data, { x: M, y: 1.75, w: 7.3, colW: [2.75, 2.95, 1.6], rowH: [0.65, 0.95, 0.95, 0.95, 0.75],
    fontFace: BODY, fontSize: 15, color: INK, fill: { color: CREAM }, valign: "middle",
    border: { type: "solid", pt: 3, color: MOSS }, margin: [0.06, 0.15, 0.06, 0.15] });
  T(s, "The prize was the only cost of the project.", { x: M, y: 6.25, w: 7.2, h: 0.45, fontSize: 17, italic: true, color: OFF });
  const hx = 8.3, hw = W - M - hx;
  card(s, hx, 1.75, hw, 4.25, DARK);
  T(s, "Cost per item avoided", { x: hx + 0.35, y: 2.15, w: hw - 0.7, h: 0.4, fontSize: 17, bold: true, color: OFF });
  T(s, "≈ 3,850", { x: hx + 0.35, y: 2.75, w: hw - 0.6, h: 1.3, fontFace: HEAD, bold: true, fontSize: 64, color: GOLD, valign: "middle" });
  T(s, "UZS", { x: hx + 0.35, y: 4.05, w: hw - 0.7, h: 0.5, fontFace: HEAD, bold: true, fontSize: 26, color: GOLD });
  T(s, "400,000 UZS ÷ 104 items", { x: hx + 0.35, y: 5.2, w: hw - 0.7, h: 0.4, fontSize: 16, color: MUTED });
}
footer(s, "Diyora Yunusova");

// 16 — Goals (Diyora)
s = newSlide("Content");
title(s, "Did We Reach Our Goals?");
ring(s, 11.7, -1.5, 2.6);
{
  const goals = [
    ["At least 30 students or professors register", "12", "sign-ups — 40% of the target", false],
    ["Most participants check in every day for 21 days", "2 of 12", "checked in every day — and only 7 days", false],
    ["Report total items avoided and their weight", "104 items", "≈ 1.2 kg of plastic", true],
  ];
  const gap = 0.35, cw = (CW - 2 * gap) / 3, y = 1.75, h = 4.35;
  goals.forEach((g, i) => {
    const x = M + i * (cw + gap);
    card(s, x, y, cw, h, CREAM);
    T(s, "GOAL " + (i + 1), { x: x + 0.3, y: y + 0.3, w: 2, h: 0.35, fontSize: 14, bold: true, color: OLIVE, charSpacing: 2 });
    (g[3] ? check : cross)(s, x + cw - 0.95, y + 0.25, 0.65, g[3] ? "3E6B35" : TERRA);
    T(s, g[0], { x: x + 0.3, y: y + 0.85, w: cw - 0.6, h: 1.0, fontSize: 17, color: INK });
    s.addShape(pres.shapes.LINE, { x: x + 0.3, y: y + 1.95, w: cw - 0.6, h: 0, line: { color: OLIVE, width: 0.75, transparency: 50 } });
    T(s, g[1], { x: x + 0.3, y: y + 2.05, w: cw - 0.6, h: 0.9, fontFace: HEAD, bold: true, fontSize: 40, color: INK, valign: "middle" });
    T(s, g[2], { x: x + 0.3, y: y + 2.95, w: cw - 0.6, h: 0.65, fontSize: 15, color: INK });
    pill(s, x + 0.3, y + h - 0.68, 1.75, 0.45, g[3] ? "ACHIEVED" : "NOT MET", g[3] ? "3E6B35" : TERRA, "FFFFFF", 13);
  });
  T(s, "The project achieved 1 of its 3 goals.", { x: M, y: 6.3, w: CW, h: 0.45, fontFace: HEAD, italic: true, fontSize: 20, color: GOLD });
}
footer(s, "Diyora Yunusova");

// =====================================================================
// 17 — Stakeholders (Miraziz)
section("Analysis & lessons — Miraziz");
s = newSlide("Content");
title(s, "Stakeholders");
ring(s, 11.7, -1.5, 2.6);
{
  const X0 = 1.35, Y0 = 1.5, MW = W - M - X0, MH = 4.75;
  const g = 0.08;
  [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([i, j]) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X0 + i * MW / 2 + (i ? g / 2 : 0), y: Y0 + j * MH / 2 + (j ? g / 2 : 0), w: MW / 2 - g / 2, h: MH / 2 - g / 2,
      rectRadius: 0.12, fill: { color: QUAD }, line: { type: "none" } });
  });
  // axes labels
  T(s, "Influence ↑", { x: M - 0.15, y: Y0 + MH / 2 - 1.0, w: 0.5, h: 2.0, fontSize: 15, bold: true, color: GOLD, vert: "vert270", align: "center", valign: "middle" });
  T(s, "Interest →", { x: X0, y: Y0 + MH + 0.08, w: MW, h: 0.35, fontSize: 15, bold: true, color: GOLD, align: "center" });
  ["Low", "High"].forEach((t, i) => {
    T(s, t, { x: X0 + (i ? MW - 1.0 : 0.05), y: Y0 + MH + 0.08, w: 0.95, h: 0.35, fontSize: 13, color: MUTED, align: i ? "right" : "left" });
    T(s, t, { x: X0 - 0.55, y: i ? Y0 + 0.05 : Y0 + MH - 0.35, w: 0.5, h: 0.3, fontSize: 13, color: MUTED, align: "right" });
  });
  const lv = { L: 1 / 6, M: 1 / 2, H: 5 / 6 };
  const items = [
    ["Project team (5 students)", "Designed, ran and funded the prize", "H", "H", GOLD],
    ["Hikoyat Salimova", "Set requirements, assessed", "M", "H", CREAM],
    ["12 participants", "Their check-ins produced all results", "H", "M", CREAM],
    ["56 subscribers", "Audience, potential participants", "M", "L", CREAM],
    ["Campus cafés & food sellers; participants’ friends & families", "", "L", "L", CREAM],
  ];
  const cw = 3.2, ch = 1.15;
  items.forEach(([nm, d, intr, infl, fill]) => {
    const cx = X0 + lv[intr] * MW, cy = Y0 + (1 - lv[infl]) * MH;
    card(s, cx - cw / 2, cy - ch / 2, cw, ch, fill, { rectRadius: 0.12 });
    T(s, d ? [{ text: nm, options: { bold: true, breakLine: true } }, { text: d, options: { fontSize: 14, color: OLIVE } }] : [{ text: nm, options: { bold: true } }],
      { x: cx - cw / 2 + 0.2, y: cy - ch / 2 + 0.1, w: cw - 0.4, h: ch - 0.2, fontSize: 15, color: INK, valign: "middle" });
  });
}
footer(s, "Miraziz Mirzafarov");

// 18 — PF21 vs PFJ (Miraziz)
s = newSlide("Content");
title(s, "Plastic-Free 21 vs Plastic Free July");
ring(s, 11.7, -1.5, 2.6);
{
  const rows = [
    ["Scale", "12 participants, one channel", "~174 million people, 190 countries (2025)"],
    ["Duration", "7 days (planned 21)", "One month every year"],
    ["Commitment", "One specific item", "Any actions"],
    ["Motivation", "Cash prize", "Personal & social motivation"],
    ["Measurement", "Daily one-tap poll", "Pledges & surveys"],
    ["Support", "Rules & results posts", "Tips, guides, resources"],
  ];
  const hdr = (t) => ({ text: t, options: { bold: true, color: GOLD, fill: { color: DARK } } });
  const data = [[hdr("Feature"), hdr("Plastic-Free 21"), hdr("Plastic Free July")]]
    .concat(rows.map((r) => [{ text: r[0], options: { bold: true } }, { text: r[1] }, { text: r[2] }]));
  s.addTable(data, { x: M, y: 1.55, w: CW, colW: [2.5, 4.4, 5.23], rowH: [0.55, 0.62, 0.62, 0.62, 0.62, 0.62, 0.62],
    fontFace: BODY, fontSize: 16, color: INK, fill: { color: CREAM }, valign: "middle",
    border: { type: "solid", pt: 3, color: MOSS }, margin: [0.05, 0.16, 0.05, 0.16] });
  card(s, M, 6.0, CW, 0.68, DARK, { rectRadius: 0.34 });
  T(s, [{ text: "Learn from PFJ: ", options: { bold: true, color: GOLD } },
        { text: "longer, better timed, more practical tips — keep our daily reporting.", options: { color: OFF } }],
    { x: M + 0.35, y: 6.0, w: CW - 0.7, h: 0.68, fontSize: 17, valign: "middle", align: "center" });
}
footer(s, "Miraziz Mirzafarov");

// 19 — Strengths & weaknesses (Miraziz)
s = newSlide("Content");
title(s, "Strengths & Weaknesses");
ring(s, 11.7, -1.5, 2.6);
{
  const y = 1.55, h = 5.15;
  const lw = 4.75, rx = M + lw + 0.35, rw = W - M - rx;
  card(s, M, y, lw, h, CREAM);
  pill(s, M + 0.3, y + 0.3, 2.0, 0.5, "Strengths", "3E6B35", "FFFFFF", 16);
  const str = [
    [{ text: "70.2% check-in rate", options: { bold: true } }, { text: " — even during exam preparation" }],
    [{ text: "Verifiable check-ins", options: { bold: true } }, { text: " via visible group votes, disclosed from day 1" }],
    [{ text: "Almost no cost", options: { bold: true } }, { text: " besides the prize" }],
  ];
  str.forEach((t, i) => {
    const iy = y + 1.15 + i * 1.25;
    s.addShape(pres.shapes.OVAL, { x: M + 0.35, y: iy + 0.1, w: 0.2, h: 0.2, fill: { color: "3E6B35" }, line: { type: "none" } });
    T(s, t, { x: M + 0.75, y: iy, w: lw - 1.05, h: 1.05, fontSize: 17, color: INK });
  });
  card(s, rx, y, rw, h, CREAM);
  pill(s, rx + 0.3, y + 0.3, 2.3, 0.5, "Weaknesses", TERRA, "FFFFFF", 16);
  const wk = [
    [{ text: "Only 7 days", options: { bold: true } }, { text: " — habits take ~66 days (18–254; Lally et al., 2010)" }],
    [{ text: "Only 2 finishers", options: { bold: true } }, { text: " — all-or-nothing prize" }],
    [{ text: "No promotion week", options: { bold: true } }, { text: " → 21.4% sign-up" }],
    [{ text: "Self-reported data", options: { bold: true } }],
    [{ text: "Poll didn’t record item type", options: { bold: true } }, { text: " → kg is an estimate" }],
  ];
  const wy = [1.05, 1.95, 2.7, 3.45, 4.2];
  wk.forEach((t, i) => {
    const iy = y + wy[i];
    s.addShape(pres.shapes.OVAL, { x: rx + 0.35, y: iy + 0.1, w: 0.2, h: 0.2, fill: { color: TERRA }, line: { type: "none" } });
    T(s, t, { x: rx + 0.75, y: iy, w: rw - 1.05, h: 0.72, fontSize: 17, color: INK });
  });
}
footer(s, "Miraziz Mirzafarov");

// 20 — Do differently (Miraziz)
s = newSlide("Content");
s.addImage({ path: path.join(IMG, "s19_students.jpg"), x: W - 4.4, y: 0, w: 4.4, h: H, altText: "Photo: students working together around a table" });
title(s, "What We Would Do Differently");
{
  const items = ["Start earlier in the semester", "Promote one week before", "Run the full 21 days",
    "Tiered rewards by days checked in", "Add item type to the poll", "Evening reminders, daily tips and a pre/post survey"];
  const gap = 0.3, cw = 3.65, ch = 1.38;
  items.forEach((t, i) => {
    const x = M + (i % 2) * (cw + gap), y = 1.7 + Math.floor(i / 2) * (ch + 0.32);
    card(s, x, y, cw, ch, CREAM);
    circle(s, x + 0.25, y + (ch - 0.62) / 2, 0.62, DARK, String(i + 1), GOLD, 20);
    T(s, t, { x: x + 1.05, y: y + 0.1, w: cw - 1.25, h: ch - 0.2, fontSize: 17, bold: true, color: INK, valign: "middle" });
  });
}
footer(s, "Miraziz Mirzafarov");

// 21 — Conclusion (Miraziz)
s = newSlide("Content dark");
s.addImage({ path: path.join(IMG, "s20_mug.jpg"), x: W - 7.2, y: 0, w: 7.2, h: H, altText: "Photo: tea in a reusable mug" });
title(s, "Conclusion");
T(s, "A simple Telegram challenge can recruit students fast and collect daily behaviour data at almost no cost.",
  { x: M, y: 1.5, w: 7.0, h: 2.0, fontFace: HEAD, fontSize: 28, italic: true, color: OFF, valign: "top" });
{
  const st = [["12", "", "participants"], ["59", "", "check-ins"], ["104", "", "items"], ["≈1.2", " kg", "of plastic"]];
  const sw = 1.65, gap = 0.12, y = 3.75;
  st.forEach((v, i) => {
    const x = M + i * (sw + gap);
    s.addShape(pres.shapes.LINE, { x, y, w: sw - 0.2, h: 0, line: { color: GOLD, width: 1, transparency: 40 } });
    s.addText([{ text: v[0], options: { fontSize: 40 } }, { text: v[1], options: { fontSize: 22 } }],
      { x, y: y + 0.12, w: sw, h: 0.8, fontFace: HEAD, bold: true, color: GOLD, margin: 0, valign: "middle", isTextBox: true });
    T(s, v[2], { x, y: y + 0.95, w: sw, h: 0.35, fontSize: 15, color: OFF });
  });
}
T(s, "With promotion, better timing, fairer rewards and item-level data, the same format could support SDG 12.5 at our university.",
  { x: M, y: 5.45, w: 6.6, h: 1.0, fontSize: 17, color: OFF });
footer(s, "Miraziz Mirzafarov");

// 22 — Thank you (no footer)
section("Closing");
s = newSlide("Dark - no footer");
bg(s, "s21_phone.jpg", "Photo: hand holding a smartphone");
s.addText([
  { text: "Thank you!", options: { fontSize: 80, bold: true, color: GOLD, breakLine: true } },
  { text: "Questions?", options: { fontSize: 40, italic: true, color: OFF } },
], { x: M, y: 1.2, w: 7.5, h: 2.6, fontFace: HEAD, margin: 0, valign: "top", isTextBox: true, objectName: "Title" });
T(s, ["Bekzodjon Kirgizbayev (Team Leader)", "Samira Karimova", "Yasminabonu Muxamedova", "Diyora Yunusova", "Miraziz Mirzafarov"]
  .map((t, i, a) => ({ text: t, options: { breakLine: i < a.length - 1 } })),
  { x: M, y: 4.3, w: 6, h: 2.2, fontSize: 17, color: OFF, paraSpaceAfter: 6 });
T(s, "Plastic-Free 21 | WUT  ·  SUST 1000 7T  ·  Webster University Tashkent", { x: M, y: 6.75, w: 8, h: 0.35, fontSize: 12, italic: true, color: MUTED });

// 23 — References (no presenter footer)
s = newSlide("References");
title(s, "References");
{
  const REFS = require("./refs.js");
  const mk = (arr) => arr.map((t, i) => ({ text: t, options: { breakLine: i < arr.length - 1 } }));
  const colW = (CW - 0.4) / 2;
  T(s, mk(REFS.slice(0, 7)), { x: M, y: 1.45, w: colW, h: 5.5, fontSize: 10.5, color: OFF, paraSpaceAfter: 7, objectName: "RefsLeft" });
  T(s, mk(REFS.slice(7)), { x: M + colW + 0.4, y: 1.45, w: colW, h: 4.3, fontSize: 10.5, color: OFF, paraSpaceAfter: 7, objectName: "RefsRight" });
  T(s, [
    { text: "Photos: ", options: { bold: true, color: GOLD } },
    { text: "Open Images Dataset (Flickr), CC BY 2.0 — Mario Bollini (title); HasGeek (team); Ian Burt (contents); Julien Belli (problem); Press Now (Bukhara); jwalsh (paper cup); Abdulla Al Muhairi (bottles); Cal America (students); Simon Cocks (mug); Valto Loikkanen (phone). Colour-graded and cropped. Figures 1–2: screenshots by the team." },
  ], { x: M + colW + 0.4, y: 5.85, w: colW, h: 1.1, fontSize: 10, color: MUTED });
}

async function hangingIndent(file) {
  const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
  const fs = require("fs");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const name = "ppt/slides/slide" + n + ".xml";
  let xml = await zip.file(name).async("string");
  xml = xml.replace(/(<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Refs(?:Left|Right)">[\s\S]*?<\/p:sp>)/g,
    (sp) => sp.replace(/<a:pPr indent="0" marL="0">/g, '<a:pPr indent="-228600" marL="228600">'));
  zip.file(name, xml);
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}
pres.writeFile({ fileName: OUT }).then(async (f) => { await applyTheme(f, THEME); await hangingIndent(f); console.log("wrote", f, n, "slides"); });
