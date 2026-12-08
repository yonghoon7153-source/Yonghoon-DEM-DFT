# 믹서 B2S4 회수 영수증 (12-08 · 개발 자료 · 혼합도 수치 열람 0)

- 잡: `B2S4U` 393709 (ratio 0.1) · `B2S4C` 393710 (ratio 1.0) · seed 104395301 · 12-06 ~12:15 KST 제출 (`docs/handoff_subsession_to_agy_20261207.md` 4 번 줄).
- 1저자가 ibb 에서 묶어 올린 `b2s4_return.tgz` (sha256 `e4d46e13afd215827ee31eb4ece657b758da055ac94d3ca995c6799b0089d3d2` · 9 항목 · 경로 탈출 · 링크 0) 를 풀어 **영수증 JSON 둘만** 여기 둔다 (서버 경로 · 계정 없음 확인).  `b2_report.tar.gz` 둘은 리포 밖 (B2S3 때처럼 안에 서버 경로가 있고, 사전등록의 조기 열람 금지 = 궤적 혼합도 수치를 열지 않았다).

| 팔 | 잡 | 스케줄러 | 걸린 시간 | 프레임 | `w9` | 분류 | `return_ready` | `b2_report.tar.gz` sha256 | `b2_full_result.tar.gz` sha256 (서버에만) |
|---|---|---|---|---:|---|---|---|---|---|
| `B2S4U` | 393709 | `TIMEOUT` (0:0) | `2-00:00:03` | 222 / 234 | `UNKNOWN_TIME` | `TECH_MISSING_TIMEOUT` | false | `955d162101cf70ee238f8454236331d1136ad45080c811aa700619a2c1b1486a` | `bdd74d2d19421fa53722c6452e137f8e7ff2f9c67526b0678334f77091d87e19` |
| `B2S4C` | 393710 | `TIMEOUT` (0:0) | `2-00:00:03` | 210 / 234 | `UNKNOWN_TIME` | `TECH_MISSING_TIMEOUT` | false | `b2496f970709f72983f8604c95a786b127819e0a111e26d400ea939374934110` | `94b439d83fa2c9eb313a1d61509d1b4492c476baa8def7d8b58f3aa9453582f9` |

- 두 팔 모두 48 시간 한도에 걸려 끝 프레임까지 못 갔다 (B2S3U 384761 = 214 / 234 와 같은 꼴 · `docs/reviews/agy_supp_20261206/04_mixer_b2/mixer_b2_status_and_evidence.md`).  처음 어림 26–28 h (B2S2 실측 26–28 h) 보다 느렸고, 이 속도 (프레임당 약 13–14 분) 면 234 프레임에 약 51–54 h 가 든다 [관찰 · 산술].
- 그래서 사전 고정 확인 시드 셋 (15485863 · 86028121 · 104395301) 가운데 쌍이 다 끝난 것은 B2S2 하나뿐이다 → 등록된 n = 3 주 확인 분석을 지금 할 수 없다.  다음 = 1저자 결정 (진행 기록 12-08 줄).
- ⚠ 사전등록 파일 `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` 의 한글이 첫 커밋부터 깨져 있다 (원장 `MXB2P-01`) — 판정 문턱 원문 = `docs/reviews/mixer_b2_prereg_20261124/ladder.md` §3.
