# GG 10차 독립 검증

코드 `6463ae555b829cdf8853d9c2533373a9f03c4724` · 문서 `dcc92997dcde8e2b36ea8918c514216e96398afd`

요청문 SHA-256 `2528899dd4453dd8f7d7071a3535a6f6d800c739fa84e12703b327c61782b834`

판정은 동봉한 codex_GG_reply 문서에 있습니다. 모든 2단계 과학 출력은 합성했습니다. 402147의 실제 출력은 열지 않았고 이 묶음에 포함하지 않았습니다. 원본 파일 대조는 핀을 고정한 단계 1 마감본과 R0 탐침, 입력 및 도구를 사용했습니다. 저장소를 바꾸거나 실제 계산과 제출을 하지 않았습니다.

## 오프라인 재현

새 폴더에 압축을 푼 뒤 아래 명령을 실행합니다. verify.py는 Python 표준 라이브러리로 지문과 기록된 판정을 검사합니다. 나머지 시험은 Linux 또는 WSL 일반 사용자, Bash, GNU 도구, Git, requirements.txt 환경에서 실행합니다. Python 최적화 옵션을 끄고 클러스터 명령과 pw.x가 없는 격리 환경을 사용하세요.

```bash
python -B verify.py
python -B replay_core.py gg_cycles010 gg_cycles gg_shell gg_parent gg_norm
python -B replay_core.py
```

마지막 명령은 앞의 5개를 포함해 37개 묶음을 각각 임시 사본에서 실행합니다. REPRODUCED는 기록과 일치한다는 뜻이며 결함 재현을 포함합니다. ZIP용 사본에서 37개를 두 차례 재현했습니다. 원 검증에서는 44개 묶음과 별도 표적 변이 150건, 추가 검증 5개를 수행했습니다. 44개 중 32개와 추가 5개가 오프라인 재실행 대상입니다.

- `results/gg_cycles010.json`의 force_absent_stress는 응력 SCF 1회와 힘 0개의 승인 사례입니다. total_absent_stress는 합계만 누락시키고 시험용 영수증을 주입한 경우이며 셸에서는 거부합니다. force_absent_gb 또는 force_absent_open과 비교하세요.
- `results/gg_cycles.json`의 force_absent_one, force_absent_three, nat_absent_all_short, nat_too_small_all_short를 all_short 및 정상 대조와 비교합니다. `gg_shell.json`은 두 번째 백업 실패를 추가로 점검합니다.
- `results/gg_parent.json`은 01·02 부모 각각 15건입니다. move_로 시작하는 설정 이동, steps와 bfail_steps, dual_space와 dual_case, 정상 대조와 중복 키를 비교합니다. 새 영수증과 출력은 시험용입니다. 실제 QE의 입력 수용 여부는 검증 범위 밖입니다.
- `results/gg_norm.json`은 기존 1단계 010의 17개 출력에서 주 힘 벡터의 합성 노름을 별도로 계산해 반올림 허용오차 이내인지 확인한 결과입니다.
- `gd_force`, `gd_edge`, `gd_cli`, `gd_shell`, `gd_parent`는 보관된 GD 스크립트 5개의 바이트를 유지했습니다. 의존 파일 ga_retry는 판독기, ga_shell은 실행기·감시기·제출 블록 등의 지문을 맞췄습니다. 과거 GA 및 FX 대조는 기존 GD에서 쓰인 기대값을 따릅니다. `results/suite.json`, `results/flfofrfufxgagd150.json`에 회귀시험과 변이 결과가 있습니다.
- `pinned_files.json`에는 원 검토의 Git 파일 목록과 핀이 있습니다. offline은 선별된 재현용 사본이고 blocks.txt는 §19 발췌입니다. 원본 봉인과 지문은 별도로 확인했습니다. 축소판의 셸 모의 실행은 대체 PP 파일과 대응하는 모의 지문을 사용합니다. fi_r0는 축소본 파일 수 두 필드를 비교에서 제외합니다.
- `python -B full_from_git.py /path/to/local/repo`는 원본 Git 객체까지 있는 로컬 환경용 선택 경로입니다. 이 편의 명령 자체는 시험하지 않았고 위의 독립 재현에는 필요하지 않습니다.
