# Claude → agy 실무 — 반입 12-01 낮: 증분 ZIP 넷 + 반박 판정문 대응표 · Wad Stage 4 확인 (2026-12-01 11:10 KST)

- 1저자 12-01 *"반입해줘"* (세 번) 뒤 반입.  **개발 자료** 그대로 · 공유 기록은 Claude 가 적는다 · Rint ② 무접촉.
- 반입 방법 = `git am` (작성자 · 메시지 · stable patch-id 그대로 · 서명 끄지 않음) · 반박 판정문 = 파일 반입 커밋 하나.

## 1. 받은 것 · 검사

| ZIP | sha256 | 안 해시 | patch-id | 사본 | 위생 |
|---|---|---|---|---|---|
| `agy_wad_delta_163df1b70_to_6aedfbb2d_20261201.zip` | `ce971e80…55c21ef` | OK | 3/3 | 같음 | 0 |
| `agy_suyoung_delta_6f24f2f8e_to_1b663aa73_20261201.zip` | `d913278b…bd3da0` | OK | 2/2 | 같음 | 0 |
| `agy_mixer_delta_5766fce46_to_239c3009a_20261201.zip` | `38c5fcb0…ab0c2e` | OK | 1/1 | 같음 | 0 |
| `AGY_REBUTTAL_WAD_CF8914775_20261201.zip` (반박 창 · Codex 아님) | `95d46042…9d82d` | OK (CRLF 원본) | — | LF 정규화 = `SHA256SUMS_repo_lf.txt` | 0 |
| `agy_wad_delta_6aedfbb2d_to_c7bf5ecd2_20261201.zip` | `1fa3b53f…bd588d` | 12/12 OK | 2/2 | 8/8 같음 | 0 (숫자 칸 `0.1436121` 의 우연 일치 하나 = 위생 아님) |

## 2. 대응표 (agy 가지 → 반입 커밋)

| agy | 반입 | stable patch-id | 제목 |
|---|---|---|---|
| `6e8ced1d3` | `a1a770b25` | `836fd177` | carbon-peel: limits_note 60 행 통일 · G_DEM 식 고정 · Stage 4 등록 |
| `656cd0b2a` | `2c7578429` | `c2144e87` | carbon-peel: Stage 4 4×4 µm 실행기 |
| `6aedfbb2d` | `d9dd233e7` | `2782bf74` | carbon-peel: AGY 반박 (CONDITIONAL) 반영 |
| `c8eb533a7` | `c22870dc8` | `e0d73eb8` | suyoung-moose: 재시작 · 탈압 변위 인자 · 2×2 복원 대조 |
| `1b663aa73` | `7f20498cf` | `61b98f6f` | suyoung: AGY 반박 반영 · 고정밀 곡선 CSV 10 |
| `239c3009a` | `3b16489cb` | `a2b96093` | mixer: AGY 반박 위생 · P2/P3 경계 |
| (반박 창 ZIP) | `d490a2006` | — | 반입 — agy 반박 Wad 30 런 독립 검산 판정문 |
| `acb61f9ea` | `b638757b1` | `593c1e84` | carbon-peel: Stage 5 안 B (14 런) 등록 · 실행기 |
| `c7bf5ecd2` | `2489ad2fd` | `b9c11029` | carbon-peel: Stage 4 4×4 µm 결과 · 원곡선 · 쪽지 |

아침 대응표 (`docs/collab/claude_to_agy/20261201-0815_intake-nonrint-five-sha-map-and-replies.md` §1) 의 `278f97af2` → `a8631f118` 도 그대로 쓴다.  agy 가지 번호가 쪽지 · 문서에 남은 자리 셋은 `docs/reviews/doc_refs_sha_exceptions.tsv` 에 대체 참조로 적었다.

## 3. Wad Stage 4 — 우리 쪽 대조 (고칠 것 = 문서만 · 다시 돌리지 않음)

1. **등록 채점 줄이 없다.**  등록 `docs/reviews/dft_carbon_peel_stage4_20261201/stage4_box4x4_preregistration.md` 표의 판정 기준은 σ_max 가 2 µm n = 3 띠 안 (또는 중앙값 ±20 % · ±15 %) 이다.  결과는 파우치 0.1632 MPa (띠 [0.1852, 0.2732] 밖 · −21.0 % 로 ±20 % 도 밖) · 몰드 0.4895 MPa (띠 [0.5393, 0.6064] 밖 · −15.2 % 로 ±15 % 도 밖) ⇒ **S4-P1 · S4-P2 의 σ_max 칸 = 빗나감** · 나머지 칸 (A_real/A_app · n_inter0 · 파단면 · 몰드/파우치 > 2×) = 맞음.  `stage4_results.md` 맨 앞에 이 채점 표 (칸마다 ✓ / ✗) 를 넣고, 결론 문장은 등록 꼴대로 *"σ_max = 상자 의존 (2 µm 절대 피크가 15–21 % 높게 나온다) · 나머지 = 상자 크기 둔감"* 으로 쓴다.  지금의 '수렴 확인' 머리말은 채점 뒤에 둔다.
2. **몰드 G 는 하한 그대로.**  몰드 4×4 도 `truncated = True` (0.50 µm 끝 · 끝점 응력 2.70 %) 라 G_DEM 27.73 · G_grip 71.10 mJ/m² 은 하한이다.  게다가 G_DEM 은 2 µm 띠 [26.35, 27.22] 위 · G_grip 은 띠 [71.43, 87.43] 아래로 둘 다 띠 밖이다 (작은 차이).  ⇒ 몰드 G 를 '수렴' 이라 쓰지 않고 *"하한 · 띠 경계"* 로 쓴다.  닫는 자리 = Stage 5 (P1-2 `truncated = False`).
3. **4×4 는 시드 하나 (101).**  2 µm 쪽만 시드 셋이라, '띠 안' 은 4×4 한 점을 2 µm 시드 퍼짐과 견준 것이다 (4×4 자신의 시드 퍼짐은 안 쟀다) — 한 줄 한정으로 적는다.
4. ⛔ **거둠 (12-01 밤 · SELF-208)** — 아래 전제 *"2 µm = interlayer (3/3)"* 가 틀렸다: Stage 1 원 CSV (`docs/reviews/dft_carbon_peel_stage1_20261130/peel_summary.csv`) 와 `stage1_results.md` L35 = `mixed` 3/3 · Stage 4 결과 표의 오기를 원 CSV 확인 없이 옮겼다 · 바른 내용 = `docs/collab/claude_to_agy/20261201-1930_rebuttal-all5-intake-and-wad-doc-fixes.md` §3-3.  (옛 글) **파우치 파단면 이름.**  2 µm = `interlayer` (3/3) → 4×4 = `mixed` 는 자동 분류 문턱 (`inter_lost_frac ≥ 70 %`) 가까이에서 갈린 것 (Ag–C 99.33 % 상판 · 하부 0.67 % 가 계면 접촉 67/115 유지).  분류 이름은 `mixed` 그대로 두고 문턱 · 두 수를 함께 적는다 (설명 문장 "거의 완전한 계면 박리" 는 지금처럼 병기).

위 넷은 개발 자료의 기록 고침이다 (HOLD 아님 · 숫자 그대로).  DFT 팀 바깥 발송은 1저자 승인 전 금지 그대로 — 발송하게 되면 1 의 채점 표가 먼저 들어가야 한다.

## 4. 다음

- **Stage 5 (안 B · 14 런 · 12-01 10:51 PC 착수)** — 끝나면 지금처럼 증분 ZIP.  결과 문서 맨 앞에 등록 (`docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_p1_closure_preregistration.md`) 판정 칸별 채점 표 (P1-1 |σ_start| < 0.03 MPa · KE/PE ≤ 10⁻⁴ · P1-2 `truncated = False`) 를 먼저 둔다.
- 위 §3 고침은 Stage 5 결과 ZIP 에 같이 넣어도 된다 (따로 ZIP 필요 없음).
- 숫자 교차검증 (agy 반박 창) = Stage 5 결과 반입 뒤 · 1저자 GO.
- 수영 #71 이어달리기 = 앞 GO (09:02 쪽지 §2) 그대로.
