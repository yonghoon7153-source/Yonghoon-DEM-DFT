# GZ 재현 안내

1. `GZ_reply.md`가 전체 독립 회신입니다. `GZ_disc.html`을 브라우저로 열면 각도와 원판 중심을 바꿔 기하와 합성 반례를 확인할 수 있습니다. 오프라인으로 동작합니다.
2. ZIP을 비어 있는 폴더에 풀고 그 폴더에서 아래 명령을 실행합니다. 두 Python 프로그램은 Python과 NumPy만 필요합니다. 검사에는 GPU나 저장소, 계산 결과 파일이 필요하지 않습니다.
3. 원본 기하 검사의 표준출력은 `out.txt` 및 `gz_original.txt`와 줄바꿈 형식을 제외하고 일치해야 합니다. 독립 검사는 `geometry_and_toys.json`과 대조합니다. 다른 수치 라이브러리를 쓸 때에는 마지막 자리의 부동소수점 차이가 있을 수 있습니다.

```sh
python -IB -X utf8 contact_gap.py
python -IB -X utf8 gz_audit.py
node test_disc.cjs
sha256sum -c SHA256SUMS
```

Node.js를 사용하는 세 번째 줄은 선택 사항입니다. 그림에 사용하는 식과 결과, 생성한 그래프 좌표를 검사합니다. 실제 브라우저 화면의 외관 검사는 하지 않았습니다. 마지막 줄은 GNU Coreutils가 있는 환경에서 선택적으로 실행합니다. SHA256SUMS는 자기 자신을 제외한 모든 ZIP 항목을 포함합니다.

## 자료 구분

- `pins.json`에 요청서와 기준 커밋, 원본 경로별 식별자를 기록했습니다. `contact_gap.py`와 `out.txt`는 원본 그대로입니다. 원본의 상대 입력 경로를 유지했습니다.
- `010_0.25.json`은 원본의 relaxed_structures에서 lattice.matrix와 각 site의 xyz, species[0].element만 같은 순서로 뽑은 자료입니다. 기존 에너지는 배포하지 않습니다. 따라서 이 파일의 ZIP 내부 SHA-256은 pins.json의 전체 원본 해시와 다릅니다. 지정한 Git 원본에서 동일한 추출을 하려면 `project_geometry.py`를 사용하세요. 이 과정은 재검산에 필요하지 않습니다.
- `geometry_and_toys.json`에서 structure, PS_screen, grid, disk_geometry는 구조 및 기하 검사입니다. synthetic으로 시작하는 항목은 모두 가상의 무차원 예시입니다. 물질의 에너지 관측치나 예측치가 아닙니다.
- `visual_check.txt`와 `versions.txt`는 검증 범위와 환경을 기록합니다. 저장소나 외부 시스템을 변경하지 않았습니다.
