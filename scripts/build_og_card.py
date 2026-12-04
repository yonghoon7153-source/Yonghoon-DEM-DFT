#!/usr/bin/env python3
"""build_og_card.py — 카카오톡·SNS 링크 미리보기용 1200x630 직관적 브랜드 대시보드 OG 카드 생성기.

작은 카카오톡 미리보기(240~270px)에서도 한눈에 사이트 정체성이 읽히도록
따뜻한 크림 모눈종이 배경 위에 큰 타이틀 + 노란 형광펜 핵심 요약 + 직관적인
국장 반등 차트·업종 히트맵·6컷 웹툰 미니 카드 일러스트를 2x 슈퍼샘플링(2400x1260 -> 1200x630)으로 조판합니다.
날짜에 묶이지 않는 상시 브랜드 표지이므로 카카오톡 URL 캐시에도 항상 깔끔하게 유지됩니다.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
DEFAULT_OUT = ROOT / "webapp" / "static" / "og-card.png"

S = 2
W, H = 1200 * S, 630 * S


def _font(kind: str, size_1x: int) -> ImageFont.FreeTypeFont:
    sz = int(round(size_1x * S))
    table = {
        "comic": [
            FONT_DIR / "MaplestoryOTFBold.woff",
            FONT_DIR / "NanumSquareRoundEB.ttf",
        ],
        "eb": [
            FONT_DIR / "NanumSquareRoundEB.ttf",
            Path(r"C:\Windows\Fonts\malgunbd.ttf"),
        ],
        "b": [
            FONT_DIR / "NanumSquareRoundB.ttf",
            Path(r"C:\Windows\Fonts\malgun.ttf"),
        ],
    }
    for p in table.get(kind, table["eb"]):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), sz)
            except OSError:
                continue
    return ImageFont.load_default()


def _shadow_rrect(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    outline_w: int = 3,
    shadow_alpha: int = 24,
    shadow_offset: tuple[int, int] = (0, 10),
    shadow_blur: int = 18,
) -> None:
    x0, y0, x1, y1 = box
    pad = shadow_blur * 2 + 16
    sh = Image.new("RGBA", ((x1 - x0) + pad * 2, (y1 - y0) + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(
        [pad + shadow_offset[0], pad + shadow_offset[1], pad + (x1 - x0) + shadow_offset[0], pad + (y1 - y0) + shadow_offset[1]],
        radius=radius,
        fill=(28, 34, 48, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    canvas.alpha_composite(sh, (x0 - pad, y0 - pad))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=outline_w)


def _draw_washi_tape(
    canvas: Image.Image,
    center: tuple[int, int],
    w_px: int,
    h_px: int,
    angle_deg: float,
    stripe_rgb: tuple[int, int, int],
    base_rgba: tuple[int, int, int, int],
) -> None:
    """nihoncheese 패밀리 톤의 경쾌한 스트라이프 마스킹 테이프 장식."""
    tw, th = w_px * S, h_px * S
    pad = 80 * S
    tmp = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rectangle([pad, pad, pad + tw, pad + th], fill=base_rgba)
    step = 16 * S
    for sx in range(pad + 6 * S, pad + tw - 4 * S, step):
        td.rectangle([sx, pad, sx + 7 * S, pad + th], fill=(stripe_rgb[0], stripe_rgb[1], stripe_rgb[2], 145))
    rot = tmp.rotate(angle_deg, resample=Image.BICUBIC, expand=False)
    cx, cy = center[0] * S, center[1] * S
    canvas.alpha_composite(rot, (cx - rot.width // 2, cy - rot.height // 2))


def build_og_card(output_path: Path = DEFAULT_OUT) -> dict[str, Any]:
    # 1. Warm editorial cream grid-paper background (sibling harmony with nihoncheese.bmlwork.kr!)
    img = Image.new("RGBA", (W, H), (249, 246, 239, 255))
    d = ImageDraw.Draw(img)

    # Soft subtle graph-paper grid lines
    grid_step = 32 * S
    grid_col = (236, 231, 220, 255)
    for gx in range(0, W, grid_step):
        d.line([(gx, 0), (gx, H)], fill=grid_col, width=2)
    for gy in range(0, H, grid_step):
        d.line([(0, gy), (W, gy)], fill=grid_col, width=2)

    # Subtle decorative editorial accents (warm gold & coral-blue stripes in corners)
    _draw_washi_tape(img, (128, 74), 108, 28, -5.0, (238, 198, 92), (252, 242, 206, 200))
    _draw_washi_tape(img, (615, 62), 112, 26, 24.0, (226, 108, 102), (252, 228, 224, 185))
    _draw_washi_tape(img, (1085, 556), 116, 28, 32.0, (92, 150, 198), (222, 238, 248, 190))

    d = ImageDraw.Draw(img)

    # ── 2. LEFT COLUMN: GIANT CRYSTAL-CLEAR BRAND IDENTITY (legible even at 220px KakaoTalk!) ──
    lx = 76 * S

    # Top tiny status pill
    f_pill = _font("eb", 18)
    pill_txt = "매일 09:00 국장 브리핑"
    pbb = d.textbbox((0, 0), pill_txt, font=f_pill)
    pw = (pbb[2] - pbb[0]) + 54 * S
    ph = (pbb[3] - pbb[1]) + 18 * S
    d.rounded_rectangle([lx, 126 * S, lx + pw, 126 * S + ph], radius=ph // 2, fill=(24, 34, 52, 255))
    # Coral live dot inside pill
    d.ellipse([lx + 16 * S, 126 * S + ph // 2 - 5 * S, lx + 26 * S, 126 * S + ph // 2 + 5 * S], fill=(235, 82, 72, 255))
    d.text((lx + 36 * S, 126 * S + (ph - (pbb[3] - pbb[1])) // 2 - pbb[1]), pill_txt, font=f_pill, fill=(255, 255, 255, 255))

    # GIANT main title in Maplestory Bold (super friendly, bold, 100% readable in KakaoTalk!)
    f_title = _font("comic", 76)
    d.text((lx - 2 * S, 196 * S), "국장 반등 데스크", font=f_title, fill=(32, 30, 28, 255))

    # Iconic warm yellow highlighter bar + bold subtitle
    f_sub = _font("eb", 31)
    sub_txt = "반등 신호 · 업종 히트맵 · 6컷 웹툰"
    sbb = d.textbbox((0, 0), sub_txt, font=f_sub)
    sw, sh = sbb[2] - sbb[0], sbb[3] - sbb[1]
    sub_y = 312 * S
    # Warm highlighter stroke behind bottom half of subtitle
    d.rounded_rectangle(
        [lx - 6 * S, sub_y + sh - 18 * S, lx + sw + 10 * S, sub_y + sh + 8 * S],
        radius=10 * S,
        fill=(250, 220, 128, 235),
    )
    d.text((lx, sub_y), sub_txt, font=f_sub, fill=(36, 38, 46, 255))

    # Clean 1-line descriptor
    f_desc = _font("b", 22)
    d.text((lx + 2 * S, 388 * S), "코스피·코스닥 전종목 분석과 AI 시황 요약", font=f_desc, fill=(92, 98, 112, 255))

    # Clean domain signature
    f_dom = _font("b", 21)
    d.text((lx + 2 * S, 468 * S), "todaykospi.bmlwork.kr", font=f_dom, fill=(142, 146, 156, 255))

    # ── 3. RIGHT COLUMN: BOLD, ICONIC MINI DASHBOARD + REBOUND CHART + COMIC BADGE ──
    # Main floating dashboard window card
    dx0, dy0, dx1, dy1 = 684 * S, 96 * S, 1124 * S, 470 * S
    _shadow_rrect(
        img,
        (dx0, dy0, dx1, dy1),
        radius=24 * S,
        fill=(255, 255, 255, 255),
        outline=(44, 48, 58, 255),
        outline_w=5,
        shadow_alpha=26,
        shadow_offset=(0, 14),
        shadow_blur=22,
    )
    d = ImageDraw.Draw(img)

    # Window top bar (deep editorial navy header)
    bar_h = 46 * S
    d.rounded_rectangle([dx0, dy0, dx1, dy0 + bar_h + 16 * S], radius=24 * S, fill=(24, 34, 52, 255))
    d.rectangle([dx0, dy0 + bar_h - 4 * S, dx1, dy0 + bar_h + 16 * S], fill=(255, 255, 255, 255))
    d.line([(dx0, dy0 + bar_h - 4 * S), (dx1, dy0 + bar_h - 4 * S)], fill=(44, 48, 58, 255), width=4)
    # Re-stroke outer frame cleanly around top rounded corners
    d.rounded_rectangle([dx0, dy0, dx1, dy1], radius=24 * S, fill=None, outline=(44, 48, 58, 255), width=5)

    # 3 crisp macOS-style dots + LIVE label in window bar
    for ci, col in enumerate(((236, 94, 84, 255), (244, 196, 78, 255), (98, 194, 128, 255))):
        cx = dx0 + (26 + ci * 18) * S
        cy = dy0 + 21 * S
        d.ellipse([cx - 5 * S, cy - 5 * S, cx + 5 * S, cy + 5 * S], fill=col)
    f_win = _font("eb", 14)
    d.text((dx0 + 88 * S, dy0 + 13 * S), "KRX REBOUND DESK", font=f_win, fill=(214, 222, 236, 255))

    # Upper inner section: Iconic Bold Rebound Chart (Drop in Blue -> V-Rebound in KRX Red!)
    ch_x0, ch_y0, ch_x1, ch_y1 = dx0 + 24 * S, dy0 + 62 * S, dx1 - 24 * S, dy0 + 228 * S
    d.rounded_rectangle([ch_x0, ch_y0, ch_x1, ch_y1], radius=14 * S, fill=(248, 249, 252, 255), outline=(228, 232, 240, 255), width=2)

    # Subtle horizontal chart gridlines
    for k in (1, 2, 3):
        gy = ch_y0 + (ch_y1 - ch_y0) * k // 4
        d.line([(ch_x0 + 14 * S, gy), (ch_x1 - 14 * S, gy)], fill=(232, 236, 244, 255), width=2)

    # Stylized bold candlesticks (blue downtrend -> red rebound breakout!)
    candles = [
        # (x_rel, open_rel, close_rel, high_rel, low_rel, is_up)
        (0.08, 0.28, 0.44, 0.22, 0.49, False),
        (0.18, 0.42, 0.58, 0.36, 0.65, False),
        (0.28, 0.56, 0.72, 0.50, 0.78, False),
        (0.38, 0.70, 0.78, 0.64, 0.85, False),  # bottom dip
        (0.49, 0.76, 0.60, 0.55, 0.82, True),   # rebound turn!
        (0.60, 0.61, 0.45, 0.40, 0.66, True),
        (0.71, 0.47, 0.33, 0.27, 0.52, True),
        (0.82, 0.34, 0.20, 0.14, 0.39, True),
        (0.92, 0.22, 0.12, 0.08, 0.27, True),
    ]
    cw_in = ch_x1 - ch_x0
    ch_in = ch_y1 - ch_y0
    bar_w = 11 * S
    pts_curve = []
    for xr, or_, cr, hr, lr, is_up in candles:
        cx = int(ch_x0 + xr * cw_in)
        oy = int(ch_y0 + or_ * ch_in)
        cy = int(ch_y0 + cr * ch_in)
        hy = int(ch_y0 + hr * ch_in)
        ly = int(ch_y0 + lr * ch_in)
        col = (224, 62, 58, 255) if is_up else (44, 112, 186, 255)
        d.line([(cx, hy), (cx, ly)], fill=col, width=4)
        top_b, bot_b = min(oy, cy), max(oy, cy)
        d.rounded_rectangle([cx - bar_w, top_b, cx + bar_w, bot_b], radius=4 * S, fill=col)
        pts_curve.append((cx, (oy + cy) // 2))

    # Crisp rebound trendline arrow sweeping upward from the bottom turn
    arrow_pts = [pts_curve[3], pts_curve[4], pts_curve[5], pts_curve[7], pts_curve[8]]
    d.line(arrow_pts, fill=(242, 168, 36, 255), width=6, joint="curve")
    # Rebound signal badge inside top-left of chart
    f_sig = _font("eb", 14)
    d.rounded_rectangle([ch_x0 + 14 * S, ch_y0 + 12 * S, ch_x0 + 132 * S, ch_y0 + 40 * S], radius=14 * S, fill=(253, 234, 232, 255))
    d.text((ch_x0 + 24 * S, ch_y0 + 18 * S), "▲ 반등 신호 5/5", font=f_sig, fill=(196, 46, 42, 255))

    # Lower inner section: Clean Iconic 4x2 Colorful Sector Heatmap Blocks (ZERO tiny ants text!)
    hm_x0, hm_y0, hm_x1, hm_y1 = dx0 + 24 * S, dy0 + 244 * S, dx1 - 24 * S, dy1 - 22 * S
    tile_colors = [
        (194, 54, 50, 255),
        (220, 82, 70, 255),
        (238, 128, 108, 255),
        (72, 132, 194, 255),
        (216, 74, 64, 255),
        (242, 166, 134, 255),
        (54, 112, 178, 255),
        (206, 64, 58, 255),
    ]
    cols_hm, rows_hm = 4, 2
    hgap = 9 * S
    tw_hm = (hm_x1 - hm_x0 - hgap * (cols_hm - 1)) // cols_hm
    th_hm = (hm_y1 - hm_y0 - hgap * (rows_hm - 1)) // rows_hm
    f_hm_lbl = _font("eb", 13)
    hm_labels = ["반도체", "전력", "방산", "바이오", "AI", "조선", "금융", "2차전지"]
    for idx_t, col in enumerate(tile_colors):
        rr, cc = divmod(idx_t, cols_hm)
        tx0 = hm_x0 + cc * (tw_hm + hgap)
        ty0 = hm_y0 + rr * (th_hm + hgap)
        d.rounded_rectangle([tx0, ty0, tx0 + tw_hm, ty0 + th_hm], radius=10 * S, fill=col)
        lbl = hm_labels[idx_t]
        lbb = d.textbbox((0, 0), lbl, font=f_hm_lbl)
        d.text(
            (tx0 + (tw_hm - (lbb[2] - lbb[0])) // 2 - lbb[0], ty0 + (th_hm - (lbb[3] - lbb[1])) // 2 - lbb[1]),
            lbl,
            font=f_hm_lbl,
            fill=(255, 255, 255, 255),
        )

    # Floating Comic + AI News Pill Card overlapping bottom-left of dashboard window (instant 2-in-1 cue!)
    bx0, by0, bx1, by1 = 640 * S, 446 * S, 1044 * S, 540 * S
    _shadow_rrect(
        img,
        (bx0, by0, bx1, by1),
        radius=20 * S,
        fill=(255, 252, 242, 255),
        outline=(44, 48, 58, 255),
        outline_w=5,
        shadow_alpha=28,
        shadow_offset=(0, 10),
        shadow_blur=18,
    )
    d = ImageDraw.Draw(img)
    # Mini 2x2 comic grid icon inside badge
    ix0, iy0 = bx0 + 20 * S, by0 + 21 * S
    d.rounded_rectangle([ix0, iy0, ix0 + 52 * S, iy0 + 52 * S], radius=10 * S, fill=(252, 224, 134, 255), outline=(44, 48, 58, 255), width=4)
    d.line([(ix0 + 26 * S, iy0), (ix0 + 26 * S, iy0 + 52 * S)], fill=(44, 48, 58, 255), width=3)
    d.line([(ix0, iy0 + 26 * S), (ix0 + 52 * S, iy0 + 26 * S)], fill=(44, 48, 58, 255), width=3)

    f_b1 = _font("comic", 24)
    f_b2 = _font("b", 16)
    d.text((ix0 + 68 * S, by0 + 18 * S), "6컷 시황 웹툰 · AI 팩트체크", font=f_b1, fill=(32, 30, 28, 255))
    d.text((ix0 + 68 * S, by0 + 52 * S), "뉴스 · 경제 유튜브 핵심 5건 1분 요약", font=f_b2, fill=(96, 102, 116, 255))

    final_img = img.convert("RGB").resize((1200, 630), Image.LANCZOS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(output_path, "PNG", optimize=True)
    return {
        "output": str(output_path),
        "size": [1200, 630],
        "bytes": output_path.stat().st_size,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="1200x630 카카오톡·SNS 브랜드 대시보드형 OG PNG 생성기")
    ap.add_argument("--output", default=str(DEFAULT_OUT), help="출력 PNG 경로 (기본: webapp/static/og-card.png)")
    args = ap.parse_args()
    info = build_og_card(Path(args.output))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
