# 가압 → 탈압 단면 도구 (CPU 후처리) — `scripts/suyoung_3d_unload_section.py`

**개발 자료 · 격자 미수렴 · 물리 판정 아님.**  GPU 런 `ulsec_m3_mu25_v0025_8c_s101` (같은 이름 폴더의 런 블록) 이 남긴 영수증 · 상태 파일 하나로 x–z 단면 그림을 만든다.  CPU 만 쓰고 taichi 를 import 하지 않는다 (시험이 하위 프로세스로 확인).  잠근 생산자 `scripts/suyoung_3d_am_benchmark.py` 는 고치지 않는다 — 그 함수를 불러 쓴다.

## 쓰는 법

state npz 는 서버에 남으므로 (런 블록 README) 도구는 서버의 런 폴더에서 돌리고, 작은 묶음만 가져와 PC 에서 그린다.

```
# 서버 · 런 폴더 안 (GPU venv 의 python 3.10 · numpy 1.26.4 · matplotlib 없어도 됨)
python -B scripts/suyoung_3d_unload_section.py \
  --receipt out_ulsec/ulsec_m3_mu25_v0025_8c_s101.json \
  --state   out_ulsec/ulsec_m3_mu25_v0025_8c_s101_state.npz \
  --expect-sha256 <영수증 state_npz_sha256 = 회수 묶음에 적힌 sha256> \
  --out-dir ulsec_section --no-render

# PC (리포 체크아웃 · 맑은 고딕 · Aptos 가 있는 곳) — 가져온 ulsec_section 에서 그림만
python3 -B scripts/suyoung_3d_unload_section.py --render-from ulsec_section
```

- 가져올 것 = `summary.json` · `section_data.npz` · `void_fraction_z.csv` · `caption.txt` (8 셀 합성 상태 실측 합 ≈ 1.8 MB · `summary.json` 에는 파일 이름만 · 절대 경로 없음 = 시험이 확인).
- `--render-from` 은 `section_data.npz` 의 sha256 을 `summary.json` 과 대조한 뒤에만 그린다 (다르면 rc 1).
- 선택: `--y-index k` (주 단면 y 칸 · 기본 ny//2 · SI = ny//4 · 3ny//4) · `--dpi` (기본 300) · `--expect-cells` (기본 8 · 시험만 바꾼다).
- 나가는 폴더는 비어 있거나 없어야 한다 (옛 그림이 섞이지 않게).
- 도구 파일은 생산자 세 파일 · `suyoung_3d_wave1g.py` 와 같은 `scripts/` 에 둔다 (PRODUCER 관문).
- matplotlib 이 없는 곳에서 `--no-render` 없이 부르면 계산 전에 거부한다 (rc 1 · 아무것도 안 씀).

## rc

| rc | 뜻 |
|---|---|
| 0 | 그림 (끝 판정 PASS) |
| 10 | 그림 + **'탈압 재접촉'** 칩 (끝 판정 UNLOAD_RECONTACT_HOLD — 런 블록 rc 10 과 같은 꼴) |
| 3 | (a) 없이 그림 — T2 불일치 · (a) 칸에 '그리지 않음' · csv 에 (a) 줄 없음 |
| 1 | 거부 — 아무것도 쓰지 않는다 (`REFUSED [관문] 이유`) |
| 2 | 사용법 오류 |

## 관문 (이 순서 · 하나라도 어기면 rc 1)

| 관문 | 무엇을 보나 |
|---|---|
| PRODUCER | import 한 생산자 세 파일 sha256 = Wave 1G 핀 표 (`scripts/suyoung_3d_wave1g.py` `WAVE1G_PRODUCER_SHA256`) · 도구 옆 파일인지 |
| T7 | sha256(state) = `--expect-sha256` = 영수증 `state_npz_sha256` · 영수증 = 엄격 JSON (중복 키 · NaN · 1e999 거부) |
| T8 | 런 블록 끝 판정의 영수증 몫을 그대로 — 이름 · 표지 · 저장 경로 · `physics_result` 등 false · 8 셀 · seed 101 · 팩 핀 · BC 세대 · 마하 0.0025 · 마찰 · 목표 0.3 GPa · `nonfinite_count` 0 · `reached_target` · `detached` · `detach_stabilization_complete` = true · 판정 칸끼리 일관 (7 가지) → PASS 또는 '재접촉만 어긋난 꼴' (`AM_3WAY_INCOMPLETE` · 재접촉 true · 횟수 ≥ 1 · verdict = 재접촉 꼴) 만 그린다 |
| STRUCT | 영수증 ↔ 상태: 이름 · 개수 · 모양 · dtype · 유한 · 층 높이 (반올림 자리까지) · springback 재계산 · 지도 nz = 생산자 규칙 · 상 코드 · 지도 공극률 = 영수증 `eps_voxel` |
| T1 | 저장한 가압 끝 · 탈압 뒤 점을 생산자 규칙 (`compute_voxel_metrics_and_tau2` 1–3 단계 · 그 함수의 보조 함수를 그대로 import · 기본값은 서명에서 읽음) 으로 다시 칠한 지도 = `sid_vox_load` · `sid_vox_ul` **비트 같음** · 알갱이 번호 지도 = 배정 칸 전부 + 그리는 y 칸 셋에서 같음 |
| T2 | 가압 전 (a) = `prepare_shifted_3way_initial_state` 로 다시 만듦 — 아래 입력 · `pack_sha256` = 상태 = 영수증 = 시드 핀 `60db4631…` · 점 개수 · 점 순서 (se_gids · am_gids · se_fids) · h_bed_init · 처음 공극률 · 격자 · 바닥 · pvol 등.  안 맞으면 **(a) 를 그리지 않는다** (근사 없음 · rc 3) |

T2 입력 출처: 영수증 = `am_model` · `box_um` · `d_am_um` · `d_se_um` · `seed` · `cells_per_d_se` · `grid_origin_shift_dx` · `dens_gen` · `n_am` (→ `n_am_target`) · 핀 명세 `WAVE1G_COMMON_SPEC` = `am_wt_frac` 0.80 (영수증에 없다) — 명세의 상자 · 지름 · n_am · n_se · 모델이 영수증과 같을 때만 쓴다.

## 출력

| 파일 | 무엇 |
|---|---|
| `section_main.{svg,png}` | (a) 가압 전 · (b) 0.30 GPa 유지 끝 · (c) 탈압 뒤 — 가운데 y 의 x–z 단면 · (d) 빈틈 몫 ε(z) 세 곡선 · (e) SE 변위 크기 b→c (x · y 최소 상 · AM = 회색 밑그림) |
| `section_si.{svg,png}` | ¼ · ¾ y 단면 (a)(b)(c) |
| `void_fraction_z.csv` | `state,z_index,z_center_um,void_fraction` (세 상태 전부) |
| `section_data.npz` | 단면 · 번호 · 곡선 · 변위 배열 (작다 · `--render-from` 입력) |
| `summary.json` | 관문 결과 · 입력 sha256 · 도구 sha256 · 생산자 sha256 · 층 높이 · springback · 칸 지도 공극률 (a)(b)(c) ↔ 영수증 공극률 · 그림 점검 (위 · 오른쪽 축선 · 눈금 수 · '0.0' · 범례 위치 · 글꼴 · 빠진 글자) · 시간 · 최대 RSS |
| `caption.txt` | 그림 설명 (한국어) |

그림 꼴: SE 보라 (알갱이 번호마다 · 이웃 알갱이는 다른 보라) · AM 회색 · 빈틈 흰색 · 세 단면 같은 µm 축척 · 같은 z 범위 · (c) 위 회색 점선 = (b) 층 높이 (영수증 `z_bed_load_um`) · 위 · 오른쪽 축선 없음 · 범례 축 밖 · '0' · 눈금 < 7 · *x* · *z* · *ε* 기울임 · 참 빼기표 · `svg.fonttype none`.

## 그림이 보여 주지 못하는 것

- **누적 소성 변형** — 모델이 추적하지 않는다.
- **응력** — F 를 저장하지 않는다 (런 결정 Q3 = 응력 지도 없음).
- 칸 하나보다 얇은 SE 목 — 칸 칠하기 = 점유 0.5 문턱 · AM 우선이라 사라지거나 생길 수 있다 (격자 미수렴).
- (c) 지도의 위 끝 = 탈압 뒤 층 높이 (점 z 99.5 백분위) — 그 위 0.5 % 점은 지도 밖.
- (e) 는 SE 점의 이동 크기뿐 (방향 · AM 이동 없음) · 색 끝 = 상위 1 % 값.

## 표지 규칙

- **'개발 자료 · 격자 미수렴'** — 오른쪽 위 칩 + 아래 출처 줄 맨 앞 (두 그림 모두 · svg 에 두 번 이상 · 시험이 확인).
- **'탈압 재접촉'** — 영수증이 재접촉만 어긋난 꼴이면 칩 (그림은 그대로 · rc 10).
- **'초안'** — 맑은 고딕 또는 Aptos 가 없거나 그리지 못한 글자가 있으면 칩 · `summary.json` · `caption.txt` 에도.  마지막 그림은 두 글꼴이 있는 PC 에서 `--render-from`.
- 출처 줄 = 격자 · dx · 시드 · 생산자 sha8 · Mach · μ(AM–SE) · 목표압 · 상태 sha8 · 날짜 — 값은 영수증 · 상태에서만 (코드에 박지 않음).

## 시험 · 자원

- 시험 `scripts/test_suyoung_3d_unload_section.py` (T1–T8 · 그림 · 환경 · CPU 한 줄기 30–40 s) = 30/30 (python 3.13 · numpy 2.5.3 · matplotlib 3.11.2) · 30/30 (python 3.10.20 · numpy 1.26.4 · matplotlib 3.10.9 = 서버 판 숫자 라이브러리).
- 실측 (이 컨테이너 · 한 줄기 · 합성 상태 = 실제 런과 같은 8 셀 형상 · SE 5,388,495 점 · AM 7,414,400 점 · state 201 MB): `--no-render` 56.6 s (T1 29.2 s · T2 25.6 s) · 최대 RSS 3,329 MB · 그리기 (`--render-from`) 2.2 s.  서버 CPU 에서의 값 [미확인].

## 알려진 한계 · 미확인

- 영수증만 본다 — 생산자 rc · 끝 표지 (런 블록 `end_check.json`) 는 묶지 않는다.
- 알갱이 번호 지도는 그리는 y 칸 셋과 이미 배정된 칸만 대조한다 — 다른 칸의 채움 값은 보지 않는다 (그림에 안 쓰임).
- SE 보라 여덟 단 = 리포에 정해진 값이 없어 새로 고름 [1저자 확인 전].
- 한글과 $..$ 수식이 섞인 글줄 (제목 · (d) 축 이름 · 범례 소제목) 은 matplotlib 수식 배치 한계로 라틴 글자도 한글 글꼴로 그린다.  기울임 글자는 Aptos Italic 파일이 있어야 기울어진다 [추정].
- Aptos 찾는 곳 = Windows Fonts · 사용자 Fonts · Office 클라우드 글꼴 폴더 [추정 경로].
- 서버 GPU venv 의 matplotlib [미확인] → 서버에서는 `--no-render`.
