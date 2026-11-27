# 코팅 과정 DEM Stage S1-A (3상 점착 MF 샌드박스) 사전등록 초안 작성 (2026-11-27)

- **발신**: agy 실무 (`agy/coating-s0-1126`)
- **시각**: 2026-11-27 13:48 KST (`04:48 UTC`)
- **바탕 커밋**: `14f09387db2b` (Stage S0 결과 아카이브 및 `S0_HOLD` 원인 규명 완료)
- **선행 결정**: 1저자 11-27 안 A 비준 (*"권고대로 해줘"* — Stage S0 공식 `S0_HOLD` 종결 기록, MF STL·관측기 동결 + 국소 힘 보강 후 Stage S1-A 사전등록 초안 작성)
- **산출물**: `docs/reviews/coating_dem_s1a_prereg_draft_20261127.md` (초안 0 · 결과 0건 · 코드/덱/실행 0건 · HOLD 유지)

---

## 핵심 설계 및 Stage S0 교훈 반영

1. **규모(`S1-D1` 권고)**: 원 메모 D1의 `L_z = 2 d_AM_P` 이중 이미지 위험을 사전 해소해 **`S1-A3` (`CGF = 90`, `gap = 2.25 mm = 2.78 d_AM_P`, `L_z = 2.025 mm = 2.50 d_AM_P`, `φ_free = 9.997 %`, `N = 88,142` [`AM_P 126 / AM_S 616 / SE 87,400`], `dt = 1.411e-07 s`, `0.50 s = 3,540,000` step)** 를 권고안으로 제시(`S1-A1` `CGF=80`·`S1-A5` `CGF=100` 병기).
2. **점착(`S1-D2` 권고)**: `scripts/make_mixer_deck.py` D2 기하평균 `CED_ij` 행렬(`U: 0.1`, `C: 1.0`, `hare2026` 벽 `γ_W = 0.00256`, `E_SE = 200 MPa`, 정적 겹침 최대 `0.0073 % << 1 %`)을 그대로 이전. `Bo_g = 21.244` (B2 직결, `1000 rpm` `Bo_c = 1.52`, `2000 rpm` `0.38`) 권고 및 `Bo_g = 60.0` (`2000 rpm` `Bo_c = 1.07`) 대안 병기.
3. **Stage S0 교훈 5건 내장**: `L_z = 2.5 d_AM_P` 안전 여유, `wall/gran/local force_tangential` 국소 $F_{n,\text{loc}}/F_{t,\text{loc}}$ 검증, C++ 13+열 고정 순서, 버스트 `5 × 201` 프레임(`~14 GB/팔`) 디스크 상한, 분리 초기 상태(초기 `AM–SE` 접촉 `0`).
4. **팔 구성 및 관문**: 건식 `S1A-0` (`D1-T1..4`) + 핵심 `2×2` (`1000/2000 rpm` × `U/C`) + 영가설 `S1A-5` (`N0`, `Bo_g = 0`). 지속 부착 $f_{\text{SE}\to\text{AM}}^{\text{pers}}(\tau = 15\,\text{ms})$ · 호스트 크기별(`AM_P`/`AM_S`) 배위수 · 3체 압축 빈도 · `DEM → MPM` 입력표 정의 및 `S1A_PASS / S1A_COHESION_OR_TIME_TUNING / S1A_PIVOT_HOST_TO_MPM / S1A_HOLD` 처분표 고정.
5. **다음 단계**: 1저자 `S1-D1..S1-D6` 결정(및 Codex 교차검증 여부) 대기 — 비준 전 구현·실행 없음.
