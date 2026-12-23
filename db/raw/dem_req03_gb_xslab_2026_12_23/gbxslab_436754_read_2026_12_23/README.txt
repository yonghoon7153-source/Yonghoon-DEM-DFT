판독 = tools/wad/gb_xie_slab_control.py sha256 c4cd1c36e925891b864686228c7515413d64ababa320e61353fc1d2a7d23667d
명령 = (저장소 뿌리에서) python3 tools/wad/gb_xie_slab_control.py read --dir db/raw/dem_req03_gb_xslab_2026_12_23/gbxslab_436754 --input db/inputs/dem_req03_gb_xslab_2026_12_23/run --json read.json > read_stdout.txt · rc 0 (python 3.13)
원자료 = 옆 폴더 gbxslab_436754 (회수 커밋 a6af35f84 · SHA256SUMS sha256 4631ab932e916e7cd366229586827c6ed67deab52fd97a01e912927f85386e56 · RAW_SHA256SUMS sha256 1298141e661bfa3794e6ca5b6919da279bea94eee1470ec5675e8e328f46f5b7 · COLLECT.json sha256 2dfc5377b815069cc0b6bd5858d1053ef81ad6973f461f65734b02827418e698)
규칙 (결과 전) = 결정 D-2026-12-23-dem-req03-xie-slab-control · 면마다 |W_ctrl - W_ad(저자 총에너지)| <= 0.05 J/m2
결과 = 111_0.45 통과 · 010_0.25 통과 → 설정은 맞다 (설정 점검이 걸린 까닭 = 이완 상태의 차이). 110 은 이 대조에 없다
따로 셈 = 도구를 쓰지 않고 출력의 '!' 에너지 줄과 입력의 CELL_PARAMETERS 로 다시 냈다 — 두 면 다 도구 값과 1e-6 J/m2 안에서 같다
판독 시각 2026-12-23 (클라우드 · 메인 세션) · 값은 이 폴더의 read.json 에만 있다 — 글 · 화면 · 편지에 옮기지 않는다
