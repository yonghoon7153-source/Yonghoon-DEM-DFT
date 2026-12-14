# GD 9차 독립 재확인 자료

대상 코드 `18b9808a245eb7503c93fb106dec9be831e666b6` · 요청문 `d6753bc96601876f376f2d9c6c0b13a9cd8c70ff` · GA 변경 `947225e97858c01a480eba54d20776bc7fe56b8b`

판정은 동봉한 codex_GD_reply 문서에 있습니다. 2단계 계산 출력은 모두 합성 자료입니다. 실제 2단계 과학 출력은 열지 않았으며 묶음에도 포함하지 않았습니다. 인계 여부는 JSON의 yes_rows와 eligible 등으로 읽습니다. 명령의 정상 종료만으로 인계가 성립하지 않습니다.

## 오프라인 검증

ZIP을 새 폴더에 풀어 실행하세요. verify.py는 표준 라이브러리로 SHA256SUMS, 주요 코드 지문, 봉인, 1단계 바이트 대조, 기록된 시험 결과를 확인합니다. replay_core.py는 일반 사용자 권한의 Linux 또는 WSL과 Bash, Git, 표준 GNU 도구, requirements.txt의 Python 라이브러리가 필요합니다. 시험 환경은 Python 3.12.3입니다. 최적화 옵션은 끄고 외부 서비스나 클러스터가 없는 환경에서 실행하세요. 실제 계산 명령이 감지되면 중단합니다.

```bash
python -B verify.py
python -B replay_core.py gd_force gd_parent gd_shell gd_cli gd_edge
python -B replay_core.py
```

마지막 명령은 앞선 5개를 포함해 32개 묶음을 각각 임시 사본에서 실행합니다. REPRODUCED는 기록된 결과와의 일치를 뜻하며 결함 재현도 포함합니다. 첫 축소본에서 fo_more가 한 번 중단되어 단독 재현했고, 시험별 사본을 분리한 최종본에서 32개 모두 다시 확인했습니다.

## 근거 탐색

- `results/gd_force.json`에서 high_control과 duplicate_after_output_write를 비교합니다. 대조군의 마지막 원자 행과 합계는 원형 그대로 남습니다. `gd_edge`는 다른 경계 문구와 후행 기록을 확인합니다.
- `results/gd_shell.json`은 §19의 111·110 블록을 모의 명령으로 실행한 결과입니다. one, three, contrib_ok는 정상 대조입니다. primary_short, contrib_primary_short, extra_atom_nat_plus_1, total_missing은 03의 중간 블록 한 곳을 바꿨습니다. resume_backup_refused는 백업 이동 실패를 모의합니다.
- `results/gd_parent.json`은 01·02 각각 25건입니다. carried는 부모에서 첫 SCF를 가져오는지, issued는 재시도 발급 여부입니다. bfail_stopped_gap에서 자식은 최초 입력부터 다시 시작합니다. bfail_loss는 부모 첫 SCF를 사용합니다. failed 문구는 판독기가 지원하는 문법을 넣은 합성 사례입니다.
- `results/ga_cli.json`과 `results/gd_cli.json`은 원본 증명 보호, 누락 인수, 파일 교체 중 오류를 검사합니다. 이름이 전달되지 않은 기존 경로는 정리 대상에 넣지 않습니다.
- ga_scf, ga_cli, ga_old는 보존본입니다. ga_retry는 판독기 지문을, ga_shell은 대상 지문과 기존 CPU 거부 기대를 갱신했습니다. 과거 시험 중 FX의 CLI 최종 기대와 일부 모의 BFGS 횟수는 기존 GA 재현본에 반영된 상태입니다.
- `pinned_files.json`은 원 검토의 파일 지문 목록입니다. offline 폴더에는 재현에 필요한 파일을 선별했습니다. blocks.txt는 §19 발췌입니다. 모의 제출 시험에는 대체 PP 파일과 그에 대응하는 모의 블록 지문을 사용합니다. 원본 지문은 별도로 확인했습니다. 축소본에서 fi_r0의 파일 수 두 항목만 비교에서 제외합니다.
- `results/suite.json`과 `results/flfofrfufxga128.json`은 원 검증의 회귀시험과 표적 변이 결과입니다. 선택 사항인 `python -B full_from_git.py /path/to/local/repo`는 해당 Git 객체가 모두 있는 로컬 저장소에서 지정된 파일만 별도로 복사해 원 검증을 반복하는 경로입니다. ZIP 자체의 오프라인 재현에는 이 경로를 쓸 필요가 없습니다.
