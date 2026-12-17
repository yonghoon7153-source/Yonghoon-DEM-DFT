# GP 재현 자료

대상은 yonghoon7153-source/Yonghoon-DEM-DFT의 5c183ed80ace3a1a7f8f43c7e586050e6c7bd378입니다. GP_reply.md에 판정과 반례 위치를, tests.txt에 시험별 종료 상태와 집계를 담았습니다. SHA256SUMS는 이 ZIP 안의 나머지 파일을, target_pins.json은 검증 대상 저장소 파일을 가리킵니다.

## 재현 환경

원본 저장소 밖의 별도 폴더에 이 ZIP을 풀고 그 폴더를 기준으로 실행합니다. 같은 커밋의 LF 바이트를 가진 읽기용 사본을 source에 둡니다. 검토 대상 저장소 전체·개인 경로·실제 계산 자료·패키지·가중치는 ZIP에 넣지 않았습니다. Git·Bash·표준 Linux 도구와 준비된 Python 환경을 사용합니다. 로컬 Git과 모의 실행기가 있는 시험은 서로 간섭하지 않게 순차 실행합니다. 결과는 각 명령의 표준출력 JSON으로 대조합니다. 임시 폴더, 시험 시간, 합성 체크포인트 지문은 달라질 수 있습니다.

```bash
sha256sum -c SHA256SUMS
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
src="$PWD/source"
python3 -B blocks_check.py "$src"
python3 -B A/gp_collection.py "$src"
python3 -B A/gp_concurrency.py "$src"
python3 -B C/gp_c.py "$src"
for f in m3 m5 proof dot_scope
do
  python3.11 -B "P/$f.py" "$src"
  python3.12 -B "P/$f.py" "$src"
done
for f in pins_preflight gpu_gate gpu_run gp_judge
do
  python3 -B "B/$f.py" "$src"
done
python3 -B B/gp_probes.py "$src/tools/wad/relax_uma_d3.py"
python3 -B B/gp_omega.py "$src/tools/wad/relax_uma_d3.py"
```

- blocks_check.py는 8개 블록 지문과 큐 검사문만 시험합니다. FETCH_HEAD의 단순 등장은 안내 문구까지 셉니다. A 481행은 화면 표시입니다.
- A/gp_collection.py는 원래 시험의 로컬 Git 원격을 사용합니다. local_origin_changed, marker_in_name_or_content, harness_pushed_ok를 함께 읽으세요. C/gp_c.py는 전송 요청을 로컬에서 가로채 대상 blob을 확인합니다. cloud_shell_only는 모의 판정 호출 도달 여부이고 실제 Python 검사는 B/gp_judge.py에 분리했습니다.
- P/m3.py는 기존 402147 보존본을 임시 복사한 뒤 기록의 지문과 동등성만 냅니다. P/m5.py는 동일 합성 좌표의 세 성분 합을 메모리에서만 대조합니다. P/proof.py는 모의 가림 증명, 부모 승계, 손 영수증과 링크를 다룹니다.
- B/gpu_gate.py는 nvidia-smi 대역과 함수 시험, B/gpu_run.py는 원본 러너와 배포 시험의 가짜 홈·CPU 대역을 사용합니다. 실제 GPU나 스케줄러는 사용하지 않습니다. driver_invoked는 대역이 호출된 횟수입니다.

- A/gp_concurrency.py는 gp_collection.py를 읽어 주석·서식, 버전 예외, Git ref 경합을 시험합니다. ref를 직접 바꾸는 경우는 정상적인 다른 세션보다 강한 조건입니다. P/dot_scope.py는 과거 1단계 판독물에 대한 변경 전후 비교입니다.
- B/gpu_run.py의 마지막 검사에는 실제 대기 간격을 적용했습니다. 그 밖의 빠른 시험은 대기 대역을 포함합니다. B/live_fresh.json은 새로 만든 합성 가중치, B/live.json은 기존 합성 가중치를 썼습니다.
- j28은 모의 옆 가지 생성에 Git 작성자 정보가 있어야 합니다. 아래는 실제 저장소 및 사용자 설정을 바꾸지 않는 시험용 예시입니다. 자체 셸 시험은 이력이 있는 별도 사본에서만 실행하세요.

~~~bash
(
  cfg=$(mktemp)
  export GIT_CONFIG_GLOBAL="$cfg"
  git config --file "$cfg" user.name synthetic
  git config --file "$cfg" user.email synthetic@example.invalid
  cd "$src" && bash tools/wad/test_theta_v1_kgy_block.sh
)
~~~

## 합성 CPU 로더 재현

B/loader_checks.json에 패키지 버전과 보조 파일 지문이 있습니다. 이 시험은 보조 파일 변경과 복구를 포함하므로 다른 작업과 공유하지 않는 일회용 CPU 가상환경에서만 실행합니다. 저장소의 kb/reviews/codex_GL_evidence_2026_12_16/harness 사본을 같은 상대 경로로 refdocs 아래에 두세요. fc.sh는 해당 합성 시험 묶음을 읽습니다. 27건의 복원 여부도 검사합니다.

```bash
bash fc.sh
python -B B/export_cases.py "$(cat harness_path)/umafix2/runs/GL"
python -B B/gp_live.py "$src/tools/wad" "$(cat harness_path)"
```

자체 시험을 재현하려면 Git 이력이 있는 격리된 사본의 tools/wad에서 tests.txt에 적힌 각 스크립트를 사용하세요. 이번 검증에서는 저장소를 변경하지 않기 위해 별도 사본과 고정된 과거 파일을 사용했습니다. 010 시험에서 필요한 과거 git show 두 건은 74c1bb9c2의 run_gb_relax_ibb.sbatch 및 8d571669c의 gb_rigid_separation.py 보존본으로 공급했습니다. 전체 변이 시험의 결과를 독립 재현한 것으로 해석하면 안 됩니다.
