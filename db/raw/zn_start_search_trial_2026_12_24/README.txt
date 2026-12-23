Zn 배터리 — 시작 구조 훑기 도구 (tools/zn/zn_search.py) 의 시험 운전 (2026-12-24)

왜 = 카드의 고르는 규칙은 묶음마다 난수 시작 12 개다. 그 수로 두 묶음의 최저가 서로 맞는지 결과 전에 재 봤다
한 것 1 = 종마다 난수 시작 240 개를 GFN2-xTB (물 = ALPB) 로 한 번씩 이완하고 (measure.py), 거기서 K 개짜리 묶음 둘을 2000 번 뽑아 두 최저의 차를 셌다 (batches.py -> batches.txt)
한 것 2 = 줄인 2 단계의 18 종 (PAA n 1 · 2 · 3 · 두 상태 · 홀로 / [Zn(H2O)5] 와 / I3- 와) 을 묶음마다 12 개로 끝까지 돌려 보고, 만든 좌표에서 분자를 다시 읽어 견줬다 (verify.py -> rehearsal.txt)
도구 = xTB 6.7.1 (--gfn 2 --opt tight --alpb water) · RDKit 2026.09.3 · 클라우드 CPU
표 = width_energies.csv — species 종 · start 시작 번호 · state 이완한 뒤의 꼴 (free = 분자 그대로 · cn6_l1 = 배위수 6 에 토막이 한 자리 · cn6_l2 = 두 자리 · '✗ 반쯤 붙음 (C···O)' = 결합이 아닌 C···O 가 2.2 A 보다 가깝다 -> 버림 · batches.py 는 이 줄을 빼고 센다) · dE_eV 그 종에서 쓸 수 있는 꼴 (free · cn6_l1) 의 최저에서 잰 xTB 에너지 (빈칸 = 이완이 안 끝남)
종 이름 = paa2r_m : 사슬 2 · 라세모 · 가운데가 –COO- / paa3rr_m : 사슬 3 · 라세모 둘 · 가운데가 –COO- / paa3rr_h : 사슬 3 · 모두 –COOH / zn_ : [Zn(H2O)5] 와 / i3_ : I3- 와
결과가 아니다 = xTB 에너지는 시작의 수를 정하려고만 썼다. 어느 꼴이 정말 낮은지는 r2SCAN-3c 가 정한다. 이 구조들은 입력으로 쓰지 않는다 (2 단계를 열면 새로 만든다)
못 하는 것 = PVDF · 셀룰로스 · 이웃한 –COO- 둘 · I2 는 아직 못 만든다
