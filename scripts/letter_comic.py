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

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
        bx_min = min(r[1] for r in body_rows)
        bx_max = max(r[2] for r in body_rows)
    else:
        bx_min, by_min, bx_max, by_max = x0, y0, x1, y1

    return safe_wipe, (bx_min, by_min, bx_max, by_max)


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
    canvas_w, canvas_h = 560, 260
    tmp = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.multiline_textbbox((0, 0), text, font=font, align="center", spacing=spacing, stroke_width=stroke_width)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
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
    cx, cy = center_xy
    base_img.alpha_composite(tmp, (int(round(cx - canvas_w / 2.0)), int(round(cy - canvas_h / 2.0))))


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


def _find_bottom_frame_y(rgb_img: Image.Image) -> int:
    w, h = rgb_img.size
    px = rgb_img.load()
    bottom_y = h - 38
    for y in range(h - 65, h - 12):
        dark = sum(1 for x in range(80, w - 80) if sum(px[x, y]) < 150)
        if dark > (w - 160) * 0.55:
            bottom_y = y
    return bottom_y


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

        if wipe_mode == "flood":
            seed = tuple(b["seed"])
            mask, body_box = _flood_bubble_interior(
                raw_rgb,
                seed,
                white_thresh=int(b.get("white_thresh", 225)),
                max_radius=int(b.get("max_radius", 240)),
            )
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

        if b.get("center"):
            cx, cy = b["center"]

        font_obj, used_sz = _fit_font_size(text, font_p, max_w, max_h, preferred_size, spacing=spacing)
        draw_rotated_multiline(img, text, font_obj, ink, (cx, cy), angle_deg=float(b.get("angle", 0.0)), spacing=spacing)
        applied_bubbles.append({"idx": idx, "size": used_sz, "center": [round(cx, 1), round(cy, 1)]})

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
        fx = w - 28 - fw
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
        "bubbles": applied_bubbles,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="6컷 웹툰 말풍선·소품·푸터 TTF 식자 후처리 도구")
    ap.add_argument("--input", required=True, help="원화 이미지 경로 (빈 말풍선 또는 초안 포함)")
    ap.add_argument("--spec", required=True, help="식자 명세 JSON 경로")
    ap.add_argument("--output", required=True, help="최종 출력 이미지 경로")
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    info = letter_comic(Path(args.input), spec, Path(args.output))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
