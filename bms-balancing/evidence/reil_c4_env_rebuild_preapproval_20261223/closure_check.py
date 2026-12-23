"""주 세션 — Codex 의 문안 조건 (CH-IF1 · CH-IF2) 과 비차단 (CH-N1 · CH-N2) 이 정정 기록의 어느 줄에서 닫히는지 줄 번호와 글귀로 대조한다 (읽기만)."""
import hashlib, sys
from pathlib import Path
R = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing"); P = R / "docs/REIL_C4_ENV_REBUILD_REQUEST_v5_CORRECTION_20261223.md"
b = P.read_bytes(); L = b.decode("utf-8").split("\n"); X = (R / "reviews/review_reil_c4_env_rebuild_v5_20261222/codex/originals/REVIEW.md").read_text(encoding="utf-8")
ROWS = [
 ("IF1 시점", "S10 시작에는 HEAD를 읽어 묶은 값과 비교한다", [(34, "S0 는 작업트리 · 가지 · HEAD 를 precheck 가 적은 값과 대조"), (34, "S10 의 시작은 HEAD 만"), (34, "게시 직전은 셋을 모두 다시 읽어"), (35, "그 틈은 위 단독 사용으로 막습니다"), (35, "기본 index 를 맞추지 않고 rc 1 로 멈추고")]),
 ("IF1 파일", "작업트리 요청서의 단독 변경은 사람의 청결 확인 대상이다", [(53, "요청 커밋과 HEAD 의 문서"), (53, "HEAD 와 작업트리의 sha"), (53, "감시 경로가 바뀌지 않음"), (57, "요청서의 작업트리 사본 포함"), (75, "부르지 않고 묻는다")]),
 ("IF1 설정", "`smudge` 단독까지 자동 거부한다고 보지 않는다", [(54, "`filter.*.clean` · `filter.*.process` · `diff.*.textconv` 셋"), (54, "include 로 끌어온 것 포함"), (54, "`filter.*.smudge` 만 있으면 막지 않는다"), (56, "사람의 기준은 도구보다 넓다")]),
 ("IF1 확인", "문서만 바뀐 작업트리, 같은 SHA의 다른 가지, smudge 단독 대조 T123b의 담당과 결과", [(75, "요청서 v5 의 작업트리 사본만 바뀜"), (77, "같은 커밋의 다른 가지"), (78, "S0 가 거부"), (79, "게시 직전 대조가 막는다"), (80, "단독 사용이 막는다"), (81, "맞춤 생략"), (82, "차이가 남는다"), (83, "보지 못한다"), (85, "T123b")]),
 ("IF2 로그", "`ok=true` 단독으로 push하지 않는다", [(59, "온전할 수도 있다"), (59, "`ok` 참만으로 push 하지 않는다"), (91, "실행기의 마지막 로그 한 줄만 실패")]),
 ("IF2 요약", "기록된 rc는 요약 출력 전 값이다", [(58, "실제 종료 상태"), (60, "요약 줄을 내보내기 전의 값"), (60, "`manual_check` 도 null 일 수 있다"), (92, "**120**")]),
 ("IF2 겹침", "외곽 기록이 없거나 불완전할 수 있다", [(60, "없거나 덜 쓰였다"), (94, "바깥 기록 쓰기 + 요약 줄 실패")]),
 ("IF2 관측", "관측 미도달이면 키 부재, 관측 실패면 null, 성공이면 전체 목록", [(62, "목록 = 관측함 · null = 관측을 불렀으나 실패"), (62, "키 없음 = 관측까지 가지 않음"), (62, "따로다"), (96, "**null**"), (97, "**키 없음**")]),
 ("IF2 안내", "축약 안내보다 §E-3 6이 우선한다", [(58, "보다 이 6 이 앞선다"), (58, "`git diff --cached --no-renames -- <E2>`"), (58, "손으로도 `git reset` 하지 않는다")]),
 ("IF2 확인", "표로 구별하고 모두 정상 판정에서 제외하면 닫는다", [(87, "모두 정상이 아니다"), (91, "push 하지 않음"), (92, "push 하지 않음"), (94, "push 하지 않음"), (96, "push 하지 않음"), (97, "push 하지 않음"), (42, "하네스 프로세스의 종료 상태가 0 이 아니거나 그 값을 모르는 것")]),
 ("N1", "종료 HEAD 동일은 제출자 보고로 남긴다", [(63, "끝 HEAD 는 적히지 않았다"), (63, "주 세션의 보고다"), (64, "앞 12 자리"), (64, "`MANIFEST.json`")]),
 ("N2", "-B 없는 단계는 S1–S3와 S5–S6으로 적는다", [(65, "S1–S3 · S5 · S6 이다"), (66, "`config --bool commit.gpgsign` · `commit-tree` · `update-ref`")]),
]
bad = 0; print("정정 기록", len(b), "B", len(L) - 1, "줄", hashlib.sha256(b).hexdigest())
for k, q, hits in ROWS:
    n = [(i, s) for i, s in hits if s not in L[i - 1]]; ok = q in X and not n; bad += not ok
    print("OK " if ok else "BAD", k, "· Codex 글귀 있음", q in X, "· 줄", sorted({i for i, _ in hits}), n or "")
print("항목", len(ROWS), "· 대조한 글귀", sum(len(h) for *_, h in ROWS), "· 안 맞음", bad); sys.exit(bool(bad))
