Zn 배터리 — 시작 구조 훑기 도구 (tools/zn/zn_search.py) 의 시험 운전 (2026-12-24)

왜 = 카드의 고르는 규칙은 묶음마다 난수 시작 12 개다. 그 수로 두 묶음의 최저가 서로 맞는지 결과 전에 재 봤다
한 것 1 = 종마다 난수 시작 240 개를 (주 숫자의 종 zn_paa3rr_m 은 960 개) GFN2-xTB (물 = ALPB) 로 한 번씩 이완하고 (measure.py), 거기서 K 개짜리 묶음 둘을 2000 번 뽑아 두 최저의 차를 셌다 (batches.py -> batches.txt)
한 것 2 = 줄인 2 단계의 18 종 (PAA n 1 · 2 · 3 · 두 상태 · 홀로 / [Zn(H2O)5] 와 / I3- 와) 을 묶음마다 12 개로 끝까지 돌려 보고, 만든 좌표에서 분자를 다시 읽어 견줬다 (verify.py -> rehearsal.txt)
한 것 3 = zn_paa3rr_m 의 낮은 구조 여덟에서 물 하나나 둘을 (셋에 하나는 토막도) Zn-O 축으로 돌려 다시 이완하기를 묶음마다 120 번 해 봤다 (turn_waters.py -> turn_waters.txt). 두 묶음의 최저가 0.001 eV 밖에 안 내려갔다 -> 쓰지 않는다. 난수 시작을 늘리는 쪽으로 둔다
한 것 4 = xTB 의 순서를 DFT 의 순서와 견줬다 (xtb_vs_dft.py · 같은 좌표에서 GFN2-xTB 와 r2SCAN-3c/SMD 단일점 · PySCF 로 격자를 성기게 -> 차 0.01 eV 쯤까지). [Zn(H2O)5 · PAA 사슬 1 · -COO-]+ 의 서로 다른 구조 21 개 (xtb_vs_dft_zn_paa1_m.xyz / .csv): 두 방법의 차의 표준편차 0.044 eV · DFT 의 최저는 xTB 로 여섯째 (최저보다 0.024 eV 위) · xTB 로 낮은 넷만 보면 DFT 의 최저를 0.039 eV 놓친다
도구 = xTB 6.7.1 (--gfn 2 --opt tight --alpb water) · RDKit 2026.09.3 · 클라우드 CPU
표 = width_energies.csv — species 종 · start 시작 번호 · state 이완한 뒤의 꼴 (free = 분자 그대로 · cn6_l1 = 배위수 6 에 토막이 한 자리 · cn6_l2 = 두 자리 · '✗ 반쯤 붙음 (C···O)' = 결합이 아닌 C···O 가 2.2 A 보다 가깝다 -> 버림 · batches.py 는 이 줄을 빼고 센다) · dE_eV 그 종에서 쓸 수 있는 꼴 (free · cn6_l1) 의 최저에서 잰 xTB 에너지 (빈칸 = 이완이 안 끝남)
종 이름 = paa2r_m : 사슬 2 · 라세모 · 가운데가 –COO- / paa3rr_m : 사슬 3 · 라세모 둘 · 가운데가 –COO- / paa3rr_h : 사슬 3 · 모두 –COOH / zn_ : [Zn(H2O)5] 와 / i3_ : I3- 와
결과가 아니다 = xTB 에너지는 시작의 수를 정하려고만 썼다. 어느 꼴이 정말 낮은지는 r2SCAN-3c 가 정한다. 이 구조들은 입력으로 쓰지 않는다 (2 단계를 열면 새로 만든다)
못 하는 것 = PVDF · 셀룰로스 · 이웃한 –COO- 둘 · I2 는 아직 못 만든다
