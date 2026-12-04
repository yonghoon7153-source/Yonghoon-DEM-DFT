#!/usr/bin/env python3
"""build_og_card.py — 카카오톡·SNS 공유용 1200x630 뉴스 대시보드형 OG 카드(og-card.png) 자동 생성기.

매일 publish_todaykospi.ps1 실행 시(또는 단독 실행 시) 최신 snapshot.json · briefing.json ·
오늘의 6컷 시황 웹툰(sheet.jpg)을 읽어, 2x 슈퍼샘플링(2400x1260 -> 1200x630 LANCZOS)으로
한 컷에 서비스 핵심(전종목 반등 신호 · 지수 · 업종 히트맵 · 오늘의 6컷 웹툰 · AI 팩트체크)이
직관적으로 들어오는 뉴스 데스크형 PNG를 생성합니다.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
LATEST_DIR = ROOT / "data" / "latest"
COMICS_DIR = ROOT / "data" / "comics"
DEFAULT_OUT = ROOT / "webapp" / "static" / "og-card.png"

S = 2  # 2x supersampling for razor-sharp retina anti-aliasing
W, H = 1200 * S, 630 * S


def _font(kind: str, size_1x: int) -> ImageFont.FreeTypeFont:
    sz = int(round(size_1x * S))
    table = {
        "eb": [
            FONT_DIR / "NanumSquareRoundEB.ttf",
            Path(r"C:\Windows\Fonts\malgunbd.ttf"),
        ],
        "b": [
            FONT_DIR / "NanumSquareRoundB.ttf",
            Path(r"C:\Windows\Fonts\malgun.ttf"),
        ],
        "comic": [
            FONT_DIR / "MaplestoryOTFBold.woff",
            FONT_DIR / "NanumSquareRoundEB.ttf",
        ],
    }
    for p in table.get(kind, table["eb"]):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), sz)
            except OSError:
                continue
    return ImageFont.load_default()


def _rrect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def _shadow_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    outline_w: int = 2,
    shadow_alpha: int = 24,
    shadow_offset: tuple[int, int] = (0, 8),
    shadow_blur: int = 16,
) -> None:
    x0, y0, x1, y1 = box
    pad = shadow_blur * 2 + 12
    sw, sh = (x1 - x0) + pad * 2, (y1 - y0) + pad * 2
    sh_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_layer)
    sd.rounded_rectangle(
        [pad + shadow_offset[0], pad + shadow_offset[1], pad + (x1 - x0) + shadow_offset[0], pad + (y1 - y0) + shadow_offset[1]],
        radius=radius,
        fill=(18, 25, 38, shadow_alpha),
    )
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    canvas.alpha_composite(sh_layer, (x0 - pad, y0 - pad))
    d = ImageDraw.Draw(canvas)
    _rrect(d, box, radius, fill=fill, outline=outline, width=outline_w)


def _heatmap_colors(pct: float) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int]]:
    """우리 사이트 OKLab 히트맵 감성에 맞춘 고대비(WCAG AA+) 타일 색상."""
    if pct >= 12.0:
        return (188, 52, 48, 255), (255, 255, 255, 255)
    if pct >= 8.0:
        return (212, 74, 62, 255), (255, 255, 255, 255)
    if pct >= 3.0:
        return (230, 108, 92, 255), (255, 255, 255, 255)
    if pct >= 0.0:
        return (242, 224, 218, 255), (120, 36, 30, 255)
    if pct <= -6.0:
        return (33, 86, 152, 255), (255, 255, 255, 255)
    if pct <= -2.0:
        return (56, 114, 178, 255), (255, 255, 255, 255)
    return (219, 232, 246, 255), (25, 68, 120, 255)


def _short_sector(name: str) -> str:
    short_map = {
        "에너지·유틸리티": "에너지·유틸",
        "기계·전력장비": "기계·전력",
        "반도체·전자부품": "반도체·전자",
        "조선·방산·항공": "조선·방산",
        "소프트웨어·AI": "소프트웨어·AI",
        "철강·금속·소재": "철강·소재",
        "건설·인프라": "건설·인프라",
        "통신·미디어·엔터": "통신·미디어",
        "자동차·모빌리티": "자동차·부품",
        "제약·바이오·헬스": "제약·바이오",
    }
    if name in short_map:
        return short_map[name]
    return name if len(name) <= 7 else name[:7]


def _draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg: tuple[int, int, int, int],
    fg: tuple[int, int, int, int],
    px: int = 14,
    py: int = 6,
    outline: tuple[int, int, int, int] | None = None,
) -> int:
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw = tw + px * 2 * S
    ph = th + py * 2 * S
    _rrect(draw, (x, y, x + pw, y + ph), radius=ph // 2, fill=bg, outline=outline, width=2 if outline else 0)
    tx = x + (pw - tw) // 2 - bb[0]
    ty = y + (ph - th) // 2 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fg)
    return pw


def _pick_comic_sheet(briefing: dict[str, Any]) -> Path | None:
    date_str = str((briefing.get("comic") or {}).get("date") or briefing.get("date") or "").strip()
    if date_str:
        cand = COMICS_DIR / date_str / "sheet.jpg"
        if cand.exists():
            return cand
    for d in sorted(COMICS_DIR.glob("20??-??-??"), reverse=True):
        cand = d / "sheet.jpg"
        if cand.exists():
            return cand
    return None


def build_og_card(output_path: Path = DEFAULT_OUT) -> dict[str, Any]:
    snap = json.loads((LATEST_DIR / "snapshot.json").read_text(encoding="utf-8"))
    brief = json.loads((LATEST_DIR / "briefing.json").read_text(encoding="utf-8"))

    meta = snap.get("meta") or {}
    as_of = str(meta.get("as_of_date") or brief.get("date") or "")
    analyzed = int(meta.get("analyzed_count") or 0)
    confirmed = int(meta.get("confirmed_5_5_count") or 0)
    fin_reb = int(meta.get("fin_and_rebound_count") or 0)

    idxs = {i["id"]: i for i in (snap.get("macro") or {}).get("indices", [])}
    kospi = idxs.get("KOSPI") or {}
    kosdaq = idxs.get("KOSDAQ") or {}
    usdkrw = idxs.get("USDKRW") or {}
    obs_time = str(kospi.get("observed_at") or meta.get("generated_at") or as_of).replace(" KST", "")

    sectors = list(snap.get("sectors") or [])
    sectors_sorted = sorted(sectors, key=lambda s: float(s.get("avg_1w") or 0.0), reverse=True)[:6]

    comic = brief.get("comic") or {}
    comic_title = str(comic.get("title") or "오늘의 6컷 시황 웹툰")
    comic_date = str(comic.get("date") or as_of)
    hot_topics = [str(t.get("topic") or "").strip() for t in (brief.get("hot_topics") or []) if t.get("topic")][:3]
    sheet_path = _pick_comic_sheet(brief)

    # Base warm editorial newsprint canvas
    img = Image.new("RGBA", (W, H), (246, 244, 238, 255))
    draw = ImageDraw.Draw(img)

    # Subtle vertical editorial grid texture accents (very soft warm lines)
    draw.rectangle([0, H - 36 * S, W, H], fill=(237, 233, 223, 255))
    draw.line([(0, H - 36 * S), (W, H - 36 * S)], fill=(222, 217, 205, 255), width=2)

    # ── 1. TOP NEWSPAPER MASTHEAD BAR (height 64px) ──
    mh = 64 * S
    draw.rectangle([0, 0, W, mh], fill=(19, 26, 38, 255))
    # Subtle warm gold accent hairline under masthead
    draw.rectangle([0, mh, W, mh + 3 * S], fill=(224, 178, 72, 255))

    # Glowing coral dot + brand name
    dot_r = 7 * S
    dot_cx, dot_cy = 44 * S, mh // 2
    draw.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=(232, 78, 66, 255))

    f_brand = _font("eb", 23)
    f_sub_brand = _font("b", 13)
    f_meta_top = _font("b", 15)
    f_domain = _font("eb", 15)

    draw.text((62 * S, 18 * S), "국장 · 반등데스크", font=f_brand, fill=(255, 255, 255, 255))
    draw.line([(260 * S, 20 * S), (260 * S, 44 * S)], fill=(72, 84, 104, 255), width=2)
    draw.text((276 * S, 24 * S), "MORNING MARKET BRIEFING", font=f_sub_brand, fill=(164, 178, 200, 255))

    # Right side of masthead: date + domain pill
    domain_txt = "todaykospi.bmlwork.kr"
    dbb = draw.textbbox((0, 0), domain_txt, font=f_domain)
    dw = dbb[2] - dbb[0]
    dx_pill = W - 38 * S - (dw + 28 * S)
    _draw_pill(draw, dx_pill, 15 * S, domain_txt, f_domain, bg=(34, 46, 66, 255), fg=(247, 215, 126, 255), px=14, py=8, outline=(66, 82, 108, 255))

    date_txt = f"{obs_time} 기준"
    tbb = draw.textbbox((0, 0), date_txt, font=f_meta_top)
    tw = tbb[2] - tbb[0]
    draw.text((dx_pill - tw - 20 * S, 23 * S), date_txt, font=f_meta_top, fill=(208, 216, 228, 255))

    # ── 2. LEFT COLUMN: EDITORIAL NEWS HEADLINE + 3 LIVE KPI CARDS + SECTOR HEATMAP ──
    lx = 38 * S
    col_w = 708 * S

    # Eyebrow badges
    f_eyebrow = _font("eb", 13)
    w1 = _draw_pill(draw, lx, 88 * S, "오늘의 국장 대시보드", f_eyebrow, bg=(25, 35, 52, 255), fg=(248, 218, 128, 255), px=13, py=6)
    w2 = _draw_pill(draw, lx + w1 + 10 * S, 88 * S, f"전종목 {analyzed:,} 분석", f_eyebrow, bg=(233, 229, 218, 255), fg=(45, 55, 72, 255), px=13, py=6)
    _draw_pill(draw, lx + w1 + w2 + 20 * S, 88 * S, "AI 팩트체크 · 6컷 웹툰", f_eyebrow, bg=(252, 236, 230, 255), fg=(178, 56, 42, 255), px=13, py=6)

    # Big newspaper headline
    f_h1 = _font("eb", 43)
    f_h2 = _font("b", 19)
    draw.text((lx, 128 * S), "국장 반등 신호 · 시황 브리핑", font=f_h1, fill=(19, 26, 38, 255))
    draw.text((lx + 2 * S, 184 * S), "코스피·코스닥 지수, 주간 업종 히트맵, 뉴스·유튜브 요약을 한눈에", font=f_h2, fill=(76, 86, 102, 255))

    # 3 Live Market KPI Cards (y: 228..348)
    kpi_y0, kpi_y1 = 228 * S, 348 * S
    gap = 14 * S
    card_w = (col_w - gap * 2) // 3
    kpi_items = [
        ("코스피", "KOSPI", kospi.get("close"), kospi.get("change_pct"), True),
        ("코스닥", "KOSDAQ", kosdaq.get("close"), kosdaq.get("change_pct"), True),
        ("원/달러", "USD/KRW", usdkrw.get("close"), usdkrw.get("change_pct"), False),
    ]
    f_kn = _font("eb", 15)
    f_ke = _font("b", 12)
    f_kv = _font("eb", 30)
    f_kp = _font("eb", 16)

    for idx_i, (kname, ken, kval, kchg, is_pt) in enumerate(kpi_items):
        cx0 = lx + idx_i * (card_w + gap)
        cx1 = cx0 + card_w
        chg = float(kchg or 0.0)
        is_up = chg > 0
        is_dn = chg < 0
        accent = (212, 56, 54, 255) if is_up else ((33, 98, 174, 255) if is_dn else (106, 114, 128, 255))
        pill_bg = (253, 236, 236, 255) if is_up else ((232, 242, 252, 255) if is_dn else (238, 240, 244, 255))

        _shadow_card(img, (cx0, kpi_y0, cx1, kpi_y1), radius=14 * S, fill=(255, 255, 255, 255), outline=(224, 219, 208, 255), outline_w=2, shadow_alpha=18, shadow_offset=(0, 6), shadow_blur=12)
        d = ImageDraw.Draw(img)
        # Colored top accent strip inside card
        d.rounded_rectangle([cx0 + 16 * S, kpi_y0 + 10 * S, cx0 + 62 * S, kpi_y0 + 15 * S], radius=3 * S, fill=accent)

        d.text((cx0 + 16 * S, kpi_y0 + 22 * S), kname, font=f_kn, fill=(28, 34, 46, 255))
        nbb = d.textbbox((0, 0), kname, font=f_kn)
        d.text((cx0 + 16 * S + (nbb[2] - nbb[0]) + 8 * S, kpi_y0 + 25 * S), ken, font=f_ke, fill=(138, 146, 160, 255))

        val_str = f"{float(kval):,.2f}" if (kval is not None and is_pt) else (f"{float(kval):,.1f}" if kval is not None else "—")
        d.text((cx0 + 16 * S, kpi_y0 + 48 * S), val_str, font=f_kv, fill=(19, 26, 38, 255))

        chg_str = f"{'▲' if is_up else ('▼' if is_dn else '•')} {abs(chg):.2f}%"
        _draw_pill(d, cx0 + 16 * S, kpi_y0 + 84 * S, chg_str, f_kp, bg=pill_bg, fg=accent, px=10, py=4)

    # Row 3: Live Sector Heatmap + Rebound Signals Dashboard Card (y: 366..576)
    hm_y0, hm_y1 = 366 * S, 576 * S
    _shadow_card(img, (lx, hm_y0, lx + col_w, hm_y1), radius=16 * S, fill=(255, 255, 255, 255), outline=(224, 219, 208, 255), outline_w=2, shadow_alpha=18, shadow_offset=(0, 6), shadow_blur=12)
    d = ImageDraw.Draw(img)

    f_hm_t = _font("eb", 17)
    f_hm_badge = _font("eb", 13)
    d.text((lx + 20 * S, hm_y0 + 16 * S), "주간 업종 히트맵 TOP 6", font=f_hm_t, fill=(22, 30, 42, 255))

    sig_txt = f"기술 5/5 충족 {confirmed} · 재무+반등 {fin_reb}종목"
    sbb = d.textbbox((0, 0), sig_txt, font=f_hm_badge)
    sw = sbb[2] - sbb[0] + 24 * S
    _draw_pill(d, lx + col_w - 20 * S - sw, hm_y0 + 13 * S, sig_txt, f_hm_badge, bg=(252, 239, 234, 255), fg=(178, 58, 42, 255), px=12, py=5)

    # 3x2 Heatmap Grid
    grid_x0 = lx + 20 * S
    grid_y0 = hm_y0 + 52 * S
    grid_w = col_w - 40 * S
    grid_h = (hm_y1 - 18 * S) - grid_y0
    tgap = 10 * S
    tw_tile = (grid_w - tgap * 2) // 3
    th_tile = (grid_h - tgap) // 2

    f_sec_n = _font("eb", 15)
    f_sec_p = _font("eb", 21)
    f_sec_l = _font("b", 12)

    for si, sec in enumerate(sectors_sorted):
        sr, sc = divmod(si, 3)
        tx0 = grid_x0 + sc * (tw_tile + tgap)
        ty0 = grid_y0 + sr * (th_tile + tgap)
        pct = float(sec.get("avg_1w") or 0.0)
        bg_c, fg_c = _heatmap_colors(pct)
        _rrect(d, (tx0, ty0, tx0 + tw_tile, ty0 + th_tile), radius=10 * S, fill=bg_c)

        sname = _short_sector(str(sec.get("sector") or ""))
        leader = str(sec.get("leader_name") or "")
        pct_str = f"{pct:+.1f}%"
        d.text((tx0 + 12 * S, ty0 + 10 * S), sname, font=f_sec_n, fill=fg_c)
        d.text((tx0 + 12 * S, ty0 + 34 * S), pct_str, font=f_sec_p, fill=fg_c)
        if leader:
            lbb = d.textbbox((0, 0), leader, font=f_sec_l)
            lw = lbb[2] - lbb[0]
            sub_fg = (fg_c[0], fg_c[1], fg_c[2], 220)
            d.text((tx0 + tw_tile - 12 * S - lw, ty0 + 42 * S), leader, font=f_sec_l, fill=sub_fg)

    # ── 3. RIGHT COLUMN: FRAMED EDITORIAL FEATURE CARD — TODAY'S 6-CUT COMIC ──
    rx0, rx1 = 772 * S, 1162 * S
    ry0, ry1 = 88 * S, 576 * S
    _shadow_card(img, (rx0, ry0, rx1, ry1), radius=18 * S, fill=(255, 255, 255, 255), outline=(218, 212, 198, 255), outline_w=2, shadow_alpha=26, shadow_offset=(0, 8), shadow_blur=18)
    d = ImageDraw.Draw(img)

    # Top feature header inside right card
    f_ctag = _font("comic", 14)
    f_cdate = _font("eb", 13)
    _draw_pill(d, rx0 + 18 * S, ry0 + 16 * S, "오늘의 6컷 시황 웹툰", f_ctag, bg=(252, 232, 166, 255), fg=(44, 34, 18, 255), px=12, py=5)
    cdate_short = comic_date[5:].replace("-", ".") if len(comic_date) >= 10 else comic_date
    cbb = d.textbbox((0, 0), f"{cdate_short} 발행", font=f_cdate)
    d.text((rx1 - 18 * S - (cbb[2] - cbb[0]), ry0 + 21 * S), f"{cdate_short} 발행", font=f_cdate, fill=(120, 128, 142, 255))

    # Smart Hero Frame of Today's Comic (Top 4 panels: Cuts 1-4 completely intact, ZERO chopped faces!)
    frame_x0, frame_y0 = rx0 + 16 * S, ry0 + 52 * S
    frame_w = (rx1 - rx0) - 32 * S
    frame_h = 286 * S
    if sheet_path and sheet_path.exists():
        raw_sheet = Image.open(sheet_path).convert("RGBA")
        sw_orig, sh_orig = raw_sheet.size
        # Crop cleanly around Cuts 1-4 (below top header down to white gutter below row 2: y ≈ 9.8% .. 67.4%)
        y_top = int(round(sh_orig * 0.098))
        y_bot = int(round(sh_orig * 0.674))
        x_pad = int(round(sw_orig * 0.012))
        hero_crop = raw_sheet.crop((x_pad, y_top, sw_orig - x_pad, y_bot))

        # Contain cleanly inside a crisp white rounded card so zero faces or borders are clipped
        inner_pad = 6 * S
        avail_w = frame_w - inner_pad * 2
        avail_h = frame_h - inner_pad * 2
        scale_c = min(avail_w / hero_crop.width, avail_h / hero_crop.height)
        nw = int(round(hero_crop.width * scale_c))
        nh = int(round(hero_crop.height * scale_c))
        resized = hero_crop.resize((nw, nh), Image.LANCZOS)

        frame_canvas = Image.new("RGBA", (frame_w, frame_h), (255, 255, 255, 255))
        frame_canvas.alpha_composite(resized, ((frame_w - nw) // 2, (frame_h - nh) // 2))

        mask_r = Image.new("L", (frame_w, frame_h), 0)
        ImageDraw.Draw(mask_r).rounded_rectangle([0, 0, frame_w, frame_h], radius=12 * S, fill=255)
        img.paste(frame_canvas, (frame_x0, frame_y0), mask_r)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(
            (frame_x0, frame_y0, frame_x0 + frame_w, frame_y0 + frame_h),
            radius=12 * S,
            fill=None,
            outline=(216, 210, 198, 255),
            width=2,
        )

    # Comic title + Hot Topic hashtags + CTA strip inside right card
    ct_y = frame_y0 + frame_h + 12 * S
    f_ctitle = _font("eb", 19)
    disp_title = comic_title if len(comic_title) <= 20 else comic_title[:19] + "…"
    d.text((rx0 + 18 * S, ct_y), disp_title, font=f_ctitle, fill=(22, 28, 40, 255))

    # Topic pills
    f_tag = _font("b", 12)
    tx_cur = rx0 + 18 * S
    ty_cur = ct_y + 32 * S
    for tp in hot_topics:
        short_tp = tp.split("·")[0].strip()
        if len(short_tp) > 8:
            short_tp = short_tp[:8]
        label = f"#{short_tp}"
        tbb2 = d.textbbox((0, 0), label, font=f_tag)
        need_w = (tbb2[2] - tbb2[0]) + 20 * S
        if tx_cur + need_w > rx1 - 16 * S:
            break
        pw = _draw_pill(d, tx_cur, ty_cur, label, f_tag, bg=(242, 240, 234, 255), fg=(68, 76, 92, 255), px=10, py=5)
        tx_cur += pw + 8 * S

    # Bottom mini CTA bar inside right card
    cta_y0 = ry1 - 52 * S
    _rrect(d, (rx0 + 16 * S, cta_y0, rx1 - 16 * S, ry1 - 14 * S), radius=10 * S, fill=(25, 35, 52, 255))
    f_cta = _font("eb", 14)
    cta_txt = "6컷 웹툰 · 핫이슈 5건 팩트체크 보기  →"
    ctabb = d.textbbox((0, 0), cta_txt, font=f_cta)
    d.text(
        (rx0 + (rx1 - rx0 - (ctabb[2] - ctabb[0])) // 2, cta_y0 + (38 * S - (ctabb[3] - ctabb[1])) // 2 - ctabb[1]),
        cta_txt,
        font=f_cta,
        fill=(255, 255, 255, 255),
    )

    # ── 4. BOTTOM EDITORIAL DISCLAIMER BAR ──
    f_foot = _font("b", 13)
    foot_l = "매일 09:00 KST 자동 갱신 · 코스피·코스닥·ETF 전종목 반등 스캐너 & AI 시황 브리핑"
    foot_r = "교육·참고용 · 투자 권유가 아닙니다"
    d.text((lx, H - 26 * S), foot_l, font=f_foot, fill=(104, 112, 126, 255))
    frbb = d.textbbox((0, 0), foot_r, font=f_foot)
    d.text((W - 38 * S - (frbb[2] - frbb[0]), H - 26 * S), foot_r, font=f_foot, fill=(122, 128, 140, 255))

    # Downsample 2x -> 1200x630 with LANCZOS for silky-smooth anti-aliasing
    final_img = img.convert("RGB").resize((1200, 630), Image.LANCZOS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(output_path, "PNG", optimize=True)
    return {
        "output": str(output_path),
        "size": [1200, 630],
        "bytes": output_path.stat().st_size,
        "as_of_date": as_of,
        "comic_sheet": str(sheet_path) if sheet_path else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="1200x630 카카오톡·SNS 뉴스 대시보드형 OG PNG 생성기")
    ap.add_argument("--output", default=str(DEFAULT_OUT), help="출력 PNG 경로 (기본: webapp/static/og-card.png)")
    args = ap.parse_args()
    info = build_og_card(Path(args.output))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
