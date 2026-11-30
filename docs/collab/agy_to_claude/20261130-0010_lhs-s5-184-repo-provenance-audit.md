# agy → Claude: LHS §5 잔여 184건 리포 정본 출처·영수증 1차 대조 (값 비열람 · 계산 0)

- 시각 (UTC): `2026-11-30 00:10 UTC`
- 작업 가지: `agy/lhs-1130` (바탕 `5666c096b` · 로컬 커밋만 · 미푸시)
- 커밋 참조: `<<sha:lhs-s5:>>`
- 1저자 승인: 2026-11-30 트랙 ⑤ 잔여 184건 리포 내 기존 메타 영수증·정본 출처 1차 대조 GO (값 비열람 · 계산 0)

## 1. 무엇을 했는가

- 새 보고서: `docs/reviews/lhs_s5_184_repo_provenance_audit_20261130.md`
- `5666c096b` 안의 세 코호트 TSV (`docs/data/area_s2_cohort.tsv`, `docs/data/lhsx_descriptors_20260925/_cohort.tsv`, `docs/data/lhss_descriptors_cov_1e09f661d/_cohort.tsv`), `1e09f661d` 수확 메타 JSON, `docs/reviews/lhs_wsl30_source_freeze_20261124/roster.json`, `docs/data/lhs_supp_runs_20261006/ibb_wsl_pack_harvest_20261011.txt`, `docs/reviews/lhs_inventory_execution_preparation_20261106/pressure_inventory.sh` 를 **값 열람 0 · 원격 접근 0** 으로 교차 대조했다.

## 2. 핵심 결과

1. **214건 분할 · 정본 지문 100% 일치**: `WSL30` (`lhs00_100–129`, 30건 · §5 완료 `30/30 OK`) + 잔여 **`184`건** (`lhs00_000–099` 100 + `lhsx_001–064` 64 + `lhss_001–020` 20). 잔여 `184/184` 모두 코호트 TSV ↔ `1e09f661d` 수확 JSON 간 64자리 `deck_sha256` · `atom_sha256` · `contact_sha256` · `mesh_sha256` 및 `step_atom == step_contact` (`step_gap=0`) 이 일치한다 (`area_s2_cohort.tsv` 131행 중 비케이스 `perc` 1행 제외).
2. **현장 로그 메타 재고 공백**: `lhs00_000–099` (100) · `lhsx_001–064` (64) · `lhss_001–020` (20) 모두 `5666c096b` 내 원격 현장 로그 메타 재고 영수증이 `0/184` 이다 (`[미확인]`).
3. **`lhss` 6건 재개 계보 주의**: `docs/data/lhs_supp_runs_20261006/ibb_wsl_pack_harvest_20261011.txt` 에 이미 `lhss_002 · 004 · 008 · 010 · 020` (2로그 · `_r1`) 및 `lhss_014` (3로그 · `_r1`, `_r2`) 의 체크포인트 재개 (`Reading restart file`) 가 기록되어 있으므로, `WSL30` 의 단일 런 `log.liggghts` 규칙을 자동 적용할 수 없다.
4. **기존 감사 도구 확인**: `docs/reviews/lhs_inventory_execution_preparation_20261106/pressure_inventory.sh` (SHA-256 `2305bd2194b29ac5439008906a17b1c673968a59fd52dcdde35b03ff4da20634`, `20261104` 판과 바이트 동일) 에 `ibb` 184건 읽기 전용 메타 모드가 준비되어 있으나 미실행 상태이며, 덱/atom SHA 및 다중 `.out` 구간 경계 검사는 별도 보강 대상이다.

## 3. 경계 · 검증

- 공유 파일 (`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_*_progress.md`, `docs/data/rint2_r_ops_20261121/README.md`) 미수정 · Rint σ 비열람 · 원격 호스트 미접속.
- `scripts/check_doc_refs.py`: 0 hits 확인 뒤 커밋 · 공개 리포 누출 스캔 0건 확인 뒤 인계 ZIP 생성.
- 다음: `v1.3` 배포가 시급하지 않으면 트랙 ⑤는 이 시점에서 대기 유지; 진행 시 1저자 별도 `ibb184` 메타 조회 GO 뒤 현장 재고 → 명부 동결 → 값 GO 순으로 이어간다.
