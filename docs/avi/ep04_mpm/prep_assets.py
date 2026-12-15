#!/usr/bin/env python3
"""ep04 자산 준비 — 리포 밖 자료 (우리 데이터 장면 · 원판 렌더 · 꾸밈 그림) 를 <편>/assets/ 로 모은다.

  python3 -I prep_assets.py --scenes-dir <s14 · s17 · s20 폴더> --render-dir <원판 렌더 폴더> --illus-dir <꾸밈 그림 폴더> [--ep <편 폴더>]

- 원본은 sha256 으로 대조한다 (다르면 멈춘다 · 자료가 바뀌었으면 이 표를 먼저 고치고 sources.md 에 적는다).
- 데이터 장면의 끝 그림 (무손실 PNG = 클립 마지막 장) 을 내용 상자 CROP (build_scenes.py 와 같은 값) 으로 잘라 렌더러의 바탕으로 쓴다
  → preview_overlay.py 가 같은 자리에 움직이는 클립을 얹는다 (클립이 끝나면 같은 그림이 이어진다).
- 꾸밈 그림 (AI 생성) 은 펠릿 둘레만 잘라 가장자리를 종이 결로 흐리게 한다 (화면 표지 '일러스트 (AI 생성)' 은 build_scenes.py).
- assets/ 는 .gitignore (docs/avi/**/assets/) — 리포에 들어가지 않는다.  MANIFEST.json = 이름 · 크기 · sha256 · 원본 sha256.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CROP = (196, 90, 1528, 840)     # = build_scenes.CROP
DISC_SCALE = 0.42               # = build_scenes._DISC_S (렌더러가 다시 줄이지 않게 미리 줄인다)
PELLET_SCALE = 0.42

# 원본 이름 → sha256 (12-08 · 12-07 산출물 · sources.md §4)
# s20 두 줄 = 12-15 S4 Q8 다시 렌더 (표지 '개발 자료 · 판정에 쓰지 않음' · 옛 판 85aa0c78… · 2d8347ac… 는 거부된다)
# s17 두 줄 = 12-15 S4 r2 Q-B 다시 렌더 (출처 줄 끝 '되튐 = 검증 전 값' · 옛 판 cedf9f21… · 5489eb5e… 는 거부된다)
EXPECTED = {
    "s14_two_methods.mp4": "eaab69d9f13a413bb19b8122924752d81da3bfcc296d6e401c7db4bb43996ee9",
    "s17_press_release.mp4": "dd2cef95170c15acb9c05527ff31049160ab3250d92acf353a07aa9f7acf7ce2",
    "s20_3d_section.mp4": "d21d08eec798f89247a72128af3a831521f801dce8ac9ae8b2f75958ca51eb35",
    "s14_key3_end.png": "65b84ee0bc92c9f9619aaf13f7849c2f2edd629294790b699180f9c558114739",
    "s17_key3_end.png": "9785a2e0bb6986fc1143e2e826ce27a2f45397796090b49b93c5924b5cce3ee6",
    "s20_3d_key3_unload.png": "893dd808234c964cbf0355c69f89d585894de569ddbf67689ac3dc2cd33d0ed0",
    "a_press_release_1080p.mp4": "6770119f229d50acc2cd8d647d6b337514c65ad6e43eb43c932d235f6c95dd97",
    "a_still_end.png": "cd520ab9b5eeeab608b364e9cbdd7af2fb2a2d3d1edb5a14b5cdc34eac1e4b3a",
    "A_pellet_thumb_nanobanana.png": "0b37cfb17ac2260d827d7c3ed52bbac9d26ee1c43f3dca2c6cedbc842d96ea01",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def src(folder, name):
    p = os.path.join(folder, name)
    if not os.path.isfile(p):
        raise SystemExit(f"없음: {name} ({folder})")
    got = sha256(p)
    if got != EXPECTED[name]:
        raise SystemExit(f"sha256 다름: {name} — 자료가 바뀌었다 (EXPECTED 와 sources.md 를 먼저 고친다)")
    return p


def crop_png(inp, out):
    from PIL import Image
    im = Image.open(inp).convert("RGB")
    if im.size != (1920, 1080):
        raise SystemExit(f"크기 {im.size} — 1920×1080 데이터 장면이 아니다: {inp}")
    x, y, w, h = CROP
    im.crop((x, y, x + w, y + h)).save(out)


def pellet(inp, out):
    """펠릿 둘레만 잘라 타원 가장자리를 투명하게 (종이 위에 놓이게)."""
    import numpy as np
    from PIL import Image
    im = Image.open(inp).convert("RGB")
    box = (1450, 400, 2500, 1250)
    c = np.asarray(im.crop(box), np.float32)
    h, w = c.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip((1.0 - r) / 0.25, 0.0, 1.0)
    rgba = Image.fromarray(np.dstack([c, a * 255.0]).astype(np.uint8), "RGBA")
    rgba.resize((int(round(w * PELLET_SCALE)), int(round(h * PELLET_SCALE))), Image.LANCZOS).save(out)


def shrink(inp, out, k):
    from PIL import Image
    im = Image.open(inp).convert("RGB")
    im.resize((int(round(im.width * k)), int(round(im.height * k))), Image.LANCZOS).save(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenes-dir", required=True, help="s14 · s17 · s20 클립과 끝 그림이 있는 폴더")
    ap.add_argument("--render-dir", required=True, help="원판 하나 렌더 (a_press_release_1080p.mp4 · a_still_end.png)")
    ap.add_argument("--illus-dir", required=True, help="꾸밈 그림 (A_pellet_thumb_nanobanana.png)")
    ap.add_argument("--ep", default=HERE)
    a = ap.parse_args(argv)
    out = os.path.join(a.ep, "assets")
    os.makedirs(out, exist_ok=True)
    made = {}
    for name in ("s14_two_methods.mp4", "s17_press_release.mp4", "s20_3d_section.mp4"):
        shutil.copyfile(src(a.scenes_dir, name), os.path.join(out, name))
        made[name] = name
    for name, dst in (("s14_key3_end.png", "s14_end_crop.png"), ("s17_key3_end.png", "s17_end_crop.png"),
                      ("s20_3d_key3_unload.png", "s20_end_crop.png")):
        crop_png(src(a.scenes_dir, name), os.path.join(out, dst))
        made[dst] = name
    shutil.copyfile(src(a.render_dir, "a_press_release_1080p.mp4"), os.path.join(out, "a_press_release_1080p.mp4"))
    made["a_press_release_1080p.mp4"] = "a_press_release_1080p.mp4"
    shrink(src(a.render_dir, "a_still_end.png"), os.path.join(out, "disc_end.png"), DISC_SCALE)
    made["disc_end.png"] = "a_still_end.png"
    pellet(src(a.illus_dir, "A_pellet_thumb_nanobanana.png"), os.path.join(out, "pellet_illus.png"))
    made["pellet_illus.png"] = "A_pellet_thumb_nanobanana.png"
    man = []
    for dst, orig in sorted(made.items()):
        p = os.path.join(out, dst)
        man.append(dict(name=dst, bytes=os.path.getsize(p), sha256=sha256(p), source=orig, source_sha256=EXPECTED[orig]))
    with open(os.path.join(out, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(dict(crop=list(CROP), files=man), f, ensure_ascii=False, indent=1)
    for m in man:
        print(f"{m['name']:28s} {m['bytes']:>9d}  {m['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
