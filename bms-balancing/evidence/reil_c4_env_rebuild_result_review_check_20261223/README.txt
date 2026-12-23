REIL-C4ENV-REBUILD-RESULT — 두 창 회신이 든 수와 자리를 주 세션이 다시 확인한 기록 (2026-12-23 · 원장 §206)

읽은 것은 저장소의 파일과 git 객체뿐이다. 재구축한 환경 (옛 경로) · 네트워크 · 게이트 · 하네스 · 실행기 · 검토자 파일의 실행은 0 이다.

1. check_review_points.py → check_review_points.out.txt (rc 0 · BAD [])
   [C] CI-IF1 (7,657 행 = 자기 행 7,656 + 주인 행 1 · 고유 경로 7,656 · 두 번 센 1,084 B), [C] CI-IF2 (승인 전 조회 32 + 1 · 승인 뒤 네트워크 S2 · S3 · D8 의 글), 두 창의 비차단 지적을 기록에서 다시 셌다.
   그다음 정정 기록 초안 (docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md) 이 인용한 보고서 · 원장의 줄이 원문 그대로인지, 두 창이 요구한 요소가 문안에 있는지 본다.
   다시 돌리기: python3 -I check_review_points.py <저장소 폴더>
2. check_negative.py → check_negative.out.txt (rc 0 · 놓친 것 [])
   정정 기록의 사본에 틀린 글 일곱 가지를 하나씩 넣으면 1 이 모두 rc 1 로 잡는다. 임시 폴더에서만 한다.
   다시 돌리기: python3 -I check_negative.py <저장소 폴더> <빈 임시 폴더>

한계
- 글귀가 그 자리에 있는지를 기계로 볼 뿐이다. 뜻이 조건을 닫는지는 주 세션이 읽고 판단했고 (원장 §206 의 표), 1저자가 확인한다.
- 설치 파일 자체는 다시 읽지 않았다. '디스크와 같다' 는 실행 때의 기록 (09a · 09d) 이다.
