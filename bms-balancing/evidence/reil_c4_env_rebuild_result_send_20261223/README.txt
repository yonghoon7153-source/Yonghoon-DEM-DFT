REIL-C4ENV-REBUILD-RESULT 발송 자료 (2026-12-23 · 원장 §205) — 대상 커밋 a2acdba5f128d922ad7031bdced1eeeec151c316

- PASTE.txt — 두 창 (Codex · agy) 에 그대로 붙여 넣는 본문 (6,612 B · sha256 9b251075d17411cafa92bbd37c6160a3ba1cca58299156b14efee61b753759e1).
  docs/REIL_C4_ENV_REBUILD_RESULT_SEND_20261223.md 의 `---` 두 줄 사이 (앞뒤 빈 줄 뺌 · 끝 줄바꿈 1).
- CODEX_ACCESS_SUPPLEMENT.txt — 대상 커밋이 없는 검토 기기용 접근 보충 (본문 다음에 · 오프라인 ZIP 과 함께 · 3,543 B · sha256 415123e320fac6220e161f70af4e07edec437db51d73c47d30df837e6dc3d424).
  agy 는 1저자 로컬 저장소를 대상 커밋까지 fetch 해서 본다 (앞 회차와 같음 — 이 보충은 주지 않는다).
- offline/ — Codex 용 오프라인 검토 자료. ZIP 은 저장소에 넣지 않는다 (같은 설정 · 같은 대상 커밋으로 다시 만들면 같은 바이트).
  CONFIG.json (대상 커밋 · 파일 27 · 폴더 8 · 이력 커밋 5 · ZIP 시각) · 빌더와 확인 도구 둘 (v5 판과 같은 바이트) · add_history.py · verify_history.py · verify_history_negative.py (이번에 더함 — ZIP 의 history/ 를 만들고 · 대조하고 · 한 곳씩 바꾼 사본을 거절하는지 봄) · MANIFEST.json · README_OFFLINE.md · TREES.txt (ZIP 안의 것과 같은 바이트) ·
  PACKAGE_SHA256.txt (2,708,024 B · 0cec3922…) · VERIFY_OUTPUT.txt (다시 만들기 · 확인 1–4 · 보호 tree · 이력 대조의 출력 — 모두 rc 0).
- 이 폴더의 스크립트는 주 세션의 도구다. 검토 자료 (ZIP 의 files/) 가 아니며 검토자는 실행하지 않는다.
