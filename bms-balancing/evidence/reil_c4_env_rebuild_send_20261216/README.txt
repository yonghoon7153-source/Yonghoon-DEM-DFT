REIL-C4ENV-REBUILD-v3 발송 자료 (2026-12-16 · 원장 §191) — 대상 커밋 b447eb7e9afb394f672f0fb4dc238a246459e83a

- PASTE.txt — 두 창 (Codex · agy) 에 그대로 붙여 넣는 본문 (5,374 B · sha256 219fc88a1a2a873699ebfe07234696fd250cd5128f7d0e6386d6c45316b713fb).
  docs/REIL_C4_ENV_REBUILD_SEND_v3_20261216.md 의 `---` 두 줄 사이 (앞뒤 빈 줄 뺌 · 끝 줄바꿈 1).
- CODEX_ACCESS_SUPPLEMENT.txt — 대상 커밋이 없는 검토 기기용 접근 보충 (본문 다음에 · 오프라인 ZIP 과 함께 · 2,996 B · sha256 2708bb3d02759439979a429d6e0396c57e580c4882ff1ce59928c0de8edb4faa).
- offline/ — Codex 용 오프라인 검토 자료. ZIP 은 저장소에 넣지 않는다 (같은 설정 · 같은 대상 커밋으로 다시 만들면 같은 바이트).
  CONFIG.json (대상 커밋 · 파일 31 · 폴더 7 · ZIP 시각) · build_offline_generic.py (빌더 · v2 판과 같은 바이트 · 저장소 경로 /home/user/Yonghoon-DEM-DFT 고정) ·
  MANIFEST.json · README_OFFLINE.md · TREES.txt (ZIP 안의 것과 같은 바이트) · PACKAGE_SHA256.txt (1,943,049 B · f4341e64…) ·
  verify_offline.py (README 의 확인 1–4 를 새 빈 폴더에서 재현 · v2 판과 같은 바이트) · check_protected_trees.py (실행기의 보호 tree 19 개를 자료의 트리 원본만으로 대조 ·
  실행기는 텍스트로만 읽음 · v2 판과 같은 바이트) · VERIFY_OUTPUT.txt (다시 만들기 · 확인 1–4 · 보호 tree 대조의 출력 — 셋 다 rc 0).
- 이 폴더의 스크립트는 주 세션의 도구다. 검토 자료 (ZIP 의 files/) 가 아니며 검토자는 실행하지 않는다.
