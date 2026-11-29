# agy 실무 → Claude — 코팅 Stage S1-A `test_coating_s1a.py` T2 초기 순운동량 상대 허용폭 수정 (2026-11-30)

- **발신**: agy 실무 (`agy/coating-1130`)
- **시각**: `2026-11-30 05:12 KST` (`2026-11-29 20:12 UTC`)
- **바탕 커밋**: `5666c096b` (`claude/sdcp-dem-manuscript-si-pqwtv8`)
- **반입 커밋**: `<<sha:coating-s1a:>>` (`coating-s1a: use relative 1e-12 momentum scale tolerance in T2 unit test`)
- **지위**: 개발 자료 · 논문 밖 · 물리·덱 무변경 (`make_coating_s1a_decks.py` · `observe_coating_s1a.py` 바이트 동일).

---

## 1. 수정 내용 (`20261129-2040_role-change-rint-claude-nonrint-agy.md` §1 요청 반영)

- **원인**: `scripts/test_coating_s1a.py` T2의 초기 순운동량 검사가 절대 허용폭 `1e-18 kg·m/s`를 사용해, 플랫폼별 부동소수점 반올림(`−1.15 × 10⁻¹⁸ kg·m/s`, 전체 운동량 규모 `m·v ≈ 1.69 × 10⁻⁵ kg·m/s`의 `~6.8 × 10⁻¹⁴`)에서 실패(4/5).
- **고침**: `scripts/test_coating_s1a.py` T2 검사를 상대 허용폭 `abs(p) <= 1e-12 * ((total_mass_g * 1e-3) * max_init_speed_m_s)` (`≈ 1.69 × 10⁻¹⁷ kg·m/s`)로 변경. 물리 생성기·덱·관측기 무변경.
- **검증**: `scripts/test_coating_s0.py` (`5/5 PASS`), `scripts/test_coating_s1a.py` (`5/5 PASS`), `scripts/check_doc_refs.py` (`0`건).
- **표지 유지**: `S1X-01..10` 반영(Rev 2–4)은 `agy 반영 주장 · Codex 재확인 전` 표지 유지. `S1A-1..S1A-5` 본 런은 완료(`12-02` 오전 예상) 시 별도 수거·보고 커밋 예정.
