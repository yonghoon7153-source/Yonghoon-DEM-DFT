# 반박 리뷰 요청 (Codex · agy 두 창) — 코팅 Stage 3B-0 r3 등록 초안 v0.1 + C-0 진단 원자료 (COAT3B0R3-PREREG-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 claude/stoic-knuth-NObVQ-backup).
- **요청 ID** = COAT3B0R3-PREREG-1216 · **지난 회차** = COAT3B0R2-HOLD-1214 (요청서 `docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md` · 판정 `docs/reviews/codex_review_coat3b0r2_hold_20261214.md` · `docs/reviews/agy_review_coating3b0r2_hold_20261214.md` · 대조표 `docs/reviews/rebuttal_compare_coat3b0r2_20261214.md`).
- **대상 (이번 판정)**:
  1. 등록 초안 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (v0.1 · 결과 0 건 · 1저자 비준 전).
  2. C-0 진단 원자료 `docs/data/coating_stage3b0_c0_diag_20261215/` (README · `return_412184/` = 팔 영수증 8 · 요약 · 사전 측정 · 환경 · `SHA256SUMS.txt`).
- **읽기만 (배경 · 바꾸지 않음)**: 처분 계획 `docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md` · C-0 도구 README `docs/reviews/coating_stage3b0_c0_diag_20261215/README.md` (실행기 · 블록 · s303 기하 기록 같은 폴더) · r2 등록 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2) · r2 회수 `docs/data/coating_stage3b0_r2_20261214/` · 3A-0 등록 `docs/reviews/coating_stage3a0_prereg_draft_20261206.md` (L261) · Stage 2B 결과 `docs/reviews/coating_mpm_cluster_stage2b_20261203/results.md` · 코드 `scripts/coating_mpm_stage3a.py` · `scripts/coating_mpm_stage3b.py` · `scripts/coating_mpm_impact_pilot.py` · `scripts/coating_mpm_stage3b_r2.py` · `scripts/coating_mpm_stage3b0_c0_diag.py`.
- **지금 상황**: 1저자 12-15 처분 계획 §9 Q1–Q7 *"다 권고대로"* → C-0 진단 (잡 412184 · 개발 자료 · 리뷰 없이 돈 블록) 회수 · 리포 평가기 재확인 → 진단 전 규칙 출력 `C2_CONDITION_MET` (P_bar_W 36 → 48c 상대 차 0.017657 ≤ 0.05) → 1저자 12-16 *"r3 등록도 권고대로 진행해"* → 이 초안.  **r3 코드 0 줄 · r3 런 0 건.**  이 반박 (두 창 P1 0) 과 1저자 비준 뒤에 도구 · 시험 (계획 §10 단계 3) 으로 간다.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립 · 지난 회차 판정은 배경으로 읽어도 된다).  agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` (안) · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 초안의 판정 규칙 (L-A · NEG · C-2 · TECH · 판정 이름) 이 결과 전에 완결됐는가 — 결과를 본 사람이 고를 여지가 남았는가 | r2 판정 (`3B0_R2_HOLD` 그대로 · 다시 채점 없음) |
| 초안이 내세우는 보장마다 깨지는 작은 반례가 있는가 (아래 Q 마다) | 3B-1 r3 등록 (3B-0 r3 판정 뒤) |
| (a)–(f) 권고가 C-0 전에 쓴 계획 문면 · 결과와 무관한 원칙에서 나왔는가, 이미 본 s202 결과를 따라 골랐는가 | r3 도구 코드 · 시험 (아직 없다) |
| 숫자 (걸음 · dt · 비용 두 어림 · s202 칸 대입 값 · L-A 여유 배수 · 규칙 출력) 가 원자료로 다시 나오는가 · 표지 ([관찰] · [추정] · [진단] · [미확인]) 가 제자리인가 | C-0 진단의 판정 (개발 자료 · `verdict: null`) |
| C-0 원자료가 README 가 말한 대로인가 (해시 · 재계산 · D0 비트 재생 · 한 ULP 산술) | 서버 실행 · 발사 · 1저자 비준 |

## 1. 보아 줄 것 (질문 · 보장마다 작은 반례를 부탁한다)

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | **L-A** — 보장: "한계보다 큰 주입은 (a) 합계 ≤ 1e-12 · e_ref 또는 (b) 날 투영 걸음마다 ≤ 1e-12 · max(\|W_b^(k)\|, E_scale) 로 FAIL · δ = 0 은 PASS".  한계를 넘는 주입이 통과하는 꼴이 있는가 (다른 장부 항이 같이 움직여 잔차가 작게 남는 꼴 · 단계 경계 걸음 · 마지막 걸음 · 날 아닌 부분 투영).  (b) 가 (a) 에 더하는 것이 초안 §6-1 의 [추론] 대로인가.  r2 를 다시 채점하지 않는다는 선이 문서에서 지켜지는가 (초안 §5 (e) 의 r2 산술). | 초안 §2 #1 · §5 (e) · §6-1 · 계획 §3-4 · §3-5 |
| **Q2** | **교차 검사 · 재생 대조** — 보장: "감싸개가 계산을 건드리면 TECH".  반례: 감싸개가 격자 속도를 한 ULP 바꾸고 KE 를 같은 식으로 다시 재면 교차 검사 (감싼 합 == 코어 합) 는 통과한다 — 재생 대조 (R7 ↔ r2 `S3B0R2_C36_MU50_DT36H_S202` · R8 ↔ C-0 D7 · 같은 환경일 때만 TECH) 가 이것을 잡는가.  환경이 다르면 무엇이 남는가.  비교 칸 목록을 도구 단계로 미룬 것이 빈틈인가. | 초안 §6-4 · §6-7 |
| **Q3** | **(f) GC-1 의 R 하한** — 보장: "R_min 1.677 = 24 · 36 · 48c 간격에서 겉보기 차수 0.5 (3A-0 L261 의 정의 그대로)".  3A-0 의 R(p) 식이 이 사다리 (격자 400 · 600 · 800 · h ∝ 1/c) 에 맞는가.  0.843 그대로일 때 통과하는 비수렴 꼴 (초안의 x = 0.50 · 0.49 · 0.48 말고) · 1.677 이 정직한 수렴을 거부하는 꼴이 있는가.  1.6775 를 1.677 로 끊는 방향이 맞는가. | 초안 §5 (f) · §6-3 |
| **Q4** | **(b) 시간쌍** — 보장: "시간쌍 관문 = 그 양의 사다리 칸마다 (P_bar_W 24 · 36c · P_dwell 18 · 24 · 36c) · 48c 는 36c 쌍으로 대신".  18c P_bar_W 의 시간 오차가 24 → 36 → 48c 사다리 판정을 바꾸는 길이 있는가 (있으면 (b-ii) 는 틀렸다).  48c 를 36c 쌍으로 대신하는 가정이 깨지는 꼴 (s202 P_dwell 시간쌍 2.17 → 1.68 → 2.92 % 처럼 단조가 아닐 때). | 초안 §5 (b) · §6-3 |
| **Q5** | **(a) · (c) · (d) · (e)** — 계획 문면 · r2 지위로 정한 넷이 결과 전 규칙으로 정직한가.  '보고만' 칸이 판정에 새어 드는 길이 있는가.  (d) 의 '결과 뒤 시드 바꾸기 금지' 에 빈틈이 있는가. | 초안 §5 · §6-6 |
| **Q6** | **결과를 본 뒤 고를 여지** — TECH 뒤 다시 돌리기 · 발사 전 사전 측정 실패 · R9 `TIME_LIMIT` · TECH ↔ FAIL 분류 · 비교 칸 목록 · 판정 이름 우선순위 가운데, 결과를 본 사람이 판정을 바꿀 수 있는 길이 있는가 (작은 합성 시나리오로). | 초안 §6-4 · §6-5 · §7 |
| **Q7** | **이미 본 칸 / 결과 전 칸** (§6-7) 이 맞는가.  s303 은 Stage 2B 에서 다른 경로로 쓰였다 (초안 §11-10).  그 밖에 리포 안에 s303 의 3B 경로 값 (r2 날 경로 · y_b,end 0.4400) 이 있는지 찾아봐 달라. | 초안 머리 · §6-7 |
| **Q8** | **숫자** — 걸음 9/9 · dt 비트 (C-0 영수증 hex) · 비용 두 어림 (계획 §8 · C-0 걸음 속도) · R9 20.3 h · 48c 시간쌍 35–41 h · §5-0 표 · L-A 여유 배수 (5.4e4 – 1.1e5 · 1.4e5) 가 원자료로 다시 나오는가.  [추정] 표지가 제자리인가. | 초안 §4 · §5-0 · §5 (e) · §11 |
| **Q9** | **정직 기록 (§5-0)** — 권고 묶음은 s202 칸에서 모두 참이고 엄격한 대안 넷 ((b-iii) · (a3) · (c2) · ν 1/4 사다리) 은 하나씩 거짓이며, 초안이 더한 엄격한 둘 (24c P_bar_W 시간쌍 · R_min 1.677) 은 s202 에서 참이다.  이 패턴을 '원칙' 이 아니라 '결과 맞춤' 으로 볼 근거가 있는가.  있다면 어느 권고를 바꿔야 하는가 (대안 하나씩 · 그때 s303 판정의 뜻이 어떻게 바뀌는가). | 초안 §1 · §5-0 · §11-1 |
| **Q10** | **C-0 원자료** — README §2 의 재확인 (평가 칸 29 같음 · 교차 검사 10 × 8 팔 · D0 비트 재생 · 규칙 출력 `C2_CONDITION_MET`) 과 §3-6 의 '가장 큰 날 양수 건 = 그 걸음 K_before 의 한 ULP − W_b (4/4)' 산술이 맞는가.  README §5 의 한계 (squeue 표시 · Slurm 로그 없음 · BLAS 기록) 외에 빠진 것. | `docs/data/coating_stage3b0_c0_diag_20261215/README.md` |

## 2. 돌릴 명령 (읽기만 · 서버 없이 · 리포 루트에서)

```bash
# C-0 원자료 — 해시 · 재평가 (셋 다 출력만 · 파일을 쓰지 않는다)
cd docs/data/coating_stage3b0_c0_diag_20261215/return_412184 && sha256sum -c SHA256SUMS.txt && cd -
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --evaluate-only --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --verify-out --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --read-dry-bench docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0d_dry_bench.json

# 동결 코드 지문 · 이 핀의 코드 변경 (0 이어야)
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py
git diff --stat <핀>^ <핀> -- scripts

# (f) R(p) 두 간격 — R(0.5) · p → 0 극한 · R(1)
python3 -I -c "import math; R=lambda c,p:(c[0]**-p-c[1]**-p)/(c[1]**-p-c[2]**-p); [print(c, 'R(0.5)=%.6f'%R(c,0.5), 'R(p->0)=%.6f'%(math.log(c[1]/c[0])/math.log(c[2]/c[1])), 'R(1)=%.6f'%R(c,1)) for c in ((18,24,36),(24,36,48))]"

# 걸음 수 (네 단계 합 · r2 단계표 식) — 9 팔 + 48c ν 1/4
python3 -I -c "import math; VB=0.017616606585441105; T=[0.145/VB,1.0,0.08/VB,2.0]; d36=float.fromhex('0x1.3a109b750f4b7p-12'); [print(c,nu,sum(math.ceil(t/(d36*36/c*nu)) for t in T)) for c,nu in ((18,.5),(24,.5),(36,.5),(18,.25),(24,.25),(36,.25),(48,.5),(48,.25))]"

# 초안 §5-0 — s202 칸에 r3 규칙 대입 (진단 · 판정 아님)
python3 -I - <<'EOF'
import json
d=json.load(open('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0_diag_summary.json'))
t={}
for r in d['table_s202']:
    t.setdefault((r['cells'],r['nu_exact']),r)
def gc1(x,rmin):
    d1,d2=x[1]-x[0],x[2]-x[1]; a=abs(x[2]); R=abs(d1)/abs(d2)
    ok=abs(d2)<=0.05*a and ((abs(d1)<=0.02*a and abs(d2)<=0.02*a) or (d1*d2>0 and R>=rmin and abs(d1)<=0.15*a))
    return '%.2f%% %.2f%% R=%.2f %s'%(100*abs(d1)/a,100*abs(d2)/a,R,ok)
for q in ('P_bar_W','P_dwell','P_bar_W_half','P_bar_W_double'):
    print('24-36-48', q, gc1([t[(c,'1/2')][q] for c in (24,36,48)],1.677))
for q in ('P_bar_W','P_dwell'):
    print('18-24-36', q, gc1([t[(c,'1/2')][q] for c in (18,24,36)],0.843))
    for c in (18,24,36):
        a,b=t[(c,'1/2')][q],t[(c,'1/4')][q]
        print('  pair',c,q,'%.2f%%'%(100*abs(b-a)/abs(b)))
EOF
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  요청자 결과 (요청자 보고): `SHA256SUMS.txt` 11/11 OK · `--evaluate-only` = 요약과 평가 칸 29 개 같음 · `--verify-out` = `pass: true` · `--read-dry-bench` = `OK_D4_IN` · 걸음 = 52,660 · 70,213 · 105,319 · 105,319 · 140,425 · 210,635 · 140,425 · 280,848 · R(0.5) = 0.843039 · 1.677519.
- C-0 서버 판 = Python 3.10.20 · NumPy 1.26.4 (r2 와 같음) — 평가 · 산술은 저장된 값만 쓰므로 판 차이로 갈리지 않을 것으로 본다 [추론].  갈리는 곳이 있으면 짚어 달라.

## 3. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (읽기 · 산술 · 작은 합성 반례만).  r3 도구는 아직 없다 — 만들지 않는다.
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  동결 자산 (잠긴 3A · 3B · pilot · r2 모듈 · r2 실행기 · C-0 드라이버 · 실행기 · r2 · C-0 회수 원자료) 0 바이트 무변경.
- **열지 말 것** (제한 자료 · 지난 요청서 W1H-FIX-RECHECK-1215 와 같음): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
  - 덧붙임 (이 요청): 수영 3D Wave 1H 14c 결과 (GPU 팔 · 결과 전 열람 경계).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 4. 돌려받을 것

- 판정문 하나: 맨 위 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · Q1–Q10 답 · 고칠 문장 제안 · 돌린 명령.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- relay 꼴 Claude 인계 ZIP (판정문 · 증거 · 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지).
