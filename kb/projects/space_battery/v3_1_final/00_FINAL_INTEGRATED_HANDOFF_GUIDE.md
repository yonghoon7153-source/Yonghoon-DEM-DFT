# Space Data Center & ASSB Research — v3.1 FINAL 통합 최종 인계 가이드

**릴리스 버전:** **v3.1 FINAL** · **일자:** 2026-11-29 (KST)  
**상태:** 연구자 방향 승인(D01–D10) 완료 · ChatGPT 교차 검수 수정 전량 반영 · **8대 최종 Release Gate 100% 통과**

---

## 1. 최종 배포 ZIP 2종 안내

| ZIP 파일 | 목적 | 사용 방법 |
|---|---|---|
| **`Space_DC_ASSB_Claude_Project_v3.1_FINAL.zip`** | **★ Claude Project 이식 전용** (초경량, 13개 핵심 파일) | 압축 해제 후 `knowledge/` **8개 파일**만 Project Knowledge에 업로드하고, `prompts/` 2개는 각각 Instructions·첫 메시지에 복사-붙여넣기 |
| **`Space_DC_ASSB_FULL_ARCHIVE_v3.1_FINAL.zip`** | **★ 연구실 영구 보관 · 완전 재현성 아카이브** | v1.0 원본 827줄 기획서 + v3.0 전체 ZIP(PDF 16+HTML 2·Excel 16시트·보고서 12편·CSV/BibTeX) + ChatGPT v3.1-RC1 + AGY 독립 검수 + v3.1 FINAL + 모든 재현 스크립트/원시 감사 로그 + 전체 SHA-256 해시 보존 |

---

## 2. v3.1 FINAL에 최종 반영된 모든 승인 및 교정 사항

1. **연구자 승인 D01–D10 공식 반영:** `knowledge/06_DECISION_LOG.md`(RC1↔AGY 번호 대응표 포함) 및 `knowledge/07_USER_APPROVAL.md` 기록. *(향후 과학적 근거에 따라 변경 이력을 남기고 수정 가능)*
2. **`Miyazawa et al., Aerospace 2025` MDPI HTML 원문 확인 반영:** Table 1(+20~120°C 충전 / −40~120°C 방전, $\text{Li}_6\text{PS}_5\text{X}$/NCM/흑연), Fig. 7(−100°C 800 h 미검출), Fig. 6(120°C 진공 500회 ≥82.6%), Fig. 8(120/−40°C 12회 ≥70%), Fig. 9(2/8 Mrad 각 99.6%), Sec 4.2(ISS ~19~23°C) 반영; 서론의 이전 유사 연구 −50°C와 본 실증 셀 분리; 미공개 적층압 `NR` 유지; HTML 확인과 로컬 PDF 보관 여부 분리 관리.
3. **시스템 열관리 모델 재검산 반영:** 50 kW 폐열·$\varepsilon=0.90$ 기준 **기본 복사 모델(`132.7 → 79.5 m²`, 감소 `53.2 m²`, 40.1%)**과 **LEO 외부 입사열 120 W/m² 모델(`194.6 → 98.3 m²`, 감소 `96.3 m²`, 49.5%)**을 병기하고 차이 원인을 명시. 가압 장치 질량은 스택압(MPa)만으로 단정하지 않고 실제 구조 설계 질량과 방열판 면밀도의 파라메트릭 함수로 기술. `66 h`/`264 h` 보온·재가열 교차점은 이상적 감열 단순 모델로 분류하고 냉각 시간·열손실·히터 효율·재가동 전력 분리.
4. **기타 정밀 교정 완료:** v3.0 Scorecard 항목 합계 **`68.0`** 교정(구 72.0 수정), BMS/HBM 1,000배 과장 표현 삭제, `Ag–C` **45°C 초기 활성화 후 5°C 250사이클 87% 유지** 반영(배제 철회, 음극 후보 유지), v3.0 OpenAlex 파일(266/770행, Excel 208행, 구 문서 167) 생성·필터링 경로 명시 및 **탐색적 문헌 코퍼스**로 분류.

---

## 3. Claude Project 이식 4단계 (3분 완료)

1. `Space_DC_ASSB_Claude_Project_v3.1_FINAL.zip` 압축 해제.
2. Claude 새 Project 생성 → **`knowledge/` 폴더 8개 파일만** Project Knowledge에 업로드 *(기존 v3.0 파일·지시사항이 있다면 반드시 삭제)*.
3. **`prompts/01_CLAUDE_PROJECT_INSTRUCTIONS.md`** 구분선 사이 본문을 Project Instructions에 붙여넣기.
4. **`prompts/02_FIRST_SESSION_PROMPT.md`** 본문에 연구실 실물 정보(`L01–L05`: 기준 셀, 지그/채널, TC3-ME-065 매뉴얼, 외부 −80°C 설비, 확보 가능 유료 PDF)를 채워 첫 메시지로 전송.

---

## 4. 8대 Release Gate 최종 검증 상태
- [x] 두 FINAL ZIP CRC 오류 0건
- [x] SHA-256 매니페스트(`MANIFEST.sha256` & `HASHES_ALL_VERSIONS.sha256`) 100% 일치
- [x] 중복 및 누락 파일 0건
- [x] 상대경로 및 내부 링크 깨짐 0건
- [x] `05_CLAIM_REGISTER.csv`(30건)와 본문(`01_EVIDENCE_AUDIT.md`, `02_MISSION_SYSTEM_MODEL.md`) 100% 일치
- [x] 문서 버전(`v3.1 FINAL`) 전 파일 일관성 확인
- [x] 재현용 검증 스크립트(`verify_v3_1_final_release.py`) 실행 통과
- [x] 연구자 D01–D10 승인 사항 및 교차 검수 교정 전량 반영 확인
