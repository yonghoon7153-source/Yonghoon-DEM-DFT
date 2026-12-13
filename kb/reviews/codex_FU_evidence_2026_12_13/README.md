# FU 재현 자료 · 2026-12-13

회신은 `codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md`입니다. 이 패키지는 판독기와 실행 절차만 검토합니다. 2단계 과학 계산 출력은 포함하지 않습니다. 원자료는 마감된 1단계 010과 R0 기록을 사용했고, 2단계 출력과 제출은 합성 입력 및 로컬 모의 프로그램으로 시험했습니다.

## 외부 리포 없이 재현

빈 폴더에 풀고 Linux 일반 사용자로 실행하세요. 사용 환경은 WSL, Python 3.12, Bash, Git, GNU 도구, NumPy 2.5.5, ASE 3.30.0, Python dftd3 1.7.0입니다. root는 권한 확인 결과가 달라 실행을 막습니다. Python 최적화 옵션은 끕니다.

```sh
python -B verify.py
python -B replay_core.py
```

첫 명령은 Python 표준 라이브러리로 파일 SHA, 동봉한 Git 객체, 판정과 대조군을 확인합니다. 두 번째 명령은 임시 폴더에서 모의·회귀 시험 16개를 재실행해 각각의 저장 결과와 비교합니다. REPRODUCED는 잘못된 승인 사례도 포함해 관측한 동작이 같다는 뜻입니다. 실클러스터, 별도 증거 ZIP, 실제 UPF·QE·GPU는 필요 없습니다. `blocks.txt`는 §19 모의 시험의 데이터로만 사용하세요.

핵심 판독 반례만 확인하려면 아래 명령으로 충분합니다.

```sh
python -B replay_core.py fu_direct fu_scf fu_carry fu_replay_carry
```

- `results/fu_direct.json`은 직접 판독에서 SCF 머리·힘·수렴·BFGS 각 3건에 총에너지 2건이 남는 사례와 R4 음성 대조군입니다. `results/fu_carry.json`의 `direct_*`는 수렴 문구 위치가 다른 별도 대조입니다.
- `fu_scf.json`은 이온 주기 손실과 마지막 좌표, `fu_runner.json`은 두 면의 게시·재개·오염 및 R0, `fu_replay_carry.json`은 기존 FR 승계 시험의 재생입니다. `fr_carry.py` 원문은 새 발급 거부 때문에 중간에 종료합니다. `fu_replay_carry.py`는 원문 SHA를 대조하고 발급 거부와 별개로 판독 거부도 확인합니다.
- `offline/`은 필요한 원본 파일에 .txt 확장자를 덧붙인 자료입니다. `pinned_files.json`은 검토에 쓴 전체 파일의 Git 객체와 요청 SHA, `SHA256SUMS`는 이 묶음의 해시입니다. 원장에서는 세 제출 블록을 추렸으며 각 블록 본문 해시는 복원 직후 대조합니다. 모의 PP는 원본 시험의 P·Cl 대체재에 Li·S 대체재를 더하고 모의 PP 목록과 그 목록의 해시만 함께 맞춥니다. 실행기 원문과 제출 시 실행기 SHA는 유지합니다.
- FI 마감 판독 비교에서 비교할 판독기의 SHA와 커밋 표지만 갱신했습니다. R0 재생 비교는 사본 구성에 따라 달라지는 총 파일 수와 요청 핀 수 필드만 제외합니다. `fm_joint`는 공유 실행기 연동 확인에 사용했습니다. θ 트랙 계산 승인과는 무관합니다.

## 전체 시험 기록

`results/suite.json`에 자체 시험과 구판 시험 결과를, `results/flfofr66.json`에 별도 변이 66개의 검출 결과를 담았습니다. 전체 자체 시험과 변이를 다시 수행하는 선택형 경로는 Git 객체가 이미 모두 있는 로컬 리포를 대상으로 `python -B full_from_git.py /path/to/local/repository`입니다. 이 경로는 체크아웃과 네트워크 사용 없이 지정된 파일을 임시 사본으로 읽습니다. 이번 검토에서는 GitHub에서 대조한 사본으로 `fu_suite.py`와 `fu_mutants.py`를 돌렸습니다. 선택형 Git 로더 자체는 시험하지 않았습니다. 독립 재생 16건은 별도 리포가 필요 없습니다.
