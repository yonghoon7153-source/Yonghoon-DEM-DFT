---
title: "GH 처분표 — DEM 요청문 03 θ V1 단독 GE 10차 재확인 (Codex GH · 6463ae555 / dcc92997d) — V1 단독 NO-GO (P0-2 해제 · P0-1 1건만)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: GH
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R10 relax_uma_d3.py 1파일 수정 완료 105308532 · gb_theta_uma/러너 무변경 · 183/355/142/158 · 변이 57/57 RED · 11차 GJ 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GH_prompt_dem03_gb_theta_v1_r10_2026_12_14.md`
회신 (Codex · 12-14 · `6463ae555` / `dcc92997d` · **V1 단독 NO-GO**): `kb/reviews/codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md`
증거: `kb/reviews/codex_GH_evidence_2026_12_14/` (`SHA256SUMS` 33/33 OK · 원본 ZIP sha256 `ee38e45af482e37e…` · ZIP 126/126 OK · 5/5 JSON 일치)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** ⛔ `W`·`σ̄` 수치 금지.
> - ✅ **GE P0-2 완전 해소 · 기존 GE 71건 · GB 14건 · 신규 속성 14건 · 무변경 3파일(`gb_theta_uma`/러너/시험) · 156/355/142/158 · 변이 57/57 전부 통과!**
> - 남은 항목은 **`tools/wad/relax_uma_d3.py` 1파일 `P0-1` 단 1건** (+ 비차단 `P2` 1건). Codex가 `gh_differential.py` 대조시험으로 21건 오승인 전부 차단 + 96건 대조군 유지를 이미 확인해 두었으며, 실전 fairchem 체크포인트의 순수 메타데이터(`config`/`epoch`/`step` 등)까지 고려해 깔끔히 마감한다.

## 1. GH 지적 대조 및 처분표

| 항목 | 심각도 | 범위 | 처분 (최소 수정 · `relax_uma_d3.py` 1파일만) |
|---|---|---|---|
| **P0-1** · 최상위 비허용 가중치·중첩 `OrderedDict` 속성 차단 · 내부 판독 없는 최상위 조회 선택 금지 · 활성 `_extra_state` 런타임 버퍼 예외 제외 (`relax_uma_d3.py:241–274, 418–464, 590–632, 872–880, 1048–1058, 1247–1255, 1510–1525`) | **P0 (유일 차단)** | V1 단독 | (1) `OrderedDict` 의 인스턴스 `vars(val)`(e.g. `._metadata`) 비어 있지 않으면 거부(최상위·중첩 모두). (2) 최상위 체크포인트에 컨테이너 키가 있을 때, 비-컨테이너 키 값이 순수 메타데이터(`_is_pure_metadata_value`, 또는 비허용 텐서/배열 포함)가 아니면 즉시 거부(`weights`/`auxiliary`/`outer_extra`/`outer_direct`/`outer_meta`/`mixed_root`/`mixed_alias` 전부 차단; 실전 fairchem `config`/`epoch` 같은 순수 메타데이터 호환). (3) 다중 컨테이너 추적 활성(`tracking_active`) 시 `inner_set` 비어 있으면 최상위 조회만으로 확정 금지(`ambiguous_source`). (4) 활성 모델의 `_extra_state`/`.*._extra_state` 키는 `extra_live_buffer_keys` 런타임 버퍼 예외에서 영구 제외. |
| **P2** · 루트 평탄 `ndarray` 지원 통일 (`relax_uma_d3.py:619–626`) | P2 | 비차단 | 평탄한 루트 상태 사전에서도 `state_dict` 내부와 동일하게 `torch.Tensor` 및 `np.ndarray` 를 일관되게 허용·검증(`root_none` PASS, `root_mismatch`/`root_late` 차단) |

## 2. 다음 절차
- ✅ **R10 수정 완료 (f160581c4 · 통합 코드 기준 `105308532`)**: **`tools/wad/relax_uma_d3.py` 단일 파일만 수정** (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — 유일 잔여 차단 `P0-1` + 비차단 `P2` 전건 해결 (`183/183` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `gh_*`/`ge_*`/`gb_extra`/`fy_live` 209건 오봉인 0건) → 11차 좁은 재승인 프롬프트 `kb/reviews/codex_GJ_prompt_dem03_gb_theta_v1_r11_2026_12_14.md` 작성.
