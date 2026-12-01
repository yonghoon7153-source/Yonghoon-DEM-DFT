#!/usr/bin/env python3
"""avi_watch -- local "watch-video": one video -> keyframes + contact sheets +
local transcript + measured style numbers -> one evidence Markdown + one JSON.

Local stand-in for the account's watch-video plugin (ffmpeg keyframes +
faster-whisper transcript + markdown evidence bundle), which is not loaded in
cloud sessions.  Everything runs on this machine:
  * ffmpeg / ffprobe -- frames, audio, EBU R128 loudness (ebur128 filter)
  * the detectors next to this file, with the thresholds of the 11-25
    reference set (so the numbers are comparable):
      ref_framestats.py (frame differences, 320x180)   ref_scenes.py (scenes,
      caption segments, content events at 0.15 and 0.03)   audio_measure.py
      (levels, pauses, F0, music bed; 16 kHz stereo, rel-db 14)
      ref_rate_pauses.py (syllable rate, sentence-end pauses)   korean_text.py
  * faster-whisper in a separate venv (--whisper-python), CPU, int8, local
    model directory (--asr-model).  That process runs with HF_HUB_OFFLINE=1.
Nothing is uploaded anywhere.  Put --out-dir OUTSIDE the repo: frames, audio
and transcripts of other people's videos stay there; only measured numbers
and short style notes go into README files.

Caption text = ASR words assigned to the burned-in caption windows (word
midpoint inside [t0, t1) after removing the word-time lag that best keeps the
caption boundaries out of words; a word up to 0.6 s before a caption that
follows a caption-free gap goes to that caption).  Short captions whose box is
too narrow for ref_scenes' centre test are re-checked at full resolution.
The 11-25 set read the captions by eye; re-measuring its R3 with this tool
gives the same windows and a caption-text CER of 2.6 % against that reading.

Usage
  python3 -I avi_watch.py VIDEO --out-dir DIR [--label NAME]
      [--asr on|off] [--whisper-python PY] [--asr-model DIR] [--lang ko]
      [--asr-threads 4] [--beam 5] [--sheet-step 1] [--panels]
      [--script scenes.json|lines.txt [--script-timing timing.json]]
      [--keep-wav] [--reuse-asr] [--gap-min 3.0]
  python3 -I avi_watch.py --selftest [--with-asr --whisper-python PY --asr-model DIR]
  (internal, run by the venv python)
      PY -I avi_watch.py _asr WAV16K --model DIR --out asr.json [--lang ko]
Environment defaults: AVI_WHISPER_PYTHON, AVI_WHISPER_MODEL.
"""
import argparse
import bisect
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

TOOL_VERSION = "avi_watch 1.0 (2026-12-01)"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CAP_BAND = (0.80, 0.99)          # caption crop band (fractions of H) for box geometry
CONTENT_CAP_CUT = 0.84           # rows below this are the caption band (excluded from content stats)
GAP_MIN = 3.0                    # caption-free gap that counts as a chapter boundary (11-25)


# ----------------------------------------------------------------- helpers
def sh(cmd, capture=False, check=True, env=None, nice=15):
    full = (["nice", "-n", str(nice)] if nice is not None else []) + [str(c) for c in cmd]
    r = subprocess.run(full, capture_output=capture, text=True if capture else None, env=env)
    if check and r.returncode != 0:
        tail = (r.stderr or "")[-1500:] if capture else ""
        raise RuntimeError(f"rc={r.returncode}: {' '.join(full[:8])} ...\n{tail}")
    return r


def run_tool(name, args, nice=15):
    return sh([sys.executable, "-I", os.path.join(HERE, name)] + list(args), capture=True, nice=nice)


def pct(a, q, nd=3):
    import numpy as np
    a = [x for x in a if x is not None]
    return round(float(np.percentile(a, q)), nd) if len(a) else None


def stats(a, nd=3):
    import numpy as np
    a = [x for x in a if x is not None]
    if not a:
        return dict(n=0)
    return dict(n=len(a), median=pct(a, 50, nd), p10=pct(a, 10, nd), p90=pct(a, 90, nd),
                min=round(float(min(a)), nd), max=round(float(max(a)), nd), mean=round(float(np.mean(a)), nd))


def font(sz):
    from PIL import ImageFont
    for idx in (1, 0, 2, 3):          # index 1 = KR in the Noto CJK collection
        try:
            return ImageFont.truetype(FONT, sz, index=idx)
        except Exception:
            continue
    return ImageFont.load_default()


def mmss(t):
    m, s = divmod(max(t, 0.0), 60)
    return f"{int(m)}:{s:04.1f}"


def probe(video):
    r = sh(["ffprobe", "-v", "error", "-show_entries",
            "format=duration,bit_rate:format_tags=title,artist,date,comment:"
            "stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of", "json", video], capture=True)
    d = json.loads(r.stdout)
    fmt = d.get("format", {})
    out = dict(duration_s=round(float(fmt.get("duration", 0) or 0), 3),
               bit_rate=int(fmt.get("bit_rate", 0) or 0), tags=fmt.get("tags", {}))
    for s in d.get("streams", []):
        if s.get("codec_type") == "video" and "video" not in out:
            num, den = (s.get("r_frame_rate") or "30/1").split("/")
            out["video"] = dict(codec=s.get("codec_name"), w=int(s["width"]), h=int(s["height"]),
                                fps=round(float(num) / float(den or 1), 3))
        elif s.get("codec_type") == "audio" and "audio" not in out:
            out["audio"] = dict(codec=s.get("codec_name"), sr=int(s.get("sample_rate") or 0),
                                ch=int(s.get("channels") or 0))
    return out


def loudness(path, ss=None, t=None):
    """EBU R128 via ffmpeg ebur128 (integrated, LRA, true peak)."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-threads", "2"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", path]
    if t is not None:
        cmd += ["-t", f"{t:.3f}"]
    cmd += ["-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]
    r = sh(cmd, capture=True, check=False)
    txt = r.stderr or ""
    k = txt.rfind("Summary:")
    s = txt[k:] if k >= 0 else ""

    def grab(pat):
        m = re.search(pat, s)
        if not m:
            return None
        v = m.group(1)
        return float("-inf") if "inf" in v else float(v)
    return dict(I_lufs=grab(r"I:\s+(-?inf|-?\d+(?:\.\d+)?)\s+LUFS"),
                LRA_lu=grab(r"LRA:\s+(-?\d+(?:\.\d+)?)\s+LU\b"),
                TP_dbtp=grab(r"Peak:\s+(-?inf|-?\d+(?:\.\d+)?)\s+dBFS"))


def frames_at(video, idxs, crop=None, scale_w=None, src_wh=None):
    """Yield (frame_index, HxWx3 uint8) for the given frame numbers, one decode pass."""
    import numpy as np
    idxs = sorted(set(int(i) for i in idxs if i >= 0))
    if not idxs:
        return
    W, H = src_wh
    vf = "select='" + "+".join(f"eq(n\\,{i})" for i in idxs) + "'"
    ow, oh = W, H
    if crop:
        cx, cy, cw, chh = [int(v) for v in crop]
        vf += f",crop={cw}:{chh}:{cx}:{cy}"
        ow, oh = cw, chh
    if scale_w and scale_w != ow:
        nh = max(2, int(round(oh * scale_w / ow / 2.0)) * 2)
        vf += f",scale={scale_w}:{nh}:flags=area"
        ow, oh = scale_w, nh
    vf += ",format=rgb24"
    fd, script = tempfile.mkstemp(suffix=".txt", prefix="avw_sel_")
    with os.fdopen(fd, "w") as fh:
        fh.write(vf)
    cmd = ["nice", "-n", "15", "ffmpeg", "-v", "error", "-threads", "2", "-i", video,
           "-filter_script:v", script, "-fps_mode", "vfr", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = ow * oh * 3
    try:
        for i in idxs:
            buf = p.stdout.read(fs)
            if len(buf) < fs:
                break
            yield i, np.frombuffer(buf, np.uint8).reshape(oh, ow, 3)
    finally:
        p.stdout.close()
        p.wait()
        os.unlink(script)


def tile(items, out, cols=4, label_h=24, bg=(255, 255, 255), fsz=16):
    """items = [(PIL.Image, label)] -> one JPG sheet."""
    from PIL import Image, ImageDraw
    if not items:
        return None
    w = max(im.width for im, _ in items)
    h = max(im.height for im, _ in items)
    cols = max(1, min(cols, len(items)))
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 4), rows * (h + label_h + 4)), bg)
    dr = ImageDraw.Draw(sheet)
    f = font(fsz)
    for k, (im, lab) in enumerate(items):
        x, y = (k % cols) * (w + 4), (k // cols) * (h + label_h + 4)
        sheet.paste(im, (x, y + label_h))
        dr.text((x + 4, y + 2), lab, fill=(200, 0, 0), font=f)
    sheet.save(out, quality=84)
    return out


# ----------------------------------------------------------------- frames / sheets
def interval_sheets(video, prefix, step=1.0, cols=8, rows=6, cw=240):
    """1-s style contact sheets (port of the 11-25 sheet1s.py)."""
    from PIL import Image, ImageDraw
    ch = int(round(cw * 9 / 16))
    tmp = tempfile.mkdtemp(prefix="avw_s1_", dir=os.path.dirname(os.path.abspath(prefix)))
    sh(["ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf",
        f"fps=1/{step},scale={cw}:{ch}:flags=area", "-q:v", "3", "-y", os.path.join(tmp, "f_%05d.jpg")])
    files = sorted(os.listdir(tmp))
    lab, f = 18, font(14)
    per = cols * rows
    outs = []
    for k in range(0, len(files), per):
        sheet = Image.new("RGB", (cols * (cw + 2), rows * (ch + lab + 2)), (255, 255, 255))
        dr = ImageDraw.Draw(sheet)
        for j, fn in enumerate(files[k:k + per]):
            t = (k + j) * step
            x, y = (j % cols) * (cw + 2), (j // cols) * (ch + lab + 2)
            sheet.paste(Image.open(os.path.join(tmp, fn)).convert("RGB"), (x, y + lab))
            dr.text((x + 3, y + 1), f"{mmss(t)}  ({t:.0f}s)", fill=(200, 0, 0), font=f)
        out = f"{prefix}_{k // per + 1:02d}.jpg"
        sheet.save(out, quality=82)
        outs.append(out)
    shutil.rmtree(tmp)
    return outs, len(files)


def grab_sheet(video, times, fps, src_wh, out, cols=4, w=480, labels=None, save_dir=None):
    """Frames at given times (one pass) -> sheet (+ optional single JPGs)."""
    from PIL import Image
    want = [(int(round(t * fps)), k) for k, t in enumerate(times)]
    got = {}
    for i, arr in frames_at(video, [i for i, _ in want], scale_w=w, src_wh=src_wh):
        got[i] = arr
    items, files = [], []
    for (i, k) in want:
        if i not in got:
            continue
        im = Image.fromarray(got[i])
        lab = labels[k] if labels else f"{mmss(times[k])} ({times[k]:.2f}s)"
        items.append((im, lab))
        if save_dir:
            fn = os.path.join(save_dir, f"k_{k:03d}_{times[k]:07.2f}s.jpg")
            im.save(fn, quality=85)
            files.append(fn)
    outs = []
    per = cols * 5
    for k in range(0, len(items), per):
        base, ext = os.path.splitext(out)
        o = f"{base}_{k // per + 1:02d}{ext}" if len(items) > per else out
        tile(items[k:k + per], o, cols=cols)
        outs.append(o)
    return outs, files


# ----------------------------------------------------------------- captions
def _runs(idx, gap=3):
    runs = []
    for i in idx:
        if runs and i - runs[-1][1] <= gap:
            runs[-1][1] = int(i)
        else:
            runs.append([int(i), int(i)])
    return runs


def cap_geom(arr):
    """Caption box (dark grey, white text) inside a caption-band crop."""
    import numpy as np
    a = arr.astype(np.int16)
    L = a.mean(axis=2)
    box = (L > 55) & (L < 130) & (np.abs(a[..., 0] - a[..., 2]) < 30)
    wtxt = (a.min(axis=2) > 240) & ((a[..., 0] - a[..., 2]) < 9)
    boxish = box | wtxt
    hh, W = box.shape
    cols = np.where(boxish.sum(axis=0) > 0.25 * hh)[0]
    if len(cols) < 10:
        return None
    runs = _runs(cols, gap=3)
    x0, x1 = max(runs, key=lambda r: r[1] - r[0])
    if x1 - x0 < 20:
        return None
    # a box row = mostly box-or-text AND some dark box pixels (a white panel just above is not the box)
    rows = np.where((boxish[:, x0:x1 + 1].mean(axis=1) > 0.5) & (box[:, x0:x1 + 1].mean(axis=1) > 0.2))[0]
    if len(rows) < 4:
        return None
    rr = _runs(rows, gap=3)
    y0, y1 = max(rr, key=lambda r: r[1] - r[0])
    inner = a[y0:y1 + 1, x0:x1 + 1]
    white = inner.min(axis=2) > 190
    white[white.mean(axis=1) > 0.6] = False      # solid white bars are not glyphs
    tr = np.where(white.sum(axis=1) >= 2)[0]
    tc = np.where(white.sum(axis=0) >= 1)[0]
    lines = len(_runs(tr, gap=4)) if len(tr) else 0
    g = dict(x0=int(x0), x1=int(x1), y0=int(y0), y1=int(y1),
             text_y0=int(tr.min()) if len(tr) else None, text_y1=int(tr.max()) if len(tr) else None,
             text_x0=int(tc.min()) if len(tc) else None, text_x1=int(tc.max()) if len(tc) else None,
             lines=lines, box_rgb=[int(v) for v in np.median(inner[~white], axis=0)] if (~white).any() else None)
    # text signature (for merging split segments of one caption)
    from PIL import Image
    im = Image.fromarray((white * 255).astype(np.uint8)).resize((120, 16), Image.BILINEAR)
    g["_sig"] = (np.asarray(im, np.float32) / 255.0)
    return g


def caption_pass(video, scenes, src_wh, fps, sheet_prefix, band=CAP_BAND, sheet_h=40, cols=3, rows=25):
    """Measure every caption box (mid frame of each boxed segment), merge split
    segments of one caption, write reading sheets.  Returns (meta, geoms, sheets)."""
    import numpy as np
    from PIL import Image, ImageDraw
    W, H = src_wh
    segs = [s for s in scenes["caption_segments"] if s["has_box"] or s["dur"] < GAP_MIN]
    y0 = int(band[0] * H)
    hh = int((band[1] - band[0]) * H) // 2 * 2
    mids = [(s["f0"] + s["f1"]) // 2 for s in segs]
    got = {}
    crops = {}
    for i, arr in frames_at(video, mids, crop=(0, y0, W, hh), src_wh=src_wh):
        g = cap_geom(arr)
        got[i] = g
        if g:
            c = Image.fromarray(arr[max(g["y0"] - 2, 0):g["y1"] + 3, max(g["x0"] - 2, 0):g["x1"] + 3])
            sc = sheet_h / max(c.height, 1)
            crops[i] = c.resize((max(1, int(c.width * sc)), sheet_h), Image.LANCZOS)
    meta, geoms, raw, rescued = [], [], 0, 0
    for s, mid in zip(segs, mids):
        g = got.get(mid)
        if not s["has_box"]:              # short caption (narrow box) missed by the centre test?
            ok = (g is not None and (g["x1"] - g["x0"]) >= 0.04 * W and g["text_y0"] is not None
                  and 0.86 <= (y0 + (g["y0"] + g["y1"]) / 2.0) / H <= 0.95 and 0.06 <= (g["y1"] - g["y0"] + 1) / H <= 0.10)
            if not ok:
                continue
            rescued += 1
        raw += 1
        prev = meta[-1] if meta else None
        if prev is not None and g is not None and geoms[-1] is not None and abs(s["t0"] - prev["t1"]) < 0.05:
            pg = geoms[-1]
            same_w = abs((g["x1"] - g["x0"]) - (pg["x1"] - pg["x0"])) <= 4
            if same_w and float(np.abs(g["_sig"] - pg["_sig"]).mean()) < 0.06:
                prev["t1"] = s["t1"]
                prev["dur"] = round(prev["t1"] - prev["t0"], 3)
                prev["merged"] = prev.get("merged", 1) + 1
                continue
        meta.append(dict(i=len(meta), seg=s["i"], mid=int(mid), t0=s["t0"], t1=s["t1"], dur=s["dur"]))
        geoms.append(g)
    for g in geoms:
        if g:
            g["band_y0"] = y0
            g.pop("_sig", None)
    # reading sheets (index, start, duration, crop)
    f = font(13)
    lab = 78
    ims = [crops.get(m["mid"]) for m in meta]
    colw = max([c.width for c in ims if c is not None] + [200]) + lab + 8
    per = cols * rows
    outs = []
    for k in range(0, len(meta), per):
        sheet = Image.new("RGB", (cols * colw, rows * (sheet_h + 4)), (255, 255, 255))
        dr = ImageDraw.Draw(sheet)
        for j, m in enumerate(meta[k:k + per]):
            cx, cy = (j // rows) * colw, (j % rows) * (sheet_h + 4)
            dr.text((cx + 2, cy + 2), f"{m['i']:03d}", fill=(200, 0, 0), font=f)
            dr.text((cx + 2, cy + 20), f"{m['t0']:.1f} {m['dur']:.2f}", fill=(0, 0, 160), font=f)
            c = ims[k + j]
            if c is not None:
                sheet.paste(c, (cx + lab, cy + 2))
        out = f"{sheet_prefix}_{k // per + 1:02d}.png"
        sheet.save(out, optimize=True)
        outs.append(out)
    return meta, geoms, raw, outs, rescued


def caption_geometry_summary(geoms, src_wh):
    W, H = src_wh
    gs = [g for g in geoms if g]
    if not gs:
        return dict(n=0)
    box_h = [g["y1"] - g["y0"] + 1 for g in gs]
    one = [g for g in gs if g["lines"] == 1]
    box_h1 = [g["y1"] - g["y0"] + 1 for g in one] or box_h
    cy = [(g["band_y0"] + (g["y0"] + g["y1"]) / 2.0) / H for g in gs]
    bottom = [(H - (g["band_y0"] + g["y1"] + 1)) / H for g in gs]
    txt_h = [g["text_y1"] - g["text_y0"] + 1 for g in gs if g["text_y0"] is not None]
    pad = [g["text_x0"] for g in gs if g["text_x0"] is not None]
    width = [(g["x1"] - g["x0"] + 1) / W for g in gs]
    cx = [((g["x0"] + g["x1"]) / 2.0) / W for g in gs]
    return dict(n=len(gs), one_line=len(one), multi_line=len(gs) - len(one),
                box_h_px=stats(box_h1, 1), box_h_frac=round(pct(box_h1, 50, 5) / H, 4),
                center_y_frac=round(pct(cy, 50, 5), 4), bottom_margin_frac=round(pct(bottom, 50, 5), 4),
                text_h_px=stats(txt_h, 1), text_h_frac=round(pct(txt_h, 50, 5) / H, 4) if txt_h else None,
                side_pad_px=stats(pad, 1), width_frac=stats(width, 3), center_x_frac=round(pct(cx, 50, 5), 4),
                box_rgb_median=[int(round(pct([g["box_rgb"][c] for g in gs if g["box_rgb"]], 50, 1))) for c in range(3)])


def clean_cap_text(t):
    t = re.sub(r"\.(?!\d)", "", t)
    t = re.sub(r",(?!\d)", "", t)
    return re.sub(r"\s+", " ", t).strip()


def assign_words(words, caps, shift=0.0, lead=0.6):
    """ASR words -> caption windows by word midpoint (word times minus `shift`).
    A word in a caption-free gap within `lead` s before the next caption goes to
    that caption (a chapter's first word often starts before its caption shows).
    Returns (texts, unassigned)."""
    starts = [c["t0"] for c in caps]
    parts = [[] for _ in caps]
    un = []
    for w in words:
        mid = 0.5 * (w["start"] + w["end"]) - shift
        j = bisect.bisect_right(starts, mid) - 1
        if 0 <= j < len(caps) and mid < caps[j]["t1"]:
            parts[j].append(w["word"])
        elif j + 1 < len(caps) and 0 <= starts[j + 1] - mid <= lead:
            parts[j + 1].append(w["word"])
        else:
            un.append(w)
    return [clean_cap_text("".join(p)) for p in parts], un


def estimate_word_shift(words, caps, grid=None):
    """Lag of ASR word times against the caption windows: the shift that keeps
    caption boundaries out of words (weighted by how deep the cut is)."""
    import numpy as np
    if not words or not caps:
        return 0.0, []
    B = np.array(sorted(set([c["t0"] for c in caps] + [c["t1"] for c in caps])))
    grid = grid if grid is not None else [round(x, 2) for x in np.arange(-0.10, 0.401, 0.05)]
    rows = []
    for dl in grid:
        cost = 0.0
        for w in words:
            s, e = w["start"] - dl, w["end"] - dl
            j = int(np.searchsorted(B, s, side="right"))
            if j < len(B) and B[j] < e:
                b = B[j]
                cost += min(b - s, e - b) / max(e - s, 1e-3)
        rows.append((dl, round(cost, 2)))
    best = min(rows, key=lambda r: (r[1], abs(r[0])))
    zero = next((c for d, c in rows if abs(d) < 1e-9), None)
    if zero is not None and best[1] > 0.9 * zero:      # no clear lag: keep the ASR times
        return 0.0, rows
    return best[0], rows


# ----------------------------------------------------------------- aggregation (port of 11-25 analyze.py)
def static_runs(events, dur, fps):
    ev_t = sorted((e["f0"] / fps, (e["f1"] + 1) / fps) for e in events)
    out, prev = [], 0.0
    for t0, t1 in ev_t:
        if t0 - prev > 0:
            out.append((round(prev, 2), round(t0 - prev, 2)))
        prev = max(prev, t1)
    out.append((round(prev, 2), round(dur - prev, 2)))
    return out


def aggregate(sc, sc03, meta, texts, afr, dur, fps, gap_min=GAP_MIN):
    import numpy as np
    from korean_text import syllables

    def syl(t):
        return syllables(t.replace("%", "퍼센트"))
    tl, pmask = afr["tl"], afr["pmask"]
    hop = float(tl[1] - tl[0])
    out = dict(duration_s=dur, captions=len(meta))
    if not meta:
        return out
    last_t1 = meta[-1]["t1"]
    nb = [s for s in sc["caption_segments"] if not s["has_box"]]
    gaps = [s for s in nb if s["dur"] >= gap_min and s["t0"] > 1.0]
    end_gap = [g for g in gaps if abs(g["t0"] - last_t1) < 0.05]
    ch_gaps = [g for g in gaps if g not in end_gap]
    bounds = [0.0] + [g["t0"] for g in ch_gaps] + [last_t1]
    starts = [0.0] + [g["t1"] for g in ch_gaps]
    chapters = []
    for c in range(len(starts)):
        c0, c1 = starts[c], bounds[c + 1]
        ks = [k for k, m in enumerate(meta) if m["t0"] >= c0 - 0.01 and m["t1"] <= c1 + 0.01]
        sy = sum(syl(texts[k]) for k in ks) if texts else 0
        sel = (tl >= c0) & (tl < c1)
        speech = float((~pmask[sel]).sum() * hop)
        span = c1 - c0
        chapters.append(dict(ch=c, t0=round(c0, 2), t1=round(c1, 2), dur=round(span, 2), n_caps=len(ks),
                             first_caption=texts[ks[0]] if (texts and ks) else "", syllables=sy,
                             speech_s=round(speech, 1),
                             artic_rate=round(sy / speech, 2) if (texts and speech > 1) else None,
                             n_scenes=int(sum(1 for s in sc["scenes"] if c0 - 0.01 <= s["t0"] < c1))))
    out.update(first_caption_t0=meta[0]["t0"], last_caption_t1=last_t1, end_screen_s=round(dur - last_t1, 2),
               intro_s=round(bounds[1], 2) if ch_gaps else None,
               chapter_gaps=[dict(t0=g["t0"], dur=round(g["dur"], 2)) for g in ch_gaps],
               chapter_gap_median=pct([g["dur"] for g in ch_gaps], 50, 2) if ch_gaps else None,
               chapters=chapters, chapter_dur=stats([c["dur"] for c in chapters[1:]] or [0], 1) if ch_gaps else None)
    durs = [m["dur"] for m in meta]
    out["caption_dur"] = stats(durs, 3)
    if texts:
        clen = [len(t) for t in texts]
        csyl = [syl(t) for t in texts]
        out["caption_chars"] = stats(clen, 1)
        out["caption_syl"] = stats(csyl, 1)
        out["caption_empty"] = int(sum(1 for t in texts if not t))
        out["caption_over_22"] = int(sum(1 for n in clen if n > 22))
        rates = []
        for m, t, s in zip(meta, texts, csyl):
            sel = (tl >= m["t0"]) & (tl < m["t1"])
            sp = float((~pmask[sel]).sum() * hop)
            if sp > 0.2 and s > 0:
                rates.append(s / sp)
        sel_all = (tl >= meta[0]["t0"]) & (tl < last_t1)
        sp_all = float((~pmask[sel_all]).sum() * hop)
        span_all = last_t1 - meta[0]["t0"]
        r = np.array(rates) if rates else np.array([0.0])
        out["rate"] = dict(syllables=int(sum(csyl)), speech_s=round(sp_all, 1), span_s=round(span_all, 1),
                           articulation=round(sum(csyl) / sp_all, 2) if sp_all else None,
                           incl_pauses=round(sum(csyl) / span_all, 2) if span_all else None,
                           caption_median=pct(rates, 50), caption_p10=pct(rates, 10), caption_p90=pct(rates, 90),
                           caption_cv=round(float(r.std() / r.mean()), 3) if r.mean() else None)
    scenes = sc["scenes"]
    sd = [s["dur"] for s in scenes]
    out["shots"] = dict(stats(sd, 3), per_min=round(len(scenes) / (dur / 60), 2))
    for key, s_ in (("static_015", sc), ("static_003", sc03)):
        st = static_runs(s_["content_events"], dur, fps)
        d = [x[1] for x in st]
        out[key] = dict(longest=sorted(st, key=lambda x: -x[1])[:8], median=pct(d, 50, 2), p90=pct(d, 90, 2),
                        n_over_4s=int(sum(1 for x in d if x > 4)), n_over_5s=int(sum(1 for x in d if x > 5)),
                        n_over_8s=int(sum(1 for x in d if x > 8)))
    ev = sc["content_events"]
    kinds = {}
    for e in ev:
        kinds.setdefault(e["kind"], []).append(e["dur_s"])
    caps_t0 = [m["t0"] for m in meta]
    offs, per_cap = [], [0] * len(meta)
    for e in ev:
        if e["kind"] != "build":
            continue
        j = bisect.bisect_right(caps_t0, e["t0"]) - 1
        if 0 <= j < len(meta) and e["t0"] < meta[j]["t1"]:
            offs.append(e["t0"] - meta[j]["t0"])
            per_cap[j] += 1
    pc = np.array(per_cap)
    out["events_015"] = dict(n=len(ev), per_min=round(len(ev) / (dur / 60), 2),
                             kinds={k: dict(n=len(v), dur_median=pct(v, 50), dur_p90=pct(v, 90)) for k, v in kinds.items()},
                             builds_per_min=round(len(kinds.get("build", [])) / (dur / 60), 2),
                             build_offset_after_caption=dict(stats(offs, 3)),
                             builds_per_caption=dict(mean=round(float(pc.mean()), 2),
                                                     zero_frac=round(float((pc == 0).mean()), 3),
                                                     two_plus_frac=round(float((pc >= 2).mean()), 3)))
    out["events_003"] = dict(n=len(sc03["content_events"]), per_min=round(len(sc03["content_events"]) / (dur / 60), 2))
    return out


def ink_stats(video, every=3.0, thr=30.0, skip_end_at=None):
    """Ink area / object count / content bounds (port of the 11-25 inkstats.py)."""
    import numpy as np
    from scipy import ndimage
    W, H = 640, 360
    p = subprocess.Popen(["nice", "-n", "15", "ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf",
                          f"fps=1/{every},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-pix_fmt",
                          "gray", "-"], stdout=subprocess.PIPE)
    fs, rows, k = W * H, [], 0
    y0, y1 = int(0.84 * H), int(0.97 * H)
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        t = k * every
        k += 1
        if skip_end_at is not None and t >= skip_end_at:
            continue
        f = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.int16)
        ink = np.abs(f - np.median(f)) > thr
        ink[y0:y1, :] = False
        lab, n = ndimage.label(ndimage.binary_dilation(ink, iterations=3))
        nobj = int((ndimage.sum(ink, lab, index=np.arange(1, n + 1)) >= 30).sum()) if n else 0
        ys, xs = np.nonzero(ink)
        bx = by = None
        if len(xs) > 50:
            bx = (float(np.percentile(xs, 5)) / W, float(np.percentile(xs, 95)) / W)
            by = (float(np.percentile(ys, 5)) / H, float(np.percentile(ys, 95)) / H)
        rows.append(dict(t=t, ink=round(float(ink.mean()), 4), nobj=nobj, bx=bx, by=by))
    p.wait()
    ok = [r for r in rows if r["ink"] > 0.001]
    bxs = [r["bx"] for r in ok if r["bx"]]
    bys = [r["by"] for r in ok if r["by"]]
    if not ok or not bxs:
        return dict(frames=len(rows), nonblank=len(ok))
    return dict(frames=len(rows), nonblank=len(ok),
                ink_median=pct([r["ink"] for r in ok], 50, 4), ink_p95=pct([r["ink"] for r in ok], 95, 4),
                nobj_median=pct([r["nobj"] for r in ok], 50, 1), nobj_p95=pct([r["nobj"] for r in ok], 95, 1),
                x_left_p5=pct([b[0] for b in bxs], 5), x_right_p95=pct([b[1] for b in bxs], 95),
                y_top_p5=pct([b[0] for b in bys], 5), y_bottom_p95=pct([b[1] for b in bys], 95))


def music_bed(video, sc, meta, afr, dur, audio_rep, gap_min=GAP_MIN, min_len=1.5, pre=0.25, post=0.30):
    """Music-only loudness in each caption-free gap >= gap_min (chapter cards, end
    screen): ffmpeg ebur128 on [gap start + 0.25 s, gap end - 0.30 s] (the 11-25
    window).  `speech_like` = share of frames within 6 dB of the speech level."""
    tl, lev = afr["tl"], afr["lev"]
    ref = audio_rep.get("level", {}).get("speech_ref_p70_dbfs")
    gaps = [s for s in sc["caption_segments"] if not s["has_box"] and s["dur"] >= gap_min and s["t0"] > 1.0]
    rows = []
    for g in gaps:
        a0, a1 = g["t0"] + pre, g["t1"] - post
        end = bool(meta and abs(g["t0"] - meta[-1]["t1"]) < 0.05)
        if a1 - a0 < min_len:
            continue
        sel = (tl >= a0) & (tl < a1)
        sp = float((lev[sel] >= ref - 6).mean()) if (ref is not None and sel.any()) else None
        lu = loudness(video, ss=a0, t=a1 - a0)
        rows.append(dict(t0=g["t0"], gap_s=g["dur"], win_t0=round(a0, 2), win_s=round(a1 - a0, 2),
                         I_lufs=lu["I_lufs"], speech_like=round(sp, 3) if sp is not None else None, end_screen=end))
    ok = [r for r in rows if r["I_lufs"] is not None and r["I_lufs"] > -70]
    vals = [r["I_lufs"] for r in ok]
    cards = [r["I_lufs"] for r in ok if not r["end_screen"]]
    bed = audio_rep.get("bed", {})
    return dict(gaps=rows, music_only_lufs=dict(stats(vals, 1)) if vals else dict(n=0),
                cards_lufs=dict(stats(cards, 1)) if cards else dict(n=0),
                end_screen_lufs=next((r["I_lufs"] for r in ok if r["end_screen"]), None),
                pause_floor_dbfs=bed.get("pause_level_dbfs_median"),
                side_minus_mid_pause_db=bed.get("side_minus_mid_db_pause"),
                side_minus_mid_speech_db=bed.get("side_minus_mid_db_speech"),
                tonal_peaks_hz=bed.get("pause_tonal_peaks_hz_sample"))


# ----------------------------------------------------------------- white panels (paper / screen crops)
def _box_overlap(a, b):
    ix0, iy0, ix1, iy1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)
    aa = (a[2] - a[0]) * (a[3] - a[1])
    bb = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (aa + bb - inter + 1e-12), inter / (min(aa, bb) + 1e-12)


def _hl_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (abs(r - 208) <= 20) & (abs(g - 204) <= 20) & (abs(b - 240) <= 16) & ((b - r) >= 16)


def _pu_mask(a):
    r, b = a[..., 0], a[..., 2]
    return ((b - r) >= 80) & (r <= 150) & (b >= 150)


def white_components(a, cap_cut=CONTENT_CAP_CUT, min_frac=0.012, min_w=0.08, min_h=0.035, min_fill=0.45):
    """White (paper) rectangles on the beige page: outermost components only."""
    import numpy as np
    from scipy import ndimage
    H, W = a.shape[:2]
    white = (a.min(axis=2) >= 243) & ((a[..., 0] - a[..., 2]) < 9)
    white[int(cap_cut * H):] = False
    lab, n = ndimage.label(white, structure=np.ones((3, 3), bool))
    if not n:
        return [], lab
    areas = np.bincount(lab.ravel())[1:]
    found = []
    for j, sl in enumerate(ndimage.find_objects(lab)):
        ys, xs = sl
        hh, ww = ys.stop - ys.start, xs.stop - xs.start
        if ww < min_w * W or hh < min_h * H or ww * hh < min_frac * W * H:
            continue
        fill = areas[j] / float(ww * hh)
        if fill < min_fill:
            continue
        found.append(dict(id=j + 1, px=(xs.start, ys.start, xs.stop, ys.stop),
                          bb=(xs.start / W, ys.start / H, xs.stop / W, ys.stop / H), fill=round(float(fill), 3)))
    keep = []
    for f in found:                       # drop components inside another (e.g. a framed paragraph)
        inner = [g for g in found if g is not f and _box_overlap(f["bb"], g["bb"])[1] > 0.9
                 and (g["bb"][2] - g["bb"][0]) * (g["bb"][3] - g["bb"][1]) > (f["bb"][2] - f["bb"][0]) * (f["bb"][3] - f["bb"][1])]
        if not inner:
            keep.append(f)
    for f in keep:
        f["inner_boxes"] = sum(1 for g in found if g is not f and _box_overlap(f["bb"], g["bb"])[1] > 0.9)
    return keep, lab


def panel_details(arr, bb):
    """Full-resolution look at one panel: exact box, source line below, header above,
    text lines, highlight lines, purple frame."""
    import numpy as np
    a = arr.astype(np.int16)
    H, W = a.shape[:2]
    comps, _ = white_components(a)
    if not comps:
        return None
    best = max(comps, key=lambda c: _box_overlap(c["bb"], bb)[0])
    if _box_overlap(best["bb"], bb)[0] < 0.3:
        return None
    x0, y0, x1, y1 = best["px"]
    L = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    white = (a.min(axis=2) >= 243) & ((a[..., 0] - a[..., 2]) < 9)
    out = dict(px=[int(x0), int(y0), int(x1), int(y1)], bb=[round(v, 4) for v in best["bb"]],
               w_frac=round((x1 - x0) / W, 4), h_frac=round((y1 - y0) / H, 4),
               cx=round((x0 + x1) / 2 / W, 4), cy=round((y0 + y1) / 2 / H, 4), inner_boxes=best["inner_boxes"])
    ring = np.concatenate([L[max(y0 - 2, 0):y0, x0:x1].ravel(), L[y1:y1 + 2, x0:x1].ravel()])
    out["grey_border"] = bool(len(ring) and float(np.mean((ring > 150) & (ring < 236))) > 0.5)

    def ink_band(ya, yb, xa, xb, lum_max):
        ya, yb, xa, xb = max(ya, 0), min(yb, H), max(xa, 0), min(xb, W)
        if yb <= ya or xb <= xa:
            return None
        m = (L[ya:yb, xa:xb] < lum_max) & (sat[ya:yb, xa:xb] < 60) & ~white[ya:yb, xa:xb]
        m[m.mean(axis=1) > 0.7] = False          # a border line, not text
        rows = np.where(m.sum(axis=1) >= 2)[0]
        if len(rows) < 2:
            return None
        r0, r1 = _runs(rows, gap=2)[0]
        cols = np.where(m[r0:r1 + 1].sum(axis=0) >= 1)[0]
        if len(cols) < 3:
            return None
        pix = a[ya:yb, xa:xb][r0:r1 + 1][m[r0:r1 + 1]]
        return dict(gap_frac=round((ya + r0 - (y1 if ya >= y1 else 0)) / H, 4), h_frac=round((r1 - r0 + 1) / H, 4),
                    x0_rel=round((xa + cols.min() - x0) / W, 4), w_frac=round((cols.max() - cols.min() + 1) / W, 4),
                    rgb=[int(v) for v in np.median(pix, axis=0)] if len(pix) else None,
                    y0=int(ya + r0), y1=int(ya + r1))
    src = ink_band(y1 + 2, y1 + int(0.045 * H), x0 - 4, x1 + 4, 215)
    if src:                               # small grey text, flush with the panel's left or right edge
        lum = sum(src["rgb"]) / 3.0 if src["rgb"] else 0
        x_end = src["x0_rel"] + src["w_frac"]
        left = abs(src["x0_rel"]) <= 0.02
        right = abs(x_end - (x1 - x0) / W) <= 0.02
        if not (0.006 <= src["h_frac"] <= 0.03 and 85 <= lum <= 205 and (left or right) and src["gap_frac"] <= 0.035):
            src = None
        else:
            src["align"] = "left" if left else "right"
    out["source_below"] = src
    hdr = ink_band(y0 - int(0.09 * H), y0 - 2, x0 - 4, x1 + 4, 170)
    if hdr:
        hdr["gap_frac"] = round((y0 - hdr["y1"]) / H, 4)
    out["header_above"] = hdr
    sub = a[y0:y1, x0:x1]
    hl = _hl_mask(sub)
    pu = _pu_mask(sub)
    dark = (sub.min(axis=2) < 170) & ~hl & ~pu
    trow = np.where(dark.sum(axis=1) >= 3)[0]
    tl_ = _runs(trow, gap=2) if len(trow) else []
    out["text_lines"] = len(tl_)
    out["text_line_h_px"] = pct([r[1] - r[0] + 1 for r in tl_], 50, 1) if tl_ else None
    out["text_line_h_frac"] = round(out["text_line_h_px"] / H, 4) if tl_ else None
    hrow = np.where(hl.sum(axis=1) >= 6)[0]
    out["highlight_lines"] = len(_runs(hrow, gap=2)) if len(hrow) else 0
    out["highlight_frac"] = round(float(hl.mean()), 4)
    out["purple_frac"] = round(float(pu.mean()), 4)
    # purple outline box (a framed key paragraph) touching or inside the panel
    from scipy import ndimage
    pm = _pu_mask(a)
    pm[int(CONTENT_CAP_CUT * H):] = False
    lab, n = ndimage.label(ndimage.binary_dilation(pm, iterations=1), structure=np.ones((3, 3), bool))
    frames = []
    for j, sl in enumerate(ndimage.find_objects(lab)):
        ys, xs = sl
        hh, ww = ys.stop - ys.start, xs.stop - xs.start
        if ww < 0.12 * W or hh < 0.025 * H:
            continue
        fill = float(pm[ys, xs].mean())
        if fill > 0.3:
            continue
        fb = (xs.start / W, ys.start / H, xs.stop / W, ys.stop / H)
        grow = (best["bb"][0], best["bb"][1] - 0.04, best["bb"][2], best["bb"][3] + 0.04)
        if _box_overlap(fb, grow)[0] > 0.05 or _box_overlap(fb, grow)[1] > 0.5:
            frames.append([round(v, 4) for v in fb])
    out["purple_frame"] = bool(frames)
    out["purple_frames"] = frames
    return out


def detect_panels(video, fps_v, src_wh, dur, out_dir, sample_fps=10.0, W=640, H=360):
    """Track white panels at 10 fps (640x360), then measure each at full resolution.
    A panel starts as a large white rectangle; a track may continue through
    small sizes (grow-in, shrink-out to a parked thumbnail) and same-size moves."""
    import numpy as np
    from PIL import Image, ImageDraw
    p = subprocess.Popen(["nice", "-n", "15", "ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf",
                          f"fps={sample_fps},scale={W}:{H}:flags=area,format=rgb24", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    fs, nfr = W * H * 3, 0
    tracks, active = [], []
    covered = 0

    def big(f):
        b = f["bb"]
        return (b[2] - b[0]) >= 0.08 and (b[3] - b[1]) >= 0.035 and (b[2] - b[0]) * (b[3] - b[1]) >= 0.012
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        t = nfr / sample_fps
        nfr += 1
        a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.int16)
        found, _ = white_components(a, min_frac=0.002, min_w=0.03, min_h=0.012)
        for f in found:
            x0, y0, x1, y1 = f["px"]
            sub = a[y0:y1, x0:x1]
            f["hl"] = float(_hl_mask(sub).mean())
            f["pu"] = float(_pu_mask(sub).mean())
            f["big"] = big(f)
        covered += 1 if any(f["big"] for f in found) else 0
        used = set()
        for tr in active:
            last = tr["obs"][-1]["bb"]
            best, bi, how = 0.0, None, None
            for i, f in enumerate(found):
                if i in used:
                    continue
                iou, cont = _box_overlap(last, f["bb"])
                sc, hw = iou, "overlap"
                if cont >= 0.6 and 0.9 * cont > sc:
                    sc, hw = 0.9 * cont, "nested"
                wl, hl_ = last[2] - last[0], last[3] - last[1]
                wf, hf = f["bb"][2] - f["bb"][0], f["bb"][3] - f["bb"][1]
                dc = max(abs((last[0] + last[2]) - (f["bb"][0] + f["bb"][2])) / 2,
                         abs((last[1] + last[3]) - (f["bb"][1] + f["bb"][3])) / 2)
                if abs(wf - wl) <= 0.1 * wl and abs(hf - hl_) <= 0.1 * hl_ and dc < 0.35 and sc < 0.5:
                    sc, hw = 0.5, "move"
                if sc > best:
                    best, bi, how = sc, i, hw
            if bi is not None and best >= 0.3:
                f = found[bi]
                tr["obs"].append(dict(t=t, bb=f["bb"], hl=f["hl"], pu=f["pu"], fill=f["fill"], how=how))
                used.add(bi)
        for i, f in enumerate(found):
            if i not in used and f["big"]:
                tr = dict(obs=[dict(t=t, bb=f["bb"], hl=f["hl"], pu=f["pu"], fill=f["fill"], how="new")])
                active.append(tr)
                tracks.append(tr)
        active = [tr for tr in active if t - tr["obs"][-1]["t"] < 0.45]
    p.wait()
    res, flashes = [], 0
    dt = 1.0 / sample_fps
    for tr in tracks:
        obs = tr["obs"]
        ar = np.array([(o["bb"][2] - o["bb"][0]) * (o["bb"][3] - o["bb"][1]) for o in obs])
        amax = float(ar.max())
        full = [i for i, x in enumerate(ar) if x >= 0.5 * amax]
        if len(full) < 3:
            flashes += 1
            continue
        f0, f1 = full[0], full[-1]
        t_in, t_out = obs[f0]["t"], obs[f1]["t"] + dt
        si = [i for i, x in enumerate(ar) if x >= 0.85 * amax]
        st = [obs[i] for i in si]
        bb = [float(v) for v in np.median(np.array([o["bb"] for o in st]), axis=0)]
        amed = float(np.median(ar[si]))
        mid_ar = ar[si[0]:si[-1] + 1] / amed
        cxs = [(o["bb"][0] + o["bb"][2]) / 2 for o in obs[si[0]:si[-1] + 1]]
        cys = [(o["bb"][1] + o["bb"][3]) / 2 for o in obs[si[0]:si[-1] + 1]]
        moves = [o for o in obs[f0:f1 + 1] if o["how"] == "move"]
        hl = np.array([o["hl"] for o in obs[f0:f1 + 1]])
        pu = np.array([o["pu"] for o in obs[f0:f1 + 1]])
        hlmax = float(hl.max())
        t_hl = t_hl0 = None
        if hlmax > 0.002:
            t_hl = round(float(obs[f0 + int(np.argmax(hl >= 0.5 * hlmax))]["t"] - t_in), 2)
            t_hl0 = round(float(obs[f0 + int(np.argmax(hl >= 0.1 * hlmax))]["t"] - t_in), 2)
        # entry / exit through small sizes (grow-in, shrink-out); parked = small after shrinking
        pre_small = obs[:f0]
        post_small = obs[f1 + 1:]
        shrink_s = None
        if post_small:
            tiny = [o for o, x in zip(post_small, ar[f1 + 1:]) if x < 0.2 * amax]
            shrink_s = round(float((tiny[0]["t"] if tiny else post_small[-1]["t"]) - obs[f1]["t"]), 2)
        res.append(dict(t_in=round(t_in, 2), t_out=round(t_out, 2), dur=round(t_out - t_in, 2), n_obs=len(obs),
                        bb=[round(v, 4) for v in bb], w_frac=round(bb[2] - bb[0], 4), h_frac=round(bb[3] - bb[1], 4),
                        cx=round((bb[0] + bb[2]) / 2, 4), cy=round((bb[1] + bb[3]) / 2, 4),
                        area_frac=round(amed, 4), entry_area_ratio=round(float(ar[0] / amed), 2),
                        exit_area_ratio=round(float(ar[-1] / amed), 2),
                        grew_in=bool(pre_small), grow_s=round(float(t_in - obs[0]["t"]), 2) if pre_small else None,
                        shrank_out=bool(post_small), shrink_s=shrink_s,
                        parked_s=round(float(post_small[-1]["t"] + dt - obs[f1]["t"]), 2) if post_small else None,
                        moved=len(moves), mid_area_range=[round(float(mid_ar.min()), 2), round(float(mid_ar.max()), 2)],
                        mid_center_drift=round(float(max(np.ptp(cxs), np.ptp(cys))), 4),
                        highlight_max=round(hlmax, 4), t_highlight_start=t_hl0, t_highlight_half=t_hl,
                        purple_max=round(float(pu.max()), 4),
                        t_best=float(obs[f0 + int(np.argmax(hl))]["t"]) if hlmax > 0.002 else float(st[len(st) // 2]["t"])))
    # one panel seen as two (a framed paragraph splits the white area): keep the larger
    res.sort(key=lambda r: -r["dur"] * r["area_frac"])
    kept = []
    for r in res:
        dup = None
        for k in kept:
            cont = _box_overlap(k["bb"], r["bb"])[1]
            ov = min(k["t_out"], r["t_out"]) - max(k["t_in"], r["t_in"])
            if cont >= 0.8 and ov >= 0.5 * r["dur"]:
                dup = k
                break
        if dup is not None:
            dup["merged"] = dup.get("merged", 0) + 1
        else:
            kept.append(r)
    res = sorted(kept, key=lambda r: r["t_in"])
    # full-resolution detail at the best frame of each panel
    if res:
        fps_i = [int(round(min(max(r["t_best"], r["t_in"] + 0.3), r["t_out"] - 0.3) * fps_v)) for r in res]
        got = {}
        for i, arr in frames_at(video, fps_i, src_wh=src_wh):
            got[i] = arr
        items = []
        for k, (r, i) in enumerate(zip(res, fps_i)):
            arr = got.get(i)
            r["detail"] = panel_details(arr, r["bb"]) if arr is not None else None
            if arr is not None:
                im = Image.fromarray(arr)
                d = ImageDraw.Draw(im)
                Wf, Hf = im.size
                bx = r["detail"]["px"] if r["detail"] else [int(r["bb"][0] * Wf), int(r["bb"][1] * Hf),
                                                             int(r["bb"][2] * Wf), int(r["bb"][3] * Hf)]
                d.rectangle(bx, outline=(230, 0, 0), width=3)
                if r["detail"] and r["detail"].get("source_below"):
                    s = r["detail"]["source_below"]
                    d.rectangle([bx[0], s["y0"] - 1, bx[2], s["y1"] + 1], outline=(0, 150, 0), width=2)
                items.append((im.resize((640, int(Hf * 640 / Wf)), Image.LANCZOS),
                              f"#{k:02d} {mmss(r['t_in'])}-{mmss(r['t_out'])} ({r['dur']:.1f}s)"))
        sheets = []
        for s0 in range(0, len(items), 12):
            o = os.path.join(out_dir, f"sheets/panels_{s0 // 12 + 1:02d}.jpg")
            tile(items[s0:s0 + 12], o, cols=3)
            sheets.append(o)
    else:
        sheets = []
    for r in res:
        r.pop("t_best", None)
    return dict(sample_fps=sample_fps, n=len(res), flashes=flashes,
                screen_share=round(covered / max(nfr, 1), 3), panels=res, sheets=sheets)


def panel_summary(pn, dur):
    ps = pn.get("panels", [])
    if not ps:
        return dict(n=0)
    det = [p["detail"] for p in ps if p.get("detail")]
    src = [d["source_below"] for d in det if d.get("source_below")]
    hdr = [d["header_above"] for d in det if d.get("header_above")]
    pos = {"left": 0, "centre": 0, "right": 0}
    for p in ps:
        pos["left" if p["cx"] < 0.42 else ("right" if p["cx"] > 0.58 else "centre")] += 1
    return dict(n=len(ps), per_min=round(len(ps) / (dur / 60), 2), screen_share=pn.get("screen_share"),
                dur=stats([p["dur"] for p in ps], 2), w_frac=stats([p["w_frac"] for p in ps], 3),
                h_frac=stats([p["h_frac"] for p in ps], 3), area_frac=stats([p["area_frac"] for p in ps], 3),
                cx=stats([p["cx"] for p in ps], 3), cy=stats([p["cy"] for p in ps], 3),
                x0=stats([p["bb"][0] for p in ps], 3), y0=stats([p["bb"][1] for p in ps], 3),
                y1=stats([p["bb"][3] for p in ps], 3), position=pos,
                entry_grow=sum(1 for p in ps if p["grew_in"]), exit_shrink=sum(1 for p in ps if p["shrank_out"]),
                shrink_s=stats([p["shrink_s"] for p in ps if p["shrank_out"]], 2),
                parked_s=stats([p["parked_s"] for p in ps if p["shrank_out"]], 2),
                moved=sum(1 for p in ps if p["moved"]), merged=sum(p.get("merged", 0) for p in ps),
                t_highlight_start=stats([p["t_highlight_start"] for p in ps], 2),
                mid_zoom=sum(1 for p in ps if p["mid_area_range"][1] - p["mid_area_range"][0] > 0.15),
                mid_pan=sum(1 for p in ps if p["mid_center_drift"] > 0.03),
                with_highlight=sum(1 for p in ps if p["highlight_max"] > 0.002),
                t_highlight_half=stats([p["t_highlight_half"] for p in ps], 2),
                with_purple_frame=sum(1 for d in det if d.get("purple_frame")),
                with_inner_box=sum(1 for d in det if d.get("inner_boxes")),
                with_grey_border=sum(1 for d in det if d.get("grey_border")),
                with_source_below=len(src), source_gap_frac=stats([s["gap_frac"] for s in src], 4),
                source_h_frac=stats([s["h_frac"] for s in src], 4),
                source_x0_rel=stats([s["x0_rel"] for s in src], 4),
                source_rgb=[int(pct([s["rgb"][c] for s in src if s["rgb"]], 50, 0)) for c in range(3)] if src else None,
                with_header_above=len(hdr), text_line_h_frac=stats([d["text_line_h_frac"] for d in det], 4),
                text_lines=stats([d["text_lines"] for d in det], 1))


# ----------------------------------------------------------------- ASR (separate venv)
def asr_main(argv):
    ap = argparse.ArgumentParser(prog="avi_watch.py _asr")
    ap.add_argument("wav")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang", default="ko")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--compute-type", default="int8")
    ap.add_argument("--vad", action="store_true")
    a = ap.parse_args(argv)
    import hashlib
    import wave
    import numpy as np
    t_start = time.time()
    import ctranslate2
    import faster_whisper
    from faster_whisper import WhisperModel
    w = wave.open(a.wav, "rb")
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768.0
    w.close()
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != 16000:
        raise SystemExit("ASR needs a 16 kHz WAV")
    t0 = time.time()
    m = WhisperModel(a.model, device="cpu", compute_type=a.compute_type, cpu_threads=a.threads)
    t1 = time.time()
    segs, info = m.transcribe(x, language=a.lang, beam_size=a.beam, word_timestamps=True,
                              vad_filter=a.vad, condition_on_previous_text=False)
    out = []
    for s in segs:
        out.append(dict(id=s.id, start=round(s.start, 3), end=round(s.end, 3), text=s.text.strip(),
                        avg_logprob=round(s.avg_logprob, 3), no_speech_prob=round(s.no_speech_prob, 3),
                        compression_ratio=round(s.compression_ratio, 3), temperature=s.temperature,
                        words=[dict(start=round(wd.start, 3), end=round(wd.end, 3), word=wd.word,
                                    p=round(wd.probability, 3)) for wd in (s.words or [])]))
    t2 = time.time()
    mi = dict(path=os.path.abspath(a.model), name=os.path.basename(os.path.normpath(a.model)))
    mb = os.path.join(a.model, "model.bin")
    if os.path.isfile(mb):
        h = hashlib.sha256()
        with open(mb, "rb") as fh:
            for blk in iter(lambda: fh.read(1 << 22), b""):
                h.update(blk)
        mi.update(model_bin_bytes=os.path.getsize(mb), model_bin_sha256=h.hexdigest())
    rep = dict(engine="faster-whisper", faster_whisper=faster_whisper.__version__, ctranslate2=ctranslate2.__version__,
               model=mi, device="cpu", compute_type=a.compute_type, cpu_threads=a.threads, beam_size=a.beam,
               language=a.lang, language_prob=round(float(info.language_probability), 3), vad_filter=a.vad,
               word_timestamps=True, condition_on_previous_text=False, audio_s=round(len(x) / 16000, 2),
               load_s=round(t1 - t0, 2), transcribe_s=round(t2 - t1, 2), wall_s=round(t2 - t_start, 2),
               rtf=round((t2 - t1) / max(len(x) / 16000, 1e-6), 3), segments=out)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    print(f"asr {len(out)} segments · {rep['transcribe_s']} s for {rep['audio_s']} s audio (rtf {rep['rtf']})")


def run_asr(wav16, out_json, whisper_python, model, lang="ko", threads=4, beam=5, vad=False):
    env = dict(os.environ, HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", OMP_NUM_THREADS=str(threads))
    cmd = [whisper_python, "-I", os.path.abspath(__file__), "_asr", wav16, "--model", model, "--out", out_json,
           "--lang", lang, "--threads", str(threads), "--beam", str(beam)] + (["--vad"] if vad else [])
    t0 = time.time()
    r = sh(cmd, capture=True, env=env, nice=10)
    rep = json.load(open(out_json, encoding="utf-8"))
    rep["wall_incl_process_s"] = round(time.time() - t0, 2)
    return rep, (r.stdout or "").strip()


def asr_words(rep):
    return [w for s in rep.get("segments", []) for w in s.get("words", [])]


def suspicious_segments(rep, meta):
    """Segments that fall in caption-free time or look like hallucination."""
    starts = [m["t0"] for m in meta]
    out = []
    for s in rep.get("segments", []):
        mid = 0.5 * (s["start"] + s["end"])
        j = bisect.bisect_right(starts, mid) - 1
        in_cap = 0 <= j < len(meta) and mid < meta[j]["t1"]
        flag = []
        if meta and not in_cap:
            flag.append("자막 없는 때")
        if s["no_speech_prob"] > 0.6:
            flag.append("말 없음 확률 높음")
        if s["compression_ratio"] > 2.4:
            flag.append("되풀이 의심")
        if s["avg_logprob"] < -1.0:
            flag.append("확신 낮음")
        if flag:
            out.append(dict(start=s["start"], end=s["end"], text=s["text"], flags=flag))
    return out


# ----------------------------------------------------------------- script vs transcript (CER)
UNIT_READ = [("%", "퍼센트"), ("µm", "마이크로미터"), ("μm", "마이크로미터"), ("㎛", "마이크로미터"),
             ("℃", "도"), ("°C", "도"), ("~", "")]


NATIVE_ONES = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]
NATIVE_TENS = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]
NATIVE_COUNTERS = ("개", "가지", "배", "명", "번", "마리", "알", "장", "잔", "줄", "칸", "곳", "시간", "살", "벌", "대")


def native_counted(t):
    """'17배' -> '열일곱배' (1-99 before a native counter; '20' alone -> '스무')."""
    def rep(m):
        n = int(m.group(1))
        tens, ones = divmod(n, 10)
        word = NATIVE_TENS[tens] + NATIVE_ONES[ones]
        if n == 20:
            word = "스무"
        return word + m.group(2)
    return re.sub(r"(?<![\d.])([1-9]\d?)\s*(" + "|".join(NATIVE_COUNTERS) + ")", rep, t)


def norm_chars(t, read_numbers=True):
    from korean_text import spoken
    t = t.replace("µ", "μ")
    if read_numbers:
        for a, b in UNIT_READ:
            t = t.replace(a, b)
        t = spoken(native_counted(t))
    t = t.lower()
    return re.sub(r"[^0-9a-z가-힣]", "", t)


def edit_align(ref, hyp):
    """Levenshtein alignment of two strings -> (distance, ops [(op, ri, hi)])."""
    import numpy as np
    n, m = len(ref), len(hyp)
    if n == 0 or m == 0:
        ops = [("D", i, None) for i in range(n)] + [("I", None, j) for j in range(m)]
        return n + m, ops
    rb = np.frombuffer(ref.encode("utf-32-le"), np.uint32)
    hb = np.frombuffer(hyp.encode("utf-32-le"), np.uint32)
    ar = np.arange(m + 1, dtype=np.int32)
    D = np.empty((n + 1, m + 1), np.int32)
    D[0] = ar
    for i in range(1, n + 1):
        cost = (hb != rb[i - 1]).astype(np.int32)
        x = np.empty(m + 1, np.int32)
        x[0] = i
        x[1:] = np.minimum(D[i - 1, :-1] + cost, D[i - 1, 1:] + 1)
        D[i] = np.minimum.accumulate(x - ar) + ar
    i, j, ops = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i, j] == D[i - 1, j - 1] + (0 if rb[i - 1] == hb[j - 1] else 1):
            ops.append(("=" if rb[i - 1] == hb[j - 1] else "S", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i > 0 and D[i, j] == D[i - 1, j] + 1:
            ops.append(("D", i - 1, None))
            i -= 1
        else:
            ops.append(("I", None, j - 1))
            j -= 1
    ops.reverse()
    return int(D[n, m]), ops


def load_script(path, timing=None):
    """Reference lines: AVI scenes.json (line 'say') or a text file (one line each)."""
    if path.endswith(".json"):
        d = json.load(open(path, encoding="utf-8"))
        lines = [dict(id=l["id"], text=l.get("say") or l.get("text", "")) for s in d.get("scenes", []) for l in s.get("lines", [])]
    else:
        lines = [dict(id=f"L{k + 1:03d}", text=t.strip()) for k, t in enumerate(open(path, encoding="utf-8")) if t.strip()]
    if timing:
        tj = json.load(open(timing, encoding="utf-8"))
        tmap = {x["id"]: x for x in tj.get("lines", [])}
        for l in lines:
            if l["id"] in tmap:
                l["t0"], l["t1"] = tmap[l["id"]]["t0"], tmap[l["id"]]["t1"]
    return lines


def _near_ref_line(ops, k0, ref_line):
    for k in list(range(k0 - 1, -1, -1)) + list(range(k0, len(ops))):
        if ops[k][1] is not None:
            return ref_line[ops[k][1]]
    return None


def compare_script(lines, words, read_numbers=True, top=40, margin=0.6):
    """Script lines vs ASR words.  With line times (timing.json), words outside every
    [t0 - margin, t1 + margin] are set aside as 'outside the script time' (typically
    a hallucinated sign-off over the end card) and not counted."""
    outside = []
    if lines and all("t0" in l for l in lines):
        win = sorted((l["t0"] - margin, l["t1"] + margin) for l in lines)
        starts = [w0 for w0, _ in win]
        keep = []
        for w in words:
            mid = 0.5 * (w["start"] + w["end"])
            j = bisect.bisect_right(starts, mid) - 1
            if 0 <= j < len(win) and mid <= win[j][1]:
                keep.append(w)
            else:
                outside.append(dict(start=w["start"], end=w["end"], word=w["word"]))
        words = keep
    ref, ref_line = [], []
    for k, l in enumerate(lines):
        s = norm_chars(l["text"], read_numbers)
        ref.append(s)
        ref_line += [k] * len(s)
    ref = "".join(ref)
    hyp, hyp_t = [], []
    groups = []                           # ASR sub-tokens without a leading space belong to the word before ('5' + '.1%')
    for w in words:
        if groups and not w["word"].startswith(" "):
            g = groups[-1]
            groups[-1] = dict(start=g["start"], end=w["end"], word=g["word"] + w["word"])
        else:
            groups.append(dict(start=w["start"], end=w["end"], word=w["word"]))
    for w in groups:
        s = norm_chars(w["word"], read_numbers)
        for q, ch in enumerate(s):
            hyp.append(ch)
            hyp_t.append(w["start"] + (w["end"] - w["start"]) * (q + 0.5) / len(s))
    hyp = "".join(hyp)
    dist, ops = edit_align(ref, hyp)
    nS = sum(1 for o in ops if o[0] == "S")
    nD = sum(1 for o in ops if o[0] == "D")
    nI = sum(1 for o in ops if o[0] == "I")
    spans, cur, last_h = [], None, None
    for k, (op, ri, hi) in enumerate(ops):
        if hi is not None:
            last_h = hi
        if op == "=":
            if cur:
                spans.append(cur)
                cur = None
            continue
        if cur is None:
            cur = dict(ops=[], k0=k)
        cur["ops"].append((op, ri, hi, last_h))
    if cur:
        spans.append(cur)
    out = []
    for sp in spans:
        rs = "".join(ref[o[1]] for o in sp["ops"] if o[1] is not None)
        hs = "".join(hyp[o[2]] for o in sp["ops"] if o[2] is not None)
        his = [o[2] for o in sp["ops"] if o[2] is not None] or [o[3] for o in sp["ops"] if o[3] is not None]
        ris = [o[1] for o in sp["ops"] if o[1] is not None]
        k0 = sp["k0"]
        r_before = "".join(ref[o[1]] for o in ops[max(0, k0 - 6):k0] if o[1] is not None)[-4:]
        k1 = k0 + len(sp["ops"])
        r_after = "".join(ref[o[1]] for o in ops[k1:k1 + 6] if o[1] is not None)[:4]
        li = ref_line[ris[0]] if ris else _near_ref_line(ops, k0, ref_line)
        t = round(hyp_t[his[0]], 2) if his else None
        numer = r"[영일이삼사오육칠팔구십백천만억점]+|퍼센트|[한두세네]|다섯|여섯|일곱|여덟|아홉|열|스물|스무"
        num = bool(re.search(r"[0-9]", hs) or any(x and re.fullmatch(f"(?:{numer})+", x) for x in (rs, hs)))
        out.append(dict(t=t, line=lines[li]["id"] if li is not None else None,
                        line_t0=lines[li].get("t0") if li is not None else None,
                        ref=rs, hyp=hs, n=len(sp["ops"]), context=f"{r_before}[{rs}]{r_after}", number_like=num))
    per_line = []
    for k, l in enumerate(lines):
        nerr = sum(1 for o in ops if o[0] in ("S", "D") and ref_line[o[1]] == k)
        nlen = sum(1 for q in ref_line if q == k)
        if nlen:
            per_line.append(dict(id=l["id"], t0=l.get("t0"), chars=nlen, errors=nerr, cer=round(nerr / nlen, 3)))
    out_sorted = sorted(out, key=lambda s: (-s["n"], s["t"] if s["t"] is not None else 0))
    return dict(read_numbers=read_numbers, outside_script_time=outside, ref_chars=len(ref), hyp_chars=len(hyp), distance=dist,
                cer=round(dist / max(len(ref), 1), 4), sub=nS, dele=nD, ins=nI, spans=len(out),
                top=out_sorted[:top], all_spans=sorted(out, key=lambda s: s["t"] if s["t"] is not None else 0),
                worst_lines=sorted(per_line, key=lambda x: -x["errors"])[:15])


# ----------------------------------------------------------------- evidence
def _f(v, nd=2, unit=""):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{nd}f}{unit}"
    return f"{v}{unit}"


def write_evidence(E, path):
    pr, ag = E["probe"], E.get("aggregate", {})
    L = [f"# watch-video 증거 — {E['label']}", ""]
    L.append(f"- 파일: `{E['video']}` · {pr['duration_s']:.1f} s ({mmss(pr['duration_s'])}) · "
             f"{pr['video']['w']}×{pr['video']['h']} · {pr['video']['fps']} fps · "
             f"소리 {pr.get('audio', {}).get('codec')} {pr.get('audio', {}).get('sr')} Hz {pr.get('audio', {}).get('ch')} ch")
    if pr.get("tags"):
        L.append("- 파일 메타 칸 (그대로 · 확인 전): " + " · ".join(f"{k}=「{v}」" for k, v in pr["tags"].items()))
    L.append(f"- 도구: {TOOL_VERSION} · 만든 때 {E['made_at']} · 전체 {E['wall_s']:.0f} s")
    A = E.get("asr")
    if A:
        L.append(f"- 받아쓰기: {A['engine']} {A['faster_whisper']} (ctranslate2 {A['ctranslate2']}) · 모델 `{A['model']['name']}`"
                 f" (model.bin sha256 {A['model'].get('model_bin_sha256', '—')[:16]}…) · {A['device']} {A['compute_type']} · "
                 f"스레드 {A['cpu_threads']} · beam {A['beam_size']} · 언어 {A['language']} · VAD {'켬' if A['vad_filter'] else '끔'} · "
                 f"모델 읽기 {A['load_s']} s · 받아쓰기 {A['transcribe_s']} s (소리 {A['audio_s']} s · 실시간 배수 {A['rtf']}) · 이 컴퓨터에서만")
    else:
        L.append(f"- 받아쓰기: 안 함 ({E.get('asr_skip', '—')})")
    L.append("- ⚠ 귀로 듣고 눈으로 보는 판정이 아니다 — 프레임 · 소리 신호를 잰 값이다.  해석은 [추정] 으로 적는다.")
    L += ["", "## 1. 구성", ""]
    L.append("| 항목 | 값 |")
    L.append("|---|---|")
    L.append(f"| 자막 | {ag.get('captions')} 개 (나눠 잡힌 것 합침 {E['captions_raw'] - ag.get('captions', 0)} · 짧은 상자 다시 잡음 {E.get('captions_rescued_short', 0)}) · 첫 자막 {_f(ag.get('first_caption_t0'))} s · 끝 자막 {_f(ag.get('last_caption_t1'))} s · 끝 화면 {_f(ag.get('end_screen_s'))} s |")
    gaps = ag.get("chapter_gaps") or []
    L.append(f"| 도입 | {_f(ag.get('intro_s'))} s (첫 장 경계까지) |")
    L.append(f"| 장 경계 (자막 없는 틈 ≥ {E['gap_min']} s) | {len(gaps)} 곳 · 길이 중앙 {_f(ag.get('chapter_gap_median'))} s · " + ", ".join(f"{mmss(g['t0'])} {g['dur']:.2f}s" for g in gaps[:14]) + " |")
    if ag.get("chapter_dur"):
        cd = ag["chapter_dur"]
        L.append(f"| 장 길이 (도입 뺌) | 중앙 {_f(cd.get('median'), 1)} s · {_f(cd.get('min'), 1)}–{_f(cd.get('max'), 1)} s |")
    L.append(f"| 장 카드 칸 | `{E['files'].get('cards', '—')}` (틈 가운데 칸 · 눈으로 확인) |")
    L += ["", "## 2. 화면", ""]
    sh_ = ag.get("shots", {})
    s15, s03 = ag.get("static_015", {}), ag.get("static_003", {})
    e15, e03 = ag.get("events_015", {}), ag.get("events_003", {})
    L.append("| 항목 | 값 |")
    L.append("|---|---|")
    L.append(f"| 구성 바뀜 (앞 구성 반 넘게 지워짐) | {sh_.get('n')} 번 · **{_f(sh_.get('per_min'))} / 분** · 길이 중앙 {_f(sh_.get('median'), 2)} s (p10 {_f(sh_.get('p10'), 2)} · p90 {_f(sh_.get('p90'), 2)} · 최대 {_f(sh_.get('max'), 2)}) |")
    L.append(f"| 변화 사건 | 문턱 0.15 = {e15.get('n')} 번 ({_f(e15.get('per_min'))} / 분 · 쌓기 {_f(e15.get('builds_per_min'))} / 분) · 문턱 0.03 = {e03.get('n')} 번 (**{_f(e03.get('per_min'))} / 분**) |")
    L.append(f"| 변화 없는 화면 최장 | 문턱 0.15 = {_f(s15.get('longest', [[0, None]])[0][1])} s ({mmss(s15.get('longest', [[0, 0]])[0][0])}) · 5 s 넘음 {s15.get('n_over_5s')} / 문턱 0.03 = **{_f(s03.get('longest', [[0, None]])[0][1])} s** ({mmss(s03.get('longest', [[0, 0]])[0][0])}) · 4 s 넘음 {s03.get('n_over_4s')} · 5 s 넘음 {s03.get('n_over_5s')} |")
    bo = e15.get("build_offset_after_caption", {})
    bp = e15.get("builds_per_caption", {})
    L.append(f"| 쌓기 | 자막 시작 뒤 중앙 {_f(bo.get('median'), 2)} s (p10 {_f(bo.get('p10'), 2)} · p90 {_f(bo.get('p90'), 2)}) · 자막 하나에 {_f(bp.get('mean'))} 번 · 없음 {_f(bp.get('zero_frac'), 3)} · 둘 이상 {_f(bp.get('two_plus_frac'), 3)} |")
    ink = E.get("ink", {})
    L.append(f"| 한 화면 (3 s 간격) | 개체 중앙 {_f(ink.get('nobj_median'), 1)} (p95 {_f(ink.get('nobj_p95'), 1)}) · 잉크 면적 중앙 {_f((ink.get('ink_median') or 0) * 100, 1)} % · 내용 경계 p5–p95 가로 {_f(ink.get('x_left_p5'))}–{_f(ink.get('x_right_p95'))} W · 세로 {_f(ink.get('y_top_p5'))}–{_f(ink.get('y_bottom_p95'))} H |")
    kinds = e15.get("kinds", {})
    L.append("| 사건 꼴 (문턱 0.15) | " + " · ".join(f"{k} {v['n']} (중앙 {v['dur_median']} s)" for k, v in sorted(kinds.items())) + " |")
    L += ["", "## 3. 자막", ""]
    cg = E.get("caption_geometry", {})
    L.append("| 항목 | 값 |")
    L.append("|---|---|")
    if cg.get("n"):
        L.append(f"| 상자 | {cg['n']} 개 잼 · 한 줄 {cg['one_line']} · 여러 줄 {cg['multi_line']} · 높이 중앙 {cg['box_h_px']['median']} px (**{cg['box_h_frac'] * 100:.1f} % H**) · 가운데 y **{cg['center_y_frac'] * 100:.1f} % H** · 아래 여백 {cg['bottom_margin_frac'] * 100:.1f} % H · 색 {tuple(cg['box_rgb_median'])} |")
        L.append(f"| 글자 | 높이 중앙 {cg['text_h_px']['median']} px (**{(cg['text_h_frac'] or 0) * 100:.1f} % H**) · 좌우 여백 중앙 {cg['side_pad_px']['median']} px · 상자 폭 중앙 {cg['width_frac']['median'] * 100:.0f} % W (p10 {cg['width_frac']['p10'] * 100:.0f} · p90 {cg['width_frac']['p90'] * 100:.0f}) · 가운데 x {cg['center_x_frac'] * 100:.1f} % W |")
    cc, cd_ = ag.get("caption_chars", {}), ag.get("caption_dur", {})
    L.append(f"| 글자 수 (받아쓰기를 자막 창에 나눈 것) | 중앙 **{_f(cc.get('median'), 0)}** (p10 {_f(cc.get('p10'), 0)} · p90 {_f(cc.get('p90'), 0)} · 최대 {_f(cc.get('max'), 0)}) · 22 자 넘음 {_f(ag.get('caption_over_22'))} · 빈 창 {_f(ag.get('caption_empty'))} |")
    L.append(f"| 길이 | 중앙 **{_f(cd_.get('median'), 2)} s** (p10 {_f(cd_.get('p10'), 2)} · p90 {_f(cd_.get('p90'), 2)}) |")
    L.append("| 자막 읽기 대조표 | " + " · ".join(f"`{os.path.basename(x)}`" for x in E["files"].get("caption_sheets", [])) + " |")
    L += ["", "## 4. 소리", ""]
    lu, au, ra, mb = E.get("loudness", {}), E.get("audio", {}), ag.get("rate", {}), E.get("music", {})
    rp = E.get("rate_pauses", {})
    L.append("| 항목 | 값 |")
    L.append("|---|---|")
    L.append(f"| 음량 | **{_f(lu.get('I_lufs'), 1)} LUFS** · LRA {_f(lu.get('LRA_lu'), 1)} LU · 참 최고점 {_f(lu.get('TP_dbtp'), 1)} dBTP |")
    if rp:
        L.append(f"| 말 빠르기 (ref_rate_pauses) | 발화 **{_f(rp.get('articulation_rate'))} 음절/s** (쉼 0.12 s 넘는 것 뺌) · 쉼 포함 {_f(rp.get('speaking_rate_incl_pauses'))} · 자막별 중앙 {_f(rp.get('caption_rate_median'))} (p10 {_f(rp.get('caption_rate_p10'))} · p90 {_f(rp.get('caption_rate_p90'))} · 변동계수 {_f(rp.get('caption_rate_cv'), 3)}) |")
        pf, pq, pc = rp.get("pause_after_final", {}), rp.get("pause_after_question", {}), rp.get("pause_after_clause", {})
        L.append(f"| 문장 끝 쉼 | 중앙 **{_f(pf.get('median'), 3)} s** (p10 {_f(pf.get('p10'), 3)} · p90 {_f(pf.get('p90'), 3)} · n {pf.get('n')}) · 물음 뒤 {_f(pq.get('median'), 3)} s (n {pq.get('n')}) · 문장 안 경계 쉼 없음 {_f((pc.get('zero_frac') or 0) * 100, 0)} % (n {pc.get('n')}) |")
        ff, fq = rp.get("final_f0_final", {}), rp.get("final_f0_question", {})
        L.append(f"| 끝 높이 | 평서 끝 {_f(ff.get('median_st'))} 반음 · '?' 물음 {_f(fq.get('median_st'))} 반음 |")
    if ra:
        L.append("| 장마다 빠르기 | " + " · ".join(f"{c['ch']}:{c['artic_rate']}" for c in ag.get("chapters", []) if c.get("artic_rate")) + " |")
    pz = au.get("pauses", {})
    L.append(f"| 쉼 (0.12 s 넘는 것) | {pz.get('n')} 개 · 중앙 {_f(pz.get('median'), 3)} s (p10 {_f(pz.get('p10'), 3)} · p90 {_f(pz.get('p90'), 3)}) |")
    f0 = au.get("f0", {})
    L.append(f"| 목소리 높이 | F0 중앙 **{_f(f0.get('median_hz'), 1)} Hz** (p5–p95 {_f(f0.get('p5_hz'), 1)}–{_f(f0.get('p95_hz'), 1)}) |")
    mo = mb.get("music_only_lufs", {})
    mc = mb.get("cards_lufs", {})
    L.append(f"| 음악 깔개 | 쉼 바닥 {_f(mb.get('pause_floor_dbfs'), 1)} dBFS · 쉼 side − mid {_f(mb.get('side_minus_mid_pause_db'), 1)} dB (말할 때 {_f(mb.get('side_minus_mid_speech_db'), 1)}) · 음악만 구간 (자막 없는 틈 ≥ {E['gap_min']} s · 앞 0.25 · 뒤 0.30 s 뺌) {mo.get('n', 0)} 곳 **{_f(mo.get('min'), 1)} ~ {_f(mo.get('max'), 1)} LUFS** (중앙 {_f(mo.get('median'), 1)} · 장 카드만 {_f(mc.get('min'), 1)} ~ {_f(mc.get('max'), 1)} · 끝 화면 {_f(mb.get('end_screen_lufs'), 1)}) |")
    pn = E.get("panels_summary")
    if pn is not None:
        L += ["", "## 5. 흰 패널 (문헌 · 화면 크롭)", ""]
        if pn.get("n"):
            L.append("| 항목 | 값 |")
            L.append("|---|---|")
            L.append(f"| 개수 | {pn['n']} 개 ({pn['per_min']} / 분) · 패널이 떠 있는 시간 {pn['screen_share'] * 100:.0f} % |")
            L.append(f"| 머무는 시간 | 중앙 {pn['dur']['median']} s (p10 {pn['dur']['p10']} · p90 {pn['dur']['p90']} · 최대 {pn['dur']['max']}) |")
            L.append(f"| 크기 | 폭 중앙 {pn['w_frac']['median'] * 100:.0f} % W (p10 {pn['w_frac']['p10'] * 100:.0f} · p90 {pn['w_frac']['p90'] * 100:.0f}) · 높이 중앙 {pn['h_frac']['median'] * 100:.0f} % H (p10 {pn['h_frac']['p10'] * 100:.0f} · p90 {pn['h_frac']['p90'] * 100:.0f}) · 면적 중앙 {pn['area_frac']['median'] * 100:.1f} % |")
            L.append(f"| 자리 | 가운데 x 중앙 {pn['cx']['median'] * 100:.0f} % W · 가운데 y 중앙 {pn['cy']['median'] * 100:.0f} % H · 위 끝 중앙 {pn['y0']['median'] * 100:.0f} % H · 아래 끝 p90 {pn['y1']['p90'] * 100:.0f} % H · 왼 {pn['position']['left']} · 가운데 {pn['position']['centre']} · 오른 {pn['position']['right']} |")
            L.append(f"| 들고 남 | 작게 시작해 커짐 {pn['entry_grow']} · 줄어 작은 칸으로 남음 {pn['exit_shrink']} (줄어드는 데 중앙 {pn['shrink_s'].get('median')} s · 작은 칸으로 남는 시간 중앙 {pn['parked_s'].get('median')} s) · 같은 크기로 자리 옮김 {pn['moved']} · 머무는 동안 크기 바뀜 (> 15 %) {pn['mid_zoom']} · 흔들림 (> 3 %) {pn['mid_pan']} · 겹쳐 잡혀 합친 것 {pn['merged']} |")
            L.append(f"| 강조 | 형광펜 (연보라) 있는 패널 {pn['with_highlight']} · 칠하기 시작 = 패널 뒤 중앙 {pn['t_highlight_start'].get('median')} s · 절반 = {pn['t_highlight_half'].get('median')} s · 남보라 테두리 상자 {pn['with_purple_frame']} · 안쪽 상자 {pn['with_inner_box']} · 회색 테두리 {pn['with_grey_border']} |")
            L.append(f"| 출처 줄 | 패널 아래 {pn['with_source_below']} / {pn['n']} · 패널과 틈 중앙 {_f((pn['source_gap_frac'].get('median') or 0) * 100, 2)} % H · 글자 높이 중앙 {_f((pn['source_h_frac'].get('median') or 0) * 100, 2)} % H · 왼쪽 끝 = 패널 왼쪽 + {_f((pn['source_x0_rel'].get('median') or 0) * 100, 2)} % W · 색 {tuple(pn['source_rgb']) if pn.get('source_rgb') else '—'} · 위 머리 글 {pn['with_header_above']} |")
            L.append(f"| 패널 안 글 | 줄 수 중앙 {pn['text_lines'].get('median')} · 줄 높이 중앙 {_f((pn['text_line_h_frac'].get('median') or 0) * 100, 2)} % H |")
            L.append("| 칸 | " + " · ".join(f"`{os.path.basename(x)}`" for x in E["files"].get("panel_sheets", [])) + " |")
            L += ["", "| # | 들어옴 | 나감 | 머묾 s | 폭 % W | 높이 % H | 가운데 (x, y) | 들고 남 | 형광펜 · 절반 때 | 남보라 테두리 | 출처 줄 아래 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
            for k, p in enumerate(E["panels"]["panels"]):
                d = p.get("detail") or {}
                s = d.get("source_below")
                L.append(f"| {k} | {mmss(p['t_in'])} | {mmss(p['t_out'])} | {p['dur']:.1f} | {p['w_frac'] * 100:.0f} | {p['h_frac'] * 100:.0f} | ({p['cx'] * 100:.0f}, {p['cy'] * 100:.0f}) | {('커짐 ' if p['grew_in'] else '') + ('줄어 남음 ' + _f(p['parked_s'], 1) + ' s' if p['shrank_out'] else '') + (' 옮김' if p['moved'] else '') or '—'} | {('있음 · ' + _f(p['t_highlight_half'], 2) + ' s') if p['highlight_max'] > 0.002 else '—'} | {'있음' if d.get('purple_frame') else '—'} | {('틈 ' + _f(s['gap_frac'] * 100, 2) + ' % H · 높이 ' + _f(s['h_frac'] * 100, 2) + ' % H') if s else '—'} |")
        else:
            L.append("흰 패널 없음.")
    if E.get("cer"):
        L += ["", "## 6. 대본 ↔ 받아쓰기 (CER)", ""]
        for key, lab in (("read_numbers", "숫자 · 단위를 읽는 꼴로 맞춘 뒤"), ("raw", "숫자를 그대로 둔 것")):
            c = E["cer"].get(key)
            if c:
                L.append(f"- {lab}: CER **{c['cer'] * 100:.2f} %** (대본 {c['ref_chars']} 자 · 받아쓰기 {c['hyp_chars']} 자 · 바뀜 {c['sub']} · 빠짐 {c['dele']} · 더함 {c['ins']} · 어긋난 곳 {c['spans']})")
        c = E["cer"].get("read_numbers")
        if c and c.get("outside_script_time"):
            o = c["outside_script_time"]
            L.append("- 대본 시간 밖 받아쓰기 (세지 않음 · 끝 화면 헛말 등): " + " · ".join(f"{mmss(w['start'])} {w['word'].strip()}" for w in o[:12]))
        c = E["cer"].get("read_numbers")
        if c:
            L += ["", "| # | 때 | 문장 | 대본 [어긋난 곳] | 받아쓰기 | 글자 | 숫자? |", "|---|---|---|---|---|---|---|"]
            for k, s in enumerate(c["top"][:25]):
                L.append(f"| {k + 1} | {mmss(s['t']) if s['t'] is not None else '—'} | {s['line']} | {s['context']} | {s['hyp'] or '(없음)'} | {s['n']} | {'예' if s['number_like'] else ''} |")
            L.append("")
            L.append("- ⚠ 어긋남 = TTS 가 잘못 읽은 곳 **또는** 받아쓰기가 잘못 들은 곳이다 — 가르는 것은 귀 (1저자).")
    L += ["", "## 7. 받아쓰기", ""]
    if A:
        sus = E.get("asr_suspicious", [])
        L.append(f"- 조각 {A['n_segments']} 개 · 낱말 {E.get('asr_words', 0)} 개 · 자막 창 밖 낱말 {E.get('asr_unassigned', 0)} 개 · 의심 조각 {len(sus)} 개 · 전문 = `{E['files'].get('transcript')}`")
        for s in sus[:15]:
            L.append(f"  - {mmss(s['start'])}–{mmss(s['end'])} {'/'.join(s['flags'])}: {s['text'][:60]}")
    else:
        L.append("- 없음")
    L += ["", "## 8. 파일 (이 폴더 · 리포 밖)", ""]
    for k, v in E["files"].items():
        if isinstance(v, list):
            L.append(f"- {k}: {len(v)} 개 — " + ", ".join(f"`{os.path.basename(x)}`" for x in v[:6]) + (" …" if len(v) > 6 else ""))
        else:
            L.append(f"- {k}: `{v}`")
    L += ["", "## 9. 잰 법 · 한계", "",
          "- 화면: `ref_framestats.py` (320×180 회색 · 프레임 차) → `ref_scenes.py` (구성 바뀜 = 앞 구성의 반 넘게 지워지는 사건 · 문턱 0.15 · 정지 최장은 0.03 도) · 잉크 = 3 s 간격 640×360 (자막 띠 뺌).",
          "- 자막: 상자 있는 구간의 가운데 칸을 원래 크기로 잘라 상자 (어두운 회색) · 흰 글자를 잼 · 같은 글자 상자가 이어지면 하나로 합침 · 글자 = 받아쓰기 낱말 (가운데 시각이 자막 창 안).  11-25 셋은 자막을 눈으로 읽었다.",
          "- 소리: 16 kHz 스테레오 → `audio_measure.py` (말 기준 p70 에서 14 dB 아래 0.12 s 넘으면 쉼 · YIN F0) · 음량 = ffmpeg ebur128 (원래 소리) · 빠르기 · 문장 끝 쉼 = `ref_rate_pauses.py`.",
          "- 흰 패널: 10 fps · 640×360 에서 흰 직사각형 (바탕보다 밝고 파란 기 없음) 을 따라가고, 가장 진하게 칠해진 칸 하나를 원래 크기로 다시 잼 (출처 줄 = 패널 아래 6 % H 안 회색 글자).",
          "- 못 하는 것: 귀로 듣기 (자연스러움 · 감정) · 글꼴 이름 · 효과음 유무 (없음이 아니라 못 찾음) · 받아쓰기 오류와 TTS 오류 가르기."]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def write_transcript(rep, meta, path, label):
    L = [f"# 받아쓰기 — {label} (이 컴퓨터에서만 · 리포에 넣지 않는다)", "",
         f"- {rep['engine']} {rep['faster_whisper']} · `{rep['model']['name']}` · {rep['compute_type']} · beam {rep['beam_size']}", ""]
    for s in rep["segments"]:
        L.append(f"[{mmss(s['start'])}–{mmss(s['end'])}] {s['text']}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ----------------------------------------------------------------- pipeline
def watch(a):
    import numpy as np
    T0 = time.time()
    video = os.path.abspath(a.video)
    out = os.path.abspath(a.out_dir)
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    os.makedirs(os.path.join(out, "keyframes"), exist_ok=True)
    label = a.label or os.path.splitext(os.path.basename(video))[0][:40]
    pr = probe(video)
    if "video" not in pr:
        raise SystemExit("no video stream")
    W, H, fps, dur = pr["video"]["w"], pr["video"]["h"], pr["video"]["fps"], pr["duration_s"]
    E = dict(label=label, video=video, probe=pr, made_at=time.strftime("%Y-%m-%d %H:%M:%S"), gap_min=a.gap_min,
             files={}, tool=TOOL_VERSION, timings={})

    def lap(k, t):
        E["timings"][k] = round(time.time() - t, 1)
    # --- audio
    t = time.time()
    wav = os.path.join(out, "audio16k_stereo.wav")
    have_audio = "audio" in pr
    if have_audio:
        sh(["ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vn", "-ac", "2", "-ar", "16000",
            "-c:a", "pcm_s16le", "-y", wav])
        E["loudness"] = loudness(video)
        run_tool("audio_measure.py", [wav, "--out", os.path.join(out, "audio.json"), "--npz",
                                      os.path.join(out, "audio_frames.npz")])
        E["audio"] = json.load(open(os.path.join(out, "audio.json"), encoding="utf-8"))
    lap("audio", t)
    # --- frames
    t = time.time()
    run_tool("ref_framestats.py", [video, "--out", os.path.join(out, "framestats.npz")])
    run_tool("ref_scenes.py", [os.path.join(out, "framestats.npz"), "--out", os.path.join(out, "scenes.json"),
                               "--fps", str(fps)])
    run_tool("ref_scenes.py", [os.path.join(out, "framestats.npz"), "--out", os.path.join(out, "scenes_003.json"),
                               "--fps", str(fps), "--evt-thr", "0.03"])
    sc = json.load(open(os.path.join(out, "scenes.json")))
    sc03 = json.load(open(os.path.join(out, "scenes_003.json")))
    lap("frames", t)
    # --- captions
    t = time.time()
    meta, geoms, raw, cap_sheets, rescued = caption_pass(video, sc, (W, H), fps, os.path.join(out, "sheets/captions"))
    E["captions_raw"] = raw
    E["captions_rescued_short"] = rescued
    E["caption_geometry"] = caption_geometry_summary(geoms, (W, H))
    json.dump(meta, open(os.path.join(out, "capmids.json"), "w"), ensure_ascii=False)
    json.dump(geoms, open(os.path.join(out, "caption_geom.json"), "w"), ensure_ascii=False)
    E["files"]["caption_sheets"] = cap_sheets
    lap("captions", t)
    # --- sheets / keyframes
    t = time.time()
    s1, nfr = interval_sheets(video, os.path.join(out, f"sheets/every{a.sheet_step:g}s"), step=a.sheet_step)
    E["files"]["interval_sheets"] = s1
    kt = [max(s["t0"] + 0.1, min(s["t1"] - 0.25, dur - 0.05)) for s in sc["scenes"]]
    kl = [f"scene {k:03d} · {mmss(s['t0'])}-{mmss(s['t1'])}" for k, s in enumerate(sc["scenes"])]
    ks, kf = grab_sheet(video, kt, fps, (W, H), os.path.join(out, "sheets/keyframes.jpg"), labels=kl,
                        save_dir=os.path.join(out, "keyframes"))
    E["files"]["keyframe_sheets"], E["files"]["keyframes"] = ks, kf
    gaps = [s for s in sc["caption_segments"] if not s["has_box"] and s["dur"] >= a.gap_min and s["t0"] > 1.0]
    if gaps:
        gt = [0.5 * (g["t0"] + g["t1"]) for g in gaps]
        cs, _ = grab_sheet(video, gt, fps, (W, H), os.path.join(out, "sheets/cards.jpg"),
                           labels=[f"gap {mmss(g['t0'])} {g['dur']:.2f}s" for g in gaps])
        E["files"]["cards"] = cs[0] if len(cs) == 1 else cs
    E["ink"] = ink_stats(video, skip_end_at=meta[-1]["t1"] if meta else None)
    lap("sheets", t)
    # --- ASR
    texts, words = [], []
    if a.asr == "on":
        if not have_audio:
            E["asr_skip"] = "소리 없음"
        else:
            if not (a.whisper_python and os.path.exists(a.whisper_python) and a.asr_model):
                raise SystemExit("ASR needs --whisper-python and --asr-model (or AVI_WHISPER_PYTHON / AVI_WHISPER_MODEL); "
                                 "use --asr off to skip")
            t = time.time()
            aj = os.path.join(out, "asr.json")
            rep = None
            if a.reuse_asr and os.path.exists(aj):
                old = json.load(open(aj, encoding="utf-8"))
                if abs(old.get("audio_s", -1) - dur) < 1.0 and old.get("language") == a.lang:
                    rep = old
                    rep["reused"] = True
            if rep is None:
                rep, msg = run_asr(wav, aj, a.whisper_python, a.asr_model, a.lang, a.asr_threads, a.beam, a.vad)
            E["asr"] = {k: v for k, v in rep.items() if k != "segments"}
            E["asr"]["n_segments"] = len(rep["segments"])
            words = asr_words(rep)
            shift, table = estimate_word_shift(words, meta)
            E["asr_word_shift_s"] = shift
            E["asr_word_shift_table"] = table
            texts, un = assign_words(words, meta, shift=shift)
            E["asr_words"], E["asr_unassigned"] = len(words), len(un)
            E["asr_unassigned_list"] = [dict(start=w["start"], end=w["end"], word=w["word"]) for w in un][:200]
            E["asr_suspicious"] = suspicious_segments(rep, meta)
            tr = os.path.join(out, "transcript.md")
            write_transcript(rep, meta, tr, label)
            E["files"]["transcript"] = tr
            with open(os.path.join(out, "captions_asr.txt"), "w", encoding="utf-8") as fh:
                for k, t_ in enumerate(texts):
                    fh.write(f"{k}\t{t_.replace('%', '퍼센트')}\n")
            lap("asr", t)
    else:
        E["asr_skip"] = "--asr off"
    # --- rate / pauses (needs caption text)
    if texts and have_audio and meta:
        run_tool("ref_rate_pauses.py", [os.path.join(out, "capmids.json"), os.path.join(out, "captions_asr.txt"),
                                        os.path.join(out, "audio_frames.npz"), "--out", os.path.join(out, "rate.json")])
        E["rate_pauses"] = json.load(open(os.path.join(out, "rate.json"), encoding="utf-8"))["summary"]
    # --- aggregate
    afr = np.load(os.path.join(out, "audio_frames.npz")) if have_audio else dict(tl=np.arange(2) * 0.01, pmask=np.zeros(2, bool))
    E["aggregate"] = aggregate(sc, sc03, meta, texts, afr, dur, fps, a.gap_min)
    if have_audio:
        E["music"] = music_bed(video, sc, meta, afr, dur, E["audio"], a.gap_min)
    # --- panels
    if a.panels:
        t = time.time()
        E["panels"] = detect_panels(video, fps, (W, H), dur, out)
        E["panels_summary"] = panel_summary(E["panels"], dur)
        E["files"]["panel_sheets"] = E["panels"]["sheets"]
        lap("panels", t)
    # --- script comparison
    if a.script:
        if not words:
            raise SystemExit("--script needs ASR words")
        lines = load_script(a.script, a.script_timing)
        E["cer"] = dict(read_numbers=compare_script(lines, words, True), raw=compare_script(lines, words, False))
        E["cer"]["script"] = os.path.abspath(a.script)
        json.dump(E["cer"], open(os.path.join(out, "cer.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        E["files"]["cer"] = os.path.join(out, "cer.json")
    if have_audio and not a.keep_wav:
        os.remove(wav)
    else:
        E["files"]["wav"] = wav
    E["wall_s"] = round(time.time() - T0, 1)
    E["files"]["evidence_md"] = os.path.join(out, "evidence.md")
    E["files"]["evidence_json"] = os.path.join(out, "evidence.json")
    if E.get("audio"):
        E["audio"]["f0"].pop("per_run", None)
        E["audio"]["pauses"].pop("list", None)
    with open(os.path.join(out, "evidence.json"), "w", encoding="utf-8") as fh:
        json.dump(E, fh, ensure_ascii=False, indent=1, default=float)
    write_evidence(E, os.path.join(out, "evidence.md"))
    return E


# ----------------------------------------------------------------- selftest
def _synth_video(path, W=640, H=360, fps=30, dur=14.0):
    """Synthetic reference-style video: beige page, caption box, builds, a scene
    change, a white panel with a drawn highlight and a source line, a 4.2 s
    caption-free chapter card, voiced tone 'speech' (F0 140 Hz) + stereo bed."""
    import wave
    import numpy as np
    from PIL import Image, ImageDraw
    caps = [(0.30, 2.30, "첫 번째 자막입니다"), (2.30, 4.30, "둘째 자막은 조금 더 깁니다"),
            (4.30, 6.00, "셋째 자막에는 패널이"), (10.20, 12.00, "넷째 자막은 물음일까요?"),
            (12.00, 12.90, "다섯째 자막으로"), (12.90, 13.40, "끝")]
    sr = 44100
    tt = np.arange(int(dur * sr)) / sr
    voice = np.zeros_like(tt)
    x = sum(np.sin(2 * np.pi * 140 * k * tt) / k for k in range(1, 9))
    env = 0.7 + 0.3 * np.sin(2 * np.pi * 7 * tt)
    for t0, t1, _ in caps:
        m = (tt >= t0 + 0.15) & (tt < t1 - 0.25)
        voice += np.where(m, 0.12 * x * env, 0.0)
    left = voice + 0.02 * np.sin(2 * np.pi * 220 * tt)
    right = voice + 0.02 * np.sin(2 * np.pi * 277 * tt)
    st = np.clip(np.stack([left, right], 1), -1, 1)
    wavp = path + ".wav"
    w = wave.open(wavp, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
    w.close()
    fcap, fsrc, fttl = font(14), font(9), font(16)
    px0, py0, px1, py1 = int(0.25 * W), int(0.22 * H), int(0.75 * W), int(0.55 * H)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-i", wavp, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", path], stdin=subprocess.PIPE)
    n = int(dur * fps)
    for i in range(n):
        t = i / fps
        im = Image.new("RGB", (W, H), (247, 237, 228))
        d = ImageDraw.Draw(im)

        def alpha(ta, tb, fade=0.2):
            if t < ta or t >= tb:
                return 0.0
            return min(1.0, (t - ta) / fade)

        def mix(c, al, bg=(247, 237, 228)):
            return tuple(int(round(bg[k] * (1 - al) + c[k] * al)) for k in range(3))
        a1 = alpha(0.8, 4.3)
        if a1:
            d.ellipse([90, 100, 190, 200], fill=mix((26, 20, 16), a1))
        a2 = alpha(2.9, 4.3)
        if a2:
            d.ellipse([440, 110, 520, 190], fill=mix((78, 68, 226), a2))
        if 4.5 <= t < 6.0:
            d.rectangle([px0 - 1, py0 - 1, px1, py1], outline=(205, 200, 198))
            d.rectangle([px0, py0, px1 - 1, py1 - 1], fill=(255, 255, 255))
            hl_w = 0 if t < 5.0 else int(min(1.0, (t - 5.0) / 0.5) * 220)
            if hl_w:
                d.rectangle([px0 + 14, py0 + 30, px0 + 14 + hl_w, py0 + 42], fill=(208, 204, 240))
            for k, wl in enumerate((260, 280, 240, 150)):
                y = py0 + 16 + 14 * k
                d.rectangle([px0 + 14, y + 2, px0 + 14 + wl, y + 7], fill=(60, 56, 54))
            d.text((px0, py1 + 4), "example.org", fill=(132, 124, 120), font=fsrc)
            d.rectangle([px0 + 8, py0 + 54, px0 + 300, py0 + 78], outline=(78, 68, 226), width=2)
        if 10.4 <= t < 13.4:                    # second panel: shrinks to a parked thumbnail at 11.6-11.9 s
            sc = 1.0 if t < 11.6 else max(0.25, 1.0 - (t - 11.6) / 0.3 * 0.75)
            qx0, qy0, qx1, qy1 = 0.62 * W, 0.12 * H, 0.92 * W, 0.40 * H
            cx_, cy_ = (qx0 + qx1) / 2, (qy0 + qy1) / 2
            hw, hh_ = (qx1 - qx0) / 2 * sc, (qy1 - qy0) / 2 * sc
            d.rectangle([int(cx_ - hw), int(cy_ - hh_), int(cx_ + hw), int(cy_ + hh_)], fill=(255, 255, 255),
                        outline=(205, 200, 198))
            if sc > 0.5:
                for k in range(3):
                    y = int(cy_ - hh_ + 12 + 12 * k)
                    d.rectangle([int(cx_ - hw + 10), y, int(cx_ + hw - 30), y + 4], fill=(60, 56, 54))
        ac = alpha(6.6, 9.6, 0.3)
        if ac:
            d.line([int(0.3 * W), int(0.45 * H), int(0.7 * W), int(0.45 * H)], fill=mix((26, 20, 16), ac), width=2)
            for k in range(5):
                cx = int(0.3 * W + k * 0.1 * W)
                d.ellipse([cx - 6, int(0.45 * H) - 6, cx + 6, int(0.45 * H) + 6],
                          fill=mix((78, 68, 226) if k == 1 else (26, 20, 16), ac))
            d.text((W // 2, int(0.56 * H)), "둘째 장 제목", fill=mix((26, 20, 16), ac), font=fttl, anchor="mm")
        if t >= 10.2 and t < 13.4:
            d.rectangle([260, 120, 380, 200], fill=mix((78, 68, 226), alpha(10.2, 13.4)))
            if t >= 11.0:
                d.line([200, 230, 200 + int(min(1, (t - 11.0) / 0.5) * 240), 230], fill=(26, 20, 16), width=3)
        if t >= 13.5:
            d.text((W // 2, H // 2), "끝", fill=(26, 20, 16), font=fttl, anchor="mm")
        for t0, t1, txt in caps:
            if t0 <= t < t1:
                tw = d.textlength(txt, font=fcap)
                bh = int(round(0.079 * H))
                cy = int(round(0.904 * H))
                bx0, bx1 = int(W / 2 - tw / 2 - 11), int(W / 2 + tw / 2 + 11)
                d.rectangle([bx0, cy - bh // 2, bx1, cy - bh // 2 + bh - 1], fill=(89, 83, 78))
                d.text((W / 2, cy), txt, fill=(255, 252, 250), font=fcap, anchor="mm")
        p.stdin.write(np.asarray(im, np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wavp)
    return caps


def selftest(a):
    tmp = tempfile.mkdtemp(prefix="avi_watch_selftest_")
    ok, fail = [], []

    def check(name, cond, info=""):
        (ok if cond else fail).append(f"{name} {info}".strip())
        print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))
    try:
        # unit: caption text cleaning + word assignment
        caps = [dict(t0=0.0, t1=1.0), dict(t0=1.0, t1=2.5), dict(t0=4.0, t1=5.0)]
        words = [dict(start=0.1, end=0.4, word=" 오늘은"), dict(start=0.45, end=0.95, word=" 두"),
                 dict(start=0.97, end=1.2, word=" 가지를."), dict(start=1.3, end=1.9, word=" 보겠습니다."),
                 dict(start=3.0, end=3.4, word=" 음악"), dict(start=4.1, end=4.6, word=" 4.3"),
                 dict(start=4.6, end=4.9, word="%,")]
        txt, un = assign_words(words, caps)
        check("assign_words", txt == ["오늘은 두", "가지를 보겠습니다", "4.3%"] and len(un) == 1, str(txt))
        # unit: word-time lag estimate (words 0.2 s late against the caption windows)
        caps3 = [dict(t0=float(k), t1=float(k + 1)) for k in range(6)]
        lw = []
        for k in range(6):
            lw += [dict(start=k + 0.05 + 0.2, end=k + 0.50 + 0.2, word=f" a{k}"),
                   dict(start=k + 0.52 + 0.2, end=k + 0.95 + 0.2, word=f" b{k}")]
        sft, _ = estimate_word_shift(lw, caps3)
        t3, _ = assign_words(lw, caps3, shift=sft)
        check("word_shift", 0.1 <= sft <= 0.25 and t3[2] == "a2 b2", f"shift {sft} {t3[:3]}")
        t4, u4 = assign_words([dict(start=4.45, end=4.75, word=" 먼저")], caps)
        check("lead_word_to_next_caption", t4[2] == "먼저" and not u4, str(t4))
        # unit: CER with number reading
        lines = [dict(id="a", text="손으로 섞으면 오 점 일 퍼센트였어요."), dict(id="b", text="세 배 넘게 차이 났습니다.")]
        hw = [dict(start=0.0, end=0.5, word=" 손으로"), dict(start=0.5, end=1.0, word=" 섞으면"),
              dict(start=1.0, end=1.2, word=" 5"), dict(start=1.2, end=1.6, word=".1%였어요."), dict(start=2.0, end=2.4, word=" 세"),
              dict(start=2.4, end=2.8, word=" 배"), dict(start=2.8, end=3.2, word=" 넘게"),
              dict(start=3.2, end=3.6, word=" 차이"), dict(start=3.6, end=4.2, word=" 났습니다.")]
        c1 = compare_script(lines, hw, True)
        c0 = compare_script(lines, hw, False)
        check("cer_numbers_read", c1["cer"] == 0.0, f"cer {c1['cer']}")
        check("cer_raw_counts_digits", c0["cer"] > 0.0, f"cer {c0['cer']}")
        hw2 = [dict(w) for w in hw]
        hw2[4] = dict(start=2.0, end=2.4, word=" 네")
        c2 = compare_script(lines, hw2, True)
        sp = c2["top"][0] if c2["top"] else {}
        check("cer_one_sub_span", c2["sub"] == 1 and c2["dele"] == 0 and c2["ins"] == 0 and sp.get("line") == "b"
              and abs((sp.get("t") or 0) - 2.2) < 0.01 and sp.get("ref") == "세" and sp.get("hyp") == "네",
              f"{c2['sub']}/{c2['dele']}/{c2['ins']} {sp}")
        d, ops = edit_align("kitten", "sitting")
        check("levenshtein", d == 3, str(d))
        check("native_numerals", norm_chars("17배 · 4명 가운데 3명 · 1.4%") == "열일곱배네명가운데세명일점사퍼센트",
              norm_chars("17배 · 4명 가운데 3명 · 1.4%"))
        tl = [dict(id="a", text="세 배 넘게", t0=0.0, t1=1.0)]
        tw = [dict(start=0.1, end=0.5, word=" 3배"), dict(start=0.5, end=0.9, word=" 넘게"),
              dict(start=3.0, end=3.5, word=" 다음"), dict(start=3.5, end=4.0, word=" 영상에서")]
        c3 = compare_script(tl, tw, True)
        check("outside_script_time", c3["cer"] == 0.0 and len(c3["outside_script_time"]) == 2,
              f"cer {c3['cer']} outside {len(c3['outside_script_time'])}")
        # synthetic video end to end (ASR off unless --with-asr)
        vid = os.path.join(tmp, "synth.mp4")
        caps = _synth_video(vid)
        args = argparse.Namespace(video=vid, out_dir=os.path.join(tmp, "out"), label="selftest",
                                  asr="on" if a.with_asr else "off", whisper_python=a.whisper_python,
                                  asr_model=a.asr_model, lang="ko", asr_threads=a.asr_threads, beam=a.beam, vad=False,
                                  sheet_step=1.0, panels=True, script=None, script_timing=None, keep_wav=False,
                                  gap_min=GAP_MIN, reuse_asr=False)
        E = watch(args)
        ag = E["aggregate"]
        check("probe_duration", abs(E["probe"]["duration_s"] - 14.0) < 0.2, str(E["probe"]["duration_s"]))
        check("captions_6", ag["captions"] == 6 and E["captions_rescued_short"] == 1,
              f"{ag['captions']} rescued {E['captions_rescued_short']}")
        cm = json.load(open(os.path.join(tmp, "out", "capmids.json")))
        check("caption_times", all(abs(m["t0"] - c[0]) < 0.07 and abs(m["t1"] - c[1]) < 0.07 for m, c in zip(cm, caps)),
              str([(m["t0"], m["t1"]) for m in cm]))
        cg = E["caption_geometry"]
        check("caption_box_h", abs(cg["box_h_frac"] - 0.079) < 0.008, str(cg["box_h_frac"]))
        check("caption_center_y", abs(cg["center_y_frac"] - 0.904) < 0.008, str(cg["center_y_frac"]))
        check("caption_one_line", cg["one_line"] == 6, str(cg["one_line"]))
        gaps = ag.get("chapter_gaps") or []
        check("chapter_gap", len(gaps) == 1 and abs(gaps[0]["dur"] - 4.2) < 0.1 and abs(ag["intro_s"] - 6.0) < 0.07,
              str(gaps))
        check("scenes", ag["shots"]["n"] >= 3, str(ag["shots"]["n"]))
        check("events_003_ge_015", ag["events_003"]["n"] >= ag["events_015"]["n"] > 0,
              f"{ag['events_003']['n']} / {ag['events_015']['n']}")
        check("static_longest", 0 < ag["static_003"]["longest"][0][1] < 14, str(ag["static_003"]["longest"][:2]))
        lu = E["loudness"]
        check("loudness", lu["I_lufs"] is not None and -40 < lu["I_lufs"] < -5, str(lu))
        f0 = E["audio"]["f0"]["median_hz"]
        check("f0_140", abs(f0 - 140) / 140 < 0.08, str(f0))
        mo = E["music"]["music_only_lufs"]
        check("music_only", mo.get("n", 0) >= 1 and mo["median"] < lu["I_lufs"] - 10, str(mo))
        smp = E["music"]["side_minus_mid_pause_db"]
        check("stereo_bed", smp is not None and smp > -10, str(smp))
        ps = E["panels"]["panels"]
        p0 = ps[0] if ps else {}
        check("panel_two", len(ps) == 2, str([(p["t_in"], p["t_out"]) for p in ps]))
        if len(ps) == 2:
            p1 = ps[1]
            check("panel_shrink_park", p1["shrank_out"] and abs(p1["t_out"] - 11.7) <= 0.25
                  and 1.2 <= (p1["parked_s"] or 0) <= 2.2 and abs(p1["t_in"] - 10.4) <= 0.15,
                  f"{p1['t_in']}-{p1['t_out']} shrank {p1['shrank_out']} {p1['shrink_s']} parked {p1['parked_s']}")
            check("panel_purple_frame", bool((p0.get("detail") or {}).get("purple_frame")),
                  str((p0.get("detail") or {}).get("purple_frames")))
        if ps:
            check("panel_time", abs(p0["t_in"] - 4.5) <= 0.3 and abs(p0["t_out"] - 6.0) <= 0.3, f"{p0['t_in']}-{p0['t_out']}")
            check("panel_box", abs(p0["cx"] - 0.5) < 0.02 and abs(p0["w_frac"] - 0.5) < 0.02 and abs(p0["h_frac"] - 0.33) < 0.03,
                  f"cx {p0['cx']} w {p0['w_frac']} h {p0['h_frac']}")
            check("panel_highlight", p0["highlight_max"] > 0.002 and p0["t_highlight_half"] is not None
                  and 0.3 <= p0["t_highlight_half"] <= 1.2, f"{p0['highlight_max']} {p0['t_highlight_half']}")
            d = p0.get("detail") or {}
            check("panel_source_below", bool(d.get("source_below")), str(d.get("source_below")))
            check("panel_text_lines", d.get("text_lines", 0) >= 3, str(d.get("text_lines")))
        out = os.path.join(tmp, "out")
        check("sheets", len(E["files"]["interval_sheets"]) >= 1 and len(E["files"]["keyframes"]) >= 3
              and len(E["files"]["caption_sheets"]) >= 1 and bool(E["files"].get("cards")),
              f"{len(E['files']['keyframes'])} keyframes")
        check("evidence_files", os.path.getsize(os.path.join(out, "evidence.md")) > 1000
              and "aggregate" in json.load(open(os.path.join(out, "evidence.json"))))
        check("wav_removed", not os.path.exists(os.path.join(out, "audio16k_stereo.wav")))
        # rate path with known caption text (what a perfect ASR would give)
        with open(os.path.join(out, "captions_known.txt"), "w", encoding="utf-8") as fh:
            for k, c in enumerate(caps):
                fh.write(f"{k}\t{c[2]}\n")
        run_tool("ref_rate_pauses.py", [os.path.join(out, "capmids.json"), os.path.join(out, "captions_known.txt"),
                                        os.path.join(out, "audio_frames.npz"), "--out", os.path.join(out, "rate_known.json")])
        rs = json.load(open(os.path.join(out, "rate_known.json"), encoding="utf-8"))["summary"]
        from korean_text import syllables
        exp = sum(syllables(c[2]) for c in caps) / sum(c[1] - c[0] - 0.40 for c in caps)
        check("rate_known_text", abs(rs["articulation_rate"] - exp) / exp < 0.08, f"{rs['articulation_rate']} vs {exp:.2f}")
        if a.with_asr:
            check("asr_ran", "asr" in E and E["asr"]["transcribe_s"] >= 0 and os.path.exists(os.path.join(out, "asr.json")),
                  f"{E.get('asr', {}).get('model', {}).get('name')} {E.get('asr', {}).get('transcribe_s')} s")
    finally:
        if a.keep:
            print("kept:", tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nselftest: PASS {len(ok)} · FAIL {len(fail)}")
    return 0 if not fail else 1


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "_asr":
        return asr_main(sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video", nargs="?")
    ap.add_argument("--out-dir")
    ap.add_argument("--label")
    ap.add_argument("--asr", choices=["on", "off"], default="on")
    ap.add_argument("--whisper-python", default=os.environ.get("AVI_WHISPER_PYTHON"))
    ap.add_argument("--asr-model", default=os.environ.get("AVI_WHISPER_MODEL"))
    ap.add_argument("--lang", default="ko")
    ap.add_argument("--asr-threads", type=int, default=4)
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--vad", action="store_true", help="faster-whisper VAD filter (default off)")
    ap.add_argument("--sheet-step", type=float, default=1.0)
    ap.add_argument("--panels", action="store_true", help="track white panels (paper / screen crops)")
    ap.add_argument("--script", help="reference text: AVI scenes.json (line 'say') or one line per sentence")
    ap.add_argument("--script-timing", help="AVI timing.json (line t0/t1) for the reference lines")
    ap.add_argument("--keep-wav", action="store_true")
    ap.add_argument("--reuse-asr", action="store_true", help="reuse asr.json in --out-dir if it matches the audio")
    ap.add_argument("--gap-min", type=float, default=GAP_MIN)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--with-asr", action="store_true", help="selftest: also run the ASR process")
    ap.add_argument("--keep", action="store_true", help="selftest: keep the temp folder")
    a = ap.parse_args()
    if a.selftest:
        return selftest(a)
    if not a.video or not a.out_dir:
        ap.error("VIDEO and --out-dir are needed")
    E = watch(a)
    print(f"evidence: {E['files']['evidence_md']}  ({E['wall_s']} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
