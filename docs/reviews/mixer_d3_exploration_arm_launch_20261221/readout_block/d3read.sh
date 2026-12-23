# d3read.sh — d3read.py 를 앞 판독 블록들과 같은 conda 환경 (기본 myenv · numpy · scipy) 에서 부른다
#   bash ~/mixer_d3_r1b3_readout_20261223/d3read.sh check | start | status | show
#   다른 conda 환경 = D3READ_ENV=<이름> · conda 없이 파이썬 직접 = D3READ_PY=<python 경로>
#   잡을 내는 명령은 start 하나뿐이다 (Slurm 잡 하나 · cpu-60 · 2 코어) · 화면에 값이 나오지 않는다 · 잡을 취소하지 않는다
set -eo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
if [ -n "${D3READ_PY:-}" ]; then
  exec "$D3READ_PY" -I -B -X utf8 "$here/d3read.py" "$@"
fi
source "$HOME/.bashrc" >/dev/null 2>&1 || true
conda activate "${D3READ_ENV:-myenv}" || { echo "⛔ conda activate ${D3READ_ENV:-myenv} 실패 — numpy · scipy 가 있는 환경을 D3READ_ENV 또는 D3READ_PY 로 준다"; exit 3; }
set -u
exec python3 -I -B -X utf8 "$here/d3read.py" "$@"
