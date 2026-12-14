#!/bin/bash
# test_run_gb_relax_ibb.sh — run_gb_relax_ibb.sbatch 를 가짜 홈 (가짜 pw.x · mpirun · nvidia-smi · ldd · squeue · hostname) 에서 돌려 본다. 돈 · GPU · 네트워크 없음.
#   bash tools/wad/test_run_gb_relax_ibb.sh   → '시험 N/N'
#   런타임은 진짜 tools/lib/qe_gpu_runtime.sh (가짜 ldd 가 링크 목록을 흉내낸다) · 가짜 QE 출력은 gb_rigid_separation._fake_relax_out (파이썬 selftest 와 같은 줄 꼴).
# 보는 것: ① 다 끝남 (기록 꼴 · tmp 지움 · running.txt 지움 · 파이썬 read 가 r0_gate.txt · chain.log 를 읽는다) ② R0 식 없음 · 넘음 · 문턱 그 자리 · 줄 없음 (음성)
#   ③ 봉인 (R0.txt 고침 · SRC 와 폴더 봉인 다름 · 봉인 밖 입력 · 음성) ④ R1 맞대기 — 같은 가짜 출력에서 실행기 ok_out = 파이썬 r1_check (relax 9 꼴 · scf 2 꼴)
#   ⑤ pw.x 0 아닌 끝 ⑥ 이어 돌리기 (끝난 단계 건너뜀 · 덜 끝난 단계는 옮기고 처음부터 · 끝까지 돌고 실패한 단계는 다시 안 돎)
#   ⑦ 중복 실행 가드 (이 폴더의 pw.x · running.txt 의 RUNNING 잡 → 폴더를 안 건드림 · 끝난 잡 · 자기 잡은 통과) ⑧ 런타임 거부 · GPU 수 · CPU 수 · NGPU 값 (음성)
#   ⑨ 강체 scf 단계 (bfgs 없이 scf 규칙) ⑩ 러너 파일에 주소 · 계정 · 홈 경로 없음
#   ⑪ 탐침 (PROBE=1 · r0_probe.txt · 머리만 남김 · 시간 끊기 셋 · 한 단계가 죽어도 다음 · 인자 · RUN_DIR · 탐침 폴더 거부 · 끝 줄 → R0.txt → 게이트 · 감시 판정)
# 못 하는 것: 진짜 QE · Slurm · GPU · 다른 노드를 시험하지 않는다 (흐름 · 멈춤 규칙 · 기록 꼴만) · 가짜 출력에 없는 QE 줄 꼴은 모른다.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); RUNNER=$HERE/run_gb_relax_ibb.sbatch; LIB=$HERE/../lib/qe_gpu_runtime.sh; WATCH=$HERE/../electronic/watch_qe_chain_ibb.sh
T=$(mktemp -d); ok=0; bad=0
chk() { if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] $2"; fi; }
# 가짜 QE 출력 꼴 (한 번만) + 파이썬 r1_check 판정표
mkdir -p "$T/outs"
python3 - "$HERE" "$T/outs" <<'PY' || { echo "가짜 출력을 못 만든다"; exit 1; }
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
out = sys.argv[2]
els, pos = ["Li", "S"], [[0.0, 0.0, 1.0], [1.0, 1.0, 2.0]]
st = [(-100.0, 0.05, 1.0), (-100.001, 0.01, 0.5)]
f = g._fake_relax_out
V = {"good": f(els, st, mid_pos=pos, final_pos=pos), "nobfgs": f(els, st, bfgs=False, mid_pos=pos), "maxstep": f(els, st, bfgs=False, maxstep=True, mid_pos=pos),
     "lastnc": f(els, st, bfgs=False, last_conv=False, mid_pos=pos), "nodone": f(els, st, bfgs=False, done=False, mid_pos=pos),
     "both": f(els, st, mid_pos=pos, final_pos=pos, maxstep=True), "scfgood": f(els, st[:1], bfgs=False), "scfnc": f(els, st[:1], bfgs=False, last_conv=False),
     "ncnodone": f(els, st, bfgs=False, last_conv=False, done=False, mid_pos=pos), "donemiss": f(els, st, mid_pos=pos, final_pos=pos, done=False)}
V["midnc"] = V["good"].replace("convergence has been achieved in  14 iterations", "convergence NOT achieved after 300 iterations: stopping", 1)
V["noconv"] = V["good"].replace("     convergence has been achieved in  14 iterations", "")   # bfgs · JOB DONE 은 있고 SCF 수렴 줄만 없다
_conv_ln = "     convergence has been achieved in  14 iterations"
_last_c = V["good"].rindex(_conv_ln)
V["lastlost"] = V["good"][:_last_c] + V["good"][_last_c:].replace(_conv_ln, "", 1)
V["aftere"] = V["good"].replace(_conv_ln + "\n", "").replace("     Forces acting on atoms", _conv_ln + "\n     Forces acting on atoms")
_last_ae = V["aftere"].rindex(_conv_ln)
V["afterelost"] = V["aftere"][:_last_ae] + V["aftere"][_last_ae:].replace(_conv_ln, "", 1)
V["noenergy"] = "\n".join(ln for ln in V["aftere"].splitlines() if not ln.lstrip().startswith("!")) + "\n"
V["lastioniclost"] = V["aftere"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   3 scf cycles and   2 bfgs steps", 1)
V["bfgscyc4step2"] = f(els, st + st, mid_pos=pos, final_pos=pos).replace("bfgs converged in   4 scf cycles and   3 bfgs steps", "bfgs converged in   4 scf cycles and   2 bfgs steps", 1)
V["postfine"] = V["good"].replace("End final coordinates", "End final coordinates\n!    total energy              =     -100.00100000 Ry", 1)
V["postfinf"] = V["good"].replace("End final coordinates", "End final coordinates\n     Forces acting on atoms (cartesian axes, Ry/au):\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100     Total SCF correction =     0.000001", 1)
V["bfgsnocnt"] = V["good"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged", 1)
V["bfgszero"] = V["good"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   0 scf cycles and   0 bfgs steps", 1)
V["dupconv"] = V["good"].replace(_conv_ln, _conv_ln + "\n" + _conv_ln, 1)
V["dupconvafter"] = V["aftere"].replace(_conv_ln, _conv_ln + "\n" + _conv_ln, 1)
V["badcnum"] = f(els, st + [(-100.002, 0.005, 0.2)], mid_pos=pos, final_pos=pos).replace("number of scf cycles    =   1", "number of scf cycles    =   2", 1)
V["singleban"] = f(els, st[:1], final_pos=pos).replace("     bfgs converged in", "     BFGS Geometry Optimization\n     Energy error            =      1.0E-08 Ry\n     Gradient error          =      1.0E-05 Ry/Bohr\n\n     bfgs converged in", 1)
V["dropmidpos"] = V["good"].replace(V["good"][V["good"].index("ATOMIC_POSITIONS (angstrom)"):V["good"].index("\n     convergence has been achieved", V["good"].index("ATOMIC_POSITIONS (angstrom)"))], "", 1)
V["droponecnt"] = V["good"].replace("     number of scf cycles    =   1\n", "", 1)
V["dropcntpos"] = V["good"].replace(V["good"][V["good"].index("     number of scf cycles"):V["good"].index("\n     convergence has been achieved", V["good"].index("     number of scf cycles"))], "", 1)
_fhd = "     Forces acting on atoms (cartesian axes, Ry/au):\n\n"
_ft = "     Total force ="
_mid_b = V["good"].split(_fhd)[1].split("     BFGS Geometry Optimization")[0]
_mid_r = _mid_b.split(_ft)[0]
_loff = V["good"].rindex(_fhd) + len(_fhd)
V["dupfrows"] = V["good"][:_loff] + _mid_r + V["good"][_loff:]
_mid_t = _mid_b.split("     Computing stress")[0]
V["dupftot"] = V["good"][:_loff] + _mid_t + V["good"][_loff:]
V["dupftot_s"] = V["good"][:_loff] + _mid_b + V["good"][_loff:]
V["dupfng"] = V["good"][:_loff] + _mid_r.rstrip() + "\n" + V["good"][_loff:]
_ti = V["good"].rindex(_ft)
V["fcontrib"] = V["good"][:_ti] + "     The non-local contrib.  to forces\n" + _mid_r + V["good"][_ti:]
V["postfinhdr"] = V["good"].replace("End final coordinates\n", "End final coordinates\n" + _fhd, 1)
V["postfinconv"] = V["good"].replace("End final coordinates\n", "End final coordinates\n" + _conv_ln + "\n", 1)
_cell = [[5.0, 0.0, 0.0], [0.0, 5.0, 0.0], [0.0, 0.0, 10.0]]
_g3 = f(els, [(-100.0, 0.05, 1.0), (-100.001, 0.01, 0.5), (-100.002, 0.01, 0.2)], cell=_cell, mid_pos=pos, final_pos=pos)
_g3c = _g3.split(_fhd)
_g3m = _g3c[2].split("     BFGS Geometry Optimization")[0]
_g3mr = _g3m.split(_ft)[0]
_g3o = _g3.rindex(_fhd) + len(_fhd)
V["dupfwrite"] = _g3[:_g3o] + _g3m + "     Writing all to output data dir ./tmp/\n" + _g3[_g3o:]
V["dupfbfgs"] = _g3[:_g3o] + _g3m + "     BFGS Geometry Optimization\n" + _g3[_g3o:]
V["ftotnan"] = _g3c[0] + _fhd + _g3c[1] + _fhd + _g3c[2].replace(_ft, _ft + " NaN #", 1) + _fhd + _g3c[3]
_m_lines = _g3c[2].splitlines(keepends=True)
_m_tix = next(i for i, l_ in enumerate(_m_lines) if l_.startswith(_ft))
_m_aix = [i for i, l_ in enumerate(_m_lines) if l_.lstrip().startswith("atom ")]
V["ftotdrop"] = _g3c[0] + _fhd + _g3c[1] + _fhd + "".join(_m_lines[:_m_tix] + _m_lines[_m_tix + 1:]) + _fhd + _g3c[3]
V["fshort"] = _g3c[0] + _fhd + _g3c[1] + _fhd + "".join(_m_lines[:_m_aix[-1]] + _m_lines[_m_aix[-1] + 1:]) + _fhd + _g3c[3]
_g1 = f(els, [(-100.002, 0.01, 0.2)], cell=_cell, final_pos=pos)
_g1l = _g1.splitlines(keepends=True)
_g1a = [i for i, l_ in enumerate(_g1l) if l_.lstrip().startswith("atom ")]
V["f1short"] = "".join(_g1l[:_g1a[-1]] + _g1l[_g1a[-1] + 1:])
V["fcshort"] = _g3c[0] + _fhd + _g3c[1] + _fhd + "".join(_m_lines[:_m_aix[-1]]) + "     The non-local contrib.  to forces\n" + "".join(_m_lines[_m_aix[0]:_m_aix[-1] + 1]) + "".join(_m_lines[_m_aix[-1] + 1:]) + _fhd + _g3c[3]
V["fextra"] = _g3c[0] + _fhd + _g3c[1] + _fhd + "".join(_m_lines[:_m_aix[-1] + 1]) + _m_lines[_m_aix[-1]].replace("atom    2", "atom    3") + "".join(_m_lines[_m_aix[-1] + 1:]) + _fhd + _g3c[3]
_f1_tok = _m_lines[_m_aix[0]].split("=")[1].strip().split()[0]
_f1_nz = next(i for i, ch_ in enumerate(_f1_tok) if ch_ not in "0.")
V["fnormbad"] = _g3c[0] + _fhd + _g3c[1] + _fhd + _g3c[2].replace(_f1_tok, _f1_tok[:_f1_nz] + "0" + _f1_tok[_f1_nz + 1:], 1) + _fhd + _g3c[3]
V["xbfgsfail"] = _g3.replace("     End of BFGS Geometry Optimization", "     bfgs failed after   3 scf cycles and   2 bfgs steps\n     End of BFGS Geometry Optimization", 1)
_pbe6 = "".join("     The " + h_ + " to forces\n" + _g3mr for h_ in ("non-local contrib. ", "ionic contribution ", "local contribution ", "core correction contribution", "Hubbard contrib.   ", "SCF correction term"))
V["qenamed6"] = _g3[:_g3.rindex(_ft)] + _pbe6 + _g3[_g3.rindex(_ft):]
import re as _re
_drop_fb = lambda v_: _re.sub(r"(?ms)^ +Forces acting on atoms.*?^ +Total force =[^\n]*\n", "", v_)
_drop_nat = lambda v_: _re.sub(r"(?m)^ +number of atoms/cell.*\n", "", v_)
_bad_nat = lambda v_: _re.sub(r"(?m)^( +number of atoms/cell += +)\d+", lambda m_: m_.group(1) + "1", v_)
_drop_tot = lambda v_: _re.sub(r"(?m)^ +Total force =.*\n", "", v_)
V["fabsent1"] = _drop_fb(_g1)
V["fabsent3"] = _drop_fb(_g3)
V["natabsent"] = _drop_nat(_g3)
V["natbad"] = _bad_nat(_g3)
V["xbfgsfail_sp"] = _g3.replace("     End of BFGS Geometry Optimization", "     bfgs  failed after   3 scf cycles and   2 bfgs steps\n     End of BFGS Geometry Optimization", 1)
V["xbfgsfail_uc"] = _g3.replace("     End of BFGS Geometry Optimization", "     BFGS failed after   3 scf cycles and   2 bfgs steps\n     End of BFGS Geometry Optimization", 1)
V["bfgssteps999"] = V["good"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   2 scf cycles and 999 bfgs steps", 1)
V["bfgssteps5"] = V["good"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   2 scf cycles and   5 bfgs steps", 1)
V["bfgssteps2"] = V["good"].replace("bfgs converged in   2 scf cycles and   1 bfgs steps", "bfgs converged in   2 scf cycles and   2 bfgs steps", 1)
V["nat1_ok"] = f(["Li"], st[:1], final_pos=pos[:1])
V["scffabsent"] = _drop_fb(V["scfgood"])
V["scfnatabsent"] = _drop_nat(V["scfgood"])
V["scfnatbad"] = _bad_nat(V["scfgood"])
V["scftotdrop"] = _drop_tot(V["scfgood"])
with open(os.path.join(out, "verdict.txt"), "w") as fh:
    for k, txt in V.items():
        p = os.path.join(out, k + ".out")
        open(p, "w").write(txt)
        r = g.parse_relax_out(p, len(els))
        for calc in ("relax", "scf"):
            fh.write(f"{k} {calc} {int(g.r1_check(r, calc)[0])}\n")
PY
mkp() {  # 탐침 꼴 가짜 출력: $1 이름 · $2 어림 (장마다 · 빈칸이면 줄 없음) · $3 총량 · $4 대칭 줄 — .head (SCF 첫 반복까지 · 에너지 줄 있음) · .tail (둘째 반복)
  { printf '     Program PWSCF v.7.4.1 starts on  9Dec2026\n     Parallel version (MPI & OpenMP), running on       3 processor cores\n     R & G space division:  proc/nbgrp/npool/nimage =       3\n     %s\n' "$4"
    [ -n "$2" ] && printf '     Estimated static dynamical RAM per process >       0.10 GB\n     Estimated max dynamical RAM per process > %s\n     Estimated total dynamical RAM > %s\n' "$2" "$3"
    printf '     Starting wfcs are  600 randomized atomic wfcs\n     Self-consistent Calculation\n     iteration #  1     ecut=    60.00 Ry     beta= 0.20\n     total energy              =   -5000.12345678 Ry\n     estimated scf accuracy    <       1.23456789 Ry\n'; } > "$T/outs/$1.head"
  printf '     iteration #  2     ecut=    60.00 Ry     beta= 0.20\n     total energy              =   -5000.22345678 Ry\n     estimated scf accuracy    <       0.23456789 Ry\n' > "$T/outs/$1.tail"
}
mkp probe "     18.66 GB" "     55.98 GB" "No symmetry found"; mkp probesym "     18.66 GB" "     55.98 GB" "48 Sym. Ops., with inversion, found"
mkp probebig "     21.50 GB" "     64.50 GB" "No symmetry found"; mkp probemb "    512.00 MB" "   1536.00 MB" "No symmetry found"; mkp probenoest "" "" "No symmetry found"
mkp probeoom "     18.66 GB" "     55.98 GB" "No symmetry found"
mkp probeedge "     21.30 GB" "     63.90 GB" "No symmetry found"   # 21.30 + 1.7 = 23.00 = 문턱 그 자리
printf '     Program PWSCF v.7.4.1 starts on  9Dec2026\n     No symmetry found\n     Estimated max dynamical RAM per process >      18.66 GB\n     Estimated total dynamical RAM >      55.98 GB\n     Self-consistent Calculation\n' > "$T/outs/probezeroit.head"
: > "$T/outs/probezeroit.tail"
printf ' %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n     Error in routine cdiaghg (1):\n     cannot allocate\n %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n' > "$T/outs/probeoom.tail"
mkfake() {  # WITH_SCF=1 이면 03 강체 scf 단계 · R0_2 = NGPU=2 장마다 어림 (기본 12.00) · KEEP_HOME=1 이면 옛 계산 폴더를 남긴다
  [ "${KEEP_HOME:-0}" = 1 ] || { chmod -R u+w "$T/home" 2>/dev/null; rm -rf "$T/home"; }; rm -rf "$T/src" "$T/repo" "$T/bin" "$T/mpi"
  mkdir -p "$T/home/work/pseudo" "$T/src" "$T/repo/tools/lib" "$T/bin" "$T/mpi/lib" "$T/mpi/bin"
  for i in 01_gb_relax 02_open_relax; do if [ "${NO_NAT_IN:-0}" = 1 ]; then printf "&CONTROL\n    calculation = 'relax'\n    outdir      = './tmp_%s'\n    tprnfor     = .true.\n    nstep       = %s\n/\n" "$i" "${NSTEP_VAL:-200}" > "$T/src/$i.in"; else printf "&CONTROL\n    calculation = 'relax'\n    outdir      = './tmp_%s'\n    tprnfor     = .true.\n    nstep       = %s\n/\n&SYSTEM\n    nat         = 2\n/\n" "$i" "${NSTEP_VAL:-200}" > "$T/src/$i.in"; fi; done
  if [ "${WITH_SCF:-0}" = 1 ]; then
    if [ "${SCF_NO_TPRNFOR:-0}" = 1 ]; then
      printf "&CONTROL\n    calculation = 'scf'\n    outdir      = './tmp_03_rigid_d08p00'\n/\n&SYSTEM\n    nat         = 2\n/\n" > "$T/src/03_rigid_d08p00.in"
    else
      printf "&CONTROL\n    calculation = 'scf'\n    outdir      = './tmp_03_rigid_d08p00'\n    tprnfor     = .true.\n/\n&SYSTEM\n    nat         = 2\n/\n" > "$T/src/03_rigid_d08p00.in"
    fi
  fi
  echo '{"mode":"relax","states":[{"tag":"01_gb_relax","state":"gb"},{"tag":"02_open_relax","state":"open"}],"r0":{"per_card_GB":{}}}' > "$T/src/manifest.json"
  printf 'N=2\nLIMIT_GB=23\nNGPU=1 PER_CARD_GB=10.00 BASIS=시험 한 장\nNGPU=2 PER_CARD_GB=%s BASIS=시험 두 장\nNGPU=3 PER_CARD_GB=none BASIS=식 없음\n' "${R0_2:-12.00}" > "$T/src/R0.txt"
  (cd "$T/src" && sha256sum 0*.in manifest.json R0.txt > SHA256SUMS)
  printf 'fake UPF content\n' > "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF"
  (cd "$T/home/work/pseudo" && sha256sum Li.pbe-s-van_ak.UPF > "$T/src/PSEUDO_SHA256")
  MK_SUMS_SHA=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}')
  MK_PP_SHA=$(sha256sum "$T/src/PSEUDO_SHA256" | awk '{print $1}')
  cat > "$T/bin/pw.x" <<EOF
#!/bin/bash
f=\$4; n=\$(basename "\$f" .in); mkdir -p "tmp_\$n"; echo x > "tmp_\$n/wfc"; echo "\$n" >> "$T/ran.txt"
cp running.txt "$T/running_seen.txt" 2>/dev/null; echo "\$ESPRESSO_PSEUDO \$OMP_NUM_THREADS" > "$T/env_seen.txt"; echo "\$1 \$2" >> "$T/nk.txt"
m=\$(eval "echo \\\${FAKE_MEM_\$n:-}")
if [ "\$m" = NONE ]; then :; elif [ -n "\$m" ]; then echo "\$m" >> gpumem.csv; else case \$n in 01_*) echo "0, 2000" >> gpumem.csv;; 02_*) echo "0, 3000" >> gpumem.csv;; esac; fi
v=\$(eval "echo \\\${MODE_\$n:-}"); [ -n "\$v" ] || { grep -q "'scf'" "\$f" && v=scfgood || v=good; }
if [ -e "$T/outs/\$v.head" ]; then   # 탐침 꼴: 머리 (SCF 첫 반복까지) → 잠 (FAKE_SLEEP_<tag>) · TERM 무시 (FAKE_TRAP=1) → 꼬리
  cat "$T/outs/\$v.head"
  if [ "\${FAKE_TRAP:-0}" = 1 ]; then trap '' TERM; while :; do sleep 1; done; fi
  s=\$(eval "echo \\\${FAKE_SLEEP_\$n:-0}"); [ "\$s" = 0 ] || sleep "\$s"
  cat "$T/outs/\$v.tail"
else cat "$T/outs/\$v.out"; fi
exit "\$(eval "echo \\\${FAKE_RC_\$n:-0}")"
EOF
  printf '#!/bin/bash\necho "$2 $3" >> "%s/mpi.txt"\nshift 3\nif [ "${FAKE_MPI_SETSID:-0}" = 1 ]; then setsid "$@" & wait $!; exit $?; fi\nexec "$@"\n' "$T" > "$T/mpi/bin/mpirun"   # --oversubscribe -np N 를 적고 버린 뒤 pw.x (FAKE_MPI_SETSID=1 이면 랭크가 timeout 묶음 밖)
  : > "$T/mpi/lib/libmpi.so.40"
  printf '#!/bin/bash\nif [ "${FAKE_LDD_FAIL:-0}" = 1 ]; then echo "	libc.so.6 => /lib/libc.so.6 (0x2)"; else echo "	libmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"; fi\n' "$T" > "$T/bin/ldd"
  cat > "$T/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) echo "0, FAKE 3090, 0, 24576 MiB";; *) for i in $(seq 0 $(( ${FAKE_NGPU:-1} - 1 ))); do echo "$i"; done;; esac
EOF
  printf '#!/bin/bash\n[ -n "${FAKE_SQ_RC:-}" ] && exit "$FAKE_SQ_RC"\nwhile [ $# -gt 0 ]; do [ "$1" = -j ] && j=$2; shift; done\ncase " ${FAKE_SQ_RUNNING:-} " in *" $j "*) echo RUNNING;; esac\n' > "$T/bin/squeue"
  printf '#!/bin/bash\necho fakenode\n' > "$T/bin/hostname"
  chmod +x "$T/bin/"* "$T/mpi/bin/mpirun"
  cp "$LIB" "$T/repo/tools/lib/qe_gpu_runtime.sh"
  : > "$T/ran.txt"; : > "$T/mpi.txt"; rm -f "$T/running_seen.txt" "$T/env_seen.txt" "$T/nk.txt"
}
run() {  # $1 잡 id · 나머지 = 추가 export
  local id=$1; shift
  (cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbrlx SLURM_JOB_ID="$id" \
     SRC="$T/src" REPO="$T/repo" PW="$T/bin/pw.x" EXPECTED_SUMS_SHA256="${MK_SUMS_SHA:-}" EXPECTED_PP_SUMS_SHA256="${MK_PP_SHA:-}" \
     "$@" bash "$RUNNER" > "$T/log_$id.txt" 2>&1); echo $?
}
J() { echo "$T/home/work/ibb_jobs/gbrlx_$1"; }
waitpw() {  # $1 폴더 — 그 폴더를 cwd 로 쓰는 pw.x 가 뜰 때까지 (다른 시험의 pw.x 는 안 센다 · 변이 시험을 나란히 돌린다)
  local d; d=$(readlink -f "$1")
  for _ in $(seq 50); do for p in $(pgrep -x pw.x); do [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$d" ] && return 0; done; sleep 0.1; done; return 1; }
watchv() {  # $1 잡 id — 감시 화면 (VERDICT=gates) 의 판정 줄
  env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" RUN="$(J "$1")" VERDICT=gates KIND="입계 이완" bash "$WATCH" "$1" 2>&1 | grep "^판정"; }
py() { python3 -c "import json, sys; sys.path.insert(0, '$HERE'); import gb_rigid_separation as g; d = sys.argv[1]; man = json.load(open(d + '/manifest.json')); $1" "$2"; }
# ① 다 끝남 (NGPU 1 · R0 10.00 ≤ 23)
mkfake; rc=$(run 101 SLURM_CPUS_PER_TASK=8); R=$(J 101)
chk 1 '[ "$rc" = 0 ]'; chk 1 'grep -q "^RC=0" "$R/done.txt"'; chk 1 '[ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax 02_open_relax " ]'
chk 1 '[ ! -d "$R/tmp_01_gb_relax" ] && [ ! -d "$R/tmp_02_open_relax" ]'; chk 1 '[ ! -e "$R/STOPPED.txt" ] && [ ! -e "$R/running.txt" ]'
chk 1 'grep -qx "NGPU=1 PER_CARD_GB=10.00 LIMIT_GB=23 RESULT=통과 BASIS=시험 한 장" "$R/r0_gate.txt"'
chk 1 'grep -qE "시작 01_gb_relax \(gpumem 줄 0\)$" "$R/chain.log" && grep -qE "시작 02_open_relax \(gpumem 줄 1\)$" "$R/chain.log"'
chk 1 '[ "$(grep -c "^-np 1$" "$T/mpi.txt")" = 2 ]'; chk 1 '[ -s "$R/R0.txt" ] && [ -s "$R/manifest.json" ] && cmp -s "$R/SHA256SUMS" "$T/src/SHA256SUMS"'
chk 1 '[ "$(py "s = g._r0_state(d, man); print(s[\"pass\"], {k: round(v, 3) for k, v in s[\"gpumem\"][\"per_state_GiB\"].items()})" "$R")" = "True {'"'"'01_gb_relax'"'"': 1.953, '"'"'02_open_relax'"'"': 2.93}" ]'
chk 1 'grep -q "R0 NGPU=1 PER_CARD_GB=10.00" "$R/node.txt"'
chk 1 'grep -qE "^101 fakenode [0-9]+$" "$T/running_seen.txt"'; chk 1 '[ "$(sort -u "$T/nk.txt")" = "-nk 1" ]'; chk 1 '[ "$(cat "$T/env_seen.txt")" = "$(readlink -f "$R")/pseudo_local 1" ] && [ -f "$R/pseudo_local/Li.pbe-s-van_ak.UPF" ] && [ ! -w "$R/pseudo_local/Li.pbe-s-van_ak.UPF" ]'; chk 1 'cmp -s "$R/PSEUDO_SHA256" "$T/src/PSEUDO_SHA256"'
chk 1 '[ "$(watchv 101)" = "판정   단계 수렴 (카드 R1 꼴) 2/2 ✅ · R0 통과 · 값 · 나머지 게이트는 판독 도구로 (gb_rigid_separation.py read --relax)" ]'
# ② R0 — 식 없음 (3 장) · 넘음 · 문턱 그 자리 (23.00 통과 · 23.01 걸림) · 줄 없음 (4 장)
mkfake; rc=$(run 201 NGPU=3 FAKE_NGPU=3); R=$(J 201)
chk 2 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ]'; chk 2 'grep -q "R0 식없음 — NGPU=3 장마다 어림이 없다" "$R/STOPPED.txt" && grep -q "^RC=5" "$R/done.txt"'
chk 2 'grep -q "^NGPU=3 PER_CARD_GB=none LIMIT_GB=23 RESULT=식없음 BASIS=식 없음$" "$R/r0_gate.txt"'; chk 2 '[ "$(py "print(g._r0_state(d, man)[\"pass\"])" "$R")" = False ]'
R0_2=23.36 mkfake; rc=$(run 202 NGPU=2 FAKE_NGPU=2); R=$(J 202)
chk 2 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ] && grep -q "RESULT=넘음" "$R/r0_gate.txt" && grep -q "23.36 GB > 문턱 23 GB" "$R/STOPPED.txt"'; chk 2 '[ "$(py "print(g._r0_state(d, man)[\"pass\"])" "$R")" = False ]'
R0_2=23.00 mkfake; rc=$(run 203 NGPU=2 FAKE_NGPU=2); chk 2 '[ "$rc" = 0 ] && [ "$(grep -c "^-np 2$" "$T/mpi.txt")" = 2 ]'
R0_2=23.01 mkfake; rc=$(run 204 NGPU=2 FAKE_NGPU=2); chk 2 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ]'
mkfake; rc=$(run 205 NGPU=4 FAKE_NGPU=4); R=$(J 205)
chk 2 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ] && grep -q "^NGPU=4 PER_CARD_GB=none LIMIT_GB=23 RESULT=못읽음 BASIS=$" "$R/r0_gate.txt"'
mkfake; sed -i '/^LIMIT_GB=/d' "$T/src/R0.txt"; (cd "$T/src" && sha256sum 0*.in manifest.json R0.txt > SHA256SUMS); MK_SUMS_SHA=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); rc=$(run 206); R=$(J 206)   # 문턱 줄이 없다 (봉인은 맞다)
chk 2 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ] && grep -q "^NGPU=1 PER_CARD_GB=10.00 LIMIT_GB=? RESULT=못읽음 " "$R/r0_gate.txt" && grep -q "LIMIT_GB 가 없다" "$R/STOPPED.txt"'
# ③ 봉인 — R0.txt 를 봉인 뒤 고침 · 이어 돌리기 폴더 봉인 ≠ SRC 봉인 · 봉인 밖 입력
mkfake; sed -i 's/^NGPU=1 PER_CARD_GB=10.00/NGPU=1 PER_CARD_GB=1.00/' "$T/src/R0.txt"; rc=$(run 301); R=$(J 301)
chk 3 '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q sha256 "$R/STOPPED.txt" && [ ! -e "$R/r0_gate.txt" ]'
mkfake; rc=$(run 302); OLD=$(J 302); KEEP_HOME=1 R0_2=11.00 mkfake; rc=$(run 303 RUN_DIR="$OLD")
chk 3 '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "SHA256SUMS 가 다르다" "$OLD/resume_refused.log" && grep -q "^RC=0" "$OLD/done.txt" && [ ! -e "$OLD/STOPPED.txt" ]'
mkfake; rc=$(run 304); OLD=$(J 304); printf "&CONTROL\n/\n" > "$OLD/05_extra.in"; KEEP_HOME=1 mkfake; rc=$(run 305 RUN_DIR="$OLD")
chk 3 '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "봉인 밖 입력 05_extra.in" "$OLD/resume_refused.log" && grep -q "^RC=0" "$OLD/done.txt" && [ ! -e "$OLD/STOPPED.txt" ]'
mkfake; rm "$T/src/R0.txt"; rc=$(run 307); chk 3 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && grep -q "복사 실패 R0.txt" "$(J 307)/STOPPED.txt"'
mkfake; rm "$T/src/SHA256SUMS"; rc=$(run 308); chk 3 '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "SRC 에 SHA256SUMS 없음" "$(J 308)/STOPPED.txt"'
mkfake; (cd "$T/src" && sha256sum manifest.json R0.txt > SHA256SUMS); MK_SUMS_SHA=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); rc=$(run 306); chk 3 '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "봉인에 NN_\*.in 이 없다" "$(J 306)/STOPPED.txt"'
# ④ R1 맞대기 — 같은 출력에서 실행기 성공 (rc 0) ⇔ 파이썬 r1_check 통과 · 표에 통과 · 걸림이 둘 다 있다
chk 4 '[ "$(grep -c " relax 1$" "$T/outs/verdict.txt")" = 7 ] && grep -qx "good relax 1" "$T/outs/verdict.txt" && grep -qx "aftere relax 1" "$T/outs/verdict.txt" && grep -qx "bfgscyc4step2 relax 1" "$T/outs/verdict.txt" && grep -qx "singleban relax 1" "$T/outs/verdict.txt" && grep -qx "fcontrib relax 1" "$T/outs/verdict.txt" && grep -qx "qenamed6 relax 1" "$T/outs/verdict.txt" && grep -qx "bfgssteps2 relax 1" "$T/outs/verdict.txt"'
for v in good nobfgs maxstep lastnc nodone both midnc donemiss noconv lastlost aftere afterelost noenergy lastioniclost bfgscyc4step2 postfine postfinf bfgsnocnt bfgszero dupconv dupconvafter badcnum singleban dropmidpos droponecnt dropcntpos dupfrows dupftot dupftot_s dupfng fcontrib postfinhdr postfinconv dupfwrite dupfbfgs ftotnan ftotdrop fshort f1short fcshort fextra fnormbad xbfgsfail qenamed6 fabsent1 fabsent3 natabsent natbad xbfgsfail_sp xbfgsfail_uc bfgssteps999 bfgssteps5; do
  mkfake; rc=$(run 40 MODE_01_gb_relax=$v); want=$(sed -n "s/^$v relax //p" "$T/outs/verdict.txt")
  chk "4 $v" "[ \"\$( [ \"$rc\" = 0 ] && echo 1 || echo 0)\" = \"$want\" ]"
  [ "$want" = 0 ] && chk "4 $v" '[ "$rc" = 4 ] && ! grep -q 02_open_relax "$T/ran.txt" && grep -q "STOP 01_gb_relax rc=4" "$(J 40)/STOPPED.txt" && grep -q "^RC=4 " "$(J 40)/done.txt"'
  wv=$(watchv 40); chk "4 감시 $v" "[ \"\$(echo \"$wv\" | grep -c '걸림: 01_gb_relax')\" = \"\$((1 - $want))\" ]"   # 감시 화면 ok_out = 실행기 = r1_check
done
for v in scfgood scfnc scffabsent scfnatabsent scfnatbad scftotdrop; do
  WITH_SCF=1 mkfake; rc=$(run 41 MODE_03_rigid_d08p00=$v); want=$(sed -n "s/^$v scf //p" "$T/outs/verdict.txt")
  chk "4 $v" "[ \"\$( [ \"$rc\" = 0 ] && echo 1 || echo 0)\" = \"$want\" ]"
  wv=$(watchv 41); chk "4 감시 $v" "[ \"\$(echo \"$wv\" | grep -c '걸림: 03_rigid_d08p00')\" = \"\$((1 - $want))\" ]"
done
# GG P1-1 양성 V3b 스타일(tprnfor 미선언) scf 힘 블록 없음 허용 + GG P2 음성 nstep=1 상한(2 scf cycles, 2 bfgs steps) 차단
WITH_SCF=1 SCF_NO_TPRNFOR=1 mkfake; rc=$(run 411 MODE_03_rigid_d08p00=scffabsent); wv=$(watchv 411)
chk "4 gg_v3b_no_tprnfor" '[ "$rc" = 0 ] && echo "$wv" | grep -q "3/3" && ! echo "$wv" | grep -q "걸림: 03_rigid_d08p00"'
NSTEP_VAL=1 mkfake; rc=$(run 412 MODE_01_gb_relax=bfgssteps2); wv=$(watchv 412)
chk "4 gg_nstep_limit" '[ "$rc" = 4 ] && echo "$wv" | grep -q "걸림: 01_gb_relax"'
NO_NAT_IN=1 mkfake; rc=$(run 413 MODE_01_gb_relax=natabsent); wv=$(watchv 413)
chk "4 gg_nat_absent_no_in_nat" '[ "$rc" = 4 ] && echo "$wv" | grep -q "걸림: 01_gb_relax"'
mkfake; rc=$(run 414 MODE_01_gb_relax=nat1_ok); wv=$(watchv 414)
chk "4 gg_exp_nat_mismatch_selfconsistent" '[ "$rc" = 4 ] && echo "$wv" | grep -q "걸림: 01_gb_relax"'
mkfake; rc=$(run 42 MODE_01_gb_relax=nobfgs); chk 4 'grep -q "bfgs converged 없음" "$(J 42)/STOPPED.txt"'
mkfake; rc=$(run 43 MODE_01_gb_relax=maxstep); chk 4 'grep -q "최대 스텝" "$(J 43)/STOPPED.txt"'
mkfake; rc=$(run 44 MODE_01_gb_relax=donemiss); chk 4 'grep -q "STOP 01_gb_relax rc=4 (JOB DONE 없음 — " "$(J 44)/STOPPED.txt"'
mkfake; rc=$(run 45 MODE_01_gb_relax=noconv); chk 4 'grep -q "STOP 01_gb_relax rc=4 (수렴 줄 없음 — " "$(J 45)/STOPPED.txt"'
# ⑤ pw.x 가 0 아닌 값으로 끝남 (출력은 멀쩡) → 그 값으로 멈춤 · 뒤 단계 안 돎
mkfake; rc=$(run 501 FAKE_RC_01_gb_relax=7); chk 5 '[ "$rc" = 7 ] && grep -q "STOP 01_gb_relax rc=7" "$(J 501)/STOPPED.txt" && ! grep -q 02_open_relax "$T/ran.txt" && grep -q "^RC=7 " "$(J 501)/done.txt"'
# ⑥ 이어 돌리기 — 02 가 덜 끝남 (JOB DONE 없음) → 01 건너뜀 · 02 는 옮기고 처음부터 / 01 이 끝까지 돌고 실패 → 다시 안 돎
mkfake; rc=$(run 601 MODE_02_open_relax=nodone); OLD=$(J 601); chk 6 '[ "$rc" = 4 ] && [ -d "$OLD/tmp_02_open_relax" ]'
KEEP_HOME=1 mkfake; rc=$(run 602 RUN_DIR="$OLD")
chk 6 '[ "$rc" = 0 ] && [ "$(cat "$T/ran.txt")" = 02_open_relax ]'; chk 6 '[ -L "$(J 602)" ] && grep -q "^RC=0" "$OLD/done.txt" && [ ! -e "$OLD/STOPPED.txt" ]'
chk 6 'ls "$OLD" | grep -q "^02_open_relax.out.incomplete_" && ls "$OLD" | grep -q "^tmp_02_open_relax.incomplete_" && ! grep -q "JOB DONE" "$OLD"/02_open_relax.out.incomplete_*'
chk 6 'grep -q "건너뜀 01_gb_relax" "$OLD/chain.log" && [ "$(grep -c "시작 02_open_relax" "$OLD/chain.log")" = 2 ]'
chk 6 '[ "$(py "print({k: round(v, 3) for k, v in g._gpumem_peaks(d, [\"01_gb_relax\", \"02_open_relax\"])[\"per_state_GiB\"].items()})" "$OLD")" = "{'"'"'01_gb_relax'"'"': 1.953, '"'"'02_open_relax'"'"': 2.93}" ]'
mkfake; rc=$(run 603 MODE_01_gb_relax=nobfgs); OLD=$(J 603); KEEP_HOME=1 mkfake; rc=$(run 604 RUN_DIR="$OLD")
chk 6 '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ] && grep -q "이미 끝까지 돌고 실패한 단계 (bfgs converged 없음)" "$OLD/resume_refused.log" && grep -q "^STOP 01_gb_relax rc=4" "$OLD/STOPPED.txt" && grep -q "^RC=4 " "$OLD/done.txt"'
mkfake; rc=$(run 605 MODE_01_gb_relax=lastnc); OLD=$(J 605); KEEP_HOME=1 mkfake; rc=$(run 606 RUN_DIR="$OLD")
chk 6 '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ] && grep -q "다시 돌리지 않는다" "$OLD/resume_refused.log" && grep -q "^STOP 01_gb_relax rc=4" "$OLD/STOPPED.txt" && grep -q "^RC=4 " "$OLD/done.txt"'
mkfake; rc=$(run 607 MODE_01_gb_relax=ncnodone); OLD=$(J 607); KEEP_HOME=1 mkfake; rc=$(run 608 RUN_DIR="$OLD")   # 미수렴 줄이 있으면 JOB DONE 이 없어도 '끝까지 돈 실패'
chk 6 '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ] && grep -q "이미 끝까지 돌고 실패한 단계 (bfgs converged 없음 · SCF 미수렴 · JOB DONE 없음)" "$OLD/resume_refused.log" && grep -q "^STOP 01_gb_relax rc=4" "$OLD/STOPPED.txt" && grep -q "^RC=4 " "$OLD/done.txt"'
# ⑦ 중복 실행 가드 — 이 폴더를 cwd 로 쓰는 pw.x · running.txt 의 RUNNING 잡 → RC 6 · 폴더를 안 건드림 (done.txt 그대로 · STOPPED 없음)
mkfake; rc=$(run 701); OLD=$(J 701); mkdir -p "$T/guard"; cp "$(command -v sleep)" "$T/guard/pw.x"
(cd "$OLD" && exec "$T/guard/pw.x" 30) & GP=$!; waitpw "$OLD"
KEEP_HOME=1 mkfake; rc=$(run 702 RUN_DIR="$OLD"); kill "$GP" 2>/dev/null; wait "$GP" 2>/dev/null
chk 7 '[ "$rc" = 6 ] && [ ! -s "$T/ran.txt" ] && grep -q "^RC=0" "$OLD/done.txt" && [ ! -e "$OLD/STOPPED.txt" ] && grep -q "중복 실행 가드" "$T/log_702.txt"'
(cd "$T" && exec "$T/guard/pw.x" 30) & GP=$!; waitpw "$T"   # 다른 폴더의 pw.x 는 막지 않는다 (음성의 거울)
KEEP_HOME=1 mkfake; rc=$(run 703 RUN_DIR="$OLD"); kill "$GP" 2>/dev/null; wait "$GP" 2>/dev/null; chk 7 '[ "$rc" = 0 ]'
echo "555 othernode 999" > "$OLD/running.txt"; KEEP_HOME=1 mkfake; rc=$(run 704 RUN_DIR="$OLD" FAKE_SQ_RUNNING=555)
chk 7 '[ "$rc" = 6 ] && grep -q "^RC=0" "$OLD/done.txt" && grep -q "^555 " "$OLD/running.txt"'
KEEP_HOME=1 mkfake; rc=$(run 705 RUN_DIR="$OLD" FAKE_SQ_RUNNING=777); chk 7 '[ "$rc" = 0 ] && [ ! -e "$OLD/running.txt" ]'   # 555 는 큐에 없다 → 남은 표지
echo "706 fakenode 1" > "$OLD/running.txt"; KEEP_HOME=1 mkfake; rc=$(run 706 RUN_DIR="$OLD" FAKE_SQ_RUNNING=706); chk 7 '[ "$rc" = 0 ]'   # 자기 잡 (재대기)
# ⑧ 런타임 거부 (STOPPED 를 남긴다) · GPU 수 · CPU 수 · NGPU 값 (음성)
mkfake; rc=$(run 801 FAKE_LDD_FAIL=1); chk 8 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && grep -q "런타임" "$(J 801)/STOPPED.txt" && grep -q "^RC=2" "$(J 801)/done.txt"'
mkfake; rc=$(run 802 NGPU=2 FAKE_NGPU=1); chk 8 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && grep -q "보이는 GPU 1 장 ≠ NGPU=2" "$(J 802)/STOPPED.txt"'
mkfake; rc=$(run 803 NGPU=2 FAKE_NGPU=2 SLURM_CPUS_PER_TASK=7); chk 8 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && grep -q "장마다 4–8" "$(J 803)/STOPPED.txt"'
mkfake; rc=$(run 804 SLURM_CPUS_PER_TASK=9); chk 8 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ]'
mkfake; rc=$(run 805 NGPU=2 FAKE_NGPU=2 SLURM_CPUS_PER_TASK=16); chk 8 '[ "$rc" = 0 ]'
mkfake; rc=$(run 806 SLURM_CPUS_PER_TASK=4); chk 8 '[ "$rc" = 0 ]'
for v in abc 0 5; do mkfake; rc=$(run 807 NGPU=$v FAKE_NGPU=1); chk "8 NGPU=$v" "[ \"$rc\" = 2 ] && [ ! -s \"$T/ran.txt\" ] && grep -q \"NGPU=$v (1–4 만\" \"$(J 807)/STOPPED.txt\""; done   # 장 수 검사에서 (GPU 수 검사까지 안 간다)
# ⑨ 강체 scf 단계 — bfgs 줄 없이 scf 규칙으로 성공 · 차례 01 → 02 → 03
WITH_SCF=1 mkfake; rc=$(run 901); chk 9 '[ "$rc" = 0 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax 02_open_relax 03_rigid_d08p00 " ] && grep -q "끝 03_rigid_d08p00 (scf" "$(J 901)/chain.log"'
# ⑪ 탐침 (PROBE=1) — R0 문턱 대신 단계마다 짧게 · r0_probe.txt (단계 줄 + R0.txt 꼴 끝 줄) · .out 은 머리만 (에너지 없음) · 한 단계가 죽어도 다음 단계 ·
#    시간 끊기 (TERM · TERM 무시 → timeout KILL · 묶음 밖 랭크 → PID KILL) · RUN_DIR 거부 · 인자 거부 · 탐침 폴더는 본 런이 못 잇는다 · 끝 줄을 R0.txt 에 옮기면 게이트가 그대로 읽는다
wscr() { env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" RUN="$(J "$1")" KIND="R0 탐침" bash "$WATCH" "$1" 2>&1; }
left_in() { local d; d=$(readlink -f "$1"); for p in $(pgrep -x pw.x); do [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$d" ] && echo "$p"; done; }
PR="PROBE=1 PROBE_S=30 PROBE_REST_S=0"
mkfake; rc=$(run 1101 $PR NGPU=3 FAKE_NGPU=3 SLURM_CPUS_PER_TASK=12 MODE_01_gb_relax=probe MODE_02_open_relax=probesym); R=$(J 1101)
chk 11 '[ "$rc" = 0 ] && grep -q "^RC=0 " "$R/done.txt" && [ ! -e "$R/STOPPED.txt" ] && [ ! -e "$R/running.txt" ]'
chk 11 'grep -q "^NGPU=3 PER_CARD_GB=none LIMIT_GB=23 RESULT=탐침 BASIS=탐침 모드" "$R/r0_gate.txt"'   # R0.txt 의 'NGPU=3 none' 줄이 탐침을 막지 않는다
chk 11 'grep -qE "^STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=2000 ITER=2 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=스스로끝 WALL_S=[0-9]+ SYM=No symmetry found$" "$R/r0_probe.txt"'
chk 11 'grep -qE "^STEP=02_open_relax NGPU=3 .* SMI_MAX_MIB=3000 .*R0_GB=20.36 .*RESULT=통과 .*SYM=48 Sym. Ops., with inversion, found$" "$R/r0_probe.txt"'
chk 11 '[ "$(tail -1 "$R/r0_probe.txt" | cut -d" " -f1-5)" = "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1101" ] && grep -q "다 통과" "$R/r0_probe.txt"'
chk 11 '[ ! -e "$R/01_gb_relax.out" ] && [ ! -e "$R/02_open_relax.out" ] && grep -q "Estimated max dynamical RAM per process" "$R/01_gb_relax.probe.out" && grep -q "48 Sym. Ops." "$R/02_open_relax.probe.out"'
chk 11 '! grep -qE "total energy|accuracy|iteration #|5000" "$R"/0*.probe.out'
chk 11 '[ ! -d "$R/tmp_01_gb_relax" ] && [ ! -d "$R/tmp_02_open_relax" ] && [ "$(grep -c "^-np 3$" "$T/mpi.txt")" = 2 ] && grep -q "탐침 30 초/단계" "$R/node.txt"'
chk 11 'grep -q "탐침 시작 01_gb_relax (gpumem 줄 0 · 30 초)" "$R/chain.log" && grep -q "탐침 끝 02_open_relax (gpumem 줄 2 · 스스로끝 · 통과)" "$R/chain.log"'
chk "11 감시" '[ "$(wscr 1101 | grep "^판정")" = "판정   탐침 통과 2/2 단계 · NGPU=3 PER_CARD_GB=20.36 → 통과 (문턱 23 GB · 이 줄을 R0.txt 에) · 값 (에너지) 은 안 본다" ]'
chk "11 감시" '! wscr 1101 | grep -q 5000 && wscr 1101 | grep -q "^R0     02_open_relax · E 18.66 + 1.7 · 실측 2.9 + 1.1 → 20.36 GB · 통과 · 스스로끝$"'
L=$(grep "^NGPU=3 " "$R/r0_probe.txt"); mkfake; sed -i "s|^NGPU=3 PER_CARD_GB=none.*|$L|" "$T/src/R0.txt"; (cd "$T/src" && sha256sum 0*.in manifest.json R0.txt > SHA256SUMS); MK_SUMS_SHA=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}')
rc=$(run 1102 NGPU=3 FAKE_NGPU=3 SLURM_CPUS_PER_TASK=12); chk 11 '[ "$rc" = 0 ] && grep -q "^NGPU=3 PER_CARD_GB=20.36 LIMIT_GB=23 RESULT=통과 BASIS=탐침 잡 1101" "$(J 1102)/r0_gate.txt"'   # 끝 줄 = R0.txt 꼴
mkfake; rc=$(run 1103 $PR MODE_01_gb_relax=probebig MODE_02_open_relax=probe); R=$(J 1103)
chk 11 '[ "$rc" = 0 ] && grep -q "^STEP=01_gb_relax .* R0_GB=23.20 LIMIT_GB=23 RESULT=넘음 " "$R/r0_probe.txt" && grep -q "^NGPU=1 PER_CARD_GB=23.20 .*넘음: 01_gb_relax" "$R/r0_probe.txt"'
chk "11 감시" '[ "$(wscr 1103 | grep -c "^판정   탐침 통과 1/2 단계 · NGPU=1 PER_CARD_GB=23.20 → 넘음")" = 1 ]'
L=$(grep "^NGPU=1 " "$R/r0_probe.txt"); mkfake; sed -i "s|^NGPU=1 PER_CARD_GB=10.00.*|$L|" "$T/src/R0.txt"; (cd "$T/src" && sha256sum 0*.in manifest.json R0.txt > SHA256SUMS); MK_SUMS_SHA=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}')
rc=$(run 1104); chk 11 '[ "$rc" = 5 ] && [ ! -s "$T/ran.txt" ] && grep -q "RESULT=넘음" "$(J 1104)/r0_gate.txt"'   # 넘는 끝 줄을 옮기면 본 런 게이트가 막는다
mkfake; rc=$(run 1105 $PR "FAKE_MEM_01_gb_relax=0, 23000" MODE_01_gb_relax=probe MODE_02_open_relax=probemb); R=$(J 1105)
chk 11 'grep -q "^STEP=01_gb_relax .* SMI_MAX_MIB=23000 ITER=2 R0_GB=23.56 LIMIT_GB=23 RESULT=넘음 " "$R/r0_probe.txt"'   # 실측 + 1.1 이 어림 + 1.7 보다 크면 그쪽
chk 11 'grep -q "^STEP=02_open_relax NGPU=1 EST_GB=0.50 TOTAL_GB=1.50 SMI_MAX_MIB=3000 ITER=2 R0_GB=4.03 LIMIT_GB=23 RESULT=통과 " "$R/r0_probe.txt"'   # MB 어림 · 실측이 큰 쪽
mkfake; rc=$(run 1115 $PR MODE_01_gb_relax=probeedge MODE_02_open_relax=probe); R=$(J 1115)
chk 11 'grep -q "^STEP=01_gb_relax .* R0_GB=23.00 LIMIT_GB=23 RESULT=통과 " "$R/r0_probe.txt" && grep -q "^NGPU=1 PER_CARD_GB=23.00 .*다 통과" "$R/r0_probe.txt"'   # 문턱 그 자리는 통과 (넘음만 걸린다)
mkfake; rc=$(run 1106 $PR MODE_01_gb_relax=probenoest MODE_02_open_relax=probeoom FAKE_RC_02_open_relax=1); R=$(J 1106)
chk 11 '[ "$rc" = 0 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax 02_open_relax " ]'   # 첫 단계가 못읽음이어도 다음 단계를 돈다
chk 11 'grep -q "^STEP=01_gb_relax NGPU=1 EST_GB=none TOTAL_GB=none SMI_MAX_MIB=2000 ITER=2 R0_GB=none LIMIT_GB=23 RESULT=못읽음 END=스스로끝 " "$R/r0_probe.txt"'
chk 11 'grep -q "^STEP=02_open_relax .* RESULT=멈춤 END=rc=1 WALL_S=[0-9]* ERR=있음 SYM=No symmetry found$" "$R/r0_probe.txt" && grep -q "Error in routine cdiaghg" "$R/02_open_relax.probe.out" && ! grep -q "total energy" "$R/02_open_relax.probe.out"'
chk 11 'grep -q "^NGPU=1 PER_CARD_GB=none BASIS=.*못읽음 · 멈춤: 01_gb_relax 02_open_relax" "$R/r0_probe.txt"'
chk "11 감시" '[ "$(wscr 1106 | grep -c "^판정   탐침 통과 0/2 단계 · NGPU=1 PER_CARD_GB=none → 식없음")" = 1 ]'
mkfake; t=$(date +%s); rc=$(run 1107 PROBE=1 PROBE_S=2 PROBE_REST_S=0 FAKE_SLEEP_01_gb_relax=30 MODE_01_gb_relax=probe MODE_02_open_relax=probe); t=$(( $(date +%s) - t )); R=$(J 1107)
chk 11 '[ "$rc" = 0 ] && [ "$t" -lt 20 ] && grep -qE "^STEP=01_gb_relax .* ITER=1 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=[23] " "$R/r0_probe.txt"'   # 끊김 · 머리는 이미 찍혔다
chk 11 '[ -s "$R/01_gb_relax.probe.out" ] && ! grep -qE "total energy|5000" "$R/01_gb_relax.probe.out" && [ -z "$(left_in "$R")" ] && grep -q "END=스스로끝" "$R/r0_probe.txt"'
mkfake; t=$(date +%s); rc=$(run 1108 PROBE=1 PROBE_S=1 PROBE_KILL_S=1 PROBE_REST_S=0 FAKE_TRAP=1 MODE_01_gb_relax=probe MODE_02_open_relax=probe); t=$(( $(date +%s) - t )); R=$(J 1108)
chk 11 '[ "$rc" = 0 ] && [ "$t" -lt 20 ] && [ "$(grep -c "END=시간끝" "$R/r0_probe.txt")" = 2 ] && [ -z "$(left_in "$R")" ]'   # TERM 무시 → timeout 의 KILL
mkfake; rc=$(run 1109 PROBE=1 PROBE_S=1 PROBE_KILL_S=1 PROBE_REST_S=0 FAKE_TRAP=1 FAKE_MPI_SETSID=1 MODE_01_gb_relax=probe MODE_02_open_relax=probe); R=$(J 1109)
chk 11 '[ "$rc" = 0 ] && [ "$(grep -c "END=시간끝" "$R/r0_probe.txt")" = 2 ] && [ -z "$(left_in "$R")" ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax 02_open_relax " ]'   # 묶음 밖 랭크 → PID 로 KILL
mkfake; rc=$(run 1110); OLD=$(J 1110); cp "$OLD/done.txt" "$T/done_before"; KEEP_HOME=1 mkfake; rc=$(run 1111 PROBE=1 RUN_DIR="$OLD")
chk 11 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && cmp -s "$OLD/done.txt" "$T/done_before" && [ ! -e "$OLD/r0_probe.txt" ] && grep -q "PROBE 와 RUN_DIR" "$T/log_1111.txt"'
for kv in PROBE=2 "PROBE=1 PROBE_S=0" "PROBE=1 PROBE_S=361" "PROBE=1 PROBE_S=901" "PROBE=1 PROBE_S=abc" "PROBE=1 PROBE_KILL_S=0" "PROBE=1 PROBE_REST_S=61"; do
  mkfake; rc=$(run 1112 $kv); chk "11 $kv" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && [ ! -e "$(J 1112)" ]'   # 폴더를 만들기 전에 멈춘다
done
mkfake; rc=$(run 1116 PROBE=1 PROBE_S=360 PROBE_REST_S=0 MODE_01_gb_relax=probe MODE_02_open_relax=probe); chk "11 PROBE_S=360 상한 허용" '[ "$rc" = 0 ]'
# ⑫ P0-3 · P0-4 · P0-5 음성 시험 (rc=7 재개 승격 차단 · 0표본/0반복 탐침 차단 · RUN_DIR=SRC 차단 · 백업 mv 실패 절단 차단 · PP/보조스크립트 대기 뒤 검증 · squeue 오류 차단)
# 12a P0-3: 첫 실행이 JOB DONE 출력 남기고 rc=7 → 재개 시 건너뛰기/통과 금지 (rc=4 멈춤 · 02 안 돎)
mkfake; rc=$(run 1201 FAKE_RC_01_gb_relax=7); OLD=$(J 1201)
chk "12a P0-3 첫 실행 rc=7 영수증 없음" '[ "$rc" = 7 ] && [ ! -e "$OLD/01_gb_relax.receipt" ]'
KEEP_HOME=1 mkfake; rc=$(run 1202 RUN_DIR="$OLD")
chk "12a P0-3 rc=7 뒤 재개 → 건너뛰기/승격 금지 (rc=4 · 02 안 돎 · 영수증 없음 + 이전 STOP·done RC=7 보존 · resume_refused.log 기록)" '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ] && grep -q "영수증 없음/불일치" "$OLD/resume_refused.log" && grep -q "^STOP 01_gb_relax rc=7" "$OLD/STOPPED.txt" && grep -q "이전 STOP 보존: STOP 01_gb_relax rc=7" "$OLD/chain.log" && grep -q "^RC=7 " "$OLD/done.txt" && grep -q "^RC=7$" "$OLD/01_gb_relax.postcheck"'
# 12b P0-3: 성공 영수증 있는 단계의 출력 1바이트 변조 → 재개 거부 (rc=4)
mkfake; rc=$(run 1203 MODE_02_open_relax=nodone); OLD=$(J 1203)
chk "12b P0-3 01 성공 영수증 생성" '[ -s "$OLD/01_gb_relax.receipt" ] && grep -q "^RC=0$" "$OLD/01_gb_relax.receipt"'
echo " " >> "$OLD/01_gb_relax.out"; KEEP_HOME=1 mkfake; rc=$(run 1204 RUN_DIR="$OLD")
chk "12b P0-3 01 출력 변조 뒤 재개 → 영수증 불일치 멈춤 (rc=4 · 02 안 돎)" '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ] && grep -q "영수증 없음/불일치" "$OLD/resume_refused.log" && grep -q "^STOP 02_open_relax rc=4" "$OLD/STOPPED.txt" && grep -q "^RC=4 " "$OLD/done.txt"'
# 12c P0-3: 영수증 RC=7 로 조작 → 재개 거부
mkfake; rc=$(run 1205 MODE_02_open_relax=nodone); OLD=$(J 1205); sed -i 's/^RC=0$/RC=7/' "$OLD/01_gb_relax.receipt"
KEEP_HOME=1 mkfake; rc=$(run 1206 RUN_DIR="$OLD")
chk "12c P0-3 영수증 RC=7 조작 뒤 재개 → 거부 (rc=4)" '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ]'
# 12d P0-4: PROBE=1 에서 GPU 표본 0 + SCF 반복 0 → 절대 통과 금지 (RESULT=못읽음 · PER_CARD_GB=none)
mkfake; rc=$(run 1207 $PR FAKE_MEM_01_gb_relax=NONE FAKE_MEM_02_open_relax=NONE MODE_01_gb_relax=probezeroit MODE_02_open_relax=probezeroit); R=$(J 1207)
chk "12d P0-4 0표본·0반복 탐침 → RESULT=못읽음 · PER_CARD_GB=none (통과 불가)" 'grep -q "^STEP=01_gb_relax .* SMI_MAX_MIB=0 ITER=0 R0_GB=none LIMIT_GB=23 RESULT=못읽음 " "$R/r0_probe.txt" && grep -q "^NGPU=1 PER_CARD_GB=none " "$R/r0_probe.txt" && ! grep -q "RESULT=통과" "$R/r0_probe.txt"'
mkfake; rc=$(run 1208 $PR FAKE_MEM_01_gb_relax=NONE MODE_01_gb_relax=probe MODE_02_open_relax=probe); R=$(J 1208)
chk "12d P0-4 GPU 표본 0 (반복 2) → RESULT=못읽음 · PER_CARD_GB=none" 'grep -q "^STEP=01_gb_relax .* SMI_MAX_MIB=0 .* RESULT=못읽음 " "$R/r0_probe.txt" && grep -q "^NGPU=1 PER_CARD_GB=none " "$R/r0_probe.txt"'
mkfake; rc=$(run 1209 $PR MODE_01_gb_relax=probezeroit MODE_02_open_relax=probe); R=$(J 1209)
chk "12d P0-4 SCF 반복 0 (표본 있음) → RESULT=못읽음 · PER_CARD_GB=none" 'grep -q "^STEP=01_gb_relax .* ITER=0 .* RESULT=못읽음 " "$R/r0_probe.txt" && grep -q "^NGPU=1 PER_CARD_GB=none " "$R/r0_probe.txt"'
# 12e P0-5: RUN_DIR == SRC 및 RUN_DIR inside SRC → 어떤 파일도 쓰지 않고 rc=2 즉시 거부
mkfake; mkdir -p "$T/src/sub"; snap_src=$(ls -la "$T/src"); rc=$(run 1210 RUN_DIR="$T/src")
chk "12e P0-5 RUN_DIR == SRC → rc=2 · 봉인 폴더 무변경 · pw.x 미실행" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && [ ! -e "$T/src/done.txt" ] && [ ! -e "$T/src/STOPPED.txt" ] && [ ! -e "$T/src/01_gb_relax.out" ] && grep -q "봉인 입력 폴더 SRC" "$T/log_1210.txt"'
rc=$(run 1211 RUN_DIR="$T/src/sub")
chk "12e P0-5 RUN_DIR inside SRC → rc=2 · 무변경 · pw.x 미실행" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && [ ! -e "$T/src/sub/done.txt" ] && grep -q "봉인 입력 폴더 SRC" "$T/log_1211.txt"'
# 12f P0-5: 덜 끝난 출력 백업 mv 실패 → 원본 절단 없이 rc=2 즉시 중단
mkfake; rc=$(run 1212 MODE_02_open_relax=nodone); OLD=$(J 1212); cp "$OLD/02_open_relax.out" "$T/orig_02.out"
chmod 555 "$OLD"; KEEP_HOME=1 mkfake; rc=$(run 1213 RUN_DIR="$OLD"); chmod 755 "$OLD"
chk "12f P0-5 백업 mv 불가(폴더 쓰기불가/실패) → 원본 02_open_relax.out 무훼손 · pw.x 미실행" '[ "$rc" != 0 ] && [ ! -s "$T/ran.txt" ] && cmp -s "$OLD/02_open_relax.out" "$T/orig_02.out"'
# 12f2 P0-5/GD P2: 백업 대상 파일이 이미 충돌해 mv 실패 (가짜 date 고정으로 결정적 충돌 유도) → rc=2 · 원본 및 기존 done/STOP 무훼손 · resume_refused.log 기록
mkfake; rc=$(run 1214 MODE_02_open_relax=nodone); OLD=$(J 1214); cp "$OLD/02_open_relax.out" "$T/orig_02b.out"; cp "$OLD/done.txt" "$T/orig_02b.done"; cp "$OLD/STOPPED.txt" "$T/orig_02b.stop"
touch "$OLD/02_open_relax.out.incomplete_20261211_000000"
printf '#!/bin/bash\n[ "$1" = "+%%Y%%m%%d_%%H%%M%%S" ] && { echo 20261211_000000; exit 0; }\nexec /bin/date "$@"\n' > "$T/bin/date"; chmod +x "$T/bin/date"
KEEP_HOME=1 mkfake; printf '#!/bin/bash\n[ "$1" = "+%%Y%%m%%d_%%H%%M%%S" ] && { echo 20261211_000000; exit 0; }\nexec /bin/date "$@"\n' > "$T/bin/date"; chmod +x "$T/bin/date"
rc=$(run 1215 RUN_DIR="$OLD")
chk "12f2 P0-5/GD P2 백업 파일 충돌 시 mv 거부 → rc=2 · 원본/기존 done·STOP 무훼손 · resume_refused.log 기록 · pw.x 미실행" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && cmp -s "$OLD/02_open_relax.out" "$T/orig_02b.out" && cmp -s "$OLD/done.txt" "$T/orig_02b.done" && cmp -s "$OLD/STOPPED.txt" "$T/orig_02b.stop" && grep -q "백업 이동 실패" "$OLD/resume_refused.log"'
# 12g P0-5: 대기 뒤 공용 PP 변조 · 런타임 보조 스크립트 변조 → pw.x 실행 전 rc=3 차단
mkfake; echo "tampered" >> "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF"; rc=$(run 1216)
chk "12g P0-5 공용 PP 변조 → rc=3 · pw.x 미실행" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "pseudo sha256 불일치" "$(J 1216)/STOPPED.txt"'
mkfake; echo "tampered" >> "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF"; rc=$(run 1220 $PR MODE_01_gb_relax=probe MODE_02_open_relax=probe)
chk "12g2 P0-5 탐침 모드 공용 PP 변조 → rc=3 · pw.x 미실행" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "pseudo sha256 불일치" "$(J 1220)/STOPPED.txt"'
mkfake; echo "# tampered" >> "$T/repo/tools/lib/qe_gpu_runtime.sh"; rc=$(run 1217)
chk "12g P0-5 런타임 보조 스크립트 변조 → rc=3 · pw.x 미실행" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "보조 스크립트 sha256 불일치" "$(J 1217)/STOPPED.txt"'
# 12h P0-5: running.txt 가 있는데 squeue 조회 실패(rc=2) → 중복 가드 안전 차단 (rc=6 · 폴더 무변경)
mkfake; rc=$(run 1218); OLD=$(J 1218); echo "555 othernode 999" > "$OLD/running.txt"
KEEP_HOME=1 mkfake; rc=$(run 1219 RUN_DIR="$OLD" FAKE_SQ_RC=2)
chk "12h P0-5 running.txt + squeue rc=2 실패 → rc=6 차단 · 폴더 무변경" '[ "$rc" = 6 ] && [ ! -s "$T/ran.txt" ] && grep -q "^555 " "$OLD/running.txt" && grep -q "squeue 조회 실패" "$T/log_1219.txt"'
mkfake; rc=$(run 1113 $PR MODE_01_gb_relax=probe MODE_02_open_relax=probe); P=$(J 1113); cp "$P/r0_probe.txt" "$T/probe_before"
KEEP_HOME=1 mkfake; rc=$(run 1114 RUN_DIR="$P"); chk 11 '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && cmp -s "$P/r0_probe.txt" "$T/probe_before" && [ ! -e "$P/STOPPED.txt" ] && grep -q "탐침 폴더" "$T/log_1114.txt"'
# 12i–12m FI P1-4 + FJ V3b: 대기 뒤 EXPECTED_SUMS_SHA256 · EXPECTED_PP_SUMS_SHA256 검증 + SHA256SUMS 안 PSEUDO_SHA256 허용
mkfake; exp_s=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); exp_p=$(sha256sum "$T/src/PSEUDO_SHA256" | awk '{print $1}')
rc=$(run 1221 EXPECTED_SUMS_SHA256="$exp_s" EXPECTED_PP_SUMS_SHA256="$exp_p")
chk "12i FI P1-4 양성 EXPECTED_SUMS_SHA256 + EXPECTED_PP_SUMS_SHA256 일치 → rc=0" '[ "$rc" = 0 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax 02_open_relax " ]'
mkfake; exp_s=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); exp_p=$(sha256sum "$T/src/PSEUDO_SHA256" | awk '{print $1}')
printf '! tampered during queue wait\n' >> "$T/src/01_gb_relax.in"
(cd "$T/src" && sha256sum 0*.in manifest.json R0.txt > SHA256SUMS)
rc=$(run 1222 EXPECTED_SUMS_SHA256="$exp_s" EXPECTED_PP_SUMS_SHA256="$exp_p")
chk "12j FI P1-4 음성 대기 중 입력+SHA256SUMS 동시 교체 → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$(J 1222)/STOPPED.txt"'
mkfake; exp_s=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); exp_p=$(sha256sum "$T/src/PSEUDO_SHA256" | awk '{print $1}')
printf 'replaced PP during wait\n' > "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF"
(cd "$T/home/work/pseudo" && sha256sum Li.pbe-s-van_ak.UPF) > "$T/src/PSEUDO_SHA256"
rc=$(run 1223 EXPECTED_SUMS_SHA256="$exp_s" EXPECTED_PP_SUMS_SHA256="$exp_p")
chk "12k FI P1-4 음성 대기 중 PP+PSEUDO_SHA256 동시 교체 (SHA256SUMS 불변) → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$(J 1223)/STOPPED.txt"'
mkfake; rc=$(run 1224 EXPECTED_SUMS_SHA256="")
chk "12l FI P1-4 음성 빈 EXPECTED_SUMS_SHA256 전달 → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$(J 1224)/STOPPED.txt"'
mkfake; rc=$(run 1225 EXPECTED_PP_SUMS_SHA256="")
chk "12l2 FI P1-4 음성 빈 EXPECTED_PP_SUMS_SHA256 전달 → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$(J 1225)/STOPPED.txt"'
mkfake; (cd "$T/src" && sha256sum 0*.in manifest.json R0.txt PSEUDO_SHA256 > SHA256SUMS)
exp_s=$(sha256sum "$T/src/SHA256SUMS" | awk '{print $1}'); exp_p=$(sha256sum "$T/src/PSEUDO_SHA256" | awk '{print $1}')
rc=$(run 1226 EXPECTED_SUMS_SHA256="$exp_s" EXPECTED_PP_SUMS_SHA256="$exp_p")
chk "12m FJ V3b 호환 SHA256SUMS 안 PSEUDO_SHA256 포함 + 핀 일치 → rc=0 · 영수증 발급" '[ "$rc" = 0 ] && [ -s "$(J 1226)/02_open_relax.receipt" ]'
printf 'tampered pp list\n' >> "$T/src/PSEUDO_SHA256"
: > "$T/ran.txt"; rc=$(run 1227 EXPECTED_SUMS_SHA256="$exp_s")
chk "12m2 FJ V3b 호환 SHA256SUMS 안 PSEUDO_SHA256 변조 → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ]'
# 12n–12s FL P1-4 + P1-5: 비탐침 핀 미전달(unset) 차단 · 탐침 호환 · 실행 중 입력 변조 차단 · 영수증 중복 RC 차단
mkfake
rc=$(cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbrlx SLURM_JOB_ID=1228 SRC="$T/src" REPO="$T/repo" PW="$T/bin/pw.x" EXPECTED_PP_SUMS_SHA256="$MK_PP_SHA" bash "$RUNNER" > "$T/log_1228.txt" 2>&1; echo $?)
chk "12n FL P1-4 음성 비탐침 EXPECTED_SUMS_SHA256 미전달(unset) → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$(J 1228)/STOPPED.txt"'
mkfake
rc=$(cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbrlx SLURM_JOB_ID=1229 SRC="$T/src" REPO="$T/repo" PW="$T/bin/pw.x" EXPECTED_SUMS_SHA256="$MK_SUMS_SHA" bash "$RUNNER" > "$T/log_1229.txt" 2>&1; echo $?)
chk "12o FL P1-4 음성 비탐침 EXPECTED_PP_SUMS_SHA256 미전달(unset) → rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$(J 1229)/STOPPED.txt"'
mkfake
rc=$(cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbrlx SLURM_JOB_ID=1230 SRC="$T/src" REPO="$T/repo" PW="$T/bin/pw.x" PROBE=1 PROBE_S=30 PROBE_REST_S=0 MODE_01_gb_relax=probe MODE_02_open_relax=probe bash "$RUNNER" > "$T/log_1230.txt" 2>&1; echo $?)
chk "12p FL P1-4 양성 PROBE=1 은 핀 미전달(unset) 허용 → rc=0" '[ "$rc" = 0 ] && [ -s "$(J 1230)/r0_probe.txt" ]'
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${TAMPER_NEXT:-0}" = 1 ]; then echo "! midrun tamper" >> 02_open_relax.in; fi; if [ "$f" = 01_gb_relax.in ] \&\& [ "${TAMPER_RESEAL:-0}" = 1 ]; then echo "! midrun reseal" >> 02_open_relax.in; sha256sum 0*.in manifest.json R0.txt > SHA256SUMS; fi;|' "$T/bin/pw.x"
rc=$(run 1231 TAMPER_NEXT=1)
chk "12q FL P1-4 음성 실행 중 다음 단계 입력 변조 → 단계 직전 rc=3 차단 · 02 미실행" '[ "$rc" = 3 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax " ] && grep -q "입력/SHA256SUMS sha256 불일치" "$(J 1231)/STOPPED.txt"'
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${TAMPER_RESEAL:-0}" = 1 ]; then echo "! midrun reseal" >> 02_open_relax.in; sha256sum 0*.in manifest.json R0.txt > SHA256SUMS; fi;|' "$T/bin/pw.x"
rc=$(run 1232 TAMPER_RESEAL=1)
chk "12r FL P1-4 음성 실행 중 다음 입력+SHA256SUMS 동시 재봉인 → rc=3 차단 · 02 미실행" '[ "$rc" = 3 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax " ] && grep -q "입력/SHA256SUMS sha256 불일치" "$(J 1232)/STOPPED.txt"'
mkfake; rc=$(run 1233 MODE_02_open_relax=nodone); OLD=$(J 1233); printf 'RC=7\n' >> "$OLD/01_gb_relax.receipt"
KEEP_HOME=1 mkfake; rc=$(run 1234 RUN_DIR="$OLD")
chk "12s FL P1-5 음성 영수증 중복 RC=7 추가 뒤 재개 → rc=4 거부 · pw.x 0회" '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ]'
mkfake; rc=$(run 1235 MODE_02_open_relax=nodone); OLD=$(J 1235); printf 'EXTRA=1\n' >> "$OLD/01_gb_relax.receipt"
KEEP_HOME=1 mkfake; rc=$(run 1236 RUN_DIR="$OLD")
chk "12t FL P1-5 음성 영수증 불필요 7번째 줄(EXTRA=1) 추가 뒤 재개 → rc=4 거부 · pw.x 0회" '[ "$rc" = 4 ] && [ ! -s "$T/ran.txt" ]'
mkfake
printf '#!/bin/bash\n/bin/rm "$@"\nif [ "$1" = -rf ] && [ "$2" = "./tmp_01_gb_relax" ]; then echo "! between-steps tamper" >> 02_open_relax.in; fi\n' > "$T/bin/rm"
chmod +x "$T/bin/rm"
rc=$(run 1237)
chk "12u FL P1-4 음성 단계1 영수증 완료 뒤 단계2 직전 입력 변조 → 단계2 직전 rc=3 차단 · 02 미실행" '[ "$rc" = 3 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax " ] && [ -s "$(J 1237)/01_gb_relax.receipt" ] && grep -q "단계 시작 전 입력/SHA256SUMS" "$(J 1237)/STOPPED.txt"'
# 12v–12y FO P1-3: 작업 전용 불변 pseudo_local 격리 · 실행 중 공용 UPF 교체 차단 · pseudo_local 사후 변조 rc=3/영수증 미발급/오염 표지 · 복원 뒤 재개 차단
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 02_open_relax.in ] \&\& [ "${SWAP_SHARED_PP:-0}" = 1 ]; then printf "drifted shared\n" > "'"$T"'/home/work/pseudo/Li.pbe-s-van_ak.UPF"; fi; if ! cmp -s "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF" "'"$T"'/orig_upf"; then echo "$f" >> "'"$T"'/pp_drift.txt"; fi;|' "$T/bin/pw.x"
cp "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF" "$T/orig_upf"
rm -f "$T/pp_drift.txt"
rc=$(run 1238 SWAP_SHARED_PP=1); R=$(J 1238)
chk "12v FO P1-3 양성 실행 중 공용 UPF 교체해도 pw.x 는 검증된 pseudo_local 만 열람 → 드리프트 0 · rc=0" '[ "$rc" = 0 ] && [ ! -s "$T/pp_drift.txt" ] && [ -s "$R/02_open_relax.receipt" ]'
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${TAMPER_LOCAL_PP:-0}" = 1 ]; then chmod u+w "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; printf "drifted local\n" > "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; fi;|' "$T/bin/pw.x"
rc=$(run 1239 TAMPER_LOCAL_PP=1); OLD=$(J 1239)
chk "12w FO P1-3 음성 단계1 실행 중 pseudo_local 변조 → 영수증 미발급 · rc=3 · 01_gb_relax.tainted 기록 · 02 미실행" '[ "$rc" = 3 ] && [ "$(cat "$T/ran.txt" | tr "\n" " ")" = "01_gb_relax " ] && [ ! -e "$OLD/01_gb_relax.receipt" ] && [ -s "$OLD/01_gb_relax.tainted" ] && grep -q "종료 뒤 pseudo_local" "$OLD/STOPPED.txt"'
chmod u+w "$OLD/pseudo_local/Li.pbe-s-van_ak.UPF" && cp "$T/home/work/pseudo/Li.pbe-s-van_ak.UPF" "$OLD/pseudo_local/Li.pbe-s-van_ak.UPF" && chmod 0444 "$OLD/pseudo_local/Li.pbe-s-van_ak.UPF"
KEEP_HOME=1 mkfake; rc=$(run 1240 RUN_DIR="$OLD")
chk "12x FO P1-3 음성 pseudo_local 원상 복구 뒤 RUN_DIR 재개 → 오염 이력(.tainted) 차단 · rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "01_gb_relax.tainted" "$OLD/resume_refused.log" && grep -q "^RC=3 " "$OLD/done.txt"'
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${TAMPER_SELF_IN:-0}" = 1 ]; then echo "! self drift" >> "$f"; fi;|' "$T/bin/pw.x"
rc=$(run 1241 TAMPER_SELF_IN=1); OLD2=$(J 1241)
chk "12y FO P1-3 음성 단계1 실행 중 자기 입력 변조 → 영수증 미발급 · rc=3 · tainted 기록 · 원상 복구 뒤 재개 차단" '[ "$rc" = 3 ] && [ ! -e "$OLD2/01_gb_relax.receipt" ] && [ -s "$OLD2/01_gb_relax.tainted" ]'
cp "$T/src/01_gb_relax.in" "$OLD2/01_gb_relax.in"
KEEP_HOME=1 mkfake; rc=$(run 1242 RUN_DIR="$OLD2")
chk "12z FO P1-3 음성 자기 입력 원상 복구 뒤 RUN_DIR 재개 → 오염 이력 차단 · rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "01_gb_relax.tainted" "$OLD2/resume_refused.log" && grep -q "^RC=3 " "$OLD2/done.txt"'
# 12aa–12ad FR P1: pseudo_local 폴더 0500 · 파일 0444 · chmod 없는 일시 rename 교체 차단 · 재개 시 쓰기 비트 검출 시 rc=3 + pseudo_local.tainted 기록 및 재개 차단
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 02_open_relax.in ] \&\& [ "${TRY_RENAME_PP:-0}" = 1 ]; then stat -c "%a" "$ESPRESSO_PSEUDO" "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF" > "'"$T"'/pp_modes.txt"; cp "'"$T"'/home/work/pseudo/Li.pbe-s-van_ak.UPF" "'"$T"'/pp_alt" \&\& printf "alt\n" >> "'"$T"'/pp_alt"; if mv "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF" "'"$T"'/pp_saved" 2>/dev/null; then mv "'"$T"'/pp_alt" "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; touch "'"$T"'/rename_succeeded"; mv -f "'"$T"'/pp_saved" "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; fi; fi;|' "$T/bin/pw.x"
rm -f "$T/rename_succeeded" "$T/pp_modes.txt"
rc=$(run 1243 TRY_RENAME_PP=1); R=$(J 1243)
chk "12aa FR P1 양성 pseudo_local 디렉터리 0500 · 파일 0444 · chmod 없는 일시 rename 교체 차단" '[ "$rc" = 0 ] && [ ! -e "$T/rename_succeeded" ] && [ "$(xargs < "$T/pp_modes.txt")" = "500 444" ] && [ ! -w "$R/pseudo_local" ]'
mkfake; rc=$(run 1244 MODE_02_open_relax=nodone); OLD3=$(J 1244)
chmod 0700 "$OLD3/pseudo_local"
KEEP_HOME=1 mkfake; rc=$(run 1245 RUN_DIR="$OLD3")
chk "12ab FR P1 음성 재개 시 pseudo_local 디렉터리 쓰기비트(0700) 검출 → rc=3 · pw.x 0회 · pseudo_local.tainted 기록" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && [ -s "$OLD3/pseudo_local.tainted" ] && grep -q "권한/무결성 불일치" "$OLD3/resume_refused.log" && grep -q "^STOP 02_open_relax rc=4" "$OLD3/STOPPED.txt" && grep -q "^RC=4 " "$OLD3/done.txt"'
chmod 0500 "$OLD3/pseudo_local"
KEEP_HOME=1 mkfake; rc=$(run 1246 RUN_DIR="$OLD3")
chk "12ac FR P1 음성 pseudo_local 0500 복구 뒤 재개 → pseudo_local.tainted 이력 차단 · rc=3 · pw.x 0회" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && grep -q "pseudo_local.tainted" "$OLD3/resume_refused.log" && grep -q "^STOP 02_open_relax rc=4" "$OLD3/STOPPED.txt" && grep -q "^RC=4 " "$OLD3/done.txt"'
mkfake; rc=$(run 1247 MODE_02_open_relax=nodone); OLD4=$(J 1247)
chmod 0644 "$OLD4/pseudo_local/Li.pbe-s-van_ak.UPF"
KEEP_HOME=1 mkfake; rc=$(run 1248 RUN_DIR="$OLD4")
chk "12ad FR P1 음성 재개 시 pseudo_local UPF 파일 쓰기비트(0644) 검출 → rc=3 · pw.x 0회 · pseudo_local.tainted 기록" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && [ -s "$OLD4/pseudo_local.tainted" ]'
mkfake; rc=$(run 1249 MODE_02_open_relax=nodone); OLD5=$(J 1249)
chmod 0520 "$OLD5/pseudo_local"
KEEP_HOME=1 mkfake; rc=$(run 1250 RUN_DIR="$OLD5")
chk "12ae FR P1 음성 재개 시 pseudo_local 그룹 쓰기비트(0520 · ! -w 통과) stat 8진 검사 차단 → rc=3 · pseudo_local.tainted" '[ "$rc" = 3 ] && [ ! -s "$T/ran.txt" ] && [ -s "$OLD5/pseudo_local.tainted" ]'
# 12af–12ah FU P1-2: pw.x rc≠0(rc=7) 실패 시에도 입력·PP 사후 검증 수행 (변조 시 rc=3 + .tainted · 미변조 시 .postcheck 기록 및 파이썬 검증 통과)
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${DRIFT_RC7_PP:-0}" = 1 ]; then chmod u+w "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; printf "drifted rc7\n" > "$ESPRESSO_PSEUDO/Li.pbe-s-van_ak.UPF"; exit 7; fi; if [ "$f" = 01_gb_relax.in ] \&\& [ "${DRIFT_RC7_IN:-0}" = 1 ]; then echo "! drifted in rc7" >> "$f"; exit 7; fi;|' "$T/bin/pw.x"
rc=$(run 1251 DRIFT_RC7_PP=1); R=$(J 1251)
chk "12af FU P1-2 음성 pw.x rc=7 + pseudo_local 변조 → 사후검사 선행 rc=3 · 01_gb_relax.tainted 기록 · .receipt/.postcheck 미발급" '[ "$rc" = 3 ] && [ -s "$R/01_gb_relax.tainted" ] && [ ! -e "$R/01_gb_relax.receipt" ] && [ ! -e "$R/01_gb_relax.postcheck" ]'
mkfake
sed -i 's|^f=\$4;|f=$4; if [ "$f" = 01_gb_relax.in ] \&\& [ "${DRIFT_RC7_IN:-0}" = 1 ]; then echo "! drifted in rc7" >> "$f"; exit 7; fi;|' "$T/bin/pw.x"
rc=$(run 1252 DRIFT_RC7_IN=1); R=$(J 1252)
chk "12ag FU P1-2 음성 pw.x rc=7 + 입력 변조 → 사후검사 선행 rc=3 · 01_gb_relax.tainted 기록 · .postcheck 미발급" '[ "$rc" = 3 ] && [ -s "$R/01_gb_relax.tainted" ] && [ ! -e "$R/01_gb_relax.postcheck" ]'
mkfake; rc=$(run 1253 FAKE_RC_01_gb_relax=7); R=$(J 1253)
_pc_ok=$(python3 - "$HERE" "$R" <<'PY'
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
d = sys.argv[2]
h, fn = open(os.path.join(d, "PSEUDO_SHA256")).read().strip().split()
g.PSEUDO_SHA256 = {fn: h}
ok_p, why_p = g._verify_step_postcheck(d, "01_gb_relax", os.path.join(d, "01_gb_relax.in"), os.path.join(d, "01_gb_relax.out"), done_rc=7)
print(ok_p, why_p)
PY
)
chk "12ah FU P1-2 양성 pw.x rc=7 무오염 실패 → 01_gb_relax.postcheck 발급(7키 · RC=7 · POSTCHECK=ok) · .receipt/.tainted 없음 · 파이썬 _verify_step_postcheck 통과" '[ "$rc" = 7 ] && [ ! -e "$R/01_gb_relax.receipt" ] && [ ! -e "$R/01_gb_relax.tainted" ] && [ -s "$R/01_gb_relax.postcheck" ] && [ "$_pc_ok" = "True None" ]'
# 12ai GA P2-1: RC=7 실패 부모를 CPU=1 설정으로 재개 → rc=2 거부 · pw.x 0회 · 기존 done.txt(RC=7) 및 STOPPED.txt(STOP 01_gb_relax rc=7) 무손상 보존
KEEP_HOME=1 mkfake; rc=$(run 1254 RUN_DIR="$R" SLURM_CPUS_PER_TASK=1)
chk "12ai GA P2-1 음성 RC=7 부모 CPU=1 조기 재개 거부 → rc=2 · pw.x 0회 · 기존 done(RC=7)·STOP(01_gb_relax rc=7) 보존 · resume_refused.log 기록" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && grep -q "^RC=7 " "$R/done.txt" && grep -q "^STOP 01_gb_relax rc=7" "$R/STOPPED.txt" && grep -q "CPU 1 개" "$R/resume_refused.log"'
# 12aj GD P2: RC=7 미완료 출력 부모를 백업 mv 실패 상태로 재개 → rc=2 · pw.x 0회 · 기존 done(RC=7)·STOP(01_gb_relax rc=7) 바이트 동일 보존
mkfake; rc=$(run 1255 MODE_01_gb_relax=nodone FAKE_RC_01_gb_relax=7); R7=$(J 1255)
cp "$R7/done.txt" "$T/r7_done.orig"; cp "$R7/STOPPED.txt" "$T/r7_stop.orig"; cp "$R7/01_gb_relax.out" "$T/r7_out.orig"
KEEP_HOME=1 mkfake
printf '#!/bin/bash\ncase "$*" in *01_gb_relax.out.incomplete_*) exit 1;; esac\nexec /bin/mv "$@"\n' > "$T/bin/mv"; chmod +x "$T/bin/mv"
rc=$(run 1256 RUN_DIR="$R7"); rm -f "$T/bin/mv"
chk "12aj GD P2 음성 RC=7 미완료 출력 백업 mv 실패 재개 거부 → rc=2 · pw.x 0회 · done/STOP/원본 바이트 동일 보존 · resume_refused.log 기록" '[ "$rc" = 2 ] && [ ! -s "$T/ran.txt" ] && cmp -s "$R7/done.txt" "$T/r7_done.orig" && cmp -s "$R7/STOPPED.txt" "$T/r7_stop.orig" && cmp -s "$R7/01_gb_relax.out" "$T/r7_out.orig" && grep -q "백업 이동 실패" "$R7/resume_refused.log"'
# ⑩ 저장소 파일에 주소 · 계정 · 홈 경로가 없다
chk 10 '! grep -nE "/home/|/root/|/data/|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[A-Za-z0-9_.-]+@[A-Za-z0-9-]+\." "$RUNNER"'   # 이 시험 파일은 가짜 홈 ($T/home) 을 쓰니 러너만
for p in $(pgrep -f "$T/bin/pw.x"); do kill -9 "$p" 2>/dev/null; done   # 남은 가짜 pw.x (이 시험 폴더 경로로만 잡는다 · 변이 시험이 남길 수 있다)
chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; echo "시험 $ok/$((ok+bad))"; [ $bad = 0 ]
