REIL-C4ENV-REBUILD-v5 발송 자료 (2026-12-22 · 원장 §200) — 대상 커밋 8857ebcd3d95fc2704289655ab297c3bee977d5d

- PASTE.txt — 두 창 (Codex · agy) 에 그대로 붙여 넣는 본문 (6,967 B · sha256 68211125ff822d9a413fd7f705bd6ad4197421d18d5edf73dab206a01efafaec).
  docs/REIL_C4_ENV_REBUILD_SEND_v5_20261222.md 의 `---` 두 줄 사이 (앞뒤 빈 줄 뺌 · 끝 줄바꿈 1).
- CODEX_ACCESS_SUPPLEMENT.txt — 대상 커밋이 없는 검토 기기용 접근 보충 (본문 다음에 · 오프라인 ZIP 과 함께 · 3,540 B · sha256 f1cbc6d478369d633374f11efb029b06568180f47912210d20f0fc8a307dbed8).
  agy 는 1저자 로컬 저장소를 대상 커밋까지 fetch 해서 본다 (v4 회차와 같음 — 이 보충은 주지 않는다).
- offline/ — Codex 용 오프라인 검토 자료. ZIP 은 저장소에 넣지 않는다 (같은 설정 · 같은 대상 커밋으로 다시 만들면 같은 바이트).
  CONFIG.json (대상 커밋 · 파일 33 · 폴더 9 · ZIP 시각) · build_offline_generic.py (빌더 · v4 판과 같은 바이트 · 저장소 경로 /home/user/Yonghoon-DEM-DFT 고정) ·
  MANIFEST.json · README_OFFLINE.md · TREES.txt (ZIP 안의 것과 같은 바이트) · PACKAGE_SHA256.txt (2,752,254 B · 7501c8e8…) ·
  verify_offline.py (README 의 확인 1–4 를 새 빈 폴더에서 재현 · v4 판과 같은 바이트) · check_protected_trees.py (실행기의 보호 tree 19 개를 자료의 트리 원본만으로 대조 ·
  실행기는 텍스트로만 읽음 · v4 판과 같은 바이트) · VERIFY_OUTPUT.txt (다시 만들기 · 확인 1–4 · 보호 tree 대조의 출력 — 셋 다 rc 0).
- 이 폴더의 스크립트는 주 세션의 도구다. 검토 자료 (ZIP 의 files/) 가 아니며 검토자는 실행하지 않는다.
