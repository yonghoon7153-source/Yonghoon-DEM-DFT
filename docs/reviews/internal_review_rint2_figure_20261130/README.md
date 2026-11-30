# 내부 반박 리뷰 — Rint ② 전류밀도 그림 스크립트 + 웹앱 커밋 11 개 (2026-11-30 밤 · Codex 아님)

> 리뷰어 = 독립 조수 (고친 조수의 설명 없이 diff · 코드만 · CLAUDE.md 사전 공격 ②③ 꼴) · **Codex verified 아님 · agy 판정 아님**.
> 대상 = 그림 조수 작업 트리 커밋 `cdd8d39f5..08c9affa8` (기준 `f508e3a88`) → B 반입 뒤 해시 `d11bd3571..8dda26ce5` (`cherry-pick -x` · 충돌 0 · 파일 바이트 같음 → 아래 줄 번호 그대로).
> 바뀐 파일 6: `scripts/rint2_current_density_figure.py` · `scripts/test_rint2_current_density_figure.py` · `webapp/static/js/viewer3d.js` · `webapp/test_field_joint_ref_source.py` · `webapp/test_rint2_field_json_viewer.py` · `scripts/check_all.sh`.
> 결론: **P1 0 · P2 3 · P3 9** → 실행 우선 (1저자 11-16 Q2) = P2 · P3 는 원장 '알려진 한계' (`RFIG-P201`–`P203` · `RFIG-P301`–`P304` · open) · 그림 런 (12-05 뒤 · 1저자 GO) **전에** 본 세션이 고친다 (시험 먼저).
> 재현 스크립트 = 이 폴더 `probes/` (인자 = 작업 트리 경로 · 합성 자료만 · GPU 없음).

## P2

**P2-1 · 검사 2 (단면 보존) 의 허용폭이 실침대 규모에서 의미가 없어진다** (원장 `RFIG-P201`)
- 자리: `scripts/rint2_current_density_figure.py:495-500` (`M = M_cross + … + RA + |I_bot|`, `tol = 4·γ_N·M`).  검사 4 의 `e_tol` (721 · 945) 도 같은 꼴.
- 원인: 전역 개수 N 의 γ_N 이 |L||φ| 반공간 합 (RA) 에 곱해진다 → 허용폭 ≈ N × (σ_max/σ_eff) × nz² 에 비례해 커진다.
- 재현: `python3 probes/probe_tol2.py <wt>` · `python3 probes/probe_tol3.py <wt>`
- 기대 ↔ 실제: 64×64×96 · 전도도 대비 1e5 = tol/I_bot 3.1e-2 (가운데 단면 전류를 I_bot 의 1 % 만큼 빼도 검사 2 통과) · 80×80×128 · 대비 2e6 (VGCF/AM 꼴) = tol/I_bot 0.457 (실제 오차 2.4e-8·I_bot) · 실침대 (dof 1e7 급 · nz ≈ 480 · 대비 1.9e6) 는 tol ≫ I_bot 로 어림 [추정].
- 영향: 검사 3 · 4 는 기록과의 비트 대조가 받치지만 검사 2 는 받침이 없다 — PV3-P102 로 고친 이 검사가 실침대 전자 그림에서 사실상 늘 통과한다.  그림 값 자체가 틀리게 나오지는 않는다.
- 고칠 안: r 반올림 항은 `_node_check` 처럼 행마다 γ_deg · γ_N 은 긴 합 항 (건너는 전류 · |r| · 판 항) 에만 · 또는 보정 합산 + I_bot 상대 문턱 · 대비가 큰 중간 격자에서 1 % 를 빼면 실패하는 시험을 둔다.

**P2-2 · `--no-qualify` 개발 자료가 그림과 웹앱에 표지 없이 나온다** (원장 `RFIG-P202`)
- 자리: `cmd_capture` 1386-1387 (자격 상태 = `_read.json` · `rint2_current_density.<ch>.qualification` 에만) · `section_bundle` 1093 · `render_figure` 1240 (자격 상태를 받지 않음).
- 재현: `python3 probes/probe_noqual.py <wt>`
- 기대 ↔ 실제: 기대 = '개발 자료 · 자격 미시험' 표지 · 실제 = 캡션 · SVG · 웹앱이 읽는 `field_scale` 어디에도 '자격' · 'not_run' · '개발' 글자가 없다.  시험 P5 는 자격 통과 침대와 자격 없는 침대를 한 그림에 섞어 그리고 rc 0.
- 고칠 안: 자격 상태를 단면 묶음 · `field_scale` 에 싣고, 한쪽이라도 자격이 없으면 `figure` 거부 또는 캡션 · 컬러바 부제 · `_fieldSourceNote` 에 표지.

**P2-3 · 출처 블록 · R_j,0 를 사람이 옮겨 적는다 (설계 §2-1 미구현)** (원장 `RFIG-P203`)
- 자리: `parse_provenance` 1351 · `qualify` 433 · 그림 모듈 어디에도 ladder · `runner_env_delta` 읽기가 없다.
- 설계 §2-1 = "R_j,0 = 봉인 사다리 요약에서 도구가 읽는다 · 사람이 옮겨 적지 않는다" ↔ 구현 = `--` 뒤 payload 인자와 `--bed` · `--kit` · `--env` 를 손으로.
- 숫자는 자격 시험 (σ 비트 대조) 이 지키지만 침대 이름 · 킷 · env 표지와 '보정 R_j,0 칸인지' 는 확인하지 않는다 — `--bed SBE` 에 DBE 인자 · DBE 팔 JSON 을 주면 통과 · 다른 R_j 사다리 점의 팔 JSON 과 같은 R_j 인자를 주면 통과.
- 고칠 안: 사슬 기록 · 팔 JSON 매니페스트 (킷 해시 · env 차이 · R_j,0) 와 대조 · 보정값 = 봉인 사다리 요약에서 읽음.

## P3 (원장 묶음)

| # | 내용 | 원장 |
|---|---|---|
| 1 | 시험이 감마 · 그림 픽셀을 못 잡는다 — GAMMA 1.5 변이가 세 시험 묶음 모두 통과 (`webapp/test_rint2_field_json_viewer.py:158` 은 `** 1.6` 하드코딩 · `:254` 는 뷰어 쪽 감마만 비교) · 지금 코드는 맞음 (`_rgb_image` ↔ `jet_rgb(t^1.6)` · t 20,006 점 불일치 0 · `probes/probe_rgb.py`) | `RFIG-P301` |
| 2 | 대응 검사 셋 (plate_cells · endpoint_sid · nonjunction_face · 667 · 671 · 676) 을 각각 지워도 85/85 — 같은 값으로 다시 만드는 비교는 u·v 에 항등식이라 dof → 셀 대응을 독립으로 지키는 것은 이 셋뿐 | `RFIG-P301` |
| 3 | 한 면을 간선 둘 이상이 건너는 픽스처가 없다 — 754 행 접합 간선 부호 뒤집기 변이 통과 · 평행 섬유 픽스처 독립 대조 = 다중 간선 면 3 개 차이 0 (`probes/probe_facenet.py` · 코드는 맞고 시험만 빔) | `RFIG-P301` |
| 4 | 동률 처리 — 웹앱 = 4 자리 반올림 j_top 같으면 B · 그림 = 정확한 p99.8 같으면 A → 드물게 눈금이 J_app 비만큼 다를 수 있다 | `RFIG-P302` |
| 5 | p998 모드 글자 어긋남 — 패널 캡션 'σ-공동' (`viewer3d.js:10388`) · 컬러바 제목 'σ-joint scale' (10421) ↔ 새 부제 'p99.8-max' | `RFIG-P302` |
| 6 | 옛 · 새 payload 를 p998 로 섞으면 옛 쪽이 거의 검게 — `_met` (10372) 이 j_top 없는 쪽을 σ (S/cm) 로 바꿔 j_top (A/cm²) 과 비교 → 옛 쪽 k ≈ 6e-4 (`probes/probe_fscT.py`) · 09-22 부터 있던 결함인데 새 부제가 '클리핑 없음' 을 단정 · J7 무작위 시험에 섞인 경우 없음 | `RFIG-P302` |
| 7 | 게이트 단계 수 209 → 212 · 나눔 범위 문서 | 이 커밋에서 고침 (CLAUDE.md · 인계 문서 = `1-148` · `149-162` · `163-212`) |
| 8 | 메모리 [미확인] — 포착이 U·V (항등 검사에만 씀) 와 모든 솔브 결과를 쥔다 · 실침대 메모리 안 잼 | `RFIG-P303` |
| 9 | 작은 견고성 — 이온 JSON 에도 접합 몫 줄 (0.0 % · 간선 0) · 접합 범위 문구 · `json.dump` (1402) 에 `allow_nan=False` 없음 · `--base-payload` 가 σ 칸 없는 다른 침대 payload 도 받음 · 가드 ① 은 `prof` 가 이미 코드 객체를 걸러 중복 (지워도 무해) | `RFIG-P304` |

## 통과한 확인 (리뷰어)

- ⚖ 컬러바 기준 (fscT) = 색 정규화 (sref) 의 k=1 패널 — p998 · 1C · max · A · B 모두 · 이온처럼 σ 순서와 j_top 순서가 반대인 짝도 · 두 쪽 다 옛 payload 면 옛 동작 그대로.
- 다른 화면 무변경 — 옛 payload 에서 `_fieldSourceNote` = '' · 바뀐 것은 p998 일 때의 fscT · 부제뿐.
- 변이 시험이 잡은 것: 가드 ④ (F6 · F7 · F9) · 앞 프로파일러 복원 (F3 · F9) · 위 판 부호 − (G5) · 절대 몫 = 부호 몫 (H1) · R_j = 0 축약 거부 삭제 (E7) · 자격 시험을 근사 비교로 (P4 · P7) · 천장 min · 기준 침대 선택 (O7 · R2–R4) · 뷰어 fscT · 부제 · 절대 몫 되돌리기 (J1 · J2 · J7 · S1–S3 · N2 · R3–R5) · 가드 ② · ③ 변이 = 시험 F15 · F13 이 직접.
- 그림 눈금 = 웹앱 눈금 (`focus_ticks` ↔ 뷰어 `_focusTicks` 6,017 값 같음) · JSON 꼴 = payload 꼴 (`_field_basis` 재사용 · 키 · 값 · 4 자리 · 점 값 = |J| / 장 전수 p99.8).
- NaN · 빈 장 = EMPTY_POPULATION 거부 · I_bot ≤ 0 거부 · NaN φ = 검사 1 실패 · 큰 합성 격자에서 검사 2 의 거짓 거부 없음.
- 범위 = 바뀐 파일 6 · `webapp/app.py` · 템플릿 · 봉인 · 다른 scripts 무변경 · 시험 먼저 = 고치기 전 커밋에서 실제로 실패 (그림 11/10 (모듈 없음) · 뷰어 7/13 · JSON 6/1 · 출처 82/3) · Python 3.8 (3.8.20 · numpy 1.24.4 · scipy 1.10.1) = 그림 84 + O6 N/A · 웹앱 21/0 · 7/0 · 컴파일 OK.

## [미확인]

- 실침대 (dof 4e7 급) 에서 포착의 메모리 · 시간.
- GPU 풀이가 결정적이어서 자격 시험 (σ 비트 대조) 이 실제로 통과할지.
- P2-1 의 실침대 허용폭 크기 (어림만).

## 우리 트리 재현 (메인 · 11-30 밤 · B 반입 작업 트리 = 파일 바이트 같음)

- `probes/probe_tol2.py` — (64, 64, 96) σ_hi 1e5 · tol/I_bot max 3.14e-02 · 1 % 뺌 (3 간선) → 검사 2 ok=True (리뷰어와 같음) · 5 % 뺌 → False · (48, 48, 64) 두 줄은 0.1 % 부터 False.
- `probes/probe_noqual.py` — '자격' · 'not_run' · '개발' · 'no-qualify' = 캡션 · SVG · field_scale 모두 없음 (리뷰어와 같음 · field_scale 의 'qualif' 글자 = `model_qualifier` 키 이름일 뿐) · 기록의 qualification = `{'ok': None, 'status': 'not_run', …}`.
- `probes/probe_fscT.py` — 옛 · 새 섞임 (`mixB_nofs`) = 기준 A · k(A) 0.1 인데 부제는 'case B · 클리핑 없음' (P3-6 과 같은 부류) · 동률 = B · 1C 섞임 = A.
- 메인 다시 돌림 (같은 트리): 그림 85/0 · `webapp/test_field_joint_ref_source.py` 21/0 · `webapp/test_rint2_field_json_viewer.py` 7/0 · `webapp/test_field_color_denominator.py` 9/0.
