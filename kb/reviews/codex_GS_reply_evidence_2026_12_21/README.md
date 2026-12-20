# GS 오프라인 검증 증거

`GS_reply.md`에 판정과 반례를, `tests.txt`에 시험 결과와 한계를 담았습니다. `SHA256SUMS`는 자기 자신을 제외한 파일 전부를 대상으로 합니다. 원 저장소, 실제 장비와 결과 파일, 사용자 설정, 원격 주소 및 인증 정보는 포함하지 않습니다. 시험에서 보이는 Git 전송은 임시 로컬 저장소 또는 모의 명령으로 한정했습니다.

## 준비

- Linux Bash 5.2, Git, coreutils, util-linux, Python 3.12, markdown-it-py 3.0.0, NumPy, ASE를 사용합니다. 일부 도구는 시스템 Python을 부릅니다. 프로젝트 의존성이 있는 오프라인 환경에서 실행하세요.
- 원본과 분리한 LF 작업 사본을 사용합니다. 저장소 `yonghoon7153-source/Yonghoon-DEM-DFT`, 기준 `4a09b2d70f9667a23e5d5ff4ae57604d3714286f`입니다. 검토 대상 해시는 `target_pins.json`에서 확인하세요. 입력 19개와 1단계 판독 기준 사본, 도구와 원장·카드가 필요합니다. 실제 2단계 출력과 V1 출력은 사용하지 않습니다.
- 배포 시험에 Git 이력이 필요하면 고정 사본의 로컬 이력을 사용하세요. 시험 환경에서 두 과거 파일은 로컬 사본으로 제공했습니다. `74c1bb9c2:tools/wad/run_gb_relax_ibb.sbatch`와 `8d571669c:tools/wad/gb_rigid_separation.py`입니다. 원격 연결은 필요 없습니다.
- 임시 폴더는 권한과 심볼릭 링크를 지원해야 합니다. 전체 시험의 PID 분리에는 사용자 이름공간 허용이 필요합니다. WSL에서 일반 사용자로 복제한 검토본을 실행했습니다. 시간, 임시 경로와 실행 환경에 따라 결과 일부가 달라질 수 있습니다.

## 재현

압축을 해제한 곳에서 `SRC`에 검토용 사본의 절대 경로를 지정한 후 실행합니다. 하위 폴더 단위로 함께 두세요. 각 스크립트는 표준 출력에 JSON을 씁니다. 배포 도구 자가시험은 별도입니다.

~~~bash
set -eu
sha256sum -c SHA256SUMS
: "${SRC:?specify the disposable source copy}"
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_TERMINAL_PROMPT=0 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p rerun/A rerun/B rerun/C rerun/J
for f in blocks_check A/gs_stage2 B/gpu_gate B/bytecheck B/gpu_io B/small_read B/precheck B/pins_preflight C/gs_c C/focus C/replay C/judge_real J/versions J/void_audit J/gs_judge J/forms J/link_checks J/pre_session
do
  python3 -IB "$f.py" "$SRC" > "rerun/$f.json"
done
bash J/isolated.sh "$SRC"
cat logs/isolated_status
~~~

`J/isolated.sh`가 러너 시험, θ 블록, 사전 점검과 변이, `J/gpu_run.py`를 PID 이름공간에서 따로 실행합니다. 마지막 셸 종료 코드만으로 판정하지 마세요. 이번 실행의 k49, pre, demo, run, tk, premut 행은 모두 0이었습니다. demo 로그에서 첫 JSON 앞에 나타나는 진행 출력을 제외한 것이 `J/gpu_run.json`입니다.

과거와의 비교 열도 만들려면 `A/gs_stage2.py`에 두 번째 인자로 `7aa627448` 검토 사본을, `J/versions.py`에 둘째·셋째 인자로 `174bb61a4` 및 `d29905e33` 사본을 순서대로 전달합니다. `blocks_check.py` 결과는 `blocks.json`, `J/gs_judge.py` 결과는 `J/judge.json`에 해당합니다.

두 Python 설치에서 각각 아래 시험을 실행했습니다. 생성기는 별도 임시 사본에서 재생성 전후를 확인합니다.

~~~bash
(
  cd "$SRC"
  bash tools/wad/test_stage2_fetch_block_v2.sh
  bash tools/wad/test_gbrlx111_preserve_block.sh
  bash tools/wad/test_gbrlx010_rerun_e2e.sh
)
python3 -IB "$SRC/tools/wad/theta_v1_kgy_pins.py" --selftest
python3 -IB "$SRC/tools/wad/theta_v1_kgy_pins.py" --check --repo "$SRC"
~~~

## 증거 해석

- A의 actual_input_at_local_origin 및 C의 mock_push와 extra_in_blob가 전송 여부와 내용 보존의 근거입니다. C의 mock_push는 명령 모의입니다. A의 로컬 원격에는 실제 Git을 사용했습니다.
- B/precheck의 checkmark가 사전 점검의 긍정 문구입니다. 뒤의 세 통과 플래그는 각 이력 검사 부분만 발췌합니다. H의 정상 종료 코드만으로 긍정 여부를 추론하지 않습니다. J/void_audit의 mockguards 배열은 §2의 일부, 러너 check, 러너 run 순서입니다. 러너 단독을 §2의 무효본 선검사와 혼동하지 마세요.
- C/gs_c는 합성 봉인용 해시 대체 또는 모의 SHA 도구를 사용합니다. C/judge_real과 J/gs_judge는 배포 자가시험 합성 자료와 실제 판독 코드를 조합했습니다. J/forms와 J/link_checks는 정규화 검사와 렌더러 단위 대조입니다. 브라우저에서 외부 자원을 요청하지 않았습니다.
- 개인정보 보호를 위해 장비 경로나 실행 로그 전문을 넣지 않았습니다. 예시의 도메인·주소는 시험 전용입니다. 절차상의 GO는 실제 장비나 결과에 대한 인증이 아닙니다.
