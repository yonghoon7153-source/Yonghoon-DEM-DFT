#!/usr/bin/env python3
"""letter_comic.py — 국장 반등 데스크 6컷 시황 웹툰 전용 TTF/WOFF 식자(후처리) 도구.

[핵심 워크플로우]
1. 원화 생성 시 말풍선 안과 핵심 스마트폰·팝업 화면 영역을 깨끗한 공백(단색/여백)으로 비워 둡니다.
2. 각 말풍선 내부의 흰 영역을 외곽선(검정 테두리) 안쪽까지만 flood-fill + 내부 문자 홀 채우기로
   깨끗하게 정리한 뒤, 굵고 생기 있는 한국 웹툰 전용 서체
   (메이플스토리 Bold · MaplestoryOTFBold.woff, 넥슨 무료 상업 서체)로 중앙 정렬 식자합니다.
3. 스마트폰 화면·결제 버튼·알림 팝업과 프레임 밖 하단 고지문('투자 권유가 아닙니다.')도
   기울기·배경 그라데이션에 맞춰 또렷한 UI 산세리프(NanumSquareRoundEB / B, SIL OFL 1.1)로
   100% 벡터 조판해 복잡한 받침('뚫', '읊' 등)과 화면 글자 깨짐을 원천 차단합니다.
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import math

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"

COMIC_BOLD_CANDIDATES = [
    FONT_DIR / "MaplestoryOTFBold.woff",
    FONT_DIR / "MaplestoryOTFBold.ttf",
    FONT_DIR / "HakgyoansimDunggeunmisoB.woff2",
    FONT_DIR / "NanumSquareRoundEB.ttf",
    FONT_DIR / "NanumSquareRoundB.ttf",
    Path(r"C:\Windows\Fonts\HanSantteutDotum-Bold.ttf"),
    Path(r"C:\Windows\Fonts\malgunbd.ttf"),
]
COMIC_REG_CANDIDATES = [
    FONT_DIR / "MaplestoryOTFLight.woff",
    FONT_DIR / "MaplestoryOTFLight.ttf",
    FONT_DIR / "HakgyoansimDunggeunmisoR.woff2",
    FONT_DIR / "NanumSquareRoundB.ttf",
    Path(r"C:\Windows\Fonts\HanSantteutDotum-Regular.ttf"),
    Path(r"C:\Windows\Fonts\malgun.ttf"),
]
BOLD_FONT_CANDIDATES = [
    FONT_DIR / "NanumSquareRoundEB.ttf",
    FONT_DIR / "NanumSquareRoundB.ttf",
    Path(r"C:\Windows\Fonts\HanSantteutDotum-Bold.ttf"),
    Path(r"C:\Windows\Fonts\malgunbd.ttf"),
]
REG_FONT_CANDIDATES = [
    FONT_DIR / "NanumSquareRoundB.ttf",
    Path(r"C:\Windows\Fonts\HanSantteutDotum-Regular.ttf"),
    Path(r"C:\Windows\Fonts\malgun.ttf"),
]


def resolve_font(weight: str = "comic") -> Path:
    table = {
        "comic": COMIC_BOLD_CANDIDATES,
        "comic_bold": COMIC_BOLD_CANDIDATES,
        "comic_regular": COMIC_REG_CANDIDATES,
        "bold": BOLD_FONT_CANDIDATES,
        "regular": REG_FONT_CANDIDATES,
    }
    cands = table.get(weight, COMIC_BOLD_CANDIDATES)
    for p in cands:
        if p.exists():
            try:
                ImageFont.truetype(str(p), 20)
                return p
            except OSError:
                continue
    raise FileNotFoundError(f"사용 가능한 한글 폰트를 찾을 수 없습니다 ({weight}): {cands}")


def _flood_bubble_interior(
    rgb_img: Image.Image,
    seed: tuple[int, int],
    *,
    white_thresh: int = 225,
    max_radius: int = 240,
    rectangular_walls: bool = False,
) -> tuple[set[tuple[int, int]], tuple[int, int, int, int]]:
    """말풍선 내부의 흰 배경 + 내부에 갇힌 기존 글자 섬(island)까지 정확히 마스킹.

    외곽선(검정 테두리) 바깥으로는 절대 넘치지 않도록 흰 픽셀 연결 영역을 구한 뒤,
    그 경계 박스 안에서 바깥과 닿지 않은 어두운 픽셀(기존 글자)만 내부 마스크에 합칩니다.
    """
    w, h = rgb_img.size
    px = rgb_img.load()
    sx, sy = seed

    def is_white(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        return r >= white_thresh and g >= white_thresh and b >= white_thresh

    # If seed accidentally landed on an existing letter pixel, spiral out briefly to find white interior
    if not is_white(sx, sy):
        found = False
        for rad in range(1, 24):
            for dx in range(-rad, rad + 1):
                for dy in (-rad, rad):
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < w and 0 <= ny < h and is_white(nx, ny):
                        sx, sy = nx, ny
                        found = True
                        break
                if found:
                    break
            if found:
                break

    # 1) Flood-fill connected white interior inside bubble
    visited: set[tuple[int, int]] = {(sx, sy)}
    q: deque[tuple[int, int]] = deque([(sx, sy)])
    x0 = x1 = sx
    y0 = y1 = sy
    while q:
        cx, cy = q.popleft()
        if cx < x0:
            x0 = cx
        if cx > x1:
            x1 = cx
        if cy < y0:
            y0 = cy
        if cy > y1:
            y1 = cy
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
                if abs(nx - sx) <= max_radius and abs(ny - sy) <= max_radius and is_white(nx, ny):
                    visited.add((nx, ny))
                    q.append((nx, ny))

    # 2) Hole-fill inside padded bounding box: anything NOT reachable from bbox exterior without crossing `visited`
    #    is an enclosed text island inside the speech bubble -> wipe it cleanly too!
    bx0, by0 = max(0, x0 - 2), max(0, y0 - 2)
    bx1, by1 = min(w - 1, x1 + 2), min(h - 1, y1 + 2)
    outside: set[tuple[int, int]] = set()
    oq: deque[tuple[int, int]] = deque()
    for x in range(bx0, bx1 + 1):
        for y in (by0, by1):
            if (x, y) not in visited and (x, y) not in outside:
                outside.add((x, y))
                oq.append((x, y))
    for y in range(by0, by1 + 1):
        for x in (bx0, bx1):
            if (x, y) not in visited and (x, y) not in outside:
                outside.add((x, y))
                oq.append((x, y))
    while oq:
        cx, cy = oq.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if bx0 <= nx <= bx1 and by0 <= ny <= by1 and (nx, ny) not in visited and (nx, ny) not in outside:
                outside.add((nx, ny))
                oq.append((nx, ny))

    full_interior = set(visited)
    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            if (x, y) not in outside:
                full_interior.add((x, y))

    # Erode 1px away from boundary so anti-aliased black bubble outlines stay silky smooth
    safe_wipe: set[tuple[int, int]] = set()
    for x, y in full_interior:
        if all((x + dx, y + dy) in full_interior for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            safe_wipe.add((x, y))

    # Compute main oval center ignoring the narrow pointy tail (rows with >= 45% of max row width)
    row_spans: dict[int, tuple[int, int]] = {}
    for x, y in safe_wipe:
        if y not in row_spans:
            row_spans[y] = (x, x)
        else:
            lo, hi = row_spans[y]
            row_spans[y] = (min(lo, x), max(hi, x))
    max_rw = max((hi - lo + 1 for lo, hi in row_spans.values()), default=1)
    body_rows = [(y, lo, hi) for y, (lo, hi) in row_spans.items() if (hi - lo + 1) >= max_rw * 0.48]
    if body_rows:
        by_min = min(r[0] for r in body_rows)
        by_max = max(r[0] for r in body_rows)
        if rectangular_walls:
            # For rectangular UI callout boxes that may have horizontal side-pointing tails,
            # use the median left/right wall across body rows so side tails never skew centering!
            los = sorted(r[1] for r in body_rows)
            his = sorted(r[2] for r in body_rows)
            bx_min = los[len(los) // 2]
            bx_max = his[len(his) // 2]
        else:
            bx_min = min(r[1] for r in body_rows)
            bx_max = max(r[2] for r in body_rows)
    else:
        bx_min, by_min, bx_max, by_max = x0, y0, x1, y1

    return safe_wipe, (bx_min, by_min, bx_max, by_max)


def _render_rotated_multiline_layer(
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    *,
    angle_deg: float = 0.0,
    spacing: int = 5,
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] | None = None,
) -> Image.Image:
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))
    bbox = probe.multiline_textbbox((0, 0), text, font=font, align="center", spacing=spacing, stroke_width=stroke_width)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    diag = math.hypot(tw, th)
    canvas_w = max(560, (int(math.ceil(diag + 80)) + 1) & ~1)
    canvas_h = max(260, (int(math.ceil(diag + 80)) + 1) & ~1)
    tmp = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    tx = (canvas_w - tw) / 2.0 - bbox[0]
    ty = (canvas_h - th) / 2.0 - bbox[1]
    d.multiline_text(
        (tx, ty),
        text,
        font=font,
        fill=fill,
        align="center",
        spacing=spacing,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )
    if abs(angle_deg) > 0.05:
        tmp = tmp.rotate(angle_deg, resample=Image.BICUBIC, expand=False)
    return tmp


def _multiline_dest_xy(center_xy: tuple[float, float], canvas_size: tuple[int, int]) -> tuple[int, int]:
    cx, cy = center_xy
    cw, ch = canvas_size
    return int(round(cx - cw / 2.0)), int(round(cy - ch / 2.0))


def draw_rotated_multiline(
    base_img: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    center_xy: tuple[float, float],
    angle_deg: float = 0.0,
    spacing: int = 5,
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] | None = None,
) -> None:
    tmp = _render_rotated_multiline_layer(
        text,
        font,
        fill,
        angle_deg=angle_deg,
        spacing=spacing,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )
    base_img.alpha_composite(tmp, _multiline_dest_xy(center_xy, tmp.size))


def _fit_font_size(
    text: str,
    font_path: Path,
    max_w: float,
    max_h: float,
    preferred: int,
    min_size: int = 12,
    spacing: int = 5,
) -> tuple[ImageFont.FreeTypeFont, int]:
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for sz in range(preferred, min_size - 1, -1):
        f = ImageFont.truetype(str(font_path), sz)
        bbox = probe.multiline_textbbox((0, 0), text, font=f, align="center", spacing=spacing)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if tw <= max_w and th <= max_h:
            return f, sz
    return ImageFont.truetype(str(font_path), min_size), min_size


def _fit_font_size_in_mask(
    text: str,
    font_path: Path,
    mask: set[tuple[int, int]],
    fallback_center: tuple[float, float],
    max_w: float,
    max_h: float,
    preferred: int,
    *,
    min_size: int = 10,
    spacing: int = 5,
    angle_deg: float = 0.0,
    margin_px: int = 7,
    dx: float = 0.0,
    dy: float = 0.0,
    lock_center: bool = False,
) -> tuple[ImageFont.FreeTypeFont, int, tuple[float, float], bool]:
    """곡선 말풍선 내부 픽셀 마스크를 margin_px만큼 안쪽으로 침식한 안전 영역에
    모든 글자 픽셀이 100% 수납되는 최대 폰트 크기와 최적 중심 좌표, 수납 성공 여부를 계산합니다."""
    if not mask:
        f, sz = _fit_font_size(text, font_path, max_w, max_h, preferred, min_size=min_size, spacing=spacing)
        return f, sz, fallback_center, False

    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    pad = max(12, int(margin_px) + 6)
    ox = min(xs) - pad
    oy = min(ys) - pad
    mw = (max(xs) - min(xs) + 1) + pad * 2
    mh = (max(ys) - min(ys) + 1) + pad * 2

    raw_mask_img = Image.new("L", (mw, mh), 0)
    mpx = raw_mask_img.load()
    for mx, my in mask:
        mpx[mx - ox, my - oy] = 255

    # Erode inward from curved bubble borders & narrow tail neck (fallback smoothly if bubble is tiny)
    eroded_img = raw_mask_img
    for m_try in (int(margin_px), max(4, int(margin_px) - 2), 3, 2, 1):
        if m_try <= 0:
            break
        cand = raw_mask_img.filter(ImageFilter.MinFilter(size=m_try * 2 + 1))
        if cand.getbbox() is not None:
            eroded_img = cand
            break

    eroded_inv = ImageChops.invert(eroded_img)

    # Center naturally inside the widest plump body of the eroded interior (tail is already eroded away)
    if lock_center:
        base_cx, base_cy = fallback_center
    else:
        eb = eroded_img.getbbox()
        if eb is not None:
            ex0, ey0, ex1, ey1 = eb
            epx = eroded_img.load()
            erows: list[tuple[int, int, int]] = []
            for ry in range(ey0, ey1):
                rlo = None
                rhi = None
                for rx in range(ex0, ex1):
                    if epx[rx, ry] > 128:
                        if rlo is None:
                            rlo = rx
                        rhi = rx
                if rlo is not None and rhi is not None:
                    erows.append((ry, rlo, rhi))
            if erows:
                max_erw = max(rhi - rlo + 1 for _, rlo, rhi in erows)
                plump = [r for r in erows if (rhi := r[2]) - (rlo := r[1]) + 1 >= max_erw * 0.42] or erows
                ecx = (min(r[1] for r in plump) + max(r[2] for r in plump)) / 2.0 + ox
                ecy = (min(r[0] for r in plump) + max(r[0] for r in plump)) / 2.0 + oy
                base_cx = ecx + dx
                base_cy = ecy + dy
            else:
                base_cx, base_cy = fallback_center
        else:
            base_cx, base_cy = fallback_center

    offsets = [(0.0, 0.0)] if lock_center else [
        (0.0, 0.0), (0.0, -2.0), (0.0, 2.0), (0.0, -4.0), (0.0, 4.0),
        (-2.0, 0.0), (2.0, 0.0), (-3.0, -2.0), (3.0, -2.0), (-3.0, 2.0), (3.0, 2.0),
    ]
    probe = ImageDraw.Draw(Image.new("L", (10, 10), 0))
    for sz in range(preferred, min_size - 1, -1):
        f = ImageFont.truetype(str(font_path), sz)
        bbox = probe.multiline_textbbox((0, 0), text, font=f, align="center", spacing=spacing)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if tw > max_w or th > max_h:
            continue
        # R30-07: 최종 draw_rotated_multiline과 100% 비트 일치하는 동일 레이어·동일 정수 스냅 좌표로 침식 마스크 누출 검증!
        layer = _render_rotated_multiline_layer(
            text, f, (0, 0, 0, 255), angle_deg=angle_deg, spacing=spacing,
        )
        alpha_full = layer.split()[3]
        ab = alpha_full.getbbox()
        if ab is None:
            return f, sz, (base_cx, base_cy), True
        ax0, ay0, ax1, ay1 = ab
        alpha_crop = alpha_full.crop(ab)
        for ndx, ndy in offsets:
            tcx = base_cx + ndx
            tcy = base_cy + ndy
            dest_x, dest_y = _multiline_dest_xy((tcx, tcy), layer.size)
            px0 = dest_x + ax0 - ox
            py0 = dest_y + ay0 - oy
            px1 = dest_x + ax1 - ox
            py1 = dest_y + ay1 - oy
            if px0 < 0 or py0 < 0 or px1 > mw or py1 > mh:
                continue
            _, max_out = ImageChops.multiply(alpha_crop, eroded_inv.crop((px0, py0, px1, py1))).getextrema()
            if max_out <= 24:
                return f, sz, (tcx, tcy), True

    return ImageFont.truetype(str(font_path), min_size), min_size, (base_cx, base_cy), False


def _find_bottom_frame_y(rgb_img: Image.Image) -> int:
    w, h = rgb_img.size
    px = rgb_img.load()
    bottom_y = h - 38
    for y in range(h - 65, h - 12):
        dark = sum(1 for x in range(80, w - 80) if sum(px[x, y]) < 150)
        if dark > (w - 160) * 0.55:
            bottom_y = y
    return bottom_y


def _solve_perspective_coeffs(
    src_quad: list[tuple[float, float]],
    dst_quad: list[tuple[float, float]],
) -> tuple[float, ...]:
    """Solve 8-coefficient projective transform mapping dst(x,y) -> src(u,v) for PIL.Image.Transform.PERSPECTIVE."""
    matrix = []
    rhs = []
    for (u, v), (x, y) in zip(src_quad, dst_quad):
        matrix.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        rhs.append(u)
        matrix.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        rhs.append(v)
    n = 8
    a = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[piv] = a[piv], a[col]
        denom = a[col][col] or 1e-12
        for j in range(col, n + 1):
            a[col][j] /= denom
        for r in range(n):
            if r != col:
                fac = a[r][col]
                for j in range(col, n + 1):
                    a[r][j] -= fac * a[col][j]
    return tuple(a[i][n] for i in range(n))


def _render_vector_screen_canvas(scr: dict[str, Any], logical_w: int, logical_h: int, default_ink: tuple[int, int, int, int]) -> Image.Image:
    """웹툰 화풍(매트 잉크 선 + 부드러운 스틸블루/크림 팔레트) 2x 슈퍼샘플링 벡터 주식 화면·차트 렌더러."""
    S = 2
    cw, ch = max(40, int(round(logical_w))) * S, max(40, int(round(logical_h))) * S
    bg = tuple(scr.get("bg_rgba", [253, 253, 251, 255]))
    canvas = Image.new("RGBA", (cw, ch), bg)
    d = ImageDraw.Draw(canvas)

    pad_x = int(scr.get("pad_x", max(8, logical_w * 0.07))) * S
    pad_y = int(scr.get("pad_y", max(8, logical_h * 0.07))) * S
    gap = int(scr.get("gap", 8)) * S

    # Measure all stacked items first so vertical layout is centered cleanly
    items: list[tuple[str, Any, int]] = []
    if scr.get("badge"):
        b = scr["badge"]
        fp = resolve_font(b.get("weight", "bold"))
        f = ImageFont.truetype(str(fp), int(round(float(b.get("size", 15)) * S)))
        bb = d.textbbox((0, 0), str(b["text"]), font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        py = int(round(float(b.get("py", 5)) * S))
        px = int(round(float(b.get("px", 14)) * S))
        items.append(("badge", (b, f, tw, th, bb, px, py), th + py * 2))

    if scr.get("search_bar"):
        sb = scr["search_bar"]
        fp = resolve_font(sb.get("weight", "bold"))
        req_sz = int(round(float(sb.get("size", 12)) * S))
        icon_w = int(16 * S)
        f, _ = _fit_font_size(str(sb["text"]), fp, cw - pad_x * 2 - icon_w - 16 * S, ch, req_sz, min_size=9 * S, spacing=3 * S)
        bb = d.textbbox((0, 0), str(sb["text"]), font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        py = int(round(float(sb.get("py", 5)) * S))
        items.append(("search_bar", (sb, f, tw, th, bb, icon_w, py), max(th, int(12 * S)) + py * 2))

    for field, def_sz, def_w in (("title", 18, "bold"), ("value", 32, "bold"), ("subtitle", 12, "regular")):
        if scr.get(field):
            it = scr[field]
            fp = resolve_font(it.get("weight", def_w))
            req_sz = int(round(float(it.get("size", def_sz)) * S))
            f, _ = _fit_font_size(str(it["text"]), fp, cw - pad_x * 2, ch, req_sz, min_size=min(req_sz, 7 * S), spacing=4 * S)
            bb = d.multiline_textbbox((0, 0), str(it["text"]), font=f, align="center", spacing=4 * S)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            items.append(("text", (it, f, tw, th, bb), th))

    chart_cfg = scr.get("chart")
    chart_h = 0
    if chart_cfg:
        chart_h = int(round(float(chart_cfg.get("height", logical_h * 0.34)) * S))
        items.append(("chart", chart_cfg, chart_h))

    total_h = sum(h_i for _, _, h_i in items) + gap * max(0, len(items) - 1)
    y = max(pad_y, int((ch - total_h) / 2.0))

    for kind, payload, h_i in items:
        if kind == "badge":
            b, f, tw, th, bb, px, py = payload
            bw = tw + px * 2
            bx0 = int((cw - bw) / 2.0)
            by0 = y
            rad = int(round(float(b.get("radius", 6)) * S))
            d.rounded_rectangle(
                [bx0, by0, bx0 + bw, by0 + h_i],
                radius=rad,
                fill=tuple(b.get("bg", [39, 60, 88, 255])),
            )
            tx = bx0 + px - bb[0]
            ty = by0 + py - bb[1]
            d.text((tx, ty), str(b["text"]), font=f, fill=tuple(b.get("fill", [255, 255, 255, 255])))
        elif kind == "search_bar":
            sb, f, tw, th, bb, icon_w, py = payload
            bx0 = pad_x
            bx1 = cw - pad_x
            by0 = y
            by1 = y + h_i
            rad = int(round(float(sb.get("radius", 99)) * S))
            d.rounded_rectangle(
                [bx0, by0, bx1, by1],
                radius=rad,
                fill=tuple(sb.get("bg", [241, 244, 248, 255])),
                outline=tuple(sb.get("border", [168, 178, 192, 255])),
                width=max(1, int(1.2 * S)),
            )
            # Crisp vector magnifying glass icon (zero emoji tofu risk!)
            ic_r = int(4.2 * S)
            ic_cx = bx0 + int(11 * S)
            ic_cy = int((by0 + by1) / 2.0) - int(0.8 * S)
            ic_col = tuple(sb.get("icon_rgba", [76, 86, 102, 255]))
            d.ellipse(
                [ic_cx - ic_r, ic_cy - ic_r, ic_cx + ic_r, ic_cy + ic_r],
                outline=ic_col,
                width=max(2, int(1.5 * S)),
            )
            d.line(
                [(ic_cx + int(ic_r * 0.72), ic_cy + int(ic_r * 0.72)), (ic_cx + int(ic_r * 1.55), ic_cy + int(ic_r * 1.55))],
                fill=ic_col,
                width=max(2, int(1.6 * S)),
            )
            tx = bx0 + int(20 * S) - bb[0]
            ty = by0 + (h_i - th) / 2.0 - bb[1]
            d.text((tx, ty), str(sb["text"]), font=f, fill=tuple(sb.get("fill", default_ink)))
        elif kind == "text":
            it, f, tw, th, bb = payload
            tx = (cw - tw) / 2.0 - bb[0]
            ty = y - bb[1]
            d.multiline_text(
                (tx, ty),
                str(it["text"]),
                font=f,
                fill=tuple(it.get("fill", default_ink)),
                align="center",
                spacing=4 * S,
            )
        elif kind == "chart":
            cx0 = pad_x + 4 * S
            cx1 = cw - pad_x - 4 * S
            cy0 = y + 4 * S
            cy1 = y + h_i - 4 * S
            axis_col = tuple(payload.get("axis_rgba", [120, 128, 138, 255]))
            grid_col = tuple(payload.get("grid_rgba", [225, 230, 236, 255]))
            ctype = payload.get("type", "line")

            # Subtle horizontal guides + crisp matte ink L-axis matching webtoon style
            for frac in (0.25, 0.5, 0.75):
                gy = int(cy0 + (cy1 - cy0) * frac)
                d.line([(cx0, gy), (cx1, gy)], fill=grid_col, width=max(1, S // 2))
            if payload.get("axes", True):
                d.line([(cx0, cy0), (cx0, cy1), (cx1, cy1)], fill=axis_col, width=int(1.6 * S))

            if ctype == "candles":
                bars = payload.get("bars") or []
                if bars:
                    lo = min(b[2] for b in bars)
                    hi = max(b[1] for b in bars)
                    span = max(1e-6, hi - lo)
                    up_c = tuple(payload.get("up_rgba", [204, 78, 56, 255]))
                    dn_c = tuple(payload.get("down_rgba", [50, 98, 152, 255]))
                    ink_c = (28, 25, 23, 215)
                    inner_w = (cx1 - cx0) - 10 * S
                    step = inner_w / max(1, len(bars))
                    bw = max(4 * S, int(step * 0.54))
                    def _py(val: float) -> float:
                        return cy1 - 6 * S - ((val - lo) / span) * max(1.0, (cy1 - cy0 - 12 * S))
                    for bi, (bo, bh, bl, bc) in enumerate(bars):
                        mx = cx0 + 5 * S + bi * step + step * 0.5
                        col = up_c if bc >= bo else dn_c
                        d.line([(mx, _py(bh)), (mx, _py(bl))], fill=ink_c, width=max(2, int(1.3 * S)))
                        y_top = min(_py(bo), _py(bc))
                        y_bot = max(_py(bo), _py(bc))
                        if y_bot - y_top < 2 * S:
                            y_bot = y_top + 2 * S
                        d.rectangle(
                            [mx - bw / 2, y_top, mx + bw / 2, y_bot],
                            fill=col,
                            outline=ink_c,
                            width=max(1, int(1.1 * S)),
                        )
            else:
                pts_norm = payload.get("points") or [0.82, 0.78, 0.52, 0.60, 0.66, 0.44, 0.48, 0.34, 0.14]
                line_c = tuple(payload.get("color", [46, 94, 148, 255]))
                fill_c = tuple(payload.get("area_rgba", [line_c[0], line_c[1], line_c[2], 36]))
                lw = int(round(float(payload.get("line_width", 3.2)) * S))
                coords: list[tuple[float, float]] = []
                inner_w = (cx1 - cx0) - 14 * S
                inner_h = (cy1 - cy0) - 12 * S
                for pi, v in enumerate(pts_norm):
                    px_i = cx0 + 7 * S + (pi / max(1, len(pts_norm) - 1)) * inner_w
                    py_i = cy1 - 6 * S - float(v) * inner_h
                    coords.append((px_i, py_i))
                if len(coords) >= 2:
                    if payload.get("area", True):
                        # Blend soft tint cleanly against screen bg (PIL Draw.polygon overwrites alpha on RGBA!)
                        alpha_f = float(payload.get("area_alpha", 0.14))
                        tint_c = (
                            int(round(bg[0] * (1.0 - alpha_f) + line_c[0] * alpha_f)),
                            int(round(bg[1] * (1.0 - alpha_f) + line_c[1] * alpha_f)),
                            int(round(bg[2] * (1.0 - alpha_f) + line_c[2] * alpha_f)),
                            255,
                        )
                        poly_area = coords + [(coords[-1][0], cy1 - 2 * S), (coords[0][0], cy1 - 2 * S)]
                        d.polygon(poly_area, fill=tint_c)
                    d.line(coords, fill=line_c, width=lw, joint="curve")
                    if payload.get("arrow", True):
                        x1, y1 = coords[-2]
                        x2, y2 = coords[-1]
                        ang = math.atan2(y2 - y1, x2 - x1)
                        alen = 10.5 * S
                        awid = 0.48
                        tip = (x2 + math.cos(ang) * 3 * S, y2 + math.sin(ang) * 3 * S)
                        p1 = (tip[0] - alen * math.cos(ang - awid), tip[1] - alen * math.sin(ang - awid))
                        p2 = (tip[0] - alen * math.cos(ang + awid), tip[1] - alen * math.sin(ang + awid))
                        d.polygon([tip, p1, p2], fill=line_c)
        y += h_i + gap

    return canvas.resize((max(40, int(round(logical_w))), max(40, int(round(logical_h)))), Image.LANCZOS)


def letter_comic(input_path: Path, spec: dict[str, Any], output_path: Path) -> dict[str, Any]:
    raw_rgb = Image.open(input_path).convert("RGB")
    img = raw_rgb.convert("RGBA")
    draw = ImageDraw.Draw(img)
    w, h = img.size

    comic_font = resolve_font("comic")
    bold_font = resolve_font("bold")
    reg_font = resolve_font("regular")
    default_ink = tuple(spec.get("ink_rgba", [28, 25, 23, 255]))

    applied_bubbles = []
    for idx, b in enumerate(spec.get("bubbles", []), start=1):
        text = str(b["text"])
        wipe_mode = b.get("wipe_mode", "flood")
        fill_bg = tuple(b.get("bg_rgba", [255, 255, 255, 255]))
        ink = tuple(b.get("ink_rgba", default_ink))
        spacing = int(b.get("spacing", 6))
        preferred_size = int(b.get("font_size", 21))
        font_p = resolve_font(b.get("weight", "comic"))

        mask_for_fit: set[tuple[int, int]] | None = None
        if wipe_mode == "flood":
            seed = tuple(b["seed"])
            mask, body_box = _flood_bubble_interior(
                raw_rgb,
                seed,
                white_thresh=int(b.get("white_thresh", 225)),
                max_radius=int(b.get("max_radius", 240)),
            )
            mask_for_fit = mask
            px_rgba = img.load()
            for mx, my in mask:
                px_rgba[mx, my] = fill_bg
            bx0, by0, bx1, by1 = body_box
            cx = (bx0 + bx1) / 2.0 + float(b.get("dx", 0))
            cy = (by0 + by1) / 2.0 + float(b.get("dy", 0))
            max_w = (bx1 - bx0) * float(b.get("width_ratio", 0.84))
            max_h = (by1 - by0) * float(b.get("height_ratio", 0.78))
        elif wipe_mode == "rect":
            rx0, ry0, rx1, ry1 = b["rect"]
            draw.rectangle([rx0, ry0, rx1, ry1], fill=fill_bg)
            cx = (rx0 + rx1) / 2.0 + float(b.get("dx", 0))
            cy = (ry0 + ry1) / 2.0 + float(b.get("dy", 0))
            max_w = (rx1 - rx0) * 0.92
            max_h = (ry1 - ry0) * 0.88
        else:  # none (already blank bubble, explicit center & box)
            cx, cy = b["center"]
            max_w = float(b.get("max_w", 240))
            max_h = float(b.get("max_h", 90))

        explicit_center = bool(b.get("center"))
        if explicit_center:
            cx, cy = b["center"]

        angle_deg = float(b.get("angle", 0.0))
        mask_fit_ok = True
        if mask_for_fit is not None and b.get("mask_fit", True):
            margin_px = int(b.get("margin_px", 7))
            min_sz = int(b.get("min_size", 10))
            font_obj, used_sz, (cx, cy), mask_fit_ok = _fit_font_size_in_mask(
                text,
                font_p,
                mask_for_fit,
                (cx, cy),
                max_w,
                max_h,
                preferred_size,
                min_size=min_sz,
                spacing=spacing,
                angle_deg=angle_deg,
                margin_px=margin_px,
                dx=float(b.get("dx", 0)),
                dy=float(b.get("dy", 0)),
                lock_center=explicit_center,
            )
            if not mask_fit_ok and not b.get("allow_overflow", False):
                raise ValueError(
                    f"Bubble #{idx} text exceeds eroded bubble mask even at min_size={min_sz} "
                    f"(margin_px={margin_px}): {text!r}"
                )
        else:
            font_obj, used_sz = _fit_font_size(
                text,
                font_p,
                max_w,
                max_h,
                preferred_size,
                min_size=int(b.get("min_size", 10)),
                spacing=spacing,
            )
        draw_rotated_multiline(img, text, font_obj, ink, (cx, cy), angle_deg=angle_deg, spacing=spacing)
        applied_bubbles.append({"idx": idx, "size": used_sz, "center": [round(cx, 1), round(cy, 1)], "mask_fit_ok": mask_fit_ok})

    # Optional crisp prop labels (phones, buttons, popups — supports feathered seamless blending & gradient)
    for lb in spec.get("labels", []):
        feather_px = float(lb.get("feather_px", 0.0))
        if "polygon" in lb:
            pts = [tuple(pt) for pt in lb["polygon"]]
            mask_poly = Image.new("L", (w, h), 0)
            ImageDraw.Draw(mask_poly).polygon(pts, fill=255)
            if feather_px > 0:
                mask_poly = mask_poly.filter(ImageFilter.GaussianBlur(radius=feather_px))
            patch_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            pd = ImageDraw.Draw(patch_layer)
            if "gradient" in lb:
                c0, c1 = lb["gradient"]
                ys = [p[1] for p in pts]
                xs = [p[0] for p in pts]
                gy0, gy1 = max(0, int(min(ys)) - 4), min(h - 1, int(max(ys)) + 4)
                gx0, gx1 = max(0, int(min(xs)) - 4), min(w - 1, int(max(xs)) + 4)
                span = max(1, gy1 - gy0)
                for y in range(gy0, gy1 + 1):
                    t = (y - gy0) / span
                    col = tuple(int(round(c0[i] * (1.0 - t) + c1[i] * t)) for i in range(4))
                    pd.line([(gx0, y), (gx1, y)], fill=col)
            else:
                bg = tuple(lb["bg_rgba"]) if "bg_rgba" in lb else img.getpixel(tuple(lb["bg_sample"]))
                pd.rectangle([0, 0, w, h], fill=bg)
            img.paste(patch_layer, (0, 0), mask_poly)
        elif "rect" in lb:
            bg = tuple(lb["bg_rgba"]) if "bg_rgba" in lb else img.getpixel(tuple(lb["bg_sample"]))
            if feather_px > 0:
                mask_rect = Image.new("L", (w, h), 0)
                ImageDraw.Draw(mask_rect).rectangle(lb["rect"], fill=255)
                mask_rect = mask_rect.filter(ImageFilter.GaussianBlur(radius=feather_px))
                patch_layer = Image.new("RGBA", (w, h), bg)
                img.paste(patch_layer, (0, 0), mask_rect)
            else:
                draw.rectangle(lb["rect"], fill=bg)
        for item in lb.get("texts", []):
            fp = resolve_font(item.get("weight", "bold"))
            fobj = ImageFont.truetype(str(fp), int(item["size"]))
            draw_rotated_multiline(
                img,
                str(item["text"]),
                fobj,
                tuple(item.get("fill", default_ink)),
                tuple(item["center"]),
                angle_deg=float(item.get("angle", 0.0)),
                spacing=int(item.get("spacing", 4)),
                stroke_width=int(item.get("stroke_width", 0)),
                stroke_fill=tuple(item["stroke_fill"]) if "stroke_fill" in item else None,
            )

    # Vector Stock-UI & Chart Screens (blank screens in raw art -> 100% crisp webtoon-style vector text & charts!)
    applied_screens = 0
    for scr in spec.get("screens", []):
        bg = tuple(scr.get("bg_rgba", [253, 253, 251, 255]))
        if "quad" in scr:
            # 4 corners: [top-left, top-right, bottom-right, bottom-left]
            dst_quad = [(float(p[0]), float(p[1])) for p in scr["quad"]]
            top_w = math.hypot(dst_quad[1][0] - dst_quad[0][0], dst_quad[1][1] - dst_quad[0][1])
            bot_w = math.hypot(dst_quad[2][0] - dst_quad[3][0], dst_quad[2][1] - dst_quad[3][1])
            lft_h = math.hypot(dst_quad[3][0] - dst_quad[0][0], dst_quad[3][1] - dst_quad[0][1])
            rgt_h = math.hypot(dst_quad[2][0] - dst_quad[1][0], dst_quad[2][1] - dst_quad[1][1])
            lw = max(40, int(round((top_w + bot_w) / 2.0)))
            lh = max(40, int(round((lft_h + rgt_h) / 2.0)))
            ui_img = _render_vector_screen_canvas(scr, lw, lh, default_ink)
            # Pad 4px with screen bg so BICUBIC perspective sampling NEVER pulls dark edge pixels!
            pad_b = 4
            ui_padded = Image.new("RGBA", (lw + pad_b * 2, lh + pad_b * 2), bg)
            ui_padded.paste(ui_img, (pad_b, pad_b))
            src_quad = [
                (float(pad_b), float(pad_b)),
                (float(lw + pad_b), float(pad_b)),
                (float(lw + pad_b), float(lh + pad_b)),
                (float(pad_b), float(lh + pad_b)),
            ]
            coeffs = _solve_perspective_coeffs(src_quad, dst_quad)
            warped = ui_padded.transform((w, h), Image.Transform.PERSPECTIVE, coeffs, resample=Image.BICUBIC)
            mask = Image.new("L", (w, h), 0)
            ImageDraw.Draw(mask).polygon(dst_quad, fill=255)
            feather_px = float(scr.get("feather_px", 0.6))
            if feather_px > 0:
                mask = mask.filter(ImageFilter.GaussianBlur(radius=feather_px))
            img.paste(warped, (0, 0), mask)
            applied_screens += 1
        elif "rect" in scr:
            rx0, ry0, rx1, ry1 = [int(round(v)) for v in scr["rect"]]
            lw, lh = max(40, rx1 - rx0), max(40, ry1 - ry0)
            ui_img = _render_vector_screen_canvas(scr, lw, lh, default_ink)
            rad = int(scr.get("corner_radius", 0))
            mask = Image.new("L", (lw, lh), 0)
            if rad > 0:
                ImageDraw.Draw(mask).rounded_rectangle([0, 0, lw - 1, lh - 1], radius=rad, fill=255)
            else:
                ImageDraw.Draw(mask).rectangle([0, 0, lw - 1, lh - 1], fill=255)
            img.paste(ui_img, (rx0, ry0), mask)
            applied_screens += 1
        elif "seed" in scr:
            mask_pts, bbox = _flood_bubble_interior(
                raw_rgb,
                tuple(scr["seed"]),
                white_thresh=int(scr.get("white_thresh", 220)),
                max_radius=int(scr.get("max_radius", 260)),
                rectangular_walls=bool(scr.get("rectangular_walls", True)),
            )
            bx0, by0, bx1, by1 = bbox
            lw, lh = max(40, bx1 - bx0 + 1), max(40, by1 - by0 + 1)
            ui_img = _render_vector_screen_canvas(scr, lw, lh, default_ink)
            # Clip cleanly strictly inside the flood-filled interior mask (never overwrites ink border!)
            # Fill full_ui with screen background `bg` (NOT (0,0,0,0)!) so callout pointer tails and
            # inclusive edge pixels stay seamless screen-white instead of turning pure black.
            bg = tuple(scr.get("bg_rgba", [254, 254, 252, 255]))
            full_ui = Image.new("RGBA", (w, h), bg)
            full_ui.paste(ui_img, (bx0, by0))
            mask = Image.new("L", (w, h), 0)
            mpx = mask.load()
            for mx, my in mask_pts:
                mpx[mx, my] = 255
            img.paste(full_ui, (0, 0), mask)
            applied_screens += 1

    # Mandatory vector footer outside bottom border (zero broken jamo!)
    footer_text = spec.get("footer")
    if footer_text:
        frame_y = _find_bottom_frame_y(raw_rgb)
        margin_top = frame_y + 3
        bg_foot = img.getpixel((36, min(h - 5, margin_top + 12)))
        draw.rectangle([0, margin_top, w, h], fill=bg_foot)
        ff = ImageFont.truetype(str(reg_font), int(spec.get("footer_size", 14)))
        bbox = draw.textbbox((0, 0), str(footer_text), font=ff)
        fw, fh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        # Align footer flush with outer right panel border (fallback w - 28)
        raw_px = raw_rgb.load()
        probe_y = max(20, frame_y - 40)
        right_edge = w - 28
        for rx in range(w - 6, w // 2, -1):
            r0, g0, b0 = raw_px[rx, probe_y]
            if (r0 + g0 + b0) / 3.0 < 120:
                right_edge = rx
                break
        fx = right_edge - fw
        fy = margin_top + (h - margin_top - fh) / 2.0 - bbox[1] - 1
        draw.text((fx, fy), str(footer_text), font=ff, fill=tuple(spec.get("footer_rgba", [76, 82, 92, 255])))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_rgb = img.convert("RGB")
    if output_path.suffix.lower() in (".jpg", ".jpeg"):
        out_rgb.save(output_path, "JPEG", quality=95, subsampling=0)
    else:
        out_rgb.save(output_path)

    return {
        "input": str(input_path),
        "output": str(output_path),
        "comic_font": comic_font.name,
        "bold_font": bold_font.name,
        "reg_font": reg_font.name,
        "bubbles_lettered": len(applied_bubbles),
        "screens_rendered": applied_screens,
        "bubbles": applied_bubbles,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="6컷 웹툰 말풍선·소품·푸터 TTF 식자 후처리 도구")
    ap.add_argument("--input", required=True, help="원화 이미지 경로 (빈 말풍선 또는 초안 포함)")
    ap.add_argument("--spec", required=True, help="식자 명세 JSON 경로")
    ap.add_argument("--output", required=True, help="최종 출력 이미지 경로")
    ap.add_argument(
        "--skip-story-gate",
        action="store_true",
        help="자동 스토리·정보나열 품질 게이트(validate_comic_spec) 생략 (레거시 전용)",
    )
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    if not args.skip_story_gate:
        from validate_comic_spec import validate_comic_spec  # type: ignore

        errs = validate_comic_spec(spec)
        if errs:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "six-cut-satire-comic 품질 게이트 반려 (정보 나열·숫자 과다·AI 교훈 엔딩 금지)",
                        "errors": errs,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                file=sys.stderr,
            )
            return 2
    info = letter_comic(Path(args.input), spec, Path(args.output))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
