#!/bin/bash
# stage0_labpc_block.sh — 수영 3D Wave 1E 단계 0 · 연구실 PC (WSL · CPU · GPU 0) · npz ①–④ · 개발 자료 · 판정 아님
#   등록    docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md (결과 0 건)
#   쓰는 법 (리포 맨 위 폴더에서):
#     bash docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_labpc_block.sh <npz 폴더> [<출력 폴더>]
#   npz 폴더  = ①–④ npz 가 있는 폴더 (깊이 6 까지 이름 + sha256 으로 찾는다 · 다른 파일은 열지 않는다)
#   출력 폴더 = 기본 ~/w1e_stage0_labpc (끊기면 같은 명령으로 다시 — 끝난 차례는 sha256 결속을 확인하고 건너뛴다)
#   핀      = 아래 sha256 (도구 · 생산자 둘) — 다르면 아무것도 돌리지 않는다
#   화면    = 완료 줄 · 끝 줄 (rc · 파일 이름 · sha256) 만 — 값은 찍지 않는다
#   돌려줄 것 = 출력 폴더의 stage0_labpc_receipt.json 하나
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
NPZ_DIR=${1:-}
OUT_DIR=${2:-$HOME/w1e_stage0_labpc}
PY=${STAGE0_PYTHON:-python3}
EXTRA=
stop(){ echo "STAGE0 STOP rc=2 code=$1"; exit 2; }
if [ -n "$NPZ_DIR" ] && [ -d "$NPZ_DIR" ]; then :; else stop bad_args; fi
cd "$REPO" || stop no_repo
want(){ [ "$(sha256sum < "$1" 2> /dev/null | cut -c1-64)" = "$2" ]; }
want scripts/suyoung_3d_wave1e_stage0.py 9fecfb2efcfcd1b4d91f362e285b402861cd53c56fd5b57397d58435da930924 || stop tool_sha256_mismatch
want scripts/suyoung_3d_am_benchmark.py 3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107 || stop producer_sha256_mismatch
want scripts/suyoung_3d_stage4_dev.py 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22 || stop producer_sha256_mismatch
command -v "$PY" > /dev/null 2>&1 || stop no_python
"$PY" -c 'import numpy' > /dev/null 2>&1 || stop no_numpy
# shellcheck disable=SC2086
exec "$PY" -B scripts/suyoung_3d_wave1e_stage0.py RUN --site labpc --npz-search "$NPZ_DIR" --out-dir "$OUT_DIR" $EXTRA
