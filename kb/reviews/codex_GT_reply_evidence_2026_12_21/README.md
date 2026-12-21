# GT 오프라인 재현 안내

`GT_reply.md`는 독립 회신, `tests.txt`는 실행 결과와 한계, `target_pins.json`은 검증한 기준 파일 43개, `blocks.json`은 문서 속 셸 블록 9개의 SHA-256입니다. `SHA256SUMS`는 자신을 제외한 모든 파일을 포함합니다. 스크립트와 결과만 포함합니다. 원본 사본과 계산 산출물은 포함하지 않습니다.

## 환경

Linux Bash, Git, GNU coreutils, util-linux, Python 3.12, markdown-it-py 3.0.0, NumPy와 ASE 등이 설치된 검토 환경을 사용했습니다. 셸에서 부르는 시스템 Python에도 프로젝트의 시험 의존성이 필요합니다. 각 파일 이름은 압축 안 상대 경로입니다. 테스트는 원본에서 분리한 LF 작업 사본과 임시 디렉터리에 한정합니다.

- SRC에 `bd8e7d0cf840b9af208e0c900e0e8665427df2bf` 사본을 지정합니다.
- GS에 `4a09b2d70f9667a23e5d5ff4ae57604d3714286f` 사본을 지정합니다. 판본 비교 및 과거 §2 경로에서 사용합니다.
- 도구, 시험, 문서, 카드, 원장과 고정 입력을 사용합니다. 1단계 비교 폴더에서는 입력 19개만 읽고 시험용 출력은 별도로 만듭니다. 실제 V1, 2단계 산출물은 필요하지 않습니다.
- 시험 폴더는 권한 비트와 심볼릭 링크를 지원해야 합니다. PID 격리를 지원하고 DAC 우회 권한 없는 Linux가 적합합니다. Git 전송은 가상 원격이나 파일 시스템의 로컬 원격으로 제한합니다.

## 독립 시험 재현

~~~bash
set -eu
: "${SRC:?set GT source copy}" "${GS:?set previous source copy}"
sha256sum -c SHA256SUMS
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_TERMINAL_PROMPT=0 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p rerun/A rerun/B rerun/C rerun/J
python3 -IB blocks_check.py "$SRC" >rerun/blocks.json
for f in A/gt_stage2 A/gt_units B/history B/void_gen C/focus C/gt_cases J/format_lists J/proof J/pins_preflight
do
  python3 -IB "$f.py" "$SRC" >"rerun/$f.json"
done
cp C/gt_mock.py C/gt_projection.py rerun/C/
python3 -IB rerun/C/gt_projection.py "$SRC" >rerun/C/gt_projection.json
python3 -IB J/versions.py "$SRC" "$GS" >rerun/J/versions.json
python3 -IB J/judge.py "$SRC" "$GS" >rerun/J/judge.json
python3 -IB J/audit_summary.py rerun
~~~

압축에 든 결과만 재검산하려면 `python3 -IB J/audit_summary.py`를 실행하세요. 추가 의존성 없이 표준 라이브러리로 검사합니다.

- A/gt_stage2는 45건 모두 로컬 Git으로 실행했으며, 푸시된 자료는 재복제해 확인합니다. A/gt_units는 검사기만 따로 실행합니다.
- B/history는 사전 점검 표시와 §2·§4의 이력 부분을 분리해 시험합니다. checkmark는 사전 점검의 출력 문구입니다. 종료 코드만으로 판단하지 않습니다. B/void_gen은 임시 카드·결정문·러너 사본을 사용합니다.
- C/gt_mock는 C와 J의 공통 시험 모듈입니다. θ의 Git fetch·push는 모의 명령이며, 무효 봉인의 실물 대신 합성 바이트와 해당 해시를 사용합니다. mock_push와 extra_in_blob를 함께 확인하세요. C/gt_cases는 48개 중 27개를 전체 회수 경로로 시험합니다. 나머지는 검사 함수 시험입니다. C/gt_projection은 저장된 예시의 정적 텍스트를 재검사하는 실험입니다. 실제 브라우저로 페이지를 열지 않았습니다.
- J/proof는 기본 5건과 검토용 수정 5건을 비교합니다. fix_로 시작하는 행은 메모리에서 목록 일치 검사를 추가했습니다. 이외의 로직은 같습니다. 로컬 원격을 다시 복제해 배포 판독기 함수를 호출했습니다.
- J/judge는 과거 §2와 현재 §4·§5를 각각 담은 로컬 선행·후속 커밋을 만들고, 배포 자가시험의 합성 자료를 복사한 실제 판독 코드에 전달합니다. matching_card는 합성 봉인에 맞게 임시 카드의 해시를 설정한 대조군입니다. same_id_wrong_sha는 현행 카드의 실물 해시를 그대로 둡니다. registered_elsewhere에서는 카드의 원래 기록을 유지하면서 관련 없는 필드에 시험 해시를 추가합니다. judge_reached는 판독기에 도달했다는 의미입니다. rc=0과 과학적 통과 여부는 따로 기록했습니다. 단 한 건도 실물 판정이 아닙니다.
- J/versions의 생성기 재작성은 별도 임시 사본에서만 수행합니다. 생성기 입력 이외에 자료 설명에 쓰이는 보조 파이썬 파일도 사본에 포함해야 합니다.

## 배포 시험

GS 문서와 GT 문서를 담은 로컬 임시 이력을 사용해 f93b가 과거 블록을 찾도록 했습니다. 일부 배포 시험이 기대하는 예전 Git 객체는 검증용 로컬 사본에 제공했습니다. 전체 이력이 있는 오프라인 검토 사본에서도 실행할 수 있습니다. 사전 점검의 합성 프로세스는 다른 사용자의 작업과 겹치지 않도록 PID 이름공간을 분리했습니다.

~~~bash
cd "$SRC"
w=tools/wad
bash "$w/test_stage2_fetch_block_v2.sh"
bash "$w/test_gbrlx111_preserve_block.sh"
bash "$w/test_gbrlx010_rerun_e2e.sh"
bash "$w/test_stage2_submit_blocks_v2.sh"
python3 "$w/theta_v1_kgy_pins.py" --selftest
python3 "$w/theta_v1_kgy_pins.py" --check
isolated() {
  unshare -Urpf --mount-proc setpriv --bounding-set=-dac_override,-dac_read_search,-fowner -- "$@"
}
isolated bash "$w/test_theta_v1_kgy_block.sh"
isolated env PRECHECK_NS=1 bash "$w/test_theta_v1_kgy_precheck.sh"
isolated env PRECHECK_NS=1 bash "$w/test_theta_v1_kgy_precheck.sh" --mutate
~~~

시간·운영체제별 진단 표현은 달라질 수 있습니다. 실서버, 계정, 사용자 홈 경로가 남을 수 있는 셸 로그 전문은 포함하지 않았습니다. 절대값을 기록하지 않고 시험 판단에 필요한 상태와 지문만 남겼습니다.
