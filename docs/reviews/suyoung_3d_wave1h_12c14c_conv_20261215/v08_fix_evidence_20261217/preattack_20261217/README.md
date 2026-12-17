# W1H 도구 v0.8 독립 사전 공격 — 원자료 (12-17 · 개발 자료 · 판정 아님)

- **무엇**: Codex 요청 전에 독립 조수가 v0.8 (`39a1518eb` 고침 · `09c033b4b` 시험 먼저 · `7672602ca` 등록 A-11) 을 v0.7 (`55fb4ba53`) 과 나란히 공격한 기록이다.  대상 트리 = `def215969` (분리 HEAD · 추적 파일 변경 0).  조수는 판정을 고친 사람 README · 커밋 본문을 읽기 **전에** 정했다 (`out/judgments_before_readme.txt`).
- **결론** (보고 원문 = `REPORT.md`): CLI 경로 새 P1 0 · 직접 API 새 P1 0 · 새 P2 0 · P3 8.  CLI 44 사례가 v0.7 과 판 · sha 줄 말고 바이트 같다.  독립 변이 37 개 중 35 개가 잡혔다.
- **원장 대응** (보고의 PA8-NN → 원장 ID):

| 보고 | 원장 | 처분 (12-17) |
|---|---|---|
| PA8-01 | `W1HLP-P301` | 증거 README §2 FIX-2 행 ⛔ (A-11 에는 그 주장이 없음).  도구 안 설명 문장은 그대로 둠 (도구 sha 를 지키려고) → 열림 (알려진 한계) |
| PA8-02 | `W1HLP-P302` | 증거 README §7 ⛔ · A-11 의 거부 코드 고침 (`manifest:manifest_tool_mismatch`) |
| PA8-03 | `W1HLP-P303` | 증거 README §3 표 한 행 · A-11 에 '바뀌는 사례' 추가 (직접 API TECH → GO · 같은 글자의 보통 기록과 같은 판정) |
| PA8-04 | `W1HLP-P304` | 증거 README §6 ⛔ · A-11 한정 문장 (입구 사본 = 짝 그물 밖 · 메모리) → 열림 (알려진 한계 · 고칠지 = Codex 판정 뒤) |
| PA8-05 | `W1HLP-P305` | 증거 README §8-1 · A-11 한정 문장 (입구 사본 = 스냅숏 아님 · v0.7 과 같음) → 열림 (알려진 한계) |
| PA8-06 | `W1HLP-P306` | 증거 README §8-1 (`--help` 머리글 = v0.7) → 열림 (알려진 한계 · 도구 안 바꿈) |
| PA8-07 | `W1HLP-P307` | 증거 README §8-1 (시험이 못 잡는 변이 M31 · M32) → 열림 (알려진 한계) |
| PA8-08 | `W1HLP-P308` | A-11 DOC-1 ① 에 '두 스트림 다 닫힘 = 기록 없이 rc 2' 추가 |

- **들어 있는 것**: `REPORT.md` (보고 원문) · `scripts/` (공격 · 대조 · 변이 · 하네스 복사 스크립트) · `out/` (시험 로그 · 직접 API 출력 `api_*.jsonl` · 변이 결과 `mutants*.jsonl` · 메모리 측정 `dag_probe_*.txt` · 분류기 그물 `net_probe_*.txt` · 고친 사람 하네스 복사본 출력 `evid_v07/` · `evid_v08/` · CLI 사례 `cli_cases/`).
- **뺀 것**: CLI 사례의 입력 고정물 (`out/cli_cases/<판>/<사례>/root/`) · `*.npz` · 두 판 트리 사본 (`trees/` · `git archive` 로 다시 만들 수 있음) · `tmp/`.
- ⚠ **`out/cli_cases/` 의 입력은 합성 시험 고정물이다** — 실제 14c 결과 · 서버 산출물 · `post_v07/` 가 아니다.  사례 폴더 안 런 이름 (`w1h_m3_…_14c_s101` 꼴) 은 공식 이름 꼴을 흉내 낸 것이고, `out.json` · `detail.json` 의 숫자도 합성 값이다.
- ⚠ **경로**: `REPORT.md` · `scripts/` 의 `/tmp/claude-0/s/…/w1h_v08_preattack_out` (`$O`) 는 이 컨테이너의 scratch 이고 사라진다.  리포 안 사본 = 이 폴더 (`$O/out` → `out/` · `$O/scripts` → `scripts/`).  스크립트를 다시 돌리려면 `$O/trees/{v07,v08}` 를 `git archive 55fb4ba53 scripts` · `git archive def215969 scripts` 로 다시 풀고 `docs` 를 리포 docs 로 잇는다 (`REPORT.md` §5).
- 보고 §6 의 정정 (count · trace 하네스가 v07 사본에서도 v0.8 도구를 읽은 것) 은 판정을 바꾸지 않는다 — Codex 저장 v0.7 출력과 대조해 같은 결론을 냈다.
- 서버 · GPU · 망 접속 0 · 14c 결과 열람 0 · 원장 · 진행 기록 쓰기 0 (조수 몫 아님).
