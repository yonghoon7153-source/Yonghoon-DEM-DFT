# [Claude 반입용] 3대 트랙 델타 5건 독립 반박 검산 판정서 (`2026-12-01`)

- **검산 주체**: `agy 반박 · Codex 아님` (독립 원곡선 재계산·코드 감사·위생 점검)
- **검토 대상 ZIP 5건 (`SHA256SUMS.txt` 전원 100% 일치)**:
  - Wad Delta 1 (`163df1b70..6aedfbb2d`): `ce971e80ed3f0bf97f11bec0149446d3fe40bb19d0eee3382d6071e4055c21ef` (`15/15` ok)
  - Wad Delta 2 (`6aedfbb2d..c7bf5ecd2`, Stage 4 `4×4 µm`): `1fa3b53fb00b9de71a28f80912f2de55d41cb48bd6c8ad5a5d0da02650bd588d` (`12/12` ok)
  - Wad Delta 3 (`c7bf5ecd2..7ca2e3ef5`, Stage 5 `P1-1/P1-2` 14런): `a876dc3db2becd6b975f751861876be06dda1e2d1c2046d2bc40697b9868ad60` (`25/25` ok)
  - Suyoung Delta (`6f24f2f8e..1b663aa73`, `#55–#70`): `d913278b61b47e8deb4dc3ca9499cdfd7570c2a2efc7bce0150ef35e99bd3da0` (`18/18` ok)
  - Mixer Delta (`5766fce46..239c3009a`): `38c5fcb02288977a1a25092857f9efc07a107f50f7ee5f24f27d916040ab0c2e` (`7/7` ok)

---

## 1. 트랙별 최종 판정 (반입 기록용)

| 트랙 | 브랜치 · 커밋 범위 | 최종 판정 | P1 | P2 | P3 | `HYGIENE_HITS` (`files/`) | 반입 가능 여부 |
|---|---|---|---:|---:|---:|---:|---|
| **Suyoung (`#55–#70`)** | `agy/suyoung-1130` (`6f24f2f8e..1b663aa73`) | **`PASS`** *(DEVELOPMENT_DATA_ONLY)* | `0` | `0` | `1` | **`0`** | **즉시 반입 가능** |
| **Mixer (`L020 + FR30`)** | `agy/mixer-1130` (`5766fce46..239c3009a`) | **`PASS`** *(DEVELOPMENT_DATA_ONLY)* | `0` | `0` | `0` | **`0`** | **즉시 반입 가능** |
| **Wad (`Stage 1–5`)** | `agy/carbon-peel-1130` (`163df1b70..7ca2e3ef5`) | **`CONDITIONAL`** *(P1 완전 해소)* | `0` | `2` | `2` | **`0`** | **P2 표 2곳 교정 후 `PASS` 반입 권장** |

---

## 2. 핵심 독립 재계산 증빙

1. **Suyoung (`PASS`, `DEVELOPMENT_DATA_ONLY`)**:
   - 10개 고정밀 원곡선 CSV에서 `rule.json` (`J-M1`) 전 **7/7쌍** 독립 재계산: 보고 JSON 대비 최대차 **`0.000044 %p`** (`#61 vs #65 = 0.5693%`, `#68 vs #66 = 0.7250%`, `#66 vs #55 = 4.1391%`, `#65 vs #66 = 14.5183%`, `#69 vs #66 = 8.8925%`, `#56 vs #63 = 11.7815%`, `#56 vs #62 = 31.1627%`).
   - 선행 P1-1/P1-2/P2-1..P2-5/P3-1..P3-2 전수 반영 확인 (`7×7 SOLVER_RC=0: 0/14`, 49원판 정식 메시 `J-M1 PASS: 0건`, HHT-α 접촉 실질 1차 정확도, `#64 ≤ 0.92` 절단, `m13+trim1` `0.95` 부적합 투명 명기). `#70` 체크포인트 재시작 동등성 `0.420% (PASS)` 확인.
   - 경미 P3-S1: `#70` Arm A/B 원곡선 CSV 미첨부(요약 JSON만 수록).
2. **Mixer (`PASS`, `DEVELOPMENT_DATA_ONLY`)**:
   - 선행 P1-1 위생 누출 제거 완료(`files/` `HYGIENE_HITS = 0`; 패치 파일의 `-` 삭제 줄만 존재).
   - 선행 P2-1(`Δt` 1.905× 단축 경계), P2-2(미치환 토큰 제거 + `γ_AM/γ_SE` 공동 개입·정의 한정), P3-2(중앙값 분모 각주) 전수 해소 확인.
3. **Wad (`CONDITIONAL` — P1=0, P2=2, P3=2)**:
   - **선행 P1-1 (결합제 10런 재평형)**: `10/10 PASS` (`|σ_start| ≤ 1.0×10⁻⁶ MPa`, `neg_db = 0`, `dup_steps = 0`, `v/2 = 0.86% ≤ 2%`, `bind1x mold G_grip` `3/3` 감소 일관화).
   - **선행 P1-2 (몰드 `1.20 µm` 연장)**: `14/14 untruncated PASS` (`|end_σ| ≤ 0.43% σ_max`), `S5_mold20_B` 3시드 `σ_max` 가 Stage 1과 유효숫자 5자리 완전 일치.
   - **신규 16곡선 독립 재계산**: 보고 JSON/CSV 대비 최대 상대차 `σ_max ≤ 0.0018%`, `G_DEM ≤ 0.0033%`, `G_grip ≤ 0.0061%`.
   - **잔여 P2 2건 (문서 표 인용 오기 — 물리·시뮬레이션 재실행 불필요)**:
     - `P2-W1`: `stage4_results.md` L18–20 `2×2` 대조열 오기 3건 (`break_location` `interlayer`→`mixed`, `A_real/A_app` `[2.44,4.21]% / [63.27,72.19]%`→`[2.82,4.22]% / [63.40,77.64]%`, `AR%` `5.6–12.1% / 0.66–1.35%`→`3.18–12.12% / 0.06–2.01%`).
     - `P2-W2`: `stage5_results.md` L37 `S5_modeA_mold20_s101_ext1p2` "기존" 비교값 오기 (`19.48/84.88` 은 Stage 2 원값 `8.16/61.78` 이 아닌 Stage 5 자체 `0.70 µm` 절단값; Stage 2 대비 `G_DEM +155%`, `G_grip +47.2%`, `σ_max +5.0%` 구분 표기 필요).
   - **경미 P3 2건**: Stage 4 `dup_steps = 49/41` 및 몰드 `0.50 µm` 절단(문서 공개됨), Stage 5 파우치 `bind1x` `AR 5.3–8.7%` (`v/2 = 0.86% PASS`).
