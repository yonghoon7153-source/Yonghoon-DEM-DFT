#!/usr/bin/env python3
"""ep04 렌더 뒤 — 우리 데이터 장면 클립 (scenes.json 의 overlay_clips) 을 렌더러 영상의 같은 자리에 얹는다.

  python3 -I preview_overlay.py EP_DIR IN.mp4 OUT.mp4 [--timing EP_DIR/audio/timing.json] [--dry]

- 렌더러 (avi.py render) 는 클립 자리에 그 클립의 마지막 장 (assets/*_end_crop.png · disc_end.png) 을 깐다 →
  여기서 클립을 그 위에 얹고, 클립이 끝나면 같은 그림이 이어진다 (덮는 창 = 클립 길이 · 샷 끝을 넘으면 샷 끝에서 자름 + 알림).
- 시각 = 렌더러와 같은 시간표 (avi_timeline.build · 같은 --timing) 의 닻 (at) 을 같은 함수로 푼다.
- 덮는 자리는 자막 띠 (y ≥ 933) 밖이라 자막을 가리지 않는다 (build_scenes.CROP).
- 리포 밖 작업 폴더에서 돌린다 (영상 · 자산은 리포에 넣지 않는다) · ffmpeg -threads 1 · nice 19.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import avi_timeline as T  # noqa: E402

FPS = 30


def probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def plan(ep_dir, timing=None):
    ep = T.load(os.path.join(ep_dir, "scenes.json"))
    tl = T.build(ep, timing)
    shots = {s["id"]: s for s in tl["shots"]}
    rows, warns = [], []
    for c in ep.get("overlay_clips", []):
        sh = shots[c["shot"]]
        t0 = T.resolve(c["at"], tl, sh)
        path = c["src"] if os.path.isabs(c["src"]) else os.path.join(ep_dir, c["src"])
        dur = probe_dur(path) / float(c.get("speed", 1.0))
        t1 = t0 + dur
        if t0 < sh["t_start"] - 1e-6:
            raise SystemExit(f"{c['id']}: 시작 {t0:.2f} s 가 샷 {sh['id']} 시작 {sh['t_start']:.2f} s 보다 앞")
        if t1 > sh["t_end"] + 1e-6:
            warns.append(f"{c['id']}: 클립 끝 {t1:.2f} s > 샷 {sh['id']} 끝 {sh['t_end']:.2f} s → 샷 끝에서 자름 "
                         f"({t1 - sh['t_end']:.2f} s 잘림)")
            t1 = sh["t_end"]
        rows.append(dict(id=c["id"], src=path, t0=round(t0, 3), t1=round(t1, 3), clip_s=round(dur, 3), shot=sh["id"],
                         shot_end=round(sh["t_end"], 3), dest=c["dest"], crop=c.get("crop"), scale=c.get("scale", 1.0),
                         speed=c.get("speed", 1.0), hold_after_s=round(sh["t_end"] - t1, 2)))
    return rows, warns


def run(ep_dir, inp, out, timing=None, dry=False):
    rows, warns = plan(ep_dir, timing)
    for w in warns:
        print("⚠", w, file=sys.stderr)
    cmd = ["nice", "-n", "19", "ffmpeg", "-v", "error", "-y", "-i", inp]
    for r in rows:
        cmd += ["-i", r["src"]]
    parts, last = [], "0:v"
    for k, r in enumerate(rows, 1):
        f = []
        if r["crop"]:
            x, y, w, h = r["crop"]
            f.append(f"crop={w}:{h}:{x}:{y}")
            sw, shh = w, h
        else:
            sw, shh = 1920, 1080
        if abs(float(r["scale"]) - 1.0) > 1e-6:
            f.append(f"scale={int(round(sw * r['scale'] / 2) * 2)}:{int(round(shh * r['scale'] / 2) * 2)}")
        f.append(f"setpts=(PTS-STARTPTS)/{float(r['speed']):.6f}+{r['t0']:.3f}/TB")
        parts.append(f"[{k}:v]{','.join(f)}[c{k}]")
        t1e = r["t1"] - 0.5 / FPS
        parts.append(f"[{last}][c{k}]overlay=x={r['dest'][0]}:y={r['dest'][1]}:eof_action=pass:"
                     f"enable='between(t,{r['t0']:.3f},{t1e:.3f})'[v{k}]")
        last = f"v{k}"
    cmd += ["-filter_complex", ";".join(parts), "-map", f"[{last}]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "1", "-c:a", "copy", "-movflags", "+faststart", out]
    print(json.dumps(dict(clips=rows, warnings=warns), ensure_ascii=False, indent=1))
    if dry:
        print(" ".join(cmd))
        return 0
    return subprocess.run(cmd).returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ep")
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--timing")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    return run(a.ep, a.inp, a.out, a.timing, a.dry)


if __name__ == "__main__":
    sys.exit(main())
