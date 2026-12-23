# 11월 봉인과 12월 재구축 결과 대조

CODEX가 동봉된 자료에서 다시 센 값입니다. NE와 E2는 각각 11월과 이번 실행 기록, NS는 11월 봉인입니다. 두 시기의 RECORD 원문과 NS 파일은 직접 읽었습니다. 이번 설치 파일과 비교용 emit은 보고된 해시와 크기로 대조했습니다.

## RECORD 행의 판정

| 영역 | 원문 일치 | 전체 행 | 자기 해시 기준 통과 | 소유자 기준 통과 | 해시 없는 .pyc | 자기 RECORD | 행별 크기 합계 B |
|---|---:|---:|---:|---:|---:|---:|---:|
| 과학 | 30/30 | 12,489 | 7,187 | 1 | 5,271 | 30 | 328,288,503 |
| 시험 도구 | 4/4 | 909 | 469 | 0 | 436 | 4 | 6,031,937 |
| 합계 | 34/34 | 13,398 | 7,656 | 1 | 5,707 | 34 | 334,320,440 |

NS/REIL_C6.lock.txt 9–10행의 집계는 과학 영역만 포함합니다. verified 7,187건, unhashed 5,301건, mismatches 1건 중 explained_collisions 1건입니다. 시험 도구의 .pyc 436건과 자기 RECORD 4건까지 합하면 해시 없는 행은 5,741개입니다. 게이트는 자기 RECORD 34개를 별도 원문 대조로 확인합니다.

두 RECORD의 첫 행은 같은 venv/LICENSE를 가리킵니다. 둘 다 1,084 B입니다. about-time에 적힌 해시는 디스크 해시와 다릅니다. 기존 결속 정정 기록 48–49행에 따라 이 경로에는 alive-progress의 값을 씁니다.

| RECORD | 해시 | 디스크와의 관계 |
|---|---|---|
| about-time-4.2.1.RECORD | sha256=UQdRLB-VXWaPYOmujOz0Qv2Wu19FsABts9bJ2RKFWS0 | 자체 값은 불일치 |
| alive-progress-3.3.0.RECORD | sha256=o_-3eZYgLX8zFLQWGhZh-5wJKsh4r0OR550wGu3BWGY | 소유자 값은 일치 |

해시 행을 경로로 합치면 7,656개입니다. 행별 읽기 합계에 이 경로가 두 번 들어 있습니다. 중복 1,084 B를 한 번 빼면 334,319,356 B입니다. 이 값은 경로 기준 합계이며 디스크 사용량을 뜻하지 않습니다.

## 배포판별 원문 대조

두 시기의 원문 SHA-256이 같아 표에는 앞 16자리씩 표시했습니다. 전체 값은 04_RESTORATION.json에 있습니다. lock이 쓰는 텍스트 해시와 RECORD 원문 해시는 개행 처리에 차이가 있어 별도로 대조했습니다.

| 배포판 및 판 | NE | E2 | 행 | 해시 행 | 10월 대비 변경 행 |
|---|---|---|---:|---:|---:|
| about-time-4.2.1 | 7e007728245e156a | 7e007728245e156a | 19 | 12 | 0 |
| alive-progress-3.3.0 | 0ed8e90c80ab1ca8 | 0ed8e90c80ab1ca8 | 66 | 36 | 0 |
| autograd-1.9.1 | 942b3d62a1f5b6c3 | 942b3d62a1f5b6c3 | 79 | 41 | 0 |
| cffi-2.1.1 | 3fc49761a2f2ec9c | 3fc49761a2f2ec9c | 53 | 32 | 1 |
| cma-4.5.0 | 87f1bccb68147a91 | 87f1bccb68147a91 | 66 | 35 | 0 |
| contourpy-1.3.3 | 031a29cf132ef40a | 031a29cf132ef40a | 42 | 24 | 0 |
| cycler-0.12.1 | ebf24fc90f3cc691 | ebf24fc90f3cc691 | 9 | 7 | 0 |
| deprecated-1.3.1 | d2568f91afd67844 | d2568f91afd67844 | 14 | 9 | 0 |
| et-xmlfile-2.0.0 | b594ad08f9d9b9ed | b594ad08f9d9b9ed | 14 | 10 | 0 |
| fonttools-4.66.1 | ebfeb26012b92340 | ebfeb26012b92340 | 709 | 367 | 4 |
| graphemeu-0.7.2 | bf2b7f9a906da224 | bf2b7f9a906da224 | 17 | 11 | 0 |
| kiwisolver-1.5.1 | 249e78ebd2c25ddb | 249e78ebd2c25ddb | 13 | 10 | 0 |
| matplotlib-3.11.2 | 125790d9fe791006 | 125790d9fe791006 | 892 | 602 | 0 |
| moocore-0.3.2 | fb382da4af9ef3b0 | fb382da4af9ef3b0 | 88 | 81 | 0 |
| numpy-2.4.6 | c95ca2131632164a | c95ca2131632164a | 1533 | 1045 | 2 |
| openpyxl-3.1.5 | 6140d75a8b5fe3e3 | 6140d75a8b5fe3e3 | 387 | 196 | 0 |
| packaging-26.3 | d809e069eb5ed024 | d809e069eb5ed024 | 52 | 29 | 0 |
| pandas-3.0.5 | 96954a7ad93d07b0 | 96954a7ad93d07b0 | 2944 | 1522 | 0 |
| pillow-12.3.0 | e461dc0d98542d21 | e461dc0d98542d21 | 238 | 140 | 0 |
| pip-24.0 | 7373534cbd78f81a | 7373534cbd78f81a | 1024 | 528 | 4 |
| platformdirs-4.12.3 | f37653b599a7f9ea | f37653b599a7f9ea | 31 | 18 | 0 |
| pycparser-3.0 | 422460c1a116078d | 422460c1a116078d | 21 | 13 | 0 |
| pymoo-0.6.2 | 39e28ef360929602 | 39e28ef360929602 | 661 | 344 | 0 |
| pyparsing-3.3.3 | c4c2f096bacdd7ba | c4c2f096bacdd7ba | 41 | 23 | 0 |
| python-dateutil-2.9.0.post0 | 2d07914d24c0e9ff | 2d07914d24c0e9ff | 44 | 25 | 0 |
| scipy-1.17.1 | 4cd9d4db7fbf310e | 4cd9d4db7fbf310e | 2400 | 1426 | 0 |
| seaborn-0.13.2 | df2fa7ae8360c56d | df2fa7ae8360c56d | 114 | 59 | 0 |
| setuptools-79.0.1 | 1502c7cf29900fe2 | 1502c7cf29900fe2 | 873 | 515 | 0 |
| six-1.17.0 | 6eca8f3767a4e15a | 6eca8f3767a4e15a | 8 | 6 | 0 |
| wrapt-2.5.0 | 1f984967b4e3e90a | 1f984967b4e3e90a | 37 | 22 | 0 |
| iniconfig-2.3.0 | f4f03ab270b3343a | f4f03ab270b3343a | 16 | 11 | 0 |
| pluggy-1.6.0 | 4e521d5efdf38f58 | 4e521d5efdf38f58 | 24 | 15 | 0 |
| pygments-2.21.0 | e4163ffbd23fc1e7 | e4163ffbd23fc1e7 | 695 | 351 | 1 |
| pytest-9.1.1 | 5cf2a88b5c6e87ad | 5cf2a88b5c6e87ad | 174 | 92 | 2 |

## 10월에서 이미 바뀌어 있던 14행

아래는 10월 원문에서 11월 원문으로 바뀐 행입니다. 이번에는 11월 원문 그대로입니다. 해시는 RECORD의 Base64url 표기 앞 12자리입니다.

| 배포판 | 경로 | 10월 해시 · B | 11월과 이번 해시 · B | 사유 |
|---|---|---|---|---|
| cffi-2.1.1 | ../../../bin/cffi-gen-src | trYQ5_yokWuN · 315 | 5oB6SCPM16Uy · 315 | wrapper |
| fonttools-4.66.1 | ../../../bin/fonttools | TQizhb1xn-b8 · 317 | 9kAfTZRDn5sV · 317 | wrapper |
| fonttools-4.66.1 | ../../../bin/pyftmerge | l7SQQFzOb5EP · 314 | ZmgOGSebXGeT · 314 | wrapper |
| fonttools-4.66.1 | ../../../bin/pyftsubset | JM06AJDTGugC · 315 | tx8rg0Q_woLN · 315 | wrapper |
| fonttools-4.66.1 | ../../../bin/ttx | OILn-4ITtnAi · 312 | kw6KyWrNDTwA · 312 | wrapper |
| numpy-2.4.6 | ../../../bin/f2py | w4tvDjaz3IHp · 316 | dSho8rX75CYX · 316 | wrapper |
| numpy-2.4.6 | ../../../bin/numpy-config | 3TGhmOnaf0jU · 316 | r1PeuVwsGPoY · 316 | wrapper |
| pip-24.0 | ../../../bin/pip | dZGUaPcSiolN · 325 | 4De3CZSa89Bi · 325 | wrapper |
| pip-24.0 | ../../../bin/pip3 | dZGUaPcSiolN · 325 | 4De3CZSa89Bi · 325 | wrapper |
| pip-24.0 | ../../../bin/pip3.11 | dZGUaPcSiolN · 325 | 4De3CZSa89Bi · 325 | wrapper |
| pip-24.0 | pip/_vendor/certifi/cacert.pem | eU0Dn_3yd8BH · 281617 | EtCzPV1HGcSG · 273525 | declared |
| pygments-2.21.0.dist-info | ../../bin/pygmentize | _RrArI06osaz · 315 | KV1FoSHt45e7 · 315 | wrapper |
| pytest-9.1.1.dist-info | ../../bin/py.test | CqH3ZhQT8hFu · 331 | Zs92ksqnYxAZ · 331 | wrapper |
| pytest-9.1.1.dist-info | ../../bin/pytest | CqH3ZhQT8hFu · 331 | Zs92ksqnYxAZ · 331 | wrapper |

## 계산 환경과 옵션

| 항목 | 11월 | 이번 |
|---|---|---|
| version | 3.11.18 | 3.11.18 |
| build | ['main', 'Oct 26 2026 15:28:55'] | ['main', 'Oct 26 2026 15:28:55'] |
| compiler | GCC 13.3.0 | GCC 13.3.0 |
| implementation | CPython | CPython |
| system | Linux | Linux |
| machine | x86_64 | x86_64 |
| libc | glibc 2.39 | glibc 2.39 |
| size | 6644312 | 6644312 |
| sha256 | ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4 | ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4 |
| numpy BLAS | scipy-openblas 0.3.31.188.0 | scipy-openblas 0.3.31.188.0 |
| numpy LAPACK | scipy-openblas 0.3.31.188.0 | scipy-openblas 0.3.31.188.0 |
| scipy BLAS | scipy-openblas 0.3.30 | scipy-openblas 0.3.30 |
| scipy LAPACK | scipy-openblas 0.3.30 | scipy-openblas 0.3.30 |

PROFILE의 빌드 정보는 동봉된 NS와 이번 09c의 파일 식별이 일치한 범위에서 읽었습니다. 실제 적재 라이브러리는 관측하지 않았습니다.

| COBYQA 옵션 | 11월 planned | 이번 planned |
|---|---|---|
| disp | False | False |
| f_target | -inf | -inf |
| feasibility_tol | 1e-12 | 1e-12 |
| final_tr_radius | 1e-06 | 1e-06 |
| initial_tr_radius | 1.0 | 1.0 |
| maxfev | 2000 | 2000 |
| maxiter | 4000 | 4000 |
| scale | True | True |

| 구현 파일 | NS 옵션의 SHA-256 앞 16자리 | 이번 SciPy RECORD의 SHA-256 앞 16자리 |
|---|---|---|
| scipy/_lib/cobyqa/framework.py | 94878a0a40cbc476 | 94878a0a40cbc476 |
| scipy/_lib/cobyqa/main.py | c33d0cda2a857f37 | c33d0cda2a857f37 |
| scipy/_lib/cobyqa/problem.py | 4a23e09a2153c625 | 4a23e09a2153c625 |
| scipy/_lib/cobyqa/settings.py | a207e24a1c6e3c7b | a207e24a1c6e3c7b |

## 봉인 및 비교용 emit

| 파일 | NS 직접 계산 | 이번 S9c 기록 | NS의 배열 데이터 해시 |
|---|---|---|---|
| COBYQA_OPTIONS.json | 0317d11b240a948f | 0317d11b240a948f | — |
| MANIFEST.json | 44e7900e5ab280b9 | 44e7900e5ab280b9 | — |
| PROFILE.json | 4fd9d29e5ec6a3f6 | 4fd9d29e5ec6a3f6 | — |
| REIL_C6.lock.txt | d550457a0bfb782e | d550457a0bfb782e | — |
| SOBOL_PHASE_A.json | 887654728fc3d58c | 887654728fc3d58c | — |
| sobol_A0_their_box_seed0.npy | 916ac3733713bc49 | 916ac3733713bc49 | 6b9d62ada1cf8a11 |
| sobol_A0_their_box_seed1.npy | 0e8daccaf05476af | 0e8daccaf05476af | 569ecedbb2404e8f |
| sobol_A1_A2_wide_box_seed0.npy | 2e7ba141ddf09bac | 2e7ba141ddf09bac | 597d508bfd674976 |
| sobol_A1_A2_wide_box_seed1.npy | 72a3372631a51496 | 72a3372631a51496 | 8f45db97c6ef4335 |
| sobol_unit_seed0.npy | e8ca4cc02dfc2f8c | e8ca4cc02dfc2f8c | 61cc7df6394db515 |
| sobol_unit_seed1.npy | 870eec2c46821e15 | 870eec2c46821e15 | 2dc1036459e806cb |

해시 앞 16자리를 표시했습니다. 본 검토는 전체 값으로 비교했습니다. 6개 배열은 모두 64 × 4, 리틀엔디언 float64, 데이터 2,048 B입니다. COBYQA 합성 호출에는 해 벡터 자체와 목적함숫값 원문이 들어 있지 않습니다.
