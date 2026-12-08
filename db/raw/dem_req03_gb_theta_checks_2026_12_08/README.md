# DEM 03 θ · 2 단계 개정 3 — 구조만 본 점검 (2026-12-08)

기록용이다 (도구가 아니다 · selftest 없음). 에너지 · sigma · bandgap 키는 읽지 않는다 — `relaxed_structures` 의 격자 · 좌표만.

- `struct_meta.py` — ① 111_0.45 의 면내 반 이동 (a/2 · b/2 · (a+b)/2) 자기 겹침 (겹치면 156 원자 원시 셀) ② 열린 상태 (셀 경계 z = 0 을 연다) 의 형식 전하 쌍극자 p_z/A (Li +1 · P +5 · S −2 · Cl −1) ③ c/2 로 가른 알갱이 화학량론 (110_0.47 은 입계가 c/2 에 있지 않아 이 가름이 알갱이가 아니다).
  `python3 -I struct_meta.py db/inputs/dem_req03_gb_sep_2026_12_07/source 010_0.25 110_0.47 111_0.45` → `struct_meta_out.txt`
- `csl_cells.py` — fcc 면 격자의 원시 면내 셀 · 층 간격 · 알갱이 ≥ 20 Å 의 원자 수 어림 (a = 10.08 Å).
  `python3 -I csl_cells.py 10.08` → `csl_cells_out.txt`

쓰인 곳: `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` 개정 3 ('111_0.45_셀' · 'DFT_설정' 의 dipfield) · `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` §4 (셀 크기).
