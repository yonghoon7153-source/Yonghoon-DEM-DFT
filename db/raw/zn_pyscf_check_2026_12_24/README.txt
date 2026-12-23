Zn 배터리 — 같은 ORCA 구조를 다른 프로그램 (PySCF) 으로 셈해 맞대 본 것 (2026-12-24)

왜 = ① 2 단계부터 그래픽 카드로 이완하는 길 (GPU4PySCF) 의 값을 ORCA 의 값과 섞어 써도 되는지 ② 0 단계에서 물속의 첫 물 떼기가 문헌보다 컸던 까닭 ③ xTB 가 I3- 를 수소에 너무 가깝게 붙이는 것이 진짜인지
구조 = db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905 의 ORCA 끝 구조 글자 그대로 (I3- 는 xTB 가 이완한 자리 하나 i3_contact_xtb_pose.xyz)
수준 = r2SCAN-3c (def2-mTZVPP · D4 · gCP) 와 B3LYP/def2-TZVPP (ORCA 의 B3LYP/G 와 같은 식) · 연속 용매 SMD 물 · 밀도 맞춤 · 격자 (75, 434) (I3- 는 (75, 302))
프로그램 = PySCF 2.15.1 · pyscf-dispersion 1.7.0 · 클라우드 CPU
파일 = chk.py -> r2scan3c_gas_and_smd_zn139.txt · rad.py -> r2scan3c_smd_zn210.txt, r2scan3c_smd_zn139.txt · b3gdf.py -> b3lyp_exchange.txt · i3chk.py -> i3_contact.txt · collect.py -> summary.json (글 파일과 ORCA 출력에서 다시 나온다)
읽는 법 = 'PySCF-ORCA' 는 종마다의 총에너지 차 (mEh). 반응 에너지는 summary.json 에 있다
결과 1 = Zn 반지름을 ORCA 와 같게 (2.10 A) 두면 첫 물 떼기가 기체 · 물속 다 0.01 eV 안에서 같다. PySCF 의 기본값 (1.39 A · Bondi) 으로 두면 물속 값만 +0.51 -> +0.25 eV 로 내려간다
결과 2 = xTB 가 만든 H...I 1.96 A 는 r2SCAN-3c 로는 3.3 A 보다 1.47 eV 높다 -> xTB 의 인공물이다. I3- 가 붙는 세기를 잰 것이 아니다 (이완하지 않았고 상대가 프로판산 이온 하나다)
결과 3 = 교환 에너지 (물 하나와 프로판산 이온을 바꾼다) 는 2.10 A 에서 PySCF -0.587 · ORCA -0.592 eV 로 같고, 1.39 A 면 -0.521 eV 다. 반지름 하나로 0.07 eV — 물 하나를 떼는 값이 움직인 것 (0.27 eV) 의 4 분의 1 이다. 반응의 앞뒤가 다 Zn 둘레 여섯 자리가 찬 모양이라 반지름의 몫이 서로 지워지는 것으로 본다 (풀이)
판정이 아니다 = 0 · 1 단계의 판정은 ORCA 값으로 결과 전에 정한 기준에 따랐다. 여기 값은 까닭을 찾고 다음 단계의 설정을 정하려고 더한 것이다
못 하는 것 = 어느 반지름이 실제 물에 가까운지는 모른다 · 구조를 다시 이완하지 않았다 · 그래픽 카드에서 도는 판 (GPU4PySCF) 자체는 안 돌려 봤다
자잘한 차 = Zn 의 gCP 항이 두 프로그램에서 2.2 - 2.5 mEh 다르다 (물 분자의 gCP 와 모든 종의 D4 는 같다). 물 하나를 떼는 에너지에서는 거의 지워진다
