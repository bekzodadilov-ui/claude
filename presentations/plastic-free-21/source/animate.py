"""Cinematic animation pass for the Plastic-Free 21 deck.

Adds slide transitions and automatic entrance animations to a finished .pptx
(pptxgenjs cannot write animations). Nothing about the content or layout changes.

  * transitions: a soft fade between slides, and a fade through black where a new presenter
    starts (slides 1, 4, 8, 12, 17, 22), like a cut in a film;
  * every animation starts by itself when the slide appears (no extra clicks) and is over
    within about 3.5 seconds: photos settle in with a slow camera push, titles rise,
    cards cascade with their contents, lines draw on, big numbers pop, the doughnut chart
    spins in, bars grow from the left, and the opening and closing titles appear letter by letter.

usage: python3 animate.py in.pptx out.pptx
"""
import re, sys, zipfile
from lxml import etree

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart'}
P = '{%s}' % NS['p']
EMU = 914400
SLIDE_W, SLIDE_H = 13.333, 7.5
SECTION_STARTS = {1, 4, 8, 12, 17, 22}  # a new presenter starts here -> fade through black
TERRA = 'D9734E'
BY_LETTER = ('21 Days', 'Thank you!')
BY_WORD = ('Students use single-use plastic', 'A simple Telegram challenge')


class Ids:
    def __init__(self): self.n = 4  # 1-4 are used by the fixed timing skeleton
    def __call__(self):
        self.n += 1
        return self.n


def tgt(s): return f'<p:tgtEl><p:spTgt spid="{s}"/></p:tgtEl>'


def set_visible(ids, s):
    return (f'<p:set><p:cBhvr><p:cTn id="{ids()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'{tgt(s)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>')


def filt(ids, s, dur, f):
    return f'<p:animEffect transition="in" filter="{f}"><p:cBhvr><p:cTn id="{ids()}" dur="{dur}"/>{tgt(s)}</p:cBhvr></p:animEffect>'


def prop(ids, s, dur, attr, v0, v1):
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{ids()}" dur="{dur}" fill="hold" decel="100000"/>{tgt(s)}'
            f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
            f'<p:tav tm="0"><p:val><p:strVal val="{v0}"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="{v1}"/></p:val></p:tav></p:tavLst></p:anim>')


def effect(ids, s, kind, delay, dur, iterate=None):
    """One entrance (or emphasis) effect as a 'With Previous' node with its own delay."""
    if kind == 'fade':
        preset, body = ('10', 'entr', '0'), set_visible(ids, s) + filt(ids, s, dur, 'fade')
    elif kind.startswith('rise'):  # Float In, with a gentle distance
        d = {'rise': '0.035', 'rise-s': '0.015'}[kind]
        preset = ('42', 'entr', '0')
        body = (set_visible(ids, s) + filt(ids, s, dur, 'fade') + prop(ids, s, dur, 'ppt_x', '#ppt_x', '#ppt_x')
                + prop(ids, s, dur, 'ppt_y', f'#ppt_y+{d}', '#ppt_y'))
    elif kind.startswith('zoom'):  # Zoom: from a scale factor to full size, with a fade
        f = kind.split(':')[1]
        preset = ('53', 'entr', '16')
        body = (set_visible(ids, s) + prop(ids, s, dur, 'ppt_w', f'#ppt_w*{f}', '#ppt_w')
                + prop(ids, s, dur, 'ppt_h', f'#ppt_h*{f}', '#ppt_h') + filt(ids, s, dur, 'fade'))
    elif kind == 'wipe':  # Wipe from left
        preset, body = ('22', 'entr', '8'), set_visible(ids, s) + filt(ids, s, dur, 'wipe(left)')
    elif kind == 'wipe-down':  # Wipe from top (vertical lines draw downwards)
        preset, body = ('22', 'entr', '1'), set_visible(ids, s) + filt(ids, s, dur, 'wipe(up)')
    elif kind == 'wheel':
        preset, body = ('21', 'entr', '1'), set_visible(ids, s) + filt(ids, s, dur, 'wheel(1)')
    elif kind == 'pulse':  # Grow/Shrink emphasis, there and back
        preset = ('6', 'emph', '0')
        body = (f'<p:animScale><p:cBhvr><p:cTn id="{ids()}" dur="{dur}" autoRev="1" fill="hold"/>{tgt(s)}</p:cBhvr>'
                f'<p:by x="108000" y="108000"/></p:animScale>')
    else:
        raise ValueError(kind)
    grp = '1' if preset[1] == 'emph' else '0'
    it = f'<p:iterate type="{iterate[0]}"><p:tmPct val="{iterate[1]}"/></p:iterate>' if iterate else ''
    return (f'<p:par><p:cTn id="{ids()}" presetID="{preset[0]}" presetClass="{preset[1]}" presetSubtype="{preset[2]}" '
            f'fill="hold" grpId="{grp}" nodeType="withEffect"><p:stCondLst><p:cond delay="{int(delay)}"/></p:stCondLst>'
            f'{it}<p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')


def timing(effects_xml, bld_xml):
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
            '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            + effects_xml +
            '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
            '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
            '</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>' + bld_xml + '</p:bldLst></p:timing>')


def transition(num):
    black = num in SECTION_STARTS
    dur = 2000 if num == 1 else 1500 if black else 900
    inner = '<p:fade thruBlk="1"/>' if black else '<p:fade/>'
    return ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
            '<mc:Choice xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p14">'
            f'<p:transition spd="slow" p14:dur="{dur}">{inner}</p:transition></mc:Choice>'
            f'<mc:Fallback><p:transition spd="slow">{inner}</p:transition></mc:Fallback></mc:AlternateContent>')


# ---------------------------------------------------------------- reading the slide
class El:
    def __init__(self, node, chart_kinds):
        self.node, self.tag = node, etree.QName(node).localname
        cnv = node.find('.//p:cNvPr', NS)
        self.cnv, self.name = cnv, cnv.get('name', '')
        xfrm = node.find('p:spPr/a:xfrm', NS) if self.tag in ('sp', 'pic', 'cxnSp') else node.find('p:xfrm', NS)
        off, ext = xfrm.find('a:off', NS), xfrm.find('a:ext', NS)
        self.x, self.y = int(off.get('x')) / EMU, int(off.get('y')) / EMU
        self.w, self.h = int(ext.get('cx')) / EMU, int(ext.get('cy')) / EMU
        ph = node.find('.//p:nvPr/p:ph', NS)
        self.ph = ph.get('type') if ph is not None else None
        geom = node.find('p:spPr/a:prstGeom', NS)
        self.geom = geom.get('prst') if geom is not None else None
        self.text = ''.join(t.text or '' for t in node.iter('{%s}t' % NS['a'])).strip()
        sizes = [int(r.get('sz')) / 100 for r in node.iter('{%s}rPr' % NS['a']) if r.get('sz')]
        self.maxsz = max(sizes) if sizes else 0
        self.terra = any(c.get('val', '').upper() == TERRA for r in node.iter('{%s}rPr' % NS['a'])
                         for c in r.iter('{%s}srgbClr' % NS['a'])) and self.maxsz >= 40
        fill = node.find('p:spPr/a:solidFill/a:srgbClr', NS)
        self.fill = fill.get('val').upper() if fill is not None else None
        self.chart = None
        if self.tag == 'graphicFrame':
            ch = node.find('.//c:chart', NS)
            self.chart = chart_kinds.get(ch.get('{%s}id' % NS['r'])) if ch is not None else None
        self.kind = self.classify()

    @property
    def cx(self): return self.x + self.w / 2
    @property
    def cy(self): return self.y + self.h / 2

    def classify(self):
        if self.ph == 'sldNum': return 'skip'
        if self.ph == 'title' or self.name == 'Title': return 'title'
        if self.name == 'Presenter': return 'footer'
        if self.name == 'Motif ring': return 'ring'
        if self.tag == 'pic':
            if self.h >= SLIDE_H - 0.1 or (self.w >= SLIDE_W - 0.1 and self.y <= 0.01): return 'photo-bg'
            return 'pic'
        if self.tag == 'graphicFrame': return 'chart' if self.chart else 'table'
        if self.geom == 'line' or self.tag == 'cxnSp': return 'line'
        if not self.text:
            if self.fill == '4C653B': return 'panel'
            if self.geom in ('roundRect', 'rect') and self.fill: return 'card'
            if self.geom == 'ellipse': return 'dot'
            return 'shape'
        return 'text'

    def contains(self, o, tol=0.06):
        return self.x - tol <= o.cx <= self.x + self.w + tol and self.y - tol <= o.cy <= self.y + self.h + tol


def rows(items, key=lambda e: e):
    """Reading order: rows from top to bottom (0.3 in tolerance), left to right inside a row."""
    items = sorted(items, key=lambda i: key(i).y)
    out, row, ry = [], [], None
    for i in items:
        if ry is None or key(i).y - ry <= 0.3:
            row.append(i); ry = key(i).y if ry is None else ry
        else:
            out += sorted(row, key=lambda j: key(j).x); row, ry = [i], key(i).y
    return out + sorted(row, key=lambda j: key(j).x)


def line_kind(e): return 'wipe-down' if e.h > 2 * e.w else 'wipe'


def member_kind(e):
    if e.kind == 'line': return line_kind(e), 450
    if e.kind == 'dot' or (e.kind == 'card' and e.w * e.h < 1.6): return 'zoom:0.6', 450
    if e.kind == 'pic': return 'zoom:0.94', 800
    if e.kind == 'text' and e.maxsz >= 36: return 'zoom:0.82', 650
    return 'rise-s', 550


def plan_slide(num, els):
    """Returns a list of (element, kind, delay, duration, iterate)."""
    plan, groups_end = [], 0
    photos = [e for e in els if e.kind == 'photo-bg']
    for p in photos:
        full = p.w >= SLIDE_W - 0.1 and p.h >= SLIDE_H - 0.1
        plan.append((p, 'zoom:1.10' if full else 'zoom:1.07', 0, 3400 if full else 2800, None))
    for e in els:
        if e.kind == 'panel': plan.append((e, 'fade', 250, 900, None))
        if e.kind == 'ring': plan.append((e, 'zoom:0.8', 500, 2200, None))

    title = next((e for e in els if e.kind == 'title'), None)
    t_title = 500 if photos else 150
    start = t_title + 350
    if title is not None:
        if title.text.startswith(BY_LETTER):
            plan.append((title, 'rise', t_title, 700, ('lt', 6000)))
            start = t_title + 1500
        else:
            plan.append((title, 'rise', t_title, 900, None))

    # cards own the things that sit on them (largest card wins); quadrant panels stay background
    cards = sorted([e for e in els if e.kind == 'card'], key=lambda c: -c.w * c.h)
    owner = {}
    for e in els:
        if e.kind in ('skip', 'title', 'footer', 'ring', 'photo-bg', 'panel'): continue
        for c in cards:
            if c is not e and c.contains(e) and c.w * c.h > e.w * e.h:
                owner[id(e)] = c; break
    tops = [e for e in els if e.kind not in ('skip', 'title', 'footer', 'ring', 'photo-bg', 'panel') and id(e) not in owner]
    charts = [e for e in tops if e.kind == 'chart']
    overlay = [e for e in tops if any(ch is not e and ch.contains(e, 0) for ch in charts)]
    tops = [e for e in tops if e not in overlay]
    if any(e.kind == 'panel' for e in els):
        labels = [e for e in tops if e.kind == 'text']
        for i, e in enumerate(rows(labels)):
            plan.append((e, 'fade', 350 + i * 50, 800, None))
        tops = [e for e in tops if e not in labels]
        start += 250
    order = rows(tops)
    step = max(90, min(220, 1700 / max(1, len(order) - 1)))
    t_last = start
    for i, e in enumerate(order):
        t = start + i * step
        if e.kind == 'card':
            members = rows([m for m in els if owner.get(id(m)) is e])
            plan.append((e, 'rise', t, 750, None))
            mcharts = [m for m in members if m.kind == 'chart']
            on_chart = [m for m in members if any(ch is not m and ch.contains(m, 0) for ch in mcharts)]
            members = [m for m in members if m not in on_chart]
            mstep = min(90, 650 / max(1, len(members)))
            for j, m in enumerate(members):
                tm = t + 160 + j * mstep
                if m.kind == 'chart':
                    k, d = ('wheel', 1500) if m.chart == 'doughnut' else ('wipe', 1500)
                    plan.append((m, k, tm, d, None))
                    for o in on_chart:
                        if m.contains(o, 0): plan.append((o, 'zoom:0.82', tm + d - 300, 650, None))
                else:
                    k, d = member_kind(m)
                    plan.append((m, k, tm, d, None))
                t_last = max(t_last, tm)
        elif e.kind == 'chart':
            k, d = ('wheel', 1500) if e.chart == 'doughnut' else ('wipe', 1500)
            plan.append((e, k, t, d, None))
            for o in overlay:
                if e.contains(o, 0): plan.append((o, 'zoom:0.82', t + d - 300, 650, None))
        elif e.kind == 'table':
            plan.append((e, 'rise', t, 900, None))
        elif e.kind == 'pic':
            plan.append((e, 'zoom:0.94', t, 1300, None))
        elif e.kind == 'line':
            plan.append((e, line_kind(e), t, 600 if e.h <= 2 * e.w else 1100, None))
        elif e.kind in ('dot', 'shape'):
            plan.append((e, 'zoom:0.6', t, 500, None))
        elif e.text.startswith(BY_WORD):
            plan.append((e, 'fade', t, 500, ('wd', 16000)))
        elif e.maxsz >= 36:
            plan.append((e, 'zoom:0.82', t, 700, None))
        else:
            plan.append((e, 'rise-s', t, 700, None))
        t_last = max(t_last, t)
    foot = next((e for e in els if e.kind == 'footer'), None)
    if foot is not None: plan.append((foot, 'fade', t_last + 450, 900, None))
    # the one key number (terracotta) gets a small pulse once it is in place
    for e, k, d, dur, it in list(plan):
        if e.terra and k != 'pulse':
            plan.append((e, 'pulse', d + dur + 150, 380, None))
    return plan


def process(xml, num, chart_kinds):
    root = etree.fromstring(xml)
    tree = root.find('p:cSld/p:spTree', NS)
    # unique shape ids (pptxgenjs can repeat an id, which would confuse animation targets)
    nid = 2
    for cnv in tree.iter(P + 'cNvPr'):
        if cnv.getparent().getparent() is tree and etree.QName(cnv.getparent()).localname == 'nvGrpSpPr': continue
        cnv.set('id', str(nid)); nid += 1
    els = [El(n, chart_kinds) for n in tree if etree.QName(n).localname in ('sp', 'pic', 'graphicFrame', 'cxnSp')]
    plan = plan_slide(num, els)
    ids = Ids()
    fx, bld, seen = [], [], set()
    for e, kind, delay, dur, it in sorted(plan, key=lambda p: p[2]):
        sid = e.cnv.get('id')
        fx.append(effect(ids, sid, kind, delay, dur, it))
        grp = '1' if kind == 'pulse' else '0'
        if (sid, grp) in seen: continue
        seen.add((sid, grp))
        if e.tag == 'graphicFrame':
            bld.append(f'<p:bldGraphic spid="{sid}" grpId="{grp}"><p:bldAsOne/></p:bldGraphic>')
        elif e.tag == 'sp':
            bld.append(f'<p:bldP spid="{sid}" grpId="{grp}"' + ('' if e.text else ' animBg="1"') + '/>')
    out = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True).decode()
    extra = transition(num) + (timing(''.join(fx), ''.join(bld)) if fx else '')
    out = out.replace('</p:clrMapOvr>', '</p:clrMapOvr>' + extra, 1)
    return out.encode(), len(fx), max((d + du for _, _, d, du, _ in plan), default=0)


def main(src, dst):
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    slides = sorted([n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)], key=lambda n: int(re.findall(r'\d+', n)[0]))
    zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    report = []
    for n in names:
        data = zin.read(n)
        if n in slides:
            num = int(re.findall(r'\d+', n.split('/')[-1])[0])
            rels = zin.read(f'ppt/slides/_rels/slide{num}.xml.rels').decode()
            kinds = {}
            for rid, target in re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]*charts/chart\d+\.xml)"', rels):
                cx = zin.read('ppt/charts/' + target.split('/')[-1]).decode()
                kinds[rid] = 'doughnut' if 'doughnutChart' in cx else 'bar'
            data, nfx, end = process(data, num, kinds)
            report.append((num, nfx, end))
        zout.writestr(zin.getinfo(n), data)
    zout.close()
    for num, nfx, end in report:
        print(f'slide {num:2d}: {nfx:3d} effects, done by {end / 1000:.1f} s')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
