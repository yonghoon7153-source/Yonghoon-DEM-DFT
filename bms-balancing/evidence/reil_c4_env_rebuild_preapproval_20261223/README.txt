REIL C4-ENV 재구축 v5 — 실행 승인을 묻기 전의 확인 (2026-12-23 · 주 세션 · 원장 §202)

이 폴더의 확인은 모두 읽기뿐이다. 재구축의 어느 단계도 아니다: precheck 0 · venv 0 · pip 명령 0 · wheel 내려받기 0 · 설치 0 · emit · check · 게이트 0 · 옛 경로 (SP0) 생성 0.
하네스와 실행기의 checks() · main() 은 부르지 않았다.

1. closure_check.py → closure_check.out.txt
   Codex 의 v5 회신 (문안 조건 CH-IF1 · CH-IF2 · 비차단 CH-N1 · CH-N2) 이 적은 제안 문구 · 확인 방법을 정정 기록의 줄과 맞춰 본다. 항목 12 · 글귀 53 · 안 맞음 0.
   글귀가 그 줄에 있는지를 기계로 볼 뿐이고, 뜻이 맞는지는 주 세션이 읽고 판단했다 (원장 §202 의 표).
2. pins_readonly.py → pins_readonly.out.txt (표준 오류 0 바이트 · rc 0)
   실행기의 운영 계획에 적힌 고정값 (보호 tree 19 · 보호 파일 18 · interpreter · deb 묶음 · dpkg -V · 원본 파일 sha · 묶음 wheel 둘 · 환경 이름 · 저장소 설정 · index 표시 · 디스크) 을 지금 값과 견준다. BAD [] = 어긋난 것 없음.
   실행기 파일을 모듈로 읽어 계획 값만 쓴다.
3. pypi_listing_check.py → pypi_listing_check.out.txt (표준 오류 0 바이트 · rc 0)
   고정한 wheel 32 개 (과학 28 + 시험 도구 4 · 10 월 목록) 가 PyPI 의 공개 목록에 같은 크기 · sha256 으로 있고, 그 판의 wheel 가운데 pip 24.0 의 태그 순서로 첫째인 것이 그 파일인지 본다. 다른 것 0 / 32 · 철회 0.
   네트워크: pypi.org 의 목록 JSON 32 건 (GET) · files.pythonhosted.org 에 HEAD 1 건. 보낸 것은 공개 꾸러미 이름과 판뿐이다. 태그 순서는 묶음 pip 24.0 wheel 의 코드를 읽어 계산했다 (pip 명령은 부르지 않음).

한계
- 모두 그 시각의 값이다. 실행 때 다시 달라질 수 있고, 그때는 precheck · S0 · S4 가 멈춘다.
- 목록이 같다는 것은 내려받기 · 설치 · 계산이 성공한다는 뜻이 아니다. 실제 PyPI 내려받기 · 실제 venv · 실제 도구 (대조기 · 프로필 · 게이트) 의 재구축 환경에서의 동작은 실행해야 안다.
- 이 컨테이너의 CPU 표시는 Intel(R) Xeon(R) Processor @ 2.10GHz · 4 개다 (요청서 v1 을 쓸 때는 2.30GHz · 2026-12-23T01:37Z 에 다시 켜짐). 요청서 v1 §4 는 CPU 를 판정 밖 기록으로 두고, 그래도 합성 계산 결과가 다르면 멈춘다고 정했다.
