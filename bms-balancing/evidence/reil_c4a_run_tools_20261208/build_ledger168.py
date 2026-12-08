"""원장 §168 (C4-A phase_a 실행 결과 §) — HEAD 바이트가 앞머리 · §167 의 승인 블록은 그대로 · c4env 울타리 1 회. usage: python3 -I build_ledger168.py"""
import subprocess
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
REL = "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md"
L = REPO / REL
SEC = """
## §168 C4-A phase_a 실자료 실행 결과 — 판정기 v3 `MATCH` (57 / 57) · 수동 판정 일치 · 실행 유효성 true · T_a → g3 1,454 s · 인계 55 unit · 멈춤 (결과 검토 대기 · 덧붙임 — 위 §0–§167 은 그대로)

- **무엇:** §167 의 승인 (1저자 "ㄱㄱ") 으로 실행 요청서 v2 (`cb13b1e5…`) §4 의 r0 → h1 을 한 번 했다. 첫 예상 밖 결과 0 · 재시도 0 (g3 의 push 도 1 회에 rc 0).
- **경과 (UTC · 2026-12-08 · epoch 는 같은 호스트 실시계):**

  | 단계 | 결과 | 근거 |
  |---|---|---|
  | r0–r3 읽기 경로 (a0 앞) | r0 12:47:30 · r1 `add_repo` → `read_available` (공개 저장소 · 세션의 git 프록시가 익명 읽기 제공 · 붙인 것 없음) = `public_served` · r2 12:49:08 · r3 rc 0 | `<E>/03_read_path.json` |
  | a0 · a | T_a = 1796734170 (12:49:30) · §167 + 보존 규칙 · a1 hits 0 · a2 커밋 `12653e6` | §167 |
  | r4–r12 자료 복원 | git 단계 다섯 rc 0 (12:50:00–12:50:41) · r7 의 `<git 사전 확인>` ok (원천 = local 허용 키 여섯 + command `http.proxyauthmethod` 하나 · 유효 출처 = 고정 URL · 문제 0) · 받기 = 고정 커밋 `1188c371…` · r10 · r12 ok (두 파일 이름 · 크기 · sha256 = 고정값) | `<E>/02_restore/` |
  | b 착수 | b1–b10 rc 0 · `00_start.txt` 의 sha 12 수동 대조 = §1-1 (복사본 셋 = 초안 셋 · launcher · 목록 둘 · 요청서 v2 · RES-IF1 도구 · 원장 = §167 직후 값) · b9 RES-IF1 rc 0 (8 같음) · b10 ok · 커밋 관문 b (14 파일 · 117,683 B) `8e6d1d0` (T_a + 175 s) | `<E>/00_*` · `02_*` |
  | c1 띄움 | launch_epoch 1796734354 · S0 = 1796734354.28 (12:52:34 · T_a + 184 s ≤ 5,400) · 단계 기한 = S0 + 28,800 (20:52:34) ≤ T_end − R | `07_phase_a.outer_start.json` |
  | c2 감시 | 호출 1 회 · 반환 0 `published` (관측 13:10:01.99 · waited 1,040 s) · launcher 끝 1796735398.30 (S0 + 1,044 s) · 셸 도구의 배경 실행 끝 알림 · 반환 0 확인 (수동 판정만의 항목) | `07_phase_a.watch*.json` |
  | c3 잔류 | 살아 있는 것 0 · 오류 0 · `sid_error` null → c4–c6 없음 | `07_phase_a.leftover_1.json` |
  | c7 판정기 v3 | verdict `MATCH` · 항목 57 · failed [] | `07_phase_a.judge.json` |
  | 수동 판정 | 원파일에서 따로 23 항목 일치 (§5-4 의 기산점 · 시작 · 끝 · 반환 · 없어야 할 것 · stdout 요약 · 감시 사슬 · 잔류 · meta 의 stage 여섯 항 · child · HEAD 시작 = 끝 · END_RECORD 유효성 · STORE_A sha · run/ 열둘) | 이 § |
  | 커밋 관문 c | 29 파일 · 45,726,537 B (파일 하나 최대 `run/STORE_A.json` 13,224,168 B · `07_phase_a.stderr.log` 9,526,048 B) · 비밀 hits 0 · `257ef74` | §7-1 |
  | g | g0 사후 RES-IF1 rc 0 (8 같음) · g1 `06_end.json` (`end_written` true · 판정 MATCH) · 커밋 관문 g (5 파일) `71f23dc` · g3 시도 1 `push_rc=0` · return_epoch 1796735624 (T_a + 1,454 s ≤ 36,000 · 예산 준수) | `08_*` · `06_end.json` |
  | h1 사후 교차 확인 | ok — ① `END_RECORD.validity.valid` true · reasons [] ② `section_sha256` 가 HEADER · IDENTITY **둘 다 있고** launcher precheck · 판정기 `now` · a 커밋 원장에서 자른 §167 원문과 모두 `995faa45…` ③ STORE_A 있음 · 게시 ok · sha = 바이트 · 인계 55 unit 모두 마지막 사건 `phase_a_complete` ④ `t_a0 − S0` 상한 15.73 s (`basis` `upper_bound` = 증명 · 추정 0.88 s · `order_ok` true · 준비 14.85 s) | `09_postrun.json` |
  | 커밋 관문 r | `08_g3_return_1.txt` · `09_postrun.json` · `cd650f0` | — |

- **실행 유효성:** true — 판정기 `execution_validity` (MATCH) · 수동 판정 · run-a `END_RECORD.validity.valid` true (reasons []) · launcher_a 의 단계 complete (여섯 항 모두 true · child rc 0 · 시간 초과 0 · 그룹 empty · HEAD 시작 = 끝 `8e6d1d07…`).
- **실험 결과 (판정하지 않고 적는다 · v4 §5-1):** 계획 77 unit · 9,856 run 가운데 **실행 7,040 run** (`run_states` COMPLETED 7,040) · **실행하지 않음 22 unit (2,816 run) — 모두 `NOT_RUN:ENDPOINT_GATE`** (`J_Vs|A0|0–10` · `J_Vs|A1|0–10` · 사유 "P0 끝점 수용 아님 → 그 셀 H4 UNFIT (부속 A §4-3) — 적용 가능성 실패이지 반증이 아니다") · 전역 중지 0 · persistent stop null · 사후 검사 실패 0 · wave 12 · unit 분류 완료 55 · 착수 뒤 중단 0 · 미착수 0 · P5 판정 55 모두 `WITHIN_900` · 측정 구간 t_run0 → t_rec0 = 1,024.96 s (측정 마감 25,800 s 의 약 4 %) · 준비 초과 없음. 인계 목록 55 unit (제외 0) 은 **기록만** — C4-B 의 문을 열지 않는다 (별도 승인).
- **밝힐 것:**
  1. 같은 읽기 전용 검사를 출력 확인 때문에 두 번 불렀다: 커밋 관문 b 의 x5 · 커밋 관문 c 의 x1 (둘 다 결과 같음 · 쓰기 0). g 와 r 의 관문부터는 한 번씩만 불러 출력을 잡았다.
  2. 수동 판정의 내 검사 줄 하나가 meta 의 여섯 항을 `stage` 바로 아래에서 찾아 거짓으로 나왔다 — 실제 위치 `stage.terms` 에서 다시 읽어 여섯 항 모두 true (기록 · 판정기와 일치).
  3. g3 뒤에 HEAD = origin 을 확인하려고 `git fetch` · `rev-parse` 를 한 번 더 했다 (읽기 · 고정 줄 밖 · 예산 판단은 g3 의 반환 기록).
  4. r1 의 도구가 clone 명령과 콜론 이름 확인 (`find . -maxdepth 1 -name '*:*'`) 을 권했다 — 둘 다 하지 않았다 (요청서 §5-1 · 받기는 r5–r9 의 고정 줄). `<R>/git` 은 r4 가 만든 빈 폴더 안에 r5 가 새로 만든 저장소이고 URL 은 `https://` 꼴이다.
  5. 단계가 S0 + 1,044 s 에 끝났다 — 요청서의 "기대 경과 약 7.5–8 h" 는 추정이었고 (보증 아님 · §9 "단계가 기한보다 일찍 끝나면"), 실제로는 22 unit 이 끝점 관문에서 빠지고 나머지 run 이 빨리 끝났다. 예산 · 판정에는 영향 없음.
  6. 자식 stderr 는 numpy `RuntimeWarning` (np.gradient 의 0 나눗셈) 이 대부분 — 9,526,048 B (U5 (가) · 상한 없음 · 커밋 관문 안).
  7. 실행에 쓴 SP 의 도구는 커밋하지 않았다 — `SP/c4a_run/expand.py` (4,971 B · `aa584ab2359fc50547b5dc5c9504ce86a637da7102bc15291fd4e68290e67fb2`) · `SP/c4a_run/build_ledger167.py` (6,572 B · `3ba018303dc9010cbc6c69a0e1036122939de900759d1bbef8619f7ff1139ae4`) · 커밋 목록 `list_b` `1b01ee7b…` · `list_c` `802ea02c…` · `list_g` `dec32738…`.
  8. 이 § 를 덧붙여 §167 원문의 끝에 빈 줄이 더해졌다 (요청서 §10 의 12) — §167 의 재절단은 a 커밋 `12653e6` 의 원장 바이트에서 한다 (그 sha = `15c698c9…` · §167 원문 `995faa45…`).
- **증거:** `evidence/reil_c4a_20261208/` — 50 파일 (b 14 · c 29 · g 5 · r 2) · 커밋 `cd650f0` 의 tree `a0e845ce621397e4a1073fa90a7c117325673942`.
- **다음:** 결과 검토 발송 (요청 ID `REIL-C4A-RUN-RESULT` · 발송문 `docs/REIL_C4A_RUN_RESULT_SEND_20261208.md` · 받는 창은 1저자가 정한다) → 회신 대조 → 1저자 수용. C4-B 승인 0 · COMSOL 보류 그대로. **여기서 멈춘다.**
"""


def main():
    head = subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:{REL}"], capture_output=True, check=True).stdout
    assert L.read_bytes() == head, "작업 파일이 HEAD 와 다르다"
    hs = head.decode("utf-8")
    assert head.endswith(b"```\n") and "## §168" not in hs and "## §167" in hs
    assert "```" not in SEC
    with open(L, "ab") as f:
        f.write(SEC.encode("utf-8"))
    after = L.read_bytes()
    assert after == head + SEC.encode("utf-8")
    t = after.decode("utf-8")
    assert t.count("```c4env-reseal-approval") == 1 and t.count("```c4a-approval") == hs.count("```c4a-approval")
    print("ok", len(head), "->", len(after))


if __name__ == "__main__":
    main()
