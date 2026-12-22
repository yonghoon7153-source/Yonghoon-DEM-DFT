REIL-C4ENV-REBUILD-v4 발송 자료 (2026-12-22 · 원장 §196) — 대상 커밋 90a915c87419289774d5a79e3773c11f6db5f4b6

- PASTE.txt — 두 창 (Codex · agy) 에 그대로 붙여 넣는 본문 (6,385 B · sha256 17e4a2a723b0d2fcda53ae8278fee4f8d8743708c8c2a82d386292c006cffbed).
  docs/REIL_C4_ENV_REBUILD_SEND_v4_20261221.md 의 `---` 두 줄 사이 (앞뒤 빈 줄 뺌 · 끝 줄바꿈 1).
- CODEX_ACCESS_SUPPLEMENT.txt — 대상 커밋이 없는 검토 기기용 접근 보충 (본문 다음에 · 오프라인 ZIP 과 함께 · 3,545 B · sha256 4e0a9de1ad71af7de0e8721ca5c3d267031c2cab44559a12999c308c7d435fc1).
  agy 는 1저자 로컬 저장소를 대상 커밋까지 fetch 해서 본다 (v2 회차와 같음 — 이 보충은 주지 않는다).
- offline/ — Codex 용 오프라인 검토 자료. ZIP 은 저장소에 넣지 않는다 (같은 설정 · 같은 대상 커밋으로 다시 만들면 같은 바이트).
  CONFIG.json (대상 커밋 · 파일 32 · 폴더 8 · ZIP 시각) · build_offline_generic.py (빌더 · v3 판과 같은 바이트 · 저장소 경로 /home/user/Yonghoon-DEM-DFT 고정) ·
  MANIFEST.json · README_OFFLINE.md · TREES.txt (ZIP 안의 것과 같은 바이트) · PACKAGE_SHA256.txt (2,376,357 B · 415fa4fd…) ·
  verify_offline.py (README 의 확인 1–4 를 새 빈 폴더에서 재현 · v3 판과 같은 바이트) · check_protected_trees.py (실행기의 보호 tree 19 개를 자료의 트리 원본만으로 대조 ·
  실행기는 텍스트로만 읽음 · v3 판과 같은 바이트) · VERIFY_OUTPUT.txt (다시 만들기 · 확인 1–4 · 보호 tree 대조의 출력 — 셋 다 rc 0).
- 이 폴더의 스크립트는 주 세션의 도구다. 검토 자료 (ZIP 의 files/) 가 아니며 검토자는 실행하지 않는다.
