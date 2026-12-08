# 요청문_03 트랙 A · DFT 1 단계 결과 — 010_0.25 강체 분리 곡선 (12-08 · DFT 쪽 기록 사본)

- 원천 = litdb 정본 가지 `claude/friendly-meitner-lldvar` 커밋 `520b86515` 의 db/properties/dem_req03_gb_separation_010_result_2026_12_08{.json, _points.csv, _summary.csv, _d3.csv} — 바이트 그대로 복사 (SHA256SUMS).
- DFT 쪽 글 = `docs/collab/received/20261208_dft_req03_trackA_card/dft_to_dem_req03_stage1_result_20261208.txt` (원문 그대로).
- 게이트 = **걸림 (G0 메모리 하나)** — k 탐침 δ 10 Å 한 점 (k 3×5×1) 의 pw.x 견적 25.0 GB > 23 GB.  주 15 점은 문턱 아래 (최대 22.85 GB) · 17 점 다 수렴.  곡선을 막는 게이트 G3 = 통과 · G1 δ 0 남은 힘 최대 0.133 eV/Å = 표지 · G2 고원 통과 (0.0009 J/m²) · G4 UBER 통과 (R² 0.9999) · G5 통과 · k 탐침 통과 (5 × 10⁻⁵ J/m²).
- **DEM 입력 = W_sep^rigid 0.623 J/m²** (QE PBE · vdW 없음 · 강체 · 0 K · 결함 없음 · 요약 CSV dem_input = yes · 0.62294).  트랙 B 범위 0.11–1.02 J/m² 안.
- 참고 (DEM 입력 아님): UBER W 0.615 J/m² · l 0.7215 Å · T_n,max^int 3.14 GPa · K_n^int 11.8 GPa/Å · δ_c99 = 4.79 Å ↔ DEM 선형-취성 δ_c = l/e = 0.265 Å (두 정의를 섞지 않는다) · D3(BJ) 부 (사후 · 주 보고량 아님) ΔE(10 Å)/A 0.874 J/m².
- 말하지 않을 것 (DFT 쪽 글 그대로): W_sep^rigid 를 이완 W_sep · G_c · K_IC 로 · T_n,max^int 를 µm DEM 결합 강도로 · 실측 σc · K_IC 와 같은 줄에 · 관용 입방 지수로 · θ 의존 · LPSCl 입계 일반 · PBE+D3 부 값을 주 보고량으로.
- 요청자 전달 = 고친 요청3 꾸러미와 함께 한 번 (덧붙임 §0 Q4 · 교차검증 뒤).
