# 위생 검사 패턴 목록 및 `claude_supp_20261206.zip` 검사 결과

- **실제 위생 적발 건수 (`real_hygiene_hits`)**: **0건**
- **문서화된 오탐 건수 (`documented_false_positives`)**: **1건** (`req01/Fig1_AgC_VGCF_binder_effect_Stage5_Mold.pdf`의 PDF `/Creator` 브라우저 UA 버전 문자열 `HeadlessChrome/Edg` 157계열 4단 숫자가 IPv4 정규식에 매칭됨 — 실제 IP 아님)
- **검사 대상 파일 수**: 상위 136개 파일 + 내부 ZIP (`AgC_VGCF_Stage5_Mold_req01_package.zip`) 멤버 전수 재귀 검사
- **참고**: 본 ZIP 조립 완료 후 `06_hygiene_audit.*`, `MANIFEST.json`, `SHA256SUMS.txt`까지 포함한 전체 압축 해제 재검증을 한 번 더 수행합니다.

## 사용 정규식 패턴 목록 (일반 패턴)

| 카테고리 | 정규식 패턴 |
|---|---|
| `windows_user_path` | `[A-Za-z]:\\(?:Users\|Windows\|Program Files)\\[^\s\"'`]+` |
| `wsl_windows_path` | `/mnt/[a-z]/Users/[^\s\"'`]+` |
| `unix_home_or_lustre_path` | `/(?:home\|Users\|lustre/home\|scratch)/[A-Za-z0-9._-]+` |
| `ssh_user_at_ipv4` | `\b[A-Za-z0-9._-]+@(?:\d{1,3}\.){3}\d{1,3}\b` |
| `ipv4_address` | `\b(?:(?:25[0-5]\|2[0-4]\d\|1\d\d\|[1-9]?\d)\.){3}(?:25[0-5]\|2[0-4]\d\|1\d\d\|[1-9]?\d)\b` |
| `ssh_or_service_port` | `(?:\bssh\b[^\n]*-p\s*\d{2,5}\|\bport\s*[:=]\s*\d{2,5})` |
| `compute_node_or_desktop_host` | `\b(?:DESKTOP-[A-Z0-9]+\|cnode\d+\|node\d+\|gpu\d+\|cpu\d+\|compute\d+\|slurm\d+)\b` |
| `email_address` | `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}` |
| `forbidden_verdict_file` | `\bverdict_results\.json\b` |
| `backticked_commit_sha_in_md` | ``[0-9a-f]{7,40}`` |

## 추가 로컬 전용 금칙어 사전 검사 (리포트 자체 오탐 방지를 위해 리터럴 토큰 비기재)
- 서버 계정명·워크스테이션 별칭, 국내외 기관·대학·기업명, 담당자 성명·직함 리터럴 사전은 메모리 내에서 동일 전수 검사를 수행했으며 적발 **0건**입니다.

## 파일별 요약
- `06_hygiene_audit.json`에 전 파일·내부 ZIP 멤버별 검사 모드 및 적발 건수를 기록했습니다.
- 원본 Mixer `b2_report.tar.gz`는 내부 `runtime.json`·`ldd.stdout`·`preflight/*`에 홈 경로·계정·Lustre IP가 존재함을 사전 적발하여 본 ZIP에서 제외하고, 무결점 JSON만 `04_mixer_b2/*_sanitized/`로 추출했습니다.
- `03_wad/wad_dem_report_stage1_to_8.html`은 `data:image/...;base64,...` 내장 이미지 바이트를 제외한 전체 HTML/CSS/JS/JSON 텍스트에서 **0건** 확인했습니다.
