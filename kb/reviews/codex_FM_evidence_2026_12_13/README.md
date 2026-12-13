# FM 독립 재검증 자료 · 2026-12-13

판정문은 `codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md`입니다. 압축을 푼 폴더에서 `sha256sum -c SHA256SUMS`로 확인할 수 있습니다. 원자료와 경로가 든 임시 로그, 모델 파일, 계산 결과는 포함하지 않았습니다.

## 범위와 재현

지정된 `b5416097e`의 LF 원본을 별도로 준비하고 REPO에 그 폴더를 지정하세요. 원본의 코드는 `290ed5d8e`와 동일한 심사 파일에 한정해 비교했습니다. Python, ASE, NumPy, SciPy와 Bash를 갖춘 격리된 Linux 환경에서 사용합니다. 실제 계산기와 스케줄러가 경로에 없는 환경을 사용하세요. 압축을 푼 사본에서 실행하면 같은 이름의 시험 보고서를 갱신합니다.

```bash
set -e
export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
python fm_replay.py "$REPO"
python fm_continue.py "$REPO"
python fm_loader.py "$REPO" results/loader_cases.json
python fm_mutants.py "$REPO" results/fm_mutants.json
for s in fm_sweep fm_sweep_111 fm_joint fm_shell
do
  python "$s.py" "$REPO" "$s.json"
done
```

## 결과 읽는 법

- `pins.json`과 `results/final_checks.json`에 요청 핀, 재계산한 해시, 원본 검사 중단 사유, 로더 재시험과 같은 기준 커밋의 FL 공용부 시험 요약을 실었습니다.
- `results/replay.json`은 첫 일괄 실행 그대로입니다. 로더 의존 파일을 추가해 51/51을 확인했습니다. 재현 스크립트는 보완된 파일 목록을 사용하며 느린 실행기 변이 시험의 제한 시간만 늘렸습니다.
- 이전 FJ 스크립트 중 4개는 종전의 잘못된 통과를 전제해 중간에 멈췄습니다. `fm_continue.py`는 세 시험의 거부 처리를 임시 사본에서 조정했습니다. 나머지 연동 시험은 `fm_joint.py`가 보관된 보조 함수 7개를 사용합니다. `rc=0`인 재현 스크립트도 취약한 동작을 관측할 수 있으므로 개별 JSON을 확인하세요.
- `fm_loader.py`는 실제 모델 경로 대신 두 임시 파일과 공개 로더 모형으로 성공·실패·속성 충돌을 구분합니다. `fm_sweep.py`는 작은 합성계로 캐시, 인계와 유한성 처리를 검사합니다. `fm_sweep_111.py`는 실제 111 후보와 원래 V3 검사를 사용하고 계산기만 모의 동작으로 대체하며 D3·ATM은 끕니다.
- `fm_shell.py`의 보류 대조는 시험용 간격 판정과 두꺼운 셀 검사 실패를 주입해 실제 드라이버가 봉인하게 한 뒤, 감시기에 주는 진행 파일만 바꿉니다. `fm_joint.py`의 정본 고정값 CLI 시험과 모의 PP 연동 시험은 분리했습니다. 후자만 Python의 두 PP 사전을 임시값으로 대체하며 FI 셸과 공용 런타임은 그대로입니다.
