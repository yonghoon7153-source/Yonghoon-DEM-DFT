# 코팅 2D MPM Stage 3A-1 `36c` 보강 3팔 (`W5e4` · `W7e4` · `C36_W3e3_DT2`) — `hit2` 실행 블록

- **목적 (`COAT3A1-RES-1210` `GO` 후속)**:
  1. **`COAT3A1-RES-P2-01` 직접 폐쇄**: 단독 `36c DT2` 확인 팔(`S3A1_C36_MU50_W3e3_SC05_DT2`, `dt = dt_CFL(36)/2`, `n_sub = 1`, `T_coh/dt_eff = 96.77`)로 `36c` 에서 `dt` 반감 시 `θ_react(ε)` · `θ_gap(ε)` · `comp_only` · `cum_D_coh` 안정성 검증 (`G1-DT36`: 범주 일치 및 `|Δθ_react(ε)| ≤ 3.0°`).
  2. **임계 전이 브래킷 정밀화 (`G1-BRACKET`)**: `3A1_PASS` 에서 관측된 전이 구간 `W* ∈ (3e-4, 1e-3]` 사이에 `W* = 5e-4` (`n_sub = 2`, `T_coh/dt_eff = 39.51`) 및 `W* = 7e-4` (`n_sub = 1`, `T_coh/dt_eff = 23.37`) 2팔을 추가해 8점 단조성 및 좁은 임계 구간을 확정.
  3. **`COAT3A1-RES-P3-02` / `P3-03` 영구 수정**: `do_bundle` 의 `SHA256SUMS.txt` 자기 해시 제외(`-not -name 'SHA256SUMS.txt'` + `sha256sum -c` 자동 시험) 및 `env_hit2.json` 에 `nproc_count` + `os_cpu_count` 병기.
- **잠긴 솔버 무변경**: `scripts/coating_mpm_stage3a.py` (sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2) 를 1바이트도 바꾸지 않고 `scripts/coating_stage3a1_supp_runner.py` 가 그대로 불러 실행한다.
- **비용 어림 (`hit2` · `WORKERS = 3` 병렬 · 예상 벽시간 ≈ `55 min` · RAM `< 2 GB` [추정])**.
- **발사 전 필수 조건**: `COAT3A1-SUPP-3B-1210` 반박 통과 + **1저자 발사 GO** (`--confirm-first-author-go`) + **DFT 사전 알림** (`--confirm-dft-notified`).
