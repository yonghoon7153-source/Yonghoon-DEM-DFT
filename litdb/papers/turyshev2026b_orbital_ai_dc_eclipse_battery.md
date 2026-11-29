<!-- digest 표준 양식 (paper-level STANDALONE) · 2026-11-29 대피 세션 (claude/evac-2026-11-25) 작성 · 우주배터리 트랙 (space-mission) 원문 digest.
     읽은 범위: 배터리 · 일식 · 열 · 전력 장 (§III.A–B · §V.D · §XII · §XIII.C–D · §XVI · 부록 F · Table 4 · 6–8 · 9 · 11 · 14 · 21) 정독 · 나머지 장은 구조 요약.
     그림: 6 장 전부 실독. 도구 크롭 5 장 중 4 장 (Fig. 1 · 3 · 4 · 5) 이 윗부분 잘림 → PDF 좌표로 다시 자름 · Fig. 6 · Table 3 은 도구가 못 뽑아 손 크롭 ·
     Table 18 은 위아래 본문이 섞여 다시 자름 (사유는 litdb/figures/<slug>/figures.json 의 recrop · manual_crop). 표는 이미지로 안 읽고 PDF 텍스트로.
     대피 규칙: 공유 표 (INDEX · comparison · _curation) 는 안 고침 — 메인 세션이 합친다. -->

# Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers — Turyshev (arXiv:2608.27499v1, 2026)

> slug `turyshev2026b_orbital_ai_dc_eclipse_battery` · arXiv `2608.27499v1 [physics.gen-ph]` (여백 도장 2026-08-27 · 원고 날짜 2026-08-31) · DOI 없음 (preprint · 심사 전) · type `시스템 공학 해석 모델 (원자 단위 계산 0 · 실험 0 · 수치 모의 0)` · PDF `litdb/inbox/space_archive/arxiv_2608.27499_turyshev_ops.pdf` (58 pp · 그림 6 · 표 21 · 식 1–116 + 부록 A–F) · digested `2026-11-29` · status ✅
> 태그 **[외부] [우주]** · 우주배터리 읽기 목록 key `turyshev2026b_orbital_ai_dc_eclipse_battery` (space-mission · 시나리오 B · 가설 H6 · 주장 V08)
<!-- space: scenario=A,B · hyp=H6 · claim=V08 -->

> elements: (없음 — 궤도 데이터센터 시스템 모델 · 배터리 화학계 지정 없음 · 원자 단위 소재 0)
> methods: — (용어집 목록 밖 · 해석적 질량 · 열 · 신뢰성 · 대기행렬 · 재고 모델)

> **저자**: **Slava G. Turyshev** (Jet Propulsion Laboratory, California Institute of Technology · 단독 저자) · NASA 계약 하 수행 (Acknowledgments p.49) · 참고문헌 45 · 동료 심사 전 preprint
>
> ⚠ **제목이 기획 bib 와 다르다.** 기획 · 읽기 목록의 "Orbital AI data centers: comprehensive architecture, eclipse battery mass, and nuclear/solar trade-offs" 는 **원문 어디에도 없다.** PDF 1 쪽 제목 = PDF 메타데이터 Title = **"Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers"**. arXiv 번호 (왼쪽 여백 도장 `arXiv:2608.27499v1`) · 파일 이름 · 기획이 적은 쪽 번호 (p.9 · p.37 · p.55–56) 는 모두 이 원고와 맞는다 — 기획이 본 원고는 이것이고 bib 제목만 틀렸다. slug 는 지시대로 그대로 둔다. (arXiv 목록 페이지는 프록시가 막아 온라인 대조는 못 했다.)
>
> **계보**: [1] Turyshev arXiv:2604.27197 *"Orbital Data Centers: Spacecraft Constraints and Economic Viability"* (2026-04 · 같은 저자) — 이 논문은 물리 기준점 (BOL PV 5.64×10³ m² · 방열판 2.50×10³ m² · 34–59 kg/kW) 을 [1] 에서 그대로 물려받고 (p.4) 그 위에 유지보수 · 물류 · 로봇 · 사람 지원 층을 얹는다. [1] 은 inbox 에 있고 digest 는 없다 (읽기 목록 key `turyshev2026a_space_ai_dc_physics` — 그 항목의 제목도 PDF 제목과 다르다).
>
> 🎤 talk 역링크: 해당 없음 (litdb/talks 인입 대기열에 없음) · Jeff Sakamoto 공저 아님.

---

## 0. 이 digest 를 읽는 법

**이 논문은 배터리 논문이 아니다.** 58 쪽 중 배터리 수치는 네 곳 (§III.A p.9 · §XII.B p.37 · `Table 14` p.37 · 부록 F.4 p.56) 과 부품표 세 줄 (`Table 6` · `Table 7` · `Table 8` p.21–22) 이 전부다. 본론은 MW 급 궤도 데이터센터 (ODC) 를 **고쳐 가며 오래 쓰는** 체계 — 교체 단위 · 로봇 · 재고 · 물류 · 사람 지원 — 다. 기획이 이 논문을 쓰는 자리는 V08 (일식 배터리 질량) 하나이고, 판정은 아래 `## 우주 임무 관점` 절에 있다.

⚠ **읽기 함정 넷**
1. **'per MW' = 전달 IT 전력 1 MW 당.** 버스 부하는 P_tot = α_OH·P_IT = **1.25 MW** (Eq. 5 · `Table 4`). 4.9–9.7 t/MW 와 7.6 t/MW 는 둘 다 1.25 MW × 35 분 = 0.729 MWh 를 IT 1 MW 로 나눠 적은 값이다.
2. **35 분 일식 배터리는 논문의 기준 설계가 아니다.** 기준은 고일조 LEO (`Table 4` "short eclipse duration" · `Table 14` "possible eclipse suppression") 이고, 일식 배터리 계산은 "그래서 고일조 궤도를 고른다" 는 근거로만 쓰인다 (p.9 · p.37 · p.56). 기준 설계의 배터리 모듈 모집단은 20 개 × 35 kg ≈ **0.70 t/MW** 다 (`Table 6` × `Table 7` · 합은 우리 산수).
3. **두 질량의 기준이 다르다.** 4.9–9.7 t/MW = 'end-of-life usable **system** specific energy' 75–150 Wh/kg (DoD · 수명말 · 포장을 한 숫자로 뭉친 값) · 중복 전. 7.6 t/MW = **셀** 200 Wh/kg × DoD 0.60 × EOL 0.80 · 포장 · 전력전자 · 중복 · 열제어 **제외**.
4. **'A–E' 가 셋이다.** 기획 시나리오 A–E (02 §1) ≠ 논문 `Table 13` 의 지원 체제 A–E (자율 · 무인 로봇 · 간헐 승무원 · 캠페인 · 상주) ≠ 논문 §XIV 의 임무 시나리오 A–D + 시스루나 (1 MW · 10 MW · 100 MW · 1 GW). **기획 시나리오 B (주기 일식 LEO) = 논문의 'ordinary eclipsing LEO'** (`Table 14`) 이고, 논문의 'Scenario B' 는 10 MW 클러스터다.

- 표 번호는 웹앱 링크를 위해 아라비아 숫자로 적는다 — `Table 4` = 원문 TABLE IV.
- **실제로 본 그림**: `Fig. 1` `Fig. 2` `Fig. 3` `Fig. 4` `Fig. 5` `Fig. 6` — **6 장 전부**. 도구 크롭 중 `Fig. 1` `Fig. 3` `Fig. 4` `Fig. 5` 는 윗부분이 잘려 있어 PDF 좌표로 다시 잘랐고, `Fig. 6` (상자 · 화살표만 있는 벡터 그림) 과 `Table 3` 은 도구가 못 뽑아 손으로 잘랐다. `Table 18` 은 위아래 본문이 섞여 다시 잘랐다.
- **안 본 것**: 표 21 장의 이미지 — 값은 전부 PDF 텍스트에서 옮겼다 (관례). 그림에서만 읽은 값은 `figure-read ≈`.
- **그림 중 배터리 · 열 · 전력을 직접 그린 것은 없다** — 배터리 · 열 수치는 본문 식과 표에만 있다. 그림은 구조도 (`Fig. 1`) · 로봇 예외 (`Fig. 2`) · 재고 (`Fig. 3`) · 물류 · 로봇 규모 (`Fig. 4`) · 상주 승무원 문턱 (`Fig. 5`) · 개발 순서 (`Fig. 6`) 다.

---

## 1. 한 줄 요약

MW 급 궤도 데이터센터를 '고쳐 가며 쓰는 산업 설비' 로 보고, 1 MW 기준 (100 kW 노드 10 + 예비 1 · 5 kW 카트리지 200) 에 대해 배치 질량 **49 / 61.25 / 75 t (≈ 50–75 kg/kW)** · 연간 표준 작업 **393–419 회/MW** · 물류 **5.3–9.0 t/(MW·yr)** (명목 6.6) · 로봇 **560–700 h/(MW·yr)** · 로봇 예외율 **p_exc ≤ 10⁻³** (목표 10⁻⁴) 를 닫힌 해석식으로 낸 시스템 공학 원고다. 배터리는 곁가지 — 일반 일식 LEO (35 분) 라면 0.729 MWh · **4.9–9.7 t/MW** (75–150 Wh/kg EOL usable system) · 셀 기준 **7.6 t/MW** · 6 년 교체 **0.8–1.6 t/(MW·yr)** 가 들므로 **고일조 (dawn–dusk) 궤도를 골라 이 짐을 뺀다** 는 논거로만 쓰인다.

⚠ 모든 값은 저자 스스로 "design allocations, not flight statistics" 라고 적은 계획 배분이다 (p.7 · p.47).

---

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 던지는 질문 | 위치 가치로 이미 정당화된 MW 급 ODC 가 있다면, 그것을 **유지하려면** 어떤 정비 · 물류 · 로봇 · 사람 체계가 필요한가 — 조건부 분석 (지상 클라우드 대비 경제성은 가정하지 않는다 · p.4) |
| 기준 계 | 고일조 LEO 550–700 km · P_Σ = 1 MW (IT) · α_OH 1.25 → P_tot 1.25 MW · 100 kW 노드 10 + 예비 1 · 5 kW 카트리지 200 (20–35 kg) · 설계 수명 10–15 yr · 연산 교체 4 yr · 보급 리드타임 180 일 · 목표 A_cap 0.9995–0.9999 (`Table 4`) |
| 물리 기준점 출처 | [1] (같은 저자 2604.27197): BOL PV 5.64×10³ m² · 방열판 2.50×10³ m² · 34–59 kg/kW (정비 체계 전 · p.4) |
| 배터리 관련 산출 | 일식 저장 질량식 (Eq. 8 = Eq. F5) · 35 분 · 69 분 예시 · 6 년 교체 흐름 · 배터리 모듈 고장률 · 교체 작업 시간 · 원격 측정 항목 |
| 열 관련 산출 | 방열판 면적식 (Eq. 9) · 온도 민감도 (Eq. 10 · `Table 11` −5.20) · 접합 온도 사슬 (Eq. 11) · 카트리지 냉각 상실 0.4 K/s (Eq. 13) · 방열판 분할 최적 (Eq. 42–43) · 원자력 두 온도 방열 (Eq. 115 · F6) · 열 수송 (Eq. 116) |
| 전력 관련 산출 | BOL PV 전력식 (Eq. 6) · PV 면적 (Eq. 7) · DC-link 저장 에너지 800 J (Eq. 14) · PV · 원자력 · 빔 전력 비교 (§XIII.C) |
| 이 논문이 안 하는 것 | 배터리 화학계 · 셀 온도창 · 히터 · 생존 전력 · 배터리 폐열 · DoD–수명 곡선 · 질량식 안의 방전 효율 · 일식 중 부하 줄이기 사례 · 수치 모의 (이산사건 모의는 권고만 · p.19) · 비행 자료 |

### 2b. 논문 지도 (19 장 + 부록 6 · 한 줄씩)

| § | 쪽 | 내용 | 이 digest |
|---|---|---|---|
| I | 4–5 | 동기 · 기여 여섯 | 1장 |
| II | 5–8 | 시스템 경계 · 운용 상태 · 작업 배분 (`Table 3`) · 기준 설계점 (`Table 4`) | 3a · 6장 |
| III | 8–12 | **A 전력 · 일식 저장 · 방열 (Eq. 5–12)** · **B 정비 중 열 과도 (Eq. 13–14)** · C 우주 환경 고장 물리 (15–19) · D 유연 구조 (21) · E 수리 가능계 수명 모델 (22–28) · F 상관 고장 (29–30) · G 기술 노후 (31–32) | **5.1–5.2 정독** · 나머지 6장 |
| IV | 13–15 | 상태 추정 · 원격 측정 목록 · 오경보 · 예지 · 사이버 | 5.7 (배터리 줄) |
| V | 15–17 | 교체 단위 위계 L1–L4 · 인터페이스 · **열 분할 (Eq. 42–43)** · 노드 크기 · 정비성 질량 (`Table 5`) | 5.5 |
| VI | 17–21 | 로봇 종류 · 작업 흐름 · 대기행렬 · 성공률 요구 (`Fig. 2`) · 로봇 복구 | 6장 |
| VII | 21–24 | **부품 배분 (`Table 6` · `Table 7`)** · **계획 교체 (`Table 8`)** · 노드 상실 · 예비 · 과도 고장 | **5.6 정독** |
| VIII | 24–27 | 기본 재고 (`Fig. 3`) · 창고 · **연간 물류 (`Table 9`)** · 추진제 · 반납 · 폐기 | 3e · 6장 |
| IX | 27–29 | 성능 지수 · 노드 크기 최적 · 가용도 예산 (`Table 10`) · 규모 법칙 (`Fig. 4`) · **민감도 (`Table 11`)** | 3b · 6장 |
| X | 30–32 | 불확도 · 검증 위계 (`Table 12`) | 6장 |
| XI | 32–36 | 사람 지원 체제 (`Table 13`) · 노동 · 경제 문턱 (`Fig. 5`) · 거주 질량 | 3f · 6장 |
| XII | 36–38 | 지연 · **일식 · 저장 요구** · 궤도 비교 (`Table 14`) · 위치별 사람 문턱 | **5.3 정독** |
| XIII | 38–40 | 노드 통째 교체 vs ORU · 자유비행 vs 척추 · **PV · 원자력 · 빔 전력** · **단상 · 이상 · 수동 열 수송** · 로봇 · 가압 · 비교표 (`Table 15`) | **5.5 정독** |
| XIV | 40–43 | 임무 시나리오 A 1 MW · B 10 MW · C 100 MW · D 1 GW · 시스루나 (`Table 16` · `Fig. 6`) | 6장 |
| XV | 43–45 | 성숙도 (`Table 17`) · 단계 문턱 (`Table 18`) · 개발 순서 · 연구 우선순위 | 6장 |
| XVI | 45–47 | 근본 제약 · 위험 (`Table 19`) · 모델 한계 · 타당성 판단 | **5.8** · 10장 |
| XVII–XIX | 47–49 | 과학 응용 · 전략 · 결론 | 6장 |
| 부록 A–E | 49–55 | 가용도 · 고장 · 재고 · 로봇 · 사람 경제 유도 (`Table 20`) | 6장 |
| **부록 F** | 55–57 | **F.1 전력 · 방열판 · F.2 냉각 상실 · F.3 저장 전기 에너지 · F.4 일식 배터리 · F.5 원자력 두 온도 방열** · F.6 기준 파라미터 (`Table 21`) | **5.4 정독** |

---

## 3. 핵심 수치 총정리 ★

> 원문 값은 쪽 · 식 · 표와 같이 적는다. **`우리 산수`** = 우리가 원문 값으로 계산한 것 · **`기획 수치`** = kb/projects/space_battery 의 1 차 모델 값. 셋을 한 칸에 섞지 않는다.

### 3a. 기준 설계점 (`Table 4` p.8 · `Table 21` p.57)

| 항목 | 값 | 비고 |
|---|---|---|
| 궤도 | high-sunlight LEO ≈ 550–700 km | "Low transport latency and short eclipse duration" — **일식 시간 숫자는 안 적음** |
| P_Σ (IT) | 1 MW = 100 kW 노드 10 | 예비 노드 1 + 5 % hot headroom |
| α_OH · P_tot | 1.25 · 1.25 MW | α_OH 안에 전력변환 · 열수송 · 항전 · 자세 · 통신 · 로봇 대기 · 추진 평균 (p.8) |
| 카트리지 | 5 kW · 20–35 kg · 200 개/MW | 질량 예에서는 25 kg |
| 활성 하드웨어 | 34–59 kg/kW ([1]) | 저 · 명목 · 고 = 40 · 49 · 59 t |
| 정비성 하드웨어 | 3–7.5 kg/kW | 인터페이스 · 분할 · 로봇 · 공구 · 창고 · 사람 호환 작업대 (`Table 5`) |
| 1선 재고 ORU | 2–2.5 kg/kW | 예비 노드 제외 |
| 예비 노드 | 4–6 t | 100 kW 1 기 |
| 배치 질량 | 49 · 61.25 · 75 t (Eq. 47) | "approximately 50–75 t/MW, not a closed flight mass" |
| 보급 리드타임 · 설계 수명 · 연산 교체 | 180 일 · 10–15 yr · 3–5 yr (기준 4) | |
| 목표 A_cap | 0.9995–0.9999 | 예비 포함 용량 가중 가용도 |
| 배터리 파라미터 (e_b · ρ_DoD · f_EOL) | **`Table 21` 에 없다** | 배터리가 기준 계산 사슬 밖이라는 표시 |

### 3b. 전력 · 일식 저장 · 방열 (§III.A p.8–9 · §XII.B p.37 · 부록 F.1 · F.4 p.55–56 · `Table 11` p.29) ★

| 물성 | 값 | 조건 | 출처 |
|---|---|---|---|
| 일식 에너지 E_ecl | **0.729 MWh** (§XII.B 는 '≈ 0.73') | P_tot 1.25 MW × t_ecl 35 min · **조절 버스 기준** ("delivered from storage") | p.9 · p.37 |
| 일식 배터리 질량 (시스템) | **≈ 4.9–9.7 t/MW** "before redundancy" | EOL usable system specific energy 75–150 Wh/kg (출처 인용 없음) | Eq. (8) · p.9 · p.37 |
| 일식 배터리 질량 (셀) | **≈ 7.6 t/MW** | e_b 200 Wh/kg · ρ_DoD 0.60 · f_EOL 0.80 · "excludes packaging, power electronics, redundancy, and thermal control" | Eq. (F5) p.56 |
| GEO 계절 일식 | 69 min → ≈ 1.44 MWh · 9.6–19.2 t/MW | 같은 75–150 Wh/kg | p.9 |
| 일식 궤도 배터리 교체 흐름 | 0.8–1.6 t/(MW·yr) + "tens of scheduled operations" | 6 년마다 전량 교체 | p.37 |
| 일반 일식 LEO 의 짐 | "multi-tonne batteries, 10⁴–10⁵ cycles, thermal cycling" · "generally inferior for a continuous IT load" | 정성 | `Table 14` p.37 |
| 방열판 순 열유속 q_net | ≈ 500 W/m² | ε 0.90 · η_view 0.85 · T_rad 350 K · q_env 150 W/m² | Eq. (F2) p.55 |
| 방열판 면적 A_rad | ≈ 2.5×10³ m² | P_tot 1.25 MW | p.55 ([1] 의 2.50×10³ m² 와 같다) |
| 방열판 질량 | ≈ 12.5 t | 유효 면밀도 5 kg/m² | p.55 |
| T_rad 350 → 400 K | 이상 방출 ×1.71 | "only if package, cold-plate, and loop temperature drops preserve junction margin" | p.55 |
| 면적의 T_rad 탄성도 | **−5.20** (= −4 q_emit/q_net · q_emit 650.95 · q_net 500.95 W/m²) | 기준점 · q_env ≠ 0 이면 −4 보다 가파르다 | Eq. (10) · `Table 11` |
| 면적의 q_env 탄성도 | +0.30 (= q_env/q_net) | 흡수 열유속이 방출에 다가가면 발산 | `Table 11` |
| PV 질량의 비출력 탄성도 | −1 (배치 비출력 SP_PV) | | `Table 11` |
| 100 kW 노드 방열판 | ≈ 250 m² → 20–30 m² 판 10 장 · 판 1 장 상실 ≈ 노드 방열 10 % | node-level throttling + 클러스터 예비로 덮는다 | §V.D p.16 |

### 3c. 열 과도 · 저장 전기 에너지 (§III.B p.9–10 · 부록 F.2–F.3 p.55–56)

| 항목 | 값 | 조건 |
|---|---|---|
| 카트리지 냉각 상실 초기 승온 | **≈ 0.4 K/s** | p_c 5 kW · m_c 25 kg · c_p,eff 500 J/(kg·K) · 수동 방열 무시 (Eq. 13 · F3) — ⚠ **연산 카트리지 값 · 배터리 아님** |
| 25 K 여유 소진 | ≈ 1 분 | → 전원 차단은 1 초 미만~수 초 · 작업 이전은 칩 보호 수단이 못 된다 |
| DC-link 저장 에너지 | 800 J | C_dc 10 mF · V_bus 400 V (Eq. 14 · F4) — 블라인드 메이트 커넥터 · 로봇 손끝을 망가뜨릴 수준 |

### 3d. 신뢰성 · 교체 — 배터리 줄 (`Table 6` p.21 · `Table 7` · `Table 8` p.22 · `Table 20` p.53)

| 항목 | 배터리 모듈 값 | 같은 표의 맥락 |
|---|---|---|
| 모집단 N (per MW) | **20** | 카트리지 200 · 저장 모듈 700 · 밸브 300 |
| 비계획 고장률 λ | 0.04 /yr (MTBF_eq 25 yr) | |
| 비계획 사건 Λ | 0.8 /yr | 전체 70.2 /yr 중 |
| 교체 작업 시간 | 2.5–5 h/사건 (`Table 7`) · L2 변환기 · 배전 · 배터리 단계 합 2.5–6.5 h (`Table 20`) | 카트리지 1.0–1.5 h |
| 단위 질량 | **35 kg** | ⚠ §V.B 는 배터리를 포함한 L2 ORU 를 "50–150 kg class" 라고 적었다 |
| 비계획 질량 흐름 | 28 kg/yr | 전체 1,138 kg/yr |
| 계획 교체 | 주기 6 yr · 3–4 회/yr · **0.12 t/yr** · 로봇 9 h/yr (`Table 8`) | 계획 합 323–349 회 · 2.88–3.98 t/yr |
| ▶ 기준 설계의 배터리 모집단 질량 | 20 × 35 kg = **0.70 t/MW** · `Table 8` 0.12 t/yr × 6 yr = 0.72 t (우리 산수) | 35 분 일식 배터리 4.9–9.7 t/MW 의 약 7–14 % |
| ▶ 그 배터리의 전부하 지속 | 75–150 Wh/kg 로 보면 52.5–105 kWh → P_tot 1.25 MW 에서 **2.5–5.0 분** (우리 산수) | 논문은 이 배터리의 에너지 · 용도를 적지 않는다 |

### 3e. 연간 물류 (`Table 9` p.26)

| 흐름 | t/(MW·yr) |
|---|---|
| 비계획 교체 (카트리지~방열판) | 1.3–2.0 (직접 1.14 + 시운전 15 % + 미모델 10–30 % · 부록 B.4) |
| 노드 통째 상실 | 0.5–1.5 (λ_cat 0.01–0.03 /yr · 5 t 노드) |
| 계획 기술 교체 | 2.88–3.98 (**배터리 0.12 포함**) |
| 소모품 · 정비 재료 | 0.1–0.5 |
| 포장 · 수송 | 0.5–1.0 |
| **직접 합** | **5.28–8.98 → 5.3–9.0** · 명목 6.6 (1.50 + 0.75 + 3.38 + 0.25 + 0.70) |
| 1 세대 목표 · 성숙 목표 | ≤ 8 · 3–5 |
| ▶ 35 분 일식 궤도였다면 | 배터리 교체 0.12 → 0.8–1.6 이므로 **+0.7–1.5 t/(MW·yr)** (우리 산수) — 명목 6.6 의 약 10–22 % |

### 3f. 로봇 · 예외 · 사람 (Eq. 51–53 · 99–110 · `Fig. 2` · `Fig. 5`)

| 항목 | 값 |
|---|---|
| 표준 작업 | 70.2 (비계획) + 323–349 (계획) = 393–419 회/(MW·yr) |
| 로봇 시간 | 559–694 → 560–700 robot-h/(MW·yr) (Eq. 60) · 3,500 h/robot-yr 이면 0.16–0.20 대 |
| 외부 복구 예외 p_exc | ≤ 10⁻³ · 목표 10⁻⁴ (Eq. 52) — 400 회 × 1 % = 4 건/MW-yr · 4,000 건/GW-yr |
| 최종 미해결 p_U | 1 MW · 12 yr (4,800 회) 동종 독립 진단: 5 % → ≤ 1.07×10⁻⁵ · 1 % → ≤ 2.09×10⁻⁶ (Eq. 53) |
| 노드 파국 위험 | λ_cat ≲ 0.01–0.03 /yr per 100 kW node · 대영역 λ_dom ≲ 10⁻³ /yr (영향 비율 · 지속 시간과 함께) |
| 사람 노동 | 23–90 crew-h/(MW·yr) (명목 35 · 스트레스 140 · Eq. 99) |
| 상주 경제 문턱 | 중심 사례 533 MW (C_H,0 0.8 B$/yr · v 100 M$/MW-yr · ΔA 0.01 · s 0.5 M$/MW-yr · Eq. 108) · 범위 0.1–5 GW |
| 긴급 방문 문턱 | 8 MW (C_v + C_log,v = 200 M$ · Δt 0.25 yr · Eq. 110) |

### 3g. 궤도 지리 (`Table 14` p.37 · §XII)

| 체제 | 정비 짐 (배터리 · 열 관련 굵게) | 교리 |
|---|---|---|
| 고일조 LEO | 잔해 · 원자 산소 · 항력 · 큰 노출 면적 · "possible **eclipse suppression**" | 자율 · 로봇 기본 |
| **일반 일식 LEO** | **multi-tonne batteries · 10⁴–10⁵ cycles · thermal cycling** · 항력 · 잔해 | 배터리 교체 흐름이 큰 로봇 정비 · "generally inferior for a continuous IT load" |
| 높은 LEO · MEO | 많은 껍질에서 갇힌 방사선 강함 · 구조 느림 | 자율 우세 |
| GEO | 강한 방사선 · **계절 일식** · ≈ 0.24 s 왕복 | 로봇 정비 · 수명 연장 |
| 시스루나 · 라그랑주 | 태양 입자 · 은하 우주선 · ≈ 2.6 s 왕복 | 강한 자율 |
| 심우주 · 태양 중심 | 긴 지연 · 빠른 구조 불가 | 사실상 자율 |

- 지연: LEO 수 ms · GEO 편도 119 ms (왕복 ≥ 238 ms) · 달 편도 1.28 s (왕복 2.56 s) (Eq. 111).
- 원문: *"'continuous sunlight' should never be assumed from location name alone"* (p.37).

### 3h. 원자력 · 열 수송 (§XIII.C–D p.39 · 부록 F.5 p.56)

| 항목 | 값 |
|---|---|
| 원자로 열출력 | P_e 1.25 MW · η_e 0.25 → P_rx 5 MW · 변환 폐열 3.75 MW (Eq. 115) |
| 5 MW 전부 350 K 방열 | 기준 방열판의 약 4 배 (우리 산수 9,981 m² = 4.0 배) |
| 고온 방열 | 3.75 MW 를 700 K · εη 0.75 → A_h ≈ 370 m² (Eq. F6 · 우리 산수 367 m²) — IT 쪽 350 K 2,500 m² 는 그대로 남는다 |
| 열 수송 | ṁ = Q/(c_p ΔT) (Eq. 116) · 이상 유동은 유량을 줄이지만 유동 불안정 · 비응축 기체 · **freeze/thaw** · 누설 복구 어려움 → 첫 MW 는 수동 국부 확산 + 격리된 단상 (또는 검증된 이상) 루프 여럿 |

---

## 4. 모델 · 가정 — 원자 단위 계산 대신 ★

- **원자 단위 계산 0 · 실험 0 · 수치 모의 0.** 전부 닫힌 해석식과 손산 예시다. 코드 · 스크립트 언급 없음. 이산사건 모의는 "followed by discrete-event simulation for mission design" 이라고 권고만 한다 (p.19).
- 템플릿의 DFT 항목 (code · functional · pseudo · k-points · ecut · DFT+U · AIMD · MLIP · 무질서 처리) — **전부 해당 없음**.
- **배터리 모델 (Eq. 8 = Eq. F5)**: M_b = P_tot·t_ecl / (e_b·ρ_DoD·f_EOL,bat).
  · 들어 있는 것 = 버스 에너지 · 비에너지 · 허용 DoD · 수명말 잔존 용량.
  · **없는 것** = 방전 · PMAD 효율 (η_b 는 PV 식 Eq. 6 에만) · 온도 감액 · 예비 에너지 · SOC 하한 · 중복 스트링 · 포장 (F.4 는 명시적으로 제외) · DoD–사이클 수명 결합 (6 년 교체 주기는 주어진 값).
  · 정의가 두 곳에서 다르다 — Eq. (8) 의 e_b 는 "specific energy", F.4 의 e_b 는 "cell specific energy". 본문 예 (75–150 Wh/kg) 는 셋을 한 숫자로 뭉친 'EOL usable system' 값이다.
  · 출처: "These relations reproduce the power-system structure developed for ODC feasibility studies [1, 8]" ([8] = NASA *State-of-the-Art Small Spacecraft Technology* 2025, NTRS 20250000142). **75–150 Wh/kg 와 200 Wh/kg · 0.60 · 0.80 에는 출처 인용이 없다.** (자매 논문 [1] 은 e_b 150–265 Wh/kg · ρ_DoD "0.3–0.8, set by cycle-life requirement" · f_EOL 0.7–0.9 를 둔다 — [1] 을 grep 으로만 확인 · 정독 아님.)
- **PV 모델 (Eq. 6–7)**: P_PV^BOL = P_tot/(η_PMAD·f_EOL,PV) · [1 + (1 − f_⊙)/(f_⊙·η_b)] · A_PV^BOL = P_PV^BOL/q_PV (q_PV = η_PV·η_geom·S₀). 일식은 배터리 질량과 PV 크기에 **두 번** 들어간다 (괄호 항). 이 논문은 η_PMAD · η_b · f_EOL,PV · f_⊙ 값을 적지 않는다.
  · 우리 산수 (예시 · 가정 표시): f_⊙ = 0.628 (550 km · β = 0 · 우리 기하 계산) · η_b = 0.9 (가정) 이면 괄호 = 1.66 — PV 가 상시 일조 대비 66 % 커진다.
- **방열판 모델 (Eq. 9–11)**: A_rad = P_tot/(ε·η_view·σ·T_rad⁴ − q_env) · ∂lnA/∂lnT = −4εησT⁴/(εησT⁴ − q_env) · T_j = T_rad + ΔT_pkg + ΔT_interface + ΔT_loop + ΔT_panel — 방열판 온도 상한은 반도체 접합 온도 사슬이 정한다 ("not by radiator material alone").
- **질량 분해 (Eq. 12)**: m_kW = m_kW,PV + m_kW,bat + m_kW,rad + m_kW,fixed + m_kW,maint.
- **열 과도 (Eq. 13 · F3)**: dT/dt ≈ (P_r − Q_passive)/(m_c·c_p).
- **수명 · 교체 (Eq. 22–27)**: Λ_i = N_i·h_i(t) · h_i(t) = 유아 사망 + 평탄 + 마모 (Eq. 23 · B2 Weibull) · Ṁ_rnd = Σ N_i h_i m_i · Ṁ_ref = Σ M_i/T_r,i · Ṁ_cat = N_n λ_cat M_n. 원문: "Batteries, bearings, capacitors, pumps, and flexible mechanisms often require β > 1 wearout models" (부록 B.1 p.51) — 그런데 배터리 질량식에는 마모 모델이 안 들어간다.
- **열 · 기계 사이클 피로 (Eq. 18–19)**: Coffin–Manson Δε_p/2 = ε′_f (2N_f)^c · Miner D = Σ n_j/N_f,j (≳ 1 에서 파손) — 땜납 · 접속 · 실 · 복합재용. 배터리에는 적용하지 않는다.
- **나머지 도구**: SEE 율 적분 (15) · MMOD 충돌 수 (16) · 원자 산소 침식 (17) · 커넥터 Weibull (20) · 보 1 차 모드 (21) · 가용도 (28 · A1–A6) · 상관 고장 (29–30 · 95) · 노후 벌점 (31–32 · B7–B8) · 상태 추정 · 잔차 · 관측 가능성 (33–36) · 오경보 (37–39) · 잔여 수명 결정 (40) · 분할 최적 (42–43) · 노드 크기 (44–45 · 86–87) · 대기행렬 (48–50 · 94 Pollaczek–Khinchine) · 예외 수 (51–53 · D3–D4) · k-of-n 로봇 가용도 (54 · D5) · 기본 재고 (70–74 · C1–C2) · 물류 · 반납 · 재생 (75–79) · 성능 지수 (80–85) · 민감도 (90) · 베이즈 위험 갱신 (92) · 불확도 전파 (96) · 사람 경제 (97–110) · 지연 (111) · 위치 문턱 (112–113) · 원자력 (115) · 열 수송 (116).
- **파라미터의 성격**: `Table 21` 은 "conditional architecture inputs" · 부품 위험률은 "design inputs … not estimated flight rates" (p.21) · 모델 한계 다섯 + 미폐합 목록 (p.47).

---

## 5. 장별 정독 — 배터리 · 일식 · 열 · 전력 ★

### 5.1 §III.A 전력 · 일식 저장 · 방열 (p.8–9) — 배터리 질량식의 원전

- 출발점: *"The maintenance architecture cannot be separated from the physical size of the platform."* P_tot = α_OH·P_IT (Eq. 5).
- 일조 비율 f_⊙ 에서 PV 는 순간 부하와 일식 중 쓴 에너지 재충전을 같이 대야 한다 → Eq. (6) · (7).
- 배터리: Eq. (8) — *"where e_b is specific energy, ρ_DoD is allowable depth of discharge, and f_EOL,bat is retained usable capacity."*
- 예시 원문: *"A 35 min eclipse at P_tot = 1.25 MW requires 0.729 MWh at the regulated bus. An end-of-life usable system specific energy of 75 Wh/kg to 150 Wh/kg therefore implies approximately 4.9 t to 9.7 t of storage per MW before redundancy. In geostationary Earth orbit (GEO), a seasonal-eclipse maximum of 69 min gives approximately 1.44 MWh and 9.6 t to 19.2 t per MW."*
- 결론 원문: *"High-sunlight orbit selection is consequently not only a capital-mass choice; it removes a large population of life-limited, cycle-sensitive hardware from the maintenance flow."* — **배터리를 왜 계산했는지가 여기서 정해진다.** 일식 궤도의 짐을 보이고 고일조 궤도를 고르는 근거다.
- **35 분의 정체** — 이 논문은 궤도 기하를 적지 않는다. 우리 산수 (원통 그림자 · β = 0) 로 550 km 35.6 분 · 600 km 35.5 분 · 700 km 35.3 분 → **35 분은 550–700 km 의 β = 0 최대 일식**이다 (자매 논문 [1] `TABLE IX` 도 550 km · β = 0 에서 35.6 min · f_⊙,min 0.628 — grep 확인). 실제 일식은 β 에 따라 이보다 짧고 고β 에서는 0 이 된다 ⇒ **매 궤도 35 분 · 전부하 방전은 설계 최악값**이다.
- GEO 69 분: 우리 산수 69.4 분 (춘추분 · 원통 그림자) — 맞다.
- 방열 쪽: Eq. (9) · (10) — *"which is more negative than −4 when environmental absorption is non-negligible. Raising radiator temperature therefore strongly reduces required radiator area and mass, but it reduces semiconductor timing margin and lifetime and increases leakage."* → Eq. (11) 의 접합 온도 사슬.
- 정비성 열 벌점: dry-break · 밸브 · 어큐뮬레이터 · 중복 펌프 · 국부 격리 · 교체형 판이 방열판 유효 면밀도와 펌프 부하를 올린다 → m_kW,maint (Eq. 12).

### 5.2 §III.B 정비 중 열 과도 (p.9–10)

- 원문: *"High-power cartridges have little time to survive a loss of coolant."* Eq. (13) → 5 kW · 25 kg · 500 J/(kg·K) 에서 ≈ 0.4 K/s · 25 K 여유 ≈ 1 분.
- 귀결: 하드웨어 보호 = 1 초 미만~수 초 전원 차단 · 작업 이전은 서비스 보존용이지 칩 보호용이 아니다 · 열 인터페이스를 열기 전에 카트리지를 반드시 끄고, 노드는 교체 중 이웃 모듈을 흔들지 않을 우회 유량이나 열 여유를 가져야 한다.
- DC-link (Eq. 14): 10 mF · 400 V = 800 J → 격리 · 제어 방전 · 전압 확인 · 기계 인터록 순서.
- ⚠ **배터리 이야기가 아니다.** 기획 증거 감사 (01 · Turyshev 행) 와 등록부 V08 이 '냉각상실 0.4 K/s' 를 배터리 질량 모델 줄에 같이 적었는데, 이 값은 GPU 급 연산 카트리지의 냉각 상실 승온이다. 배터리 셀의 열용량 · 발열로 바꿔 쓰면 안 된다.

### 5.3 §XII 궤도 지리 — 일식 · 저장 요구 (p.36–38 · `Table 14`)

- §XII.B 원문: *"For eclipse duration t_ecl, the regulated bus energy is E_ecl = P_tot t_ecl. The reference 1 MW IT load with α_OH = 1.25 and a 35 min eclipse requires approximately 0.73 MWh delivered from storage. At an end-of-life usable system specific energy of 75 Wh/kg to 150 Wh/kg, storage mass is approximately 4.9 t/MW to 9.7 t/MW before redundancy. Replacing that battery inventory every six years adds roughly 0.8 t/(MW yr) to 1.6 t/(MW yr) and tens of scheduled operations. A high-sunlight dawn–dusk LEO architecture is therefore favorable not only for initial mass but also for maintenance throughput."*
- "delivered from storage" — 버스로 **전달할** 에너지다. 배터리 단자에서 버스까지의 손실 (PMAD · 방전 효율) 이 질량식에 없으므로 저장해야 할 에너지는 0.729 MWh 보다 크다 (§10 ①).
- 6 년 교체 → 0.81–1.62 t/(MW·yr) (우리 산수). 6 년이면 550–700 km 에서 약 31,950–32,990 궤도 = 사이클 (우리 산수) — `Table 14` 의 "10⁴–10⁵ cycles" 안이다. 논문은 이 사이클 수와 DoD 0.60 · EOL 0.80 의 양립을 따지지 않는다 (§10 ③).
- GEO: *"Storage is used intensively during eclipse seasons rather than every orbit, changing both battery power and cycle-life design."* 시스루나 · 라그랑주: 궤적별 그림자 · 열 해석 필요.
- `Table 14` 일반 일식 LEO 행 — 위 3g.
- §XII.D: 사람 문턱은 LEO 0.3–1 GW → GEO · 시스루나는 수 GW (단독 운용 감도 사례).

### 5.4 부록 F — 보조 물리 계산 (p.55–56)

- **F.1 전력 · 방열판**: P_tot = 1.25 MW (F1) · q_net ≈ 500 W/m² (F2) → A_rad ≈ 2.5×10³ m² · 5 kg/m² 이면 ≈ 12.5 t · 400 K 이면 ×1.71 (조건부).
  · 우리 산수: q_emit = 0.90 × 0.85 × σ × 350⁴ = 650.95 W/m² · q_net 500.95 · A = 2,495 m² · 12.48 t · 400 K 이면 A = 1,301 m² (−48 %).
- **F.2 냉각 상실**: dT/dt = (P_r − Q_passive)/(m_c c_p,c) (F3) → 0.4 K/s · *"ground commands are not a primary protection layer."*
- **F.3 저장 전기 에너지**: E_C = ½CV² = 800 J (F4).
- **F.4 일식 배터리 계산** (전문):
  *"With t_ecl = 35 min, P_tot = 1.25 MW, cell specific energy e_b, allowable depth of discharge ρ_DoD, and end-of-life capacity fraction f_EOL, M_b = P_tot t_ecl/(e_b ρ_DoD f_EOL). (F5) For e_b = 200 Wh/kg, ρ_DoD = 0.60, and f_EOL = 0.80, M_b ≃ 7.6 t/MW. This excludes packaging, power electronics, redundancy, and thermal control. High-sunlight orbit selection can therefore remove several tonnes per MW and a major refresh stream."*
  · 우리 산수: 분모 = 200 × 0.60 × 0.80 = **96 Wh/kg (셀 기준 사용 가능 비에너지)** → 729.17 kWh / 96 = **7,595 kg** (기획의 Python 검산 7.595 t/MW 와 같다).
  · 🔑 **이 96 Wh/kg 는 본문 범위 75–150 Wh/kg 의 아래쪽 1/3 에 든다 — 그런데 이것은 포장 · 전력전자를 뺀 셀 값이다.** 같은 셀 가정에 포장을 더하면 '시스템' 값은 96 보다 작아져야 하므로, 본문 범위 위쪽 (150 Wh/kg → 4.9 t) 은 F.4 보다 낙관적인 셀 · DoD · EOL 을 전제한다 (우리 산수 · 논문은 75–150 의 근거를 적지 않는다).
- **F.5 원자력 두 온도 방열**: A_h ≈ 3.75 MW/(0.75 σ 700⁴) ≈ 370 m² (F6) + IT 2,500 m² → *"radiator area comparable to or somewhat larger than the PV case if high-temperature conversion is achieved, but it adds reactor and shielding mass. Rejecting conversion heat at the IT temperature would be prohibitive."*
- **F.6**: `Table 21` 기준 파라미터 — 배터리 파라미터는 이 표에 없다 (3a).

### 5.5 열 분할 · 열 수송 · 전력원 비교 (§V.D p.16 · §XIII.C–D p.39 · `Table 15` p.40)

- 방열판 분할 (Eq. 42–43): J_p(n_p) = n_p m_v + C_A φ_p A τ_p/n_p → n_p* = (C_A φ_p A τ_p/m_v)^{1/2}. 큰 면적 · 긴 수리 지연 · 높은 용량 가치 → 잘게, 무거운 밸브 · 헤더 → 굵게. 기준 노드 ≈ 250 m² → 20–30 m² 판 10 장 · 판 1 장 상실 ≈ 10 % (node-level throttling + 예비).
- 노드당 최소 4 개의 독립 격리 열 루프 (§V.D · 결론 p.49).
- 전력원 (§XIII.C):
  · PV = 성숙 · 수천 m² · 지향 · 전개 · 열화 여유 · 큰 구조 관성 · **일식 민감**.
  · 원자력 = 일조 · 일식 의존 제거 · 대신 원자로 · 변환기 · 차폐 · 고온 재료 · 발사 안전 · **두 번째 방열 문제** — *"It does not remove the heat-rejection requirement."*
  · 빔 전력 = 발전 질량을 다른 플랫폼으로 옮길 뿐 (수신기 · 지향 · 변환 손실 · 외부 의존) · *"Beam interruption also becomes a correlated power hazard unless local ride-through and multiple sources are provided."* — 국부 저장이 필요하다는 뜻이지만 크기는 안 적는다.
- 열 수송 (§XIII.D · Eq. 116): 단상 = 진단 · 제어 쉬움 · 펌프 전력 · 큰 유량 / 이상 = 잠열로 유량 감소 · 대신 유동 불안정 · 재고 제어 · 비응축 기체 · **freeze/thaw** · 누설 복구 어려움. 첫 MW 는 보수적으로.
- `Table 15` 판정: PV = "baseline in high-sunlight low Earth orbit" · 원자력 = "potentially competitive at high scale; requires separate high-temperature heat rejection" · 빔 = "long-term ecosystem option".

### 5.6 기준 설계의 배터리 — 부품표 세 줄 (`Table 6` · `Table 7` · `Table 8` · p.21–22) ★

- 배터리 = L2 ORU (§V.B: 변환기 · 배전 · **배터리** · 펌프 · 밸브 매니폴드 · 스위치 · 항전, "50–150 kg class") · 교체 = 고정 다관절 팔 (§VI.A b · `Table 3`: 원격 조종 다관절 로봇, 대안 방문 대형 정비선 (heavy servicer) · 단기 승무원) · 사람 작업 목록에도 *"manage high-risk battery, pressure, propellant, and return-cargo operations"* (§XI.D p.35).
- 숫자 (위 3d): 모집단 20 · λ 0.04 /yr · 2.5–5 h · 35 kg · 계획 6 yr · 0.12 t/yr.
- 🔑 **우리 산수**: 20 × 35 kg = 0.70 t/MW (= `Table 8` 0.12 t/yr × 6 yr = 0.72 t) — **35 분 일식 배터리 (4.9–9.7 t/MW) 의 약 7–14 %.** 75–150 Wh/kg 를 적용하면 52.5–105 kWh = 전부하 1.25 MW 의 **2.5–5.0 분**. 즉 논문의 기준 설계는 **전부하 일식 지속용 배터리를 싣지 않는다** — 고일조 궤도 (일식 억제) 를 전제로 한 크기다. 논문은 이 배터리가 무엇을 위한 것인지 (부하 평준화 · 짧은 계절 일식 · 안전 모드 · 기동) 적지 않는다.
- ⚠ **표 사이의 어긋남**: 단위 질량 35 kg (`Table 7`) vs L2 급 50–150 kg (§V.B). `Table 7` 의 다른 L2 품목 (변환기 20 · 배전 40 · 펌프 30 · 밸브 10 kg) 도 다 50 kg 아래다.
- 연간 물류 `Table 9` (5.3–9.0 t/(MW·yr)) 는 이 0.12 t/yr 만 담는다 — §XII.B 의 0.8–1.6 t/(MW·yr) 는 **반사실 (일반 일식 LEO) 값**이고 본 물류 합에는 없다.

### 5.7 원격 측정 · 예지 · 시스템 식별 · 폐기 — 배터리 줄 (§IV · §X.A · §VIII.E)

- 최소 측정 목록 (p.13): *"battery temperature, impedance, cell divergence, coulombic efficiency, and estimated usable capacity"* — 우리 DOE 지표 (EIS · 잔존 용량 · 쿨롱 효율) 와 같은 줄.
- 예지 (p.14): 배터리 · 펌프 · 반작용휠 · 광 단말 · 변환기 · 커넥터마다 명시적 건강 지표 + 신뢰 구간 · 함대 전체 베이즈 갱신 (부품 하나를 떼어 보면 같은 부품 전체의 사후 위험이 바뀐다).
- 드리프트 (p.30): *"For batteries, converters, pumps, and thermal loops, deliberate low-amplitude system identification during scheduled quiet windows can estimate impedance, efficiency, pressure-flow curves, or thermal conductance and separate slowly varying bias from actual wear."* — 궤도 위 저진폭 임피던스 측정으로 센서 편향과 실제 열화를 가른다는 운용 개념.
- 폐기 (p.27): LEO 저가 하드웨어는 *"batteries discharged and isolated"* 후 컨테이너에 담아 재진입 · 폐기 운반체로.

### 5.8 근본 제약 · 타당성 판단 (§XVI p.45–47)

- 근본 제약 여섯 중 셋이 이 트랙 축: ① 전력 거의 전부가 열 ② 방열 열유속 ∝ T⁴ · 접합 온도 · 열저항 · 환경이 상한 ③ *"eclipse energy is proportional to power and eclipse duration"* — *"These constraints can be managed by orbit, workload, temperature capability, and architecture, but not eliminated."*
  · ⚠ 'workload' 로 관리할 수 있다고 적었으면서 일식 중 부하를 줄인 배터리 사례는 계산하지 않는다 (§10 ④).
- `Table 19` 열 위험: "Radiator or thermal-loop common failure → rapid multi-node derating or loss · medium" → 격리 루프 여럿 · 국부 열관성 · 교체형 판 · 독립 유체 로트.
- 타당성 (p.47): *"The present first-order power, storage, radiator, service-flow, and logistics balances are mutually consistent; however, an integrated spacecraft closure has not been demonstrated."* — 저장 (storage) 수지는 기준 설계의 일식 시간 · 배터리 에너지가 안 적혀 있어 **원고만으로 확인할 수 없다** (§10 ⑤).

---

## 6. 나머지 장 — 구조 요약

- **§I–II (p.4–8)**: ODC = 우주선 별자리 + 수리 가능 생산 설비 + 자동 창고 + 고가용 네트워크 + 궤도 물류 고객. 가용도는 용량 가중 (Eq. 4). 운용 상태 9 개 (nominal · planned-maintenance · degraded · thermal-safe · power-safe · cyber-quarantine · collision-avoidance · survival · retirement) 와 6 단 복구 위계 (장치 → 카트리지 → 노드 · 예비 → 클러스터 부하 차단 → 생존 모드 → 퇴역). 고속 지상 링크를 며칠 잃어도 열제어 · 자료 · 자세 · 비상 명령 수신을 유지해야 한다. 작업 배분 `Table 3`.
- **§III.C–G (p.10–12)**: SEE 율 · TID (AE9/AP9-IRENE 를 써라 · 보편 선량 숫자 없음) · MMOD (ORDEM 3.2 · 방열판 면적이 전력에 비례하므로 분할 · 격리 필수) · 원자 산소 침식 · 열 · 기계 사이클 피로 (Coffin–Manson · Miner) · 커넥터 Weibull · 유연 구조 1 차 모드 ∝ L⁻² · 비동질 위험 수명 모델 · 상관 고장 · 노후가 경쟁 위험 (노드 통째 4 년 교체 12.5 t/(MW·yr) vs 카트리지만 1.25 t/(MW·yr)).
- **§IV (p.13–15)**: 상태 추정 · 잔차 · 관측 가능성 행렬 · 100 kW 노드 10⁴ 채널 → 1 MW 10⁵ 채널 · 35–690 GB/MW-day · 오경보 0.1 /day 이면 검정당 p_FA < 1.16×10⁻¹¹ (6.79 σ) → 계층적 증거 누적 · 소프트웨어 카나리 배포 · 권한 분리.
- **§V (p.15–17)**: 지상 랙 대신 비가압 정비 베이 · 전도 · 액체 냉각 · 블라인드 메이트 · ORU 위계 L1 (1–35 kg) · L2 (50–150 kg) · L3 (100–500 kg) · L4 노드 · 인터페이스 요구 10 개 · 노드 크기 p_n* ∝ (M_loc P_Σ)^{1/2} · 카트리지 5–10 kW · 정비성 질량 3–7.5 kg/kW + 재고 2–2.5 kg/kW (`Table 5`).
- **§VI (p.17–21)**: 로봇 다섯 종 — (a) 카트리지 자동기 · (b) 고정 다관절 팔 · (c) 레일 · 기는 운반 로봇 · (d) 외부 팔 · 방문 정비선 · (e) 자유비행 검사기. 카트리지 교체 10 단계 · 이용률 ρ_R ≲ 0.6–0.7 · Erlang-C · 예외 수 Eq. (51) (`Fig. 2`) · p_exc ≲ 10⁻³ (목표 10⁻⁴) · p_U 별도 배분 · 로봇 4 대 a_R 0.95 · 2-of-4 → A = 0.9995 (공통 모드 q_c 10⁻³ 만으로 0.999 아래 · D5).
- **§VII (p.21–24)**: 위 5.6 + 계획 교체가 비계획보다 크다 (Eq. 61 · Ṁ_ref ≳ Ṁ_rnd — 보편 순서 아님) · 1 MW 에서 카트리지 주 1 회 교체 · 노드 파국 0.01/0.03/0.10 yr⁻¹ → 0.5/1.5/5 t/(MW·yr) · 예비 노드가 중단을 공급망 시간에서 고장관리 시간으로 바꾼다 (180 일 → 9.9×10⁻³ · 1 일 → 5.5×10⁻⁵) · 체크포인트 최적 τ_cp ∼ (2t_cp/R_f)^{1/2}.
- **§VIII (p.24–27)**: 기본 재고 S_i ≈ ΛL + z_q (ΛL)^{1/2} → 카트리지 21 개 (525 kg) · 풀링으로 365 (10 MW) · 320 (100 MW) · 점근 300 kg/MW (`Fig. 3`) · 재고 3 단 (라인 30 일 · 중앙 창고 6–12 개월 · 지상) · 정적 예비 부피 8–17 m³ (작업 공간 포함 20–40 m³) · 물류 `Table 9` · 1 GW 면 하루 14.5–24.7 t · 전기 추진 추진제 34–170 kg/(MW·yr) · 반납 · 재생 · 부품 회수 · 컨테이너 폐기.
- **§IX (p.27–29)**: 성능 지수 ℓ_M · ℓ_R · ℓ_H · χ_R · ρ_S · H · 가용도 예산 `Table 10` (합 5.0×10⁻⁴ = 99.950 % · 그중 "Power and thermal derating 5×10⁻⁵ — segmented loops, N+2 conversion, graceful throttling") · 규모 법칙 (`Fig. 4`) · 민감도 `Table 11` — 주요 수명 변수 = 로봇 예외율 · 노드 파국 위험 · **방열판 온도 능력** · 섀시 재사용 (배터리 변수는 목록에 없다).
- **§X (p.30–32)**: 불확도 3 종 (우연 · 인식 · 체계 모델 오차 — 셋째가 가장 위험) · 0 고장 E 노드-년이면 95 % 상한 ≈ 3/E → 0.01 yr⁻¹ 입증에 ≈ 300 노드-년 · `Table 12` 불확도 예산 · 검증 위계 7 단 · 0 사건 n 회면 상한 ≈ 3/n → 10⁻³ 에 2,995 회 · 10⁻⁴ 에 29,956 회.
- **§XI (p.32–36)**: 지원 체제 A–E (`Table 13` · 상주는 60–130 t · 10–30 t/yr · 80–200 kW 지원 전력) · 사람 노동 (Eq. 98–99) · 경제 문턱 (Eq. 101–108 · `Fig. 5`) · 캠페인 · 긴급 방문 (Eq. 109–110) · 사람 작업 목록 · 거주 질량 (100 t 시설 = 1 MW 에서 100 kg/kW … 1 GW 에서 0.1 kg/kW) · 첫 ODC 는 도킹 · 파지 · 격리 · 작업대만 (상주 거주 없음).
- **§XIII.A–B · E–G (p.38–40)**: 노드 통째 교체 12.5 t/(MW·yr) (Eq. 114) — 수 MW 를 넘으면 기준 한계 초과 · 자유비행 vs 척추 · 테더 (혼성: 50–250 kW 노드 + 수동 물류 척추) · 전용 기계 > 범용 인간형 · 비가압 > 가압 연산실 · `Table 15`.
- **§XIV (p.40–43)**: 시나리오 A 1 MW 경로 개척 (50–75 t · 5.3–9.0 t/yr · 로봇 3–4 · 무인) · B 10 MW (0.5–0.75 kt · 53–90 t/yr · 로봇 5–7) · C 100 MW (5–7.5 kt · 0.53–0.90 kt/yr · 25–35 로봇 · 4–6 인 30–90 일 캠페인) · D 1 GW (50–75 kt · 5.3–9.0 kt/yr · ≈ 250–350 로봇) · 시스루나 (`Table 16` · `Fig. 6`).
- **§XV (p.43–45)**: 성숙도 `Table 17` (1 MW 무인 유지보수 클러스터 2–4 · 교체형 5–10 kW 카트리지 3–5 · 로봇 대 로봇 수리 2–4 · 궤도 재활용 1–3) · 단계 문턱 `Table 18` (냉매 인터페이스 누설 ≲ 10⁻⁸ kg/s per loop · 물류 ≤ 8 t/(MW·yr) · 배터리 문턱은 없다) · 개발 순서 6 단 · 연구 우선순위 9 개 (첫째 = **고온 · 내방사선 연산 · 메모리** — 더 뜨거운 방열판을 허용하려고 · 배터리 항목은 없다).
- **§XVI–XIX (p.45–49)**: 위 5.8 · 위험 `Table 19` · 모델 한계 다섯 · 과학 응용 (센서 옆 처리 · 분산 관측 · 시스루나) · 전략 우선순위 다섯 (인터페이스 표준화 → 저확률 결과 특성화 → 상주 없는 비상 접근 → 초기 작업 선택 → 정량 단계 문턱) · 결론 (배터리 언급 없음).
- **부록 A–E (p.49–55)**: 교대 갱신 가용도 · 예비 포함 독립 노드 (N 11 · K 10 · q 0.01 → 0.9948) · 상관 사건 용량 분포 · 비동질 위험 · 수명 교체 정책 (B5–B6) · 노후 가중 연산 · 기준 부품 계산 (1.14 → 1.3–2.0 t/(MW·yr)) · 정확한 포아송 서비스 수준 · 불확실한 발사 지연 · 수송 지연 있는 풀링 · 수리 가능 예비 파이프라인 · 서비스 주기 시간 분해 (`Table 20`) · 작업 종류별 부하 · 재시도 (p_exc = p₁p₂p₃p₄ 는 조건부 독립일 때만 · 베타 인자 꼴) · 공통 모드 로봇 함대 · 사람 경제 (자본 비용 환산 · 질량 상각 · 식량 1.82 kg/(인·일) → 4 인 1 년 2.66 t · 저확률 사건 가용도 가치).

---

## 7. 우리 DFT 와의 대조 — 비교할 값이 없다 (`../our_dft_baseline.md`)

| 축 | 이 논문 | 우리 | 판정 |
|---|---|---|---|
| A 이온 수송 (σ · Ea) | n/a | comp1 · modelc MLIP-MD (상대차만) | 비교 불가 — 소재 0 |
| B 산화 안정 (ESW · 분해) | n/a | grand-potential 산화 개시 · 셀 창 2.5–4.25 V | 비교 불가 |
| C 기계 (B₀ · C_ij) | n/a | EOS · 탄성 | 비교 불가 |
| D 전자 구조 (띠틈) | n/a | fixed-occ nscf 띠틈 | 비교 불가 |
| 배터리 비에너지 · DoD · EOL | 75–150 Wh/kg (system usable) · 셀 200 Wh/kg · 0.60 · 0.80 (출처 없음) | 우리 DFT 는 셀 · 팩 비에너지를 내지 않는다 | 같은 양이 아니다 |
| 온도 | T_rad 350 K (방열판) · T_j 사슬 · q_env 150 W/m² (열유속) | 우리 MD 600/800/1000 K (계산 온도) | 같은 양이 아니다 — 섞지 않는다 |

⇒ `comparison_vs_ours.md` 에 넣을 것: **없음.** 물성 4 축 값이 하나도 없고, 🔧 방법 원전 자격도 없다 (원자 단위 방법 0).
- 이 논문이 우리 계산과 만나는 자리는 물성값이 아니라 **질량식의 분모** (e_b · ρ_DoD · f_EOL) 다. 이 셋을 정하는 것은 셀 실험 (기획 H1–H3) 이고 DFT 는 직접 들어가지 않는다 (아래 우주 절 (d)).

---

## 8. 검산 (우리 산수) — 후처리 대신 ★

> 원문 값을 원문 식으로 다시 계산. σ = 5.670374×10⁻⁸ W/(m²·K⁴) · μ⊕ = 398,600.44 km³/s² · R⊕ = 6,378.137 km (일반 상수 · 원문에 없음).

| 항목 | 원문 | 우리 산수 | 판정 |
|---|---|---|---|
| E_ecl = 1.25 MW × 35/60 h | 0.729 MWh | 0.72917 MWh | 일치 |
| 75 · 150 Wh/kg | 9.7 · 4.9 t/MW | 9.722 · 4.861 t | 일치 |
| F5: 200 × 0.60 × 0.80 | 7.6 t/MW | 분모 96 Wh/kg → 7.595 t | 일치 (기획 7.595 와 같다) |
| GEO 69 min | 1.44 MWh · 9.6–19.2 t/MW | 1.4375 MWh · 9.583–19.167 t | 일치 |
| 6 년 교체 | 0.8–1.6 t/(MW·yr) | 0.810–1.620 | 일치 |
| 카트리지 승온 | 0.4 K/s · 약 1 분 | 0.400 K/s · 62.5 s | 일치 |
| DC-link | 800 J | 800 J | 일치 |
| q_emit · q_net · A_rad · 방열판 질량 | — · ≈ 500 · ≈ 2.5×10³ m² · ≈ 12.5 t | 650.95 · 500.95 W/m² · 2,495 m² · 12.48 t | 일치 |
| T_rad 탄성도 · q_env 탄성도 | −5.20 · +0.30 | −5.198 · +0.299 | 일치 |
| (400/350)⁴ | ≈ 1.71 | 1.706 | 일치 |
| 5 MW 를 350 K 로 | ≈ 4 배 | 9,981 m² = 4.00 배 | 일치 |
| 원자력 고온 방열 | ≈ 370 m² | 367 m² | 일치 |
| 35 분 = 어떤 일식인가 | (적지 않음) | 원통 그림자 · β = 0 최대: 550 km 35.6 · 600 km 35.5 · 700 km 35.3 분 | 최악 일식과 같다 |
| GEO 69 분 | 69 min | 69.4 분 (춘추분 · 원통 그림자) | 일치 |
| 6 년 사이클 수 | 10⁴–10⁵ (`Table 14`) | 550–700 km: 31,950–32,990 궤도 | 범위 안 |
| 기준 설계 배터리 모집단 | (합 안 적음) | 20 × 35 kg = 0.70 t · 0.12 × 6 = 0.72 t | 서로 맞다 · 일식 배터리의 7–14 % |
| 그 배터리의 전부하 시간 | (안 적음) | 75–150 Wh/kg 이면 52.5–105 kWh → 2.5–5.0 분 | 전부하 일식용이 아니다 |
| 노드 통째 교체 | 12.5 t/(MW·yr) | 10 × 5 t / 4 yr = 12.5 | 일치 |
| 예외 수 (`Fig. 2`) | 4 /MW-yr (p_exc 1 %) | 400 × 0.01 = 4 · 그림 표지점 0.04/0.4/4/40 (p_exc 10⁻⁴) = 400 × P_MW × 10⁻⁴ | 일치 |
| 재고 (`Fig. 3`) | 525 · 365 · 320 · →300 kg/MW | 연속 근사 P_MW = 1: 300 + 25 × 2.33 × √12 = 501.8 · 정수 21 개 = 525 · figure-read ≈ 525/365/320/306 | 일치 |
| 사람 문턱 (`Fig. 5`) | 533 MW (중심) | Eq. 106: 800/(100 × 0.01 + 0.5) = 533 · 그림 figure-read ≈ 715/1,140/2,140 MW (ΔA 0.2 %p) ↔ 식 714/1,143/2,143 | 일치 |

---

## 9. Figure set ★

| Fig | 내용 (실제로 본 것) | 우리 활용 |
|---|---|---|
| 1 | 세 층 상자 그림 — 위 'Fault-isolated compute layer' (p_n = 100 kW 연산 노드들 · 서로 양방향 화살표) · 가운데 'Cluster-shared service and gateway layer' (예비 · 보충 노드 / 로봇 정비 창고 [warehouse, tools, heavy arms] / 게이트웨이 [optical and RF terminals]) · 아래 로봇 화물선 · 선택적 승무원 · 지상. **배터리 · 전원 · 방열판 상자는 없다** — 캡션이 "Compute nodes are independent power, thermal, avionics, and fault-containment domains" 라고 적을 뿐 | 배터리는 노드마다 따로 (중앙 저장 아님) — 우주 사이트 · 덱에서 ODC 구조를 설명할 때 이 층 구분을 인용 · 도구 크롭은 아래 줄만 남아 다시 잘랐다 |
| 2 | 로그–로그 · x = P_MW 10⁰–10³ · y = 연간 외부 복구 예외 수 · 기울기 1 직선 셋 (p_exc 10⁻² 실선 · 10⁻³ 파선 · 10⁻⁴ 점선) · 채운 점은 10⁻⁴ 선에만 (0.04 · 0.4 · 4 · 40) | 배터리 무관 · '확률 × 작업 수' 규모 논리의 예 — 셀 시험 실패율을 함대 규모로 옮길 때 같은 꼴 |
| 3 | 카트리지 예비 재고 (kg/MW) 대 P_MW · 연속 포아송 근사 곡선 (P_MW = 1 에서 `figure-read ≈` 500) · 정수 재고 점 `figure-read ≈` 525/365/320/306 · 점근선 300 (파선) | 배터리 무관 · 풀링 이득은 처음 몇 MW 에서 대부분 · 도구 크롭 윗부분 (550 눈금 · 틀) 잘림 → 다시 자름 |
| 4 | 두 패널 로그–로그: 왼쪽 연간 물류 질량 (t/yr) — 5.3–9.0 t/(MW·yr) 띠 (P_MW = 1 에서 5.3–9 · 10³ 에서 5,300–9,000) · 오른쪽 생산 로봇 등가 — 560–700 h/(MW·yr) 띠 (0.16–0.20 → 160–200) · 범례는 실선 하나만 | 이 띠에 배터리 교체는 0.12 t/(MW·yr) 만 들어 있다 — 일반 일식 LEO 면 +0.7–1.5 t/(MW·yr) (우리 산수 · 그림에 없음) · 윗부분 잘림 → 다시 자름 |
| 5 | 상주 승무원 경제 문턱 (MW) 대 사람 기여 가용도 ΔA (0.2–2.2 %p) · C_H,0 0.5/0.8/1.5 B$/yr 세 곡선 · `figure-read ≈` ΔA 0.2 %p 에서 715/1,140/2,140 MW · 1.0 에서 335/535/1,000 · 2.2 에서 185/295/555 (Eq. 106 과 일치) | 배터리 · 우주 트랙과 연결 없음 · 아래 절반만 남아 다시 자름 |
| 6 | 개발 순서 여섯 상자: 지상 통합 시험 (10³–10⁴ service cycles) → 50–100 kW 선행 노드 (교체형 power/thermal/compute) → 1 MW 경로 개척 (예비 노드 · 순환 교체) ↓ 10 MW (풀 재고 · 정비선) → 100 MW (창고 · 승무원 캠페인) → GW (항구 · 창고 · 재활용 · 승무원) | '측정된 수명 성능으로만 다음 단계' — 기획 G0 → Tier 1–4 게이트와 같은 꼴 · 그림의 지상 시험 '10³–10⁴' ↔ 본문 §XV.C '최소 10⁴' 어긋남 · 도구가 못 뽑아 손으로 자름 |
| Table 3 | 작업 배분 — 배터리 교체 = 원격 조종 다관절 로봇 · 대안 방문 대형 정비선 (heavy servicer) · 단기 승무원 | 배터리 교체 운용의 자리 · 도구가 못 뽑아 손으로 자름 |
| Table 4 | 1 MW 기준 설계점 (궤도 · P · α_OH · 카트리지 · 질량 배분 · 리드타임 · 수명 · A_cap) | 기준 = 고일조 LEO — 일식 배터리 수치를 기준 설계로 읽지 않게 |
| Table 6 | 부품군별 모집단 · 위험률 · MTBF_eq · 사건 수 (배터리 모듈 20 · 0.04 /yr · 25 yr · 0.8 /yr) | 기준 설계 배터리 0.70 t/MW 산수의 한쪽 |
| Table 7 | 작업 시간 · 단위 질량 · 연간 질량 (배터리 2.5–5 h · 35 kg · 28 kg/yr) | 0.70 t/MW 산수의 다른 쪽 · L2 급 50–150 kg 과 어긋남 |
| Table 8 | 계획 교체 주기 · 작업 수 · 질량 흐름 (배터리 6 yr · 3–4 회 · 0.12 t/yr · 9 h) | 일식 궤도 반사실 0.8–1.6 t/(MW·yr) 와 대비 |
| Table 9 | 연간 물류 배분 — 5.28–8.98 → 5.3–9.0 · 명목 6.6 | 배터리 교체 흐름이 물류에서 차지하는 몫 |
| Table 11 | 국소 민감도 — 방열판 면적의 T_rad 탄성도 −5.20 · q_env +0.30 · PV −1 … (배터리 변수 없음) | H6 기전 (허용 온도 → 방열판) 의 식 근거 · 배터리는 민감도 목록 밖 |
| Table 14 | 궤도 체제별 장단점 · 교리 — 일반 일식 LEO = multi-tonne batteries · 10⁴–10⁵ cycles · thermal cycling | 기획 시나리오 B 의 원문 자리 |
| Table 18 | 1 세대 단계 문턱 (노드 위험 · p_exc · p_U · 교체 시간 · 재고 · 로봇 여유 · 냉매 누설 ≲ 10⁻⁸ kg/s · 물류 ≤ 8) | 배터리 문턱은 없다 · 도구 크롭에 위아래 본문 섞임 → 다시 자름 |
| Table 21 | 기준 파라미터 — 배터리 파라미터 없음 | 배터리가 기준 계산 사슬 밖이라는 표시 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

① **배터리 질량식이 '버스 에너지 ÷ 사용 가능 비에너지' 뿐이다.** 방전 · PMAD 효율 (η_b 는 PV 식에만 · 본문은 "delivered from storage" 라고 적어 놓고), 온도 감액, 예비 에너지 · SOC 하한, 중복 스트링이 없다. F.4 는 포장 · 전력전자 · 중복 · 열제어까지 뺀다 ⇒ 실제 탑재 질량은 7.6 t/MW 보다 크다 (얼마인지는 원문이 말하지 않는다).
② **75–150 Wh/kg 의 출처가 없고 F.4 와 엇갈린다.** 본문 4.9–9.7 t/MW 는 'EOL usable system' 75–150 Wh/kg 에서 나오는데 근거 인용이 없다. F.4 의 셀 가정 (200 × 0.60 × 0.80) 은 셀 기준 사용 가능 96 Wh/kg 이고, 시스템 (포장 포함) 이면 더 작아야 한다. 그런데 본문 범위 위쪽은 150 Wh/kg 다 (96 의 1.56 배 · 우리 산수). 같은 원고 안에서 4.9 t 쪽 끝은 F.4 보다 낙관적인 가정을 깔고 있다.
③ **DoD · EOL · 교체 주기가 서로 묶여 있지 않다.** `Table 14` 가 10⁴–10⁵ 사이클을 말하고, 6 년 교체는 550–700 km 에서 약 3.2–3.3 만 사이클이다 (우리 산수). 그 사이클에서 DoD 0.60 · EOL 0.80 이 성립하는지 모델이 없다 — 부록 B.1 은 "Batteries … often require β > 1 wearout models" 라면서 배터리 질량에는 마모 모델을 안 쓴다. 자매 논문 [1] 은 DoD 를 "0.3–0.8, set by cycle-life requirement" 로 둔다 (grep 확인).
④ **일식 중 전부하 유지가 숨은 가정이다.** E_ecl = P_tot·t_ecl 은 1.25 MW 를 일식 내내 유지한다는 뜻이다. 논문은 스스로 클러스터 부하 차단 (§II.B 4 단계) · 'graceful throttling' (`Table 10`) · 체크포인트 (§VII.E) · "managed by orbit, workload …" (§XVI.A) 를 말하면서 일식 중 부하를 줄인 저장 사례는 계산하지 않는다. 논문의 처방은 궤도 선택 하나다.
⑤ **기준 설계의 저장 수지가 안 보인다.** 기준 설계 배터리는 20 × 35 kg ≈ 0.70 t/MW (우리 산수) 인데 그 에너지 · 용도 · 기준 궤도의 일식 시간이 어디에도 없다. 그러면서 §XVI.D 는 "power, storage, radiator … balances are mutually consistent" 라고 적는다 — 저장 수지는 원고만으로 확인할 수 없다.
⑥ **표 · 그림 사이의 작은 어긋남**: 배터리 단위 질량 35 kg (`Table 7`) ↔ L2 ORU 50–150 kg 급 (§V.B) · `Fig. 6` 지상 시험 10³–10⁴ 사이클 ↔ §XV.C '최소 10⁴' · Eq. (8) 은 f_EOL,bat, Eq. (F5) 는 f_EOL 이고 e_b 정의 (specific energy ↔ cell specific energy) 도 다르다.
⑦ **배터리 온도 · 화학계 · 열부하가 통째로 없다.** 셀 온도창 · 히터 · 생존 전력 · 배터리 폐열 · 저온 노출 언급 0 (원격 측정 목록의 '배터리 온도' 한 단어가 전부 · p.13). 열 이야기는 전부 연산 쪽 (방열판 · 접합 · 카트리지) 이다.
⑧ **성격 · 등급**: 단독 저자 · physics.gen-ph · 심사 전 · 수치 모의 0 · 모든 값이 "design allocations, not flight statistics" (p.7) 이고 저자도 모델 한계 다섯과 미폐합 목록을 스스로 적었다 (p.47). 결함이 아니라 정직한 자기 제한이지만, 인용할 때 '계획 배분' 이라는 성격이 같이 가야 한다.
⑨ **그림과 본문은 맞았다** — `Fig. 2`–`Fig. 5` 의 표지점 · 곡선은 본문 식과 숫자로 일치한다 (§8 표). 어긋남은 `Fig. 6` 의 사이클 범위 하나.

---

## 우주 임무 관점

> 기획 원문: `kb/projects/space_battery/v3_1_final/knowledge/` (00 §3 · 02 §1–2 · 03 §3 · 05 V08) — **고치지 않는다.** 아래 판정은 원문 (이 PDF) 을 직접 본 것만이고, 기획 수치는 '기획 수치' 로 표시한다. 등록부의 상태 (`VERIFIED` 등) 는 기획이 매긴 것이지 우리 판정이 아니다.
> 머리 주석 값은 읽기 목록 그대로: 시나리오 B · 가설 H6 · 주장 V08 (이견은 (c) 끝).

### (a) 어디에 걸리나

| 축 | 걸리는 곳 | 근거 |
|---|---|---|
| 시나리오 **B** (주기 일식 LEO DC · 30–36 분 식 — 02 §1) | 논문의 'ordinary eclipsing LEO' — 35 분 · multi-tonne batteries · 10⁴–10⁵ cycles · thermal cycling · "generally inferior for a continuous IT load" | p.9 · p.37 · `Table 14` |
| 시나리오 A (지속 일조 dawn–dusk SSO) — 목록 밖 | 논문의 기준 설계 (고일조 LEO · "possible eclipse suppression") · 기준 배터리 ≈ 0.70 t/MW (우리 산수) | `Table 4` · `Table 6`–`8` · `Table 14` · p.37 |
| 시나리오 C (장기 정지 · safe mode) | 운용 상태에 thermal-safe · power-safe · survival 이 있으나 **배터리 · 열 수치 0** | p.7 |
| 시나리오 D · E | GEO · 시스루나 · 심우주는 궤도 지리 정성만 · 달 표면 없음 | `Table 14` |
| 가설 **H6** (넓은 온도 허용범위 → 열관리 질량 순절감 — 00 §3) | **기전 식은 있다**: 방열판 면적 Eq. (9) · 온도 탄성도 Eq. (10) (`Table 11` −5.20) — 허용 온도를 올리면 면적이 T⁻⁴ 보다 가파르게 준다. **배터리 쪽은 없다**: 배터리 폐열 · 셀 온도창 · 히터 · 가압 구조 질량 0. 방열판 온도 상한은 반도체 접합 사슬 Eq. (11) 이 정한다 | p.9 · p.29 · p.55 |
| H1–H5 | 직접 근거 없음 (셀 · 소재 0) · H2 와 닿는 정성: 일식 궤도 = 10⁴–10⁵ 사이클 + 열 사이클 | `Table 14` |
| 계산 게이트 K0–K5 (03 §3) | K0 (DFT) · K1–K2 (MLIP) · K5 (PKA) 무관 · K3 (DEM/FEM) 에 닿는 꼴: 열 사이클 피로 Coffin–Manson + Miner (Eq. 18–19 — 원문은 땜납 · 접속용) | p.10 |

### (b) 기획 주장 등록부 V08 (`05_CLAIM_REGISTER.csv`) — 기획이 이 논문으로 주장한 것

| 칸 | 기획이 적은 것 |
|---|---|
| existing_claim | arXiv:2608.27499: 1.25 MW 총부하 35 분 식 (0.729 MWh) → 4.9–9.7 t/MW 및 7.6 t/MW (6.46 t 는 미존재) |
| what_source_supports | 4.9–9.7 t/MW · 7.6 t/MW · 0.8–1.6 t/(MW·yr) 6 년 교체 · 0.4 K/s 냉각 상실 상승 · 6.46 = 0 건 · Python 검산 일치 (7.595 t/MW) |
| validity · contradictory | '식 구간 100 % 풀파워 유지' 가정 모델값 · 스로틀링/체크포인팅 시 0.4 t/MW 수준으로 급감 가능 (Phase C 검산) |
| revision · status | 특정 시나리오 모델값으로 VERIFIED · 보편 ODC 필수 질량으로 일반화 금지 (기획 상태 `VERIFIED`) |
| 기획 02 §2.1 의 같은 줄 | "Turyshev 검산 일치: P_tot = 1.25 MW, 35 분 (0.7292 MWh) → 75–150 Wh/kg EOL 시 4.86–9.72 t/MW; 200 Wh/kg · 60 % DoD · 80 % EOL 시 7.60 t/MW (패키징 제외). Starlink급 230 Wh/kg · 35 % DoD · 80 % EOL · 92 % η 시 1 MW 풀파워 = 9.85 t/MW, 50 kW 안전모드 = 0.40 t." (뒤 문장 = 기획 수치) |
| 기획 02 §1 시나리오 B 칸 | "1 MW 풀파워 시 배터리 4.9–9.85 t/MW" (기획 수치) |

### (c) 원문 대조 판정

| 하위 주장 | 판정 | 근거 (쪽 · 식 · 표) |
|---|---|---|
| 0.729 MWh (1.25 MW × 35 min) | **지지** | p.9 본문 · p.37 ('≈ 0.73') · 우리 산수 0.72917 |
| 4.9–9.7 t/MW | **지지** — 단 'EOL usable *system* 75–150 Wh/kg · before redundancy' (비에너지 출처 미기재) | p.9 · p.37 · Eq. (8) · 우리 산수 4.861–9.722 |
| 7.6 t/MW | **지지** — 단 셀 200 Wh/kg 기준 · 포장 · 전력전자 · 중복 · 열제어 **모두** 제외 (기획은 '패키징 제외' 만 적음) | Eq. (F5) p.56 · 우리 산수 7.595 |
| 6.46 t 미존재 | **지지** (원문에 없음) — PDF 텍스트 검색 '6.46' · '6,46' · '6.4x' 0 건 (pdftotext 전문 + PyMuPDF 검색) · 2 차 보도 원문은 우리가 못 봤다 | 전 58 쪽 |
| 0.8–1.6 t/(MW·yr) 6 년 교체 | **지지** — 단 일반 일식 LEO 반사실 값 · 논문 기준 물류 (`Table 9`) 에는 배터리 교체 0.12 t/(MW·yr) 만 | p.37 · `Table 8` |
| 0.4 K/s 냉각 상실 | **지지 — 단 배터리 값이 아니다** (5 kW 연산 카트리지 · 25 kg · 500 J/(kg·K)) | Eq. (13) p.9 · Eq. (F3) p.55 |
| '식 구간 100 % 풀파워 유지 가정' (validity) | **지지** — E_ecl = P_tot·t_ecl 이 그 가정이다 · 35 분은 550–700 km β = 0 최대 일식 (우리 산수) | p.37 · Eq. (8) |
| 스로틀링 시 0.4 t/MW (contradictory) | **원문에 없음** — 논문은 일식 중 부하 줄이기 사례를 계산하지 않는다 · 논문의 처방은 궤도 선택 | p.9 · p.37 · p.46 · p.56 |
| 일반화 금지 (revision) | **지지 (원문이 더 강하다)** — 논문은 35 분 일식 배터리를 자기 기준 설계로 쓰지 않는다 · 기준 배터리 모집단 ≈ 0.70 t/MW (우리 산수) | `Table 4` · `Table 6`–`8` · `Table 14` |
| 기획 02 §2.1 '검산 일치' 첫 문장 (Turyshev 수치) | **지지** — 숫자 · 산수가 맞다. 기획 식 (η_dis · f_T · E_reserve 포함) 은 η_dis = f_T = 1 · E_reserve = 0 · e_pack = e_b 로 놓을 때 원문 식과 같아진다 | Eq. (8) · (F5) |
| 기획 02 §2.1 둘째 문장 (Starlink급 9.85 t/MW · 50 kW 0.40 t) | **원문에 없음** (기획 계산) · 그리고 **전력 기준이 섞였다**: 9.85 t 는 버스 부하 1.0 MW 로 내면 나오는 값 (우리 산수 9.846) — 원문 기준 (IT 1 MW = 버스 1.25 MW) 으로 같은 가정이면 12.3 t/MW · 0.40 t 는 밝힌 가정 넷 + 35 분이면 0.49 t 로 재현이 안 된다 (EOL 0.80 을 빼면 0.39 t — 그렇게 계산한 것으로 추정 · 기획 Phase C 스크립트는 못 봤다) | 기획 02 §2.1 · 우리 산수 |
| 기획 02 §1 시나리오 B '4.9–9.85 t/MW' | **부분 지지** — 4.9 는 원문 (버스 1.25 MW · 150 Wh/kg system) · 9.85 는 기획 계산 (1.0 MW · Starlink급) — 기준이 다른 두 끝을 한 범위로 묶었다 · 원문 범위의 위 끝은 9.7 | p.9 · 기획 02 |

**V08 종합 판정: 지지** — 기획 existing_claim 의 원문 수치와 산수는 원문과 일치한다 (p.9 · p.37 · Eq. F5 p.56). **단 기획 02 §2.1 의 '검산 일치' 줄 전체로는 부분 지지** — 같은 줄의 Starlink급 확장 (9.85 t/MW · 0.40 t) 은 원문 밖이고 전력 기준 (1.0 vs 1.25 MW) 이 섞였다.

읽기 목록 `our_check` 에 옮길 한 줄 (메인 세션 몫):
> "원문 대조 2026-11-29 (digest turyshev2026b_orbital_ai_dc_eclipse_battery): **지지** — 0.729 MWh · 4.9–9.7 t/MW (EOL usable system 75–150 Wh/kg · 중복 전 · p.9 · p.37) · 7.6 t/MW (셀 200 Wh/kg · 0.60 · 0.80 · 포장 · 전력전자 · 중복 · 열제어 제외 · Eq. F5 p.56) · '6.46' 0 건 · 우리 산수로 재현. 단 일식 배터리는 논문의 기준 설계가 아니고 (기준 = 고일조 LEO · 배터리 모듈 20 × 35 kg ≈ 0.70 t/MW · Table 6–8 · 우리 산수) · 0.4 K/s 는 연산 카트리지 값 · 스로틀링 0.4 t/MW 는 원문에 없음 · 기획 02 §2.1 의 9.85 t/MW 는 버스 1.0 MW 기준 (원문 기준이면 12.3 t/MW) · 0.40 t 는 밝힌 가정으로 재현 안 됨 (0.49 t)."

⚑ **이견** (주석은 목록 값 그대로 둔다):
- **시나리오 A 도 걸 만하다** — 이 논문의 기준 설계와 결론이 dawn–dusk 고일조 쪽이다.
- **V21** (ASSB 고온 구동 → GPU 방열판 경량화 · 목록 밖) 참고 판정: **원문에 없음 · 지지 근거 아님** — 원문은 방열판 온도를 반도체 접합 온도 사슬 (Eq. 11) 로 묶고 배터리 온도를 다루지 않는다. 기획 02 §2.2 의 "배터리 노드 ≠ GPU 노드" 와 같은 방향.
- **V30** (상업 ODC 배터리 사양 · 목록 밖): 이 논문도 배터리 화학계 · 운전 온도 · kWh 를 적지 않는다 (원문에 없음).

### (d) 온도 구분 · 우리 계산으로 이을 수 있는 것

- **온도 셋을 섞지 않는다** (기획 원칙 2). 이 논문의 T_rad 350 K (400 K 대안) 는 **방열판 작동 온도** · T_j 는 반도체 접합 온도 · q_env 150 W/m² 는 흡수 환경 **열유속** (온도 아님) 이다. **셀 온도도 외부 환경 온도도 아니다.** 배터리 셀 온도는 원격 측정 목록의 단어 하나뿐이다 (p.13).
- 기획 H6 방열판 모델과 겹치는 식: 기획 02 §2.2 모델 2 (A = Q/(εσT⁴ − q_env)) 는 이 논문 Eq. (9) 에서 η_view = 1 로 둔 꼴이다. 같은 50 kW (기획 가정) · 20 → 60 °C 에 이 논문 부록 F.1 의 ε 0.90 · η_view 0.85 · q_env 150 W/m² 를 넣으면 293.5 → 130.1 m² · 감소 163.4 m² (55.7 %) — 기획 수치 53.2–96.3 m² 보다 크다 (우리 산수 · 293 K 에서 탄성도 −7.5). 면적 절감이 η_view · q_env 에 민감하다는 뜻이고, 이 숫자들은 모두 기획 가정 위의 산수다 (논문은 배터리 폐열을 다루지 않는다). 또 배터리 폐열은 일식 · 재충전 때만 나는 간헐 열이라 정상 상태 산식은 과대 산정 쪽이다 (우리 판단).
- 우리 계산으로 이을 수 있는 것: 질량식 분모 e_b · ρ_DoD · f_EOL 중 우리 몫은 **f_EOL 과 허용 DoD 를 깎는 열 · 기계 열화 원인** 쪽이다 — K3 (DEM/FEM) 로 반복 열 사이클의 접촉 손실을 사이클당 손상 (Miner 꼴 · 이 논문 Eq. 19 의 형식) 으로 내면, 일식 궤도 10⁴–10⁵ 사이클에 대한 f_EOL 감소를 기획 실험 (Tier 2 B2 10–30 회) 과 이을 수 있다. K0 (DFT) 는 e_b 도 DoD 도 직접 정하지 않는다 — 이 논문에 대해 K0 가 할 일은 없다.

---

## 11. 적용 인사이트 ★

① **"per MW" 와 버스 부하를 항상 같이 적는다.** 이 논문의 1 MW = IT 1 MW · 버스 1.25 MW. 기획 문서에서 1.0 MW 기준 수치 (9.85 t) 와 1.25 MW 기준 수치 (4.9–9.7 · 7.6 t) 가 한 범위로 묶였다 — 우주 트랙 슬라이드 · 사이트에서 배터리 질량을 인용할 때 '버스 부하 · 일식 시간 · 비에너지 기준 (셀 / 시스템 · usable EOL)' 넷을 한 줄에 붙인다.
② **35 분 전부하 일식 배터리는 '설계 최악값' 이다.** 원문도 그것을 피하려고 고일조 궤도를 고른다. 시나리오 B 를 설명하면서 "일식 배터리 4.9–9.7 t/MW" 를 ODC 일반의 숫자로 쓰면 원문의 논지와 반대가 된다. 원문 기준 설계의 배터리는 ≈ 0.70 t/MW (우리 산수) 다.
③ **이 논문은 배터리 온도를 말하지 않는다** — H6 의 배터리 쪽 근거로는 못 쓴다. 쓸 수 있는 것은 방열판 면적식 · 온도 탄성도 (Eq. 9–10 · `Table 11`) 와 'T_rad 상한 = 접합 온도 사슬' (Eq. 11) 이다. 배터리 온도창이 방열판을 줄이는 경로는 배터리 자신의 폐열 방열판뿐이라는 기획 02 §2.2 의 선 긋기와 같다.
④ 배터리 원격 측정 목록 (온도 · 임피던스 · 셀 편차 · 쿨롱 효율 · 사용 가능 용량) 과 '조용한 창의 저진폭 시스템 식별' (p.30) 은 우리 DOE 의 EIS · 잔존 용량 지표를 궤도 운용 언어로 옮길 때 그대로 쓸 수 있다.

---

## 12. 인용 가능 문장 (영문 초안 · 출처 *arXiv*:2608.27499 (2026))

- "For a 1 MW (IT) orbital data center with a 1.25 MW regulated bus, a 35 min LEO eclipse requires about 0.73 MWh from storage, i.e., roughly 4.9–9.7 t of batteries per MW at 75–150 Wh/kg end-of-life usable system specific energy, before redundancy."
- "At the cell level (200 Wh/kg, 60% depth of discharge, 80% end-of-life capacity), the same eclipse requires about 7.6 t per MW, excluding packaging, power electronics, redundancy, and thermal control."
- "The same analysis selects a high-sunlight dawn–dusk orbit precisely to remove this multi-tonne, cycle-limited battery population (10⁴–10⁵ cycles) from the maintenance flow."
- "Radiator area falls faster than T⁻⁴ when absorbed environmental flux is non-negligible (logarithmic sensitivity −5.2 at 350 K), but the allowable radiator temperature is set by the semiconductor junction-temperature chain."
- ⛔ 쓰지 말 것: "ODC 는 MW 당 5–10 t 의 배터리가 필요하다" (원문 기준 설계가 아님) · "배터리 냉각 상실 0.4 K/s" (카트리지 값) · "스로틀링하면 0.4 t/MW" (원문에 없음) · 기획 bib 제목.

---

## 13. 주의 / 한계 (인용 규율)

- 문헌 소환값이다 — 우리 db 절대값과 섞지 않는다. 기획 수치 (9.85 t · 0.40 t · 53.2–96.3 m² · 50 kW) · 논문 값 · 우리 산수를 한 칸에 섞지 않는다.
- 심사 전 preprint · 단독 저자 · 계획 배분 (비행 통계 아님).
- 인용할 때는 원문 제목 "Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers" 를 쓴다.
- 배터리 수치는 버스 1.25 MW · 35 분 β = 0 최악 일식 · 전부하 유지 · 방전 효율 없음 · 출처 없는 비에너지 위의 값이다.
- 그림 6 장은 다 봤고 표 21 장은 이미지로 안 봤다 (값은 PDF 텍스트).

---

## 14. 용어 미니 사전

- **ODC** — orbital data center (궤도 데이터센터).
- **IT power (P_IT · P_Σ)** — 연산 · 저장 · 네트워크에 전달되는 전력 · 'per MW' 의 분모.
- **α_OH (platform overhead)** — 버스 총부하 / IT 전력 (1.25).
- **regulated bus** — 조절된 전력 버스 · E_ecl 은 여기서 잰다.
- **DoD (depth of discharge)** — 한 번 방전에서 쓰는 용량 비율. 클수록 질량은 줄지만 사이클 수명이 준다.
- **f_EOL** — 수명말 잔존 사용 가능 용량 비율.
- **EOL usable system specific energy** — 수명말 · DoD 를 반영한 팩 (시스템) 기준 비에너지. 이 논문의 75–150 Wh/kg.
- **β angle** — 궤도면과 태양 방향 사이 각. β = 0 에서 일식이 가장 길고, 고β (dawn–dusk SSO) 에서는 일식이 없거나 짧다.
- **dawn–dusk SSO** — 명암 경계선을 따라 도는 태양 동기 궤도 · 거의 상시 일조.
- **view factor η_view** — 방열판이 깊은 우주를 '보는' 비율.
- **q_env** — 방열판이 흡수하는 환경 열유속 (지구 적외선 · 알베도 · 태양).
- **logarithmic sensitivity (elasticity)** — ∂ln Y/∂ln x. −5.2 면 T_rad 가 1 % 오를 때 면적이 5.2 % 준다.
- **T_j chain** — 접합 온도 = 방열판 + 패키지 + 계면 + 루프 + 판 온도 강하 (Eq. 11).
- **ORU (orbital replacement unit)** — 궤도 교체 단위 · L1 카트리지 ~ L4 노드.
- **PMAD** — power management and distribution.
- **p_exc · p_U** — 내부 복구 뒤에도 외부 복구가 필요한 확률 · 모든 방어 뒤에도 끝내 해결 안 된 확률.
- **A_cap** — 용량 가중 가용도 (끊긴 kW × 시간에 비례).
- **Coffin–Manson · Miner** — 소성 변형 진폭과 피로 수명의 관계 · 손상 선형 누적 (D ≳ 1 에서 파손).
- **base stock** — 리드타임 동안 수요 + 안전 재고 (z_q √(ΛL)).
- **MMOD · ORDEM** — 미소 운석 · 궤도 잔해 · NASA 잔해 공학 모델.
