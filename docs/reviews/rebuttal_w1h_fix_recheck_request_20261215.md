# 좁은 재확인 요청 (Codex · agy 두 창) — 수영 3D Wave 1H 도구 v0.2 + 등록 §8-A (W1H-FIX-RECHECK-1215)

- 리뷰 핀 = 첫 프롬프트에 적은 커밋 (이 요청서가 든 커밋 · 가지 claude/stoic-knuth-NObVQ-backup).
- **요청 ID** = W1H-FIX-RECHECK-1215 · **지난 회차** = W1H-PREREG-1215 (리뷰 핀 `4d88d1f3b` · 요청서 `docs/reviews/rebuttal_w1h_prereg_request_20261215.md` · 판정 `docs/reviews/codex_review_w1h_prereg_20261215.md` · `docs/reviews/agy_review_w1h_prereg_20261215.md` · 대조표 `docs/reviews/rebuttal_compare_w1hprereg_20261215.md`).
- **고친 것** (본 세션 조수 · 시험 먼저):
  - 시험 `b482114af` — 두 창 반례 시험 20 개 (test_18–37).  v0.1 도구에서 41 중 실패 13 · 오류 7 · 건너뜀 1.
  - 도구 v0.2 `3d3d557cd` — `scripts/suyoung_3d_wave1h.py` sha256 `6da7bd138141117c24c1752ad7d36500244c0d981463a25d6e2b36236d0a852e` (v0.1 = `c19de044…`).  40 통과 + 건너뜀 1 (`W1H_HEAVY=1` 이면 41/41) · Python 3.11.18 / NumPy 2.4.6 과 3.10.20 / 1.26.4 (서버 판) 둘 다 · 동결 1G 시험 20/20.
  - 등록 §8-A `501ce691a` — '발사 뒤 · 결과 전 개정' (원문 줄 무변경 · 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위 무변경 · P3 문구).
- **지금 상황**: GPU 두 팔은 서버에서 도는 중 (결과 0 건 · 14c 결과 파일을 연 사람 없음) · 옛 판 후처리 · 평가 잡 셋은 보류 · 옛 판 12c 재계산 둘은 격리.  이 재확인이 GO 면 CPU 단계를 v0.2 한 판으로 다시 낸다 (서버 블록 v0.2 · 리포 밖).
- **반박 창** = Codex · agy 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 열어 보지 않는다 (독립 · 지난 회차 판정은 배경으로 읽어도 됨) · agy = Antigravity 표지.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 각 창의 **자기 P1** (Codex H-P101–P104 · agy P1-01–03) 이 v0.2 · §8-A 로 닫혔는가 — 닫힘 · 부분 · 열림 | 다른 창 지적의 처분 |
| v0.2 가 **새것을 들여왔는가** (정상 입력 거부 · 판정표 · 우선순위 변화 · 동결 함수 우회 · 결과 전 열람 경계 위반) | GPU 두 팔 · 서버 블록 v0.2 실행 · 실제 상태 파일 (리포 밖) |
| 남긴 P2 · P3 (아래 §2) 의 처분이 받아들일 만한가 | 문턱 · 정의 · 판정표 (1저자 결정 · 바꾸지 않음) |

## 1. 지적 → 고친 자리

| 원장 ID (원래 번호) | 무엇 | 고친 자리 |
|---|---|---|
| W1HPC-P101 (H-P101) | 행 모순 (저장 φ · σ 구간 ↔ τ²) | v0.2 · 시험 test_18–37 가운데 해당 반례 |
| W1HPC-P102 (H-P102) | 중복 키 · 필수 칸 누락 | v0.2 엄격 loader (모든 깊이 중복 키 거부) · 필수 칸 = TECH |
| W1HPC-P103 (H-P103) | 마찰 셋 · 격자 · 층 수 | v0.2 공통 칸 전수 대조 · 등록 280 × 280 · NPZ 원정밀도 층 수 |
| W1HPC-P104 (H-P104) | 팔 · 판본 신원 | v0.2 기대 지문 필수 · 이름 · 시드 · 패킹 · 정수 격자 등록부 결속 · 두 시드 지문 다름 · 출처 (arm · rc · 전후 해시 · 크기 · 도구 · 생산자) 대조 · 계산 전 거부 |
| W1HPA-P101 (P1-01) | 14c 격자 검증 | 위 H-P103 과 같은 자리 |
| W1HPA-P102 (P1-02) | pins · provenance · rc · arm | 위 H-P104 와 같은 자리 |
| W1HPA-P103 (P1-03) · W1HPC-P204 (H-P204) | 열람 경계 · 이미 도는 CPU 단계 | 등록 §8-A |
| W1HPA-P202 · P203 · P204 · P205 | c1r 상태 · 경로 누출 · 계산 중 삭제 · 위생 · damp/mu/arch · 같은 상태 파일 · NPZ 미지정 | v0.2 |
| W1HPC-P301 · W1HPA-P301–P304 | 문구 · 표기 | 등록 §8-A |

- 요청자가 v0.2 로 두 창 증거를 다시 돌린 결과 (리포 밖 사본 · 요청자 보고): Codex probe 64 경우 가운데 22 경우가 모두 거부 쪽으로 (TECH 또는 계산 전 거부) · 정상 기준선 GO/GO 그대로 · 두 번 돌린 출력 바이트 같음.  agy verify (경로 · 도구 지문 핀을 고친 사본) = `VERIFY_W1H_PREREG_ALL_OK` · CE1–CE7 · CE10 · CE11 · CE13 · CE14 가 거부 · 표지 쪽으로 · CE8 · CE9 (VRAM) 그대로.  변이 57 가운데 51 잡힘 · 남은 6 = 다른 관문이 같은 반례를 잡는 중복.

## 2. 남긴 것 (알려진 한계 · 처분)

| 원장 ID | 처분 |
|---|---|
| W1HPC-P201 | NPZ 미지정 = PARTIAL_OK 표지 (고침) · 실패한 재실행 뒤 이전 성공 파일 = 블록 v0.2 (새 post_v02 · afterok) 로 막음 → 부분 |
| W1HPC-P202 · W1HPA-P201 | VRAM 사전 점검 코드 무변경 · 등록 §8-A A-3 문구 한정 (두 GPU 잡 이미 통과) |
| W1HPC-P203 | 경로 누출 고침 · Windows 이식 그대로 → 부분 |
| W1HPA-P206 | 블록 · CUDA 14c 커널 = 서버 첫 실행 [미확인] |
| SELF-240 (새 · 조수 관찰) | 평가 출력이 TECH_ERROR 여도 두 시드 비교 수치를 담음 (v0.1 · v0.2 같음) — 지금은 블록 README 의 한 줄 명령 (판정 · 사유 코드만) 으로 대신 · 고칠지 = 다음 판 |
| (판정표 그대로) | 음수 KE = SCIENTIFIC_HOLD (등록이 TECH 로 정한 것은 없음 · 비유한뿐) |

## 3. 돌릴 명령 (서버 없이)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                 # 40 통과 + 1 건너뜀 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py     # 41/41
python3 scripts/test_suyoung_3d_wave1g.py                 # 20/20
python3 scripts/suyoung_3d_wave1h.py --check-w1h
sha256sum scripts/suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
git diff --stat 4d88d1f3b HEAD -- scripts docs/data   # 바뀐 코드 = scripts/suyoung_3d_wave1h.py · 그 시험뿐이어야 함
```

## 4. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 잠긴 생산자 · 동결 1G 도구 · 봉인 자료 0 바이트 무변경.
- 열지 말 것 (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).
