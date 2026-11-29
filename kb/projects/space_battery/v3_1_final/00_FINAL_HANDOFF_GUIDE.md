# 최종 인계 가이드 — Space Data Center & ASSB Research (v3.1 FINAL)

**버전:** **v3.1 FINAL** · **릴리스 일자:** 2026-11-29 (KST)  
**승인 상태:** 연구자 의사결정 **D01–D10 전면 승인 완료** (`knowledge/06_DECISION_LOG.md`, `knowledge/07_USER_APPROVAL.md` 기록). 단, 모든 과학적 결론은 향후 1차 원문·실험 근거에 따라 변경 이력을 남기고 수정 가능.

---

## 1. 업로드 파일 vs 복붙 프롬프트 엄격 구분

**절대 ZIP 전체나 `prompts/`·이 가이드를 Claude Project Knowledge에 중복 업로드하지 마세요.**

| 폴더 / 파일 | 용도 | Claude 적용 방법 |
|---|---|---|
| `knowledge/00_RESEARCH_CHARTER.md` | 확정된 연구 방향·9대 원칙·가설 H1–H6 | **★ Knowledge 업로드 (1/8)** |
| `knowledge/01_EVIDENCE_AUDIT.md` | 6단계 검증 상태·로컬 PDF & `Miyazawa 2025` HTML 원문 대조·탐색적 코퍼스 해명 | **★ Knowledge 업로드 (2/8)** |
| `knowledge/02_MISSION_SYSTEM_MODEL.md` | 시나리오 A–E 분리·방열(`53.2 vs 96.3 m²`)·파라메트릭 질량식·단순 감열 한계 | **★ Knowledge 업로드 (3/8)** |
| `knowledge/03_DOE_AND_COMPUTE_GATES.md` | 4단계 DOE(초기 6–12셀 Pilot~장기확장) + DFT/MLIP/DEM/PKA 게이트 | **★ Knowledge 업로드 (4/8)** |
| `knowledge/04_RESEARCH_OPERATIONS.md` | 데이터 계약·탐색적 코퍼스 관리·비용/승인 운영 규칙 | **★ Knowledge 업로드 (5/8)** |
| `knowledge/05_CLAIM_REGISTER.csv` | 30건 독립 검증 주장 원장 (`VERIFIED` 6 / `PARTIALLY VERIFIED` 14 / `CONTRADICTED` 5 / `HYPOTHESIS` 3 / `UNVERIFIED` 2) | **★ Knowledge 업로드 (6/8)** |
| `knowledge/06_DECISION_LOG.md` | 연구자 승인 D01–D10 공식 결정 로그 (RC1↔AGY 번호 대응표 포함) | **★ Knowledge 업로드 (7/8)** |
| `knowledge/07_USER_APPROVAL.md` | 2026-11-29 연구자 승인 기록 + 실물 입력 대기 항목(L01–L05) | **★ Knowledge 업로드 (8/8)** |
| `prompts/01_CLAUDE_PROJECT_INSTRUCTIONS.md` | Claude Project 시스템 지시사항 | **Project Instructions 칸에 본문 복사** |
| `prompts/02_FIRST_SESSION_PROMPT.md` | Claude 첫 세션 착수 프롬프트 | **첫 채팅 메시지에 본문 복사 (+ L01–L05 입력)** |
| `ORIGINAL_DATA_INDEX.md` | 원본 v1.0·v3.0·RC1·16 PDF·Excel·CSV·BibTeX 로컬 보관 색인 | 로컬 참고 (필요 시에만 개별 자료 첨부) |
| `00_FINAL_HANDOFF_GUIDE.md` | 이 가이드 | 로컬 참고 (업로드 불필요) |
| `MANIFEST.sha256` | 이 패키지 전 파일 SHA-256 무결성 매니페스트 | 압축 해제 후 무결성 확인용 |

---

## 2. 3분 Claude Project 이식 절차

1. Claude에서 새 Project(예: `Space-DC-ASSB-Research-v3.1`)를 생성한다. 기존 v3.0 Project를 재사용한다면 **기존 지시사항과 오래된 v3.0 파일을 모두 제거**한다.
2. `knowledge/` 폴더의 **8개 파일**을 Project Knowledge에 업로드한다. *(UI가 CSV를 제한하면 MD 7개를 먼저 올리고 `05_CLAIM_REGISTER.csv`는 첫 세션에 첨부한다.)*
3. `prompts/01_CLAUDE_PROJECT_INSTRUCTIONS.md`의 구분선 사이 본문을 **Project Instructions**에 붙여넣는다.
4. `prompts/02_FIRST_SESSION_PROMPT.md` 본문에 연구실 실물 정보(**L01–L05**)를 채워 첫 메시지로 보낸다.
5. 미확인 사항은 `OPEN_QUESTIONS`로 관리하며, 실제 시험 및 고비용 계산은 Phase 0 장비·안전 승인 이후 연구자 승인을 받아 착수한다.
