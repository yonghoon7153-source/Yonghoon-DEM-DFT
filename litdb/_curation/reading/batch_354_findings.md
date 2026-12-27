# 배치 354 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-270)

카드 = `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` (원문 = 출판본 PDF 14 쪽 · Fig. 1–12 · Table 1 · 식 1–23 · 보충 자료 · 부록 · 영상을 부르지 않음 · 그림 크롭 56 = 그림 12 + 표 1 + 식 23 + 근거 문단 20 · 판독 원자료 433 행).
서지 (k · l 인용용) = Martin C. L., *Unloading of powder compacts and their resulting tensile strength*, Acta Materialia 51, 4589–4602 (2003), DOI 10.1016/S1359-6454(03)00296-9.
⚠ 재료 = **이름 없는 금속 꼴의 단일 크기 구** (E 120–1200 GPa · 항복 300–400 MPa) · 황화물 · 활물질 없음 · 3D DEM.  본문에 인쇄된 결과 숫자는 몇 개뿐이라 (2 % → 4 % · 약 6 · 1.5–2 배) 나머지는 그림 판독이다.  쪽 = 인쇄 쪽 (4589 = PDF 1 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 아니다).  완전 소성 구의 상대밀도 ↔ P/Σ 곡선은 카드 §4-B 에 있다.

## b — 탈압 되돌아옴
- [b] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | 등방으로 누른 뒤 거시 압력 0 까지 빼면 부피 되돌아옴 ln(D0/D) = 1.6 · 2.1 · 2.5 · 2.9 · 3.2 · 3.5 % (누른 채 D0 0.70 · 0.75 · 0.80 · 0.85 · 0.90 · 0.95) · 기공 29.9 → 31.0 … 5.0 → 8.3 % (그림의 꼭대기부터) | Fig. 4 · Fig. 5 × 식 19 (카드 §4-B) | [판독 ±0.05 %p] | E 120 GPa · Σ 400 MPa (p0/E\* 0.018) 의 값 · 본문은 정수로 *"from 2% at D0 = 0.70, to 4% at D0 = 0.95"* (p.4596) · 실험 대조 없음
- [b] 같은 카드 | 부착이 없으면 되돌아옴 = (3p0/E\*)(D0/Di)^{1/3}√(2c²[1 − (Di/D0)^{1/3}]) — p0/E\* 에 비례하고 누른 밀도와 함께 는다 · 부착이 있으면 √(1 − (a/a0)²) 배 | 식 19 · 21 · p.4594–4595 (카드 §5-4) | [본문] | 완전 소성 · 단일 크기 · 재배열 없음 · DEM 보다 0.7–2.4 % 크다 (Fig. 5 · [판독])
- [b] 같은 카드 | 접촉 손실 (잃은 접촉 수 ÷ 누른 채) 48–63 % (χ̄ ≈10⁻⁵) · 30–44 % (≈10⁻³) · 16–29 % (≈10⁻²) · 8–18 % (≈5·10⁻²) · 남은 접촉의 반지름 a/a0 0.09–0.14 → 0.66–0.79 | Fig. 6 · 7 (카드 §4-C) | [판독 · 카드 산술] | 부착 매개변수 χ̄ 와 누른 밀도가 크기를 정한다 (작은 입자 · 센 부착일수록 덜 잃음)
- [b] 같은 카드 | 닫힌 다이 뒤 축 ÷ 옆 되돌아옴 = 축을 먼저 빼면 7.0 → 2.4 · 세 방향을 함께 빼면 2.9 → 2.2 (D0 0.70 → 0.95) · 부피는 등방과 거의 같다 | Fig. 10 · p.4599 (카드 §4-F) | [판독] · 부피는 [본문] | 벽 마찰 · 다이 강성 없음
- [b] 같은 카드 | 되돌아옴은 낮은 압력에 몰려 있다: 봉우리 압력의 10 % 까지 뺐을 때 아직 22–24 %, 5 % 에서 14–16 % 가 남는다 | Fig. 4 (카드 §4-B) | [판독] | 부착이 약한 한 재료 (w 0.5 J/m²)

## c — 항복 · 경도 · 크리프
- [c] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | 넣은 값: 항복 Σ 300–400 MPa · 경화 없음 · 접촉 압력 p0 = 3Σ (균일).  상대밀도 0.90 에 해당하는 눌림에서는 p0 ≈2.4Σ 로 준다고 인용한다 | Table 1 · p.4591 · p.4602 (카드 §3-1) | [본문] | 2.4 는 Mesarovic & Fleck 1999 의 마찰 없는 압입 계산
- [c] 같은 카드 | 이 DEM 의 누르기 곡선을 Heckel 꼴로 바꾸면 P_y = 1.45 → 0.80 Σ (D 0.70 → 0.90) 로 3Σ 가 아니고 직선도 아니다 | Fig. 4 (카드 §4-B) | [카드 산술] | 원문은 Heckel 을 쓰지 않는다
- 크리프 · 시간 의존: 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | 하중 몫은 재지 않았다.  단단한 입자를 고체의 40 % 섞으면 (압분체 부피의 30 % 를 넘을 때) 되돌아옴이 최대 1.19 배로 커지고, 10–20 % 에서는 0.92–0.98 배로 준다.  강도는 10 % 만 섞어도 0.55–0.76 배, 40 % 에서 0.35–0.006 배 | Fig. 11 · 12 · p.4600–4601 (카드 §4-G) | [판독] · 0.30 은 [본문] | 영률 10 배 · 단단–단단 부착 0 이라는 가정 · 커지는 구간이 저자가 조심하라는 밀도와 겹친다
- [d] 같은 카드 | 접촉 종류별 되돌아온 눌림: 무름–단단은 무름–무름의 약 절반 · 단단–단단은 2–4 배 · 빼는 동안 오히려 더 눌리는 무름–단단 접촉 < 5 % | p.4600–4601 (카드 §3-1 · §6-6) | [본문] | 평균값 · 재료 값에 달렸다고 저자가 적음

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | 접촉끼리 독립이라는 가정은 상대밀도 0.85–0.90 부터 흔들리고 섞은 계는 더 낮은 밀도부터다.  대안은 내지 않고 0.95 까지의 결과를 조심해서 보라고 적는다 | p.4601–4602 (카드 §11) | [본문] | 근거는 Sweeney & Martin 2003 (카드 없음)
- [e] 같은 카드 | 누르는 접촉은 Hertz 와 완전 소성 두 단계만 두고 탄소성 중간 구간과 큰 변형 구간을 뺐다 · 맞춘 값 0 (부착 일 w 는 가정) | p.4591 (카드 §5-2) | [본문] | 완전 소성에 못 미치는 재료에는 맞지 않는다

## f — MPM 접촉 · 해상도
이 배치에 없음.  다만 탈압 시험에 쓸 접촉 하나의 해석해와 확인 값 표가 있다 (카드 §4-H).

## g — 2D → 3D
말 없음.  앞선 유한요소 연구가 2D 규칙 배열에 그쳤다고만 적었다 (p.4590 · 카드 §11).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | 주기 경계라 벽의 몫이 없다: 벽 마찰을 빠뜨렸고, 벽 가까운 입자층은 하중 이력이 달라 되돌아옴과 남은 응력이 다를 수 있다 | p.4601 (카드 §11 · §15) | [본문] | —
- [j] 같은 카드 | 접촉식이 법선 방향 분리에서 나왔다 → 등방 인장만 셈했고, 전단이 큰 하중에 쓸 수 있는지는 *"it remains to be seen"* | p.4602 (카드 §6-7) | [본문] | 일축 인장 · 압축 강도가 없는 까닭
- [j] 같은 카드 | 낮은 χ̄ 에서는 입자 재배열 때문에 식 20 · 21 이 DEM 에서 벗어난다 (접촉 반지름은 DEM 의 0.4–0.5 배로 작게 나옴) | p.4596–4597 · Fig. 7 (카드 §14-6) | 말은 [본문] · 크기는 [판독] | 되돌아옴에는 거의 영향이 없다

## k — DEM 의 한계 (서지: Martin, Acta Mater. 51, 4589–4602 (2003))
- [k] martin2003_unloading_powder_compacts_springback_tensile_strength_dem (Martin 2003, Acta Mater. 51, 4589) | *"Another restriction to the present work is the limited domain of relative density for which the assumption of non-interaction between contacts is valid. Contact impingement may become significant at relative densities as low as 0.85–0.90, and even at lower densities for composite systems as demonstrated recently [28]."* | p.4601–4602 (카드 §11) | [본문] | [28] = Sweeney & Martin 2003, Acta Mater. 51, 3635
- [k] 같은 카드 | *"For sake of completeness, we have shown results up to a relative density of 0.95. However, it should be clear that the present simulations should be taken with some care for relative densities larger than 0.85–0.90."* | p.4602 (카드 §11) | [본문] | 단일 크기 구 · 완전 소성 접촉의 말이다

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] martin2003_unloading_powder_compacts_springback_tensile_strength_dem (Martin 2003, Acta Mater. 51, 4589) | 까닭 = 자기 상사 해가 큰 눌림에서 깨진다: *"the similarity solution that is used for deriving the contact pressure (p0 = 3Σ_pq) and the contact stiffness might not hold for large indentation values that are expected at large relative densities"* · 0.90 에서 p0 ≈2.4Σ | p.4602 (카드 §11) | [본문] | 마찰이 있으면 벗어나는 것이 늦춰진다고 덧붙인다
- [l] 같은 카드 | 우회 = 탄소성 중간 구간과 큰 변형 구간을 빼고, 빼는 동안의 소성은 χ̄ < 0.1 로 막고, 경화를 넣지 않는다.  맞춘 값 0 · 구 4000 개 (400 개로도 평균값이 거의 같다고 적음) | p.4591 · p.4593 · p.4595–4596 (카드 §5) | [본문] | 계산 시간 없음 · 되돌아옴의 크기를 실험으로 확인하지 않았다

## m — 받아들일 통찰
- [m] martin2003_unloading_powder_compacts_springback_tensile_strength_dem | **되돌아옴을 정하는 것이 재료인지 설정값인지 먼저 가른다.**  이 논문에서는 p0/E\* 가 정한다 (영률을 2 배로 하면 반).  고정 이력 비를 쓰는 접촉은 영률을 바꿔도 회복이 그대로다 → 누른 밀도를 고정하고 영률만 바꾸는 한 쌍을 결과 전에 등록한다 (0.5–1 배 사이는 탄소성 중간 구간에서도 나오므로 판정하지 않는다).  우리 쪽 = 단계 6 · 후보 D0 · 조건 R4 | 식 19 (카드 §10-3 · §4-I) | [본문] · 쓰임은 [카드 해석] | 우리 무른 영률에서는 식 19 의 크기를 쓰지 않는다 (완전 소성 전제가 깨짐)
- [m] 같은 카드 | **눌렀다 떼기 시험의 정답 세 개**: 빼기 처음 기울기 2E\*a0 · 다 뺐을 때 되돌아온 깊이 2p0a0/E\* · 떼는 힘 1.5πw(E\*a0/p0), 그리고 중간 점 표.  떼는 힘은 완전 소성 범위에서만 E\* 에 비례하고, 영률을 더 낮추면 탄성 접촉의 값 (영률과 무관) 에서 멈춘다.  우리 쪽 = U3 · 후보 A′ · 후보 C′ | 식 10–13 (카드 §4-H) | [본문] · 닫힌 꼴은 [카드 산술] | 완전 소성 (E/σ_y ≳50(1 − ν²)/(a/R) · a/R 0.5 면 ≈90, 0.3 이면 ≈150) · χ < 0.1 에서만 정답 · 이 깊이에서는 접촉 압력이 3Σ 아래로 줄 수 있어 p0 · a0 에 잰 값을 넣는다 (카드 §10-3)
- [m] 같은 카드 | **접촉 손실을 개수와 반지름으로 나눠 센다.**  기준 재료는 접촉 수를 35–48 % 잃는 동안 남은 접촉의 반지름도 0.16–0.22 배가 된다.  떨어지는 차례는 작은 접촉부터다.  우리 쪽 = 단계 7 (접촉 저항 ∝ 1/a · 접촉망 Z) | Fig. 6 · 7 · p.4597 (카드 §4-C · §12) | [판독] · 쓰임은 [카드 해석] | 크기는 부착과 재료에 달렸다
- [m] 같은 카드 | **두께만 잰 되돌아옴은 부피의 절반 남짓이다.**  다이로 누른 뒤 세 방향을 풀면 축의 몫이 52–59 % 다 (D0 0.85–0.95).  우리 쪽 = 흐름 밖: 펠릿 두께로 기공을 셈하는 실험과의 대조 (지름도 함께 잰다) | Fig. 10 (카드 §4-F · §12) | [카드 산술] | 벽 마찰 없는 계산

## n — 논문 에이전트 후보
- [n] Mesarovic SDj, Johnson KL. J Mech Phys Solids 2000;48:2009. (원문 목록 그대로 · 제목 없음) | e · m — 빼는 접촉식의 원전.  특이 모델이 맞는 범위 (χ 0.0085 · 0.1 · 2) 와 철의 부착 일 0.5–1 J/m² 의 근거를 확인할 자리 (카드 §5-3 · §17) | papers/ 파일 없음 · "48:2009" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Sweeney SM, Martin CL. Acta Mater 2003;51:3635. (원문 목록 그대로 · 제목 없음) | e · k — 접촉끼리 부딪히는 밀도 0.85–0.90 과 섞은 계의 더 낮은 밀도를 보인 자료 (카드 §11 · §17) | papers/ 파일 없음 · "Sweeney" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Kuroki H. Key Engineering Materials 1989;29–31:365. (원문 목록 그대로 · 제목 없음) | b — 철 분말의 축 ÷ 옆 되돌아옴 "약 6" 을 잰 밀도와 방법 (카드 §14-11 · §17) | papers/ 파일 없음 · "Kuroki" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Pavier E, Dorémus P. Tensile and shear devices for characterising the mechanical behaviour of an iron powder. In: Int Workshop on Modelling of Metal Powder Forming Processes. Grenoble; 1997, p. 345–9. (원문 목록 그대로) | b — 뺀 뒤 철 분말 단순 인장 강도의 원자료 (상대밀도 0.73–0.92 의 상태 · 당긴 방향) (카드 §4-E · §17) | papers/ 파일 없음 · "Pavier" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Wu W, Jiang G, Wagoner RH, Daehn GS. Acta mater 2000;48:4323. (원문 목록 그대로 · 제목 없음) | d · b — 섞은 분말의 누르기와 빼기를 유한요소로 푼 앞선 연구 (2D 규칙 배열) (카드 §6-1 · §17) | papers/ 파일 없음 · "48:4323" grep 0 건 (이 카드 빼고) → 카드 없음
- (이미 후보에 있음) Storåkers, Fleck & McMeeking 1999 (받을 목록 40 번) · Martin 2004, J. Mech. Phys. Solids 52, 1691 (31 번) · Martin, Bouvard & Shima 2003 (wishlist) → 다시 올리지 않는다.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 13 항목: 결론이 바뀜 3 (되돌아옴 크기의 실험 대조 없음 · 강도의 밀도 폭이 실험과 다름 · 식 19 를 시험한 p0/E\* 는 0.018 까지) · 값을 옮길 때 조심 10 · 오타 묶음.
- 다른 카드에서 갱신될 곳: `audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` 카드 §17 의 "Martin, C., 2003 … 카드 없음 · 받을 목록 9 번" 은 이 카드가 올라가면 낡은 말이 된다.
