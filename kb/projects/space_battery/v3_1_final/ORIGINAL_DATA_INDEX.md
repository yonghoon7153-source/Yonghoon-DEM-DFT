# Original Research Data Index | 원본 연구 자산 보존 색인 (v3.1 FINAL)

**원칙:** 모든 원본 파일(`v1.0`, `v3.0`, `v3.1-RC1`, `AGY_FINAL_REVIEW`)은 일체 수정·삭제하지 않고 `Space_DC_ASSB_FULL_ARCHIVE_v3.1_FINAL.zip`에 원형 보존한다. Claude Project에는 `knowledge/` 8개 파일만 먼저 올리고, 아래 원본 자산은 특정 원문 대조가 필요한 세션에서만 선별 첨부한다.

---

## 1. 전체 보관 아카이브 구성 (`Space_DC_ASSB_FULL_ARCHIVE_v3.1_FINAL.zip`)

| 폴더 / 파일 | 내용 | 비고 |
|---|---|---|
| `v3.1_FINAL/` | Claude Project 최종 인계 패키지 13종 | `Space_DC_ASSB_Claude_Project_v3.1_FINAL.zip`과 동일 |
| `agy_independent_audit/` | AGY Phase A–G 독립 검수 보고서 12종 (교차 검수 교정 반영본) | `00_EXECUTIVE_VERDICT.md`~`11_USER_APPROVAL_REQUIRED.md` |
| `chatgpt_v3.1_rc1/` | ChatGPT `Space_DC_ASSB_Handoff_v3.1_RC1_REVIEW.zip` 및 `.md` 원본 | 바이트 무변경 보존 |
| `original_v1.0/` | 최초 827줄 `space_data_center_ASSB_research_brief_20261128.md` 원본 | 바이트 무변경 보존 |
| `legacy_v3.0/` | `Space_DataCenter_Battery_FULL_ARCHIVE_v3.zip` (47.5 MB, 16 PDF+2 HTML·16시트 Excel·12 MD·3 CSV·BibTeX 84) + `Claude_Project_Upload_Pack_v3.zip` | 바이트 무변경 보존 |
| `reproducibility/` | v3.0 원시 감사 스크립트(`audit_v2_master.py`, `raw_notes/v2/audit_results.json`), OpenAlex 생성 스크립트(`run_openalex_prisma_v3.py`, `refine_openalex_prisma.py`, `build_v3_master.py`), RC1 `reproduce_local_audit.py`, Phase C 검산 스크립트(`_phaseC_physics_audit.py`), **v3.1 최종 Release Gate 스크립트(`verify_v3_1_final_release.py`) 및 감사 결과 JSON** | 완전 재현성 확보 |
| `HASHES_ALL_VERSIONS.sha256` | 원본 + 최종 전체 파일 SHA-256 해시 목록 | 무결성 검증 기준 |

## 2. `legacy_v3.0/Space_DataCenter_Battery_FULL_ARCHIVE_v3.zip` 내 주요 로컬 1차 원문 (`pdfs/`, 18파일 = 16 독립 문서)
- **우주 데이터센터 (8 PDF):** `arxiv_2511.19468_suncatcher.pdf`, `arxiv_2512.09044_bargatin_tether.pdf`, `arxiv_2512.17054_thummala_when_compute.pdf`, `arxiv_2604.27197_turyshev.pdf`, `arxiv_2606.26150_hot_ai_cold_space.pdf`, `arxiv_2607.14172_cost_network_limits.pdf`, `arxiv_2608.27499_turyshev_ops.pdf`, `starcloud_wp.pdf`
- **NASA / SpaceX 우주 배터리 (6 PDF):** `dalton_2021_ieee_iss_liion.pdf`, `iss_liion_startup_cycling.pdf`, `nasa_jpl_d101146_energy_storage.pdf`, `nasa_smallsat_soa_2026.pdf`, `perseverance_ingenuity_battery.pdf`, `starlink_batteries_abw_2025.pdf`
- **전고체전지 Nature Communications (2편 × PDF+HTML):** `hong_zou_2025_natcomm.pdf` (+ `.html`), `wu_cui_2026_natcomm.pdf` (+ `.html`)
- **별도 확인된 출판사 HTML 원문 (로컬 PDF 미보유):** `Miyazawa et al., Aerospace 2025` (`https://www.mdpi.com/2226-4310/12/6/514` — Table 1, Fig. 6–9, Sec 4.2 HTML 확인 완료)
