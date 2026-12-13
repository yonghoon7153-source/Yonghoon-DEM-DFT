# Codex 독립 초소형 최종 종결 요청서 — `COAT3B0-R2V3-1213` (유일 잔여 P1 `B-01` 정수 격자 기약 반직선 키 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2V2-1213` (**부분 A 봉인 GO 유지 [`3B0_HOLD`] / 부분 B `v3.1` HOLD**, `B-02` · `A-01` · `B-03` **CLOSED** · R6 시험 보완 3/3 확인 · 유일 잔여 P1 `B-01` 1건, 커밋 `#145` df827fc302e3a7a819ba0ae0b7491f3c0530099b, stable patch-id c616ff214a9c60c398e3cc9481e367143251fb2b 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"`
- **심사 범위 (초소형 최종 1항목 종결)**:
  - **이미 `GO` 인 부분 A (`docs/data/coating_stage3b0_20261213/` 11파일)** 및 **이미 `CLOSED` 인 `B-02` · `A-01` · `B-03` · R6 3/3**: 무변경·비회귀 확인.
  - **최종 판정 대상**: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.2`, 커밋 `#146`) 의 **`B-01` [P1] 정수 격자 기약 반직선 키 규약** 종결 여부 및 **Stage 3B-0 r2 (`v3.2`) 시험 우선 구현 착수 `GO` / `HOLD`**.
  - **비대상**: 신규 7원판 생산 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 실행 0건 · 원격 접속 0건).

---

## 1. 변경 요약 및 잠금 파일 0바이트 무변경

- **변경 파일**: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.1 → v3.2`), 본 요청서, 및 44번째 UTC 메모 (문서 3건만 변경 · 코드 0바이트 변경).
- **0바이트 무변경 확인 대상**: `docs/data/coating_stage3b0_20261213/` (11파일 전부), 상류 7핀, `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2), `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31), `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6), `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c), 선행 봉인 3트리, Wave 1F/1G 자산, 공유 기록 3종.

---

## 2. 초소형 최종 검증 항목 (`U1`–`U3`)

1. **`U1` (`B-01` [P1] · 정수 격자 기약 반직선 키 규약 및 반례 전수 종결)**:
   - `v3.2` §2-1 · §2-3 · §3-1 · §4 (`T_3B0R2_2`) 에서 부동소수 `len(set(φ_i))` 를 완전히 제거하고 다음을 모호성 없이 고정했는지 검증하라:
     - `g > 0 and g % 50 == 0` 검증 및 정수 AM 중심 `(i_c, j_c) = (g // 2, (11 * g) // 50)` 고정, 유한·비음수 `J` 및 정수 격자 복원(`|x*g − i| ≤ 1e-9`, `|y*g − j| ≤ 1e-9`, 관측기 전달 시 `divmod(node_id, g + 1)` 교차 검증) 고정,
     - 양의 반력 마디(`J_k > 0.0`) 의 정수 변위 `u_k = i_k − g // 2`, `v_k = j_k − (11 * g) // 50`, `d_k = math.gcd(abs(u_k), abs(v_k))` 에서 **`d_k == 0` (`(0,0)` 중심 변위) 명시 거부(`ValueError` / `TECH_HOLD`)** 및 `d_k > 0` 시 부호 보존 기약 키 `(u_k // d_k, v_k // d_k)` 별 `math.fsum` 합산,
     - `keys = sorted(J_group.keys())` (순열 불변) · `n_dir_d = len(keys) < 2 → L_c_jn_corrected_per_disk[d] = 0.0` (임의 길이·각도 하한 없음) · `n_dir_d ≥ 2 → φ_m = math.atan2(p_m, q_m)` 원형 중심화 분산 적용,
     - 비침습 관측기(`cm.compute_lc_jn` L1555 vs L1686 분리 + `0` 사전 초기화 + `node[fm_d]` 포착, `pilot.project_top_blade_unilateral` L1364 G2P 직전 `ke_apic_release_start_per_disk` 포착 및 `kp_cur` 합 일치).
   - 직전 `v1.py` 의 비축 대각 반례 3종(`g=300: (187,103),(188,104)`, `g=400: (250,138),(251,139)`, `g=600: (224,208),(225,207)`) 및 기존 단일점·축방향·혼합 반례가 `v3.2` 규약에서 `n_dir=1` · `width=0.0` · `n_pinched=0` · 합성 `C` FAIL · 혼합 `u_el_pinched = 1e-6` (`Lambda_theta` 4배 왜곡 해소) 로 닫히고, 실제 2방향·반대 반직선·순열 불변·`(0,0)` 거부·비격자 거부가 모두 정합함을 확인하라.
2. **`U2` (기존 `CLOSED` 항목 비회귀 및 `P_bar_W` 인쇄 정밀도 정정 확인)**:
   - `B-02` (`_verify_finite_gl` 양방향 상대식 및 r2 시간표), `A-01` (§0 예외·시점 정정), `B-03` (§1-3 선택부 vs 전체 에너지 및 동일 `dt(18)` `P_bar_W` `약 2.26%` [반올림 오차 범위 `2.253%–2.257%`, 원정밀도 미확인] 병기), R6 시험 보완 3/3, 및 R4 수치 불변을 확인하라.
3. **`U3` (봉인·잠금 무변경 · 위생 0건 · 최종 판정)**:
   - 부분 A 봉인 11파일 및 모든 잠금 자산 0바이트 무변경, 변경 문서 3건 CR/BOM/별칭/경로 위생 0건을 확인하고 **부분 B (Stage 3B-0 r2 `v3.2` 시험 우선 구현 착수)** 를 `GO` / `HOLD` 로 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2V3-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 판정 한 줄을 회신할 것.
