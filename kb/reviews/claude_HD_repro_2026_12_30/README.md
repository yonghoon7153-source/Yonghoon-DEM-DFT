# HD 에 붙이는 확인 — Zn 바인더의 규칙을 값보다 먼저 두드려 본 것 (2026-12-30)

바인더의 교환 에너지나 결합 에너지는 하나도 셈하지 않았다. 이미 읽은 것 (훑기 폭 · 4 단계) 과 지어낸 기록만 썼다. 규칙은 바꾸지 않았고, 판정 도구의 구멍 둘만 그날 고쳤다 (지금 저장소의 도구가 고친 판이다).

| 파일 | 무엇을 보나 | 다시 돌리는 법 (저장소 맨 위에서) |
|---|---|---|
| `chain_noise.py` · `.out` | 사슬 길이의 규칙 (2 → 3 의 변화가 0.05 eV 안) 을 훑기의 흔들림만으로 어기는 비율 | `python3 -B kb/reviews/claude_HD_repro_2026_12_30/chain_noise.py` |
| `judges.py` · `.out` | 지어낸 기록을 진짜 판정 도구 (`zn_chain.py` · `zn_rank.py`) 에 넣었을 때 나오는 말 | `python3 -B kb/reviews/claude_HD_repro_2026_12_30/judges.py` |
| `shell2_build.py` · `shell2_structures.xyz` | 4 단계의 네 상태에 물 열둘을 더 두고 GFN2-xTB 로 이완하면 첫 껍질이 남나 | `… shell2_build.py <xtb> <새 폴더> 6 4` (xtb 6.7.1) |
| `shell2_radius.py` · `shell2.out` | 진짜 물을 둘째 층까지 두면 Zn 반지름 (2.10 ↔ 1.39 Å) 을 덜 타나 | `… shell2_radius.py <그 폴더> 2 4` (PySCF · 값싼 수준 PBE/def2-SVP) |

- `shell2.out` 은 두 스크립트의 결과를 한 장에 모은 표다. 전체 에너지는 적지 않았다.
- 못 하는 것: 덩어리 몇 개는 훑기가 아니다. 물의 수소 결합 그물은 찾지 않았고, 값싼 수준은 반지름에 따른 이동량에만 쓴다 (둘째 층이 없을 때 r2SCAN-3c 의 이동량과 0.03 eV 안으로 맞는다).

요청서 `kb/reviews/codex_HD_prompt_zn_binder_cluster_rules_2026_12_30.md` · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json`.
