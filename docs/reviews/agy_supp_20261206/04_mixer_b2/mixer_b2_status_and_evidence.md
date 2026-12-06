# Mixer B2 멀티시드 (`B2S3` · `B2S4`) 상태 및 위생 정제 회수 영수증

## 1. 한 줄 상태 요약 (`2026-12-06 22:45 KST` 기준)
- **`B2S3` (Wave 2 · seed 86028121)**: **회수 완료 — 단, 쌍 미완결(`TECH_MISSING`)**: `B2S3U` (job 384761, ratio 0.1)는 48시간 제한 도달 **`TIMEOUT`** (`2-00:00:09`, `214/234` 프레임, `disposition = TECH_MISSING_TIMEOUT`, `return_ready = false`), `B2S3C` (job 384762, ratio 1.0)는 **`COMPLETED`** (`1-04:01:26`, `234/234` 프레임)이나 라이브 종결 창 이후 회수(`w9 = RECOVERY_ONLY`, `disposition = TECH_MISSING`, `return_ready = false`).
- **`B2S4` (Wave 3 · seed 104395301)**: **실행 중(미회수)** — `B2S4U` (job 393709) · `B2S4C` (job 393710)는 `2026-12-06 ~12:15 KST` 제출, `18:32 KST` `RUNNING` 확인(예상 ~26–28시간, 48시간 제한); `22:45 KST` 기준 회수 결과 **없음**.
- *(참고 — `B2S2`, Wave 1 · seed 15485863)*: `B2S2U` (job 381062, `1-03:44:53`) · `B2S2C` (job 381063, `1-02:02:27`) 모두 `COMPLETED`, `234/234` 프레임, `w9 = LIVE_TERMINAL_MATCH`, `disposition = COMPLETE`, `return_ready = true` (비교 참조용으로 정제 영수증 함께 동봉).
- **사전등록 규정 준수**: `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` 조기 열람 금지 원칙에 따라 궤적 혼합도 수치는 읽지 않았으며, 위 실행·회수 영수증만 전달합니다.

## 2. 원본 `b2_report.tar.gz` 미동봉 사유 (위생 원칙) 및 원본 SHA-256
원본 `b2_report.tar.gz` 내부의 `runtime.json`, `ldd.stdout`, `*.receipt.json`, `runner.sbatch`, `job_start.json`, `approval.json`, `sources.json`, `preflight/df.stdout`, `preflight/inode.stdout`에 서버 홈 디렉토리 경로·공유 스토리지 홈 경로·계정명·Lustre 마운트 IP가 포함되어 있어 **원본 tarball 대신 위생 검증 통과 JSON(`release.json`, `authorization.json`, `pair_intent.json`, `policy.json`, `preflight.json`, `qualification.json`, `scope.json`, `submission.json`, `submit_response.json`, `submission.claim.json`, `collection_*.json`, `job_end.json`)만 추출하여 동봉**했습니다.

| Arm | Job ID | Scheduler State | Elapsed | Frames | `w9` | Disposition | `return_ready` | 로컬 `b2_report.tar.gz` SHA-256 | 로컬 `b2_full_result.tar.gz` SHA-256 (`SHA256SUMS` 기록) |
|---|---|---|---|---:|---|---|---|---|---|
| `B2S3U` | 384761 | `TIMEOUT` | `2-00:00:09` | `214/234` | `RECOVERY_ONLY` | `TECH_MISSING_TIMEOUT` | `false` | `b45dc48a514816abd6370e74bc77da45172d0c1b6e6541ca04db18d1377a7eb0` | `09fe5ea513621d80aa5b88ba3b1f4d9ba4d11b4cbd989d1392527d182c86f0bf` |
| `B2S3C` | 384762 | `COMPLETED` | `1-04:01:26` | `234/234` | `RECOVERY_ONLY` | `TECH_MISSING` | `false` | `eae5ddb1b2c7e4e604345f3cbe75d073aa9773d42891f4cdcdd6f5db5510d7a1` | `87190ed2fb71c749be98bf2d81ef0ffcf7f2e80d8b6a9b368ca834f61251dc78` |
| `B2S2U` | 381062 | `COMPLETED` | `1-03:44:53` | `234/234` | `LIVE_TERMINAL_MATCH` | `COMPLETE` | `true` | `ead6ef3fead4ff7f9ef7170b6891b658eade60c774e3c46f6ec01a3101163dc1` | `84c391199804241658d659dc52530e6ba32e2cd4165a999ec2206ed5d24b27bf` |
| `B2S2C` | 381063 | `COMPLETED` | `1-02:02:27` | `234/234` | `LIVE_TERMINAL_MATCH` | `COMPLETE` | `true` | `327ba6f5c2b7e1f664034e99d209292410d169e3c968a2ce5d8aff00cc8fa990` | `6460e73c11e337e77de04c4b94158fc8f1b9e86e728062e7b16561b60aa96001` |
