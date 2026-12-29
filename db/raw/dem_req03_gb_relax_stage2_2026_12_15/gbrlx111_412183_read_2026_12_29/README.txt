판독 = tools/wad/gb_rigid_separation.py sha256 da43eba31b94b591346f691f9ed23bc1d9fc44697650f363d9c7a8abb2cee1a0 (12-23 판독과 같은 도구)
명령 = (저장소 뿌리에서) python3 -X utf8 -B tools/wad/gb_rigid_separation.py read --relax --dir db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_412183 --stress_dir db/raw/dem_req03_gb_stress_2026_12_23/gbstr111_436860 --json read_relax.json > read_relax_stdout.txt · rc 0 (python 3.13)
원자료 = 이완 gbrlx111_412183 (RAW_SHA256SUMS sha256 b08f127c83a6f068c2b40f527476fbf38fca7d9a81a55a2157b5bfb6fc4a5e3c) + 응력 gbstr111_436860 (회수 커밋 7df5ea921 · RAW_SHA256SUMS sha256 1c2a0fee52587e9646513e6f0a30b31366692c6c28feb8015893de36cdffde5d)
판독 시각 2026-12-29 16 시 (클라우드 · 메인 세션) · W 값은 이 폴더의 read_relax.json · read_relax_stdout.txt 에만 있다 — 글 · 화면 · 편지에 옮기지 않는다
12-23 판독과 견줌 = 분리 일은 그대로고, 못 보던 관문 하나 (R4 법선 압력) 가 채워졌다: 통과 (문턱 아래 · c 를 다시 훑을 일 없음). 못 본 관문 0 · 걸린 관문은 설정 점검 하나 그대로 (까닭 = 이완 상태의 차이 · gbxslab 대조로 확인함)
010 의 응력 (gbstr010_436861) = 같은 도구로 gbrlx010r1_433743 (입계 이완이 끝난 폴더) 에 붙여 R4 만 봤다: 통과. 010 의 판독 폴더는 010r2 (436627) 가 끝난 뒤에 따로 만든다
