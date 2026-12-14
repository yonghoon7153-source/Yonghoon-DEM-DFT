# GF · Li₂S 양극 도핑 0단계 검증

코드 `6463ae555`, 요청문 `dcc92997d`, 검토일 2026-12-14. 검증에 필요한 파일만 포함합니다. 외부 서비스나 생산 결과에 의존하지 않습니다. 모든 물성 입력은 시험용입니다. 실제 봉인이나 계산이 이루어졌다는 증거로 사용할 수 없습니다.

## 실행

ZIP을 별도 폴더에 풀고 아래 순서로 실행합니다. 첫 명령은 표준 라이브러리만 사용합니다. 나머지는 Python 3.12와 requirements.txt의 패키지가 설치된 Linux 또는 WSL 환경에서 실행합니다. Python 최적화 모드는 사용하지 마세요.

```bash
python -B verify.py
python -B replay.py --extra-only
python -B verify.py rerun
python -B gf_regression.py offline rerun/gf_regression.json
python -B replay.py --quick
python -B verify.py rerun
python -B replay.py --mutations-only
python -B verify.py rerun
```

- `--extra-only`는 새 대조군 5개 묶음을 실행합니다. `--quick`은 새 대조군과 기존 시험 및 자체 시험 6종을 실행합니다. `--mutations-only`는 GC가 추가한 10개 변이만 실행합니다. 인자를 생략하면 전체를 순서대로 실행합니다. 검증 성공은 결함을 포함해 관측이 재현됐다는 뜻입니다.
- `pins.json`에 코드·문서의 Git 객체와 핵심 8개 파일의 SHA-256이 있습니다. `offline`의 decisions.json은 해당 트랙의 결정 두 개만 남긴 발췌본입니다. 원본과 발췌본을 구분해 검증합니다. `reference`는 이 발췌본으로 실행한 결과와 원래 결정 파일로 실행한 GC 변이 결과입니다.
- `ft_g0.py.orig`의 82행은 옛 DFT 순방향 양성을 요구합니다. 재현용 사본에서는 거부를 기대하도록 한 곳만 바꿨습니다. `gc_formula.py.orig`의 필드 누락 기대값도 2로 바꿨습니다. 변경 전후 지문은 pins.json에 있습니다. 검토 대상 코드는 변경하지 않았습니다.
- 기존 37묶음 중 여섯은 과거 단언에서 정지합니다. fn_manifest는 객체 동일성, fq_seal_extra는 거부 후 이전 봉인 무효화를 기대합니다. fn_manifest_deepcopy와 fq_seal_caught가 해당 경로를 대조합니다. ft_bridge·ft_g1·fw_physical·fz_cli의 옛 순방향 입력은 현재 정책에서 거부됩니다. gc_uma와 gf_ft_g1에서 순방향 11행을 UMA 기준으로 바꾸고 역방향 및 E4 기준은 DFT로 유지했습니다. 옛 입력이 먼저 걸린 결과는 후속 게이트 검증으로 세지 않았습니다.

## 판정 재현

- `gf_precision.json`은 실제 JSON 숫자 토큰을 readout에 넣고 Python Fraction의 유리수 비교와 대조합니다. 0을 포함한 29자리 경계 5건의 잘못된 통과가 저장돼 있습니다. `gf_precision_counterfactual.py`는 별도 프로세스 메모리에서만 0과의 차를 원값 또는 copy_negate로 처리합니다. 해당 수정 가정과 원본 결과는 분리했습니다. gf_regression.py는 같은 수정 가정에서 GC의 직접 28건·원문 8건을 재검하고 0·음의 0과 십진수의 차를 유리수로 대조합니다.
- `gf_mic.json`은 3개 역할 각각 9가지 입력을 대조합니다. 모든 좌표 열의 이미지를 함께 바꾼 경우, 한 열만 바꾼 경우, CLI와 직접 호출을 구별합니다. `gc_periodic.json`에서 추정 격자는 옛 진단용 호출이고 판정은 criterion2, g0, g1로 확인합니다.
- `gf_nonblocking.json`은 계별 xyz_file 누락, 수치형 의미, 파일 교체와 동기화 오류를 대조합니다. 자료 수집·의사퍼텐셜은 모두 모의 입력입니다.
- 기존 178개 변이 전체와 저장소 전체 운영 검사는 이 인계본의 범위에 포함하지 않았습니다. 사전등록 문턱을 바꾸지 않았고 순위 전용 P1 세 건은 보류 상태입니다.
