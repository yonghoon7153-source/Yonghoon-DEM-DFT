#!/usr/bin/env bash
# =============================================================================
# test_gbrlx010_rerun_e2e.sh — 402147 (gbrlx010 · 010_0.25) 꼴 잡 폴더 → 회수 블록 → read --relax → prepare --rerun 끝-끝 시험 (2026-12-15)
#
#   bash tools/wad/test_gbrlx010_rerun_e2e.sh        # 'gbrlx010 끝-끝 시험 N/N' + 거부 문구 원문 · 진단 결과
#   KEEP=1 이면 임시 폴더를 남긴다 · VERBOSE=1 이면 실패 칸의 출력 끝을 보인다
#
# 흐름 (돈 · GPU · 네트워크 없음):
#   ① 402147 이 실제로 돈 실행기 = 74c1bb9c2 판 tools/wad/run_gb_relax_ibb.sbatch (sha256 f39bac4b… · 제출 블록이 고정한 판) 를
#      git 이력에서 꺼내 가짜 홈에서 진짜로 돌린다 — 입력 = 실제 봉인 폴더 db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25 의 사본 (봉인 efee2118…) ·
#      가짜 pw.x · mpirun · ldd · nvidia-smi 는 test_run_gb_relax_ibb.sh 와 같은 꼴 · 런타임은 진짜 tools/lib/qe_gpu_runtime.sh.
#      가짜 QE 출력 = 실제 입력의 셀 · 156 원자 + gb_rigid_separation._fake_relax_out — 01 은 bfgs 수렴 · 02 는 BFGS 3 블록 뒤 SCF 중간에
#      EXIT 로 선 꼴 (test_rerun_exit_stopped.py 와 같은 QE 7.4.1 꼬리) · PP 줄에 $ESPRESSO_PSEUDO (= 홈 경로) 를 진짜 QE 처럼 찍는다.
#   ② exit_stop_relax_ibb.sh 가 남길 exit_stop.log 꼴을 더하고, kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md 의 회수 블록을
#      그대로 (첫 ```bash 울타리) 가짜 홈에서 돌린다 → 가짜 origin 에 push.
#   ③ push 된 판을 받아 (도구의 저장소 뿌리 = 그 판) read --relax · prepare --rerun (--out db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1) 을
#      실제 CLI 로 돌리고 rc · 거부 문구를 그대로 적는다 (GB_RELAX_LEDGER = 임시 장부).
#   ④ 진단 (임시 폴더 안 · 저장소에 안 남김): 회수 폴더 사본에 현행 실행기 꼴 02_open_relax.postcheck 를 손으로 만들어 넣으면 prepare --rerun 이
#      통과하는지 (= 막는 것이 그 하나뿐인지) · 새 입력 (mixing_beta 0.1 · prefix · outdir · 마지막 다 쓰인 좌표 · 01 옮겨 옴) 을 본다 ·
#      음성 대조 = OUT_SHA256 이 틀린 postcheck 는 거부 · 발견 = 현행 실행기가 적는 꼴 (가림 전 원 출력의 sha) 의 postcheck 도 가린 회수본에서는
#      'OUT_SHA256 불일치' 로 거부 (가림 ↔ 영수증 결속 충돌 — 현행 실행기 잡을 이 블록으로 회수하면 생긴다).
#      ⛔ 이 진단 postcheck 는 위조 증명이다 — 실제 회수 폴더에 만들어 넣으면 사후 무결성 게이트를 우회한다. 실물에는 쓰지 않는다.
#
# ⛔ 못 하는 것: 진짜 QE · Slurm · GPU · ibb 를 시험하지 않는다 · 실제 402147 출력의 줄 꼴 (가짜 출력에 없는 QE 줄) 은 모른다 ·
#   ~/work/pseudo 의 실제 UPF 4 개 중 Cl · P 가 저장소에 없어 PSEUDO_NOW 는 늘 bad 로 나온다 (회수 블록의 기록 칸만 본다) ·
#   gb_rigid_separation.py · 실행기는 고치지 않는다 (검수된 코드 — 이 시험은 읽기만).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25
DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147
OUTR1=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
BR=claude/friendly-meitner-lldvar
OLD_COMMIT=74c1bb9c2; OLD_SHA=f39bac4b637808da5c663826e1ce1f3c327d90a8587b194a8de956dd2cf79f79
EXP=efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a
TUSER=ibbtestuser

T=$(mktemp -d "${TMPDIR:-/tmp}/gbrlx010e2e.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
ok=0; bad=0
chk() { local n=$1; shift; if "$@"; then ok=$((ok+1)); else bad=$((bad+1)); echo "  ✗ $n"; [ -n "${VERBOSE:-}" ] && [ -n "${LAST:-}" ] && [ -f "$LAST" ] && tail -15 "$LAST" | sed 's/^/      │ /'; fi; }
die() { echo "⛔ $*"; exit 2; }

# ── 0. 402147 의 실행기 (git 이력) · 회수 블록 (문서) ──
git -C "$REPO" show "$OLD_COMMIT:tools/wad/run_gb_relax_ibb.sbatch" > "$T/old_runner.sbatch" 2>/dev/null || die "git 이력에서 $OLD_COMMIT 실행기를 못 꺼낸다 (얕은 clone?)"
[ "$(sha256sum < "$T/old_runner.sbatch" | cut -c1-64)" = "$OLD_SHA" ] || die "꺼낸 실행기 sha256 ≠ f39bac4b… (402147 제출 판)"
BLOCK=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC"); [ -n "$BLOCK" ] || die "회수 블록을 못 찾았다: $DOC"
[ "$(sha256sum < "$REPO/$INP/SHA256SUMS" | cut -c1-64)" = "$EXP" ] || die "저장소 $INP/SHA256SUMS ≠ 봉인 efee2118…"

# ── 1. 가짜 origin = 도구가 읽는 것만 담은 저장소 (도구 · 런타임 · 입력 · manifest 가 가리키는 1 단계 자료) ──
S=$T/src_repo; mkdir -p "$S"
for p in tools/wad/gb_rigid_separation.py tools/lib/qe_gpu_runtime.sh "$INP" \
         $(grep -oE '"(db|tools)/[^"]+"' "$REPO/$INP/manifest.json" | tr -d '"' | sort -u); do
  [ -e "$REPO/$p" ] || die "manifest 가 가리키는 $p 가 저장소에 없다"
  mkdir -p "$S/$(dirname "$p")"; cp -r "$REPO/$p" "$S/$(dirname "$p")/"
done
echo "keep me" > "$S/README_fake.md"
git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m base \
  && git clone -q --bare "$S" "$T/origin.git" || die "가짜 origin 실패"
BASE=$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")

# ── 2. 가짜 홈 — 메인 clone · 실행기 worktree (REPO) · ~/work/pseudo (가짜 UPF 넷 · 이름만 같다) ──
H=$T/home; mkdir -p "$H/work/ibb_jobs" "$H/work/pseudo" "$T/bin" "$T/mpi/lib" "$T/mpi/bin" "$T/mock" "$T/outs"
git clone -q "$T/origin.git" "$H/work/Yonghoon-DEM-DFT" && git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD || die "가짜 홈 clone 실패"
for u in $(awk '{print $2}' "$REPO/$INP/PSEUDO_SHA256"); do echo "fake $u" > "$H/work/pseudo/$u"; done

# ── 3. 가짜 QE 출력 (실제 입력의 셀 · 원자) — 01 수렴 · 02 EXIT 정지 · 파이썬 판정을 먼저 확인 ──
python3 - "$REPO/tools/wad" "$REPO/$INP" "$T/outs" <<'PY' || die "가짜 출력을 못 만든다 (위 줄)"
import json, os, re, sys
sys.path.insert(0, sys.argv[1]); import gb_rigid_separation as g
src, out = sys.argv[2], sys.argv[3]
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: 0123456789abcdef0123456789abcdef\n"
             f"     Pseudo is Ultrasoft, Zval =  7.0\n\n" for i, (e, u) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF"), ("Li", "li_pbe_v1.4.uspp.F.UPF"),
                                                                                 ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"), ("S", "s_pbe_v1.4.uspp.F.UPF")]))
fmt = lambda els, ps: "\n".join(f"{e:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for e, p in zip(els, ps))  # noqa: E731


def geo(name):
    t = open(os.path.join(src, name + ".in")).read()
    rows = g._input_rows(t)
    return t, g._input_cell(t), [e for e, _ in rows], [list(p) for _, p in rows]


def shift(p0, d):
    return [[x + (d if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]


def with_pp(t, name):
    a = f"     Reading input from {name}.in\n"
    assert t.count(a) == 1
    return t.replace(a, a + "\n" + PP, 1)


# 01 — 입계 이완 · bfgs 수렴 (3 SCF · 2 BFGS)
t1, c1, e1, q0 = geo("01_gb_relax")
o1 = g._fake_relax_out(e1, [(-3070.10, 0.20, 0.0), (-3070.12, 0.05, 0.0), (-3070.13, 0.01, 0.0)], mid_pos=shift(q0, 0.01), final_pos=shift(q0, 0.01),
                       stress=False, cell=c1, init_pos=q0, input_name="01_gb_relax.in").replace("./tmp/", "./tmp_01_gb_relax/01_gb_relax.save/")
# 02 — 열린 이완 · BFGS 블록 셋 뒤 SCF 둘째 반복에서 EXIT (test_rerun_exit_stopped.py 와 같은 꼴)
t2, c2, e2, p0 = geo("02_open_relax")
p1, p2, p3 = shift(p0, 0.010), shift(p0, 0.020), shift(p0, 0.030)
o2 = g._fake_relax_out(e2, [(-3068.80, 0.10, 0.0), (-3068.82, 0.08, 0.0), (-3068.84, 0.06, 0.0)], mid_pos=p1, bfgs=False, done=False, stress=False,
                       cell=c2, init_pos=p0, input_name="02_open_relax.in", efield=[1e-5, 2e-5, 3e-5], dipole=[0.51, 0.52, 0.53])   # dipfield 줄
bl = [m.start() for m in re.finditer(r"^ATOMIC_POSITIONS", o2, re.M)]
b1 = "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p1)
i2 = o2.index(b1, bl[1])
o2 = o2[:i2] + "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p2) + o2[i2 + len(b1):]
o2 = o2.replace("     Writing all to output data dir ./tmp/\n", "")
o2 += ("\n     BFGS Geometry Optimization\n\n     number of scf cycles    =   3\n     number of bfgs steps    =   2\n\n"
       "ATOMIC_POSITIONS (angstrom)\n" + fmt(e2, p3) + "\n\n"
       "     Writing config-only to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
       "     Self-consistent Calculation\n\n     iteration #  1     ecut=    52.00 Ry     beta= 0.20\n\n"
       "     total energy              =   -3068.85000000 Ry\n     estimated scf accuracy    <       0.00100000 Ry\n\n"
       "     iteration #  2     ecut=    52.00 Ry     beta= 0.20\n\n     total energy              =   -3068.85100000 Ry\n"
       "     estimated scf accuracy    <       0.00010000 Ry\n"
       "\n     Program stopped by user request\n\n     Writing config to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
       "     PWSCF        :   4d 11h CPU   4d 11h WALL\n\n   This run was terminated on:  19:17:42  15Dec2026            \n\n"
       "=------------------------------------------------------------------------------=\n   JOB DONE.\n"
       "=------------------------------------------------------------------------------=\n")
o1, o2 = with_pp(o1, "01_gb_relax"), with_pp(o2, "02_open_relax")
# 파이썬 판정을 먼저 — 01 R1 통과 · 02 R1 못 넘음 (까닭 둘) · 02 신원 통과 · 승계 = 3 번째 블록 (p3)
for nm, txt in (("01_gb_relax", o1), ("02_open_relax", o2)):
    open(os.path.join(out, nm + ".out.tpl"), "w").write(txt)
r1 = g.r1_check(g.parse_relax_out(os.path.join(out, "01_gb_relax.out.tpl"), len(e1), in_path=os.path.join(src, "01_gb_relax.in")), "relax")
r2 = g.r1_check(g.parse_relax_out(os.path.join(out, "02_open_relax.out.tpl"), len(e2), in_path=os.path.join(src, "02_open_relax.in")), "relax")
io2 = g._validate_raw_step_io(t2, o2, "02_open_relax")
rows, info = g.verified_carry(o2, t2)
assert r1[0], r1
assert (not r2[0]) and r2[1] == ["bfgs converged 없음", "마지막 SCF 미수렴"], r2
assert io2[0], io2
assert info.get("carried_block") == 3 and max(abs(a - b) for (_, pa), pb in zip(rows, p3) for a, b in zip(pa, pb)) < 1e-9, info
json.dump({"p3": p3, "els": e2}, open(os.path.join(out, "p3.json"), "w"))
print("  가짜 출력: 01 R1 통과 · 02 R1 못 넘음", r2[1], "· 02 신원 통과 · 승계 블록", info.get("carried_block"))
PY

# ── 4. 가짜 실행 환경 (test_run_gb_relax_ibb.sh 와 같은 꼴) ──
cat > "$T/bin/pw.x" <<EOF
#!/bin/bash
f=\$4; n=\$(basename "\$f" .in); mkdir -p "tmp_\$n/\$n.save"; echo wfc > "tmp_\$n/\$n.save/wfc1.dat"
case \$n in 02_*) echo bfgs > "tmp_\$n/\$n.bfgs";; esac
for i in 0 1 2; do echo "\$i, \$((15800 + 40 * i))" >> gpumem.csv; done
sed "s#@PP@#\$ESPRESSO_PSEUDO#g" "$T/outs/\$n.out.tpl"
printf 'Warning: ieee_inexact is signaling\nFORTRAN STOP\n' >&2
exit 0
EOF
printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$T/mpi/bin/mpirun"
: > "$T/mpi/lib/libmpi.so.40"
printf '#!/bin/bash\necho "	libmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"\n' "$T" > "$T/bin/ldd"
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) for i in 0 1 2; do echo "$i, NVIDIA GeForce RTX 3090, 570.124.06, 24576 MiB"; done;; *) echo 0; echo 1; echo 2;; esac
EOF
printf '#!/bin/bash\ncat "%s/mock/queue"\n' "$T" > "$T/bin/squeue"; : > "$T/mock/queue"
cat > "$T/bin/sacct" <<'EOF'
#!/bin/bash
printf '%s\n' 'JobID|JobName|State|ExitCode|Elapsed|Start|End' '402147|gbrlx010|FAILED|4:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42' '402147.batch|batch|FAILED|4:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42' '402147.extern|extern|COMPLETED|0:0|5-23:22:20|2026-12-09T19:55:22|2026-12-15T19:17:42'
EOF
printf '#!/bin/bash\necho gpu03\n' > "$T/bin/hostname"
chmod +x "$T/bin/"* "$T/mpi/bin/mpirun"

# ── 5. 402147 의 실행기를 그대로 (NGPU 3 · CPU 12 · 입력 = 실제 봉인 폴더 사본) ──
cp -r "$REPO/$INP" "$T/src010"
JD=$H/work/ibb_jobs/gbrlx010_402147
( cd "$H/work" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$H" SLURM_JOB_NAME=gbrlx010 SLURM_JOB_ID=402147 SLURM_CPUS_PER_TASK=12 \
    NGPU=3 SRC="$T/src010" REPO="$H/work/wt_gbsep" PW="$T/bin/pw.x" bash "$T/old_runner.sbatch" > "$T/runner.log" 2>&1 ); RRC=$?
LAST=$T/runner.log
chk "① 옛 실행기 rc 4 · done RC=4 · STOPPED = 'STOP 02_open_relax rc=4 (bfgs converged 없음 — …)'" bash -c '
  [ "$1" = 4 ] && grep -qE "^RC=4 WALL_S=[0-9]+$" "$2/done.txt" && [ "$(grep -c . "$2/STOPPED.txt")" = 1 ] &&
  grep -q "^STOP 02_open_relax rc=4 (bfgs converged 없음 — 카드 R1 · 뒤 단계는 안 돌린다)$" "$2/STOPPED.txt"' _ "$RRC" "$JD"
chk "① 옛 실행기 기록 꼴 — r0_gate 통과 한 줄 · chain.log 시작/끝/멈춤 · tmp_01 지움 · tmp_02 남김 · running.txt 지움" bash -c '
  grep -qE "^NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=" "$1/r0_gate.txt" && [ "$(grep -c . "$1/r0_gate.txt")" = 1 ] &&
  grep -qE "시작 01_gb_relax \(gpumem 줄 0\)$" "$1/chain.log" && grep -qE "끝 01_gb_relax \(relax · gpumem 줄 3\)$" "$1/chain.log" &&
  grep -qE "멈춤 02_open_relax rc=4$" "$1/chain.log" && [ ! -e "$1/tmp_01_gb_relax" ] && [ -s "$1/tmp_02_open_relax/02_open_relax.bfgs" ] && [ ! -e "$1/running.txt" ]' _ "$JD"
chk "① 옛 실행기는 영수증 · 사후 검사 · pseudo_local 을 안 쓴다 (402147 의 실물 꼴)" bash -c '
  [ -z "$(cd "$1" && ls -d -- *.receipt *.postcheck pseudo_local 2>/dev/null)" ] && grep -qF "$2/work/pseudo/cl_pbe_v1.4.uspp.F.UPF" "$1/02_open_relax.out"' _ "$JD" "$H"
# exit_stop_relax_ibb.sh 가 남길 기록 (경로는 ~ 로 줄여 적는다)
printf '[2026-12-15 17:00:12 KST] 시작 — 잡 402147 · ~/work/ibb_jobs/gbrlx010_402147 · 02_open_relax · prefix 02_open_relax · .bfgs 6144005 B\n[2026-12-15 19:15:00 KST] EXIT 생성 ~/work/ibb_jobs/gbrlx010_402147/02_open_relax.EXIT · BFGS 줄 2\n[2026-12-15 19:17:50 KST] 결과: stopped · 멈춤 문구 있음 · EXIT 먹음 · .bfgs 있음 5 B · EXIT 뒤 2 분 · 잡 큐에 없음 · rc 0\n' > "$JD/exit_stop.log"

# ── 6. 회수 블록 (문서 원문) ──
( cd "$H" && env -i HOME="$H" USER=$TUSER PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
    bash --norc --noprofile -c "$BLOCK" ) > "$T/block.log" 2>&1
LAST=$T/block.log
chk "② 회수 블록 — ✅ push · '✅ EXIT 정지 확인' · 홈 경로 가린 파일 2 개 (두 .out) · 뺀 것 = tmp_02_open_relax 하나" bash -c '
  grep -q "✅ 회수 push 끝" "$1" && grep -q "✅ EXIT 정지 확인" "$1" && grep -q "홈 경로 가린 파일 2 개" "$1" && grep -q "뺀 것 (d = 폴더): tmp_02_open_relax(d) $" "$1" && [ "$(git --git-dir="$2/origin.git" rev-parse "refs/heads/$3")" != "$4" ]' _ "$T/block.log" "$T" "$BR" "$BASE"
C=$T/check; git clone -q -b "$BR" "$T/origin.git" "$C" || die "push 된 판을 못 받는다"
chk "② push 된 커밋 = 회수 폴더만 더함 · RAW_SHA256SUMS 통과 · 봉인 4 파일 바이트 그대로 · 홈 경로 · 계정 0" bash -c '
  [ -z "$(git -C "$1" diff --name-status "$2" HEAD | awk -v d="$3/" '"'"'!($1 == "A" && index($2, d) == 1)'"'"')" ] &&
  ( cd "$1/$3" && sha256sum -c --quiet RAW_SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) && cmp -s "$1/$3/SHA256SUMS" "$1/$4/SHA256SUMS" &&
  ! grep -rqF "$5" "$1/$3" && ! grep -rqwF ibbtestuser "$1/$3" && grep -q "^     ~/work/pseudo/cl_pbe_v1.4.uspp.F.UPF$" "$1/$3/02_open_relax.out"' _ "$C" "$BASE" "$DST" "$INP" "$H"

# ── 7. 실제 CLI — read --relax · prepare --rerun (저장소 뿌리 = push 된 판 · 장부 = 임시) ──
cd "$C" || die "받은 판으로 못 간다"
GT=$C/tools/wad/gb_rigid_separation.py
GB_RELAX_LEDGER=$T/ledger.json python3 "$GT" read --relax --dir "$DST" --json "$T/read.json" > "$T/read.out" 2> "$T/read.err"; RDC=$?
LAST=$T/read.err
python3 - "$T/read.json" > "$T/read.sum" 2>&1 <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
g = r.get("gates") or {}
rs = g.get("runner_status") or {}
print("R1", (g.get("R1_converged_gb") or {}).get("pass"), (g.get("R1_converged_open") or {}).get("pass"), " · ".join((g.get("R1_converged_open") or {}).get("why") or []))
print("W_RELAX", r.get("W_sep_relax_J_m2"))
print("RUNNER", rs.get("mode"), rs.get("pass"))
print("DEM_INPUT", (r.get("dem_input") or {}).get("eligible"))
print("BLOCKED", " ".join((r.get("dem_input") or {}).get("blocked_by") or []))
PY
chk "③ read --relax — rc 0 · 01 R1 통과 · 02 R1 못 넘음 (까닭 둘) · W_sep_relax 없음 · 실행기 상태 stopped · DEM 입력 안 됨" bash -c '
  [ "$1" = 0 ] && grep -qx "R1 True False bfgs converged 없음 · 마지막 SCF 미수렴" "$2" && grep -qx "W_RELAX None" "$2" &&
  grep -qx "RUNNER stopped False" "$2" && grep -qx "DEM_INPUT False" "$2"' _ "$RDC" "$T/read.sum"
GB_RELAX_LEDGER=$T/ledger.json python3 "$GT" prepare --rerun --from "$DST" --tag 02_open_relax --out "$OUTR1" > "$T/prep.out" 2> "$T/prep.err"; PRC=$?
LAST=$T/prep.err
WANT_REFUSE="멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (실패 단계 사후 입력/PP 검증 증명(02_open_relax.postcheck) 없음) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)"
chk "③ prepare --rerun (실물 꼴) — rc 2 · 거부 = postcheck 없음 · 아무것도 안 씀 (새 폴더 · rerun_ledger · 공용 장부 없음)" bash -c '
  [ "$1" = 2 ] && [ "$(cat "$2")" = "$3" ] && [ ! -e "$4/$5" ] && [ ! -e "$4/$6/rerun_ledger.json" ] && [ ! -e "$7" ] && [ -z "$(git -C "$4" status --porcelain)" ]' \
  _ "$PRC" "$T/prep.err" "$WANT_REFUSE" "$C" "$OUTR1" "$DST" "$T/ledger.json"

# ── 8. 진단 (임시 폴더 안 · 위조 증명 — 실물에 쓰지 않는다): postcheck 하나만 더하면 통과하나 ──
D2=${DST}_diagpc; cp -r "$DST" "$D2"
mkpc() {  # $1 폴더 · $2 OUT_SHA256 (기본 = 그 폴더 02 출력)
  local d=$1 o=${2:-}
  [ -n "$o" ] || o=$(sha256sum < "$d/02_open_relax.out" | cut -c1-64)
  printf 'STEP=02_open_relax\nRC=4\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' \
    "$(sha256sum < "$d/02_open_relax.in" | cut -c1-64)" "$(sha256sum < "$d/PSEUDO_SHA256" | cut -c1-64)" "$o" "$(sha256sum < "$C/tools/lib/qe_gpu_runtime.sh" | cut -c1-64)" > "$d/02_open_relax.postcheck"
}
D3=${DST}_diagbad; cp -r "$DST" "$D3"; mkpc "$D3" 0000000000000000000000000000000000000000000000000000000000000000
GB_RELAX_LEDGER=$T/ledger_bad.json python3 "$GT" prepare --rerun --from "$D3" --tag 02_open_relax --out "${OUTR1}_diagbad" > /dev/null 2> "$T/prep_bad.err"; BRC=$?
LAST=$T/prep_bad.err
chk "④ 진단 음성 — OUT_SHA256 이 틀린 postcheck 는 거부 (rc 2 · 'OUT_SHA256 불일치' · 안 씀)" bash -c '
  [ "$1" = 2 ] && grep -q "02_open_relax.postcheck OUT_SHA256 불일치" "$2" && [ ! -e "$3" ]' _ "$BRC" "$T/prep_bad.err" "$C/${OUTR1}_diagbad"
D4=${DST}_diagorig; cp -r "$DST" "$D4"; mkpc "$D4" "$(sha256sum < "$JD/02_open_relax.out" | cut -c1-64)"   # 현행 실행기가 적는 값 = 가림 전 원 출력의 sha
GB_RELAX_LEDGER=$T/ledger_orig.json python3 "$GT" prepare --rerun --from "$D4" --tag 02_open_relax --out "${OUTR1}_diagorig" > /dev/null 2> "$T/prep_orig.err"; ORC=$?
LAST=$T/prep_orig.err
chk "④ 발견 — 현행 실행기 꼴 postcheck (가림 전 원 출력 sha) 는 가린 회수본과 안 맞아 거부 (OUT_SHA256 불일치 · 가림 ↔ 영수증 결속 충돌)" bash -c '
  [ "$1" = 2 ] && grep -q "02_open_relax.postcheck OUT_SHA256 불일치" "$2" && ! cmp -s "$3/02_open_relax.out" "$4/02_open_relax.out"' _ "$ORC" "$T/prep_orig.err" "$JD" "$C/$DST"
mkpc "$D2"
GB_RELAX_LEDGER=$T/ledger_diag.json python3 "$GT" prepare --rerun --from "$D2" --tag 02_open_relax --out "${OUTR1}_diagpc" > "$T/prep_diag.out" 2> "$T/prep_diag.err"; DRC=$?
LAST=$T/prep_diag.err
chk "④ 진단 양성 — 같은 폴더 + postcheck 하나 → prepare --rerun rc 0 (막는 것은 그 하나뿐)" test "$DRC" = 0
N=$C/${OUTR1}_diagpc
python3 - "$N" "$T/outs/p3.json" "$D2" > "$T/diag.sum" 2>&1 <<'PY'
import json, os, re, sys
n, p3f, par = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(os.path.join(n, "02_open_relax_r1.in")).read()
m = json.load(open(os.path.join(n, "manifest.json")))
p3 = json.load(open(p3f))["p3"]
blk = t.split("ATOMIC_POSITIONS angstrom\n", 1)[1].split("K_POINTS", 1)[0].strip().splitlines()
rows = [[float(x) for x in ln.split()[1:4]] for ln in blk]
dmax = max(abs(a - b) for ra, rb in zip(rows, p3) for a, b in zip(ra, rb)) if len(rows) == len(p3) else None
s0, s1 = m["states"][0], m["states"][1]
print("BETA", re.findall(r"(?m)^    mixing_beta  = (.*)$", t))
print("PREFIX", re.findall(r"(?m)^    prefix      = (.*)$", t), "OUTDIR", re.findall(r"(?m)^    outdir      = (.*)$", t))
print("NAT", len(rows), "DMAX_P3", dmax)
print("S0", s0["tag"], s0.get("run"), (s0.get("carried") or {}).get("from"))
print("S1", s1["tag"], (s1.get("rerun_of") or {}).get("tag"), ((s1.get("rerun_of") or {}).get("carry") or {}).get("carried_block"))
print("RERUN", m["rerun"]["count"], m["rerun"]["max"], m["rerun"]["new_tag"])
print("FILES", sorted(os.listdir(n)))
print("LEDGER", os.path.exists(os.path.join(par, "rerun_ledger.json")))
PY
chk "④ 새 입력 — mixing_beta 0.1 · prefix/outdir 02_open_relax_r1 · 좌표 = 마지막 다 쓰인 블록 (p3 · 1e-9 Å) · 01 옮겨 옴 · 1/1" bash -c '
  grep -qx "BETA \[.0.1.\]" "$1" && grep -qx "PREFIX \[\"'"'"'02_open_relax_r1'"'"'\"\] OUTDIR \[\"'"'"'./tmp_02_open_relax_r1'"'"'\"\]" "$1" &&
  grep -qE "^NAT 156 DMAX_P3 [0-9.e-]+$" "$1" && awk "/^NAT/ {exit !(\$4 < 1e-9)}" "$1" &&
  grep -qx "S0 01_gb_relax carried $2" "$1" && grep -qx "S1 02_open_relax_r1 02_open_relax 3" "$1" && grep -qx "RERUN 1 1 02_open_relax_r1" "$1" &&
  grep -qx "LEDGER True" "$1" && ( cd "$3" && sha256sum -c --quiet SHA256SUMS )' _ "$T/diag.sum" "$D2" "$N"
cd "$T" || true

echo "── 실물 꼴 (옛 실행기 폴더) prepare --rerun 결과 (rc $PRC):"; sed 's/^/   /' "$T/prep.err"
echo "── 진단 (postcheck 손으로 넣은 사본 · 임시 폴더만): rc $DRC · $(head -c 300 "$T/prep_diag.out")"
[ -s "$T/diag.sum" ] && sed 's/^/   /' "$T/diag.sum"
echo "gbrlx010 끝-끝 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
