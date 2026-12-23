#!/usr/bin/env bash
# start_zn_kgy.sh — Zn 배터리 ORCA (분자 계산 · CPU) 를 kgy 에서.
#   그냥 부르면 = 점검만 (검사용 · ≈ 2 분 · 저절로 끝난다): 저장소 사본을 만들고, 물 넷과 I2 를 이 기계에서 돌려 hit2 의 에너지와 맞댄다. 계산을 옮기지 않는다.
#   RUN=1 = hit2 에서 세운 첫 점검 (0 · 1 단계) 을 여기서 이어 돌린다. hit2 가 돌고 있을 때는 쓰지 않는다 (같은 잡을 두 기계가 돈다 — 이 스크립트는 hit2 를 못 본다).
#   붙이는 줄 = kb/projects/zn_step0_kgy_block_2026_12_23.md (그 줄이 이 파일의 지문을 확인하고 부른다).
#   RUN=1 때 바꿀 수 있는 것 (환경 변수 · start_zn_hit2.sh 가 받는다): NUMHESS=none|smd · RETRY=0|1
# 저장소 사본: ~/lldvar (파일 내용까지 다 있는 사본) 에서 만든다. '파일 내용을 빼고 받은 사본' 은 안 쓴다 — 이 기계의 옛 git (2.25) 은 거기서 read-tree 를 하면
#   저장소 파일을 하나씩 받다가 'Too many open files' 로 멈춘다 (2026-12-23 실제로 그랬다).
# 순서: ① 이미 도나 · ORCA → ② 저장소 사본 · 지문 → ③ 점검 (또는 RUN=1: hit2 결과로 계산 폴더 만들기 → start_zn_hit2.sh).
# 점검은 남는 코어가 둘만 있어도 돈다 (작은 분자라 넷까지만 쓴다). RUN=1 은 러너의 원래 문턱 (넷) 그대로다.
# ⛔ 못 하는 것: GPU 는 안 본다 · 큰 분자의 속도 · 메모리는 모른다 (물 하나와 I2 만 돌린다) · 돌다가 꺼진 잡의 중간 자리에서 잇지 않는다 · 다른 프로그램을 끄지 않는다 · 결과를 저장소로 보내지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1
B=claude/friendly-meitner-lldvar; M=$HOME/lldvar; W=$HOME/work/zn_day1_repo; R=$HOME/work/runs/zn_binder_cluster_2026_12_23; O=$HOME/apps/orca-6.1.1; P=$HOME/apps/openmpi-4.1.6
SET=db/inputs/zn_binder_cluster_2026_12_23; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json
SRC=db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905; WANT=be56e235d838bc1aad5be721166527501db57e0238d30a71ba759eb930b5c59c
START=d926ba0a04b50beb4a6c6d418e03abb5915b54ea2e4bdac25b5ba35226e6cacc; SEED=27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea
JOBS=h2o_r2_gas,h2o_r2_smd,h2o_b3g_smd,h2o_r2_cpcm,i2_r2_smd18

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 붙여 주세요' 를 찍는다
busy() {   # 지금 CPU 를 쓰는 것 (1 초 재 본다) — 이름 · 코어 수 · 이 계정 것인지만
  python3 - <<'PY'
import os, time


def snap():
    d = {}
    for p in filter(str.isdigit, os.listdir("/proc")):
        try:
            a, b = open(f"/proc/{p}/stat", errors="replace").read().rsplit(")", 1); f = b.split()
            d[p] = (int(f[11]) + int(f[12]), a.split("(", 1)[1], os.stat(f"/proc/{p}").st_uid)
        except (OSError, ValueError):
            pass
    return d


a = snap(); time.sleep(1); b = snap(); hz = os.sysconf("SC_CLK_TCK")
r = sorted((((v[0] - a[p][0]) / hz, v[1], v[2] == os.getuid(), p) for p, v in b.items() if p in a), reverse=True)
print("   지금 CPU 를 쓰는 것: " + (" · ".join(f"{n} {c:.1f} 코어 ({'이 계정' if me else '다른 계정'} · PID {p})" for c, n, me, p in r[:6] if c >= 0.2) or "거의 없음"))
PY
}
blobless() { git -C "$1" config --get-regexp '^(remote\..*\.(promisor|partialclonefilter)|extensions\.partialclone)$' > /dev/null; }      # 파일 내용을 빼고 받은 사본인가

if [ "${RUN:-0}" = 1 ]; then echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — kgy 에서 이어 돌린다 · 다른 프로그램은 건드리지 않는다"
else echo "검사용 (CPU ORCA · 물 넷과 I2 · ≈ 2 분 뒤 저절로 끝난다 · GPU 를 안 쓴다) — kgy · 계산을 옮기지 않는다 · 다른 프로그램은 건드리지 않는다"; fi
tmux has-session -t "=zn_day1" 2>/dev/null && stop "tmux zn_day1 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"
[ -x "$O/orca" ] || stop "ORCA 가 없다 (~/apps/orca-6.1.1)"

echo "== ① 저장소 사본 — $(git --version)"
blobless "$M" && stop "~/lldvar 가 파일 내용을 빼고 받은 사본이다 — 이 줄을 쓸 수 없다"
if [ -e "$W" ] && blobless "$W"; then
  A=$W.blobless_$(date +%m%d_%H%M%S); mv "$W" "$A" || stop "앞서 만들다 만 사본을 못 옮겼다"
  echo "   앞서 만들다 만 사본을 옆으로 옮겼다 — ~${A#"$HOME"} (지워도 된다)"
fi
if [ ! -e "$W" ]; then
  git clone -q --no-checkout "$M" "$W" || stop "저장소 사본을 못 만들었다"
  echo "   ~/lldvar 에서 새로 만들었다 (이 기계 안에서 이어 붙인다 · 큰 파일을 다시 받지 않는다)"
fi
git -C "$W" remote set-url origin "$(git -C "$M" remote get-url origin)" && git -C "$W" fetch -q origin "$B" || stop "저장소의 새 판을 못 받았다"
git -C "$W" update-ref --no-deref HEAD FETCH_HEAD && git -C "$W" read-tree HEAD && git -C "$W" checkout -q HEAD -- tools/zn tools/sdcp/orca_mpi_env.sh "$SET" "$CARD" db/governance/decisions.json "$SRC" || stop "저장소에서 도구나 hit2 결과를 못 풀었다"
echo "   판: $(git -C "$W" log --oneline -1 | cut -c1-90)"
printf '%s\n' "$SEED  $W/tools/zn/zn_seed.py" "$START  $W/tools/zn/start_zn_hit2.sh" | sha256sum -c --quiet - || stop "도구가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"

if [ "${RUN:-0}" = 1 ]; then
  if [ -e "$R" ]; then
    echo "== 계산 폴더가 이미 있다 — 그대로 이어 간다 (~${R#"$HOME"})"
  else
    echo "== hit2 결과로 계산 폴더 만들기 — ~${R#"$HOME"}"
    mkdir -p "$(dirname "$R")" && python3 "$W/tools/zn/zn_seed.py" --src "$W/$SRC" --work "$R" --want "$WANT" || stop "hit2 결과를 못 가져왔다 — 시작하지 않았다"
  fi
  echo "== 여기부터는 hit2 와 같은 시작 스크립트다 (화면에 hit2 라고 나와도 도는 곳은 이 기계다)"
  cp "$W/tools/zn/start_zn_hit2.sh" "$W/.git/start_zn_hit2.sh" && exec bash "$W/.git/start_zn_hit2.sh"
fi

echo "== ② 지문 · 비준 — hit2 와 같은 도구 · 같은 입력인가"
sed -n 's/^  "\([0-9a-f]\{64\}  [^"]*\)" \\$/\1/p' "$W/tools/zn/start_zn_hit2.sh" | sed "s|\$SET|$SET|" > "$W/.git/zn_pins"          # 지문 목록은 한 곳 (start_zn_hit2.sh) 에만 있다
[ "$(wc -l < "$W/.git/zn_pins")" = 5 ] && ( cd "$W" && sha256sum -c --quiet .git/zn_pins && python3 tools/zn/zn_orca.py check --approved ) || stop "지문이나 비준이 안 맞는다 — 시작하지 않았다"
C=$HOME/work/runs/zn_kgy_check_$(date +%m%d_%H%M%S)
echo "== ③ 물 넷 · I2 를 여기서 돌린다 — ~${C#"$HOME"}"
echo "   (마지막 i2_r2_smd18 은 ⛔ 로 나와도 된다 — hit2 에서도 그랬다. 계산은 끝났고 우리 읽기 도구가 열화학 절을 못 읽는 것이다. 그 밑의 NUMHESS 안내는 따르지 않는다)"
busy
mkdir -p "$(dirname "$C")" && ( cd "$W" && LD_LIBRARY_PATH=$P/lib python3 tools/zn/zn_orca.py run --work "$C" --orca "$O/orca" --stages probe --min_np 2 ) || stop "ORCA 점검이 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"
echo "== ④ hit2 의 에너지와 맞대기"
python3 "$W/tools/zn/zn_seed.py" --src "$W/$SRC" --same "$C" --jobs "$JOBS" --want "$WANT" || stop "hit2 와 다르다 — 이 기계의 ORCA 를 아직 쓰지 않는다"
[ "$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["mpi"]["mpirun"])' "$C/h2o_r2_gas/receipt.json")" = "$P/bin/mpirun" ] || stop "ORCA 가 다른 MPI 로 돌았다"
echo "✅ kgy 점검 통과 — ORCA 6.1.1 · OpenMPI 4.1.6 이 hit2 와 같은 에너지를 낸다. 계산은 옮기지 않았다 (점검 폴더 ~${C#"$HOME"} 는 지워도 된다)"
