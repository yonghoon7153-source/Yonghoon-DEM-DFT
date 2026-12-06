#!/usr/bin/env python3
"""tetra_site_occupancy.py — Li 사면체 자리 체류 분율 (Morgan 2021 형 0–5) + 24g 근방 체류 q(r) + 판독 (readout).

정의 · 게이트의 정본은 보고량 카드다 (이 도구는 그 카드를 코드로 옮긴 것이다):
  db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json
  결정 D-2026-12-01-li-tetra-site-occupancy (active · 사용자 비준 2026-12-01 · 결과 전)
  개정 1 D-2026-12-01-li-tetra-site-occupancy-amend1 — 카드 키 '⏩_개정_1_EW_반영_2026_12_01' (결과 전 · 판독 0 건 ·
    처분 kb/reviews/claude_EW_reconcile_li_tetra_site_occupancy_card_tool_2026_12_01.md). 이 판이 그 개정을 옮긴다:
    Q1 G1b (골격 음이온) · Q2 modelc 2×2×1 분석 타일링 (site-analysis 비공개 PolyhedralSite._unwrap 갈아 끼우기를 뺐다) ·
    Q3 G2 겹침 0 · Q4 q(r) 'Δt = 100 fs' · 48h–24g 거리 · r 0.7 표지 · 1 · 3 프레임 감도 · Q5 설정 대조 (새 런 / 옛 런) ·
    Q6 판독 규칙 (readout) · Q7 온도별 생산 길이 · Q8 교란 문장 · 머리 판정 고정.
  개정 2 (12-02 · ibb) · 개정 3 (12-06 · kgy) 은 기계만 바꾼다 — 카드 '바뀌지_않는_것' 에 보고량 · 게이트 G0–G6 ·
    판정 규칙 · 분석 env 가 그대로라 이 도구가 옮길 것이 없다 (2026-12-06 대조 · MACHINE_AMENDS). 개정 2 가 붙을 때
    이 대조를 안 해서 selftest 의 '개정은 1 하나' 문턱이 kgy 블록 0 (a) 에서 멈췄다 — 문턱은 그대로 두고 대조한 개정만 더했다.
  배경 litdb/papers/morgan2021_anion_disorder_superionic_mechanism_li6ps5x.md §5-B (형 표) · §6-2
이 도구는 결과가 하나도 없을 때 커밋됐다 (카드 G0). 결과를 본 뒤 고치면 그 판독은 버리고 고친 도구로
처음부터 다시 낸다 (카드 §6 · CLAUDE.md '판독 도구를 고치면 과거 마감부터 재현') — readout 이 런 기록의 도구 sha256 이
자기 sha256 과 다르면 판독을 거부하는 이유다.

왜 tools/ionic/cage_jump_descriptors.py (--li_sites) 를 확장하지 않고 새 파일인가
  이 도구는 Python 3.12 와 site-analysis==1.11.0 (둘 다 카드가 고정 · 다르면 G0 에서 멈춘다) 이 있어야 돈다.
  site-analysis 1.11.0 은 Python ≥ 3.12 라 uma env (Python 3.11) 에 깔 수 없다 — 카드가 분석 전용 환경 (py3.12) 을
  따로 둔 이유다. cage_jump_descriptors.py 는
  uma env 에서 numpy 만으로 도는 탐색 도구 (10-14 λ_min 훑기 · 보고량 아님) 라, 거기에 site-analysis 의존을
  얹으면 그 도구가 uma env 에서 깨진다. 그래서 새 파일로 둔다 (카드 1b '분석' 줄).
  재사용: extended-xyz 리더는 tools/ionic/aimd_jump_stats.py::read_traj 를 그대로 쓴다 (framework_site_census.py 와
  같은 규약 · numpy 만이라 3.12 에서도 import 된다). 읽기 경로라서 그 파일의 sha256 도 결과에 적는다.
  G6 는 tools/ionic/msd_diffusive_check.py 의 framework_split 을 그대로 부른다 (복사하지 않는다 · g6 하위 명령).

하위 명령
  frame      정적 구조 하나 (V0) 에서 이상 F-43m 음이온 틀을 그 계의 셀 · 격자상수로 세우고
             실제 음이온을 가장 가까운 이상 자리와 짝짓고 (1 대 1 이 아니면 멈춤), 음이온을 P 배위 기하로
             라벨하고 (16e = P 에 결합 · 4a = 둘레 P 6 개 팔면체 · 4d = 둘레 P 4 개 사면체 (Morgan 설정의 4c) ·
             P 는 주기 이미지까지 센다), 사면체를 **이상 틀**에서 만들어 (실제 구조 Delaunay 아님) 형 0–5 를 매긴다.
             형 2 · 5 는 공유면 규칙으로 가른다. G1 셈이 카드와 다르면 멈춘다. (600–1000 K 의 순간 프레임 하나를 주면
             열 잡음에 짝짓기 · 라벨이 흔히 멈춘다 — 궤적은 occupancy 가 표류 뺀 시간 평균 구조로 짝짓는다.)
  occupancy  궤적 하나 (한 계 · 한 T · 한 시드) → p_k (commitment r_c 0.5 Å 주 · 0.3 · 0.7 감도) · q(r) (r 0.5 · 같은 24g 에
             연속 2 프레임 (두 표본 사이 Δt = 100 fs) 주 · r 0.3 · 0.7 · 1 프레임 · 연속 3 프레임 감도) · 게이트 G0 · G1 · G1b ·
             G2 · G3 · G4 · 카드 설정 대조. 값마다 앞 · 뒤 반 개수를 같이 적는다 (G4 · 판독 하한). modelc 는 site-analysis 에
             넣기 전에만 2×2×1 로 늘린다 (개정 1 Q2 · 자리 수 ÷ 4). G1 · G1b · G2 · G3 가 멈추면 값을 싣지 않는다
             (판독 금지 · 카드 §6) — 멈춤 기록만 쓴다. 상태 (status) 는 run_status() 한 곳에서 정한다.
             --runner_commit (러너 tools/modelc_v3/run_highT_reseed.sh 의 git 판) 을 꼭 준다.
  settings   점검 전용 (계산 없음 · site-analysis 없이 아무 env 에서 · kgy 블록 0 용) — 궤적마다 occupancy 와 같은 카드 MD 설정
             대조 (card_settings_check · aimd_results.json · run_meta.json · 러너 git 판) + 리더 검사 + 조성 + 프레임 수. p_k · q 는
             안 낸다. 하나라도 다르면 종료 2.
  g6         G6 (골격 게이트) 한 런 — msd_diffusive_check.py 의 framework_split (P · 결합 S · 자유 S · Cl 묶음 · 창 2–50 ps
             log-log 기울기 β) 을 불러 결과를 궤적 sha256 에 묶어 쓴다. ase 가 필요하다 → uma env 에서 돈다
             (분석 env 3.12 에는 ase 가 없다 · 이 하위 명령은 G0 환경 검사를 하지 않는다).
  readout    런 기록 (occupancy) 여럿 + G6 기록 여럿 → 개정 1 Q6 판독 (한 번): G4 · G6 제외 → G5 (시드 ≥ 2) → (계, T) 마다
             시드 값 · 평균 · [min, max] · Δ (시드 평균의 차 · modelc − comp1) · 판정 · 교란 문장.
  --selftest 음성 경로 포함 (아래 _selftest 머리 목록). occupancy 는 시작할 때 이걸 먼저 돌려 G0 에 적는다.

  python3 tools/ionic/tetra_site_occupancy.py frame --xyz db/structures/comp1_V0_k444.xyz --system comp1
  python3 tools/ionic/tetra_site_occupancy.py settings --system modelc --runner_commit <sha> --traj <runs>/modelc/s*/d0.00_cfg0/T*/traj.xyz
  python3 tools/ionic/tetra_site_occupancy.py occupancy --traj <run>/T600/traj.xyz --system comp1 --runner_commit <sha> \
          --out <run>/T600/tetra_occ.json
  <uma env python> tools/ionic/tetra_site_occupancy.py g6 --traj <run>/T600/traj.xyz --out <run>/T600/tetra_g6.json
  python3 tools/ionic/tetra_site_occupancy.py readout --results <...>/tetra_occ.json ... --g6 <...>/tetra_g6.json ... \
          --out tetra_readout.json
  python3 tools/ionic/tetra_site_occupancy.py --selftest

이 도구가 못 하는 것 (한계)
  · 고유구조 (inherent structure · 프레임마다 0 K 로 내린 구조) 로 세지 않는다 — Morgan 과 다르다. 순간 구조 +
    commitment 로 센다 (카드 §3 열적_흔들림). 그 차이는 한계로 적을 것이지 이 도구가 메우지 않는다.
  · occupancy 는 런 하나의 값 · G0–G4 · G1b 까지다. G5 · G6 · Δ · 판정은 readout 이 한다. G6 의 β 는 이 도구가 재지
    않는다 — g6 가 msd_diffusive_check.py::framework_split 을 부를 뿐이다. 그 종별 MSD 는
    tools/modelc_v3/aimd_mlip.py::compute_msd_per_element 의 '직교 셀 unwrap' 이라 **감싼** 궤적의 60° modelc 셀에서는
    근사다 (드라이버 궤적은 ASE 가 감싸지 않아 그 경로를 안 탄다 — 이 도구가 고치지 않는다). G6 판정 규칙 = P · 결합 S ·
    자유 S · Cl 네 묶음 모두 β < 0.3 — 표본 8 개 미만 묶음 (comp1 은 P · 자유 S · Cl 이 4 개씩) 도 카드의 '다 본다' 대로
    넣는다 (msd_diffusive_check 자신의 판정은 그 묶음을 뺀다 — 같은 수가 아니다). ⚠ 카드 글의 명령 '--framework --from_traj'
    는 그 도구의 framework_check (원소별 P · S · Cl · n < 8 제외 · β 와 Li 대비 비) 이고 결합 S · 자유 S 를 가르지 않는다 —
    개정 1 의 네 묶음은 framework_split ('--framework_split' 경로) 에만 있다. 이 도구는 네 묶음 쪽을 따른다 (판단 · 사용자 확인 대기).
  · G0 의 '결과 전 커밋' 은 git 으로 본다 (도구 · 리더 파일이 깨끗하고 커밋이 있어야 통과) — 저장소 밖 사본이나
    고친 채로 돌리면 G0 못 지남 (excluded) 이다. 커밋이 결과보다 먼저인지 (시각) 는 git 이 아니라 기록 순서로 본다.
  · 카드 MD 설정 대조 (개정 1 Q5 · Q7) 는 드라이버 · 러너가 남긴 기록으로만 한다:
      새 런 (run_meta.json 이 이 런의 드라이버 호출 기록일 때 · comp1 · 앞으로): T · dt · 저장 · 생산 (궤적 옆
      aimd_results.json) · 시드 · 평형 (run_meta.json) 이 빠지면 그 런은 제외 · 카드와 다르면 제외. friction · UMA task ·
      온도계는 드라이버가 어느 파일에도 안 남겨서 'unlogged' 로 적고 러너 sha · 커밋만 남긴다 (검증이 아니다).
      옛 런 (modelc · run_meta.json 이 아무 데도 없다 — 08-26 전 드라이버): 'provenance_verified (pre-run_meta)' — T · dt ·
      생산 · 저장 = aimd_results.json · 시드 = 경로 s<N> · 평형 · friction · UMA 판 (model · task) = --runner_commit 의 러너
      고정값. aimd_results.json 값이 카드와 다르거나 없으면 제외. ⚠ 저장소 git 기록은 2026-10-20 (5fcea55e6) 에서 시작해
      08-25 런 당시의 러너 판은 git 에 없다 — 이 도구는 준 판의 고정값만 읽고, 그 판이 그때 돈 파일과 같은지는 못 본다.
      comp1 (또는 modelc 가 아닌 계) 에 run_meta 가 없으면 옛 런으로 보지 않는다 (제외).
      생산 길이 = 600 K 200 ps (2,000 프레임 · G4 반 100 ps) · 800 / 1000 K 100 ps (1,000 프레임 · G4 반 50 ps) · 두 계 같다.
  · run_meta.json 은 드라이버가 호출마다 <OUT>/s<N>/ 에 덮어쓴다 — 단계 1 (600 K · 200 ps) 뒤 단계 2 (800 · 1000 K ·
    100 ps) 를 같은 OUTROOT 에서 돌리면 600 K 런의 그 기록이 사라진다. 그래서 러너가 comp1 은 호출마다
    T<K>/run_meta.json 사본을 남기고, 이 도구는 그 사본을 먼저 본다 (없으면 s<N>/run_meta.json). 어느 쪽이든 그 기록이
    **이 런의 호출**인지 (temperatures 에 T 가 있고 prod_ps 가 aimd_results.json 과 같은지) 대 본 뒤에만 쓴다 — 아니면 제외.
  · settings (블록 0 점검) 는 occupancy 와 같은 기록 대조만 한다 — 그 기록이 실제 MD 와 같은지 (예: 옛 런의 러너 판이 그때 돈
    파일인지) 는 못 본다 · 궤적 sha256 은 적지만 gabia 원본과의 대조는 블록이 한다 (scp 뒤 sha256sum).
  · 셀이 변하는 궤적 (NPT) 은 못 다룬다 — 멈춘다. 프레임마다 원자 순서가 바뀌는 파일 · 잘린 프레임 · 머리줄이
    species 다음 pos 가 아닌 파일도 멈춘다.
  · 음이온 짝짓기 · P 배위 라벨은 **골격 표류를 뺀 궤적 시간 평균 구조**로 한 번 한다 (카드는 어느 배치로 짝짓는지
    말하지 않는다 · 12-01 확인은 V0 였다). 순간 프레임 하나로 하면 600–1000 K 열 잡음 (P 0.2–0.25 · 자유 음이온
    0.25–0.35 Å) 에 P–P 이웃 ±10 % · P 배위 각 판정이 흔히 멈춘다 (selftest 3b). 그 평균 짝짓기가 늦은 PS₄ 회전 ·
    4a ↔ 4d 바꿈을 숨기지 않게 G1b (개정 1 Q1) 가 매 프레임 본다: 골격 원자 (P · S · Cl) 마다 '표류 뺀 이어진 위치 −
    짝지은 시간 평균 위치' 의 최대 ≤ 1.5 Å · 16e S 의 가장 가까운 이상 16e 자리 = 늘 제 짝 · 자유 음이온의 가장 가까운
    자유 자리 종류 = 늘 제 라벨 (4a / 4d). 셋 중 하나라도 어기면 멈춘다 (판독 금지). 1.5 Å 는 카드 값이다 — 그 안에서
    자리를 바꾸지 않고 일어나는 PS₄ 의 작은 흔들림 (기울기) 은 이 게이트가 가리지 않는다. ⚠ 거꾸로 열 진동 꼬리만으로도
    넘을 수 있다: 합성 1000 K 꼴 (자유 음이온 σ 0.32 Å/성분 · 서로 독립 프레임) modelc 1,000 프레임에서 최대 1.594 Å 로
    G1b 가 멈췄다 (회전 · 바꿈 0). 이 도구는 그 둘을 가르지 못한다 — 판정은 그대로 두고 넘은 원자-프레임 수 · 원자 수 ·
    가장 긴 연속 길이를 진단으로 적는다 (여러 원자가 한 프레임씩 = 진동 꼬리 쪽 · 한 원자가 이어서 = 홉 · 회전 쪽).
  · 꼭짓점의 주기 이미지 (개정 1 Q2): modelc 는 site-analysis 에 넣을 때만 2×2×1 (248 원자) 로 늘린다 — 원래 60° 셀에서는
    site-analysis 가 꼭짓점을 펼치는 '기준 중심에 가장 가까운 이미지' 의 여유가 0.55–0.88 Å 라 열 운동에 뒤집혔다
    (selftest 5d). 늘린 셀에서는 그 여유가 열 운동보다 넉넉하다 (합성 이상 틀 4.4 Å · selftest 5d). 이미지 뒤집힘이 없는
    프레임에서 늘린 셀 배정은 8c1a48f47 (갈아 끼우기 판) 배정과 Li · 프레임 · r_c 마다 같다 (selftest 5e · 합성 1000 K 꼴 modelc
    1,000 프레임에서 8c1a48f47 도구 출력과 p_k · q 차 0). 골격은 원래 셀에서 먼저 이어 붙인
    위치 (track_framework · 한 프레임 이동 상한 = 원래 셀 가장 짧은 격자 벡터 × 0.45 · modelc 3.15 Å · comp1 4.52 Å ·
    넘으면 G2 멈춤) 로 늘린다 — 감싼 궤적의 경계 넘기 (원래 격자 벡터 한 칸) 는 늘린 셀에서는 격자 벡터가 아니라 다른
    복사본 자리이기 때문이다. Li 는 원래 좌표 그대로 늘린다 — 복사본끼리 자리를 바꿔도 형 · commitment 배정의 형은 같다
    (selftest 5c 의 ±2 격자 벡터 점프). 매 프레임 모든 자리의 꼭짓점을 읽어 이어 붙인 위치와 대조하고 갈리면 G2 로 멈춘다.
    q(r) · G1b · G2 겹침 · 뒤집힘 진단은 원래 셀에서 잰다 (가장 짧은 이미지를 빠짐없이 찾는 자체 기하라 늘릴 필요가 없다).
    site-analysis 의 비공개 메서드에는 더 기대지 않는다 (공개 assign_vertex_coords · vertex_coords · reset 만 쓴다).
  · F-43m argyrodite 틀 (P 가 fcc · PS₄ 온전 · 자유 음이온이 4a · 4d) 밖의 계는 못 다룬다 — 유리 · 다른 구조형은
    G1 에서 멈춘다. 음이온은 S · Cl 만 받는다 (Br · I · O 가 있으면 멈춘다).
  · G2 (개정 1 Q3): 기하 배정 (그 프레임에 Li 가 실제로 든 사면체 · site-analysis geometric_trajectory) ≥ 99.9 % 와
    '사면체 둘 이상에 동시에 든 Li-프레임' = 0 (이 도구의 기하 · 순간 꼭짓점 · Li 이미지 전부 · 엄격 내부 = 무게중심 좌표
    모두 > 1e-9 — 면 위의 점은 어느 쪽에도 안 센다, 빈틈 쪽은 배정률이 잰다). 사면체가 뒤집히면 site-analysis 1.11.0 은
    그 자리를 시험하는 순간 'too distorted' 로 멈춘다 → G2 멈춤으로 적는다. site-analysis 의 첫 미배정 (commitment 배정이
    아직 없는 Li-프레임) 몫은 기록만 한다 (게이트 아님 · 카드 Q3). commitment 배정은 마지막 자리를 들고 가서 빈틈을 숨기므로
    G2 는 기하 배정으로 잰다 (카드는 어느 배정인지 말하지 않는다 — 더 엄한 쪽으로 읽었다).
  · 저장 프레임 사이 (100 fs 안) 의 움직임은 못 본다 · 속도를 쓰지 않는다.
  · 형 · 24g 를 Wyckoff 글자로 판정하지 않는다 (설정마다 글자가 다르다 — 카드 A_형_매기기 ③). 라벨 '4a' · '4d' 는
    카드의 이름이고 P 배위 기하로 정한다.
  · q(r) (개정 1 Q4) 의 24g 위치는 형 5 쌍 공유면 세 음이온의 **순간 위치** 중심이다 — 이상 좌표가 아니다. 머무름은
    **같은 24g** 에 연속으로 있었던 경우만 센다 (서로 다른 24g 를 한 프레임씩 지난 것은 스파이크다). 주 값 = 연속 2 프레임
    (두 표본 사이 Δt = 100 fs) · r 0.5 Å · 감도 = 1 프레임 (스파이크 포함) · 연속 3 프레임 (Δt ≥ 200 fs) · r 0.3 · 0.7 Å.
    r 0.7 에는 '48h 겹침 가능' 표지를 단다 — 48h–24g 거리 (이상 틀에서 형 5 무게중심과 그 공유면 중심 · comp1 ≈ 0.889 ·
    modelc ≈ 0.876 Å) 를 결과에 싣는다. 2 프레임 머무름이 국소 최소인지 안장점인지는 이 양이 가르지 못한다 (600–1000 K
    Li 진동 주기와 겹친다 · agy Q4).
  · 판독 (readout · 개정 1 Q6): '크다 / 작다' = 양쪽 다 G4 · G6 통과 시드 3 · [min, max] 엄격 분리 (끝이 닿거나 같으면
    겹침) · |Δ| ≥ max(0.01, 비교에 든 모든 런의 그 양 '앞 반 − 뒤 반' 절댓값 최댓값) — 셋 다일 때만. 한쪽이 시드 2 면 같은
    셋 조건에서 '잠정' · 그 밖은 '이 시드 수로는 구별 안 됨' · 통과 시드 < 2 면 그 T 는 '못 함' (G5). 하한의 '비교에 든 모든
    런' 은 그 (T) 의 두 계 런으로 읽었다 (판정이 T 마다라서). G6 기록은 궤적 sha256 으로 묶고, 묶인 기록마다 도구 sha256 =
    판독하는 이 도구 · β 를 잰 파일 (msd_diffusive_check · aimd_mlip · 결합 도구) 판이 서로 같아야 하며 (아니면 거부) 저장
    간격이 100 fs 가 아니면 그 런을 뺀다. '48h 겹침 가능' 표지는 q 의 r 0.7 감도 칸에 계마다 48h–24g 범위와 같이 싣는다. 값은 기록의 개수에서
    분수 (Fraction) 로 다시 내서 경계 (닿음 · 하한) 를 정확히 잰다. 머리 판정 = r_c 0.5 · r 0.5 (2 프레임) 고정 · 감도
    (r_c 0.3 · 0.7 · r 0.3 · 0.7 · 1 · 3 프레임) 는 판정을 낮추기만 한다: 최종 = 머리와 감도 판정 중 가장 약한 것 (방향이
    반대인 감도는 '구별 안 됨' 으로 센다 · 카드는 '낮추는 경보' 만 말하고 얼마나 낮추는지는 말하지 않는다 — 가장 엄한
    쪽으로 읽었다) · 낮춘 까닭을 경보로 적는다. 교환 가능 귀무에서 완전 분리가 우연히 날 확률 (3 대 3 1/10) 은 하한이
    있어도 0 이 아니다 — 이 판정은 검정이 아니라 카드가 정한 문장 규칙이다.
  · Δ 는 4d-Cl 무질서 · Li 빈자리 농도 · 얇은 셀 크기 효과를 가르지 않는다 (개정 1 Q8 · readout 이 그 문장을 싣는다).
  · 점유 % 는 실험 NMR 분율과 같은 축의 양이 아니다 (카드 1c · 5b) — 이 도구는 그런 비교를 하지 않는다.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import itertools
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import types
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import aimd_jump_stats as _ajs                       # noqa: E402  같은 extxyz 리더 (framework_site_census.py 와 같은 규약)
from aimd_jump_stats import read_traj                # noqa: E402

CARD_REL = "db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json"
DECISION_ID = "D-2026-12-01-li-tetra-site-occupancy"
AMEND_ID = "D-2026-12-01-li-tetra-site-occupancy-amend1"
AMEND_KEY = "⏩_개정_1_EW_반영_2026_12_01 (결과 전 · 판독 0 건)"
# 기계만 바꾼 개정 (도구가 옮길 것 없음 · 2026-12-06 대조). 개정 4 가 생기면 이 도구를 그것과 먼저 대조하고 여기에 더한다 —
# 그때까지 selftest 가 멈춘다 (카드 키 · 결정 원장 둘 다 본다).
MACHINE_AMENDS = (
    ("D-2026-12-02-li-tetra-site-occupancy-amend2-ibb", "⏩_개정_2_기계_ibb_2026_12_02 (결과 전 · 판독 0 건)"),
    ("D-2026-12-06-li-tetra-site-occupancy-amend3-kgy", "⏩_개정_3_기계_kgy_2026_12_06 (결과 전 · 판독 0 건)"),
)
CARD_AMEND_KEYS = (AMEND_KEY,) + tuple(k for _, k in MACHINE_AMENDS)
AMEND_IDS = (AMEND_ID,) + tuple(i for i, _ in MACHINE_AMENDS)
RUNNER_REL = "tools/modelc_v3/run_highT_reseed.sh"
SITE_ANALYSIS_PIN = "1.11.0"
PYTHON_PIN = (3, 12)              # 카드 1b · G0 · §8: 분석 전용 env = Python 3.12 (≥ 가 아니다)
SCHEMA_OCC = "tetra_site_occupancy/v2"
SCHEMA_G6 = "tetra_site_g6/v1"
SCHEMA_READOUT = "tetra_site_readout/v1"
SCHEMA_SETTINGS = "tetra_site_settings/v1"

# ── 카드 값 (결과 전 고정 · 카드 §2 · §4 · 개정 1 — 여기서 바꾸지 않는다) ─────────────────────────────────────────
RC_MAIN = 0.5                     # commitment 반지름 r_c (Å) 주 값 — 판정은 주 값 (카드 A_머무름)
RC_ALL = (0.3, 0.5, 0.7)          # 주 + 감도
R24_MAIN = 0.5                    # 24g 근방 반지름 r (Å) 주 값 (카드 B_24g_근방)
R24_ALL = (0.3, 0.5, 0.7)
R24_FLAG_48H = 0.7                # 개정 1 Q4: r 0.7 Å 에는 '48h 우물과 겹칠 수 있음' 표지
MIN_STAY_FRAMES = 2               # 같은 24g 에 연속 2 프레임 (두 표본 사이 Δt = 100 fs · 개정 1 Q4) 이상 — 주 값
MIN_STAY_SENS = (1, 3)            # 개정 1 Q4 감도: 1 프레임 (스파이크 포함) · 연속 3 프레임 (Δt ≥ 200 fs)
G2_MIN = Fraction(999, 1000)      # G2: 배정된 Li-프레임 ≥ 99.9 %
G2_OVERLAP_MAX = 0                # 개정 1 Q3: 사면체 둘 이상에 동시에 든 Li-프레임 = 0
G4_MAX = Fraction(5, 100)         # G4: 앞 · 뒤 반의 p_5 차 ≤ 0.05 · p_2 차 ≤ 0.05
G1B_MAX_A = 1.5                   # 개정 1 Q1: 골격 원자의 '짝지은 시간 평균 위치에서 거리' 최대 ≤ 1.5 Å
CARD_SAVE_FS = 100.0              # 저장 100 fs (카드 1b MD 줄)
CARD_PROD_PS = {600: 200.0, 800: 100.0, 1000: 100.0}   # 개정 1 Q7: 600 K 200 ps · 800 / 1000 K 100 ps (두 계 같다)
CARD_FRAMES = {T: int(round(p * 1000.0 / CARD_SAVE_FS)) for T, p in CARD_PROD_PS.items()}   # 2,000 · 1,000 · 1,000
CARD_DT_FS = 2.0                  # 카드 1b MD 줄 (dt 2 fs · 평형 5 ps · 시드 s2 · s3 · s4 · 600 / 800 / 1000 K)
CARD_EQUIL_PS = 5.0
CARD_SEEDS = (2, 3, 4)
CARD_T_K = (600, 800, 1000)
CARD_UMA = "uma-s-1p1"
CARD_UMA_TASK = "omat"            # 카드 1b MD 줄 '(omat)'
CARD_FRICTION = 0.02
CARD_CFG_DIR = "d0.00_cfg0"       # 무질서 0.0 · cfg 1 → 드라이버의 d{d:.2f}_cfg{ci} 폴더
PRE_RUN_META = "provenance_verified (pre-run_meta)"   # 개정 1 Q5 옛 런 표지
TYPES = (0, 1, 2, 3, 4, 5)
PER_FU = (1, 4, 12, 1, 4, 12)     # 형 0–5 / f.u. — 정육면체 한 칸 (4 f.u.) = 4 · 16 · 48 · 4 · 16 · 48 (136)
CARD_SYSTEMS = {                  # 카드 1b 계 줄 · G1 줄 (modelc 는 5 f.u. 몫 — 이상 틀 기준)
    "comp1": {"formula": {"Li": 24, "P": 4, "S": 20, "Cl": 4}, "G1": (4, 16, 48, 4, 16, 48), "total": 136,
              "v0": "comp1_V0_k444.xyz"},
    "modelc": {"formula": {"Li": 27, "P": 5, "S": 22, "Cl": 8}, "G1": (5, 20, 60, 5, 20, 60), "total": 170,
               "v0": "modelc_V0_k663.xyz"},
}
ANALYSIS_TILE = {"comp1": (1, 1, 1), "modelc": (2, 2, 1)}   # 개정 1 Q2: modelc 는 분석 때만 2×2×1 (248 원자 · ÷ 4)
G6_GROUPS = ("P", "bonded_S", "free_S", "Cl")   # 개정 1 Q6 G6_묶기: P · 결합 S · 자유 S · Cl 묶음을 다 본다
G6_DEPS = ("msd_diffusive_check", "aimd_mlip", "bond_tool")   # G6 β 를 잰 파일 — 판독이 기록마다 같은 판인지 본다
G6_WINDOW = (2.0, 50.0)           # --window 2 50
G6_BETA_MAX = 0.3                 # β < 0.3
G5_MIN = 2                        # G5: (계, T) 마다 G4 · G6 통과 시드 ≥ 2
N_SEEDS_FULL = 3                  # 개정 1 Q6: '크다 / 작다' 는 양쪽 다 통과 시드 3 일 때만 (2 면 '잠정')
FLOOR_MIN = Fraction(1, 100)      # 개정 1 Q6 하한: |Δ| ≥ max(0.01, 런 안 앞 · 뒤 반 차의 최댓값)
CAVEAT = ("Δp_k · Δq 는 4d-Cl 무질서 (0 ↔ 60 %) · Li 빈자리 농도 (Li₆PS₅Cl ↔ Li₅.₄PS₄.₄Cl₁.₆) · 얇은 셀 (1:5 · 60°) "
          "크기 효과를 가르지 않는다")    # 개정 1 Q8 — 카드 원문 그대로 (selftest 가 대조한다)
Q_SET = tuple((r, MIN_STAY_FRAMES) for r in R24_ALL) + tuple((R24_MAIN, m) for m in MIN_STAY_SENS)

# ── 기하 문턱 (형 정의가 아니라 이상 틀을 알아보는 데 쓰는 값 · 간격이 커서 결과에 안 민감하다) ───────────────────
ANIONS = ("S", "Cl")
KNOWN_SPECIES = ("Li", "P") + ANIONS
PS_BOND_A = 2.6          # P–S 결합 (V0 2.04–2.11 Å · 그다음 P 는 ≥ 4.0 Å) — framework_site_census.py s_bond_A 와 같은 값
P_SHELL_A_FRAC = 0.65    # 자유 음이온 둘레 P 껍질 (× a): 사면체 자리 4 개 0.433a · 팔면체 자리 6 개 0.5a · 다음 ≥ 0.829a
P_NN_TOL = 0.10          # P–P 최근접 a/√2 의 ±10 %
CELL_HALFINT_TOL = 0.06  # 셀 벡터의 정육면체 좌표가 반정수에서 벗어나도 되는 폭
TCP_EDGE_MAX = 0.5       # 이상 틀 사면체 모서리 0.354 · 0.415 · 0.433 a · 그다음 음이온 거리 ≥ 0.6 a
PAIR_RMAX = 0.3          # 실제 음이온 → 이상 자리 짝 찾기 반경 (× a) — 이상 자리 사이 최소 0.354 a
HOME_OFFSET = 0.0137     # 홈 셀 경계에 무게중심이 걸리지 않게 (이상 틀은 특수 위치가 많다)
STEP_MAX_LMIN = 0.45     # 한 프레임 사이 골격 원자 이동 상한 (× 가장 짧은 격자 벡터 · modelc 3.15 Å · comp1 4.52 Å) —
                         # 절반 (0.5) 안이어야 가장 짧은 이미지가 참 이동이다. 1000 K 음이온의 100 fs 이동은 꼬리까지 ~2.3 Å
                         # (성분 σ ≈ 0.45 Å) 라 이 문턱은 저장 간격이 다르거나 골격이 흐를 때만 걸린다.
INSIDE_EPS = 1e-9        # 엄격 내부 (무게중심 좌표 모두 > 이 값) — G2 겹침 · 형 0 자리 찾기

_PRIM =np.array([[0, .5, .5], [.5, 0, .5], [.5, .5, 0]])
_T_EVEN = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
# 이상 F-43m 틀 — P 자리 하나에서의 변위 (정육면체 단위 a · 방향 s = ±1 은 실제 구조에 맞춘다):
#   16e (P 에 결합)                       P + s/8 · T_even      (이상 x = 5/8 또는 3/8)
#   '4a' (둘레 P 6 개 · 팔면체)            P + (1/2, 0, 0)
#   '4d' (둘레 P 4 개 · 사면체 · Morgan 4c) P − s/4 · (1, 1, 1)
CLASSES = ("16e", "4a", "4d")


class G1Stop(Exception):
    """G1 (사면체 셈 · 음이온 짝짓기 · 라벨) 이 멈췄다 — 판독하지 않는다 (카드 §6)."""


class GateStop(Exception):
    """G1b · G2 · G3 (또는 site-analysis 가 프레임을 못 넘김) 가 멈췄다 — 판독하지 않는다 (카드 §6)."""

    def __init__(self, gate, msg, values=None):
        super().__init__(msg)
        self.gate, self.values = gate, values or {}


# ═══════════════════════════════════════════ 주기 기하 ═══════════════════════════════════════════════════════
def shortest_lattice_vector(cell):
    """가장 짧은 0 아닌 격자 벡터 길이 (Å) — 이 길이의 절반 안의 변위는 가장 짧은 이미지가 유일하게 참이다."""
    cell = np.asarray(cell, float)
    n = np.array([x for x in itertools.product(range(-2, 3), repeat=3) if any(x)], float)
    return float(np.linalg.norm(n @ cell, axis=1).min())


def perp_widths(cell):
    cell = np.asarray(cell, float)
    V = abs(np.linalg.det(cell))
    return np.array([V / np.linalg.norm(np.cross(cell[(i + 1) % 3], cell[(i + 2) % 3])) for i in range(3)])


def image_shifts(cell, rmax):
    """정수 이미지 이동 목록 — 감싼 분율 차 (성분 ∈ [−½, ½)) 에서 거리 ≤ rmax 인 이미지를 **모두** 덮는다.
    |v| ≤ rmax 면 분율 성분 |f_i + n_i| ≤ rmax / w_i (w = 수직폭) 라 |n_i| ≤ rmax / w_i + ½ 이면 충분하다.
    반올림 한 번 (또는 27 이웃) 이 아니다 — 60° modelc 셀처럼 얇고 비뚤어진 셀에서도 빠짐없다."""
    n = np.ceil(np.asarray(rmax, float) / perp_widths(cell) + 0.5).astype(int)
    return np.array(list(itertools.product(*[range(-k, k + 1) for k in n])), float)


def pairs_within(fa, fb, cell, rmax):
    """a 점마다 거리 ≤ rmax 인 b 의 (원자, 이미지) 를 **전부** 준다 (같은 원자의 여러 이미지도 따로 센다).
    반환: ia, ib, shift (b 의 이미지 = fb[ib] + shift), vec (a → b 이미지 · Cartesian), dist."""
    fa = np.atleast_2d(np.asarray(fa, float))
    fb = np.atleast_2d(np.asarray(fb, float))
    d = fb[None, :, :] - fa[:, None, :]
    wrap = np.floor(d + 0.5)
    d = d - wrap
    S = image_shifts(cell, rmax)
    v = (d[:, :, None, :] + S[None, None, :, :]) @ cell
    r = np.linalg.norm(v, axis=-1)
    ia, ib, k = np.nonzero(r <= rmax)
    shift = np.rint(S[k] - wrap[ia, ib]).astype(int)
    return ia, ib, shift, v[ia, ib, k], r[ia, ib, k]


def min_image(dfrac, cell, rmax):
    """분율 차 (..., 3) 의 가장 짧은 이미지 벡터 (Cartesian) 와 그 정수 이동 — 가장 짧은 것이 rmax 안이면 정확하다."""
    dfrac = np.asarray(dfrac, float)
    wrap = np.floor(dfrac + 0.5)
    d = dfrac - wrap
    S = image_shifts(cell, rmax)
    v = (d[..., None, :] + S) @ cell
    k = np.einsum("...k,...k->...", v, v).argmin(axis=-1)
    best = np.take_along_axis(v, k[..., None, None], axis=-2)[..., 0, :]
    return best, np.rint(S[k] - wrap).astype(int)


def tile_frames(sym, frames, cell, reps):
    """분석 전용 셀 확장 (개정 1 Q2 · MD 는 원래 셀 그대로) — 위치 + 셀을 reps = (n1, n2, n3) 배로.
    원자 순서 = 복사본 우선: 복사본 c (itertools.product(range(n1), range(n2), range(n3)) 순서) 의 원자 i → c·N + i.
    frames 는 (nF, N, 3) 또는 구조 하나 (N, 3). 반환: sym_t, frames_t, cell_t (행 = n_i · a_i), copies ((C, 3) 정수 이동)."""
    reps = tuple(int(x) for x in reps)
    if len(reps) != 3 or min(reps) < 1:
        raise ValueError(f"타일링 {reps} — 양의 정수 셋이어야 한다")
    cell = np.asarray(cell, float)
    copies = np.array(list(itertools.product(*[range(r) for r in reps])), int)
    P = np.asarray(frames, float)
    tiled = P[..., None, :, :] + (copies @ cell)[:, None, :]
    tiled = tiled.reshape(P.shape[:-2] + (len(copies) * P.shape[-2], 3))
    return np.tile(np.asarray(sym), len(copies)), tiled, np.diag(np.array(reps, float)) @ cell, copies


# ═══════════════════════════════════════════ 이상 틀 · 짝짓기 · 라벨 ═══════════════════════════════════════════
def _cubic_axes_from_P(fP, cell, a):
    """P–P 최근접 (a/√2 · P 하나에 12 개 · 이미지 포함) 에서 정육면체 축 3 개 (행 = 단위벡터)."""
    nn = a / math.sqrt(2)
    ia, ib, sh, v, r = pairs_within(fP, fP, cell, (1 + 2 * P_NN_TOL) * nn)
    keep = (r > 1e-6) & (np.abs(r - nn) < P_NN_TOL * nn)
    cnt = np.bincount(ia[keep], minlength=len(fP))
    if not np.all(cnt == 12):
        raise G1Stop(f"P 부분격자가 a = {a:.4f} Å 의 fcc 가 아니다 — P 마다 a/√2 이웃 (이미지 포함) 이 12 개여야 하는데 "
                     f"{cnt.tolist()} (셀을 잘못 줬거나 argyrodite 틀이 아니다)")
    V = v[keep]
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    reps = []
    for i in range(len(U)):
        for j in range(i + 1, len(U)):
            if abs(U[i] @ U[j]) < 0.25:                        # 90° 짝 → 합 · 차가 정육면체 축
                for w in (V[i] + V[j], V[i] - V[j]):
                    w = w / np.linalg.norm(w)
                    for rep in reps:
                        if abs(w @ rep[0]) > 0.95:
                            rep[1].append(w if w @ rep[0] > 0 else -w)
                            break
                    else:
                        reps.append((w, [w]))
    if len(reps) != 3:
        raise G1Stop(f"P–P 최근접에서 정육면체 축을 3 개로 못 모았다 ({len(reps)} 개)")
    R = np.array([np.mean(acc, axis=0) for _, acc in reps])
    u, _, vt = np.linalg.svd(R)
    return u @ vt


def _fcc_points_in_cell(N):
    """fcc 격자점 (정육면체 단위) 중 셀 (셀 분율 [0,1)) 안의 대표 — |det N| · 4 개."""
    Ninv = np.linalg.inv(N)
    K = int(np.ceil(2 * np.abs(N).sum())) + 2
    m = np.array(list(itertools.product(range(-K, K + 1), repeat=3)), float)
    f = (m @ _PRIM) @ Ninv
    f = f - np.floor(f + 1e-9)
    key = np.round(f, 6) % 1.0
    _, first = np.unique(key, axis=0, return_index=True)
    return (m[np.sort(first)] @ _PRIM)


def ideal_sites(N, c0, s):
    """이상 틀 (셀 분율 · [0,1)) — P, 음이온 자리와 그 종류. c0 = 원점 P 의 정육면체 좌표 · s = ±1."""
    Ninv = np.linalg.inv(N)
    g = _fcc_points_in_cell(N)
    if len(g) != int(round(abs(np.linalg.det(N)) * 4)):
        raise G1Stop(f"셀 안 fcc 격자점 {len(g)} ≠ |det N| × 4 = {abs(np.linalg.det(N)) * 4:.3f}")
    g = g + c0
    cP = g
    c16 = (g[:, None, :] + s * _T_EVEN[None] / 8.0).reshape(-1, 3)
    c4a = g + np.array([0.5, 0.0, 0.0])
    c4d = g - s * 0.25
    an = np.concatenate([c16, c4a, c4d])
    cls = np.array(["16e"] * len(c16) + ["4a"] * len(c4a) + ["4d"] * len(c4d))
    fP = (cP @ Ninv) % 1.0
    fA = (an @ Ninv) % 1.0
    return fP, fA, cls


def pair_nearest(f_real, f_ideal, cell, rmax):
    """실제 점마다 가장 가까운 이상 자리 (이미지 포함). 반환: idx (없으면 −1), dist, 변위 (실제 − 이상 · Cartesian)."""
    ia, ib, sh, v, r = pairs_within(f_real, f_ideal, cell, rmax)
    best = np.full(len(f_real), -1)
    bd = np.full(len(f_real), np.inf)
    disp = np.zeros((len(f_real), 3))
    for a_, b_, vv, rr in zip(ia, ib, v, r):
        if rr < bd[a_]:
            best[a_], bd[a_], disp[a_] = b_, rr, -vv
    return best, bd, disp


def _one_to_one(best, n_ideal):
    return bool(np.all(best >= 0) and len(set(best.tolist())) == len(best) == n_ideal)


def _is_octahedron(V):
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    C = U @ U.T
    np.fill_diagonal(C, np.nan)                                       # 자기 자신은 세지 않는다
    return bool(np.all((C < -0.85).sum(axis=1) == 1) and np.all((np.abs(C) < 0.35).sum(axis=1) == 4))


def _is_tetrahedron(V):
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    C = (U @ U.T)[np.triu_indices(4, 1)]
    return bool(np.all(np.abs(C + 1.0 / 3.0) < 0.2))


def p_coordination_labels(f_an, f_P, cell, a):
    """음이온을 P 배위 기하로 라벨 (원소 S · Cl 로 가르지 않는다 — 카드 §3 형_정의가_조성에_안_기대는가).
    16e = P 가 PS_BOND_A 안에 하나 · 4a = 결합 없음 + 둘레 P 6 개 팔면체 · 4d = 결합 없음 + 둘레 P 4 개 사면체.
    P 는 (원자, 이미지) 쌍으로 센다 — 셀에 P 가 4 · 5 개뿐이라 같은 원자가 여러 이미지로 둘레에 선다."""
    ia, ib, sh, v, r = pairs_within(f_an, f_P, cell, P_SHELL_A_FRAC * a)
    labels, bonded_P = [], []
    for i in range(len(f_an)):
        m = ia == i
        rr, vv = r[m], v[m]
        bonded = rr < PS_BOND_A
        nb = int(bonded.sum())
        lab, bp = None, None
        if nb == 1:
            lab, bp = "16e", (int(ib[m][bonded][0]), tuple(sh[m][bonded][0].tolist()))
        elif nb == 0:
            if len(rr) == 6 and _is_octahedron(vv):
                lab = "4a"
            elif len(rr) == 4 and _is_tetrahedron(vv):
                lab = "4d"
        labels.append(lab)
        bonded_P.append(bp)
    return labels, bonded_P


def _real_P_and_anions(sym):
    bad = sorted(set(sym) - set(KNOWN_SPECIES))
    if bad:
        raise G1Stop(f"모르는 원소 {bad} — 이 도구는 Li · P · S · Cl 만 받는다")
    iP = np.where(sym == "P")[0]
    iA = np.where(np.isin(sym, ANIONS))[0]
    if len(iP) == 0:
        raise G1Stop("P 가 없다")
    return iP, iA


def build_tetrahedra(f_sites, cell, a):
    """점 집합 (셀 분율) 의 주기 Delaunay — 홈 셀에 무게중심이 든 사면체 하나씩 (꼭짓점 = (자리, 이미지)).
    G1 은 이걸 **이상 틀**에 부른다 (카드 A_형_매기기 ①: 실제 구조 Delaunay 로 만들지 않는다)."""
    from scipy.spatial import Delaunay
    n = len(f_sites)
    S = image_shifts(cell, 0.6 * a).astype(int)
    pts = ((f_sites[None, :, :] + S[:, None, :]).reshape(-1, 3)) @ cell
    site = np.tile(np.arange(n), len(S))
    img = np.repeat(S, n, axis=0)
    tri = Delaunay(pts)
    simp = tri.simplices
    cen = pts[simp].mean(axis=1) @ np.linalg.inv(cell)
    home = np.all(np.floor(cen - HOME_OFFSET) == 0, axis=1)
    tets = []
    for sm in simp[home]:
        verts = [(int(site[j]), tuple(int(x) for x in img[j])) for j in sm]
        tets.append(verts)
    return tets


def _vert_cart(f_sites, verts, cell):
    return np.array([(f_sites[i] + np.array(s)) @ cell for i, s in verts])


def _face_key(verts):
    vs = sorted(verts)
    s0 = np.array(vs[0][1])
    return tuple((i, tuple(int(x) for x in (np.array(s) - s0))) for i, s in vs)


def _bary(p, X):
    A = np.vstack([(X[1:] - X[0]).T])
    lam = np.linalg.solve(A, p - X[0])
    return np.concatenate([[1 - lam.sum()], lam])


def build_frame(sym, pos, cell, system=None, tile_factor=1):
    """카드 A_형_매기기 ①–③ + G1. 실패하면 G1Stop. 반환 dict 는 JSON 으로 쓸 수 있다.
    tile_factor = 분석 타일링 배수 (개정 1 Q2 · modelc 2×2×1 = 4) — 카드 조성 · G1 셈을 그 배로 대조한다."""
    sym = np.asarray(sym)
    pos = np.asarray(pos, float)
    cell = np.asarray(cell, float)
    if abs(np.linalg.det(cell)) < 1e-6:
        raise G1Stop("셀 부피가 0 이다")
    inv = np.linalg.inv(cell)
    frac = pos @ inv
    iP, iA = _real_P_and_anions(sym)
    if system is not None:
        want = {e: n * int(tile_factor) for e, n in CARD_SYSTEMS[system]["formula"].items()}
        have = {e: int((sym == e).sum()) for e in KNOWN_SPECIES}
        if have != want:
            raise G1Stop(f"{system} 조성이 카드와 다르다 (분석 타일 ×{tile_factor}): {have} ≠ {want}")
    nP = len(iP)
    V = abs(np.linalg.det(cell))
    a = (4.0 * V / nP) ** (1.0 / 3.0)                              # 그 계 자신의 격자상수 (P 하나 = 원시 칸 하나)
    fP_real, fA_real = frac[iP], frac[iA]
    R = _cubic_axes_from_P(fP_real, cell, a)
    N_raw = cell @ R.T / a
    N = np.round(2 * N_raw) / 2
    dev = float(np.max(np.abs(N_raw - N)))
    if dev > CELL_HALFINT_TOL:
        raise G1Stop(f"셀 벡터가 정육면체 격자 (a = {a:.4f} Å) 의 반정수 벡터가 아니다 (최대 어긋남 {dev:.3f}) — "
                     "셀을 잘못 줬다 (예: 60° 셀을 직교로)")
    twoN = np.rint(2 * N).astype(int)
    if np.any(twoN.sum(axis=1) % 2):
        raise G1Stop(f"셀 벡터 {N.tolist()} 가 fcc 병진이 아니다 (h+k+l 홀수)")
    nfu = abs(np.linalg.det(N)) * 4
    if abs(nfu - nP) > 1e-6:
        raise G1Stop(f"셀의 원시 칸 수 {nfu:.3f} ≠ P 수 {nP}")
    nfu = int(round(nfu))
    if len(iA) != 6 * nfu:
        raise G1Stop(f"음이온 {len(iA)} 개 ≠ 6 × {nfu} f.u.")

    # ── 방향 s 와 원점: P 0 에 이상 P 를 놓고, 짝 (P + 음이온) 의 평균 변위로 원점을 다듬는다 ───────────────────────
    best = None
    for s in (+1, -1):
        c0 = fP_real[0] @ N
        for it in range(3):
            fPi, fAi, cls = ideal_sites(N, c0, s)
            pP, dP, xP = pair_nearest(fP_real, fPi, cell, PAIR_RMAX * a)
            pA, dA, xA = pair_nearest(fA_real, fAi, cell, PAIR_RMAX * a)
            if not (_one_to_one(pP, len(fPi)) and _one_to_one(pA, len(fAi))):
                break
            if it < 2:                                             # 마지막 짝짓기는 마지막 원점 그대로 쓴다
                c0 = c0 + ((np.concatenate([xP, xA]).mean(axis=0)) @ inv) @ N
        else:
            rms = float(np.sqrt(np.mean(np.concatenate([dP, dA]) ** 2)))
            if best is None or rms < best["rms"]:
                best = dict(s=s, c0=c0, fPi=fPi, fAi=fAi, cls=cls, pP=pP, pA=pA, dA=dA, dP=dP, rms=rms)
    if best is None:
        raise G1Stop("음이온 (또는 P) 과 이상 자리의 짝짓기가 1 대 1 이 아니다 — 두 방향 (s = ±1) 모두 "
                     "(셀을 잘못 줬거나 음이온이 제자리를 떠났다)")
    s, fPi, fAi, cls, pA, pP = best["s"], best["fPi"], best["fAi"], best["cls"], best["pA"], best["pP"]
    ideal_to_atom = np.empty(len(fAi), int)
    ideal_to_atom[pA] = iA                                         # 이상 자리 → 실제 음이온 원자 번호
    idealP_to_atom = np.empty(len(fPi), int)
    idealP_to_atom[pP] = iP

    # ── 라벨: 실제 구조의 P 배위 기하 · 이상 자리 종류와 같아야 한다 ──────────────────────────────────────────────
    labels, bonded = p_coordination_labels(fA_real, fP_real, cell, a)
    for k, (lab, j) in enumerate(zip(labels, pA)):
        if lab is None:
            raise G1Stop(f"음이온 원자 {iA[k]} ({sym[iA[k]]}) 를 P 배위 기하로 못 가렸다 "
                         "(결합 P 1 개도 · 둘레 P 6 개 팔면체도 · 4 개 사면체도 아니다)")
        if lab != cls[j]:
            raise G1Stop(f"음이온 원자 {iA[k]} 의 P 배위 라벨 {lab} ≠ 짝지은 이상 자리 종류 {cls[j]}")
        if lab == "16e" and sym[iA[k]] != "S":
            raise G1Stop(f"P 에 결합한 음이온 원자 {iA[k]} 가 S 가 아니다 ({sym[iA[k]]})")
    ps4 = {}
    for k, (lab, bp) in enumerate(zip(labels, bonded)):
        if lab == "16e":
            ps4.setdefault(int(iP[bp[0]]), []).append(int(iA[k]))
    if sorted(ps4) != sorted(int(x) for x in iP) or any(len(v) != 4 for v in ps4.values()):
        raise G1Stop(f"PS₄ 가 온전하지 않다 (P 마다 결합 S 4 개여야 한다): { {p: len(v) for p, v in ps4.items()} }")

    # ── 사면체: 이상 틀에서 ────────────────────────────────────────────────────────────────────────────────
    tets = build_tetrahedra(fAi, cell, a)
    vol = 0.0
    for tv in tets:
        X = _vert_cart(fAi, tv, cell)
        vol += abs(np.linalg.det(X[1:] - X[0])) / 6.0
        e = max(np.linalg.norm(X[i] - X[j]) for i in range(4) for j in range(i + 1, 4))
        if e > TCP_EDGE_MAX * a:
            raise G1Stop(f"이상 틀 사면체 모서리 {e:.3f} Å > {TCP_EDGE_MAX} a — 사면체 밀쌓기가 아니다")
    if abs(vol - V) > 1e-6 * V:
        raise G1Stop(f"사면체 부피 합 {vol:.4f} ≠ 셀 부피 {V:.4f} Å³ — 빈틈 · 겹침이 있다")
    faces = {}
    for t, tv in enumerate(tets):
        for drop in range(4):
            faces.setdefault(_face_key([tv[j] for j in range(4) if j != drop]), []).append(t)
    if any(len(v) != 2 for v in faces.values()):
        raise G1Stop("어떤 면이 사면체 둘에 공유되지 않는다 — 주기 이미지 처리가 틀렸다")

    def neighbor(t, face):
        a_, b_ = faces[_face_key(face)]
        return b_ if a_ == t else a_

    # ── 형 매기기 ──────────────────────────────────────────────────────────────────────────────────────────
    comp = []
    for tv in tets:
        c = {k: 0 for k in CLASSES}
        for i, _ in tv:
            c[cls[i]] += 1
        comp.append((c["16e"], c["4a"], c["4d"]))
    ttype = [None] * len(tets)
    holder = {}
    for t, tv in enumerate(tets):
        X = _vert_cart(fAi, tv, cell)
        cen = X.mean(axis=0) @ inv
        vec, _ = min_image(fPi - cen, cell, 0.6 * a)
        k = int(np.argmin(np.linalg.norm(vec, axis=1)))
        inside = bool(np.all(_bary(X.mean(axis=0) + vec[k], X) > INSIDE_EPS))
        if inside:
            if comp[t] != (4, 0, 0):
                raise G1Stop(f"P 를 품은 사면체 {t} 의 꼭짓점이 16e 넷이 아니다 ({comp[t]})")
            ttype[t] = 0
            holder.setdefault(k, []).append(t)
        elif comp[t] == (4, 0, 0):
            ttype[t] = 3
        elif comp[t] == (3, 1, 0):
            ttype[t] = 4
        elif comp[t] == (3, 0, 1):
            ttype[t] = 1
        elif comp[t] == (2, 1, 1):
            ttype[t] = "A2B2"
        else:
            raise G1Stop(f"사면체 {t} 의 꼭짓점 묶음 (16e, 4a, 4d) = {comp[t]} 은 형 표에 없다")
    if sorted(holder) != list(range(len(fPi))) or any(len(v) != 1 for v in holder.values()):
        raise G1Stop("P 하나가 사면체 정확히 하나에 들어 있지 않다")
    for kP, (t,) in holder.items():                                    # 실제 PS₄ = 형 0 꼭짓점
        verts = sorted(int(ideal_to_atom[i]) for i, _ in tets[t])
        if verts != sorted(ps4[int(idealP_to_atom[kP])]):
            raise G1Stop(f"형 0 사면체 {t} 의 꼭짓점 {verts} ≠ 그 P 의 실제 결합 S {sorted(ps4[int(idealP_to_atom[kP])])}")
    rule_face = {}
    for t, tv in enumerate(tets):
        if ttype[t] != "A2B2":
            continue
        same = []
        for drop in range(4):
            face = [tv[j] for j in range(4) if j != drop]
            nb = neighbor(t, face)
            if comp[nb] == (2, 1, 1):
                same.append(face)
        if len(same) != 3:
            raise G1Stop(f"사면체 {t} (16e 2 + 4a + 4d) 가 같은 묶음 이웃과 공유하는 면이 3 이 아니다 ({len(same)})")
        one = [f for f in same if sum(cls[i] != "16e" for i, _ in f) == 1]
        if len(one) != 1:
            raise G1Stop(f"사면체 {t}: 같은 묶음 공유면 셋 중 자유 음이온이 하나뿐인 면이 {len(one)} 개 (1 이어야 한다)")
        free = [cls[i] for i, _ in one[0] if cls[i] != "16e"][0]
        ttype[t] = 5 if free == "4d" else 2                            # 4d 를 품으면 형 5 · 4a 를 품으면 형 2
        rule_face[t] = one[0]
    for t, f in rule_face.items():                                     # 쌍은 같은 형 · 같은 면이어야 한다
        nb = neighbor(t, f)
        if nb not in rule_face or ttype[nb] != ttype[t] or _face_key(rule_face[nb]) != _face_key(f):
            raise G1Stop(f"공유면 규칙의 쌍이 맞지 않는다 (사면체 {t} ↔ {nb})")

    counts = tuple(int(sum(1 for x in ttype if x == k)) for k in TYPES)
    expect = tuple(c * nfu for c in PER_FU)
    if system is not None and tuple(c * int(tile_factor) for c in CARD_SYSTEMS[system]["G1"]) != expect:
        raise G1Stop(f"{system}: f.u. {nfu} 의 기대 셈 {expect} ≠ 카드 {CARD_SYSTEMS[system]['G1']} × {tile_factor}")
    if counts != expect:
        raise G1Stop(f"G1 사면체 셈 (형 0–5) {counts} ≠ 카드 {expect} (합 {sum(counts)} ≠ {sum(expect)})")

    # ── 24g = 형 5 쌍 공유면 (꼭짓점 16e 2 + 4d 1) ─────────────────────────────────────────────────────────────
    seen, faces24 = set(), []
    for t, f in rule_face.items():
        if ttype[t] != 5 or _face_key(f) in seen:
            continue
        seen.add(_face_key(f))
        X = _vert_cart(fAi, f, cell)
        faces24.append({"atoms": [int(ideal_to_atom[i]) for i, _ in f],
                        "ref_frac": (X.mean(axis=0) @ inv).tolist(),
                        "ideal_vert_frac": [(fAi[i] + np.array(sh)).tolist() for i, sh in f],
                        "tets": sorted([t, neighbor(t, f)])})
    if len(faces24) * 2 != counts[5]:
        raise G1Stop(f"24g 면 {len(faces24)} 개 ≠ 형 5 {counts[5]} / 2")
    ref24 = np.array([f["ref_frac"] for f in faces24])
    ia, ib, _, _, r = pairs_within(ref24, ref24, cell, 2 * max(R24_ALL) + 1e-6)
    if np.any((r > 1e-6) | (ia != ib)):
        raise G1Stop("24g 자리 둘이 2 × r 안에 있다 — q(r) 의 '가장 가까운 24g' 가 하나로 안 정해진다")

    tet_out = []
    for t, tv in enumerate(tets):
        X = _vert_cart(fAi, tv, cell)
        tet_out.append({"type": int(ttype[t]),
                        "atoms": [int(ideal_to_atom[i]) for i, _ in tv],
                        "ref_frac": (X.mean(axis=0) @ inv).tolist(),
                        "ideal_vert_frac": [(fAi[i] + np.array(sh)).tolist() for i, sh in tv]})
    lab_by_atom = {int(iA[k]): labels[k] for k in range(len(iA))}
    free_cl = {c: sum(1 for k in range(len(iA)) if labels[k] == c and sym[iA[k]] == "Cl") for c in ("4a", "4d")}
    tf = int(tile_factor)
    return {
        "G1": {"pass": True, "counts_type0_5": list(counts), "expected_type0_5": list(expect),
               "total": int(sum(counts)), "card_total": CARD_SYSTEMS[system]["total"] * tf if system else None,
               "tile_factor": tf, "counts_per_cell": [c // tf for c in counts]},
        "n_fu": nfu, "a_A": a, "orientation_s": int(s), "cell_in_cubic_units": N.tolist(),
        "cell_halfint_max_dev": dev,
        "pairing": {"one_to_one": True, "anion_max_disp_A": float(best["dA"].max()),
                    "anion_rms_disp_A": float(np.sqrt(np.mean(best["dA"] ** 2))),
                    "P_max_disp_A": float(best["dP"].max())},
        "labels": {"by_atom": lab_by_atom,
                   "counts": {c: int(sum(1 for x in labels if x == c)) for c in CLASSES},
                   "Cl_on": free_cl, "note": "4a = 둘레 P 6 개 팔면체 · 4d = 둘레 P 4 개 사면체 (Morgan 설정의 4c)"},
        "tiling": {"n_tetrahedra": len(tets), "volume_sum_A3": vol, "cell_volume_A3": V, "n_faces": len(faces)},
        "face_pairs": sorted(sorted(v) for v in faces.values()),
        "tetrahedra": tet_out,
        "faces_24g": faces24,
        "ideal_anion_frac_by_atom": {int(ideal_to_atom[j]): fAi[j].tolist() for j in range(len(fAi))},
    }


def tiled_frame(sym, mean, cell, system, reps, fr):
    """개정 1 Q2: 표류 뺀 평균 구조를 reps 배로 늘려 같은 이상 틀 · 짝짓기 · 형 매기기를 다시 하고 (G1 셈 × k),
    늘린 사면체마다 원래 사면체 (무게중심이 원래 격자 병진으로 같은 자리) 를 찾는다 — 원래 사면체마다 정확히 k 개 ·
    형 · 라벨이 같아야 한다 (아니면 G1Stop). 반환 sym_t, cell_t, copies, fr_t (fr_t["orig_tet"] = 원래 사면체 번호)."""
    sym_t, mean_t, cell_t, copies = tile_frames(sym, mean, cell, reps)
    k = len(copies)
    fr_t = build_frame(sym_t, mean_t, cell_t, system, tile_factor=k)
    if tuple(fr_t["G1"]["counts_type0_5"]) != tuple(k * c for c in fr["G1"]["counts_type0_5"]):
        raise G1Stop(f"늘린 셀 G1 {fr_t['G1']['counts_type0_5']} ≠ 원래 셀 {fr['G1']['counts_type0_5']} × {k}")
    n0 = len(np.asarray(sym))
    lab_o, lab_t = fr["labels"]["by_atom"], fr_t["labels"]["by_atom"]
    if any(lab_t[j] != lab_o[j % n0] for j in lab_t):
        raise G1Stop("늘린 셀의 음이온 라벨이 원래 셀 라벨과 다르다 (복사본마다 같아야 한다)")
    cen_o = np.array([t["ref_frac"] for t in fr["tetrahedra"]])
    cen_t = (np.array([t["ref_frac"] for t in fr_t["tetrahedra"]]) @ cell_t) @ np.linalg.inv(np.asarray(cell, float))
    dd = cen_t[:, None, :] - cen_o[None, :, :]
    dd = dd - np.round(dd)
    hit = np.all(np.abs(dd) < 1e-6, axis=-1)
    if not np.all(hit.sum(axis=1) == 1):
        raise G1Stop("늘린 셀 사면체가 원래 사면체 하나와 짝지어지지 않는다")
    orig = hit.argmax(axis=1)
    if not np.all(np.bincount(orig, minlength=len(cen_o)) == k):
        raise G1Stop(f"원래 사면체마다 늘린 사면체가 정확히 {k} 개가 아니다")
    t_o = np.array([t["type"] for t in fr["tetrahedra"]])
    t_t = np.array([t["type"] for t in fr_t["tetrahedra"]])
    if not np.array_equal(t_t, t_o[orig]):
        raise G1Stop("늘린 셀 사면체의 형이 원래 사면체와 다르다")
    fr_t["orig_tet"] = orig.tolist()
    fr_t["tile"] = {"reps": [int(x) for x in reps], "factor": k}
    return sym_t, cell_t, copies, fr_t


# ═══════════════════════════════════════════ site-analysis · q(r) · 게이트 ════════════════════════════════════
def _check_env():
    from importlib.metadata import version, PackageNotFoundError
    try:
        sa = version("site-analysis")
    except PackageNotFoundError:
        raise SystemExit(f"⛔ G0: site-analysis 가 없다 — 분석 전용 env (Python {'.'.join(map(str, PYTHON_PIN))} · "
                         f"site-analysis=={SITE_ANALYSIS_PIN}) 에서 돌린다")
    if tuple(sys.version_info[:2]) != PYTHON_PIN:
        raise SystemExit(f"⛔ G0: Python {platform.python_version()} — 카드의 분석 env 는 {'.'.join(map(str, PYTHON_PIN))} 이다 "
                         "(uma env (3.11) 도 · 다른 판도 아니다)")
    if sa != SITE_ANALYSIS_PIN:
        raise SystemExit(f"⛔ G0: site-analysis {sa} ≠ {SITE_ANALYSIS_PIN} (카드가 고정) — 다른 판으로 내지 않는다")


def _versions():
    """G0 기록용 판. numba 는 site-analysis 의 선택 백엔드라 (있으면 다른 코드 경로) 있는지까지 적는다."""
    from importlib.metadata import version, PackageNotFoundError
    out = {"python": platform.python_version()}
    for name, keys in (("site-analysis", ("site-analysis",)), ("numpy", ("numpy",)), ("scipy", ("scipy",)),
                       ("pymatgen", ("pymatgen", "pymatgen-core")), ("numba", ("numba",)), ("ase", ("ase",))):
        v = None
        for k in keys:
            try:
                v = version(k)
                break
            except PackageNotFoundError:
                continue
        out[name] = v
    return out


def _structures(sym, frames, cell):
    """pymatgen Structure 를 프레임마다 만든다 (게으르게 — 늘린 modelc 248 원자 × 2,000 프레임을 한꺼번에 들지 않는다)."""
    from pymatgen.core import Lattice, Structure
    lat = Lattice(np.asarray(cell, float))
    species = [str(x) for x in sym]
    for p in frames:
        yield Structure(lat, species, np.asarray(p, float), coords_are_cartesian=True)


def _tet_vertices_now(frac_all, atoms, ideal_vert_frac, cell, a):
    """한 프레임만 볼 때의 꼭짓점 순간 위치 (Cartesian · atoms 모양 + 3) = 이상 꼭짓점 (이미지 포함) + (실제 − 이상) 의
    가장 짧은 이미지. 음이온이 이상 자리에서 가장 짧은 격자 벡터의 절반 (modelc 3.5 Å) 안에 있을 때만 맞다 — 궤적에서는
    골격 표류가 그 여유를 먹으므로 TrackedVertices (프레임 0 대비 + 이어진 변위) 를 쓴다 (selftest 의 한 프레임 기하용)."""
    iv = np.asarray(ideal_vert_frac, float)
    v, _ = min_image(np.asarray(frac_all, float)[np.asarray(atoms, int)] - iv, cell, 0.45 * a)
    return iv @ np.asarray(cell, float) + v


def track_framework(sym, frames, cell, idx=None):
    """골격 원자 (Li 아닌 것) 의 이어진 변위 (프레임 0 기준 · Cartesian · (nF, nAtoms, 3) · Li 줄은 0) 와 골격 무게중심
    표류 (nF, 3). 프레임 사이 이동을 가장 짧은 이미지로 이어 붙인다 — 골격 전체가 표류해도 (Langevin 의 계 질량중심 /
    종 사이 표류 · fixcm 이 없으면 200 ps 에 10 Å 넘게) 이미지가 안 흔들린다. 감싼 궤적 (경계에서 한 칸 점프) 도 같다.
    한 프레임에 가장 짧은 격자 벡터의 STEP_MAX_LMIN 배 넘게 움직인 골격 원자가 있으면 GateStop (G2) — 이어 붙일 수 없다.
    idx 를 주면 그 원자만 따라간다 (sym 없이 · 진단 함수가 꼭짓점 원자만 볼 때)."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    fw = np.where(np.asarray(sym) != "Li")[0] if idx is None else np.unique(np.asarray(idx, int))
    F = np.asarray(frames, float)[:, fw] @ inv
    lim = STEP_MAX_LMIN * shortest_lattice_vector(cell)
    disp = np.zeros((len(F), np.asarray(frames[0]).shape[0], 3))
    acc = np.zeros((len(fw), 3))
    for k in range(1, len(F)):
        v, _ = min_image(F[k] - F[k - 1], cell, lim)
        step = float(np.linalg.norm(v, axis=1).max()) if len(fw) else 0.0
        if step > lim:
            raise GateStop("G2", f"골격 원자가 프레임 {k - 1}→{k} 에 {step:.2f} Å 움직였다 (> {lim:.2f} Å) — 이어 따라갈 수 "
                                 "없다 (저장 간격이 다르거나 골격이 흐른다)", {"failed_at_frame": k})
        acc = acc + v
        disp[k, fw] = acc
    drift = disp[:, fw].mean(axis=1) if len(fw) else np.zeros((len(F), 3))
    return {"disp": disp, "drift": drift, "fw": fw}


def mean_structure(frames, trk):
    """골격 표류를 뺀 시간 평균 위치 (프레임 0 의 골격 무게중심 기준) — 짝짓기 · 라벨 (build_frame) 용. Li 줄은 프레임 0.
    한 프레임 (600–1000 K) 으로 짝지으면 열 잡음에 P–P 이웃 · P 배위 판정이 흔히 멈춘다 (selftest 3b) — 평균은 V0 같은
    정적 구조에 가깝다. 사면체 꼭짓점은 여전히 매 프레임 순간 위치다 (카드 A_형_매기기 ①)."""
    out = np.array(frames[0], float, copy=True)
    fw = trk["fw"]
    rel = trk["disp"][:, fw] - trk["drift"][:, None, :]
    out[fw] = out[fw] + rel.mean(axis=0)
    return out


def continuous_frames(frames, trk):
    """분석 타일링의 입력 (개정 1 Q2): 골격 (Li 아닌 것) = 프레임 0 + 이어진 변위 (원래 셀에서 이어 붙인 위치) · Li = 원래 좌표.
    감싼 궤적에서 골격 원자가 원래 셀 경계를 넘으면 원래 격자 벡터 한 칸을 뛰는데, 늘린 셀에서 그것은 격자 벡터가 아니라
    다른 복사본 자리라 꼭짓점이 틀린 곳으로 간다 — 그래서 골격은 늘리기 전에 이어 붙인다. Li 는 그대로 둔다 (복사본끼리
    자리를 바꿔도 형 · commitment 배정의 형이 같다)."""
    out = np.array(frames, float, copy=True)
    fw = trk["fw"]
    out[:, fw] = out[0][fw][None] + trk["disp"][:, fw]
    return out


def analysis_frames(sym, frames, cell, system, fr, mean, trk, reps):
    """site-analysis 에 넣을 궤적 · 틀. reps = (1, 1, 1) 이면 원래 셀 그대로 (원래 좌표 · 원래 틀). 아니면 (개정 1 Q2)
    골격을 원래 셀에서 이어 붙인 뒤 reps 배로 늘리고 틀을 다시 세운다. 반환 sym_a, frames_a, cell_a, fr_a, trk_a."""
    if tuple(int(x) for x in reps) == (1, 1, 1):
        fr_a = dict(fr)
        fr_a["orig_tet"] = list(range(len(fr["tetrahedra"])))
        fr_a["tile"] = {"reps": [1, 1, 1], "factor": 1}
        return sym, frames, cell, fr_a, trk
    sym_t, frames_t, cell_t, _ = tile_frames(sym, continuous_frames(frames, trk), cell, reps)
    _, _, _, fr_t = tiled_frame(sym, mean, cell, system, reps, fr)
    return sym_t, frames_t, cell_t, fr_t, track_framework(sym_t, frames_t, cell_t)


class TrackedVertices:
    """꼭짓점 묶음 (원자 번호 (..., n) · 이상 꼭짓점 분율 (..., n, 3)) 의 프레임별 순간 위치 (Cartesian) = 이상 꼭짓점 +
    프레임 0 의 이상 대비 변위 (가장 짧은 이미지 · 정적 + 열 ≲ 2 Å) + 그 원자의 이어진 변위 (track_framework)."""

    def __init__(self, frame0, trk, atoms, ideal_vert_frac, cell, a):
        cell = np.asarray(cell, float)
        self.at = np.asarray(atoms, int)
        iv = np.asarray(ideal_vert_frac, float)
        f0 = np.asarray(frame0, float) @ np.linalg.inv(cell)
        d0, _ = min_image(f0[self.at] - iv, cell, 0.45 * a)
        self.base = iv @ cell + d0
        self.disp = trk["disp"]

    def __call__(self, k):
        return self.base + self.disp[k][self.at]


def _vertex_images_differ(sa_vertex_frac, want_cart, cell, atol=1e-4):
    """site-analysis 가 펼친 꼭짓점 (셀 분율 · (T, 4, 3)) 과 틀이 기대하는 꼭짓점 (Cartesian · (T, 4, 3)) 을 꼭짓점 0
    에서 본 벡터로 댄다 (site-analysis 는 펼친 뒤 통째로 셀 단위 이동을 한다). 이미지가 다르면 차가 격자 벡터다.
    다른 사면체 번호 배열을 돌려준다."""
    sa = np.asarray(sa_vertex_frac, float) @ np.asarray(cell, float)
    want = np.asarray(want_cart, float)
    d = (sa - sa[:, :1]) - (want - want[:, :1])
    return np.where(np.abs(d).max(axis=(1, 2)) > atol)[0]


def run_site_analysis(sym, frames, cell, frame, rc, trk=None):
    """site-analysis 1.11.0 다면체 자리 (형 = 라벨) · commitment r_c. 반환: committed, geometric (F, nLi) · −1 = 없음.
    꼭짓점 = 짝지은 음이온 원자 (매 프레임 순간 위치) · reference centre = 이상 사면체 무게중심 (셀 분율).
    꼭짓점 이미지는 site-analysis 자신의 것이다 (처음 · 한 번에 0.3 분율 넘게 움직였을 때 '기준 중심에 가장 가까운 이미지'
    · 그 사이는 이어서 따라감). 그 여유가 열 운동보다 작은 얇은 modelc 셀은 호출 전에 2×2×1 로 늘린다 (개정 1 Q2 ·
    analysis_frames) — 여기서는 이미지를 바꾸지 않는다. 대신 ① 이상 틀을 site-analysis 가 펼친 이미지가 틀의 것인지 (공개
    assign_vertex_coords · vertex_coords · reset) ② 매 프레임 모든 자리의 꼭짓점을 읽어 이 도구가 이어 붙인 위치
    (TrackedVertices) 와 대조한다 — 갈리면 G2 멈춤. trk 를 안 주면 여기서 track_framework 를 돈다."""
    from pymatgen.core import Lattice, Structure
    from site_analysis.atom import Atom
    from site_analysis.polyhedral_site import PolyhedralSite
    from site_analysis.site import Site
    from site_analysis.trajectory import Trajectory

    Site.reset_index()
    sites = [PolyhedralSite(vertex_indices=t["atoms"], label=f"type{t['type']}",
                            reference_center=np.asarray(t["ref_frac"], float)) for t in frame["tetrahedra"]]
    if [st.index for st in sites] != list(range(len(sites))):
        raise G1Stop("site-analysis 자리 번호가 사면체 번호와 다르다")
    li = [int(i) for i in np.where(np.asarray(sym) == "Li")[0]]
    atoms = [Atom(index=i, species_string="Li") for i in li]
    # TrajectoryBuilder.with_existing_sites 는 같은 꼭짓점 원자 묶음을 '중복' 으로 거른다 — 얇은 셀에서는 이미지만 다른
    # 두 사면체가 같은 원자 넷을 가질 수 있어서, Trajectory 를 직접 만들고 공유면을 이상 틀 기하로 찾게 한다.
    traj = Trajectory(sites=sites, atoms=atoms, commitment_radius=rc)
    species = [str(x) for x in sym]
    lat = Lattice(np.asarray(cell, float))
    ref_frac = np.asarray(frames[0], float) @ np.linalg.inv(cell)
    for j, f in frame["ideal_anion_frac_by_atom"].items():         # 공유면은 이상 틀 기하에서 찾는다
        ref_frac[int(j)] = f
    traj.find_shared_faces(Structure(lat, species, ref_frac))
    got = sorted(sorted(fc.site_indices) for fc in traj.shared_faces())
    if got != frame["face_pairs"]:
        raise G1Stop(f"site-analysis 공유면 ({len(got)}) 이 틀의 면 ({len(frame['face_pairs'])}) 과 다르다")
    for t, st in enumerate(sites):                                    # ① site-analysis 가 이상 틀을 펼친 이미지 = 틀
        st.assign_vertex_coords(ref_frac, lat.matrix)
        uw = np.asarray(st.vertex_coords, float)
        st.reset()                                                    # 캐시를 지워 첫 프레임은 처음 보는 것처럼 (삼각형은 둔다)
        want = np.asarray(frame["tetrahedra"][t]["ideal_vert_frac"])
        if not np.allclose((uw - uw[0]) @ cell, (want - want[0]) @ cell, atol=1e-6):
            raise G1Stop(f"site-analysis 가 사면체 {t} 의 꼭짓점을 다른 이미지로 펼쳤다")
    if trk is None:
        trk = track_framework(sym, frames, cell)
    verts = TrackedVertices(frames[0], trk, [t["atoms"] for t in frame["tetrahedra"]],
                            [t["ideal_vert_frac"] for t in frame["tetrahedra"]], cell, frame["a_A"])
    for k, st in enumerate(_structures(sym, frames, cell)):
        try:
            traj.append_timestep(st, t=k)
            sa_v = np.array([s.vertex_coords for s in sites])          # ② 모든 자리를 이 프레임으로
        except (RuntimeError, ValueError) as err:
            raise GateStop("G2", f"site-analysis 가 프레임 {k} 를 못 넘겼다: {err}", {"failed_at_frame": k}) from err
        bad = _vertex_images_differ(sa_v, verts(k), cell)
        if bad.size:                                                  # 대조 — 어긋나면 그 사면체는 카드의 것이 아니다
            raise GateStop("G2", f"site-analysis 가 프레임 {k} 에서 사면체 {bad[:5].tolist()} 의 꼭짓점을 틀과 다른 "
                                 "주기 이미지로 잡았다 (이미지 뒤집힘)",
                           {"failed_at_frame": k, "tetrahedra": bad.tolist()})

    def arr(rows):
        return np.array([[-1 if x is None else int(x) for x in row] for row in rows], int)

    return arr(traj.atoms_trajectory), arr(traj.geometric_trajectory)


def type_fractions(assign, ttype):
    """Li-프레임 배정 (−1 = 없음) → 형별 개수 (0–5) 와 분모 (전체 Li-프레임)."""
    assign = np.asarray(assign)
    tot = int(assign.size)
    ok = assign[assign >= 0]
    cnt = np.bincount(np.asarray(ttype)[ok], minlength=6) if ok.size else np.zeros(6, int)
    return [int(x) for x in cnt], tot


def li_overlap(sym, frames, cell, frame, trk):
    """개정 1 Q3: 한 Li-프레임이 사면체 둘 이상에 동시에 든 몫 (G2 에서 0 이어야 한다). 이 도구 자신의 기하로 잰다 —
    순간 꼭짓점 (TrackedVertices · 원래 셀) · Li 의 이미지 전부 (pairs_within · 그 프레임 가장 먼 꼭짓점–무게중심 거리 안) ·
    엄격 내부 (무게중심 좌표 모두 > INSIDE_EPS · 면 위의 점은 어느 쪽에도 안 센다 — 빈틈 쪽은 G2 배정률이 잰다)."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    li = np.where(np.asarray(sym) == "Li")[0]
    at = [t["atoms"] for t in frame["tetrahedra"]]
    iv = [t["ideal_vert_frac"] for t in frame["tetrahedra"]]
    verts = TrackedVertices(frames[0], trk, at, iv, cell, frame["a_A"])
    n2, first, tot = 0, [], int(len(frames) * len(li))
    for k in range(len(frames)):
        if not len(li):
            break
        X = verts(k)                                                   # (T, 4, 3)
        cen = X.mean(axis=1)
        R = float(np.linalg.norm(X - cen[:, None, :], axis=-1).max()) + 1e-6
        ia, ib, _, v, _ = pairs_within(np.asarray(frames[k], float)[li] @ inv, cen @ inv, cell, R)
        if not len(ia):
            continue
        P = cen[ib] - v                                                # 그 무게중심 이미지 옆의 Li (사면체 좌표계로)
        A = np.transpose(X[ib, 1:] - X[ib, :1], (0, 2, 1))
        lam = np.linalg.solve(A, (P - X[ib, 0])[..., None])[..., 0]
        lam = np.concatenate([1.0 - lam.sum(axis=1, keepdims=True), lam], axis=1)
        inside = np.all(lam > INSIDE_EPS, axis=1)
        per = np.bincount(ia[inside], minlength=len(li))
        m2 = np.where(per >= 2)[0]
        n2 += int(len(m2))
        for j in m2[: max(0, 10 - len(first))]:
            first.append([int(k), int(li[j]), int(per[j])])
    return {"li_frames_in_2plus": n2, "total": tot, "fraction": (n2 / tot) if tot else 0.0, "first": first,
            "measured_on": "이 도구의 기하 (순간 꼭짓점 · Li 이미지 전부 · 엄격 내부)"}


def g2_gate(geometric, overlap):
    """G2: 배정된 Li-프레임 ≥ 99.9 % — **기하 배정** (그 프레임에 Li 가 실제로 든 사면체) 으로 잰다 — 그리고 (개정 1 Q3)
    사면체 둘 이상에 동시에 든 Li-프레임 = 0. commitment 배정은 마지막 자리를 들고 가서 빈틈을 숨긴다 (카드 §3 빈틈)."""
    g = np.asarray(geometric)
    n_ok, tot = int((g >= 0).sum()), int(g.size)
    frac = Fraction(n_ok, tot) if tot else Fraction(0)
    n2 = int(overlap["li_frames_in_2plus"])
    return {"pass": bool(tot and frac >= G2_MIN and n2 <= G2_OVERLAP_MAX), "assigned": n_ok, "total": tot,
            "fraction": float(frac), "threshold": float(G2_MIN), "overlap": overlap, "overlap_max": G2_OVERLAP_MAX,
            "measured_on": "geometric (site-analysis geometric_trajectory) + 겹침 (이 도구의 기하)"}


def g3_gate(committed_by_rc, geometric, ttype):
    """G3: 형 0 (PS₄ 안) 점유 = 0 — r_c 셋의 commitment 배정과 기하 배정 **모두**에서 0 이어야 한다."""
    t = np.asarray(ttype)
    vals = {}
    for rc, c in committed_by_rc.items():
        c = np.asarray(c)
        vals[f"committed_rc_{rc}"] = int(((c >= 0) & (t[np.clip(c, 0, None)] == 0)).sum())
    g = np.asarray(geometric)
    vals["geometric"] = int(((g >= 0) & (t[np.clip(g, 0, None)] == 0)).sum())
    return {"pass": all(v == 0 for v in vals.values()), "type0_li_frames": vals}


def g4_gate(committed_main, ttype, n_half):
    """G4: 같은 런의 앞 반 · 뒤 반 (프레임 [0, n_half) · [n_half, 2 n_half) — 이어진 시간 구간) 의 p_5 · p_2 차 ≤ 0.05.
    반의 길이는 온도마다 다르다 (개정 1 Q7: 600 K 100 ps · 800 / 1000 K 50 ps)."""
    c = np.asarray(committed_main)
    if c.shape[0] != 2 * n_half:
        raise ValueError(f"G4 반쪽 {n_half} 프레임 × 2 ≠ 궤적 {c.shape[0]} 프레임")
    halves = []
    for part in (c[:n_half], c[n_half:]):
        cnt, tot = type_fractions(part, ttype)
        halves.append({k: Fraction(cnt[k], tot) for k in (5, 2)})
    d5, d2 = abs(halves[0][5] - halves[1][5]), abs(halves[0][2] - halves[1][2])
    return {"pass": bool(d5 <= G4_MAX and d2 <= G4_MAX),
            "p5_halves": [float(h[5]) for h in halves], "p2_halves": [float(h[2]) for h in halves],
            "dp5": float(d5), "dp2": float(d2), "threshold": float(G4_MAX)}


def g1b_gate(sym, frames, cell, fr, trk, mean):
    """개정 1 Q1 G1b — 골격 (P · S · Cl) 원자마다 프레임별 '표류 뺀 이어진 위치 − 짝지은 시간 평균 위치 (짝짓기와 같은 평균
    구조)' 의 최대 ≤ 1.5 Å · 16e S 의 가장 가까운 이상 16e 자리 = 늘 제 짝 (바뀜 = PS₄ 회전 · 0 이어야) · 자유 음이온
    (4a · 4d) 의 가장 가까운 자유 자리 종류 = 늘 제 라벨 (4a ↔ 4d 바꿈 0). pass 는 셋 다. 멈춤은 호출자가 한다."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    fw = np.asarray(trk["fw"], int)
    Y = np.asarray(frames[0], float)[fw][None, :, :] + trk["disp"][:, fw] - trk["drift"][:, None, :]
    M = np.asarray(mean, float)[fw]
    d = np.linalg.norm(Y - M[None], axis=-1)                          # (nF, nfw)
    kw, jw = np.unravel_index(int(np.argmax(d)), d.shape)
    col = {int(a): c for c, a in enumerate(fw)}
    lab = {int(a): v for a, v in fr["labels"]["by_atom"].items()}
    ideal = {int(a): np.asarray(f, float) for a, f in fr["ideal_anion_frac_by_atom"].items()}

    def nearest(atoms):                                               # (nF, n) — 같은 묶음 이상 자리 중 가장 가까운 것
        S = np.array([ideal[a] for a in atoms])
        out = np.empty((len(Y), len(atoms)), int)
        for k0 in range(0, len(Y), 64):
            F = Y[k0:k0 + 64][:, [col[a] for a in atoms]] @ inv
            v, _ = min_image(F[:, :, None, :] - S[None, None, :, :], cell, 0.6 * fr["a_A"])
            out[k0:k0 + 64] = np.einsum("...k,...k->...", v, v).argmin(axis=-1)
        return out

    s16 = sorted(a for a, v in lab.items() if v == "16e")
    n16 = nearest(s16)
    own16 = np.arange(len(s16))
    sw16 = int((n16[0] != own16).sum() + (n16[1:] != n16[:-1]).sum())
    off16 = int((n16 != own16[None, :]).sum())
    free = sorted(a for a, v in lab.items() if v in ("4a", "4d"))
    nfr = nearest(free)
    cls_free = np.array([lab[a] for a in free])
    swap = int((cls_free[nfr] != cls_free[None, :]).sum())
    offf = int((nfr != np.arange(len(free))[None, :]).sum())
    sp = np.asarray(sym)[fw]
    dmax = float(d.max()) if d.size else 0.0
    over = d > G1B_MAX_A                                               # 진단: 넘은 원자-프레임 (판정은 최대값 하나로)
    longest = 0
    for j in np.where(over.any(axis=0))[0]:
        cur = 0
        for v in over[:, j]:
            cur = cur + 1 if v else 0
            longest = max(longest, cur)
    return {"pass": bool(dmax <= G1B_MAX_A and sw16 == 0 and swap == 0),
            "max_dist_A": dmax, "threshold_A": G1B_MAX_A, "worst_atom": int(fw[jw]) if d.size else None,
            "worst_frame": int(kw) if d.size else None,
            "over_threshold": {"atom_frames": int(over.sum()), "atoms": int(over.any(axis=0).sum()),
                               "longest_run_frames": int(longest),
                               "note": "진단 (판정 아님) — 여러 원자가 한 프레임씩 넘으면 열 진동 꼬리 쪽 · 한 원자가 여러 프레임 "
                                       "이어서 넘으면 홉 · PS₄ 회전 쪽"},
            "per_species_max_A": {e: float(d[:, sp == e].max()) for e in sorted(set(sp.tolist()))},
            "S16e_nearest_switches": sw16, "S16e_li_frames_off_pair": off16,
            "free_4a4d_class_swaps": swap, "free_frames_off_pair": offf,
            "reference": "골격 표류를 뺀 이어진 위치 vs 짝지은 시간 평균 (짝짓기와 같은 평균 구조) · 이상 자리 = 짝지은 틀"}


def q24_labels(sym, frames, cell, frame, radii, trk=None):
    """프레임 · Li 마다 r 안의 가장 가까운 24g 면 번호 (−1 = 없음) — {r: (nF, nLi) 정수 배열}. 24g 위치 = 형 5 쌍 공유면
    (순간 음이온 위치) 의 무게중심 (표류 따라감)."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    li = np.where(np.asarray(sym) == "Li")[0]
    if trk is None:
        trk = track_framework(sym, frames, cell)
    verts = TrackedVertices(frames[0], trk, [f["atoms"] for f in frame["faces_24g"]],
                            [f["ideal_vert_frac"] for f in frame["faces_24g"]], cell, frame["a_A"])
    rmax = max(radii)
    nF, nL = len(frames), len(li)
    near = np.full((nF, nL), -1)
    dist = np.full((nF, nL), np.inf)
    for t, p in enumerate(frames):
        fr = np.asarray(p, float) @ inv
        cen = verts(t).mean(axis=1) @ inv                              # 순간 꼭짓점 무게중심 (분율 · 표류 따라감)
        d, _ = min_image(fr[li][:, None, :] - cen[None, :, :], cell, rmax)
        r = np.linalg.norm(d, axis=-1)
        k = r.argmin(axis=1)
        near[t], dist[t] = k, r[np.arange(nL), k]
    return {rr: np.where(dist <= rr, near, -1) for rr in radii}


def stay_mask(lab, min_stay):
    """같은 24g 에 연속 min_stay 프레임 이상 머문 Li-프레임 (bool · lab 과 같은 모양). min_stay 1 = 스파이크 포함."""
    lab = np.asarray(lab)
    nF = lab.shape[0]
    keep = np.zeros(lab.shape, bool)
    for j in range(lab.shape[1]):
        col = lab[:, j]
        t = 0
        while t < nF:
            if col[t] < 0:
                t += 1
                continue
            u = t
            while u + 1 < nF and col[u + 1] == col[t]:
                u += 1
            if u - t + 1 >= min_stay:
                keep[t:u + 1, j] = True
            t = u + 1
    return keep


def q24(sym, frames, cell, frame, radii, min_stay=MIN_STAY_FRAMES, trk=None):
    """24g 근방 체류: Li 가 형 5 쌍 공유면 (순간 음이온 위치) 중심에서 r 안에 **같은 24g 에 연속 min_stay 프레임 이상**
    있었던 Li-프레임 / 전체 Li-프레임. 반환 {r: (남긴 Li-프레임, 전체 Li-프레임)}."""
    lab = q24_labels(sym, frames, cell, frame, radii, trk=trk)
    return {rr: (int(stay_mask(lab[rr], min_stay).sum()), int(lab[rr].size)) for rr in radii}


def q_key(r, m):
    return f"r{r:g}_n{int(m)}"


def d_48h_24g(frame, cell):
    """개정 1 Q4: 셀마다 48h–24g 거리 (Å) — 이상 틀에서 형 5 사면체 무게중심 (48h) 과 그 공유면 (24g) 중심 사이."""
    cell = np.asarray(cell, float)
    tets = frame["tetrahedra"]
    ds = []
    for f in frame["faces_24g"]:
        fc = np.asarray(f["ref_frac"], float)
        for t in f["tets"]:
            v, _ = min_image(np.asarray(tets[t]["ref_frac"], float) - fc, cell, 0.6 * frame["a_A"])
            ds.append(float(np.linalg.norm(v)))
    return {"min": min(ds), "max": max(ds), "mean": float(np.mean(ds)), "n": len(ds),
            "ideal_over_a": math.sqrt(2) / 16, "a_A": frame["a_A"],
            "note": "이상 틀 (그 계의 셀 · 격자상수) 의 형 5 무게중심 ↔ 공유면 중심 — r 0.7 Å 구가 48h 우물과 겹치는지 보는 잣대"}


# ═══════════════════════════════════════════ 궤적 읽기 · 기록 ══════════════════════════════════════════════════
def _species_per_frame(path):
    """프레임마다 원소 열 — read_traj 는 첫 프레임 원소만 돌려주므로 순서가 바뀌면 조용히 틀린다. 따로 본다.
    머리줄도 여기서 본다: read_traj 는 열 이름을 안 묻고 1–3 열을 좌표로 읽는다 (species 다음 pos 여야 맞다)."""
    seqs = []
    with open(path) as fh:
        while True:
            head = fh.readline()
            if not head:
                break
            if not head.strip():
                continue
            n = int(head.split()[0])
            com = fh.readline()
            if "Properties=species:S:1:pos:R:3" not in com:
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 의 Properties 가 species:S:1:pos:R:3 로 시작하지 않는다")
            if 'Lattice="' not in com:
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 에 Lattice= 가 없다 — 셀을 모른다")
            rows = [fh.readline() for _ in range(n)]
            if any(not r.strip() for r in rows):
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 이 잘렸다 (원자 줄 {n} 개가 다 있지 않다)")
            seqs.append(tuple(r.split()[0] for r in rows))
    return seqs


def read_trajectory(path):
    seqs = _species_per_frame(path)                                   # 머리줄 · 잘림 · 원소 순서를 먼저 본다
    sym, pos, cells = read_traj(str(path))
    if len(seqs) != len(pos) or any(s != tuple(sym) for s in seqs):
        raise SystemExit(f"⛔ {path}: 프레임마다 원자 순서 · 수가 같지 않다 — 이 도구는 못 다룬다")
    if not np.allclose(cells, cells[0], atol=1e-8):
        raise SystemExit(f"⛔ {path}: 셀이 프레임마다 다르다 (NPT?) — 이 도구는 NVT 궤적만 다룬다")
    if not np.all(np.isfinite(pos)):
        raise SystemExit(f"⛔ {path}: 좌표에 NaN/inf 가 있다")
    return sym, pos, cells[0]


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args, repo=None):
    try:
        return subprocess.run(["git", "-C", str(repo or HERE), *args], capture_output=True, text=True, timeout=20,
                              check=True).stdout.strip()
    except Exception:                                                 # noqa: BLE001 — git 이 없으면 기록만 비운다
        return None


def tool_record():
    me, dep = Path(__file__).resolve(), Path(_ajs.__file__).resolve()
    dirty = _git("status", "--porcelain", "--", str(me), str(dep))
    return {"path": str(me), "sha256": _sha256(me), "git_head": _git("rev-parse", "HEAD"),
            "git_last_commit_for_tool": _git("log", "-1", "--format=%H", "--", str(me)) or None,
            "git_dirty": None if dirty is None else bool(dirty),
            "reader": {"path": str(dep), "sha256": _sha256(dep), "function": "aimd_jump_stats.read_traj"}}


def card_amend_keys(card):
    """카드의 '⏩_개정' 키 (순서대로)."""
    return tuple(k for k in card if k.startswith("⏩_개정"))


def ledger_amends(items):
    """결정 원장에서 원 결정을 고치는 (amends 에 원 결정 id 가 든) 결정 id (원장 순서대로)."""
    out = []
    for d in items:
        if not isinstance(d, dict):
            continue
        a = d.get("amends")
        if DECISION_ID in ([a] if isinstance(a, str) else (a or [])):
            out.append(d.get("id"))
    return tuple(out)


def decision_states(path=None):
    """결정 원장에서 원 결정 · 개정 1 의 상태 (기록용 · 게이트 아님). 못 읽으면 None."""
    p = Path(path) if path else REPO / "db/governance/decisions.json"
    try:
        items = json.loads(p.read_text(encoding="utf-8"))
        items = items.get("decisions", items) if isinstance(items, dict) else items
        st = {d.get("id"): d.get("decision_state") for d in items if isinstance(d, dict)}
    except Exception:                                                 # noqa: BLE001
        return {DECISION_ID: None, AMEND_ID: None}
    return {DECISION_ID: st.get(DECISION_ID), AMEND_ID: st.get(AMEND_ID)}


RUNNER_FIXED = {"--equilib_ps": ("equilib_ps", float), "--timestep_fs": ("dt_fs", float), "--friction": ("friction", float),
                "--save_fs": ("save_fs", float), "--uma_model": ("uma_model", str), "--uma_task": ("uma_task", str),
                "--disorder_levels": ("disorder_levels", str), "--n_configs": ("n_configs", str)}


def parse_runner(text):
    """run_highT_reseed.sh 글에서 드라이버 줄 (python3 "$DRIVER" … 이어진 줄) 의 고정값과 V0 표를 읽는다.
    드라이버 줄이 정확히 하나가 아니면 ok False. 값이 셸 변수 ($…) 면 None (고정값이 아니다)."""
    lines = text.splitlines()
    starts = [i for i, ln in enumerate(lines) if ln.strip().startswith("python3") and '"$DRIVER"' in ln]
    if len(starts) != 1:
        return {"ok": False, "why": f"드라이버 줄 (python3 \"$DRIVER\") 이 {len(starts)} 개", "fixed": {}, "v0": {}}
    i, buf = starts[0], []
    while i < len(lines):
        ln = lines[i].rstrip()
        buf.append(ln[:-1].strip() if ln.endswith("\\") else ln.strip())
        if not ln.endswith("\\"):
            break
        i += 1
    toks = " ".join(buf).split()
    fixed = {}
    for flag, (key, typ) in RUNNER_FIXED.items():
        at = [j for j, t in enumerate(toks) if t == flag]
        raw = toks[at[0] + 1] if len(at) == 1 and at[0] + 1 < len(toks) else None
        if raw is None or raw.startswith("$") or raw.startswith("-"):
            fixed[key] = None
        else:
            try:
                fixed[key] = typ(raw)
            except ValueError:
                fixed[key] = None
    fixed["save_traj"] = "--save_traj" in toks
    v0 = dict(re.findall(r"^V0\[(\w+)\]=\$REPO/db/structures/(\S+)", text, re.M))
    return {"ok": True, "fixed": fixed, "v0": v0, "driver_line": " ".join(buf)}


def runner_record(commit, repo=None):
    """--runner_commit 의 tools/modelc_v3/run_highT_reseed.sh 를 git 에서 읽는다 → 커밋 (전체 sha) · 파일 sha256 · 고정값.
    못 읽으면 found False 와 까닭 (옛 런은 그러면 제외 · 새 런은 '못 봄' 으로 적는다)."""
    if not commit:
        return {"found": False, "commit_given": commit, "why": "--runner_commit 을 안 줬다"}
    full = _git("rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}", repo=repo)
    if not full:
        return {"found": False, "commit_given": commit, "why": "git 이 그 커밋을 모른다 (저장소 밖 · 얕은 클론?)"}
    try:
        blob = subprocess.run(["git", "-C", str(repo or HERE), "show", f"{full}:{RUNNER_REL}"], capture_output=True,
                              timeout=20, check=True).stdout
    except Exception:                                                 # noqa: BLE001
        return {"found": False, "commit_given": commit, "commit": full, "why": f"그 커밋에 {RUNNER_REL} 가 없다"}
    p = parse_runner(blob.decode("utf-8", errors="replace"))
    return {"found": True, "commit_given": commit, "commit": full, "path": RUNNER_REL,
            "sha256": hashlib.sha256(blob).hexdigest(), **p}


def _frame_summary(fr):
    """기록용 틀 요약 — 원자별 라벨 · 사면체 (형 · 꼭짓점 원자) · 24g 면 원자까지 (감사용 · 좌표는 뺀다)."""
    return {k: fr[k] for k in ("G1", "n_fu", "a_A", "orientation_s", "cell_in_cubic_units", "cell_halfint_max_dev",
                               "pairing", "tiling", "labels")} | {
        "tetrahedra": [{"type": t["type"], "atoms": t["atoms"]} for t in fr["tetrahedra"]],
        "faces_24g": [{"atoms": f["atoms"], "tets": f["tets"]} for f in fr["faces_24g"]]}


def inverted_tetrahedra(frames, cell, frame, trk=None):
    """진단 (게이트 아님): 프레임마다 순간 꼭짓점으로 뒤집힌 (부호가 이상 틀과 반대인) 사면체 수.
    뒤집히면 분할이 겹침 + 빈틈이 된다 — 겹침에 Li 가 들면 G2 겹침 (li_overlap) 이 잡는다. 이 수는 따로 적는다."""
    cell = np.asarray(cell, float)
    at = np.array([t["atoms"] for t in frame["tetrahedra"]], int)                 # (T, 4)
    iv = np.array([t["ideal_vert_frac"] for t in frame["tetrahedra"]], float)     # (T, 4, 3)
    X0 = iv @ cell
    s0 = np.sign(np.linalg.det(X0[:, 1:] - X0[:, :1]))
    if trk is None:
        trk = track_framework(None, frames, cell, idx=at.ravel())
    verts = TrackedVertices(frames[0], trk, at, iv, cell, frame["a_A"])
    per = []
    for k in range(len(frames)):
        X = verts(k)
        per.append(int((np.sign(np.linalg.det(X[:, 1:] - X[:, :1])) != s0).sum()))
    per = np.array(per)
    return {"tet_frames_inverted": int(per.sum()), "frames_with_any": int((per > 0).sum()), "n_frames": len(per),
            "note": "진단 · 게이트 아님 — 뒤집힌 사면체에 Li 가 겹쳐 들면 G2 겹침이 멈춘다"}


def stop_gates(committed, geometric, ttype, overlap):
    """G2 (기하 배정률 + 겹침 0) · G3 (형 0 점유) — 못 지나면 GateStop (판독 금지). 지나면 두 게이트 값."""
    g2 = g2_gate(geometric, overlap)
    if not g2["pass"]:
        bad = np.argwhere(np.asarray(geometric) < 0)[:10].tolist()
        raise GateStop("G2", f"G2: 배정된 Li-프레임 {g2['assigned']}/{g2['total']} = {g2['fraction']:.5f} (≥ 99.9 % 여야) · "
                             f"사면체 둘 이상에 든 Li-프레임 {overlap['li_frames_in_2plus']} (0 이어야)",
                       {"G2": g2, "first_unassigned_frame_li": bad})
    g3 = g3_gate(committed, geometric, ttype)
    if not g3["pass"]:
        raise GateStop("G3", f"G3: 형 0 (PS₄ 안) 점유가 0 이 아니다 {g3['type0_li_frames']} — 정의 오류", {"G3": g3})
    return g2, g3


def _num(x):
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def _int(x):
    try:
        return None if x is None else int(x)
    except (TypeError, ValueError):
        return None


def card_settings_check(system, traj_path, n_frames, sidecar, run_meta_T, run_meta_S, runner):
    """카드 1b MD 줄 · §6 · 개정 1 Q5 (사용자 결정 12-01) · Q7 (온도별 생산 길이) 을 런 기록과 댄다.
    sidecar = 궤적 옆 aimd_results.json · run_meta_T = 궤적 옆 run_meta.json (러너가 호출마다 남긴 사본) · run_meta_S =
    세 단계 위 run_meta.json (드라이버 배치 <OUT>/s<N>/d0.00_cfg0/T<K>/ · 호출마다 덮어씀) · runner = runner_record().
    출처 (provenance): 'run_meta' (새 런 · 그 run_meta 가 이 런의 호출 기록일 때) · PRE_RUN_META (modelc 옛 런 · run_meta 가
    아무 데도 없을 때) · None (기록을 이 런에 붙일 수 없다 → 제외). mismatches 가 하나라도 있으면 excluded ·
    unverified (못 봄) 는 빼지 않는다 · unlogged = 드라이버가 원래 안 남기는 항목. halves_ok = G4 의 반이 정의되는가."""
    mis, unv, seen = [], [], {}

    def cmp(key, have, want, src, ok=None, must=False):
        seen[key] = {"have": have, "want": want, "source": src}
        if have is None:
            if must:
                mis.append(f"{key} 기록 없음 ({src}) — 남아야 할 항목이라 제외 (개정 1 Q5)")
            else:
                unv.append(f"{key} ({src})")
        elif not (ok(have) if ok else have == want):
            mis.append(f"{key} = {have} ≠ 카드 {want} ({src})")

    p = Path(traj_path)
    sc = sidecar if sidecar is not None else {}
    ssrc = "aimd_results.json" if sidecar is not None else "aimd_results.json 없음"
    t_dir = int(p.parent.name[1:]) if p.parent.name[:1] == "T" and p.parent.name[1:].isdigit() else None
    s_nm = p.parent.parent.parent.name
    s_dir = int(s_nm[1:]) if s_nm[:1] == "s" and s_nm[1:].isdigit() else None
    T = _num(sc.get("T_K"))
    cmp("T_K", T, list(CARD_T_K), ssrc, ok=lambda v: v in CARD_T_K, must=True)
    if T is not None and t_dir is not None and float(t_dir) != T:
        mis.append(f"T_K: 경로 T{t_dir} ≠ aimd_results.json {T:g}")
    if t_dir is None:
        unv.append("T_K 경로 대조 (경로가 T<K> 가 아니다)")
    Tk = int(T) if (T is not None and T in CARD_T_K) else None
    want_prod, want_frames = CARD_PROD_PS.get(Tk), CARD_FRAMES.get(Tk)
    cmp("save_fs", _num(sc.get("save_fs")), CARD_SAVE_FS, ssrc, must=True)
    cmp("dt_fs", _num(sc.get("dt_fs")), CARD_DT_FS, ssrc, must=True)
    cmp("prod_ps", _num(sc.get("prod_ps")), want_prod, ssrc, must=True)
    cmp("n_frames", int(n_frames), want_frames, "traj.xyz")
    cfg = p.parent.parent.name
    if cfg[:1] == "d" and "_cfg" in cfg:
        cmp("disorder_cfg_dir", cfg, CARD_CFG_DIR, "경로 d<무질서>_cfg<번호>")
    else:
        cmp("disorder_cfg_dir", None, CARD_CFG_DIR, "경로가 드라이버 배치가 아니다")

    # ── 출처 (개정 1 Q5) ───────────────────────────────────────────────────────────────────────────────────
    rm, rm_src, rm_note = None, None, None
    cand, src = ((run_meta_T, "T<K>/run_meta.json (러너가 호출마다 남긴 사본)") if run_meta_T is not None else
                 (run_meta_S, "s<N>/run_meta.json") if run_meta_S is not None else (None, None))
    if cand is not None:
        temps = [_num(x) for x in (cand.get("temperatures") or [])]
        if T is not None and T in temps and _num(cand.get("prod_ps")) == _num(sc.get("prod_ps")):
            rm, rm_src = cand, src
        else:
            rm_note = (f"run_meta: {src} 이 이 런의 드라이버 호출 기록이 아니다 — temperatures {cand.get('temperatures')} · "
                       f"prod_ps {cand.get('prod_ps')} (이 런 T {T} · aimd_results prod_ps {sc.get('prod_ps')})")
            mis.append(rm_note)
    if rm is not None:
        prov = "run_meta"
    elif cand is None and system == "modelc":
        prov = PRE_RUN_META
    else:
        prov = None
        if cand is None:
            mis.append("run_meta: 기록 없음 — modelc 가 아닌 계는 옛 런으로 보지 않는다 (새 런은 시드 · 평형이 남아야 한다)")
    runner = runner or {}
    rfx = runner.get("fixed") or {}
    if prov == "run_meta":
        cmp("seed", _int(rm.get("seed")), list(CARD_SEEDS), rm_src, ok=lambda v: v in CARD_SEEDS, must=True)
        if _int(rm.get("seed")) is not None and s_dir is not None and _int(rm.get("seed")) != s_dir:
            mis.append(f"seed: 경로 s{s_dir} ≠ run_meta.json {rm.get('seed')}")
        if s_dir is None:
            unv.append("seed 경로 대조 (경로가 s<N> 가 아니다)")
        cmp("equilib_ps", _num(rm.get("equilib_ps")), CARD_EQUIL_PS, rm_src, must=True)
        cmp("run_meta.prod_ps", _num(rm.get("prod_ps")), want_prod, rm_src)
        sup = rm.get("supercell")
        cmp("supercell", None if sup is None else [int(x) for x in sup], [1, 1, 1], rm_src)
        cmp("uma_model", rm.get("uma_model"), CARD_UMA, rm_src)
        cmp("label", rm.get("label"), system, rm_src)
        v0 = rm.get("v0_xyz")
        cmp("v0_xyz", None if v0 is None else Path(str(v0)).name, CARD_SYSTEMS[system]["v0"], rm_src)
        unlogged = {"friction": "unlogged", "uma_task": "unlogged", "thermostat": "unlogged",
                    "note": "드라이버가 파일에 안 남긴다 — 러너 sha · 커밋만 적는다 (개정 1 Q5 새 런 · 검증 아님)"}
        if not runner.get("found"):
            unv.append(f"runner: 러너 sha · 커밋을 못 읽었다 ({runner.get('why')})")
    elif prov == PRE_RUN_META:
        cmp("seed", s_dir, list(CARD_SEEDS), "경로 s<N> (옛 런 · 개정 1 Q5)", ok=lambda v: v in CARD_SEEDS, must=True)
        rsrc = f"러너 {RUNNER_REL} @ {str(runner.get('commit'))[:12]} (개정 1 Q5 옛 런)"
        if not (runner.get("found") and runner.get("ok")):
            mis.append(f"runner: 러너 git 판을 못 읽었다 ({runner.get('why')}) — 옛 런의 평형 · friction · UMA 판은 그 판에서만 온다")
        else:
            for key, want in (("equilib_ps", CARD_EQUIL_PS), ("friction", CARD_FRICTION), ("uma_model", CARD_UMA),
                              ("uma_task", CARD_UMA_TASK)):
                cmp(key, rfx.get(key), want, rsrc, must=True)
            for key, want in (("dt_fs", CARD_DT_FS), ("save_fs", CARD_SAVE_FS), ("disorder_levels", "0.0"),
                              ("n_configs", "1"), ("save_traj", True)):
                cmp(f"runner.{key}", rfx.get(key), want, rsrc, must=True)
            cmp("runner.v0", (runner.get("v0") or {}).get(system), CARD_SYSTEMS[system]["v0"], rsrc, must=True)
        unlogged = {"thermostat": "unlogged (드라이버가 Langevin 을 고정 · 파일에 안 남긴다)"}
    else:
        for key, want in (("seed", list(CARD_SEEDS)), ("equilib_ps", CARD_EQUIL_PS)):
            cmp(key, None, want, "이 런의 run_meta.json 없음", must=True)
        unlogged = {}
    halves = (_num(sc.get("save_fs")) == CARD_SAVE_FS) and want_frames is not None and int(n_frames) == want_frames
    return {"match": not mis, "provenance": prov, "mismatches": mis, "unverified": unv, "checked": seen,
            "unlogged": unlogged, "halves_ok": bool(halves),
            "expected": {"T_K": Tk, "prod_ps": want_prod, "n_frames": want_frames,
                         "G4_half_ps": None if want_prod is None else want_prod / 2},
            "run_meta_source": rm_src, "run_meta_note": rm_note,
            "runner": {k: runner.get(k) for k in ("found", "commit_given", "commit", "path", "sha256", "ok", "why",
                                                  "fixed", "v0")}}


def g0_gate(selftest_n, tool):
    """G0 (카드): selftest 통과 (음성 포함) + 도구 결과 전 커밋 (sha 를 결과에). selftest_n = 통과 수 (건너뛰면 None).
    tool = tool_record() — git 이 깨끗하다 (False) 고 말하고 도구 커밋이 있어야 통과 (git 을 못 읽으면 못 지남)."""
    why = []
    if selftest_n is None:
        why.append("selftest 건너뜀 (--skip_selftest)")
    dirty = tool.get("git_dirty")
    if dirty is None:
        why.append("git 으로 도구 · 리더의 커밋 상태를 못 읽었다 (저장소 밖 사본?)")
    elif dirty:
        why.append("도구 · 리더 파일에 커밋 안 된 변경이 있다 (결과 전 커밋이 아니다)")
    if not tool.get("git_last_commit_for_tool"):
        why.append("도구 커밋이 없다")
    return {"pass": not why, "selftest": "건너뜀" if selftest_n is None else f"PASS ({selftest_n})",
            "tool_sha256": tool.get("sha256"), "tool_commit": tool.get("git_last_commit_for_tool"), "why_not": why}


def run_status(g0, settings, g4):
    """런 상태를 한 곳에서 정한다 (G1 · G1b · G2 · G3 멈춤은 그 전에 STOP_*). 값은 어느 경우에도 기록에 남는다."""
    if not g0["pass"]:
        return "excluded — G0 못 지남 (" + " · ".join(g0["why_not"]) + ") · 값은 기록 · 비교에서 뺀다"
    if not settings["match"]:
        return "excluded — 카드 설정과 다른 궤적 (카드 §6 · 개정 1 Q5 · card_settings.mismatches · 값은 기록 · 비교에서 뺀다)"
    if not g4["pass"]:
        return "not_converged — G4 못 지남 (수렴 안 됨 · 값은 기록 · 비교에서 뺀다)"
    tail = (f" · 기록으로 못 본 설정 {len(settings['unverified'])} 개 (card_settings.unverified)"
            if settings["unverified"] else "")
    return f"ok — G0–G4 · G1b 통과 (설정 출처 {settings['provenance']}) · G5 · G6 은 readout" + tail


def _halves(n):
    """앞 · 뒤 반의 프레임 구간 (n 이 홀수면 None — 반이 정의되지 않는다)."""
    return None if n % 2 else (slice(0, n // 2), slice(n // 2, n))


def analyse(sym, frames, cell, system, rcs=RC_ALL, radii=R24_ALL, tile=None, save_fs=CARD_SAVE_FS):
    """occupancy 의 계산 몸통 (selftest 도 이걸 부른다). G1 · G1b · G2 · G3 가 멈추면 G1Stop · GateStop.
    tile = site-analysis 용 분석 타일링 (None 이면 계 기본값 ANALYSIS_TILE · 계를 안 주면 (1, 1, 1))."""
    reps = tuple(int(x) for x in (tile if tile is not None else ANALYSIS_TILE.get(system, (1, 1, 1))))
    trk = track_framework(sym, frames, cell)                            # 골격 이어진 변위 (표류 · 감김에 안 흔들린다)
    mean = mean_structure(frames, trk)
    fr = build_frame(sym, mean, cell, system)                          # 짝짓기 · 라벨은 표류 뺀 시간 평균 구조로
    fr["pairing"]["reference"] = f"골격 표류를 뺀 {len(frames)} 프레임 평균 구조 (꼭짓점은 매 프레임 순간 위치)"
    try:
        g1b = g1b_gate(sym, frames, cell, fr, trk, mean)
        if not g1b["pass"]:
            raise GateStop("G1b", f"G1b: 골격 원자 최대 거리 {g1b['max_dist_A']:.3f} Å (≤ {G1B_MAX_A} Å 여야 · 넘은 원자-프레임 "
                                  f"{g1b['over_threshold']['atom_frames']}) · 16e 자리 바뀜 {g1b['S16e_nearest_switches']} · "
                                  f"4a ↔ 4d 바꿈 {g1b['free_4a4d_class_swaps']} (0 이어야) — 형 매기기가 정의되지 않는다",
                           {"G1b": g1b})
        sym_a, frames_a, cell_a, fr_a, trk_a = analysis_frames(sym, frames, cell, system, fr, mean, trk, reps)
        ttype = [t["type"] for t in fr_a["tetrahedra"]]
        committed, geometric = {}, None
        for rc in rcs:
            c, g = run_site_analysis(sym_a, frames_a, cell_a, fr_a, rc, trk=trk_a)
            if geometric is not None and not np.array_equal(g, geometric):
                raise GateStop("G2", "r_c 만 바꿨는데 기하 배정이 달라졌다 — site-analysis 실행이 결정적이지 않다")
            committed[rc], geometric = c, g
        ov = li_overlap(sym, frames, cell, fr, trk)
        g2, g3 = stop_gates(committed, geometric, ttype, ov)
    except GateStop as err:                                           # 원인 찾기용 — G1 을 지난 틀은 같이 남긴다
        err.values["G1"], err.values["frame_summary"] = fr["G1"], _frame_summary(fr)
        raise
    nF = len(frames)
    hv = _halves(nF)
    g2 = g2 | {"inversion_diagnostic": inverted_tetrahedra(frames, cell, fr, trk=trk),
               "sa_initial_unassigned": {str(rc): {"li_frames": int((committed[rc] < 0).sum()),
                                                   "fraction": float((committed[rc] < 0).mean()) if committed[rc].size
                                                   else 0.0,
                                                   "last_frame_with_uncommitted_li":
                                                       (int(np.where((committed[rc] < 0).any(axis=1))[0].max())
                                                        if (committed[rc] < 0).any() else None)} for rc in rcs}}
    occ = {}
    for rc in rcs:
        cnt, tot = type_fractions(committed[rc], ttype)
        g4v = (g4_gate(committed[rc], ttype, nF // 2) if hv else
               {"pass": False, "note": f"프레임 {nF} 이 홀수라 앞 · 뒤 반으로 못 나눈다"})
        halves = None
        if hv:
            h = [type_fractions(committed[rc][s], ttype) for s in hv]
            halves = {"counts": [h[0][0], h[1][0]], "li_frames": [h[0][1], h[1][1]]}
        occ[str(rc)] = {"p_k": {str(k): cnt[k] / tot for k in TYPES}, "counts": {str(k): cnt[k] for k in TYPES},
                        "li_frames": tot, "unassigned_committed": int((committed[rc] < 0).sum()), "halves": halves,
                        "G4_values": g4v}
    g4 = occ[str(RC_MAIN)]["G4_values"] | {"evaluated_at_rc": RC_MAIN}
    lab24 = q24_labels(sym, frames, cell, fr, radii, trk=trk)
    d48 = d_48h_24g(fr, cell)
    qout = {}
    for rr, m in Q_SET:
        if rr not in lab24:
            continue
        keep = stay_mask(lab24[rr], m)
        ent = {"r_A": rr, "min_stay_frames": int(m), "dt_span_fs": (int(m) - 1) * float(save_fs),
               "role": "headline" if (rr, m) == (R24_MAIN, MIN_STAY_FRAMES) else "sensitivity",
               "q": float(keep.mean()) if keep.size else 0.0, "li_frames_kept": int(keep.sum()),
               "li_frames": int(keep.size),
               "halves": ({"kept": [int(keep[s].sum()) for s in hv], "li_frames": [int(keep[s].size) for s in hv]}
                          if hv else None),
               "flag": (f"48h 겹침 가능 (48h–24g {d48['min']:.3f}–{d48['max']:.3f} Å · r {rr} Å 구는 48h 우물과 겹칠 수 "
                        "있다 — 개정 1 Q4)") if rr == R24_FLAG_48H else None}
        qout[q_key(rr, m)] = ent
    fr["analysis_tiling"] = {"reps": list(reps), "factor": int(fr_a["tile"]["factor"]),
                             "G1_analysis_cell": fr_a["G1"],
                             "note": ("site-analysis 만 늘린 셀에서 (개정 1 Q2) · q(r) · G1b · G2 겹침 · 뒤집힘 진단은 원래 셀"
                                      if reps != (1, 1, 1) else "늘리지 않음 (원래 셀)")}
    fr["d_48h_24g_A"] = d48
    return fr, {"G1b": g1b, "G2": g2, "G3": g3, "G4": g4}, occ, qout


def cmd_frame(a):
    sym, pos, cell = read_trajectory(a.xyz)
    try:                                                              # 여러 프레임이면 occupancy 와 같이 표류 뺀 평균 구조로
        ref = pos[0] if len(pos) == 1 else mean_structure(pos, track_framework(sym, pos, cell))
        fr = build_frame(sym, ref, cell, a.system)
    except (G1Stop, GateStop) as err:
        print(f"⛔ {'G1' if isinstance(err, G1Stop) else err.gate} 멈춤: {err}")
        return 2
    fr["pairing"]["reference"] = "구조 하나 그대로" if len(pos) == 1 else f"골격 표류를 뺀 {len(pos)} 프레임 평균 구조"
    g = fr["G1"]
    print(f"G1 통과 — 형 0–5 = {' · '.join(map(str, g['counts_type0_5']))} (합 {g['total']}) · f.u. {fr['n_fu']} · "
          f"a = {fr['a_A']:.4f} Å · s = {fr['orientation_s']:+d}")
    print(f"   라벨 (P 배위 기하) {fr['labels']['counts']} · Cl 이 앉은 자유 자리 {fr['labels']['Cl_on']} · "
          f"짝 최대 변위 {fr['pairing']['anion_max_disp_A']:.3f} Å · 24g 면 {len(fr['faces_24g'])} · "
          f"48h–24g {d_48h_24g(fr, cell)['mean']:.3f} Å")
    if a.out:
        Path(a.out).write_text(json.dumps({"input": {"path": str(a.xyz), "sha256": _sha256(a.xyz)},
                                           "system": a.system, "tool": tool_record(), **fr},
                                          ensure_ascii=False, indent=1))
        print(f"-> {a.out}")
    return 0


def _read_json_input(rec, key, path):
    """기록용 입력 하나 — 있으면 내용 · sha256, 없으면 '못 찾음' 을 경로와 같이 적는다 (없음과 안 봄을 가른다)."""
    if path.exists():
        content = json.loads(path.read_text())
        rec["inputs"][key] = {"path": str(path.resolve()), "sha256": _sha256(path), "content": content}
        return content
    rec["inputs"][key] = {"path": str(path), "found": False}
    return None


def cmd_occupancy(a):
    _check_env()
    rec = {"schema": SCHEMA_OCC, "card": CARD_REL, "decision": DECISION_ID, "amendment": AMEND_ID, "system": a.system,
           "label": a.label, "tool": tool_record(), "versions": _versions(), "decision_states": decision_states()}
    card = REPO / CARD_REL
    rec["card_sha256"] = _sha256(card) if card.exists() else None
    traj = Path(a.traj)
    rec["inputs"] = {"traj": {"path": str(traj.resolve()), "sha256": _sha256(traj)}}
    meta = _read_json_input(rec, "sidecar", traj.parent / "aimd_results.json")
    rm_T = _read_json_input(rec, "run_meta_T", traj.parent / "run_meta.json")
    rm_S = _read_json_input(rec, "run_meta", traj.parent.parent.parent / "run_meta.json")
    runner = runner_record(a.runner_commit)
    rec["inputs"]["runner"] = runner
    save_fs = a.save_fs if a.save_fs is not None else (meta or {}).get("save_fs")
    if save_fs is None:
        raise SystemExit("⛔ save_fs 를 모른다 — 옆에 aimd_results.json 이 없으면 --save_fs 를 준다 (그 런은 제외된다)")
    if meta and a.save_fs is not None and _num(meta.get("save_fs")) != float(a.save_fs):
        raise SystemExit(f"⛔ --save_fs {a.save_fs} ≠ sidecar {meta.get('save_fs')}")

    def write(status, code):
        rec["status"] = status
        if a.out:
            Path(a.out).write_text(json.dumps(rec, ensure_ascii=False, indent=1))
            print(f"-> {a.out}")
        return code

    rec["G0"] = g0_gate(None if a.skip_selftest else _selftest(quiet=True), rec["tool"])
    sym, frames, cell = read_trajectory(traj)
    nF = len(frames)
    if meta and int(meta.get("n_frames", nF)) != nF:
        raise SystemExit(f"⛔ 프레임 {nF} ≠ sidecar n_frames {meta.get('n_frames')}")
    settings = card_settings_check(a.system, traj, nF, meta, rm_T, rm_S, runner)
    rec["run"] = {"system": a.system, "T_K": settings["checked"]["T_K"]["have"],
                  "seed": (settings["checked"].get("seed") or {}).get("have")}
    rec["trajectory"] = {"n_frames": nF, "save_fs": float(save_fs), "duration_ps": nF * float(save_fs) / 1000.0,
                         "T_K": settings["checked"]["T_K"]["have"], "n_atoms": int(len(sym))}
    rec["card_settings"] = settings
    rec["analysis"] = {"rc_A": list(RC_ALL), "rc_main_A": RC_MAIN, "r24_A": list(R24_ALL), "r24_main_A": R24_MAIN,
                       "min_stay_frames": MIN_STAY_FRAMES, "min_stay_sensitivity": list(MIN_STAY_SENS),
                       "min_stay_note": "연속 2 프레임 (두 표본 사이 Δt = 100 fs) · 감도 1 프레임 · 연속 3 프레임 (Δt ≥ 200 fs)",
                       "G2_min": float(G2_MIN), "G2_overlap_max": G2_OVERLAP_MAX, "G4_max": float(G4_MAX),
                       "G1b_max_A": G1B_MAX_A, "analysis_tile": list(ANALYSIS_TILE[a.system]),
                       "G4_halves": "프레임 [0, n/2) · [n/2, n) — 이어진 앞 · 뒤 반 (600 K 100 ps · 800 / 1000 K 50 ps)"}
    try:
        fr, gates, occ, q = analyse(sym, frames, cell, a.system, save_fs=float(save_fs))
    except G1Stop as err:
        rec["G1"] = {"pass": False, "stop": str(err)}
        print(f"⛔ G1 멈춤: {err}")
        return write("STOP_G1 — 판독하지 않는다 (카드 §6)", 2)
    except GateStop as err:
        rec["G1"] = err.values.pop("G1", None)
        rec["frame"] = err.values.pop("frame_summary", None)
        rec[err.gate] = {"pass": False, "stop": str(err)}
        rec["stop_values"] = err.values
        print(f"⛔ {err.gate} 멈춤: {err}")
        return write(f"STOP_{err.gate} — 판독하지 않는다 (카드 §6 · 원인부터)", 2)
    rec["frame"] = _frame_summary(fr)
    rec["G1"] = fr["G1"]
    rec["tiling"] = fr["analysis_tiling"]
    rec["d_48h_24g_A"] = fr["d_48h_24g_A"]
    rec.update(gates)
    rec["occupancy_by_rc"] = occ
    rec["q24"] = q
    if not settings["halves_ok"]:
        rec["G4"]["pass"] = False
        rec["G4"]["note"] = (f"궤적이 카드 설정 (그 온도 {settings['expected']['prod_ps']} ps · 100 fs) 과 달라 앞 · 뒤 반을 "
                             "평가하지 못한다")
    status = run_status(rec["G0"], settings, rec["G4"])
    hq = q[q_key(R24_MAIN, MIN_STAY_FRAMES)]
    print(f"{status}\n   p_k (r_c {RC_MAIN}) = " + " · ".join(f"{k}:{occ[str(RC_MAIN)]['p_k'][str(k)]:.4f}" for k in TYPES)
          + f" · q(r {R24_MAIN} · {MIN_STAY_FRAMES} 프레임) = {hq['q']:.4f}")
    if settings["mismatches"]:
        print("   카드 설정과 다름: " + " · ".join(settings["mismatches"]))
    if settings["unverified"]:
        print("   기록으로 못 봄: " + " · ".join(settings["unverified"]))
    return write(status, 0)


def cmd_settings(a):
    """점검 전용 (블록 0 · 계산 없음 · site-analysis 없이 아무 env 에서): 궤적마다 occupancy 와 같은 카드 MD 설정 대조
    (card_settings_check · 같은 기록 파일 · 같은 러너 git 판) + 리더 검사 (read_trajectory) + 조성 + aimd_results 프레임 수.
    값 (p_k · q) 은 안 낸다. 모두 일치면 종료 0 · 하나라도 다르면 2 (붙여넣기 블록의 && 를 끊는다)."""
    runner = runner_record(a.runner_commit)
    want = CARD_SYSTEMS[a.system]["formula"]
    rows, n_bad = [], 0
    for t in a.traj:
        p = Path(t)
        try:                                                          # 못 읽는 파일은 그 줄만 '다름' 으로 적고 다음 궤적으로 간다
            if not p.is_file():
                raise SystemExit(f"⛔ {p} 가 없다")
            rec = {"inputs": {"traj": {"path": str(p.resolve()), "sha256": _sha256(p)}}}
            sym, frames, _cell = read_trajectory(p)
        except SystemExit as err:
            n_bad += 1
            rows.append({"traj": {"path": str(p), "sha256": None}, "match": False, "problems": [f"리더: {err}"]})
            print(f"⛔ 다름 {p} — 리더: {err}")
            continue
        meta = _read_json_input(rec, "sidecar", p.parent / "aimd_results.json")
        rm_T = _read_json_input(rec, "run_meta_T", p.parent / "run_meta.json")
        rm_S = _read_json_input(rec, "run_meta", p.parent.parent.parent / "run_meta.json")
        nF = len(frames)
        s = card_settings_check(a.system, p, nF, meta, rm_T, rm_S, runner)
        have = {e: int((np.asarray(sym) == e).sum()) for e in KNOWN_SPECIES}
        probs = list(s["mismatches"])
        if have != want:
            probs.append(f"조성 {have} ≠ 카드 {a.system} {want}")
        if meta is not None and _int(meta.get("n_frames")) != nF:
            probs.append(f"프레임 {nF} ≠ aimd_results.json n_frames {meta.get('n_frames')}")
        n_bad += bool(probs)
        rows.append({"traj": rec["inputs"]["traj"], "n_frames": nF, "n_atoms": int(len(sym)), "formula": have,
                     "match": not probs, "problems": probs, "card_settings": s,
                     "inputs": {k: v for k, v in rec["inputs"].items() if k != "traj"}})
        run = s["checked"]
        print(f"{'일치' if not probs else '⛔ 다름'} {p} — 출처 {s['provenance']} · T {run['T_K']['have']} · 시드 "
              f"{(run.get('seed') or {}).get('have')} · 프레임 {nF}" + ("" if not probs else " · " + " · ".join(probs))
              + (f" · 기록으로 못 봄 {len(s['unverified'])}" if s["unverified"] else ""))
    print(f"설정 대조 {len(rows) - n_bad}/{len(rows)} 일치 — {a.system} · 러너 {RUNNER_REL} @ {str(runner.get('commit'))[:12]}"
          f" ({'읽음' if runner.get('found') else '못 읽음: ' + str(runner.get('why'))}) · 값은 안 냈다")
    if a.out:
        Path(a.out).write_text(json.dumps({"schema": SCHEMA_SETTINGS, "card": CARD_REL, "amendment": AMEND_ID,
                                           "system": a.system, "tool": tool_record(), "runner": runner, "rows": rows},
                                          ensure_ascii=False, indent=1))
        print(f"-> {a.out}")
    return 0 if n_bad == 0 else 2


# ═══════════════════════════════════════════ G6 (골격 게이트 기록) ═══════════════════════════════════════════════
def g6_judge(groups):
    """개정 1 Q6 G6 판정 — P · 결합 S · 자유 S · Cl 네 묶음 모두 β 가 있고 β < 0.3 (n < 8 묶음도 본다). 엄격 < ·
    NaN · 없음은 못 지난다. readout 은 기록의 pass 칸을 믿지 않고 이 함수로 다시 낸다."""
    if not groups:
        return {"pass": False, "why_not": ["G6 값이 없다 (framework_split 이 아무것도 못 냈다)"]}
    why = []
    for g in G6_GROUPS:
        x = groups.get(g)
        b = None if x is None else _num(x.get("beta"))
        if b is None:
            why.append(f"{g} β 없음")
        elif not (b < G6_BETA_MAX):
            why.append(f"{g} β {b:.3f} ≥ {G6_BETA_MAX}")
    return {"pass": not why, "why_not": why,
            "rule": "P · 결합 S · 자유 S · Cl 모두 β < 0.3 (창 2–50 ps · n < 8 묶음도 — 카드 '다 본다')"}


def _file_record(p):
    p = Path(p)
    return {"path": str(p), "sha256": _sha256(p) if p.exists() else None,
            "git_last_commit": _git("log", "-1", "--format=%H", "--", str(p)) or None,
            "git_dirty": (lambda d: None if d is None else bool(d))(_git("status", "--porcelain", "--", str(p)))}


def g6_record(traj, save_fs=None, split=None):
    """G6 한 런 — msd_diffusive_check.framework_split (P · 결합 S · 자유 S · Cl · 창 2–50 ps) 을 불러 궤적 sha256 에 묶는다.
    split 은 selftest 가 바꿔 끼우는 자리 (기본 = 그 도구의 함수). 궤적을 읽는 동안 파일이 바뀌면 멈춘다."""
    traj = Path(traj)
    if not traj.exists():
        raise SystemExit(f"⛔ {traj} 가 없다")
    side = traj.parent / "aimd_results.json"
    sf, sf_src = save_fs, "--save_fs"
    if sf is None and side.exists():
        sf, sf_src = json.loads(side.read_text()).get("save_fs"), "aimd_results.json"
    if sf is None:
        raise SystemExit("⛔ save_fs 를 모른다 — 옆에 aimd_results.json 이 없으면 --save_fs 를 준다")
    if split is None:
        import msd_diffusive_check as _mdc                             # noqa: E402  같은 폴더 · 함수 그대로 (복사 안 함)
        split = _mdc.framework_split
    sha0 = _sha256(traj)
    res = split(traj.parent / "msd.json", G6_WINDOW[0], G6_WINDOW[1], save_fs=float(sf))
    if _sha256(traj) != sha0:
        raise SystemExit(f"⛔ {traj} 가 G6 를 재는 동안 바뀌었다")
    groups = None
    if res is not None:
        groups = {g: {"n": int(res["groups"][g]["n"]), "beta": _num(res["groups"][g]["beta"]),
                      "msd_end_A2": _num(res["groups"][g].get("msd_end_A2"))}
                  for g in G6_GROUPS if g in (res.get("groups") or {})}
    mdc_path = HERE / "msd_diffusive_check.py"
    return {"schema": SCHEMA_G6, "card": CARD_REL, "amendment": AMEND_ID,
            "traj": {"path": str(traj.resolve()), "sha256": sha0},
            "window_ps": list(G6_WINDOW), "beta_max": G6_BETA_MAX, "save_fs": float(sf), "save_fs_source": sf_src,
            "groups": groups, "split_verdict": None if res is None else res.get("verdict"),
            "judge": g6_judge(groups),
            "tool": {"self": tool_record(), "msd_diffusive_check": _file_record(mdc_path),
                     "aimd_mlip": _file_record(REPO / "tools/modelc_v3/aimd_mlip.py"),
                     "bond_tool": _file_record(REPO / "tools/comp1_v3/b2o3_all_bond_lengths.py"),
                     "function": "msd_diffusive_check.framework_split"},
            "versions": _versions()}


def cmd_g6(a):
    rec = g6_record(a.traj, save_fs=a.save_fs)
    j = rec["judge"]
    gtxt = " · ".join(f"{g} β {rec['groups'][g]['beta']:.3f} (n {rec['groups'][g]['n']})"
                      for g in G6_GROUPS if rec["groups"] and g in rec["groups"] and rec["groups"][g]["beta"] is not None)
    print(f"G6 {'통과' if j['pass'] else '못 지남'} — {gtxt or '값 없음'}" + ("" if j["pass"] else " · " + " · ".join(j["why_not"])))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, ensure_ascii=False, indent=1))
        print(f"-> {a.out}")
    return 0


# ═══════════════════════════════════════════ 판독 (readout · 개정 1 Q6) ═════════════════════════════════════════
VERDICT_KO = {"larger": "크다", "smaller": "작다", "provisional larger": "잠정 크다", "provisional smaller": "잠정 작다",
              "not distinguished": "이 시드 수로는 구별 안 됨", "not comparable": "못 함 (G5 — 통과 시드 < 2)"}
RANK = {"larger": 2, "smaller": 2, "provisional larger": 1, "provisional smaller": 1, "not distinguished": 0,
        "not comparable": 0}


def _p_value(rec, rc, k):
    """런 기록 → (p_k 값, |앞 반 − 뒤 반|) — 개수에서 분수로 (Fraction) 다시 낸다."""
    o = rec["occupancy_by_rc"][str(rc)]
    h = o["halves"]
    v = Fraction(int(o["counts"][str(k)]), int(o["li_frames"]))
    d = abs(Fraction(int(h["counts"][0][k]), int(h["li_frames"][0])) - Fraction(int(h["counts"][1][k]), int(h["li_frames"][1])))
    return v, d


def _q_value(rec, r, m):
    e = rec["q24"][q_key(r, m)]
    h = e["halves"]
    v = Fraction(int(e["li_frames_kept"]), int(e["li_frames"]))
    d = abs(Fraction(int(h["kept"][0]), int(h["li_frames"][0])) - Fraction(int(h["kept"][1]), int(h["li_frames"][1])))
    return v, d


def _stats(vals):
    if not vals:
        return {"n": 0, "seeds": {}, "mean": None, "min": None, "max": None}
    xs = list(vals.values())
    return {"n": len(xs), "seeds": {str(s): float(v) for s, v in sorted(vals.items())},
            "mean": float(sum(xs) / len(xs)), "min": float(min(xs)), "max": float(max(xs)),
            "exact": {str(s): f"{v.numerator}/{v.denominator}" for s, v in sorted(vals.items())}}


def compare(vals_c, vals_m, half_diffs):
    """개정 1 Q6 판정 하나 — vals_* = {시드: Fraction} (G4 · G6 통과 시드만) · half_diffs = 비교에 든 모든 런 (두 계) 의
    그 양 |앞 반 − 뒤 반|. '크다 / 작다' = 양쪽 시드 3 + [min, max] 엄격 분리 (닿으면 겹침) + |Δ| ≥ 하한 · 한쪽 2 면 '잠정'
    (같은 셋 조건) · 그 밖 '구별 안 됨' · 어느 쪽이든 < 2 면 '못 함'. Δ = 시드 평균의 차 (modelc − comp1)."""
    nc, nm = len(vals_c), len(vals_m)
    out = {"comp1": _stats(vals_c), "modelc": _stats(vals_m)}
    if nc < G5_MIN or nm < G5_MIN:
        return out | {"verdict": "not comparable", "delta_of_seed_means": None, "floor": None}
    mc, mm = sum(vals_c.values()) / nc, sum(vals_m.values()) / nm
    delta = mm - mc
    floor = max([FLOOR_MIN] + [Fraction(x) for x in half_diffs])
    lo_c, hi_c, lo_m, hi_m = min(vals_c.values()), max(vals_c.values()), min(vals_m.values()), max(vals_m.values())
    separated = bool(hi_c < lo_m or hi_m < lo_c)
    big = bool(abs(delta) >= floor)
    if separated and big:
        d = "larger" if delta > 0 else "smaller"
        v = d if (nc >= N_SEEDS_FULL and nm >= N_SEEDS_FULL) else "provisional " + d
    else:
        v = "not distinguished"
    return out | {"verdict": v, "delta_of_seed_means": float(delta), "delta_exact": f"{delta.numerator}/{delta.denominator}",
                  "floor": float(floor), "ranges_strictly_separated": separated, "abs_delta_ge_floor": big}


def lower_by_sensitivities(head, sens):
    """개정 1 Q8: 감도는 머리 판정을 낮추기만 한다 — 최종 = 머리와 감도 중 가장 약한 것 (방향이 반대인 감도 · 못 함은
    '구별 안 됨' 으로 센다). 올리지 않는다. 반환 (최종, 경보 목록)."""
    if RANK.get(head, 0) == 0:
        return head, []
    dirn = head.split()[-1]
    r, warn = RANK[head], []
    for name, v in sens.items():
        rv = RANK.get(v, 0) if v.split()[-1] == dirn else 0
        if rv < RANK[head]:
            warn.append(f"감도 {name}: {VERDICT_KO.get(v, v)} — 머리 판정 ({VERDICT_KO[head]}) 을 낮춘다")
        r = min(r, rv)
    return {2: dirn, 1: "provisional " + dirn, 0: "not distinguished"}[r], warn


def _bind_g6(results, g6s):
    """런 기록마다 궤적 sha256 이 같은 G6 기록 (없으면 None). 같은 궤적 경로인데 sha256 이 다르면 거부 (SystemExit) ·
    한 궤적에 G6 가 둘이면 거부. 어느 런에도 안 묶인 G6 는 따로 돌려준다 (기록)."""
    by_sha = {}
    for g in g6s:
        by_sha.setdefault(g["rec"]["traj"]["sha256"], []).append(g)
    bound, used = [], set()
    for r in results:
        t = r["rec"]["inputs"]["traj"]
        hits = by_sha.get(t["sha256"], [])
        if len(hits) > 1:
            raise SystemExit(f"⛔ 판독 거부: 궤적 {t['path']} 에 G6 기록이 {len(hits)} 개 — {[h['path'] for h in hits]}")
        for g in g6s:
            if g["rec"]["traj"]["path"] == t["path"] and g["rec"]["traj"]["sha256"] != t["sha256"]:
                raise SystemExit(f"⛔ 판독 거부: G6 {g['path']} 는 같은 궤적 경로 {t['path']} 의 **다른** sha256 "
                                 f"({g['rec']['traj']['sha256'][:12]} ≠ {t['sha256'][:12]}) 에 묶였다 — 궤적이 바뀌었거나 "
                                 "다른 런의 G6 다")
        bound.append(hits[0] if hits else None)
        if hits:
            used.add(hits[0]["path"])
    return bound, [g["path"] for g in g6s if g["path"] not in used]


def _g6_versions(bound, me):
    """묶인 G6 기록의 도구 판 — 런 기록과 같은 규칙 (카드 §6): 기록을 낸 이 도구의 sha256 이 판독하는 도구와 같아야 하고,
    β 를 잰 파일 (G6_DEPS) 의 sha256 이 기록마다 같아야 한다 (섞이면 시드마다 다른 코드로 잰 β 다). 어기면 거부 (SystemExit).
    반환: 그 파일들의 sha256 (기록용). 안 묶인 G6 는 보지 않는다 (따로 적힌다)."""
    gs = [g for g in bound if g is not None]

    def sha(g, k):
        return str(((g["rec"].get("tool") or {}).get(k) or {}).get("sha256"))
    selfs = sorted({sha(g, "self") for g in gs})
    if gs and selfs != [me["sha256"]]:
        raise SystemExit(f"⛔ 판독 거부: G6 기록의 도구 sha256 {[s[:12] for s in selfs]} ≠ 이 도구 {me['sha256'][:12]} — "
                         "도구를 결과 뒤에 고쳤으면 G6 도 고친 도구로 다시 낸다 (카드 §6)")
    out = {}
    for k in G6_DEPS:
        v = sorted({sha(g, k) for g in gs})
        if len(v) > 1:
            raise SystemExit(f"⛔ 판독 거부: G6 기록마다 {k} 판이 다르다 ({[s[:12] for s in v]}) — 한 판으로 다시 낸다")
        out[k] = v[0] if v else None
    return out


def run_inclusion(rec, g6):
    """런 하나를 비교에 넣는가 — 상태 ok (G0 · 설정 · G1 · G1b · G2 · G3 · G4 통과) + 묶인 G6 통과. 상태가 ok 인데 게이트 칸이
    통과가 아니면 기록이 어긋난 것이라 거부한다 (SystemExit). 반환 (넣는가, 까닭 목록)."""
    why = []
    st = str(rec.get("status", ""))
    flags = {"G0": (rec.get("G0") or {}).get("pass"), "card_settings": (rec.get("card_settings") or {}).get("match"),
             "G1": (rec.get("G1") or {}).get("pass"), "G1b": (rec.get("G1b") or {}).get("pass"),
             "G2": (rec.get("G2") or {}).get("pass"), "G3": (rec.get("G3") or {}).get("pass"),
             "G4": (rec.get("G4") or {}).get("pass")}
    if st.startswith("ok"):
        bad = [k for k, v in flags.items() if v is not True]
        if bad:
            raise SystemExit(f"⛔ 판독 거부: 상태가 ok 인데 {bad} 가 통과가 아니다 — 기록이 어긋났다 ({rec.get('label')})")
    else:
        why.append(f"상태 {st.split(' — ')[0] or '없음'}: {st}")
    if g6 is None:
        why.append("G6 기록 없음 (궤적 sha256 에 묶인 G6 가 없다 — 통과 못 함 · 개정 1 Q6)")
    else:
        g = g6["rec"]
        if g.get("schema") != SCHEMA_G6 or [float(x) for x in g.get("window_ps") or []] != list(G6_WINDOW) \
                or _num(g.get("beta_max")) != G6_BETA_MAX or _num(g.get("save_fs")) != CARD_SAVE_FS:
            why.append(f"G6 기록이 카드 꼴이 아니다 (schema {g.get('schema')} · 창 {g.get('window_ps')} · 문턱 "
                       f"{g.get('beta_max')} · 저장 간격 {g.get('save_fs')} fs — β 의 시간축)")
        else:
            j = g6_judge(g.get("groups"))
            if not j["pass"]:
                why.append("G6 못 지남: " + " · ".join(j["why_not"]))
    return not why, why


def _load_json_files(paths, kind):
    out = []
    for p in paths:
        p = Path(p)
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            raise SystemExit(f"⛔ 판독 거부: {kind} {p} 를 못 읽었다 ({err})")
        out.append({"path": str(p.resolve()), "sha256": _sha256(p), "rec": rec})
    return out


def readout(result_paths, g6_paths):
    """개정 1 Q6 판독 (한 번). 거부 (SystemExit) = 기록이 서로 안 맞는다 (도구 sha · 중복 런 · G6 sha · 어긋난 상태)."""
    me = tool_record()
    results = _load_json_files(result_paths, "런 기록")
    g6s = _load_json_files(g6_paths, "G6 기록")
    for r in results:
        if r["rec"].get("schema") != SCHEMA_OCC:
            raise SystemExit(f"⛔ 판독 거부: {r['path']} 는 {SCHEMA_OCC} 기록이 아니다 ({r['rec'].get('schema')})")
    shas = sorted({str((r["rec"].get("tool") or {}).get("sha256")) for r in results})
    if shas != [me["sha256"]]:
        raise SystemExit(f"⛔ 판독 거부: 런 기록의 도구 sha256 {[s[:12] for s in shas]} ≠ 이 도구 {me['sha256'][:12]} — "
                         "도구를 결과 뒤에 고쳤으면 그 판독은 버리고 고친 도구로 처음부터 (카드 §6)")
    seen = {}
    for r in results:
        run = r["rec"].get("run") or {}
        key = (r["rec"].get("system"), _int(run.get("T_K")), _int(run.get("seed")))
        if None not in key and key in seen:
            raise SystemExit(f"⛔ 판독 거부: 같은 (계, T, 시드) {key} 가 둘 — {seen[key]} · {r['path']}")
        seen[key] = r["path"]
    bound, orphan = _bind_g6(results, g6s)
    g6_tools = _g6_versions(bound, me)
    d48 = {}                                                          # 개정 1 Q4: 계마다 48h–24g 거리 (런 기록에서 · r 0.7 표지에 싣는다)
    for r in results:
        d_, s_ = r["rec"].get("d_48h_24g_A") or {}, r["rec"].get("system")
        if _num(d_.get("min")) is not None and _num(d_.get("max")) is not None:
            lo_, hi_ = d48.get(s_, (math.inf, -math.inf))
            d48[s_] = (min(lo_, float(d_["min"])), max(hi_, float(d_["max"])))
    flag48 = ("48h 겹침 가능 (48h–24g " + (" · ".join(f"{s_} {lo_:.3f}–{hi_:.3f}" for s_, (lo_, hi_) in sorted(d48.items()))
                                         or "기록 없음") + f" Å · r {R24_FLAG_48H} Å 구는 48h 우물과 겹칠 수 있다 — 개정 1 Q4)")
    runs, inc = [], {}
    for r, g in zip(results, bound):
        ok, why = run_inclusion(r["rec"], g)
        run = r["rec"].get("run") or {}
        T = _int(run.get("T_K"))
        seed, sysn = _int(run.get("seed")), r["rec"].get("system")
        if ok and (T not in CARD_T_K or seed not in CARD_SEEDS or sysn not in CARD_SYSTEMS):
            ok, why = False, [f"(계, T, 시드) = ({sysn}, {T}, {seed}) 가 카드 밖"]
        runs.append({"path": r["path"], "sha256": r["sha256"], "system": sysn, "T_K": T, "seed": seed,
                     "included": ok, "why_excluded": why, "g6": None if g is None else g["path"],
                     "status": r["rec"].get("status")})
        if ok:
            inc.setdefault(T, {}).setdefault(sysn, {})[seed] = r["rec"]
    by_T = {}
    for T in CARD_T_K:
        grp = inc.get(T, {})
        c, m = grp.get("comp1", {}), grp.get("modelc", {})
        g5 = {"comp1": len(c) >= G5_MIN, "modelc": len(m) >= G5_MIN}
        quants = {}
        specs = [(f"p_{k}", ("p", RC_MAIN, k), {f"r_c {rc}": ("p", rc, k) for rc in RC_ALL if rc != RC_MAIN})
                 for k in TYPES]
        specs.append(("q", ("q", R24_MAIN, MIN_STAY_FRAMES),
                      {(f"r {r}" if mm == MIN_STAY_FRAMES else f"{mm} 프레임"): ("q", r, mm)
                       for r, mm in Q_SET if (r, mm) != (R24_MAIN, MIN_STAY_FRAMES)}))

        def one(spec):
            kind, x, y = spec
            fn = (lambda rec: _p_value(rec, x, y)) if kind == "p" else (lambda rec: _q_value(rec, x, y))
            vc = {s: fn(rec) for s, rec in c.items()}
            vm = {s: fn(rec) for s, rec in m.items()}
            return compare({s: v for s, (v, _) in vc.items()}, {s: v for s, (v, _) in vm.items()},
                           [dd for _, dd in vc.values()] + [dd for _, dd in vm.values()])

        for name, head_spec, sens_specs in specs:
            head = one(head_spec)
            sens = {nm_: one(sp) for nm_, sp in sens_specs.items()}
            for nm_, sp in sens_specs.items():                        # 표지는 값과 같이 간다 (r 0.7 감도 칸 안에)
                if sp[0] == "q" and sp[1] == R24_FLAG_48H:
                    sens[nm_]["flag"] = flag48
            final, warn = lower_by_sensitivities(head["verdict"], {k_: v["verdict"] for k_, v in sens.items()})
            quants[name] = {"headline": head, "sensitivities": sens, "verdict": final, "verdict_ko": VERDICT_KO[final],
                            "warnings": warn,
                            "headline_setting": (f"r_c {RC_MAIN} Å" if name.startswith("p_") else
                                                 f"r {R24_MAIN} Å · 연속 {MIN_STAY_FRAMES} 프레임 (Δt = 100 fs)")}
        by_T[str(T)] = {"included_seeds": {"comp1": sorted(c), "modelc": sorted(m)}, "G5": g5,
                        "comparable": all(g5.values()), "quantities": quants}
    notice = None
    if by_T["600"]["comparable"] and not (by_T["800"]["comparable"] and by_T["1000"]["comparable"]):
        notice = ("⚠ 개정 1 Q7: 800 · 1000 K 에서 G4 · G5 가 무너졌다 (통과 시드 < 2) → 600 K 만 비교한다 — 사용자에게 알린다")
    return {"schema": SCHEMA_READOUT, "card": CARD_REL, "decision": DECISION_ID, "amendment": AMEND_ID,
            "decision_states": decision_states(), "tool": me,
            "card_sha256": _sha256(REPO / CARD_REL) if (REPO / CARD_REL).exists() else None,
            "result_card_sha256": sorted({str(r["rec"].get("card_sha256")) for r in results}),
            "rules": {"larger_smaller": "양쪽 G4 · G6 통과 시드 3 · [min, max] 엄격 분리 (닿거나 같으면 겹침) · |Δ| ≥ 하한",
                      "provisional": "한쪽 시드 2 · 같은 세 조건", "otherwise": VERDICT_KO["not distinguished"],
                      "floor": "max(0.01, 비교에 든 모든 런의 그 양 |앞 반 − 뒤 반| 의 최댓값)",
                      "G5": f"(계, T) 마다 통과 시드 ≥ {G5_MIN} — 아니면 '{VERDICT_KO['not comparable']}'",
                      "headline": f"p_k = r_c {RC_MAIN} Å · q = r {R24_MAIN} Å · 연속 {MIN_STAY_FRAMES} 프레임",
                      "sensitivities": "r_c 0.3 · 0.7 · r 0.3 · 0.7 · 1 · 3 프레임 — 판정을 낮추기만 (가장 약한 것 · 반대 방향 = "
                                       "구별 안 됨)",
                      "delta": "Δ = 시드 평균의 차 (modelc − comp1)",
                      "G6_binding": "궤적 sha256 · G6 기록의 도구 sha256 = 이 도구 · β 를 잰 파일 판이 기록마다 같다 · 저장 간격 "
                                    f"{CARD_SAVE_FS:g} fs"},
            "caveat": CAVEAT, "q7_notice": notice, "d_48h_24g_A": {s_: {"min": lo_, "max": hi_} for s_, (lo_, hi_)
                                                                    in sorted(d48.items())},
            "g6_tools": g6_tools, "runs": runs, "unbound_g6": orphan, "by_T": by_T}


def cmd_readout(a):
    out = readout(a.results, a.g6 or [])
    st = out["decision_states"]
    if st.get(AMEND_ID) != "active":
        print(f"⚠ 개정 1 ({AMEND_ID}) 상태 = {st.get(AMEND_ID)} — 비준 전 판독이다")
    nin = sum(r["included"] for r in out["runs"])
    print(f"판독 — 런 {len(out['runs'])} (비교에 듦 {nin}) · G6 {len(a.g6 or [])} (안 묶임 {len(out['unbound_g6'])})")
    for r in out["runs"]:
        if not r["included"]:
            print(f"   제외 {r['system']} T{r['T_K']} s{r['seed']}: " + " · ".join(r["why_excluded"]))
    for T, b in out["by_T"].items():
        print(f"\n{T} K — 통과 시드 comp1 {b['included_seeds']['comp1']} · modelc {b['included_seeds']['modelc']}"
              + ("" if b["comparable"] else f"  ⛔ {VERDICT_KO['not comparable']}"))
        if not b["comparable"]:
            continue
        for name, qv in b["quantities"].items():
            h = qv["headline"]
            print(f"   {name:4s} comp1 {h['comp1']['mean']:.4f} [{h['comp1']['min']:.4f}, {h['comp1']['max']:.4f}] · "
                  f"modelc {h['modelc']['mean']:.4f} [{h['modelc']['min']:.4f}, {h['modelc']['max']:.4f}] · "
                  f"Δ (시드 평균의 차) {h['delta_of_seed_means']:+.4f} · 하한 {h['floor']:.4f} → {qv['verdict_ko']}")
            for w in qv["warnings"]:
                print(f"        ⚠ {w}")
            for k_, sv in qv["sensitivities"].items():
                if sv.get("flag"):
                    print(f"        ⚑ 감도 {k_} ({VERDICT_KO[sv['verdict']]}): {sv['flag']}")
    if out["q7_notice"]:
        print("\n" + out["q7_notice"])
    print(f"\n교란 (개정 1 Q8): {out['caveat']}")
    if a.out:
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1))
        print(f"-> {a.out}")
    return 0


# ═══════════════════════════════════════════ selftest ════════════════════════════════════════════════════════
def _synthetic(kind, a, s=+1, jitter=0.0, rng=None, li_cubic=(), cl_on_4d=0, rot=None, origin=None):
    """합성 argyrodite 틀 (P · 16e S · 4a Cl · 4d S/Cl) + Li (정육면체 좌표로 준 점들).
    kind = 'cubic' (정육면체 한 칸 · 4 f.u.) 또는 'prim60' (원시 칸 1×1×5 · 60° · 5 f.u. — modelc 꼴).
    정육면체 좌표의 원점 설정 = Morgan 설정 (P 4b (½,½,½) · s=+1 이면 16e x = 5/8 · 4a (0,0,0) · 4d 자리는 4c (¼,¼,¼))."""
    N = np.eye(3) if kind == "cubic" else np.array([[.5, .5, 0], [.5, 0, .5], [0, 2.5, 2.5]])
    R = np.eye(3) if rot is None else rot
    cell = N @ (a * R)
    c0 = np.array([.5, .5, .5]) if origin is None else np.asarray(origin, float)
    fP, fA, cls = ideal_sites(N, c0, s)
    sym = ["P"] * len(fP) + ["S" if c == "16e" else "Cl" if c == "4a" else "S" for c in cls]
    i4d = [k for k, c in enumerate(cls) if c == "4d"]
    for k in i4d[:cl_on_4d]:
        sym[len(fP) + k] = "Cl"
    f = np.concatenate([fP, fA])
    Ninv = np.linalg.inv(N)
    fl = (np.asarray(li_cubic, float).reshape(-1, 3) @ Ninv) % 1.0 if len(li_cubic) else np.zeros((0, 3))
    sym += ["Li"] * len(fl)
    pos = np.concatenate([f, fl]) @ cell
    if jitter:
        pos[: len(f)] += rng.normal(0, jitter, (len(f), 3))
    return np.array(sym), pos, cell, N


def _old_assignment_8c1a48f47(sym, frames, cell, frame, rc):
    """회귀 시험의 기준 (개정 1 Q2): 8c1a48f47 의 run_site_analysis 꼴 — 원래 셀 · 자리마다 PolyhedralSite._unwrap 을 이 도구가
    이어 붙인 위치로 갈아 끼움 · 매 프레임 모든 자리 꼭짓점 읽기. 판독 경로에서는 뺐다 — 여기 시험 안에만 남긴다."""
    from pymatgen.core import Lattice, Structure
    from site_analysis.atom import Atom
    from site_analysis.polyhedral_site import PolyhedralSite
    from site_analysis.site import Site
    from site_analysis.trajectory import Trajectory
    Site.reset_index()
    sites = [PolyhedralSite(vertex_indices=t["atoms"], label=f"type{t['type']}",
                            reference_center=np.asarray(t["ref_frac"], float)) for t in frame["tetrahedra"]]
    li = [int(i) for i in np.where(np.asarray(sym) == "Li")[0]]
    traj = Trajectory(sites=sites, atoms=[Atom(index=i, species_string="Li") for i in li], commitment_radius=rc)
    species, lat = [str(x) for x in sym], Lattice(np.asarray(cell, float))
    ref_frac = np.asarray(frames[0], float) @ np.linalg.inv(cell)
    for j, f in frame["ideal_anion_frac_by_atom"].items():
        ref_frac[int(j)] = f
    traj.find_shared_faces(Structure(lat, species, ref_frac))
    trk = track_framework(sym, frames, cell)
    verts = TrackedVertices(frames[0], trk, [t["atoms"] for t in frame["tetrahedra"]],
                            [t["ideal_vert_frac"] for t in frame["tetrahedra"]], cell, frame["a_A"])
    cur = {"X": verts(0)}
    inv_c = np.linalg.inv(np.asarray(cell, float))

    def tracked_unwrap(site, frac_coords, lattice_matrix):
        fc = np.asarray(frac_coords, float)
        wrapped = fc - np.floor(fc)
        shifts = np.rint(cur["X"][site.index] @ inv_c - wrapped).astype(np.int64)
        un = wrapped + shifts
        return wrapped, un - np.floor(un.min(axis=0)), shifts

    for st in sites:
        st._unwrap = types.MethodType(tracked_unwrap, st)
    for k, p in enumerate(frames):
        cur["X"] = verts(k)
        traj.append_timestep(Structure(lat, species, np.asarray(p, float), coords_are_cartesian=True), t=k)
        np.array([s.vertex_coords for s in sites])

    def arr(rows):
        return np.array([[-1 if x is None else int(x) for x in row] for row in rows], int)
    return arr(traj.atoms_trajectory), arr(traj.geometric_trajectory)


def _tiled_assign(sym, frames, cell, fr, rc, reps=(2, 2, 1), ref=None):
    """selftest 용: 늘린 셀 site-analysis 배정을 원래 사면체 번호로 되돌린다 → (nF, 복사본, 원래 Li) 두 배열.
    ref = 틀을 세운 구조 (fr 과 같은 것 · 기본 = 표류 뺀 평균 구조)."""
    trk = track_framework(sym, frames, cell)
    sa, fa, ca, frA, trA = analysis_frames(sym, frames, cell, None, fr,
                                           mean_structure(frames, trk) if ref is None else ref, trk, reps)
    c, g = run_site_analysis(sa, fa, ca, frA, rc, trk=trA)
    o = np.asarray(frA["orig_tet"])
    k = int(np.prod(reps))
    back = lambda x: np.where(x >= 0, o[np.clip(x, 0, None)], -1).reshape(len(x), k, x.shape[1] // k)  # noqa: E731
    return back(c), back(g)


RUN_TXT_SAMPLE = (                                                    # selftest: 러너 드라이버 줄 (HEAD 와 같은 꼴)
    "V0[b2o3]=$REPO/db/structures/b2o3_relaxV0.xyz        # 128-atom\n"
    "V0[modelc]=$REPO/db/structures/modelc_V0_k663.xyz    # 62-atom\n"
    "V0[comp1]=$REPO/db/structures/comp1_V0_k444.xyz      # 52-atom\n"
    "    python3 \"$DRIVER\" \\\n"
    "      --v0_xyz \"${V0[$SYS]}\" --label \"$SYS\" $SC_ARG \\\n"
    "      --out_root \"$OUTROOT/${SYS}/s${S}\" \\\n"
    "      --disorder_levels 0.0 --n_configs 1 \\\n"
    "      --temperatures ${TEMPS:-800 1000} \\\n"
    "      --equilib_ps 5 --prod_ps ${PROD_PS:-100} --timestep_fs 2.0 --friction 0.02 \\\n"
    "      --save_fs 100 --fit_window_ps 2 50 --seed ${S} --save_traj \\\n"
    "      --uma_model uma-s-1p1 --uma_task omat --device \"$DEVICE\"\n"
    "  done\n")
_STUB_DRIVER = (                                                      # selftest 19: 가짜 드라이버 (stdlib · 받은 인자를 찍고 드라이버와
    "import json, os, sys, time\n"                                    # 같은 자리에 run_meta.json · T<K>/traj.xyz · msd.json 을 쓴다 ·
    "a = sys.argv[1:]\n"                                              # msd.json 이 있으면 드라이버처럼 그 T 를 건너뛴다)
    "print('DRIVER ' + ' '.join(a), flush=True)\n"
    "out = a[a.index('--out_root') + 1]\n"
    "i, temps = a.index('--temperatures') + 1, []\n"
    "while i < len(a) and not a[i].startswith('--'):\n"
    "    temps.append(float(a[i])); i += 1\n"
    "os.makedirs(out, exist_ok=True)\n"
    "json.dump({'temperatures': temps, 'prod_ps': float(a[a.index('--prod_ps') + 1]), 'seed': int(a[a.index('--seed') + 1]),\n"
    "           'equilib_ps': float(a[a.index('--equilib_ps') + 1]), 'written_at': time.time_ns()},\n"
    "          open(os.path.join(out, 'run_meta.json'), 'w'))\n"
    "for T in temps:\n"
    "    d = os.path.join(out, 'd0.00_cfg0', 'T%d' % int(T))\n"
    "    os.makedirs(d, exist_ok=True)\n"
    "    if os.path.exists(os.path.join(d, 'msd.json')):\n"
    "        print('    [resume] T%d skip' % int(T)); continue\n"
    "    open(os.path.join(d, 'traj.xyz'), 'w').write('x\\n')\n"
    "    json.dump({'D_Li_cm2_s': None}, open(os.path.join(d, 'msd.json'), 'w'))\n")


def _selftest(quiet=False):
    """음성 경로 포함. 형의 정답은 생산 코드가 아니라 결정학에서 따로 박는다 (Morgan 2021 Table 1 + F-43m Wyckoff ·
    Morgan 설정: P 4b (½,½,½) · 16e x = 5/8 · 4a (0,0,0) · 4c (¼,¼,¼) = 카드의 '4d'):
      형 5 = 4c 둘레 48h 쌍 — 무게중심 (0, 3/16, 3/16) · 쌍의 공유면 중심 = 24g (0, ¼, ¼) ((x,¼,¼) 는 4c 를 지난다)
      형 2 = 4a 둘레 48h 쌍 — (1/16, 1/16, ¼) · 공유면 중심 (0, 0, ¼) = 24f ((x,0,0) 는 4a 를 지난다)
      형 4 = 16e (4a 4 배위) — (5/32, 5/32, 27/32) · 형 0 = 4b (P 자리)
    그래서 4a · 4d 라벨을 바꾸거나 공유면 규칙을 빼면 (G1 셈은 그대로일 수 있어도) 여기서 빨간불이 난다.
    48h–24g 거리 = |(0, 3/16, 3/16) − (0, ¼, ¼)| = a √2 / 16 (결정학에서 따로 박는다).
    개정 1 절: 3 (2×2×1 G1) · 5c · 5d · 5e (8c1a48f47 회귀) · 6 (1 · 3 프레임 · 48h–24g) · 10 (겹침) · 13 (설정 새/옛 런) ·
    14 (기록) · 14b (settings 점검) · 15 (G1b) · 16 (G6) · 17 (판독 · G6 판 묶기 · r 0.7 표지) · 18 (러너 git 판) ·
    19 (러너 dry-run — 가짜 드라이버로 가드 · 사본 · 드라이버 줄만 본다 · 진짜 드라이버 · GPU 는 안 돈다).
    도는 순서: 0 · 0b → 13–19 → 6–11 (싼 절 — 설정 · 기록 · settings · G1b · G6 · 판독 · 러너 · q(r) · G2–G4 · 리더) →
    1–5e · 12 (site-analysis · 열 잡음이 무거운 절). 번호는 그대로 두고 순서만 바꿨다 (2026-12-01 · 앞에서 멈추는 변이가
    빨리 끝나게 — 시험 내용 · 난수 흐름은 같다: 옮긴 절은 rng · rng2 · rng3 를 안 쓰고, 쓰는 절끼리의 순서는 그대로다).
    """
    ok = 0
    log = (lambda *x: None) if quiet else print

    def chk(cond, what):
        nonlocal ok
        if not cond:
            raise SystemExit(f"selftest FAIL: {what}")
        ok += 1
        log(f"  ✓ {what}")

    def stops(fn, exc, what, needle=None):
        nonlocal ok
        try:
            fn()
        except exc as err:
            if needle and needle not in str(err):
                raise SystemExit(f"selftest FAIL: [음성] {what} — 멈췄지만 이유가 다르다: {err}")
            ok += 1
            log(f"  ✓ [음성] {what}")
            return
        raise SystemExit(f"selftest FAIL: [음성] {what} — 멈추지 않았다")

    rng = np.random.default_rng(20261201)
    rng2 = np.random.default_rng(20261202)                            # 나중에 붙인 시험용 (위 rng 의 흐름은 그대로 둔다)
    rng3 = np.random.default_rng(20261203)                            # 개정 1 시험용
    A1, A6 = 10.055, 9.909
    GT5, GT2, GT4 = (0, 3 / 16, 3 / 16), (1 / 16, 1 / 16, .25), (5 / 32, 5 / 32, 27 / 32)
    G24, G24b, GP = (0, .25, .25), (.25, 0, .25), (.5, .5, .5)
    cub = lambda c, a=A1: np.asarray(c, float) * a                    # noqa: E731  정육면체 좌표 → Cartesian (R = I)
    th = rng.uniform(0, 2 * np.pi, 3)
    Rz = lambda t: np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])  # noqa: E731
    Rx = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])  # noqa: E731
    ROT = Rz(th[0]) @ Rx(th[1]) @ Rz(th[2])
    T221 = (2, 2, 1)

    log("0. 카드 값 (결과 전 고정 · 개정 1 포함)")
    chk((RC_MAIN, RC_ALL, R24_MAIN, R24_ALL, R24_FLAG_48H, MIN_STAY_FRAMES, MIN_STAY_SENS, G2_MIN, G2_OVERLAP_MAX, G4_MAX,
         G1B_MAX_A, CARD_SAVE_FS, PER_FU) ==
        (0.5, (0.3, 0.5, 0.7), 0.5, (0.3, 0.5, 0.7), 0.7, 2, (1, 3), Fraction(999, 1000), 0, Fraction(1, 20), 1.5, 100.0,
         (1, 4, 12, 1, 4, 12)), "코드의 r_c · r · 연속 2 프레임 · 감도 1 · 3 프레임 · r 0.7 표지 · G2 99.9 % · 겹침 0 · "
        "G4 0.05 · G1b 1.5 Å · 100 fs · 형/f.u. = 카드 · 개정 1")
    chk((CARD_PROD_PS, CARD_FRAMES, CARD_DT_FS, CARD_EQUIL_PS, CARD_SEEDS, CARD_T_K, CARD_UMA, CARD_UMA_TASK,
         CARD_FRICTION, CARD_CFG_DIR, PYTHON_PIN, CARD_SYSTEMS["comp1"]["v0"], CARD_SYSTEMS["modelc"]["v0"],
         ANALYSIS_TILE) ==
        ({600: 200.0, 800: 100.0, 1000: 100.0}, {600: 2000, 800: 1000, 1000: 1000}, 2.0, 5.0, (2, 3, 4),
         (600, 800, 1000), "uma-s-1p1", "omat", 0.02, "d0.00_cfg0", (3, 12), "comp1_V0_k444.xyz", "modelc_V0_k663.xyz",
         {"comp1": (1, 1, 1), "modelc": (2, 2, 1)}),
        "코드의 MD 설정 (600 K 200 ps · 2,000 프레임 · 800 / 1000 K 100 ps · 1,000 프레임 · dt 2 fs · 평형 5 ps · 시드 2–4 · "
        "UMA · omat · friction 0.02 · 무질서 0 · V0) · Python 3.12 · modelc 2×2×1 분석 타일링 = 카드 · 개정 1")
    chk((G6_GROUPS, G6_WINDOW, G6_BETA_MAX, G5_MIN, N_SEEDS_FULL, FLOOR_MIN, Q_SET, PRE_RUN_META) ==
        (("P", "bonded_S", "free_S", "Cl"), (2.0, 50.0), 0.3, 2, 3, Fraction(1, 100),
         ((0.3, 2), (0.5, 2), (0.7, 2), (0.5, 1), (0.5, 3)), "provenance_verified (pre-run_meta)"),
        "코드의 G6 (네 묶음 · 2–50 ps · β < 0.3) · G5 2 · 판정 시드 3 · 하한 0.01 · q 감도 묶음 · 옛 런 표지 = 개정 1")
    card_p = REPO / CARD_REL
    if card_p.exists():
        card = json.loads(card_p.read_text(encoding="utf-8"))
        txt = json.dumps(card, ensure_ascii=False)
        need = ("r_c = 0.5 Å (주)", "감도 0.3 · 0.7 Å", "연속 2 프레임", "≥ 99.9 %", "p_5 차 ≤ 0.05 · p_2 차 ≤ 0.05",
                "4 · 16 · 48 · 4 · 16 · 48", "5 · 20 · 60 · 5 · 20 · 60", "site-analysis==1.11.0", DECISION_ID,
                "dt 2 fs", "평형 5 ps", "생산 200 ps", "저장 100 fs", "2,000 프레임", "시드 s2 · s3 · s4",
                "600 / 800 / 1000 K", "uma-s-1p1", "무질서 0.0 · cfg 1", "comp1_V0_k444.xyz", "modelc_V0_k663.xyz",
                "Python 3.12", "friction 0.02", "(omat)")
        need1 = ("최대 ≤ 1.5 Å", "S 의 가장 가까운 16e 자리 바뀜 (PS₄ 회전) 0", "4a ↔ 4d 바꿈 0",
                 "2×2×1 타일링 (248 원자 · 자리 수 ÷ 4 로 정규화 · G1 셈 ×4 = 20 · 80 · 240 · 20 · 80 · 240)",
                 "'한 Li-프레임이 사면체 둘 이상에 동시에 듦' = 0 %", "첫 미배정 프레임 비율을 기록",
                 "연속 2 프레임 (두 표본 사이 Δt = 100 fs)", "'48h 우물과 겹칠 수 있음' 표지", "1 프레임 (스파이크 포함)",
                 "연속 3 프레임 (Δt ≥ 200 fs)", "판정은 주 값 (2 프레임 · r 0.5) 만", "'unlogged'",
                 "(T · dt · 시드 · 평형 · 생산 · 저장) 이 빠지면 그 런은 제외", "'provenance_verified (pre-run_meta)'",
                 "시드 = 경로 s<N>", "aimd_results.json 값이 카드와 다르면 그대로 제외", "엄격히 안 겹침 (끝이 닿거나 같으면 겹침)",
                 "한쪽이 시드 2 면 '잠정' (같은 셋 조건)", "'이 시드 수로는 구별 안 됨'",
                 "|Δ| ≥ max(0.01, 비교에 든 모든 런의 그 양의 '앞 반 − 뒤 반' 차 절댓값 최댓값)",
                 "G6 결과가 없는 런은 통과 못 함 → 제외 (기록) · G5 (시드 ≥ 2) 는 G4 · G6 제외 뒤에",
                 "P · 결합 S · 자유 S · Cl 묶음을 다 본다",
                 "800 · 1000 K 는 두 계 모두 생산 100 ps (1,000 프레임) · G4 = 앞 · 뒤 50 ps · 600 K 는 200 ps 그대로 "
                 "(G4 = 앞 · 뒤 100 ps)", "머리 판정 = r_c 0.5 Å · r 0.5 Å 고정", "판정을 낮추는 경보만 (올리지 않는다)")
        miss = [s for s in need + need1 if s not in txt]
        chk(not miss and "active" in card.get("status", ""), f"카드 원문 (개정 1 포함) 에 같은 값 · 결정 active (빠짐 {miss})")
        chk(CAVEAT in txt, "교란 문장 (개정 1 Q8) = 카드 원문 그대로")
        chk(card_amend_keys(card) == CARD_AMEND_KEYS,
            "카드 개정 = 1 · 2 · 3 — 1 은 이 도구가 옮기고 2 · 3 은 기계만 (12-06 대조) · 개정 4 가 생기면 이 도구를 "
            "그것과 먼저 대조한다")
        chk(card_amend_keys({**card, "⏩_개정_4_시험": {}}) != CARD_AMEND_KEYS
            and card_amend_keys({k: v for k, v in card.items() if k != MACHINE_AMENDS[-1][1]}) != CARD_AMEND_KEYS,
            "[음성] 카드에 대조 안 한 개정이 붙거나 대조한 개정이 빠지면 잡는다")
        dec = REPO / "db/governance/decisions.json"
        if dec.exists():
            items = json.loads(dec.read_text(encoding="utf-8"))
            items = items.get("decisions", items) if isinstance(items, dict) else items
            chk(ledger_amends(items) == AMEND_IDS, "결정 원장에서 원 결정을 고친 결정 = 개정 1 · 2 · 3 (그 밖에 없다)")
            chk(ledger_amends(items + [{"id": "D-시험-amend4", "amends": [DECISION_ID]}]) != AMEND_IDS
                and ledger_amends([d for d in items if d.get("id") != MACHINE_AMENDS[0][0]]) != AMEND_IDS,
                "[음성] 원장에 새 개정이 붙거나 대조한 개정이 빠지면 잡는다")
            sta = {d.get("id"): d.get("decision_state") for d in items if isinstance(d, dict)}
            chk(all(sta.get(i) == "active" for i, _ in MACHINE_AMENDS), "기계 개정 2 · 3 은 active (사용자 결정)")
            stt = decision_states(dec)
            chk(stt[DECISION_ID] == "active" and stt[AMEND_ID] in ("proposed", "active"),
                f"원 결정 active · 개정 1 {stt[AMEND_ID]} (기록용 상태 읽기)")
    else:
        log("  · 카드 파일이 없어 원문 대조를 건너뛴다")
    chk(decision_states("/nonexistent/decisions.json") == {DECISION_ID: None, AMEND_ID: None},
        "[음성] 결정 원장을 못 읽으면 상태는 None (기록용 · 멈추지 않는다)")

    log("0b. G0 환경 고정 (Python 3.12 · site-analysis 1.11.0) — 다르면 멈춘다")
    import importlib.metadata as _md
    real_vi, real_ver = sys.version_info, _md.version
    try:
        sys.version_info = (3, 13, 0, "final", 0)
        stops(_check_env, SystemExit, "Python 3.13 (≥ 3.12 이지만 카드는 3.12) 이면 G0 멈춤", "Python")
        sys.version_info = real_vi
        _md.version = lambda name: "1.10.0" if name == "site-analysis" else real_ver(name)
        stops(_check_env, SystemExit, "site-analysis 1.10.0 이면 G0 멈춤 (카드 고정 1.11.0)", "1.10.0")

        def _missing(name):
            if name == "site-analysis":
                raise _md.PackageNotFoundError(name)
            return real_ver(name)
        _md.version = _missing
        stops(_check_env, SystemExit, "site-analysis 가 없으면 G0 멈춤", "없다")
    finally:
        sys.version_info, _md.version = real_vi, real_ver
    _check_env()
    chk(True, "되돌린 뒤 실제 환경은 G0 통과")

    Lshift = lambda c: np.array([x for x in itertools.product(range(-2, 3), repeat=3) if any(x)], float) @ c  # noqa: E731

    def nearest_image_margin(points_frac, centre_frac, c):
        """점 (이미지 포함 분율) 이 '중심에 가장 가까운 이미지' 경계까지 남은 거리 (Å) · 그 경계 쪽 단위 방향."""
        L_ = Lshift(c)
        d = np.asarray(points_frac, float) @ c - np.asarray(centre_frac, float) @ c
        m = (0.5 * np.einsum("ij,ij->i", L_, L_)[None, :] - d @ L_.T) / np.linalg.norm(L_, axis=1)[None, :]
        i, k = np.unravel_index(int(np.argmin(m)), m.shape)
        return float(m[i, k]), int(i), L_[k] / np.linalg.norm(L_[k])

    log("13. 카드 MD 설정 대조 (개정 1 Q5 · Q7) · G0 · 상태 (한 곳)")
    pr = parse_runner(RUN_TXT_SAMPLE)
    rnr = {"found": True, "ok": True, "commit": "c" * 40, "commit_given": "c" * 40, "path": RUNNER_REL, "sha256": "0" * 64,
           "fixed": pr["fixed"], "v0": pr["v0"]}
    good_sc = {"T_K": 600, "save_fs": 100.0, "n_frames": 2000, "prod_ps": 200.0, "dt_fs": 2.0}
    good_rm = {"label": "comp1", "seed": 2, "prod_ps": 200.0, "equilib_ps": 5.0, "supercell": [1, 1, 1],
               "uma_model": "uma-s-1p1", "v0_xyz": "/w/db/structures/comp1_V0_k444.xyz", "temperatures": [600.0],
               "save_traj": True}
    tp = Path("/runs/highT_reseed_traj_comp1/comp1/s2/d0.00_cfg0/T600/traj.xyz")

    def cs(system="comp1", path=tp, nf=2000, sc=good_sc, rmT=None, rmS=good_rm, runner=rnr):
        return card_settings_check(system, path, nf, sc, rmT, rmS, runner)

    def keys(lst):
        return {x.split(" ")[0].rstrip(":") for x in lst}

    r0 = cs()
    chk(r0["match"] and not r0["unverified"] and r0["halves_ok"] and r0["provenance"] == "run_meta" and
        r0["unlogged"]["friction"] == r0["unlogged"]["uma_task"] == r0["unlogged"]["thermostat"] == "unlogged" and
        r0["runner"]["commit"] == "c" * 40 and r0["runner"]["sha256"] == "0" * 64 and r0["expected"]["G4_half_ps"] == 100.0,
        "새 런: 카드 그대로면 통과 · 출처 run_meta · friction · UMA task · 온도계 = 'unlogged' + 러너 sha · 커밋 · G4 반 100 ps")
    for TT, nf_ in ((800, 1000), (1000, 1000)):
        rT = cs(path=Path(str(tp).replace("T600", f"T{TT}")), nf=nf_,
                sc=good_sc | {"T_K": TT, "prod_ps": 100.0, "n_frames": nf_}, rmS=good_rm | {"temperatures": [800.0, 1000.0],
                                                                                        "prod_ps": 100.0})
        chk(rT["match"] and rT["halves_ok"] and rT["expected"] == {"T_K": TT, "prod_ps": 100.0, "n_frames": 1000,
                                                                     "G4_half_ps": 50.0},
            f"새 런 {TT} K: 100 ps · 1,000 프레임 · G4 반 50 ps 가 카드 (개정 1 Q7)")
    rmT_ok = cs(rmT=good_rm, rmS=good_rm | {"temperatures": [800.0, 1000.0], "prod_ps": 100.0})
    chk(rmT_ok["match"] and rmT_ok["run_meta_source"].startswith("T<K>/run_meta.json"),
        "단계 2 가 s<N>/run_meta.json 을 덮어써도 러너의 호출별 사본 (T<K>/run_meta.json) 이 있으면 그것으로 대조한다")
    cases = (("시드 5 (run_meta)", dict(rmS=good_rm | {"seed": 5}), "seed"),
             ("경로 s3 ≠ run_meta 시드 2", dict(path=Path(str(tp).replace("/s2/", "/s3/"))), "seed"),
             ("dt 1 fs", dict(sc=good_sc | {"dt_fs": 1.0}), "dt_fs"),
             ("600 K 100 ps · 1,000 프레임", dict(sc=good_sc | {"prod_ps": 100.0, "n_frames": 1000}, nf=1000,
                                                  rmS=good_rm | {"prod_ps": 100.0}), "prod_ps"),
             ("800 K 200 ps · 2,000 프레임", dict(path=Path(str(tp).replace("T600", "T800")),
                                                  sc=good_sc | {"T_K": 800}, rmS=good_rm | {"temperatures": [800.0]}),
              "prod_ps"),
             ("800 K 1,000 프레임인데 200 ps 기록", dict(path=Path(str(tp).replace("T600", "T800")), nf=1000,
                                                      sc=good_sc | {"T_K": 800, "n_frames": 1000},
                                                      rmS=good_rm | {"temperatures": [800.0]}), "prod_ps"),
             ("600 K 인데 1,000 프레임", dict(nf=1000, sc=good_sc | {"n_frames": 1000}), "n_frames"),
             ("저장 50 fs", dict(sc=good_sc | {"save_fs": 50.0}), "save_fs"),
             ("700 K", dict(sc=good_sc | {"T_K": 700}, path=Path(str(tp).replace("T600", "T700")),
                            rmS=good_rm | {"temperatures": [700.0]}), "T_K"),
             ("경로 T800 ≠ sidecar 600", dict(path=Path(str(tp).replace("T600", "T800"))), "T_K"),
             ("평형 10 ps", dict(rmS=good_rm | {"equilib_ps": 10.0}), "equilib_ps"),
             ("셀 2×2×1", dict(rmS=good_rm | {"supercell": [2, 2, 1]}), "supercell"),
             ("UMA 판", dict(rmS=good_rm | {"uma_model": "uma-s-1p2"}), "uma_model"),
             ("라벨 modelc", dict(rmS=good_rm | {"label": "modelc"}), "label"),
             ("V0 다름", dict(rmS=good_rm | {"v0_xyz": "/w/comp1_backupA.xyz"}), "v0_xyz"),
             ("무질서 0.20", dict(path=Path(str(tp).replace("d0.00_cfg0", "d0.20_cfg0"))), "disorder_cfg_dir"),
             ("run_meta 생산 100 ps (다른 호출)", dict(rmS=good_rm | {"prod_ps": 100.0}), "run_meta"),
             ("run_meta 가 단계 2 의 것 (temperatures 800 · 1000)", dict(rmS=good_rm | {"temperatures": [800.0, 1000.0],
                                                                                         "prod_ps": 100.0}), "run_meta"),
             ("T<K> 사본이 이 런 것이 아니다 (s<N> 는 맞아도)", dict(rmT=good_rm | {"temperatures": [800.0]}), "run_meta"),
             ("aimd_results.json 에 T 없음", dict(sc={k: v for k, v in good_sc.items() if k != "T_K"}), "T_K"),
             ("aimd_results.json 에 dt 없음", dict(sc={k: v for k, v in good_sc.items() if k != "dt_fs"}), "dt_fs"),
             ("aimd_results.json 에 저장 간격 없음", dict(sc={k: v for k, v in good_sc.items() if k != "save_fs"}), "save_fs"),
             ("aimd_results.json 에 생산 없음", dict(sc={k: v for k, v in good_sc.items() if k != "prod_ps"}), "prod_ps"),
             ("aimd_results.json 이 없다", dict(sc=None), "T_K"),
             ("run_meta 에 시드 없음", dict(rmS={k: v for k, v in good_rm.items() if k != "seed"}), "seed"),
             ("run_meta 에 평형 없음", dict(rmS={k: v for k, v in good_rm.items() if k != "equilib_ps"}), "equilib_ps"),
             ("comp1 에 run_meta 가 없다 (옛 런으로 안 본다)", dict(rmS=None), "run_meta"))
    for what, kw, key in cases:
        r_ = cs(**kw)
        chk(not r_["match"] and key in keys(r_["mismatches"]), f"[음성] 새 런 설정 대조: {what} → excluded ({key})")
    chk(not cs(nf=1000)["halves_ok"] and not cs(sc=good_sc | {"save_fs": 50.0})["halves_ok"],
        "설정 대조: 그 온도의 프레임 수 · 100 fs 가 아니면 G4 의 앞 · 뒤 반이 정의되지 않는다")
    rn0 = cs(runner={"found": False, "why": "x"})
    chk(rn0["match"] and "runner" in keys(rn0["unverified"]), "새 런: 러너를 못 읽으면 '못 봄' (제외 아님 · 카드는 적으라고만 한다)")
    ru = cs(path=Path("/tmp/somewhere/traj.xyz"), rmS=good_rm)
    chk(ru["match"] and {"T_K", "seed"} <= keys(ru["unverified"]) and "disorder_cfg_dir" in keys(ru["unverified"]),
        "설정 대조: 경로가 드라이버 배치가 아니면 경로 대조는 '못 봄' 으로 적고 빼지 않는다 (없음 ≠ 다름)")
    rmo = {k: v for k, v in good_rm.items() if k not in ("supercell", "uma_model", "label", "v0_xyz")}
    rmo_r = cs(rmS=rmo)
    chk(rmo_r["match"] and {"supercell", "uma_model", "label", "v0_xyz"} <= keys(rmo_r["unverified"]),
        "새 런: run_meta 의 셀 · UMA 판 · 라벨 · V0 가 없으면 '못 봄' (남아야 할 여섯과 다르다)")
    tpo = Path("/data/work/runs/highT_reseed_traj/modelc/s3/d0.00_cfg0/T800/traj.xyz")
    sc_o = {"T_K": 800, "save_fs": 100.0, "n_frames": 1000, "prod_ps": 100.0, "dt_fs": 2.0}

    def cso(path=tpo, nf=1000, sc=sc_o, runner=rnr, system="modelc"):
        return card_settings_check(system, path, nf, sc, None, None, runner)

    ro = cso()
    chk(ro["match"] and ro["provenance"] == PRE_RUN_META and ro["checked"]["seed"]["have"] == 3 and
        ro["checked"]["friction"]["have"] == 0.02 and ro["checked"]["uma_task"]["have"] == "omat" and
        "thermostat" in ro["unlogged"] and "friction" not in ro["unlogged"],
        "옛 런 (modelc · run_meta 없음): 'provenance_verified (pre-run_meta)' · 시드 = 경로 s3 · 평형 · friction · UMA = 러너 판")
    ro6 = cso(path=Path(str(tpo).replace("T800", "T600")), nf=2000, sc=sc_o | {"T_K": 600, "n_frames": 2000, "prod_ps": 200.0})
    chk(ro6["match"] and ro6["halves_ok"] and ro6["expected"]["G4_half_ps"] == 100.0, "옛 런 600 K: 200 ps · 2,000 프레임")
    bad_fx = lambda **kw: rnr | {"fixed": pr["fixed"] | kw}                                   # noqa: E731
    ocases = (("800 K 인데 aimd_results 200 ps", dict(sc=sc_o | {"prod_ps": 200.0}), "prod_ps"),
              ("aimd_results 에 dt 없음", dict(sc={k: v for k, v in sc_o.items() if k != "dt_fs"}), "dt_fs"),
              ("aimd_results 가 없다", dict(sc=None), "T_K"),
              ("경로에 s<N> 이 없다", dict(path=Path("/x/modelc/run/d0.00_cfg0/T800/traj.xyz")), "seed"),
              ("경로 시드 5", dict(path=Path(str(tpo).replace("/s3/", "/s5/"))), "seed"),
              ("러너를 못 읽었다", dict(runner={"found": False, "why": "git 이 그 커밋을 모른다"}), "runner"),
              ("러너 드라이버 줄이 하나가 아니다", dict(runner=rnr | {"ok": False}), "runner"),
              ("러너 friction 0.05", dict(runner=bad_fx(friction=0.05)), "friction"),
              ("러너 평형 10 ps", dict(runner=bad_fx(equilib_ps=10.0)), "equilib_ps"),
              ("러너 UMA task omol", dict(runner=bad_fx(uma_task="omol")), "uma_task"),
              ("러너 UMA 판", dict(runner=bad_fx(uma_model="uma-s-1p2")), "uma_model"),
              ("러너 평형이 셸 변수 (고정값 아님)", dict(runner=bad_fx(equilib_ps=None)), "equilib_ps"),
              ("러너 dt 1 fs", dict(runner=bad_fx(dt_fs=1.0)), "runner.dt_fs"),
              ("러너 저장 50 fs", dict(runner=bad_fx(save_fs=50.0)), "runner.save_fs"),
              ("러너 무질서 0.2", dict(runner=bad_fx(disorder_levels="0.2")), "runner.disorder_levels"),
              ("러너 cfg 3", dict(runner=bad_fx(n_configs="3")), "runner.n_configs"),
              ("러너에 --save_traj 없음", dict(runner=bad_fx(save_traj=False)), "runner.save_traj"),
              ("러너에 V0[modelc] 없음", dict(runner=rnr | {"v0": {"b2o3": "b2o3_relaxV0.xyz"}}), "runner.v0"),
              ("comp1 은 run_meta 가 없어도 옛 런이 아니다", dict(system="comp1"), "run_meta"))
    for what, kw, key in ocases:
        r_ = cso(**kw)
        chk(not r_["match"] and key in keys(r_["mismatches"]), f"[음성] 옛 런 설정 대조: {what} → excluded ({key})")
    rst = card_settings_check("modelc", tpo, 1000, sc_o, None, {"temperatures": [600.0], "prod_ps": 200.0, "seed": 3}, rnr)
    chk(not rst["match"] and rst["provenance"] is None and "run_meta" in keys(rst["mismatches"]),
        "[음성] 옛 런: modelc 라도 다른 호출의 run_meta.json 이 있으면 옛 런으로 보지 않는다 (출처 없음 → 제외)")
    clean = {"git_dirty": False, "git_last_commit_for_tool": "f" * 40, "sha256": "0" * 64}
    chk(g0_gate(80, clean)["pass"], "G0: selftest 통과 · 도구 커밋 · 깨끗 → 통과")
    for what, n_, tool_ in (("selftest 건너뜀", None, clean), ("도구를 고친 채", 80, clean | {"git_dirty": True}),
                            ("git 을 못 읽음 (저장소 밖 사본)", 80, clean | {"git_dirty": None}),
                            ("도구 커밋 없음", 80, clean | {"git_last_commit_for_tool": None})):
        chk(not g0_gate(n_, tool_)["pass"], f"[음성] G0: {what} → 못 지남")
    g0p, g0f = g0_gate(80, clean), g0_gate(None, clean)
    sok, sbad = cs(), cs(rmS=good_rm | {"seed": 5})
    chk(run_status(g0p, sok, {"pass": True}).startswith("ok — G0–G4 · G1b") and "run_meta" in run_status(g0p, sok, {"pass": True})
        and PRE_RUN_META in run_status(g0p, ro, {"pass": True}), "상태: 다 지나면 ok (설정 출처를 적는다)")
    chk(run_status(g0f, sok, {"pass": True}).startswith("excluded — G0"), "[음성] 상태: G0 못 지나면 G4 가 지나도 excluded")
    chk(run_status(g0p, sbad, {"pass": True}).startswith("excluded — 카드 설정"), "[음성] 상태: 카드 설정과 다르면 excluded")
    chk(run_status(g0p, sok, {"pass": False}).startswith("not_converged"), "[음성] 상태: G4 못 지나면 not_converged")
    st_u = run_status(g0p, ru, {"pass": True})
    chk(st_u.startswith("ok") and "못 본 설정" in st_u, "상태: 못 본 설정은 ok 에 덧붙여 적는다 (빼지 않는다)")

    log("14. occupancy 기록 (짧은 합성 궤적 · 드라이버 폴더 배치 · --skip_selftest · 러너 기록은 바꿔 끼움)")
    syE, poE, ceE, _ = _synthetic("cubic", A1)
    frE = build_frame(syE, poE, ceE)
    t5 = [np.asarray(t["ref_frac"]) @ ceE for t in frE["tetrahedra"] if t["type"] == 5][:24]
    syE = np.array(list(syE) + ["Li"] * 24)
    poE = np.concatenate([poE, np.array(t5)])
    syM, poM, ceM, _ = _synthetic("prim60", A6, cl_on_4d=3, rot=ROT)
    frM0 = build_frame(syM, poM, ceM)
    t5m = [np.asarray(t["ref_frac"]) @ ceM for t in frM0["tetrahedra"] if t["type"] == 5][:27]
    syM = np.array(list(syM) + ["Li"] * 27)
    poM = np.concatenate([poM, np.array(t5m)])
    real_rr = globals()["runner_record"]
    globals()["runner_record"] = lambda commit, repo=None: rnr | {"commit_given": commit}
    try:
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "comp1" / "s2"
            tdir = run / CARD_CFG_DIR / "T600"
            tdir.mkdir(parents=True)
            _write_xyz(tdir / "traj.xyz", [(syE, poE, ceE)] * 4)
            (tdir / "aimd_results.json").write_text(json.dumps(good_sc | {"n_frames": 4}))
            (run / "run_meta.json").write_text(json.dumps(good_rm))
            mrun = Path(td) / "modelc" / "s3"
            mdir = mrun / CARD_CFG_DIR / "T800"
            mdir.mkdir(parents=True)
            _write_xyz(mdir / "traj.xyz", [(syM, poM, ceM)] * 4)
            (mdir / "aimd_results.json").write_text(json.dumps(sc_o | {"n_frames": 4}))
            gdir = Path(td) / "comp1" / "s4" / CARD_CFG_DIR / "T600"
            gdir.mkdir(parents=True)
            iSg = int(np.where(syE == "S")[0][0])
            g1b_frames = [poE] * 5 + [_with(poE, iSg, poE[iSg] + np.array([0.0, 0.0, 1.9]))] + [poE] * 4
            _write_xyz(gdir / "traj.xyz", [(syE, p_, ceE) for p_ in g1b_frames])
            (gdir / "aimd_results.json").write_text(json.dumps(good_sc | {"n_frames": 10}))
            (gdir.parent.parent / "run_meta.json").write_text(json.dumps(good_rm | {"seed": 4}))
            cdir = Path(td) / "comp1" / "s3" / CARD_CFG_DIR / "T600"
            cdir.mkdir(parents=True)
            _write_xyz(cdir / "traj.xyz", [(syE, poE, ceE)] * 4)
            (cdir / "aimd_results.json").write_text(json.dumps(good_sc | {"n_frames": 4}))
            (cdir.parent.parent / "run_meta.json").write_text(json.dumps(good_rm | {"seed": 3, "temperatures": [800.0, 1000.0],
                                                                                    "prod_ps": 100.0}))
            (cdir / "run_meta.json").write_text(json.dumps(good_rm | {"seed": 3}))
            outs = [Path(td) / f"occ{i}.json" for i in range(5)]
            with contextlib.redirect_stdout(io.StringIO()):
                rcs_ = [main(["occupancy", "--traj", str(tdir / "traj.xyz"), "--system", "comp1", "--skip_selftest",
                              "--runner_commit", "HEAD", "--out", str(outs[0])]),
                        main(["occupancy", "--traj", str(tdir / "traj.xyz"), "--system", "modelc", "--skip_selftest",
                              "--runner_commit", "HEAD", "--out", str(outs[1])]),
                        main(["occupancy", "--traj", str(mdir / "traj.xyz"), "--system", "modelc", "--skip_selftest",
                              "--runner_commit", "HEAD", "--out", str(outs[2])]),
                        main(["occupancy", "--traj", str(gdir / "traj.xyz"), "--system", "comp1", "--skip_selftest",
                              "--runner_commit", "HEAD", "--out", str(outs[3])]),
                        main(["occupancy", "--traj", str(cdir / "traj.xyz"), "--system", "comp1", "--skip_selftest",
                              "--runner_commit", "HEAD", "--out", str(outs[4])])]
            r1, r2, r3, r4, r5 = (json.loads(o.read_text()) for o in outs)
            with contextlib.redirect_stderr(io.StringIO()):
                stops(lambda: main(["occupancy", "--traj", str(tdir / "traj.xyz"), "--system", "comp1", "--skip_selftest",
                                    "--out", str(Path(td) / "occ_norunner.json")]), SystemExit,
                      "occupancy: --runner_commit 없이는 시작하지 않는다 (러너 판이 기록 · 옛 런 대조의 출처)")
    finally:
        globals()["runner_record"] = real_rr
    chk(rcs_[0] == 0 and r1["schema"] == SCHEMA_OCC and r1["status"].startswith("excluded — G0")
        and keys(r1["card_settings"]["mismatches"]) == {"n_frames"} and not r1["card_settings"]["unverified"]
        and r1["G1"]["pass"] and r1["G1b"]["pass"] and r1["G4"]["pass"] is False
        and r1["occupancy_by_rc"][str(RC_MAIN)]["p_k"]["5"] == 1.0 and r1["inputs"]["run_meta"]["content"]["seed"] == 2
        and r1["run"] == {"system": "comp1", "T_K": 600.0, "seed": 2} and r1["inputs"]["runner"]["commit_given"] == "HEAD"
        and set(r1["q24"]) == {q_key(r, m) for r, m in Q_SET} and abs(r1["d_48h_24g_A"]["mean"] - A1 * math.sqrt(2) / 16) < 1e-9
        and r1["tiling"]["reps"] == [1, 1, 1] and r1["amendment"] == AMEND_ID and r1["inputs"]["run_meta_T"]["found"] is False,
        "occupancy (comp1): 기록 (sidecar · run_meta · 러너) 대조 · G0 건너뜀 → excluded · 4 프레임 → n_frames 만 다름 · "
        "p_5 = 1 · q 표 · 48h–24g · (계, T, 시드) · 타일 없음")
    chk(rcs_[1] == 2 and r2["status"].startswith("STOP_G1") and "occupancy_by_rc" not in r2 and "q24" not in r2,
        "[음성] occupancy: 계를 잘못 주면 (comp1 궤적을 modelc 로) STOP_G1 · 값을 싣지 않는다")
    chk(rcs_[2] == 0 and r3["tiling"]["reps"] == [2, 2, 1] and r3["tiling"]["G1_analysis_cell"]["counts_type0_5"] ==
        [20, 80, 240, 20, 80, 240] and r3["G1"]["counts_type0_5"] == [5, 20, 60, 5, 20, 60]
        and r3["card_settings"]["provenance"] == PRE_RUN_META and r3["run"]["seed"] == 3
        and r3["occupancy_by_rc"][str(RC_MAIN)]["p_k"]["5"] == 1.0 and r3["occupancy_by_rc"][str(RC_MAIN)]["li_frames"] == 4 * 108,
        "occupancy (modelc 옛 런): 분석 2×2×1 (G1 20 · 80 · 240 · …) · 원래 셀 G1 170 · 출처 pre-run_meta · 시드 경로 s3 · p_5 = 1")
    chk(rcs_[3] == 2 and r4["status"].startswith("STOP_G1b") and "occupancy_by_rc" not in r4 and "q24" not in r4
        and r4["G1b"]["pass"] is False and r4["stop_values"]["G1b"]["max_dist_A"] > G1B_MAX_A,
        "[음성] occupancy: 16e S 하나가 한 프레임에 1.9 Å 뛰면 STOP_G1b · 값을 싣지 않는다 (개정 1 Q1)")
    chk(rcs_[4] == 0 and r5["card_settings"]["run_meta_source"].startswith("T<K>/run_meta.json")
        and keys(r5["card_settings"]["mismatches"]) == {"n_frames"} and r5["run"]["seed"] == 3
        and r5["inputs"]["run_meta_T"]["content"]["temperatures"] == [600.0]
        and r5["inputs"]["run_meta"]["content"]["temperatures"] == [800.0, 1000.0],
        "occupancy: 단계 2 가 s<N>/run_meta.json 을 덮어쓴 600 K 런은 러너의 T<K>/run_meta.json 사본으로 대조한다 (n_frames 만 다름)")

    log("14b. settings (점검 전용 · 블록 0 · 계산 없음): occupancy 와 같은 설정 대조 · 리더 · 조성 · 프레임 수 · 종료 0 / 2")
    rr_now = {"r": rnr}
    globals()["runner_record"] = lambda commit, repo=None: rr_now["r"] | {"commit_given": commit}
    try:
        with tempfile.TemporaryDirectory() as td:
            src_ = Path(td) / "frames1000.xyz"
            _write_xyz(src_, [(syM, poM, ceM)] * 1000)                  # modelc 꼴 62 원자 · 1,000 프레임 (800 / 1000 K 길이)
            foreign = good_rm | {"label": "modelc", "seed": 4, "temperatures": [600.0], "prod_ps": 200.0,
                                 "v0_xyz": "/w/db/structures/modelc_V0_k663.xyz"}

            def lay(case, seed, T, sc, rmS=None, rmT=None):
                d_ = Path(td) / case / "modelc" / f"s{seed}" / CARD_CFG_DIR / f"T{T}"
                d_.mkdir(parents=True)
                shutil.copyfile(src_, d_ / "traj.xyz")
                (d_ / "aimd_results.json").write_text(json.dumps(sc))
                if rmS is not None:
                    (d_.parent.parent / "run_meta.json").write_text(json.dumps(rmS))
                if rmT is not None:
                    (d_ / "run_meta.json").write_text(json.dumps(rmT))
                return str(d_ / "traj.xyz")
            p_old = lay("old", 3, 800, sc_o)
            p_prod = lay("prod", 3, 800, sc_o | {"prod_ps": 200.0})
            p_nf = lay("nf", 2, 1000, sc_o | {"T_K": 1000, "n_frames": 999})
            p_for = lay("foreign", 4, 800, sc_o, rmS=foreign)
            p_cp = lay("copy", 4, 1000, sc_o | {"T_K": 1000}, rmS=foreign,
                       rmT=foreign | {"temperatures": [800.0, 1000.0], "prod_ps": 100.0})

            def st_(*args, out=None):
                with contextlib.redirect_stdout(io.StringIO()) as b_:
                    rc_ = main(["settings", *args, "--runner_commit", "5fcea55e6"] + (["--out", out] if out else []))
                return rc_, b_.getvalue(), (json.loads(Path(out).read_text()) if out else None)
            rcA, tA, jA = st_("--traj", p_old, "--system", "modelc", out=str(Path(td) / "a.json"))
            rowA = jA["rows"][0]
            chk(rcA == 0 and jA["schema"] == SCHEMA_SETTINGS and rowA["match"] and rowA["card_settings"]["provenance"] == PRE_RUN_META
                and rowA["traj"]["sha256"] == _sha256(p_old) and rowA["n_frames"] == 1000 and "설정 대조 1/1 일치" in tA
                and "값은 안 냈다" in tA and jA["runner"]["commit_given"] == "5fcea55e6" and rowA["inputs"]["run_meta"]["found"] is False,
                "settings: 옛 modelc 런 (run_meta 없음 · 800 K 100 ps · 1,000 프레임) → 일치 · 출처 pre-run_meta · 궤적 sha256 · 종료 0")
            rcC, tC, jC = st_("--traj", p_cp, "--system", "modelc", out=str(Path(td) / "c.json"))
            chk(rcC == 0 and jC["rows"][0]["card_settings"]["provenance"] == "run_meta"
                and jC["rows"][0]["card_settings"]["run_meta_source"].startswith("T<K>/run_meta.json"),
                "settings: s<N>/run_meta.json 이 다른 호출이어도 T<K>/run_meta.json 사본이 이 런 것이면 그것으로 (occupancy 와 같다)")
            rcB, tB, jB = st_("--traj", p_old, p_prod, "--system", "modelc", out=str(Path(td) / "b.json"))
            chk(rcB == 2 and [r_["match"] for r_ in jB["rows"]] == [True, False] and "설정 대조 1/2 일치" in tB
                and "prod_ps" in keys(jB["rows"][1]["problems"]) and "⛔ 다름" in tB,
                "[음성] settings: 둘 중 하나가 800 K 200 ps (aimd_results) 면 1/2 일치 · 종료 2")
            rcN, _, jN = st_("--traj", p_nf, "--system", "modelc", out=str(Path(td) / "n.json"))
            chk(rcN == 2 and any("aimd_results.json n_frames 999" in x for x in jN["rows"][0]["problems"]),
                "[음성] settings: 궤적 1,000 프레임 ≠ aimd_results.json n_frames 999 → 다름 · 종료 2")
            rcF, _, jF = st_("--traj", p_for, "--system", "modelc", out=str(Path(td) / "f.json"))
            chk(rcF == 2 and jF["rows"][0]["card_settings"]["provenance"] is None and "run_meta" in keys(jF["rows"][0]["problems"]),
                "[음성] settings: modelc 라도 다른 호출의 s<N>/run_meta.json 이 있으면 옛 런으로 안 본다 → 다름 · 종료 2")
            rcS, _, jS = st_("--traj", p_old, "--system", "comp1", out=str(Path(td) / "s.json"))
            chk(rcS == 2 and any(x.startswith("조성 ") for x in jS["rows"][0]["problems"]),
                "[음성] settings: modelc 궤적을 comp1 로 주면 조성이 다르다 · 종료 2")
            dC = Path(td) / "c1" / "comp1" / "s2" / CARD_CFG_DIR / "T800"
            dC.mkdir(parents=True)
            _write_xyz(dC / "traj.xyz", [(syE, poE, ceE)] * 1000)        # comp1 조성 · run_meta 없음 · 나머지는 카드 그대로
            (dC / "aimd_results.json").write_text(json.dumps(sc_o))
            rcK, _, jK = st_("--traj", str(dC / "traj.xyz"), "--system", "comp1", out=str(Path(td) / "k.json"))
            chk(rcK == 2 and jK["rows"][0]["card_settings"]["provenance"] is None and "run_meta" in keys(jK["rows"][0]["problems"])
                and not any(x.startswith("조성 ") for x in jK["rows"][0]["problems"]),
                "[음성] settings: comp1 (조성 맞음) 은 run_meta 가 없으면 옛 런으로 안 본다 — 그 계의 규칙으로 대조한다 · 종료 2")
            p_cut = lay("cut", 3, 800, sc_o)
            Path(p_cut).write_text("\n".join(Path(p_cut).read_text().splitlines()[:-3]) + "\n")
            rcT, tT, jT = st_("--traj", p_cut, str(Path(td) / "nope" / "traj.xyz"), p_old, "--system", "modelc",
                              out=str(Path(td) / "t.json"))
            chk(rcT == 2 and [r_["match"] for r_ in jT["rows"]] == [False, False, True] and "잘렸다" in jT["rows"][0]["problems"][0]
                and "없다" in jT["rows"][1]["problems"][0] and "설정 대조 1/3 일치" in tT,
                "[음성] settings: 잘린 궤적 · 없는 파일은 그 줄만 '다름 (리더)' 으로 적고 다음 궤적까지 본다 · 종료 2")
            rr_now["r"] = {"found": False, "why": "git 이 그 커밋을 모른다"}
            rcR, tR, _ = st_("--traj", p_old, "--system", "modelc")
            chk(rcR == 2 and "못 읽음" in tR and "runner" in tR,
                "[음성] settings: 러너 git 판을 못 읽으면 옛 런은 다름 (평형 · friction · UMA 의 출처가 없다) · 종료 2")
    finally:
        globals()["runner_record"] = real_rr

    log("15. G1b (개정 1 Q1): 골격 원자 최대 거리 ≤ 1.5 Å · 16e 자리 바뀜 0 · 4a ↔ 4d 바꿈 0 (손으로 짠 8 Å 셀 · 2진 정확값)")
    cell8 = np.diag([8.0, 8.0, 8.0])
    sy8 = np.array(["S", "S", "Cl", "S", "Li"])
    X8 = np.array([[1.0, 1.0, 1.0], [4.5, 1.0, 1.0], [1.0, 5.0, 1.0], [5.0, 5.0, 1.0], [3.0, 3.0, 4.0]])
    fr8 = {"labels": {"by_atom": {0: "16e", 1: "16e", 2: "4a", 3: "4d"}}, "a_A": 8.0,
           "ideal_anion_frac_by_atom": {i: (X8[i] / 8.0).tolist() for i in range(4)}}

    def g1b_of(moves, base=X8):
        frs = [base.copy() for _ in range(len(moves))]
        for k, mv in enumerate(moves):
            for i, dv in mv.items():
                frs[k][i] = base[i] + np.asarray(dv, float)
        trk8 = track_framework(sy8, frs, cell8)
        return g1b_gate(sy8, frs, cell8, fr8, trk8, mean_structure(frs, trk8))

    z = lambda d: {0: (0.0, 0.0, d)}                                    # noqa: E731
    gq0 = g1b_of([{}] * 4)
    chk(gq0["pass"] and gq0["max_dist_A"] == 0.0 and gq0["S16e_nearest_switches"] == 0, "G1b: 가만있는 틀은 통과 (거리 0)")
    gq1 = g1b_of([{}, z(2.0), z(4.0), z(2.0)])
    chk(gq1["pass"] and gq1["max_dist_A"] == 1.5 and gq1["worst_atom"] == 0 and gq1["over_threshold"]["atom_frames"] == 0,
        "G1b: 표류 뺀 거리 최대 = 1.5 Å 정확히는 통과 (≤ · 2진 정확값 · 넘은 원자-프레임 0)")
    gq2 = g1b_of([{}, z(2.0), z(4.5), z(2.0)])
    chk(not gq2["pass"] and gq2["max_dist_A"] > 1.5 and gq2["S16e_nearest_switches"] == 0 and gq2["free_4a4d_class_swaps"] == 0,
        "[음성] G1b: 거리 1.78 Å (> 1.5) 면 못 지난다 — 자리 바뀜 · 4a ↔ 4d 없이 거리만으로")
    chk(gq2["per_species_max_A"]["S"] == gq2["max_dist_A"] and gq2["per_species_max_A"]["Cl"] < 1.5,
        "G1b 진단: 원소별 최대 (S = 전체 최대 · Cl 은 그 아래)")
    chk(gq2["over_threshold"] == gq2["over_threshold"] | {"atom_frames": 2, "atoms": 1, "longest_run_frames": 1},
        "G1b 진단: 넘은 원자-프레임 2 (프레임 0 · 2) · 원자 1 · 가장 긴 연속 1 (판정과 따로 적는다)")
    gq2b = g1b_of([{}, z(2.0), z(4.0), z(6.0), z(8.0), z(10.0), z(8.0), z(6.0)])
    chk(gq2b["over_threshold"]["longest_run_frames"] >= 3 and gq2b["over_threshold"]["atoms"] == 1,
        "G1b 진단: 한 원자가 여러 프레임 이어서 넘으면 가장 긴 연속이 길다 (홉 · 회전 쪽)")
    gq3 = g1b_of([{}, {0: (2.5, 0.0, 0.0)}, {}, {}])
    chk(not gq3["pass"] and gq3["max_dist_A"] <= 1.5 and gq3["S16e_nearest_switches"] == 2 and gq3["S16e_li_frames_off_pair"] == 1,
        "[음성] G1b: 16e S 가 이웃 16e 자리 쪽으로 (표류 뺀 1.875 Å · 이웃 자리까지 1.625 Å) 가면 거리 ≤ 1.5 여도 못 지난다 "
        "(바뀜 2 = 나가고 들어옴)")
    base4a = X8.copy()
    base4a[2] = X8[2] + np.array([1.0, 0.0, 0.0])                      # 4a 음이온이 늘 4d 쪽으로 1 Å 치우쳐 있다
    gq4 = g1b_of([{}] + [{2: (1.5, 0.0, 0.0)}] + [{}] * 6, base=base4a)
    chk(not gq4["pass"] and gq4["max_dist_A"] <= 1.5 and gq4["free_4a4d_class_swaps"] == 1 and gq4["S16e_nearest_switches"] == 0,
        "[음성] G1b: 4a 음이온의 가장 가까운 자유 자리가 4d 가 되면 (거리 ≤ 1.5) 못 지난다 (4a ↔ 4d 바꿈 1)")
    gq5 = g1b_of([{1: (0.0, 0.0, 0.5)}] * 3)
    chk(gq5["pass"] and gq5["S16e_nearest_switches"] == 0, "G1b: 짝 자리에서 0.5 Å 떨어져 가만있는 S 는 통과 (바뀜은 자리로 센다)")
    gq6 = g1b_of([{0: (2.0, 0.0, 0.0)}] * 3)
    chk(not gq6["pass"] and gq6["max_dist_A"] == 0.0 and gq6["S16e_nearest_switches"] == 1 and gq6["S16e_li_frames_off_pair"] == 3,
        "[음성] G1b: 처음부터 이웃 16e 자리가 더 가까운 S (가만있어 거리 0) 도 못 지난다 — 첫 프레임의 어긋남도 바뀜으로 센다")
    sy8b = np.array(["S", "S", "Cl", "S", "Cl", "Li"])
    X8b = np.array([[1.0, 1.0, 1.0], [4.5, 1.0, 1.0], [1.0, 5.0, 1.0], [5.0, 5.0, 1.0], [1.0, 5.0, 4.5], [3.0, 3.0, 6.0]])
    fr8b = {"labels": {"by_atom": {0: "16e", 1: "16e", 2: "4a", 3: "4d", 4: "4a"}}, "a_A": 8.0,
            "ideal_anion_frac_by_atom": {i: (X8b[i] / 8.0).tolist() for i in range(5)}}
    base8b = X8b.copy()
    base8b[2] = X8b[2] + np.array([0.0, 0.0, 1.0])                    # 4a 음이온이 다른 4a 자리 쪽으로 늘 1 Å
    frs8b = [base8b.copy() for _ in range(8)]
    frs8b[1][2] = base8b[2] + np.array([0.0, 0.0, 1.0])
    trk8b = track_framework(sy8b, frs8b, cell8)
    gq7 = g1b_gate(sy8b, frs8b, cell8, fr8b, trk8b, mean_structure(frs8b, trk8b))
    chk(gq7["pass"] and gq7["free_4a4d_class_swaps"] == 0 and gq7["free_frames_off_pair"] == 1,
        "G1b: 같은 종류 (4a → 4a) 자리 쪽으로 가까워진 것은 4a ↔ 4d 바꿈이 아니다 (판정 통과 · 진단 어긋남 1)")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    iS16 = [k for k, v in build_frame(sy, po, ce)["labels"]["by_atom"].items() if v == "16e"][0]
    trG = [po] * 9 + [_with(po, iS16, po[iS16] + np.array([0.0, 0.0, 2.4]))] + [po] * 10
    stops(lambda: analyse(sy, trG, ce, None), GateStop, "analyse 배선: 16e S 가 한 프레임 2.4 Å 뛰면 G1b 로 멈춘다", "G1b")
    real_g1b = globals()["g1b_gate"]
    globals()["g1b_gate"] = lambda *a_, **k_: real_g1b(*a_, **k_) | {"pass": False}
    try:
        stops(lambda: analyse(sy, [po] * 4, ce, None), GateStop, "analyse 배선: G1b 가 못 지나면 (값과 무관) 멈춘다", "G1b")
    finally:
        globals()["g1b_gate"] = real_g1b

    log("16. G6 (개정 1 Q6 G6_묶기): 네 묶음 β < 0.3 · 궤적 sha256 에 묶음 · msd_diffusive_check.framework_split 그대로")
    gg_ok = {g: {"n": 4, "beta": 0.1} for g in G6_GROUPS}
    chk(g6_judge(gg_ok)["pass"], "G6: P · 결합 S · 자유 S · Cl 모두 β 0.1 → 통과")
    for what, gg_, needle in (("P β 0.3 (엄격 < 0.3)", gg_ok | {"P": {"n": 4, "beta": 0.3}}, "P β"),
                              ("결합 S β 0.31", gg_ok | {"bonded_S": {"n": 16, "beta": 0.31}}, "bonded_S"),
                              ("자유 S 묶음 없음", {k: v for k, v in gg_ok.items() if k != "free_S"}, "free_S"),
                              ("Cl β 없음", gg_ok | {"Cl": {"n": 4, "beta": None}}, "Cl"),
                              ("Cl β NaN", gg_ok | {"Cl": {"n": 4, "beta": float("nan")}}, "Cl"),
                              ("값 없음", None, "없다")):
        j_ = g6_judge(gg_)
        chk(not j_["pass"] and any(needle in w for w in j_["why_not"]), f"[음성] G6: {what} → 못 지남")
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td) / "T600"
        tdir.mkdir()
        _write_xyz(tdir / "traj.xyz", [(syE, poE, ceE)] * 2)
        (tdir / "aimd_results.json").write_text(json.dumps(good_sc))
        seen_call = {}

        def stub(json_path, lo, hi, save_fs=None, beta=0.1):
            seen_call.update(path=str(json_path), lo=lo, hi=hi, save_fs=save_fs)
            return {"groups": {g: {"n": 4, "beta": beta, "msd_end_A2": 0.5, "judged": False} for g in G6_GROUPS},
                    "verdict": "inconsistent_with_elementwise"}
        g6r = g6_record(tdir / "traj.xyz", split=stub)
        chk(g6r["schema"] == SCHEMA_G6 and g6r["traj"]["sha256"] == _sha256(tdir / "traj.xyz") and g6r["judge"]["pass"]
            and g6r["window_ps"] == [2.0, 50.0] and seen_call == {"path": str(tdir / "msd.json"), "lo": 2.0, "hi": 50.0,
                                                                   "save_fs": 100.0} and g6r["save_fs_source"] == "aimd_results.json",
            "g6: framework_split 을 창 2–50 ps · 그 런의 save_fs (aimd_results) 로 부르고 궤적 sha256 에 묶는다")
        chk(g6r["tool"]["msd_diffusive_check"]["sha256"] == _sha256(HERE / "msd_diffusive_check.py")
            and g6r["tool"]["function"] == "msd_diffusive_check.framework_split" and g6r["tool"]["self"]["sha256"] == _sha256(
                Path(__file__).resolve()), "g6 기록: G6 도구 (msd_diffusive_check.py) 와 이 도구의 sha256 을 같이 적는다")
        (tdir / "aimd_results.json").write_text(json.dumps(good_sc | {"save_fs": 50.0}))
        chk(g6_record(tdir / "traj.xyz", split=stub)["save_fs"] == 50.0 and seen_call["save_fs"] == 50.0,
            "g6: framework_split 에 넘기는 save_fs 는 그 런의 aimd_results 값 (50 fs 면 50 — 가정하지 않는다)")
        (tdir / "aimd_results.json").write_text(json.dumps(good_sc))
        real_g6r = globals()["g6_record"]
        globals()["g6_record"] = lambda traj_, save_fs=None, split=None: real_g6r(traj_, save_fs=save_fs, split=stub)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as buf6:
                rc6 = main(["g6", "--traj", str(tdir / "traj.xyz"), "--out", str(tdir / "g6.json")])
        finally:
            globals()["g6_record"] = real_g6r
        g6c = json.loads((tdir / "g6.json").read_text())
        chk(rc6 == 0 and g6c["judge"]["pass"] and g6c["traj"]["sha256"] == _sha256(tdir / "traj.xyz") and "G6 통과" in
            buf6.getvalue(), "g6 (명령줄): 기록 JSON 을 쓰고 화면에 판정을 찍는다")
        chk(not g6_record(tdir / "traj.xyz", split=lambda *a_, **k_: stub(*a_, **k_, beta=0.4))["judge"]["pass"],
            "[음성] g6: β 0.4 면 기록의 판정도 못 지남")
        g6n = g6_record(tdir / "traj.xyz", split=lambda *a_, **k_: None)
        chk(g6n["groups"] is None and not g6n["judge"]["pass"], "[음성] g6: framework_split 이 아무것도 못 내면 (ase 없음 등) 못 지남")

        def touching(json_path, lo, hi, save_fs=None):
            with open(Path(json_path).parent / "traj.xyz", "a") as fh:
                fh.write("\n")
            return stub(json_path, lo, hi, save_fs=save_fs)
        stops(lambda: g6_record(tdir / "traj.xyz", split=touching), SystemExit, "g6: 재는 동안 궤적이 바뀌면 멈춘다",
              "바뀌었다")
        (tdir / "aimd_results.json").unlink()
        stops(lambda: g6_record(tdir / "traj.xyz", split=stub), SystemExit, "g6: save_fs 를 모르면 멈춘다", "save_fs")
        chk(g6_record(tdir / "traj.xyz", save_fs=100.0, split=stub)["save_fs_source"] == "--save_fs",
            "g6: aimd_results 가 없으면 --save_fs 로 (출처를 적는다)")
    import msd_diffusive_check as _mdc_probe
    chk(callable(getattr(_mdc_probe, "framework_split", None)) and _mdc_probe.FRAMEWORK_MIN_N == 8,
        "g6 의 기본 경로 = msd_diffusive_check.framework_split (그 도구의 n < 8 제외 규칙은 이 판정이 따르지 않는다)")

    log("17. 판독 (readout · 개정 1 Q6): 시드 3 · 엄격 분리 · 하한 · 잠정 · 감도는 낮추기만 · G6 묶기 · 거부")
    F_ = Fraction
    vc3, vm3 = {2: F_(50, 100), 3: F_(52, 100), 4: F_(54, 100)}, {2: F_(60, 100), 3: F_(62, 100), 4: F_(64, 100)}
    chk(compare(vc3, vm3, [F_(0)])["verdict"] == "larger" and compare(vm3, vc3, [F_(0)])["verdict"] == "smaller",
        "판정: 양쪽 시드 3 · 엄격 분리 · |Δ| 0.10 ≥ 하한 → 크다 / 작다")
    cmp3 = compare(vc3, vm3, [F_(0)])
    chk(abs(cmp3["delta_of_seed_means"] - 0.1) < 1e-12 and cmp3["comp1"]["mean"] == 0.52 and cmp3["modelc"]["min"] == 0.6
        and cmp3["floor"] == 0.01, "판정 표: Δ = 시드 평균의 차 (modelc − comp1) · 평균 · [min, max] · 하한 0.01")
    v2c, v2m = {2: F_(50, 100), 3: F_(52, 100)}, {2: F_(60, 100), 3: F_(62, 100)}
    chk(compare(v2c, v2m, [F_(0)])["verdict"] == "provisional larger", "[음성] 2 대 2 는 분리돼도 '크다' 가 아니다 → 잠정")
    chk(compare(vc3, v2m, [F_(0)])["verdict"] == "provisional larger" and
        compare(v2c, vm3, [F_(0)])["verdict"] == "provisional larger", "[음성] 3 대 2 · 2 대 3 → 잠정")
    vtc = {2: F_(50, 100), 3: F_(52, 100), 4: F_(56, 100)}
    vtm = {2: F_(56, 100), 3: F_(60, 100), 4: F_(64, 100)}
    chk(compare(vtc, vtm, [F_(0)])["verdict"] == "not distinguished", "[음성] 범위 끝이 닿으면 (0.56 = 0.56) 겹침 → 구별 안 됨")
    vtm2 = {2: F_(55, 100), 3: F_(60, 100), 4: F_(64, 100)}
    chk(compare(vtc, vtm2, [F_(0)])["verdict"] == "not distinguished", "[음성] 범위가 겹치면 구별 안 됨")
    vfc, vfm = {2: F_(500, 1000), 3: F_(502, 1000), 4: F_(504, 1000)}, {2: F_(506, 1000), 3: F_(508, 1000), 4: F_(510, 1000)}
    chk(compare(vfc, vfm, [F_(0)])["verdict"] == "not distinguished", "[음성] 분리돼도 |Δ| 0.006 < 하한 0.01 → 구별 안 됨")
    vec_, vem_ = {2: F_(50, 100), 3: F_(50, 100), 4: F_(50, 100)}, {2: F_(51, 100), 3: F_(51, 100), 4: F_(51, 100)}
    chk(compare(vec_, vem_, [F_(0)])["verdict"] == "larger", "|Δ| = 하한 0.01 정확히는 크다 (≥ · 분수로)")
    chk(compare(vc3, vm3, [F_(8, 100)])["verdict"] == "larger" and compare(vc3, vm3, [F_(11, 100)])["verdict"] ==
        "not distinguished" and compare(vc3, vm3, [F_(10, 100)])["floor"] == 0.1,
        "[음성] 하한 = max(0.01, 런 안 앞 · 뒤 반 차 최댓값): 0.11 이면 |Δ| 0.10 은 구별 안 됨 · 0.08 이면 크다")
    chk(compare({2: F_(1, 2)}, vm3, [F_(0)])["verdict"] == "not comparable" and
        compare(vc3, {}, [])["verdict"] == "not comparable", "[음성] 통과 시드 < 2 면 못 함 (G5)")
    chk(lower_by_sensitivities("larger", {"a": "larger", "b": "larger"}) == ("larger", []),
        "감도가 모두 같으면 그대로 · 경보 없음")
    lo1 = lower_by_sensitivities("larger", {"a": "larger", "b": "provisional larger"})
    chk(lo1[0] == "provisional larger" and len(lo1[1]) == 1, "감도 하나가 잠정이면 잠정으로 낮춘다 (경보 1)")
    chk(lower_by_sensitivities("larger", {"a": "not distinguished"})[0] == "not distinguished" and
        lower_by_sensitivities("larger", {"a": "smaller"})[0] == "not distinguished" and
        lower_by_sensitivities("smaller", {"a": "not comparable"})[0] == "not distinguished",
        "[음성] 감도가 구별 안 됨 · 반대 방향 · 못 함이면 구별 안 됨으로 낮춘다")
    chk(lower_by_sensitivities("provisional larger", {"a": "larger"}) == ("provisional larger", []) and
        lower_by_sensitivities("not distinguished", {"a": "larger"}) == ("not distinguished", []) and
        lower_by_sensitivities("smaller", {"a": "smaller"}) == ("smaller", []),
        "[음성] 감도는 판정을 올리지 않는다")
    me_sha = _sha256(Path(__file__).resolve())
    L_ = 500

    def fake_rec(system, T, seed, p5=(F_(1, 2), F_(1, 2)), qv=(F_(1, 10), F_(1, 10)), p5_sens=None, q_sens=None,
                 status="ok — G0–G4 · G1b 통과", tool_sha=me_sha, flags=None):
        occ_ = {}
        for rc in RC_ALL:
            pp = (p5_sens or {}).get(rc, p5)
            hc = [[0, 0, int((1 - pp[i]) * L_), 0, 0, int(pp[i] * L_)] for i in (0, 1)]
            occ_[str(rc)] = {"counts": {str(k): hc[0][k] + hc[1][k] for k in TYPES}, "li_frames": 2 * L_,
                             "halves": {"counts": hc, "li_frames": [L_, L_]}}
        q_ = {}
        for r, m in Q_SET:
            qq_ = (q_sens or {}).get((r, m), qv)
            kk = [int(qq_[0] * L_), int(qq_[1] * L_)]
            q_[q_key(r, m)] = {"li_frames_kept": sum(kk), "li_frames": 2 * L_, "halves": {"kept": kk, "li_frames": [L_, L_]}}
        gates = {g: {"pass": True} for g in ("G1", "G1b", "G2", "G3", "G4")} | (flags or {})
        d48_ = {"comp1": 0.8887, "modelc": 0.8758}.get(system, 0.9) + 0.001 * (seed - 3) * np.array([1.0, -1.0, 2.0])
        return {"schema": SCHEMA_OCC, "system": system, "label": f"{system}_s{seed}_T{T}", "status": status,
                "run": {"system": system, "T_K": float(T), "seed": seed}, "G0": {"pass": True},
                "card_settings": {"match": True}, **gates,
                "inputs": {"traj": {"path": f"/runs/{system}/s{seed}/d0.00_cfg0/T{T}/traj.xyz",
                                    "sha256": hashlib.sha256(f"{system}{T}{seed}".encode()).hexdigest()}},
                "d_48h_24g_A": {"min": float(d48_.min()), "max": float(d48_.max()), "mean": float(d48_[0])},
                "tool": {"sha256": tool_sha}, "card_sha256": "c", "occupancy_by_rc": occ_, "q24": q_}

    G6T = {"self": {"sha256": me_sha}, "msd_diffusive_check": {"sha256": "m" * 64}, "aimd_mlip": {"sha256": "a" * 64},
           "bond_tool": {"sha256": "b" * 64}}

    def fake_g6(rec, beta=0.1, sha=None, path=None, window=(2.0, 50.0), save_fs=100.0, tool=None):
        return {"schema": SCHEMA_G6, "traj": {"path": path or rec["inputs"]["traj"]["path"],
                                              "sha256": sha or rec["inputs"]["traj"]["sha256"]},
                "window_ps": list(window), "beta_max": 0.3, "save_fs": save_fs,
                "groups": {g: {"n": 4, "beta": beta, "msd_end_A2": 0.5} for g in G6_GROUPS}, "tool": tool or G6T}

    def run_readout(recs, g6s_):
        with tempfile.TemporaryDirectory() as td_:
            rp, gp = [], []
            for i, r_ in enumerate(recs):
                p_ = Path(td_) / f"r{i}.json"
                p_.write_text(json.dumps(r_))
                rp.append(p_)
            for i, g_ in enumerate(g6s_):
                p_ = Path(td_) / f"g{i}.json"
                p_.write_text(json.dumps(g_))
                gp.append(p_)
            return readout(rp, gp)

    P5c = {2: (F_(50, 100),) * 2, 3: (F_(52, 100),) * 2, 4: (F_(54, 100),) * 2}
    P5m = {2: (F_(60, 100),) * 2, 3: (F_(62, 100),) * 2, 4: (F_(64, 100),) * 2}
    base_recs = ([fake_rec("comp1", 600, s, p5=P5c[s]) for s in CARD_SEEDS]
                 + [fake_rec("modelc", 600, s, p5=P5m[s]) for s in CARD_SEEDS])
    ro_ = run_readout(base_recs, [fake_g6(r_) for r_ in base_recs])
    b6 = ro_["by_T"]["600"]
    chk(b6["quantities"]["p_5"]["verdict"] == "larger" and b6["quantities"]["p_2"]["verdict"] == "smaller"
        and b6["quantities"]["q"]["verdict"] == "not distinguished" and b6["included_seeds"] == {"comp1": [2, 3, 4],
                                                                                                  "modelc": [2, 3, 4]}
        and abs(b6["quantities"]["p_5"]["headline"]["delta_of_seed_means"] - 0.1) < 1e-12,
        "판독 (파일): 600 K 시드 3 대 3 → p_5 크다 · p_2 작다 · q 구별 안 됨 · Δ = 시드 평균의 차 0.10")
    chk(ro_["caveat"] == CAVEAT and ro_["q7_notice"] and not ro_["by_T"]["800"]["comparable"]
        and ro_["by_T"]["800"]["G5"] == {"comp1": False, "modelc": False} and ro_["schema"] == SCHEMA_READOUT,
        "판독: 교란 문장 (개정 1 Q8) 을 싣고 · 800 / 1000 K 가 G5 로 못 하면 Q7 알림")
    qs6 = b6["quantities"]["q"]["sensitivities"]
    fl6 = qs6["r 0.7"].get("flag") or ""
    chk([k for k, v in qs6.items() if v.get("flag")] == ["r 0.7"] and "48h 겹침 가능" in fl6 and "comp1 0.887–0.891" in fl6
        and "modelc 0.874–0.878" in fl6
        and not any(v.get("flag") for qn, qv in b6["quantities"].items() if qn != "q" for v in qv["sensitivities"].values()),
        "판독: '48h 겹침 가능' 표지는 q 의 r 0.7 감도 칸 안에만 (계마다 48h–24g 범위를 같이) · p_k 의 r_c 0.7 칸에는 없다 (개정 1 Q4)")
    chk(all(abs(ro_["d_48h_24g_A"][s_][k_] - (b_ + o_)) < 1e-12 for s_, b_ in (("comp1", 0.8887), ("modelc", 0.8758))
            for k_, o_ in (("min", -0.002), ("max", 0.002))) and set(ro_["d_48h_24g_A"]) == {"comp1", "modelc"},
        "판독: 계마다 48h–24g 거리 = 런 기록들의 최솟값 · 최댓값 (시드마다 다른 값에서)")
    chk(ro_["g6_tools"] == {"msd_diffusive_check": "m" * 64, "aimd_mlip": "a" * 64, "bond_tool": "b" * 64},
        "판독: G6 β 를 잰 파일 판 (sha256) 을 기록한다")
    g6_x = [fake_g6(r_) for r_ in base_recs]
    g6_x[2] = fake_g6(base_recs[2], tool=G6T | {"self": {"sha256": "9" * 64}})
    stops(lambda: run_readout(base_recs, g6_x), SystemExit,
          "판독: 묶인 G6 기록 하나라도 이 도구와 다른 도구 sha256 이면 거부 (런 기록과 같은 규칙 · 카드 §6)", "G6 기록의 도구 sha256")
    for dep in G6_DEPS:
        g6_d = [fake_g6(r_) for r_ in base_recs]
        g6_d[4] = fake_g6(base_recs[4], tool=G6T | {dep: {"sha256": "n" * 64}})
        stops(lambda g_=g6_d: run_readout(base_recs, g_), SystemExit,
              f"판독: G6 기록마다 {dep} 판이 다르면 거부 (시드마다 다른 코드로 잰 β)", "판이 다르다")
    ro_o = run_readout(base_recs, [fake_g6(r_) for r_ in base_recs]
                       + [fake_g6(fake_rec("comp1", 800, 2), tool=G6T | {"self": {"sha256": "9" * 64}})])
    chk(len(ro_o["unbound_g6"]) == 1 and all(r_["included"] for r_ in ro_o["runs"]),
        "판독: 어느 런에도 안 묶인 G6 는 판을 따지지 않고 '안 묶임' 으로만 적는다")
    ro_s = run_readout(base_recs, [fake_g6(r_, save_fs=50.0 if i == 3 else 100.0) for i, r_ in enumerate(base_recs)])
    chk([r_["included"] for r_ in ro_s["runs"]] == [True, True, True, False, True, True]
        and "저장 간격 50.0" in ro_s["runs"][3]["why_excluded"][0],
        "[음성] 판독: G6 를 저장 간격 50 fs 로 잰 기록 (β 의 시간축이 카드와 다르다) 의 런은 제외")
    ro2 = run_readout(base_recs[:2] + base_recs[3:5], [fake_g6(r_) for r_ in base_recs])
    chk(ro2["by_T"]["600"]["quantities"]["p_5"]["verdict"] == "provisional larger" and len(ro2["unbound_g6"]) == 2,
        "[음성] 판독: 2 대 2 는 '크다' 가 안 나온다 (잠정) · 안 묶인 G6 둘은 따로 적는다")
    ro3 = run_readout(base_recs, [fake_g6(r_) for r_ in base_recs[:5]])
    ex3 = [r_ for r_ in ro3["runs"] if not r_["included"]]
    chk(len(ex3) == 1 and ex3[0]["seed"] == 4 and ex3[0]["system"] == "modelc" and "G6 기록 없음" in ex3[0]["why_excluded"][0]
        and ro3["by_T"]["600"]["quantities"]["p_5"]["verdict"] == "provisional larger",
        "[음성] 판독: G6 가 없는 런은 통과 못 함 → 제외 (기록) · 3 대 2 → 잠정")
    ro4 = run_readout(base_recs, [fake_g6(r_, beta=0.35 if i == 5 else 0.1) for i, r_ in enumerate(base_recs)])
    chk(any("G6 못 지남" in w for r_ in ro4["runs"] for w in r_["why_excluded"]), "[음성] 판독: G6 β 0.35 런은 제외")
    ro5 = run_readout(base_recs, [fake_g6(r_, window=(2.0, 40.0) if i == 0 else (2.0, 50.0)) for i, r_ in enumerate(base_recs)])
    chk(any("카드 꼴이 아니다" in w for r_ in ro5["runs"] for w in r_["why_excluded"]), "[음성] 판독: G6 창이 2–50 ps 가 아니면 제외")
    g6_sch = [fake_g6(r_) for r_ in base_recs]
    g6_sch[0]["schema"] = "tetra_site_g6/v0"
    g6_sch[1]["beta_max"] = 0.5
    ro5b = run_readout(base_recs, g6_sch)
    chk([r_["included"] for r_ in ro5b["runs"]][:3] == [False, False, True]
        and all("카드 꼴이 아니다" in r_["why_excluded"][0] for r_ in ro5b["runs"][:2]),
        "[음성] 판독: G6 기록의 schema · β 문턱이 카드 꼴이 아니면 제외")
    g6_bad = [fake_g6(r_) for r_ in base_recs]
    g6_bad[1] = fake_g6(base_recs[1], sha="f" * 64)
    stops(lambda: run_readout(base_recs, g6_bad), SystemExit,
          "판독: 같은 궤적 경로인데 다른 sha256 에 묶인 G6 는 거부", "다른** sha256")
    stops(lambda: run_readout(base_recs, [fake_g6(r_) for r_ in base_recs] + [fake_g6(base_recs[0])]), SystemExit,
          "판독: 한 궤적에 G6 가 둘이면 거부", "G6 기록이 2 개")
    ro6_ = run_readout(base_recs[:3] + base_recs[3:4], [fake_g6(r_) for r_ in base_recs])
    chk(not ro6_["by_T"]["600"]["comparable"] and ro6_["by_T"]["600"]["G5"]["modelc"] is False
        and ro6_["by_T"]["600"]["quantities"]["p_5"]["verdict"] == "not comparable",
        "[음성] 판독: modelc 통과 시드 1 → 600 K 비교 못 함 (G5)")
    stops(lambda: run_readout(base_recs[:5] + [fake_rec("modelc", 600, 4, p5=P5m[4], tool_sha="9" * 64)],
                              [fake_g6(r_) for r_ in base_recs]), SystemExit,
          "판독: 런 기록의 도구 sha256 이 이 도구와 다르면 거부 (카드 §6)", "도구 sha256")
    stops(lambda: run_readout(base_recs + [fake_rec("modelc", 600, 4, p5=P5m[4])], [fake_g6(r_) for r_ in base_recs]),
          SystemExit, "판독: 같은 (계, T, 시드) 가 둘이면 거부", "같은 (계, T, 시드)")
    stops(lambda: run_readout(base_recs[:5] + [fake_rec("modelc", 600, 4, p5=P5m[4], flags={"G4": {"pass": False}})],
                              [fake_g6(r_) for r_ in base_recs]), SystemExit,
          "판독: 상태 ok 인데 G4 칸이 통과가 아니면 (어긋난 기록) 거부", "통과가 아니다")
    bad_schema = dict(base_recs[0])
    bad_schema["schema"] = "tetra_site_occupancy/v1"
    stops(lambda: run_readout([bad_schema] + base_recs[1:], [fake_g6(r_) for r_ in base_recs]), SystemExit,
          "판독: 옛 판 (v1) 기록은 거부", "기록이 아니다")
    nc_recs = base_recs[:5] + [fake_rec("modelc", 600, 4, p5=P5m[4], status="not_converged — G4 못 지남",
                                        flags={"G4": {"pass": False}})]
    ro7 = run_readout(nc_recs, [fake_g6(r_) for r_ in nc_recs])
    chk(any(r_["seed"] == 4 and r_["system"] == "modelc" and not r_["included"] and "not_converged" in r_["why_excluded"][0]
            for r_ in ro7["runs"]) and ro7["by_T"]["600"]["quantities"]["p_5"]["verdict"] == "provisional larger",
        "[음성] 판독: not_converged (G4) 런은 제외 (기록) → 3 대 2 잠정")
    sens_recs = ([fake_rec("comp1", 600, s, p5=P5c[s]) for s in CARD_SEEDS]
                 + [fake_rec("modelc", 600, s, p5=P5m[s], p5_sens={0.3: P5c[s]}) for s in CARD_SEEDS])
    ro8 = run_readout(sens_recs, [fake_g6(r_) for r_ in sens_recs])
    q8 = ro8["by_T"]["600"]["quantities"]["p_5"]
    chk(q8["headline"]["verdict"] == "larger" and q8["sensitivities"]["r_c 0.3"]["verdict"] == "not distinguished"
        and q8["verdict"] == "not distinguished" and len(q8["warnings"]) == 1 and "r_c 0.3" in q8["warnings"][0],
        "[음성] 판독: 머리 판정 (r_c 0.5) 이 크다여도 감도 r_c 0.3 이 구별 안 됨이면 낮추고 경보를 단다")
    qs_recs = ([fake_rec("comp1", 600, s, p5=P5c[s], qv=(F_(10, 100),) * 2) for s in CARD_SEEDS]
               + [fake_rec("modelc", 600, s, p5=P5m[s], qv=(F_(20 + s, 100),) * 2,
                           q_sens={(0.5, 3): (F_(10, 100),) * 2}) for s in CARD_SEEDS])
    ro9 = run_readout(qs_recs, [fake_g6(r_) for r_ in qs_recs])
    q9 = ro9["by_T"]["600"]["quantities"]["q"]
    chk(q9["headline"]["verdict"] == "larger" and q9["verdict"] == "not distinguished" and
        set(q9["sensitivities"]) == {"r 0.3", "r 0.7", "1 프레임", "3 프레임"} and any("3 프레임" in w for w in q9["warnings"]),
        "[음성] 판독 q: 머리 (r 0.5 · 2 프레임) 크다 · 3 프레임 감도가 구별 안 됨 → 낮춘다 (감도 넷 = r 0.3 · 0.7 · 1 · 3 프레임)")
    fl_recs = ([fake_rec("comp1", 600, s, p5=P5c[s], qv=(F_(10, 100),) * 2) for s in CARD_SEEDS]
               + [fake_rec("modelc", 600, s, p5=P5m[s], qv=((F_(13, 100), F_(21, 100)) if s == 2 else (F_(17, 100),) * 2))
                  for s in CARD_SEEDS])
    ro10 = run_readout(fl_recs, [fake_g6(r_) for r_ in fl_recs])
    q10 = ro10["by_T"]["600"]["quantities"]["q"]["headline"]
    chk(q10["floor"] == 0.08 and q10["verdict"] == "not distinguished" and q10["ranges_strictly_separated"],
        "[음성] 판독: 분리돼도 |Δ| 0.07 < 하한 0.08 (런 하나의 앞 반 0.13 · 뒤 반 0.21) → 구별 안 됨 (하한은 런 안 흔들림)")
    pf_recs = ([fake_rec("comp1", 600, s, p5=(F_(50, 100),) * 2) for s in CARD_SEEDS]
               + [fake_rec("modelc", 600, s, p5=((F_(53, 100), F_(61, 100)) if s == 3 else (F_(57, 100),) * 2))
                  for s in CARD_SEEDS])
    pf = run_readout(pf_recs, [fake_g6(r_) for r_ in pf_recs])["by_T"]["600"]["quantities"]["p_5"]["headline"]
    chk(pf["floor"] == 0.08 and pf["verdict"] == "not distinguished" and pf["ranges_strictly_separated"],
        "[음성] 판독 p_5: 분리돼도 |Δ| 0.07 < 하한 0.08 (modelc 시드 3 의 앞 반 0.53 · 뒤 반 0.61) → 구별 안 됨")
    ro11 = run_readout(base_recs, [fake_g6(r_, path=f"/elsewhere/{i}/traj.xyz") for i, r_ in enumerate(base_recs)])
    chk(all(r_["included"] for r_ in ro11["runs"]) and not ro11["unbound_g6"],
        "판독: G6 는 궤적 sha256 으로 묶인다 (경로가 달라도 — 다른 기계 · 폴더에서 잰 G6)")
    stops(lambda: run_readout([fake_rec("comp1", 600, s, p5=P5c[s], tool_sha="9" * 64) for s in CARD_SEEDS], []),
          SystemExit, "판독: 런 기록이 모두 같은 다른 도구 sha256 이어도 거부 (이 도구와 같아야 한다)", "도구 sha256")
    r5recs = base_recs + [fake_rec("modelc", 600, 5, p5=P5m[4])]
    ro12 = run_readout(r5recs, [fake_g6(r_) for r_ in r5recs])
    chk(any(r_["seed"] == 5 and not r_["included"] and "카드 밖" in r_["why_excluded"][0] for r_ in ro12["runs"])
        and ro12["by_T"]["600"]["included_seeds"]["modelc"] == [2, 3, 4], "[음성] 판독: 카드 밖 시드 (5) 는 상태가 ok 여도 제외")
    q1_recs = ([fake_rec("comp1", 600, s, p5=P5c[s], qv=(F_(10, 100),) * 2) for s in CARD_SEEDS]
               + [fake_rec("modelc", 600, s, p5=P5m[s], qv=(F_(20 + s, 100),) * 2, q_sens={(0.5, 1): (F_(10, 100),) * 2})
                  for s in CARD_SEEDS])
    q1 = run_readout(q1_recs, [fake_g6(r_) for r_ in q1_recs])["by_T"]["600"]["quantities"]["q"]
    chk(q1["headline"]["verdict"] == "larger" and q1["sensitivities"]["1 프레임"]["verdict"] == "not distinguished"
        and q1["verdict"] == "not distinguished",
        "[음성] 판독 q: 머리 판정은 2 프레임 값으로 (1 프레임 감도만 구별 안 됨이어도 낮춘다)")
    with tempfile.TemporaryDirectory() as td:
        rp, gp = [], []
        for i, r_ in enumerate(base_recs):
            (Path(td) / f"r{i}.json").write_text(json.dumps(r_))
            (Path(td) / f"g{i}.json").write_text(json.dumps(fake_g6(r_)))
            rp.append(str(Path(td) / f"r{i}.json"))
            gp.append(str(Path(td) / f"g{i}.json"))
        with contextlib.redirect_stdout(io.StringIO()) as bufr:
            rc_ro = main(["readout", "--results", *rp, "--g6", *gp, "--out", str(Path(td) / "ro.json")])
        ro_cli = json.loads((Path(td) / "ro.json").read_text())
    chk(rc_ro == 0 and ro_cli["by_T"]["600"]["quantities"]["p_5"]["verdict"] == "larger" and "→ 크다" in bufr.getvalue()
        and CAVEAT in bufr.getvalue() and "개정 1 Q7" in bufr.getvalue() and "⚑ 감도 r 0.7" in bufr.getvalue()
        and "48h 겹침 가능" in bufr.getvalue(),
        "readout (명령줄): 판독 JSON 을 쓰고 화면에 판정 (크다) · Q7 알림 · 교란 문장 · r 0.7 의 '48h 겹침 가능' 표지를 찍는다")

    log("18. 러너 기록 (parse_runner · runner_record · git 판)")
    chk(pr["ok"] and pr["fixed"] == {"equilib_ps": 5.0, "dt_fs": 2.0, "friction": 0.02, "save_fs": 100.0,
                                     "uma_model": "uma-s-1p1", "uma_task": "omat", "disorder_levels": "0.0",
                                     "n_configs": "1", "save_traj": True}
        and pr["v0"] == {"b2o3": "b2o3_relaxV0.xyz", "modelc": "modelc_V0_k663.xyz", "comp1": "comp1_V0_k444.xyz"},
        "parse_runner: 드라이버 줄 (이어진 줄) 의 고정값 · V0 표")
    chk(not parse_runner(RUN_TXT_SAMPLE + RUN_TXT_SAMPLE)["ok"] and not parse_runner("echo hi\n")["ok"],
        "[음성] parse_runner: 드라이버 줄이 둘 · 없음이면 ok False")
    pv = parse_runner(RUN_TXT_SAMPLE.replace("--equilib_ps 5", "--equilib_ps ${EQ}").replace("--friction 0.02",
                                                                                              "--friction 0.05")
                      .replace("--uma_model uma-s-1p1", "--uma_model ${UMA}"))
    chk(pv["fixed"]["equilib_ps"] is None and pv["fixed"]["uma_model"] is None and pv["fixed"]["friction"] == 0.05,
        "[음성] parse_runner: 셸 변수 (수 · 글) 는 None · 다른 값은 그대로")
    pc = parse_runner(RUN_TXT_SAMPLE.replace("--save_traj \\\n", "\n      --save_traj \\\n"))
    chk(pc["fixed"]["save_traj"] is False and pc["fixed"]["uma_task"] is None,
        "[음성] parse_runner: 이어짐 (\\) 이 끊긴 뒤의 줄은 드라이버 줄이 아니다")
    real_runner = REPO / RUNNER_REL
    if real_runner.exists():
        prr = parse_runner(real_runner.read_text(encoding="utf-8"))
        chk(prr["ok"] and prr["fixed"] == pr["fixed"] and {"modelc", "comp1"} <= set(prr["v0"]),
            "저장소 러너의 드라이버 줄 고정값 = 카드 (평형 5 · dt 2 · friction 0.02 · 저장 100 · uma-s-1p1 · omat · 무질서 0 · cfg 1)")
    if shutil.which("git"):
        with tempfile.TemporaryDirectory() as td:
            gq = lambda *a_: subprocess.run(["git", "-C", td, *a_], capture_output=True, check=True)  # noqa: E731
            gq("init", "-q")
            (Path(td) / "tools/modelc_v3").mkdir(parents=True)
            (Path(td) / RUNNER_REL).write_text(RUN_TXT_SAMPLE)
            gq("add", ".")
            gq("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "r")
            rr_ = runner_record("HEAD", repo=td)
            chk(rr_["found"] and rr_["ok"] and rr_["fixed"]["friction"] == 0.02 and len(rr_["commit"]) == 40
                and rr_["sha256"] == hashlib.sha256(RUN_TXT_SAMPLE.encode()).hexdigest() and rr_["commit_given"] == "HEAD",
                "runner_record: git 판의 러너 → 전체 커밋 · 파일 sha256 · 고정값")
            chk(not runner_record("0" * 40, repo=td)["found"] and not runner_record(None, repo=td)["found"],
                "[음성] runner_record: 없는 커밋 · 안 줌 → found False")
            gq("rm", "-q", RUNNER_REL)
            gq("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "rm")
            chk(not runner_record("HEAD", repo=td)["found"] and runner_record("HEAD~1", repo=td)["found"],
                "[음성] runner_record: 그 커밋에 러너 파일이 없으면 found False (앞 커밋은 있다)")
    else:
        log("  · git 이 없어 runner_record 시험을 건너뛴다 (통과 수가 그만큼 적다)")

    log("19. 러너 run_highT_reseed.sh dry-run (가짜 드라이버 · GPU 0): comp1 가드 (개정 1 Q7) · T<K>/run_meta.json 사본 · "
        "modelc · b2o3 드라이버 줄 = 카드")
    rp_ = REPO / RUNNER_REL
    if not (rp_.exists() and shutil.which("bash")):
        log("  · 러너 · bash 가 없어 19 번을 건너뛴다 (통과 수가 그만큼 적다)")
    else:
        with tempfile.TemporaryDirectory() as td:
            S_ = Path(td)
            (S_ / "repo/tools/modelc_v3").mkdir(parents=True)
            (S_ / "repo/tools/modelc_v3/disorder_ensemble_diffusion.py").write_text(_STUB_DRIVER)
            (S_ / "repo/db/structures").mkdir(parents=True)
            for f_ in ("b2o3_relaxV0", "modelc_V0_k663", "comp1_V0_k444"):
                (S_ / "repo/db/structures" / f"{f_}.xyz").write_text("")
            (S_ / "py/fairchem").mkdir(parents=True)                   # 러너의 fairchem 확인만 지나게 (find_spec)
            (S_ / "py/fairchem/__init__.py").write_text("")
            (S_ / "home").mkdir()
            n_run = [0]

            def runr(env, out="highT_reseed_traj_comp1", fresh=True):
                o_ = S_ / "runs" / out
                if fresh and o_.exists():
                    shutil.rmtree(o_)
                n_run[0] += 1
                e_ = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(S_ / "home"), "PYTHONPATH": str(S_ / "py"),
                      "REPO": str(S_ / "repo"), "LOCK": str(S_ / f"lock{n_run[0]}"), "OUTROOT": str(o_)} | env
                p_ = subprocess.run(["bash", str(rp_)], env=e_, capture_output=True, text=True, timeout=120)
                return p_.returncode, p_.stdout + p_.stderr, o_

            def drv(t_):
                return [ln[len("DRIVER "):] for ln in t_.splitlines() if ln.startswith("DRIVER ")]

            def rmj(*parts):
                return json.loads(Path(*parts).read_text())
            def line(sys_, v0, s, out_, temps="800 1000", prod="100"):              # 카드 1b MD 줄 그대로의 드라이버 인자
                return (f"--v0_xyz {S_}/repo/db/structures/{v0} --label {sys_} --out_root {out_}/{sys_}/s{s} "
                        f"--disorder_levels 0.0 --n_configs 1 --temperatures {temps} --equilib_ps 5 --prod_ps {prod} "
                        "--timestep_fs 2.0 --friction 0.02 --save_fs 100 --fit_window_ps 2 50 "
                        f"--seed {s} --save_traj --uma_model uma-s-1p1 --uma_task omat --device cuda")
            C1 = {"SYSTEMS": "comp1"}
            rcq, oq, R1 = runr(C1 | {"TEMPS": "600", "PROD_PS": "200"})
            dq = drv(oq)
            chk(rcq == 0 and dq == [line("comp1", "comp1_V0_k444.xyz", s, R1, "600", "200") for s in CARD_SEEDS],
                "러너 comp1 단계 1 (TEMPS=600 PROD_PS=200): 드라이버 줄 = 카드 (comp1_V0_k444 · 시드 2 · 3 · 4 · 600 K · 200 ps · "
                "평형 5 · dt 2 · friction 0.02 · 저장 100 · --save_traj · uma-s-1p1 · omat · 원본 셀)")
            cp6 = {s: rmj(R1, f"comp1/s{s}", CARD_CFG_DIR, "T600/run_meta.json") for s in CARD_SEEDS}
            chk(all(cp6[s] == rmj(R1, f"comp1/s{s}/run_meta.json") and cp6[s]["seed"] == s and cp6[s]["temperatures"] == [600.0]
                    and cp6[s]["prod_ps"] == 200.0 for s in CARD_SEEDS),
                "러너: 단계 1 의 T600/run_meta.json 사본 = 그 호출의 s<N>/run_meta.json (시드마다 제 것)")
            rcq, oq, _ = runr(C1 | {"TEMPS": "800 1000", "PROD_PS": "100"}, fresh=False)
            dq, s2m = drv(oq), rmj(R1, "comp1/s2/run_meta.json")
            chk(rcq == 0 and dq == [line("comp1", "comp1_V0_k444.xyz", s, R1) for s in CARD_SEEDS]
                and s2m["temperatures"] == [800.0, 1000.0] and rmj(R1, "comp1/s2", CARD_CFG_DIR, "T600/run_meta.json") == cp6[2]
                and all(rmj(R1, "comp1/s2", CARD_CFG_DIR, f"T{T_}/run_meta.json") == s2m for T_ in (800, 1000)),
                "러너 comp1 단계 2 (같은 OUTROOT · 800 · 1000 K · 100 ps): s<N>/run_meta.json 은 덮어써지고 T600 사본은 그대로 · "
                "T800 · T1000 사본 = 단계 2 의 것")
            rcq, oq, _ = runr(C1 | {"TEMPS": "600", "PROD_PS": "200"}, fresh=False)
            chk(rcq == 0 and "[resume] T600 skip" in oq and rmj(R1, "comp1/s2", CARD_CFG_DIR, "T600/run_meta.json") == cp6[2],
                "러너: 단계 1 을 다시 (드라이버가 resume 으로 건너뜀) 불러도 T600 사본은 안 바뀐다 (그 궤적의 호출 기록이 남는다)")
            rcq, oq, _ = runr(C1)
            chk(rcq == 0 and len(drv(oq)) == 3 and all(" --temperatures 800 1000 --equilib_ps 5 --prod_ps 100 " in x for x in drv(oq)),
                "러너 comp1 기본값 (TEMPS 800 1000 · PROD_PS 100) 은 단계 2 꼴이라 받는다")
            for what, env, out, needle in (
                    ("600 K · 100 ps", {"TEMPS": "600", "PROD_PS": "100"}, None, "600 K 는 PROD_PS=200"),
                    ("600 K · PROD_PS 안 줌 (기본 100)", {"TEMPS": "600"}, None, "600 K 는 PROD_PS=200"),
                    ("800 · 1000 K · 200 ps", {"TEMPS": "800 1000", "PROD_PS": "200"}, None, "800 · 1000 K 는 PROD_PS=100"),
                    ("1000 K · 150 ps", {"TEMPS": "1000", "PROD_PS": "150"}, None, "800 · 1000 K 는 PROD_PS=100"),
                    ("600 · 800 · 1000 K 한 호출 (200 ps)", {"TEMPS": "600 800 1000", "PROD_PS": "200"}, None, "섞지 않는다"),
                    ("600 · 800 K 한 호출 (100 ps)", {"TEMPS": "600 800", "PROD_PS": "100"}, None, "섞지 않는다"),
                    ("700 K", {"TEMPS": "700", "PROD_PS": "100"}, None, "온도는"),
                    ("시드 5", {"TEMPS": "600", "PROD_PS": "200", "SEEDS": "2 5"}, None, "시드는"),
                    ("2×2×1 셀", {"TEMPS": "600", "PROD_PS": "200", "SUPERCELL": "2 2 1"}, "highT_reseed_traj_comp1_221", "원본 셀"),
                    ("comp1 + modelc 한 호출", {"TEMPS": "600", "PROD_PS": "200", "SYSTEMS": "comp1 modelc"}, None, "혼자"),
                    ("OUTROOT 이름에 comp1 없음", {"TEMPS": "600", "PROD_PS": "200"}, "highT_reseed_traj", "OUTROOT")):
                rcq, oq, _ = runr(C1 | env, **({"out": out} if out else {}))
                chk(rcq == 1 and needle in oq and not drv(oq), f"[음성] 러너 comp1 {what} → 드라이버를 부르기 전에 멈춘다 ({needle})")

            rcq, oq, Rm = runr({"SYSTEMS": "modelc"}, out="highT_reseed_traj")
            chk(rcq == 0 and drv(oq) == [line("modelc", "modelc_V0_k663.xyz", s, Rm) for s in CARD_SEEDS]
                and not list(Rm.rglob("T*/run_meta.json")),
                "러너 modelc (기본): 드라이버 줄 = 카드 설정 그대로 (평형 5 · dt 2 · friction 0.02 · 저장 100 · --save_traj · uma-s-1p1 · "
                "omat) · T<K> 사본 없음")
            rcq, oq, Rb = runr({}, out="highT_reseed_traj_both")
            chk(rcq == 0 and drv(oq) == [line(sy_, v_, s, Rb) for sy_, v_ in (("b2o3", "b2o3_relaxV0.xyz"),
                                                                              ("modelc", "modelc_V0_k663.xyz"))
                                         for s in CARD_SEEDS] and not list(Rb.rglob("T*/run_meta.json")),
                "러너 기본 (b2o3 · modelc): 두 계 · 시드 셋 · 드라이버 줄 그대로 (comp1 가드 · 사본을 안 탄다)")
            rcq, oq, _ = runr({"SYSTEMS": "modelc", "TEMPS": "600"}, out="highT_reseed_traj_m600")
            chk(rcq == 1 and not drv(oq), "[음성] 러너 modelc 600 K 에 PROD_PS 안 줌 → 일반 600 K 가드가 멈춘다 (드라이버 안 부름)")

    log("6. 24g 근방 q(r): 연속 2 프레임 (Δt = 100 fs) 은 센다 · 한 프레임 스파이크는 안 센다 · 감도 1 · 3 프레임")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[G24, GT5])
    iLi = np.where(sy == "Li")[0]
    traj = []
    for t in range(6):
        p = po.copy()
        p[iLi[0]] = cub(G24 if t < 3 else GT5)
        p[iLi[1]] = cub(G24b if t == 4 else GT5)
        traj.append(p)
    fr9 = build_frame(sy, traj[0], ce)
    qq = q24(sy, traj, ce, fr9, R24_ALL)
    chk(qq[R24_MAIN] == (3, 12), f"q(0.5): 24g 위 연속 3 프레임 → 3 Li-프레임 · 스파이크 1 프레임 → 0 ({qq[R24_MAIN]})")
    chk(qq[0.3] == (3, 12) and qq[0.7] == (3, 12), "q(0.3) · q(0.7) 도 3 (24g 바로 위 · 형 5 무게중심은 0.89 Å 밖)")
    chk(q24(sy, traj, ce, fr9, R24_ALL, min_stay=1)[R24_MAIN] == (4, 12), "[음성] 감도 1 프레임: 스파이크가 섞인다 (4)")
    chk(q24(sy, traj, ce, fr9, R24_ALL, min_stay=3)[R24_MAIN] == (3, 12) and
        q24(sy, traj, ce, fr9, R24_ALL, min_stay=4)[R24_MAIN] == (0, 12), "감도 3 프레임: 연속 3 프레임은 남고 4 프레임 문턱이면 0")
    tr2f = [_with(_with(po, iLi[0], cub(G24 if t < 2 else GT5)), iLi[1], cub(GT5)) for t in range(5)]
    chk(q24(sy, tr2f, ce, fr9, R24_ALL)[R24_MAIN] == (2, 10) and q24(sy, tr2f, ce, fr9, R24_ALL, min_stay=3)[R24_MAIN] ==
        (0, 10), "[음성] 2 프레임 (Δt = 100 fs) 머무름은 주 값에 들고 3 프레임 감도에서는 빠진다")
    lab_ = np.array([[0, 1], [0, 1], [-1, 1], [2, -1]])
    chk(stay_mask(lab_, 2).tolist() == [[True, True], [True, True], [False, True], [False, False]],
        "stay_mask: 같은 번호가 연속 2 이상인 칸만 · −1 은 끊김")
    _, gq, _, qd = analyse(sy, traj + [traj[-1], traj[-1]], ce, None)
    chk(set(qd) == {q_key(r, m) for r, m in Q_SET} and [k for k, v in qd.items() if v["role"] == "headline"] == ["r0.5_n2"]
        and [k for k, v in qd.items() if v["flag"]] == ["r0.7_n2"] and "48h 겹침 가능" in qd["r0.7_n2"]["flag"]
        and qd["r0.5_n3"]["dt_span_fs"] == 200.0 and qd["r0.5_n2"]["dt_span_fs"] == 100.0
        and all(sum(v["halves"]["kept"]) == v["li_frames_kept"] and v["halves"]["li_frames"] == [8, 8] for v in qd.values()),
        "analyse q 표: 주 값 r 0.5 · 2 프레임 하나 · 감도 r 0.3 · 0.7 · 1 · 3 프레임 · r 0.7 에만 '48h 겹침 가능' · Δt 100 · "
        "200 fs · 앞 · 뒤 반 개수 합 = 전체")
    chk(qd["r0.5_n2"]["halves"]["kept"] == [3, 0] and qd["r0.5_n1"]["li_frames_kept"] == 4,
        "q 앞 · 뒤 반: 앞 반 (프레임 0–3) 의 연속 3 프레임만 · 1 프레임 감도는 스파이크까지 4")
    chk(qd["r0.5_n2"]["li_frames"] == 16 and qd["r0.5_n2"]["q"] == 3 / 16 and qd["r0.5_n1"]["q"] == 4 / 16,
        "q 값 = 남긴 Li-프레임 / 전체 Li-프레임 (Li 2 × 8 프레임 = 16 · 3/16 · 1 프레임 감도 4/16)")
    trq2 = [_with(_with(po, iLi[0], cub(G24 if (t < 3 or t >= 5) else GT5)), iLi[1], cub(GT5)) for t in range(8)]
    qd2 = analyse(sy, trq2, ce, None)[3]
    chk(qd2["r0.5_n2"]["halves"] == {"kept": [3, 3], "li_frames": [8, 8]} and qd2["r0.5_n2"]["li_frames_kept"] == 6,
        "q 앞 · 뒤 반: 24g 머무름이 앞 반 (0–2) 과 뒤 반 (5–7) 에 하나씩이면 [3, 3] (반마다 따로 센다)")
    sy6, po6, ce6, N6 = _synthetic("prim60", A6, li_cubic=[G24], rot=ROT)
    Ninv6 = np.linalg.inv(N6)
    p24 = ((np.array(G24) @ Ninv6) % 1.0) @ ce6
    tr6 = [po6] * 2
    fr96 = build_frame(sy6, po6, ce6)
    chk(q24(sy6, tr6, ce6, fr96, R24_ALL)[R24_MAIN] == (2, 2) and np.allclose(po6[-1], p24),
        "60° 셀: 24g 위 Li 2 프레임 → q = 1")
    d48m = d_48h_24g(fr96, ce6)
    chk(d48m["n"] == 60 and abs(d48m["mean"] - A6 * math.sqrt(2) / 16) < 1e-9, "60° 셀: 48h–24g = a √2 / 16 (형 5 60 개)")
    tr2 = []
    for t in range(4):
        p = po.copy()
        p[iLi[0]] = cub(G24 if t == 0 else G24b if t == 1 else GT5)
        p[iLi[1]] = cub(GT5)
        tr2.append(p)
    chk(all(v == (0, 8) for v in q24(sy, tr2, ce, fr9, R24_ALL).values()),
        "[음성] 서로 다른 24g 에 한 프레임씩 (이어진 2 프레임이지만 같은 자리가 아니다) → 0 (같은 24g 에 머문 것만)")
    e24 = np.array([1.0, 0.0, 0.0])
    for d in (0.4, 0.6):
        trr = [_with(_with(po, iLi[0], cub(G24) + d * e24), iLi[1], cub(GT5))] * 3
        got = q24(sy, trr, ce, fr9, R24_ALL)
        want = {r: ((3 if d <= r else 0), 6) for r in R24_ALL}
        chk(got == want, f"r 배선: 24g 에서 {d} Å 인 Li 3 프레임 → q(0.3 · 0.5 · 0.7) = "
                         f"{[want[r][0] for r in R24_ALL]} / 6 (r 마다 따로 센다)")
    m24 = (np.inf,)
    for fi, f in enumerate(fr96["faces_24g"]):
        mrg_, j, uu = nearest_image_margin(f["ideal_vert_frac"], f["ref_frac"], ce6)
        if mrg_ < m24[0]:
            m24 = (mrg_, fi, f["atoms"][j], uu)
    mrg24, fi24, at24, u24 = m24
    push = mrg24 + 0.15
    pq = po6.copy()
    pq[at24] = po6[at24] + push * u24
    pq[-1] = np.asarray(fr96["faces_24g"][fi24]["ref_frac"]) @ ce6 + push * u24 / 3.0   # 순간 면 중심 (정답 · 손 계산)
    chk(q24(sy6, [pq, pq], ce6, fr96, R24_ALL)[R24_MAIN] == (2, 2),
        f"60° 셀: 24g 면 꼭짓점이 (면 중심 기준) 이미지 경계를 넘어도 ({mrg24:.2f} + 0.15 Å) 순간 면 중심을 맞게 잡는다")

    log("7. G3: PS₄ 안의 Li 는 멈춘다 (commitment 로 잡히는 곳 · 기하 배정으로만 잡히는 곳)")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    iLi = int(np.where(sy == "Li")[0][0])
    toS = np.array([1.0, 1.0, 1.0]) / math.sqrt(3)                    # s = +1: 16e 는 P + a/8 (1,1,1) 쪽
    for label, where in (("P 0.2 Å 옆 · r_c 안", cub(GP) + 0.2 * toS),
                         ("P 에서 S 쪽 1.0 Å · r_c 밖", cub(GP) + 1.0 * toS)):
        tr = [po] + [_with(po, iLi, where)] * 3
        stops(lambda tr=tr: analyse(sy, tr, ce, None), GateStop, f"PS₄ 안 Li ({label}) → G3 멈춤", "G3")

    log("8. commitment: 형 5 에서 이웃 형 4 로 면을 0.02 Å 넘어도 r_c 밖이면 형 5 에 남는다")
    fr11 = build_frame(sy, po, ce)
    tt = np.array([t["type"] for t in fr11["tetrahedra"]])
    tA = int(run_site_analysis(sy, [po], ce, fr11, RC_MAIN)[0][0][0])
    chk(tt[tA] == 5, "출발 사면체 (결정학 형 5 자리) 가 형 5")
    XA = np.array(fr11["tetrahedra"][tA]["ideal_vert_frac"]) @ ce
    cand = None
    for drop in range(4):
        face = np.delete(XA, drop, axis=0)
        nrm = np.cross(face[1] - face[0], face[2] - face[0])
        nrm /= np.linalg.norm(nrm)
        if nrm @ (face.mean(axis=0) - XA.mean(axis=0)) < 0:
            nrm = -nrm
        probe = face.mean(axis=0) + 0.02 * nrm
        cc, gg = run_site_analysis(sy, [po, _with(po, iLi, probe)], ce, fr11, RC_MAIN)
        if gg[1][0] >= 0 and tt[gg[1][0]] == 4:
            cen4 = np.array(fr11["tetrahedra"][gg[1][0]]["ref_frac"]) @ ce
            if np.linalg.norm(probe - cen4) > max(RC_ALL) + 0.02:
                cand = (probe, cc, gg)
                break
    chk(cand is not None, "형 5 의 면 너머 형 4 탐침 (그 중심에서 r_c 최대보다 멀다) 을 찾았다")
    probe, cc, gg = cand
    chk(tt[cc[1][0]] == 5 and tt[gg[1][0]] == 4, "기하 배정은 형 4 · commitment 배정은 형 5 에 남는다")
    _, _, occ11, _ = analyse(sy, [po] + [_with(po, iLi, probe)] * 3, ce, None)
    chk(all(occ11[str(rc)]["p_k"]["5"] == 1.0 for rc in RC_ALL), "r_c 0.3 · 0.5 · 0.7 모두 p_5 = 1 (탐침은 안 옮긴다)")
    deep = cen4 + 0.25 * (probe - cen4) / np.linalg.norm(probe - cen4)
    _, _, occ11b, _ = analyse(sy, [po] + [_with(po, iLi, deep)] * 3, ce, None)
    chk(occ11b[str(RC_MAIN)]["p_k"]["4"] == 0.75, "[음성] 형 4 중심 0.25 Å 안으로 들어가면 옮긴다 (p_4 = 3/4)")

    log("9. G4: 이어진 앞 · 뒤 반 (반 길이는 온도마다 — 600 K 100 ps · 800 / 1000 K 50 ps)")
    tr = [_with(po, iLi, cub(GT5))] * 4 + [_with(po, iLi, cub(GT2))] * 4
    _, g12, o12, _ = analyse(sy, tr, ce, None)
    chk(not g12["G4"]["pass"] and g12["G4"]["dp5"] == 1.0, "앞 반 형 5 → 뒤 반 형 2 이면 '수렴 안 됨' (Δp_5 = 1)")
    chk(g12["G4"]["p5_halves"] == [1.0, 0.0], "[음성] 짝 · 홀 프레임으로 나누면 [½, ½] 로 숨는다 — 이어진 반쪽은 [1, 0]")
    chk(o12[str(RC_MAIN)]["halves"] == {"counts": [[0, 0, 0, 0, 0, 4], [0, 0, 4, 0, 0, 0]], "li_frames": [4, 4]},
        "p_k 앞 · 뒤 반 개수 (판독 하한용) = 이어진 반쪽의 형별 개수")
    chk(analyse(sy, [po] * 8, ce, None)[1]["G4"]["pass"], "가만있는 런은 통과")
    tt2 = np.array([5, 2])
    cm = np.zeros((40, 1), int)
    cm[20] = 1
    chk(g4_gate(cm, tt2, 20)["pass"] and g4_gate(cm, tt2, 20)["dp5"] == 0.05, "G4: 차 = 0.05 정확히는 통과 (≤ · 분수로 잰다)")
    cm[21] = 1
    chk(not g4_gate(cm, tt2, 20)["pass"], "[음성] G4: 차 0.10 은 못 지난다")
    tt3 = np.array([5, 2, 4])
    cm3 = np.zeros((40, 2), int)
    cm3[:20, 1], cm3[20:, 1] = 2, 1                                    # Li 하나는 늘 형 5 · 다른 하나는 형 4 → 형 2
    g = g4_gate(cm3, tt3, 20)
    chk(not g["pass"] and g["dp5"] == 0.0 and g["dp2"] == 0.5, "[음성] G4: p_5 는 그대로 · p_2 만 0.5 바뀌어도 못 지난다")
    cm4 = np.zeros((40, 1), int)
    cm4[20:] = 2                                                       # 형 5 → 형 4 (p_2 는 늘 0)
    g = g4_gate(cm4, tt3, 20)
    chk(not g["pass"] and g["dp5"] == 1.0 and g["dp2"] == 0.0, "[음성] G4: p_2 는 그대로 · p_5 만 바뀌어도 못 지난다")
    cmK = np.zeros((1000, 1), int)
    cmK[500:526] = 1
    gK = g4_gate(cmK, tt2, 500)
    chk(not gK["pass"] and abs(gK["dp5"] - 0.052) < 1e-12, "[음성] 1,000 프레임 (800 / 1000 K · 반 500 = 50 ps): Δp_5 0.052 는 못 지난다")
    cmK[525] = 0
    chk(g4_gate(cmK, tt2, 500)["pass"], "1,000 프레임: Δp_5 0.050 (25 / 500) 은 지난다")
    stops(lambda: g4_gate(cmK, tt2, 1000), ValueError, "G4 반 1,000 × 2 ≠ 1,000 프레임이면 멈춘다", "반쪽")

    log("10. G2 (배정률 + 겹침 0 · 개정 1 Q3) · G3 묶음 (stop_gates)")
    ttq = np.array([5, 0])
    full = np.zeros((1000, 1), int)
    one_gap, two_gap = full.copy(), full.copy()
    one_gap[0] = -1
    two_gap[:2] = -1
    ov0, ov1 = {"li_frames_in_2plus": 0}, {"li_frames_in_2plus": 1}
    chk(stop_gates({0.5: full}, one_gap, ttq, ov0)[0]["pass"], "G2: 999/1000 = 99.9 % 는 통과 (≥)")
    stops(lambda: stop_gates({0.5: full}, two_gap, ttq, ov0), GateStop, "G2: 998/1000 는 멈춘다", "G2")
    stops(lambda: stop_gates({0.5: full, 0.7: full}, two_gap, ttq, ov0), GateStop,
          "G2 는 기하 배정으로 잰다 — commitment 배정이 다 차 있어도 기하 빈틈 2/1000 이면 멈춘다", "G2")
    stops(lambda: stop_gates({0.5: full}, full, ttq, ov1), GateStop,
          "G2: 배정률 100 % 여도 사면체 둘에 동시에 든 Li-프레임이 1 이면 멈춘다 (개정 1 Q3)", "둘 이상")
    c7 = full.copy()
    c7[5] = 1
    stops(lambda: stop_gates({0.5: full, 0.7: c7}, full, ttq, ov0), GateStop, "G3: r_c 0.7 에서만 형 0 이어도 멈춘다", "G3")
    g7 = full.copy()
    g7[9] = 1
    stops(lambda: stop_gates({0.5: full}, g7, ttq, ov0), GateStop, "G3: 기하 배정에서만 형 0 이어도 멈춘다", "G3")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    real_rsa = globals()["run_site_analysis"]

    def fake_rsa(sym_, frames_, cell_, frame_, rc_, **kw):           # 배선 시험: commitment 는 꽉 · 기하는 빈틈
        c, g = real_rsa(sym_, frames_, cell_, frame_, rc_, **kw)
        g = g.copy()
        g[1:] = -1
        return c, g
    globals()["run_site_analysis"] = fake_rsa
    try:
        stops(lambda: analyse(sy, [po] * 4, ce, None), GateStop,
              "analyse 배선: commitment 배정이 꽉 차도 기하 배정 빈틈 (3/4) 이면 G2 로 멈춘다", "G2")
    finally:
        globals()["run_site_analysis"] = real_rsa
    real_ov = globals()["li_overlap"]
    globals()["li_overlap"] = lambda *a_, **k_: {"li_frames_in_2plus": 2, "total": 4, "fraction": 0.5, "first": []}
    try:
        stops(lambda: analyse(sy, [po] * 4, ce, None), GateStop, "analyse 배선: 겹침 Li-프레임이 있으면 G2 로 멈춘다",
              "둘 이상")
    finally:
        globals()["li_overlap"] = real_ov
    _, g0s, _, _ = analyse(sy, [po] * 4, ce, None)
    chk(g0s["G2"]["overlap"]["li_frames_in_2plus"] == 0 and g0s["G2"]["overlap"]["total"] == 4 and
        g0s["G2"]["sa_initial_unassigned"][str(RC_MAIN)] == {"li_frames": 0, "fraction": 0.0,
                                                             "last_frame_with_uncommitted_li": None},
        "G2 기록: 겹침 0 / 4 · site-analysis 첫 미배정 몫 (기록만) 0")

    def fake_rsa2(sym_, frames_, cell_, frame_, rc_, **kw):          # 첫 두 프레임에 commitment 배정이 아직 없는 Li
        c, g = real_rsa(sym_, frames_, cell_, frame_, rc_, **kw)
        c = c.copy()
        c[:2] = -1
        return c, g
    globals()["run_site_analysis"] = fake_rsa2
    try:
        _, gU2, oU2, _ = analyse(sy, [po] * 4, ce, None)
    finally:
        globals()["run_site_analysis"] = real_rsa
    chk(gU2["G2"]["sa_initial_unassigned"][str(RC_MAIN)] == {"li_frames": 2, "fraction": 0.5,
                                                              "last_frame_with_uncommitted_li": 1}
        and oU2[str(RC_MAIN)]["unassigned_committed"] == 2 and gU2["G2"]["pass"],
        "G2 기록: site-analysis 첫 미배정 (commitment 배정 없음) 2 / 4 Li-프레임 · 마지막 프레임 1 — 기록만 (G2 는 기하 배정으로 지난다)")
    frD = build_frame(sy, po, ce)
    trkD = track_framework(sy, [po] * 3, ce)
    chk(inverted_tetrahedra([po] * 3, ce, frD)["tet_frames_inverted"] == 0, "진단: 이상 틀 그대로면 뒤집힌 사면체 0")
    chk(li_overlap(sy, [po] * 3, ce, frD, trkD)["li_frames_in_2plus"] == 0, "겹침: 이상 틀 그대로면 0")
    sy2t = np.array(["S", "S", "S", "S", "Li"])
    X2t = np.array([[1.0, 1.0, 1.0], [3.0, 1.0, 1.0], [1.0, 3.0, 1.0], [1.0, 1.0, 3.0]])
    tr2t = [np.vstack([X2t, X2t.mean(axis=0)])] * 3
    ce2t = np.diag([10.0, 10.0, 10.0])
    tet2t = {"atoms": [0, 1, 2, 3], "ideal_vert_frac": (X2t / 10.0).tolist()}
    trk2t = track_framework(sy2t, tr2t, ce2t)
    ov2t = li_overlap(sy2t, tr2t, ce2t, {"tetrahedra": [tet2t, dict(tet2t)], "a_A": 10.0}, trk2t)
    chk(ov2t["li_frames_in_2plus"] == 3 and ov2t["first"][0] == [0, 4, 2],
        "겹침: 똑같은 사면체 둘 안의 Li 는 프레임마다 정확히 2 개 사면체로 센다 (손으로 짠 틀 · 3 프레임)")
    chk(li_overlap(sy2t, tr2t, ce2t, {"tetrahedra": [tet2t], "a_A": 10.0}, trk2t)["li_frames_in_2plus"] == 0,
        "[음성] 겹침: 사면체 하나에만 든 Li 는 0")
    frBad = dict(frD)
    frBad["face_pairs"] = frD["face_pairs"][1:]
    stops(lambda: run_site_analysis(sy, [po], ce, frBad, RC_MAIN), G1Stop,
          "site-analysis 가 찾은 공유면이 틀의 면과 다르면 멈춘다 (면 하나를 뺀 틀)", "공유면")
    tD = frD["tetrahedra"][0]
    XD = np.array(tD["ideal_vert_frac"]) @ ce
    nrm = np.cross(XD[2] - XD[1], XD[3] - XD[1])
    nrm /= np.linalg.norm(nrm)
    flipped = _with(po, tD["atoms"][0], XD[0] - 1.05 * ((XD[0] - XD[1]) @ nrm) * nrm)  # 꼭짓점을 맞은편 면 5 % 너머로
    chk(inverted_tetrahedra([po, flipped], ce, frD)["frames_with_any"] == 1, "[음성] 진단: 꼭짓점 하나를 면 너머로 뒤집으면 잡는다")
    trF = [po, flipped]
    trkF = track_framework(sy, trF, ce)
    XF = TrackedVertices(trF[0], trkF, [tD["atoms"]], [tD["ideal_vert_frac"]], ce, frD["a_A"])(1)[0]
    liF = XF.mean(axis=0)                                              # 뒤집힌 얇은 사면체 안 = 맞은편 이웃 안
    trF2 = [_with(p_, iLi, liF) for p_ in trF]
    ovF = li_overlap(sy, trF2, ce, frD, track_framework(sy, trF2, ce))
    chk(ovF["li_frames_in_2plus"] == 1 and ovF["first"][0][:2] == [1, iLi],
        "[음성] 겹침: 뒤집힌 사면체와 그 이웃에 동시에 든 Li 는 그 프레임에 잡힌다 (뒤집히기 전 프레임은 하나)")
    tA_, tB_ = next((a_, b_) for a_, b_ in frD["face_pairs"]
                    if len(set(frD["tetrahedra"][a_]["atoms"]) & set(frD["tetrahedra"][b_]["atoms"])) == 3
                    and len(set(frD["tetrahedra"][a_]["atoms"])) == 4)
    atA = frD["tetrahedra"][tA_]["atoms"]
    shared = sorted(set(atA) & set(frD["tetrahedra"][tB_]["atoms"]))
    XA_ = np.array(frD["tetrahedra"][tA_]["ideal_vert_frac"]) @ ce
    on_face = XA_[[atA.index(x) for x in shared]].mean(axis=0)
    trE = [_with(po, iLi, on_face)] * 2
    chk(li_overlap(sy, trE, ce, frD, track_framework(sy, trE, ce))["li_frames_in_2plus"] == 0,
        "[음성] 겹침: 두 사면체가 공유한 면 위의 Li 는 어느 쪽에도 안 센다 (엄격 내부)")

    log("11. 궤적 리더")
    with tempfile.TemporaryDirectory() as td:
        wxyz = _write_xyz
        sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5, GT2])
        good = os.path.join(td, "good.xyz")
        wxyz(good, [(sy, po, ce)] * 3)
        s_, p_, c_ = read_trajectory(good)
        chk(p_.shape == (3, len(sy), 3) and np.allclose(c_, ce) and list(s_) == list(sy), "리더: 3 프레임 · 셀 · 원소 그대로")
        sw = sy.copy()
        sw[[0, -1]] = sw[[-1, 0]]
        bad1 = os.path.join(td, "order.xyz")
        wxyz(bad1, [(sy, po, ce), (sw, po, ce), (sy, po, ce)])
        stops(lambda: read_trajectory(bad1), SystemExit, "프레임 사이 원자 순서가 바뀌면 멈춤", "순서")
        bad2 = os.path.join(td, "npt.xyz")
        wxyz(bad2, [(sy, po, ce), (sy, po, ce * 1.01), (sy, po, ce)])
        stops(lambda: read_trajectory(bad2), SystemExit, "셀이 바뀌면 (NPT) 멈춤", "셀")
        lines = open(good).read().splitlines()
        hdr = os.path.join(td, "hdr.xyz")                             # 열 순서가 pos 다음 species
        with open(hdr, "w") as fh:
            for ln in lines:
                t_ = ln.split()
                if "Properties=" in ln:
                    fh.write(ln.replace("species:S:1:pos:R:3", "pos:R:3:species:S:1") + "\n")
                elif len(t_) == 4:
                    fh.write(f"{t_[1]} {t_[2]} {t_[3]} {t_[0]}\n")
                else:
                    fh.write(ln + "\n")
        stops(lambda: read_trajectory(hdr), SystemExit, "머리줄이 species 다음 pos 가 아니면 (열 순서) 멈춤", "Properties")
        cut = os.path.join(td, "cut.xyz")                             # 마지막 프레임이 쓰다 끊김 (증분 기록 중 죽은 런)
        open(cut, "w").write("\n".join(lines[:-2]) + "\n")
        stops(lambda: read_trajectory(cut), SystemExit, "마지막 프레임이 잘리면 멈춤", "잘렸다")
        nolat = os.path.join(td, "nolat.xyz")
        open(nolat, "w").write("\n".join(ln.split(" Properties=")[0].replace("Lattice=", "Cell=") + " Properties="
                                         + ln.split(" Properties=")[1] if "Properties=" in ln else ln
                                         for ln in lines) + "\n")
        stops(lambda: read_trajectory(nolat), SystemExit, "머리줄에 Lattice= 가 없으면 멈춤", "Lattice")

    log("1. 주기 기하")
    Lm = np.array([[6.0683, 0.0, 3.5035], [2.0228, 5.7213, 3.5035], [0.0, 0.0, 35.0355]])   # modelc V0 셀
    fd = rng.uniform(-1, 1, size=(3000, 3))
    brute = np.min(np.linalg.norm((fd[:, None, :] + np.array(list(itertools.product(range(-3, 4), repeat=3))))
                                  @ Lm, axis=2), axis=1)
    chk(np.allclose(np.linalg.norm(min_image(fd, Lm, 12.0)[0], axis=1), brute, atol=1e-9),
        "가장 짧은 이미지 = 무차별 대입 (343 이미지) · modelc 60° 셀")
    plain = np.linalg.norm((fd - np.round(fd)) @ Lm, axis=1)
    chk(np.mean(plain > brute + 1e-6) > 0.05, "[음성] 분율 반올림 한 번은 60° 셀에서 가장 짧은 이미지가 아니다")
    fa_, fb_ = rng.uniform(0, 1, (7, 3)), rng.uniform(0, 1, (5, 3))
    ia, ib, sh, v, r = pairs_within(fa_, fb_, Lm, 12.0)                # 12 Å > 2 × 수직폭 5.72 Å — 이웃 셀 ±1 로는 모자란다
    allsh = np.array(list(itertools.product(range(-5, 6), repeat=3)), float)
    bf = np.linalg.norm((fb_[None, :, None, :] + allsh[None, None] - fa_[:, None, None, :]) @ Lm, axis=-1)
    chk(len(r) == int((bf <= 12.0).sum()) and np.allclose(np.sort(r), np.sort(bf[bf <= 12.0])),
        "pairs_within: 12 Å 안 (원자, 이미지) 쌍 전부 = 무차별 대입 (1331 이미지) · 같은 원자의 이미지도 따로 센다")
    syq, poq = np.array(["P", "Li"]), np.array([[0.1, 0.2, 0.3], [1.0, 2.0, 3.0]])
    st_, pt_, ct_, cp_ = tile_frames(syq, poq, Lm, T221)
    chk(st_.tolist() == ["P", "Li"] * 4 and np.allclose(ct_, np.diag([2.0, 2.0, 1.0]) @ Lm)
        and cp_.tolist() == [[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 0]]
        and np.allclose(pt_[2:4], poq + Lm[1]) and np.allclose(pt_[6:8], poq + Lm[0] + Lm[1]),
        "tile_frames: 2×2×1 = 복사본 우선 순서 (c·N + i) · 셀 행 2 a₁ · 2 a₂ · a₃ · 복사본 이동 = 격자 벡터")
    _, ptf_, _, _ = tile_frames(syq, np.stack([poq, poq + 1.0]), Lm, T221)
    chk(ptf_.shape == (2, 8, 3) and np.allclose(ptf_[1, 4:6], poq + 1.0 + Lm[0]), "tile_frames: 궤적 (nF, N, 3) 도 같은 순서")
    stops(lambda: tile_frames(syq, poq, Lm, (2, 0, 1)), ValueError, "타일링 성분 0 은 거부", "양의 정수")

    log("2. 합성 정육면체 (comp1 꼴 · 4 f.u.) — G1 · 라벨 · 24g · 48h–24g")
    sym, pos, cell, _ = _synthetic("cubic", A1, li_cubic=[GT5] * 24)
    fr = build_frame(sym, pos, cell, "comp1")
    chk(tuple(fr["G1"]["counts_type0_5"]) == (4, 16, 48, 4, 16, 48), "정육면체 G1 = 4 · 16 · 48 · 4 · 16 · 48 (136)")
    chk(fr["labels"]["counts"] == {"16e": 16, "4a": 4, "4d": 4}, "라벨 16e 16 · 4a 4 · 4d 4 (P 배위 기하)")
    chk(len(fr["faces_24g"]) == 24, "24g 면 24 개 (형 5 쌍 = 48 / 2)")
    g24 = (np.array([f["ref_frac"] for f in fr["faces_24g"]]) % 1.0)
    chk(np.any(np.all(np.abs((g24 - np.array(G24) + 0.5) % 1 - 0.5) < 1e-6, axis=1)),
        "24g 면 중심에 결정학 24g (0, ¼, ¼) 가 있다")
    chk(not np.any(np.all(np.abs((g24 - np.array([0, 0, .25]) + 0.5) % 1 - 0.5) < 1e-6, axis=1)),
        "[음성] 24f (0, 0, ¼) (형 2 쌍의 면) 는 24g 면이 아니다")
    d48 = d_48h_24g(fr, cell)
    chk(d48["n"] == 48 and abs(d48["min"] - A1 * math.sqrt(2) / 16) < 1e-9 and abs(d48["max"] - A1 * math.sqrt(2) / 16) < 1e-9,
        f"48h–24g 거리 = a √2 / 16 = {A1 * math.sqrt(2) / 16:.4f} Å (형 5 48 개 모두 · 결정학)")
    keep_per_fu = globals()["PER_FU"]
    globals()["PER_FU"] = (1, 4, 12, 1, 4, 13)
    try:
        stops(lambda: build_frame(sym, pos, cell, None), G1Stop,
              "G1 마지막 셈 대조 배선: 기대 셈이 하나라도 다르면 멈춘다 (형 5 기대를 13/f.u. 로 바꿔 봄)", "G1 사면체 셈")
    finally:
        globals()["PER_FU"] = keep_per_fu

    log("3. 합성 60° 원시 1×1×5 (modelc 꼴 · 5 f.u.) · 회전 · 떨림 · 원자 순서 섞기 · 분석 타일링 2×2×1 (개정 1 Q2)")
    sym6, pos6, cell6, _ = _synthetic("prim60", A6, li_cubic=[GT5] * 27, cl_on_4d=3, rot=ROT, jitter=0.03, rng=rng)
    perm = rng.permutation(len(sym6))
    sym6, pos6 = sym6[perm], pos6[perm]
    fr6 = build_frame(sym6, pos6, cell6, "modelc")
    chk(tuple(fr6["G1"]["counts_type0_5"]) == (5, 20, 60, 5, 20, 60), "60° 셀 G1 = 5 · 20 · 60 · 5 · 20 · 60 (170)")
    chk(fr6["labels"]["Cl_on"] == {"4a": 5, "4d": 3}, "60° 셀: Cl 의 자유 자리 4a 5 · 4d 3 (P 배위 기하로 셈)")
    stops(lambda: build_frame(sym6, pos6, np.diag(np.linalg.norm(cell6, axis=1)), "modelc"), G1Stop,
          "60° 셀을 같은 길이의 직교 셀로 주면 G1 멈춤")
    stops(lambda: build_frame(sym6, pos6, cell6 @ np.diag([1.0, 1.0, 1.0]) * np.array([[1], [1], [0.8]]), "modelc"),
          G1Stop, "60° 셀의 긴 축을 0.8 배로 주면 G1 멈춤")
    syT, poT, ceT2, _ = tile_frames(sym6, pos6, cell6, T221)
    frT6 = build_frame(syT, poT, ceT2, "modelc", tile_factor=4)
    chk(tuple(frT6["G1"]["counts_type0_5"]) == (20, 80, 240, 20, 80, 240) and frT6["G1"]["counts_per_cell"] ==
        [5, 20, 60, 5, 20, 60] and frT6["G1"]["card_total"] == 680,
        "늘린 셀 (248 원자) G1 = 20 · 80 · 240 · 20 · 80 · 240 · ÷ 4 = 카드 5 · 20 · 60 · 5 · 20 · 60 (개정 1 Q2)")
    stops(lambda: build_frame(syT, poT, ceT2, "modelc"), G1Stop, "늘린 셀을 배수 없이 (tile_factor 1) 대면 멈춘다",
          "조성")
    _, _, _, frM = tiled_frame(sym6, pos6, cell6, "modelc", T221, fr6)
    to6 = np.array([t["type"] for t in fr6["tetrahedra"]])
    chk(np.bincount(frM["orig_tet"], minlength=170).tolist() == [4] * 170
        and np.array_equal(np.array([t["type"] for t in frM["tetrahedra"]]), to6[np.asarray(frM["orig_tet"])]),
        "늘린 사면체 680 → 원래 사면체 170: 원래마다 4 개 · 형이 같다")
    real_bf = globals()["build_frame"]
    for what, mut, needle in (("늘린 셀 G1 이 원래 × 4 가 아니면", lambda f: f["G1"].update(counts_type0_5=[5, 20, 60, 5, 20, 61]),
                               "늘린 셀 G1"),
                              ("음이온 라벨이 복사본마다 같지 않으면", lambda f: f["labels"]["by_atom"].update(
                                  {next(iter(f["labels"]["by_atom"])): "4a" if f["labels"]["by_atom"][
                                      next(iter(f["labels"]["by_atom"]))] != "4a" else "4d"}), "라벨"),
                              ("사면체 무게중심이 원래와 안 맞으면", lambda f: f["tetrahedra"][0].update(
                                  ref_frac=(np.asarray(f["tetrahedra"][0]["ref_frac"]) + 0.01).tolist()), "짝지어지지"),
                              ("원래 사면체의 형이 다르면", lambda f: f["tetrahedra"][0].update(
                                  type=5 if f["tetrahedra"][0]["type"] != 5 else 2), "형이")):
        fr_bad = json.loads(json.dumps(fr6))
        fr_bad["labels"]["by_atom"] = {int(k): v for k, v in fr_bad["labels"]["by_atom"].items()}
        mut(fr_bad)
        stops(lambda fb=fr_bad: tiled_frame(sym6, pos6, cell6, "modelc", T221, fb), G1Stop, f"tiled_frame: {what} 멈춘다",
              needle)
    fr_dup = json.loads(json.dumps(fr6))
    fr_dup["labels"]["by_atom"] = {int(k): v for k, v in fr_dup["labels"]["by_atom"].items()}
    fr_dup["tetrahedra"].append(dict(fr_dup["tetrahedra"][0]))       # 같은 무게중심이 둘 → 늘린 사면체가 둘과 짝지어진다
    stops(lambda: tiled_frame(sym6, pos6, cell6, "modelc", T221, fr_dup), G1Stop,
          "tiled_frame: 원래 무게중심이 겹치면 (늘린 사면체가 둘과 짝) 멈춘다", "짝지어지지")
    globals()["build_frame"] = lambda *a_, **k_: (lambda f: f | {"tetrahedra": f["tetrahedra"][:-4] + f["tetrahedra"][-8:-4]})(
        real_bf(*a_, **k_)) if k_.get("tile_factor", 1) != 1 else real_bf(*a_, **k_)
    try:
        stops(lambda: tiled_frame(sym6, pos6, cell6, "modelc", T221, fr6), G1Stop,
              "tiled_frame: 원래 사면체마다 늘린 것이 정확히 4 개가 아니면 멈춘다", "정확히")
    finally:
        globals()["build_frame"] = real_bf

    log("3b. 열 잡음 · 골격 표류: 짝짓기는 표류 뺀 시간 평균 구조로 · 꼭짓점은 이어진 변위로")
    syH, poH, ceH, _ = _synthetic("prim60", A6, li_cubic=[GT5] * 27, cl_on_4d=3, rot=ROT)
    hot = _thermal_frames(syH, poH, ceH, rng2, 40, s_p=0.25, s_free=0.32)    # 1000 K 꼴 변위
    n_stop = 0
    for q_ in hot:
        try:
            build_frame(syH, q_, ceH, "modelc")
        except G1Stop:
            n_stop += 1
    trH = track_framework(syH, hot, ceH)
    frH = build_frame(syH, mean_structure(hot, trH), ceH, "modelc")
    chk(n_stop >= 1 and tuple(frH["G1"]["counts_type0_5"]) == CARD_SYSTEMS["modelc"]["G1"],
        f"[음성] 1000 K 꼴 한 프레임씩 짝지으면 40 중 {n_stop} 이 G1 멈춤 — 표류 뺀 40 프레임 평균으로는 G1 170 통과")
    syD, poD, ceD, _ = _synthetic("prim60", A6, li_cubic=[GT5, GT2, GT4, G24], rot=ROT)
    nD = len(poD) - 4
    baseD = [poD + np.concatenate([rng2.normal(0, 0.05, (nD, 3)), np.zeros((4, 3))]) for _ in range(12)]
    uD = rng2.normal(size=3)
    uD /= np.linalg.norm(uD)
    drifted = [p_ + 1.1 * k * uD for k, p_ in enumerate(baseD)]          # 모두 같이 12 Å 표류 (fixcm 없는 Langevin 꼴)
    _, gU, oU, qU = analyse(syD, baseD, ceD, None, tile=T221)
    _, gV, oV, qV = analyse(syD, drifted, ceD, None, tile=T221)
    chk(oU == oV and qU == qV and gV["G2"]["pass"] and gV["G2"]["inversion_diagnostic"]["tet_frames_inverted"] == 0
        and gV["G1b"]["pass"],
        "60° 셀 (2×2×1): 골격 · Li 가 같이 12 Å 표류해도 (프레임마다 1.1 Å) p_k · q(r) · 진단 · G1b 가 표류 없을 때와 같다")
    baseH = [poD + np.concatenate([rng2.normal(0, 0.25, (nD, 3)), np.zeros((4, 3))]) for _ in range(12)]
    a1D = ceD[0] / np.linalg.norm(ceD[0])
    stepH = 0.5 * float(np.linalg.norm(ceD[0])) / 5.5                   # 평균 표류 = 격자 벡터 a1 의 정확히 절반
    halfD = [p_ + k * stepH * a1D for k, p_ in enumerate(baseH)]
    _, _, oH0, qH0 = analyse(syD, baseH, ceD, None, tile=T221)
    _, gH1, oH1, qH1 = analyse(syD, halfD, ceD, None, tile=T221)
    chk(oH0 == oH1 and qH0 == qH1 and gH1["G2"]["pass"],
        "평균 표류가 격자 벡터의 절반 (3.5 Å · 이미지 경계 위) 이어도 같다 — 평균 구조에서 표류를 빼서 프레임 0 이 이상 틀과 맞다")
    jumpD = [p_.copy() for p_ in baseD[:3]]
    iSD = int(np.where(syD == "S")[0][0])
    jumpD[2][iSD] += 3.3 * uD
    stops(lambda: analyse(syD, jumpD, ceD, None, tile=T221), GateStop,
          "골격 원자가 한 프레임에 3.3 Å (> 원래 셀 가장 짧은 격자 벡터 × 0.45 = 3.15 Å) 뛰면 늘린 셀에서도 G2 멈춤", "움직였다")
    stepD = [p_.copy() for p_ in baseD[:3]]
    stepD[2][iSD] += 2.9 * uD
    trS29 = track_framework(syD, stepD, ceD)
    chk(abs(np.linalg.norm(trS29["disp"][2, iSD] - trS29["disp"][1, iSD]) - np.linalg.norm(stepD[2][iSD] - stepD[1][iSD]))
        < 1e-9, "추적: 한 프레임 2.9 Å 이동 (1000 K 꼬리 ~2.3 Å 보다 큼 · 문턱 3.15 Å 안) 은 이어 붙인다 — 문턱은 가장 짧은 격자 벡터 기준")
    stops(lambda: analyse(syD, stepD, ceD, None, tile=T221), GateStop,
          "그 2.9 Å (짝지은 평균에서 > 1.5 Å) 는 G1b 가 멈춘다 (개정 1 Q1 · 추적 문턱과 다른 게이트)", "G1b")
    chk(abs(shortest_lattice_vector(ceD) - A6 / math.sqrt(2)) < 1e-9 and abs(perp_widths(ceD).min() - 5.7215) < 1e-3
        and abs(shortest_lattice_vector(np.diag([A1, A1, A1])) - A1) < 1e-9,
        "가장 짧은 격자 벡터: 60° 셀 a/√2 = 7.007 Å (수직폭 5.72 Å 와 다르다) · 정육면체 a")

    log("4. 짝짓기 · 조성 · PS₄")
    iS = np.where(sym == "S")[0]
    bad = pos.copy()
    bad[iS[0]] = pos[iS[1]] + np.array([0.15, 0.0, 0.0])
    stops(lambda: build_frame(sym, bad, cell, "comp1"), G1Stop, "음이온 둘이 한 이상 자리로 가면 G1 멈춤", "1 대 1")
    stops(lambda: build_frame(sym, pos, cell, "modelc"), G1Stop, "comp1 구조를 modelc 로 주면 멈춤", "조성")
    s16 = [k for k, lab in fr["labels"]["by_atom"].items() if lab == "16e"][0]
    iPs = np.where(sym == "P")[0]
    vec, _ = min_image((pos[s16] - pos[iPs]) @ np.linalg.inv(cell), cell, 3.0)
    u = vec[np.argmin(np.linalg.norm(vec, axis=1))]
    br = pos.copy()
    br[s16] = pos[s16] + 1.5 * u / np.linalg.norm(u)
    stops(lambda: build_frame(sym, br, cell, "comp1"), G1Stop, "P–S 하나를 1.5 Å 끊으면 G1 멈춤 (라벨 · PS₄)")

    log("5. site-analysis: 결정학 정답 자리의 Li → 형 5 · 2 · 4 (정육면체 · 60° 셀 (2×2×1) · s = −1)")
    inv1 = lambda p: tuple(1.0 - np.asarray(p))                       # noqa: E731  P (½,½,½) 를 지나는 반전 → s = −1 틀
    cases = (("정육면체", "cubic", A1, None, +1, (GT5, GT2, GT4), (1, 1, 1)),
             ("60° 셀 (2×2×1)", "prim60", A6, ROT, +1, (GT5, GT2, GT4), T221),
             ("s = −1 (16e x = 3/8)", "cubic", A1, None, -1, (inv1(GT5), inv1(GT2), inv1(GT4)), (1, 1, 1)))
    for name, kind, a_, rot, s_, li, tl in cases:
        sy, po, ce, _ = _synthetic(kind, a_, s=s_, li_cubic=li, rot=rot)
        nfw = len(po) - 3
        frames = [po + np.concatenate([rng.normal(0, 0.03, (nfw, 3)), np.zeros((3, 3))]) for _ in range(4)]
        fr_, gates, occ, q = analyse(sy, frames, ce, None, tile=tl)
        tt = np.array([t["type"] for t in fr_["tetrahedra"]])
        cm, _ = run_site_analysis(sy, frames, ce, fr_, RC_MAIN)
        chk(all(tt[cm[k]].tolist() == [5, 2, 4] for k in range(4)), f"{name}: 정답 자리 Li → 형 5 · 2 · 4")
        p = occ[str(RC_MAIN)]["p_k"]
        chk(all(abs(p[k] - 1 / 3) < 1e-12 for k in ("5", "2", "4")) and fr_["analysis_tiling"]["reps"] == list(tl),
            f"{name}: p_5 = p_2 = p_4 = 1/3 (분석 타일 {tl})")
        chk(gates["G2"]["pass"] and gates["G3"]["pass"] and gates["G4"]["pass"] and gates["G1b"]["pass"],
            f"{name}: G1b · G2 · G3 · G4 통과")

    log("5b. r_c 배선: 형 4 무게중심에서 0.4 · 0.6 Å 인 Li 는 r_c 0.3 · 0.5 · 0.7 마다 따로 옮긴다")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    iLi = int(np.where(sy == "Li")[0][0])
    frR = build_frame(sy, po, ce)
    t4 = next(t for t in frR["tetrahedra"] if t["type"] == 4)
    X4 = np.array(t4["ideal_vert_frac"]) @ ce
    c4 = X4.mean(axis=0)
    u4 = (X4[0] - c4) / np.linalg.norm(X4[0] - c4)                     # 꼭짓점 쪽 — 확실히 그 사면체 안이다
    for d in (0.4, 0.6):
        _, _, occR, _ = analyse(sy, [po] + [_with(po, iLi, c4 + d * u4)] * 3, ce, None)
        got = tuple(occR[str(rc)]["p_k"]["4"] for rc in RC_ALL)
        want = tuple(0.75 if d <= rc else 0.0 for rc in RC_ALL)
        chk(got == want, f"형 5 → 형 4 중심에서 {d} Å: r_c 0.3 · 0.5 · 0.7 의 p_4 = {want} (r_c 마다 따로 돈다)")

    log("5c. 좌표 감기: 원점 이동 · 원자마다 ±2 격자 벡터 점프 (감싼 · 안 감싼 궤적) 에 p_k · q(r) 가 그대로 (2×2×1)")
    sy, po, ce, _ = _synthetic("prim60", A6, li_cubic=[GT5, GT2, GT4, G24], rot=ROT)
    nfw = len(po) - 4
    base = [po + np.concatenate([rng2.normal(0, 0.05, (nfw, 3)), np.zeros((4, 3))]) for _ in range(6)]
    _, gA, oA, qA = analyse(sy, base, ce, None, tile=T221)
    shift = rng2.uniform(-5.0, 5.0, 3)
    jumped = [p + shift + rng2.integers(-2, 3, (len(p), 3)) @ ce for p in base]
    _, gB, oB, qB = analyse(sy, jumped, ce, None, tile=T221)
    chk(oA == oB and qA == qB and gB["G2"]["pass"] and qA[q_key(R24_MAIN, MIN_STAY_FRAMES)]["li_frames_kept"] == 6,
        "60° 셀 (2×2×1): 원점 이동 + 원자마다 ±2 격자 벡터 점프 (Li 복사본이 서로 자리를 바꾼다) → p_k · q(r) 같다 "
        "(24g 위 Li 6 프레임 셈)")
    raw_tile = [tile_frames(sy, p, ce, T221)[1] for p in jumped]
    cT5 = np.diag([2.0, 2.0, 1.0]) @ ce
    steps5 = [float(np.linalg.norm(min_image((raw_tile[k + 1] - raw_tile[k]) @ np.linalg.inv(cT5), cT5, 20.0)[0],
                                   axis=1).max()) for k in range(len(raw_tile) - 1)]
    chk(max(steps5) > STEP_MAX_LMIN * shortest_lattice_vector(cT5),
        f"(전제) 그 점프를 그대로 늘리면 늘린 셀의 가장 짧은 이미지로도 {max(steps5):.1f} Å 를 뛴다 (원래 격자 벡터 한 칸은 늘린 셀의 "
        "격자 벡터가 아니다) — 그래서 골격은 먼저 이어 붙인다")
    real_cf = globals()["continuous_frames"]
    globals()["continuous_frames"] = lambda frames_, trk_: np.array(frames_, float)
    try:
        stops(lambda: analyse(sy, jumped, ce, None, tile=T221), GateStop,
              "골격을 이어 붙이지 않고 늘리면 (감싼 좌표 그대로) 늘린 셀 추적이 멈춘다")
    finally:
        globals()["continuous_frames"] = real_cf

    log("5d. 얇은 60° 셀의 꼭짓점 이미지 — 원래 셀은 '기준 중심에 가장 가까운 이미지' 여유가 열 운동 크기 → 2×2×1 (개정 1 Q2)")
    sy0, po0, ceT, _ = _synthetic("prim60", A6, rot=ROT)
    frT = build_frame(sy0, po0, ceT)
    invT = np.linalg.inv(ceT)
    worst = (np.inf,)
    for ti, t in enumerate(frT["tetrahedra"]):
        mrg, j, uu = nearest_image_margin(t["ideal_vert_frac"], t["ref_frac"], ceT)
        if mrg < worst[0]:
            worst = (mrg, ti, t["atoms"][j], uu)
    mrg, tX, atV, uV = worst
    chk(0.5 < mrg < 1.0, f"원래 셀 이상 틀에서 꼭짓점의 이미지 여유 최소 {mrg:.3f} Å — 열 운동 크기다 (그래서 늘린다)")
    syTT, poTT, ceTT, _ = tile_frames(sy0, po0, ceT, T221)
    frTT = build_frame(syTT, poTT, ceTT)
    mrgT = min(nearest_image_margin(t["ideal_vert_frac"], t["ref_frac"], ceTT)[0] for t in frTT["tetrahedra"])
    chk(mrgT > 2.5, f"늘린 셀 (2×2×1) 이상 틀에서 그 여유 최소 {mrgT:.2f} Å — 열 운동 (≲ 1 Å) 보다 넉넉하다")
    syL = np.array(list(sy0) + ["Li"])
    atT = [t["atoms"] for t in frT["tetrahedra"]]
    ivT = [t["ideal_vert_frac"] for t in frT["tetrahedra"]]

    def thin_frame(disp, li_cart):
        p = np.concatenate([po0, np.asarray(li_cart, float)[None]])
        p[atV] = po0[atV] + disp * uV
        return p

    def centroid_X(disp):                                             # 꼭짓점을 옮긴 뒤 사면체 tX 의 순간 무게중심
        return _tet_vertices_now(thin_frame(disp, np.zeros(3)) @ invT, [atT[tX]], [ivT[tX]], ceT, frT["a_A"])[0].mean(0)

    def tet_of(fr_, p, x):                                            # 틀 기하만으로 (site-analysis 없이) x 를 품은 사면체
        X = _tet_vertices_now(p @ invT, [t["atoms"] for t in fr_["tetrahedra"]],
                              [t["ideal_vert_frac"] for t in fr_["tetrahedra"]], ceT, fr_["a_A"])
        c_ = X.mean(axis=1)
        v_, _ = min_image((np.asarray(x) @ invT)[None, :] - c_ @ invT, ceT, 0.6 * fr_["a_A"])
        return [t for t in range(len(X)) if np.all(_bary(c_[t] + v_[t], X[t]) > -1e-9)]

    trI = [thin_frame(mrg + 0.15, centroid_X(mrg + 0.15))] * 3
    frI = build_frame(syL, trI[0], ceT)
    hit = tet_of(frI, trI[0], trI[0][-1])
    stops(lambda: run_site_analysis(syL, trI, ceT, frI, RC_MAIN), GateStop,
          "원래 셀 그대로 (site-analysis 자신의 이미지) 는 꼭짓점이 이미지 경계를 0.15 Å 넘은 첫 프레임에서 멈춘다 — 늘리는 이유")
    farQ = max(range(len(atT)), key=lambda t: float(np.linalg.norm(min_image(
        np.asarray(frT["tetrahedra"][t]["ref_frac"]) - po0[atV] @ invT, ceT, 40.0)[0])))
    trQ = [thin_frame(mrg + 0.15, np.asarray(frT["tetrahedra"][farQ]["ref_frac"]) @ ceT)] * 2
    frQ = build_frame(syL, trQ[0], ceT)
    stops(lambda: run_site_analysis(syL, trQ, ceT, frQ, RC_MAIN), GateStop,
          "꼭짓점 대조: site-analysis 가 그 자리를 시험하지 않아 멈추지 않아도 (Li 는 먼 사면체에) 펼친 이미지가 틀과 다르면 "
          "매 프레임 대조가 잡는다", "이미지")
    cI, gI = _tiled_assign(syL, trI, ceT, frI, RC_MAIN)
    chk(len(hit) == 1 and np.all(gI[:, :, 0] == hit[0]) and np.all(cI[:, :, 0] == hit[0]),
        f"2×2×1 로 늘리면 같은 프레임 (여유 {mrg:.2f} + 0.15 Å) 에서 사면체가 틀 그대로 — Li (복사본 넷) 는 제 사면체에")
    farY = max(range(len(atT)), key=lambda t: float(np.linalg.norm(min_image(
        np.asarray(frT["tetrahedra"][t]["ref_frac"]) - po0[atV] @ invT, ceT, 40.0)[0])))
    liY = np.asarray(frT["tetrahedra"][farY]["ref_frac"]) @ ceT
    trS = ([thin_frame(-1.0, centroid_X(-1.0))] + [thin_frame(-1.0, liY)] * 4
           + [thin_frame(d, liY) for d in (-0.45, 0.1, 0.65, 1.2)] + [thin_frame(1.2, centroid_X(1.2))])
    frS = build_frame(syL, mean_structure(trS, track_framework(syL, trS, ceT)), ceT)
    cS, gS = _tiled_assign(syL, trS, ceT, frS, RC_MAIN)
    h0, h9 = tet_of(frS, trS[0], trS[0][-1]), tet_of(frS, trS[-1], trS[-1][-1])
    chk(len(h0) == 1 and h0 == h9 and np.all(gS[0, :, 0] == h0[0]) and np.all(gS[-1, :, 0] == h9[0]),
        "2×2×1: 오래 안 물은 자리 (Li 가 멀리 간 사이 꼭짓점이 −1.0 → +1.2 Å) 도 이미지가 맞다")
    jump = 2.2
    chk(float(np.abs((jump * uV) @ invT).max()) > 0.3, "(전제) 2.2 Å 이동은 원래 셀에서 site-analysis 의 0.3 분율 문턱을 넘는다 "
        "(다시 펼침)")
    trJ = [thin_frame(0.0, liY), thin_frame(jump, liY), thin_frame(jump, centroid_X(jump))]
    frJ = build_frame(syL, trJ[0], ceT)                                # 틀은 첫 프레임으로 (평균은 2.2 Å 점프가 흐린다)
    stops(lambda: run_site_analysis(syL, trJ, ceT, frJ, RC_MAIN), GateStop,
          "원래 셀 그대로는 그 '다시 펼침' (기준 중심에 가장 가까운 이미지) 에서 멈춘다")
    cJ, gJ = _tiled_assign(syL, trJ, ceT, frJ, RC_MAIN, ref=trJ[0])
    hJ = tet_of(frJ, trJ[2], trJ[2][-1])
    chk(len(hJ) == 1 and np.all(gJ[2, :, 0] == hJ[0]) and np.all(cJ[2, :, 0] == hJ[0]),
        "2×2×1: 한 프레임에 꼭짓점이 2.2 Å 뛰어도 이미지가 맞다 — Li 는 제 사면체에")
    real_diff = globals()["_vertex_images_differ"]
    globals()["_vertex_images_differ"] = lambda *a_, **k_: np.array([0])
    try:
        stops(lambda: _tiled_assign(syL, trJ, ceT, frJ, RC_MAIN, ref=trJ[0]), GateStop,
              "대조 배선: 두 추적이 갈렸다고 나오면 G2 로 멈춘다 (대조 함수를 '갈림' 으로 바꿔 봄)", "이미지")
    finally:
        globals()["_vertex_images_differ"] = real_diff
    ivA = np.asarray(ivT, float)
    chk(_vertex_images_differ(ivA, ivA @ ceT, ceT).size == 0, "꼭짓점 이미지 대조: 같은 이미지면 0 개")
    ivB = ivA.copy()
    ivB[3, 2] += np.array([1.0, 0.0, 0.0])
    chk(_vertex_images_differ(ivB, ivA @ ceT, ceT).tolist() == [3],
        "[음성] 꼭짓점 이미지 대조: 꼭짓점 하나가 격자 벡터만큼 다른 이미지면 그 사면체를 잡는다")
    trP = [thin_frame(0.0, liY)] * 2
    frP = build_frame(syL, trP[0], ceT)
    from site_analysis.polyhedral_site import PolyhedralSite as _PS
    real_assign = _PS.assign_vertex_coords

    def shifted_assign(self, all_frac, lat_m):                          # 첫 펼침을 한 격자 벡터 옮긴 이미지로 (꼭짓점 0 만)
        real_assign(self, all_frac, lat_m)
        self._vertex_coords = self._vertex_coords.copy()
        self._vertex_coords[0] += np.array([1.0, 0.0, 0.0])
    _PS.assign_vertex_coords = shifted_assign
    try:
        stops(lambda: run_site_analysis(syL, trP, ceT, frP, RC_MAIN), G1Stop,
              "site-analysis 가 이상 틀을 다른 이미지로 펼치면 (공개 assign_vertex_coords 로 대조) 멈춘다", "다른 이미지")
    finally:
        _PS.assign_vertex_coords = real_assign

    log("5e. 회귀 (개정 1 Q2): 이미지 뒤집힘 없는 modelc 꼴 프레임에서 2×2×1 배정 = 8c1a48f47 배정 (Li · 프레임 · r_c 마다)")
    tr_ = lambda p_, t_: tuple(np.asarray(p_, float) + np.asarray(t_, float))  # noqa: E731  fcc 병진 (prim60 격자 벡터가 아닌 것)
    li_start = [GT5, GT2, GT4, G24, tr_(GT5, (0, .5, .5)), tr_(GT2, (0, 1, 0)), tr_(GT4, (0, .5, .5)), tr_(GT5, (0, 1, 1))]
    syR, poR, ceR, NR = _synthetic("prim60", A6, li_cubic=li_start, cl_on_4d=3, rot=ROT)
    nfR = len(poR) - len(li_start)
    walk = np.cumsum(rng3.normal(0, 0.25, (16, len(li_start), 3)), axis=0)       # 형 1 · 2 · 3 · 4 · 5 를 다 지나고 PS₄ 안은 안 든다
    trR = [poR + np.concatenate([rng3.normal(0, 0.08, (nfR, 3)), walk[k]]) for k in range(16)]
    trkR = track_framework(syR, trR, ceR)
    frR0 = build_frame(syR, mean_structure(trR, trkR), ceR)
    same, moved = True, 0
    for rc in RC_ALL:
        oc, og = _old_assignment_8c1a48f47(syR, trR, ceR, frR0, rc)
        nc, ng = _tiled_assign(syR, trR, ceR, frR0, rc)
        same &= bool(np.all(nc == oc[:, None, :]) and np.all(ng == og[:, None, :]))
        moved = max(moved, int((oc[1:] != oc[:-1]).sum()))
    chk(same and moved >= 3, f"Li 8 개 · 16 프레임 (자리 옮김 {moved} 번 이상): 늘린 셀 배정 (복사본 넷 모두) = 8c1a48f47 배정 "
        "(commitment · 기하 · r_c 0.3 · 0.5 · 0.7)")
    _, _, oR, _ = analyse(syR, trR, ceR, None, tile=T221)
    tt0 = np.array([t["type"] for t in frR0["tetrahedra"]])
    oc5, _ = _old_assignment_8c1a48f47(syR, trR, ceR, frR0, RC_MAIN)
    want_p = {str(k): float(np.mean(tt0[oc5] == k)) for k in TYPES}
    chk(all(abs(oR[str(RC_MAIN)]["p_k"][k] - want_p[k]) < 1e-12 for k in want_p) and oR[str(RC_MAIN)]["li_frames"] ==
        4 * oc5.size, "analyse (2×2×1) 의 p_k = 8c1a48f47 배정의 형 몫 · Li-프레임은 4 배 (복사본) — 몫은 같다")

    log("12. 저장소 V0 (있으면): 카드 12-01 기하 확인 재현 · modelc 2×2×1")
    v0 = {"comp1": REPO / "db/structures/comp1_V0_k444.xyz", "modelc": REPO / "db/structures/modelc_V0_k663.xyz"}
    if all(p.exists() for p in v0.values()):
        for name, p in v0.items():
            s_, p_, c_ = read_trajectory(p)
            f_ = build_frame(s_, p_[0], c_, name)
            chk(tuple(f_["G1"]["counts_type0_5"]) == CARD_SYSTEMS[name]["G1"],
                f"{name} V0: G1 = {' · '.join(map(str, CARD_SYSTEMS[name]['G1']))} ({CARD_SYSTEMS[name]['total']})")
            want = {"comp1": {"4a": 4, "4d": 0}, "modelc": {"4a": 5, "4d": 3}}[name]
            chk(f_["labels"]["Cl_on"] == want, f"{name} V0: Cl 의 자유 자리 {want} (카드 4d-Cl "
                f"{'0' if name == 'comp1' else '60'} %)")
            dd = d_48h_24g(f_, c_)
            chk(abs(dd["mean"] - f_["a_A"] * math.sqrt(2) / 16) < 1e-9, f"{name} V0: 48h–24g = {dd['mean']:.3f} Å (a √2 / 16)")
        import contextlib as _cl
        import io as _io
        with tempfile.TemporaryDirectory() as td:
            with _cl.redirect_stdout(_io.StringIO()) as buf_f:
                rc_f = main(["frame", "--xyz", str(v0["comp1"]), "--system", "comp1", "--out", str(Path(td) / "f.json")])
                rc_fb = main(["frame", "--xyz", str(v0["comp1"]), "--system", "modelc"])
            ff = json.loads((Path(td) / "f.json").read_text())
        chk(rc_f == 0 and ff["G1"]["counts_type0_5"] == [4, 16, 48, 4, 16, 48] and "48h–24g 0.889 Å" in buf_f.getvalue(),
            "frame (명령줄): comp1 V0 → G1 136 · 48h–24g 를 찍고 JSON 을 쓴다")
        chk(rc_fb == 2 and "G1 멈춤" in buf_f.getvalue(), "[음성] frame (명령줄): 계를 잘못 주면 (comp1 V0 를 modelc 로) G1 멈춤 · 종료 2")
        s_, p_, c_ = read_trajectory(v0["modelc"])
        sT, pT, cT, _ = tile_frames(s_, p_[0], c_, T221)
        fT = build_frame(sT, pT, cT, "modelc", tile_factor=4)
        chk(tuple(fT["G1"]["counts_type0_5"]) == (20, 80, 240, 20, 80, 240) and len(sT) == 248,
            "modelc V0 2×2×1 (248 원자): G1 = 20 · 80 · 240 · 20 · 80 · 240 (개정 1 Q2)")
        iA = np.where(np.isin(s_, ANIONS))[0]
        fr_real = (p_[0][iA] @ np.linalg.inv(c_)) % 1.0
        tr_real = build_tetrahedra(fr_real, c_, A6)
        v_real = 0.0
        for tv in tr_real:
            X = _vert_cart(fr_real, tv, c_)
            v_real += abs(np.linalg.det(X[1:] - X[0])) / 6.0
        chk(len(tr_real) != 170 and abs(v_real - abs(np.linalg.det(c_))) < 1e-6 * abs(np.linalg.det(c_)),
            f"[음성] 실제 modelc V0 음이온의 주기 Delaunay 는 빈틈없는 분할인데 {len(tr_real)} ≠ 170 — 이상 틀로 만드는 이유 "
            "(카드 12-01 기록은 127 · 수는 다르지만 둘 다 170 이 아니다)")
        hotR = _thermal_frames(s_, p_[0], c_, rng2, 30, s_p=0.25, s_free=0.32, s_li=0.3)
        frR_, gR, _, _ = analyse(s_, hotR, c_, "modelc")
        chk(frR_["G1"]["pass"] and frR_["analysis_tiling"]["reps"] == [2, 2, 1] and gR["G2"]["fraction"] == 1.0
            and gR["G3"]["pass"] and gR["G1b"]["pass"] and gR["G2"]["overlap"]["li_frames_in_2plus"] == 0,
            "실제 modelc V0 + 1000 K 꼴 열 잡음 30 프레임 (분석 2×2×1): G1 170 · G1b · G2 100 % · 겹침 0 · G3 · 꼭짓점 대조 통과")
    else:
        log("  · 저장소 V0 파일이 없어 12 번을 건너뛴다 (통과 수가 그만큼 적다)")

    log(f"selftest PASS ({ok})")
    return ok


def _with(pos, i, x):
    p = np.array(pos, float, copy=True)
    p[i] = x
    return p


def _write_xyz(path, frames_):
    """selftest 용 extxyz (드라이버 traj.xyz 와 같은 머리줄 꼴). frames_ = [(sym, pos, cell), ...]."""
    with open(path, "w") as fh:
        for sy_k, po_k, ce_k in frames_:
            lat = " ".join(f"{x:.8f}" for x in np.asarray(ce_k).ravel())
            fh.write(f"{len(sy_k)}\nLattice=\"{lat}\" Properties=species:S:1:pos:R:3 pbc=\"T T T\"\n")
            for e, (x, y, z) in zip(sy_k, po_k):
                fh.write(f"{e} {x:.8f} {y:.8f} {z:.8f}\n")


def _thermal_frames(sym, pos, cell, rng, n, s_p, s_free, s_bond=0.05, s_li=0.0):
    """selftest 용 열 잡음 프레임 n 개: PS₄ 를 통째로 σ s_p 옮기고 (결합 S 는 P 를 따라감 + σ s_bond) · 자유 음이온 σ s_free ·
    Li σ s_li (모두 성분마다 · Å). 600–1000 K argyrodite 의 원자 변위 크기 (P 0.2–0.25 · 자유 음이온 0.25–0.35 Å)."""
    sym = np.asarray(sym)
    inv = np.linalg.inv(np.asarray(cell, float))
    iP = np.where(sym == "P")[0]
    owner = {}
    for j in np.where(sym == "S")[0]:
        v, _ = min_image((pos[iP] - pos[j]) @ inv, cell, 3.0)
        d = np.linalg.norm(v, axis=1)
        if d.min() < PS_BOND_A:
            owner[int(j)] = int(iP[int(d.argmin())])
    out = []
    for _ in range(n):
        q = np.array(pos, float, copy=True)
        sh = {int(i): rng.normal(0, s_p, 3) for i in iP}
        for i in iP:
            q[i] += sh[int(i)]
        for j in np.where(np.isin(sym, ANIONS))[0]:
            q[j] += (sh[owner[int(j)]] + rng.normal(0, s_bond, 3)) if int(j) in owner else rng.normal(0, s_free, 3)
        li = np.where(sym == "Li")[0]
        q[li] += rng.normal(0, s_li, (len(li), 3))
        out.append(q)
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        _check_env()
        _selftest()
        return 0
    ap = argparse.ArgumentParser(prog="tetra_site_occupancy.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("frame", help="이상 틀 · 짝짓기 · 라벨 · 형 매기기 · G1 (구조 하나)")
    f.add_argument("--xyz", required=True, help="extended xyz (Lattice=) — 첫 프레임을 쓴다")
    f.add_argument("--system", choices=sorted(CARD_SYSTEMS), default=None, help="주면 카드 조성 · G1 셈도 대조")
    f.add_argument("--out", default=None, help="틀 JSON")
    o = sub.add_parser("occupancy", help="궤적 하나 → p_k (r_c 0.3 · 0.5 · 0.7) · q(r) · G0–G4 · G1b")
    o.add_argument("--traj", required=True, help="traj.xyz (disorder_ensemble_diffusion.py --save_traj)")
    o.add_argument("--system", choices=sorted(CARD_SYSTEMS), required=True)
    o.add_argument("--runner_commit", required=True,
                   help="그 런을 돌린 tools/modelc_v3/run_highT_reseed.sh 의 git 판 (커밋) — 옛 런은 평형 · friction · UMA 를 "
                        "거기서 읽고 (개정 1 Q5), 새 런은 그 sha · 커밋을 결과에 적는다")
    o.add_argument("--label", default=None, help="기록용 (예: comp1_s2_T600)")
    o.add_argument("--save_fs", type=float, default=None, help="옆에 aimd_results.json 이 없을 때만 (그 런은 제외된다)")
    o.add_argument("--out", default=None, help="결과 JSON")
    o.add_argument("--skip_selftest", action="store_true", help="G0 selftest 를 건너뛴다 (결과에 'G0 미확인' 으로 남는다)")
    c = sub.add_parser("settings", help="점검 전용 (계산 없음 · site-analysis 없이) — 궤적마다 카드 MD 설정 대조만 · 다르면 종료 2")
    c.add_argument("--traj", nargs="+", required=True, help="traj.xyz 들 (드라이버 배치 s<N>/d0.00_cfg0/T<K>/ · 옆에 aimd_results.json)")
    c.add_argument("--system", choices=sorted(CARD_SYSTEMS), required=True)
    c.add_argument("--runner_commit", required=True, help="occupancy 의 --runner_commit 과 같은 뜻 (러너 git 판)")
    c.add_argument("--out", default=None, help="대조 기록 JSON")
    g = sub.add_parser("g6", help="G6 한 런 — msd_diffusive_check.framework_split (uma env · ase 필요) → 궤적 sha256 에 묶은 기록")
    g.add_argument("--traj", required=True, help="traj.xyz (옆에 aimd_results.json)")
    g.add_argument("--save_fs", type=float, default=None, help="옆에 aimd_results.json 이 없을 때만")
    g.add_argument("--out", default=None, help="G6 기록 JSON")
    r = sub.add_parser("readout", help="런 기록 + G6 기록 → 개정 1 Q6 판독 (한 번)")
    r.add_argument("--results", nargs="+", required=True, help="occupancy 결과 JSON 들")
    r.add_argument("--g6", nargs="*", default=[], help="g6 기록 JSON 들 (궤적 sha256 으로 묶는다)")
    r.add_argument("--out", default=None, help="판독 JSON")
    a = ap.parse_args(argv)
    return {"frame": cmd_frame, "occupancy": cmd_occupancy, "settings": cmd_settings, "g6": cmd_g6,
            "readout": cmd_readout}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
