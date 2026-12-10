[CODEX 독립 리뷰] COAT3A1-3BV21-1210 — GO · 추론 High
요청: docs/reviews/codex_coat3a1_3bv21_closure_request_20261210.md

실무 = AGY 실무 창 (AGY_HANDOFF-1209_practice_13.zip) · 반박 = Codex 독립 리뷰 창 (다른 모델·독립 환경).

**C5 판정 | 5/5 CLOSED.** 직전 부분 B의 문서 HOLD를 해제한다. 1저자 3B-Q1..Q5 비준에 올릴 수 있으며, 비준 뒤 T_3B1..T_3B7을 시험부터 구현할 수 있다. 신규 생산 발사는 구현과 검증 뒤 별도 승인 대상이다.

## C1–C4 대조

[원자료 대조] 행 번호는 `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` v2.1과 `docs/data/coating_stage3a1_supp_20261210/README.md` 기준이다. 직전 5건에 한정했다.

|질문 · 지적|처분|확인 근거|
|---|---|---|
|C1 · V2-B01 P1|CLOSED|초안 23·26·35·165–172행. 무응집 경로 A도 마찰 법선 검증이 필수다. 12c 정지 2원판 중심선 대비 오차 ≤5°, μ=0 법선 하중에서 접선 이동 0, 원·평면 해석 법선을 복원했다. 내부 간격 ≤2h, 빈 셀 0, 계면에서만 분리, 3격자 인장 응력 요동 감소도 명시했다.|
|C2 · V2-B02 P2|CLOSED|54·67·77–78·152·185–189행. 단계별 올림 합 34,656 / 69,310 / 23,105 / 46,208 및 조건부 103,965, 총시간 10.379401이 직전 검산과 일치한다. 5.85–7.32 / 11.71–14.63 / 17.56–21.95 h는 추정치다. 초기 비접촉 30걸음과 접촉 활성 구간, 병렬 입출력 여유를 구별했다.|
|C3 · V2-B03 P2|CLOSED|82–99·110·133–136·173–176·202행. AM 노드 반력과 날 충격량, ±180° 병합, 꼬리 전 구간의 연속 분리와 한 점 부착, 이탈 시 APIC 운동에너지 1회 이관을 명시했다. 상대차는 세밀한 쪽 절댓값이 분모다. L·NEG·C가 모두 참이어야 통과하고 C만 실패해도 HOLD다.|
|C4 · V2-A01 P2|CLOSED|README 14·17–18·51–52행. 13.8445°, 695 / 1,390 / 2,085걸음, ε/2에서 −0.0146°를 반영했다. 두 노드 순간 점등은 가설로 한정하고 누적 소산 5.60배를 표시했다.|
|C4 · V2-A02 P3|CLOSED|README 24행 및 초안 45·175행. 보관 원본은 유지하고 신규 환경 기록은 중립 역할명을 쓴다. v2.1 본문에서 장비 고유 별칭 검출 0건이다.|

**비차단 표기 정정** — 초안 4행 변경 요약의 `G3B0-FAIL = L ∧ NEG ∧ C`에서 왼쪽을 `3B0_PASS`로 통일하기 바란다. 본문 136행, T_3B5 반례 174행, Q3 비준안 202행의 판정은 일치한다. 새 종결 조건은 없다.

## 무결성과 비회귀

[직접 재현] 입력 3,717,770 B · SHA-256 `5c157500bf0738b24ce57e93982f6724164c25bbaf58092a553fcde0cd74d915`. 내부 목록 532/532, 격리 적층 79/79, 입력·적층 stable patch-id와 실무 대응 트리 각 79/79, files/ 454/454 일치. 직전 Codex 리뷰 반입 patch-id `438b25c5247d4b792f7655dd6331757545d3a2e1` 보존.

- 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`
- 실무 끝 `bdbf960cf2de24b53ce2175df227869b963f1ec0`
- 격리 적층 리뷰 핀 `a665f9a42751edf8b1fe3377ad7251e943d6c59b`
- 공통 트리 `beb3e13fe0dd6bd15040af3d79c7ece8ff964f81`

[직접 재현] 직전 실무 끝 e7bb3b954와 비교해 보강 폴더의 변경은 README와 정식 체크섬 목록뿐이다. 정식 8/8 일치. 원 JSON 6개(팔 영수증 3개, 환경 1개, 요약 2개)와 원 체크섬 목록 1개는 모두 불변이다. scripts/ 전체 트리와 CLAUDE.md, docs/reviews/findings.json, docs/session_20260923_progress.md의 객체 ID가 동일하다.

증거는 intake.json의 순서별 커밋·patch-id와 scope.json의 대상별 해시다. 격리 사본에서 git am --3way, git patch-id --stable, git rev-parse로 확인했다. 저장소 루트에서 `python -B docs/reviews/codex_coat3a1_3bv21_evidence_20261210/scope.py`로 문서·해시 대조를 재현할 수 있다.

기존 51개 시험과 기하·산술은 재실행하지 않았다. 금지 결과·타 판정 미열람, 생산·원격 접속·실무 저장소 변경·푸시 0건. DEVELOPMENT_DATA_ONLY · physics_result=false · stage3_go=false · three_dimensional_go=false. 3A0_HOLD (NOT_MET), 3A1_PASS, 3A1_SUPP_HOLD 유지. C3-11 실물 환산 [미확인].
