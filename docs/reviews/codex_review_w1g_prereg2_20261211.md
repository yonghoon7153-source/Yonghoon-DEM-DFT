# [CODEX 독립 리뷰] W1G-PREREG2-1211 — 구현 착수 HOLD

v2.1에서 기존 7건 중 **6건 CLOSED, W1G-02 1건 부분 OPEN(P1)**이다. 시험 우선 Wave 1G 도구와 비식별 실행 블록의 구현 착수는 보류한다. 12c 배열 하한과 32/48 GiB 기준은 확인했다. 유한 주소 공간 한도가 있는 프로세스에서 할당 전 거부식이 부족한 메모리를 통과시키는 경우가 남았다.

## C1. 원점·롤·2시드 처분 — W1G-01 CLOSED

§3-1 144–151행의 처분 8개와 157–162행의 Stage 2 기대값 6행을 확인했다. 양쪽이 수렴하고 원점이 함께 비관통이면 `abs_diff=null`, `MATCH_NON_PERCOLATING`이다. 롤도 양쪽 수렴·비관통이고 체적분율 차가 허용 범위이면 `rel_tau2_raw=null`, `SCIENTIFIC_HOLD_NON_PERCOLATING`이다. 원점 또는 롤의 관통 불일치, 가압 FV 미수렴·누락은 `TECH_ERROR`가 우선한다. 직전 15/16 관통 사례는 과학적 HOLD이며, 시드 오차 2%와 정확히 10%를 함께 넣으면 Stage 2 자격이 없다. 두 시드 수송과 역학이 모두 GO인 경우에만 별도 승인 자격이 생긴다. [원자료 대조·독립 산술, `c1.json`]

## C2. 12c 메모리와 할당 전 거부 — W1G-02 부분 OPEN(P1)

| 12c 후처리 | Co-Area 동시 배열 | 점군·호출자 포함 하한 | 등록된 필수 가용량 |
|---|---:|---:|---:|
| 압밀·16오프셋·C1R·입계 | 11.218 GB | 13.641 GB · 12.704 GiB | 32 GiB |
| 계층 2 초기+말기 | 19.092 GB | 24.044 GB · 22.393 GiB | 48 GiB |

§2-2 115–127행의 단위와 수치, 행렬 비구성 Jacobi-CG, 최대 RSS 실측 전이라는 한정을 확인했다. 24 GB를 보편 기준으로 쓰던 선행 지적은 해소됐다. [원자료 대조·독립 산술, `c2.json`]

**남은 반례는 127행의 `RLIMIT_AS`다.** 호스트 가용 80 GiB, cgroup 잔여 64 GiB, Slurm 할당 64 GiB, 프로세스 주소 공간 소프트 한도 50 GiB로 두고 기존의 무관한 매핑 36 GiB가 계속 살아 있다고 하자. 등록식의 최솟값은 50 GiB이므로 계층 2의 48 GiB 문턱을 통과한다. 새로 매핑할 수 있는 주소 공간은 14 GiB뿐이다. Co-Area 배열만으로도 17.781 GiB가 필요하다. 이 입력에서는 등록된 사전 중단이 보장되지 않는다. [산술 직접 재현·실행 결과는 정적 추론]

**최소 종결 조건.** 유한 `RLIMIT_AS`에 대해 `max(0, soft_limit_bytes − current_process_virtual_bytes)`를 다른 가용량과 비교한다고 명시한다. 위 반례를 계층 2 인수시험에 넣고 배열 할당 전 `rc=2 / REFUSED_INSUFFICIENT_RAM`을 기대값으로 고정하면 된다. 이번 판단은 구현 전 문서 계약에 대한 것이다.

## C3. 기존 비차단 지적 — 5/5 CLOSED

| 항목 | 판정 | 독립 대조 |
|---|---|---|
| W1G-03 · G0 결속 | CLOSED | 집계의 `arm`과 핀한 영수증의 `name`을 결합해 나머지 4개 신원 필드를 검사하면 10c s101 행은 1개이고 τ²는 5.588107571809236이다. 기존 C1R 소유 팔은 8c s101이다. 실물 G0 재해싱·별도 C1R/바닥 영수증·8c 대입 거부가 규정됐다. |
| W1G-04 · C1R 정밀도 | CLOSED | 원정밀도 float64 주 비교와 4/5자리 표시용 기록이 분리됐다. 표시값이 같아도 원정밀도 허용폭을 벗어나는 예를 확인했다. |
| W1G-05 · CPU 분해 | CLOSED | 동일 물리 창·16위상·원 입자 체적의 조건부 증분, 반대 교차점 T(10,12), 비관통 시 차이 null을 명시했다. |
| W1G-06 · VRAM | CLOSED | 필드 하한 8,990,754,488 B는 8.991 GB, 8.373 GiB, 24 GiB의 34.89%다. 배정 장치 직접 조회 및 10c/12c의 10/16 GiB 가용량 기준이 명시됐다. |
| W1G-07 · 가압·제하 범위 | CLOSED | 가압 루프 상한 600,000, 가압 FV 상한 5,000 및 제하 미수렴의 별도 보고가 명시됐다. 선행 제하 영수증 4,285/4,443회와 멤버명·로그·체크섬 파일명 위생 범위도 확인했다. |

[원자료 대조·독립 산술, `c3.json`] 외부 G0 NPZ의 새 해시와 G0 전용 C1R/바닥 영수증은 향후 구현 시 검사할 대상이다.

## C4. 인계 무결성·격리·비회귀

- 입력 `AGY_HANDOFF-1209_practice_22.zip` 5,623,226 B, SHA-256 `1e4ea98a840f8aa91cc708ce4f307fdbf6278f5c3fb99f29124a5814fc48dd91`. 멤버 821개, 자기 제외 체크섬 820/820, 누적 패치와 stable patch-id 116/116, 파일 사본 702/702, 기존 리뷰 patch-id 25/25. [직접 재현]
- 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`. 격리 재적층 끝 `80295d4965abf0c3d1f7675ed0b7cb90c60d6241`, 실무 끝 `c212b192a4b84bedc91e0c771b91759911e437fb`. 두 끝의 Git 트리는 `59e104cc1384621ec775665db027471e3dd8bd5a`로 같고 116개 중간 트리도 모두 일치했다. 정정 커밋의 수정 경로는 사전등록문 1개다. [직접 재현]
- 이전 핀 대비 기존 파일 중 변경은 등록문 1개였다. 잠긴 생산자 3개와 동결 1F 평가기 SHA-256, 봉인 1E/1F·코팅 자산과 공유 기록 3종의 무변경을 확인했다. v2.1 문서에서 CR·BOM·기지 별칭·개인 경로·주소·범위 승격 검출은 각 0건이다. [직접 재현, `c4.json`, `history.json`, `intake.json`]

## C5. 최종 처분과 범위

**HOLD.** P0 0건, 미종결 P1 1건(W1G-02), 잔여 P2/P3 0건. 다음 좁은 재확인 대상은 유한 주소 공간의 잔여량 식과 위 단일 거부 기대값이다.

실무는 AGY 실무 창, 반박은 Codex 독립 리뷰 창의 격리 로컬 클론에서 수행했다. `DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, `z_alignment_tested=false`, `contact_area_role=diagnostic_only`, `contact_area_gated=false` 범위다. 금지된 세 결과의 내용 열람, 실무 리포 수정, 원격 접속, GPU 실행, push는 0건이다. 현장 자원·실제 최대 RSS·실행시간·외부 NPZ 실물 재구성은 [미확인]이다.

### 재현

비어 있는 저장소 밖 작업 폴더에 동봉한 증거 스크립트를 두고 아래와 같이 실행한다. `intake.py`가 로컬 격리 클론에 `git am --3way`를 수행한다. `history.py`에는 직전 실무 번들, 이번 번들, 직전 독립 리뷰 ZIP 순으로 제공한다.

```text
python intake.py <practice_22.zip> <read-only-local-repository>
python history.py <practice_21.zip> <practice_22.zip> <previous_review.zip>
python c1.py iso
python c2.py iso
python c3.py iso
python c4.py iso
```
