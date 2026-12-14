# GC 오프라인 재현

기준 18b9808a2, 요청문 d6753bc96. 실행은 이미 필요한 라이브러리가 있는 Linux 환경에서 합니다. 패키지 버전은 requirements.txt에 기록했습니다. 의존성 설치 파일은 포함하지 않습니다. 외부 서비스 조회나 생산 계산이 없습니다.

```bash
python -B verify.py
python -B replay.py --quick
python -B verify.py rerun
python -B replay.py --mutations-only
python -B verify.py rerun
```

- verify는 SHA256SUMS 및 주요 관측 결과를 검사합니다. 성공은 결함의 재현을 포함합니다.
- replay는 임시 사본을 생성하고 rerun에 JSON을 기록합니다. --quick은 도구 6종과 대조군·새 반례, --mutations-only는 FZ 신규 변이 15건을 실행합니다. 인자 없이 실행하면 둘 다 실행합니다. 원본 트리로 대조할 경우 첫 인자로 해당 커밋의 별도 스냅샷 경로를 줄 수 있습니다.
- offline은 검증에 필요한 파일만 포함합니다. 도구와 카드, 빈 manifest 및 요청문은 원문입니다. decisions.json은 관련 결정 두 건만 남긴 재현용 발췌입니다. pins.json은 원본 Git blob ID와 발췌본 ID를 구분합니다. reference는 발췌본으로 재실행한 자료와 원본 결정 기록으로 실행한 mutations.json입니다. gc_cells, gc_periodic, gc_hops, gc_formula의 관측은 두 환경에서 일치했습니다.
- checks.json의 37개 중 5개는 과거의 기대값에서 멈추는 원문 대조입니다. fn_manifest는 예전 객체 동일성, fq_seal_extra는 거부 뒤 기존 유효 파일까지 무효일 것을 기대했습니다. fn_manifest_deepcopy 및 fq_seal_caught는 이를 분리합니다. ft_bridge, fw_physical, fz_cli는 forward를 DFT로 둡니다. gc_uma.py가 11개 forward를 UMA에 맞추고 E4 undoped는 DFT에 유지한 대조군을 추가합니다. 원문과 보정본은 서로 다른 이름입니다.
- gc_cells.json은 셀 명시·누락 및 비정방 대조, gc_periodic.json은 주기 이미지 대조, gc_hops.json은 직접 호출과 JSON 토큰 대조, gc_formula.json은 모의 봉인과 저장 실패 대조입니다. FZ 회귀와 구분하세요. 모의 MP·PP와 합성 입력에만 해당합니다.
