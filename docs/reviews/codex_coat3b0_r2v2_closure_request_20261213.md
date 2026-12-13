# Codex 독립 초소형 재확인 요청서 — `COAT3B0-R2V2-1213` (직전 `COAT3B0-RES-R2-1213` 부분 A 봉인 `GO` 무변경 보존 + 부분 B `v3.1` 잔여 P1 2건 `B-01` · `B-02` 및 P2 2건 `A-01` · `B-03` 전수 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-RES-R2-1213` (**부분 A 봉인 GO [`3B0_HOLD` 유지] / 부분 B 시험 우선 구현 HOLD**, `P1 = 2 [B-01, B-02]` · `P2 = 2 [A-01, B-03]`, 커밋 `#143` a2894c4adc6218460174904c71a71c30a8cf9f4a, stable patch-id 10c4b06a5788199120269e1e1c95171e90ce106b 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"`
- **심사 범위 (초소형 부분 B 재확인)**:
  - **이미 `GO` 인 부분 A (`docs/data/coating_stage3b0_20261213/` 11파일)**: **0바이트 무변경 보존 확인**.
  - **판정 대상**: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.1`, 커밋 `#144` 에서 개정) 의 `B-01` · `B-02` · `A-01` · `B-03` 및 R6 시험 보완 3건 폐쇄 여부 및 **Stage 3B-0 r2 시험 우선 구현 착수 적합성 (`GO` / `HOLD`)**.
  - **비대상**: 신규 7원판 생산 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 실행 0건 · 원격 접속 0건).

---

## 1. 변경 요약 및 잠금 파일 0바이트 무변경

- **변경 파일**: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.0 → v3.1`), 본 요청서, 및 43번째 UTC 메모 (문서 3건만 변경 · 코드 0바이트 변경).
- **0바이트 무변경 확인 대상**: `docs/data/coating_stage3b0_20261213/` (11파일 전부), 상류 7핀, `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2), `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31), `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6), `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c), 선행 봉인 3트리, Wave 1F/1G 자산, 공유 기록 3종.

---

## 2. 초소형 검증 항목 (`V1`–`V4`)

1. **`V1` (`B-01` [P1] · 단일점 반올림 제거 및 비침습 관측 경로)**:
   - `v3.1` §2-1 · §2-3 · §3-1 · §4 (`T_3B0R2_2/3`) 에서 최종 `DWELL` 원판별 양의 `J` 를 가진 **서로 다른 극각 방향 수 `n_dir_d < 2` 이면 `L_c_jn_corrected_per_disk[d] = 0.0`** (임의 길이 하한 없음), **`n_dir_d ≥ 2` 이면 기준 방향 `φ_0` 를 먼저 뺀 원형 중심화 가중 분산으로 계산**, 원시 호(`*_raw`) · 지지 방향 수(`n_distinct_am_dir_dwell_end_per_disk`) · 보정 호(`L_c_jn_corrected_*`) 3종 분리 보존, 보정값으로부터 `L_c_jn_corrected_total` · `S_pinched` · `n_pinched_dwell_end` · `u_el_pinched_release_start` · `Lambda_*_pinched_el` 재산출(θ 분자 전체 반응각 길이 명시 · 빈 집합/0분모 `None` · `W_ad=0` 양의 분모 `0.0`), 및 잠긴 `coating_mpm_stage3a/3b.py` 0바이트 무변경 비침습 관측 경로(SHA-256 핀 검증 후 `compute_lc_jn` · `project_top_blade_unilateral` 비변형 래퍼)가 모호성 없이 잠겼는지 검증하라.
   - 직전 `B-01` 합성 반례(`support.py` 단일점 `1.50e-18`, 단일점+실제 폭 혼합 원판 분모 4배 왜곡, 동일 방향 2마디)가 `v3.1` 규약에서 정확히 `0.0` · `n_pinched = 0` · 분모 무왜곡으로 해소됨을 확인하라.
2. **`V2` (`B-02` [P1] · 종합 잔차 일치식 및 r2 단계표 검증기 일치)**:
   - `v3.1` §2-1 · §3-1 (`G3B0-R2-L`) · §4 (`T_3B0R2_4`) 에서 모호한 `1e-15` 표현을 제거하고 동결 `_verify_finite_gl` (`coating_mpm_stage3b.py:2243–2249`) 의 실제 양방향 상대식 **`|a − m| ≤ 1e-12 · max(|a|, |m|)`** 과 세 변조 기대값(`m ± 8e-16` FAIL · `m·(1+1e-13)` PASS · `m·(1+2e-12)` FAIL)을 정확히 고정했는지, 그리고 r2 전용 `_verify_arm_spec_and_ledger_r2` (`build_stage3b_r2_phases`, `T_TOTAL_STAGE3B_R2`, `y_b_end_snap = 0.4400` 명시 전달) 가 구 v2.3 시간표와의 상호 오입력을 차단하도록 명시했는지 검증하라.
3. **`V3` (`A-01` [P2] · `B-03` [P2] · R6 시험 보완 3건 반영)**:
   - `A-01`: `v3.1` §0 에서 봉인 `README.md` 를 건드리지 않고 `P_dwell = 0` (7/7), `DWELL` 끝 AM 호/각 `0` (6/7 · 예외 `C24 DT24 s202` 원판 `#3` `9,176` 걸음 잔존 후 `RELEASE` `10,531` 분리), 꼬리 분리 `49/49` 및 측면 붕괴 인과 `[추론]` 한정을 정확히 기술했는지 확인하라.
   - `B-03`: `v3.1` §1-2 · §1-3 에서 `U_el > 1e-6` 참고 개수와 `S_pinched` 구분, 선택부 `KE/(KE+U_el)=0.01420%` vs 클러스터 전체 `42.68%` (전체 준정적 평형 미입증 · 새 KE 문턱 미추가), 동일 `dt(18)` `12c→18c` `P_dwell` `5.44%` / `P_bar_W` `2.25%` 정밀 표기 및 `12c` 예비 진단 한계, 세 지표 시점 차이를 정확히 한정했는지 확인하라.
   - R6 보완 3건(`T_3B0R2_2/3/4` 의 단일점/동일방향/혼합/불일치 영수증/`I_pinch=0` 진단 `null`, `HOLD_FREE` 날 반력 `n_hold_free_jbn_pos`·`max_hold_free_jbn` 독립 기록, `B-02` 양방향 + r2 시간표 + `y_b_end_snap=0.4400`) 반영을 확인하라.
4. **`V4` (R4 수치 불변 · 잠금 무변경 · 위생 0건 · 최종 판정)**:
   - 부분 A 봉인 11파일 및 모든 잠금 자산 0바이트 무변경, `v3.1` 내 R4 수치(마디·5종 걸음 수·`T_coh/dt_eff`·비용) 무변질, CR/BOM/별칭/경로 위생 0건을 확인하고 **부분 B (Stage 3B-0 r2 `v3.1` 시험 우선 구현 착수)** 를 `GO` / `HOLD` 로 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2V2-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 판정 한 줄을 회신할 것.
