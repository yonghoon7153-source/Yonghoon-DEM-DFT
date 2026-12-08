# mb2r.sh — mixer_b2_resume.py 를 원 B2 러너와 같은 conda 환경 (worker.sh 와 같은 꼴 · 기본 myenv) 에서 부른다
#   bash ~/mixer_b2_resume_20261208/mb2r.sh find | prepare | smoke | start | watch | status | collect
#   smoke --retry <팔>  ·  start --no-monitor  ·  --min-per-frame <분>  ·  --search-root <폴더>  ·  find --hash-archives
#   다른 환경 이름 = MB2R_ENV=<이름> bash ~/mixer_b2_resume_20261208/mb2r.sh find
#   ⚠ 잡을 내는 명령 = smoke · start 둘뿐 (find · prepare · watch · status · collect 는 잡을 내지 않는다)
#   ⚠ 이 도구는 잡을 취소하지 않는다 · b2_report.tar.gz 를 열지 않는다 · 혼합도 수치를 계산하지 않는다
set -eo pipefail
umask 077
source "$HOME/.bashrc" >/dev/null 2>&1 || true
conda activate "${MB2R_ENV:-myenv}" || { echo "⛔ conda activate ${MB2R_ENV:-myenv} 실패 — 원 B2 러너 (worker.sh) 와 같은 환경이 필요하다"; exit 3; }
set -u
exec python3 -I -B "$(cd "$(dirname "$0")" && pwd)/mixer_b2_resume.py" "$@"
