# FV · V1 단독 판정의 오프라인 재현

판정문은 `codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md`입니다. 이 ZIP의 검증 성공은 고정한 판에서 결함까지 재현됐다는 뜻입니다.

## 실행

빈 폴더에 풀고 그 안에서 아래 순서로 실행하세요. 첫 명령은 Python 표준 라이브러리만 사용합니다. 둘째·셋째는 Linux 또는 WSL에서 Bash, GNU coreutils, Python, NumPy, SciPy, ASE를 사용합니다. 시험 환경은 Python 3.12.3 · NumPy 2.5.5 · SciPy 1.18.1 · ASE 3.30.0입니다. Python 최적화 옵션을 끄고 클러스터 명령이 없는 로컬 환경에서 실행하세요.

```bash
python -B verify.py
python -B fv_suite.py
python -B verify.py --rerun
```

저장소, 네트워크, GPU, 실제 모델 가중치, 생산 결과는 필요 없습니다. 러너는 임시 폴더·모의 명령·ASE 시험용 계산기로만 실행됩니다. `sbatch`로 제출하지 마세요. 클러스터 명령이 PATH에 있으면 중단합니다. 입력은 `offline/` 아래 마지막 `.txt`를 제거한 이름으로 임시 폴더에 복원합니다. `results/`는 원래 관측, `rerun/`은 새 결과입니다. 마지막 명령은 종료 상태 15개와 결과 JSON 12개를 대조합니다. 두 핵심 반례만 먼저 확인하려면 `python -B fv_suite.py fv_live fv_paths`를 실행하고 두 결과를 읽으세요.

## 판정 근거

- `results/fv_live.json`은 같은 합성 체크포인트·17개 입력·합성 기준에서 실제 평가가 참조한 두 번째 텐서의 SHA를 매번 기록합니다. `all_parameters_control`과 `aliased_parameter`를 대조하세요. 전자는 두 키가 검증됩니다. 후자는 두 키가 같은 객체를 가리켜 중복을 제거한 열거에서 하나만 남습니다. 독립 파라미터를 틀리게 한 `distinct_stale_parameter`는 평가 전 차단됩니다.
- `buffer_control`과 `stale_buffer`는 두 봉인에서 파일 SHA, 양쪽 가중치 지문, 비교 개수, 변환명이 모두 동일합니다. 공통 키인 등록 버퍼의 실제 평가값만 다르고 판정이 뒤집힙니다. 두 경우 모두 활성 객체에만 있는 추가 버퍼도 있습니다. `lazy_parameter_change`는 첫 평가에서 가중치가 바뀌어 끝까지 유지되는 경우입니다. 모두 실행기 본인이 봉인을 생성했습니다. 실제 운영 모델의 버퍼 구성이나 동작을 추정하지 않습니다.
- `results/fv_consumer.json`은 별도 합성 봉인을 다시 만들고 새 SHA와 옆 파일까지 맞춘 판독기 시험입니다. 정상 1건, 형식·면적 오류 거부 28건, 모순된 변환명·개수 승인 2건입니다. 이 두 진단은 외부에 이미 고정한 SHA를 통과하는 반례가 아닙니다.
- `results/fv_paths.json`의 43건은 모두 임시 사본에만 쓰며 원본의 바이트를 대조합니다. 직접 경로·심볼릭 링크·하드 링크 21건은 안전합니다. `tmp_exact_sealed`는 링크 없이 재현됩니다. 임시 파일이 링크인 14건, 봉인 별칭의 실제 옆 파일, 축약형·중복 옵션도 검사합니다. `old_pass_intact`는 시험용 G의 이전 바이트와의 일치 여부입니다. 요청 출력이 G가 아닌 행에서는 G가 그대로 있어야 정상입니다.
- `results/fs_shell.json`은 기존 16건입니다. `results/fv_shell.json`은 추가 35건이며 그중 18건에서 이미 있던 완료·중단·봉인 직후 상태를 보존했습니다. `results/fv_runner_edits.json`은 러너 시험 앞부분의 V1 검사를 그대로 사용해 r25–r28과 r30–r32의 실패 사유를 각각 확인합니다.

## 이전 시험과 비교할 때

- `fs_load_extra.py`와 `fs_independent.py`는 FS 보관본 그대로입니다. `fs_shell.py`는 러너 SHA만 바꿨습니다. `verify.py`가 이전 SHA로 되돌린 바이트까지 보관본에 대조합니다.
- **구형 스크립트 4개의 종료 1은 예상 결과입니다.** `fs_independent`는 JSON을 쓴 뒤 예전의 잘못된 캐시 통과를 요구하므로 차단에 성공하면 마지막 assert가 실패합니다. `fs_judge`와 이전 `fp_loader`, `fm_loader`는 원시 바이트를 가중치로 사용해 생산 단계가 거부합니다. 원래의 성공 가정이 깨져 각각 AssertionError 또는 KeyError가 발생합니다. 자동 검증은 이 예외 유형과 별도 양성·음성 대조도 확인합니다.
- `fv_judge.py`는 FS 판독기의 모의 로더를 구조화했습니다. `fv_fp.py`, `fv_fm.py`도 구조화한 별도 대조입니다. FP의 tracked 양성은 실제 모의 로더 호출로 바꿨습니다. FM의 비유한 힘은 거부가 기대됩니다. 기존 바이트 형식의 거부 자체는 결함에 포함하지 않았습니다.
- `pins.json`에는 최초 시험의 73개 Git blob과 배포용 55개 목록이 있습니다. 프롬프트는 HEAD, 프로그램은 기준 커밋입니다. 기본 재현에 필요한 55개만 포함합니다. 추가 회귀시험용 벌크 파일과 무관한 단계의 자료는 생략했습니다. 실제 원본 트리의 변경은 없습니다.
- 최초 격리 사본의 도구 자체 시험은 `relax_uma_d3` 77/77, `gb_theta_uma` 326/326, `gb_csl_bicrystal` 142/142, 셸 158/158입니다. Python 변이 174개의 구문 분석과 선별한 41개의 검사 실패를 확인했습니다. `results/fv_mutate.json`에 번호와 traceback 여부를 기록했습니다. 전체 도구의 추가 회귀시험은 기본 재현에 포함되지 않습니다. 확장 시험을 다시 돌리려면 별도 복사본에 `pins.json`의 73개 원본을 모두 `source/` 아래 복원하고 `python -B fv_suite.py gb_theta_uma relax_uma_d3 gb_csl_bicrystal runner fv_mutate runner_mutants`로 실행합니다. 이 모드는 `results/`를 새로 씁니다.

- 원본 셸 변이 32개를 모두 검출했습니다. 각 변이의 첫 실패 검사 번호는 `results/runner_first_failure.json`에 있습니다. V1 관련 일곱 변이는 앞부분만 분리해 기록한 검사 번호와도 일치합니다. 이 회귀시험 결과를 후속 단계의 실행 승인으로 해석하지 않습니다.
