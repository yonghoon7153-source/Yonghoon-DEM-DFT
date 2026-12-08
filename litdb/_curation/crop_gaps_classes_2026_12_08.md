# 12-08 lab 쪽 그림 30 장 — 크롭 실패 꼴 (12-08 다 열어 봄) 과 처분

쪽 그림: `litdb/_curation/crop_gaps_pages_2026_12_08/` (lab 실행 c1b6f705) · 고침: `tools/litdb/extract_figures.py` 9ba14895 (selftest 415 · 꼴마다 양성 + 음성 시험 · 변이 26 다 잡힘).

| 꼴 | 무엇 | 키 | 처분 |
|---|---|---|---|
| E | 벡터 그림 수가 적어 (< 6) 강한 문을 못 넘음 — 맞는 크롭이 버려짐 | kim fS8 · fS21 · kurniawan f5 · petmad fS3 · peng fS9 · shenouda f1 · zaby fS6 | ✅ 약한 그래픽 문 (`_gfx_ok`: 글 밖 잉크 · 구조 수) + 문서 다수결 방향 |
| E′ | 아주 작은 점 구름 (점이 그림 수에 안 셈) | klar2016 f17 | ✅ 구조 ≥ 40 + 잉크 바닥 가지 · 약한 영역 조이기 |
| E″ | 성긴 선 그림이 백지율 0.985 에 걸림 | mesarovicfleck f6 | ✅ 약한 크롭 · 그래픽이 걸친 그림은 백지 문턱 0.995 |
| A1 | 그림 안 글 (이미지 위 · 그린 틀 안) 을 본문으로 보고 경계로 씀 | kim fS12 · fS13 · schreiner f1 | ✅ `_figure_text` ③ 바탕 그래픽 담김 (띠 맨 바깥 줄 · 러닝헤드는 제외) |
| A2 | 그림과 캡션 사이 소제목 · 범례 줄 | aqib fS8 · kurniawan f3 · nguyen f5 · deklerk fS4 · fS5 | ✅ ④ 캡션 옆 짧은 줄 (위 · 아래 둘 다) |
| A3 | 스캔 쪽 OCR 눈금 글을 본문으로 봄 | patil f1 · f4 · storakers f5 · f7 | ✅ ⑤ 스캔 쪽 (쪽만 한 이미지 + 글 적음) |
| B | 두 단 쪽에서 캡션이 옆 단 · 꼬리글까지 합쳐짐 | peng f1 · adeli f1 | ✅ `merge_caption` 옆 단 막이 (COL_GUTTER) |
| F | 본문 '(cf.' 다음 줄 머리 'Figure S5:' 를 캡션으로 나눔 | clausnitzer fS5 | ✅ `_mid_ref_lead` ('cf.' · 'see' · 'e.g.' 뒤면 안 나눔) |
| C1 | 그림은 앞 쪽 · 캡션은 다음 쪽 맨 위 | mun f6 · liyaru fS9 (+ hong2026 f6) | ⏸ 남김 (쪽을 넘는 짝 · 손 크롭) |
| C2 | 그림은 다른 단 · 캡션은 다음 단 맨 위 | whitten f5 | ⏸ 남김 |
| D | 스캔 쪽에서 캡션 둘이 한 영역을 나눠 씀 | patil f2 | ⏸ 남김 |
| G | 스캔 캡션을 못 알아봄 (OCR) | storakers f1 | ⏸ 남김 |
| H | 캡션 거절 (알려진 것) | chen2011 f5 | ⏸ 손 크롭 |

다음: lab 블록 2 (내용으로 원본 찾기 · 링크 바꿈 → 다시 진단 · 쪽 그림 → 라이브러리 전체 `--refresh` 미리보기로 회귀 확인).
