# Step B3 사전등록 — LAMMPS `BPM` (`bond_style bpm/rotational`) 2구 결합 파단 · `granular jkr` 중첩 검증 예측 및 허용폭 (런 전 선봉인 · 개발 자료)

- **지위**: **개발 자료 · 런 전 사전등록 (B3 실행 전 봉인)**. 상류 LAMMPS (`stable_30Sep2026_update1`, 상류 핀 `098ffdefa525`, 패키지 `MOLECULE BPM GRANULAR RIGID`)의 `BPM` 패키지가 Stage 2 결합제 다리(PVDF/SBR) 및 CNF 구 사슬에 정확히 작동하고 `pair_style granular jkr` 과 충돌 없이 중첩되는지 2구 소시험으로 검증하기 전에 해석식과 허용폭을 고정한다.

---

## 1. 소스 · 문서 판독 기반 해석식 (`bond_style bpm/rotational`)

`doc/src/bond_bpm_rotational.rst` 및 `src/BPM/bond_bpm_rotational.cpp` 기준:
- **선형 파단 기준**: $B = \max\!\left\{0,\ \frac{f_r}{f_{r,c}} + \frac{|f_s|}{f_{s,c}} + \frac{|\tau_t|}{\tau_{t,c}} + \frac{|\tau_b|}{\tau_{b,c}}\right\} \ge 1$ 도달 시 결합 종류를 `0` 으로 바꿔 **영구 파단(재형성 없음)**.
- **`smooth no`**: $f_r = k_r (r - r_0)$, 파단 변위 $u_c = f_{r,c}/k_r$, 최대 인장력 $F_{\max} = f_{r,c}$, 파단 일 $W_{\text{break}} = \frac{1}{2} f_{r,c}^2 / k_r$.
- **`smooth yes`** ($w = 1 - B^4$): $f_r = k_r u \bigl(1 - (u/u_c)^4\bigr)$, 최대 인장력은 $B = 5^{-1/4} \approx 0.668740$ 에서 $F_{\max} = \frac{4}{5}\,5^{-1/4}\,f_{r,c} \approx 0.534992\,f_{r,c}$, 파단 일 $W_{\text{break}} = \frac{1}{3} f_{r,c}^2 / k_r = \frac{2}{3}\,W_{\text{no-smooth}}$.
- **`overlay/pair yes`**: 결합된 두 구 사이에도 `pair_style granular jkr` 이 동시 작동하며(`special_bonds lj/coul 1 1 1`), 결합 영구 파단 뒤에는 `jkr` 만 남고 재접촉 시에도 결합은 복원되지 않는다.

---

## 2. 정량 예측 및 합격 허용폭 (6건)

| ID | 케이스 | 정량 예측값 | 합격 허용폭 |
|---|---|---|---|
| **B3-1** | 순수 인장 (`smooth no`, 무감쇠, `overlay/pair no`) + 재접근 | $F_{\max}/f_{r,c} = 1.0000$, $u_{\text{break}}/u_c = 1.0000$, $W_{\text{break}} / (\frac{1}{2}f_{r,c}^2/k_r) = 1.0000$, 파단 후·재접근 시 힘 `0.0 N` | 힘·변위·일 `±0.5%`, 파단/재접근 `0.0 N` |
| **B3-2** | 순수 인장 (`smooth yes`, $w = 1 - B^4$) | $F_{\max}/f_{r,c} = 0.53499$, $W_{\text{break}} / (\frac{1}{3}f_{r,c}^2/k_r) = 1.0000$ | `±0.5%` |
| **B3-3** | 순수 전단 (`smooth no`, 회전 구속, 횡변위) | $F_{s,\max}/f_{s,c} = 1.0000$, $W_{s,\text{break}} / (\frac{1}{2}f_{s,c}^2/k_s) = 1.0000$ | `±0.5%` |
| **B3-4** | 인장 + 전단 조합 (`f_r/f_rc = f_s/f_sc` 동일 속도비) | $f_{r,\text{break}}/f_{r,c} = 0.5000$, $f_{s,\text{break}}/f_{s,c} = 0.5000$ ($B = 1.0000$) | `±0.5%` |
| **B3-5** | `pair_style granular jkr` + `bpm/rotational overlay/pair yes` 중첩 | (a) 파단 전 총 힘 = $F_{\text{JKR}} + F_{\text{bond}}$ (`±0.5%`), (b) 결합 영구 파단 뒤 `jkr` 만 잔존, (c) 재접촉 뒤 2차 당김 시 순수 JKR 최대 인장력 $1.5\pi R^* W$ (`±0.5%`, 결합 재형성 0) | `±0.5%` |
| **B3-6** | 속도 절반 (`v/2`, 무감쇠 `smooth no`) | `B3-1` 대비 힘·변위·일 차이 `0` | `±0.2%` |
