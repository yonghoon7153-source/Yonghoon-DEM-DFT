---
title: "Codex GJ 회신 — DEM 요청문 03 θ V1 단독 GH 11차 재확인 (105308532 · 8eefa098d) — V1 단독 NO-GO (기존 209건 오봉인 0건 · Q2 통과 · relax_uma_d3 _extra_state P0-1 1묶음 + 비차단 P2 2건)"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: GJ
track: wad
channel: codex
kind: reply
status: 수령 2026-12-15 (V1 단독 NO-GO · 기존 209건 오봉인 0건 & Q2 무변경 3파일 통과 · relax_uma_d3 P0-1 1묶음 + 비차단 P2 2건 · 대조시험 209+39 확인 · ZIP 137/137 & 반례 4/4 JSON 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GJ_prompt_dem03_gb_theta_v1_r11_2026_12_14.md`
증거: `kb/reviews/codex_GJ_evidence_2026_12_14/` (`SHA256SUMS` 35/35 OK · 원본 ZIP `codex_GJ_evidence_2026_12_14.zip` sha256 `58a15e578c9ede2f…` · ZIP 137/137 OK · 4개 GJ 반례 `105308532` 재현 4/4 JSON 일치)
처분표: `kb/reviews/claude_GJ_reconcile_dem03_gb_theta_v1_r11_2026_12_15.md`

---

**GJ 판정 — θ V1 단독(ibb GPU 1장) NO-GO. 기존 GH 반례는 닫혔지만 같은 P0-1 범위에서 합성 판정이 뒤집히는 경로가 남습니다.**

## V1 지적

**P0-1 · 순수 `_extra_state`가 일대일로 대조되지 않습니다.** [relax_uma_d3.py 1176–1184행](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/105308532/tools/wad/relax_uma_d3.py#L1176-L1184)과 [1294–1305행](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/105308532/tools/wad/relax_uma_d3.py#L1294-L1305)에서 다음 세 경우를 재현했습니다.

- `collision_mismatch`에서 `model.norm._extra_state`와 `norm._extra_state`가 접두어 제거 후 같은 키가 됩니다. 뒤의 값이 실제 사용한 항목을 덮어써 틀린 상태로 15회 평가·봉인·판정 통과합니다. 키 순서만 뒤집은 `reverse_mismatch`는 평가 전에 거부됩니다.
- `renamed_none`과 `renamed_mismatch`는 체크포인트와 가중치 지문이 같습니다. 활성 상태만 `other._extra_state`로 노출하면 교집합이 비어도 비교가 참입니다. 두 검증 표시가 모두 참인데 모의 판정은 False에서 True로 바뀝니다.
- `bufferalias_late`에서 같은 추가 상태가 `norm.running_mean`으로 복원되면 일반 런타임 버퍼로 빠집니다. 평가 도중 값이 바뀌어도 봉인됩니다.

**최소 수정**은 양쪽 키 정렬 중 충돌을 거부하고 계산에 쓰이는 추가 상태의 키 집합과 지문을 전부 대조하는 것입니다. 이름 변경이나 버퍼 변환은 대응을 입증한 경우에만 허용하세요. 별도 예외는 버전 정보처럼 계산에 쓰이지 않는다고 명시한 형식으로 제한하세요.

**P2 · 비차단.** [228–234행](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/105308532/tools/wad/relax_uma_d3.py#L228-L234)에서 `np.ascontiguousarray` 뒤 형상을 기록해 `()`와 `(1,)`이 같은 지문이 됩니다. 평탄 루트와 내부 양쪽에서 재현했으며 이 사례의 판정은 바뀌지 않았습니다. 원래 형상을 먼저 기록하거나 허용 변환을 명시하세요. [386–395행](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/105308532/tools/wad/relax_uma_d3.py#L386-L395)은 내부 `_metadata` 조회도 읽기로 셉니다. 동일 가중치 캐시를 쓴 대조에서는 오판이 없었으므로 읽기 증명의 한계로 남깁니다.

## Q1–Q3

**Q1.** GH·GE·GB·FY 기존 209건에서 오봉인 0건, 기존 양성 유지, 평탄 루트 배열 지원은 해제입니다. 새 P0 반례 때문에 전체 해제는 보류합니다. 임시 사본에서 충돌 거부와 버전 정보 예외를 포함한 전수 대조를 적용해 기존 209건의 결과가 유지되고 추가 39건의 오봉인이 사라짐을 확인했습니다. 정식 수정은 하지 않았습니다.

**Q2.** 지정 8파일 SHA-256 일치. θ 도구·실행기·셸 시험은 GB·GE·GH와 바이트 동일합니다. 이완 도구 183/183, θ 355/355, CSL 142/142, 셸 158/158, 사전검사 rc=0, 변이 57/57 검출입니다. 구판 FV·FY 스크립트 두 개는 옛 동작을 기대해 rc=1이며 JSON을 현행 기준으로 재검증했습니다.

**Q3.** P0-1만 수정한 뒤 정상 대조 유지, 양쪽 키 순서의 충돌 거부, 이름 변경·버퍼 변환으로 인한 오봉인 0건을 확인하면 됩니다. GE P0-2는 해제 유지입니다. sweep·5점 적합·V3b·감시기는 별도입니다.

코드 `105308532` · 요청문 `8eefa098d`. CPU 모의 시험만 했습니다. 실제 ibb 모델에서 해당 키 조합이 쓰이는지는 확인하지 않았습니다. 저장소 변경과 생산 실행·제출은 없습니다.
