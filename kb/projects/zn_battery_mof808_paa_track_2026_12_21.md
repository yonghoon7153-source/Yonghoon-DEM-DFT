---
title: "Zn 배터리 (채정) — MOF-808 · PAA 바인더 코팅 셀룰로스 분리막 계산 지원 트랙 (2026-12-21 개설)"
date: 2026-12-21
updated: 2026-12-21
tags: [zn-battery, Zn 배터리, mof-808, paa, pvdf, cellulose, separator, polyiodide, zn-iodine, orca, dft, md, track]
status: 개설 (12-21) — 요청 PPT 4 장 판독 · 계산 설계 초안 · litdb 논문 에이전트 프롬프트 · 지침서 (글) 대기
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: single-source
---

# Zn 배터리 (채정) — MOF-808 · PAA 분리막 계산 지원 트랙

> **트랙 = Zn 배터리 · 1저자 = 채정 (실험 · 원고 — 사용자 확인 2026-12-21)** · 사용자 = 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 ([혁주] · Li₂S 양극 도핑과 같은 꼴).
> 용훈 포메이션 절 제목: `Zn 배터리 (1저자 = 채정)` · 태그 `Zn 배터리` (litdb · kb 둘 다).
> 출발점 = 채정 요청 PPT `MOF-PAA_cellulose_DFT_요청.pptx` (4 장 · sha256 `26bd28b47a86d88e…` · **저장소에 안 둔다** — 논문 그림이 실려 있다) · 자세한 지침서는 글로 온다 — **채정이 보낸다** (12-21 사용자 — 대기).
> 문헌 수치는 소환값 — 우리 값과 섞지 않는다 (CLAUDE.md §litdb).

## 1. 요청 — PPT 장별

| 장 | 실험 쪽 (채정) | 요청된 계산 | 참고 문헌 (PPT) |
|---|---|---|---|
| 1 concept | MOF-808 코팅층의 바인더를 PVDF → **PAA (poly(acrylic acid))** 로 바꿔 ① Zn 전착 균일화 ② 폴리요오드 셔틀 억제 · PAA 의 –COOH 가 둘 다 맡는다는 가설 · 셀룰로스 분리막 45 µm 에 MOF 슬러리 (MOF 0.16 g + PAA 5 wt% NMP 용액 0.8 g + NMP) 를 담가 양면 10 µm → 총 65 µm · 비교 = MOF-PVDF/cellulose (기존) 대 MOF-PAA/cellulose | — | — |
| 2 Fig 1 · 2 | Fig 1 특성 (AFM · SEM · XRD · FT-IR · Raman) · Fig 2 Zn 이온 수송 (ZnSO₄ 전해질 · 이온전도도 · 활성화 에너지 · 수송수) | ① Zn²⁺ 결합 에너지 (PAA · PVDF · 셀룰로스?) ② Zn²⁺ 용매화 껍질 리간드 교환 에너지 (PAA 작용기로) | 10.1007/s40820-025-01921-y (Nano-Micro Lett.) · 10.1002/aenm.70929 (Adv. Energy Mater.) |
| 3 Fig 3 | Zn 전착 (Zn‖Cu 과전압 · 사이클 · Aurbach CE · Zn‖Zn CA · Tafel · 사이클 뒤 SEM) | ① Zn²⁺ 탈용매화 에너지 | 10.1039/D2YA00171C (Energy Adv.) · 10.1039/D4EE05527F (EES) |
| 4 Fig 4 | 폴리요오드 투과 억제 (H-cell 확산 + UV-vis 또는 Raman · 자가방전 · in-situ Raman 충방전) | ① ESP 지도 (PAA · PVDF · 셀룰로스?) ② 요오드종–PAA (PVDF) 결합 에너지 ③ 폴리요오드 투과 장벽 | 10.1002/cssc.71068 (ChemSusChem) · 10.1002/smll.202500223 (Small) |

## 2. 계산 설계 초안 (지침서 · litdb 뒤에 다시 — 결과 전에 보고량 카드로 굳힌다)

**공통 틀 — 분자 덩어리 (cluster) + 연속 용매 (implicit water), ORCA.** 셀 전체가 아니라 '바인더 작용기 한 토막 + 이온 + 물 분자' 를 본다.

- 모형: PAA = 아크릴산 3 량체 (끝 CH₃ 마감) 를 **–COOH 꼴과 –COO⁻ 꼴 둘 다** (2 M ZnSO₄ 의 pH ≈ 4–5 가 PAA pKa ≈ 4.5 근처라 둘이 섞인다 — 상태를 선언해 따로 낸다) · PVDF = (CH₂–CF₂)₃ 3 량체 · 셀룰로스 = 셀로비오스 (메틸 마감) · Zn²⁺ = [Zn(H₂O)₆]²⁺ · 요오드종 = I₂ · I₃⁻ (· I₅⁻).
- **사슬 길이 n (반복 단위 수) — 결과 전에 정한다** (사용자 12-21 질문 *'n=2, n=3 처럼'*): PAA 는 **n = 3 이 기본** (가운데 단위에 양옆이 있어 끝 효과가 줄고, 이웃한 두 카복실기가 Zn²⁺ 하나를 같이 잡는 다리 · 킬레이트 꼴을 넣을 수 있는 가장 짧은 길이) · **n = 1 · 2 · 3 · 4 수렴 시험**을 주 보고량 (교환 ΔG · I₃⁻ 결합) 에 먼저 걸고, n 3 → 4 의 차이가 문턱 (안: 0.05 eV) 아래면 n = 3 으로 굳힌다 (넘으면 n = 4 → 5) · PVDF 는 같은 등뼈 길이 (탄소 6 개 = (CH₂–CF₂)₃) 로 맞추고 (PTFE 교훈 — 조각 크기가 다른 값끼리 비교 금지) · 셀룰로스는 셀로비오스 (n = 2) 기본에 셀로트리오스 (n = 3) 확인 · 같은 n 안에서도 입체 배열 (아이소 · 신디오택틱) · 양성자 꼴 (COO⁻ 하나 · 이웃 둘) · 결합 자세가 여럿이라 **고르는 규칙 (시작 구조 K 개 중 최저 · 같은 규칙을 모든 종에)** 을 SDCP Stage A 배좌 규칙처럼 먼저 적는다.
- ① **결합보다 교환을 주 보고량으로** — 진공 'Zn²⁺ 결합 에너지' 는 전하 정전기가 거의 다라 리간드 차이를 키워 보인다 (참고 문헌 둘의 값이 −0.05 eV 와 −3 ~ −5 eV 로 자릿수부터 다르다 = 기준 상태가 다르다). 그래서 [Zn(H₂O)₆]²⁺ + L → [Zn(H₂O)₅L] + H₂O 의 교환 ΔE · ΔG (연속 용매 안) 를 주 보고량으로 하고, 진공 결합은 문헌 비교용으로만 곁에 싣는다.
- ② **탈용매화** — [Zn(H₂O)₆]²⁺ 와 [Zn(H₂O)₅(RCOO)]⁺ 에서 물을 하나씩 떼는 단계 에너지 (연속 용매 · 첫 단계가 핵심). 문헌의 '20 eV' 류 (기체에서 물 여섯을 다 떼는 합) 는 같은 축에 안 놓는다.
- ③ **ESP** — 같은 등치면 · 같은 색 눈금으로 PAA (COOH · COO⁻) · PVDF · 셀룰로스 (+ MOF-808 Zr₆ 마디 덩어리 선택) · V_s,min · V_s,max 값을 같이.
- ④ **요오드종 결합** — I₂ (중성 · 할로겐 결합 — C=O · O–H 쪽) 와 I₃⁻ (음이온 — COOH 의 H · PVDF 의 CH₂ · 셀룰로스 OH 쪽 / COO⁻ 와는 밀어냄) 를 연속 용매 안에서 · 결과의 해석은 '흡착' 과 '밀어냄 (전하 배척)' 을 갈라서.
- ⑤ **투과 장벽** — 가장 정의가 약한 양이다. 모형 (MOF-808 창을 I₃⁻ 가 지나는 덩어리 NEB · 또는 PAA 층의 전하 배척) 을 지침서 뒤에 정한다. 정하기 전엔 계산하지 않는다.
- **분광 (IR · Raman)** — ORCA 진동 계산으로 PAA (COOH · COO⁻ · Zn 배위) · PVDF 띠를 내서 채정의 FT-IR · Raman (Fig 1) 과 맞춘다 (COO⁻ 비대칭 − 대칭 신축 차이로 배위 꼴) · in-situ Raman 의 I₃⁻ (≈ 110 cm⁻¹) · I₅⁻ (≈ 160 cm⁻¹) 띠는 문헌 값 + 계산 (자유 · 결합) 으로 뒷받침. 띠의 유무 · 이동 방향으로 쓰고 절대 진동수 일치는 주장하지 않는다 (SDCP v7c 분광 보고와 같은 쓰임 — `kb/projects/sdcp_v7c_structure_spectroscopy_report_2026_07_10.md`).
- **MD** — 아직 정하지 않는다. 길이 셋: (가) 고전 역장 MD (GROMACS · LAMMPS + OPLS/GAFF · Zn²⁺ 파라미터 — Zn 전해질 논문의 표준 · 우리에겐 새 도구) · (나) UMA (우리 기반 · 단 이 계 — 물 · Zn²⁺ · SO₄²⁻ · I₃⁻ · 고분자 — 에서 맞는지 먼저 검증해야 한다 · UMA 가 우리 db 에서 검증된 곳은 LPSCl 계열뿐이고 Li₃N 은 금지 사례) · (다) AIMD (비쌈). litdb 와 지침서를 본 뒤 고른다.

## 3. SDCP · PTFE 에서 가져오는 것 (같은 데서 안 넘어지기)

| 무엇 | 그때 실측 · 결론 | 여기서 |
|---|---|---|
| ORCA 판 · 자리 | ORCA 6.1.1 · desktop WSL 의 ext4 홈 (`~/orca_poly/…`) · r2SCAN-3c Opt (+ Freq · Hirshfeld) | 같은 자리 · 같은 판으로 시작 (판 확인 줄을 블록 첫머리에) |
| 병렬 · 메모리 (nprocs — 사슬 길이 n 과 다름) | Stage A 러너 = `%pal nprocs 8` · `%maxcore 6000` (MB/코어) · 이량체 · 삼량체는 직렬로도 돌림 | 기본 n = 8 · maxcore 6000 → 합 48 GB. 그 기계에서 `nproc` (물리 코어) · `free -g` 를 먼저 보고 **n ≤ 물리 코어 − 2 · n × maxcore ≤ 남은 메모리의 75 %** 로 정한다 |
| MPI 전송층 고장 | n 8 로 2 시간 뒤 `btl_tcp … Connection reset` 로 두 번 죽음 · OpenMPI 4.x 는 `self,vader` · 5.x 는 `self,sm` (틀린 이름을 넣으면 MPI_Init 즉사) | `tools/sdcp/orca_mpi_env.sh` 를 source (판을 읽어 고름) · `%pal` 이면 ORCA 를 **전체 경로**로 부른다 |
| 시작 구조 덮어쓰기 | ORCA 는 끝나면 `* xyzfile` 의 파일을 최종 구조로 덮어쓴다 | 정본 입력은 읽기 전용 · 계산은 복사본 폴더에서 (`run_orca_stage_a.sh` 의 꼴) |
| Opt 값 · SP 값 | SDCP n-series: 'SP 값과 섞어 인용 금지' | 한 표에는 한 수준만 |
| 사슬 길이 n | SDCP n-series (n = 1 · 2 · 3 · 6) — 공액 사슬의 도핑 상태는 n 에 따라 크게 변했다 (백본 스핀 몫 35 → 80 %) · 같은 방법 · 같은 분할로만 비교 | PAA · PVDF 는 공액이 없고 닫힌 껍질이라 국소적일 것 — 그래도 가정하지 않고 n 수렴 시험으로 정한다 (§2) |
| 조각 크기 · 표본 셈 | PTFE 이량체 대 C10 · roll 변형은 독립 표본이 아님 · 시작 자리로 짝지은 차이가 자리 차가 아닐 수 있음 (자리 이동) | 다른 n 의 값을 한 표에서 비교하지 않는다 · 같은 자세의 변형을 따로 세지 않는다 · 이완 뒤 자리를 다시 확인 |
| 결합 에너지 정의 | PTFE · SDCP UMA 자리 훑기: `E_pose = E_complex − E_slab − E_mol(기체 ORCA 기하)` 는 **결합 에너지가 아니다** (수준이 다른 항 · 변형 몫이 섞임 · 조각 사이 비교 금지) | 복합체 · 조각을 **같은 수준 · 각자 이완** 으로 · BSSE 는 r2SCAN-3c 의 gCP (다른 범함수면 counterpoise) |
| 상태 선택 (8 번 반려) | 열린 껍질 · 자성 기판 · 산화환원이면 스칼라 보고량이 정의되지 않음 — 상태를 선언하거나 집계 규칙 | 여기 종은 **다 닫힌 껍질** (Zn²⁺ d¹⁰ · I₂ · I₃⁻ · 카복실레이트 · 물) 이라 스핀 문제는 없다 · 대신 **양성자 상태 (COOH · COO⁻) 와 전하** 가 같은 자리다 → 상태마다 따로 내고 섞지 않는다 |
| 분광 판정 | 실측 FT-IR (O–H 없음) + Raman (νs(SO₃) 1062) 로 neutral 대 doped 를 갈랐다 | PAA 의 COOH 대 COO⁻ · Zn 배위를 같은 방식으로 |

## 4. 다음

- litdb 논문 에이전트 (Claude duet) — 아래 §5 프롬프트를 사용자가 붙인다 · digest 는 litdb 전용 커밋으로 evac 에.
- 지침서 (글) 를 받으면 → 보고량 카드 초안 (①–⑤ · 분광 · MD 길) → 사용자 결정 → 계산.
- 첫 계산은 **검증 한 번**: [Zn(H₂O)₆]²⁺ 를 연속 용매 안에서 이완해 Zn–O 거리 · 진동이 상식 범위에 드는지 (ORCA 의 CPCM · SMD 는 이 저장소에서 아직 안 써 봤다).

## 5. litdb 논문 에이전트 프롬프트 (Claude duet 에 붙여 넣을 글)

```text
[논문 에이전트 요청 — Zn 배터리 (채정) · 2026-12-21]

목적: 채정의 원고 (수계 Zn–I₂ 전지 · ZnSO₄ 전해질 · MOF-808 코팅 셀룰로스 분리막의 바인더를 PVDF → PAA 로 바꿔 Zn 전착 균일화 + 폴리요오드 셔틀 억제) 에 붙일 DFT · MD 계산을 설계하려고 한다. 계산 설계에 쓸 수 있게 방법을 자세히 뽑아 달라.

태그 · 축 (꼭):
- 모든 digest 에 태그 `Zn 배터리` — litdb/topics.json 의 _topics 에 태그를 새로 등록 (id `Zn-battery` · label `Zn 배터리`) 하고 각 slug 에 붙인다.
- INDEX.md (SE 축) · INDEX_DEM.md (DEM 축) 에 섞지 않는다 — 새 축으로 (예: build_index.py 에 Zn 축을 더해 INDEX_ZN.md 생성) · `python3 tools/litdb/build_index.py --check` rc 0.
- 비교 문서는 새 파일 (예: comparison_vs_ours_Zn.md) — 우리 계산은 아직 없으니 '우리 계획과 비교' 칸으로 (계획 = kb/projects/zn_battery_mof808_paa_track_2026_12_21.md §2).

1 순위 — 요청 PPT 에 실린 6 편 (그림까지 보고 digest):
1. 10.1007/s40820-025-01921-y (Nano-Micro Lett.) — 셀룰로스 · APAM 과 Zn²⁺ · SO₄²⁻ 결합 에너지
2. 10.1002/aenm.70929 (Adv. Energy Mater.) — Na⁺ · Zn²⁺ · Al³⁺ 와 H₂O · –OH · –COOH · –COO⁻ 결합 · 물–리간드 교환 에너지
3. 10.1039/D2YA00171C (Energy Adv.) — sPPB 와 Zn 탈용매화 에너지
4. 10.1039/D4EE05527F (Energy Environ. Sci.) — Skin-QSSE (PPTA) 단계별 탈용매화
5. 10.1002/cssc.71068 (ChemSusChem) — CMC · CTS · HTCC 의 ESP (폴리요오드 쪽)
6. 10.1002/smll.202500223 (Small) — 다공 탄소 · ZnO 에 I₂ · I₃⁻ 흡착

2 순위 — 최근 2 년 발견 검색을 먼저 (제목 없이 주제어 + 연도), 기본 논문은 그 뒤:
- MOF-808 (· Zr-MOF · UiO 계) 분리막 / 코팅의 Zn–I₂ 폴리요오드 억제
- PAA · 카복실기 바인더 / 코팅 / 분리막의 Zn 음극 (전착 균일화 · Zn²⁺ 배위)
- PVDF 대 PAA (수계 바인더) 비교
- Zn²⁺ 용매화 · 탈용매화 DFT 방법 (cluster-continuum · SMD/CPCM · 교환 에너지 정의)
- I₃⁻ · I₅⁻ Raman 띠 · 폴리요오드 흡착 / 투과 장벽 DFT (MOF 창 · 고분자)
- ZnSO₄ 용액 · 고분자 계면의 MD (고전 역장 파라미터 · AIMD · MLIP)

digest 에 꼭 적을 것 (계산 설계용 — 없으면 '없음' 이라고):
- code · 판 / 범함수 · 기저 · ECP (Zn · I) / 분산 보정 / 용매 모형 (implicit · explicit · 무엇)
- 덩어리 모형 (고분자 토막 길이 · 끝 마감 · 전하 · COOH 대 COO⁻ 상태)
- 'binding · exchange · desolvation · adsorption energy' 의 **정확한 반응식과 기준 상태** (Zn 원자 대 Zn²⁺ · 수화 대 맨 이온 · E 대 G · BSSE)
- ESP 등치면 · 색 눈금 단위 / NEB · 투과 모형 / MD (역장 · 상자 · 농도 · 시간 · RDF · 배위수 정의)
- IR · Raman 띠 배정 (cm⁻¹)
- 보고 값 — 그림에서 읽은 값은 figure-read ≈ 로

규칙: 문헌 수치는 소환값 (우리 값과 섞지 않는다) · 그림 크롭 PNG 를 보고 digest (본 그림 / 안 본 그림 구분) · 결과는 litdb 전용 커밋으로 claude/evac-2026-12-16 에 push · PDF 를 못 구한 것은 목록으로 돌려준다 · 끝나면 slug · DOI · type · 한 줄 요약 표를 보고.
```
