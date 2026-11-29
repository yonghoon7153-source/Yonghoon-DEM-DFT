# agy 반박 리뷰 요청 — Rint ② 주 판정 뒤 설계 셋 (2026-11-29)

- **요청 ID**: `RINT2-PV3-1129`
- **리뷰 핀**: 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 의 이 요청서가 든 커밋 (1저자가 첫 프롬프트에 커밋 번호를 채운다).
- **리뷰어**: agy 반박 창 (1저자 11-29 밤 *"Rint 에서 진행하고 리뷰 받아야되는거는 agy 반박리뷰에서 받자"*) · Codex = 토큰 없음.
- **대상 (결과 0 건 문서 셋)**:
  1. `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` — 부록 팔 (arm1 · arm2) 원고 서술 틀 · 래스터 몫 · 보조 대조 · `check-mono` 절차
  2. `docs/reviews/rint2_three_bed_ion_registration_20261129.md` — 세 침대 (SBE · arm2 · DBE) 이온 전도도 등록
  3. `docs/reviews/rint2_current_density_figure_design_20261129.md` — SBE · DBE j_e · j_ion 그림 원장 읽기 설계

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 세 문서의 설계 결함 — 틀린 숫자 · 틀린 코드 사실 · 인과 이름이 섞인 문장 · 실행하면 거짓 그림 · 거짓 몫이 나오는 읽기 · 빠진 결과 전 고정 | σ · R_j 값 (리포에 없음 · 열람 금지) · 봉인 R (`29643188524f`) · 구현 (아직 없음) · 실행 · 12-05 주 판정 |

HOLD = 원고 숫자나 주장이 바뀌는 새 P1 만 · P2 · P3 = 알려진 한계로 적는다.

## 1. 질문

- **Q1 (숫자)** 문서 1 §2 의 래스터 몫 (SDCP 셀 388,910 · 없을 때 sid 68.21 / 18.44 / 7.51 / 5.84 % · VGCF 쪽 1.28 % · 섬유 자기 경로 구간 15,522 · 섬유 9,493 / 48,055 · SDCP 경유 다리 5,050 성분 · 25,847 쌍) 과 문서 2 §2 의 면 기하 (SBE 19,657.1 µm² · DBE 9,489.6 + 145.7 µm² · 면 수) · 기공률 산술 (1.019 · 0.021 · 0.417 %p) 을 S0 보고 JSON 에서 직접 다시 계산해 맞는지.  'off' 격자 (PTFE 행 뺀 생산 입력) 가 봉인 R (face_alpha) 이 푸는 격자라는 읽기가 맞는지 (`raster.convention.off_grid` · `ledger.alpha.grid` · `junction_census.grid_definition`).
- **Q2 (코드 사실)** 문서 3 §1 — ① `field_point_cloud` · `per_particle_current` · `phase_current_share` · `joule_hotspot` 이 face_alpha 해를 거부한다 ② 러너가 face_alpha 를 LEAN 2 · 3 에만 허용한다 ③ 접합 조립기가 α 를 곱한 면을 받는다 (`step3_sigma.solve_sigma_z` 의 `couple` → `_pfa.assemble_axis` → `_cjs.add_faces`) — 코드 줄과 맞는지.
- **Q3 (읽기 설계)** 문서 3 §2-2 의 원장 읽기가 풀이한 연산자와 같은 전류를 내는지.  빠진 간선 부류 (판 결합 · 주기 wrap · ①′ 막 · SV 면 · 자기 접합) 나 dof → 셀 대응 가정 (§3 (e)) 의 반례.
- **Q4 (이온 표현)** 문서 2 §3 — face_alpha 이온 면만 쓰고 D13 `apply_ptfe_blocking` 을 쓰지 않는 결정이 PTFE 를 두 번 세거나 빠뜨리지 않는지.
- **Q5 (칸 · 단조)** 문서 2 §5 · §7 — E1 (α = 1 로 열면 f 가 줄지 않는다) 이 정말 단조인지 (α = 0 면을 행렬에서 빼는 처리 · 판에 닿는 성분이 바뀌는 경우) · I4 를 단조 검사에서 뺀 근거 · E2 의 띠 정의.
- **Q6 (앵커)** 문서 2 §4 (가) 새 세대에 다시 맞춤 — 원고 Table S2 (7.45 × 10⁻⁴ S/cm) 와의 충돌 · 옛 세대 f_SBE 0.18395 의 처리 · 빠진 한정.
- **Q7 (서술)** 문서 1 §3 · 문서 2 §8 의 쓸 문장 · 금지 문장 — 빠진 금지 · 과한 금지 · 같은 양을 다른 이름으로 부른 곳.
- **Q8 (절차)** 문서 1 §5 — `check-mono` 짝 (단위 시도 4 · 16) · 인자 (`--dbe` · `--arm1` · `--record` 셋) · 12-05 전 실행 권고의 위험 (값 노출 · 원장 · 원본 보존).
- **Q9 (작은 반례 · 손으로 풀리는 것)** 세 문서가 내세우는 보장마다: (a) 문서 2 E1 단조 (b) 문서 3 §2-3 검사 2 (z 단면 전류 합 = 판 전류) — 접합 간선이 단면을 건너뛸 때 (c) 문서 3 §4 의 공동 천장 (J/⟨J⟩ · 전수 p99.8 큰 쪽) 이 한 침대에서 그림을 거짓으로 만드는 경우.

- **Q10 (보조 대조)** 문서 1 §4 — (나) yield (`SVORDER` 꼴) 와 (다) `arm3` (DBE 에서 SDCP 점만 뺀 침대) 가 각각 무엇을 떼어 내는지 · (다) 가 정말 고정 기하인지 (접합 원장 · S0 census 를 그 격자에서 새로 해야 하는지 · 실행기 arm 2 경로 `--kit2` 재사용의 함정 · payload 가 킷의 조리법 (VGCF:PTFE:SDCP) 과 점 수를 대조해 거부하는지) · 이온 I4 와 같은 뜻인지.

## 2. 재현 (리포만 · 서버 없음)

```
python3 - <<'EOF'
import json
d = json.load(open('docs/data/rint2_s0_dbe_20261118/files/a2/s0_stage2_kit_DBE_sdcp1um_vgcf100.summary.json'))
L = d['ledger']; R = d['raster']['cells_by_sid']
print(L['sdcp_cover']['off'], R['off']['5'], R['off_nosdcp']['3'])
print(L['sdcp_stretch']['off'], L['sdcp_via']['off'])
print(L['alpha']['faces']['ionic'])
s = json.load(open('docs/data/rint2_s0_sbe_20261108/files/sdcp/ca1_s0_sbe_20261106_memfix/s0_stage1_kit_SBE_vgcf100.json'))
print(s['ledger']['alpha']['faces']['ionic'], s['raster']['cells_by_sid']['off'])
EOF
```

## 3. 규칙

- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- Rint σ (`verdict_results.json` · 부록 칸 기록) 를 열지 않는다 · 서버 접속 · 잡 없음 · 봉인 가지 쓰기 없음.
- 회신 = `AGY_RINT2-PV3-1129_review.zip` · 그 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] RINT2-PV3-1129 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_rint2_post_verdict_design_request_20261129.md` · 판정문 = docs/reviews/agy_review_rint2_post_verdict_design_20261129.md · 증거 = docs/reviews/agy_rint2_post_verdict_design_evidence_20261129/ (바이트 그대로 · 둘 다 회신 때 생긴다).
