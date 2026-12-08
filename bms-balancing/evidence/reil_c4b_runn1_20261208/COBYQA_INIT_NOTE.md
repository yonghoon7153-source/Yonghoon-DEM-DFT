# COBYQA 초기화 — 줄 지도 · 요지 (원장 §174 · §175 · 검토 근거)

- 출처: 봉인 venv `SP/reil_env18/venv` 의 SciPy 1.17.1 (`scipy-1.17.1.dist-info/METADATA` Version 1.17.1) 에 들어 있는 COBYQA. 저장소에는 없다.
  원문을 옮겨 적지 않고 줄 번호 · 요지만 적는다 (SciPy 는 BSD 3-Clause · 원문은 SciPy 1.17.1 배포본).
- 파일 식별:

| 파일 (`site-packages/` 기준) | sha256 | 본 줄 |
|---|---|---|
| `scipy/_lib/cobyqa/models.py` | `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520` | :13 `class Interpolation` · :22 `__init__` · :33–68 반경 자르기 · 시작점 옮김 · :70–90 첫 보간점 |
| `scipy/_lib/cobyqa/problem.py` | `4a23e09a2153c625b9c89fc555fdfb67d1901a8e86c7f7c9dd15ccce1b2b9f8d` | :728–760 `scale` |
| `scipy/_lib/cobyqa/settings.py` | `a207e24a1c6e3c7b0c7d6d7a3864b007dfa620f462b9665219704e08ed870efc` | :79 `NPT` 기본 = `2 * n + 1` |

## 요지 (우리 말 · 의사 코드)

1. `scale` 이 참이고 상자가 유한 · feasible 이면 (problem.py :729–734) 변수를 `s = (x − (lo + hi)/2) / ((hi − lo)/2)` 로 바꾸고 상자를 [−1, 1] 로 둔다
   (:735–740 · 선형 제약도 같은 변환 :741–758 · 시작점도 :759).
2. 반경 `r = initial_tr_radius` 를 `0.5 × min(hi − lo)` 로 자른다 (models.py :33–43). 정규화 상자에서는 `min(1.0, 0.5 × 2) = 1.0`.
3. 기준점 `x_base = x0` 에서 좌표마다 (models.py :45–67 · 이 순서로):
   - `x ≤ lo + r/2` → `lo` · `lo + r/2 < x ≤ lo + r` → `min(lo + r, hi)`
   - 그 뒤 `x ≥ hi − r/2` → `hi` · `hi − r ≤ x < hi − r/2` → `max(hi − r, lo)`
   - `r = 1` · `[lo, hi] = [−1, 1]` 이면: `x ≤ −0.5 → −1` · `−0.5 < x < 0.5 → 0` · `x ≥ 0.5 → 1` — **좌표마다 {하한 · 중앙 · 상한}**.
4. 첫 보간점 (models.py :70–90): 열 0 = `x_base` (영벡터) · 열 1..n = 좌표 하나를 `+r` (상한에 붙었으면 `−r`) · 열 n+1..2n = `−r` (하한에 붙었으면 `+2r` · 상한이면 `−2r`).
   `NPT` 기본 2n + 1 (n = 4 → 9) → 첫 9 점은 모두 같은 {−1, 0, 1} 격자 위.
5. 평가 순서 (framework 쪽) 는 읽지 않았다 — 첫 평가가 `x_base` 라는 것은 C4-A 기록의 셈 (첫 평가 오류 352 가 모두 옮겨진 점의 모서리 · `outputs/snap_counter.txt`) 이 뒷받침한다.

## 등록 옵션과의 관계

- 부속 A :183–192 (옵션 8): `scale` True · `initial_tr_radius` 1.0 ("정규화 좌표 기준") · 원장 :147 은 정규화 좌표만 적었다. 이 저장소의 문서에 시작점 옮김의 기록은 없다
  (docs 검색 `x_base` · `rhobeg` · `very_close` 0).
- 부속 A :199–201 (시작점 배열은 맞춤 전에 만들어 sha256 으로 봉인) · :205–206 (Phase A = Sobol 64 + 64) — 실제 첫 평가점은 이 배열이 아니라 옮겨진 격자점이다.
