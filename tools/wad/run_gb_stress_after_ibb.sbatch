#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 16
#SBATCH --gres=gpu:rtx3090:4
#SBATCH -t 6-00:00:00
#SBATCH -o %x_%j.log
# run_gb_stress_after_ibb.sbatch — 앞 이완 잡이 끝난 폴더에서 입계 이완 끝 구조로 stress 입력 (카드 R4 · SCF 한 번) 을 그 자리에서 만들고
#   봉인된 실행기 (run_gb_relax_ibb.sbatch) 로 넘긴다. 앞 잡이 밤에 끝나도 사람을 기다리지 않게 하려는 것이다 (낼 때는 아직 입력을 만들 수 없다).
#   sbatch -J gbstr110 --gres=gpu:rtx3090:4 -c 16 --dependency=afterany:<앞 잡> \
#     --export=NGPU=4,FROM=<앞 잡 폴더>,KEY=110_0.47,REPO=<도구 폴더>,EXPECTED_PP_SUMS_SHA256=<sha>,HOME=…,PATH=…,LD_LIBRARY_PATH=… tools/wad/run_gb_stress_after_ibb.sbatch
#   하는 일: ① 도구 · 실행기 지문 ② 앞 잡의 입계 이완이 제대로 끝났나 (영수증 · 입력 · 출력 지문) → 회수 때와 같은 꼴 (PP 경로의 홈 → ~) 로 사본
#     ③ gb_rigid_separation.py prepare --stress (새 저장소 꼴 폴더 ~/work/ibb_jobs/input_<잡이름>_<JOBID>) ④ 실행기로 넘김 (exec).
#   사본의 자리 · 이름 · 바이트가 회수본과 같아서, 여기서 만든 봉인은 회수 뒤 저장소에서 만드는 것과 같다 (test_submit_gbstress.sh 가 진짜 111 이완과 110 대역으로 본다).
#   앞 잡의 열린 이완 (뒤 단계) 이 멈췄어도 입계 이완만 끝났으면 돈다 · 입계 이완이 안 끝났으면 STOPPED.txt 를 남기고 몇 초 만에 끝난다.
# 못 하는 것: 판독하지 않는다 (read --relax --stress_dir) · 메모리로 죽은 stress 를 다시 내지 않는다 (카드 R4 — 사람이 정한다) ·
#   회수 블록이 .out 을 PP 경로 말고 다른 자리도 가리면 지문이 달라진다 (그러면 판독이 '이 이완 폴더의 출력에서 만든 폴더가 아니다' 로 잡는다).
set -u
FROM=${FROM:?FROM = 앞 이완 잡 폴더}; KEY=${KEY:?KEY = 입력 이름}; REPO=${REPO:?REPO = 도구 폴더}
PYX=${PYX:-$HOME/apps/miniforge3/envs/uma/bin/python}
TOOL_SHA256=da43eba31b94b591346f691f9ed23bc1d9fc44697650f363d9c7a8abb2cee1a0
RUNNER_SHA256=a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3
N=${SLURM_JOB_NAME:-gbstr}_${SLURM_JOB_ID:-0}
R=$HOME/work/ibb_jobs/$N; M=$HOME/work/ibb_jobs/input_$N; J=$(basename "$FROM")
RAW=db/raw/dem_req03_gb_relax_stage2_2026_12_15/$J; IN=db/inputs/dem_req03_gb_stress_2026_12_23/$KEY
mkdir -p "$R" || { echo "STOP: 잡 폴더를 못 만든다"; exit 2; }
stop() { echo "STOP 입력 만들기 — $2" | tee "$R/STOPPED.txt"; echo "RC=$1 WALL_S=0" > "$R/done.txt"; exit "$1"; }

# ① 지문 (기다리는 사이 도구가 바뀌지 않았나) · 파이썬
sha() { sha256sum < "$1" 2>/dev/null | cut -c1-64; }
[ "$(sha "$REPO/tools/wad/gb_rigid_separation.py")" = "$TOOL_SHA256" ] || stop 3 "입력 만드는 도구가 검토한 판이 아니다 (gb_rigid_separation.py)"
[ "$(sha "$REPO/tools/wad/run_gb_relax_ibb.sbatch")" = "$RUNNER_SHA256" ] || stop 3 "실행기가 검토한 판이 아니다 (run_gb_relax_ibb.sbatch)"
"$PYX" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null || stop 2 "python 3.8 이상이 없다 ($PYX)"

# ② 앞 잡 확인 → 사본 (봉인된 파일 · 입계 이완 출력 · done.txt)
[ -s "$FROM/done.txt" ] || stop 4 "앞 잡이 끝난 기록이 없다 ($J/done.txt)"
[ ! -e "$M" ] || stop 2 "입력을 만들 자리가 이미 있다 (input_$N)"
mkdir -p "$M/tools/wad" "$M/$RAW" && cp "$REPO/tools/wad/gb_rigid_separation.py" "$M/tools/wad/" || stop 2 "입력을 만들 자리를 못 만든다"
"$PYX" -I -X utf8 - "$FROM" "$M/$RAW" "$J" <<'PY' || stop 4 "앞 잡의 입계 이완에서 stress 입력을 만들 수 없다 (까닭은 잡 로그 ⛔ 줄)"
import hashlib, json, os, re, shutil, sys
src, dst, job = sys.argv[1:4]


def die(m):
    print("⛔ " + m)
    sys.exit(1)


def rd(n):
    p = os.path.join(src, n)
    if not os.path.isfile(p):
        die("%s 이 없다" % n)
    with open(p, "rb") as f:
        return f.read()


def h(b):
    return hashlib.sha256(b).hexdigest()


bad = sorted(n for n in os.listdir(src) if n.endswith(".tainted"))
if bad:
    die("앞 잡 폴더에 오염 표지가 있다 (%s)" % " ".join(bad))
gb = [s for s in json.loads(rd("manifest.json").decode("utf-8"))["states"] if s["state"] == "gb"]
if len(gb) != 1 or gb[0].get("run", "here") != "here":
    die("입계 이완 단계가 이 잡에서 돌지 않았다")
tag = gb[0]["tag"]
kv = dict(x.split("=", 1) for x in rd(tag + ".receipt").decode("utf-8").split())
out = rd(tag + ".out")
if (kv.get("STEP"), kv.get("RC"), kv.get("IN_SHA256"), kv.get("OUT_SHA256")) != (tag, "0", h(rd(tag + ".in")), h(out)):
    die("%s 의 영수증이 입력 · 출력과 안 맞는다" % tag)
# 회수 블록과 같은 가림 — QE 가 적은 PP 경로 (잡 폴더의 실제 경로/pseudo_local) 의 홈을 ~ 로
real = os.path.realpath(src).encode() + b"/pseudo_local/"
red = out.replace(real, b"~/work/ibb_jobs/" + job.encode() + b"/pseudo_local/")
heads = len(re.findall(rb"PseudoPot\.\s*#", out))
if heads < 1 or out.count(real) != heads:
    die("%s.out 의 PP 경로 %d 곳 ≠ PP %d 개" % (tag, out.count(real), heads))
for home in {os.path.realpath(os.environ["HOME"]), os.environ["HOME"].rstrip("/")}:
    if home.encode() in red:
        die("%s.out 의 다른 자리에도 홈 경로가 있다 — 회수본과 같은 사본을 못 만든다" % tag)
names = [x.split(None, 1)[1].strip() for x in rd("SHA256SUMS").decode("utf-8").splitlines() if x.strip()]
for n in sorted(set(names) | {"SHA256SUMS", "PSEUDO_SHA256", "done.txt"}):
    with open(os.path.join(dst, n), "xb") as f:
        f.write(rd(n))
with open(os.path.join(dst, tag + ".out"), "xb") as f:
    f.write(red)
print("  앞 잡 %s · %s — 영수증 · 입력 · 출력 지문이 맞다" % (job, tag))
PY

# ③ 입력 만들기 (판독 도구와 같은 코드 · 카드 R1 통과와 끝 좌표 승계를 다시 본다)
"$PYX" -I -X utf8 -B "$M/tools/wad/gb_rigid_separation.py" prepare --stress --from "$M/$RAW" --out "$M/$IN" || stop 4 "prepare --stress 가 거부했다 (까닭은 잡 로그)"
S=$(sha "$M/$IN/SHA256SUMS"); [ -n "$S" ] || stop 4 "만든 입력에 봉인이 없다"
echo "  stress 입력 $KEY · 봉인 ${S:0:16}…"

# ④ 봉인된 실행기로 (같은 잡 · 같은 폴더 이름)
export SRC=$M/$IN REPO NGPU EXPECTED_SUMS_SHA256=$S EXPECTED_PP_SUMS_SHA256
exec bash "$REPO/tools/wad/run_gb_relax_ibb.sbatch"
