#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""주간보고 생성 — 개요 (JSON) + 지난주 1저자 수정본 (PPTX 틀) → 교수님 보고 덱.

    python3 build_weekly.py --outline outline.json --template last_week.pptx --out this_week.pptx
    python3 build_weekly.py --selftest

틀 (지난주 1저자 수정본) 에서 쓰는 것:
  1 장 = 요약표 (연구주제 · 구분 · 전주 / 금주 · 연구 관련 · 기타)
  2 장 = 주간 업무 수행 (요일 표)
  3 장 = Part 표지 (그대로 둔다)
  4 장 = 내용 장의 제목 · 부제 · 아래 한 줄 (< … >) 모양을 빌린다 (4 장 이후는 지우고 새로 만든다)

내용 장은 참고 양식 (랩 주간보고) 꼴: 'N) 제목' → '(k) 부제' → 짧은 bullet (• · - · →)
→ 아래 (또는 오른쪽) 에 그림 · 표 · 그래프 → 맨 아래 한 줄 = 교수님이 가져갈 한 문장.
그림이 아직 없으면 빈칸 (점선 상자 · '그림 ①' · 무엇을 · 어디서) 을 둔다 — 1저자가 붙여 넣는다.
"""
from __future__ import annotations

import argparse
import copy
import datetime as _dt
import json
import math
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (XL_AXIS_CROSSES, XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION,
                              XL_MARKER_STYLE)
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

FONT = '맑은 고딕'
INK = RGBColor(0x26, 0x26, 0x26)
MUTED = RGBColor(0x6E, 0x6E, 0x6E)
EMPH = RGBColor(0x1F, 0x4E, 0x9A)      # ** 강조 ** = 남색 굵게
TODO = RGBColor(0xC0, 0x00, 0x00)      # [[ 1저자 작성 ]] = 빨강 굵게 (빈칸 표시)
PASS = RGBColor(0x00, 0x70, 0xC0)      # ++ 통과 ++ = 파랑 굵게 (1저자 12-14 최종본 꼴)
WARN = RGBColor(0xC5, 0x5A, 0x11)      # ^^ 주의 · 미달 ^^ = 주황 굵게 (같은 꼴)
HEAD_TONE = {                           # 그림 위 머리 상자 (1저자 12-14 최종본) → (채움, 글자색)
    'blue': (RGBColor(0xEB, 0xF1, 0xF8), RGBColor(0x1F, 0x3A, 0x5F)),
    'orange': (RGBColor(0xFD, 0xF2, 0xEA), WARN),
    'gray': (RGBColor(0xF2, 0xF2, 0xF2), RGBColor(0x59, 0x59, 0x59)),
}
HEAD_H, HEAD_GAP = 0.32, 0.05
CRIT_FILL, CRIT_LINE = 'FCEEE3', 'C55A11'   # 기준 막대 = 연한 채움 + 주황 점선 (같은 꼴)
SLOT_FILL = RGBColor(0xF2, 0xF2, 0xF2)
SLOT_LINE = RGBColor(0x9E, 0x9E, 0x9E)

SLIDE_W, SLIDE_H = 10.833, 7.5
BODY_X, BODY_W = 0.66, 9.55
FIG_BOTTOM = 6.40                      # 아래 한 줄 (< … >, 6.54) 위까지


# ── 글자 ────────────────────────────────────────────────────────────────────
def font(run, size, bold=False, color=INK):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    f.name = FONT
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set('typeface', FONT)


def _force_font(run):
    """틀에서 빌린 글자 모양을 지키되 글꼴만 맑은 고딕으로 (12-08 ⑧)."""
    run.font.name = FONT
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set('typeface', FONT)


_TOKEN = re.compile(r'(\*\*[^*]+\*\*|\[\[[^\]]+\]\]|\+\+[^+]+\+\+|\^\^[^^]+\^\^)')


def rich(p, text, size, color=INK, bold=False):
    """'**강조**' = 남색 굵게 · '[[빈칸]]' = 빨강 굵게 · '++통과++' = 파랑 굵게 · '^^주의^^' = 주황 굵게."""
    for part in _TOKEN.split(text):
        if not part:
            continue
        if part.startswith('**'):
            r = p.add_run(); r.text = part[2:-2]; font(r, size, True, EMPH)
        elif part.startswith('[['):
            r = p.add_run(); r.text = part[2:-2]; font(r, size, True, TODO)
        elif part.startswith('++'):
            r = p.add_run(); r.text = part[2:-2]; font(r, size, True, PASS)
        elif part.startswith('^^'):
            r = p.add_run(); r.text = part[2:-2]; font(r, size, True, WARN)
        else:
            r = p.add_run(); r.text = part; font(r, size, bold, color)


def _bullet(p, kind):
    """kind: h = '1. 제목' 줄 · b = • · s = - · a = → · p = 글만."""
    pPr = p._p.get_or_add_pPr()
    for tag in ('a:buNone', 'a:buChar', 'a:buAutoNum', 'a:buFont'):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    marL, ind, ch = {'h': (0.0, 0.0, None), 'p': (0.0, 0.0, None),
                     'b': (0.22, -0.18, '•'), 's': (0.50, -0.17, '-'),
                     'a': (0.50, -0.22, '→')}[kind]
    pPr.set('marL', str(int(Inches(marL))))
    pPr.set('indent', str(int(Inches(ind))))
    if ch is None:
        etree.SubElement(pPr, qn('a:buNone'))
    else:
        bf = etree.SubElement(pPr, qn('a:buFont')); bf.set('typeface', 'Arial')
        bc = etree.SubElement(pPr, qn('a:buChar')); bc.set('char', ch)


def classify(line):
    for pre, kind in (('• ', 'b'), ('- ', 's'), ('→ ', 'a')):
        if line.startswith(pre):
            return kind, line[len(pre):]
    if re.match(r'^\d+\. ', line):
        return 'h', line
    return 'p', line


def _units(text):
    """한 줄 폭 어림 — 한글 · 전각 1, 그 밖 0.55."""
    t = re.sub(r'\*\*|\[\[|\]\]|\+\+|\^\^', '', text)
    return sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in t)


def est_height(lines, size, width_in):
    per_line = width_in * 72.0 / (size * 1.0)              # 한글 한 자 ≈ size pt
    h = 0.0
    for ln in lines:
        kind, txt = classify(ln)
        w = width_in - (0.5 if kind in 's a' else 0.22 if kind == 'b' else 0)
        n = max(1, math.ceil(_units(txt) / (w * 72.0 / size)))
        h += n * size * 1.22 / 72.0 + (5 if kind in 'h b' else 2) / 72.0
    return h + 0.08


def text_lines(tf, lines, size):
    tf.word_wrap = True
    for m in ('margin_left', 'margin_right'):
        setattr(tf, m, Inches(0.03))
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    first = True
    for ln in lines:
        kind, txt = classify(ln)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_before = Pt(5 if kind in ('h', 'b') else 2)
        _bullet(p, kind)
        rich(p, txt, size, bold=(kind == 'h'))


def textbox(slide, x, y, w, h, lines, size, name=None, align=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    text_lines(tb.text_frame, lines, size)
    if align is not None:
        for p in tb.text_frame.paragraphs:
            p.alignment = align
    return tb


def replace_keep_style(shape, text):
    """틀 모양의 첫 run 모양을 그대로 두고 글만 바꾼다 (여러 줄 = '\\n')."""
    tf = shape.text_frame
    p0 = tf.paragraphs[0]
    r0 = p0.runs[0] if p0.runs else None
    rPr = copy.deepcopy(r0._r.find(qn('a:rPr'))) if r0 is not None and r0._r.find(qn('a:rPr')) is not None else None
    pPr = copy.deepcopy(p0._p.find(qn('a:pPr'))) if p0._p.find(qn('a:pPr')) is not None else None
    txBody = tf._txBody
    for p in txBody.findall(qn('a:p')):
        txBody.remove(p)
    for line in text.split('\n'):
        p = etree.SubElement(txBody, qn('a:p'))
        if pPr is not None:
            p.append(copy.deepcopy(pPr))
        r = etree.SubElement(p, qn('a:r'))
        if rPr is not None:
            r.append(copy.deepcopy(rPr))
        t = etree.SubElement(r, qn('a:t'))
        t.text = line
    for p in tf.paragraphs:
        for r in p.runs:
            _force_font(r)


# ── 그림 · 빈칸 · 그래프 ────────────────────────────────────────────────────
def picture(slide, path, x, y, w, h):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    s = min(w / iw, h / ih)
    pw, ph = iw * s, ih * s
    return slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                                    Inches(pw), Inches(ph))


def slot(slide, x, y, w, h, label, desc, src):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.name = f'SLOT {label}'
    sh.fill.solid(); sh.fill.fore_color.rgb = SLOT_FILL
    sh.line.color.rgb = SLOT_LINE; sh.line.width = Pt(1.25); sh.line.dash_style = MSO_LINE.DASH
    sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    # 넣을 곳 (src) 은 슬라이드에 쓰지 않는다 — 1저자에게 채팅으로 준다 (교수님 화면에 작업 지시가 남지 않게)
    for k, (t, size, bold, col) in enumerate(((label, 15, True, MUTED), (desc, 11.5, False, INK),
                                               ('(그림 넣을 자리)', 9.5, False, MUTED))):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_before = Pt(0 if k == 0 else 4)
        r = p.add_run(); r.text = t; font(r, size, bold, col)
    return sh


def chart(slide, spec, x, y, w, h):
    cd = CategoryChartData()
    cd.categories = spec['cats']
    for ser in spec['series']:                           # [이름, 값, 색] 또는 [이름, 값, 색, {'crit': True}]
        cd.add_series(ser[0], ser[1])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y),
                                Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.size = Pt(10); ch.font.name = FONT
    multi = len(spec['series']) > 1
    ch.has_legend = multi
    if multi:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(9.5)
    plot = ch.plots[0]
    plot.gap_width = 70
    plot.overlap = -5
    for s, ser in zip(plot.series, spec['series']):
        s.format.fill.solid(); s.format.fill.fore_color.rgb = RGBColor.from_string(ser[2])
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = spec.get('fmt', '0.00'); dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(9 if len(spec['series']) < 3 else 8)
    for s, ser in zip(plot.series, spec['series']):      # 기준 막대 = 연한 채움 + 주황 점선 + 주황 값 (1저자 12-14 꼴)
        opt = ser[3] if len(ser) > 3 else {}
        if not opt.get('crit'):
            continue
        line = RGBColor.from_string(opt.get('line', CRIT_LINE))
        s.format.fill.solid(); s.format.fill.fore_color.rgb = RGBColor.from_string(opt.get('fill', CRIT_FILL))
        s.format.line.color.rgb = line; s.format.line.width = Pt(1.25); s.format.line.dash_style = MSO_LINE.DASH
        sdl = s.data_labels
        sdl.font.size = dl.font.size; sdl.font.color.rgb = line
        sdl.number_format = spec.get('fmt', '0.00'); sdl.number_format_is_linked = False
        sdl.position = XL_LABEL_POSITION.OUTSIDE_END; sdl.show_value = True
    va = ch.value_axis
    if 'ymin' in spec:
        va.minimum_scale = spec['ymin']
    if 'ymax' in spec:
        va.maximum_scale = spec['ymax']
    if 'ystep' in spec:
        va.major_unit = spec['ystep']
    va.has_major_gridlines = bool(spec.get('grid', False))     # 기본 = 격자선 없음 (1저자 12-28 세팅)
    if va.has_major_gridlines:
        va.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
    va.tick_labels.number_format = spec.get('axfmt', spec.get('fmt', '0.00'))
    va.tick_labels.number_format_is_linked = False
    va.tick_labels.font.size = Pt(9.5)
    ch.category_axis.tick_labels.font.size = Pt(10)
    if spec.get('ytitle'):
        va.has_title = True
        tf = va.axis_title.text_frame
        tf.text = spec['ytitle']
        for r in tf.paragraphs[0].runs:
            font(r, 10, False, INK)
    _plot_frame(gf)
    return gf


def _plot_frame(gf, color='262626', width_emu=15875):
    """그래프 테두리 = 네 변 (1저자 12-28 · 그 전 11-03 규칙은 왼쪽 · 아래만) — 그림 영역과 두 축에 같은 선 · 바탕은 투명."""
    for ax in (gf.chart.category_axis, gf.chart.value_axis):
        ax.format.line.color.rgb = RGBColor.from_string(color); ax.format.line.width = width_emu
    plot_area = gf.chart._chartSpace.find(qn('c:chart')).find(qn('c:plotArea'))
    for old in plot_area.findall(qn('c:spPr')):
        plot_area.remove(old)
    sp = etree.Element(qn('c:spPr'))
    etree.SubElement(sp, qn('a:noFill'))
    ln = etree.SubElement(sp, qn('a:ln')); ln.set('w', str(width_emu))
    etree.SubElement(etree.SubElement(ln, qn('a:solidFill')), qn('a:srgbClr')).set('val', color)
    ext = plot_area.find(qn('c:extLst'))                 # 차례 = … 축 · dTable · spPr · extLst
    if ext is None:
        plot_area.append(sp)
    else:
        ext.addprevious(sp)


def _plot_layout(gf, box):
    """차트 그림 영역을 비율 (x, y, w, h) 로 고정 — 세로축 제목이 틀 밖으로 잘리지 않게 (11-23 v8)."""
    plot_area = gf.chart._chartSpace.find(qn('c:chart')).find(qn('c:plotArea'))
    old = plot_area.find(qn('c:layout'))
    if old is not None:
        plot_area.remove(old)
    layout = etree.Element(qn('c:layout'))
    ml = etree.SubElement(layout, qn('c:manualLayout'))
    for tag, val in (('c:layoutTarget', 'inner'), ('c:xMode', 'edge'), ('c:yMode', 'edge'),
                     ('c:x', box[0]), ('c:y', box[1]), ('c:w', box[2]), ('c:h', box[3])):
        etree.SubElement(ml, qn(tag)).set('val', str(val))
    plot_area.insert(0, layout)



_DASH = {'solid': MSO_LINE.SOLID, 'dash': MSO_LINE.DASH, 'sysDot': MSO_LINE.ROUND_DOT,
         'sysDash': MSO_LINE.SQUARE_DOT, 'lgDash': MSO_LINE.LONG_DASH}


def _axis(ax, a):
    ax.minimum_scale = a['min']; ax.maximum_scale = a['max']; ax.major_unit = a['step']
    ax.tick_labels.number_format = a.get('fmt', '0.0'); ax.tick_labels.number_format_is_linked = False
    ax.tick_labels.font.size = Pt(9.5)
    ax.has_major_gridlines = bool(a.get('grid', False))
    if a.get('grid'):
        ax.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
    if a.get('title'):
        ax.has_title = True
        tf = ax.axis_title.text_frame
        tf.text = a['title']
        for r in tf.paragraphs[0].runs:
            font(r, 10, False, INK)


def xy_chart(slide, spec, x, y, w, h):
    """실데이터 선 그래프 (11-23 v15) — 덱 안 차트라 1저자가 편집할 수 있다.
    series = [{name, pts [[x, y] …], color, dash, width, marker (크기), line, legend}]
    축 범위 밖 · NaN · inf 점은 멈춘다 (조용히 잘려 보이지 않게).  가로축은 세로축 최솟값 자리에 둔다."""
    xa, ya = spec['x'], spec['y']
    for s in spec['series']:
        if not s.get('pts'):
            raise SystemExit(f'⛔ 선 그래프 "{s["name"]}" 점 없음')
        for px, py in s['pts']:
            if not (math.isfinite(px) and math.isfinite(py)):
                raise SystemExit(f'⛔ 선 그래프 "{s["name"]}" 유한하지 않은 점 ({px}, {py})')
            if not (xa['min'] <= px <= xa['max'] and ya['min'] <= py <= ya['max']):
                raise SystemExit(f'⛔ 선 그래프 "{s["name"]}" 축 범위 밖 점 ({px}, {py})')
    cd = XyChartData()
    for s in spec['series']:
        ser = cd.add_series(s['name'])
        for px, py in s['pts']:
            ser.add_data_point(px, py)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(x), Inches(y),
                                Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.size = Pt(9.5); ch.font.name = FONT
    ch.has_title = False
    for ser, s in zip(ch.plots[0].series, spec['series']):
        col = RGBColor.from_string(s['color'])
        ser.smooth = False
        if s.get('line', True):
            ln = ser.format.line
            ln.color.rgb = col; ln.width = Pt(s.get('width', 2.0))
            ln.dash_style = _DASH[s.get('dash', 'solid')]
        else:
            ser.format.line.fill.background()
        if s.get('marker'):
            ser.marker.style = XL_MARKER_STYLE.CIRCLE; ser.marker.size = int(s['marker'])
            ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col
            ser.marker.format.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    _axis(ch.category_axis, dict(xa, grid=xa.get('grid', False)))     # XY 의 가로축 = 첫 값 축
    _axis(ch.value_axis, dict(ya, grid=ya.get('grid', False)))
    ch.value_axis.crosses = XL_AXIS_CROSSES.MINIMUM                    # 가로축을 세로 최솟값 자리에
    if spec.get('labels'):                                             # 점 위 값 표지 (1저자 12-14 최종본 꼴)
        for ser, s in zip(ch.plots[0].series, spec['series']):         # python-pptx 는 산점도 묶음 표지를 못 써서
            if not s.get('legend', True):                              # 계열마다 c:dLbls 를 xVal 앞에 직접 넣는다
                continue
            dl = etree.fromstring(
                '<c:dLbls xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
                'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                f'<c:numFmt formatCode="{spec["labels"]}" sourceLinked="0"/>'
                '<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
                '<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="900" b="1">'
                f'<a:solidFill><a:srgbClr val="{s["color"]}"/></a:solidFill></a:defRPr></a:pPr>'
                '<a:endParaRPr lang="ko-KR"/></a:p></c:txPr>'
                '<c:dLblPos val="t"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/>'
                '<c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')
            ser._element.find(qn('c:xVal')).addprevious(dl)
    shown = [i for i, s in enumerate(spec['series']) if s.get('legend', True)]
    ch.has_legend = len(shown) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(9.5)
        leg = ch.legend._element
        after = leg.find(qn('c:legendPos'))
        for i, s in enumerate(spec['series']):                         # 도움 선 (최대 · ±기준 짝) 범례 숨김
            if s.get('legend', True):
                continue
            le = etree.Element(qn('c:legendEntry'))
            etree.SubElement(le, qn('c:idx')).set('val', str(i))
            etree.SubElement(le, qn('c:delete')).set('val', '1')
            after.addnext(le); after = le
    if spec.get('plot'):
        _plot_layout(gf, spec['plot'])
    _plot_frame(gf)
    return gf

GRID_STYLE = {                          # 상태 → (채움, 글자색, 테두리, 점선)
    'done': (RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0xFF, 0xFF, 0xFF), None, False),
    'run': (RGBColor(0xF2, 0xB1, 0x34), INK, None, False),
    'wait': (RGBColor(0xF2, 0xF2, 0xF2), MUTED, RGBColor(0xA6, 0xA6, 0xA6), True),
}


def _grid_text(sh, lines, color):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for k, (t, size, bold) in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t; font(r, size, bold, color)


def status_grid(slide, spec, x, y, w, h):
    """진행 칸 그림 — 행 (가정 A) × 열 (가정 B) 묶음마다 칸 n 개 · 칸 = 이름 + 상태 (완료 · 계산 중 · 대기).
    PPT 도형으로 그려 덱 안에서 고칠 수 있다.  상태를 색만으로 보이지 않게 글자도 쓴다."""
    rows, cols, cells, st = spec['rows'], spec['cols'], spec['cells'], spec['status']
    labels = spec.get('labels', {'done': '완료', 'run': '계산 중', 'wait': '대기'})
    if len(st) != len(rows) or any(len(r) != len(cols) for r in st) or \
            any(len(b) != len(cells) for r in st for b in r) or \
            any(s not in GRID_STYLE for r in st for b in r for s in b):
        raise SystemExit('⛔ grid 상태 표 모양이 행 · 열 · 칸 수와 다르다')
    rw = spec.get('row_w', 1.15)                         # 행 머리 폭
    hh = 0.30                                            # 열 머리 높이
    gap, pad = 0.10, 0.05
    bw = (w - rw - gap * len(cols)) / len(cols)
    bh = (h - hh - gap * (len(rows) - 1)) / len(rows)
    cw = (bw - pad * (len(cells) + 1)) / len(cells)
    big = bh >= 0.85                                     # 칸이 크면 글자도 키운다 (글이 짧은 장)
    f_head, f_name, f_state = (11, 10, 11) if big else (10, 9, 9.5)
    if spec.get('corner'):                               # 왼쪽 위 빈 칸 = 칸의 뜻
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(rw), Inches(hh))
        tb.name = 'GRID corner'
        _grid_text(tb, [(spec['corner'], f_name, False)], MUTED)
    for j, c in enumerate(cols):
        bx = x + rw + gap + j * (bw + gap)
        tb = slide.shapes.add_textbox(Inches(bx), Inches(y), Inches(bw), Inches(hh))
        tb.name = f'GRID col {j}'
        _grid_text(tb, [(c, f_head, True)], INK)
    for i, r in enumerate(rows):
        by = y + hh + i * (bh + gap)
        tb = slide.shapes.add_textbox(Inches(x), Inches(by), Inches(rw), Inches(bh))
        tb.name = f'GRID row {i}'
        _grid_text(tb, [(t, f_head, True) for t in r.split('\n')], INK)
        for j in range(len(cols)):
            bx = x + rw + gap + j * (bw + gap)
            box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(by), Inches(bw), Inches(bh))
            box.name = f'GRID block {i}{j}'
            box.fill.background(); box.shadow.inherit = False
            box.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9); box.line.width = Pt(0.75)
            for k, name in enumerate(cells):
                s = st[i][j][k]
                fill, ink, line, dash = GRID_STYLE[s]
                cell = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx + pad + k * (cw + pad)),
                                              Inches(by + pad), Inches(cw), Inches(bh - 2 * pad))
                cell.name = f'GRID cell {i}{j}{k}'
                cell.shadow.inherit = False
                cell.fill.solid(); cell.fill.fore_color.rgb = fill
                if line is None:
                    cell.line.fill.background()
                else:
                    cell.line.color.rgb = line; cell.line.width = Pt(0.75)
                    if dash:
                        cell.line.dash_style = MSO_LINE.DASH
                val = spec.get('values', {}).get(f'{i}{j}{k}')    # 끝난 칸의 값 (1저자가 준 중간 값)
                second = val if (s == 'done' and val) else labels[s]
                _grid_text(cell, [(name, f_name, False), (second, f_state + (1 if val else 0), s != 'wait')], ink)


def _cell_border(cell, color='BFBFBF', width_emu=9525):
    """표 칸 네 변에 가는 회색 선 — tcPr 의 lnL · lnR · lnT · lnB (채움보다 앞 · 스키마 순서)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for k, tag in enumerate(('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB')):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = etree.Element(qn(tag)); ln.set('w', str(width_emu)); ln.set('cap', 'flat'); ln.set('cmpd', 'sng')
        sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr')).set('val', color)
        etree.SubElement(ln, qn('a:prstDash')).set('val', 'solid')
        tcPr.insert(k, ln)


def table_fig(slide, spec, x, y, w, h):
    """덱 안 표 (편집 가능) — cols = 머리 칸 · rows = [[칸 …] …] · widths = 칸 폭 비율 · size = 글자 (기본 10.5).
    머리 행 = 연한 파랑 · 남색 굵게 (1저자 12-14 머리 상자 색) · 첫 칸 굵게 · 강조 표지 (** ++ ^^ [[ ]]) 그대로."""
    cols, rows = spec['cols'], spec['rows']
    if not rows or any(len(r) != len(cols) for r in rows):
        raise SystemExit(f'⛔ 표 행의 칸 수가 머리 ({len(cols)} 칸) 와 다름')
    size = spec.get('size', 10.5)
    n_r, n_c = len(rows) + 1, len(cols)
    gf = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(w), Inches(h))
    gf.name = 'TABLE fig'
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    tblPr.set('firstRow', '1'); tblPr.set('bandRow', '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is None:
        sid = etree.SubElement(tblPr, qn('a:tableStyleId'))
    sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'      # No Style, No Grid — 선 · 채움은 칸마다 직접
    ws = spec.get('widths', [1.0] * n_c)
    tot = float(sum(ws))
    for j, wr in enumerate(ws):
        tbl.columns[j].width = Inches(w * wr / tot)
    hh = spec.get('head_h', 0.34)
    tbl.rows[0].height = Inches(hh)
    for i in range(1, n_r):
        tbl.rows[i].height = Inches(max(0.3, (h - hh) / (n_r - 1)))
    for i in range(n_r):
        for j in range(n_c):
            cell = tbl.cell(i, j)
            _cell_border(cell)
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEAD_TONE['blue'][0] if i == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            if i == 0:
                p.alignment = PP_ALIGN.CENTER
                rich(p, cols[j], size, color=HEAD_TONE['blue'][1], bold=True)
            else:
                p.alignment = PP_ALIGN.CENTER if spec.get('center') else PP_ALIGN.LEFT
                rich(p, rows[i - 1][j], size, bold=(j == 0))
    return gf


def head_box(slide, text, tone, x, y, w, idx):
    """그림 위 머리 상자 (1저자 12-14 최종본 꼴) — 둥근 네모 · 연한 채움 · 11 pt 굵게 · 가운데.
    무엇을 물었고 답이 무엇인지 한 줄 (예: '① 조건 바꿔도 결과 같은가? — 3/3 통과')."""
    if tone not in HEAD_TONE:
        raise SystemExit(f'⛔ 머리 상자 톤 "{tone}" 모름 ({", ".join(HEAD_TONE)})')
    fill, ink = HEAD_TONE[tone]
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(HEAD_H))
    sh.name = f'HEAD {idx}'
    sh.adjustments[0] = 0.18
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background(); sh.shadow.inherit = False
    st = sh._element.find(qn('p:style'))                 # 테마 효과 참조 (그림자) 를 아예 뗀다 — 1저자 꼴 = 스타일 없는 글상자
    if st is not None:                                   # (LibreOffice 는 빈 effectLst 가 있어도 effectRef 그림자를 그린다)
        sh._element.remove(st)
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text; font(r, 11, True, ink)
    return sh


def figure_row(slide, figs, x0, y0, width, y1, gap=0.25):
    """그림 칸을 한 줄로 — 칸 폭은 'w' (상대값) 비율.
    'head' (+ 'tone') 가 있으면 그림 위에 머리 상자 — 한 칸이라도 있으면 모든 칸이 같은 높이에서 시작한다."""
    ws = [f.get('w', 1.0) for f in figs]
    tot = sum(ws)
    avail = width - gap * (len(figs) - 1)
    x = x0
    if any(f.get('head') for f in figs):
        hx = x0
        for i, (f, wr) in enumerate(zip(figs, ws)):
            fw = avail * wr / tot
            if f.get('head'):
                head_box(slide, f['head'], f.get('tone', 'blue'), hx, y0, fw, i)
            hx += fw + gap
        y0 += HEAD_H + HEAD_GAP
    for f, wr in zip(figs, ws):
        fw = avail * wr / tot
        cap_h = 0.30 if f.get('cap') else 0.0
        fh = max(0.6, y1 - y0 - cap_h)
        if 'img' in f:
            picture(slide, f['img'], x, y0, fw, fh)
        elif 'slot' in f:
            slot(slide, x, y0, fw, fh, f['slot'], f.get('desc', ''), f.get('src', ''))
        elif 'chart' in f:
            gf = chart(slide, f['chart'], x, y0, fw, fh)
            if f['chart'].get('plot'):
                _plot_layout(gf, f['chart']['plot'])
        elif 'grid' in f:
            status_grid(slide, f['grid'], x, y0, fw, fh)
        elif 'table' in f:
            table_fig(slide, f['table'], x, y0, fw, fh)
        elif 'xy' in f:
            xy_chart(slide, f['xy'], x, y0, fw, fh)
        if f.get('cap'):
            textbox(slide, x, y0 + fh + 0.02, fw, 0.28, [f['cap']], 10.5, align=PP_ALIGN.CENTER)
        x += fw + gap


# ── 장 만들기 ───────────────────────────────────────────────────────────────
def _find(slide, prefix):
    for sh in slide.shapes:
        if sh.name.startswith(prefix):
            return sh
    raise KeyError(prefix)


def content_slide(prs, tpl, spec):
    s = prs.slides.add_slide(tpl.slide_layout)
    for ph in list(s.placeholders):                      # 틀 배치의 빈 자리 표시는 쓰지 않는다
        ph._element.getparent().remove(ph._element)
    tree = s.shapes._spTree
    for name in ('Google Shape;202', 'Google Shape;201', 'TextBox 207'):
        el = copy.deepcopy(_find(tpl, name)._element)
        tree.append(el)
    replace_keep_style(_find(s, 'Google Shape;202'), spec['title'])
    replace_keep_style(_find(s, 'Google Shape;201'), spec.get('sub', ''))
    cap = _find(s, 'TextBox 207')
    if spec.get('caption'):
        replace_keep_style(cap, '< ' + spec['caption'] + ' >')
    else:
        cap._element.getparent().remove(cap._element)
    size = spec.get('size', 14)
    figs = spec.get('figs', [])
    pos = spec.get('fig_pos', 'bottom')
    y_body = 1.55
    if pos == 'right' and figs:
        tw = spec.get('text_w', 5.9)
        h = est_height(spec['bullets'], size, tw)
        textbox(s, BODY_X, y_body, tw, h, spec['bullets'], size, name='Body')
        fx = BODY_X + tw + 0.25
        figure_row(s, figs, fx, y_body + 0.05, BODY_X + BODY_W - fx, FIG_BOTTOM)
    else:
        h = est_height(spec['bullets'], size, BODY_W)
        textbox(s, BODY_X, y_body, BODY_W, h, spec['bullets'], size, name='Body')
        if figs:
            y0 = y_body + h + spec.get('fig_gap', 0.12)
            if FIG_BOTTOM - y0 < 1.6:
                raise SystemExit(f'⛔ "{spec["title"]}" 글이 길어 그림 칸이 {FIG_BOTTOM - y0:.2f} in — '
                                 'bullet 을 줄이거나 fig_pos=right')
            y1 = FIG_BOTTOM
            mh = spec.get('fig_max_h')                   # 글이 짧은 장: 그림 줄을 남는 칸의 세로 가운데에 둔다
            if mh and FIG_BOTTOM - y0 > mh:
                y0 += (FIG_BOTTOM - y0 - mh) / 2
                y1 = y0 + mh
            figure_row(s, figs, BODY_X, y0, BODY_W, y1)
    notes = spec.get('notes')
    if notes:                                            # 장마다 대본 (11-30 피드백) = 발표자 노트
        s.notes_slide.notes_text_frame.text = '\n'.join(notes) if isinstance(notes, list) else str(notes)
    return s


def fill_cell(cell, lines, size):
    tf = cell.text_frame
    p0 = tf.paragraphs[0]
    pPr = copy.deepcopy(p0._p.find(qn('a:pPr'))) if p0._p.find(qn('a:pPr')) is not None else None
    txBody = tf._txBody
    for p in txBody.findall(qn('a:p')):
        txBody.remove(p)
    for ln in lines:
        p = etree.SubElement(txBody, qn('a:p'))
        if pPr is not None:
            p.append(copy.deepcopy(pPr))
    for p, ln in zip(tf.paragraphs, lines):
        _bullet(p, 'p')                                   # 틀 칸의 자동 번호 · 글머리 끄기 (번호는 글로 쓴다)
        bold = ln.startswith('## ')
        rich(p, ln[3:] if bold else ln, size, bold=bold)


def summary_slide(slide, o):
    t = [sh for sh in slide.shapes if sh.has_table][0].table
    replace_keep_style_cell(t.cell(0, 0), o['topic'])
    replace_keep_style_cell(t.cell(1, 1), f'전주 수행 업무 ({o["prev_period"]})')
    replace_keep_style_cell(t.cell(1, 2), f'금주 수행 업무 ({o["next_period"]})')
    sz = o.get('summary_size', 10)
    fill_cell(t.cell(2, 1), o['summary']['prev'], sz)
    fill_cell(t.cell(2, 2), o['summary']['next'], sz)
    fill_cell(t.cell(3, 1), o['summary']['etc_prev'], sz)
    fill_cell(t.cell(3, 2), o['summary']['etc_next'], sz)


def replace_keep_style_cell(cell, text):
    tf = cell.text_frame
    p0 = tf.paragraphs[0]
    runs = p0.runs
    if runs:
        runs[0].text = text
        _force_font(runs[0])
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        for p in tf.paragraphs[1:]:
            p._p.getparent().remove(p._p)
    else:
        rich(p0, text, 11)


def daily_slide(slide, o):
    t = [sh for sh in slide.shapes if sh.has_table][0].table
    for row in t.rows:                                    # 틀에서 합친 칸 (예: 토 · 일) 은 풀어서 하루씩 쓴다
        for c in row.cells:
            if c.is_merge_origin:
                c.split()
    sz = o.get('daily_size', 11)
    for i, (day, work, note) in enumerate(o['daily'], start=1):
        replace_keep_style_cell(t.cell(i, 0), day)
        c = t.cell(i, 1)
        fill_cell(c, [work], sz)
        if note:
            fill_cell(t.cell(i, 2), [note], sz)


def delete_slide(prs, idx):
    lst = prs.slides._sldIdLst
    sid = lst[idx]
    prs.part.drop_rel(sid.rId)
    lst.remove(sid)


TPL_NAMES = ('Google Shape;202', 'Google Shape;201', 'TextBox 207')    # 제목 · 부제 · 아래 한 줄
_PERIOD = re.compile(r'^(\d{4})\.(\d{1,2})\.(\d{1,2})~(\d{4})\.(\d{1,2})\.(\d{1,2})$')
_DAYS = '월화수목금토일'
STATUS_WORDS = ('완료', '진행 중', '보류')
_DEADLINE = re.compile(r'\(~\d{1,2}\.\d{1,2}\)')
_ITEM = re.compile(r'^\s*\(\d+\)')
_OUTNAME = re.compile(r'^(\d{4})\.(\d{2})\.(\d{2})_주간보고_[^/\\]+\.pptx$')


def pick_template_slide(prs):
    """4 장 이후에서 제목 · 부제 · 아래 한 줄 모양을 다 가진 첫 장 (1저자가 어느 장의 한 줄을 지웠어도 쓸 수 있게)."""
    for i, s in enumerate(prs.slides):
        if i < 3:
            continue
        names = [sh.name for sh in s.shapes]
        if all(any(n.startswith(p) for n in names) for p in TPL_NAMES):
            return s
    raise SystemExit('⛔ 틀의 4 장 이후에 제목 · 부제 · 아래 한 줄 모양을 다 가진 장이 없음')


def _period(text, what):
    m = _PERIOD.match(text or '')
    if not m:
        raise SystemExit(f'⛔ {what} 기간 꼴이 아님: "{text}" (예 2026.12.7~2026.12.13)')
    y1, m1, d1, y2, m2, d2 = map(int, m.groups())
    try:
        return _dt.date(y1, m1, d1), _dt.date(y2, m2, d2)
    except ValueError as e:
        raise SystemExit(f'⛔ {what} 날짜가 없음: "{text}" ({e})')


def validate_outline(o):
    """12-08 꼴 (lab_style_patterns §5 ① ② ⑤) + 11-30 대본 — 어긋나면 만들기를 멈춘다."""
    pa, pb = _period(o.get('prev_period'), '전주')
    na, nb = _period(o.get('next_period'), '금주')
    if (pb - pa).days != 6 or (nb - na).days != 6:
        raise SystemExit(f'⛔ 기간은 7 일이어야 함 (전주 {(pb - pa).days + 1} 일 · 금주 {(nb - na).days + 1} 일)')
    if pa.weekday() != 0:
        raise SystemExit(f'⛔ 전주가 월요일에 시작하지 않음 ({pa})')
    if na != pb + _dt.timedelta(days=1):
        raise SystemExit(f'⛔ 금주가 전주 다음 날에 이어지지 않음 (전주 끝 {pb} · 금주 첫날 {na})')
    daily = o.get('daily', [])
    if len(daily) != 7:
        raise SystemExit(f'⛔ 요일 표는 7 줄이어야 함 ({len(daily)} 줄)')
    for i, row in enumerate(daily):
        day = pa + _dt.timedelta(days=i)
        want = f'{_DAYS[i]}({day.month}/{day.day})'
        if row[0].replace(' ', '') != want:
            raise SystemExit(f'⛔ 요일 표 {i + 1} 줄 날짜 "{row[0]}" ≠ 전주 "{want}"')
    for ln in o['summary']['prev']:
        if _ITEM.match(ln) and '[[' not in ln and not any(w in ln for w in STATUS_WORDS):
            raise SystemExit(f'⛔ 전주 항목에 완료 · 진행 중 · 보류가 없음 (①): "{ln.strip()}"')
    for ln in o['summary']['next']:
        if _ITEM.match(ln) and '[[' not in ln and not _DEADLINE.search(ln):
            raise SystemExit(f'⛔ 금주 항목에 마감 (~MM.DD) 이 없음 (①): "{ln.strip()}"')
    for spec in o['slides']:
        if '기타 사항' in spec.get('title', ''):
            continue
        if not spec.get('caption'):
            raise SystemExit(f'⛔ "{spec.get("title")} {spec.get("sub", "")}" 에 아래 한 줄이 없음 (②)')
        if not spec.get('notes'):
            raise SystemExit(f'⛔ "{spec.get("title")} {spec.get("sub", "")}" 에 대본 (노트) 이 없음 (11-30)')


def check_out_name(path, next_period):
    """⑦ 파일 이름 = 'YYYY.MM.DD_주간보고_이름.pptx' · 날짜 = 금주 첫날 (월요일 업로드)."""
    m = _OUTNAME.match(os.path.basename(path))
    if not m:
        raise SystemExit(f'⛔ 파일 이름 꼴이 아님: "{os.path.basename(path)}" (예 2026.12.14_주간보고_안용훈.pptx)')
    na, _ = _period(next_period, '금주')
    if (int(m.group(1)), int(m.group(2)), int(m.group(3))) != (na.year, na.month, na.day):
        raise SystemExit(f'⛔ 파일 이름 날짜가 금주 첫날 ({na}) 과 다름')


def build(outline, template, out):
    o = json.load(open(outline, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(outline))
    validate_outline(o)
    prs = Presentation(template)
    tpl = pick_template_slide(prs)
    summary_slide(prs.slides[0], o)
    daily_slide(prs.slides[1], o)
    if o.get('part_title'):
        replace_keep_style(_find(prs.slides[2], 'Google Shape;142'), o['part_title'])
    for spec in o['slides']:
        for f in spec.get('figs', []):
            if 'img' in f and not os.path.isabs(f['img']):
                f['img'] = os.path.join(base, f['img'])
        content_slide(prs, tpl, spec)
    n_tpl = len(prs.slides) - len(o['slides'])
    for idx in range(n_tpl - 1, 2, -1):                  # 틀의 4 장 이후 (지난주 내용) 지우기
        delete_slide(prs, idx)
    prs.save(out)
    return out


# ── 시험 ────────────────────────────────────────────────────────────────────
def _selftest():
    ok = 0
    assert classify('• 가')[0] == 'b'; ok += 1
    assert classify('- 가')[0] == 's'; ok += 1
    assert classify('→ 가')[0] == 'a'; ok += 1
    assert classify('1. 피드백')[0] == 'h'; ok += 1
    assert classify('그냥')[0] == 'p'; ok += 1
    assert abs(_units('가나') - 2.0) < 1e-9 and abs(_units('ab') - 1.1) < 1e-9; ok += 1
    assert est_height(['• ' + '가' * 200], 14, 9.5) > est_height(['• 가'], 14, 9.5); ok += 1
    assert _TOKEN.split('a **b** c [[d]]') == ['a ', '**b**', ' c ', '[[d]]', '']; ok += 1
    # 진행 칸 그림 (11-23 v8) — 칸 수 = 행 × 열 × 칸 · 상태 글자 · 모양이 다르면 멈춤
    prs = Presentation()
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    g = dict(rows=['A', 'B'], cols=['C', 'D'], cells=['낮은 끝', '보정값', '높은 끝'], corner='칸',
             status=[[['done', 'done', 'run'], ['wait'] * 3], [['done', 'wait', 'done'], ['wait', 'run', 'wait']]])
    status_grid(sl, g, 0.5, 0.5, 5.2, 1.7)
    cells = [s for s in sl.shapes if s.name.startswith('GRID cell')]
    texts = [s.text_frame.text for s in cells]
    assert len(cells) == 12 and sum('완료' in t for t in texts) == 4 \
        and sum('계산 중' in t for t in texts) == 2 and sum('대기' in t for t in texts) == 6; ok += 1
    try:
        status_grid(sl, dict(g, status=[[['done'] * 3]]), 0.5, 0.5, 5.2, 1.7)
        raise AssertionError('모양이 다른 상태 표를 받았다')
    except SystemExit:
        ok += 1
    cd = CategoryChartData(); cd.categories = ['a', 'b']; cd.add_series('s', (1, 2))
    gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(3), Inches(4), Inches(2), cd)
    _plot_layout(gf, (0.14, 0.17, 0.83, 0.68))
    pa = gf.chart._chartSpace.find(qn('c:chart')).find(qn('c:plotArea'))
    assert pa[0].tag == qn('c:layout') and pa[0].find(qn('c:manualLayout')).find(qn('c:x')).get('val') == '0.14' \
        and len(pa.findall(qn('c:layout'))) == 1; ok += 1
    # 선 그래프 (11-23 v15) — 실데이터 곡선 · 범례 숨김 · 범위 밖 점 = 멈춤 · 가로축 = 세로 최솟값 자리
    xs = dict(series=[dict(name='8 칸', pts=[[0, 0], [1.0, 0.5], [1.2, 1.2]], color='1F3A5F'),
                      dict(name='16 칸', pts=[[0, 0], [1.4, 1.1]], color='C55A11', dash='dash'),
                      dict(name='최대 차이', pts=[[1.2, 0.6], [1.2, 1.2]], color='262626', dash='sysDot',
                           width=1.0, legend=False),
                      dict(name='점', pts=[[1.2, 1.2]], color='262626', marker=7, line=False, legend=False)],
              x=dict(min=0, max=1.6, step=0.4, fmt='0.0', title='판 변위'),
              y=dict(min=-0.25, max=1.25, step=0.25, fmt='0.00', title='압력'), plot=[0.15, 0.2, 0.8, 0.6])
    gx = xy_chart(sl, xs, 1, 5, 4, 2.5)
    cs = gx.chart._chartSpace
    sers = cs.findall('.//' + qn('c:ser'))
    hid = [le.find(qn('c:idx')).get('val') for le in cs.findall('.//' + qn('c:legendEntry'))
           if le.find(qn('c:delete')) is not None and le.find(qn('c:delete')).get('val') == '1']
    assert len(sers) == 4 and hid == ['2', '3'] \
        and sers[1].find('.//' + qn('a:prstDash')).get('val') == 'dash' \
        and sers[3].find(qn('c:marker')).find(qn('c:symbol')).get('val') == 'circle' \
        and cs.findall('.//' + qn('c:valAx'))[0].find(qn('c:crosses')).get('val') == 'min'; ok += 1
    try:
        xy_chart(sl, dict(xs, series=[dict(name='밖', pts=[[0, 0], [2.0, 0.5]], color='1F3A5F')]), 1, 5, 4, 2.5)
        raise AssertionError('축 범위 밖 점을 받았다')
    except SystemExit:
        ok += 1
    try:
        xy_chart(sl, dict(xs, series=[dict(name='nan', pts=[[0, 0], [0.5, float('nan')]], color='1F3A5F')]),
                 1, 5, 4, 2.5)
        raise AssertionError('NaN 점을 받았다')
    except SystemExit:
        ok += 1
    n12, m12 = _selftest_1214()
    ok += n12
    n21, m21 = _selftest_1221()
    ok += n21
    n28, m28 = _selftest_1228()
    ok += n28
    print(f'selftest {ok}/{14 + m12 + m21 + m28} ✓')
    return 0


def _selftest_1228():
    """그래프 테두리 = 네 변 (1저자 12-28) — 막대와 선 그래프의 그림 영역에 같은 선이 네 변으로."""
    prs = Presentation()
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    ok = 0
    bar = chart(sl, dict(cats=['a', 'b'], series=[['s', (1, 2), '1F3A5F']]), 0.5, 0.5, 4, 2.5)
    xy = xy_chart(sl, dict(series=[dict(name='s', pts=[[0, 0], [1, 1]], color='1F3A5F')],
                           x=dict(min=0, max=1, step=0.5), y=dict(min=0, max=1, step=0.5),
                           plot=[0.15, 0.2, 0.8, 0.6]), 0.5, 3.5, 4, 2.5)
    for gf in (bar, xy):
        pa = gf.chart._chartSpace.find(qn('c:chart')).find(qn('c:plotArea'))
        tags = [k.tag for k in pa]
        sp = pa.findall(qn('c:spPr'))
        assert len(sp) == 1, '그림 영역의 틀은 하나'; ok += 1
        ln = sp[0].find(qn('a:ln'))
        assert ln is not None and ln.find(qn('a:noFill')) is None and int(ln.get('w')) == 15875 \
            and ln.find(qn('a:solidFill')).find(qn('a:srgbClr')).get('val') == '262626', '틀 선 1.25 pt'; ok += 1
        assert sp[0].find(qn('a:noFill')) is not None, '그림 영역의 바탕은 투명'; ok += 1
        assert tags.index(qn('c:spPr')) > max(i for i, k in enumerate(tags) if k in (qn('c:valAx'), qn('c:catAx'))), \
            '틀은 축 뒤에 온다 (차트 스키마의 차례)'; ok += 1
        axes = [k for k in pa if k.tag in (qn('c:valAx'), qn('c:catAx'))]
        lines = [(x.find(qn('c:spPr')).find(qn('a:ln')).get('w'),
                  x.find(qn('c:spPr')).find(qn('a:ln')).find(qn('a:solidFill')).find(qn('a:srgbClr')).get('val')) for x in axes]
        assert lines == [('15875', '262626')] * 2, '축선도 틀과 같은 선 — 아니면 왼쪽과 아래가 회색으로 덮인다'; ok += 1
        assert not [x for x in axes if x.find(qn('c:majorGridlines')) is not None], '격자선 없음 (12-28 세팅)'; ok += 1
    grid = chart(sl, dict(cats=['a'], series=[['s', (1,), '1F3A5F']], grid=True), 5, 0.5, 4, 2.5)
    assert grid.chart.value_axis.has_major_gridlines, '격자선이 필요한 그림은 grid 로 켠다'; ok += 1
    return ok, 13


def _selftest_1221():
    """12-21 보고 — 1저자 12-14 최종본에서 배운 꼴 (시험 먼저):
    색 강조 둘 (통과 파랑 ++ · 주의 주황 ^^) · 그림 위 머리 상자 (head · tone) · 기준 막대 = 주황 점선 · 선 그래프 값 표지."""
    ok, total = 0, 0
    total += 1
    assert _TOKEN.split('a ++b++ c ^^d^^ e **f**') == ['a ', '++b++', ' c ', '^^d^^', ' e ', '**f**', ''], \
        _TOKEN.split('a ++b++ c ^^d^^ e **f**'); ok += 1
    total += 1
    assert abs(_units('++가++^^나^^') - 2.0) < 1e-9; ok += 1
    prs = Presentation()
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    tb = sl.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    rich(tb.text_frame.paragraphs[0], '**라벨:** 값 ++4.8%++ · ^^11.7%^^', 13)
    runs = {r.text: r for r in tb.text_frame.paragraphs[0].runs}
    total += 1
    assert runs['4.8%'].font.bold and runs['4.8%'].font.color.rgb == PASS \
        and runs['11.7%'].font.bold and runs['11.7%'].font.color.rgb == WARN \
        and runs['라벨:'].font.color.rgb == EMPH, {k: str(v.font.color.rgb) for k, v in runs.items()}; ok += 1
    # 그림 위 머리 상자 — 둥근 네모 · 톤별 채움 · 글자색 · 머리 없는 칸도 같은 높이에서 시작
    figs = [dict(chart=dict(cats=['가', '나'], series=[['값', [1, 2], '1F3A5F'],
                                                    ['기준', [1.5, 1.5], 'FCEEE3', {'crit': True}]],
                            ymin=0, ymax=3, ystep=1, fmt='0.0'),
                 head='① 묻는 말 — 통과', tone='blue', cap='읽는 법'),
            dict(xy=dict(series=[dict(name='배치 1', pts=[[6, 8.5], [8, 6.3]], color='1F3A5F', marker=8)],
                         x=dict(min=4, max=10, step=2, fmt='0'), y=dict(min=4, max=10, step=2, fmt='0'),
                         labels='0.00'),
                 head='② 묻는 말 — 미달', tone='orange'),
            dict(slot='그림 ③', desc='없음')]
    figure_row(sl, figs, 0.66, 3.0, 9.5, 6.4)
    heads = [s for s in sl.shapes if s.name.startswith('HEAD ')]
    total += 1
    assert [h.text_frame.text for h in heads] == ['① 묻는 말 — 통과', '② 묻는 말 — 미달'], [h.text_frame.text for h in heads]; ok += 1
    total += 1
    fills = [h.fill.fore_color.rgb for h in heads]
    inks = [h.text_frame.paragraphs[0].runs[0].font.color.rgb for h in heads]
    geo = [h._element.spPr.find(qn('a:prstGeom')).get('prst') for h in heads]
    assert fills == [HEAD_TONE['blue'][0], HEAD_TONE['orange'][0]] \
        and inks == [HEAD_TONE['blue'][1], HEAD_TONE['orange'][1]] and geo == ['roundRect', 'roundRect'] \
        and all(h._element.find(qn('p:style')) is None for h in heads), (fills, inks, geo); ok += 1
    total += 1
    tops = sorted({round(s.top / 914400, 3) for s in sl.shapes if s.has_chart or s.name.startswith('SLOT')})
    assert tops == [round(3.0 + HEAD_H + HEAD_GAP, 3)], tops; ok += 1
    # 기준 막대 = 연한 채움 + 주황 점선 + 주황 값 표지
    bar = [s for s in sl.shapes if s.has_chart and s.chart.chart_type == XL_CHART_TYPE.COLUMN_CLUSTERED][0]
    sers = bar.chart._chartSpace.findall('.//' + qn('c:ser'))
    crit = sers[1]
    total += 1
    ln = crit.find(qn('c:spPr')).find(qn('a:ln'))
    assert ln is not None and ln.find(qn('a:prstDash')).get('val') == 'dash' \
        and ln.find('.//' + qn('a:srgbClr')).get('val') == 'C55A11' \
        and crit.find(qn('c:spPr')).find(qn('a:solidFill')).find(qn('a:srgbClr')).get('val') == 'FCEEE3' \
        and crit.find(qn('c:dLbls')).find('.//' + qn('a:srgbClr')).get('val') == 'C55A11' \
        and sers[0].find(qn('c:spPr')).find(qn('a:ln')) is None; ok += 1
    # 선 그래프 값 표지 (labels = 숫자 꼴) — 계열마다 c:dLbls (xVal 앞 · 스키마 순서)
    xy = [s for s in sl.shapes if s.has_chart and s.chart.chart_type != XL_CHART_TYPE.COLUMN_CLUSTERED][0]
    xser = xy.chart._chartSpace.find('.//' + qn('c:scatterChart')).findall(qn('c:ser'))
    total += 1
    dls = [x.find(qn('c:dLbls')) for x in xser]
    assert len(xser) == 1 and all(d is not None for d in dls) \
        and dls[0].find(qn('c:numFmt')).get('formatCode') == '0.00' \
        and dls[0].find(qn('c:showVal')).get('val') == '1' \
        and dls[0].getnext().tag == qn('c:xVal'); ok += 1
    # 모르는 톤 = 멈춤 (조용히 기본색으로 그리지 않게)
    total += 1
    try:
        figure_row(sl, [dict(slot='x', desc='y', head='머리', tone='green')], 0.66, 3.0, 9.5, 6.4)
        raise AssertionError('모르는 톤을 받았다')
    except SystemExit:
        ok += 1
    # 표 그림 — 머리 행 = 연한 파랑 채움 · 남색 굵게 · 칸마다 회색 가는 테두리 · 강조 표지 · 칸 수가 다르면 멈춤
    sl2 = prs.slides.add_slide(prs.slide_layouts[6])
    figure_row(sl2, [dict(table=dict(cols=['넘길 것', '지금'], rows=[['① 강도', '++84–190 MPa++'], ['② 응력', '없음']],
                                     widths=[1, 2]), head='표 머리', tone='gray')], 0.66, 3.0, 9.5, 6.4)
    tabs = [s for s in sl2.shapes if s.has_table]
    total += 1
    t = tabs[0].table if tabs else None
    assert t is not None and len(t.rows) == 3 and len(t.columns) == 2 \
        and t.cell(0, 0).fill.fore_color.rgb == HEAD_TONE['blue'][0] \
        and t.cell(0, 0).text_frame.paragraphs[0].runs[0].font.color.rgb == HEAD_TONE['blue'][1] \
        and t.cell(1, 1).text_frame.paragraphs[0].runs[0].font.color.rgb == PASS \
        and all(t.cell(i, j)._tc.tcPr.find(qn(b)) is not None
                for i in range(3) for j in range(2) for b in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB')) \
        and abs(t.columns[1].width / t.columns[0].width - 2.0) < 0.01; ok += 1
    total += 1
    try:
        figure_row(sl2, [dict(table=dict(cols=['a', 'b'], rows=[['c']]))], 0.66, 3.0, 9.5, 6.4)
        raise AssertionError('칸 수가 다른 표를 받았다')
    except SystemExit:
        ok += 1
    return ok, total


def _good_outline_1214():
    return dict(
        topic='연구주제: 전고체 전지 Multiscale simulation',
        prev_period='2026.12.7~2026.12.13', next_period='2026.12.14~2026.12.20',
        summary=dict(prev=['## 1) 과제', '   (1) 계산 가 — 완료 (12/9)', '   (2) 계산 나 — 진행 중', '   (3) 계산 다 — 보류',
                           '## 2) DFT', '   (1) [[1저자 작성]]'],
                     next=['## 1) 과제', '   (1) 계산 가 정리 (~12.16)', '   (2) [[1저자 작성]]'],
                     etc_prev=['문헌 정리'], etc_next=['문헌 정리']),
        daily=[[f'{d} ({12}/{7 + i})', '일', ''] for i, d in enumerate('월화수목금토일')],
        slides=[dict(title='2) 가', sub='(1) 나', bullets=['• 다'], caption='한 줄', notes='대본'),
                dict(title='3) 기타 사항', sub='(1) 금주 계획', bullets=['• 라'])])


def _selftest_1214():
    """12-14 보고 (12-08 꼴 ① ② ⑤ ⑦ ⑧ + 11-30 대본 · 틀 장 고르기) — 시험 먼저."""
    ok, total = 0, 0
    import copy as _copy

    def must_stop(fn, why):
        nonlocal ok, total
        total += 1
        try:
            fn()
        except SystemExit:
            ok += 1
            return
        raise AssertionError('멈추지 않았다: ' + why)

    good = _good_outline_1214()
    total += 1; validate_outline(good); ok += 1                        # 맞는 개요는 지난다

    def bad(mut):
        o = _copy.deepcopy(good); mut(o); return lambda: validate_outline(o)
    must_stop(bad(lambda o: o.update(prev_period='2026.12.7~2026.12.12')), '전주가 7 일이 아님')
    must_stop(bad(lambda o: o.update(prev_period='2026.12.8~2026.12.14', next_period='2026.12.15~2026.12.21')),
              '월요일 시작이 아님')
    must_stop(bad(lambda o: o.update(next_period='2026.12.15~2026.12.21')), '금주가 전주 다음 날에 이어지지 않음')
    must_stop(bad(lambda o: o.update(prev_period='2026.12.7-2026.12.13')), '기간 꼴이 아님')
    must_stop(bad(lambda o: o['daily'].__setitem__(3, ['목 (12/11)', '일', ''])), '요일 표 날짜가 전주와 다름')
    must_stop(bad(lambda o: o['daily'].pop()), '요일 표가 7 줄이 아님')
    must_stop(bad(lambda o: o['summary']['prev'].__setitem__(1, '   (1) 계산 가')), '전주 항목에 완료 · 진행 중 · 보류 없음 (①)')
    must_stop(bad(lambda o: o['summary']['next'].__setitem__(1, '   (1) 계산 가 정리')), '금주 항목에 마감 (~MM.DD) 없음 (①)')
    must_stop(bad(lambda o: o['slides'][0].pop('caption')), '내용 장에 아래 한 줄 없음 (②)')
    must_stop(bad(lambda o: o['slides'][0].pop('notes')), '내용 장에 대본 없음 (11-30)')

    # ⑦ 파일 이름 = 'YYYY.MM.DD_주간보고_이름.pptx' · 날짜 = 금주 첫날
    total += 1; check_out_name('/x/2026.12.14_주간보고_안용훈.pptx', '2026.12.14~2026.12.20'); ok += 1
    must_stop(lambda: check_out_name('/x/weekly.pptx', '2026.12.14~2026.12.20'), '이름 꼴이 아님')
    must_stop(lambda: check_out_name('/x/2026.12.07_주간보고_안용훈.pptx', '2026.12.14~2026.12.20'), '날짜가 금주 첫날이 아님')

    # 틀 장 고르기 — 4 장 이후에서 제목 · 부제 · 아래 한 줄 모양을 다 가진 첫 장 (11-30 틀 4 장에는 아래 한 줄이 없다)
    prs = Presentation()
    blank = prs.slide_layouts[6]

    def tb(sl, name, text):
        sh = sl.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(0.5))
        sh.name = name; sh.text_frame.text = text
        r = sh.text_frame.paragraphs[0].runs[0]; r.font.name = 'Arial'
        return sh
    for _ in range(3):
        prs.slides.add_slide(blank)
    s4 = prs.slides.add_slide(blank); tb(s4, 'Google Shape;202;p35', '2) 가'); tb(s4, 'Google Shape;201;p35', '(1) 나')
    s5 = prs.slides.add_slide(blank)
    for nm, t in (('Google Shape;202;p35', '3) 다'), ('Google Shape;201;p35', '(1) 라'), ('TextBox 207', '< 마 >')):
        tb(s5, nm, t)
    total += 1; assert pick_template_slide(prs) is s5; ok += 1
    prs2 = Presentation()
    for _ in range(4):
        prs2.slides.add_slide(prs2.slide_layouts[6])
    must_stop(lambda: pick_template_slide(prs2), '틀에 쓸 장이 없음')

    # 대본 = 발표자 노트 · 바꾼 글자 = 맑은 고딕 (⑧)
    s = content_slide(prs, s5, dict(title='4) 바', sub='(1) 사', bullets=['• 아'], caption='자', notes=['차', '카']))
    total += 1
    assert s.has_notes_slide and s.notes_slide.notes_text_frame.text == '차\n카'; ok += 1
    total += 1
    fonts = {r.font.name for sh in s.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs}
    assert fonts == {FONT}, fonts; ok += 1
    sl = prs.slides.add_slide(blank)
    t = sl.shapes.add_table(2, 2, Inches(1), Inches(1), Inches(4), Inches(1)).table
    t.cell(0, 0).text = '옛 글'
    t.cell(0, 0).text_frame.paragraphs[0].runs[0].font.name = 'Arial'
    replace_keep_style_cell(t.cell(0, 0), '새 글')
    total += 1
    r0 = t.cell(0, 0).text_frame.paragraphs[0].runs[0]
    assert r0.text == '새 글' and r0.font.name == FONT; ok += 1
    return ok, total


def main():
    ap = argparse.ArgumentParser(description='주간보고 생성 (개요 JSON + 지난주 수정본 틀)')
    ap.add_argument('--outline'); ap.add_argument('--template'); ap.add_argument('--out')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--any-name', action='store_true', help='파일 이름 꼴 (⑦) 검사 끔 (시험용)')
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if not (a.outline and a.template and a.out):
        ap.error('--outline --template --out 셋 다 필요')
    if not a.any_name:
        check_out_name(a.out, json.load(open(a.outline, encoding='utf-8'))['next_period'])
    print(build(a.outline, a.template, a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
