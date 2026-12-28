#!/usr/bin/env bash
# rehearse.sh <새 임시 폴더> [시험 이름 …] — 덧댐과 틀을 임시 폴더에 앉혀 놓고 가짜 kgy 에서 줄 시험을 돌린다. 저장소는 바꾸지 않는다.
#   GITBIN · S2_TOY 는 그대로 시험에 넘어간다 (tools/doping/test_li2s_stage2_kgy.py 의 머리글).
set -eo pipefail
[ -n "${1:-}" ] || { sed -n '2,3p' "$0"; exit 2; }
D=$1; shift; H=$(cd "$(dirname "$0")" && pwd); R=$(cd "$H/../../.." && pwd); T=db/properties/li2s_cathode_doping_stage2_targets_rehearsal.json
[ ! -e "$D" ] || { echo "⛔ 이미 있다: $D"; exit 2; }
mkdir -p "$D"; D=$(cd "$D" && pwd); cd "$R"
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08       # 구동기가 읽는 기록 (0 단계 · 옛 셀 수렴 · 띠틈) 까지 통째로 베낀다 — 어림 30 MB
cp -a --parents tools/doping tools/sei tools/cascade tools/lib "$IN" db/inputs/li2s_neb_cellconv_2026_10_09 db/raw/li2s_cathode_doping_stage0_2026_12_* db/properties/*li2s* db/governance/decisions.json "$D"
( cd "$D" && patch -s -p1 < "$H/runner_watch.patch" )
mkdir -p "$D/kb/projects"; echo '{}' > "$D/$T"
python3 -B "$H/install.py" "$D" "$T" "$(printf '0%.0s' {1..64})" 2000-01-01
exec python3 -B "$D/tools/doping/test_li2s_stage2_kgy.py" "$@"
