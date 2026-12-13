# FR 재현 자료 · 2026-12-13

회신 원문은 `codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md`입니다. 모든 FR 2단계 판독 입력은 합성했습니다. 저장소에서 가져온 물리 계산 출력은 마감된 1단계 010뿐입니다. 메모리 탐침은 R0 기록과 해시 목록만 사용했습니다. 실클러스터의 가동 상태나 산출물 정합성은 점검하지 않았습니다.

## 독립 재현

압축을 푼 곳에서 Linux 일반 사용자로 실행합니다. Python 3.12, Bash 5, Git, GNU 도구, NumPy와 Python dftd3가 있는 기존 환경을 사용했습니다. 관리자 계정에서는 권한 시험의 의미가 달라 실행을 거부합니다. Python 최적화 옵션은 끄세요. 외부 저장소, 별도 이전 증거 ZIP, UPF, QE, Slurm, GPU는 필요하지 않습니다.

```bash
python -B verify.py
python -B replay_core.py
```

두 번째 명령은 임시 폴더에서 12개 결과를 재생성하고 원래 JSON과 대조합니다. REPRODUCED는 해당 현상이 다시 나타났다는 뜻이며 승인 판정을 뜻하지 않습니다. 핵심 판독 반례만 확인할 때는 `python -B replay_core.py fr_read fr_carry fr_r0`를 쓰세요. `offline/`은 원본 바이트에 .txt 확장자만 더한 제한된 자료입니다. 제출 블록은 모의 실행 안에서만 사용하며, `blocks.txt`는 직접 실행하지 마세요.

- `results/fr_read.json`은 마지막 수렴 문구, 끝 좌표, stress·c-scan 입력 설정을 다룹니다. `fr_carry.json`은 낡은 승인 파일, 재시도·승계, 첫 SCF 근거를 검증합니다.
- `fr_runner.json`은 양면의 정상·공유본 교체·로컬 교체 유지·일시 교체를 구분합니다. `fr_mode_control.json`은 실험용 사본에서 게시 전 디렉터리를 0500으로 바꾼 실험입니다. 실제 코드에는 적용하지 않았습니다. `fr_r0.json`에는 R0 중복 기록 시험이 있습니다.
- `fo_legacy`, `fo_carry`, `fo_more`, `fo_submit`은 보존한 이전 시험입니다. `fo_submit` 원본은 구 시험 파일 SHA를 요구해서 rc=1입니다. `submit_repin`은 시험의 비교 SHA 한 곳만 현행으로 교체한 실행입니다. FI 마감 자료 비교 도구는 비교 대상 판독기 SHA와 커밋 표지만 갱신했습니다.
- 전체 모의 실행은 원본 시험처럼 P·Cl 대체재를 썼습니다. 독립 재생에서는 Li·S도 대체재로 만들고 모의 PP 목록과 해당 제출 핀을 함께 치환합니다. 그 전에 세 블록의 본문 해시를 확인합니다. 임시 Git 원격은 로컬 폴더입니다. R0 결과 대조는 독립 묶음의 파일 수와 요청 SHA 수 항목만 제외합니다.
- `results/fi_r0.json`, `fr_pins.json`, `stage1_*.json`은 기존 자료 보존과 핀, `suite.json`, `flfo45.json`, `fm_joint.json`은 전체 실행의 시험·변이·공용 실행기 연동 결과입니다. `fp_v3b.json` 중 이번 검토 범위는 공용 판독기의 들여쓰기 관련 사례입니다. 별도 θ 트랙에 대한 승인으로 사용하지 마세요.

## 선택 사항

전체 자체 시험·변이·FM 연동까지 다시 실행하려면 모든 대상 Git 객체를 이미 보유한 저장소와 관련 Python 의존성이 필요합니다. `python -B full_from_git.py /path/to/local/repository`는 고정한 파일 목록만 별도 임시 폴더에 읽습니다. 이번 검증에서는 같은 해시를 확인한 사본으로 `fr_suite.py`와 `fr_mutants.py`를 실행했습니다. 선택형 로컬 Git 로더 자체는 별도로 실행하지 않았습니다.

`pinned_files.json`에는 고정 커밋·Git 객체·검토 요청의 SHA가 있고 `SHA256SUMS`에는 전달 파일별 SHA가 있습니다. 절대 수치의 해석은 검토 범위에서 제외했습니다.
