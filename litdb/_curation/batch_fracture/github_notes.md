# 코드 저장소 대조 메모 — 취성 파괴 묶음 (2026-12-07 · Claude 가 저장소를 직접 읽음)

병합 때 이 메모를 해당 digest 의 **'## 코드 저장소 대조'** 절로 옮긴다. digest 본문 (논문 · SI 에서 온 것) 과 섞지 않는다 —
여기 적힌 것은 **저장소에서 읽은 사실**이고, 논문이 말한 설정과 다르면 '어긋남' 으로 적는다 (어느 쪽이 맞는지 정하지 않는다).
'추정' 이 붙은 줄은 파일에서 바로 읽은 게 아니라 셈으로 미룬 것이다.

## 키 1 · xie2024 — github.com/caneparesearch/project_grainboundary (✅ 12-07 메인 세션이 읽음 → digest '## 코드 저장소 대조' 절)

- DEM 세션이 12-07 읽은 것 (요청문 03 출처 회신 · `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §2): commit `1497dd208fdd` · 구조 `111_0.45` = 논문 (111) 표기 (비입방 정렬 셀) → 관용 입방 {110} (법선 오차 0.01°) ·
  156 원자 화학량론 슬랩 · 면적 143.698 Å² · 원값 γ 0.013437365 eV/Å² (= 0.21529 J/m² · Table S3 인쇄 0.22) · VASP 6.3.0 PBE vdW 없음 · ENMAX 520 · ISIF 2 · 진공 ≥ 15 Å.
- ✅ 12-07 대조: commit `1497dd208fdd` (2024-01-08) 맞음 · `111_0.45` 슬랩 γ 원값 0.013437365 · 화학량론 · (Li₃PS₄)₁₂(Li₂S)₁₂(LiCl)₁₂ (156 원자 · 두께 21.15 Å) 맞음 · ⚠ README 의 γ · σ 단위 'J m⁻²' 는 틀림 (값은 eV Å⁻²) · 화학량론 입계 7 개 W_ad^GB = 2γ − σ 0.11–0.56 J m⁻² (재현) · 입계는 면마다 쌍정형 하나 (θ 자료 없음) · '(111) = 입방 {110}' · 'Σ1 (0°)' 는 메인 세션이 따로 재지 않음 (DEM 판독 · 미확인).

## 키 2 · mehdizadeh2025 — github.com/d2r2group/mlip-cleavage-benchmark

- 판: 커밋 `2d26610d877e9b602e1e8b0a8d873e5069b3a515` (2026-04-29).
- 모델 19 개 (`mlip_benchmark.py` 의 설정 표): eSEN-30M-MP · eSEN-30M-OAM · eSEN-30M-OMAT24 · EquiformerV2-153M-OMAT24 ·
  EquiformerV2-153M-OMAT24-MP-sAlex · **uma-m-1p1 (task_name omat)** · orb-v3-conservative-inf-omat · orb-v3-conservative-inf-mpa · orb-v2 ·
  SevenNet-mf-ompa · GRACE_2L-OMAT · GRACE-2L-OAM · GRACE-2L-MP-r6 · MACE-MP-0b3 · MACE-MPA-0 · MACE-OMAT-0 · MACE-MATPES-PBE-0 ·
  MatterSim-v1.0.0-5M · AlphaNet-oma-v1.
  ⚠ 벤치마크의 UMA 는 **uma-m-1p1** 이다 — 우리 MD 표준 **uma-s-1p1** 과 다른 모델이다. 이 논문의 UMA 줄을 우리 모델 성적으로 옮기지 않는다.
- 에너지는 **단일점**이다: 모든 모델 경로가 `atoms.calc = …; atoms.get_potential_energy()` 로 끝나고 이완 (BFGS · FIRE) 호출이 없다
  (`predict_bulk_energies_optimized` 의 'optimized' 는 계산 속도 이야기다). ⇒ DFT 가 이완한 슬랩 · 벌크 구조 위에서 모델 에너지를 잰 것이다.
- 벽개 에너지 식 (같은 파일 · 908 · 940 줄 근처): `(slab_energy_mlip − thickness_ratio · bulk_energy_mlip) / (2 · area_slab)`.
- 자료: Zenodo 레코드 16970768 (README 의 링크 · 슬랩 36,718 개 · 피클 약 500 MB — 받아 보지는 않았다).
- 인용 (README): Mehdizadeh & Schindler, *AI Sci.* 1, 025002 (2025) · DOI 10.1088/3050-287X/ae1408.
- 우리 쪽 의미: 우리가 uma-s-1p1 로 LPSCl 표면 · 입계를 **이완해서** 훑으면, 이 벤치마크 (다른 모델 · 단일점) 의 오차표는 그대로 옮겨지지 않는다 —
  옮기려면 같은 절차 (DFT 구조 위 단일점) 로 우리 모델을 몇 점 재 봐야 한다.

## 키 7 · sorensen2025 — github.com/soe-2912/LiSiS_study

- 판: 커밋 `27d0d0883d77014ec066d4c2b6f1e71a452fe5b1` (2025-04-24 · README 고침) · 파일 올림 2025-03-31 (`999822119a27…`) · 전체 4.3 MB.
- README: 논문 DOI 10.1039/D5CP00285K 의 LAMMPS 파일 · 힘장 출처 = *Phys. Rev. B* 107, 214205 (DOI 10.1103/PhysRevB.107.214205).
- 힘장 (세 폴더 같은 값): `buck/coul/long 8.0 12.0` · `kspace pppm 1e-5` · 고정 부분 전하 **S −1.2 · Si +2.4 · Li +0.6** (Li₂S · SiS₂ 단위 전하 중성) ·
  Buckingham (A eV · ρ Å · C eV·Å⁶): S–S 110000 · 0.284 · 1000 / S–Si 80000 · 0.178 · 0 / S–Li 100000 · 0.182 · 0 /
  Si–Si 2079884.45214 · 0.072 · 0 / Si–Li 5474616.633 · 0.076 · 0 / Li–Li 7020145.65763 · 0.080 · 0.
- 유리 만들기 (`Glass_preparation/input.txt`): 3000 원자 (S 1700 · Si 700 · Li 600 = 30Li₂S–70SiS₂) · 상자 38.44 Å 고정 · **전 과정 NVT** (부피 고정 — 밀도는 처음 상자가 정한다) ·
  dt 1 fs · 최소화 → 300 K 10 ps → 300→2000 K 100 ps → 2000 K 100 ps → **2000→300 K 1.7 ns (≈ 1 K/ps)** → 300 K 1 ns · 열욕 감쇠 0.5 ps.
  ⚠ 어긋남: 이 입력은 `file_data_300.dat` 를 쓰는데 저장소의 결과 파일은 `file_data_2300.dat` 다 (원자 수 · 상자 같음 · timestep 2,910,862 = 위 과정 합 2,910,000 + 최소화 862).
  이름의 2300 이 무엇인지 (용융 온도?) 저장소로는 모른다 — 논문 방법 절의 용융 온도로 확인한다.
- 탄성 (`Mechanics/`): LAMMPS 탄성 예제 틀을 고친 것 — 상자 배율 · 기울기 변수가 파일 안에서 1 · 0 이라 **변형 크기를 손으로 넣는 틀로 보인다 (추정)** · 최소화 뒤 MD 2000 걸음 둘 ·
  `init.mod` 가 읽는 `file_restart_2300.dat` 는 저장소에 없다.
- 파괴 (`Fracture_toughness/fracture.in` · `data.dat`): 17,268 원자 (S 9782 · Si 4026 · Li 3460 — 조성 30.1 % Li₂S) · 상자 39.89 × 119.27 × 79.20 Å ·
  원자 종류 5 개 선언 중 4 · 5 (질량 1 · 상호작용 0) 는 원자가 없다.
  (추정) 3000 원자 유리 6 개분 (18,000) 에서 **전하 중성으로 732 원자 (Li 140 · Si 174 · S 418) 를 뺀 노치** — 노치 모양 · 위치는 파일로 확인하지 않았다.
  절차: 최소화 → 300 K NVT 100 ps → **z 로 처음 길이의 1 % 씩 110 번 늘림** (매번 `change_box … remap` → 최소화 → 300 K NVT 10 ps) → 단계마다 원자 응력 덤프 ·
  평균 변형 속도 ≈ 1 %/10 ps = **10⁹ s⁻¹** (계단식) · 열욕 감쇠 0.1 ps.
  ⚠ 어긋남: 끝 줄이 `jump frac-kopi.in loop` 인데 파일 이름은 `fracture.in` 이다 — 이름을 맞추지 않으면 첫 바퀴 뒤 멈춘다.
  ⚠ 저장소에는 **K_IC 를 뽑는 후처리가 없다** (응력 · 궤적만 쓴다) — 판독식은 논문 · SI 에서 가져온다.
- 우리 쪽 의미: 고정 전하 Buckingham 고전 힘장이다 (우리 MLIP · DFT 와 다른 부류) · 부피 고정 담금질 · 10⁹ s⁻¹ 계단 변형 — 이 셋을 같이 적지 않고 이 논문의 K_IC 를
  우리 황화물 유리 값과 나란히 두지 않는다.

## 키 13 · focassio2024 — Zenodo 10.5281/zenodo.11391989 `models.zip` (✅ 12-07 메인 세션 · 조회 ZIP)

- 조회 ZIP `focassio_models_peek.zip` (524,398 B · sha256 `ef10666ebce955f3a5d0b045ff8ddf4b1350e32090c6eba70f6e8279bdfd2fc9`) = 목록 (`focassio_models_listing.json` · 196 파일 · 원 ZIP 360,745,147 B) + 작은 글 파일 75 개 + xyz 장 수.
- 폴더 7: mace_ft · m3gnet_direct_ft (미세조정) · mace_ong21 · m3gnet_ong21 · nequip_ong21 (원소별 처음부터) · nequip · mtp (MPtrj\* 추정). 자료는 Cu · Ge · Li · Mo · Ni · Si 6 원소뿐.
- §16 B1 · B2 · B3 · B4 는 스크립트에서 채움 (손실 가중 MACE 1 : 10 : 100 · M3GNet 1 : 1 : 0.1 · 검증 5 % · 90 / 10 · E0 다시 맞춤) · A · B5 · B6 · B7 은 묶음에 없음.
- 어긋남: M3GNet [FT] 스크립트에 조기 정지 없음 (원문은 patience 50) · 미세조정 MACE 파일 이름이 `mace-mp-large_2024.model` (원 모델로 오인 주의) · 자료 출처 mlearn 대 maml.
- 자세한 것 = digest 끝 '## 코드 저장소 대조 — Zenodo `models.zip`' 절.
