# GL 검증 자료 · 2026-12-16

판정은 GL_reply.md에 있습니다. 코드는 4a037a534, 제공된 합성 시험 자료는 403cc8838의 GL evidence 디렉터리를 사용했습니다. pins.json은 원본 지문이고 SHA256SUMS는 이 ZIP 내부의 지문입니다. 개인 경로·원자료·UPF·모델 파일·계산값은 싣지 않았습니다. 원본 파일을 갖고 있는 환경에서 재현할 수 있습니다. 사용자 저장소에서 실행 작업이 발생하지 않도록 별도 임시 사본을 사용하세요.

## 증거 읽기

- A/gl_a.json의 A1_real은 실물 회수 사본입니다. A7_coordinate_race는 그 형식으로 만든 모의 현행 잡입니다. A 쪽에서는 회수 블록의 해당 줄과 실제 Python 소비자를, C/out.json A.race에서는 블록 전체와 모의 Git을 검증했습니다.
- B/loader_checks.json은 설치한 CPU 패키지와 합성 모델 27건의 게이트 정보만 뽑은 것입니다. B/harness_checks.txt는 원 checker 결과입니다. B/bare.json은 추적기를 사용하지 않은 추가 대조입니다. B/gl_b_probes.json의 계산기는 합성 대역이며 B/gl_b_omega.txt는 설치된 OmegaConf의 동작입니다.
- C/out.json에 모의 전송·계정·GPU·EXIT 검사, C/gl_pair.json에 봉인 쌍 교체 시험을 넣었습니다. push_mock은 로컬 표식을 뜻합니다. 삭제 대상 확인 시 rm을 기록용 함수로 대신했습니다. 호스트·IP·계정 표식은 시험용 허구입니다.
- tests.txt는 원본 시험 및 환경 분리 재시험 요약입니다. 현재 저장소에 없는 역사 객체는 고정 커밋에서 받아 검증하고 원본 테스트가 기대하는 git show 두 조회만 그 파일로 응답했습니다. 로컬 모의 저장소의 Git은 파일 프로토콜로 제한했습니다.

## 주요 독립 시험 재현

Linux, Bash/GNU 도구와 Git, NumPy·ASE·SciPy가 있는 Python을 사용합니다. 줄바꿈이 LF인 4a037a534의 읽기용 파일 사본을 SOURCE로 지정합니다. BASE_REPO에는 역사 객체를 보유한 로컬 저장소를 지정합니다. 사용자 저장소는 읽기만 합니다. 작업 디렉터리는 이 ZIP을 푼 별도 폴더입니다.

```bash
set -eu
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1 GIT_ALLOW_PROTOCOL=file
: "${SOURCE:?}" "${BASE_REPO:?}"
mkdir -p repeat
git -C "$BASE_REPO" show 8d571669c:tools/wad/gb_rigid_separation.py > repeat/gi.py
python -B A/gl_a.py "$SOURCE" --real --gi repeat/gi.py > repeat/a.json
python -B B/gl_b_probes.py "$SOURCE/tools/wad/relax_uma_d3.py" > repeat/b.json
python -B C/gl_c.py "$SOURCE" > repeat/c.json
python -B C/gl_pair.py "$SOURCE" > repeat/pair.json
```

## 실제 fairchem 로더 재현

별도 폐기 가능한 전용 Linux CPU 가상환경에서만 수행합니다. 27개 시험 중 일부는 설치한 패키지 안 보조파일이나 링크를 일시 교체하고 복구하므로 공유 환경에서 실행하거나 동시에 두 개를 실행하면 안 됩니다. 패키지 판은 B/loader_checks.json에 있습니다. 이번 재현은 Python 3.12.3이고 제공 자료의 Python은 3.11 계열입니다. 실물 체크포인트와 GPU는 사용하지 않습니다. 아래 단계는 GL 제공 하네스만 복원합니다.

```bash
set -eu
: "${VIRTUAL_ENV:?}" "${BASE_REPO:?}" "${SOURCE:?}"
mkdir -p refdocs repeat
git -C "$BASE_REPO" archive 403cc8838 kb/reviews/codex_GL_evidence_2026_12_16 | tar -x -C refdocs
(cd refdocs/kb/reviews/codex_GL_evidence_2026_12_16 && sha256sum -c --quiet SHA256SUMS)
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I B/gl_b_omega.py "$SOURCE/tools/wad/relax_uma_d3.py" > repeat/omega.txt
bash B/fc.sh > repeat/fc.log 2>&1
d=$(cat harness_path)
python -I B/bare.py "$d/umafix/ckpt/small/uma-s-1p1.pt" > repeat/bare.json
python -I B/export_cases.py "$d/umafix2/runs/GL" > repeat/loader_checks.json
```

B/fc.sh는 실제 실행한 재현 절차에서 코드 사본 경로만 SOURCE로 받습니다. 가상환경과 작업 디렉터리에는 공백 없는 경로를 권합니다. 합성 계산의 개별 파일에는 임시 경로가 포함될 수 있어서 원본 로그는 외부로 전송하지 마세요.
