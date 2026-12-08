"""C4-A 폰트 캐시 단계 (원장 §153 의 (가) · §154 승인) — 봉인 venv python `-I -B` 로 `import matplotlib.font_manager` 1 회.

matplotlib 은 캐시가 없으면 import 때 `fc-list` 로 폰트 목록을 만든다 (font_manager 257 · 261 · 1852 행). C4-A 의 c 에서는 그 하위 프로세스가 계수기에 막히므로,
venv 밖 폴더 (`MPLCONFIGDIR`) 에 캐시를 미리 만든다. 자료는 쓰지 않는다. 기록은 이 파일 옆에 x 모드로 쓴다.
usage: /usr/bin/python3.11 -I -B make_mpl_cache.py
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

SP = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"
VENV_PY = SP + "/reil_env18/venv/bin/python"
MPL = Path(SP + "/c4a_mplconfig_20261208")
OUT = Path(__file__).resolve().parent
CODE = ("import json, sys, time\n"
        "t = time.monotonic()\n"
        "import matplotlib, matplotlib.font_manager as fm\n"
        "print(json.dumps({'matplotlib': matplotlib.__version__, 'cachedir': matplotlib.get_cachedir(), 'configdir': matplotlib.get_configdir(),\n"
        "                  'n_ttf': len(fm.fontManager.ttflist), 'n_afm': len(fm.fontManager.afmlist), 'elapsed_s': round(time.monotonic() - t, 3),\n"
        "                  'executable': sys.executable, 'isolated': sys.flags.isolated, 'dont_write_bytecode': sys.dont_write_bytecode}))\n")


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def listing(root):
    out = []
    for p in sorted(Path(root).rglob("*")):
        if p.is_file():
            b = p.read_bytes()
            out.append({"path": str(p.relative_to(root)), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
    return out


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    if MPL.exists():
        print(f"이미 있음 — 하지 않는다: {MPL}", file=sys.stderr)
        return 2
    MPL.mkdir()
    env = {"HOME": "/root", "PATH": "/usr/bin:/bin", "MPLCONFIGDIR": str(MPL)}
    argv = [VENV_PY, "-I", "-B", "-c", CODE]
    fc_before = sorted(os.listdir("/root/.cache/fontconfig")) if os.path.isdir("/root/.cache/fontconfig") else None
    start, t0 = utc(), time.monotonic()
    p = subprocess.run(argv, cwd=SP, env=env, capture_output=True, timeout=300)
    elapsed = round(time.monotonic() - t0, 3)
    fc_after = sorted(os.listdir("/root/.cache/fontconfig")) if os.path.isdir("/root/.cache/fontconfig") else None
    for name, data in (("stdout.log", p.stdout), ("stderr.log", p.stderr)):
        with open(OUT / name, "xb") as f:
            f.write(data)
    rec = {"kind": "C4A_MPL_CACHE_STEP", "basis": "원장 §153 (가) · §154", "argv": argv, "cwd": SP, "env": env,
           "start_utc": start, "end_utc": utc(), "elapsed_s": elapsed, "rc": p.returncode,
           "stdout_sha256": hashlib.sha256(p.stdout).hexdigest(), "stderr_sha256": hashlib.sha256(p.stderr).hexdigest(),
           "mplconfig_files": listing(MPL), "fontconfig_cache_before": fc_before, "fontconfig_cache_after": fc_after,
           "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    with open(OUT / "run.json", "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"rc": p.returncode, "elapsed_s": elapsed, "files": rec["mplconfig_files"]}, ensure_ascii=False))
    return 0 if p.returncode == 0 and rec["mplconfig_files"] else 1


if __name__ == "__main__":
    sys.exit(main())
