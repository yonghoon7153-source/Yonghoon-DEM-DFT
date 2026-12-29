# Zn — 아직 앉히지 않은 시작 줄과 뒷일

앞 단계의 답을 받아야 만들 수 있는 것들의 틀이다. 여기 것은 아무것도 돌고 있지 않다. 앉힌 뒤에는 `tools/zn/zn<단계>_start.sh` 와 `kb/projects/zn_step<단계>_….md` 가 정본이고, 여기 틀은 지워도 된다.

| 무엇 | 언제 | 쓰는 법 |
|---|---|---|
| `step3b/` — 3 단계 나머지 (PAA ↔ PVDF · hit2 와 gabia) | 2 단계 (zn2d · zn2e) 를 다 읽고 판정이 '사슬 3 으로 굳힌다' 일 때 | ① 시작 구조를 푼다: `tar xJf db/raw/zn_step3b_starts_2026_12_29/structures.tar.xz -C <폴더>` · 종마다의 json 을 `<폴더>/<종>/SEARCH.json` 으로 ② `python3 tools/zn/zn_rank.py build db/inputs/zn_step3b_<날짜> --search <폴더> --kept db/structures/zn_step2_relaxed_<날짜> --step2 <2 단계 판독 JSON…>` ③ `python3 tools/zn/lines/step3b/install.py . zn_step3b_<날짜> <YYYY-MM-DD> <시간 hit2> <시간 gabia> db/raw/zn_step3b_starts_2026_12_29 <사슬 판독 JSON>` ④ `python3 tools/zn/test_zn4_start.py --line=3b-hit2` 와 `--line=3b-gabia` |
| `step6/` — 요오드종 (6a = PAA · 6b = PVDF 와 셀룰로스) | 6a = 사슬 판정 뒤 · 6b = 3 단계의 두 묶음을 받은 뒤 | 시작 구조는 `db/raw/zn_step6_starts_2026_12_29` (훑는 중) · 세트는 `tools/zn/zn_iodine.py build` · `step6/cfg6a.json` · `cfg6b.json` 의 날짜 · 앞 계산 · 어림 시간을 고친 뒤 `python3 tools/zn/lines/step6/install.py . <설정>` · 시험은 `--line=6a-<기계>` · `--line=6b-<기계>` |
| `chain_page.py` — 사슬 길이의 판독 페이지 (3일차는 12-29 의 중간 정리로 썼으니 4일차부터) | 사슬 판독이 나온 뒤 | `python3 tools/zn/lines/chain_page.py <사슬 판독 JSON> docs/collab/zn_day<NN>_<날짜>.html <YYYY-MM-DD> --day <N> --kept <이완한 구조 폴더> --where <다음 단계의 형편 JSON>` → `tools/zn/zn_draw.py fill` · `check` → `webapp/data.py` 의 `COLLAB_REPORTS` 에 올린다 |
| `after_uploads_zn_orca.py` — 직선 분자 (I₂ · I₃⁻) 의 대칭수 고침 | 도는 묶음 (zn2d · zn2e · zn3a · zn4) 이 모두 올라온 뒤에만 — `zn_orca.py` 는 그 묶음들의 지문에 묶여 있다 | `python3 tools/zn/lines/after_uploads_zn_orca.py tools/zn/zn_orca.py` → `--selftest` |

- `fakeset.py` 는 줄 시험용 가짜 세트를 만든다 (사본 폴더에서만 · rdkit 필요). 진짜 세트가 아니니 저장소에 넣지 않는다.
- kgy 의 줄은 옛 git (2.25.1) 과 파이썬 3.8 로도 시험한다: `ZN_TEST_OLD_GIT=<git 2.25.1 을 깐 곳> ZN_TEST_PY=<python3.8>`.
- 올라온 묶음은 `bash tools/zn/land_zn.sh <세트> <기계>` 로 먼저 확인한다 (지문 · 누출 · 훑기 폭 · 에너지는 안 찍는다).
- 사슬 4 를 더하게 되면 3b 의 등록 (`db/properties/zn_step3b_binder_order_prereg_2026_12_28.json`) 부터 개정한다.
