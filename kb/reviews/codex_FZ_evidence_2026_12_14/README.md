# FZ 오프라인 재현 안내

대상은 Li₂S 양극 도핑의 30칸 공식 봉인과 0단계 진입입니다. `codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md`에 판정과 최소 수정안을 적었습니다. 계산 결과를 판정하는 자료가 아닙니다. 데이터와 에너지는 모두 합성 사례이며, 실제 MP 조회나 UMA·DFT 실행은 없습니다.

## 빠른 검증

압축을 빈 폴더에 풀고 그 폴더에서 실행하세요. Python의 최적화 옵션은 끕니다. 첫 명령은 표준 라이브러리만 사용합니다. 재실행은 `requirements.txt` 패키지가 준비된 Python에서 인터넷 연결 없이 가능합니다. 검증 환경은 WSL Linux와 Python 3.12.3입니다. Python이나 패키지 설치 파일은 들어 있지 않습니다.

```sh
python -B verify.py
python -B replay.py --quick
python -B verify.py --compare --quick
```

첫 명령은 파일과 Git blob의 지문 및 관측 기록을 검사합니다. 빠른 재실행은 도구 6종, 과거 대조군, FW 원본 시험 및 FZ 추가 시험을 돌립니다. 마지막 명령은 참조 JSON 23개를 다시 얻은 결과와 비교합니다. 잘못된 입력이 통과한 현상도 재현 대상이므로, 검증 성공과 생산 승인을 구분하세요.

변이 152건까지 포함하려면 아래 두 명령을 사용하세요. 변이는 임시 폴더에 독립 복사본을 만들며 최대 9개를 병렬 실행합니다. 빠른 검증보다 시간이 많이 듭니다.

```sh
python -B replay.py
python -B verify.py --compare
```

FZ 반례만 확인할 수도 있습니다. 각 파일은 이 폴더의 보조 스크립트와 `offline/`을 그대로 사용합니다.

```sh
python -B fz_mp.py offline mp.json
python -B fz_physical.py offline cells.json
python -B fz_orbit.py offline hops.json
python -B fz_cli.py offline cli.json
```

## 수정 후 다시 볼 사례

| 참조 파일 | 이번 결과 | 수정 후 확인할 점 |
|---|---|---|
| `reference/fz_mp.json` | `fractional`은 공식 모의 봉인 및 재검증 성공, 같은 비의 `equiv_integer`는 거부 | 두 표현 모두 차단. `normal`과 `valid_no_S`는 유지. 원소 단독상 자체를 의무화하지 않음 |
| `reference/fz_physical.json` | `scaled_forward_only_CuI_cstar`, `scaled_forward_only_Zr4b_second`, `only_explicit_cell_A_changed_CuI_cstar`에서 G0 통과 | 셋 모두 G0가 멈춰야 함. 정상 `UMA_forward_DFT_reverse`의 G0는 통과 유지 |
| `reference/fz_cli.json` | 전체 순방향 셀 변형과 E3 요약 반올림이 readout에서 G1까지 통과 | `forward_1.01`, `forward_1.05`, `E3_rounded`는 G1 진입 불가. `base`, `E3_at`은 통과 유지 |
| `reference/fz_orbit.json` | 다중 홉에서도 같은 경계 문제. 같은 홉의 평면 표기와 중첩 표기가 다른 판정 | 선택행으로 판정. 대칭 동등한 표기는 같은 결과. 실제 서로 다른 홉은 계속 거부 |
| `reference/fz_mp.json` | `selected_observed_zero`에서 `false`와 정수 `0`이 동등하게 처리됨 | 중복 메타데이터의 잘못된 타입 거부 |

`fz_cli.py`의 `direct_g1_*`만 별도 단위 시험입니다. 정상 G0 보고서의 해당 구조를 시험 QE 구조와 일치시킨 뒤 G1이 독립적으로 봉인 DFT 셀을 대조하는지 확인했습니다. 나머지 CLI 사례는 입력 두 파일을 임시로 저장한 뒤 실제 `readout` 명령을 호출했습니다.

## 원본과 모의 입력의 경계

- `pins.json`은 요청서·코드 커밋, 기준 파일 SHA-256, 과거 시험 해시, Git blob 식별자와 비교 이력을 담습니다. `SHA256SUMS`는 자기 자신을 제외한 배포 파일 목록입니다.
- 최초 검증은 원본 코드와 거버넌스 원문으로 했습니다. 동봉한 `offline/`은 실행에 필요한 파일만 포함합니다. `db/governance/decisions.json`은 관련 결정 두 건의 필드만 담은 축약본이며, 원본과 축약본의 Git blob ID를 구분했습니다. 저장소 전역의 거버넌스·표기 규약 검사는 이번 범위에 포함하지 않았습니다.
- FW 보관본의 시험 파일 9개는 해시를 그대로 유지했습니다. 더 오래된 FN의 객체 동일성 단언과 FQ의 JSON 중복 키 입력은 원문 실행 시 각각 예상한 예외로 종료합니다. `replay.py`는 두 예외를 확인하고, 별도 사본에서 깊은 복사와 중복 키 거부를 검증합니다. `checks.json`의 해당 두 행에 종료 코드 1을 그대로 남겼습니다.
- `fw_seal_extra.py`와 `fz_mp.py`는 실제 `fetch_shell`에 로컬 응답을 전달합니다. 공식 모드 시험은 모의 PP 6개를 만들고 Li·S 기대 해시만 프로세스 안에서 시험용으로 교체합니다. 원래 핀이 모의 PP를 거부하는 대조군도 있습니다. 실제 PP 원문이나 MP 스냅숏은 들어 있지 않습니다. `default`가 붙은 사례는 원자료를 넘기지 않는 기본 모드로, 공식 봉인 근거에 포함하지 않았습니다.
- 변이는 FK 32건, FN 36건, FQ 31건, FT 29건, FW 19건과 기존 screen 인덱스 10·11·61·62·63을 사용했습니다. 최초 실행은 앞 84건과 뒤 72건을 병렬 수집했습니다. 겹친 네 건은 결과까지 일치했고 원래 도구명·인덱스·시험명으로 대조한 152건을 수록했습니다. 전체 일치를 확인한 후 앞 묶음의 나머지 중복 실행을 중단했습니다. 동봉한 재실행 명령은 같은 목록을 한 번에 처리합니다.
