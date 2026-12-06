# W_ad ⑤ — 요청문_01 패널 b 다시 그리기용 Stage 5 Mold `s101` 3D 덤프 프레임

- **원본 덤프**: `mold_none_s101_ext1p2.lammpstrj` (21프레임, `Δu_grip = 0.01 µm/frame`) 및 `mold_bind1x_s101.lammpstrj` (27프레임, `Δu_grip = 0.01 µm/frame`)
- **요청 변위 일치도**: `0.05`, `0.10`, `0.20 µm` 모두 정확 일치 (`|u_actual − u_target| = 0.0000000 µm`, 각 `frame 05 / ts 100000`, `frame 10 / ts 200000`, `frame 20 / ts 400000`).
- **기준 프레임 동봉**: `dz = z(t) − z(0)` 상·하반 분리 계산에 `frame 00 (ts = 0, u_grip = 0.0000000 µm)`이 필요하므로 조건별 `frame 00`도 참조 프레임(`reference_for_dz`)으로 함께 동봉했습니다.
- **입자 타입**: `type 1` = VGCF (120비드, 섬유 15가닥 × 8비드), `type 2` = CB (1,797입자), `type 3` = Ag (1,146입자), 합계 `3,063`입자 (단위: 좌표·반지름 `µm`, 박스 `2.0 × 2.0 µm`).

| 조건 | 구분 | 목표 `u_grip` (µm) | 프레임 (0-based) | LAMMPS `timestep` | 실제 `disp_grip_um` | `disp_band_um` | `sigma_MPa` | 파일명 | SHA-256 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `none` | `reference_for_dz` | 0.00 | 00 | 0 | 0.0000000 | 0.0000000 | 0.025611 | `s101_none_frame00_ts0_u0p00_ref.lammpstrj` | `1a356f278bb9dfc7b4e68c82640fcbddfa9529360cc11c9494faacb34fb0ad13` |
| `none` | `requested_target` | 0.05 | 05 | 100000 | 0.0500000 | 0.0134276 | 0.439722 | `s101_none_frame05_ts100000_u0p05.lammpstrj` | `85a34688eb9f128f72f6498450049619cdd1927d609461b6e41f8f9bf4069549` |
| `none` | `requested_target` | 0.10 | 10 | 200000 | 0.1000000 | 0.0285779 | 0.331441 | `s101_none_frame10_ts200000_u0p10.lammpstrj` | `33204997fe1c34f973e4412c7e722aa31d7008d373410a4b65b1aa11acaa56c9` |
| `none` | `requested_target` | 0.20 | 20 | 400000 | 0.2000000 | 0.0587213 | 0.139938 | `s101_none_frame20_ts400000_u0p20.lammpstrj` | `9d360734f64cdc8f5b4bb842cba5693d97517e1e55ad7ee90c71f54665b43d96` |
| `1x` | `reference_for_dz` | 0.00 | 00 | 0 | 0.0000000 | 0.0000000 | 0.000000 | `s101_1x_frame00_ts0_u0p00_ref.lammpstrj` | `26e607892ff40f8cf71718af863cec87e9107e39bdd526fd1e1ed662433925f8` |
| `1x` | `requested_target` | 0.05 | 05 | 100000 | 0.0500000 | 0.0166752 | 0.404927 | `s101_1x_frame05_ts100000_u0p05.lammpstrj` | `ece188de368641dc6c8b310c94c345cf160c39594bbb183975e23ba4eae4f931` |
| `1x` | `requested_target` | 0.10 | 10 | 200000 | 0.1000000 | 0.0352212 | 0.200070 | `s101_1x_frame10_ts200000_u0p10.lammpstrj` | `f542a3b17f3c898148b85631a287fce0112735bc184c741bf58b2b76ccaf622c` |
| `1x` | `requested_target` | 0.20 | 20 | 400000 | 0.2000000 | 0.0718011 | 0.076765 | `s101_1x_frame20_ts400000_u0p20.lammpstrj` | `1d5cc7d21fb732b5963659ccdc78b60d05ef2db5d2132b30e1686f86afb0680d` |
