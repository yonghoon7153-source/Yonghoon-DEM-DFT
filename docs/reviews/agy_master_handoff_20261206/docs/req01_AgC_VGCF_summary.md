# Ag–C / VGCF Stage 5 Mold — Draft Deliverable Package (`요청문_01`)

## Core One-Sentence Interpretation
- **English**: Under the Stage 5 Mold pressure history (`150 → 20 → 0 MPa`), adding the `1×` reference binder raises the 3-seed median apparent bilayer peak tensile stress from **`0.577` to `0.821 MPa`** (`+42%`; `s101`: `0.606 → 0.821 MPa`) while lowering the grip-referenced separation work from **`90.57` to `63.22 mJ m⁻²`** (`−30%`), because stiffer intralayer bonding concentrates cohesive fracture into a sharper crack inside the Ag–C layer just above the mechanically interlocked VGCF crown (`z = 1.50 µm`) rather than debonding the Ag–C/VGCF interface.
- **Korean**: 동일 Stage 5 Mold 압력 이력(`150 → 20 → 0 MPa`)에서 기준 바인더(`1×`) 도입은 세 시드 중앙값 기준 이중층 겉보기 최대 인장응력을 **`0.577 → 0.821 MPa`**(`+42%`)로 높이는 동시에 그립 기준 분리 일을 **`90.57 → 63.22 mJ m⁻²`**(`−30%`)로 낮추며, 이는 두 조건 모두 접합면 박리가 아니라 기계적으로 맞물린 VGCF 상단(`z = 1.50 µm`) 바로 위 Ag–C 내부에서 응집 파괴가 먼저 일어나고 바인더가 파단대를 더 얇고 취성적으로 국소화하기 때문입니다.

## Included Files
1. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.svg` — 100% editable vector figure (`1360 × 620 px`, clean Arial/Helvetica text & grouped `<g>` layers).
2. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.pdf` — Vector PDF print export of the exact SVG.
3. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.png` — High-resolution `2720 × 1240 px` raster preview.
4. `AgC_VGCF_Stage5_Mold_s101_full_curves.csv` — Full-resolution raw Stage 5 Mold `s101` curves (`8,801` none + `7,301` 1× rows; both grip and local band displacement included).
5. `AgC_VGCF_Stage5_Mold_summary_metrics.csv` — 3-seed individual + 3-seed median summary table separating apparent bilayer metrics (`A_app = 4.0 µm²`) from non-identifiable (`N/A`) intrinsic interface parameters.

## Verification Against Request Display Coordinates
- `No binder` (`n = 3`): `s101` peak = `0.6064 MPa` (`u_grip = 0.0304 µm`); 3-seed median = `0.5769 MPa`, `G_grip` median = `90.57 mJ/m²`, `G_band` median = `27.84 mJ/m²`.
- `1× binder` (`n = 3`): `s101` peak = `0.8211 MPa` (`u_grip = 0.0136 µm`); 3-seed median = `0.8211 MPa`, `G_grip` median = `63.22 mJ/m²`, `G_band` median = `22.38 mJ/m²`.
- **DFT 2-body ideal contact inputs**: `W_C/C = 0.332 J/m²`, `W_Ag/C = 0.493 J/m²`.
- **Non-identifiable intrinsic interface values**: All 6 runs fail cohesively inside Ag–C (`intralayer_AgC`), so pure Ag–C/VGCF interface `K_n`, `T_n,max`, and `G_Ic` are reported as `N/A`.
- **Binder model transparency**: `1×` denotes the Stage 5 parametric reference bond condition (not experimentally measured PVDF properties).
