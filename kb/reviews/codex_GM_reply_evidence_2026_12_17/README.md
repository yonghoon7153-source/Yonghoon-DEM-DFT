# GM 검증 자료

먼저 GM_reply.md를 읽어 주세요. 기준은 claude/evac-2026-12-16의 951ee144005755a378337f14b36a9f40279c918f입니다. 모든 실험은 별도 검증용 디렉터리에서 진행했습니다. 원격 전송과 제출은 모의 처리했고, 서버 접속 정보와 실제 출력, 모델, 원본 저장소는 포함하지 않았습니다. 재실행에는 해당 커밋의 로컬 사본과 아래 환경이 필요합니다.

## 파일 안내

- target_pins.json과 blocks.json은 주요 파일과 블록의 SHA-256입니다. issue.json은 한 커밋에 포함된 경로 목록입니다. tests.txt는 실행별 종료 상태 및 원 로그에서 추출한 시험 수입니다.
- A는 실제 회수 블록에 합성 잡을 준 결과입니다. mock_push는 모의 전송 도달 여부입니다. gm_alias.py와 gm_targets.py는 gm_collect.py를 함께 사용합니다. targets.json의 filled는 회수용 EXP만 임시로 채운 대조입니다.
- P는 판독기·증명 검사, 임시 402147 재발급, 별도 합성 c-scan 경계 재현입니다. m3는 로컬 사본에만 가한 단일 행 fsum 대조도 기록합니다.
- C는 V1 전용 모의 실행·회수·감시입니다. cloud_shell_only는 판정기 호출 여부만 측정합니다.
- B는 합성 모델 검증입니다. probes는 NumPy 대용 모형, omega는 실제 OmegaConf, live는 실행기의 BINDPROBE 원문, loader_checks는 GL 하네스의 실제 CPU 로더 결과입니다. judge는 원래 자가시험이 유효한 합성 봉인을 만들 때 Python 추적으로 픽스처를 얻어 원래 판정 함수를 호출합니다. 임의 메타데이터 반례는 조작한 봉인을 재해시한 경우로 한정됩니다.
- 실제 주소와 혼동하지 않도록 누출 검사용 호스트, 계정, IP는 시험용 문자열입니다. 원격 주소는 설정하지 마세요.

## 오프라인 재현

Linux 비루트, Bash, Git, coreutils, Python 3.12.3, NumPy, ASE, SciPy 환경에서 압축을 푼 디렉터리를 사용합니다. 첫 인자에 해당 커밋의 완전한 별도 사본 경로를 넘기세요. Git 이력이 필요한 기본 시험에는 옛 blob도 필요합니다.

```bash
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
src="$(realpath "$1")"
python Gm_blocks.py "$src"
python A/gm_collect.py "$src"
python A/gm_alias.py "$src"
python A/gm_targets.py "$src"
python C/probe_c.py "$src"
python P/proof.py "$src"
python P/m3.py "$src"
python P/m5.py "$src"
python B/gm_judge.py "$src/tools/wad/../.."
python B/gm_probes.py "$src/tools/wad/relax_uma_d3.py"
```

m3.py와 m5.py는 Python 3.11.14에서도 반복합니다. 결과에 테스트용 임시 경로가 보이면 외부로 공유하기 전 지우세요.

## 실제 CPU 로더 재현

버전은 B/loader_checks.json과 맞추세요. 아래 명령은 임시 폐기용 가상환경에서만 사용합니다. GL 하네스의 변형 시험은 설치된 보조 파일 두 개를 일시적으로 교체·복원합니다. 공유 환경과 생산 모델을 사용하지 마세요. fc.sh는 source/에 소스 사본, refdocs/ 아래에 같은 커밋의 kb/reviews/codex_GL_evidence_2026_12_16/harness/가 있는 구성을 가정합니다. 두 폴더 모두 같은 격리 사본을 가리켜도 됩니다. GL 하네스가 준비한 합성 체크포인트만 사용합니다.

```bash
python B/gm_omega.py "$src/tools/wad/relax_uma_d3.py"
bash fc.sh
python B/export_cases.py "$(cat harness_path)/umafix2/runs/GL"
python B/gm_live.py "$src/tools/wad" "$(cat harness_path)"
```

이전 27건과의 비교는 각 사례의 예상 허용·거부와 패키지 복원을 봅니다. 합성 체크포인트 생성 시각이나 난수에 따른 SHA 자체를 실물 모델의 원장 해시와 비교하지 마세요. SHA256SUMS는 ZIP 안 파일들의 무결성 대조용입니다.
