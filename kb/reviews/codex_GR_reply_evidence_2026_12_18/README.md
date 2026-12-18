# GR 오프라인 재현 자료

검토 기준은 yonghoon7153-source/Yonghoon-DEM-DFT @ 7aa627448b9ed25a3659491a4d4443fcc8598150입니다. GR_reply.md가 판정문입니다. tests.txt는 기본 시험 요약이고 하위 폴더의 JSON은 독립 대조 출력입니다. SHA256SUMS는 압축 안 파일을, target_pins.json과 B/pins.json은 검토한 저장소 사본과 코드·입력 지문을 가리킵니다. blocks.json은 실행 블록의 지문과 큐 조건문 대조입니다.

## 실행

이 묶음은 검토용 스크립트와 선별 출력입니다. 저장소, 패키지, 실물 결과와 가중치는 포함하지 않습니다. ZIP을 원본 저장소 밖에 풀고 고정 커밋의 LF 읽기용 사본을 source로 둡니다. Linux, Git, Bash와 표준 Linux 도구, Python 3.12, numpy와 ase가 필요합니다. A/gr_render.py와 C/gr_emphasis.py는 markdown-it-py 3.0.0을 씁니다. J/gr_live.py와 합성 로더에는 아래 별도 환경이 필요합니다. 실제 셸 블록을 실행하거나 원격에 연결할 필요가 없습니다. 시험 결과는 표준출력과 저장한 JSON을 대조하세요. 시험 소요 시간, 표본 줄 수, 합성 체크포인트의 해시 등은 달라질 수 있습니다.

~~~bash
sha256sum -c SHA256SUMS
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
src="$PWD/source"
python3 -B blocks_check.py "$src"
for f in gr_collection gr_concurrency gr_focus gr_extra gr_render
do
  python3 -IB "A/$f.py" "$src"
done
for f in pins_preflight gpu_gate gpu_io gpu_run bytecheck small_read
do
  python3 -B "B/$f.py" "$src"
done
python3 -IB C/gr_c.py "$src"
python3 -IB C/focus.py "$src"
python3 -IB C/gr_emphasis.py
python3 -IB C/judge_real.py "$src"
python3 -IB C/readout.py "$src"
python3 -IB J/forms.py "$src"
python3 -IB J/gr_judge.py "$src"
python3 -IB J/void_audit.py "$src"
python3 -IB J/mixed.py "$src"
python3 -IB J/proposed.py "$src"
~~~

- A는 배포 시험의 가짜 환경과 로컬 bare 원격을 이용합니다. collection.json, concurrency.json, focus.json, extra.json, render.json 순입니다. local_origin_changed와 remote_bytes_same은 전송 여부, harness_pushed_ok는 전송 뒤 사본·증명 대조 결과입니다. 추가 파일명의 경우 사후 대조 실패와 실제 전송은 구분해야 합니다.
- B는 모의 nvidia-smi와 배포 러너의 가짜 홈·CPU 대역을 씁니다. gpu_io.py는 gpu_gate.py를 읽습니다. gpu_run.py의 driver_invoked는 CPU 대역 호출 횟수입니다. 일부 시험만 실제 5초 대기를 사용합니다. 중복 검사에 서로 영향을 주지 않도록 다른 θ 셸 시험과 겹치지 않게 실행하세요.
- C는 모의 push 직전 커밋의 파일을 검사합니다. gr_emphasis.py는 보존한 gr_c.json과 focus.json도 읽습니다. 새 실행으로 비교할 때는 gr_c.py와 focus.py의 표준출력을 별도 복사본의 같은 이름으로 보관하세요. judge_real.py는 배포 selftest의 합성 자료와 실제 §5 사본을 사용합니다. 게이트 판정과 표 유무만 출력합니다.
- J/forms.py는 A의 서식 함수와 C의 검사 함수를 따로 실행합니다. A의 전체 회수 판정은 A/를 참조하세요. C/readout.py는 C의 가짜 환경을 사용하고 실제 사본의 19개 입력 지문도 대조합니다. J/gr_judge.py는 함수 단위 변형 시험입니다.
- 블록과 러너 자체 시험은 별도의 이력 포함 사본에서 tests.txt 순으로 수행하세요. 여기서는 오프라인 사본을 사용했고 010 시험의 과거 Git 읽기 두 건은 74c1bb9c2의 run_gb_relax_ibb.sbatch 및 8d571669c의 gb_rigid_separation.py 보존본을 공급했습니다. 회수 v2를 Python 3.11.14 및 3.12에서 돌렸습니다. CPU 환경의 추가 시험은 relax_full, fc입니다. 변이 전수와 실물 회수물 스캔은 재실행하지 않았습니다.

- B/bytecheck.py와 B/small_read.py의 교정 대조는 메모리에서만 종료 표지를 추가합니다. 원본과 바이트 분류, 작은 표, 파일 크기·디스크립터 제약을 비교합니다. B/gpu_run.py는 실제 예측을 하지 않도록 CPU 대역이 들어 있는지 검사합니다.
- J/void_audit.py는 원장·러너를 임시 폴더에 복사해 생성기를 부릅니다. mockguards 순서는 블록 §2, 러너 check, 러너 run의 중복 검사만 떼어 낸 종료 코드입니다. 실물 무효 봉인을 열지 않았습니다.
- C/focus.py에서 sha_pair, match_pair 등은 합성 봉인의 SHA로 대조 상수를 치환합니다. fixed는 읽기 구분자를 명시한 대조군입니다. C/gr_c.py는 판독기 호출까지 보고, C/judge_real.py는 합성 자료로 실제 판독기를 부릅니다.
- J/mixed.py는 기존 코드의 양성·음성 대조입니다. J/proposed.py는 추가 검사본을 임시 사본에만 반영한 국소 대조입니다. 링크는 괄호 한 겹만 다루는 예시입니다. 일반 문법 전체를 보증하지 않습니다. A/gr_render.py는 A/extra.json을 읽습니다.
- 배포 시험은 tools/wad 아래의 test_stage2_fetch_block_v2.sh, test_gbrlx111_preserve_block.sh, test_gbrlx010_rerun_e2e.sh, test_theta_v1_kgy_block.sh를 bash로 실행하고 run_gb_theta_uma_kgy.sh, theta_v1_kgy_pins.py, watch_gb_theta_uma_ibb.sh, gb_theta_uma.py, relax_uma_d3.py를 각각 --selftest로 실행했습니다. 핀 검사는 theta_v1_kgy_pins.py --check입니다. 실제 서버용 실행 명령은 포함하지 않습니다.

## CPU 합성 결속 재현

J/loader_checks.json에 버전과 패키지 파일 지문이 있습니다. 합성 시험은 전용 패키지 사본에서 보조 파일을 바꾸고 복원하므로 다른 작업과 공유되지 않는 별도 CPU 가상환경에서만 실행합니다. 저장소에 있는 kb/reviews/codex_GL_evidence_2026_12_16/harness를 refdocs 아래 같은 상대 경로로 복사해 두세요. J/live.json은 기존 GQ 합성 캐시로 한 대조이며 J/live_fresh.json은 새로 만든 합성 캐시를 사용했습니다. 두 검사 모두 실제 추론을 하지 않습니다.

~~~bash
bash fc.sh
python -B J/export_cases.py "$(cat harness_path)/umafix2/runs/GL"
python -B J/gr_live.py "$src/tools/wad" "$(cat harness_path)"
~~~
