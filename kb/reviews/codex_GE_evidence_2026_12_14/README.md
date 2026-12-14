# GE · θ V1 단독 오프라인 재현

검토일 2026-12-14 KST. 원 요청서는 `offline/kb/reviews/`에 있으며, 판정과 수정 범위는 함께 제공하는 codex_GE_reply 문서에 있습니다. 재현 성공은 정상 사례와 문제 사례의 동작이 저장한 관측과 같다는 뜻입니다.

## 실행

ZIP을 빈 폴더에 풀고 그 위치에서 실행하세요. 첫 명령에는 Python 표준 라이브러리만 필요합니다. 재실행은 Linux 또는 WSL 일반 사용자 권한과 Bash, Git, GNU 기본 도구 및 미리 설치한 Python 패키지가 필요합니다. 검토 환경은 Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0입니다. Python 최적화 옵션 없이, 실제 스케줄러와 pw.x가 없는 환경에서 실행합니다.

```sh
python -B verify.py
python -B ge_suite.py
python -B verify.py --rerun
```

기본 실행은 저장소·네트워크·실제 모델·GPU 없이 19개 묶음을 대조합니다. `ge_suite.py gb_extra ge_containers ge_state ge_owners`로 기존 GB 및 새 GE 합성 사례만 실행해도 됩니다. 결과는 rerun/에 생성됩니다. 전체 대조 시에는 위 세 명령을 순서대로 사용하세요.

## 해석

- 원본 코드의 GE 합성 시험 71건은 모두 CPU에서 실행했습니다. 가짜 로더와 두 배열을 쓰고 실제 V1의 검증·봉인·판독 경로를 호출합니다. 실제 ibb의 체크포인트 구조나 프록시 사용 여부는 확인하지 않았습니다. 자료 내 해시 비교는 각 사례와 그 대조군 안에서만 해석하세요.
- `results/ge_containers.json` 26건 중 `nested_model_none`과 `nested_model_mismatch`는 로더가 model 내부의 state_dict를 선택합니다. 파일과 검증된 지문이 같은데 실제로 사용한 버퍼의 해시가 달라지고 판정이 바뀝니다. `peek_clone_mismatch`는 EMA 존재를 확인한 후 일반 dict 사본에서 state_dict를 읽는 경우입니다. 직접 조회와 추적되는 copy() 경로를 비교할 수 있습니다.
- `results/ge_state.json` 27건은 추가 상태의 중첩 깊이를 바꿉니다. `nested_tensor_mismatch`에서 직접 놓인 배열은 거부됩니다. `nested_dict_mismatch`와 `nested_dict_late`에서는 한 단계 더 들어간 배열이 검증에서 빠집니다. 이 경우는 EMA로 바뀌지 않아도 발생합니다.
- `results/ge_owners.json` 18건에서 `state_plain_late`와 `state_proxy_late`는 봉인 전 속성 조회 실패가 같고 후자에만 저장 사본으로의 위임이 있습니다. `state_proxy_none`은 평가 중 배열을 바꾸지 않은 대조군입니다. `six_none`은 여섯 경로가 같은 모델을 가리킵니다.
- `ge_owners_counterfactual.py`는 별도 프로세스 메모리에서만 속성 조회 한 줄을 바꾼 가설 점검입니다. 원본 71건과 별개로 18건을 비교합니다. 위임 사례 5건 차단과 정상 별칭 유지를 확인합니다. 이 비교는 실제 배포 코드의 수정이나 수정안 전체 호환성을 인증하지 않습니다.
- `verify.py`는 저장된 문제 상황까지 재현되는지 확인합니다. 수정한 코드에 그대로 적용하는 합격 기준으로 쓰지 마세요. 수정 후에는 정상 입력의 호환성을 유지하면서 불일치 사례에서 봉인을 거부해야 합니다.


- `results/gb_extra.json`의 각 쌍은 동일한 체크포인트 바이트와 참조를 사용합니다. `alias`, `unit`, `dual`은 대조군입니다. `rich`는 로더가 실제로 선택한 전체 사전에 루트 추가 상태를 넣습니다. `legacy`, `split`, `prop`은 계산기에서 실제로 쓰는 모델과 검사기가 찾은 경로를 비교합니다. `evaluated_second_sha`는 평가 15회에서 직접 읽은 배열의 지문입니다. 이 파일에는 실제 물성값이 없습니다.
- 과거 시험 원본 두 개가 결과 JSON을 기록한 뒤 이전 동작을 기대하며 멈춥니다. `fv_live.py`는 132행 AssertionError, `fy_eval.py`는 승인이 거부되어 `passed`가 없는 경우 KeyError입니다. 스위트가 그 종료 지점을 확인하고, verify.py는 저장된 결과와 대조해 거부 동작 자체를 따로 판정합니다.
- `pins.json`에는 Git 객체와 요청서·코드의 지문, FV·FY·GB·GE 러너 비교가 있습니다. `SHA256SUMS`는 목록 자체를 제외한 배포 파일을 검사합니다. 두 입력 디렉터리는 각각 17개 입력을 검증합니다. 2단계 계산 자료는 쓰지 않습니다.
- 원 검토의 총 24개 묶음 중 벌크 구조가 필요한 자체 시험 두 개와 변이 세 묶음은 결과를 포함했습니다. 해당 원본 구조에는 로컬 경로가 있어 배포에서 제외했습니다. 이 5개도 다시 실행하려면 코드 기준 커밋의 `db/structures/comp1_V0_k444.xyz` 원본을 별도로 가진 경우에 한해 아래 명령을 사용하세요. 실행 전에 원본 지문을 대조합니다.

```sh
python -B ge_suite.py --full-with-bulk "$BULK_XYZ"
python -B verify.py --rerun
```
