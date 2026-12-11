# [CODEX 독립 리뷰] W1G-PREREG3-1211 — 시험 우선 구현 착수 GO

유일하게 남았던 P1 **W1G-02를 종결한다. 기존 7건 모두 CLOSED**이며 잔여 P1/P2/P3는 0건이다. 승인 범위는 `scripts/suyoung_3d_wave1g.py`와 비식별 실행 블록을 시험부터 작성하는 단계다. GPU 발사는 별도 승인 대상이다.

## C1. 유한 메모리 한도와 직전 반례

v2.2 §2-2 127–133행은 배열을 할당하기 전에 호스트 가용량, cgroup 잔여량, 유한 Slurm 잔여량, 유한 주소 공간 잔여량의 최솟값을 취한다. Slurm 항은 `max(0, slurm_limit_bytes − VmRSS_bytes)`, 주소 공간 항은 `max(0, RLIMIT_AS_soft_bytes − VmSize_bytes)`다. 유한 주소 공간 한도에서 `VmSize`를 읽지 못하면 `rc=2`로 거부한다고 명시했다. [원자료 대조]

| 독립 대조 | 결과 | 등록된 기대값 |
|---|---:|---|
| 직전 반례. 호스트 80 GiB, cgroup 잔여 64 GiB, Slurm 할당 64 GiB, 주소 공간 한도 50 GiB, VmSize 36 GiB | 50 − 36 = **14 GiB** (15,032,385,536 B) | 계층 2 문턱 48 GiB에 미달. **배열 할당 전 `rc=2 / REFUSED_INSUFFICIENT_RAM`** |
| Slurm 잔여량이 최솟값인 경우 | 44 GiB | 거부 |
| 계층 2 문턱의 양쪽 경계 | 48 GiB, 48 GiB − 1 B | 정확히 48 GiB는 메모리 조건 충족, 1 B 미달은 거부 |

직전 반례의 `VmRSS`는 특정할 필요가 없다. `0 ≤ VmRSS ≤ VmSize = 36 GiB`이면 Slurm 잔여량은 적어도 28 GiB여서 최솟값은 14 GiB다. 직전 버전에서는 같은 입력을 50 GiB로 세어 허용할 수 있었다. v2.2 133행이 이 사례를 필수 인수시험으로 지정했다. [독립 산술 직접 재현, `c1.py`, `c1.json`] 종료 코드는 구현 전 계약의 기대값이다.

## C2. 비회귀·위생·격리

| 확인 항목 | 독립 확인 결과 |
|---|---|
| 정정 범위 | v2.1 이후 기존 파일 중 내용이 달라진 것은 사전등록문 1개다. 직전 독립 리뷰와 이번 요청·인계에 관한 파일 16개가 추가됐다. |
| 기존 6건 | W1G-01 및 W1G-03..07의 처분 조항이 바이트 단위로 보존됐다. 닫힌 6건의 수치 시험을 다시 실행하지 않았다. |
| 보호 자산 | 잠긴 생산자 3개, 동결 1F 평가기, 봉인 1E/1F·코팅 자산과 공유 기록 3종의 변경 0건. v2.2 문서 CR·BOM·기지 별칭·개인 경로·주소·범위 승격 검출 0건. |
| 인계 ZIP | 5,686,976 B, 멤버 840개, SHA-256 `638b8f304d788c72840b0d3791d7c71cd412f6f51c8f4c7fe8f59a72bc9e608d`. 자기 제외 체크섬 839/839, 적층 패치와 stable patch-id 119/119, `files/` 사본 718/718, 기존 독립 리뷰 patch-id 26/26 일치. |

[직접 재현, `scope.json`, `history.json`, `intake.json`] 격리 클론의 바탕은 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`, 재적층 끝은 `d716101c1a35f1093e1bca5960926db215f6741b`, 실무 끝은 `b206032fee3116869d65db2cb13e7baf65f3a449`이다. 119개 중간 트리와 최종 트리 `2c75ce4ffdc48fa1e0a2ca97e4406fa1e4bae53e`의 일치를 확인했다.

## C3. 최종 처분

**GO — Wave 1G 도구 및 비식별 실행 블록의 시험 우선 구현 착수.** 실무는 AGY 실무 창, 반박은 Codex 독립 리뷰 창에서 수행했다. `DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, `z_alignment_tested=false`, `contact_area_role=diagnostic_only`, `contact_area_gated=false`를 유지한다. 실제 최대 RSS, 현장 자원, 미구현 도구의 실제 거부 동작은 [미확인]이다. 원격 접속·신규 GPU 실행·실무 리포 수정·push는 0건이며, 지정한 금지 결과 자료의 내용은 열람하지 않았다.

### 재현 명령

저장소 밖 빈 폴더에 증거 스크립트를 둔다. 첫 명령은 지정한 로컬 원본을 읽어 격리 사본에 `git am --3way`를 적용한다.

```text
python intake.py <practice_23.zip> <local_source_repo>
python history.py <practice_22.zip> <practice_23.zip> <previous_review.zip>
python c1.py iso
python scope.py iso
```
