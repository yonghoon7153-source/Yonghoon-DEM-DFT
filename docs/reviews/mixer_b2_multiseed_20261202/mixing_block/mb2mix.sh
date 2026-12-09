# mb2mix.sh — mixer_b2_mixing.py 를 원 B2 러너와 같은 conda 환경 (기본 myenv · numpy · scipy) 에서 부른다
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh check | status | show | selfcheck
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh start --decided   = 1저자 12-09 결정 (exempt · paired · na · rlc1 · observer) · GO 뒤에만
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh start --e0-seed <refuse|exempt> --seed-summary <values|paired|paired-t> --b2s3c <ga|na> --resumed-log <none|rlc1> --count-rule <observer|registered3>
#   다른 conda 환경 = MB2MIX_ENV=<이름> · conda 없이 파이썬 직접 = MB2MIX_PY=<python 경로>
#   ⚠ 잡을 내는 명령 = start 하나뿐 (Slurm 잡 하나 · cpu-60 · 6 코어) · 화면에 값이 나오지 않는다 · 잡을 취소하지 않는다
set -eo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"
if [ -n "${MB2MIX_PY:-}" ]; then
  exec "$MB2MIX_PY" -I -B "$here/mixer_b2_mixing.py" "$@"
fi
source "$HOME/.bashrc" >/dev/null 2>&1 || true
conda activate "${MB2MIX_ENV:-myenv}" || { echo "⛔ conda activate ${MB2MIX_ENV:-myenv} 실패 — numpy · scipy 가 있는 환경 (MB2MIX_ENV 또는 MB2MIX_PY)"; exit 3; }
set -u
exec python3 -I -B "$here/mixer_b2_mixing.py" "$@"
