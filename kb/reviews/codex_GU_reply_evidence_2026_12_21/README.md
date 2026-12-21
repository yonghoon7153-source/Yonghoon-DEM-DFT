# GU 독립 검증 자료

- 판정과 최소 수정은 GU_reply.md, 실행 기록과 한계는 tests.txt에 있습니다.
- 대상은 `claude/evac-2026-12-16`의 `7c8400ae7d60f567c253399768d675a93a0845f0`입니다. `J/source_identity.json`에는 확인한 파일별 Git blob ID와 SHA-256이 있습니다. 이전 GT 양쪽의 증거 파일은 배포 하네스에 필요한 회귀 표본으로만 사용했습니다. 이번 GU에 대한 다른 검토자의 답은 열람하지 않았습니다.
- `J/blocks.json`은 문서의 bash 블록 11개에 대한 해시, `J/versions.json`은 신규·구판 핀과 임시 사본 재생성 결과입니다. 원본 저장소와 계산 출력은 포함하지 않았습니다.

## ZIP만으로 결과 대조

압축을 풀고 다음 명령을 실행하세요. 첫 줄은 패키지 무결성, 둘째 줄은 저장된 JSON 안에서 양성·음성 대조군과 문서의 주요 결론이 맞는지 확인합니다. 두 번째는 표준 라이브러리만 사용합니다. 실제 시험 재실행과는 구분됩니다.

~~~bash
sha256sum -c SHA256SUMS
python3 -IB J/audit.py
~~~

## 분리된 사본에서 독립 시험 재현

Linux, Bash, Git, GNU coreutils, util-linux, Python 3.12, markdown-it-py 3.0.0, 저장소 자가시험에 필요한 NumPy와 ASE 등을 사용했습니다. SRC와 GS에는 원본을 건드리지 않는 임시 사본을 지정합니다. 물리 계산과 클러스터 도구는 사용하지 않습니다. 작업 중인 디렉터리와 실데이터 폴더를 실험 대상으로 주지 마세요.

- SRC는 위 GU 커밋입니다. 과거 GT 증거 폴더 두 곳이 필요합니다.
- GS는 `4a09b2d70f9667a23e5d5ff4ae57604d3714286f` 사본입니다. 실제 V1 제출 당시와 같은 §2 지문을 확인하고 구판 문서만 모의 선행 커밋에 넣습니다.
- `T/judge.py`는 배포본 자가시험의 합성 자료를 이용합니다. 모의 봉인 해시와 대응하는 임시 카드 쌍, 시험용 무효 봉인, 로컬 Git 원격을 사용합니다. 실제 카드의 등록 값이 일치하는지의 현장 검사는 포함하지 않습니다.
- `J/endtoend.py`는 A와 T의 모의 환경을 이용해 검사기와 목록을 거쳐 로컬 모의 원격에 도달한 줄을 확인합니다. `J/remote.py`는 로컬 전송 직전의 원격 이동을 재현합니다. 이름이 `_cas`로 끝나는 시험에서만 메모리 사본에 기대 원격 커밋을 명시합니다.
- `F/format_check.py`는 두 문서의 검사기와 보기 명령을 실제로 실행합니다. CR 표시의 덮어쓰기는 단순 모형입니다. `J/listing.py`는 원래 공통 규칙의 일치 여부와 보조 규칙의 추가 행 수를 셉니다.

~~~bash
set -eu
: "${SRC:?GU copy}" "${GS:?old copy}"
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_TERMINAL_PROMPT=0 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p rerun/A rerun/T rerun/F rerun/J
for f in A/gu_stage T/history F/format_check J/generator J/blocks J/listing J/remote
do
  python3 -IB "$f.py" "$SRC" > "rerun/$f.json"
done
for f in T/judge J/versions J/endtoend
do
  python3 -IB "$f.py" "$SRC" "$GS" > "rerun/$f.json"
done
python3 -IB J/audit.py rerun
~~~

## 배포 하네스

과거 블록을 찾는 시험에는 Git 이력이 필요합니다. 이번에는 별도 사본에 이전 문서와 현재 문서를 순서대로 넣고 하네스가 요구하는 과거 Git 객체 및 구판 파일을 로컬에서 제공했습니다. 원래 이력이 있는 검증용 사본이라면 아래처럼 직접 실행할 수 있습니다. 하네스의 기존 빌드 버전 확인은 예전 폴더의 QE 헤더를 확인합니다. 실제 과학 결과를 판독하거나 보고하지 않습니다.

~~~bash
cd "$SRC"
w=tools/wad
bash "$w/test_stage2_fetch_block_v2.sh"
bash "$w/test_gbrlx111_preserve_block.sh"
bash "$w/test_stage2_submit_blocks_v2.sh"
bash "$w/test_gbrlx010_rerun_e2e.sh"
unshare -Urpf --mount-proc setpriv --bounding-set=-dac_override,-dac_read_search,-fowner -- bash "$w/test_theta_v1_kgy_block.sh"
PRECHECK_NS=1 unshare -Urpf --mount-proc setpriv --bounding-set=-dac_override,-dac_read_search,-fowner -- bash "$w/test_theta_v1_kgy_precheck.sh"
python3 "$w/theta_v1_kgy_pins.py" --selftest
python3 "$w/theta_v1_kgy_pins.py" --check
~~~

셸 로그는 환경·경로와 무관한 종료 상태와 최종 요약만 남겼습니다. 합성 재현은 독립 스크립트와 JSON으로 보존했습니다. SHA256SUMS는 자신을 제외한 모든 파일을 포함합니다.
