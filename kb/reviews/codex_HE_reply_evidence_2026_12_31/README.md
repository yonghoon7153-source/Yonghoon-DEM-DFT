# HE 자료 묶음 사용법

[독립 판정과 교체 문장](HE_reply.md) · [전극별 분해표](out/decomposition.csv) · [요청서 원본](references/HE_prompt_for_codex_and_agy.md)

- 기준 저장소는 [Yonghoon-DEM-DFT](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/tree/eb3690640cbe9e03f5fb667e866f60e24bbbc469)의 `claude/friendly-meitner-lldvar`, 커밋 `eb3690640cbe9e03f5fb667e866f60e24bbbc469`입니다. 브랜치 최신본이 달라도 해당 커밋만 썼습니다.
- `snapshot/`에는 검산에 사용한 원본 파일 31개가 Git 바이트 그대로 들어 있습니다. `references/pins.json`은 Git blob ID·SHA-256·이력·카드 지문 9개를 담습니다. 실행과 관계없는 도구는 지문만 남겼습니다. 지문 9개 전부를 저장소와 대조했고 압축을 푼 뒤에는 동봉된 것만 바이트로 다시 확인할 수 있습니다. `references/decision.json`은 전체 의사결정 파일에서 해당 결정 한 건만 추출한 사본입니다.
- 이 자료는 의뢰자와 검토팀의 내부 재현용입니다. 원래 데이터와 도구의 권리는 각 출처에 있습니다. 실험용·출판용 공개 배포본으로 쓰지 마세요. 문헌 원본은 동봉하지 않았습니다. 논문 판본과 열람 범위는 [Q6·Q7](HE_reply.md), [출처 기록](references/pages.json), [주요 검색어](references/searches.json), [서지 목록](references/literature_index.json)에서 확인할 수 있습니다. 이 목록에는 원문을 보지 못한 검색 결과도 들어 있습니다.
- 상자료는 [Materials Project](https://materialsproject.org) 2026-09-28 스냅샷을 사용했습니다. [A. Jain et al., APL Materials 1, 011002 (2013)](https://doi.org/10.1063/1.4812323), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 원래 제공된 압축 파일은 변경하지 않았습니다. `out/`은 이 자료에서 얻은 파생 계산입니다. 세부 정보는 [MP manifest](snapshot/db/raw/mp_snapshot_2026_09_28/manifest.json)를 참고하세요.

## 가장 짧은 확인

압축을 풀고 `replay.py`가 들어 있는 폴더에서 실행합니다. 확인만 할 때는 Python 3.11 이상 표준 라이브러리로 충분합니다. `-O`나 `PYTHONOPTIMIZE`는 검사에 쓰는 assert를 끄므로 사용하지 마세요.

```bash
python3 -B replay.py
python3 -B replay.py --quick
```

첫 명령은 최상단 `SHA256SUMS`의 모든 항목, 포장 파일 목록, 포함된 Git blob, 원 판독과의 바이트 동일성 및 주요 수치 관계를 확인합니다. `--quick`은 NumPy와 SciPy를 사용할 수 있는 환경에서 원자료 집계와 변형 입력 시험을 다시 합니다. 추가 실행은 묶음의 **상위 폴더**에 임시 출력 위치를 만들고 끝나면 해당 위치만 정리합니다. 묶음 내부에 다른 파일을 넣으면 목록 검사가 실패할 수 있습니다.

## 독립 재생

```bash
python3 -B replay.py --core
python3 -B replay.py --pymatgen
python3 -B replay.py --noise
python3 -B replay.py --interval-draws
```

- `--core`는 Linux에서 저자 자체시험과 지정 세 명령, 전압표, `--quick`, 독립 선형계획과 분해표, 결정 높이 경계, 공통 후보 상과 보정 민감도, 전압 구간 검산을 수행합니다. 끝점 요약을 검산할 때는 동봉된 끝점 시험 결과를 씁니다. 원 저자의 두 프로그램이 `fork`를 사용합니다.
- `--pymatgen`은 GGA 계열 4,179건과 r²SCAN 206건의 별도 대조입니다. pymatgen이 설치되어 있어야 합니다. 대조 단위는 닫힌계 eV/혼합 원자와 열린계 eV/비Li 혼합 원자입니다.
- `--noise`는 Linux 전용입니다. 고정한 교란 202,400개와 뒤섞기 400회를 재생합니다. `--interval-draws`는 교란 200회의 전압 구간 전체와 각 격자점 양극 참여 여부를 다시 풉니다. 두 검사는 오래 걸리며 상평형 선형계획만 실행합니다. `HE_JOBS` 기본값은 3입니다.
- 실제 사용 환경은 Linux Python 3.12.3 / NumPy 2.5.3 / SciPy 1.18.1과 Windows Python 3.13 / NumPy 2.6.0 / SciPy 1.18.1, pymatgen 2026.10.24 / pymatgen-core 2026.12.15입니다. 검증 스크립트는 인터넷에 접속하지 않습니다. 의존 패키지는 포함하지 않았습니다. 솔버와 버전에 따라 동률일 때 선택한 상이나 최하위 자릿수가 달라지면 엄격한 재생 대조가 실패할 수 있습니다. G2의 물리적 대조 허용치는 2×10⁻⁵ eV입니다.
- `out/author_onset.log`의 출력 파일 위치 한 줄은 로컬 경로를 지우고 상대명으로 바꿨습니다. CSV는 원본과 동일합니다. 다른 검토자 회신과 별도 종결 기록은 포함하지 않았습니다. 순위 열이 있는 기존 표는 입력 보존용이며 순위는 읽어 판정하지 않았습니다.

## 근거를 찾는 법

| 파일 | 확인 항목 |
|---|---|
| `out/out.json`, `own.json`, `part.json`, `author_*.log`, `selftest.log` | 요청하신 세 명령과 원래 자체시험의 실행 결과 |
| `out/audit.json` | 원자 수·형식 전하·두 CSV의 범위 내 열·V1–V5 기초값과 부호 |
| `out/dual.json` | 모든 저장 에너지의 별도 쌍대 선형계획, 전압 경계 238행 두 판, 결정 높이 민감도 |
| `out/negative.json`, `g2_extend.json` | 잘못된 입력을 넘긴 판독기 대조와 pymatgen의 원 대상·누락 대상 비교. 음성시험의 성공은 **취약한 입력 수용을 재현했다**는 뜻입니다. |
| `out/noise_probe.json`, `interval.json`, `perturbed.json`, `contexts.json`, `annotations.json`, `first_transition.json` | 교란 재생, 뒤섞기, 구간 하한, 후보 상 제거, 양극이 빠지는 회차, 조성 배정별 최초 Li 손실과 명목 Li가 유지되는 전압 구간 |
| `out/synthesis.json`, `decomposition.csv`, `height_bound.json`, `corrections.json` | 금속 없는 대조, 전체 차이 분해, §3d 반례와 충분조건, 함수별 공통 상과 선형 보정 민감도 |

[분해표](out/decomposition.csv)는 36개 조성에 두 전극씩 총 72행입니다. `half`는 Li₀.₅NiO₂, `li`는 Li 금속입니다. `previously_seen=1`은 V1·3·4·5 주 집계에서 제외한 일곱입니다. `policy`는 형식적으로 어느 원소를 차감했는지 나타냅니다. 양수는 해당 대조보다 구동력의 크기가 작다는 뜻입니다. 아래 수식은 반올림 전 값을 사용합니다.

- `policy_total = O + M_sulfide + rest = O_first + add_M_after_O`. `O`는 금속을 둔 채 산소를 바꾼 값, `M_sulfide`는 같은 Li₂S·P₂S₅ 수지 대조에 대한 금속 황화물 잔차, `rest`는 그 수지 대조와 무첨가 조성의 차이입니다. CSV 원표의 `metal_share`는 `M_sulfide + rest`에 해당합니다.
- `site_gap = site_no_M + site_M_residual`은 산소가 없는 두 조성의 차이입니다. `simple_ratio`는 무첨가 조성에서 시작한 교환분을, `matched_ratio`는 각 조성에서 따로 금속 황화물만큼 뺀 대조의 차이를 `site_gap`으로 나눕니다.
- `n_positive_total_per_200`은 무첨가 조성과 비교하고 `n_positive_O_per_200`은 금속만 넣은 짝과 비교합니다. 두 수는 다른 질문에 답합니다.
