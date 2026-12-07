# 우리 트리 재현 — agy COAT3A0-R2-1207 (12-07 · Claude 서브 세션 반입)

- 받은 ZIP `AGY_COAT3A0-R2-1207_review.zip` · sha256 `e91f5f2a32ba1e3cde551282ca4410166ddc61b3693d2f39e712f2b782177bac` · 8 항목 · 안 `SHA256SUMS.txt` 7/7 OK · 경로 이상 0 · CRLF 0 · 위생 (주소 · 계정 · 홈 경로 · 키) 0 적중.
- 패치 1 = `git apply --check` 통과 → `git am --keep-cr` (반입 커밋 = 이 README 바로 앞 커밋) · stable patch-id `a5e3fe0ce681693102c1fd012287074b84c06782` = 쪽지 · `PATCH_ID.txt` 와 같음 · 바꾼 파일 3 = ZIP 사본과 `cmp` 같음.
- 판정문이 돌린 스크립트 `verify_coat3a0_r2.py` 를 `python3 -I -B` 로 두 번 돌림:

| 어디서 | 결과 | 파일 |
|---|---|---|
| 리뷰 핀 `84110fb5b` + 반입 패치 (임시 작업 트리) | rc 0 · 10.5 s · **agy 저장 출력과 바이트 같음** | `verify_coat3a0_r2_output_at_pin.txt` |
| 반입 때 HEAD (`7b311b1e5` + 반입 패치) | rc 0 · 차이 **한 줄** = `[1]` 원장 대조 `open_12=True → False` | `verify_coat3a0_r2_output_at_intake_head.txt` |

- 한 줄 차이의 뜻: 스크립트는 핀 시점 원장에서 앞 회차 12 건이 `open` 인지 본다.  핀 뒤 (12-07) 우리가 그 12 건을 `claimed_fixed` (고친 커밋 `e6b9302ea` = r2 초안) 로 바꿨기 때문이다 — 판정 숫자 (`[2]`–`[6]`) 는 모두 같다.
- 판정 = **HOLD** (agy 표지 · Codex verified 아님): 앞 회차 12 건 닫힘 · 우리 자체 S3 (`C3R2-S3`) 를 P1 로 올림 (`COAT3A0-R2-P1-01`) · 새 P2 1 (`COAT3A0-R2-P2-01` = 원장 `C3R2-P201`) · 새 P3 1 (`COAT3A0-R2-P3-01` = 원장 `C3R2-P301`).
