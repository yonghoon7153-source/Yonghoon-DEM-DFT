/**
 * viewer3d.js - Three.js 3D Electrode Viewer for DEM Analysis
 * Uses ES module imports via importmap. Self-contained single file.
 */

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ── colour constants ──────────────────────────────────────── */
const COL = {
  AM_P: 0x222222, AM_S: 0x888888, SE: 0xf5e6a3,
  SE_TOP_REACH: 0x34d399, SE_NON_REACH: 0xf87171,
  SE_BOTTOM: 0xfbbf24, SE_TOP: 0x22d3ee,
  PATH: 0xffd700, BG: 0xf5f5f5,
  MESH: 0x4f9bff,          // bright blue — compaction plate
  ATOMS_ONLY: 0xe8e8e8,    // near-white, still contrasts #f5f5f5 bg (process view)
  DIM: 0xe5e7eb,           // background colour for non-highlighted particles
};
const OPA = { SE: 0.85, MESH: 0.55 };

/* matplotlib 'hot' colormap (black→red→yellow→white) for the SE plastic-strain Σdg field. */
function hotColor(t, c) {
  t = Math.max(0, Math.min(1, t));
  let r, g, b;
  if (t < 0.365) { r = t / 0.365; g = 0; b = 0; }
  else if (t < 0.746) { r = 1; g = (t - 0.365) / 0.381; b = 0; }
  else { r = 1; g = 1; b = (t - 0.746) / 0.254; }
  c.setRGB(r, g, b); return c;
}

/* View-mode colour palettes — Auerbach + Lawn 1998 fracture stages.
 * Mapped to ColorBrewer YlOrRd 5-class (sequential), which is the
 * standard academic palette for ordered-severity scalar data: pale
 * gold → amber → warm red → deep crimson reads as monotonically
 * increasing damage even in grayscale prints. */
const STAGE_COL = {
  intact:        0xd9d9d9,   // neutral light grey
  microcrack:    0xffeda0,   // pale gold
  multicrack:    0xfeb24c,   // amber
  fragmentation: 0xf03b20,   // warm vermillion
  pulverization: 0x800026,   // deep crimson
};
const STAGE_RANK = { intact: 0, microcrack: 1, multicrack: 2,
                      fragmentation: 3, pulverization: 4 };

function jetColor(t) {
  // t ∈ [0,1] → blue→cyan→green→yellow→red
  const r = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * t - 3)));
  const g = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * t - 2)));
  const b = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * t - 1)));
  return (Math.round(r * 255) << 16) | (Math.round(g * 255) << 8) | Math.round(b * 255);
}
/* ★ 2026-10-03 (Codex r_int 1단계 RINT-03 · 1저자 비준 G1) — 입자별 전류 je · jb 의 **정의 표지**.
 * per_particle_current 는 입자 번호(pid)가 같은 셀의 |J_z| 평균이다.  옛 정의는 AM 자리를 덮은 탄소·첨가제
 * 셀(스탬프가 pid 를 남긴다)의 전류까지 AM 몫에 넣었다 (계면 항과 무관 — r 를 꺼도).  v2 = 최종 상이 AM
 * (sid 1·2) 인 셀만.  payload step3.je_definition 이 없으면 옛 정의로 만든 것이다 — 같은 이름 je 가 정의
 * 둘을 가지므로 화면이 말한다.  ⚠ 상수는 step3_sigma.PER_PARTICLE_CURRENT_DEF 와 같은 글자 (시험이 강제). */
const JE_DEF_V2 = 'am-final-sid-v2';
function jeEscH(v) {   // payload 문자열을 innerHTML 에 넣기 전 이스케이프 (정규식엔 따옴표 글자 대신 \u 코드)
  return String(v).replace(/[&<>\u0022\u0027]/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '\u0022': '&quot;', '\u0027': '&#39;' })[c]);
}
function jeDefNote(s3, plain) {
  if (!s3 || !Object.keys(s3).length) return '';           // STEP3 자체가 없으면 je 도 없다 — 표지 없음
  const d = s3.je_definition;
  let t;
  if (d === JE_DEF_V2) t = 'je 정의 = AM 셀만 평균 (최종 상 sid 1·2 · ' + JE_DEF_V2 + ' · RINT-03)';
  else if (d === undefined || d === null) t = '⚠ je 옛 정의 — AM 자리를 덮은 탄소·첨가제 셀 전류가 AM 몫에 섞였을 수 있음 (RINT-03) · payload 재생성 권장';
  else t = '⚠ 알 수 없는 je 정의 "' + String(d) + '" — 해석 보류 (RINT-03)';
  if (plain) return t;
  return '<div style="margin-top:3px;color:#9ca3af;font-size:10.5px">' + jeEscH(t) + '</div>';
}
function jeDefMismatch(sA, sB) {
  // 비교 모드 — A/B 의 je 정의가 다르면 같은 색 문법이라도 다른 양이다 (옛 ↔ v2 포함).
  const has = (s) => !!s && Object.keys(s).length > 0;     // 한쪽에 STEP3 가 없으면 비교할 je 가 없다
  if (!has(sA) || !has(sB)) return '';
  const a = sA.je_definition || null, b = sB.je_definition || null;
  if (a === b) return '';
  return '<div style="margin-top:2px;color:#f59e0b;font-size:10.5px">⚠ A/B 의 je 정의가 다름 ('
    + jeEscH(a || '옛 정의') + ' ↔ ' + jeEscH(b || '옛 정의') + ') — 패턴 비교 불가 · 옛 쪽 payload 재생성 (RINT-03)</div>';
}
/* ★ 2026-10-03 (Codex r_int 1단계 RINT-04 · G1-3) — Joule 지도는 **bulk 셀 J²/σ 만** 이다.  계면 I²R (r_int 를 켠
 * 침대에서는 소산의 대부분일 수 있다 — 두 슬래브 탐침 95 %) 과 판 결합 간선은 지도 밖이다.  총 발열 hotspot 으로
 * 읽지 않게 범위 · 지도 밖 계면 몫을 말한다.  옛 payload (scope 없음) = 같은 bulk 지도지만 표지가 없다. */
function jouleScopeNote(s3) {
  const j = s3 && s3.joule;
  if (!j) return '';
  let t;
  if (j.scope === 'bulk_only') {
    const sh = Number(j.interface_share_outside_map);
    t = 'bulk 셀 발열만 (q=J²/σ) — 계면 I²R · 판 결합은 지도 밖'
      + (isFinite(sh) && sh > 0 ? ' · 지도 밖 계면 몫 ' + (100 * sh).toFixed(0) + '%' : '')
      + ' · 총 발열 hotspot 으로 읽지 말 것 (RINT-04)';
  } else if (j.scope === undefined || j.scope === null) {
    t = '⚠ 옛 payload — 범위 표지 없음 (bulk 셀 발열만 · 계면 I²R 미포함 · RINT-04)';
  } else {
    t = '⚠ 알 수 없는 Joule 범위 "' + String(j.scope) + '" — 해석 보류 (RINT-04)';
  }
  return '<div style="margin-top:3px;color:#fbbf24;font-size:10.5px">' + jeEscH(t) + '</div>';
}
/* ★ 2026-10-03 (RINT-05 · G1-3) — r_int 를 켠 침대에서는 STEP4 반응 솔브를 끈다 (반응 솔브는 계면 막을 받지 않는다 =
 * 막 없는 반응수송 · 다른 scope).  데이터가 없는 이유를 화면이 말한다. */
function rxnScopeNote(s3) {
  const rx = s3 && s3.rxn;
  if (!rx || rx.status !== 'disabled') return '';
  return '<div style="margin-top:3px;color:#fbbf24;font-size:10.5px">⚠ 반응 솔브 꺼짐 — '
    + jeEscH(rx.reason || 'r_int ON (RINT-05)') + '</div>';
}
/* ★ 2026-10-05 (Codex RGL-01 · P1) — 집전체 기하 (component `collector_geom`) 는 보조 σ_e 솔브 둘 (wetted · bare) 의 차다.
 * 둘 다 수렴해야 R_geom · jb 가 게시된다 (producer · check_arm · 판정기 공용 계약 = run_contract.COMPONENT_RESULT).
 * 미수렴이면 R_geom = null · jb 없음 · 상태 unconverged (축퇴면 failed) — 화면이 그 이유를 말하고 null 을 0 으로 그리지
 * 않는다 (옛 범례는 Number(null) = 0 → "0.00e+0" 을 그렸다).  보조 수렴 3필드가 없는 payload = R_geom 이 수렴 확인 없이
 * 게시된 옛 세대.  ⚠ 키 이름은 producer 와 같은 글자 (시험이 강제). */
const COLLECTOR_CONV_KEYS = ['wetted_cg_info', 'wetted_unconverged', 'wetted_cg_resid',
                             'bare_cg_info', 'bare_unconverged', 'bare_cg_resid'];
function rGeomText(s3) {
  const v = ((s3 && s3.collector_geometric) || {}).R_geom_ohm_cm2;
  return (v === null || v === undefined || v === '' || !isFinite(Number(v))) ? '—' : Number(v).toExponential(2);
}
function collectorGeomNote(s3, plain) {
  if (!s3) return '';
  const cg = s3.collector_geometric;
  const comp = ((s3.manifest || {}).components || {}).collector_geom || {};
  const st = comp.status;
  if (!cg && (st === undefined || st === null || st === 'disabled')) return '';   // 집전체 기하를 안 돌렸다 (--no-collector 등)
  let t;
  if (st === 'unconverged') {
    t = '⚠ 집전체 기하 (collector_geom) 미수렴 — 보조 솔브 (wetted · bare) 가 수렴 계약을 못 채워 R_geom · jb 미게시 (RGL-01)'
      + (comp.reason ? ' · ' + comp.reason : '');
  } else if (st === 'failed') {
    t = '⚠ 집전체 기하 (collector_geom) 실패 — ' + (comp.reason || 'solve degenerate') + ' · R_geom 없음';
  } else if (cg && !COLLECTOR_CONV_KEYS.every(k => Object.prototype.hasOwnProperty.call(cg, k))) {
    t = '⚠ 옛 payload — 보조 솔브 (wetted · bare) 수렴 기록 없음 · R_geom 은 수렴 확인 없이 게시된 값 (RGL-01) · payload 재생성 권장';
  } else if (cg && rGeomText(s3) === '—') {
    t = '⚠ R_geom 없음 (collector_geom 상태 ' + (st || '기록 없음') + ')';
  } else {
    return '';
  }
  if (plain) return t;
  return '<div style="margin-top:3px;color:#fbbf24;font-size:10.5px">' + jeEscH(t) + '</div>';
}
function rygColor(t) {
  // t ∈ [0,1] → red→yellow→green (for coverage low→high)
  if (t < 0.5) {
    const u = t * 2;
    return (255 << 16) | (Math.round(u * 255) << 8) | 0;
  }
  const u = (t - 0.5) * 2;
  return (Math.round((1 - u) * 255) << 16) | (255 << 8) | 0;
}

/* Coolwarm (blue → white → red) sequential colormap — academic
 * standard for ordered scalar fields.  Anchors:
 *   t = 0.0  →  rgb(59, 76, 192)    deep blue
 *   t = 0.5  →  rgb(221, 221, 221)  near-white
 *   t = 1.0  →  rgb(180,  4,  38)   deep red
 * Linear interpolation in each half. */
function coolwarmColor(t) {
  t = Math.max(0, Math.min(1, t));
  let r, g, b;
  if (t < 0.5) {
    const u = t * 2;
    r = Math.round(59  + (221 - 59 ) * u);
    g = Math.round(76  + (221 - 76 ) * u);
    b = Math.round(192 + (221 - 192) * u);
  } else {
    const u = (t - 0.5) * 2;
    r = Math.round(221 + (180 - 221) * u);
    g = Math.round(221 + (4   - 221) * u);
    b = Math.round(221 + (38  - 221) * u);
  }
  return (r << 16) | (g << 8) | b;
}

/* ColorBrewer RdBu_r 11-stop diverging (blue -> pure white at t=0.50 -> deep red).
 * Used by Figure 5a wiring diverging mode (white = SBE median 1.00). */
const _RDBU_R = [
  [0.00, 0x05, 0x30, 0x61], [0.10, 0x21, 0x66, 0xac], [0.20, 0x43, 0x93, 0xc3],
  [0.30, 0x92, 0xc5, 0xde], [0.40, 0xd1, 0xe5, 0xf0], [0.50, 0xff, 0xff, 0xff],
  [0.60, 0xfd, 0xdb, 0xc7], [0.70, 0xf4, 0xa5, 0x82], [0.80, 0xd6, 0x60, 0x4d],
  [0.90, 0xb2, 0x18, 0x2b], [1.00, 0x67, 0x00, 0x1f],
];
function rdbuRColor(t) {
  t = Math.max(0, Math.min(1, t));
  for (let i = 0; i < _RDBU_R.length - 1; i++) {
    const a = _RDBU_R[i], b = _RDBU_R[i + 1];
    if (t <= b[0]) {
      const u = (t - a[0]) / (b[0] - a[0]);
      const r = Math.round(a[1] + (b[1] - a[1]) * u);
      const g = Math.round(a[2] + (b[2] - a[2]) * u);
      const bl = Math.round(a[3] + (b[3] - a[3]) * u);
      return (r << 16) | (g << 8) | bl;
    }
  }
  const last = _RDBU_R[_RDBU_R.length - 1];
  return (last[1] << 16) | (last[2] << 8) | last[3];
}

/* ColorBrewer RdYlGn 5-class diverging — muted "red/yellow/green"
 * with proper academic anchors. Continuous interpolation between
 * the 5 anchor points so the legend can show 0/50/100 % swatches
 * but per-particle colours fall on the smooth gradient.  Used by
 * the Coverage Heat (AM) view in place of the saturated RGB
 * primaries that read as a traffic-light. */
const _RDYLGN = [
  [0.00, 0xd7, 0x19, 0x1c],
  [0.25, 0xfd, 0xae, 0x61],
  [0.50, 0xff, 0xff, 0xbf],
  [0.75, 0xa6, 0xd9, 0x6a],
  [1.00, 0x1a, 0x96, 0x41],
];
function rdylgnColor(t) {
  t = Math.max(0, Math.min(1, t));
  for (let i = 0; i < _RDYLGN.length - 1; i++) {
    const a = _RDYLGN[i], b = _RDYLGN[i + 1];
    if (t <= b[0]) {
      const u = (t - a[0]) / (b[0] - a[0]);
      const r = Math.round(a[1] + (b[1] - a[1]) * u);
      const g = Math.round(a[2] + (b[2] - a[2]) * u);
      const bl = Math.round(a[3] + (b[3] - a[3]) * u);
      return (r << 16) | (g << 8) | bl;
    }
  }
  const last = _RDYLGN[_RDYLGN.length - 1];
  return (last[1] << 16) | (last[2] << 8) | last[3];
}
/* COMSOL-style coolwarm (blue → white → red) colormap.
 * t ∈ [0,1].  Anchors:
 *   t = 0.0  →  (59, 76, 192)   deep blue
 *   t = 0.5  →  (221, 221, 221) near-white
 *   t = 1.0  →  (180,  4,  38)  deep red
 * Linear interpolation in each half. */
/* ── STEP4-v2 동역학 필드 렌더 (step4_dyn.py --viz-out JSON) ──
 * st4_soc : 입자별 반경방향 SOC(코어-셸)를 시간·깊이(peel) 슬라이더로 —
 *           구형 1D 확산이라 각도방향은 균일(동심 링), 단면 뷰와 조합하면
 *           연차보고서식 입자 내부 그라데이션 단면이 됨.
 * st4_face: BV 면별 반응전류 i/ī(RELATIVE, v1 jrxn 규약)를 복셀큐브 필드로 —
 *           같은 입자 표면 안에서도 접촉 기하에 따른 비균일 얼룩이 보임. */
/* st4 viz 파일 열기/교체 — 로드된 상태에서도 다른 파일로 바꿀 수 있게 (구버전 자동로드 덮어쓰기).
   버튼 id `${btnId}`를 legend에 두고 이 함수로 배선.  성공 시 state.st4 교체 + 서버 저장 + 재렌더. */
function wireSt4Picker(state, btnId, mode) {
  const btn = document.getElementById(btnId);
  if (!btn) return;
  btn.onclick = () => {
    const inp = document.createElement('input');
    inp.type = 'file'; inp.accept = '.json,application/json'; inp.style.display = 'none';
    document.body.appendChild(inp);
    inp.onchange = (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) { inp.remove(); return; }
      const rd = new FileReader();
      rd.onload = () => {
        let obj;
        try { obj = JSON.parse(rd.result); } catch (err) { alert('step4_viz JSON 파싱 실패: ' + err); inp.remove(); return; }
        if (!obj || obj.kind !== 'step4_viz') { alert('step4_viz 형식이 아니에요 (kind=' + (obj && obj.kind) + ')'); inp.remove(); return; }
        state.st4 = obj;
        state._st4SrcName = (f.name || '').replace(/\.json$/i, '');   // 📂로 부른 파일명 = 다운로드 이름의 정체 (payload 케이스보다 우선)
        if (state._st4Url) fetch(state._st4Url, { method: 'POST',
          headers: { 'Content-Type': 'application/json' }, body: rd.result })
          .then(r => { if (r && r.ok) console.log('st4 viz 서버 저장(교체)됨'); }).catch(() => {});
        inp.remove();
        applyViewMode(state, mode);
      };
      rd.onerror = () => { alert('step4_viz 파일 읽기 실패'); inp.remove(); };
      rd.readAsText(f);
    };
    inp.click();
  };
}

/* ★poly/SC 전기화학 분리 (bimodal) 표기 — viz json의 am_electro_split (없으면 빈 문자열).
   라벨은 R_int 표기와 같은 지점들(타이틀·푸터·GIF·φ헤더·CSV)에, 태그는 파일명에
   (rint '무태그 덮어쓰기' 교훈 — split 런과 baseline 런의 산출물이 섞이면 안 됨). */
function _ppLab(st) {
  const s = st && st.am_electro_split; if (!s) return '';
  const d = s.d_s_poly != null ? `D_s ${s.d_s_poly}/${s.d_s_sc}` : '';
  const i = s.i0_poly != null ? `i0 ${s.i0_poly}/${s.i0_sc}` : '';
  return ` · poly/SC ${[d, i].filter(Boolean).join(' ')}`;
}
// ★수렴품질 배지 (저율 완화-수용 투명화): worst 전류수지 상대오차 % + 완화배수.  고율(완화×1)은 생략.
function _convLab(st) {
  const c = st && st.conv;
  if (!c || !(c.rate_relax > 1)) return '';
  const pct = (c.worst_resid || 0) * 100;
  const tag = pct < 0.5 ? '良' : (pct < 1.0 ? '주의' : '한계');
  return `  ·  수렴 전류수지 ${pct.toFixed(2)}% [${tag}] (저율완화×${c.rate_relax})`;
}
function _ppTag(st) {
  const s = st && st.am_electro_split; if (!s) return '';
  const c = v => String(v).replace(/[^0-9eE.+-]/g, '');
  return (s.d_s_poly != null ? `_dsP${c(s.d_s_poly)}S${c(s.d_s_sc)}` : '')
       + (s.i0_poly != null ? `_i0P${c(s.i0_poly)}S${c(s.i0_sc)}` : '');
}

/* 방전곡선 다운로드 — viz json의 curve(전 스텝 V/x̄/η/Q)를 V vs 면적용량으로 그려 PNG(고해상)+CSV.
   면적용량 = x̄→SOC창% × areal(field_scale 자동산출 or c_max 추정).  버튼 id로 배선. */
function wireVProfileDownload(state, btnId) {
  const btn = document.getElementById(btnId);
  if (!btn) return;
  btn.onclick = () => {
    const st = state.st4, cu = st && st.curve;
    if (!cu || !cu.V || !cu.V.length) { alert('이 viz엔 곡선 데이터가 없어요 — 최신 step4_dyn(--viz-out)로 재생성 필요'); return; }
    const x0 = st.x0, x100 = st.x100, win = Math.abs(x100 - x0);
    // 면적용량: payload field_scale 있으면 그 값, 없으면 Chen2020 c_max로 추정 (단위 정합만)
    const mm = (state.data && state.data.mpm_metrics) || {};
    const s3 = mm.step3 || {};
    const ar = ((s3.field_scale_e || {}).areal_capacity_mAh_cm2)
      || (st.c_max_mol_m3 ? 96485 * st.c_max_mol_m3 * win / 3.6e6 * 0.00307 / 0.00307 * 3.1 / 3.1 : 0);  // fallback 대략
    const useCap = ar > 0;
    // 충전은 x̄가 x100→x0로 감소 → '충전된 용량' = (x100−x̄); 방전은 (x̄−x0).  이걸 안 가르면
    // 충전 곡선이 좌우 반전(4.25V 플래토가 왼쪽)으로 그려짐.
    const qOf = x => (st.charge ? ((st.x100 ?? x100) - x) : (x - x0));
    const xs = cu.x_mean.map(x => useCap ? qOf(x) / win * ar : 100 * qOf(x) / win);
    // 과전압 분해 (신형 viz만: I_A+eta_diff_mV 필요 — 구형 json은 V-곡선 단일 패널 유지)
    const hasD = !!(cu.I_A && cu.eta_diff_mV);
    let eo = null, ek = null, ed = null, er = null;
    if (hasD) {
      const iAbs = cu.I_A.map(v => Math.max(Math.abs(v), 1e-30));
      eo = iAbs.map((I, i) => (Math.abs(cu.Q_ohm_e_W[i]) + Math.abs(cu.Q_ohm_i_W[i])) / I * 1e3);  // mV
      ek = cu.eta_kin_mV; ed = cu.eta_diff_mV;
      if ((cu.Q_rint_W || []).some(q => Math.abs(q) > 0))
        er = iAbs.map((I, i) => Math.abs(cu.Q_rint_W[i]) / I * 1e3);
    }
    // 고해상 캔버스 직접 렌더 (분해 패널 있으면 2단)
    const W = 1200, H = hasD ? 1180 : 780, mL = 130, mR = 40, mT = 50;
    const b1 = hasD ? 620 : H - 90;                     // V-패널 바닥
    const t2 = 690, b2 = H - 90;                        // 분해 패널 (hasD일 때만 사용)
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const g = cv.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, W, H);
    const V = cu.V_terminal || cu.V;                     // 단자전압 = 실측 대응
    // OCV(x̄) 기준선 = V_term − 충전부호×Σ|η| = U(x̄) 평형전압 (과전압 분해가 있을 때만).
    //   충전은 V_term = OCV + Σ|η| → OCV = V_term − Σ|η|; 방전은 반대 부호.  두 선의 간격 = 총 과전압.
    const ocv = hasD ? V.map((v, i) => v - (st.charge ? 1 : -1)
                        * (Math.max(eo[i] || 0, 0) + Math.max(ek[i] || 0, 0)
                           + Math.max(ed[i] || 0, 0) + (er ? Math.max(er[i], 0) : 0)) / 1000) : null;
    const _vAll = ocv ? V.concat(ocv) : V;
    const vlo = Math.min(..._vAll), vhi = Math.max(..._vAll), xlo = Math.min(...xs), xhi = Math.max(...xs, xlo + 1e-9);
    const PX = x => mL + (x - xlo) / (xhi - xlo) * (W - mL - mR), PY = v => mT + (1 - (v - vlo) / (vhi - vlo)) * (b1 - mT);
    g.strokeStyle = '#d1d5db'; g.lineWidth = 1.5; g.strokeRect(mL, mT, W - mL - mR, b1 - mT);
    g.strokeStyle = '#f1f3f5'; g.lineWidth = 1;
    for (let i = 1; i < 5; i++) { const gy = mT + (b1 - mT) * i / 5; g.beginPath(); g.moveTo(mL, gy); g.lineTo(W - mR, gy); g.stroke(); }
    if (ocv) {                                           // OCV 평형 기준선 (점선) — V_term 아래(충전)/위(방전)
      g.strokeStyle = '#374151'; g.setLineDash([8, 5]); g.lineWidth = 1.8; g.beginPath();
      ocv.forEach((v, i) => { const x = PX(xs[i]), y = PY(v); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
      g.setLineDash([]);
      g.fillStyle = '#374151'; g.font = 'bold 15px sans-serif'; g.textAlign = 'left';
      g.fillText('- - OCV  U(x̄) 평형 (간격 = 총 과전압)', mL + 12, mT + 22);
    }
    g.strokeStyle = st.charge ? '#d97706' : '#1f6fb2'; g.lineWidth = 3; g.beginPath();
    V.forEach((v, i) => { const x = PX(xs[i]), y = PY(v); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
    g.fillStyle = '#111'; g.font = '22px sans-serif'; g.textAlign = 'center';
    g.save(); g.translate(38, mT + (b1 - mT) / 2); g.rotate(-Math.PI / 2);
    g.fillText('Terminal voltage (V vs Li/Li⁺)', 0, 0); g.restore();
    g.font = '16px sans-serif'; g.textAlign = 'right';
    for (let i = 0; i <= 5; i++) { const v = vlo + (vhi - vlo) * i / 5; g.fillText(v.toFixed(2), mL - 8, PY(v) + 5); }
    if (hasD) {
      // ── 과전압 분해 패널: η_ohm(e+i) / η_kin / η_diff (+η_rint) vs 같은 x축 ──
      const series = [[eo, '#8a5cf6', 'η_ohm (e+i)'], [ek, '#e8871e', 'η_kin'], [ed, '#2a9d8f', 'η_diff']];
      if (er) series.push([er, '#6b7280', 'η_Rint']);
      const ehi = Math.max(...series.flatMap(s => s[0]).filter(v => isFinite(v)), 1e-9) * 1.06;
      const PY2 = v => t2 + (1 - v / ehi) * (b2 - t2);
      g.strokeStyle = '#d1d5db'; g.lineWidth = 1.5; g.strokeRect(mL, t2, W - mL - mR, b2 - t2);
      g.strokeStyle = '#f1f3f5'; g.lineWidth = 1;
      for (let i = 1; i < 4; i++) { const gy = t2 + (b2 - t2) * i / 4; g.beginPath(); g.moveTo(mL, gy); g.lineTo(W - mR, gy); g.stroke(); }
      series.forEach(([ys, c]) => {
        g.strokeStyle = c; g.lineWidth = 2.5; g.beginPath();
        ys.forEach((v, i) => { const x = PX(xs[i]), y = PY2(Math.max(v, 0)); i ? g.lineTo(x, y) : g.moveTo(x, y); });
        g.stroke();
      });
      g.font = '16px sans-serif'; g.fillStyle = '#111'; g.textAlign = 'right';
      for (let i = 0; i <= 4; i++) { const v = ehi * i / 4; g.fillText(v.toFixed(0), mL - 8, PY2(v) + 5); }
      g.save(); g.translate(38, t2 + (b2 - t2) / 2); g.rotate(-Math.PI / 2);
      g.textAlign = 'center'; g.font = '20px sans-serif'; g.fillText('Overpotential (mV)', 0, 0); g.restore();
      g.textAlign = 'left'; g.font = 'bold 15px sans-serif';
      let lx = mL + 14;
      series.forEach(([, c, lab]) => {
        g.strokeStyle = c; g.lineWidth = 3; g.beginPath(); g.moveTo(lx, t2 + 18); g.lineTo(lx + 26, t2 + 18); g.stroke();
        g.fillStyle = '#111'; g.fillText(lab, lx + 32, t2 + 23); lx += 32 + g.measureText(lab).width + 26;
      });
    }
    const xAxisY = hasD ? b2 : b1;
    g.fillStyle = '#111'; g.font = '22px sans-serif'; g.textAlign = 'center';
    g.fillText(useCap ? (st.charge ? 'Charged capacity (mAh cm⁻²)' : 'Delivered capacity (mAh cm⁻²)')
               : (st.charge ? 'Charged SOC window (%)' : 'SOC window (%)'), mL + (W - mL - mR) / 2, H - 30);
    g.font = '16px sans-serif';
    for (let i = 0; i <= 5; i++) { const x = xlo + (xhi - xlo) * i / 5; g.fillText(x.toFixed(useCap ? 2 : 0), PX(x), xAxisY + 24); }
    g.textAlign = 'left'; g.font = 'bold 18px sans-serif';
    g.fillText(`STEP4-v2 ${st.charge ? '충전' : '방전'} ${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? ` · R_int(셀 단자) ${st.r_int_ohm_cm2}Ω·cm²` : ''}${_ppLab(st)}  (${(state.data && state.data.case) || ''})${hasD ? '  ·  과전압 분해' : ''}${_convLab(st)}`, mL, mT - 18);
    const dl = (url, fn) => { const a = document.createElement('a'); a.href = url; a.download = fn; document.body.appendChild(a); a.click(); a.remove(); };
    const _cn = String(state._st4SrcName || (state.data && state.data.case) || '').replace(/[^A-Za-z0-9._-]/g, '').slice(0, 48);
    const base = `step4_${st.charge ? 'charge' : 'discharge'}_${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? '_rint' + st.r_int_ohm_cm2 : ''}${_ppTag(st)}${_cn ? '_' + _cn : ''}`;
    dl(cv.toDataURL('image/png'), base + '.png');
    // CSV (전 스텝 원자료 — 분해 컬럼은 신형 viz만 채워짐)
    const hdr = 'step,t_s,V,V_terminal,x_mean,soc_window_pct,delivered_mAh_cm2,eta_kin_mV,eta_diff_mV,eta_ohm_mV,I_A,Q_ohm_e_W,Q_ohm_i_W,Q_ct_W,Q_rint_W';
    const rows = cu.V.map((v, i) => [i + 1, cu.t_s[i], v, cu.V_terminal[i], cu.x_mean[i],
      (100 * qOf(cu.x_mean[i]) / win).toFixed(3), useCap ? xs[i].toFixed(4) : '',
      cu.eta_kin_mV[i], hasD ? cu.eta_diff_mV[i] : '', hasD ? eo[i].toFixed(2) : '',
      hasD ? cu.I_A[i] : '', cu.Q_ohm_e_W[i], cu.Q_ohm_i_W[i], cu.Q_ct_W[i],
      (cu.Q_rint_W || [])[i] != null ? cu.Q_rint_W[i] : ''].join(','));
    dl(URL.createObjectURL(new Blob([hdr + '\n' + rows.join('\n')], { type: 'text/csv' })), base + '.csv');
  };
}

function renderSt4Soc(state) {
  const st = state.st4;
  const parts = [];
  ['AM_P', 'AM_S'].forEach(t => {
    const m = state.meshes[t];
    if (m) { m.visible = false; parts.push(...m.userData.particles); }
  });
  if (!parts.length) { setLegend(state, '<i>AM 입자가 없어요.</i>'); return; }
  const geo = new THREE.SphereGeometry(1, 24, 24);
  const mat = new THREE.MeshPhongMaterial({ color: 0xffffff });
  const mesh = new THREE.InstancedMesh(geo, mat, parts.length);
  state.st4Group = mesh;
  state.scene.add(mesh);
  const nChk = st.t_s.length, nr = st.nr;
  const lo = Math.min(st.x0, st.x100), hi = Math.max(st.x0, st.x100);
  const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  setLegend(state,
    `<b>🔋 STEP4-v2 — 입자 SOC 코어-셸</b>${st.test_only ? ' <span style="color:#f59e0b">⚠TEST-ONLY OCP</span>' : ''}
     <button id="st4-soc-curve" title="방전곡선 V vs 용량 PNG+CSV 저장" style="float:right;margin-left:5px;background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 7px;cursor:pointer;font-size:11px">📈 곡선</button><button id="st4-soc-swap" title="다른 step4_viz.json으로 교체 (구버전 자동로드 덮어쓰기)" style="float:right;background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 7px;cursor:pointer;font-size:11px">📂 교체</button>
     <div style="margin-top:3px">시점: <span id="st4-tlab" style="color:#e4e6f0"></span></div>
     <input type="range" id="st4-t" min="0" max="${nChk - 1}" value="${nChk - 1}" style="width:100%">
     <div style="display:flex;gap:6px;align-items:center;margin:3px 0;flex-wrap:wrap">
       <button id="st4-play" title="재생/정지" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">▶</button>
       <select id="st4-fps" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;font-size:11.5px;padding:1px 3px">
         <option value="2" selected>2 fps</option><option value="4">4 fps</option><option value="8">8 fps</option></select>
       <button id="st4-frames" title="체크포인트별 PNG 일괄 저장 — SI 무비(GIF/MP4) 조립용 프레임 시퀀스" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">🎞</button>
       <button id="st4-gif" title="전체 시간전개를 GIF 한 장으로 다운로드 (3D SOC geometry)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">🎬</button>
       <select id="st4-gifsub" title="GIF 부드러움 — 체크포인트 사이 보간 프레임 배수 (높을수록 부드럽지만 용량↑)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;font-size:11.5px;padding:1px 3px"><option value="1">×1</option><option value="3" selected>×3</option><option value="6">×6</option></select>
       <input id="st4-giflabel" placeholder="라벨" title="다운로드 파일명에 붙일 라벨(선택) — 예: SBE, DBE.  같은 payload에서 여러 GIF 구분용" style="width:56px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:5px;font-size:11px;padding:1px 5px">
     </div>
     <div>깊이(peel) r/R = <span id="st4-dlab" style="color:#e4e6f0">100</span>% — 줄이면 껍질을 벗겨 내부 셸</div>
     <input type="range" id="st4-d" min="5" max="100" value="100" style="width:100%">
     <label style="display:block;margin-top:4px;font-size:11px;color:#e5e7eb;cursor:pointer" title="색을 현재 프레임의 p5–p95로 정규화 — 입자간·코어-셸 미세 편차 증폭 (절대 비교는 끄기; 저율/초반엔 편차가 창의 몇 %라 절대 스케일에선 균일해 보이는 게 정상 물리)">
       <input type="checkbox" id="st4-dyn"> 동적 스케일 (프레임 p5–p95 — 편차 증폭)</label>
     <div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${stops.join(',')})"></div>
     <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span id="st4-clo"></span><span id="st4-chi"></span></div>
     <div style="margin-top:3px;color:#9ca3af;font-size:10.5px">구형 1D 확산(입자당 ${nr}셸) — 각도방향 균일(동심 코어-셸).
     겉이 먼저 차는 shrinking-core가 시간축으로 보임.  "단면 뷰" 체크와 조합 → 내부 링 단면.
     ${st.c_rate}C · ${st.charge ? '충전' : '방전'}${st.r_int_ohm_cm2 > 0 ? ` · R_int(셀 단자) ${st.r_int_ohm_cm2}Ω·cm²` : ''}${_ppLab(st)} · I_1C=${Number(st.i_1c_a).toExponential(2)} A</div>`);
  const tS = document.getElementById('st4-t'), dS = document.getElementById('st4-d');
  const dynCb = document.getElementById('st4-dyn');
  const _xlab = v => `x=${v.toFixed(3)}${st.c_max_mol_m3 ? ' (' + (v * st.c_max_mol_m3 / 1000).toFixed(1) + ' mmol/cm³)' : ''}`;
  // tf: 실수 프레임 (재생 시 체크포인트 사이 선형 보간 — 셸 SOC는 매끄러운 상태변수라 정직)
  const upd = (tf) => {
    const tfv = (typeof tf === 'number') ? Math.max(0, Math.min(nChk - 1, tf)) : +tS.value;
    const t0 = Math.floor(tfv), t1 = Math.min(nChk - 1, t0 + 1), fr = tfv - t0;
    const dp = +dS.value / 100;
    document.getElementById('st4-tlab').textContent =
      `t=${((1 - fr) * st.t_s[t0] + fr * st.t_s[t1]).toFixed(1)}s · x̄=${((1 - fr) * st.x_mean[t0] + fr * st.x_mean[t1]).toFixed(4)}`;
    document.getElementById('st4-dlab').textContent = Math.round(dp * 100);
    const sh0 = st.x_shell[t0], sh1 = st.x_shell[t1];
    const kSh = Math.max(0, Math.min(nr - 1, Math.ceil(dp * nr) - 1));
    // 색 스케일: 절대(전체 창 — 물리 비교) vs 동적(현재 프레임 p5–p95 — 편차 증폭)
    let cLo = lo, cHi = hi;
    if (dynCb && dynCb.checked) {
      const vals = [];
      parts.forEach(p => {
        const r0 = sh0[p.id], r1 = sh1[p.id];
        if (r0 && r1) vals.push((1 - fr) * r0[kSh] + fr * r1[kSh]);
      });
      if (vals.length > 4) {
        vals.sort((x, y) => x - y);
        cLo = vals[Math.floor(0.05 * (vals.length - 1))];
        cHi = vals[Math.floor(0.95 * (vals.length - 1))];
        if (cHi - cLo < 1e-6) { cLo -= 5e-7; cHi += 5e-7; }  // 완전 균일 프레임 가드
      }
    }
    const eLo = document.getElementById('st4-clo'), eHi = document.getElementById('st4-chi');
    if (eLo) eLo.textContent = _xlab(cLo) + ((dynCb && dynCb.checked) ? ' (p5)' : ' 탈리튬');
    if (eHi) eHi.textContent = _xlab(cHi) + ((dynCb && dynCb.checked) ? ' (p95)' : ' 리튬↑');
    const dummy = new THREE.Object3D();
    const col = new THREE.Color();
    parts.forEach((p, i) => {
      dummy.position.set(p.x, p.z, p.y);
      dummy.scale.setScalar(p.r * dp);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      const r0 = sh0[p.id], r1 = sh1[p.id];
      const xs = (r0 && r1) ? (1 - fr) * r0[kSh] + fr * r1[kSh] : cLo;
      const tt = Math.max(0, Math.min(1, (xs - cLo) / Math.max(cHi - cLo, 1e-9)));
      mesh.setColorAt(i, col.setHex(jetColor(tt)));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  };
  tS.oninput = upd;
  dS.oninput = upd;
  if (dynCb) dynCb.onchange = upd;
  wireSt4Picker(state, 'st4-soc-swap', 'st4_soc');           // 📂 교체 버튼 배선
  wireVProfileDownload(state, 'st4-soc-curve');
  upd();
  // ── ▶ SOC 애니메이션 (자동 재생) + 🎞 프레임 PNG (SI 무비 조립용) ──
  if (state._st4Timer) { clearInterval(state._st4Timer); state._st4Timer = null; }
  const playBtn = document.getElementById('st4-play'), fpsSel = document.getElementById('st4-fps');
  if (playBtn) playBtn.onclick = () => {
    if (state._st4Timer) {
      clearInterval(state._st4Timer); state._st4Timer = null; playBtn.textContent = '▶'; return;
    }
    playBtn.textContent = '⏸';
    state._st4Phase = +tS.value;                             // 부드러운 재생: 30ms마다 실수 프레임
    state._st4Timer = setInterval(() => {                    // 전진 + 체크포인트 사이 선형 보간
      if (!document.body.contains(tS)) {                     // 모드 이탈 시 자기 정리
        clearInterval(state._st4Timer); state._st4Timer = null; return;
      }
      const fps = +(fpsSel && fpsSel.value) || 4;            // fps = "체크포인트/초" 통과 속도
      state._st4Phase = (state._st4Phase + fps * 0.03) % (nChk - 1e-6);
      tS.value = Math.round(state._st4Phase);
      upd(state._st4Phase);
    }, 30);
  };
  if (playBtn && nChk > 1) playBtn.onclick();                // 기본 자동재생 (2fps)
  const frBtn = document.getElementById('st4-frames');
  if (frBtn) frBtn.onclick = async () => {
    frBtn.disabled = true; frBtn.textContent = '⏳';
    const keep = +tS.value;
    for (let ti = 0; ti < nChk; ti++) {
      tS.value = ti; upd();
      const aEl = document.createElement('a');
      aEl.href = _captureHiRes(state, 3);                     // 3× 고해상 캡처 (SI/논문용)
      aEl.download = `st4_soc_f${String(ti).padStart(2, '0')}_t${st.t_s[ti]}s.png`;
      document.body.appendChild(aEl); aEl.click(); aEl.remove();
      await new Promise(res => setTimeout(res, 300));        // 브라우저 다운로드 큐 여유
    }
    tS.value = keep; upd();
    frBtn.disabled = false; frBtn.textContent = '🎞';
  };
  const gifBtn = document.getElementById('st4-gif');         // 🎬 전체 시간전개 → GIF (3D SOC, 보간 프레임)
  if (gifBtn) gifBtn.onclick = async () => {
    const keep = +tS.value, sub = +(document.getElementById('st4-gifsub') || {}).value || 3;
    const frames = _st4GifFrames(nChk, sub, ph => upd(ph), () => _captureHiRes(state, 2));
    tS.value = keep; upd();
    const _cn = String(state._st4SrcName || (state.data && state.data.case) || '').replace(/[^A-Za-z0-9._-]/g, '').slice(0, 48);
    await st4FramesToGif(frames, (+(fpsSel && fpsSel.value) || 2) * sub,
      `st4_soc3d_${st.charge ? 'chg' : 'dis'}_${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? '_rint' + st.r_int_ohm_cm2 : ''}${_ppTag(st)}${_cn ? '_' + _cn : ''}${_st4Label('st4-giflabel')}`, gifBtn);
  };
}

function renderSt4Faces(state) {
  const st = state.st4, F = st.faces;
  const n = F.pos_um.length;
  if (!n) { setLegend(state, '<i>면 데이터가 없어요.</i>'); return; }
  if (state.meshes.MESH) {                                   // SE는 얇은 맥락으로
    state.meshes.MESH.visible = true;
    state.meshes.MESH.material.transparent = true;
    state.meshes.MESH.material.opacity = 0.08;
  }
  const parts = [];
  ['AM_P', 'AM_S'].forEach(t => {
    const m = state.meshes[t];
    if (m) { m.visible = false; parts.push(...m.userData.particles); }
  });
  const grp = new THREE.Group();
  state.st4FaceGroup = grp;
  state.scene.add(grp);
  const nChk = st.t_s.length;
  const col = new THREE.Color();

  // ── COMSOL식 표면 필드 (기본 렌더): 면전류를 입자 표면에 각도-커널 보간 ──
  // 시각화 보조 보간 (정량 원자료 = 면 값): 각 표면 정점 색 = 그 입자 BV면들의 |i/ī|를
  // 방향 코사인^24 가중 평균 (σ≈15° 각도 커널).  面이 없는 방향(비접촉 표면)은 어두운 회색.
  let surfMesh = null, vFace = null, vW = null, vDeg = null, vColAttr = null, nVertTot = 0;
  const buildSurface = () => {
    if (surfMesh) return;
    const tmpl = new THREE.SphereGeometry(1, 26, 19);
    const tPos = tmpl.getAttribute('position').array, tIdx = tmpl.index.array;
    const nV = tPos.length / 3;
    nVertTot = nV * parts.length;
    const K = 6;
    // 면→입자 배정 (payload 좌표계, 해시그리드) — viz faces에 pid가 없어도 기하로 복원
    const CELL = 8.0, hash = new Map();
    const keyOf = (x, y, z) => (Math.floor(x / CELL)) + ',' + (Math.floor(y / CELL)) + ',' + (Math.floor(z / CELL));
    parts.forEach((p, pi) => {
      const k = keyOf(p.x, p.y, p.z);
      let a = hash.get(k); if (!a) { a = []; hash.set(k, a); } a.push(pi);
    });
    const pFaces = parts.map(() => []);                      // 입자별 [면 idx, 단위방향 ux,uy,uz]
    for (let i = 0; i < n; i++) {
      const f = F.pos_um[i];
      let best = -1, bestScore = 1e9;
      const cx = Math.floor(f[0] / CELL), cy = Math.floor(f[1] / CELL), cz = Math.floor(f[2] / CELL);
      for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
        const a = hash.get((cx + dx) + ',' + (cy + dy) + ',' + (cz + dz));
        if (!a) continue;
        for (const pi of a) {
          const p = parts[pi];
          const d = Math.hypot(f[0] - p.x, f[1] - p.y, f[2] - p.z);
          const sc = Math.abs(d - p.r);
          if (d < p.r + 1.2 && sc < bestScore) { bestScore = sc; best = pi; }
        }
      }
      if (best >= 0) {
        const p = parts[best];
        const dx = f[0] - p.x, dy = f[1] - p.y, dz = f[2] - p.z;
        const L = Math.max(Math.hypot(dx, dy, dz), 1e-9);
        pFaces[best].push([i, dx / L, dy / L, dz / L]);
      }
    }
    // 정점 버퍼 + per-정점 k-최근접(각도) 면 테이블
    const pos = new Float32Array(nVertTot * 3);
    const idx = new Uint32Array(tIdx.length * parts.length);
    vFace = new Int32Array(nVertTot * K).fill(-1);
    vW = new Float32Array(nVertTot * K);
    vDeg = new Uint8Array(nVertTot);
    parts.forEach((p, pi) => {
      const fl = pFaces[pi], base = pi * nV;
      for (let v = 0; v < nV; v++) {
        const ux = tPos[3 * v], uy = tPos[3 * v + 1], uz = tPos[3 * v + 2];
        // payload 프레임 정점 (구는 등방이라 템플릿 방향 = payload 방향으로 써도 무방)
        pos[3 * (base + v)] = p.x + p.r * ux;
        pos[3 * (base + v) + 1] = p.z + p.r * uz;             // scene Y = payload z
        pos[3 * (base + v) + 2] = p.y + p.r * uy;
        if (!fl.length) continue;
        // top-K by dot (삽입 정렬, K 작음)
        const bi = new Array(K).fill(-1), bw = new Array(K).fill(-1);
        for (let q = 0; q < fl.length; q++) {
          const d = ux * fl[q][1] + uy * fl[q][2] + uz * fl[q][3];  // payload 방향 직접 정렬 (템플릿 ux,uy,uz ↔ 면 dx,dy,dz)
          if (d <= bw[K - 1]) continue;
          let j = K - 1;
          while (j > 0 && bw[j - 1] < d) { bw[j] = bw[j - 1]; bi[j] = bi[j - 1]; j--; }
          bw[j] = d; bi[j] = fl[q][0];
        }
        let deg = 0;
        for (let k2 = 0; k2 < K; k2++) {
          if (bi[k2] < 0 || bw[k2] <= 0) break;
          vFace[(base + v) * K + k2] = bi[k2];
          vW[(base + v) * K + k2] = Math.pow(bw[k2], 24);     // ~15° 각도 커널
          deg++;
        }
        vDeg[base + v] = deg;
      }
      for (let t2 = 0; t2 < tIdx.length; t2++) idx[pi * tIdx.length + t2] = base + tIdx[t2];
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals();
    vColAttr = new THREE.BufferAttribute(new Float32Array(nVertTot * 3), 3);
    g.setAttribute('color', vColAttr);
    surfMesh = new THREE.Mesh(g, new THREE.MeshPhongMaterial({
      vertexColors: true, shininess: 22, specular: 0x222222 }));
    grp.add(surfMesh);
  };

  const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  setLegend(state,
    `<b>🔋 STEP4-v2 — 표면 반응전류 (COMSOL식 표면 필드)</b>${st.test_only ? ' <span style="color:#f59e0b">⚠TEST-ONLY OCP</span>' : ''}
     <button id="st4f-curve" title="방전곡선 V vs 용량 PNG+CSV 저장" style="float:right;margin-left:5px;background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 7px;cursor:pointer;font-size:11px">📈 곡선</button><button id="st4f-swap" title="다른 step4_viz.json으로 교체 (구버전 자동로드 덮어쓰기)" style="float:right;background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 7px;cursor:pointer;font-size:11px">📂 교체</button>
     <div style="margin-top:3px">시점: <span id="st4f-tlab" style="color:#e4e6f0"></span></div>
     <input type="range" id="st4f-t" min="0" max="${nChk - 1}" value="${nChk - 1}" style="width:100%">
     <div style="display:flex;gap:6px;align-items:center;margin:3px 0;flex-wrap:wrap">
       <button id="st4f-play" title="재생/정지" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">▶</button>
       <select id="st4f-fps" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;font-size:11.5px;padding:1px 3px">
         <option value="2" selected>2 fps</option><option value="4">4 fps</option><option value="8">8 fps</option></select>
       <button id="st4f-frames" title="체크포인트별 PNG 일괄 저장 — SI 무비 조립용" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">🎞</button>
       <button id="st4f-gif" title="전체 시간전개를 GIF 한 장으로 (3D 반응전류 표면 애니메이션)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer;font-size:13px">🎬</button>
       <select id="st4f-gifsub" title="GIF 부드러움 — 체크포인트 사이 보간 프레임 배수 (3D·프로파일 GIF 공통; 높을수록 부드럽지만 용량↑)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;font-size:11.5px;padding:1px 3px"><option value="1">×1</option><option value="3" selected>×3</option><option value="6">×6</option></select>
       <input id="st4f-giflabel" placeholder="라벨" title="다운로드 파일명에 붙일 라벨(선택) — 예: SBE, DBE.  3D·프로파일 GIF 공통, 같은 payload 구분용" style="width:56px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:5px;font-size:11px;padding:1px 5px">
     </div>
     <div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${stops.join(',')})"></div>
     <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>0</span><span>|i/ī| (0–p95)</span><span>핫스팟</span></div>
     <div style="margin-top:3px;color:#9ca3af;font-size:10.5px">면전류를 입자 표면에 각도-커널(≈15°) 보간한 <b>시각화 보조</b> — 정량 원자료는 면 값(npz).
     비접촉 표면 = 회색.  면 ${Number(F.n_kept).toLocaleString()}/${Number(F.n_total).toLocaleString()}${F.n_kept < F.n_total ? ' (서브샘플)' : ''} ·
     ī(면평균 |i|) 시점별 정규화 · ${st.charge ? '충전' : '방전'} ${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? ` · R_int(셀 단자) ${st.r_int_ohm_cm2}Ω·cm²` : ''}${_ppLab(st)}</div>
     <div style="margin-top:6px;padding:6px 7px;background:#0d1117;border:1px solid #2a2d3e;border-radius:6px">
       <b style="display:block;font-size:11.5px;color:#cbd5e1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">두께방향 프로파일 — 현재 시점</b>
       <div style="display:flex;align-items:center;gap:4px;margin-top:3px;flex-wrap:wrap">
         <select id="st4f-prof-src" title="프로파일 소스 — 반응·SOC(기존) / 운전 φ(z)(전자·이온 층평균 전위, 새 viz만): φ_e는 µV급 평평·φ_i는 수십 mV = 상보 구도 직접 시각화" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:10.5px;padding:0 2px;max-width:104px">
           <option value="rxn">반응·SOC</option>${st.phi_z && st.phi_z.phi_i_V ? '<option value="phi">운전 φ(z)</option>' : ''}</select>
         <span style="flex:1 1 0"></span>
         <button id="st4f-prof-dl" title="이 시점의 프로파일을 PNG(3×)+CSV로 저장 (동적 Fig4e; CSV는 PCHIP ×8 보간 + src 플래그)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 6px;cursor:pointer;font-size:12px;white-space:nowrap">📈</button>${st.phi_z && st.phi_z.phi_i_V ? '<button id="st4f-tlink" title="φ(z) 전 체크포인트를 방전곡선과 시간-연결한 CSV — [1] t↔V·용량 링크표 [2] φ_i(z,t) [3] φ_e(z,t) 매트릭스 (PCHIP ×8 조밀 z, src 플래그)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 6px;cursor:pointer;font-size:12px;white-space:nowrap">⏱</button>' : ''}
         <button id="st4f-zgif" title="두께방향 프로파일 전체 시간전개를 GIF로 (동적 Fig4e 무비)" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 6px;cursor:pointer;font-size:12px;white-space:nowrap">🎬</button>
         <button id="st4f-syncgif" title="동기 합성 GIF — 왼쪽: 두께 프로파일 애니메이션, 오른쪽: 같은 t까지 자라나는 방전/충전 곡선 + 과전압 분해(η_ohm/η_kin/η_diff/η_Rint) + 현재-시점 마커·수치.  과전압이 언제·어떻게 생기는지 한눈에" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 6px;cursor:pointer;font-size:12px;white-space:nowrap">🎬⏱</button>
       </div>
       <canvas id="st4f-prof" width="220" height="120" style="width:100%;margin-top:4px;border-radius:4px"></canvas>
       <div id="st4f-prof-cap" style="font-size:10px;color:#6b7280;margin-top:2px"><span style="color:#f87171">—</span> 반응분포 ⟨|i/ī|⟩(z) · <span style="color:#60a5fa">—</span> 표면 SOC(z) — 재생하면 전선의 행진이 곡선으로 움직임</div>
     </div>`);
  const tS = document.getElementById('st4f-t');
  const frHi = [];                                           // 프레임별 p95 캐시 (정규화 기준)
  const _hiOf = (k) => {
    if (frHi[k] == null) {
      const abs = F.i_rel[k].map(Math.abs).sort((a, b) => a - b);
      frHi[k] = Math.max(abs[Math.floor(0.95 * (abs.length - 1))], 1e-9);
    }
    return frHi[k];
  };
  const arrBuf = new Float32Array(n);                        // 보간 프레임 버퍼
  // ── 두께방향 프로파일 (동적 Fig4e): z-빈별 ⟨|i/ī|⟩(반응분포) + 표면 SOC — 시점 따라 갱신 ──
  const NB = 24;
  const faceZ = new Float64Array(n);
  let zMaxF = 1e-9;
  for (let i = 0; i < n; i++) { faceZ[i] = F.pos_um[i][2]; if (faceZ[i] > zMaxF) zMaxF = faceZ[i]; }
  const partBin = parts.map(p => Math.max(0, Math.min(NB - 1, Math.floor(p.z / zMaxF * NB))));
  const _pb = { i: new Float64Array(NB), c: new Int32Array(NB), s: new Float64Array(NB), sc: new Int32Array(NB) };
  let _profRows = [];                                        // 📈 CSV용 (마지막 그린 프레임)
  const drawProf = (fr, t0, t1, tSec) => {
    const cv = document.getElementById('st4f-prof');
    if (!cv) return;
    // ── 운전 φ(z) 모드 (새 viz의 phi_z 블록): φ_e/φ_i 층평균을 각자 [0,1] 정규화해 겹침 —
    //    곡률 미러가 보이고, 실제 스케일(µV vs mV)은 캡션 숫자로.  체크포인트 사이 선형보간
    //    (리뷰 반영: 최근접-스냅이면 재생/동기 GIF의 t 커서와 반 체크포인트까지 어긋났음).
    const _src = (document.getElementById('st4f-prof-src') || {}).value || 'rxn';
    if (_src === 'phi' && st.phi_z && st.phi_z.phi_i_V) {
      const zs = st.phi_z.z_um;
      const _bl = (A, B) => zs.map((_, b) => {               // 층별 보간: 양쪽 유효→블렌드, 아니면 유효쪽
        const a2 = (A || [])[b], b2 = (B || [])[b];
        return (a2 != null && b2 != null) ? (1 - fr) * a2 + fr * b2 : (a2 != null ? a2 : b2);
      });
      const pe = _bl(st.phi_z.phi_e_V[t0], st.phi_z.phi_e_V[t1]);
      const pi = _bl(st.phi_z.phi_i_V[t0], st.phi_z.phi_i_V[t1]);
      const zE = [], yE = [], zI = [], yI = [];
      let eMin = Infinity, eMax = -Infinity, iMin2 = Infinity, iMax2 = -Infinity;
      for (let b = 0; b < zs.length; b++) {
        if (pe[b] != null) { if (pe[b] < eMin) eMin = pe[b]; if (pe[b] > eMax) eMax = pe[b]; }
        if (pi[b] != null) { if (pi[b] < iMin2) iMin2 = pi[b]; if (pi[b] > iMax2) iMax2 = pi[b]; }
      }
      const eSw = Math.max(eMax - eMin, 1e-12), iSw = Math.max(iMax2 - iMin2, 1e-12);
      const vE = [], vI = [];                                // 물리값 knot (CSV 보간용, 정규화 전)
      for (let b = 0; b < zs.length; b++) {
        if (pe[b] != null) { zE.push(zs[b]); yE.push((pe[b] - eMin) / eSw); vE.push(pe[b]); }
        if (pi[b] != null) { zI.push(zs[b]); yI.push((pi[b] - iMin2) / iSw); vI.push(pi[b]); }
      }
      // PCHIP ×8 조밀화 — 표시곡선을 부드럽게 (knot 통과 보간; 솔버 층값은 그대로, 사이만 채움)
      const grid = pchipDenseGrid(zs, 8);
      const fEn = pchipFn(zE, yE), fIn = pchipFn(zI, yI);    // 정규화 곡선 (표시)
      const fEv = pchipFn(zE, vE), fIv = pchipFn(zI, vI);    // 물리값 곡선 (CSV)
      const zEd = [], yEd = [], zId = [], yId = [];
      _profRows = [];
      grid.z.forEach((z, gi) => {
        const ne = fEn(z), ni = fIn(z);
        if (ne != null) { zEd.push(z); yEd.push(ne); }
        if (ni != null) { zId.push(z); yId.push(ni); }
        const ve = fEv(z), vi2 = fIv(z);
        _profRows.push([z.toFixed(3), tSec.toFixed(1),
                        ve != null ? +ve.toPrecision(8) : '', vi2 != null ? +vi2.toPrecision(8) : '',
                        grid.raw[gi]]);
      });
      const curves = [{ zs: zEd, ys: yEd, color: '#f87171', dash: false },
                      { zs: zId, ys: yId, color: '#a78bfa', dash: false }];
      drawZProfileCanvas(cv, curves, '');
      const cap = document.getElementById('st4f-prof-cap');
      if (cap) cap.innerHTML = `<span style="color:#f87171">—</span> φ_e 스윙 ${(eSw * 1e6).toPrecision(3)} µV · `
        + `<span style="color:#a78bfa">—</span> φ_i 스윙 ${(iSw * 1e3).toPrecision(3)} mV `
        + `(<b>${(iSw / eSw).toPrecision(2)}×</b>) — 각자 [0,1] 정규화(곡률 미러용); 절대 스케일은 이 숫자`;
      state._st4fProf = { curves, rows: _profRows, tSec,
                          hdr: 'z_um,t_s,phi_e_V,phi_i_V,src',
                          note: '# PCHIP x8 monotone-cubic interpolation: src=1 rows are solver z-layers, '
                              + 'src=0 rows are display interpolation (NOT solver data)' };
      return;
    }
    const cap0 = document.getElementById('st4f-prof-cap');
    if (cap0 && _src === 'rxn') cap0.innerHTML = '<span style="color:#f87171">—</span> 반응분포 ⟨|i/ī|⟩(z) · <span style="color:#60a5fa">—</span> 표면 SOC(z) — 재생하면 전선의 행진이 곡선으로 움직임';
    const g = cv.getContext('2d'), Wc = cv.width, Hc = cv.height;
    _pb.i.fill(0); _pb.c.fill(0); _pb.s.fill(0); _pb.sc.fill(0);
    for (let i2 = 0; i2 < n; i2++) {
      const b = Math.max(0, Math.min(NB - 1, Math.floor(faceZ[i2] / zMaxF * NB)));
      _pb.i[b] += Math.abs(arrBuf[i2]); _pb.c[b]++;
    }
    const sh0 = st.x_shell[t0], sh1 = st.x_shell[t1], kS = st.nr - 1;
    parts.forEach((p, pi) => {
      const r0 = sh0[p.id], r1 = sh1[p.id];
      if (!r0 || !r1) return;
      _pb.s[partBin[pi]] += (1 - fr) * r0[kS] + fr * r1[kS]; _pb.sc[partBin[pi]]++;
    });
    let iMax = 1e-9;
    for (let b = 0; b < NB; b++) if (_pb.c[b]) iMax = Math.max(iMax, _pb.i[b] / _pb.c[b]);
    const lo2 = Math.min(st.x0, st.x100), hi2 = Math.max(st.x0, st.x100);
    const zc = b => (b + 0.5) / NB * zMaxF;
    const rZ = [], rY = [], bZ = [], bY = [];              // 정규화 [0,1] 두 곡선 (공유 축)
    const rV = [], bV = [];                                // 물리값 knot (CSV 보간용)
    for (let b = 0; b < NB; b++) {
      if (_pb.c[b]) { rZ.push(zc(b)); rY.push((_pb.i[b] / _pb.c[b]) / iMax); rV.push(_pb.i[b] / _pb.c[b]); }
      if (_pb.sc[b]) { bZ.push(zc(b)); bY.push(((_pb.s[b] / _pb.sc[b]) - lo2) / Math.max(hi2 - lo2, 1e-9)); bV.push(_pb.s[b] / _pb.sc[b]); }
    }
    // PCHIP ×8 조밀화 — 표시·CSV 동일 규약 (src=1 = bin 원값, src=0 = 표시용 보간)
    const gridR = pchipDenseGrid([...new Set([...rZ, ...bZ])], 8);
    const fRn = pchipFn(rZ, rY), fBn = pchipFn(bZ, bY), fRv = pchipFn(rZ, rV), fBv = pchipFn(bZ, bV);
    const rZd = [], rYd = [], bZd = [], bYd = [];
    _profRows = [];
    gridR.z.forEach((z, gi) => {
      const nr2 = fRn(z), nb2 = fBn(z);
      if (nr2 != null) { rZd.push(z); rYd.push(nr2); }
      if (nb2 != null) { bZd.push(z); bYd.push(nb2); }
      const vr = fRv(z), vb = fBv(z);
      _profRows.push([z.toFixed(3), tSec.toFixed(1),
                      vr != null ? +vr.toPrecision(6) : '', vb != null ? +vb.toPrecision(6) : '',
                      gridR.raw[gi]]);
    });
    const curves = [{ zs: rZd, ys: rYd, color: '#f87171', dash: false },
                    { zs: bZd, ys: bYd, color: '#60a5fa', dash: false }];
    drawZProfileCanvas(cv, curves, '');                    // 인라인 (크리스프 헬퍼)
    state._st4fProf = { curves, rows: _profRows, tSec,
                        hdr: 'z_um,t_s,i_over_ibar_mean,soc_surf_mean,src',
                        note: '# PCHIP x8 monotone-cubic interpolation: src=1 rows are z-bin values, '
                            + 'src=0 rows are display interpolation (NOT solver data)' };  // 고해상 export용
  };
  const upd = (tf) => {
    const tfv = (typeof tf === 'number') ? Math.max(0, Math.min(nChk - 1, tf)) : +tS.value;
    const t0 = Math.floor(tfv), t1 = Math.min(nChk - 1, t0 + 1), fr = tfv - t0;
    document.getElementById('st4f-tlab').textContent =
      `t=${((1 - fr) * st.t_s[t0] + fr * st.t_s[t1]).toFixed(1)}s · x̄=${((1 - fr) * st.x_mean[t0] + fr * st.x_mean[t1]).toFixed(4)}`;
    const a0 = F.i_rel[t0], a1 = F.i_rel[t1];
    for (let i = 0; i < n; i++) arrBuf[i] = (1 - fr) * a0[i] + fr * a1[i];
    const arr = arrBuf;
    const hi = (1 - fr) * _hiOf(t0) + fr * _hiOf(t1);
    buildSurface();
    surfMesh.visible = true;
    ['AM_P', 'AM_S'].forEach(t => { if (state.meshes[t]) state.meshes[t].visible = false; });
    const cArr = vColAttr.array, K = 6;
    for (let v = 0; v < nVertTot; v++) {
      const deg = vDeg[v];
      if (!deg) { cArr[3 * v] = 0.16; cArr[3 * v + 1] = 0.17; cArr[3 * v + 2] = 0.19; continue; }
      let sw = 0, sv = 0;
      for (let k2 = 0; k2 < deg; k2++) {
        const fi = vFace[v * K + k2];
        sw += vW[v * K + k2];
        sv += vW[v * K + k2] * Math.abs(arr[fi]);
      }
      const t2 = Math.max(0, Math.min(1, (sv / Math.max(sw, 1e-30)) / hi));
      col.setHex(jetColor(t2));
      cArr[3 * v] = col.r; cArr[3 * v + 1] = col.g; cArr[3 * v + 2] = col.b;
    }
    vColAttr.needsUpdate = true;
    drawProf(fr, t0, t1, (1 - fr) * st.t_s[t0] + fr * st.t_s[t1]);   // 동적 Fig4e 프로파일 갱신
  };
  tS.oninput = upd;
  { const _ps = document.getElementById('st4f-prof-src');    // 프로파일 소스 전환 → 현재 시점 리드로
    if (_ps) _ps.onchange = () => upd(+tS.value); }
  wireSt4Picker(state, 'st4f-swap', 'st4_face');             // 📂 교체 버튼 배선
  wireVProfileDownload(state, 'st4f-curve');
  upd();
  // ▶ 재생 + 🎞 프레임 (SOC 모드와 동일 문법)
  if (state._st4fTimer) { clearInterval(state._st4fTimer); state._st4fTimer = null; }
  const playBtn = document.getElementById('st4f-play'), fpsSel = document.getElementById('st4f-fps');
  if (playBtn) playBtn.onclick = () => {
    if (state._st4fTimer) { clearInterval(state._st4fTimer); state._st4fTimer = null; playBtn.textContent = '▶'; return; }
    playBtn.textContent = '⏸';
    state._st4fPhase = +tS.value;                            // 부드러운 재생 (체크포인트 사이 보간)
    state._st4fTimer = setInterval(() => {
      if (!document.body.contains(tS)) { clearInterval(state._st4fTimer); state._st4fTimer = null; return; }
      const fps = +(fpsSel && fpsSel.value) || 4;
      state._st4fPhase = (state._st4fPhase + fps * 0.03) % (nChk - 1e-6);
      tS.value = Math.round(state._st4fPhase);
      upd(state._st4fPhase);
    }, 30);
  };
  if (playBtn && nChk > 1) playBtn.onclick();                // 기본 자동재생 (2fps)
  const frBtn = document.getElementById('st4f-frames');
  if (frBtn) frBtn.onclick = async () => {
    frBtn.disabled = true; frBtn.textContent = '⏳';
    const keep = +tS.value;
    for (let ti = 0; ti < nChk; ti++) {
      tS.value = ti; upd();
      const aEl = document.createElement('a');
      aEl.href = _captureHiRes(state, 3);                     // 3× 고해상 캡처
      aEl.download = `st4_faces_f${String(ti).padStart(2, '0')}_t${st.t_s[ti]}s.png`;
      document.body.appendChild(aEl); aEl.click(); aEl.remove();
      await new Promise(res => setTimeout(res, 300));
    }
    tS.value = keep; upd();
    frBtn.disabled = false; frBtn.textContent = '🎞';
  };
  const _st4cn = () => String(state._st4SrcName || (state.data && state.data.case) || '').replace(/[^A-Za-z0-9._-]/g, '').slice(0, 48);
  const _st4tag = () => `${st.charge ? 'chg' : 'dis'}_${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? '_rint' + st.r_int_ohm_cm2 : ''}${_ppTag(st)}${_st4cn() ? '_' + _st4cn() : ''}`;
  const _gifSub = () => +(document.getElementById('st4f-gifsub') || {}).value || 3;
  const _profMode = () => (((document.getElementById('st4f-prof-src') || {}).value === 'phi') ? '_phi' : '_rxn');
  const fGifBtn = document.getElementById('st4f-gif');       // 🎬 전체 시간전개 → GIF (3D 반응전류 표면, 보간 프레임)
  if (fGifBtn) fGifBtn.onclick = async () => {
    const keep = +tS.value, sub = _gifSub();
    const frames = _st4GifFrames(nChk, sub, ph => upd(ph), () => _captureHiRes(state, 2));
    tS.value = keep; upd();
    await st4FramesToGif(frames, (+(fpsSel && fpsSel.value) || 2) * sub, `st4_rxn3d_${_st4tag()}${_st4Label('st4f-giflabel')}`, fGifBtn);
  };
  // 📈 현재 시점 프로파일 PNG(3×)+CSV — 동적 Fig4e (반응분포·표면 SOC vs 두께)
  const pfBtn = document.getElementById('st4f-prof-dl');
  if (pfBtn) pfBtn.onclick = () => {
    if (!_profRows.length || !state._st4fProf) return;
    const big = document.createElement('canvas');
    big.width = 1280; big.height = 760;
    const _pm = ((document.getElementById('st4f-prof-src') || {}).value) || 'rxn';   // ★흰배경 실선판
    const _yl = _pm === 'phi' ? 'φ (전자·이온 층평균, 정규화)' : '⟨|i/ī|⟩ · 표면 SOC';
    drawZProfileMPL(big, state._st4fProf.curves, _yl, '집전체', '분리막', '두께방향 프로파일 (동적 Fig4e)');
    const t_now = _profRows[0][1];
    const a1 = document.createElement('a');
    a1.href = big.toDataURL('image/png');
    a1.download = `st4_zprof_${_st4tag()}${_profMode()}_t${t_now}s.png`;
    document.body.appendChild(a1); a1.click(); a1.remove();
    const csv = (state._st4fProf.note ? state._st4fProf.note + '\n' : '')
      + (state._st4fProf.hdr || 'z_um,t_s,i_over_ibar_mean,soc_surf_mean') + '\n'
      + _profRows.map(r => r.join(',')).join('\n');
    const a2 = document.createElement('a');
    a2.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
    a2.download = `st4_zprof_${_st4tag()}${_profMode()}_t${t_now}s.csv`;
    document.body.appendChild(a2); a2.click(); a2.remove();
    setTimeout(() => URL.revokeObjectURL(a2.href), 5000);
  };
  // ⏱ φ(z) 전 체크포인트 ↔ 방전곡선 시간-연결 CSV — [1] 링크표(t↔V·I·용량·스윙) [2] φ_i(z,t)
  // [3] φ_e(z,t) 매트릭스.  체크포인트 t는 curve 스텝의 부분집합이라 최근접 t 매칭 = 사실상 정확.
  const tlBtn = document.getElementById('st4f-tlink');
  if (tlBtn) tlBtn.onclick = () => {
    const pz = st.phi_z, cu = st.curve;
    if (!pz || !pz.phi_i_V) { alert('φ(z) 블록이 없어요 — 새 step4_dyn viz 필요'); return; }
    const zsK = pz.z_um, nK = st.t_s.length;
    // 용량 스케일 — 📈 곡선 다운로드와 동일 규약 (payload field_scale 있으면 mAh/cm², 없으면 DoD%)
    const mm2 = (state.data && state.data.mpm_metrics) || {};
    const ar2 = (((mm2.step3 || {}).field_scale_e || {}).areal_capacity_mAh_cm2) || 0;
    const win2 = Math.max(Math.abs(st.x100 - st.x0), 1e-9);
    const qOf2 = x => (st.charge ? (st.x100 - x) : (x - st.x0));
    const capCol = ar2 > 0 ? 'cap_mAh_cm2' : 'dod_pct';
    const capOf = x => ar2 > 0 ? (qOf2(x) / win2 * ar2) : (100 * qOf2(x) / win2);
    const vAt = t => {                                     // curve 최근접 스텝의 V/I
      if (!cu || !cu.t_s || !cu.t_s.length) return { V: '', I: '' };
      let bi = 0, bd = Infinity;
      for (let i = 0; i < cu.t_s.length; i++) { const d = Math.abs(cu.t_s[i] - t); if (d < bd) { bd = d; bi = i; } }
      return { V: (cu.V_terminal || cu.V)[bi], I: (cu.I_A || [])[bi] ?? '' };   // 단자전압
    };
    const L = [];
    L.push(`# STEP4 time-linked thickness profiles — ${st.charge ? 'charge' : 'discharge'} ${st.c_rate}C, R_int=${st.r_int_ohm_cm2 || 0} Ohm.cm2${_ppLab(st)}`);
    L.push(`# [1] checkpoint <-> curve link (V,I from the full curve at nearest t; ${capCol} from x_mean, same convention as the curve download)`);
    L.push(`k,t_s,V_terminal_V,I_A,${capCol},x_mean,phi_e_swing_uV,phi_i_swing_mV`);
    for (let k = 0; k < nK; k++) {
      const pe = pz.phi_e_V[k] || [], pi = pz.phi_i_V[k] || [];
      let eMin = Infinity, eMax = -Infinity, iMin = Infinity, iMax = -Infinity;
      for (let b = 0; b < zsK.length; b++) {
        if (pe[b] != null) { if (pe[b] < eMin) eMin = pe[b]; if (pe[b] > eMax) eMax = pe[b]; }
        if (pi[b] != null) { if (pi[b] < iMin) iMin = pi[b]; if (pi[b] > iMax) iMax = pi[b]; }
      }
      const va = vAt(st.t_s[k]);
      L.push([k, st.t_s[k], va.V, va.I, capOf(st.x_mean[k]).toFixed(4), st.x_mean[k],
              isFinite(eMax - eMin) ? ((eMax - eMin) * 1e6).toPrecision(4) : '',
              isFinite(iMax - iMin) ? ((iMax - iMin) * 1e3).toPrecision(4) : ''].join(','));
    }
    const grid2 = pchipDenseGrid(zsK, 8);
    const mat = key => {
      const rows = [['z_um', 'src'].concat(st.t_s.map(t => 't' + t + 's')).join(',')];
      const fns = [];
      for (let k = 0; k < nK; k++) {
        const zr = [], vr = [], col = pz[key][k] || [];
        for (let b = 0; b < zsK.length; b++) if (col[b] != null) { zr.push(zsK[b]); vr.push(col[b]); }
        fns.push(pchipFn(zr, vr));
      }
      grid2.z.forEach((z, gi) => {
        rows.push([z.toFixed(3), grid2.raw[gi]]
          .concat(fns.map(f => { const v = f(z); return v == null ? '' : +v.toPrecision(8); })).join(','));
      });
      return rows;
    };
    L.push('');
    L.push('# [2] phi_i_V(z,t) matrix — PCHIP x8 dense z (src=1 raw solver layer, src=0 interpolation for smooth plotting, NOT solver data)');
    L.push(...mat('phi_i_V'));
    L.push('');
    L.push('# [3] phi_e_V(z,t) matrix — same layout (phi_e json precision: old viz 1e-6 V = uV-quantized steps; new viz 1e-9)');
    L.push(...mat('phi_e_V'));
    const aT = document.createElement('a');
    aT.href = URL.createObjectURL(new Blob([L.join('\n')], { type: 'text/csv' }));
    aT.download = `st4_phi_z_timelinked_${_st4tag()}.csv`;
    document.body.appendChild(aT); aT.click(); aT.remove();
    setTimeout(() => URL.revokeObjectURL(aT.href), 5000);
  };
  const zGifBtn = document.getElementById('st4f-zgif');      // 🎬 두께 프로파일 전체 시간전개 → GIF (동적 Fig4e, 보간 프레임)
  if (zGifBtn) zGifBtn.onclick = async () => {
    const keep = +tS.value, sub = _gifSub();
    const frames = _st4GifFrames(nChk, sub, ph => upd(ph), () => {   // upd → drawProf가 state._st4fProf 갱신
      if (!state._st4fProf) return null;
      const big = document.createElement('canvas'); big.width = 1000; big.height = 560;
      drawZProfileCanvas(big, state._st4fProf.curves, '');
      return big.toDataURL('image/png');
    });
    tS.value = keep; upd();
    await st4FramesToGif(frames, (+(fpsSel && fpsSel.value) || 2) * sub, `st4_zprof_${_st4tag()}${_profMode()}${_st4Label('st4f-giflabel')}`, zGifBtn);
  };
  // 🎬⏱ 동기 합성 GIF — 좌: 두께 프로파일(현재 소스 모드), 우: 같은 t까지 자라나는 곡선 2단
  // (V vs 용량 + 과전압 분해) + 수직 시점선·마커·실시간 η 수치.  t축은 프로파일 체크포인트
  // 보간과 동일(upd) → 두 패널이 프레임 단위로 정확히 동기.
  const syGifBtn = document.getElementById('st4f-syncgif');
  if (syGifBtn) syGifBtn.onclick = async () => {
    const cu = st.curve;
    if (!cu || !cu.V || !cu.V.length) { alert('이 viz엔 곡선 데이터가 없어요 — 최신 step4_dyn(--viz-out)로 재생성 필요'); return; }
    const keep = +tS.value, sub = _gifSub();
    // ── 프레임-불변 전처리 (1회) — 📈 곡선 다운로드와 동일 규약 ──
    const mm2 = (state.data && state.data.mpm_metrics) || {};
    const ar2 = (((mm2.step3 || {}).field_scale_e || {}).areal_capacity_mAh_cm2) || 0;
    const win2 = Math.max(Math.abs(st.x100 - st.x0), 1e-9);
    const qOf2 = x => (st.charge ? (st.x100 - x) : (x - st.x0));
    const xsC = cu.x_mean.map(x => ar2 > 0 ? qOf2(x) / win2 * ar2 : 100 * qOf2(x) / win2);
    const xLab = ar2 > 0 ? 'Capacity (mAh/cm²)'
               : (st.charge ? 'Charged SOC window (%)' : 'DoD (%)');   // 리뷰: 충전 fallback 라벨
    const hasD = !!(cu.I_A && cu.eta_diff_mV);
    let series = [];
    if (hasD) {
      const iAbs = cu.I_A.map(v => Math.max(Math.abs(v), 1e-30));
      const eo = iAbs.map((I, i) => (Math.abs(cu.Q_ohm_e_W[i]) + Math.abs(cu.Q_ohm_i_W[i])) / I * 1e3);
      series = [[eo, '#8a5cf6', 'η_ohm'], [cu.eta_kin_mV, '#e8871e', 'η_kin'], [cu.eta_diff_mV, '#2a9d8f', 'η_diff']];
      if ((cu.Q_rint_W || []).some(q => Math.abs(q) > 0))
        series.push([iAbs.map((I, i) => Math.abs(cu.Q_rint_W[i]) / I * 1e3), '#6b7280', 'η_Rint']);
    }
    const VT = cu.V_terminal || cu.V;                     // 단자전압 = 실측 대응 (R_int=0이면 V_cell)
    // OCV(x̄) = V_term − 충전부호×Σ|η| = U(x̄) 평형전압 (V_term과의 간격 = 총 과전압)
    const ocvG = hasD ? VT.map((v, i) => v - (st.charge ? 1 : -1)
                        * series.reduce((s, sr) => s + Math.max(sr[0][i], 0), 0) / 1000) : null;
    const _vAllG = ocvG ? VT.concat(ocvG) : VT;
    const vlo = Math.min(..._vAllG), vhi = Math.max(..._vAllG);
    const xlo = Math.min(...xsC), xhi = Math.max(...xsC, xlo + 1e-9);
    const ehi = hasD ? Math.max(...series.flatMap(s => s[0]).filter(isFinite), 1e-9) * 1.06 : 1;
    const tArr = cu.t_s || [];
    const idxAt = tNow => { let i = 0; while (i < tArr.length - 1 && tArr[i + 1] <= tNow) i++; return i; };
    const W = 1680, H = 620, PW = 560;
    const mL = PW + 100, mR = 34, vT = 46, vB = hasD ? 316 : H - 52, eT = 356, eB = H - 52;
    const curveCol = st.charge ? '#d97706' : '#1f6fb2';
    const frames = _st4GifFrames(nChk, sub, ph => upd(ph), () => {   // upd → _st4fProf(프로파일)+t 갱신
      if (!state._st4fProf || !state._st4fProf.rows.length) return null;
      const tNow = (state._st4fProf.tSec != null ? state._st4fProf.tSec
                    : parseFloat(state._st4fProf.rows[0][1]));   // 숫자 t (리뷰: toFixed 왕복 지터 제거)
      const ii = idxAt(tNow);
      const cvS = document.createElement('canvas'); cvS.width = W; cvS.height = H;
      const g = cvS.getContext('2d');
      g.fillStyle = '#fff'; g.fillRect(0, 0, W, H);
      const pc = document.createElement('canvas'); pc.width = PW; pc.height = 320;      // 좌: 프로파일
      drawZProfileCanvas(pc, state._st4fProf.curves, '');      // 1.75:1 = 다른 export와 동일 타이포 스케일
      g.drawImage(pc, 8, 38 + ((H - 44 - 320) / 2 | 0));
      g.fillStyle = '#111'; g.font = 'bold 21px sans-serif'; g.textAlign = 'left';      // 헤더 (동기 수치)
      g.fillText(`${st.charge ? '충전' : '방전'} ${st.c_rate}C${st.r_int_ohm_cm2 > 0 ? ` · R_int(셀 단자) ${st.r_int_ohm_cm2}Ω·cm²` : ''}${_ppLab(st)} — t=${tNow.toFixed(1)}s · V=${VT[ii].toFixed(3)}V`
        + `${ar2 > 0 ? ` · ${xsC[ii].toFixed(2)}mAh/cm²` : ` · ${st.charge ? '충전창' : 'DoD'} ${xsC[ii].toFixed(1)}%`}`
        + (hasD ? '    ' + series.map(s => `${s[2]} ${Math.max(s[0][ii], 0).toFixed(1)}mV`).join(' · ') : '') + _convLab(st), 12, 26);
      g.font = '13px sans-serif'; g.fillStyle = '#6b7280';
      g.fillText('두께 프로파일 (현재 시점)', 14, H - 8);
      const PX = x => mL + (x - xlo) / (xhi - xlo) * (W - mL - mR);
      const PYv = v => vT + (1 - (v - vlo) / Math.max(vhi - vlo, 1e-9)) * (vB - vT);
      const PYe = v => eT + (1 - Math.max(v, 0) / ehi) * (eB - eT);
      g.strokeStyle = '#d1d5db'; g.lineWidth = 1.2;
      g.strokeRect(mL, vT, W - mL - mR, vB - vT);
      if (hasD) g.strokeRect(mL, eT, W - mL - mR, eB - eT);
      const ghost = (ys, PY) => { g.strokeStyle = '#e5e7eb'; g.lineWidth = 2; g.beginPath();
        ys.forEach((v, i2) => { const x = PX(xsC[i2]), y = PY(v); i2 ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); };
      const prog = (ys, PY, col) => { if (ii < 1) return; g.strokeStyle = col; g.lineWidth = 3.2; g.beginPath();
        for (let i2 = 0; i2 <= ii; i2++) { const x = PX(xsC[i2]), y = PY(ys[i2]); i2 ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); };
      ghost(VT, PYv); prog(VT, PYv, curveCol);
      if (ocvG) {                                                                         // OCV 평형 기준선(점선)
        g.setLineDash([7, 5]); g.strokeStyle = '#374151'; g.lineWidth = 1.6; g.beginPath();
        ocvG.forEach((v, i2) => { const x = PX(xsC[i2]), y = PYv(v); i2 ? g.lineTo(x, y) : g.moveTo(x, y); });
        g.stroke(); g.setLineDash([]);
        g.fillStyle = '#374151'; g.font = 'bold 13px sans-serif'; g.textAlign = 'left';
        g.fillText('- - OCV', mL + 10, vT + 15);
      }
      g.setLineDash([5, 4]); g.strokeStyle = '#9ca3af'; g.lineWidth = 1.4;               // 수직 시점선
      g.beginPath(); g.moveTo(PX(xsC[ii]), vT); g.lineTo(PX(xsC[ii]), eB); g.stroke(); g.setLineDash([]);
      g.fillStyle = curveCol; g.beginPath(); g.arc(PX(xsC[ii]), PYv(VT[ii]), 6.5, 0, 6.3); g.fill();
      if (hasD) series.forEach(([ys, col, nm], si) => {
        ghost(ys.map(v => Math.max(v, 0)), PYe); prog(ys, PYe, col);
        g.fillStyle = col; g.beginPath(); g.arc(PX(xsC[ii]), PYe(ys[ii]), 4.8, 0, 6.3); g.fill();
        g.font = 'bold 14px sans-serif'; g.fillText(nm, mL + 10 + si * 92, eT + 20);     // η 범례
      });
      g.fillStyle = '#111'; g.font = '14px sans-serif'; g.textAlign = 'right';           // 축 라벨/틱
      for (let k2 = 0; k2 <= 3; k2++) {
        const v = vlo + (vhi - vlo) * k2 / 3;
        g.fillText(v.toFixed(2), mL - 8, PYv(v) + 5);
        if (hasD) g.fillText((ehi * (1 - k2 / 3)).toFixed(1), mL - 8, eT + (eB - eT) * k2 / 3 + 5);
      }
      g.textAlign = 'center';
      for (let k2 = 0; k2 <= 4; k2++) {
        const x = xlo + (xhi - xlo) * k2 / 4;
        g.fillText(ar2 > 0 ? x.toFixed(1) : x.toFixed(0), PX(x), eB + 22);
      }
      g.fillText(xLab, mL + (W - mL - mR) / 2, H - 6);
      g.save(); g.translate(PW + 26, (vT + vB) / 2); g.rotate(-Math.PI / 2);
      g.fillText('V_term (vs Li/Li⁺)', 0, 0); g.restore();
      if (hasD) { g.save(); g.translate(PW + 26, (eT + eB) / 2); g.rotate(-Math.PI / 2);
        g.fillText('과전압 (mV)', 0, 0); g.restore(); }
      return cvS.toDataURL('image/png');
    });
    tS.value = keep; upd();
    await st4FramesToGif(frames, (+(fpsSel && fpsSel.value) || 2) * sub, `st4_sync_${_st4tag()}${_profMode()}${_st4Label('st4f-giflabel')}`, syGifBtn);
  };
}

/* ── control-panel HTML ────────────────────────────────────── */
function buildControls(container, isMPM) {
  const div = document.createElement('div');
  div.className = 'viewer-controls';
  // MPM viewer: minimal panel — AM_P/AM_S + SE (the compacted-SE mesh, data-layer
  // MESH).  No DEM-only controls (View Mode, Percolating Path, Force Chain, Path
  // Only View): the MPM payload has no fracture / percolation / force-chain data.
  div.innerHTML = isMPM ? `
    <label><input type="checkbox" data-layer="AM_P" checked> AM_P</label>
    <label><input type="checkbox" data-layer="AM_S" checked> AM_S</label>
    <label><input type="checkbox" data-layer="MESH" checked> SE</label>
    <hr>
    <label style="font-size:12px;font-weight:600;margin-bottom:1px">View Mode</label>
    <select id="view-mode" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:2px 4px;font-size:12px">
      <option value="default">Default (AM 종류)</option>
      <option value="coverage">Coverage Heat (AM)</option>
      <option value="coverage_patches">Coverage 패치 (표면 partial)</option>
      <option value="se_strain">SE 변형 (vs seed)</option>
      <option value="se_morph">🔬 2D 단면 morphology (클릭→복셀 슬라이스)</option>
      <optgroup label="전기 (electrical)">
        <option value="econn">전기 연결성 — 연결/고립 (econn)</option>
        <option value="je_field">⚡ 전자 전류밀도 — 필드 (AM+카본, 논문)</option>
        <option value="ji_field">⚡ 이온 전류밀도 — 필드 (SE+SDCP, 논문)</option>
        <option value="kt_field">&#x1F525; 열류 — 필드 (|k∇T|, 多상 열전도)</option>
        <option value="jt_field">&#x1F525; Joule 발열 — hot-spot (|J|²/σ, 어디서 발열 몰리나)</option>
        <option value="je">└ 전자 — AM 입자별 (je)</option>
        <option value="je_delta">└ Δ 재분배 — bare/wetted 비율 (접점 상실)</option>
        <option value="jrxn">🔋 반응 전류밀도 — 충전 저율 (STEP4)</option>
        <option value="st4_soc">🔋 STEP4-v2 — 입자 SOC 코어-셸 (동역학·시간)</option>
        <option value="st4_face">🔋 STEP4-v2 — 표면 반응전류 면분포 (동역학·시간)</option>
      </optgroup>
      <optgroup label="도전재 (carbon)">
        <option value="additives">도전재 — 전체</option>
        <option value="add_vgcf">　└ VGCF만</option>
        <option value="add_superp">　└ Super P만</option>
        <option value="add_ptfe">　└ PTFE만</option>
        <option value="add_sdcp">　└ SDCP만</option>
        <option value="add_swcnt">　└ SWCNT만</option>
        <option value="cbd">CBD 도메인 (carbon+binder 통합상)</option>
      </optgroup>
      <optgroup label="기공 (pore / XCT)">
        <option value="pore">기공만 (pore — XCT처럼)</option>
      </optgroup>
    </select>
    <div id="view-mode-legend" style="font-size:11px;color:#9ca3af;line-height:1.4;margin-top:3px;max-height:340px;overflow-y:auto;overflow-x:hidden;padding-right:2px"></div>
    <input type="file" id="st4-file" accept=".json,application/json" style="display:none">
    <hr>
    <label style="font-size:12px"><input type="checkbox" id="clip-on"> 단면 뷰 (Y-슬라이스)</label>
    <input type="range" id="clip-pos" min="2" max="98" value="50" style="width:100%;margin-top:2px">
    <hr>
    <button data-action="analysisSummary">📊 분석 요약</button>
    <button data-action="mechReaction" title="기계(SE 소성변형·접촉) ↔ 반응(j_rxn) 공간 상관 팝업 — 관찰용(모델에 응력→반응 커플링 없음)">📊 반응↔변형</button>
    <button data-action="amCloseup">AM Close-up</button>
    <button data-action="resetView">Reset</button>
    <button data-action="screenshot">Screenshot</button>
    <label style="font-size:12px" title="Screenshot PNG 배경 — 켜짐 = 투명 (슬라이드 · 논문 위에 겹치기) · 꺼짐 = 뷰어 배경색.  모드를 바꾸면 그 모드의 기본값으로 돌아간다: 구조 모드 = 켜짐 · 전류밀도 장 (je_field · ji_field · je) = 꺼짐 (투명이면 진한 파랑 장이 흰 종이에서 깨진다)"><input type="checkbox" id="shot-transparent" checked> 투명 배경 PNG</label>
    <button data-action="colorbar" title="현재 모드의 컬러바를 논문용 6× PNG로 다운로드 (⚖ 팝업과 동일 문법)">컬러바 ⬇</button>` : `
    <label><input type="checkbox" data-layer="AM_P" checked> AM_P</label>
    <label><input type="checkbox" data-layer="AM_S" checked> AM_S</label>
    <label><input type="checkbox" data-layer="SE" checked> SE</label>
    <label><input type="checkbox" data-layer="MESH" checked> Mesh (plate)</label>
    <hr>
    <label style="font-size:12px;font-weight:600;margin-bottom:1px">View Mode</label>
    <select id="view-mode" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:2px 4px;font-size:12px">
      <option value="default">Default</option>
      <option value="brittle">Brittle Hotspots (AM)</option>
      <option value="brittle_surface">Brittle Hotspots (surface gradient)</option>
      <option value="cluster">Cluster Coloring (SE)</option>
      <option value="stress">Max contact pressure (|Fn|/A)</option>
      <option value="stress_brittle">Contact pressure + Brittle (overlay)</option>
      <option value="am_only">AM 만 — 입자 응력 (LW) · 최대 AM–AM 힘 · 접촉마다 (AM–AM · AM–SE)</option>
      <option value="se_only">SE 만 — 입자 응력 (LW · σ_VM ÷ P_ref · AM 숨김)</option>
      <option value="coverage">Coverage Heat (AM)</option>
      <option value="cn">배위수 (활물질 주위 SE · SE–SE)</option>
      <option value="se_engagement">SE engagement & pore risk</option>
      <optgroup label="Fracture (Phase A)">
        <option value="worst_fpc">Worst F/P_c per particle</option>
        <option value="am_p_skeleton">AM_P Fracture Skeleton</option>
        <option value="stress_chain">Stress Chain (AM-AM)</option>
      </optgroup>
      <optgroup label="Percolation (Phase A5/A6)">
        <option value="se_diagnostics">SE Network Diagnostics</option>
        <option value="tau_paths">Tortuosity 후보 경로 (여럿 · τ 색)</option>
      </optgroup>
      <optgroup label="기공 (pore)">
        <option value="dem_pore">기공 (빈 공간 · 격자 추정)</option>
      </optgroup>
      <optgroup label="전류 (접촉망 해)">
        <option value="net_current">⚡ 전류 흐름 (접촉 전류 밀도 A cm⁻² · 상위 접촉)</option>
      </optgroup>
    </select>
    <div id="view-mode-legend" style="font-size:11px;color:#9ca3af;line-height:1.4;margin-top:3px;max-height:340px;overflow-y:auto;overflow-x:hidden;padding-right:2px"></div>
    <hr>
    <label style="font-size:12px"><input type="checkbox" id="clip-on"> 단면 뷰 (Y-슬라이스)</label>
    <input type="range" id="clip-pos" min="2" max="98" value="50" style="width:100%;margin-top:2px">
    <hr>
    <label><input type="checkbox" id="path-toggle"> <span style="font-size:12px">Percolating Path</span></label>
    <div id="path-controls" style="display:none">
      <div style="display:flex;gap:4px;align-items:center;margin-top:3px">
        <button id="path-prev" style="background:#555;color:#fff;border:none;border-radius:3px;padding:1px 6px;cursor:pointer;font-size:13px">&lt;</button>
        <span id="path-current" style="font-size:12px;color:#e4e6f0;min-width:30px;text-align:center">-</span>
        <button id="path-next" style="background:#555;color:#fff;border:none;border-radius:3px;padding:1px 6px;cursor:pointer;font-size:13px">&gt;</button>
        <span id="path-total" style="font-size:11px;color:#7c8194">/ -</span>
      </div>
      <div id="cluster-info" style="font-size:11px;color:#e4e6f0;margin-top:3px;line-height:1.5"></div>
      <button id="path-all" style="margin-top:3px;font-size:11px" title="화면에서 고른 클러스터의 저장된 후보 경로 (최대 30) 를 한 번에 — View Mode 'Tortuosity 후보 경로 (여럿)' 로 바꾼다">▦ 이 클러스터의 모든 후보 경로</button>
    </div>
    <hr>
    <label><input type="checkbox" id="force-chain-toggle"> <span style="font-size:12px">Force Chain</span></label>
    <div id="fc-panel" style="display:none;font-size:11px;color:#e4e6f0;line-height:1.45;margin-top:3px"></div>
    <hr>
    <button data-action="pathOnly">Path Only View</button>
    <button data-action="tauPathsView" title="저장된 후보 경로 여럿을 τ 색으로 그린 창 — 창 안에서 경로 고르기 · ↻ 갱신 · 상자 안 (주기 셀 맞춤) · PNG 다운로드 (투명 · 4× · 잘림 없게 맞춤) · 컬러바 PNG (따로) · 컬러바 넣기 선택">All Paths View</button>
    <button data-action="forceChainView" title="Force chain 만 그린 창 — 접촉 쌍 색 (AM–AM · AM–SE · SE–SE) · 굵기 = 상대 힘 (5–95 백분위) · 맥락 SE · AM · 상자 안 · PNG (투명 · 4× · 잘림 없게 맞춤) · 범례 PNG 따로 · 범례 넣기 선택">Force Chain View</button>
    <button data-action="amCloseup">AM Close-up</button>
    <button data-action="amContactCloseup" title="AM 하나 + 닿은 SE · AM 과 표면 접촉 cap (노랑 = SE · 회색 = AM–AM) — PC (AM_P) · SC (AM_S) 고르기 · 상대 입자 끄면 cap 만 (Coverage 확대) · 4× 투명 PNG">AM 접촉 · Coverage 확대</button>
    <button data-action="resetView">Reset</button>
    <button data-action="screenshot">Screenshot</button>
    <label style="font-size:12px" title="Screenshot PNG 배경 — 켜짐 = 투명 (슬라이드 · 논문 위에 겹치기) · 꺼짐 = 뷰어 배경색"><input type="checkbox" id="shot-transparent" checked> 투명 배경 PNG</label>`;
  container.appendChild(div);
  // Zoom slider (bottom-right)
  const zoomDiv = document.createElement('div');
  zoomDiv.className = 'viewer-zoom';
  zoomDiv.innerHTML = `
    <button id="zoom-out">−</button>
    <input type="range" id="zoom-slider" min="30" max="350" value="200" step="5">
    <button id="zoom-in">+</button>`;
  container.appendChild(zoomDiv);
  div._zoomDiv = zoomDiv;
  // Separate info panel
  const infoDiv = document.createElement('div');
  infoDiv.className = 'viewer-info';
  infoDiv.id = 'viewer-info';
  container.appendChild(infoDiv);
  div._infoEl = infoDiv;
  return div;
}

/* ── inject CSS (once) ─────────────────────────────────────── */
function injectCSS() {
  if (document.getElementById('viewer3d-css')) return;
  const s = document.createElement('style');
  s.id = 'viewer3d-css';
  s.textContent = `
.viewer-container canvas{display:block}
.viewer-controls{position:absolute;top:10px;right:10px;background:rgba(22,25,46,.9);
  border:1px solid #2a2d3e;border-radius:8px;padding:8px 12px;display:inline-flex;flex-direction:column;gap:3px;
  font:12.5px/1.45 'Inter',sans-serif;color:#e4e6f0;z-index:10;user-select:none;width:230px;min-width:170px;max-width:440px;resize:horizontal;
  max-height:calc(100% - 20px);overflow-y:auto;overflow-x:hidden}
.viewer-controls label{display:flex;align-items:center;gap:5px;cursor:pointer;font-size:12px}
.viewer-controls hr{border:none;border-top:1px solid #2a2d3e;margin:3px 0}
.viewer-controls button{background:#555;color:#fff;border:none;border-radius:4px;padding:3px 8px;
  cursor:pointer;font-size:11px;margin-top:1px}
.viewer-controls button:hover{background:#777}
.viewer-controls input[type=range]{width:100%;min-width:0;box-sizing:border-box;margin:2px 0;accent-color:#6c8cff}
.viewer-info{position:absolute;bottom:50px;left:12px;background:rgba(22,25,46,.9);
  border:1px solid #2a2d3e;border-radius:8px;padding:8px 12px;
  font:11px/1.5 'JetBrains Mono',monospace;color:#e4e6f0;z-index:10;max-width:240px;display:none}
.viewer-zoom{position:absolute;bottom:12px;left:12px;background:rgba(22,25,46,.9);
  border:1px solid #2a2d3e;border-radius:8px;padding:6px 10px;z-index:10;
  display:flex;align-items:center;gap:6px}
.viewer-zoom button{background:#555;color:#fff;border:none;border-radius:4px;width:24px;height:24px;
  cursor:pointer;font-size:16px;line-height:1;display:flex;align-items:center;justify-content:center}
.viewer-zoom button:hover{background:#777}
.viewer-zoom input[type=range]{width:100px;accent-color:#6c8cff}
.path-modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:1000;display:flex;align-items:center;justify-content:center}
.path-modal{background:#fff;border-radius:12px;padding:20px;max-width:90vw;max-height:90vh;position:relative;overflow-y:auto;overscroll-behavior:contain}
.path-modal img{max-width:100%;max-height:75vh;border-radius:8px;border:1px solid #ddd}
.path-modal-info{margin-top:10px;font:12px/1.5 'JetBrains Mono',monospace;color:#333}
.path-modal-actions{display:flex;gap:8px;margin-top:12px;justify-content:flex-end}
.path-modal-actions button{background:#6c8cff;color:#fff;border:none;border-radius:6px;padding:6px 14px;cursor:pointer;font-size:13px}
.path-modal-actions button:hover{background:#8ba3ff}
.path-modal-close{position:absolute;top:8px;right:12px;background:none;border:none;font-size:20px;cursor:pointer;color:#888}
.data-modal-btn{display:flex;align-items:center;justify-content:center;gap:5px;width:100%;padding:7px 8px;margin:8px 0 2px 0;background:rgba(99,102,241,.16);color:#c7d2fe;border:1px solid rgba(99,102,241,.45);border-radius:6px;font:600 11px/1 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;letter-spacing:.2px;cursor:pointer;white-space:nowrap;transition:background .15s,border-color .15s,color .15s,transform .05s}
.data-modal-btn:hover{background:rgba(99,102,241,.32);border-color:#a5b4fc;color:#fff}
.data-modal-btn:active{transform:translateY(1px)}
.data-modal-btn .ico{font-size:13px;line-height:1}
.data-modal-btn .sub{font-weight:500;color:#9ca3af;font-size:10.5px;margin-left:3px}`;
  document.head.appendChild(s);
}

/* ── main init function ────────────────────────────────────── */
export function initElectrodeViewer(containerId, dataUrl) {
  injectCSS();
  const container = document.getElementById(containerId);
  if (!container) { console.error('viewer3d: container not found:', containerId); return; }
  container.classList.add('viewer-container');

  /* renderer (alpha:true so screenshots can use transparent background) */
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.setClearColor(COL.BG, 1);
  container.appendChild(renderer.domElement);

  /* scene, camera */
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 10000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.12;
  controls.enableZoom = true;
  controls.zoomSpeed = 1.0;

  /* lights */
  scene.add(new THREE.AmbientLight(0xffffff, 0.4));
  const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
  dirLight.position.set(1, 1.5, 1);
  scene.add(dirLight);

  /* state */
  const state = {
    data: null, meshes: {}, percolationOn: false, pathGroup: null,
    selectedComponent: null, infoEl: null,
    renderer, camera, scene: null,                           // st4 애니메이션 프레임 export용 핸들
    controls,                                                // All Paths View 창이 지금 화면의 시점 (target) 을 이어받는다
  };

  /* controls panel — MPM payloads get the minimal panel.  Both the per-case route
   * (/3d-mpm-data) and the standalone 도전재 viewer (/mpm-lab/data/…) serve MPM payloads. */
  const isMPM = (dataUrl || '').includes('3d-mpm-data') || (dataUrl || '').includes('/mpm-lab/');
  state.isMPM = isMPM;
  state._dataUrl = dataUrl || '';                           // for the mech↔reaction popup URL
  state.isSeed = (dataUrl || '').includes('state=seed');   // 압축 전 (loose) view
  const ctrlDiv = buildControls(container, isMPM);
  state.infoEl = ctrlDiv._infoEl || document.getElementById('viewer-info');

  /* ── data fetch & build ──────────────────────────────────── */
  state.dataUrl = dataUrl;

  /* Inline loading / error overlay so silent failures are visible.
   * Without this, fetch hangs and the user sees infinite "loading"
   * with no clue why — exactly the input_particulate_1 symptom
   * that prompted this hardening. */
  const overlay = document.createElement('div');
  overlay.style.cssText =
    'position:absolute;top:8px;left:8px;z-index:50;padding:6px 12px;'
    + 'background:rgba(0,0,0,.6);color:#e4e6f0;font-size:13px;'
    + 'border-radius:6px;font-family:ui-monospace,Menlo,monospace';
  overlay.textContent = '3D viewer 데이터 로딩 중…';
  container.appendChild(overlay);
  const fetchT0 = performance.now();
  const fetchTimer = setInterval(() => {
    const dt = ((performance.now() - fetchT0) / 1000).toFixed(0);
    overlay.textContent = `3D viewer 데이터 로딩 중… (${dt}s)`;
  }, 1000);

  fetch(dataUrl)
    .then(r => {
      if (!r.ok) throw new Error(
        `/3d-data → HTTP ${r.status} ${r.statusText}`);
      overlay.textContent = '응답 받음, JSON 파싱 중…';
      return r.json();
    })
    .then(data => {
    clearInterval(fetchTimer);
    if (data._aux_error) {
      /* Server returned base geometry but couldn't serialize aux
       * (numpy types / NaN / OOM during jsonify).  Show as a
       * non-fatal warning — viewer still renders. */
      overlay.style.background = 'rgba(180,83,9,.85)';
      overlay.style.color = '#fef3c7';
      overlay.style.fontSize = '11px';
      overlay.innerHTML =
        `⚠ aux 데이터 누락 (서버 jsonify 오류)<br>`
        + `<span style="color:#fde68a;font-size:11px">`
        + `${data._aux_error}</span>`;
      setTimeout(() => overlay.remove(), 6000);
    } else {
      overlay.remove();
    }
    state.data = data;
    buildScene(scene, camera, controls, data, state);
    wireControls(ctrlDiv, renderer, camera, controls, scene, state);

    // Setup percolating path navigation
    const clusters = (data.clusters || {}).clusters || [];
    const percClusters = clusters.filter(c => c.percolating && c.path);
    state.percClusters = percClusters;
    state.percIdx = 0;

    const totalEl = ctrlDiv.querySelector('#path-total');
    const currentEl = ctrlDiv.querySelector('#path-current');
    const infoEl = ctrlDiv.querySelector('#cluster-info');
    const prevBtn = ctrlDiv.querySelector('#path-prev');
    const nextBtn = ctrlDiv.querySelector('#path-next');

    if (totalEl) totalEl.textContent = `/ ${percClusters.length}`;

    const pathControls = ctrlDiv.querySelector('#path-controls');
    const pathToggle = ctrlDiv.querySelector('#path-toggle');

    state.currentPathIdx = 0;

    function showPercCluster(clusterIdx, pathIdx) {
      if (!percClusters.length) { if (infoEl) infoEl.innerHTML = 'No percolating'; return; }
      clusterIdx = ((clusterIdx % percClusters.length) + percClusters.length) % percClusters.length;
      state.percIdx = clusterIdx;
      const origIdx = clusters.indexOf(percClusters[clusterIdx]);
      const cluster = percClusters[clusterIdx];
      const allPaths = cluster.paths || (cluster.path ? [cluster.path] : []);
      const pi = pathIdx !== undefined ? pathIdx : 0;
      highlightCluster(origIdx, scene, state, infoEl, pi);
      if (currentEl) currentEl.textContent = `${clusterIdx+1}-${pi+1}`;
      if (totalEl) totalEl.textContent = `/ ${percClusters.length} (${allPaths.length}경로)`;
    }

    function clearPath() {
      if (state.pathGroup) { scene.remove(state.pathGroup); state.pathGroup = null; }
      resetSEColors(state);
      if (infoEl) infoEl.innerHTML = '';
      if (currentEl) currentEl.textContent = '-';
    }

    if (pathToggle) pathToggle.addEventListener('change', () => {
      if (pathToggle.checked) {
        pathControls.style.display = 'block';
        state.currentPathIdx = 0;
        if (percClusters.length > 0) showPercCluster(state.percIdx, 0);
      } else {
        pathControls.style.display = 'none';
        clearPath();
      }
    });

    if (prevBtn) prevBtn.addEventListener('click', () => {
      const pi = (state.currentPathIdx || 0) - 1;
      if (pi < 0) {
        // 이전 클러스터의 마지막 path
        const prevCluster = percClusters[((state.percIdx - 1) + percClusters.length) % percClusters.length];
        const prevPaths = prevCluster.paths || [prevCluster.path];
        showPercCluster(state.percIdx - 1, prevPaths.length - 1);
      } else {
        showPercCluster(state.percIdx, pi);
      }
    });
    if (nextBtn) nextBtn.addEventListener('click', () => {
      const curCluster = percClusters[state.percIdx];
      const curPaths = curCluster.paths || [curCluster.path];
      const pi = (state.currentPathIdx || 0) + 1;
      if (pi >= curPaths.length) {
        // 다음 클러스터의 첫 path
        showPercCluster(state.percIdx + 1, 0);
      } else {
        showPercCluster(state.percIdx, pi);
      }
    });
    // ▦ 이 클러스터의 모든 후보 경로 — 화면에서 고른 클러스터 (highlightCluster 가 적은 번호) 로 View Mode 'tau_paths' (10-07)
    const allBtn = ctrlDiv.querySelector('#path-all');
    if (allBtn) allBtn.addEventListener('click', () => tauPathsShowCluster(state, state.currentClusterIdx));

    animate();
  }).catch(err => {
    console.error('viewer3d: failed to load data', err);
    clearInterval(fetchTimer);
    overlay.style.background = 'rgba(127,29,29,.85)';
    overlay.style.color = '#fee2e2';
    overlay.style.maxWidth = 'calc(100% - 24px)';
    overlay.style.whiteSpace = 'pre-wrap';
    overlay.style.lineHeight = '1.5';
    overlay.innerHTML =
      `<b>3D viewer 로딩 실패</b>\n`
      + `URL: <code style="font-size:12px">${dataUrl}</code>\n`
      + `Error: ${err && err.message ? err.message : String(err)}\n\n`
      + `<span style="color:#fca5a5;font-size:12px">`
      + `브라우저 DevTools Console / Network 탭에서 자세한 trace 확인 가능.`
      + `</span>`;
  });

  /* ── animation loop ──────────────────────────────────────── */
  function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  }

  /* resize */
  const ro = new ResizeObserver(() => {
    const w = container.clientWidth, h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });
  ro.observe(container);

  /* cluster input is handled via event listener in data fetch callback */
}

/* ── build scene from data ─────────────────────────────────── */
function buildScene(scene, camera, controls, data, state) {
  state.scene = scene;  // stash for view-mode overlays (e.g. brittle glow group)
  const box = data.box;
  // Z-up coordinate system: Three.js Y-up → swap Y↔Z for display
  // Data: x, y (horizontal), z (up=electrode height)
  // Three.js: x, y(=data z, up), z(=data y)
  const cx = (box.x_min + box.x_max) / 2;
  const cy = (box.z_min + box.z_max) / 2;  // data Z → Three.js Y (up)
  const cz = (box.y_min + box.y_max) / 2;  // data Y → Three.js Z
  const bw = box.x_max - box.x_min;
  const bh = box.z_max - box.z_min;  // height = data Z range
  const bd = box.y_max - box.y_min;
  const maxDim = Math.max(bw, bh, bd);

  /* camera position - isometric-ish view */
  camera.position.set(cx + maxDim * 1.2, cy + maxDim * 0.8, cz + maxDim * 1.2);
  controls.target.set(cx, cy, cz);
  controls.update();
  state.defaultCamPos = camera.position.clone();
  state.defaultTarget = controls.target.clone();

  /* set zoom limits based on data size */
  controls.minDistance = maxDim * 0.3;
  controls.maxDistance = maxDim * 4;

  /* bounding box wireframe */
  const bbGeo = new THREE.BoxGeometry(bw, bh, bd);
  const bbMat = new THREE.LineBasicMaterial({ color: 0x888888 });
  const bbEdges = new THREE.EdgesGeometry(bbGeo);
  const bbLine = new THREE.LineSegments(bbEdges, bbMat);
  bbLine.position.set(cx, cy, cz);
  bbLine.userData.isDecoration = true;
  scene.add(bbLine);

  /* grid at bottom (Y=0 in Three.js = Z=0 in data) */
  const gridSize = Math.max(bw, bd) * 1.2;
  const grid = new THREE.GridHelper(gridSize, 20, 0xcccccc, 0xe0e0e0);
  grid.position.set(cx, box.z_min, cz);
  grid.userData.isDecoration = true;
  scene.add(grid);

  /* axis labels (Z-up convention) */
  addAxisLabels(scene, box);

  /* group particles by type */
  const groups = { AM_P: [], AM_S: [], SE: [], OTHER: [] };
  const idIndex = {};
  data.particles.forEach((p, i) => {
    (groups[p.type] || groups.OTHER).push(p);   // ★ 10-02 — 맵에 없는 이름 (T3 등) 도 버리지 않는다 (옛 판: 조용히 안 그렸다 · WEB-01)
    idIndex[p.id] = p;
  });
  state.idIndex = idIndex;

  /* instanced meshes.
   * Atoms-only mode = process view (no type distinction) → all light grey — ★ 10-02 (1저자 *"입자간의 구분이 없잖아"*):
   *   이제 **이름이 하나라도 모르는 것일 때만** (덱 없이 반지름 되돌림 규칙 → 이름이 틀렸을 수 있다) 회색이다.
   *   이름이 전부 AM_P · AM_S · SE 면 (덱 판독 · 사용자 type_map) 전체 모드와 같은 상별 색 · 조명.
   * Full mode = per-type colouring (AM_P dark, AM_S mid-grey, SE yellow). */
  const atomsOnly = !!data.atoms_only;
  const phaseKnown = groups.OTHER.length === 0;
  const grayView = atomsOnly && !phaseKnown;
  if (grayView) {
    state.meshes.AM_P = createInstancedSpheres(groups.AM_P, 16, COL.ATOMS_ONLY, 1.0, false);
    state.meshes.AM_S = createInstancedSpheres(groups.AM_S, 16, COL.ATOMS_ONLY, 1.0, false);
    state.meshes.SE   = createInstancedSpheres(groups.SE,   16, COL.ATOMS_ONLY, 1.0, false);
    // Strong directional + low ambient: lit tops read near-white, shadow
    // undersides go dark so spheres have clear rim definition (matches
    // typical 3D-render reference: bright highlight + deep shadow).
    scene.traverse(obj => {
      if (obj.isAmbientLight)      obj.intensity = 0.3;
      else if (obj.isDirectionalLight) obj.intensity = 0.9;
    });
  } else {
    state.meshes.AM_P = createInstancedSpheres(groups.AM_P, 16, COL.AM_P, 1.0, false);
    state.meshes.AM_S = createInstancedSpheres(groups.AM_S, 16, COL.AM_S, 1.0, false);
    state.meshes.SE   = createInstancedSpheres(groups.SE,   12, COL.SE, OPA.SE, true);
  }
  if (groups.OTHER.length) state.meshes.OTHER = createInstancedSpheres(groups.OTHER, 12, COL.ATOMS_ONLY, 1.0, false);
  state.atomsOnly = atomsOnly;
  state.seParticles = groups.SE;
  state.amParticles = [...groups.AM_P, ...groups.AM_S];
  state.amPParticles = groups.AM_P;
  state.amSParticles = groups.AM_S;

  Object.values(state.meshes).forEach(m => { if (m) scene.add(m); });

  /* compaction-plate STL mesh (DEM) — OR, for MPM, the compacted-SE surface.
   * For MPM colour it like the DEM SE (gold), not the blue plate; keep the
   * see-through opacity so the AM spheres stay visible through the SE shell. */
  if (data.mesh_triangles && data.mesh_triangles.length > 0) {
    state.meshes.MESH = buildPlateMesh(data.mesh_triangles,
      data.kind === 'mpm' ? { color: COL.SE } : null);
    if (state.meshes.MESH) scene.add(state.meshes.MESH);
  }
}

/* ── compaction-plate mesh from STL triangles ──────────────── */
function buildPlateMesh(triangles, opts) {
  if (!triangles || !triangles.length) return null;
  opts = opts || {};
  const positions = new Float32Array(triangles.length * 9);
  let p = 0;
  // Z-up: data (x,y,z) → Three.js (x,z,y)
  triangles.forEach(tri => {
    for (let i = 0; i < 3; i++) {
      positions[p++] = tri[i][0];  // x
      positions[p++] = tri[i][2];  // data z → Three.js y (up)
      positions[p++] = tri[i][1];  // data y → Three.js z
    }
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.computeVertexNormals();
  const mat = new THREE.MeshPhongMaterial({
    color: opts.color != null ? opts.color : COL.MESH,
    transparent: true,
    opacity: opts.opacity != null ? opts.opacity : OPA.MESH,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  return new THREE.Mesh(geo, mat);
}

/* ── instanced sphere builder ──────────────────────────────── */
// NOTE: Three.js multiplies instanceColor by material.color in the shader.
// Keep material.color = white so per-instance setColorAt() values render
// faithfully (otherwise dark base colors like AM_P=0x222222 wash out the
// brittle-mode highlights yellow→red into near-black).
function createInstancedSpheres(particles, segments, color, opacity, transparent) {
  if (!particles.length) return null;
  const geo = new THREE.SphereGeometry(1, segments, segments);
  const mat = new THREE.MeshPhongMaterial({
    color: 0xffffff, transparent, opacity, depthWrite: !transparent, side: THREE.FrontSide,
  });
  const mesh = new THREE.InstancedMesh(geo, mat, particles.length);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  particles.forEach((p, i) => {
    dummy.position.set(p.x, p.z, p.y);  // Z-up: swap Y↔Z
    dummy.scale.setScalar(p.r);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.setHex(color));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.userData.particles = particles;
  mesh.userData.baseColor = color;
  return mesh;
}

/* ── high-resolution screenshot helper ─────────────────────── *
 * Temporarily resizes the renderer to `scale`× its current size (with
 * pixelRatio=1 so dimensions are controlled exactly), renders once,
 * grabs a PNG data URL, and restores the original viewport. Uses the
 * `updateStyle=false` flag on setSize so the on-screen CSS size is
 * untouched and nothing flickers for the user.
 *
 * Typical container ~1000×800 → scale=4 → 4000×3200 ≈ 13 MP PNG.
 * File size is large (a few MB per shot) but suitable for paper figures.
 */
function captureHighRes(renderer, scene, camera, scale = 4) {
  const origSize = new THREE.Vector2();
  renderer.getSize(origSize);
  const origPixelRatio = renderer.getPixelRatio();
  const targetW = Math.round(origSize.x * scale);
  const targetH = Math.round(origSize.y * scale);

  renderer.setPixelRatio(1);
  renderer.setSize(targetW, targetH, false);
  renderer.render(scene, camera);
  const dataUrl = renderer.domElement.toDataURL('image/png');

  renderer.setPixelRatio(origPixelRatio);
  renderer.setSize(origSize.x, origSize.y, false);
  renderer.render(scene, camera);
  return dataUrl;
}

/* ── Screenshot 배경 — 조작판 ☑ "투명 배경 PNG" (#shot-transparent) ──── *
 * 기본값 = 옛 동작 그대로 (7a6a43c93): 구조 모드는 투명 (PPT · 논문 위에 겹치기), 전류밀도 장 모드
 * (je_field · ji_field · je) 는 뷰어 배경색 — 투명 PNG 는 진한 파랑 (차가운) 장을 흰 종이에서 깨뜨린다
 * (je_delta 는 coolwarm · 흰 중앙이라 투명 그대로).  체크박스는 모드를 바꿀 때마다 그 모드의 기본값으로
 * 돌아가고 (보이는 상태 = 찍힐 배경), 저자가 바꾸면 그대로 따른다 — 장 모드도 투명 (opt-in) · 구조 모드도 불투명. */
const SHOT_OPAQUE_MODES = ['je_field', 'ji_field', 'je'];
function shotTransparentDefault(mode) {
  return !SHOT_OPAQUE_MODES.includes(mode || '');
}

/* Screenshot 한 장 — 장식 (bbox · grid · 축 글자) 을 숨기고 배경을 정해 scale× 로 찍은 뒤 전부 되돌린다.
 * transparent = 지우기 알파 0 · scene.background 없음  /  아니면 뷰어 배경색 (COL.BG) 불투명. */
function captureScreenshotPNG(renderer, scene, camera, transparent, scale = 6) {
  const hiddenDecorations = [];
  scene.traverse((obj) => {
    if (obj.userData && obj.userData.isDecoration && obj.visible) {
      obj.visible = false;
      hiddenDecorations.push(obj);
    }
  });
  const prevBg = scene.background;
  const prevClear = new THREE.Color();
  renderer.getClearColor(prevClear);
  const prevAlpha = renderer.getClearAlpha();
  if (transparent) { scene.background = null; renderer.setClearColor(0x000000, 0); }
  else { scene.background = new THREE.Color(COL.BG); renderer.setClearColor(COL.BG, 1); }
  try {
    // 6× supersampled capture (paper-grade PNG — ~6000px on a 1000px canvas)
    return captureHighRes(renderer, scene, camera, scale);
  } finally {
    // Restore background + decorations
    scene.background = prevBg;
    renderer.setClearColor(prevClear, prevAlpha);
    hiddenDecorations.forEach(obj => { obj.visible = true; });
    renderer.render(scene, camera);
  }
}

/* ── save-with-dialog helper ───────────────────────────────── *
 * Uses File System Access API (showSaveFilePicker) when available
 * to prompt native "Save As" dialog. Falls back to <a> download
 * (auto-saves to Downloads folder) for browsers without the API.
 *
 * dataUrl     : image/png data URL from canvas.toDataURL()
 * defaultName : suggested filename shown in dialog
 * btn         : button element whose textContent is flashed to '✓ Saved'
 * resetLabel  : original button text to restore after flash
 */
async function saveWithDialog(dataUrl, defaultName, btn, resetLabel) {
  const flash = (msg) => {
    if (btn) {
      const orig = resetLabel || btn.textContent;
      btn.textContent = msg;
      setTimeout(() => { btn.textContent = orig; }, 1500);
    }
  };
  // Convert dataURL to Blob
  const byteStr = atob(dataUrl.split(',')[1]);
  const ab = new ArrayBuffer(byteStr.length);
  const ia = new Uint8Array(ab);
  for (let i = 0; i < byteStr.length; i++) ia[i] = byteStr.charCodeAt(i);
  const blob = new Blob([ab], { type: 'image/png' });

  // Try File System Access API (prompts native Save As dialog)
  if (window.showSaveFilePicker) {
    try {
      const handle = await window.showSaveFilePicker({
        suggestedName: defaultName,
        types: [{ description: 'PNG image', accept: { 'image/png': ['.png'] } }],
      });
      const writable = await handle.createWritable();
      await writable.write(blob);
      await writable.close();
      flash('✓ Saved');
      return;
    } catch (e) {
      if (e.name === 'AbortError') {
        // User cancelled — do nothing
        return;
      }
      console.warn('showSaveFilePicker failed, falling back:', e);
    }
  }
  // Fallback: auto-download to browser's Downloads folder
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = defaultName;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
  flash('✓ Downloaded');
}

/* ── axis labels using sprite text ─────────────────────────── */
function addAxisLabels(scene, box) {
  // Z-up: X→right, Y→depth(Three.js Z), Z→up(Three.js Y)
  const labels = [
    { text: 'X (μm)', pos: [box.x_max + 5, box.z_min, (box.y_min+box.y_max)/2] },
    { text: 'Y (μm)', pos: [(box.x_min+box.x_max)/2, box.z_min, box.y_max + 5] },
    { text: 'Z (μm)', pos: [box.x_min - 5, box.z_max + 5, (box.y_min+box.y_max)/2] },
  ];
  labels.forEach(l => {
    const canvas = document.createElement('canvas');
    canvas.width = 512; canvas.height = 128;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#000000';
    ctx.font = 'bold 72px Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(l.text, 256, 64);
    const tex = new THREE.CanvasTexture(canvas);
    const mat = new THREE.SpriteMaterial({ map: tex, depthWrite: false });
    const sprite = new THREE.Sprite(mat);
    sprite.position.set(...l.pos);
    sprite.scale.set(20, 8, 1);
    sprite.userData.isDecoration = true;
    sprite.userData.isAxisLabel = true;
    scene.add(sprite);
  });
}

/* ── SE percolation colouring ──────────────────────────────── */
function applyPercolation(state, on) {
  state.percolationOn = on;
  const mesh = state.meshes.SE;
  if (!mesh) return;
  const particles = mesh.userData.particles;
  const perc = state.data.percolation || {};
  const topSet = new Set(perc.top_reachable || []);
  const botSet = new Set(perc.bottom_se || []);
  const topSESet = new Set(perc.top_se || []);
  const col = new THREE.Color();

  particles.forEach((p, i) => {
    if (on) {
      if (botSet.has(p.id)) { col.setHex(COL.SE_BOTTOM); }
      else if (topSESet.has(p.id)) { col.setHex(COL.SE_TOP); }
      else if (topSet.has(p.id)) { col.setHex(COL.SE_TOP_REACH); }
      else { col.setHex(COL.SE_NON_REACH); }
    } else {
      col.setHex(COL.SE);
    }
    mesh.setColorAt(i, col);
  });
  mesh.instanceColor.needsUpdate = true;

  /* adjust per-instance opacity via material - we use a single material so set average */
  if (on) {
    mesh.material.opacity = OPA.SE_REACH;
  } else {
    mesh.material.opacity = OPA.SE;
  }
}

/* ── Cluster highlight by index ────────────────────────────── */
function highlightCluster(idx, scene, state, infoEl, pathIdx) {
  const particles = state.seParticles;
  if (!particles) return;

  /* clear previous */
  if (state.pathGroup) { scene.remove(state.pathGroup); state.pathGroup = null; }
  resetSEColors(state);

  const clusterList = ((state.data.clusters || {}).clusters) || [];
  if (idx < 0 || idx >= clusterList.length) {
    state.currentClusterIdx = null;                     // 선택 없음 — Path Only View 가 옛 선택을 열지 않게
    if (infoEl) infoEl.innerHTML = '';
    return;
  }

  const cluster = clusterList[idx];
  const allPaths = cluster.paths || (cluster.path ? [cluster.path] : []);
  // ★ 10-07 — Path Only View 가 화면의 클러스터를 연다.  옛 판은 이 번호를 아무도 쓰지 않아 팝업이 늘 0 번
  //   클러스터 (같은 번호의 다른 경로) 를 열었다 (webapp/test_dem_pore_path_view.py P1 · P2).
  state.currentClusterIdx = idx;
  state.currentClusterPaths = allPaths;
  state.currentPathIdx = pathIdx || 0;

  /* Path ON: cluster = blue, rest = yellow, all opacity 0.1 */
  const clusterSet = new Set(cluster.ids);
  const mesh = state.meshes.SE;
  const col = new THREE.Color();
  particles.forEach((p, i) => {
    if (clusterSet.has(p.id)) {
      col.setHex(0x2196F3);  // blue
    } else {
      col.setHex(COL.SE);    // yellow
    }
    mesh.setColorAt(i, col);
  });
  mesh.instanceColor.needsUpdate = true;
  mesh.material.opacity = 0.05;

  /* info text */
  const pi = state.currentPathIdx;
  let html = `<b>#${idx}</b> ${cluster.size}개`;
  html += cluster.percolating ? ` <span style="color:#34D399">✓</span>` : ` <span style="color:#F87171">✗</span>`;
  if (allPaths.length > 1) {
    const cat = allPaths[pi]?.category || '';
    const catLabel = cat === 'best' ? '🟢best' : cat === 'worst' ? '🔴worst' : '🟡mean';
    html += `<br>Path ${pi+1}/${allPaths.length} ${catLabel}`;
  }

  /* draw selected path */
  const path = allPaths[pi];
  if (path && path.ids) {
    const pts = path.ids.map(id => {
      const p = state.idIndex[id];
      return p ? new THREE.Vector3(p.x, p.z, p.y) : null;
    }).filter(Boolean);

    if (pts.length >= 2) {
      const group = new THREE.Group();
      const box = state.data.box;
      const halfX = (box.x_max - box.x_min) / 2;
      const halfY = (box.y_max - box.y_min) / 2;

      /* draw segments, detect periodic jumps */
      const mkSphere = (pos, color, size) => {
        const g = new THREE.SphereGeometry(size || 1.8, 12, 12);
        const m = new THREE.MeshPhongMaterial({ color });
        const s = new THREE.Mesh(g, m);
        s.position.copy(pos);
        return s;
      };

      for (let j = 0; j < pts.length - 1; j++) {
        const a = pts[j], b = pts[j+1];
        // Check periodic jump: x or z (=data y) distance > half box
        const dx = Math.abs(a.x - b.x);
        const dz = Math.abs(a.z - b.z);  // Three.js z = data y
        const isPeriodic = dx > halfX || dz > halfY;

        if (isPeriodic) {
          // Mark both ends with red spheres, skip the tube
          group.add(mkSphere(a, 0xFF0000, 0.5));
          group.add(mkSphere(b, 0xFF0000, 0.5));
        } else {
          const seg = new THREE.TubeGeometry(
            new THREE.LineCurve3(a, b), 1, 0.5, 6, false
          );
          const mat = new THREE.MeshPhongMaterial({
            color: COL.PATH, emissive: COL.PATH, emissiveIntensity: 0.3,
          });
          group.add(new THREE.Mesh(seg, mat));
        }
      }

      /* start(bottom cyan) / end(top red) markers */
      group.add(mkSphere(pts[0], 0x22D3EE, 1.8));
      group.add(mkSphere(pts[pts.length - 1], 0xF87171, 1.8));

      scene.add(group);
      state.pathGroup = group;

      html += `<br>τ=${path.tortuosity} L=${path.path_length}μm`;
    }
  }

  if (infoEl) infoEl.innerHTML = html;
}

function resetSEColors(state) {
  const mesh = state.meshes.SE;
  if (!mesh) return;
  const col = new THREE.Color(COL.SE);
  const particles = state.seParticles || [];
  particles.forEach((p, i) => mesh.setColorAt(i, col));
  mesh.instanceColor.needsUpdate = true;
  mesh.material.opacity = OPA.SE;  // back to 0.85
}

/* round point sprite (soft disc) — raw THREE.Points draw hard SQUARES; cached radial-alpha texture */
function roundDotTex() {
  if (!roundDotTex._t) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const c2 = cv.getContext('2d');
    const rg = c2.createRadialGradient(32, 32, 0, 32, 32, 30);
    rg.addColorStop(0.0, 'rgba(255,255,255,1)');
    rg.addColorStop(0.75, 'rgba(255,255,255,1)');
    rg.addColorStop(1.0, 'rgba(255,255,255,0)');
    c2.fillStyle = rg; c2.beginPath(); c2.arc(32, 32, 30, 0, 2 * Math.PI); c2.fill();
    roundDotTex._t = new THREE.CanvasTexture(cv);
  }
  return roundDotTex._t;
}

/* CBD-style carbon CLUSTER DOMAINS — currently UNWIRED (user pref 2026-07-10: the econn mode
 * shows AM connectivity only; keep this for a future carbon-network / STEP3 mode):
 * the CONDUCTIVE additive geometry (phases 2 VGCF · 3 SuperP · 5 SDCP; PTFE 4 = e-insulator,
 * NOT drawn — it is not in the econn graph) is grouped into clusters by voxel-adjacency
 * union-find (0.3µm, ≈ the payload's econn labelling) and each cluster is rendered as a FUSED
 * translucent blob of soft discs — reads like the carbon-binder-domain (CBD) phase, one colour
 * per cluster (golden-angle categorical HSL).  So: clusters read APART by colour, and the
 * cluster COUNT reads at a glance (85 film mega-sheets = few big patches; 32k bulk chains =
 * confetti).  Clustering runs on the DISPLAYED (subsampled) geometry → the displayed count can
 * differ from the full-res econn_summary number; the legend shows both (summary = quantitative).
 * Returns {shown, nClusters, biggestPct} or null. */
function buildEconnClusters(state) {
  const COND = new Set([2, 3, 5]);
  const fibres = ((state.data && state.data.additive_fibres) || []).filter(f => COND.has(f.phase));
  const fibrePh = new Set(fibres.map(f => f.phase));
  const loose = ((state.data && state.data.additive_points) || [])
    .filter(p => COND.has(p[3]) && !fibrePh.has(p[3]));
  const ents = [];                                   // entity = one fibre (vertices move together) or one loose pt
  for (const f of fibres) ents.push(f.pts);
  for (const p of loose) ents.push([[p[0], p[1], p[2]]]);
  if (!ents.length) return null;
  const parent = Array.from({ length: ents.length }, (_, i) => i);
  const find = (a) => { while (parent[a] !== a) { parent[a] = parent[parent[a]]; a = parent[a]; } return a; };
  const union = (a, b) => { const ra = find(a), rb = find(b); if (ra !== rb) parent[ra] = rb; };
  const VOX = 0.3;                                   // µm — matches econn vox_um
  const occ = new Map();                             // voxel key → first entity seen there
  for (let e = 0; e < ents.length; e++) {
    for (const q of ents[e]) {
      const i = Math.floor(q[0] / VOX), j = Math.floor(q[1] / VOX), k = Math.floor(q[2] / VOX);
      for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) for (let dk = -1; dk <= 1; dk++) {
        const key = (i + di) + '_' + (j + dj) + '_' + (k + dk);
        const o = occ.get(key);
        if (o === undefined) { if (!di && !dj && !dk) occ.set(key, e); }
        else if (o !== e) union(e, o);
      }
    }
  }
  const rootIdx = new Map(); const sizes = [];
  const clOf = new Array(ents.length);
  for (let e = 0; e < ents.length; e++) {
    const r = find(e);
    if (!rootIdx.has(r)) { rootIdx.set(r, rootIdx.size); sizes.push(0); }
    clOf[e] = rootIdx.get(r);
    sizes[clOf[e]] += ents[e].length;
  }
  const nCl = rootIdx.size;
  const nPts = ents.reduce((a, b) => a + b.length, 0);
  // categorical colour per cluster: golden-angle hue → adjacent ids maximally apart; mid lightness
  // so the translucent blobs stay readable on the white canvas
  const cc = new THREE.Color();
  const grp = new THREE.Group();
  const pos = new Float32Array(nPts * 3), col = new Float32Array(nPts * 3);
  let w = 0;
  for (let e = 0; e < ents.length; e++) {
    cc.setHSL(((clOf[e] * 137.508) % 360) / 360, 0.72, 0.46);
    for (const q of ents[e]) {
      pos[3 * w] = q[0]; pos[3 * w + 1] = q[2]; pos[3 * w + 2] = q[1];   // Z-up swap
      col[3 * w] = cc.r; col[3 * w + 1] = cc.g; col[3 * w + 2] = cc.b; w++;
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  // CBD look = two fused layers: a wide faint halo (domain body) + a smaller firmer core.
  // Both x-ray (depthTest off) so the domains show threading between the opaque AM.
  for (const [sz, op] of [[1.5, 0.16], [0.65, 0.55]]) {
    const pm = new THREE.Points(g, new THREE.PointsMaterial({
      size: sz, vertexColors: true, sizeAttenuation: true, depthTest: false, depthWrite: false,
      map: roundDotTex(), transparent: true, opacity: op, alphaTest: 0.05 }));
    pm.renderOrder = 999; grp.add(pm);
  }
  state.additivePointGroup = grp;                    // reuse the mode-switch cleanup hook
  if (state.scene) state.scene.add(grp);
  const biggest = sizes.length ? Math.max(...sizes) : 0;
  return { shown: nPts, nClusters: nCl, biggestPct: nPts ? 100 * biggest / nPts : 0 };
}

/* Build the conductive-additive point cloud (payload additive_points: [x,y,z,phase]) and add it to
 * the scene as state.additivePointGroup.  Used both as a subtle overlay on the Default view (so the
 * carbon is visible inside the normal AM/SE structure) and as the prominent 도전재 mode.  Points draw
 * x-ray (depthTest off, renderOrder 999) so they show through opaque SE/AM.  `only` filters one phase. */
function buildCarbonOverlay(state, only, size, colorOverride) {
  // colorOverride: a single colour for all carbon (e.g. soft black in the Default overlay so it reads
  // SEM-like and doesn't drown the structure).  null → per-phase colours (cyan VGCF) for the 도전재 mode.
  const PHCOL = { 2: 0x22d3ee, 3: 0xec4899, 4: 0xf59e0b, 5: 0xff3b30, 6: 0x22c55e };   // VGCF cyan · Super P magenta · PTFE amber · SWCNT sheath green(A14) ·
  //   SDCP RED (was lime — lime sank into the olive-brown blend thousands of x-ray fibre lines make; red is the
  //   complement of that mush so the 0.3µm particles pop.  vs SuperP magenta: red 5° vs pink 330°, still distinct)
  const colOf = (ph) => (colorOverride != null ? colorOverride : (PHCOL[ph] || 0x22d3ee));
  const fibres = (state.data && state.data.additive_fibres) || [];   // [{phase, pts:[[x,y,z]…]}]
  const pts0 = (state.data && state.data.additive_points) || [];
  const grp = new THREE.Group();
  let n = 0;
  const cc = new THREE.Color();
  // periodic x,y: when a fibre wraps the boundary its two endpoints sit on opposite sides, so the
  // polyline would draw a chord across the whole RVE.  Skip any segment that jumps > half the box.
  const box = (state.data && state.data.box) || {};
  const halfX = ((box.x_max || 50) - (box.x_min || 0)) * 0.5;
  const halfY = ((box.y_max || 50) - (box.y_min || 0)) * 0.5;
  // fibres (VGCF/PTFE) → individual lines (a fibre is a discrete rod, not a continuum)
  if (fibres.length) {
    const segPos = [], segCol = [];      // main carbon (per-phase colour, or soft-black in Default)
    const binPos = [], binCol = [];      // PTFE binder in Default mode → faint whitish, blended-in
    for (const f of fibres) {
      if (only && f.phase !== only) continue;
      // In the Default overlay (colorOverride set), PTFE reads as a faint off-white binder film
      // (polymer binder is light, not black) so it "blends" into the structure instead of standing
      // out as hard rods.  The dedicated 도전재 / PTFE-only modes keep PTFE amber (colorOverride null).
      const binder = (colorOverride != null && f.phase === 4);
      cc.set(binder ? 0xe6decb : colOf(f.phase));
      // per-fibre thickness (PTFE roll-fibrillation: d∝√(V_i/L_i) — thick short stub vs thin long strand).
      // WebGL line width is unreliable, so thickness is shown as BRIGHTNESS: thick fibrils read solid, thin
      // strands fade out (d is a relative Ø, median ~1; clamp the tail).  Uniform fibres (VGCF, no d) → 1.
      let tf = 1.0;
      if (f.d != null) { const d = Math.max(0.5, Math.min(2.0, f.d)); tf = 0.4 + 0.6 * ((d - 0.5) / 1.5); }
      const cr = cc.r * tf, cg = cc.g * tf, cb = cc.b * tf;
      const P = f.pts;
      const sp = binder ? binPos : segPos, sc = binder ? binCol : segCol;
      for (let i = 0; i + 1 < P.length; i++) {           // Z-up swap (x,z,y) per vertex
        const a = P[i], b = P[i + 1];
        if (Math.abs(a[0] - b[0]) > halfX || Math.abs(a[1] - b[1]) > halfY) continue;   // periodic wrap chord
        sp.push(a[0], a[2], a[1], b[0], b[2], b[1]);
        sc.push(cr, cg, cb, cr, cg, cb);
        n++;
      }
    }
    const mkLines = (pos, colr, opacity) => {
      if (!pos.length) return;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(colr, 3));
      const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({
        vertexColors: true, depthTest: false, depthWrite: false, transparent: true, opacity }));
      lines.renderOrder = 999; grp.add(lines);
    };
    mkLines(segPos, segCol, 1.0);
    mkLines(binPos, binCol, 0.6);        // binder drawn faint so it blends into the Default view
  }
  // points: only for phases NOT already drawn as fibre/chain lines (avoids double-render — SuperP is
  // now branched chains too, so it's in additive_fibres; a payload without fibre data falls back to points)
  const fibrePhases = new Set(fibres.map(f => f.phase));
  const pts = pts0.filter(p => (!only || p[3] === only) && !fibrePhases.has(p[3]));
  if (pts.length) {
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(pts.length * 3), col = new Float32Array(pts.length * 3);
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];
      cc.set(colOf(p[3]));
      col[3 * i] = cc.r; col[3 * i + 1] = cc.g; col[3 * i + 2] = cc.b;
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    // round-dot sprite (raw THREE.Points draw hard squares — user-reported blocky pixels)
    const pm = new THREE.Points(g, new THREE.PointsMaterial({
      size, vertexColors: true, sizeAttenuation: true, depthTest: false, depthWrite: false,
      map: roundDotTex(), transparent: true, alphaTest: 0.3 }));
    pm.renderOrder = 999; grp.add(pm); n += pts.length;
  }
  if (n === 0) return 0;
  state.additivePointGroup = grp;                          // a Group (lines + points) — cleanup traverses it
  if (state.scene) state.scene.add(grp);
  return n;
}

/* ── #4b: 2D 단면 morphology (클릭 → 그 위치 초미세 복셀 슬라이스) ──────────────
 * payload.se_morph_points([x,y,z]µm)로 3D를 클릭한 지점의 두께(z) 얇은 슬랩을 x-y 복셀
 * 래스터로 재구성.  좌=상 지도(AM_P/AM_S/SE/void), 우=SE 그레인색(위치-해시 hue) → SE가
 * AM 사이 void를 어떻게 채웠는지 실시간 확인.  viz_se_voxel_2d의 브라우저 판. */
function _morphGrainHue(x, y, z) {                              // ~0.6µm 셀 위치-해시 → 그레인색
  const q = 0.6;
  let h = (Math.floor(x / q) * 73856093) ^ (Math.floor(y / q) * 19349663) ^ (Math.floor(z / q) * 83492791);
  return ((h >>> 0) % 360) / 360;
}
function _hsl2rgb(h, s, l) {                                    // h,s,l∈[0,1] → [r,g,b] 0-255
  const a = s * Math.min(l, 1 - l);
  const f = n => { const k = (n + h * 12) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); };
  return [f(0), f(8), f(4)];
}
function _ensureMorphOverlay(state) {
  if (state._morphOverlay) return state._morphOverlay;
  const host = state.renderer.domElement.parentElement;
  const wrap = document.createElement('div');
  wrap.style.cssText = 'position:absolute;right:8px;bottom:8px;z-index:60;background:rgba(8,11,22,.94);'
    + 'border:1px solid #2a3350;border-radius:8px;padding:8px 8px 6px;font:11px ui-monospace,Menlo,monospace;'
    + 'color:#cbd5e1;box-shadow:0 4px 18px rgba(0,0,0,.5)';
  const bar = document.createElement('div');
  bar.style.cssText = 'display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:5px';
  bar.innerHTML = '<b style="color:#e2e8f0">🔬 2D 단면 morphology</b>';
  const close = document.createElement('span');
  close.textContent = '✕'; close.title = '닫기';
  close.style.cssText = 'cursor:pointer;color:#94a3b8;padding:0 4px';
  close.onclick = () => { wrap.style.display = 'none'; };
  bar.appendChild(close);
  const cv = document.createElement('canvas');
  cv.style.cssText = 'display:block;image-rendering:pixelated;border-radius:4px';
  const rd = document.createElement('div');
  rd.style.cssText = 'margin-top:5px;color:#93a4bf;font-size:10px;line-height:1.4';
  rd.textContent = '3D를 클릭하면 그 지점의 x-y 단면이 여기 뜹니다 (드래그=회전).';
  wrap.appendChild(bar); wrap.appendChild(cv); wrap.appendChild(rd);
  host.appendChild(wrap);
  state._morphOverlay = { wrap, cv, ctx: cv.getContext('2d'), rd };
  return state._morphOverlay;
}
function _removeMorphOverlay(state) {
  if (state._morphOverlay) { state._morphOverlay.wrap.remove(); state._morphOverlay = null; }
}
function _drawMorphSlice(state, cxu, cyu, czu) {
  const mp = (state.data && state.data.se_morph_points) || [];
  const parts = (state.data && state.data.particles) || [];
  const ov = _ensureMorphOverlay(state); ov.wrap.style.display = '';
  const W = 8, SLAB = 1.5, N = 140, cell = (2 * W) / N;          // 16µm 창, ±1.5µm 슬랩, 0.114µm 복셀
  const x0 = cxu - W, y0 = cyu - W;
  const phase = new Uint8Array(N * N);                           // 0 void · 1 AM_P · 2 AM_S · 3 SE
  const hue = new Float32Array(N * N);
  let nSE = 0, nAM = 0;
  for (const p of parts) {                                       // AM 구를 z=czu 평면서 원으로 절단
    if (p.type === 'SE') continue;
    const dz = Math.abs(p.z - czu); if (dz >= p.r) continue;
    const rr = Math.sqrt(p.r * p.r - dz * dz);
    if (p.x + rr < x0 || p.x - rr > x0 + 2 * W || p.y + rr < y0 || p.y - rr > y0 + 2 * W) continue;
    const code = p.type === 'AM_P' ? 1 : 2;
    const gi0 = Math.max(0, Math.floor((p.x - rr - x0) / cell)), gi1 = Math.min(N - 1, Math.ceil((p.x + rr - x0) / cell));
    const gj0 = Math.max(0, Math.floor((p.y - rr - y0) / cell)), gj1 = Math.min(N - 1, Math.ceil((p.y + rr - y0) / cell));
    for (let gi = gi0; gi <= gi1; gi++) for (let gj = gj0; gj <= gj1; gj++) {
      const dx = x0 + (gi + 0.5) * cell - p.x, dy = y0 + (gj + 0.5) * cell - p.y;
      if (dx * dx + dy * dy < rr * rr) phase[gj * N + gi] = code;
    }
  }
  const SES = 0.35;                                             // SE 물질점 splat 반경 µm (SE=연속체 → 점을 작은 원반으로)
  for (const q of mp) {                                          // 슬랩·창 안 SE 물질점 → 복셀(splat)
    if (Math.abs(q[2] - czu) >= SLAB) continue;
    if (q[0] < x0 - SES || q[0] >= x0 + 2 * W + SES || q[1] < y0 - SES || q[1] >= y0 + 2 * W + SES) continue;
    const h = _morphGrainHue(q[0], q[1], q[2]);
    const gi0 = Math.max(0, Math.floor((q[0] - SES - x0) / cell)), gi1 = Math.min(N - 1, Math.floor((q[0] + SES - x0) / cell));
    const gj0 = Math.max(0, Math.floor((q[1] - SES - y0) / cell)), gj1 = Math.min(N - 1, Math.floor((q[1] + SES - y0) / cell));
    for (let gi = gi0; gi <= gi1; gi++) for (let gj = gj0; gj <= gj1; gj++) {
      const dx = x0 + (gi + 0.5) * cell - q[0], dy = y0 + (gj + 0.5) * cell - q[1];
      if (dx * dx + dy * dy > SES * SES) continue;
      const idx = gj * N + gi;
      if (phase[idx] === 0) { phase[idx] = 3; hue[idx] = h; nSE++; }
    }
  }
  const GAP = 12, sc = 2;                                        // 2px/복셀 확대
  ov.cv.width = (2 * N + GAP) * sc; ov.cv.height = N * sc + 16;
  const ctx = ov.ctx; ctx.imageSmoothingEnabled = false;
  const left = ctx.createImageData(N, N), right = ctx.createImageData(N, N);
  const put = (img, i, r, g, b) => { img.data[4 * i] = r; img.data[4 * i + 1] = g; img.data[4 * i + 2] = b; img.data[4 * i + 3] = 255; };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const idx = j * N + i, pj = (N - 1 - j) * N + i, ph = phase[idx];   // +y 위로 뒤집기
    if (ph === 1) { put(left, pj, 192, 132, 252); put(right, pj, 46, 40, 60); nAM++; }
    else if (ph === 2) { put(left, pj, 150, 160, 176); put(right, pj, 44, 48, 62); }
    else if (ph === 3) { put(left, pj, 255, 210, 77); const c = _hsl2rgb(hue[idx], 0.62, 0.56); put(right, pj, c[0], c[1], c[2]); }
    else { put(left, pj, 10, 14, 26); put(right, pj, 8, 11, 20); }
  }
  // 두 패널을 오프스크린서 확대 후 blit
  const blit = (img, ox) => { const t = document.createElement('canvas'); t.width = N; t.height = N;
    t.getContext('2d').putImageData(img, 0, 0); ctx.drawImage(t, 0, 0, N, N, ox, 14, N * sc, N * sc); };
  ctx.fillStyle = '#080b16'; ctx.fillRect(0, 0, ov.cv.width, ov.cv.height);
  blit(left, 0); blit(right, (N + GAP) * sc);
  ctx.fillStyle = '#94a3b8'; ctx.font = '10px ui-monospace,Menlo,monospace';
  ctx.fillText('phase (AM_P/AM_S/SE)', 2, 10); ctx.fillText('SE grain', (N + GAP) * sc + 2, 10);
  ov.rd.innerHTML = `클릭 (x,y,z)=(${cxu.toFixed(1)}, ${cyu.toFixed(1)}, ${czu.toFixed(1)})µm · 창 16µm · 슬랩 ±${SLAB}µm · `
    + `<span style="color:#ffd24d">SE ${nSE}</span> · 좌:상 우:그레인색(위치-해시)`;
}
function _attachMorphClick(state) {
  if (state._morphClick) return;
  const dom = state.renderer.domElement, ray = new THREE.Raycaster(), m = new THREE.Vector2();
  ray.params.Points = { threshold: 0.6 };
  let down = null;
  const onDown = e => { down = [e.clientX, e.clientY]; };
  const onUp = e => {
    if (!down) return;
    const moved = Math.hypot(e.clientX - down[0], e.clientY - down[1]); down = null;
    if (moved > 5) return;                                       // 드래그(회전)면 슬라이스 안 함
    const rect = dom.getBoundingClientRect();
    m.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    m.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    ray.setFromCamera(m, state.camera);
    const objs = [];
    Object.values(state.meshes || {}).forEach(o => { if (o && o.visible) objs.push(o); });
    if (state.morphPointGroup) objs.push(state.morphPointGroup);
    const hits = ray.intersectObjects(objs, true);
    let P;
    if (hits.length) P = hits[0].point;
    else {                                                       // 빈 곳 클릭 → 중앙높이 수평면 교차
      const b = state.data.box, midY = (b.z_min + b.z_max) / 2;
      P = new THREE.Vector3();
      if (!ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -midY), P)) return;
    }
    _drawMorphSlice(state, P.x, P.z, P.y);                       // world(x,z,y) → µm(x,y,z)
  };
  dom.addEventListener('pointerdown', onDown);
  dom.addEventListener('pointerup', onUp);
  state._morphClick = { dom, onDown, onUp };
}
function _detachMorphClick(state) {
  if (!state._morphClick) return;
  const { dom, onDown, onUp } = state._morphClick;
  dom.removeEventListener('pointerdown', onDown); dom.removeEventListener('pointerup', onUp);
  state._morphClick = null;
}

/* ── View-mode rendering — re-colour all instanced meshes ─── */
function applyViewMode(state, mode) {
  state.viewMode = mode;
  const aux = (state.data && state.data.aux) || {};
  const colDim    = new THREE.Color(COL.DIM);
  const colSeBase = new THREE.Color(COL.SE);

  /* Tear down view-mode overlays (Brittle Hotspots cap patches,
   * Cluster Coloring split-mesh) before reapplying any mode — stale
   * geometry left around confuses every other mode. */
  netCurrentTeardown(state);                       // ⚡ 전류 흐름 원기둥 · 늦게 오는 응답 무효 (mode 'net_current')
  if (mode !== 'net_current') netCurrentCacheLeave(state._netCurCache);   // 전류 흐름을 떠나면 큰 자료 (> NETCUR_BIG_N 접촉) 를 비운다 (1저자 10-08)
  _amOnlyTeardown(state);                         // AM 만 보기가 숨긴 SE 를 체크박스대로 되돌림 (mode 'am_only')
  _seOnlyTeardown(state);                         // SE 만 보기가 칠한 SE 를 기본 (반투명 · 기본색 · 체크박스대로) 으로 — AM 보이기는 아래 AM 되돌림이 맡는다 (11-02 · mode 'se_only')
  if (state.brittleGlowGroup && state.scene) {
    state.scene.remove(state.brittleGlowGroup);
    state.brittleGlowGroup.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.brittleGlowGroup = null;
  }
  if (state.clusterOverlay && state.scene) {
    state.scene.remove(state.clusterOverlay);
    state.clusterOverlay.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.clusterOverlay = null;
    // Restore the original SE InstancedMesh visibility (hidden while
    // cluster mode owned the SE rendering).
    if (state.meshes && state.meshes.SE) state.meshes.SE.visible = true;
  }
  if (state.combinedOverlay && state.scene) {
    state.scene.remove(state.combinedOverlay);
    state.combinedOverlay.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.combinedOverlay = null;
  }
  if (state.coveragePatchGroup && state.scene) {
    state.scene.remove(state.coveragePatchGroup);
    if (state.coveragePatchGroup.geometry) state.coveragePatchGroup.geometry.dispose();
    if (state.coveragePatchGroup.material) state.coveragePatchGroup.material.dispose();
    state.coveragePatchGroup = null;
  }
  if (state.strainPointGroup && state.scene) {
    state.scene.remove(state.strainPointGroup);
    if (state.strainPointGroup.geometry) state.strainPointGroup.geometry.dispose();
    if (state.strainPointGroup.material) state.strainPointGroup.material.dispose();
    state.strainPointGroup = null;
  }
  if (state.morphPointGroup && state.scene) {                 // #4b: 2D morphology 점군 + 클릭 핸들러 + 오버레이
    state.scene.remove(state.morphPointGroup);
    if (state.morphPointGroup.geometry) state.morphPointGroup.geometry.dispose();
    if (state.morphPointGroup.material) state.morphPointGroup.material.dispose();
    state.morphPointGroup = null;
  }
  _detachMorphClick(state);
  _removeMorphOverlay(state);
  ['st4Group', 'st4FaceGroup'].forEach(k => {               // STEP4-v2 동역학 레이어
    if (state[k] && state.scene) {
      state.scene.remove(state[k]);
      if (state[k].dispose) state[k].dispose();              // InstancedMesh 인스턴스 GL버퍼 해제 (리뷰 R2#2 누수)
      if (state[k].geometry) state[k].geometry.dispose();
      if (state[k].material) state[k].material.dispose();
      state[k] = null;
    }
  });
  if (state.meshes && state.meshes.MESH && state.meshes.MESH.userData._baseColor) {
    state.meshes.MESH.material.color.setHex(state.meshes.MESH.userData._baseColor);   // je-mode navy → base
    delete state.meshes.MESH.userData._baseColor;
  }
  if (state.additivePointGroup && state.scene) {          // conductive-additive Group (lines + points)
    state.scene.remove(state.additivePointGroup);
    state.additivePointGroup.traverse(o => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) o.material.dispose();
    });
    state.additivePointGroup = null;
  }
  if (state.meshes && state.meshes.MESH) {                 // restore SE mesh (se_strain hides it; additives dims it)
    const _mcb = document.querySelector('.viewer-controls input[data-layer="MESH"]');
    state.meshes.MESH.visible = _mcb ? _mcb.checked : true;
    state.meshes.MESH.material.opacity = OPA.MESH;         // undo the additives-mode translucency
  }
  ['AM_P', 'AM_S'].forEach(t => {                          // undo additives/se_engagement AM dimming + pore-mode hide
    const m = state.meshes && state.meshes[t];
    if (m && m.material) { m.material.opacity = 1.0; m.material.transparent = false; }
    if (m) { const cb = document.querySelector(`.viewer-controls input[data-layer="${t}"]`); m.visible = cb ? cb.checked : true; }
    if (m && m.instanceColor) {                            // repaint AM base colour so a prior mode's
      const base = new THREE.Color(COL[t]);                //   per-instance tint (je dark navy, ji_field
      m.userData.particles.forEach((_, i) => m.setColorAt(i, base));   //   0x0a0e1a, additives SEM-black)
      m.instanceColor.needsUpdate = true;                  //   never bleeds into a mode that skips AM
    }
  });
  // analysis modes are POST-compaction results — in the "압축 전" (loose seed) view they
  // don't exist yet, so show the loose SE + a note instead of the (compacted) field.
  if (state.isSeed && (mode === 'coverage' || mode === 'coverage_patches' || mode === 'se_strain')) {
    setLegend(state, '<i>이건 <b>압축 후</b> 결과예요 (변형·coverage는 압축의 결과). '
      + '위 "MPM (압축 후)"에서 보세요 — 여기 "압축 전"은 loose seed라 아직 0이에요.</i>');
    return;
  }
  /* Phase B — restore any per-instance scale modifications from se_diagnostics */
  if (state.seInstanceScaleModified) {
    const dummy = new THREE.Object3D();
    ['SE', 'AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        dummy.position.set(p.x, p.z, p.y);
        dummy.scale.setScalar(p.r);
        dummy.updateMatrix();
        m.setMatrixAt(i, dummy.matrix);
      });
      m.instanceMatrix.needsUpdate = true;
    });
    state.seInstanceScaleModified = false;
  }
  /* Phase B — fracture overlays */
  if (state.stressChainGroup && state.scene) {
    state.scene.remove(state.stressChainGroup);
    state.stressChainGroup.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.stressChainGroup = null;
  }
  _teardownDemPore(state);                                  // DEM 기공 칸 묶음 · 입자 흐림 되돌리기 (dem_pore)
  _teardownTauPaths(state);                                 // 후보 경로 관 묶음 · 입자 흐림 · 한 경로 관 되돌리기 (tau_paths)

  /* default: restore base colours + opacities */
  if (!mode || mode === 'default') {
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      const base = new THREE.Color(COL[t]);
      m.userData.particles.forEach((p, i) => m.setColorAt(i, base));
      m.instanceColor.needsUpdate = true;
      m.material.opacity = (t === 'SE' ? OPA.SE : 1.0);
      m.material.transparent = (t === 'SE');
    });
    // overlay the carbon on the NORMAL AM/SE structure (x-ray, modest size) — so VGCF/PTFE are
    // visible right in the default view, not only in the dedicated 도전재 mode.
    const nCarbon = buildCarbonOverlay(state, 0, 0.55, 0x3a3a3a);   // soft black in Default (SEM-like, subtle)
    const ac = (state.data && state.data.mpm_metrics && state.data.mpm_metrics.additive_counts) || {};
    const carbonLeg = nCarbon
      ? `<br><span style="color:#22d3ee">●</span> 도전재 overlay (${Object.keys(ac).filter(k => ac[k]).join('/')}) — 자세히는 View Mode "도전재"`
      : '';
    setLegend(state,
      `<b>Default — natural particle colours</b>
       <span style="color:#222222">●</span> AM_P (polycrystalline, ~6 µm)
       <span style="color:#888888">●</span> AM_S (single-crystal, ~2 µm)
       <span style="color:#f5e6a3">●</span> SE (LPSCl, ~0.5 µm, translucent)${carbonLeg}
       <span style="color:#9ca3af;font-size:11px">
         · View Mode 드롭다운으로 brittle / cluster / stress / coverage 분석 모드 전환
       </span>`);
    return;
  }

  /* helper: dim a particle (set near-bg colour). */
  function dimAll() {
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((_, i) => m.setColorAt(i, colDim));
      m.material.opacity = 0.18;
      m.material.transparent = true;
    });
  }
  function flushColors() {
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t];
      if (m && m.instanceColor) m.instanceColor.needsUpdate = true;
    });
  }

  if (mode === 'net_current') { applyNetCurrentMode(state); return; }   // ⚡ 전류 흐름 — 망 해 간선 전류 (비동기 fetch · 자기 범례)

  // AM 만 칠하기 — Love–Weber 입자 응력 · 최대 AM–AM 접촉 힘 (aux.load_view · SE 숨김 · 색 범위 = AM 만 · 벽 접촉 표지 · 10-07 #11)
  if (mode === 'am_only') { applyAmOnlyView(state); return; }

  // SE 만 칠하기 — Love–Weber 입자 응력 (σ_VM ÷ P_ref · σ_VM / ⟨σ_VM⟩ · AM 숨김 · 고정 범위 = AM 만 보기와 같은 값 · 11-02 1저자 비준)
  if (mode === 'se_only') { applySeOnlyView(state); return; }

  // Tortuosity 후보 경로 여럿 — se_clusters.json 의 저장 경로를 τ 색 관으로 한 번에 (10-07 · 자기 범례 · 그림 창)
  if (mode === 'tau_paths') { renderTauPaths(state); return; }

  if (mode === 'brittle') {
    dimAll();
    /* Pick worst stage per AM particle from brittle_pairs list */
    const stageById = {};
    (aux.brittle_pairs || []).forEach(b => {
      [b.id1, b.id2].forEach(id => {
        const cur = stageById[id];
        if (!cur || STAGE_RANK[b.stage] > STAGE_RANK[cur]) stageById[id] = b.stage;
      });
    });
    /* Apply colours on AM meshes */
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        const stage = stageById[p.id];
        if (stage) {
          m.setColorAt(i, new THREE.Color(STAGE_COL[stage]));
        }
      });
      m.material.opacity = 0.95;
      m.material.transparent = true;
    });
    /* AM with no brittle contact stays dim. SE always dim in this mode. */
    flushColors();
    setLegend(state,
      `<b>Brittle Stage (Auerbach + Lawn 1998)</b>
       <span style="color:#ffeda0">●</span> microcrack
       <span style="color:#feb24c">●</span> multicrack
       <span style="color:#f03b20">●</span> fragmentation
       <span style="color:#800026">●</span> pulverization
       (${(aux.brittle_pairs || []).length} damaged AM-AM pairs)
       <button id="brittle-z-modal-btn" class="data-modal-btn">
         <span class="ico">📊</span><span>Z-profile 데이터</span>
       </button>`);
    const btn = document.getElementById('brittle-z-modal-btn');
    if (btn) btn.addEventListener('click',
      () => showZProfileDataHub(state, 'brittle'));
    return;
  }

  if (mode === 'brittle_surface') {
    /* "Surface gradient" version of Brittle Hotspots — keeps every
     * particle at its natural base colour (AM_P near-black, AM_S grey)
     * and paints a small spherical-cap patch on each contact area of
     * the host AM particles.  The cap is a SphereGeometry section with
     * the SAME radius as the particle (so it lies exactly on the
     * surface), oriented toward the partner particle.  Per-vertex
     * colour fades from full stage colour at the cap pole (contact
     * point) to black at the cap rim, and the material uses additive
     * blending so the patch only brightens the surface — it doesn't
     * recolour the entire sphere.  Two caps per damaged contact, one
     * on each host particle. */
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      const base = new THREE.Color(COL[t]);
      m.userData.particles.forEach((_, i) => m.setColorAt(i, base));
      m.material.opacity = (t === 'SE' ? OPA.SE : 1.0);
      m.material.transparent = (t === 'SE');
    });
    flushColors();

    const idx = state.idIndex || {};
    const group = new THREE.Group();
    group.userData.isBrittleGlow = true;  // share cleanup branch

    /* Build a stage-coloured spherical cap centred on `centerData`
     * (data-frame xyz), oriented so its +Y pole points along `dir`
     * (unit vector in data frame), with radius r * 1.005 so it sits
     * just outside the underlying InstancedMesh surface (no z-fight).
     * Vertex RGBA: full stage colour, alpha = t² (1 at pole → 0 at
     * rim) so the patch fades smoothly against the host particle's
     * own colour without ever brightening it.  renderOrder is tied to
     * Lawn-stage rank so where two caps overlap the more severe one
     * always wins — no additive Venn-diagram artefacts. */
    function buildCap(r, centerData, dir, stageName, halfAngleRad) {
      const segs = 28;
      const capRadius = r * 1.005;
      const geo = new THREE.SphereGeometry(
        capRadius, segs, Math.max(8, segs >> 1),
        0, Math.PI * 2, 0, halfAngleRad,
      );
      const stage = new THREE.Color(STAGE_COL[stageName]);
      const yMin = Math.cos(halfAngleRad);
      const pos = geo.attributes.position;
      const colors = new Float32Array(pos.count * 4);   // RGBA
      for (let i = 0; i < pos.count; i++) {
        const y = pos.array[i * 3 + 1] / capRadius;      // normalized cap pole = +Y
        const t = Math.max(0, Math.min(1, (y - yMin) / (1 - yMin)));
        const fade = t * t;
        colors[i * 4 + 0] = stage.r;
        colors[i * 4 + 1] = stage.g;
        colors[i * 4 + 2] = stage.b;
        colors[i * 4 + 3] = fade;                        // alpha falloff
      }
      geo.setAttribute('color', new THREE.BufferAttribute(colors, 4));
      const mat = new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        depthWrite: false,
        side: THREE.FrontSide,
      });
      const mesh = new THREE.Mesh(geo, mat);
      // Three.js Z-up swap for both position and orientation
      mesh.position.set(centerData.x, centerData.z, centerData.y);
      const dirThree = new THREE.Vector3(dir.x, dir.z, dir.y).normalize();
      mesh.quaternion.setFromUnitVectors(
        new THREE.Vector3(0, 1, 0), dirThree,
      );
      // Heavier stages get larger renderOrder → drawn last → on top.
      mesh.renderOrder = 4 + (STAGE_RANK[stageName] || 0);
      return mesh;
    }

    const HALF_ANGLE = {
      microcrack:    Math.PI / 9,    // 20°
      multicrack:    Math.PI / 6,    // 30°
      fragmentation: Math.PI / 4.5,  // 40°
      pulverization: Math.PI / 3.5,  // ~51°
    };
    const counts = { microcrack: 0, multicrack: 0, fragmentation: 0, pulverization: 0 };

    (aux.brittle_pairs || []).forEach(b => {
      const p1 = idx[b.id1], p2 = idx[b.id2];
      if (!p1 || !p2) return;
      const stage = b.stage || 'microcrack';
      if (stage === 'intact') return;
      counts[stage] = (counts[stage] || 0) + 1;

      const dx = p2.x - p1.x, dy = p2.y - p1.y, dz = p2.z - p1.z;
      const inv = 1.0 / Math.sqrt(dx*dx + dy*dy + dz*dz + 1e-12);
      const u = { x: dx*inv, y: dy*inv, z: dz*inv };
      const ha = HALF_ANGLE[stage] || HALF_ANGLE.microcrack;

      group.add(buildCap(p1.r || 1,
        { x: p1.x, y: p1.y, z: p1.z },
        u,                                       // p1 → p2
        stage, ha));
      group.add(buildCap(p2.r || 1,
        { x: p2.x, y: p2.y, z: p2.z },
        { x: -u.x, y: -u.y, z: -u.z },           // p2 → p1
        stage, ha));
    });
    if (state.scene) {
      state.scene.add(group);
      state.brittleGlowGroup = group;
    }

    setLegend(state,
      `<b>Brittle Hotspots — surface gradient patches</b>
       <span style="color:#ffeda0">●</span> microcrack (${counts.microcrack})
       <span style="color:#feb24c">●</span> multicrack (${counts.multicrack})
       <span style="color:#f03b20">●</span> fragmentation (${counts.fragmentation})
       <span style="color:#800026">●</span> pulverization (${counts.pulverization})
       <span style="color:#9ca3af;font-size:11px">
         (patch radius ∝ stage severity; gradient brightens contact spot)
       </span>
       <button id="brittle-z-modal-btn" class="data-modal-btn">
         <span class="ico">📊</span><span>Z-profile 데이터</span>
       </button>`);
    const sBtn = document.getElementById('brittle-z-modal-btn');
    if (sBtn) sBtn.addEventListener('click',
      () => showZProfileDataHub(state, 'brittle'));
    return;
  }

  if (mode === 'cluster') {
    /* AM dim (background context); SE split into two overlays so the
     * dominant percolating cluster can be colour-preserving translucent
     * (you can see through it) while the rare isolated / dead clusters
     * stay fully opaque and pop visually. */
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((_, i) => m.setColorAt(i, colDim));
      m.material.opacity = 0.08;
      m.material.transparent = true;
    });
    const cidMap = aux.cluster_id_per_se || {};
    const meta   = aux.cluster_meta      || {};

    // Hide the original SE mesh; we replace it with two overlay groups.
    const seMesh = state.meshes.SE;
    if (seMesh) seMesh.visible = false;

    // Partition SE particles by cluster status so each group gets its
    // own InstancedMesh material with the right opacity.
    const seParts  = state.seParticles || [];
    const groups   = { percolating: [], top_only: [], bottom_only: [],
                       dead: [], no_cluster: [] };
    const counts   = { percolating: 0, top_only: 0, bottom_only: 0,
                       dead: 0, no_cluster: 0 };
    for (const p of seParts) {
      const cid = cidMap[String(p.id)];
      let status;
      if (cid === undefined) status = 'no_cluster';
      else {
        const md = meta[String(cid)];
        status = (md && md.status) || 'dead';
      }
      groups[status].push(p);
      counts[status]++;
    }

    const overlay = new THREE.Group();
    overlay.userData.isClusterOverlay = true;

    function _addGroup(parts, hex, opacity) {
      if (!parts.length) return;
      const m = createInstancedSpheres(parts, 14, hex, opacity, true);
      if (!m) return;
      // Re-stamp the per-instance colour so it's not multiplied by
      // some stale base; instanceColor + white material renders the
      // hex faithfully.
      const c = new THREE.Color(hex);
      parts.forEach((_, i) => m.setColorAt(i, c));
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      m.material.depthWrite = (opacity > 0.5);
      m.renderOrder = (opacity > 0.5) ? 3 : 1;
      overlay.add(m);
    }
    // Percolating: keep blue but very translucent — context cloud
    _addGroup(groups.percolating, 0x1e40af, 0.10);
    // Isolated / no-cluster: fully opaque, distinct colours
    _addGroup(groups.dead,        0x9ca3af, 0.95);
    _addGroup(groups.top_only,    0x93c5fd, 0.95);
    _addGroup(groups.bottom_only, 0xfbbf24, 0.95);
    _addGroup(groups.no_cluster,  COL.SE_NON_REACH, 0.95);
    if (state.scene) {
      state.scene.add(overlay);
      state.clusterOverlay = overlay;
    }

    setLegend(state,
      `<b>SE Cluster Status</b>
       <span style="color:#1e40af">●</span> percolating (${counts.percolating})
         <span style="color:#9ca3af;font-size:11px">— translucent (전 부피 가로지름)</span>
       <span style="color:#93c5fd">●</span> top-only (${counts.top_only})
         <span style="color:#9ca3af;font-size:11px">— 윗판은 닿지만 바닥 끊김</span>
       <span style="color:#fbbf24">●</span> bottom-only (${counts.bottom_only})
         <span style="color:#9ca3af;font-size:11px">— 바닥은 닿지만 윗판 끊김</span>
       <span style="color:#9ca3af">●</span> dead (${counts.dead})
         <span style="color:#9ca3af;font-size:11px">— 어디에도 안 닿는 고립</span>
       <span style="color:#f87171">●</span> no cluster id (${counts.no_cluster})
         <span style="color:#9ca3af;font-size:11px">— clustering 분석에서 누락 (raw SE)</span>
       <span style="color:#e5e7eb">●</span> AM (faint background)
         <span style="color:#9ca3af;font-size:11px">— 공간감용 ghost, 클러스터 분석 대상 아님</span>`);
    return;
  }

  if (mode === 'stress') {
    /* Per-particle MAX contact pressure |Fn|/A, coolwarm colormap on a
     * log10 scale clipped to the 5–95th percentile.  The raw
     * distribution is heavy-tailed (a handful of extreme contacts
     * can dwarf the median by 50×+), so a naïve linear normalise
     * crushes 95 % of particles into the deep-blue end and the
     * field looks featureless.  log + percentile clip keeps the
     * middle of the colormap on the actual bulk of contacts.
     * ★ 10-07 WEB-06 — 이름 = Max contact pressure (|Fn|/A) (하중이 아니다 · 쌍 유형 표지 ≈ k/(2πR*)) · 자료 = pressureViewInfo:
     *   aux.load_view 가 있으면 압축 접촉만 (당김 · 접착 접촉의 10⁴–10⁶ MPa 튐을 범위에서 뺀다) · 없으면 옛 stress_max (⚠ 범례). */
    const pInfo = pressureViewInfo(aux);
    const sMap = pInfo.map;
    const all  = Object.values(sMap).filter(v => v > 0);
    if (!all.length) { setLegend(state, '<i>No contact-pressure data available.</i>'); return; }
    const sorted = [...all].sort((a, b) => a - b);
    const pct = (p) => sorted[Math.max(0, Math.min(sorted.length - 1,
        Math.floor(p * (sorted.length - 1))))];
    const sLo  = Math.max(1.0, pct(0.05));
    const sHi  = Math.max(sLo * 1.5, pct(0.95));
    const sMed = pct(0.50);
    const sMax = sorted[sorted.length - 1];
    const logLo = Math.log10(sLo);
    const logHi = Math.log10(sHi);
    const norm = (s) => {
      if (!(s > 0)) return 0;
      return Math.max(0, Math.min(1,
        (Math.log10(s) - logLo) / (logHi - logLo)));
    };
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        const s = sMap[String(p.id)] ?? sMap[p.id] ?? 0;
        if (s <= 0) {
          m.setColorAt(i, colDim);
        } else {
          m.setColorAt(i, new THREE.Color(coolwarmColor(norm(s))));
        }
      });
      m.material.opacity = 0.92;
      m.material.transparent = true;
    });
    flushColors();
    setLegend(state, pressureLegendHtml(pInfo, sLo, sMed, sHi));
    const sBtn = document.getElementById('stress-z-modal-btn');
    if (sBtn) sBtn.addEventListener('click',
      () => showZProfileDataHub(state, 'stress'));
    return;
  }

  if (mode === 'stress_brittle') {
    /* True overlay of the two existing modes:
     *   1. Every particle gets the *stress* mode whole-sphere
     *      coolwarm colour (max contact pressure on log scale,
     *      5–95th percentile clip).
     *   2. On top of that, the *brittle_surface* mode spherical-cap
     *      patches are drawn at every damaged AM-AM contact.  The
     *      caps use vertex RGBA with alpha falloff so the stress
     *      colour shows through everywhere except the contact spot
     *      where the Lawn-stage hue dominates.  No cones — exactly
     *      the two screenshots the user pointed at, superposed. */

    // ── 1) Paint contact-pressure field exactly like the 'stress' mode (같은 자료 · 같은 규칙 — WEB-06) ────
    const pInfo = pressureViewInfo(aux);
    const sMap = pInfo.map;
    const all  = Object.values(sMap).filter(v => v > 0);
    if (all.length) {
      const sorted = [...all].sort((a, b) => a - b);
      const pct = (p) => sorted[Math.max(0, Math.min(sorted.length - 1,
          Math.floor(p * (sorted.length - 1))))];
      const sLo = Math.max(1.0, pct(0.05));
      const sHi = Math.max(sLo * 1.5, pct(0.95));
      const logLo = Math.log10(sLo), logHi = Math.log10(sHi);
      const norm = (s) => !(s > 0) ? 0 :
        Math.max(0, Math.min(1, (Math.log10(s) - logLo) / (logHi - logLo)));
      ['AM_P', 'AM_S', 'SE'].forEach(t => {
        const m = state.meshes[t]; if (!m) return;
        m.userData.particles.forEach((p, i) => {
          const s = sMap[String(p.id)] ?? sMap[p.id] ?? 0;
          if (s <= 0) m.setColorAt(i, colDim);
          else m.setColorAt(i, new THREE.Color(coolwarmColor(norm(s))));
        });
        m.material.opacity = (t === 'SE' ? 0.45 : 0.85);
        m.material.transparent = true;
      });
      flushColors();
    }

    // ── 2) Drop brittle-surface cap patches on every damaged contact ─
    const idx = state.idIndex || {};
    const group = new THREE.Group();
    group.userData.isCombined = true;
    const HALF_ANGLE = {
      microcrack:    Math.PI / 9,    // 20°
      multicrack:    Math.PI / 6,    // 30°
      fragmentation: Math.PI / 4.5,  // 40°
      pulverization: Math.PI / 3.5,  // ~51°
    };
    const counts = { microcrack:0, multicrack:0, fragmentation:0, pulverization:0 };

    function makeCap(r, centerData, dir, stageName, halfAngleRad) {
      const segs = 28;
      const geo = new THREE.SphereGeometry(
        r * 1.005, segs, Math.max(8, segs >> 1),
        0, Math.PI * 2, 0, halfAngleRad,
      );
      const stageCol = new THREE.Color(STAGE_COL[stageName]);
      const yMin = Math.cos(halfAngleRad);
      const pos = geo.attributes.position;
      const colors = new Float32Array(pos.count * 4);
      for (let i = 0; i < pos.count; i++) {
        const y = pos.array[i * 3 + 1];
        const t = Math.max(0, Math.min(1, (y - yMin) / (1 - yMin)));
        const fade = t * t;
        colors[i * 4 + 0] = stageCol.r;
        colors[i * 4 + 1] = stageCol.g;
        colors[i * 4 + 2] = stageCol.b;
        colors[i * 4 + 3] = fade;
      }
      geo.setAttribute('color', new THREE.BufferAttribute(colors, 4));
      const mat = new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        depthWrite: false,
        side: THREE.FrontSide,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(centerData.x, centerData.z, centerData.y);
      const dirThree = new THREE.Vector3(dir.x, dir.z, dir.y).normalize();
      mesh.quaternion.setFromUnitVectors(
        new THREE.Vector3(0, 1, 0), dirThree);
      mesh.renderOrder = 4 + (STAGE_RANK[stageName] || 0);
      return mesh;
    }

    (aux.brittle_pairs || []).forEach(b => {
      const p1 = idx[b.id1], p2 = idx[b.id2];
      if (!p1 || !p2) return;
      const stage = b.stage || 'microcrack';
      if (!(stage in HALF_ANGLE)) return;
      counts[stage] += 1;
      const dx = p2.x - p1.x, dy = p2.y - p1.y, dz = p2.z - p1.z;
      const inv = 1.0 / Math.sqrt(dx*dx + dy*dy + dz*dz + 1e-12);
      const u = { x: dx*inv, y: dy*inv, z: dz*inv };
      const ha = HALF_ANGLE[stage];
      group.add(makeCap(p1.r || 1,
        { x: p1.x, y: p1.y, z: p1.z }, u, stage, ha));
      group.add(makeCap(p2.r || 1,
        { x: p2.x, y: p2.y, z: p2.z },
        { x: -u.x, y: -u.y, z: -u.z }, stage, ha));
    });
    if (state.scene) {
      state.scene.add(group);
      state.combinedOverlay = group;
    }

    /* Legend — combined: stress gradient bar + brittle stage swatches */
    const stops = [0, 0.25, 0.5, 0.75, 1.0]
      .map(v => '#' + coolwarmColor(v).toString(16).padStart(6,'0'));
    setLegend(state,
      `<b title="${jeEscH(pressureViewTip())}">Contact pressure + Brittle caps</b>
       <span style="color:#9ca3af;font-size:11px">
         particles = max contact pressure |Fn|/A (log · ${pInfo.rule === 'compressive' ? '압축 접촉만 — 당김 접촉 뺐다' : '⚠ 당김 접촉 포함 (옛 계산)'}
         · 하중이 아니다 — 쌍 유형 표지)<br>
         surface caps = Lawn stage at damaged AM-AM contact
       </span>
       <div style="margin:6px 0 2px 0;height:8px;border-radius:3px;
         background:linear-gradient(90deg,${stops.join(',')})"></div>
       <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af">
         <span>low MPa</span><span>median</span><span>high MPa</span>
       </div>
       <span style="color:#ffeda0">●</span> microcrack (${counts.microcrack})
       <span style="color:#feb24c">●</span> multicrack (${counts.multicrack})
       <span style="color:#f03b20">●</span> fragmentation (${counts.fragmentation})
       <span style="color:#800026">●</span> pulverization (${counts.pulverization})
       <button id="combined-z-modal-btn" class="data-modal-btn">
         <span class="ico">📊</span><span>Z-profile 데이터</span>
       </button>`);
    const cBtn = document.getElementById('combined-z-modal-btn');
    if (cBtn) cBtn.addEventListener('click',
      () => showZProfileDataHub(state, 'combined'));
    return;
  }

  if (mode === 'coverage') {
    /* Per-AM coverage = SE-area / total surface area, %.  Naturally
     * bounded [0, 100] but most particles in a real case cluster
     * around the median (60-80 %), so a straight linear normalise
     * makes everything read as one shade of green and the low-
     * coverage problem particles get visually swamped.
     *
     * Improvements:
     *   1. ColorBrewer RdYlGn 5-class diverging palette instead of
     *      saturated R/Y/G primaries (academic style).
     *   2. Percentile-based clip — the 5th-percentile value maps to
     *      the deep-red endpoint, the 95th-percentile to deep-green,
     *      so the colormap range matches the actual distribution
     *      instead of always 0-100.
     *   3. Opacity scales with (1 - normalised coverage) so the
     *      low-coverage particles render bright and fully opaque
     *      while the well-covered green majority recedes to a
     *      translucent background.  Result: the "problem children"
     *      visually pop out of the rest. */
    const covMap = aux.coverage_per_am || {};
    const seMesh = state.meshes.SE;
    if (seMesh) {
      seMesh.userData.particles.forEach((_, i) => seMesh.setColorAt(i, colDim));
      seMesh.material.opacity = 0.08;
      seMesh.material.transparent = true;
    }
    const vals = [];
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p) => {
        const c = covMap[String(p.id)] ?? covMap[p.id] ?? p.coverage;
        if (c !== undefined) vals.push(c);
      });
    });
    if (!vals.length) {
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 per-particle coverage가 없어요 — V100에서 payload 재생성'
          + '(최신 mpm_webapp_payload.py) 후 다시 업로드하면 색칠됩니다.</i>'
        : '<i>No coverage data — run scripts/coverage_physics_vs_hertzian.py first.</i>');
      return;
    }
    const sorted = [...vals].sort((a, b) => a - b);
    const pct = (p) => sorted[Math.max(0, Math.min(sorted.length - 1,
        Math.floor(p * (sorted.length - 1))))];
    const cLo = pct(0.05);
    const cHi = Math.max(cLo + 1, pct(0.95));
    const cMed = pct(0.50);
    const mean = vals.reduce((a,b)=>a+b, 0) / vals.length;
    const norm = (c) => Math.max(0, Math.min(1, (c - cLo) / (cHi - cLo)));

    let nMissing = 0;
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        const c = covMap[String(p.id)] ?? covMap[p.id] ?? p.coverage;
        if (c === undefined) {
          m.setColorAt(i, colDim);
          nMissing++;
          return;
        }
        m.setColorAt(i, new THREE.Color(rdylgnColor(norm(c))));
      });
      // Same material opacity for both AM types — keeps the field
      // consistent.  Low-coverage particles already pop visually via
      // the red end of the palette against the muted green majority.
      m.material.opacity = 0.95;
      m.material.transparent = true;
    });
    flushColors();

    // Inline ColorBrewer gradient bar with percentile-anchored labels
    const stops = [0, 0.25, 0.5, 0.75, 1.0]
      .map(v => '#' + rdylgnColor(v).toString(16).padStart(6,'0'));
    // 읽은 열 표지 (웹앱 ②-b · LHS-24 (f)) — physics 열이 없어 Hertz 계열로 대체되면 범례에 적는다
    //   (두 값 ≈ 2.7 배 · 같은 범례로 조용히 섞이던 것).  aux.coverage_per_am_source = viewer3d_data.coverage_map_column
    const covSrc = aux.coverage_per_am_source;
    const covSrcLine = covSrc === 'coverage_hertzian_pct'
      ? '<div style="color:#f59e0b;font-size:11px;margin-top:2px">⚠ Hertz 계열 대체 — physics 열 없음 · '
        + 'LIGGGHTS c_cpl[22] 기하 교차 원판 (physics 값의 약 1/2.7)</div>'
      : covSrc === 'coverage_physics_pct'
      ? '<div style="color:#9ca3af;font-size:11px;margin-top:2px">값: Physics v1 합-클립 (Tabor · 부피 · 기하 cap · 접촉 면적 합 · 100 % 클립) — '
        + '케이스 표 Physics 열은 합집합 cap (겹침 한 번 · 세대 2 · LHS-25) · 입자별 합집합 값은 아직 뷰어에 없음</div>'
      : '';
    setLegend(state,
      `<b>AM Coverage — SE / surface area (%)</b>${covSrcLine}
       <div style="margin:6px 0 2px 0;height:10px;border-radius:3px;
         background:linear-gradient(90deg,${stops.join(',')})"></div>
       <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af">
         <span>${cLo.toFixed(0)}%</span>
         <span>median ${cMed.toFixed(0)}%</span>
         <span>${cHi.toFixed(0)}%</span>
       </div>
       <span style="color:#9ca3af;font-size:11px;line-height:1.4">
         · 빨강 = low coverage → SE 계면 부족, σ_ionic 손실 risk<br>
         · 초록 = high coverage → 이온 통로 안정<br>
         · mean ≈ ${mean.toFixed(1)} %${nMissing ? ` (no-data AM: ${nMissing})` : ''}
       </span>
       <button id="coverage-z-modal-btn" class="data-modal-btn">
         <span class="ico">📊</span><span>Z-profile 데이터</span>
       </button>`);
    const covBtn = document.getElementById('coverage-z-modal-btn');
    if (covBtn && state.isMPM) covBtn.style.display = 'none';   // Z-profile hub is DEM-only
    else if (covBtn) covBtn.addEventListener('click',
      () => showZProfileDataHub(state, 'coverage'));
    return;
  }

  if (mode === 'cn') {           // 배위수 — AM = 활물질 주위 SE (AM–SE CN) · SE = SE–SE CN (10-06 · applyCnView)
    applyCnView(state);
    return;
  }

  if (mode === 'coverage_patches') {
    /* Spatial coverage — colour ONLY the AM-surface points the deformed SE actually
     * touches (payload am_coverage_patches), as a dot layer just outside each sphere:
     * cyan = within Hertz/contact, amber = within Tabor spread.  Bare surface stays
     * uncoloured → "partial" colouring of just the covered regions of each AM. */
    const mm = (state.data && state.data.mpm_metrics) || {};
    const pts = (state.data && state.data.am_coverage_patches) || [];
    ['AM_P', 'AM_S'].forEach(ty => {                        // reset AM so stale heat doesn't bleed
      const m = state.meshes[ty]; if (!m) return;
      const base = new THREE.Color(COL[ty]);
      m.userData.particles.forEach((p, i) => m.setColorAt(i, base));
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    if (!pts.length) {
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 coverage 패치가 없어요 — 최신 mpm_webapp_payload.py로 재생성 후 업로드하면 표시됩니다.</i>'
        : '<i>No coverage-patch data in this payload.</i>');
      return;
    }
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(pts.length * 3);
    const col = new Float32Array(pts.length * 3);
    const cHi = new THREE.Color(0x22d3ee), cLo = new THREE.Color(0xf59e0b);
    let nHi = 0;
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];   // Z-up swap (x,z,y)
      const isHi = p[3] >= 1.0; if (isHi) nHi++;
      const cc = isHi ? cHi : cLo;
      col[3 * i] = cc.r; col[3 * i + 1] = cc.g; col[3 * i + 2] = cc.b;
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const cloud = new THREE.Points(g, new THREE.PointsMaterial({
      size: 0.5, vertexColors: true, sizeAttenuation: true, transparent: true, opacity: 0.95 }));
    state.coveragePatchGroup = cloud;
    if (state.scene) state.scene.add(cloud);
    setLegend(state,
      `<b>Coverage 패치 — AM 표면의 SE 접촉부 (partial)</b>
       <div style="margin-top:4px">
         <span style="color:#22d3ee">●</span> Hertz/contact (≤ ${mm.cov_hertz_um != null ? mm.cov_hertz_um : 0.13} µm)<br>
         <span style="color:#f59e0b">●</span> Tabor spread (≤ ${mm.cov_tabor_um != null ? mm.cov_tabor_um : 0.26} µm)
       </div>
       <span style="color:#9ca3af;font-size:11px">덮인 표면점만 색칠 · 총 ${pts.length.toLocaleString()}점 (contact ${nHi.toLocaleString()})</span>`);
    return;
  }

  if (mode === 'se_strain') {
    /* 3D SE coloured by accumulated plastic strain Σdg (payload se_strain_points) — the
     * field the 2D morphology shows, now volumetric.  Hide the SE surface mesh; show the
     * strain point cloud (hot: bright = more plastic flow, at contacts / necks). */
    const mm = (state.data && state.data.mpm_metrics) || {};
    const pts = (state.data && state.data.se_strain_points) || [];
    if (!pts.length) {
      // no strain field → DON'T blank the SE; keep the surface mesh visible (restored above by
      // the cleanup) so the user still sees the SE, and explain how to get the strain colours.
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 SE strain이 없어요 — SE 표면만 표시 중. 변형 색을 보려면 mpm3d를 '
          + '<b>--save-eps</b>(또는 --save-dg)로 돌리고 payload를 <b>--eps</b>(--dg)로 재생성하세요.</i>'
        : '<i>No SE strain data in this payload — showing SE surface only.</i>');
      return;
    }
    if (state.meshes.MESH) state.meshes.MESH.visible = false;   // strain replaces the SE surface
    const vmax = (mm.dg_vmax98 && mm.dg_vmax98 > 0) ? mm.dg_vmax98 : 1.0;
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(pts.length * 3), col = new Float32Array(pts.length * 3);
    const cc = new THREE.Color();
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];   // Z-up swap (x,z,y)
      hotColor(p[3] / vmax, cc);
      col[3 * i] = cc.r; col[3 * i + 1] = cc.g; col[3 * i + 2] = cc.b;
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    state.strainPointGroup = new THREE.Points(g, new THREE.PointsMaterial({
      size: 0.4, vertexColors: true, sizeAttenuation: true }));
    if (state.scene) state.scene.add(state.strainPointGroup);
    const kind = mm.strain_kind || 'Σdg';
    setLegend(state,
      `<b>SE 변형 (3D) — ${kind}</b>
       <div style="margin-top:4px">밝을수록 변형 큼 (seed 구 대비). total = 탄성압축 포함(갇힌 안쪽도 보임)</div>
       <span style="color:#9ca3af;font-size:11px">vmax ${vmax} · mean ${mm.dg_mean ?? '–'} · `
       + `max ${mm.dg_max ?? '–'} · ${pts.length.toLocaleString()}점</span>`);
    return;
  }

  if (mode === 'se_morph') {
    /* #4b: 3D를 클릭 → 그 지점 x-y 초미세 복셀 단면 (좌:상, 우:SE 그레인색).  SE void-filling 확인용.
     * 3D엔 SE 물질점을 그레인색으로 옅게 깔아 클릭 대상 제공(+AM 구 유지); 클릭 슬라이스는 2D 오버레이. */
    const mpts = (state.data && state.data.se_morph_points) || [];
    if (!mpts.length) {
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 se_morph_points가 없어요 — payload를 최신 mpm_webapp_payload로 재생성하면 '
          + '이 모드가 활성화됩니다.</i>'
        : '<i>No se_morph_points in this payload.</i>');
      return;
    }
    if (state.meshes.MESH) state.meshes.MESH.visible = false;    // SE 표면은 숨기고 점군으로
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(mpts.length * 3), col = new Float32Array(mpts.length * 3);
    const cc = new THREE.Color();
    for (let i = 0; i < mpts.length; i++) {
      const p = mpts[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];   // µm(x,y,z) → world(x,z,y)
      cc.setHSL(_morphGrainHue(p[0], p[1], p[2]), 0.6, 0.56);
      col[3 * i] = cc.r; col[3 * i + 1] = cc.g; col[3 * i + 2] = cc.b;
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    state.morphPointGroup = new THREE.Points(g, new THREE.PointsMaterial({
      size: 0.3, vertexColors: true, sizeAttenuation: true, transparent: true, opacity: 0.55 }));
    if (state.scene) state.scene.add(state.morphPointGroup);
    _ensureMorphOverlay(state);
    _attachMorphClick(state);
    setLegend(state,
      `<b>🔬 2D 단면 morphology</b>
       <div style="margin-top:4px">3D를 <b>클릭</b>하면 그 지점의 x-y 단면을 초미세 복셀로 재구성 (좌:상 AM/SE/void, 우:SE 그레인색). 드래그=회전.</div>
       <span style="color:#9ca3af;font-size:11px">SE 물질점 ${mpts.length.toLocaleString()} · 창 16µm · 슬랩 ±1.5µm</span>`);
    return;
  }

  // DEM 기공 (빈 공간 · 격자 추정) — 구 사이 빈 칸을 격자로 잡아 그린다 (표시용 · 보고 porosity 는 표의 값)
  if (mode === 'dem_pore') {
    renderDemPore(state);
    return;
  }

  if (mode === 'pore') {
    /* XCT-like pore (void) view: electrode-envelope cells that are NOT AM/SE, painted as a point
     * cloud with all solid hidden — like a segmented FIB-SEM/XCT pore phase.  void_points are voxel
     * centres in µm (same frame as the SE mesh); additives (~4 vol%, sit inside the pores) not subtracted. */
    const vp = (state.data && state.data.void_points) || [];
    if (state.meshes.MESH) state.meshes.MESH.visible = false;
    ['AM_P', 'AM_S'].forEach(t => { const m = state.meshes && state.meshes[t]; if (m) m.visible = false; });
    if (!vp.length) {
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 기공(void) 데이터가 없어요. payload를 <b>--void-max</b>로 재생성하세요 '
          + '(mpm_webapp_payload.py — MPM 재실행은 불필요).</i>'
        : '<i>No void (pore) data in this payload.</i>');
      return;
    }
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(vp.length * 3);
    for (let i = 0; i < vp.length; i++) {
      const p = vp[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];   // Z-up swap (x,z,y)
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pm = new THREE.Points(g, new THREE.PointsMaterial({
      color: 0x38bdf8, size: 0.32, sizeAttenuation: true, transparent: true, opacity: 0.9 }));
    pm.renderOrder = 5;
    state.additivePointGroup = pm;                          // reuse the cleanup hook (torn down next mode change)
    if (state.scene) state.scene.add(pm);
    const mm = (state.data && state.data.mpm_metrics) || {};
    setLegend(state,
      `<b>기공 (pore / XCT)</b>
       <div style="margin-top:4px"><span style="color:#38bdf8">●</span> void ${vp.length.toLocaleString()} voxels`
       + ` · 공극률 ${(mm.porosity_mpm_pct || 0).toFixed(1)}%</div>
       <div style="margin-top:3px;color:#9ca3af;font-size:11px">전극 envelope에서 AM·SE가 아닌 셀 = 기공망 (solid 숨김,
       XCT/FIB-SEM 분할처럼).  도전재(~4vol%, 기공 내부)는 미차감.</div>`);
    return;
  }
  if (mode === 'econn') {
    /* 전기 연결성 (한양대 slide-19 문법): AM 입자를 집전체-연결(파랑)/고립(빨강)으로 색칠.
     * payload per-particle `econn` = electronic_connectivity(mpm_webapp_payload): AM-AM 접촉 ∪
     * AM-[VGCF/SuperP/SDCP]-cluster 다리 → 집전체 percolation (SE·PTFE = e-절연 제외).
     * GEOMETRY+graph 판정 — σ 배정(STEP3 Kirchhoff) 없이 그릴 수 있는 연결성 지도.
     * 전류밀도/Li-농도 색칠(slide 20-22)은 STEP3+ 필요. */
    const mm = (state.data && state.data.mpm_metrics) || {};
    const ec = (state.data && state.data.econn_summary) || null;
    let have = false;
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      if (m.userData.particles.some(p => p.econn !== undefined)) have = true;
    });
    if (!have) {
      setLegend(state, '<i>이 payload엔 per-particle <b>econn</b>이 없어요 — 최신 '
        + '<b>mpm_webapp_payload.py</b>로 payload를 재생성해서 업로드하면 색칠됩니다.</i>');
      return;
    }
    if (state.meshes.MESH) {                                 // SE = faint context shell
      state.meshes.MESH.visible = true;
      state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.10;
    }
    // ── 연결 AM = 탄소-배선 강도 GRADIENT (binary→graded, user: "칙칙 → CBD 닿는 정도 그라데이션") ──
    // score = # of carbon points (VGCF 2 / SuperP 3 / SDCP 5 — PTFE 4 절연 제외) whose centre lies
    // within (r_AM + 0.3µm) of the AM surface, from the payload's subsampled additive_points via a
    // spatial hash (995 AM × ~120k pts → fast).  SUBSAMPLED counts → RELATIVE wiring only: percentile-
    // normalised p5–p95 → indigo(약) → cyan → cream(강).  Isolated stays red.  Carbon 없으면 binary 폴백.
    const carbonPts = ((state.data && state.data.additive_points) || []).filter(p => p[3] === 2 || p[3] === 3 || p[3] === 5 || p[3] === 6);
    const BAND = 0.3;
    // 서브샘플 가중 보정 — additive_points는 phase별 서브샘플이라 raw count는 payload마다 밀도가
    // 다름.  metrics.additive_counts(전체 seeded)로 w=total/shown을 곱해 부표본을 보정한다.
    // ⚠ 이 양을 "환산 접점수" 라고 부르면 안 된다 (철회, 원장 §18) — d ≥ r 하한이 없고
    //   개체가 아니라 점을 세므로 접점 수가 아니다.  이름 = **AM 근접 탄소 점밀도**.
    // SBE↔DBE 케이스 간 수치·색 비교가 유효해짐 (uniform random subsample → unbiased estimate).
    const _PHN = { 2: 'VGCF', 3: 'SuperP', 5: 'SDCP', 6: 'SWCNT' };
    const _shown = { 2: 0, 3: 0, 5: 0, 6: 0 };   // ★6=SWCNT (σ_e 100 S/cm 도체) — 2026-07-27
    carbonPts.forEach(p => { _shown[p[3]]++; });
    const _acnt = mm.additive_counts || {};
    const wPh = {};
    [2, 3, 5, 6].forEach(ph => {
      const tot = Number(((_acnt[_PHN[ph]] || {}).n_points != null ? _acnt[_PHN[ph]].n_points : _acnt[_PHN[ph]]) || 0);
      wPh[ph] = (tot > 0 && _shown[ph] > 0) ? tot / _shown[ph] : 1;
    });
    let touch = null, contactsOf = null;
    if (carbonPts.length) {
      const CELL = 3.0;
      const hash = new Map();
      const keyOf = (x, y, z) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL) + ',' + Math.floor(z / CELL);
      carbonPts.forEach(p => {
        const k = keyOf(p[0], p[1], p[2]);
        let a = hash.get(k); if (!a) { a = []; hash.set(k, a); } a.push(p);
      });
      touch = new Map();                          // particle-object → AM 근접 탄소 점밀도 (⚠접점 아님)
      contactsOf = new Map();                                // particle-object → 닿은 카본 점들 (패치 overlay)
      ['AM_P', 'AM_S'].forEach(t => {
        const m = state.meshes[t]; if (!m) return;
        m.userData.particles.forEach(p => {
          const rr = p.r + BAND, rr2 = rr * rr;
          let n2 = 0;
          const hits = [];
          const ci = Math.floor(p.x / CELL), cj = Math.floor(p.y / CELL), ck = Math.floor(p.z / CELL);
          const reach = Math.ceil(rr / CELL);
          for (let di = -reach; di <= reach; di++) for (let dj = -reach; dj <= reach; dj++)
            for (let dk = -reach; dk <= reach; dk++) {
              const cell = hash.get((ci + di) + ',' + (cj + dj) + ',' + (ck + dk));
              if (!cell) continue;
              for (const q of cell) {
                const dx = q[0] - p.x, dy = q[1] - p.y, dz = q[2] - p.z;
                if (dx * dx + dy * dy + dz * dz <= rr2) { n2 += (wPh[q[3]] || 1); hits.push(q); }   // 환산(가중)
              }
            }
          touch.set(p, n2);
          if (hits.length) contactsOf.set(p, hits);
        });
      });
    }
    let autoLo = 0, autoHi = 1;
    if (touch) {
      const counts = [...touch.values()].sort((a, b) => a - b);
      autoLo = counts[Math.floor(0.05 * (counts.length - 1))];
      autoHi = Math.max(counts[Math.floor(0.95 * (counts.length - 1))], autoLo + 1);
    }
    // per-payload 자동 스케일 (단일 케이스 읽기용).  케이스 간 색 비교는 여기서 하지 않음 —
    // mpm-lab의 ⚖ 비교 팝업이 두 payload의 counts를 합친 "공동 스케일"로 그려줌 (그쪽이 비교의 정답).
    const lo5 = autoLo, hi95 = autoHi;
    // 톤 = 전류밀도 FIELD와 동일 (jet + 감마 1.6: 대부분 차분한 남색, 진짜 강한 배선만 따뜻하게).
    const gamW = (t) => Math.pow(Math.max(0, Math.min(1, t)), 1.6);
    const colOn = new THREE.Color(0x3b5fd9), colOff = new THREE.Color(0xb91c1c);
    let nOn = 0, nOff = 0, nNA = 0, medTouch = 0;
    if (touch) {
      const cs = [...touch.values()].sort((a, b) => a - b);
      medTouch = cs[Math.floor(cs.length / 2)] || 0;
    }
    // AM = 비교팝업과 동일한 무광 세라믹 회색 (논문 질감 — 캡 색이 정보 전달자).  고립만 통짜 빨강.
    const PAPER_AM = { AM_P: 0xaeb4bc, AM_S: 0xc7ccd2 };
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      const base = new THREE.Color(touch ? PAPER_AM[t] : COL[t]);   // carbon 없으면 binary 폴백(본색)
      m.userData.particles.forEach((p, i) => {
        if (p.econn === undefined) { m.setColorAt(i, colDim); nNA++; }
        else if (!p.econn) { m.setColorAt(i, colOff); nOff++; }
        else { nOn++; m.setColorAt(i, touch ? base : colOn); }
      });
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    flushColors();
    // 접촉 DOMAIN 캡 + glow — ⚖ 비교팝업 buildWiring과 동일 문법 (user 2026-07-14: "단독도 같은
    // 버전으로, 패치×1 고정 + glow 기본, 게이지 없음").  입자별 접점 방향을 28° greedy 클러스터링
    // → 클러스터당 곡면 캡(3-링, r+0.06µm) 하나 = 코팅 패치처럼 읽히는 매끈한 디스크.  캡 색 =
    // 그 입자의 배선 강도(감마 jet, per-payload p5-p95).  glow = depthTest-off 저불투명 2차 캡
    // (r+0.20µm) 깊이-누적 x-ray — 배선 밀도가 워시로 증폭돼 차이가 한눈에.
    if (touch && contactsOf) {
      const f = 1.0;                                         // 패치 각반경 배율 ×1 고정 (슬라이더 없음)
      const SEG = 20, MERGE = Math.cos(28 * Math.PI / 180);
      const PADR = (3 + 3 * f) * Math.PI / 180, MINR = (5 + 3 * f) * Math.PI / 180, MAXR = 0.95;
      const capList = [];
      const c2 = new THREE.Color();
      contactsOf.forEach((hits, p) => {
        if (!p.econn) return;
        const tRaw = Math.max(0, Math.min(1, ((touch.get(p) || 0) - lo5) / Math.max(hi95 - lo5, 1e-9)));
        c2.setHex(jetColor(gamW(tRaw)));
        const cls = [];                                      // 1) 단위 방향 greedy 클러스터 (28°)
        for (const q of hits) {
          let dx = q[0] - p.x, dy = q[1] - p.y, dz = q[2] - p.z;
          const L = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
          dx /= L; dy /= L; dz /= L;
          let best = null, bestDot = MERGE;
          for (const cl of cls) {
            const nl = Math.sqrt(cl.sx * cl.sx + cl.sy * cl.sy + cl.sz * cl.sz) || 1;
            const d = (dx * cl.sx + dy * cl.sy + dz * cl.sz) / nl;
            if (d > bestDot) { bestDot = d; best = cl; }
          }
          if (best) { best.sx += dx; best.sy += dy; best.sz += dz; best.m.push([dx, dy, dz]); }
          else cls.push({ sx: dx, sy: dy, sz: dz, m: [[dx, dy, dz]] });
        }
        for (const cl of cls) {                              // 2) 클러스터 → 캡 파라미터
          const nl = Math.sqrt(cl.sx * cl.sx + cl.sy * cl.sy + cl.sz * cl.sz) || 1;
          const nx = cl.sx / nl, ny = cl.sy / nl, nz = cl.sz / nl;
          let thMax = 0;
          for (const v of cl.m) thMax = Math.max(thMax, Math.acos(Math.max(-1, Math.min(1, v[0] * nx + v[1] * ny + v[2] * nz))));
          const th = Math.min(MAXR, Math.max(MINR, thMax + PADR));
          const ax = Math.abs(ny) < 0.9 ? [0, 1, 0] : [1, 0, 0];
          let t1x = ny * ax[2] - nz * ax[1], t1y = nz * ax[0] - nx * ax[2], t1z = nx * ax[1] - ny * ax[0];
          const t1l = Math.sqrt(t1x * t1x + t1y * t1y + t1z * t1z) || 1;
          t1x /= t1l; t1y /= t1l; t1z /= t1l;
          capList.push({ px: p.x, py: p.y, pz: p.z, r: p.r, nx, ny, nz, t1x, t1y, t1z,
                         t2x: ny * t1z - nz * t1y, t2y: nz * t1x - nx * t1z, t2z: nx * t1y - ny * t1x,
                         th, cr: c2.r, cg: c2.g, cb: c2.b });
        }
      });
      // 곡면 캡 emit — 정점을 구 반경 r+lift 위 각도 링(0/0.55θ/θ)에 놓아 표면을 감싼다.
      // winding: scene swap (x,z,y)=반사(det −1)라 역순으로 감아 바깥면이 front (컬링 버그 방지).
      const emitCaps = (lift, padE) => {
        const vtx = [], vcol = [], idx = [];
        for (const cp of capList) {
          const th = Math.min(MAXR, cp.th + padE), Rp = cp.r + lift;
          const base = vtx.length / 3;
          const pushV = (thk, ph) => {
            const rs = Rp * Math.sin(thk), hc = Rp * Math.cos(thk);
            const cph = Math.cos(ph), sph = Math.sin(ph);
            vtx.push(cp.px + cp.nx * hc + (cp.t1x * cph + cp.t2x * sph) * rs,
                     cp.pz + cp.nz * hc + (cp.t1z * cph + cp.t2z * sph) * rs,
                     cp.py + cp.ny * hc + (cp.t1y * cph + cp.t2y * sph) * rs);   // Z-up swap (x,z,y)
            vcol.push(cp.cr, cp.cg, cp.cb);
          };
          pushV(0, 0);
          for (let s = 0; s < SEG; s++) pushV(0.55 * th, 2 * Math.PI * s / SEG);
          for (let s = 0; s < SEG; s++) pushV(th, 2 * Math.PI * s / SEG);
          const r1 = base + 1, r2 = base + 1 + SEG;
          for (let s = 0; s < SEG; s++) {
            const sn = (s + 1) % SEG;
            idx.push(base, r1 + sn, r1 + s);
            idx.push(r1 + s, r2 + sn, r2 + s);
            idx.push(r1 + s, r1 + sn, r2 + sn);
          }
        }
        if (!vtx.length) return null;
        const g2 = new THREE.BufferGeometry();
        g2.setAttribute('position', new THREE.Float32BufferAttribute(vtx, 3));
        g2.setAttribute('color', new THREE.Float32BufferAttribute(vcol, 3));
        g2.setIndex(idx);
        g2.computeVertexNormals();
        return g2;
      };
      const grpP = new THREE.Group();
      const gMain = emitCaps(0.06, 0);
      if (gMain) {
        const dom = new THREE.Mesh(gMain, new THREE.MeshLambertMaterial({
          vertexColors: true, side: THREE.DoubleSide }));
        dom.renderOrder = 20; grpP.add(dom);
        const gGlow = emitCaps(0.20, 3 * Math.PI / 180);     // ✨ glow 기본 ON
        if (gGlow) {
          const gm = new THREE.Mesh(gGlow, new THREE.MeshBasicMaterial({
            vertexColors: true, transparent: true, opacity: 0.10,
            depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
          gm.renderOrder = 40; grpP.add(gm);
        }
      }
      if (grpP.children.length) {
        state.additivePointGroup = grpP;                     // mode-switch cleanup 재사용
        if (state.scene) state.scene.add(grpP);
      }
    }
    const pct = (nOn + nOff) ? (100 * nOn / (nOn + nOff)) : 0;
    const nClFull = ec && ec.n_carbon_clusters != null ? Number(ec.n_carbon_clusters) : null;
    const jstops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
    const wireBar = touch
      ? `<div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${jstops.join(',')})"></div>
         <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>약함 ${Math.round(lo5)}</span><span>AM 근접 탄소 점밀도 (임의단위)</span><span>강함 ${Math.round(hi95)}</span></div>
         <div style="margin-top:2px;color:#f59e0b;font-size:10.5px">⚠ <b>접점 수가 아니다</b> — AM 중심에서 r+0.3&nbsp;µm 안의 <b>탄소 점</b>을 세고 부표본 가중을 곱한 값이다.  d&nbsp;≥&nbsp;r 하한이 없어 내부 점도 들어가고, 개체가 아니라 점을 세므로 점 목록을 복제하면 값이 2배가 된다.  <b>이 숫자를 인용하지 말 것</b> — 정량값은 <code>cbd_contacts_per_am.py</code> (전수·개체·외피).</div>
         <div style="margin-top:2px;color:#9ca3af;font-size:10.5px">중앙값 <b>${Math.round(medTouch).toLocaleString()}</b> (임의단위) · 도메인 캡=28° 클러스터(패치×1)+✨glow 깊이누적 · ⚖ 팝업과 동일 문법(거긴 공동 스케일) · 감마톤=전류밀도와 동일</div>`
      : '';
    state.cbarSpec = touch ? { map: 'jet', gamma: 1.6,
      title: 'Conductive-additive density near AM, arb. units (p5\u2013p95) \u2014 NOT a contact count',
      left: '\uc57d\ud568 ' + Math.round(lo5), right: '\uac15\ud568 ' + Math.round(hi95) } : null;
    setLegend(state,
      `<b>전기 연결성 — 탄소 배선 강도</b>
       <div style="margin-top:4px">연결 <b>${nOn.toLocaleString()}</b>
         &nbsp;<span style="color:#dc2626;font-size:13px">●</span> 고립 ${nOff.toLocaleString()}
         ${nNA ? `&nbsp;<span style="color:#6b7280">● n/a ${nNA}</span>` : ''}
         &nbsp;— 연결률 <b>${(ec && ec.connected_pct != null ? ec.connected_pct : pct).toFixed(1)}%</b>`
       + (nClFull != null ? ` · cluster ${nClFull.toLocaleString()}` : '') + `</div>`
       + wireBar
       + `<div style="margin-top:2px;color:#9ca3af;font-size:10.5px">AM-AM ∪ AM-carbon 다리 → 집전체 연결 (SE·PTFE 제외)</div>`);
    return;
  }
  if (mode === 'cbd') {
    /* CBD 도메인 (tomography-FEM 논문 문법): carbon + binder를 하나의 융합 반투명 상으로 —
     * VGCF/SuperP/SDCP/PTFE 전부 한 색(노랑)의 soft-disc 2겹 blob.  시각화 전용 lumping:
     * STEP3 물리는 상별 σ 유지 (PTFE=절연) — legend에 명시. */
    const fibres = ((state.data && state.data.additive_fibres) || []);
    const fibrePh = new Set(fibres.map(f => f.phase));
    const loose = ((state.data && state.data.additive_points) || []).filter(p => !fibrePh.has(p[3]));
    let nPts = loose.length; fibres.forEach(f => { nPts += f.pts.length; });
    if (!nPts) {
      setLegend(state, '<i>이 payload엔 첨가제가 없어요 (--add-recipe 런 + --phase payload 필요).</i>');
      return;
    }
    if (state.meshes.MESH) {
      state.meshes.MESH.visible = true;
      state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.12;
    }
    ['AM_P', 'AM_S'].forEach(ty => {                       // AM stays the grey solid subject
      const m = state.meshes[ty]; if (!m) return;
      const base = new THREE.Color(0x9a9a9a);
      m.userData.particles.forEach((p, i) => m.setColorAt(i, base));
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    flushColors();
    const pos = new Float32Array(nPts * 3);
    let w = 0;
    const put = (q) => { pos[3 * w] = q[0]; pos[3 * w + 1] = q[2]; pos[3 * w + 2] = q[1]; w++; };
    fibres.forEach(f => f.pts.forEach(put));
    loose.forEach(p => put(p));
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const grp = new THREE.Group();
    const cbdCol = new THREE.Color(0xd9c400);              // CBD yellow (논문 문법)
    for (const [sz, op] of [[1.6, 0.20], [0.7, 0.6]]) {
      const pm = new THREE.Points(g, new THREE.PointsMaterial({
        size: sz, color: cbdCol, sizeAttenuation: true, depthTest: false, depthWrite: false,
        map: roundDotTex(), transparent: true, opacity: op, alphaTest: 0.05 }));
      pm.renderOrder = 999; grp.add(pm);
    }
    state.additivePointGroup = grp;
    if (state.scene) state.scene.add(grp);
    const ac = ((state.data && state.data.mpm_metrics) || {}).additive_counts || {};
    setLegend(state,
      `<b>CBD 도메인</b> <span style="color:#d9c400;font-size:13px">●</span>
       carbon+binder 통합상 (${Object.entries(ac).map(([k, v]) => `${k} ${Number(v).toLocaleString()}`).join(' · ') || '—'})
       <div style="margin-top:2px;color:#9ca3af;font-size:11px">시각화 lumping — STEP3 σ 물리는 상별 유지 (PTFE=절연)</div>`);
    return;
  }
  if (mode === 'je_field' || mode === 'ji_field' || mode === 'kt_field' || mode === 'jt_field') {
    /* STEP3 current-density FIELD (paper Fig-2/Fig-4 grammar): a per-voxel |J| point cloud of the
     * CONDUCTING phase — electronic (AM+carbon) or ionic (SE+SDCP) — coloured jet + gamma-compressed
     * so only the true conduction backbone leaves the deep-blue field.  The OPPOSITE (blocking) phase
     * is a faint dark ghost for context.  Same p99.8/gamma normalisation as the je AM-sphere map.
     * ★kt_field = 열류 |k∇T| (STEP3 열전도, 多상=全상 solid) — 전자 ghost 경로 재사용, 색=열 hot-spot. */
    const ionic = mode === 'ji_field';
    const thermal = mode === 'kt_field';
    const joule = mode === 'jt_field';                        // #29: 전자망 Joule 발열밀도 q∝|J|²/σ (AM+carbon phase)
    const fld = joule ? ((state.data && state.data.joule_field) || [])
              : thermal ? ((state.data && state.data.thermal_field) || [])
                        : ((state.data && state.data[ionic ? 'ionic_field' : 'electronic_field']) || []);
    const mm = (state.data && state.data.mpm_metrics) || {};
    const s3 = mm.step3 || (state.data && state.data.step3) || null;
    if (!fld.length) {
      setLegend(state, '<i>이 payload엔 ' + (joule ? 'Joule 발열(q∝|J|²/σ)' : thermal ? '열류(|k∇T|)' : ionic ? '이온' : '전자')
        + ' FIELD가 없어요 — ' + (joule ? 'payload를 <b>--joule-heat</b>로 재생성하세요 (전자망 percolation 필요; '
        + 'SE-only 베드는 σ_e=0이라 발열 없음).' : '최신 <b>mpm_webapp_payload.py</b>(--field·thermal 기본 ON)로 payload를 '
        + '재생성해 업로드하세요 (MPM 재실행 불필요).') + '</i>');
      return;
    }
    // AM spheres = dark translucent GHOST in BOTH field modes (user: "전자에도 AM 넣어줘") —
    // gives the particle-scale spatial context while the cloud carries the |J| colours.  In the
    // electronic mode the AM interior is also in the cloud, but it sits ~0% of the current (deep
    // navy dots), so the ghost outline reads better than the dots did.  Layer checkboxes still work.
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      const base = new THREE.Color(0x0a0e1a);
      m.userData.particles.forEach((p, i) => m.setColorAt(i, base));
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      // ghost RESPECTS the layer checkbox — the backbone slider rebuilds this mode, and forcing
      // visible=true resurrected AM the user had unchecked (bug report).
      const cb = document.querySelector(`.viewer-controls input[data-layer="${t}"]`);
      m.visible = cb ? cb.checked : true;
      m.material.transparent = true; m.material.opacity = ionic ? 0.13 : 0.12;
    });
    if (state.meshes.MESH) {
      if (ionic) { state.meshes.MESH.visible = false; }     // ionic: SE is IN the cloud → hide mesh
      else {                                                // electronic: SE = insulator ghost (checkbox 존중)
        const mcb = document.querySelector('.viewer-controls input[data-layer="MESH"]');
        state.meshes.MESH.visible = mcb ? mcb.checked : true;
        state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.09;
      }
    }
    const jv = fld.map(p => p[3]);
    //  ★ 2026-11-30 (`SELF-206`) — 색 분모 = `_fieldColorDenom` (SELF-45 뒤 payload = 1 · 옛 payload = 점군 p99.8).
    //    전자 · 이온 = 그 채널 field_scale 의 basis · 열류 · Joule = payload 세대 표지 (field_scale_e | _ion 의 basis).
    const _fsv = (s3 && s3[ionic ? 'field_scale_ion' : 'field_scale_e']) || {};
    const _genv = (s3 && ((s3.field_scale_e || {}).percentile_basis || (s3.field_scale_ion || {}).percentile_basis)) || null;
    const hi = _fieldColorDenom(jv, (thermal || joule) ? _genv : _fsv.percentile_basis);
    const gam = (t) => Math.pow(Math.max(0, Math.min(1, t / hi)), 1.6);
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(fld.length * 3), col = new Float32Array(fld.length * 3);
    const c = new THREE.Color();
    for (let i = 0; i < fld.length; i++) {
      const p = fld[i];
      pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];   // Z-up swap (x,z,y)
      c.setHex(jetColor(gam(p[3])));
      col[3 * i] = c.r; col[3 * i + 1] = c.g; col[3 * i + 2] = c.b;
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const grp = new THREE.Group();
    // background cloud — deliberately MORE transparent (user: "voxelization 약간 투명화") so the
    // backbone reads on top; still shows the full conducting phase as context.
    for (const [sz, op] of [[0.9, 0.10], [0.42, 0.55]]) {    // soft halo + light core
      const pm = new THREE.Points(g, new THREE.PointsMaterial({
        size: sz, vertexColors: true, sizeAttenuation: true, map: roundDotTex(),
        transparent: true, opacity: op, alphaTest: 0.02, depthWrite: false }));
      pm.renderOrder = 900; grp.add(pm);
    }
    // ── 백본 (전류 고속도로) — percolation-style skeleton ──────────────────────
    // hot set = the voxels carrying the top 80% of Σ|J| (heavy-tailed → few); rendered as a
    // CBD-grammar FUSED bulk (big soft sprites merge contiguous voxels into strands) + explicit
    // lattice-adjacency LINES (6-neighbour on the vox grid) = the connected conduction network.
    const vox3 = (s3 && s3.vox_um) || 0.4;
    const bbPct = state._fieldBackbonePct || 80;             // target: 백본이 나를 전류 분율 (slider)
    const orderIdx = Array.from({ length: fld.length }, (_, i) => i).sort((a, b) => jv[b] - jv[a]);
    const jTot = jv.reduce((a, b) => a + b, 0) || 1;
    let acc = 0, nHot = 0;
    while (nHot < orderIdx.length && nHot < 30000 && acc < (bbPct / 100) * jTot) { acc += jv[orderIdx[nHot]]; nHot++; }
    const bbShare = Math.round(100 * acc / jTot);            // ACTUAL share carried (cap-honest: ionic
    const hotIdx = orderIdx.slice(0, nHot);                  //   diffuse fields hit the 30k cap below target)
    const hPos = new Float32Array(nHot * 3), hCol = new Float32Array(nHot * 3);
    const cellOf = (p) => Math.round(p[0] / vox3 - 0.5) + ',' + Math.round(p[1] / vox3 - 0.5) + ','
                        + Math.round(p[2] / vox3 - 0.5);
    const hotMap = new Map();
    hotIdx.forEach((fi, k) => {
      const p = fld[fi];
      hPos[3 * k] = p[0]; hPos[3 * k + 1] = p[2]; hPos[3 * k + 2] = p[1];
      c.setHex(jetColor(gam(p[3])));
      hCol[3 * k] = c.r; hCol[3 * k + 1] = c.g; hCol[3 * k + 2] = c.b;
      hotMap.set(cellOf(p), k);
    });
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.BufferAttribute(hPos, 3));
    hg.setAttribute('color', new THREE.BufferAttribute(hCol, 3));
    const backboneGrp = new THREE.Group();
    // fused-bulk look (CBD 문법) — ADAPTIVE size: sparse backbone (electronic web) gets fat strands;
    // a diffuse field (ionic through bulk SE) gets slimmer sprites so it doesn't mush into cauliflower.
    const bbSizes = nHot <= 12000 ? [[1.7, 0.30], [0.85, 0.95]] : [[1.05, 0.20], [0.55, 0.92]];
    for (const [sz, op] of bbSizes) {
      const pm = new THREE.Points(hg, new THREE.PointsMaterial({
        size: sz, vertexColors: true, sizeAttenuation: true, map: roundDotTex(),
        transparent: true, opacity: op, alphaTest: 0.03, depthWrite: false }));
      pm.renderOrder = 950; backboneGrp.add(pm);
    }
    {                                                        // lattice-adjacency edges (percolation skeleton)
      const ePos = [], eCol = [];
      hotIdx.forEach((fi, k) => {
        const p = fld[fi];
        const ci = Math.round(p[0] / vox3 - 0.5), cj = Math.round(p[1] / vox3 - 0.5),
              ck = Math.round(p[2] / vox3 - 0.5);
        for (const [di, dj, dk] of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) {   // +dir only → no duplicates
          const nb = hotMap.get((ci + di) + ',' + (cj + dj) + ',' + (ck + dk));
          if (nb === undefined) continue;
          ePos.push(hPos[3 * k], hPos[3 * k + 1], hPos[3 * k + 2],
                    hPos[3 * nb], hPos[3 * nb + 1], hPos[3 * nb + 2]);
          eCol.push(hCol[3 * k], hCol[3 * k + 1], hCol[3 * k + 2],
                    hCol[3 * nb], hCol[3 * nb + 1], hCol[3 * nb + 2]);
        }
      });
      if (ePos.length) {
        const eg = new THREE.BufferGeometry();
        eg.setAttribute('position', new THREE.Float32BufferAttribute(ePos, 3));
        eg.setAttribute('color', new THREE.Float32BufferAttribute(eCol, 3));
        const lm = new THREE.LineSegments(eg, new THREE.LineBasicMaterial({
          vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false }));
        lm.renderOrder = 940; backboneGrp.add(lm);
      }
    }
    backboneGrp.visible = state._fieldBackboneOn !== false;  // default ON, remembered across modes
    grp.add(backboneGrp);
    state.additivePointGroup = grp;                          // reuse the mode-switch cleanup hook
    if (state.scene) state.scene.add(grp);
    if (state.applyClip) state.applyClip();                  // 단면 뷰를 새 point 재질에도 적용
    const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
    const sigTxt = joule
      ? (s3 && s3.joule ? '집중 hot_frac_50 ' + Number(s3.joule.hot_frac_50).toFixed(3) + ' · conc ' + Number(s3.joule.conc_ratio).toFixed(1) + '× (작을수록 발열 집중)' : '')
      : thermal
      ? (s3 && s3.thermal && s3.thermal.k_eff_W_mK != null ? 'κ_eff ' + Number(s3.thermal.k_eff_W_mK).toFixed(2) + ' W/m·K (多상·상한)' : '')
      : ionic
      ? (s3 && s3.sigma_ion_eff_S_cm != null ? 'σ_ion_eff ' + Number(s3.sigma_ion_eff_S_cm).toExponential(2) + ' S/cm' : '')
      : (s3 && s3.sigma_e_eff_S_cm != null ? 'σ_e_eff ' + Number(s3.sigma_e_eff_S_cm).toExponential(2) + ' S/cm' : '');
    const share = ionic ? (s3 && s3.ion_dissipation_share) : (s3 && s3.dissipation_share);
    // 정량 스케일 (payload field_scale_*): focus_top = 컬러바 상단(p99.8)의 |J|/⟨J_z⟩ 배율
    // (바이어스 무관), j_top = A/cm² @ΔV=1V.  구 payload엔 없음 → 기존 상대 라벨 폴백.
    const fsc = (joule || thermal) ? null   // Joule q∝|J|²/σ·열류는 전자 mA/cm² 크레이트 무의미 → 상대 바
              : ionic ? (s3 && s3.field_scale_ion) : (s3 && s3.field_scale_e);
    const fmtP = v => { const x = Number(v); return x >= 100 ? x.toPrecision(3) : x.toPrecision(2); };
    setLegend(state,
      `<b>${joule ? '🔥 Joule 발열밀도 q∝|J|²/σ' : thermal ? '🔥 열류 |k∇T|' : ionic ? '이온 (Li⁺) 전류밀도' : '전자 (e⁻) 전류밀도'} FIELD (STEP3 · ${ionic ? 'SE+SDCP' : 'AM+carbon'}${joule ? ' 발열=전자망' : ''})</b>`
      + (sigTxt ? `<div style="margin-top:3px"><b style="font-size:13px">${sigTxt}</b></div>` : '')
      + (joule ? jouleScopeNote(s3) : '')                   // RINT-04 — bulk-only · 지도 밖 계면 몫
      + _fieldSourceNote(fsc)                               // PV3R-P2-02 — 새 출처 · 셀 |J| 범위 · 면 아닌 접합 몫 (옛 payload = '')
      + `<div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${stops.join(',')})"></div>`
      + (fsc
         ? `<div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>0</span><span>|J| / ⟨J_z⟩ &nbsp;(색 패턴 = 1V·1C 동일)</span><span>×${fmtP(fsc.focus_top)}</span></div>`
           + (fsc.j_1C_mA_cm2
              ? `<div style="margin-top:5px;padding:6px 8px;background:#0d1117;border:1px solid #f97316;border-radius:6px">
                   <div style="font-size:11.5px;color:#fbbf24">🔋 운전 전류밀도&nbsp; <input id="fld-crate" type="number" value="1" min="0.05" step="0.05" style="width:46px;font-size:12px;background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:4px;padding:1px 4px"> C 기준 (mA/cm²)</div>
                   <div style="font-size:12.5px;color:#e5e7eb;margin-top:3px">⟨J⟩ <b><span id="fld-jmean-abs"></span></b> · 피크(p99.8) <b><span id="fld-jtop-abs"></span></b></div>
                   <div style="font-size:10px;color:#6b7280;margin-top:2px">= 면적용량 ${fmtP(fsc.areal_capacity_mAh_cm2)} mAh/cm² × C-rate × (평균 / 집중 ×${fmtP(fsc.focus_top)}) · 색 패턴은 선형이라 그대로</div>
                 </div>`
              : `<div style="font-size:9.5px;color:#6b7280">운전 국소값 = (|J|/⟨J⟩) × 면적전류밀도(mA/cm²)</div>`)
           + `<div style="margin-top:4px;padding:5px 8px;background:#0d1117;border:1px solid #374151;border-radius:6px">
                <div style="font-size:10.5px;color:#9ca3af">🔎 수송 프로브 @ΔV=1V (A/cm²) — <b>운전점 아님</b>, σ 특성화용</div>
                <div style="font-size:11.5px;color:#cbd5e1;margin-top:2px">⟨J_z⟩ <b>${fmtP(fsc.j_mean_z_A_cm2_per_V)}</b> · 피크(p99.8) <b>${fmtP(fsc.j_top_A_cm2_per_V)}</b>&nbsp; = σ_eff·ΔV/L (×focus ${fmtP(fsc.focus_top)})</div>
                <div style="font-size:9px;color:#6b7280;margin-top:1px">1V는 큰 바이어스라 값이 큼(σ 반영) — 물리 운전은 위 🔋@1C</div>
              </div>`
         : `<div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>0</span><span>|J| (0–p99.8)</span><span>high</span></div>`)
      + `<label style="display:block;margin-top:5px;font-size:11.5px;color:#e5e7eb;cursor:pointer">
           <input type="checkbox" id="fld-backbone" ${backboneGrp.visible ? 'checked' : ''}>
           🔥 백본 <b>${nHot.toLocaleString()}</b>복셀 = 전류 <b>${bbShare}%</b>
           <span id="fld-bb-pct-lab" style="color:#9ca3af;font-size:10.5px">(목표 ${bbPct}%)</span></label>`
      + `<input type="range" id="fld-bb-pct" min="30" max="95" step="5" value="${bbPct}" style="accent-color:#f97316;height:12px">`
      + `<div style="margin-top:3px;color:#9ca3af;font-size:10.5px">${Math.round(fld.length / 1000)}k점(반투명 배경) · ${ionic ? 'AM' : 'AM·SE'} 고스트(체크박스로 on/off) · 단면뷰·6×촬영</div>`
      + (share ? `<div style="margin-top:2px;color:#9ca3af;font-size:10.5px">손실분담 `
          + Object.entries(share).filter(([, v]) => v >= 0.001).map(([k, v]) => `${k} ${(100 * v).toFixed(0)}%`).join(' · ') + `</div>` : '')
      + `<div style="margin-top:6px;padding:6px 7px;background:#0d1117;border:1px solid #2a2d3e;border-radius:6px">
           <div style="display:flex;justify-content:space-between;align-items:center">
             <b style="font-size:11.5px;color:#cbd5e1">두께방향 프로파일 ${joule ? '⟨q⟩(z) 발열' : thermal ? 'T(z)·열류' : '(Fig 4e)'}</b>
             <button id="fld-prof-dl" title="이 프로파일을 PNG(3×)+CSV로 저장" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:1px 7px;cursor:pointer;font-size:12px">📈</button>
           </div>
           <canvas id="fld-prof" width="220" height="120" style="width:100%;margin-top:4px;border-radius:4px"></canvas>
           <div id="fld-prof-cap" style="font-size:10px;color:#6b7280;margin-top:2px"></div>
         </div>`);
    // ── 두께방향 프로파일 (Oh2025 Fig4e): φ(z) [신형 payload] 우선, 없으면 ⟨|J|⟩(z) 폴백 ──
    (() => {
      const cv = document.getElementById('fld-prof'), cap = document.getElementById('fld-prof-cap');
      if (!cv) return;
      const pp = s3 && s3.phi_profile;
      // ★ 2026-08-04 수정: netKey 가 `ionic ? 'ionic' : 'electronic'` 이라 **열류(kt_field)·Joule
      //   (jt_field) 모드가 전자 φ(z) 를 자기 프로파일인 양** 그렸다.  모드별로 갈라준다:
      //     thermal → T(z)@ΔT=1 (자기 ∇·(k∇T)=0 solve; 신형 payload 의 phi_profile.thermal)
      //     joule   → 전위 자체가 없음 (q∝|J|²/σ 는 SOURCE 밀도) → 항상 필드-클라우드 ⟨q⟩(z)
      const netKey = joule ? null : thermal ? 'thermal' : ionic ? 'ionic' : 'electronic';
      const modeCol = joule ? '#f59e0b' : thermal ? '#fb923c' : ionic ? '#a78bfa' : '#f87171';
      let rows = [], curves = [], yLab = '', capTxt = '', hdr = '', title = '';
      if (netKey && pp && pp[netKey] && pp[netKey].z_um) {    // 정확한 φ(z)/T(z) = Fig4e
        const src = pp[netKey], L = Math.max(...src.z_um);
        curves.push({ zs: src.z_um, ys: src.phi, color: modeCol, dash: false });
        // bare 집전체 점선은 전자 전용 — 이온·열전도엔 대응물이 없다.
        const bz = (!ionic && !thermal && pp.electronic_bare && pp.electronic_bare.z_um) ? pp.electronic_bare : null;
        if (bz) curves.push({ zs: bz.z_um, ys: bz.phi, color: modeCol, dash: true });
        yLab = thermal ? 'T (@ΔT=1)' : 'φ (V @ΔV=1V)';
        capTxt = thermal
          ? 'T(z) @ΔT=1 — ∇·(k∇T)=0 정규화 온도 (열류 아님; 기울기 ∝ 국소 열저항).  多상(全상 열통과)이라 마스크가 전자·이온망보다 넓다'
          : `φ(z) @ΔV=1V — Oh2025 Fig4e 대응${ionic ? '' : ' · 실선 정본 / 점선 bare 집전체(계면 강하)'}`;
        hdr = thermal ? 'z_um,z_over_L,T_norm' : 'z_um,z_over_L,phi_V,phi_bare_V';
        title = thermal ? '두께방향 T(z) 프로파일 (열전도 ΔT=1)' : '두께방향 φ(z) 프로파일 (Oh2025 Fig4e)';
        rows = src.z_um.map((z, i) => thermal
          ? [z.toFixed(2), (z / L).toFixed(4), src.phi[i]]
          : [z.toFixed(2), (z / L).toFixed(4), src.phi[i], bz ? bz.phi[i] : '']);
      } else if (fld.length) {                               // 폴백: 필드 클라우드 층평균
        const NB = 24, sum = new Float64Array(NB), cnt = new Int32Array(NB);
        let zmx = 1e-9; for (const p of fld) if (p[2] > zmx) zmx = p[2];
        for (const p of fld) { const b = Math.max(0, Math.min(NB - 1, Math.floor(p[2] / zmx * NB))); sum[b] += p[3]; cnt[b]++; }
        const zs = [], ys = [];
        for (let b = 0; b < NB; b++) if (cnt[b]) { zs.push((b + 0.5) / NB * zmx); ys.push(sum[b] / cnt[b]); }
        curves.push({ zs, ys, color: modeCol, dash: false });
        yLab = joule ? '⟨q⟩(z) 상대' : thermal ? '⟨|k∇T|⟩(z) 상대' : '⟨|J|⟩(z) 상대';
        capTxt = (joule ? '⟨q⟩(z) 상대 — Joule 발열밀도 q∝|J|²/σ 층평균 (전위 대응물 없음: 발열은 SOURCE 밀도)'
                : thermal ? '⟨|k∇T|⟩(z) 상대 — 열류 크기 층평균'
                : '⟨|J|⟩(z) 상대')
          + ' (필드 클라우드 서브샘플 — 노이즈 있음)'
          + (joule ? '' : thermal ? ' · 매끈한 T(z)는 <b>payload 재생성</b> 후'
                                  : ' · 정확한 매끈한 φ(z) Fig4e는 <b>payload 재생성</b> 후');
        hdr = joule ? 'z_um,z_over_L,q_rel' : thermal ? 'z_um,z_over_L,kgradT_rel' : 'z_um,z_over_L,jmag_rel';
        title = joule ? '두께방향 Joule 발열밀도 ⟨q⟩(z)'
              : thermal ? '두께방향 열류 ⟨|k∇T|⟩(z)' : '두께방향 ⟨|J|⟩(z) 프로파일';
        rows = zs.map((z, i) => [z.toFixed(2), (z / zmx).toFixed(4), ys[i].toFixed(5)]);
      } else { cap.textContent = '프로파일 데이터 없음'; return; }
      drawZProfileCanvas(cv, curves, yLab);                  // 인라인 미리보기
      cap.innerHTML = capTxt;
      state._fldProf = { rows, header: hdr, curves, yLab, title };  // 고해상 export용 원자료 보존
    })();
    const pfBtn = document.getElementById('fld-prof-dl');
    if (pfBtn) pfBtn.onclick = () => {
      const pr = state._fldProf;
      if (!pr) return;
      const big = document.createElement('canvas'); big.width = 1280; big.height = 760;   // ★matplotlib 흰배경 실선판 (다운로드)
      drawZProfileMPL(big, pr.curves, pr.yLab, '집전체', '분리막',
        // ★ 제목은 프로파일이 스스로 들고 온다 (예전엔 yLab 에 'φ' 가 있나로 추측 → 열류·Joule 이
        //   전부 'Fig4e' 라는 남의 제목을 달았다).  구형 state 대비 폴백만 남김.
        pr.title || (String(pr.yLab).indexOf('φ') >= 0 ? '두께방향 φ(z) 프로파일 (Oh2025 Fig4e)' : '두께방향 프로파일'));
      // 케이스별 유니크 파일명 (안 그러면 elec_zprofile / _1 로 뭉개짐).  ★레시피(additive_counts)를
      // 우선 — payload에 내재적이라 SBE(VGCF-PTFE)↔DBE(VGCF-PTFE-SDCP)가 항상 다름.  collector selected는
      // 두 payload에서 같은 기본값(SBE)일 수 있어 구분 불가 → SBE/DBE 토큰만 가독성용으로 덧붙임.
      const _d = state.data || {}, _s3d = ((_d.mpm_metrics || {}).step3) || {};
      const _rec = Object.keys((_d.mpm_metrics || {}).additive_counts || {}).join('-');
      const _sel = (((_s3d.collector || {}).selected) || {}).name || '';
      const _tok = (_sel.match(/SBE|DBE/i) || [''])[0].toUpperCase();
      const _dist = [_rec, _tok].filter(Boolean).join('_');
      const _slug = String([_d.case || '', _dist].filter(Boolean).join('_'))
        .replace(/[^\w.-]+/g, '_').replace(/_+/g, '_').replace(/^_|_$/g, '').slice(0, 70);
      // ★ 2026-08-04: 여기도 netKey 와 같은 이분법이라 열류·Joule 이 'elec_zprofile' 로 저장돼
      //   전자 프로파일과 파일명이 겹쳤다 (네 채널이 한 이름을 두고 _1/_2 로 뭉개짐).
      const tag = (joule ? 'joule_q' : thermal ? 'therm' : ionic ? 'ion' : 'elec')
                + '_zprofile' + (_slug ? '_' + _slug : '');
      const a1 = document.createElement('a'); a1.href = big.toDataURL('image/png'); a1.download = tag + '.png';
      document.body.appendChild(a1); a1.click(); a1.remove();
      const csv = pr.header + '\n' + pr.rows.map(r => r.join(',')).join('\n');
      const a2 = document.createElement('a'); a2.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
      a2.download = tag + '.csv'; document.body.appendChild(a2); a2.click(); a2.remove();
      setTimeout(() => URL.revokeObjectURL(a2.href), 5000);
    };
    const bbCb = document.getElementById('fld-backbone');
    if (bbCb) bbCb.onchange = () => { state._fieldBackboneOn = bbCb.checked; backboneGrp.visible = bbCb.checked; };
    const bbSl = document.getElementById('fld-bb-pct'), bbLab = document.getElementById('fld-bb-pct-lab');
    if (bbSl) {
      bbSl.oninput = () => { if (bbLab) bbLab.textContent = '(목표 ' + bbSl.value + '%)'; };
      bbSl.onchange = () => { state._fieldBackbonePct = +bbSl.value; applyViewMode(state, mode); };  // rebuild
    }
    const crIn = document.getElementById('fld-crate');       // mA/cm² 절대 라벨 (C-rate 입력 연동)
    if (crIn && fsc && fsc.j_1C_mA_cm2) {
      const updAbs = () => {
        const c = Math.max(parseFloat(crIn.value) || 1, 0.001);
        const jm = fsc.j_1C_mA_cm2 * c;
        const e1 = document.getElementById('fld-jmean-abs'), e2 = document.getElementById('fld-jtop-abs');
        if (e1) e1.textContent = jm.toPrecision(3);
        if (e2) e2.textContent = (jm * fsc.focus_top).toPrecision(3);
      };
      crIn.oninput = updAbs; updAbs();
    }
    // 컬러바 PNG 버튼용 정량 스펙 (수치 눈금 + 단위 부제) — 구 payload는 상대 라벨 폴백
    state.cbarSpec = fsc
      ? { map: 'jet', gamma: 1.6,
          title: (thermal ? '|k∇T|' : ionic ? '|J_ion|' : '|J_e|') + ' / ⟨J_z⟩ current-focusing (p99.8-normalized)',
          ticks: _focusTicks(fsc),
          sub: (fsc.j_1C_mA_cm2
                ? '@1C: ⟨J⟩ = ' + fmtP(fsc.j_1C_mA_cm2) + ' mA/cm² · top(p99.8) = '
                  + fmtP(fsc.j_1C_mA_cm2 * fsc.focus_top) + ' mA/cm² · '
                : '')
             + 'top(p99.8) = ' + fmtP(fsc.j_top_A_cm2_per_V) + ' A/cm² @ΔV=1V' }
      : { map: 'jet', gamma: 1.6,
          title: (thermal ? '|k∇T|' : ionic ? '|J_ion|' : '|J_e|') + ' relative current density (p99.8-normalized)',
          left: '0', right: 'high' };
    state.cbarSpecMode = mode;
    return;
  }
  if (mode === 'jrxn') {
    /* STEP4-v1 반응 전류밀도 (랩 slide-20 물리판): 전자망(집전체)×이온망(분리막)을 AM|SE·AM|SDCP
     * 접촉면의 선형화 BV로 결합해 푼 입자별 반응전류 i/ī.  색 = 그 입자가 충전 반응을 얼마나
     * 담당하나 (상대값 — linear라 C-rate 무관).  navy ≈ 반응 소외(접근성 나쁨) / red = 핫스팟. */
    const mm = (state.data && state.data.mpm_metrics) || {};
    const s3 = mm.step3 || null;
    const rxn = s3 && s3.rxn;
    const vals = [];
    ['AM_P', 'AM_S'].forEach(ty => {
      const m = state.meshes[ty]; if (!m) return;
      m.userData.particles.forEach(p => { if (p.jrxn !== undefined) vals.push(p.jrxn); });
    });
    if (!vals.length) {
      setLegend(state, (rxnScopeNote(s3) || ('<i>이 payload엔 STEP4 반응전류(<b>jrxn</b>)가 없어요 — 최신 '
        + '<b>mpm_webapp_payload.py</b>(--step4 기본 ON)로 payload를 재생성해 업로드하세요 '
        + '(MPM 재실행 불필요).</i>')));   // RINT-05 — r-ON 으로 끈 것이면 그 사유
      return;
    }
    if (state.meshes.MESH) {                                 // SE = 얇은 이온-공급 맥락
      state.meshes.MESH.visible = true;
      state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.10;
    }
    const sorted = [...vals].sort((x, y) => x - y);
    const hi = Math.max(sorted[Math.floor(0.998 * (sorted.length - 1))], 1e-9);
    const gam = (t) => Math.pow(Math.max(0, Math.min(1, t / hi)), 1.6);
    ['AM_P', 'AM_S'].forEach(ty => {
      const m = state.meshes[ty]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        if (p.jrxn === undefined) { m.setColorAt(i, colDim); return; }
        m.setColorAt(i, new THREE.Color(jetColor(gam(p.jrxn))));
      });
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    flushColors();
    const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
    setLegend(state,
      `<b>🔋 반응 전류밀도 (STEP4 · 저율 충전)</b>
       <div style="margin-top:2px;color:#9ca3af;font-size:10.5px">전자망×이온망을 AM|SE·SDCP 접촉면 BV로 결합 — 입자별 충전 반응 분담 (i/ī 상대)</div>
       <div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${stops.join(',')})"></div>
       <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>0 (반응 소외)</span><span>i/ī (0–p99.8)</span><span>핫스팟</span></div>`
      + (rxn ? `<div style="margin-top:3px;color:#9ca3af;font-size:10.5px">BV faces ${Number(rxn.n_bv_faces).toLocaleString()} · active AM ${rxn.active_am_pct}% · i0 ${rxn.i0_A_m2} A/m² (⚠F1 hook) · 선형화 BV·균일 SOC</div>` : ''));
    return;
  }
  if (mode === 'st4_soc' || mode === 'st4_face') {
    if (state.isSeed) {
      setLegend(state, '<i>STEP4-v2는 <b>압축 후</b> 구조 위의 동역학이에요 — "MPM (압축 후)" 뷰에서 보세요.</i>');
      return;
    }
    const m2 = (state.dataUrl || '').match(/\/mpm-lab\/data\/([^/?#]+)/);
    const st4Url = m2 ? '/mpm-lab/st4/' + m2[1] : null;
    state._st4Url = st4Url;                                   // 렌더 legend의 '교체' 버튼이 사용
    if (!state.st4) {
      // lab 엔트리면 서버 자동 로드 1회 시도 → 없으면 피커; 피커로 연 파일은 서버에
      // 자동 저장돼 다음부터 무선택 로드 (경로: /mpm-lab/st4/<pid>)
      if (st4Url && !state._st4AutoTried) {
        state._st4AutoTried = true;
        setLegend(state, '<i>서버에 저장된 STEP4 결과 확인 중…</i>');
        fetch(st4Url).then(r => (r.ok ? r.json() : null)).catch(() => null).then(obj => {
          if (obj && obj.kind === 'step4_viz') { state.st4 = obj; state._st4SrcName = null; }   // 서버 자동로드 = payload 케이스 사용
          applyViewMode(state, mode);
        });
        return;
      }
      setLegend(state,
        `<b>STEP4-v2 동역학 결과 열기</b>
         <div style="margin-top:4px"><button id="st4-open" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:3px 8px;cursor:pointer">📂 step4_viz.json 선택</button></div>
         <div style="margin-top:4px;color:#9ca3af;font-size:10.5px">GPU 런에서 <code>step4_dyn.py … --viz-out step4_viz.json</code>으로 생성한 파일을 선택하세요
         (입자별 코어-셸 SOC 체크포인트 + BV 면별 반응전류).  같은 케이스의 침대여야 입자 id가 맞습니다.${st4Url ? '<br><b>한 번 열면 이 케이스에 저장되어 다음부터 자동으로 열립니다.</b>' : ''}</div>`);
      const btn = document.getElementById('st4-open');
      // file input을 동적 생성 (템플릿에 #st4-file 없는 뷰어=mpm-lab에서도 작동 — 이게 '안 뜨던' 원인)
      let inp = document.getElementById('st4-file');
      if (!inp) {
        inp = document.createElement('input');
        inp.type = 'file'; inp.accept = '.json,application/json'; inp.style.display = 'none';
        document.body.appendChild(inp);
      }
      if (btn) {
        btn.onclick = () => inp.click();
        inp.onchange = (e) => {
          const f = e.target.files && e.target.files[0];
          if (!f) return;
          const rd = new FileReader();
          rd.onload = () => {
            let obj;
            try { obj = JSON.parse(rd.result); } catch (err) { alert('step4_viz JSON 파싱 실패: ' + err); return; }
            if (!obj || obj.kind !== 'step4_viz') { alert('step4_viz 형식이 아니에요 (kind=' + (obj && obj.kind) + ')'); return; }
            state.st4 = obj;
            state._st4SrcName = (f.name || '').replace(/\.json$/i, '');   // 처음 연 파일명 = 다운로드 이름의 정체
            if (st4Url) fetch(st4Url, { method: 'POST',      // 다음부터 자동 로드 (fire-and-forget)
              headers: { 'Content-Type': 'application/json' }, body: rd.result })
              .then(r => { if (r && r.ok) console.log('st4 viz 서버 저장됨 → 다음부터 자동 로드'); }).catch(() => {});
            inp.value = '';
            applyViewMode(state, mode);
          };
          rd.onerror = () => alert('step4_viz 파일 읽기 실패');
          rd.readAsText(f);
        };
      }
      return;
    }
    if (mode === 'st4_soc') renderSt4Soc(state);
    else renderSt4Faces(state);
    if (state.applyClip) state.applyClip();                  // 단면 뷰를 새 레이어에도 적용
    return;
  }
  if (mode === 'je_delta') {
    /* Δ 재분배 — 같은 전극을 wetted(je)/bare(jb) 집전체로 푼 두 해의 입자별 비율 log₂(jb/je).
     * 두 솔브의 유일한 차이 = 바닥 접점 집합(4,680→3,741)이므로 색이 갈리는 곳은 집전체 근처뿐이어야
     * 정상 — R_geom의 국소 시각화(primer-paper Fig4d red-box).  파랑 = bare에서 냉각(접점 상실),
     * 빨강 = 가열(남은 접점으로 전류 집중), 흰색 = 변화 없음.  (je/je_bare 두 모드를 한 화면으로 통합.) */
    const mm = (state.data && state.data.mpm_metrics) || {};
    const s3 = mm.step3 || null;
    let have = false;
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      if (m.userData.particles.some(p => p.je !== undefined && p.jb !== undefined)) have = true;
    });
    if (!have) {
      //  ★ RGL-01 — jb 가 없는 이유가 보조 솔브 미수렴 · 축퇴면 그것을 말한다 (재생성으로 안 생긴다)
      const cgN = collectorGeomNote(s3);
      setLegend(state, cgN && /collector_geom/.test(cgN)
        ? '<i>이 payload엔 jb 가 없어요 — 집전체 기하가 완료되지 않았습니다.</i>' + cgN
        : '<i>이 payload엔 je/jb 쌍이 없어요 — 최신 <b>mpm_webapp_payload.py</b>로 재생성해 업로드하세요.</i>');
      return;
    }
    const allJe = [];
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (m) m.userData.particles.forEach(p => { if (isFinite(p.je)) allJe.push(p.je); });
    });
    allJe.sort((a, b) => a - b);
    const eps = Math.max(1e-30, (allJe[Math.floor(allJe.length / 2)] || 1e-6) * 1e-3);   // 0-값 보호
    const absR = [];
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach(p => {
        if (p.je === undefined || p.jb === undefined) { p._dlt = undefined; return; }
        p._dlt = Math.log2((p.jb + eps) / (p.je + eps));
        absR.push(Math.abs(p._dlt));
      });
    });
    absR.sort((a, b) => a - b);
    const R = Math.min(3, Math.max(0.5, absR[Math.floor(0.99 * (absR.length - 1))] || 1));   // 대칭 범위 (p99)
    let nCool = 0, nHot = 0;
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        if (p._dlt === undefined) { m.setColorAt(i, colDim); return; }
        if (p._dlt <= -0.322) nCool++; else if (p._dlt >= 0.263) nHot++;   // ×0.8 미만 / ×1.2 초과
        m.setColorAt(i, new THREE.Color(coolwarmColor(0.5 + 0.5 * Math.max(-1, Math.min(1, p._dlt / R)))));
      });
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    flushColors();
    if (state.meshes.MESH) {                                 // SE = 얇은 맥락 (바닥 신호를 가리지 않게)
      state.meshes.MESH.visible = true;
      state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.08;
    }
    const cg = s3 && s3.collector_geometric;
    setLegend(state,
      `<b>Δ 재분배 — bare/wetted (log₂ jb/je)</b>
       <div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,#3b4cc0,#dddddd,#b40426)"></div>
       <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>×${Math.pow(2, -R).toFixed(2)} 냉각</span><span>변화 없음</span><span>×${Math.pow(2, R).toFixed(1)} 가열</span></div>
       <div style="margin-top:3px;font-size:11.5px">냉각(&lt;×0.8) <b>${nCool}</b>개 · 가열(&gt;×1.2) <b>${nHot}</b>개</div>`
      + (cg ? `<div style="margin-top:2px;color:#9ca3af;font-size:10.5px">바닥 접점 wetted ${(cg.n_bottom_contacts || {}).wetted} → bare ${(cg.n_bottom_contacts || {}).bare} · R_geom ${rGeomText(s3)} Ω·cm²</div>` : '')
      + `<div style="margin-top:2px;color:#9ca3af;font-size:10.5px">색 갈림은 집전체 근처에만 — 접점 상실의 국소 재분배 (그 외는 흰색이 정상)</div>`
      + jeDefNote(s3)                                        // je · jb 둘 다 같은 per_particle_current (RINT-03)
      + collectorGeomNote(s3));                              // R_geom · jb = 보조 두 솔브 수렴 뒤에만 (RGL-01)
    return;
  }
  if (mode === 'je') {
    /* STEP3 per-AM current density (slide-20 문법): AM coloured by mean |J_z| from the voxel
     * Kirchhoff solve.  'je' = wetted/primer collector (film-reach contacts), 'je_bare' = bare
     * collector (crown contacts only) — 두 모드의 차이가 바닥 근처 전류 재분배(primer-paper
     * Fig-4d red box)를 3D로 보여줌.  Percentile-normalised; HIGH current = RED. */
    const fld = mode === 'je' ? 'je' : 'jb';
    const mm = (state.data && state.data.mpm_metrics) || {};
    const s3 = mm.step3 || null;
    const vals = [];
    ['AM_P', 'AM_S'].forEach(ty => {
      const m = state.meshes[ty]; if (!m) return;
      m.userData.particles.forEach(p => { if (p[fld] !== undefined) vals.push(p[fld]); });
    });
    if (!vals.length) {
      setLegend(state, '<i>이 payload엔 STEP3 전류밀도(<b>' + fld + '</b>)가 없어요 — 최신 '
        + '<b>mpm_webapp_payload.py</b>(--step3 기본 ON)로 payload를 재생성해서 업로드하세요.</i>');
      return;
    }
    if (state.meshes.MESH) {
      // paper Fig-4d solid-block read: SE painted as the ZERO-current phase (jet(0) = deep navy —
      // physically exact: SE carries no electronic current) and OPAQUE.  Interior inspection =
      // the 단면 슬라이더 (that is why the paper shows cross-sections).
      const mm2 = state.meshes.MESH;
      mm2.visible = true;
      if (!mm2.userData._baseColor) mm2.userData._baseColor = mm2.material.color.getHex();
      mm2.material.color.setHex(0x000080);
      mm2.material.transparent = false; mm2.material.opacity = 1.0;
    }
    const sorted = [...vals].sort((x, y) => x - y);
    const pctl = (p) => sorted[Math.max(0, Math.min(sorted.length - 1, Math.floor(p * (sorted.length - 1))))];
    const lo = 0, hi = Math.max(pctl(0.998), 1e-30);       // scale to ~max: the FIELD stays deep blue
    const norm = (v) => Math.max(0, Math.min(1, (v - lo) / (hi - lo)));
    const gam = (t) => Math.pow(t, 1.6);                   // gamma-compress mids toward blue (paper look:
    ['AM_P', 'AM_S'].forEach(ty => {                       //   only true hot paths leave the blue field)
      const m = state.meshes[ty]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        if (p[fld] === undefined) { m.setColorAt(i, colDim); return; }
        m.setColorAt(i, new THREE.Color(jetColor(gam(norm(p[fld])))));
      });
      m.material.opacity = 1.0; m.material.transparent = false;
    });
    flushColors();
    // collector slab (모식 — 두께 과장): thin plate under the bed; dark = primer/wetted, light = bare
    {
      const box = (state.data && state.data.box) || {};
      const w = (box.x_max || 50) - (box.x_min || 0), d = (box.y_max || 50) - (box.y_min || 0);
      const slabG = new THREE.BoxGeometry(w, 0.8, d);
      const slab = new THREE.Mesh(slabG, new THREE.MeshBasicMaterial({
        color: mode === 'je' ? 0x2f2f38 : 0x9aa2ad, transparent: true, opacity: 0.85 }));
      slab.position.set(w / 2, -0.5, d / 2);
      const grp = new THREE.Group(); grp.add(slab);
      state.additivePointGroup = grp;                     // reuse mode-switch cleanup
      if (state.scene) state.scene.add(grp);
    }
    const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
    const cg = s3 && s3.collector_geometric;
    const sel = s3 && s3.collector && s3.collector.selected;
    setLegend(state,
      `<b>전류밀도 (STEP3 · ${mode === 'je' ? 'wetted/primer' : 'bare'} 집전체${sel && mode === 'je' ? ' — ' + sel.name : ''})</b>`
      + (s3 ? `<div style="margin-top:3px">σ_e_eff <b style="font-size:13px">${Number(s3.sigma_e_eff_S_cm).toExponential(2)}</b> S/cm`
          + (cg ? ` · R_geom <b>${rGeomText(s3)}</b> Ω·cm²`
                : ` <span style="color:#9ca3af">(상대비교용 — σ표/vox 동일 세팅끼리)</span>`)
          + `</div>` : '')
      + (cg ? `<details style="margin-top:2px;font-size:11px;color:#cbd5e1"><summary style="cursor:pointer;color:#9ca3af">wetted/bare 상세</summary>
          σ wetted ${Number(cg.wetted_sigma_S_cm).toExponential(2)} (접점 ${(cg.n_bottom_contacts || {}).wetted})
          vs bare ${Number(cg.bare_sigma_S_cm).toExponential(2)} (${(cg.n_bottom_contacts || {}).bare}) S/cm<br>
          R_geom = L(1/σ_bare − 1/σ_wetted) — 바닥 기하 접촉만의 계면저항 (모델 출력; 측정 R_int와의 갭 = 화학/열화 몫)<br>
          보조 솔브 (wetted · bare) 가 <b>둘 다</b> 수렴해야 R_geom · jb 게시 — 아니면 위 σ 는 미수렴 해의 값 (RGL-01)<br>
          집전체 슬래브는 모식(두께 과장) · σ_e_eff는 상대비교용(σ표/vox 동일 세팅끼리)</details>` : '')
      + collectorGeomNote(s3)
      + `<div style="margin:5px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,${stops.join(',')})"></div>
       <div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af"><span>0</span><span>|J_z| (0–p99.8)</span><span>high</span></div>`
      + jeDefNote(s3)
      + (s3 && s3.dissipation_share ?`<div style="margin-top:3px;color:#9ca3af;font-size:11px">손실(발열) 분담 (상/계면): `
          + Object.entries(s3.dissipation_share).map(([k, v]) => `${k} ${(100 * v).toFixed(0)}%`).join(' · ') + `</div>` : ''));
    return;
  }
  if (mode === 'additives' || mode === 'add_vgcf' || mode === 'add_superp' || mode === 'add_ptfe'
      || mode === 'add_sdcp' || mode === 'add_swcnt') {
    /* conductive additives (payload additive_points: [x,y,z,phase]) as a coloured point cloud over a
     * dimmed SE+AM — so the carbon threading the SE/voids + bridging the AM reads clearly.  Colours are
     * BRIGHT (not SEM-black) for contrast on the dark canvas.  Sub-modes filter to one phase. */
    const PH = { 2: 'VGCF', 3: 'SuperP', 4: 'PTFE', 5: 'SDCP', 6: 'SWCNT' };
    const only = mode === 'add_vgcf' ? 2 : mode === 'add_superp' ? 3 : mode === 'add_ptfe' ? 4
               : mode === 'add_sdcp' ? 5 : mode === 'add_swcnt' ? 6 : 0;
    const mm = (state.data && state.data.mpm_metrics) || {};
    const all = (state.data && state.data.additive_points) || [];
    if (!all.length) {
      setLegend(state, state.isMPM
        ? '<i>이 payload엔 도전재가 없어요 (일반 압축 payload). VGCF/PTFE를 보려면 mpm3d를 '
          + '<b>--add-recipe</b>로 돌리고 payload를 <b>--phase phase.npy</b>로 재생성하세요.</i>'
        : '<i>No conductive-additive data in this payload.</i>');
      return;
    }
    const pts = only ? all.filter(p => p[3] === only) : all;
    // SE faint shell + AM dimmed so they don't bury the carbon; the points draw x-ray (below) so
    // they read clearly on top.  AM kept low (0.13) — higher made the view muddy.
    if (state.meshes.MESH) {
      state.meshes.MESH.visible = true;
      state.meshes.MESH.material.transparent = true; state.meshes.MESH.material.opacity = 0.18;
    }
    ['AM_P', 'AM_S'].forEach(ty => {                     // AM = SOLID near-black (the original SEM-like
      const m = state.meshes[ty]; if (!m) return;        // 도전재 look the user asked back for): carbon
      const base = new THREE.Color(0x141414);            // draws x-ray on top, so amber/cyan webs pop
      m.userData.particles.forEach((p, i) => m.setColorAt(i, base));   // on the dark spheres.  Instance
      if (m.instanceColor) m.instanceColor.needsUpdate = true;         // colors reset (no palette bleed).
      m.material.transparent = false; m.material.opacity = 1.0;
    });
    buildCarbonOverlay(state, only, only ? 1.0 : 0.7);   // fibres → lines, SuperP → points (x-ray)
    const nFib = ((state.data && state.data.additive_fibres) || [])
      .filter(f => !only || f.phase === only).length;
    const ac = mm.additive_counts || {};
    const swatch = { VGCF: '#22d3ee', SuperP: '#ec4899', PTFE: '#f59e0b', SDCP: '#ff3b30', SWCNT: '#22c55e' };
    const keys = only ? [PH[only]] : Object.keys(swatch).filter(k => ac[k]);
    const legend = keys.map(k =>
      `<span style="color:${swatch[k]};font-size:13px">●</span> ${k} ${Number(ac[k] || 0).toLocaleString()}개`).join(' &nbsp; ');
    setLegend(state,
      `<b>도전재 (3D)${only ? ' — ' + PH[only] + '만' : ' — 전체'}</b>
       <div style="margin-top:4px">${legend || '–'}</div>
       <div style="margin-top:3px;color:#9ca3af;font-size:11px">SE·AM 반투명, 카본은 x-ray로 위에. `
       + (nFib ? `${nFib.toLocaleString()}개 fibre를 개별 line으로 표시 (VGCF 고항복 → 막대 유지)`
              : `${pts.length.toLocaleString()}점 (fibre 데이터 없음 — point cloud)`) + `</div>`);
    return;
  }

  if (mode === 'se_engagement') {
    /* SE engagement → residual micro-pore map.
     *
     * Physical premise (paper §5 + Sakuda 2013 framework):
     *   Cold-press SE plastic flow fills the AM-AM voids. When
     *   plastic flow is STRONG, SE conforms to the gap geometry
     *   and the gap closes — low residual porosity locally.
     *   When plastic flow is WEAK (SE only Hertz-elastic, AM-AM
     *   force chain bypasses SE), the SE springs back on release
     *   and a micro-pore remains.
     *
     *   → "WEAK SE plastic flow"  ==  "high local pore risk"
     *
     * So this view inverts the previous over-plastic-as-risk draft.
     * Particles with LOW engagement (score → 0) are coloured BRIGHT
     * RED to pop as micro-pore hotspots; particles with HIGH
     * engagement (score → 1) are muted dark teal as harmless
     * background that already filled their voids.
     */
    /* engagement[se_id] is a single float (engagement score 0-1)
     * since commit 42b3ea6 — was a 6-field dict, but the visualisation
     * only reads `.score`, so the backend now sends just that number
     * to keep the JSON payload under 10 MB for 620k-SE particulate
     * cases (was hitting "Unexpected end of JSON input" at 60 MB). */
    const engagement = aux.se_engagement || {};
    const n_se_total_backend = aux.all_se_ids_count || 0;
    const seMeshCount = (state.meshes.SE && state.meshes.SE.userData.particles)
      ? state.meshes.SE.userData.particles.length
      : 0;
    const auxAvailable = Object.keys(engagement).length > 0;

    /* Sequential red→muted green gradient (low engagement = pore risk) */
    const poreRiskColor = (s) => {
      if (s <= 0.5) {
        const t = s / 0.5;
        const r = 1.00;
        const g = 0.20 + (0.65 - 0.20) * t;
        const b = 0.13 + (0.20 - 0.13) * t;
        return new THREE.Color(r, g, b);
      }
      const t = (s - 0.5) / 0.5;
      const r = 1.00 + (0.30 - 1.00) * t;
      const g = 0.65 + (0.55 - 0.65) * t;
      const b = 0.20 + (0.48 - 0.20) * t;
      return new THREE.Color(r, g, b);
    };
    const colorIdle = new THREE.Color(0x1b1f2e);

    [state.meshes.AM_P, state.meshes.AM_S].forEach(m => {
      if (!m) return;
      m.userData.particles.forEach((_, i) =>
        m.setColorAt(i, new THREE.Color(0x222226)));
      m.material.opacity = 0.18;
      m.material.transparent = true;
    });

    let nStrong = 0, nPartial = 0, nWeak = 0, nIdle = 0;
    const seMesh = state.meshes.SE;
    if (seMesh) {
      seMesh.userData.particles.forEach((p, i) => {
        const s = engagement[p.id];
        if (s === undefined || s === null) {
          seMesh.setColorAt(i, colorIdle); nIdle++;
          return;
        }
        seMesh.setColorAt(i, poreRiskColor(s));
        if (s >= 0.7)        nStrong++;
        else if (s >= 0.3)   nPartial++;
        else                 nWeak++;
      });
      seMesh.material.opacity = 0.92;
      seMesh.material.transparent = true;
    }
    flushColors();

    const fmtCount = n =>
      (n >= 10000) ? (Math.round(n / 1000) + 'k')
      : (n >= 1000) ? n.toLocaleString()
      : n.toString();
    /* Use backend SE count when available (authoritative from
     * atoms.csv walk); fall back to InstancedMesh particle count
     * (matches whatever shapes actually rendered on screen).
     * Avoids the "62,000,000 %" bug seen on input_particulate_1
     * when aux was skipped and SE count came back 0. */
    const n_total = (n_se_total_backend || seMeshCount) || 1;
    const pct = (n) => (100 * n / n_total).toFixed(1) + '%';

    const row = (color, sym, count, label, pctStr, tip) => `
      <div title="${tip}  (${count.toLocaleString()} particles)"
           style="display:flex;align-items:baseline;gap:6px;
                  font-size:11.5px;line-height:1.35">
        <span style="color:${color};font-size:13px;line-height:0.9;
                     flex:0 0 10px;text-align:center">${sym}</span>
        <span style="color:#cbd5e1;flex:1 1 auto;min-width:0;
                     white-space:nowrap;overflow:hidden;
                     text-overflow:ellipsis">${label}</span>
        <span style="color:#e5e7eb;font-weight:600;
                     font-family:ui-monospace,Menlo,monospace;
                     flex:0 0 auto;text-align:right;
                     min-width:30px">${fmtCount(count)}</span>
        <span style="color:#9ca3af;font-size:10.5px;
                     font-family:ui-monospace,Menlo,monospace;
                     flex:0 0 auto;text-align:right;
                     min-width:38px">${pctStr}</span>
      </div>`;

    const banner = auxAvailable ? '' : `
      <div style="background:rgba(180,83,9,.18);
                  border:1px solid rgba(245,158,11,.45);
                  color:#fcd34d;font-size:11px;line-height:1.35;
                  padding:5px 7px;border-radius:4px;margin-bottom:5px">
        ⚠ aux 계산 skip된 케이스 (contacts.csv가 너무 큼 또는 cache miss).
        Engagement 분류 데이터 없음 — 모든 SE를 idle로 표시.<br>
        <span style="color:#fde68a;font-size:10.5px">
          → Flask console 로그 / 재실행으로 cache 생성 후 다시 로드.
        </span>
      </div>`;

    setLegend(state,
      `${banner}
       <div style="font-weight:600;color:#cbd5e1;font-size:12px;margin-bottom:2px">
         SE pore-risk map
       </div>
       <div style="color:#9ca3af;font-size:10.5px;line-height:1.35"
            title="engagement_score = (n_plastic + 0.5·n_yield) / n_total. Lower score = SE failed to plastically fill its AM-AM void → micro-pore remains after release.">
         약한 plastic flow → SE가 AM-AM gap 못 채움 → micro-pore<br>
         빨강 = 위험, 녹색 = SE가 gap 잘 채움 (안전)
       </div>
       <div style="display:flex;align-items:center;gap:4px;
                    margin:6px 0 4px;font-size:10.5px;color:#9ca3af">
         <span title="risk high">위험</span>
         <div style="flex:1;height:8px;border-radius:4px;
                     background:linear-gradient(90deg,
                       rgb(255,51,33) 0%,
                       rgb(255,166,51) 50%,
                       rgb(77,140,122) 100%)"></div>
         <span title="risk low">안전</span>
       </div>
       <div style="display:flex;flex-direction:column;gap:2px;margin-top:4px">
         ${row('#ff3321', '●', nWeak, 'Pore risk: HIGH', pct(nWeak),
                'engagement < 0.3 — SE가 거의 elastic만, plastic flow 부족. AM-AM gap에 spring-back으로 micro-pore 생성 candidate.')}
         ${row('#ffa633', '●', nPartial, 'Pore risk: med', pct(nPartial),
                '0.3 ≤ engagement < 0.7 — 부분적 plastic flow. 일부 gap 채우고 일부는 남음.')}
         ${row('#4d8c7a', '●', nStrong, 'Well-engaged', pct(nStrong),
                'engagement ≥ 0.7 — SE가 plastic flow로 AM-AM gap 완전 충진. 안전.')}
         ${row('#1b1f2e', '○', nIdle, 'Idle (no contact)', pct(nIdle),
                'AM-AM void에 완전 isolated SE — 어차피 인접 AM 없어서 channel 형성 불가.')}
       </div>
       <div style="color:#9ca3af;font-size:10px;line-height:1.4;
                    margin-top:5px;padding-top:4px;
                    border-top:1px solid rgba(99,102,241,.18)">
         ★ HIGH/medium 빨강 입자가 많을수록 → cold-press 후 micro-pore 잔류 위험<br>
         ★ Well-engaged 녹색이 dominant → SE가 잘 충진된 dense cathode<br>
         ★ paper §5 p_se sigmoid: HIGH = OFF zone, Well = ON zone
       </div>`);
    return;
  }

  /* ── Phase B1: Worst F/P_c per particle (continuous log heatmap) ───
   * Unlike Brittle Hotspots which bins into 5 Lawn stages, this shows
   * the actual F/P_c value on a continuous log scale.  Two particles
   * both in "multi-crack" stage (F/P_c ∈ [3, 11]) will look different
   * if one is at 3.5 vs 10.5.  Also includes intact particles so you
   * can see who is "on the edge" (F/P_c just below 1).
   */
  if (mode === 'worst_fpc') {
    const fpcMap = aux.particle_max_fpc || {};
    /* Collect values to compute quantiles */
    const vals = [];
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach(p => {
        const v = fpcMap[String(p.id)] ?? fpcMap[p.id];
        if (v !== undefined) vals.push(v);
      });
    });
    if (!vals.length) {
      dimAll();
      setLegend(state, '<i>No F/P_c data — run reanalysis (cache schema 4+).</i>');
      flushColors();
      return;
    }
    /* Log scale: x = log10(F/P_c + 0.1) so F/P_c=0 → -1, F/P_c=1 → 0.04,
     * F/P_c=10 → 1.0, F/P_c=30 → 1.49.  Map to [0,1] using the data
     * range.  Then coolwarm colormap. */
    const xs = vals.map(v => Math.log10(v + 0.1));
    const xLo = Math.min(...xs);
    const xHi = Math.max(...xs);
    const xMid = Math.log10(1 + 0.1);   /* F/P_c = 1 threshold position */
    const norm = (v) => {
      const x = Math.log10(v + 0.1);
      return Math.max(0, Math.min(1, (x - xLo) / (xHi - xLo + 1e-9)));
    };
    /* Diverging colormap: cool→neutral→warm, centered on F/P_c=1 */
    const tThreshold = Math.max(0, Math.min(1, (xMid - xLo) / (xHi - xLo + 1e-9)));
    const heat = (v) => {
      const t = norm(v);
      /* Below threshold: dark blue → cyan → green-yellow */
      /* Above threshold: yellow → orange → deep red */
      if (t < tThreshold) {
        const u = t / Math.max(1e-9, tThreshold);
        /* dark blue (#1e3a8a) → cyan (#06b6d4) → pale yellow (#fef3c7) */
        if (u < 0.5) {
          const w = u / 0.5;
          return new THREE.Color(0x1e3a8a).lerp(new THREE.Color(0x06b6d4), w);
        } else {
          const w = (u - 0.5) / 0.5;
          return new THREE.Color(0x06b6d4).lerp(new THREE.Color(0xfef3c7), w);
        }
      } else {
        const u = (t - tThreshold) / Math.max(1e-9, 1 - tThreshold);
        /* pale yellow → orange (#f97316) → deep red (#7f1d1d) */
        if (u < 0.5) {
          const w = u / 0.5;
          return new THREE.Color(0xfef3c7).lerp(new THREE.Color(0xf97316), w);
        } else {
          const w = (u - 0.5) / 0.5;
          return new THREE.Color(0xf97316).lerp(new THREE.Color(0x7f1d1d), w);
        }
      }
    };
    let nHit = 0, maxSeen = 0, minSeen = Infinity, nOver = 0;
    ['AM_P', 'AM_S'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((p, i) => {
        const v = fpcMap[String(p.id)] ?? fpcMap[p.id];
        if (v === undefined) {
          m.setColorAt(i, colDim);
          return;
        }
        m.setColorAt(i, heat(v));
        nHit++;
        if (v > maxSeen) maxSeen = v;
        if (v < minSeen) minSeen = v;
        if (v >= 1) nOver++;
      });
      m.material.opacity = 0.95; m.material.transparent = true;
    });
    /* SE always dim */
    const seMesh = state.meshes.SE;
    if (seMesh) {
      seMesh.userData.particles.forEach((_, i) => seMesh.setColorAt(i, colDim));
      seMesh.material.opacity = 0.06; seMesh.material.transparent = true;
    }
    flushColors();
    /* Quantiles for legend */
    const sorted = [...vals].sort((a,b) => a-b);
    const q = (p) => sorted[Math.max(0, Math.min(sorted.length-1,
        Math.floor(p * (sorted.length-1))))];
    const overPct = nHit ? (100 * nOver / nHit).toFixed(1) : '0.0';
    setLegend(state,
      `<b>Worst F/P_c per particle (continuous log scale)</b><br>
       <div style="display:flex;align-items:center;gap:4px;margin:4px 0">
         <span style="display:inline-block;width:6em;height:10px;background:linear-gradient(to right,
           #1e3a8a 0%, #06b6d4 ${50*tThreshold}%, #fef3c7 ${100*tThreshold}%,
           #f97316 ${100*(tThreshold + (1-tThreshold)/2)}%, #7f1d1d 100%)"></span>
         <span style="font-size:10px;color:#9ca3af">${minSeen.toFixed(2)} → ${maxSeen.toFixed(2)}</span>
       </div>
       <table style="font-size:10px;color:#cbd5e1;border-collapse:collapse">
         <tr><td style="padding:0 4px 0 0">F/P_c = 1 threshold</td><td>${nOver}/${nHit} (${overPct}%)</td></tr>
         <tr><td style="padding:0 4px 0 0">median</td><td>${q(0.5).toFixed(2)}</td></tr>
         <tr><td style="padding:0 4px 0 0">95th pct</td><td>${q(0.95).toFixed(2)}</td></tr>
         <tr><td style="padding:0 4px 0 0">max</td><td>${maxSeen.toFixed(2)}</td></tr>
       </table>
       <span style="color:#9ca3af;font-size:10px">★ Brittle Hotspots는 stage로 bin해서 보지만 이 mode는 F/P_c 실값을 연속으로 표시 — 같은 multi-crack stage 안에서도 F/P_c=3.5 와 10.5 의 차이가 그라데이션으로 보임. 흰색 부근이 임계 F/P_c=1 (fracture 시작 경계).</span>`);
    return;
  }

  /* ── Phase B3: AM_P Fracture Skeleton (connected components) ─────── */
  if (mode === 'am_p_skeleton') {
    dimAll();
    const skeleton = aux.am_p_skeleton || [];        // list of clusters
    if (!skeleton.length) {
      setLegend(state,
        '<b>AM_P Fracture Skeleton</b><br>' +
        '<i style="color:#9ca3af">F/P_c ≥ 1 인 AM_P-AM_P 접촉 없음 — 이 case는 다행히 fracture-prone backbone이 없음.</i>');
      return;
    }
    /* Build membership: pid → cluster index (largest = 0) */
    const clusterOf = {};
    skeleton.forEach((cluster, ci) => cluster.forEach(pid => { clusterOf[pid] = ci; }));
    /* Distinct color per cluster, largest = bright red, smaller = orange/yellow */
    const palette = [0xef4444, 0xf97316, 0xfbbf24, 0xfde047,
                     0xa3e635, 0x4ade80, 0x2dd4bf, 0x60a5fa];
    const colorOfCluster = (ci) => palette[Math.min(ci, palette.length - 1)];
    /* Color AM_P particles by their cluster */
    let nHit = 0;
    const mAP = state.meshes.AM_P;
    if (mAP) {
      mAP.userData.particles.forEach((p, i) => {
        const ci = clusterOf[p.id];
        if (ci !== undefined) {
          mAP.setColorAt(i, new THREE.Color(colorOfCluster(ci)));
          nHit++;
        }
      });
      mAP.material.opacity = 0.95; mAP.material.transparent = true;
    }
    /* AM_S and SE dim */
    ['AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      m.userData.particles.forEach((_, i) => m.setColorAt(i, colDim));
      m.material.opacity = 0.06; m.material.transparent = true;
    });
    /* Draw lines connecting skeleton particles using stress chain data.
     * Three.js coordinate convention: data (x, y, z) → THREE (x, z, y)
     * (data z = vertical → Three Y).  Also skip periodic-wraparound
     * contacts where the two particles are on opposite sides of the box
     * (straight-line would shoot outside the visible cell). */
    const segs = aux.stress_chain_segments || [];
    if (segs.length && state.scene) {
      const group = new THREE.Group();
      /* Build position lookup using correct Y-up convention */
      const pos = {};
      ['AM_P', 'AM_S'].forEach(t => {
        const m = state.meshes[t]; if (!m) return;
        m.userData.particles.forEach(p => {
          pos[p.id] = new THREE.Vector3(p.x, p.z, p.y);
        });
      });
      /* Periodic-jump cutoff: half the box X / Y span (data coords) */
      const box = state.data && state.data.box;
      const halfX = box ? (box.x_max - box.x_min) / 2 : Infinity;
      const halfY = box ? (box.y_max - box.y_min) / 2 : Infinity;
      let nDrawn = 0, nSkippedPeriodic = 0;
      segs.forEach(s => {
        if (s.pair_type !== 'AM_P-AM_P' || s.mult < 1) return;
        const a = pos[s.id1], b = pos[s.id2];
        if (!a || !b) return;
        /* In THREE coords: x → data x, z → data y */
        if (Math.abs(a.x - b.x) > halfX || Math.abs(a.z - b.z) > halfY) {
          nSkippedPeriodic++;
          return;
        }
        /* Tube thick enough to be visible at the contact point even when
         * embedded in touching particles.  Floor 1.0 μm, scales with
         * log(F/P_c) up to ~3 μm at pulverization severity. */
        const r = Math.max(1.0, Math.log10(s.mult + 1) * 2.0);
        const ci = clusterOf[s.id1] ?? clusterOf[s.id2] ?? 0;
        const tube = new THREE.TubeGeometry(
          new THREE.LineCurve3(a, b), 1, r, 12, false);
        const mat = new THREE.MeshBasicMaterial({
          color: colorOfCluster(ci),
          transparent: true, opacity: 0.92,
          depthWrite: false,   /* draw over particle bodies — preserves
                                  cluster topology visibility */
        });
        group.add(new THREE.Mesh(tube, mat));
        nDrawn++;
      });
      state.scene.add(group);
      state.stressChainGroup = group;
    }
    flushColors();
    const nClusters = skeleton.length;
    const biggest = skeleton[0].length;
    setLegend(state,
      `<b>AM_P Fracture Skeleton (load-bearing backbone)</b><br>
       ${nClusters} 개 cluster, 가장 큰 cluster = ${biggest} 입자<br>
       총 skeleton 입자 = ${nHit}<br>
       <span style="color:#ef4444">●</span> Cluster #1 (largest)
       <span style="color:#f97316">●</span> #2
       <span style="color:#fbbf24">●</span> #3 ...<br>
       <span style="color:#9ca3af;font-size:10px">★ F/P_c ≥ 1 인 AM_P-AM_P 접촉으로 연결된 connected component. 이 backbone에서 fragmentation이 시작되어 cascade 가능.</span>`);
    return;
  }

  /* ── Phase B2: Stress Chain (all AM-AM contacts as line segments) ── */
  if (mode === 'stress_chain') {
    /* Keep default particle colors, just overlay lines */
    ['AM_P', 'AM_S', 'SE'].forEach(t => {
      const m = state.meshes[t]; if (!m) return;
      const base = (t === 'SE') ? colSeBase
                                : new THREE.Color(t === 'AM_P' ? COL.AM_P : COL.AM_S);
      m.userData.particles.forEach((_, i) => m.setColorAt(i, base));
      m.material.opacity = (t === 'SE') ? 0.10 : 0.45;
      m.material.transparent = true;
    });
    const segs = aux.stress_chain_segments || [];
    if (!segs.length) {
      setLegend(state, '<i>No stress chain data</i>');
      flushColors();
      return;
    }
    /* Default filters — fresh entry into this mode resets to "all on" */
    state.stressChainFilter = {
      'AM_P-AM_P': true, 'AM_P-AM_S': true,
      'AM_S-AM_S': true, 'intact':    true,
    };
    state.stressChainStageFilter = {
      'microcrack': true, 'multicrack': true,
      'fragmentation': true, 'pulverization': true,
    };
    renderStressChain(state, segs);
    flushColors();
    return;
  }

  /* ── Phase A5+A6: SE Network Diagnostics ─────────────────────────── */
  if (mode === 'se_diagnostics') {
    const nPerc = aux.se_n_percolating || 0;
    if (!nPerc) {
      ['AM_P', 'AM_S'].forEach(t => {
        const m = state.meshes[t]; if (!m) return;
        m.userData.particles.forEach((_, i) => m.setColorAt(i, colDim));
        m.material.opacity = 0.05; m.material.transparent = true;
      });
      const seMesh = state.meshes.SE;
      if (seMesh) {
        seMesh.userData.particles.forEach((_, i) => seMesh.setColorAt(i, colDim));
        seMesh.material.opacity = 0.35; seMesh.material.transparent = true;
      }
      flushColors();
      setLegend(state, '<i>No SE percolation data (run reanalysis).</i>');
      return;
    }
    /* Default filter — fresh entry into this mode resets to "all on" */
    state.seDiagFilter = {
      'percolating': true, 'articulation': true,
      'dead_top': true, 'dead_bot': true, 'bottleneck': true,
    };
    renderSeDiagnostics(state);
    return;
  }
}
/* ── Stress Chain renderer (Phase B2) ─────────────────────────────────
 * Rebuilds the tube group based on state.stressChainFilter.  Called
 * once on view-mode entry and again on every filter-button click so
 * the user can toggle pair-types / intact on/off independently.
 */
function renderStressChain(state, segs) {
  /* Dispose any existing chain group */
  if (state.stressChainGroup && state.scene) {
    state.scene.remove(state.stressChainGroup);
    state.stressChainGroup.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.stressChainGroup = null;
  }
  const filter = state.stressChainFilter || {
    'AM_P-AM_P': true, 'AM_P-AM_S': true,
    'AM_S-AM_S': true, 'intact':    true,
  };
  /* Stage filter (cross-cuts with pair-type filter via AND) */
  const stageFilter = state.stressChainStageFilter || {
    'microcrack': true, 'multicrack': true,
    'fragmentation': true, 'pulverization': true,
  };
  /* Stage classification — must match Lawn 1998 thresholds in
   * fracture_model.py: 1, 3, 11, 32.  Intact handled by pair-type
   * filter ('intact' key), so this only filters brittle (mult >= 1). */
  const stageOf = (mult) => {
    if (mult >= 32) return 'pulverization';
    if (mult >= 11) return 'fragmentation';
    if (mult >= 3)  return 'multicrack';
    return 'microcrack';   /* mult in [1, 3) */
  };
  /* Position lookup */
  const pos = {};
  ['AM_P', 'AM_S'].forEach(t => {
    const m = state.meshes[t]; if (!m) return;
    m.userData.particles.forEach(p => {
      pos[p.id] = new THREE.Vector3(p.x, p.z, p.y);
    });
  });
  const box = state.data && state.data.box;
  const halfX = box ? (box.x_max - box.x_min) / 2 : Infinity;
  const halfY = box ? (box.y_max - box.y_min) / 2 : Infinity;
  const pairCol = {
    'AM_P-AM_P': 0xef4444,
    'AM_P-AM_S': 0xf97316,
    'AM_S-AM_S': 0x60a5fa,
  };
  const group = new THREE.Group();
  let nDrawn = 0, nIntact = 0, nSevere = 0, nSkippedPeriodic = 0;
  /* Total counts per filter category (so legend numbers reflect data,
   * not just what's currently drawn) */
  const totalCounts = {
    'AM_P-AM_P': 0, 'AM_P-AM_S': 0, 'AM_S-AM_S': 0, 'intact': 0,
  };
  const stageCounts = {
    'microcrack': 0, 'multicrack': 0,
    'fragmentation': 0, 'pulverization': 0,
  };
  segs.forEach(s => {
    const a = pos[s.id1], b = pos[s.id2];
    if (!a || !b) return;
    if (Math.abs(a.x - b.x) > halfX || Math.abs(a.z - b.z) > halfY) {
      nSkippedPeriodic++;
      return;
    }
    const isIntact = s.mult < 1;
    /* tally totals before filter */
    if (isIntact) totalCounts['intact']++;
    else {
      totalCounts[s.pair_type] = (totalCounts[s.pair_type] || 0) + 1;
      stageCounts[stageOf(s.mult)]++;
    }
    /* apply filters — pair-type AND stage must both allow */
    if (isIntact && !filter['intact']) return;
    if (!isIntact) {
      if (!filter[s.pair_type]) return;
      if (!stageFilter[stageOf(s.mult)]) return;
    }

    if (isIntact) nIntact++; else nSevere++;
    const r = Math.max(0.12, Math.log10(s.mult + 1.1) * 0.5);
    const tube = new THREE.TubeGeometry(
      new THREE.LineCurve3(a, b), 1, r, 6, false);
    const col = isIntact ? 0x4b5563 : pairCol[s.pair_type] || 0x9ca3af;
    const mat = new THREE.MeshBasicMaterial({
      color: col,
      transparent: true,
      opacity: isIntact ? 0.18 : 0.85,
    });
    group.add(new THREE.Mesh(tube, mat));
    nDrawn++;
  });
  if (state.scene) {
    state.scene.add(group);
    state.stressChainGroup = group;
  }

  /* Pair-type filter button helper */
  const btn = (key, color, label, count) => {
    const on = filter[key];
    const bg = on ? color : '#1f2937';
    const fg = on ? '#fff' : '#6b7280';
    const border = on ? color : '#374151';
    return `<button data-sc-filter="${key}"
       style="background:${bg};color:${fg};border:1px solid ${border};
              border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
              margin:1px 1px 0 0;white-space:nowrap">${label} ${count}</button>`;
  };
  /* Stage filter button helper */
  const stageBtn = (key, label, count) => {
    const on = stageFilter[key];
    const bg = on ? '#7c3aed' : '#1f2937';
    const fg = on ? '#fff' : '#6b7280';
    const border = on ? '#7c3aed' : '#374151';
    return `<button data-sc-stage="${key}"
       style="background:${bg};color:${fg};border:1px solid ${border};
              border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
              margin:1px 1px 0 0;white-space:nowrap">${label} ${count}</button>`;
  };
  setLegend(state,
    `<b style="font-size:11px">Stress Chain</b>
     <span style="color:#9ca3af;font-size:10px">(${nDrawn.toLocaleString()} drawn${
       nSkippedPeriodic ? `, ${nSkippedPeriodic} wrap` : ''
     })</span>
     <div style="display:flex;flex-wrap:wrap;align-items:center;gap:0;margin-top:3px">
       <button data-sc-filter="ALL"
         style="background:#0ea5e9;color:#fff;border:1px solid #0284c7;
                border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
                margin:1px 1px 0 0;font-weight:bold;white-space:nowrap">ALL</button>
       ${btn('AM_P-AM_P', '#ef4444', 'P-P', totalCounts['AM_P-AM_P'])}
       ${btn('AM_P-AM_S', '#f97316', 'P-S', totalCounts['AM_P-AM_S'])}
       ${btn('AM_S-AM_S', '#60a5fa', 'S-S', totalCounts['AM_S-AM_S'])}
       ${btn('intact',    '#4b5563', 'int', totalCounts['intact'])}
     </div>
     <div style="display:flex;flex-wrap:wrap;align-items:center;gap:0;margin-top:2px">
       <button data-sc-stage="ALL"
         style="background:#7c3aed;color:#fff;border:1px solid #6d28d9;
                border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
                margin:1px 1px 0 0;font-weight:bold;white-space:nowrap">ALL</button>
       ${stageBtn('microcrack',    'μ',    stageCounts['microcrack'])}
       ${stageBtn('multicrack',    'M',    stageCounts['multicrack'])}
       ${stageBtn('fragmentation', 'F',    stageCounts['fragmentation'])}
       ${stageBtn('pulverization', 'P',    stageCounts['pulverization'])}
     </div>
     <div style="color:#6b7280;font-size:8px;margin-top:3px;line-height:1.3">
       두께∝log(F/P_c). Pair AND stage. F/P_c: μ 1–3, M 3–11, F 11–32, P ≥32
     </div>`);

  /* Wire up filter buttons */
  const legendEl = document.getElementById('view-mode-legend');
  if (legendEl) {
    /* Pair-type buttons */
    legendEl.querySelectorAll('[data-sc-filter]').forEach(b => {
      b.addEventListener('click', () => {
        const key = b.dataset.scFilter;
        if (key === 'ALL') {
          state.stressChainFilter = {
            'AM_P-AM_P': true, 'AM_P-AM_S': true,
            'AM_S-AM_S': true, 'intact':    true,
          };
        } else {
          state.stressChainFilter[key] = !state.stressChainFilter[key];
        }
        renderStressChain(state, segs);
      });
    });
    /* Stage buttons */
    legendEl.querySelectorAll('[data-sc-stage]').forEach(b => {
      b.addEventListener('click', () => {
        const key = b.dataset.scStage;
        if (key === 'ALL') {
          state.stressChainStageFilter = {
            'microcrack': true, 'multicrack': true,
            'fragmentation': true, 'pulverization': true,
          };
        } else {
          state.stressChainStageFilter[key] = !state.stressChainStageFilter[key];
        }
        renderStressChain(state, segs);
      });
    });
  }
}

/* ── SE Network Diagnostics renderer (Phase A5+A6) ─────────────────────
 * Re-applies coloring + bottleneck tubes based on state.seDiagFilter.
 * Called once on view-mode entry and again on every filter click so
 * the user can toggle each category independently.
 */
function renderSeDiagnostics(state) {
  /* Dispose any existing bottleneck tube group */
  if (state.stressChainGroup && state.scene) {
    state.scene.remove(state.stressChainGroup);
    state.stressChainGroup.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) obj.material.dispose();
    });
    state.stressChainGroup = null;
  }
  const aux = (state.data && state.data.aux) || {};
  /* Scene bg is #f5f5f5 (light gray) — use a tone very close to it so
   * filtered-off particles fade into the background instead of showing
   * up as dark dots. */
  const colDim = new THREE.Color(0xdcdce0);
  const filter = state.seDiagFilter || {
    'percolating': true, 'articulation': true,
    'dead_top': true, 'dead_bot': true, 'bottleneck': true,
  };
  const perc = new Set(aux.se_percolating || []);
  const artPts = new Set(aux.se_articulation_points || []);
  const deadEnds = aux.se_dead_end_clusters || [];
  const bnEdges = aux.se_bottleneck_edges || [];
  const nPerc = aux.se_n_percolating || 0;

  /* Background: AM faint */
  ['AM_P', 'AM_S'].forEach(t => {
    const m = state.meshes[t]; if (!m) return;
    m.userData.particles.forEach((_, i) => m.setColorAt(i, colDim));
    m.material.opacity = 0.05; m.material.transparent = true;
  });
  /* SE: gray fallback for any particle not in an active filter group */
  const seMesh = state.meshes.SE;
  const colPerc = new THREE.Color(0x14b8a6);   // teal
  const colArt  = new THREE.Color(0xfacc15);   // yellow
  const colDeadTop = new THREE.Color(0xec4899); // magenta
  const colDeadBot = new THREE.Color(0xf97316); // orange
  /* dead-end membership */
  const deadEndType = {};
  deadEnds.forEach(d => {
    d.ids.forEach(pid => { deadEndType[pid] = d.type; });
  });
  if (seMesh) {
    /* Per-instance scale: highlighted → full size, dim → 35% size so
     * they recede visually.  Three.js InstancedMesh has no per-instance
     * opacity, so we use matrix scale to fake transparency.  The
     * tear-down block (top of applyViewMode) restores original size
     * when switching modes. */
    const dummy = new THREE.Object3D();
    seMesh.userData.particles.forEach((p, i) => {
      let col = colDim;
      let highlighted = false;
      if (artPts.has(p.id) && filter['articulation']) {
        col = colArt; highlighted = true;
      } else if (perc.has(p.id) && filter['percolating']) {
        col = colPerc; highlighted = true;
      } else if (deadEndType[p.id] === 'top_only' && filter['dead_top']) {
        col = colDeadTop; highlighted = true;
      } else if (deadEndType[p.id] === 'bottom_only' && filter['dead_bot']) {
        col = colDeadBot; highlighted = true;
      }
      seMesh.setColorAt(i, col);
      /* shrink un-highlighted SE so highlighted ones pop;
       * dim ones go to 25% size and blend into the light background */
      const scale = highlighted ? p.r : p.r * 0.25;
      dummy.position.set(p.x, p.z, p.y);
      dummy.scale.setScalar(scale);
      dummy.updateMatrix();
      seMesh.setMatrixAt(i, dummy.matrix);
    });
    seMesh.instanceMatrix.needsUpdate = true;
    seMesh.material.opacity = 0.85; seMesh.material.transparent = true;
    state.seInstanceScaleModified = true;
  }

  /* Bottleneck tubes (only if filter on) */
  if (state.scene && bnEdges.length && filter['bottleneck']) {
    const group = new THREE.Group();
    const pos = {};
    if (seMesh) {
      seMesh.userData.particles.forEach(p => {
        pos[p.id] = new THREE.Vector3(p.x, p.z, p.y);
      });
    }
    const box = state.data && state.data.box;
    const halfX = box ? (box.x_max - box.x_min) / 2 : Infinity;
    const halfY = box ? (box.y_max - box.y_min) / 2 : Infinity;
    const sortedBn = [...bnEdges].sort((a, b) => a.area_um2 - b.area_um2);
    const minArea = sortedBn[0]?.area_um2 || 0;
    const maxArea = sortedBn[sortedBn.length - 1]?.area_um2 || 1;
    sortedBn.forEach(e => {
      const a = pos[e.id1], b = pos[e.id2];
      if (!a || !b) return;
      if (Math.abs(a.x - b.x) > halfX || Math.abs(a.z - b.z) > halfY) return;
      const t = (e.area_um2 - minArea) / Math.max(1e-9, maxArea - minArea);
      const hue = 0 + t * 30;
      const col = new THREE.Color(`hsl(${hue}, 90%, 50%)`);
      const tube = new THREE.TubeGeometry(
        new THREE.LineCurve3(a, b), 1, 1.0, 8, false);
      const mat = new THREE.MeshBasicMaterial({
        color: col, transparent: true, opacity: 0.95,
        depthWrite: false,
      });
      group.add(new THREE.Mesh(tube, mat));
    });
    state.scene.add(group);
    state.stressChainGroup = group;
  }
  /* flushColors */
  ['AM_P', 'AM_S', 'SE'].forEach(t => {
    const m = state.meshes[t];
    if (m && m.instanceColor) m.instanceColor.needsUpdate = true;
  });

  /* Filter button helper */
  const deadTop = deadEnds.filter(d => d.type === 'top_only').length;
  const deadBot = deadEnds.filter(d => d.type === 'bottom_only').length;
  const narrowest = bnEdges[0]?.area_um2;
  const narrowestNorm = bnEdges[0]?.area_norm;
  const medianNorm = aux.se_bn_median_norm;
  const thresholdNorm = aux.se_bn_threshold_norm;
  const btn = (key, color, label, count) => {
    const on = filter[key];
    const bg = on ? color : '#1f2937';
    const fg = on ? '#fff' : '#6b7280';
    const border = on ? color : '#374151';
    return `<button data-sed-filter="${key}"
       style="background:${bg};color:${fg};border:1px solid ${border};
              border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
              margin:1px 1px 0 0;white-space:nowrap">${label} ${count}</button>`;
  };
  setLegend(state,
    `<b style="font-size:11px">SE Network Diagnostics</b>
     <div style="display:flex;flex-wrap:wrap;gap:0;margin-top:3px">
       <button data-sed-filter="ALL"
         style="background:#0ea5e9;color:#fff;border:1px solid #0284c7;
                border-radius:3px;padding:1px 4px;font-size:10px;cursor:pointer;
                margin:1px 1px 0 0;font-weight:bold;white-space:nowrap">ALL</button>
       ${btn('percolating',  '#14b8a6', 'perc',     nPerc)}
       ${btn('articulation', '#facc15', 'cut',      artPts.size)}
       ${btn('dead_top',     '#ec4899', 'd-top',    deadTop)}
       ${btn('dead_bot',     '#f97316', 'd-bot',    deadBot)}
       ${btn('bottleneck',   '#dc2626', 'bn',       bnEdges.length)}
     </div>
     <div style="color:#6b7280;font-size:8px;margin-top:3px;line-height:1.3">
       narrowest: ${typeof narrowest === 'number' ? narrowest.toFixed(3) + ' μm²' : '—'}
       (A/r² = ${typeof narrowestNorm === 'number' ? narrowestNorm.toFixed(4) : '—'})<br>
       bn threshold = A/r² &lt; ${typeof thresholdNorm === 'number' ? thresholdNorm.toFixed(4) : '—'}
       (median × 10%, median = ${typeof medianNorm === 'number' ? medianNorm.toFixed(3) : '—'})<br>
       cut node 제거 시 percolation 분리. bn 빨강 진할수록 좁음. d-top/bot = 한쪽만 닿은 SE 클러스터.
     </div>
     <div style="margin-top:8px;padding-top:6px;border-top:1px solid #2a2d3e">
       <button data-sed-open-hub
         style="background:linear-gradient(135deg,#6366f1 0%,#2563eb 55%,#1d4ed8 100%);
                color:#fff;border:1px solid rgba(255,255,255,.12);
                border-radius:6px;padding:7px 10px;font-size:11.5px;font-weight:600;
                letter-spacing:.2px;cursor:pointer;width:100%;
                box-shadow:0 1px 0 rgba(255,255,255,.18) inset,
                            0 1px 4px rgba(37,99,235,.45);
                display:flex;align-items:center;justify-content:center;gap:6px;
                transition:transform .12s ease,box-shadow .12s ease,filter .12s ease"
         onmouseover="this.style.filter='brightness(1.08)';this.style.transform='translateY(-1px)';this.style.boxShadow='0 1px 0 rgba(255,255,255,.22) inset,0 4px 10px rgba(37,99,235,.55)'"
         onmouseout="this.style.filter='';this.style.transform='';this.style.boxShadow='0 1px 0 rgba(255,255,255,.18) inset,0 1px 4px rgba(37,99,235,.45)'"
         title="CSV/PNG 다운로드 통합 모달 열기">
         <span style="font-size:13px;line-height:1">📥</span>
         <span>데이터 허브</span>
         <span style="font-weight:500;opacity:.85;font-size:10.5px;
                       background:rgba(255,255,255,.18);
                       padding:1px 6px;border-radius:10px;line-height:1.4">5종</span>
       </button>
     </div>`);

  /* Wire up buttons */
  const legendEl = document.getElementById('view-mode-legend');
  if (legendEl) {
    legendEl.querySelectorAll('[data-sed-filter]').forEach(b => {
      b.addEventListener('click', () => {
        const key = b.dataset.sedFilter;
        if (key === 'ALL') {
          state.seDiagFilter = {
            'percolating': true, 'articulation': true,
            'dead_top': true, 'dead_bot': true, 'bottleneck': true,
          };
        } else {
          state.seDiagFilter[key] = !state.seDiagFilter[key];
        }
        renderSeDiagnostics(state);
      });
    });
    /* Export buttons (CSV / PNG) — kept as fallback for any inline
     * markup that still uses data-sed-export; the legend now ships
     * a single "데이터 허브 열기" button which opens the unified
     * Z-profile Data Hub modal on the SE tab. */
    legendEl.querySelectorAll('[data-sed-export]').forEach(b => {
      b.addEventListener('click', () => exportSeDiagnostics(state, b));
    });
    const hubBtn = legendEl.querySelector('[data-sed-open-hub]');
    if (hubBtn) {
      hubBtn.addEventListener('click',
        () => showZProfileDataHub(state, 'se'));
    }
  }
}

/* ── SE Diagnostics: CSV + PNG exports ───────────────────────────────── */
function exportSeDiagnostics(state, btn) {
  const kind = btn.dataset.sedExport;
  const aux  = (state.data && state.data.aux) || {};
  const caseId = (state.data && state.data.case_id) || 'case';
  const perc     = new Set(aux.se_percolating || []);
  const artPts   = new Set(aux.se_articulation_points || []);
  const deadEnds = aux.se_dead_end_clusters || [];
  const bnEdges  = aux.se_bottleneck_edges || [];
  const seMesh   = state.meshes && state.meshes.SE;
  const deadEndType = {};
  deadEnds.forEach(d => d.ids.forEach(pid => { deadEndType[pid] = d.type; }));

  /* helper: CSV escape */
  const esc = v => {
    const s = String(v ?? '');
    return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  const dl  = (rows, name) => {
    const txt = rows.map(r => r.map(esc).join(',')).join('\n') + '\n';
    saveBlobWithDialog(new Blob(['﻿' + txt], { type: 'text/csv' }),
                        name, btn, btn.textContent);
  };

  if (kind === 'csv_particles') {
    const rows = [['id', 'x', 'y', 'z', 'radius', 'role']];
    if (seMesh) {
      seMesh.userData.particles.forEach(p => {
        let role = 'isolated';
        if (artPts.has(p.id))                       role = 'articulation';
        else if (perc.has(p.id))                    role = 'percolating';
        else if (deadEndType[p.id] === 'top_only')  role = 'dead_top';
        else if (deadEndType[p.id] === 'bottom_only') role = 'dead_bot';
        rows.push([p.id, p.x, p.y, p.z, p.r || '', role]);
      });
    }
    dl(rows, `${caseId}_se_particles.csv`);
    return;
  }

  if (kind === 'csv_bn') {
    const rows = [['id1', 'id2', 'area_um2', 'area_norm', 'r_min_um']];
    bnEdges.forEach(e => {
      rows.push([e.id1, e.id2, e.area_um2 ?? '',
                  e.area_norm ?? '', e.r_min_um ?? '']);
    });
    /* Metadata row at top */
    const meta = [
      ['# median_norm', aux.se_bn_median_norm ?? ''],
      ['# threshold_norm', aux.se_bn_threshold_norm ?? ''],
      ['# n_bn_below_threshold', aux.se_n_bn_below_threshold ?? ''],
      [''],
    ];
    dl(meta.concat(rows), `${caseId}_se_bottleneck.csv`);
    return;
  }

  if (kind === 'csv_clusters') {
    const rows = [['cluster_idx', 'type', 'size', 'ids']];
    deadEnds.forEach((d, i) => {
      rows.push([i, d.type, d.size, (d.ids || []).join(';')]);
    });
    dl(rows, `${caseId}_se_deadend_clusters.csv`);
    return;
  }

  if (kind === 'png_zprofile') {
    /* Client-side canvas z-profile chart */
    const png = renderSeZProfilePNG(state);
    if (!png) {
      btn.textContent = '⚠ no data';
      setTimeout(() => { btn.textContent = '📥 PNG z-profile'; }, 1500);
      return;
    }
    // Convert dataURL to Blob and save
    const byteStr = atob(png.split(',')[1]);
    const ab = new ArrayBuffer(byteStr.length); const ia = new Uint8Array(ab);
    for (let i = 0; i < byteStr.length; i++) ia[i] = byteStr.charCodeAt(i);
    saveBlobWithDialog(new Blob([ab], { type: 'image/png' }),
                        `${caseId}_se_zprofile.png`, btn, btn.textContent);
    return;
  }

  if (kind === 'png_stats') {
    /* Fetch corpus stats (one-shot, cached on state) before rendering so
     * the card can show percentile context across all 27 percolating cases. */
    const finalize = (corpus) => {
      const png = renderSeStatsCardPNG(state, corpus);
      if (!png) return;
      const byteStr = atob(png.split(',')[1]);
      const ab = new ArrayBuffer(byteStr.length); const ia = new Uint8Array(ab);
      for (let i = 0; i < byteStr.length; i++) ia[i] = byteStr.charCodeAt(i);
      saveBlobWithDialog(new Blob([ab], { type: 'image/png' }),
                          `${caseId}_se_stats.png`, btn, btn.textContent);
    };
    if (state.seCorpus) {
      finalize(state.seCorpus);
    } else {
      fetch('/api/se_corpus.json').then(r => r.json()).then(j => {
        state.seCorpus = j.rows || [];
        finalize(state.seCorpus);
      }).catch(() => finalize(null));
    }
    return;
  }
}

/* ── Canvas-based z-profile chart (no backend, instant) ──────────────── */
function renderSeZProfilePNG(state) {
  const aux = (state.data && state.data.aux) || {};
  const box = (state.data && state.data.box) || {};
  const perc     = new Set(aux.se_percolating || []);
  const artPts   = new Set(aux.se_articulation_points || []);
  const bnEdges  = aux.se_bottleneck_edges || [];
  const deadEnds = aux.se_dead_end_clusters || [];
  const seMesh   = state.meshes && state.meshes.SE;
  if (!seMesh || !aux.se_n_percolating) return null;
  const deadTopIds = new Set();
  const deadBotIds = new Set();
  deadEnds.forEach(d => (d.ids || []).forEach(pid => {
    if (d.type === 'top_only')    deadTopIds.add(pid);
    if (d.type === 'bottom_only') deadBotIds.add(pid);
  }));

  /* Collect per-category z values (data-space z = particle.z) */
  const z_perc = [], z_cut = [], z_dtop = [], z_dbot = [];
  seMesh.userData.particles.forEach(p => {
    if (artPts.has(p.id))                       z_cut.push(p.z);
    else if (perc.has(p.id))                    z_perc.push(p.z);
    else if (deadTopIds.has(p.id))              z_dtop.push(p.z);
    else if (deadBotIds.has(p.id))              z_dbot.push(p.z);
  });
  /* bn edges: use midpoint z */
  const idIndex = {};
  seMesh.userData.particles.forEach(p => { idIndex[p.id] = p; });
  const z_bn = [];
  bnEdges.forEach(e => {
    const a = idIndex[e.id1], b = idIndex[e.id2];
    if (a && b) z_bn.push(0.5 * (a.z + b.z));
  });
  if (z_perc.length === 0 && z_cut.length === 0) return null;

  const z_min = box.z_min || 0;
  const z_max = box.z_max || Math.max(...z_perc, ...z_cut, 1);
  const n_bins = 25;
  const step = (z_max - z_min) / n_bins;
  const histogram = arr => {
    const h = new Array(n_bins).fill(0);
    arr.forEach(z => {
      const i = Math.max(0, Math.min(n_bins - 1, Math.floor((z - z_min) / step)));
      h[i]++;
    });
    return h;
  };
  const h_perc = histogram(z_perc);
  const h_cut  = histogram(z_cut);
  const h_bn   = histogram(z_bn);
  const h_dtop = histogram(z_dtop);
  const h_dbot = histogram(z_dbot);

  /* Canvas drawing */
  const W = 1100, H = 700;
  const cvs = document.createElement('canvas');
  cvs.width = W; cvs.height = H;
  const ctx = cvs.getContext('2d');
  ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#111';
  ctx.font = 'bold 16px serif';
  const caseId = (state.data && state.data.case_id) || 'case';
  ctx.fillText(`${caseId}  —  SE Network z-profile`, 16, 28);
  ctx.font = '11px serif';
  ctx.fillStyle = '#666';
  ctx.fillText(`box z = [${z_min.toFixed(1)}, ${z_max.toFixed(1)}] μm, `
                 + `${n_bins} bins, ${z_perc.length + z_cut.length + z_dtop.length + z_dbot.length} SE particles + ${z_bn.length} bn edges`,
                 16, 46);

  /* 3 horizontal-bar panels, side by side */
  const panelW = (W - 100) / 3, panelH = H - 100, panelY = 70;
  const panelX = i => 40 + i * panelW;
  const drawPanel = (col, title, layers) => {
    const x0 = panelX(col), y0 = panelY;
    /* axes */
    ctx.strokeStyle = '#999'; ctx.lineWidth = 1;
    ctx.strokeRect(x0, y0, panelW - 20, panelH);
    /* title */
    ctx.fillStyle = '#111'; ctx.font = 'bold 13px serif';
    ctx.fillText(title, x0, y0 - 10);
    /* z-axis labels */
    ctx.fillStyle = '#555'; ctx.font = '10px serif';
    ctx.fillText(z_min.toFixed(1), x0 - 26, y0 + panelH);
    ctx.fillText(z_max.toFixed(1), x0 - 26, y0 + 4);
    ctx.fillText('z (μm)', x0 - 30, y0 + panelH / 2);
    /* find max for x scaling */
    let maxV = 0;
    layers.forEach(L => L.data.forEach(v => { if (v > maxV) maxV = v; }));
    if (maxV === 0) maxV = 1;
    ctx.fillText(`max=${maxV}`, x0 + panelW - 60, y0 + panelH + 14);
    /* draw layered horizontal bars (stacked by layer order) */
    const binH = panelH / n_bins;
    layers.forEach(L => {
      ctx.fillStyle = L.color;
      ctx.globalAlpha = L.alpha;
      for (let i = 0; i < n_bins; i++) {
        const v = L.data[i];
        if (v <= 0) continue;
        const bx = x0 + 1;
        const by = y0 + panelH - (i + 1) * binH;
        const bw = ((panelW - 22) * v / maxV);
        ctx.fillRect(bx, by + 1, bw, binH - 2);
      }
    });
    ctx.globalAlpha = 1;
    /* legend */
    ctx.font = '10px serif';
    let ly = y0 + panelH + 30;
    layers.forEach(L => {
      ctx.fillStyle = L.color;
      ctx.fillRect(x0, ly - 8, 12, 10);
      ctx.fillStyle = '#222';
      ctx.fillText(`${L.name}  (n=${L.data.reduce((a,b)=>a+b,0)})`, x0 + 16, ly);
      ly += 14;
    });
  };

  drawPanel(0, '(a) Cut nodes', [
    { name: 'percolating', data: h_perc, color: '#14b8a6', alpha: 0.30 },
    { name: 'cut',         data: h_cut,  color: '#facc15', alpha: 0.92 },
  ]);
  drawPanel(1, '(b) Bottleneck + dead-end', [
    { name: 'bn edges',  data: h_bn,   color: '#dc2626', alpha: 0.85 },
    { name: 'dead-top',  data: h_dtop, color: '#ec4899', alpha: 0.70 },
    { name: 'dead-bot',  data: h_dbot, color: '#f97316', alpha: 0.70 },
  ]);
  /* Panel c: cut fraction per bin */
  const h_cf = h_cut.map((v, i) => (h_perc[i] + v) > 0
                                     ? v / (h_perc[i] + v) : 0);
  drawPanel(2, '(c) Local cut fraction', [
    { name: 'n_cut / (n_perc+n_cut)', data: h_cf.map(v => Math.round(v * 1000)),
      color: '#7c3aed', alpha: 0.85 },
  ]);
  /* footnote */
  ctx.fillStyle = '#555'; ctx.font = '10px serif';
  ctx.fillText('Bars: count per z-bin (panel c shows fraction ×1000).  '
                 + 'Y-axis: z (depth, μm) — bottom = z_min, top = z_max',
                 16, H - 12);
  return cvs.toDataURL('image/png');
}

/* ── Canvas-based stats summary card ─────────────────────────────────── */
function renderSeStatsCardPNG(state, corpusRows) {
  const aux = (state.data && state.data.aux) || {};
  const perc     = aux.se_percolating || [];
  const artPts   = aux.se_articulation_points || [];
  const bnEdges  = aux.se_bottleneck_edges || [];
  const deadEnds = aux.se_dead_end_clusters || [];
  const nPerc = perc.length;
  if (!nPerc) return null;

  const deadTop = deadEnds.filter(d => d.type === 'top_only').length;
  const deadBot = deadEnds.filter(d => d.type === 'bottom_only').length;
  const narrowest = bnEdges[0]?.area_um2;
  const narrowestNorm = bnEdges[0]?.area_norm;
  const medianNorm = aux.se_bn_median_norm;
  const thresholdNorm = aux.se_bn_threshold_norm;
  const nBnBelow = aux.se_n_bn_below_threshold;

  /* Per-case derived metrics matching the corpus figure axes */
  const cutFrac = artPts.length / nPerc;

  /* Find this case's row in corpus + compute percentile rank */
  const caseId = (state.data && state.data.case_id) || 'case';
  let corpusRow = null, corpusPerc = null;
  if (corpusRows && corpusRows.length) {
    corpusRow = corpusRows.find(r => r.case_id === caseId);
    /* Only use cases with valid percolating data */
    const valid = corpusRows.filter(r => +r.n_percolating > 0);
    const rank = (key, val) => {
      const arr = valid.map(r => +r[key])
                       .filter(v => Number.isFinite(v))
                       .sort((a, b) => a - b);
      if (!arr.length) return null;
      let i = 0; while (i < arr.length && arr[i] < val) i++;
      return { pct: Math.round(100 * i / arr.length),
               lo: arr[0], hi: arr[arr.length - 1],
               med: arr[Math.floor(arr.length / 2)],
               n: arr.length };
    };
    corpusPerc = {
      cutFrac: rank('cut_fraction', cutFrac),
    };
    /* Compute bn_below_frac = n_bn_below_threshold / n_perc_edges
     * (the panel-b metric).  Add a synthetic field to each row. */
    const arrBnFrac = valid.map(r => {
      const ne = +r.n_perc_edges; const nb = +r.n_bn_below_threshold;
      return (ne > 0 && Number.isFinite(nb)) ? nb / ne : NaN;
    }).filter(v => Number.isFinite(v)).sort((a, b) => a - b);
    const myBnFrac = corpusRow ? (() => {
      const ne = +corpusRow.n_perc_edges; const nb = +corpusRow.n_bn_below_threshold;
      return (ne > 0 && Number.isFinite(nb)) ? nb / ne : null;
    })() : null;
    if (myBnFrac != null && arrBnFrac.length) {
      let i = 0; while (i < arrBnFrac.length && arrBnFrac[i] < myBnFrac) i++;
      corpusPerc.bnFrac = {
        val: myBnFrac, pct: Math.round(100 * i / arrBnFrac.length),
        lo: arrBnFrac[0], hi: arrBnFrac[arrBnFrac.length - 1],
        med: arrBnFrac[Math.floor(arrBnFrac.length / 2)],
        n: arrBnFrac.length,
      };
    }
  }

  /* Canvas — taller now to fit corpus section */
  const W = 800, H = corpusRow ? 760 : 480;
  const cvs = document.createElement('canvas');
  cvs.width = W; cvs.height = H;
  const ctx = cvs.getContext('2d');
  ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, H);

  ctx.fillStyle = '#0f172a';
  ctx.font = 'bold 20px serif';
  ctx.fillText(`SE Network Diagnostics  —  ${caseId}`, 30, 40);

  /* ── Section 1: per-case raw counts ───────────────────────────────── */
  ctx.font = 'bold 13px serif'; ctx.fillStyle = '#444';
  ctx.fillText('Per-case', 30, 70);
  const rows1 = [
    ['Percolating SE (backbone)',        nPerc,                  '#14b8a6'],
    ['Articulation points (cut nodes)',  artPts.length,          '#facc15'],
    ['  cut fraction = n_cut / n_perc',  cutFrac.toFixed(4),     '#facc15'],
    ['Dead-end clusters — top only',     `${deadTop} cluster`,   '#ec4899'],
    ['Dead-end clusters — bottom only',  `${deadBot} cluster`,   '#f97316'],
    ['Bottleneck contacts (capped list)', bnEdges.length,        '#dc2626'],
    ['Below-threshold bn (uncapped)',    nBnBelow ?? '—',        '#dc2626'],
    ['Narrowest A/r²',                   typeof narrowestNorm === 'number'
                                            ? narrowestNorm.toFixed(5) : '—', '#dc2626'],
    ['Narrowest area',                   typeof narrowest === 'number'
                                            ? narrowest.toFixed(5) + ' μm²' : '—', '#dc2626'],
    ['Corpus median A/r² (this case)',   typeof medianNorm === 'number'
                                            ? medianNorm.toFixed(4) : '—', '#444'],
    ['bn threshold (10% of median)',     typeof thresholdNorm === 'number'
                                            ? thresholdNorm.toFixed(4) : '—', '#444'],
  ];
  ctx.font = '14px serif';
  rows1.forEach((r, i) => {
    const y = 95 + i * 28;
    ctx.fillStyle = r[2]; ctx.fillRect(30, y - 12, 12, 14);
    ctx.fillStyle = '#222'; ctx.fillText(String(r[0]), 52, y);
    ctx.font = 'bold 14px serif'; ctx.fillStyle = '#0f172a';
    ctx.fillText(String(r[1]), 510, y);
    ctx.font = '14px serif';
  });

  /* ── Section 2: corpus comparison ─────────────────────────────────── */
  if (corpusRow) {
    const y0 = 95 + rows1.length * 28 + 14;
    ctx.font = 'bold 13px serif'; ctx.fillStyle = '#444';
    ctx.fillText(`Corpus context (${corpusPerc.cutFrac.n} percolating cases)`, 30, y0);

    /* composition values from corpus row */
    const comp = [
      ['campaign',  corpusRow.campaign || '—'],
      ['φ_SE',      (+corpusRow.phi_SE).toFixed(3)],
      ['λ_eff',     (+corpusRow.lam_eff).toFixed(2)],
      ['AM wt%',    (+corpusRow.am_wt).toFixed(1)],
    ];
    ctx.font = '12px serif';
    comp.forEach((c, i) => {
      const x = 30 + i * 180;
      ctx.fillStyle = '#666'; ctx.fillText(c[0], x, y0 + 22);
      ctx.fillStyle = '#0f172a'; ctx.font = 'bold 13px serif';
      ctx.fillText(c[1], x, y0 + 40);
      ctx.font = '12px serif';
    });

    /* Percentile rank bars (cut_fraction, bn_below_frac) */
    const drawRank = (yy, label, p, color) => {
      ctx.fillStyle = '#222'; ctx.font = '12px serif';
      ctx.fillText(label, 30, yy);
      /* bar */
      const bx = 30, bw = 480, by = yy + 6, bh = 14;
      ctx.fillStyle = '#e5e7eb'; ctx.fillRect(bx, by, bw, bh);
      /* fill up to percentile */
      ctx.fillStyle = color;
      ctx.fillRect(bx, by, bw * p.pct / 100, bh);
      /* tick at 50% */
      ctx.fillStyle = '#9ca3af';
      ctx.fillRect(bx + bw / 2, by - 2, 1, bh + 4);
      /* label */
      ctx.font = 'bold 12px serif'; ctx.fillStyle = '#0f172a';
      ctx.fillText(`p${p.pct} (val=${p.val != null ? p.val.toFixed(4)
                                                      : p.med.toFixed(4)})`,
                    bx + bw + 10, by + 11);
      ctx.font = '10px serif'; ctx.fillStyle = '#666';
      ctx.fillText(`corpus [min, med, max] = [${p.lo.toFixed(4)}, `
                     + `${p.med.toFixed(4)}, ${p.hi.toFixed(4)}]`,
                    bx, by + bh + 14);
    };
    const cP = corpusPerc.cutFrac;
    cP.val = cutFrac;
    drawRank(y0 + 80,  '★ cut_fraction (lower = more robust topology)',
              cP, '#facc15');
    if (corpusPerc.bnFrac) {
      drawRank(y0 + 140, '★ bn_below_frac (lower = fewer narrow contacts)',
                corpusPerc.bnFrac, '#dc2626');
    }
  }

  ctx.fillStyle = '#666'; ctx.font = '11px serif';
  ctx.fillText('Generated from 3D viewer SE diagnostic mode.  '
                 + 'Bars: where this case sits among percolating cases.',
                 30, H - 18);
  return cvs.toDataURL('image/png');
}

/* ── ⚡ 전류 흐름 — 망 해의 간선 전류 (DEM view mode 'net_current') ────────────────────────────────
 * 1저자 요청 *"전류가 보이게"* (보고 슬라이드 그림).  자료 = `/network-current` (scripts/network_current.py 가 읽는 케이스 폴더
 * network_raw_dump/ — 같은 망 풀이의 1 V 프로브 FULL 해.  웹앱 망 단계는 간선 전류를 남기지 않아 케이스마다 한 번 `dump` 로 만든다).
 * 간선 = 접촉 하나 (SE–SE = 이온 · AM–AM = 전자).  상위 N 개 (|I| 내림차순) 를 굵기 · 색 = log₁₀ j 원기둥으로 그린다
 * (InstancedMesh 하나).  ★ 10-08 고르기 (1저자 *"애초에 상위 20000 으로만 한 이유 · 좀더 모델 최적화로 숫자 조절"* → Q1 · Q2 권고대로) —
 *   전류 50 · 80 · 95 % (그 케이스 전류 분포가 정하는 개수 · 서버 network_current.parse_top) · 상위 N (그 케이스 접촉 수보다 작은 것만) · 전부 ·
 *   기본 = 전류 50 % · 이름 고르기는 압축 꼴 (netCurrentDecode) · 많이 그리면 관을 가볍게 (NETCUR_LOD_N) · 색 위쪽 (최대 · p99 · p95).
 *   주기 경계를 넘는 간선은 상자를 가로지르는 직선이 되므로 그리지 않고 센다 (Stress Chain 과
 * 같은 반폭 규칙 · 서버 표지 w 와 같은 답).  색 사상 = jetColor(t) (감마 없음) = 컬러바 ⬇ 의 사상.
 * ★ 10-07 (1저자 결정 · 웹앱 묶음 #17) — 색 · 굵기 = 접촉 전류 밀도 j = |I_c| / A_c (A cm⁻² · A_c = 같은 풀이의 접촉 면적 · 서버
 *   density 묶음) · 컬러바 둘 = @1V (탐침 · 원고 S16 · S17 규약) · @1C (운전 환산 = × I_1C / I_1V · 선형 — 같은 색 · 다른 숫자).
 *   옛 몫 (|I_간선| / I_전체 %) 으로 칠하던 것은 없앴다 (몫 s 는 자료에만).
 * 모델의 접촉망 풀이 (Kirchhoff · 접촉마다 Holm 협착) — 측정 전류도 충방전 방향도 아니다. */
const NETCUR_TOPS = [500, 1000, 2000, 5000, 10000, 20000];
const NETCUR_WIDTHS = [1, 0.5, 0.25, 0.1];             // 관 굵기 배율 — 1저자 10-08 "크기 좀더 얇게" (전자 상위 20000 이 뭉쳐 보였다)
const NETCUR_SHARES = [50, 80, 95];                     // 전류 몫 고르기 (%) — 1저자 10-08 Q1 · Q2 권고대로 (기본 50 · 서버 SHARE_CHOICES 와 같다)
const NETCUR_CAPS = [['max', '위쪽 최대'], ['p99', '위쪽 p99'], ['p95', '위쪽 p95'], ['p75', '위쪽 p75'], ['p50', '위쪽 p50']];   // 색 위쪽 — 범례 · 컬러바 = 숫자 셋 그대로 ('≥' · ▲ 없음)
const NETCUR_CACHE_MAX = 4;                             // 받은 자료 기억 — 전부 (수십만 접촉) 자료가 쌓여 메모리를 잡지 않게 최근 넷만
const NETCUR_LOD_N = 20000;                             // 이보다 많이 그리면 관 6 각 · 뚜껑 없음 (삼각형 4 배 적게) — 이하 = 옛 12 각 그대로
const NETCUR_BIG_N = 20000;                             // 큰 자료 (접촉 > 이 수) = 보는 동안만 기억 · 나가면 비움 — 1저자 10-08 "나갈 때 휘발" (40 만 접촉 ≈ 119 MB)
const NETCUR_CAPACITIES = [[175, '175 mAh/g (모델)'], [200, '200 mAh/g (랩 표준)']];   // @1C 비용량 — 1저자 10-08 Q3 (첫 값 = 케이스 표 · 등급 엔진 기준)
const NETCUR_CHANNELS = {
  ionic: '이온 (SE–SE 접촉망)',
  electronic: '전자 (AM–AM 접촉망)',
};
const NETCUR_MODES = {
  hertzian: 'Hertz FULL (R_bulk + R_c · 주 값)',
  physics: 'Physics FULL (면적 + 협착 결합 민감도 · 기본 아님)',
};

/* '/results/<id>/3d-data' · '/archive/results/<folder>/3d-data' → 같은 자리의 '/network-current?…' (질의문은 버린다).
 * top = 이름 (shareP · all — 그대로) 또는 정수 (옛 그대로 · 잘못된 값 = 5000). */
function netCurrentUrl(dataUrl, opt) {
  const base = String(dataUrl || '').split('?')[0].replace(/\/3d-data$/, '/network-current');
  const t = String(opt.top);
  const top = (t === 'all' || /^share[1-9]\d?$/.test(t)) ? t : String(Math.max(1, Math.round(+opt.top || 5000)));
  return base + '?channel=' + encodeURIComponent(opt.channel) + '&mode=' + encodeURIComponent(opt.mode) + '&top=' + top;
}

/* 압축 꼴 (서버 packing 'nodes_v1' — 이름 고르기 전류 몫 · 전부) → 옛 꼴 간선 객체 {a, b, ra, rb, ia, ib, j} (값 그대로 · 같은 순서).
 * 풀고 나면 압축 칸 (nodes · edges_c) 은 지운다 (메모리) — 그 뒤는 옛 꼴과 같은 길 (범위 · 그리기 · 범례).  옛 꼴 · 이미 푼 자료는 그대로. */
function netCurrentDecode(pay) {
  if (!pay || pay.packing !== 'nodes_v1' || !pay.edges_c || !pay.nodes) return pay;
  const nd = pay.nodes, ec = pay.edges_c;
  const A = ec.a || [], B = ec.b || [], J = ec.j || [];
  const out = new Array(A.length);
  for (let i = 0; i < A.length; i++) {
    const ka = A[i], kb = B[i];
    out[i] = { a: [nd.x[ka], nd.y[ka], nd.z[ka]], b: [nd.x[kb], nd.y[kb], nd.z[kb]], ra: nd.r[ka], rb: nd.r[kb],
               ia: nd.id[ka], ib: nd.id[kb], j: J[i] };
  }
  pay.edges = out;
  delete pay.edges_c;
  delete pay.nodes;
  return pay;
}

/* 고르기 칸 — 전류 50 · 80 · 95 % (그 케이스 개수) · 상위 N (그 케이스 0 아닌 전류 접촉 수보다 작은 것만) · 전부 (개수).
 * 자료 (pay.selection) 가 없으면 (오류 범례) 개수 없이 · 상위 N 전부.  지금 고른 값이 목록에 없으면 (예: 상위 20000 인데 접촉 645) 끝에 붙여
 * 칸이 실제로 고른 것을 보이게 한다.  → [[값, 표시], …] */
function netCurrentTopOptions(opt, pay) {
  const sl = (pay && pay.selection) || null;
  const sn = (sl && sl.share_n) || null;
  const nAll = (sl && +sl.n_nonzero > 0) ? +sl.n_nonzero : null;
  const o = NETCUR_SHARES.map(p => ['share' + p, '전류 ' + p + ' %' + (sn && sn[p] != null ? ' (' + sn[p] + ' 개)' : '')]);
  NETCUR_TOPS.forEach(n => { if (nAll == null || n < nAll) o.push([n, '상위 ' + n]); });
  o.push(['all', '전부' + (nAll != null ? ' (' + nAll + ' 개)' : '')]);
  const cur = (opt && opt.top != null) ? opt.top : null;
  if (cur != null && !o.some(x => String(x[0]) === String(cur))) o.push([cur, /^\d+$/.test(String(cur)) ? '상위 ' + cur : String(cur)]);
  return o;
}

/* 큰 자료 — 돌려받은 접촉이 NETCUR_BIG_N 보다 많다 (전부 · 큰 몫 · ps45 이온 전부 ≈ 40 만 접촉 = 풀린 자료 하나 ≈ 119 MB) */
function netCurrentIsBig(b) {
  return !!b && (+b.n_returned || 0) > NETCUR_BIG_N;
}

/* 받은 자료 기억 (url → 자료) 을 최근 NETCUR_CACHE_MAX 개로 — 방금 쓴 url 은 맨 뒤로 옮기고 지우지 않는다 · 오래된 것부터 지운다.
 * 큰 자료는 지금 보는 것 (url) 하나만 남긴다 (1저자 10-08 "용량이 크다면 … 나갈 때 휘발") — 작은 자료는 다시 고를 때 바로 그리게 남긴다. */
function netCurrentCacheTrim(cache, url) {
  if (!cache) return cache;
  if (Object.prototype.hasOwnProperty.call(cache, url)) { const v = cache[url]; delete cache[url]; cache[url] = v; }
  Object.keys(cache).forEach(k => { if (k !== url && netCurrentIsBig(cache[k])) delete cache[k]; });
  const keys = Object.keys(cache);
  for (let i = 0; i < keys.length - NETCUR_CACHE_MAX; i++) if (keys[i] !== url) delete cache[keys[i]];
  return cache;
}

/* 전류 흐름 보기를 떠날 때 (applyViewMode · 다른 보기) — 큰 자료는 비운다 (그림은 netCurrentTeardown 이 이미 치운다) · 작은 자료는 남긴다. */
function netCurrentCacheLeave(cache) {
  if (!cache) return cache;
  Object.keys(cache).forEach(k => { if (netCurrentIsBig(cache[k])) delete cache[k]; });
  return cache;
}

/* 주기 경계를 넘는 간선 — a · b = data 좌표 [x, y, z] (µm) · 반폭 = 상자 x · y 의 절반.  z 는 주기가 아니다 (판 · 바닥). */
function netCurrentWrap(a, b, halfX, halfY) {
  return Math.abs(a[0] - b[0]) > halfX || Math.abs(a[1] - b[1]) > halfY;
}

/* log10 j (접촉 전류 밀도 · A cm⁻² @1V) 의 [최소, 최대] — j 없음 · 0 은 버린다 · 하나도 없으면 null */
function netCurrentLogRange(edges) {
  let lo = Infinity, hi = -Infinity;
  (edges || []).forEach(e => {
    if (e && e.j > 0) { const l = Math.log10(e.j); if (l < lo) lo = l; if (l > hi) hi = l; }
  });
  return isFinite(lo) ? [lo, hi] : null;
}

/* 색 · 굵기 축 t ∈ [0, 1] = (log10 v − lo) / (hi − lo) — 범위 밖은 자른다 · 범위가 한 점이면 1 (AM 만 보기도 같은 함수) */
function netCurrentT(s, lo, hi) {
  if (!(s > 0)) return 0;
  const span = hi - lo;
  if (!(span > 1e-9)) return 1;
  return Math.max(0, Math.min(1, (Math.log10(s) - lo) / span));
}

/* 색 · 굵기 축의 범위 — 'log' (기본) = log₁₀ j [최소, 최대] (netCurrentLogRange 그대로) · 'linear' = j [최소, 최대] (A cm⁻² @1V · j = 0 은 버린다)
 * — 1저자 10-08 "로그스케일 말고 그냥 스케일로 · 범례도 이등분".  하나도 없으면 null. */
function netCurrentRange(edges, scale) {
  if (scale !== 'linear') return netCurrentLogRange(edges);
  let lo = Infinity, hi = -Infinity;
  (edges || []).forEach(e => { if (e && e.j > 0) { if (e.j < lo) lo = e.j; if (e.j > hi) hi = e.j; } });
  return isFinite(lo) ? [lo, hi] : null;
}

/* 색 · 굵기 축 t ∈ [0, 1] — 'log' = netCurrentT 그대로 · 'linear' = (j − lo) / (hi − lo) (자름 · j ≤ 0 → 0 · 범위가 한 점이면 1) */
function netCurrentTv(j, lo, hi, scale) {
  if (scale !== 'linear') return netCurrentT(j, lo, hi);
  if (!(j > 0)) return 0;
  const span = hi - lo;
  if (!(span > 0)) return 1;
  return Math.max(0, Math.min(1, (j - lo) / span));
}

/* 백분위 — 선형 보간 (numpy 기본 'linear' 와 같은 정의) · a = 오름차순으로 정렬된 수 · q ∈ [0, 1] */
function netCurrentQuantile(a, q) {
  const n = a.length;
  if (!n) return NaN;
  const pos = (n - 1) * Math.max(0, Math.min(1, q));
  const lo = Math.floor(pos), hi = Math.ceil(pos);
  return a[lo] + (a[hi] - a[lo]) * (pos - lo);
}

/* 색 위쪽 고르기 (1저자 10-08 — 선형 눈금에서 꼬리 때문에 거의 남색) — 'max' (기본 · 옛 그림) = 범위 그대로 · 'p99' · 'p95' = 위쪽을
 * 고른 접촉 j (0 · 없음 제외) 의 99 · 95 % 값으로 (log 면 log₁₀).  넘는 접촉은 netCurrentTv 가 1 로 잘라 맨 위 색 · 굵기.
 * 범례 · 컬러바 숫자 = 그 값 그대로 (평범한 숫자 셋 · '≥' · ▲ 없음 — 1저자 "이런 우리만 아는 표시는 필요없어") · 백분위는 방법 메모
 * (범례 회색 줄 · 컬러바 아래 작은 글) 에만. */
function netCurrentCap(rng, edges, scale, cap) {
  const pc = netCurrentCapPct(cap);                            // 99 · 95 · 75 · 50 (1저자 10-08 "p50, p75 를 추가") · 그 밖 = 그대로
  if (!rng || !pc) return rng;
  const js = [];
  (edges || []).forEach(e => { if (e && e.j > 0) js.push(+e.j); });
  if (!js.length) return rng;
  js.sort((u, v) => u - v);
  const q = netCurrentQuantile(js, pc / 100);
  const hi = scale === 'linear' ? q : Math.log10(q);
  return [rng[0], Math.max(rng[0], hi)];
}

/* 위쪽 고르기 → 백분위 (99 · 95 · 75 · 50) · 'max' · 모르는 값 = 0 (그대로) — NETCUR_CAPS 에 있는 것만 */
function netCurrentCapPct(cap) {
  return (NETCUR_CAPS.some(c => c[0] === cap) && /^p\d{2}$/.test(cap)) ? +cap.slice(1) : 0;
}

/* 컬러바 파일 이름 꼬리 — 위쪽을 고른 그림이 최대 그림을 덮어쓰지 않게 ('_p99' · '_p95' · 최대 = 없음) */
function netCurrentCapTag(opt) {
  const c = opt && opt.cap;
  return netCurrentCapPct(c) ? '_' + c : '';
}

/* 관 반경 (µm) = 굵기 배율 × (0.10 + 0.40 t) × r_ref (망 입자 반경 중앙값) — 배율 1 = 옛 그림 그대로 (rMin 0.10 · rMax 0.50 r_ref) ·
 * 잘못된 배율 (0 · 음수 · NaN · 없음) = 1.  화살표 (원뿔) 도 이 반경을 따른다. */
function netCurrentRadius(t, rRef, width) {
  const w = (+width > 0 && isFinite(+width)) ? +width : 1;
  return w * (0.10 + 0.40 * t) * rRef;
}

/* 눈금 · 범례 숫자 (A cm⁻² · µN · 비) — 0.01 ≤ v < 1000 은 유효 2 자리 (꼬리 0 없음) · 그 밖 = m×10ⁿ (지수 · 천 단위 콤마 없음 —
 * 보고자료 원칙).  0 → '0' · 비유한 → '—'.  (인자 하나만 — Array.map 에 그대로 넘겨도 순번이 자리수가 되지 않는다.  범례의 요약 값
 * (평균 · Q_areal) 은 그 함수 안에서 유효 3 자리로.) */
function netCurrentFmtJ(v) {
  const pr = 2;
  v = +v;
  if (!isFinite(v)) return '—';
  if (v === 0) return '0';
  const sup = s => String(s).replace(/[-0-9]/g, ch => ({ '-': '⁻', '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵',
                                                        '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹' })[ch]);
  const a = Math.abs(v), sign = v < 0 ? '-' : '';
  if (a >= 0.01 && a < 1000) {
    const r = Number(a.toPrecision(pr));
    if (r < 1000) return sign + String(r);
  }
  let e = Math.floor(Math.log10(a));
  let m = Number((a / Math.pow(10, e)).toPrecision(pr));
  if (m >= 10) { m = Number((m / 10).toPrecision(pr)); e += 1; }
  return sign + (m === 1 ? '' : String(m) + '×') + '10' + sup(e);
}

/* 몫 → 'x %' (≥ 10 % 소수 1 자리 · 1–10 % 소수 1 자리 · < 1 % 유효 2 자리 · 꼬리 0 없음) */
function netCurrentPct(v) {
  const p = +v * 100;
  if (!isFinite(p)) return '—';
  let s;
  if (p >= 99.95) s = '100';
  else if (p >= 1) s = p.toFixed(1);
  else s = p.toPrecision(2);
  if (s.indexOf('.') >= 0 && s.indexOf('e') < 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
  return s + ' %';
}

/* 컬러바 눈금 (exportColorbarPNG 의 ticks) — 양 끝 (실제 최소 · 최대) + 안쪽 1 · 2 · 5 × 10^k (많으면 10^k 만) · log₁₀ 축.
 * 라벨이 겹치지 않게: 안쪽 눈금은 끝에서 0.14 이상 · 서로 0.12 이상 (막대 폭 비) — real14 상위 10000 (0.16–1.4 %) 에서
 * 0.2 % 가 0.16 % 끝 라벨에 붙었다 (미리보기 실측).  fmt = 라벨 함수 (기본 netCurrentFmtJ — A cm⁻² · µN · 비). */
function netCurrentTicks(lo, hi, fmt) {
  const lab = (typeof fmt === 'function') ? fmt : netCurrentFmtJ;
  if (!(isFinite(lo) && isFinite(hi))) return [];
  if (!(hi - lo > 1e-9)) return [{ p: 0.5, label: lab(Math.pow(10, hi)) }];
  const span = hi - lo;
  let cand = [];
  for (let k = Math.floor(lo) - 1; k <= Math.ceil(hi) + 1; k++) {
    [1, 2, 5].forEach(m => {
      const l = Math.log10(m) + k;
      if (l > lo + 1e-9 && l < hi - 1e-9) cand.push({ l: l, m: m });
    });
  }
  if (cand.length > 6) cand = cand.filter(c => c.m === 1);
  const out = [{ p: 0, label: lab(Math.pow(10, lo)) }];
  let last = 0;
  cand.forEach(c => {
    const p = (c.l - lo) / span;
    if (p >= 0.14 && p <= 0.86 && p - last >= 0.12) {
      out.push({ p: p, label: lab(Math.pow(10, c.l)) });
      last = p;
    }
  });
  out.push({ p: 1, label: lab(Math.pow(10, hi)) });
  return out;
}

/* 두 틀 — '1V' = 해 그대로 (탐침 · 원고 S16 · S17 규약) · '1C' = × I_1C / I_1V (서버 density.c1.factor · 선형).
 * → {ok, factor, reason, capScale, capacity, base} — @1V 가 안 되면 (σ₀ · 면적 없음) @1C 도 안 된다.
 * cap = 고른 비용량 (mAh/g · 1저자 10-08 Q3) — 서버 배율 · Q_areal 은 c1.capacity_mAh_g (등급 엔진 C_AM · 175) 기준이고 Q_areal ∝ C_AM 이라
 * 배율 × cap / 기준 (선형).  안 고르거나 기준이 없거나 잘못된 값이면 배율 그대로.  @1V 는 비용량과 무관. */
function netCurrentFrame(pay, frame, cap) {
  const d = (pay && pay.density) || {};
  const has1V = !d.reason && ((pay && pay.edges) || []).some(e => e && e.j > 0);
  if (frame !== '1C') return has1V ? { ok: true, factor: 1, reason: '' } : { ok: false, factor: null, reason: d.reason || '전류 밀도 없음' };
  if (!has1V) return { ok: false, factor: null, reason: d.reason || '전류 밀도 없음' };
  const c1 = d.c1 || {};
  const f = +c1.factor;
  if (c1.status === 'ok' && f > 0 && isFinite(f)) {
    const base = +c1.capacity_mAh_g, c = +cap;
    const okBase = base > 0 && isFinite(base);
    const s = (okBase && c > 0 && isFinite(c)) ? c / base : 1;
    return { ok: true, factor: f * s, reason: '', capScale: s, capacity: s !== 1 ? c : (okBase ? base : null), base: okBase ? base : null };
  }
  return { ok: false, factor: null, reason: c1.reason || '@1C 환산 자료 없음' };
}

/* @1C 컬러바 파일 이름 꼬리 — 첫 비용량 (케이스 표 기준) 이 아니면 '_C<값>' (같은 그림의 175 · 200 판이 서로 덮어쓰지 않게) */
function netCurrentCapacityTag(opt) {
  const c = +(opt && opt.capacity);
  return (c > 0 && isFinite(c) && c !== NETCUR_CAPACITIES[0][0]) ? '_C' + c : '';
}

/* 논문용 컬러바 스펙 (그림 글자 = 영문) — 튜브 색과 같은 jet · 감마 없음 · lo · hi = log₁₀ j (@1V) · frame '1V' | '1C'
 * (@1C 눈금 = @1V 값 × 배율 — 같은 색 막대 · 다른 숫자). */
function netCurrentColorbarSpec(pay, opt, lo, hi, frame) {
  const ch = { ionic: 'ionic (SE–SE contacts)', electronic: 'electronic (AM–AM contacts)' }[pay.channel] || String(pay.channel);
  const md = pay.mode === 'physics' ? 'Physics FULL (sensitivity)' : 'Hertz FULL';
  const want1C = frame === '1C';
  const lin = !!(opt && opt.scale === 'linear');                // 선형 눈금 — lo · hi = j (A cm⁻² @1V) · 눈금 = 최소 · 가운데 · 최대 (이등분)
  const fr = netCurrentFrame(pay, want1C ? '1C' : '1V', opt && opt.capacity);
  const c1 = want1C && fr.ok;                                  // @1C 를 못 하면 @1V 눈금 그대로 (제목 · 부제가 그렇게 말한다 — 단추는 꺼져 있다)
  const f = c1 ? fr.factor : 1;
  const sh = Math.log10(f);
  const d = pay.density || {};
  const q = (+(d.c1 || {}).Q_areal_mAh_cm2) * (c1 ? (fr.capScale || 1) : 1);   // 고른 비용량으로 환산한 Q_areal (= 전극 평균 j_1C mA cm⁻²)
  const capP = netCurrentCapPct(opt && opt.cap);   // 색 위쪽 — 눈금은 숫자 그대로 · 방법은 아래 작은 글에만
  const base = 'j = |I_c| / A_c (A_c = contact area of the same solve · ' + (pay.mode === 'physics' ? 'Physics gen-2 area' : 'c_cpl[22] disc')
    + ').  Model contact-network solve (Kirchhoff · Holm constriction per contact) — not a measured current.  '
    + (lin ? 'Linear colour scale (middle tick = (min + max) / 2).' : 'Log colour scale.')
    + (capP ? '  Top of the colour scale = ' + capP + 'th percentile of the selected contacts\' j (higher values use the top colour).' : '');
  const sl = pay.selection || {};
  const nR = pay.n_returned || 0;
  const selT = sl.kind === 'share' ? 'top ' + nR + ' contacts (' + sl.share_pct + ' % of the current)'
    : (sl.kind === 'all' ? 'all ' + nR + ' current-carrying contacts' : 'top ' + nR + ' contacts');
  return {
    map: 'jet',
    title: 'Contact current density (A cm⁻²) ' + (c1 ? '@1C (operating)' : '@1V probe') + ' — ' + ch + ' · ' + md + ' · ' + selT,
    ticks: lin ? [{ p: 0, label: netCurrentFmtJ(lo * f) }, { p: 0.5, label: netCurrentFmtJ(0.5 * (lo + hi) * f) }, { p: 1, label: netCurrentFmtJ(hi * f) }]
               : netCurrentTicks(lo + sh, hi + sh, netCurrentFmtJ),
    sub: c1
      ? ('@1C = linear scaling of the 1 V probe solve: j(1C) = j(1V) × I_1C / I_1V (× ' + netCurrentFmtJ(f) + ') · I_1C = Q_areal × 1 h⁻¹'
         + (q > 0 ? ' = ' + (q >= 0.01 && q < 1000 ? String(Number((+q).toPrecision(3))) : netCurrentFmtJ(q)) + ' mA cm⁻²' : '')
         + ' (electrode-average current density at 1C' + (fr.capacity ? ' · C_AM ' + fr.capacity + ' mAh/g' : '')
         + '; current-conservation assumption — no reaction distribution).  ' + base)
      : ((want1C ? '@1C unavailable — @1V values shown.  ' : '') + '1 V probe across the electrode (bottom band 1 V → top band 0 V).  ' + base),
  };
}

/* 범례 위 조작 — 채널 · 고르기 (전류 몫 · 상위 N · 전부 — pay 가 있으면 그 케이스 개수) · 접촉 면적 모드 · 관 굵기 배율 · 눈금 · 색 위쪽 */
function netCurrentControlsHtml(opt, pay) {
  const css = 'background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:1px 2px;font-size:11px';
  const sel = (id, cur, opts) => '<select id="' + id + '" style="' + css + '">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('')
    + '</select>';
  const w = (+opt.width > 0 && isFinite(+opt.width)) ? +opt.width : 1;
  return '<div style="display:flex;flex-wrap:wrap;gap:3px;align-items:center;margin:3px 0">'
    + sel('netcur-channel', opt.channel, [['ionic', '이온 (SE–SE)'], ['electronic', '전자 (AM–AM)']])
    + sel('netcur-top', opt.top, netCurrentTopOptions(opt, pay))
    + sel('netcur-mode', opt.mode, [['hertzian', 'Hertz (주)'], ['physics', 'Physics (민감도)']])
    + sel('netcur-width', w, NETCUR_WIDTHS.map(x => [x, '굵기 ×' + x]))
    + sel('netcur-scale', opt.scale === 'linear' ? 'linear' : 'log', [['log', 'log 눈금'], ['linear', '선형 눈금 (이등분)']])
    + sel('netcur-cap', NETCUR_CAPS.some(c => c[0] === opt.cap) ? opt.cap : 'max', NETCUR_CAPS)
    + sel('netcur-capacity', NETCUR_CAPACITIES.some(c => c[0] === +opt.capacity) ? +opt.capacity : NETCUR_CAPACITIES[0][0], NETCUR_CAPACITIES)
    + '</div>';
}

/* 범례 — 채널 · 모드 · 접촉 전류 밀도 (A cm⁻²) 두 틀 (@1V · @1C) · 생략 · 검산 · 게시 σ · 세대 · 한정어.  서버 문자열은 이스케이프 (jeEscH).
 * ★ 10-07 (#17) — 옛 몫 (|I_간선| / I_전체) 으로 칠하던 범례 · 머리 줄을 없앴다.  표본 줄 (그린 접촉이 나르는 단면 전류) 은 상위 N 이
 *   흐름을 얼마나 담는지 보는 검산이라 검산 줄에 남긴다. */
function netCurrentLegendHtml(pay, opt, st) {
  const z = pay.zcut || null;
  const n = pay.n_returned || 0;
  const pct = netCurrentPct;
  const fj = netCurrentFmtJ;
  const f3 = v => ((+v >= 0.01 && +v < 1000) ? String(Number((+v).toPrecision(3))) : fj(v));   // 요약 값 (Q_areal) — 유효 3 자리
  const esc = jeEscH;
  const d = pay.density || {};
  const c1 = d.c1 || {};
  const f1 = netCurrentFrame(pay, '1V'), fc = netCurrentFrame(pay, '1C', opt && opt.capacity);   // @1C = 고른 비용량 (10-08 Q3)
  const lin = st.scale === 'linear';                          // 선형 눈금 — st.lo · st.hi 가 j 값 (log 면 log₁₀ j)
  const val = v => (lin ? v : Math.pow(10, v));
  const L = [];
  L.push('<b>⚡ 전류 흐름 — 접촉 전류 밀도 (A cm⁻²) · 접촉망 해</b>');
  L.push(netCurrentControlsHtml(opt, pay));
  L.push('채널: ' + (NETCUR_CHANNELS[pay.channel] || esc(pay.channel)) + ' · ' + (NETCUR_MODES[pay.mode] || esc(pay.mode)));
  const sl = pay.selection || {};                             // 10-08 고르기 — 전류 몫 · 전부 · 상위 N (옛 자료 = 상위 N)
  const selTxt = sl.kind === 'share' ? '전류 ' + sl.share_pct + ' % 를 나르는 상위 ' + n + ' 접촉 (|I| 큰 순)'
    : (sl.kind === 'all' ? '전류가 흐르는 접촉 전부 (' + n + ' 개)' : '상위 ' + n + ' 접촉 (|I| 큰 순)');
  L.push('<b>색 · 굵기 = 접촉 전류 밀도 j = |I| / A_c (' + (lin ? '선형' : 'log₁₀') + ') · ' + selTxt + '</b>');
  if (sl.fallback) L.push('<span style="color:#fbbf24">⚠ ' + esc(sl.fallback) + '</span>');
  const capP = netCurrentCapPct(opt && opt.cap);
  if (f1.ok) {
    const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
    L.push('<div style="margin:3px 0 1px 0;height:9px;border-radius:3px;background:linear-gradient(90deg,' + stops.join(',') + ')"></div>');
    L.push('@1V (탐침 · 원고 S16 · S17 규약): <b>' + fj(val(st.lo)) + ' … ' + fj(val(st.hi)) + ' A cm⁻²</b>'
      + (lin ? ' <span style="color:#9ca3af">(선형 눈금 · 가운데 ' + fj(0.5 * (val(st.lo) + val(st.hi))) + ')</span>' : '')
      + (d.j_mean_1V > 0 ? ' <span style="color:#9ca3af">(단면 평균 ⟨J⟩ ' + fj(d.j_mean_1V) + ')</span>' : ''));
    if (capP) L.push('<span style="color:#9ca3af">색 위쪽 = 고른 접촉 j 의 ' + capP + ' % 값 — 그보다 큰 접촉은 맨 위 색 · 굵기</span>');
    if (fc.ok) {
      L.push('@1C (운전 환산 × ' + fj(fc.factor) + ' = I_1C / I_1V): <b>' + fj(val(st.lo) * fc.factor) + ' … '
        + fj(val(st.hi) * fc.factor) + ' A cm⁻²</b>' + (lin ? ' <span style="color:#9ca3af">(가운데 ' + fj(0.5 * (val(st.lo) + val(st.hi)) * fc.factor) + ')</span>' : '')
        + ' <span style="color:#9ca3af">(' + (fc.capacity ? '비용량 ' + fc.capacity + ' mAh/g → ' : '')
        + 'Q_areal ' + f3(c1.Q_areal_mAh_cm2 * (fc.capScale || 1)) + ' mAh/cm² → 전극 평균 전류 밀도 '
        + f3(c1.Q_areal_mAh_cm2 * (fc.capScale || 1)) + ' mA cm⁻²'
        + ((fc.capScale || 1) !== 1 ? ' · 케이스 표 Q_areal 은 ' + fc.base + ' mAh/g 기준 ' + f3(c1.Q_areal_mAh_cm2) : ' · 케이스 표 등급 값') + ')</span>'
        + ((c1.defaults_used || []).length ? ' <span style="color:#fbbf24">⚠ ' + esc((c1.defaults_used || []).join(' · ')) + '</span>' : ''));
    } else {
      L.push('<span style="color:#fbbf24">⚠ @1C 환산 불가 — ' + esc(fc.reason) + '</span>');
    }
    L.push('<span style="color:#9ca3af">A_c = 같은 풀이의 접촉 면적 (' + (pay.mode === 'physics' ? 'Physics = 세대 2 면적' : 'Hertz = c_cpl[22] 원판')
      + ') · σ₀ = ' + esc(d.sigma0_S_cm) + ' S/cm (' + esc(d.sigma0_source) + ')'
      + (d.n_no_area ? ' · 면적 없는 접촉 ' + d.n_no_area + ' 개 = 회색' : '')
      + ' · @1V 절대값 ∝ σ₀ (입력 기준값' + (pay.channel === 'electronic' ? ' — 전자 σ_AM 50 mS/cm = 모델 기준값 · 측정 NCM811 의 약 10 배 · CL-92'
        : ' — σ_grain = 펠릿값 · CL-91') + ') · @1C 는 σ₀ 와 무관 (j_1C × 면적 집중)</span>');
  } else {
    L.push('<span style="color:#f87171">⚠ 전류 밀도 계산 불가 — ' + esc(f1.reason) + ' (회색으로 그림 · 몫으로 칠하지 않는다)</span>');
  }
  let drawn = '그린 접촉 ' + st.nDrawn + ' / 관통 접촉 ' + pay.n_perc_edges;
  if (st.nWrapSkipped) drawn += ' · 주기 경계를 넘는 ' + st.nWrapSkipped + ' 접촉은 그리지 않음';
  L.push(drawn);
  L.push('소산 (Σ I²R) 몫 ' + pct(pay.power_share) + ' · 0 전류 접촉 ' + (pay.n_zero_current || 0) + ' 개 (띠 안 등) 제외');
  const dev = z ? z.identity_max_dev : NaN, tel = pay.power_identity_rel;
  const okChk = isFinite(dev) && dev < 1e-6 && isFinite(tel) && tel < 1e-6;
  L.push('검산 — 단면 전류 보존 ' + (isFinite(dev) ? dev.toExponential(1) : '—') + ' · Tellegen Σ I²R = I_전체 '
    + (isFinite(tel) ? tel.toExponential(1) : '—') + (okChk ? ' ✓' : ' <span style="color:#f87171">⚠</span>')
    + (z && isFinite(z.drawn_share_mean) ? ' · 표본: 그린 접촉이 나르는 단면 전류 ' + pct(z.drawn_share_mean) + ' (z-단면 ' + z.planes + ' 개 평균)' : ''));
  const sc = pay.sigma_check || {};
  if (sc.match === true) L.push('게시 σ 와 같은 해 ✓ <span style="color:#9ca3af">(σ/σ₀ ' + esc(sc.published) + ')</span>');
  else if (sc.match === false) L.push('<span style="color:#f87171">⚠ 게시 σ 와 다른 해 — 게시 ' + esc(sc.published) + ' · 덤프 '
    + esc(sc.dump) + ' → 웹앱 망 단계를 다시 돌린 뒤 덤프를 다시 만들 것</span>');
  else L.push('<span style="color:#fbbf24">⚠ 게시 σ 없음 — 대조 불가</span>');
  const g = pay.generation || {};
  if (g.match === false && g.dump_network_run_id !== g.active_network_run_id) {
    L.push('<span style="color:#f87171">⚠ 덤프 세대 ' + esc(g.dump_network_run_id) + ' ≠ 활성 망 세대 ' + esc(g.active_network_run_id)
      + ' — 그림에 쓰지 말고 덤프를 다시 만들 것</span>');
  } else if (g.match !== true && !g.problem) {
    L.push('<span style="color:#fbbf24">⚠ ' + esc(g.note || '덤프 세대 미확인') + '</span>');
  }
  if (g.problem) {
    L.push('<span style="color:#f87171">⚠ 활성 망 세대 무효 — ' + esc(g.problem) + ' (웹앱 망 단계를 다시 돌린 뒤 덤프를 다시)</span>');
  }
  if (pay.dump && pay.dump.published_match === 'differs') {
    L.push('<span style="color:#fbbf24">⚠ 덤프를 만들 때 게시 JSON 과 값이 달랐다 (코드 세대 차이) — manifest.json 참조</span>');
  }
  L.push('<i style="color:#9ca3af">모델의 접촉망 풀이 (Kirchhoff · 접촉마다 Holm 협착 · R_total = R_bulk + R_c) — 측정 전류도 충방전 방향도 아니다.  '
    + '바닥 띠 1 V → 위 띠 0 V (정확 Dirichlet) 프로브 해.  @1C = 선형 환산 (전류 보존 가정 — 망 전체가 1C 전류를 끝에서 끝까지 나른다고 볼 때 · '
    + '반응 분포 없음).</i>');
  const dis = (ok, why) => (ok ? '' : ' disabled title="' + esc(why) + '"');
  L.push('<button id="netcur-cbar-1v" class="data-modal-btn"' + (f1.ok ? ' title="@1V 컬러바 (접촉 전류 밀도 A cm⁻² · log) 를 논문용 6× PNG 로"'
      : dis(false, f1.reason)) + '>컬러바 @1V ⬇</button>'
    + '<button id="netcur-cbar-1c" class="data-modal-btn"' + (fc.ok ? ' title="@1C 컬러바 (× I_1C / I_1V · 같은 색 · 다른 숫자) 를 논문용 6× PNG 로"'
      : dis(false, fc.reason)) + '>컬러바 @1C ⬇</button>'
    + '<label style="font-size:11px"><input type="checkbox" id="netcur-arrows"' + (opt.arrows ? ' checked' : '')
    + '> 방향 화살표 (전위 강하 · a → b)</label>');
  return L.join('<br>');
}

/* 자료가 없을 때 — 사유 + 만드는 명령 (code · 복사용) */
function netCurrentErrorHtml(err, opt) {
  const e = err || {};
  let h = '<b>⚡ 전류 흐름 — 접촉망 해</b>' + (opt ? netCurrentControlsHtml(opt) : '<br>')
    + '<span style="color:#fbbf24">' + jeEscH(e.message || e.error || '자료를 못 받았다') + '</span>';
  if (e.how_to) {
    h += '<div style="margin-top:4px">한 번 실행 (웹앱이 도는 기계의 터미널 · 그대로 붙여 넣기):</div>'
      + '<code style="display:block;white-space:pre-wrap;word-break:break-all;font-size:10px;background:#0b1020;color:#e4e6f0;'
      + 'padding:4px;border-radius:4px;user-select:all">' + jeEscH(e.how_to) + '</code>';
  }
  h += '<button id="netcur-retry" class="data-modal-btn" title="덤프를 만든 뒤 — 새로고침 없이 다시 읽는다">↻ 다시 불러오기</button>';
  return h;
}

function netCurrentDispose(state) {
  if (state.netCurrentGroup && state.scene) {
    state.scene.remove(state.netCurrentGroup);
    state.netCurrentGroup.traverse(o => {
      if (o.isInstancedMesh && o.dispose) o.dispose();
      if (o.geometry) o.geometry.dispose();
      if (o.material) o.material.dispose();
    });
  }
  state.netCurrentGroup = null;
}

/* 모드를 바꿀 때마다 (applyViewMode 머리) — 그림을 치우고 토큰을 올려 늦게 오는 응답을 무효로 */
function netCurrentTeardown(state) {
  state._netCurToken = (state._netCurToken || 0) + 1;
  netCurrentDispose(state);
}

function netCurrentWireLegend(state, pay) {
  const el = document.getElementById('view-mode-legend');
  if (!el) return;
  const opt = state._netCurOpt;
  const on = (id, ev, fn) => { const x = el.querySelector('#' + id); if (x) x.addEventListener(ev, fn); };
  on('netcur-channel', 'change', ev => { opt.channel = ev.target.value; applyNetCurrentMode(state); });
  on('netcur-top', 'change', ev => { const v = ev.target.value; opt.top = /^\d+$/.test(v) ? +v : v; applyNetCurrentMode(state); });
  on('netcur-mode', 'change', ev => { opt.mode = ev.target.value; applyNetCurrentMode(state); });
  on('netcur-arrows', 'change', ev => { opt.arrows = ev.target.checked; if (pay) renderNetCurrent(state, pay); });
  on('netcur-width', 'change', ev => { opt.width = +ev.target.value; if (pay) renderNetCurrent(state, pay); });
  on('netcur-scale', 'change', ev => { opt.scale = ev.target.value; if (pay) renderNetCurrent(state, pay); });
  on('netcur-cap', 'change', ev => { opt.cap = ev.target.value; if (pay) renderNetCurrent(state, pay); });
  on('netcur-capacity', 'change', ev => { opt.capacity = +ev.target.value; if (pay) renderNetCurrent(state, pay); });
  on('netcur-retry', 'click', () => applyNetCurrentMode(state));          // 오류는 캐시하지 않는다 — 다시 fetch
  //  컬러바 둘 — @1V (탐침) · @1C (운전 환산) · 같은 색 막대 · 다른 숫자 (A cm⁻²)
  on('netcur-cbar-1v', 'click', () => {
    const l = state._netCurLast;
    if (l) exportColorbarPNG(netCurrentColorbarSpec(l.pay, opt, l.st.lo, l.st.hi, '1V'),
                             'colorbar_net_current_' + l.pay.channel + '_' + l.pay.mode + '_1V' + (opt.scale === 'linear' ? '_linear' : '') + netCurrentCapTag(opt) + '.png');
  });
  on('netcur-cbar-1c', 'click', () => {
    const l = state._netCurLast;
    if (l) exportColorbarPNG(netCurrentColorbarSpec(l.pay, opt, l.st.lo, l.st.hi, '1C'),
                             'colorbar_net_current_' + l.pay.channel + '_' + l.pay.mode + '_1C' + (opt.scale === 'linear' ? '_linear' : '') + netCurrentCapTag(opt) + netCurrentCapacityTag(opt) + '.png');
  });
}

function applyNetCurrentMode(state) {
  const opt = state._netCurOpt || (state._netCurOpt = { channel: 'ionic', mode: 'hertzian', top: 'share50', arrows: false, width: 1, scale: 'log', cap: 'max' });   // top = 서버 VIEWER_DEFAULT (전류 50 % · 1저자 10-08 Q2) · width = 관 굵기 배율 · cap = 색 위쪽
  netCurrentTeardown(state);
  const tok = state._netCurToken;
  const ionic = opt.channel === 'ionic';
  ['AM_P', 'AM_S', 'SE'].forEach(t => {                    // 입자 = 기본색 · 흐리게 (고른 채널의 망 입자를 조금 진하게) — 체크박스로 숨길 수 있다
    const m = state.meshes && state.meshes[t];
    if (!m) return;
    const base = new THREE.Color(COL[t]);
    m.userData.particles.forEach((_, i) => m.setColorAt(i, base));
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
    m.material.opacity = (t === 'SE') ? (ionic ? 0.10 : 0.05) : (ionic ? 0.22 : 0.16);
    m.material.transparent = true;
  });
  setLegend(state, '<b>⚡ 전류 흐름 — 접촉망 해</b><br><i style="color:#9ca3af">간선 전류 불러오는 중…</i>');
  const url = netCurrentUrl(state.dataUrl, opt);
  const cache = state._netCurCache || (state._netCurCache = {});
  const got = cache[url]
    ? Promise.resolve({ ok: true, body: cache[url] })
    : fetch(url).then(r => r.json().then(b => ({ ok: r.ok, body: b }),
                                          () => ({ ok: false, body: { error: 'bad_response', message: 'HTTP ' + r.status } })))
        .catch(e => ({ ok: false, body: { error: 'fetch_failed', message: String(e) } }));
  got.then(res => {
    if (tok !== state._netCurToken || state.viewMode !== 'net_current') return;   // 늦은 응답 — 그 사이 모드 · 옵션이 바뀌었다
    if (!res.ok || !res.body || res.body.ok !== true) {
      setLegend(state, netCurrentErrorHtml(res.body, opt));
      netCurrentWireLegend(state, null);
      return;
    }
    netCurrentDecode(res.body);                                 // 압축 꼴 (전류 몫 · 전부) → 간선 객체 — 그 뒤는 옛 꼴과 같은 길
    cache[url] = res.body;
    netCurrentCacheTrim(cache, url);                            // 최근 NETCUR_CACHE_MAX 개만 기억
    renderNetCurrent(state, res.body);
  });
}

function renderNetCurrent(state, pay) {
  netCurrentDispose(state);
  const opt = state._netCurOpt || {};
  const edges = pay.edges || [];
  const box = pay.box || {};
  const hx = (+box.x > 0 ? +box.x : Infinity) / 2, hy = (+box.y > 0 ? +box.y : Infinity) / 2;
  const sc = opt.scale === 'linear' ? 'linear' : 'log';         // 눈금 — log (기본) · 선형 (1저자 10-08)
  const rngJ = netCurrentCap(netCurrentRange(edges, sc), edges, sc, opt.cap);   // log₁₀ j 또는 j (A cm⁻² @1V) · 위쪽 = 최대 · p99 · p95 — 없으면 (σ₀ · 면적 미확인) 회색 · 중간 굵기
  const rng = rngJ || (sc === 'linear' ? [0, 1] : [-1, 0]);
  const lo = rng[0], hi = rng[1];
  const draw = edges.filter(e => !netCurrentWrap(e.a, e.b, hx, hy));
  const radii = [];
  edges.forEach(e => { if (e.ra > 0) radii.push(e.ra); if (e.rb > 0) radii.push(e.rb); });
  radii.sort((u, v) => u - v);
  const rRef = radii.length ? radii[Math.floor(radii.length / 2)] : 1;      // 망 입자 반경 중앙값 (이온 = SE · 전자 = AM)
  const group = new THREE.Group();
  if (draw.length) {
    const big = draw.length > NETCUR_LOD_N;                   // 많이 그리면 가볍게 (6 각 · 뚜껑 없음 = 삼각형 4 배 적게) — 이하 = 옛 그림 그대로
    const tubes = new THREE.InstancedMesh(big ? new THREE.CylinderGeometry(1, 1, 1, 6, 1, true) : new THREE.CylinderGeometry(1, 1, 1, 12, 1, false),
                                          new THREE.MeshLambertMaterial({ color: 0xffffff }), draw.length);
    const cones = opt.arrows ? new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, big ? 6 : 12),
                                                       new THREE.MeshLambertMaterial({ color: 0xffffff }), draw.length) : null;
    const up = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(), B = new THREE.Vector3(), d = new THREE.Vector3();
    const q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), sc = new THREE.Vector3(), mid = new THREE.Vector3();
    const col = new THREE.Color();
    draw.forEach((e, i) => {
      A.set(e.a[0], e.a[2], e.a[1]);                          // data (x, y, z) → THREE (x, z, y) — 입자 구와 같은 규약
      B.set(e.b[0], e.b[2], e.b[1]);
      d.subVectors(B, A);
      const len = d.length();
      const hasJ = !!(rngJ && e.j > 0);
      const t = hasJ ? netCurrentTv(e.j, lo, hi, sc) : 0.5, r = netCurrentRadius(t, rRef, opt.width);   // 굵기 배율 · 눈금 (범례 고르기)
      if (len > 0) d.divideScalar(len); else d.copy(up);
      q.setFromUnitVectors(up, d);
      mid.addVectors(A, B).multiplyScalar(0.5);
      sc.set(r, Math.max(len, 1e-6), r);
      m4.compose(mid, q, sc);
      tubes.setMatrixAt(i, m4);
      col.setHex(hasJ ? jetColor(t) : 0x9ca3af);               // j 없음 (면적 · σ₀ 미확인) = 회색 — 몫으로 칠하지 않는다
      tubes.setColorAt(i, col);
      if (cones) {                                             // 화살표 = 흐름 방향 a → b (높은 전위 → 낮은 전위)
        const h = Math.min(4.5 * r, 0.45 * len), w = 2.2 * r;
        mid.copy(A).addScaledVector(d, 0.58 * len);
        sc.set(w, Math.max(h, 1e-6), w);
        m4.compose(mid, q, sc);
        cones.setMatrixAt(i, m4);
        cones.setColorAt(i, col);
      }
    });
    [tubes, cones].forEach(m => {
      if (!m) return;
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      m.frustumCulled = false;                                // 인스턴스가 상자 전체에 퍼진다 — 기본 경계구로 잘리지 않게
      group.add(m);
    });
  }
  if (state.scene) {
    state.scene.add(group);
    state.netCurrentGroup = group;
  }
  if (state.applyClip) state.applyClip();                     // 단면 뷰 — 새 재질에도 자르기 평면
  const st = { nDrawn: draw.length, nWrapSkipped: edges.length - draw.length, lo: lo, hi: hi, scale: sc };
  state._netCurLast = { pay: pay, st: st };
  setLegend(state, netCurrentLegendHtml(pay, opt, st));
  netCurrentWireLegend(state, pay);
}

function setLegend(state, html) {
  const el = document.getElementById('view-mode-legend');
  if (el) el.innerHTML = html;
}

/* ── 입자 하중 보기 — AM 만 칠하기 (#11) · Max contact pressure (WEB-06) — 10-07 1저자 결정 ─────────────────────────────────
 * 자료 = aux.load_view (scripts/viewer3d_data.particle_load_view_for_case — 계산은 생산 함수 그대로: LW = calc_love_weber_stress ·
 * 힘 µN = calc_contact_force_distribution 환산 · 압력 = 압축 접촉만 · 벽 표지 = LW 의 벽 규칙).
 * ⚠ /3d-data 가 이 자료를 싣는 것은 webapp/app.py (194 봉인 파일) 의 일이라 발사 뒤 패치 (docs/reviews/webapp_load_view_deferred_20261007.patch)
 *   가 들어가야 온다 — 그 전에는 AM 만 보기 = 안내 (amOnlyMissingHtml) · Max contact pressure = 옛 stress_max (⚠ 당김 포함 범례). */

/* Max contact pressure 의 한정어 (툴팁) — 범례 · 겹침 보기가 같이 쓴다 */
function pressureViewTip() {
  return 'p = |Fn| / A (A = 덤프 접촉 면적 c_cpl[22] · MPa) — hooke/hysteresis 에서 압축 접촉의 p 는 쌍 유형마다 거의 일정 '
    + '(p ≈ k/(2πR*) · real14 PC–PC 4151–4294 MPa) = 접촉 유형 표지에 가깝고 하중이 아니다 (WEB-06) · 당김 (접착) 접촉은 δ ≈ 0 면적이라 '
    + '10⁴–10⁶ MPa 로 튄다 · z 방향 하중 차이는 AM 만 — 입자 응력 (LW) 보기로';
}

/* Max contact pressure 자료 — aux.load_view 가 있으면 압축 접촉만 (pressure.max_MPa) · 없으면 옛 stress_max (rule legacy · 당김 포함). */
function pressureViewInfo(aux) {
  const lv = aux && aux.load_view;
  const pr = lv && lv.status === 'OK' ? lv.pressure : null;
  if (pr && pr.max_MPa) {
    return { rule: 'compressive', map: pr.max_MPa, nAttr: pr.n_excluded_attractive || 0, nUnknown: pr.n_excluded_unknown || 0,
             nNoOverlap: pr.n_excluded_no_overlap || 0, nLegacyHigher: pr.n_particles_legacy_higher || 0, nParticles: pr.n_particles || 0 };
  }
  return { rule: 'legacy', map: (aux && aux.stress_max) || {} };
}

/* Max contact pressure 범례 — 이름 · 툴팁 한정어 · 압축만 / 옛 계산 경고 · 색 막대 (coolwarm · log p5–p95) · AM 만 보기 안내 · Z-profile */
function pressureLegendHtml(info, sLo, sMed, sHi) {
  const esc = jeEscH, fj = netCurrentFmtJ;
  const f3 = v => ((+v >= 0.01 && +v < 1000) ? String(Number((+v).toPrecision(3))) : fj(v));   // 범위 끝 · 중앙값 — 유효 3 자리
  const stops = [0, 0.25, 0.5, 0.75, 1.0].map(v => '#' + coolwarmColor(v).toString(16).padStart(6, '0'));
  const rule = info.rule === 'compressive'
    ? ('압축 접촉만 — 당김 (접착) 접촉 ' + info.nAttr + ' 행 · 부호 판정 불가 ' + info.nUnknown + ' 행 · 겹침 없음 (δ ≤ 0 · 면적 0 · 힘 0) '
       + info.nNoOverlap + ' 행을 범위에서 뺐다 (옛 계산 (당김 포함) 이 더 컸던 입자 ' + info.nLegacyHigher + ' 개)')
    : ('<span style="color:#fbbf24">⚠ 당김 (접착) 접촉 포함 — 옛 계산 (3D 데이터에 입자 하중 자료 load_view 없음 · webapp/app.py 발사 뒤 패치 전) · '
       + '10⁴ MPa 넘는 값은 당김 접촉 (δ ≈ 0 면적)</span>');
  return '<b title="' + esc(pressureViewTip()) + '">Max contact pressure (|Fn|/A · MPa · log)</b>'
    + '<div style="color:#9ca3af;font-size:11px">' + rule + '</div>'
    + '<div style="margin:6px 0 2px 0;height:10px;border-radius:3px;background:linear-gradient(90deg,' + stops.join(',') + ')"></div>'
    + '<div style="display:flex;justify-content:space-between;font-size:10px;color:#9ca3af">'
    + '<span>' + f3(sLo) + '</span><span>median ≈ ' + f3(sMed) + '</span><span>' + f3(sHi) + '</span></div>'
    + '<div style="color:#9ca3af;font-size:11px">하중이 아니다 — 압축 접촉의 p 는 쌍 유형마다 거의 일정 (≈ k/(2πR*)) · '
    + '하중 (z 차이) 은 View Mode "AM 만 — 입자 응력 (LW)" 로</div>'
    + '<button id="stress-z-modal-btn" class="data-modal-btn"><span class="ico">📊</span><span>Z-profile 데이터</span></button>';
}

/* AM 만 보기의 양 — 'lw' = Love–Weber σ_VM / ⟨σ_VM⟩ (전 입자 · stress_ratio_<상>_lw 와 같은 정의) · 'fn' = 최대 AM–AM 접촉 법선력
 * (µN · 압축 접촉만).  → {ok, map {id: 값}, label, unit, scale: 'log', reason, mpa (LW ⟨σ_VM⟩ MPa)} — 못 쓰면 ok false + 사유 (0 으로 안 칠함). */
function loadViewAmMetric(lv, metric) {
  const am = (lv && lv.am) || {};
  if (!lv || lv.status !== 'OK') return { ok: false, map: {}, label: '', unit: '', scale: 'log', reason: (lv && lv.status) || '입자 하중 자료 없음' };
  if (metric === 'fn') {
    const map = am.fn_max_uN || {};
    const n = Object.keys(map).length;
    return { ok: n > 0, map: map, label: '최대 AM–AM 접촉 법선력 (압축 접촉만)', unit: 'µN', scale: 'log',
             reason: n ? '' : '압축 AM–AM 접촉이 없다' };
  }
  const st = String(am.lw_status || '');
  if (metric === 'lw_p') {                       // ★ 11-02 σ_VM ÷ P_ref — P_ref = 그 침대 그 프레임의 ⟨σzz⟩ 상자 평균 (load_view.p_ref)
    const lab = 'Love–Weber 입자 응력 σ_VM ÷ P_ref';
    if (st !== 'OK') return { ok: false, map: {}, label: lab, unit: '', scale: 'log', reason: st || 'LW 없음' };
    const pr = lwPref(lv);
    if (!pr.ok) return { ok: false, map: {}, label: lab, unit: '', scale: 'log', reason: pr.reason };
    const src = am.lw_vm_MPa || {}, map = {};
    Object.keys(src).forEach(k => { const v = +src[k]; if (Number.isFinite(v)) map[k] = v / pr.mpa; });
    return { ok: true, map: map, label: lab, unit: '', scale: 'log', reason: '', mpa: am.lw_mean_all_MPa, pref: pr.mpa, prefRec: pr.p };
  }
  if (st !== 'OK') return { ok: false, map: {}, label: 'Love–Weber 입자 응력 σ_VM / ⟨σ_VM⟩', unit: '', scale: 'log', reason: st || 'LW 없음' };
  return { ok: true, map: am.lw_ratio || {}, label: 'Love–Weber 입자 응력 σ_VM / ⟨σ_VM⟩ (전 입자)', unit: '', scale: 'log', reason: '',
           mpa: am.lw_mean_all_MPa };
}

/* 색 범위 (log₁₀) — AM 값만 (양수) · 'p5p95' = 가장 가까운 순위 5 · 95 백분위 (Max contact pressure 보기와 같은 규칙) · 'minmax' · 없으면 null */
function amOnlyRange(vals, mode) {
  const v = (vals || []).filter(x => x > 0 && isFinite(x)).sort((a, b) => a - b);
  if (!v.length) return null;
  const pct = p => v[Math.max(0, Math.min(v.length - 1, Math.floor(p * (v.length - 1))))];
  const lo = mode === 'minmax' ? v[0] : pct(0.05), hi = mode === 'minmax' ? v[v.length - 1] : pct(0.95);
  return [Math.log10(lo), Math.log10(hi)];
}

/* 자료가 없을 때 (발사 뒤 패치 전 · 옛 캐시 · 접촉 덤프 없음) — 사유 + 패치 경로 */
function amOnlyMissingHtml(lv) {
  const st = lv && lv.status ? '<br>자료 상태: ' + jeEscH(lv.status) : '';
  return '<b>AM 만 — 입자 응력 (LW) · 최대 AM–AM 힘</b><br><span style="color:#fbbf24">3D 데이터에 입자 하중 자료 (aux.load_view) 가 없다.</span>'
    + st + '<br><span style="color:#9ca3af;font-size:11px">이 자료를 3D 데이터에 싣는 것은 webapp/app.py (194 봉인 파일) 의 일이라 발사 뒤 패치 '
    + 'docs/reviews/webapp_load_view_deferred_20261007.patch 가 들어가야 온다 (계산 = scripts/viewer3d_data.particle_load_view_for_case · 이미 있다 · '
    + '캐시 스키마 14 — 10-08 접촉마다 목록 · 10-07 판 (13) 캐시는 다시 계산).  그 전에는 Max contact pressure 보기 = 옛 계산 (당김 포함).</span>';
}

/* AM 만 범례의 조작 줄 — 양 (lw · lw_p · fn · 접촉마다 AM–AM · AM–SE) · 범위 (+ σ_VM 비 양이면 고정 · lo · hi) · (AM–SE) 상위 N · 범위 기준 ·
 * (lw · fn) 벽 표지.  pre = id 머리 (기본 'amonly' — SE 만 보기는 'seonly' · show.metrics 로 양 목록을 바꾼다 · 11-02) */
function _amOnlyControlsHtml(ui, show, pre) {
  const P = pre || 'amonly';
  const css = 'background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:1px 2px;font-size:11px';
  const sel = (id, cur, opts) => '<select id="' + id + '" style="' + css + '">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('')
    + '</select>';
  const metrics = (show && show.metrics) || [['lw', 'Love–Weber 입자 응력 (σ_VM / ⟨σ_VM⟩)'], ['lw_p', 'Love–Weber 입자 응력 (σ_VM ÷ P_ref)'],
                                              ['fn', '최대 AM–AM 접촉 힘 (µN)'], ['contact', 'AM–AM 접촉마다 (법선력 µN)'],
                                              ['contact_se', 'AM–SE 접촉마다 (법선력 µN)'], ['contact_p', 'AM–AM 접촉마다 (접촉 압력 MPa)'],
                                              ['contact_se_p', 'AM–SE 접촉마다 (접촉 압력 MPa)']];
  const ranges = [['p5p95', '범위 p5–p95'], ['minmax', '범위 최소–최대']].concat(show && show.fixed ? [['fixed', '고정 (모든 케이스 공통)']] : []);
  let h = '<div style="display:flex;flex-wrap:wrap;gap:3px;align-items:center;margin:3px 0">'
    + sel(P + '-metric', ui.metric, metrics)
    + sel(P + '-range', ui.range, ranges);
  if (show && show.fixed && ui.range === 'fixed') h += lwLimInputsHtml(P, lwFixedLim(ui));   // ★ 11-02 고정 lo · hi (선형)
  if (show && show.top) {
    h += sel(P + '-topn', ui.top, AMONLY_CONTACT_OPT.tops.map(n => [n, '상위 ' + n]).concat([['all', '전부 (실은 압축 행)']]));
  }
  if (show && show.basis) {
    h += sel(P + '-basis', _amOnlyBasis(ui), [['drawn', '범위 기준 = 그린 것'], ['all', '범위 기준 = 압축 접촉 전체 (옛)']]);
  }
  if (show && show.wall) {
    h += '<label style="font-size:11px"><input type="checkbox" id="' + P + '-wall"' + (ui.wall ? ' checked' : '')
      + '> 벽 접촉 입자 회색 (범위에서 뺌)</label>';
  }
  return h + '</div>';
}

/* AM 만 범례 — 양 · 범위 · 벽 표지 조작 · 컬러바 · 수 · 한정어.  st = {n, nColored, nWall, nNoValue, lo, hi} ·
 * 접촉마다 (contact · contact_se) 는 amOnlyContactLegendHtml (st = {nCaps, nSkipped, lo, hi}) */
function amOnlyLegendHtml(lv, ui, st) {
  if (amOnlyContactKind(ui.metric)) return amOnlyContactLegendHtml(lv, ui, st);       // 접촉마다 넷 (힘 둘 · 압력 둘)
  const esc = jeEscH, fj = netCurrentFmtJ;
  const f3 = v => ((+v >= 0.01 && +v < 1000) ? String(Number((+v).toPrecision(3))) : fj(v));   // ⟨σ_VM⟩ — 유효 3 자리
  const m = loadViewAmMetric(lv, ui.metric);
  const am = (lv && lv.am) || {};
  const fn = ui.metric === 'fn';
  const pn = ui.metric === 'lw_p';                                // ★ 11-02 σ_VM ÷ P_ref
  const lin = !!(st && st.lin);                                   // ★ 11-02 고정 범위 (선형 · 모든 케이스 공통)
  const L = [];
  L.push('<b>AM 만 — ' + (fn ? '최대 AM–AM 접촉 힘' : 'Love–Weber 입자 응력') + '</b> <span style="color:#9ca3af">(SE 숨김)</span>');
  L.push(_amOnlyControlsHtml(ui, { wall: true, top: false, fixed: lwIsLwMetric(ui.metric) }));
  if (!m.ok) {
    L.push('<span style="color:#fbbf24">⚠ ' + esc(m.label || '') + ' — ' + esc(m.reason) + ' — 칠하지 않는다 (AM 기본색)</span>');
    return L.join('<br>');
  }
  if (st.noRange) {
    L.push('<span style="color:#fbbf24">⚠ 칠할 값이 없다 (범위에 넣을 AM 값 0 개' + (ui.wall ? ' — 벽 접촉 입자를 뺐다' : '') + ') — 칠하지 않는다 (AM 기본색)</span>');
    return L.join('<br>');
  }
  const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  L.push('<div style="margin:3px 0 1px 0;height:9px;border-radius:3px;background:linear-gradient(90deg,' + stops.join(',') + ')"></div>');
  const lo = lin ? st.lo : Math.pow(10, st.lo), hi = lin ? st.hi : Math.pow(10, st.hi);
  const ref = pn ? m.pref : m.mpa;                                // 비의 분모 (MPa) — ⟨σ_VM⟩ 또는 P_ref
  L.push('<b>' + esc(m.label) + '</b>: ' + fj(lo) + ' … ' + fj(hi) + (fn ? ' µN' : (pn ? ' × P_ref' : ' × ⟨σ_VM⟩'))
    + (!fn && ref > 0 ? ' <span style="color:#9ca3af">(' + (pn ? 'P_ref' : '⟨σ_VM⟩') + ' = ' + f3(ref) + ' MPa · 모델 단위 · ' + fj(lo * ref) + ' … '
       + fj(hi * ref) + ' MPa)</span>' : '') + (lin ? ' (jet · 선형)' : ' (jet · log)'));
  if (pn) L.push(lwPrefNote(m));
  L.push(lin ? ('색 범위 = 고정 ' + fj(lo) + ' … ' + fj(hi) + ' (선형 · 모든 케이스 공통 · 양마다 이 브라우저에 저장 — SE 만 보기와 같은 값)'
                + (ui.wall ? ' · 벽 접촉 입자 = 회색' : ''))
             : ('색 범위 = AM 만의 ' + (ui.range === 'minmax' ? '최소–최대' : 'p5–p95') + (ui.wall ? ' (벽 접촉 입자 뺌)' : '')));
  L.push('AM ' + st.n + ' 개 · 칠한 ' + st.nColored + ' · 벽 접촉 ' + st.nWall + ' 개'
    + (ui.wall ? ' = 회색' : ' (칠함' + (fn ? '' : ' — LW 에 벽 힘 없음') + ')') + ' · 값 없음 ' + st.nNoValue + ' 개 (어두운 회색)'
    + (lin ? ' · σ_VM = 0 (접촉 없음) ' + (st.nZero || 0) + ' 개 = 맨 아래 색' : ''));
  if (fn) {
    L.push('<span style="color:#9ca3af;font-size:11px">AM 입자마다 그 입자의 AM–AM 접촉 중 압축 접촉 (δ > 0) 의 |Fn| 최대 · 당김 (접착) · 판정 불가 · δ ≤ 0 은 뺐다 · '
      + '|Fn| × 1e6 / scale = µN (calc_contact_force_distribution · fn_&lt;쌍&gt;_mean 과 같은 환산) · 모델 단위 (덱 축척 환산 — 조성 비교 절대값에 쓰지 않는다)</span>');
  } else if (pn) {                                                // ★ 11-02 — 분모가 P_ref (상 비 stress_ratio 는 ⟨σ_VM⟩ 분모라 여기 적지 않는다)
    L.push('<span style="color:#9ca3af;font-size:11px">Love–Weber (calc_love_weber_stress) — full_metrics stress_ratio_&lt;상&gt;_lw 와 같은 σ_VM · '
      + '분모 = P_ref (그 침대 그 프레임의 축 하중 · ⟨σ_VM⟩ 아님 — 판 압력이 다른 침대끼리 같은 눈금) · 벽 (바닥 · 판) 에 닿은 입자는 벽 힘이 없다 '
      + '(접촉 덤프에 벽 접촉 없음 — 그 값은 불완전) · 응력 기준틀 미인증 (모델 내부 비교)</span>');
  } else {
    const tr = am.lw_type_ratio || {};
    const trs = Object.keys(tr).sort().map(k => esc(k) + ' ' + fj(tr[k])).join(' · ');
    L.push('<span style="color:#9ca3af;font-size:11px">Love–Weber (calc_love_weber_stress) — full_metrics stress_ratio_&lt;상&gt;_lw 와 같은 정의 · 같은 분모 (전 입자 평균)'
      + (trs ? ' · 상 비 ' + trs : '') + ' · 벽 (바닥 · 판) 에 닿은 입자는 벽 힘이 없다 (접촉 덤프에 벽 접촉 없음 — 그 값은 불완전) · 응력 기준틀 미인증 (모델 내부 비교)</span>');
  }
  L.push('<button id="amonly-cbar" class="data-modal-btn" title="이 그림의 색 눈금을 논문용 6× PNG 로">컬러바 ⬇</button>');
  return L.join('<br>');
}

/* 논문용 컬러바 스펙 (영문) — jet · log₁₀ (lo · hi) · 눈금 = netCurrentTicks + netCurrentFmtJ · 접촉마다 = amOnlyContactColorbarSpec (cl) */
function amOnlyColorbarSpec(lv, ui, lo, hi, cl) {
  if (amOnlyContactKind(ui.metric)) {                                                  // 접촉마다 넷 (힘 둘 · 압력 둘)
    return amOnlyContactColorbarSpec(cl || loadViewAmContacts(lv, ui.metric, ui.top), ui, lo, hi);
  }
  const fn = ui.metric === 'fn';
  const pn = ui.metric === 'lw_p';                                // ★ 11-02 σ_VM ÷ P_ref
  const lin = ui.range === 'fixed' && lwIsLwMetric(ui.metric);    // ★ 11-02 고정 범위 (선형) — lo · hi = 값 그대로 (log₁₀ 아님)
  const rng = lin
    ? ('fixed ' + netCurrentFmtJ(lo) + '–' + netCurrentFmtJ(hi) + ', linear, common to all cases' + (ui.wall ? ', wall-touching AM greyed' : ''))
    : ((ui.range === 'minmax' ? 'min–max' : 'p5–p95') + (ui.wall ? ', wall-touching AM greyed and excluded' : ''));
  const pr = pn ? lwPref(lv) : null;
  const pmpa = pr && pr.ok ? ((pr.mpa >= 0.01 && pr.mpa < 1000) ? String(Number(pr.mpa.toPrecision(3))) : netCurrentFmtJ(pr.mpa)) : '—';
  return {
    map: 'jet',
    title: fn ? 'AM only — max AM–AM contact normal force (µN)'
      : (pn ? 'AM only — Love–Weber particle stress σ_VM / P_ref (P_ref = box-average ⟨σzz⟩ = ' + pmpa + ' MPa)'
            : 'AM only — Love–Weber particle stress σ_VM / ⟨σ_VM⟩ (all particles)'),
    ticks: lin ? lwLinTicks(lo, hi) : netCurrentTicks(lo, hi, netCurrentFmtJ),
    sub: 'Colour range = AM particles only (' + rng + ').  '
      + (fn ? 'Per AM particle: max |Fn| over its compressive AM–AM contacts (attractive · δ ≤ 0 excluded) · model units (deck-scaled) — '
              + 'not for absolute comparison.  '
            : (pn ? 'P_ref = axial load of this bed at this frame from the same pair contacts (Σ branch ⊗ force / box volume; force balance — '
                    + 'wall contacts are not in the dump, so it reads a few % below the plate pressure).  Love–Weber (same σ_VM as '
                    + 'stress_ratio_<phase>_lw) · wall forces absent for wall-touching particles · model contact forces.  '
                  : 'Love–Weber (same definition as stress_ratio_<phase>_lw) · wall forces absent for wall-touching particles · model contact forces.  '))
      + (lin ? 'Linear colour scale.' : 'Log colour scale.'),
  };
}

/* AM 만 보기를 떠날 때 (applyViewMode 머리) — 접촉마다 cap 묶음을 치우고 (dispose) · 숨긴 SE 를 SE 체크박스대로 */
function _amOnlyTeardown(state) {
  _amOnlyCapDispose(state);
  if (!state._amOnlyHidSE) return;
  if (state.meshes && state.meshes.SE) {
    const cb = document.querySelector('.viewer-controls input[data-layer="SE"]');
    state.meshes.SE.visible = cb ? cb.checked : true;
  }
  state._amOnlyHidSE = false;
}

function applyAmOnlyView(state) {
  const aux = (state.data && state.data.aux) || {};
  const lv = aux.load_view;
  const ui = state._amOnlyUi || (state._amOnlyUi = { metric: 'lw', range: 'p5p95', wall: true, top: AMONLY_CONTACT_OPT.topDefault,
                                                       basis: AMONLY_CONTACT_OPT.basisDefault });
  if (ui.top === undefined) ui.top = AMONLY_CONTACT_OPT.topDefault;
  if (ui.basis === undefined) ui.basis = AMONLY_CONTACT_OPT.basisDefault;
  ui.lwr = state._lwRange || (state._lwRange = { lim: {}, mode: {} });   // ★ 11-02 고정 범위 — AM 만 · SE 만 보기 공용 (이 화면)
  lwRangeSync(ui);                                           // ★ 11-02 σ_VM 비 양이면 고른 범위 모드 (저장 · 선택 없으면 그대로 = 오늘과 같은 그림)
  _amOnlyCapDispose(state);                                  // 다시 그릴 때 (양 · 범위 · 상위 N 바꿈) 옛 cap 을 치운다
  if (state.meshes && state.meshes.SE) { state.meshes.SE.visible = false; state._amOnlyHidSE = true; }   // SE 숨김 (되돌림 = _amOnlyTeardown)
  const amMeshes = ['AM_P', 'AM_S'].map(t => [t, state.meshes && state.meshes[t]]).filter(x => x[1]);
  const base = () => amMeshes.forEach(([t, m]) => {
    const c = new THREE.Color(COL[t]);
    m.userData.particles.forEach((_, i) => m.setColorAt(i, c));
    m.material.opacity = 1.0; m.material.transparent = false;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  });
  if (!lv || lv.status !== 'OK') { base(); setLegend(state, amOnlyMissingHtml(lv)); return; }
  if (amOnlyContactKind(ui.metric)) {
    // ★ 10-08 접촉마다 — AM 은 기본색 (칠하지 않는다) · 색은 접촉 cap 에만 (Brittle surface 꼴) · AM–AM 과 AM–SE 는 따로 (색 범위 = 그 목록) ·
    //   범위 = 그린 것 (기본 · 상위 N 을 바꾸면 다시 계산) 또는 압축 접촉 전체 (옛 · AM–SE 에서 고름) — 10-08 저녁 1저자 "(1) 권고 사항으로"
    // ★ 11-02 접촉마다 압력 (contact_p · contact_se_p · MPa) — 같은 행 · 같은 cap · 색 = p_MPa · 고정 범위 (선형 · 기본 0 … 800) 를 받는다
    base();
    const cl = loadViewAmContacts(lv, ui.metric, ui.top);
    const cfixed = ui.range === 'fixed' && lwFixedCapable(ui.metric);
    const crng = cl.ok ? (cfixed ? lwFixedLim(ui) : amOnlyContactRange(cl, ui.range, _amOnlyBasis(ui))) : null;
    const cst = { nCaps: 0, nSkipped: 0, lo: crng ? crng[0] : 0, hi: crng ? crng[1] : 1, noRange: cl.ok && !crng };
    if (cfixed) cst.lin = true;
    if (cl.ok && crng) {
      const r = renderAmOnlyContactCaps(state, cl, cst.lo, cst.hi, cfixed);
      cst.nCaps = r.nCaps; cst.nSkipped = r.nSkipped;
    }
    state._amOnlyLast = { lv: lv, ui: ui, st: cst, cl: cl };
    setLegend(state, amOnlyLegendHtml(lv, ui, cst));
    _amOnlyWireLegend(state, ui);
    return;
  }
  const met = loadViewAmMetric(lv, ui.metric);
  const wall = (lv.am && lv.am.wall) || {};
  const val = p => { const v = met.map[p.id]; return v === undefined ? met.map[String(p.id)] : v; };
  const fixed = ui.range === 'fixed' && lwIsLwMetric(ui.metric);   // ★ 11-02 고정 (선형 · 모든 케이스 공통) — lo · hi = lwFixedLim
  const vals = [];
  amMeshes.forEach(([, m]) => m.userData.particles.forEach(p => {
    if (ui.wall && wall[p.id]) return;
    const v = val(p);
    if (v > 0) vals.push(v);
  }));
  const rng = met.ok ? (fixed ? lwFixedLim(ui) : amOnlyRange(vals, ui.range)) : null;
  const st = { n: 0, nColored: 0, nWall: 0, nNoValue: 0, lo: rng ? rng[0] : 0, hi: rng ? rng[1] : 1, noRange: met.ok && !rng };
  if (fixed) { st.lin = true; st.nZero = 0; }
  if (!met.ok || !rng) {
    base();
    amMeshes.forEach(([, m]) => m.userData.particles.forEach(p => { st.n += 1; if (wall[p.id]) st.nWall += 1; }));
  } else {
    const col = new THREE.Color();
    amMeshes.forEach(([, m]) => {
      m.userData.particles.forEach((p, i) => {
        st.n += 1;
        const isWall = !!wall[p.id];
        if (isWall) st.nWall += 1;
        const v = val(p);
        if (ui.wall && isWall) col.setHex(0x9ca3af);
        else if (fixed && lwFin(v)) { col.setHex(jetColor(lwLinT(v, st.lo, st.hi))); st.nColored += 1; if (+v === 0) st.nZero += 1; }   // 선형 — 0 도 값
        else if (!fixed && v > 0) { col.setHex(jetColor(netCurrentT(v, st.lo, st.hi))); st.nColored += 1; }
        else { col.setHex(0x4b5563); st.nNoValue += 1; }
        m.setColorAt(i, col);
      });
      m.material.opacity = 1.0; m.material.transparent = false;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
    });
  }
  state._amOnlyLast = { lv: lv, ui: ui, st: st };
  setLegend(state, amOnlyLegendHtml(lv, ui, st));
  _amOnlyWireLegend(state, ui);
}

/* AM 만 범례 조작 배선 — 양 · 범위 · 벽 표지 · 상위 N · 범위 기준 (AM–SE) · 컬러바 PNG (양 · 상위 N · 기준마다 파일 이름) */
function _amOnlyWireLegend(state, ui) {
  const el = document.getElementById('view-mode-legend');
  if (!el) return;
  const on = (id, ev, fn) => { const x = el.querySelector('#' + id); if (x) x.addEventListener(ev, fn); };
  on('amonly-metric', 'change', ev => { ui.metric = ev.target.value; applyAmOnlyView(state); });
  on('amonly-range', 'change', ev => { ui.range = ev.target.value; lwRangeRemember(ui); applyAmOnlyView(state); });   // ★ 11-02 σ_VM 비 양 = 범위 모드 저장
  on('amonly-lo', 'change', ev => { lwRangeSetLim(ui, ev.target.value, null); applyAmOnlyView(state); });           // ★ 11-02 고정 lo (깨진 입력 = 그대로)
  on('amonly-hi', 'change', ev => { lwRangeSetLim(ui, null, ev.target.value); applyAmOnlyView(state); });           // ★ 11-02 고정 hi
  on('amonly-wall', 'change', ev => { ui.wall = ev.target.checked; applyAmOnlyView(state); });
  on('amonly-topn', 'change', ev => { ui.top = ev.target.value === 'all' ? 'all' : +ev.target.value; applyAmOnlyView(state); });
  on('amonly-basis', 'change', ev => { ui.basis = ev.target.value; applyAmOnlyView(state); });
  on('amonly-cbar', 'click', () => {
    const l = state._amOnlyLast;
    if (!l) return;
    const kd = amOnlyContactKind(l.ui.metric);
    const tail = (kd && kd.se ? '_top' + l.ui.top + '_' + _amOnlyBasis(l.ui) : '') + (l.st && l.st.lin ? '_fixed' : '');   // 고정 = '_fixed'
    exportColorbarPNG(amOnlyColorbarSpec(l.lv, l.ui, l.st.lo, l.st.hi, l.cl), 'colorbar_am_only_' + l.ui.metric + tail + '.png');
  });
}

/* ── 11-02 σ_VM ÷ P_ref · 고정 색 범위 · SE 만 보기 (1저자 11-02 비준) ─────────────────────────────────────────────────────
 * 계기: AM 만 보기의 LW 는 σ_VM / ⟨σ_VM⟩ (그 침대 전 입자 평균) 을 그 침대만의 색 범위 (p5–p95 · 최소–최대 · log) 로 칠해 침대마다 늘
 *   파랑 → 빨강을 다 쓴다 — 침대끼리 색으로 비교할 수 없다 (1저자 "D3 도 파란 게 많다" = 범위의 인공물 · D3 AM σ_VM 55–1050 MPa (19×) ↔
 *   D1 8.9–804 MPa (90×)) · 50kg 침대는 이완 뒤 판 압력도 다르다 (로그 D1 156 · D2 280 · D3 291 MPa).
 * 더한 것: ① 양 'lw_p' = σ_VM ÷ P_ref (P_ref = 그 침대 그 프레임의 ⟨σzz⟩ 상자 평균 = load_view.p_ref · scripts/viewer3d_data._p_ref_block) ·
 *   ② 색 범위 'fixed' (고정 · 모든 케이스 공통 · 선형 · lo · hi · 기본 0 … 3 · 양마다 localStorage — 케이스를 바꿔도 같은 눈금 · 모든 접근 try/catch) ·
 *   ③ View Mode 'se_only' (같은 양 · 같은 고정 범위 · AM 숨김 · 벽 접촉 SE 회색 · 값 = load_view.se).
 * 기존 양 (lw · fn · 접촉마다) · 기본값 (lw · p5p95 · log) · 색 = 그대로 — 저장된 선택이 없으면 오늘과 같은 그림.
 * ⚠ 고정 범위는 σ_VM 비 (lw · lw_p) · 접촉마다 압력 (contact_p · contact_se_p · MPa · 기본 0 … 800 — 같은 묶음 1저자 11-02) 만 — 힘 (µN) 양은
 *   모델 단위라 케이스 공통 눈금을 주지 않는다 (조성 비교 절대값 금지). */
const LW_RANGE_DEFAULT = { lw: [0, 3], lw_p: [0, 3], contact_p: [0, 800], contact_se_p: [0, 800] };   // 접촉 압력 = MPa (같은 묶음 · 1저자 11-02)

/* σ_VM 비 양 — 'lw' (σ_VM / ⟨σ_VM⟩) · 'lw_p' (σ_VM ÷ P_ref) */
function lwIsLwMetric(metric) {
  return metric === 'lw' || metric === 'lw_p';
}

/* 고정 범위 (모든 케이스 공통 · 선형) 를 받는 양 — σ_VM 비 둘 + 접촉마다 압력 둘 (contact_p · contact_se_p · MPa) ·
 * 힘 (µN) 양은 모델 단위라 받지 않는다 (조성 비교 절대값 금지) */
function lwFixedCapable(metric) {
  return lwIsLwMetric(metric) || metric === 'contact_p' || metric === 'contact_se_p';
}

/* 접촉마다 양 갈래 → {se, press} | null — contact (AM–AM 힘) · contact_se (AM–SE 힘) · contact_p (AM–AM 압력) · contact_se_p (AM–SE 압력) */
function amOnlyContactKind(metric) {
  const T = { contact: [false, false], contact_se: [true, false], contact_p: [false, true], contact_se_p: [true, true] };
  if (!Object.prototype.hasOwnProperty.call(T, metric)) return null;
  return { se: T[metric][0], press: T[metric][1] };
}

/* 고정 범위 lo · hi 를 쓸 수 있나 — 유한 수 · hi > lo */
function lwRangeValid(lo, hi) {
  const a = +lo, b = +hi;
  return Number.isFinite(a) && Number.isFinite(b) && b > a;
}

/* localStorage 키 — 양마다 (AM 만 · SE 만 두 보기가 같은 키 = 같은 눈금) */
function lwRangeKey(metric) {
  return 'viewer3d.lw_range.' + String(metric);
}

/* 저장된 범위 선택 → {mode, lo, hi} | null — 저장소 없음 (node · 막힌 브라우저) · 막힘 (throw) · 깨진 값 = null (예외를 밖으로 내지 않는다) ·
 * 모드는 맞는데 lo · hi 가 깨졌으면 그 양의 기본 (0 … 3) */
function lwRangeLoad(metric) {
  let raw = null;
  try { raw = localStorage.getItem(lwRangeKey(metric)); } catch (e) { return null; }
  if (typeof raw !== 'string' || !raw) return null;
  let o = null;
  try { o = JSON.parse(raw); } catch (e) { return null; }
  if (!o || typeof o !== 'object' || ['p5p95', 'minmax', 'fixed'].indexOf(o.mode) < 0) return null;
  const d = LW_RANGE_DEFAULT[metric] || [0, 3];
  return lwRangeValid(o.lo, o.hi) ? { mode: o.mode, lo: +o.lo, hi: +o.hi } : { mode: o.mode, lo: d[0], hi: d[1] };
}

/* 범위 선택 저장 (양마다) → true · 못 쓰면 false (사생활 창 · 막힘 · 저장소 없음 — 이 화면에서만 산다) */
function lwRangeSave(metric, mode, lo, hi) {
  try {
    localStorage.setItem(lwRangeKey(metric), JSON.stringify({ mode: mode, lo: +lo, hi: +hi }));
    return true;
  } catch (e) {
    return false;
  }
}

/* 지금 양의 고정 lo · hi → [lo, hi] — 이 화면에서 고친 값 (ui.lwr.lim · AM 만 · SE 만 공용) → 저장값 → 기본 (0 … 3) */
function lwFixedLim(ui) {
  const m = ui && ui.metric;
  const mine = ui && ui.lwr && ui.lwr.lim ? ui.lwr.lim[m] : null;
  if (mine && lwRangeValid(mine[0], mine[1])) return [+mine[0], +mine[1]];
  const st = lwRangeLoad(m);
  if (st) return [st.lo, st.hi];
  const d = LW_RANGE_DEFAULT[m] || [0, 3];
  return [d[0], d[1]];
}

/* 보기를 그릴 때 — 고정 범위를 받는 양 (lwFixedCapable) 이면 고른 범위 모드를 맞춘다 (이 화면 → 저장값 — 다른 보기 · 다른 케이스에서 고른 것과
 * 같은 눈금 · 없으면 그대로) · 받지 않는 양 (최대 AM–AM 힘 · 접촉마다 힘) 에서 'fixed' 면 p5p95 */
function lwRangeSync(ui) {
  if (!ui) return ui;
  if (lwFixedCapable(ui.metric)) {
    const mine = ui.lwr && ui.lwr.mode ? ui.lwr.mode[ui.metric] : null;
    const st = mine ? null : lwRangeLoad(ui.metric);
    const mode = mine || (st && st.mode);
    if (mode) ui.range = mode;
  } else if (ui.range === 'fixed') {
    ui.range = 'p5p95';
  }
  return ui;
}

/* 범위 모드를 기억 (고정 범위를 받는 양만) — 이 화면 (ui.lwr.mode) + 저장 (모드 · 지금 lo · hi) → 저장했으면 true */
function lwRangeRemember(ui) {
  if (!ui || !lwFixedCapable(ui.metric)) return false;
  if (ui.lwr && ui.lwr.mode) ui.lwr.mode[ui.metric] = ui.range;
  const lim = lwFixedLim(ui);
  return lwRangeSave(ui.metric, ui.range, lim[0], lim[1]);
}

/* 고정 lo · hi 입력 (null = 그대로) → 쓸 수 있으면 (유한 · hi > lo · 빈칸 아님) 이 화면 값 · 저장 → true · 아니면 아무것도 안 바꾸고 false */
function lwRangeSetLim(ui, lo, hi) {
  if (!ui || !lwFixedCapable(ui.metric)) return false;
  const num = x => ((x === null || x === undefined) ? null : (String(x).trim() === '' ? NaN : +x));
  const cur = lwFixedLim(ui);
  const a = num(lo), b = num(hi);
  const nlo = a === null ? cur[0] : a, nhi = b === null ? cur[1] : b;
  if (!lwRangeValid(nlo, nhi)) return false;
  if (ui.lwr && ui.lwr.lim) ui.lwr.lim[ui.metric] = [nlo, nhi];
  if (ui.lwr && ui.lwr.mode) ui.lwr.mode[ui.metric] = ui.range;
  lwRangeSave(ui.metric, ui.range, nlo, nhi);
  return true;
}

/* 값이 있나 — 유한 수 (0 포함) · undefined · null · 빈 문자열 · NaN = 없음 */
function lwFin(v) {
  return v !== undefined && v !== null && v !== '' && Number.isFinite(+v);
}

/* 선형 색 축 t ∈ [0, 1] = (v − lo) / (hi − lo) — 범위 밖은 자른다 · 범위가 한 점이면 1 · 비유한 = 0 */
function lwLinT(v, lo, hi) {
  const x = +v;
  if (!Number.isFinite(x)) return 0;
  const span = hi - lo;
  if (!(span > 0)) return 1;
  return Math.max(0, Math.min(1, (x - lo) / span));
}

/* 선형 컬러바 눈금 — 양 끝 (lo · hi) + 안쪽 1 · 2 · 5 × 10^k 간격 (간격 ≈ 폭 / 4 — 눈금 4–6 개 · 7–8 개는 많다) · 끝에서 0.12 이상 */
function lwLinTicks(lo, hi) {
  if (!(Number.isFinite(lo) && Number.isFinite(hi) && hi > lo)) return [];
  const span = hi - lo;
  const raw = span / 4;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const n = raw / mag;
  const step = (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * mag;
  const out = [{ p: 0, label: netCurrentFmtJ(lo) }];
  for (let k = Math.ceil(lo / step - 1e-9); k * step < hi - 1e-9 * span; k++) {
    const v = Number((k * step).toPrecision(12));
    const p = (v - lo) / span;
    if (p >= 0.12 && p <= 0.88) out.push({ p: p, label: netCurrentFmtJ(v) });
  }
  out.push({ p: 1, label: netCurrentFmtJ(hi) });
  return out;
}

/* P_ref — 그 침대 그 프레임의 ⟨σzz⟩ 상자 평균 (load_view.p_ref · 서버 = scripts/viewer3d_data._p_ref_block) → {ok, mpa, reason, p} ·
 * 옛 캐시 (p_ref 없음) · NOT_COMPUTED · UNDEFINED (인장) = ok false + 사유 (0 · 음수로 나누지 않는다) */
function lwPref(lv) {
  const p = lv && lv.p_ref;
  if (!p) return { ok: false, mpa: null, reason: '3D 데이터에 P_ref 가 없다 (옛 캐시 — 3D 데이터 캐시 스키마 15 로 다시 계산하면 온다)', p: null };
  const v = +p.MPa;
  if (String(p.status) !== 'OK' || !(v > 0) || !Number.isFinite(v)) return { ok: false, mpa: null, reason: String(p.status || 'P_ref 없음'), p: p };
  return { ok: true, mpa: v, reason: '', p: p };
}

/* P_ref 범례 줄 (AM 만 · SE 만 공용) — m = 양 결과 (pref · prefRec) · 정의 · MPa · 한정어 (툴팁 = 서버 규칙 문구) */
function lwPrefNote(m) {
  const esc = jeEscH;
  const f3 = v => ((+v >= 0.01 && +v < 1000) ? String(Number((+v).toPrecision(3))) : netCurrentFmtJ(v));
  const rec = (m && m.prefRec) || {};
  const box = rec.box_source && rec.box_source !== 'input_params'
    ? ' · <span style="color:#fbbf24">⚠ 상자 = ' + esc(rec.box_source) + ' (input_params 없음 — 기본 0.05 가정)</span>' : '';
  return '<span title="' + esc(rec.rule || '') + '">P_ref = ⟨σzz⟩ 상자 평균 = 판 압력 (힘 평형 · 벽 접촉 항 제외) = <b>' + f3(m && m.pref) + ' MPa</b></span>'
    + '<span style="color:#9ca3af;font-size:11px"> — 그 침대 그 프레임의 축 하중 (Σ 접촉 branch ⊗ 힘 ÷ 상자 x · y × 판 높이) · 바닥 · 판 접촉 힘은 '
    + '덤프에 없어 판 압력과 몇 % 다르다 (50kg 끝 상태: 로그 판 압력의 0.97–0.98 배)' + box + '</span>';
}

/* 고정 범위 lo · hi 입력 (선형) — id = <pre>-lo · <pre>-hi */
function lwLimInputsHtml(pre, lim) {
  const css = 'width:52px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:1px 2px;font-size:11px';
  const v = x => String(Number((+x).toPrecision(6)));
  return '<span style="font-size:11px">lo <input type="number" step="any" id="' + pre + '-lo" value="' + v(lim[0]) + '" style="' + css + '"> '
    + 'hi <input type="number" step="any" id="' + pre + '-hi" value="' + v(lim[1]) + '" style="' + css + '"> (선형)</span>';
}

/* SE 값 펼치기 — load_view.se (id_runs [시작, 개수] · lw_vm_MPa 유효 4 자리 · 같은 순서) → {ok, map (Map id → σ_VM MPa), n, reason} ·
 * 옛 캐시 (se 없음) · LW 미계산 · 구간 ↔ 값 수 어긋남 · 겹친 id = ok false + 사유 */
function seLwExpand(se) {
  const fail = r => ({ ok: false, map: new Map(), n: 0, reason: r });
  if (!se) return fail('3D 데이터에 SE 입자 응력이 없다 (옛 캐시 — 3D 데이터 캐시 스키마 15 로 다시 계산하면 온다)');
  const st = String(se.lw_status || '');
  if (st !== 'OK') return fail(st || 'LW 없음');
  const runs = Array.isArray(se.id_runs) ? se.id_runs : [];
  const v = Array.isArray(se.lw_vm_MPa) ? se.lw_vm_MPa : [];
  const map = new Map();
  let j = 0;
  for (let r = 0; r < runs.length; r++) {
    const a = +(runs[r] || [])[0], c = +(runs[r] || [])[1];
    if (!Number.isInteger(a) || !Number.isInteger(c) || c < 1 || j + c > v.length) {
      return fail('SE id 구간이 깨졌다 (구간 ' + r + ' · 값 ' + v.length + ' 개)');
    }
    for (let k = 0; k < c; k++) map.set(a + k, +v[j + k]);
    j += c;
  }
  if (j !== v.length) return fail('SE id 구간의 수 ' + j + ' ≠ 값 수 ' + v.length);
  if (map.size !== j) return fail('SE id 구간이 겹친다 (' + (j - map.size) + ' 개)');
  return { ok: true, map: map, n: j, reason: '' };
}

/* SE 벽 표지 → Set (바닥 ∪ 판) — calc_love_weber_stress 의 벽 규칙 · 판 표지는 mesh 판일 때만 */
function seWallSet(se) {
  const w = (se && se.wall) || {};
  const out = new Set();
  [w.floor, w.plate].forEach(a => { if (Array.isArray(a)) a.forEach(i => out.add(+i)); });
  return out;
}

/* SE 만 보기의 양 — 'lw_p' = σ_VM ÷ P_ref · 'lw' = σ_VM / ⟨σ_VM⟩ (전 입자 — AM 만 보기와 같은 분모 lw_mean_all_MPa) →
 * {ok, map (Map id → 값), label, reason, mpa, pref, prefRec, n} — 못 쓰면 ok false + 사유 (0 으로 칠하지 않는다) · ex = seLwExpand 결과 (다시 펼치지 않게) */
function loadViewSeMetric(lv, metric, ex) {
  const pn = metric === 'lw_p';
  const label = pn ? 'Love–Weber 입자 응력 σ_VM ÷ P_ref' : 'Love–Weber 입자 응력 σ_VM / ⟨σ_VM⟩ (전 입자)';
  const fail = r => ({ ok: false, map: new Map(), label: label, reason: r, n: 0 });
  if (!lv || lv.status !== 'OK') return fail((lv && lv.status) || '입자 하중 자료 없음');
  const e = ex || seLwExpand(lv.se);
  if (!e.ok) return fail(e.reason);
  const am = lv.am || {};
  const mpa = +((lv.se && lv.se.lw_mean_all_MPa != null) ? lv.se.lw_mean_all_MPa : am.lw_mean_all_MPa);
  let den = null, pr = null;
  if (pn) {
    pr = lwPref(lv);
    if (!pr.ok) return fail(pr.reason);
    den = pr.mpa;
  } else {
    if (!(mpa > 0)) return fail('⟨σ_VM⟩ 없음');
    den = mpa;
  }
  const map = new Map();
  e.map.forEach((v, k) => map.set(k, v / den));
  return { ok: true, map: map, label: label, reason: '', mpa: mpa, pref: pr ? pr.mpa : null, prefRec: pr ? pr.p : null, n: e.n };
}

/* SE 만 칠하기 — AM 숨김 (되돌림 = applyViewMode 머리의 AM 체크박스 되돌림) · SE 보이기 · 불투명 · 색 = 고른 양 (jet · 고정 = 선형 · 그 밖 = log) ·
 * 벽 접촉 SE 회색 (범위에서 뺌) · 기본 = σ_VM ÷ P_ref · 고정 (저장된 선택이 있으면 그것 — AM 만 보기와 같은 값) */
function applySeOnlyView(state) {
  const aux = (state.data && state.data.aux) || {};
  const lv = aux.load_view;
  const ui = state._seOnlyUi || (state._seOnlyUi = { metric: 'lw_p', range: 'fixed', wall: true });
  if (!lwIsLwMetric(ui.metric)) ui.metric = 'lw_p';
  ui.lwr = state._lwRange || (state._lwRange = { lim: {}, mode: {} });
  lwRangeSync(ui);
  ['AM_P', 'AM_S'].forEach(t => { const m = state.meshes && state.meshes[t]; if (m) m.visible = false; });
  state._seOnlyOn = true;
  const se = state.meshes && state.meshes.SE;
  if (!se) { setLegend(state, seOnlyMissingHtml(lv, '이 케이스에 SE 입자가 없다')); return; }
  se.visible = true;
  se.material.opacity = 1.0;
  se.material.transparent = false;
  const base = () => {
    const c = new THREE.Color(COL.SE);
    se.userData.particles.forEach((_, i) => se.setColorAt(i, c));
    if (se.instanceColor) se.instanceColor.needsUpdate = true;
  };
  if (!lv || lv.status !== 'OK') { base(); setLegend(state, seOnlyMissingHtml(lv)); return; }
  const c0 = state._seOnlyCache;
  const ex = (c0 && c0.src === lv.se) ? c0.ex : seLwExpand(lv.se);         // 펼친 SE 값 (양 · 범위를 바꿀 때 다시 펼치지 않는다)
  state._seOnlyCache = { src: lv.se, ex: ex };
  const met = loadViewSeMetric(lv, ui.metric, ex);
  const wall = seWallSet(lv.se);
  const fixed = ui.range === 'fixed';
  const vals = [];
  if (met.ok) {
    se.userData.particles.forEach(p => {
      if (ui.wall && wall.has(+p.id)) return;
      const v = met.map.get(+p.id);
      if (v > 0) vals.push(v);
    });
  }
  const rng = met.ok ? (fixed ? lwFixedLim(ui) : amOnlyRange(vals, ui.range)) : null;
  const st = { n: 0, nColored: 0, nWall: 0, nNoValue: 0, lo: rng ? rng[0] : 0, hi: rng ? rng[1] : 1, noRange: met.ok && !rng };
  if (fixed) { st.lin = true; st.nZero = 0; }
  if (!met.ok || !rng) {
    base();
    se.userData.particles.forEach(p => { st.n += 1; if (wall.has(+p.id)) st.nWall += 1; });
  } else {
    const col = new THREE.Color();
    se.userData.particles.forEach((p, i) => {
      st.n += 1;
      const isWall = wall.has(+p.id);
      if (isWall) st.nWall += 1;
      const v = met.map.get(+p.id);
      if (ui.wall && isWall) col.setHex(0x9ca3af);
      else if (fixed && lwFin(v)) { col.setHex(jetColor(lwLinT(v, st.lo, st.hi))); st.nColored += 1; if (+v === 0) st.nZero += 1; }
      else if (!fixed && v > 0) { col.setHex(jetColor(netCurrentT(v, st.lo, st.hi))); st.nColored += 1; }
      else { col.setHex(0x4b5563); st.nNoValue += 1; }
      se.setColorAt(i, col);
    });
    if (se.instanceColor) se.instanceColor.needsUpdate = true;
  }
  state._seOnlyLast = { lv: lv, ui: ui, st: st };
  setLegend(state, seOnlyLegendHtml(lv, ui, st, ex));
  _seOnlyWireLegend(state, ui);
}

/* SE 만 보기를 떠날 때 (applyViewMode 머리) — SE 를 체크박스대로 보이고 반투명 (OPA.SE) · 기본색 · AM 보이기는 머리의 AM 되돌림이 맡는다 */
function _seOnlyTeardown(state) {
  if (!state || !state._seOnlyOn) return;
  state._seOnlyOn = false;
  const se = state.meshes && state.meshes.SE;
  if (!se) return;
  const cb = document.querySelector('.viewer-controls input[data-layer="SE"]');
  se.visible = cb ? cb.checked : true;
  se.material.opacity = OPA.SE;
  se.material.transparent = true;
  const c = new THREE.Color(COL.SE);
  se.userData.particles.forEach((_, i) => se.setColorAt(i, c));
  if (se.instanceColor) se.instanceColor.needsUpdate = true;
}

/* SE 만 — 자료 없음 (옛 캐시 · 접촉 덤프 없음) 안내 */
function seOnlyMissingHtml(lv, why) {
  const st = lv && lv.status ? '<br>자료 상태: ' + jeEscH(lv.status) : '';
  return '<b>SE 만 — Love–Weber 입자 응력</b> <span style="color:#9ca3af">(AM 숨김)</span><br><span style="color:#fbbf24">'
    + jeEscH(why || '3D 데이터에 입자 하중 자료 (aux.load_view) 가 없다') + '</span>' + st
    + '<br><span style="color:#9ca3af;font-size:11px">SE 입자 응력 · P_ref 는 3D 데이터 캐시 스키마 15 (11-02) 부터 온다 — 옛 캐시는 페이지를 새로 열면 '
    + '다시 계산한다 · 접촉 덤프가 없는 케이스 (atoms-only) 는 값이 없다.</span>';
}

/* SE 만 범례 — 양 · 범위 (고정 · lo · hi) · 벽 표지 조작 · 컬러바 · P_ref · 수 · 한정어.  st = {n, nColored, nWall, nNoValue, lo, hi, lin, nZero} */
function seOnlyLegendHtml(lv, ui, st, ex) {
  const esc = jeEscH, fj = netCurrentFmtJ;
  const f3 = v => ((+v >= 0.01 && +v < 1000) ? String(Number((+v).toPrecision(3))) : fj(v));
  const m = loadViewSeMetric(lv, ui.metric, ex);
  const pn = ui.metric === 'lw_p';
  const lin = !!(st && st.lin);
  const L = [];
  L.push('<b>SE 만 — Love–Weber 입자 응력</b> <span style="color:#9ca3af">(AM 숨김)</span>');
  L.push(_amOnlyControlsHtml(ui, { wall: true, top: false, fixed: true,
                                   metrics: [['lw_p', 'Love–Weber 입자 응력 (σ_VM ÷ P_ref)'], ['lw', 'Love–Weber 입자 응력 (σ_VM / ⟨σ_VM⟩)']] }, 'seonly'));
  if (!m.ok) {
    L.push('<span style="color:#fbbf24">⚠ ' + esc(m.label || '') + ' — ' + esc(m.reason) + ' — 칠하지 않는다 (SE 기본색)</span>');
    return L.join('<br>');
  }
  if (st.noRange) {
    L.push('<span style="color:#fbbf24">⚠ 칠할 값이 없다 (범위에 넣을 SE 값 0 개' + (ui.wall ? ' — 벽 접촉 입자를 뺐다' : '') + ') — 칠하지 않는다 (SE 기본색)</span>');
    return L.join('<br>');
  }
  const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  L.push('<div style="margin:3px 0 1px 0;height:9px;border-radius:3px;background:linear-gradient(90deg,' + stops.join(',') + ')"></div>');
  const lo = lin ? st.lo : Math.pow(10, st.lo), hi = lin ? st.hi : Math.pow(10, st.hi);
  const ref = pn ? m.pref : m.mpa;
  L.push('<b>' + esc(m.label) + '</b>: ' + fj(lo) + ' … ' + fj(hi) + (pn ? ' × P_ref' : ' × ⟨σ_VM⟩')
    + (ref > 0 ? ' <span style="color:#9ca3af">(' + (pn ? 'P_ref' : '⟨σ_VM⟩') + ' = ' + f3(ref) + ' MPa · 모델 단위 · ' + fj(lo * ref) + ' … '
       + fj(hi * ref) + ' MPa)</span>' : '') + (lin ? ' (jet · 선형)' : ' (jet · log)'));
  if (pn) L.push(lwPrefNote(m));
  L.push(lin ? ('색 범위 = 고정 ' + fj(lo) + ' … ' + fj(hi) + ' (선형 · 모든 케이스 공통 · AM 만 보기와 같은 값 · 양마다 이 브라우저에 저장)'
                + (ui.wall ? ' · 벽 접촉 입자 = 회색' : ''))
             : ('색 범위 = SE 만의 ' + (ui.range === 'minmax' ? '최소–최대' : 'p5–p95') + (ui.wall ? ' (벽 접촉 입자 뺌)' : '')));
  L.push('SE ' + st.n + ' 개 · 칠한 ' + st.nColored + ' · 벽 접촉 ' + st.nWall + ' 개' + (ui.wall ? ' = 회색' : ' (칠함 — LW 에 벽 힘 없음)')
    + ' · 값 없음 ' + st.nNoValue + ' 개 (어두운 회색' + (lin ? '' : ' — σ_VM = 0 (접촉 없음) 포함 · log') + ')'
    + (lin ? ' · σ_VM = 0 (접촉 없음) ' + (st.nZero || 0) + ' 개 = 맨 아래 색' : ''));
  L.push('<span style="color:#9ca3af;font-size:11px">Love–Weber (calc_love_weber_stress) — AM 만 보기와 같은 함수 · σ_VM / ⟨σ_VM⟩ 의 분모 = 전 입자 평균 (AM 만 보기와 같다) · '
    + 'SE 값 = 유효 4 자리 · 벽 (바닥 · 판) 에 닿은 입자는 벽 힘이 없다 (접촉 덤프에 벽 접촉 없음 — 그 값은 불완전) · 응력 기준틀 미인증 (모델 내부 비교)</span>');
  L.push('<button id="seonly-cbar" class="data-modal-btn" title="이 그림의 색 눈금을 논문용 6× PNG 로">컬러바 ⬇</button>');
  return L.join('<br>');
}

/* SE 만 논문용 컬러바 스펙 (영문) — jet · 고정 = 선형 눈금 (lwLinTicks) · 그 밖 = log₁₀ (netCurrentTicks) */
function seOnlyColorbarSpec(lv, ui, lo, hi) {
  const pn = ui.metric === 'lw_p';
  const lin = ui.range === 'fixed';
  const pr = lwPref(lv);
  const pmpa = pr.ok ? ((pr.mpa >= 0.01 && pr.mpa < 1000) ? String(Number(pr.mpa.toPrecision(3))) : netCurrentFmtJ(pr.mpa)) : '—';
  const rng = lin
    ? ('fixed ' + netCurrentFmtJ(lo) + '–' + netCurrentFmtJ(hi) + ', linear, common to all cases and the same as the AM-only view'
       + (ui.wall ? ', wall-touching SE greyed' : ''))
    : ('SE particles only, ' + (ui.range === 'minmax' ? 'min–max' : 'p5–p95') + (ui.wall ? ', wall-touching SE greyed and excluded' : ''));
  return {
    map: 'jet',
    title: pn ? 'SE only — Love–Weber particle stress σ_VM / P_ref (P_ref = box-average ⟨σzz⟩ = ' + pmpa + ' MPa)'
              : 'SE only — Love–Weber particle stress σ_VM / ⟨σ_VM⟩ (all particles)',
    ticks: lin ? lwLinTicks(lo, hi) : netCurrentTicks(lo, hi, netCurrentFmtJ),
    sub: 'Colour range = ' + rng + '.  '
      + (pn ? 'P_ref = axial load of this bed at this frame from the same pair contacts (Σ branch ⊗ force / box volume; force balance — '
              + 'wall contacts are not in the dump, so it reads a few % below the plate pressure).  ' : '')
      + 'Love–Weber (same function as the AM-only view; SE values to 4 significant digits) · wall forces absent for wall-touching particles · '
      + 'model contact forces.  ' + (lin ? 'Linear colour scale.' : 'Log colour scale.'),
  };
}

/* SE 만 범례 조작 배선 — 양 · 범위 (σ_VM 비 = 저장) · lo · hi · 벽 표지 · 컬러바 PNG (양 · 고정마다 파일 이름) */
function _seOnlyWireLegend(state, ui) {
  const el = document.getElementById('view-mode-legend');
  if (!el) return;
  const on = (id, ev, fn) => { const x = el.querySelector('#' + id); if (x) x.addEventListener(ev, fn); };
  on('seonly-metric', 'change', ev => { ui.metric = ev.target.value; applySeOnlyView(state); });
  on('seonly-range', 'change', ev => { ui.range = ev.target.value; lwRangeRemember(ui); applySeOnlyView(state); });
  on('seonly-lo', 'change', ev => { lwRangeSetLim(ui, ev.target.value, null); applySeOnlyView(state); });
  on('seonly-hi', 'change', ev => { lwRangeSetLim(ui, null, ev.target.value); applySeOnlyView(state); });
  on('seonly-wall', 'change', ev => { ui.wall = ev.target.checked; applySeOnlyView(state); });
  on('seonly-cbar', 'click', () => {
    const l = state._seOnlyLast;
    if (!l) return;
    exportColorbarPNG(seOnlyColorbarSpec(l.lv, l.ui, l.st.lo, l.st.hi), 'colorbar_se_only_' + l.ui.metric + (l.st && l.st.lin ? '_fixed' : '') + '.png');
  });
}

/* ── AM 만 — 접촉마다 (10-08 · 1저자 *"그 버전도 좋을거 같은데"* · *"ㄱㄱ해봐"*) ─────────────────────────────────────────
 * 'contact'    = AM–AM 접촉마다 (load_view.am.contacts) — 접촉 하나에 cap 둘 (두 AM 표면 · id1 은 u · id2 는 −u).
 * 'contact_se' = AM–SE 접촉마다 (load_view.am.contacts_se · id1 = AM) — cap 하나 (AM 표면에만 · SE 는 숨김) · 상위 N (|Fn| 큰 순).
 * 그리는 꼴 = Brittle Hotspots (surface gradient) 의 cap — 입자 구와 같은 중심 · 반경 × 1.005 의 구 단면 · 상대 입자 쪽 (서버 u = 접촉점 쪽)
 *   · 크기 고정 (반각 20° = Brittle microcrack cap) — 위치 표지이지 접촉 면적이 아니다.  AM 은 기본색 (AM_P 거의 검정 · AM_S 회색) ·
 *   색 = 그 접촉의 압축 |Fn| (µN · log · jet).  두 양은 한 색 눈금에 섞지 않는다.  색 범위 (10-08 저녁 1저자 "(1) 권고 사항으로") =
 *   그린 것 (기본 · 상위 N · '전부' = 실은 압축 행) 의 p5–p95 · 최소–최대 — AM–SE 에서는 옛 '압축 접촉 전체 기준' (서버 q_uN · 상위 N
 *   · 실은 행 상한과 무관) 을 고를 수 있다 (실은 행이 상한 30000 으로 잘린 ps45 에서는 그 기준이 그린 접촉을 눈금 위끝에 몰았다 — "거의
 *   빨강").  AM–AM 은 상위 N 없이 압축 전부를 그려서 두 기준이 같은 값이다.  당김 (접착) · 그 밖 (δ ≤ 0 · 면적 0 · 힘 0) 은 칠하지 않고 센다.
 * ⚠ 모델 접촉력 (덱 축척 환산 — 조성 비교 절대값에 쓰지 않는다) · 하중 분담이 아니다. */
const AMONLY_CONTACT_OPT = {
  tops: [500, 1000, 2000, 5000, 10000, 20000],      // AM–SE 상위 N — 전류 흐름 보기 (NETCUR_TOPS) 와 같은 목록 + '전부' (실은 압축 행)
  topDefault: 5000,                                 // real14 상위 5000 = AM–SE 압축 힘의 52 % · cap 5000 개 = 브라우저가 가볍다
  halfAngleDeg: 20,                                 // Brittle surface microcrack cap 과 같은 반각 (π/9)
  basisDefault: 'drawn',                            // 색 범위 기준 — 그린 것 (10-08 저녁 1저자 "(1) 권고 사항으로") · 'all' = 압축 접촉 전체 (옛)
};

/* 색 범위 기준 — AM–SE 만 고른다 ('drawn' 기본 · 'all' = 옛 압축 접촉 전체) · AM–AM 은 늘 'drawn' (= 압축 전부 → 두 기준 같은 값) */
function _amOnlyBasis(ui) {
  return (ui && (ui.metric === 'contact_se' || ui.metric === 'contact_se_p') && ui.basis === 'all') ? 'all' : 'drawn';   // ★ 11-02 AM–SE 압력도
}

/* 접촉마다 목록 (순수 함수 · node 시험) → {ok, reason, pair, capsPerContact (AM–AM 2 · AM–SE 1), rows [{a (host AM), b, f (µN), u [x, y, z]}]
 *   (그릴 압축 행 · |Fn| 큰 순 · AM–SE = 상위 top — 'all' 이면 실은 압축 행 전부 · AM–AM = top 을 받지 않고 늘 실은 압축 행 전부 —
 *   10-08 저녁 고침: 옛 판은 AM–SE 기본 상위 5000 을 AM–AM 에도 써서 ps45 0:10 (AM–AM 8970) 을 조용히 잘랐다),
 *   nDrawn, nComp (전체 압축), nCompSent (실은 압축), fSent (실은 압축 |Fn|),
 *   nTension, nOther, nTotal, nSent, truncated, compComplete, share (그린 Σ|Fn| / 전체 압축 Σ|Fn|), q (서버 백분위 µN), cap} */
function loadViewAmContacts(lv, metric, top) {
  const kd = amOnlyContactKind(metric);                // ★ 11-02 — 압력 둘 (contact_p · contact_se_p) 도 같은 목록 · 같은 행 (색 값만 p_MPa)
  const se = !!(kd && kd.se), press = !!(kd && kd.press);
  const pair = se ? 'AM–SE' : 'AM–AM';
  const fail = reason => ({ ok: false, reason: reason, pair: pair, capsPerContact: se ? 1 : 2, rows: [], nDrawn: 0, nComp: 0, nCompSent: 0,
                            fSent: [], nTension: 0, nOther: 0, nTotal: 0, nSent: 0, truncated: false, compComplete: false, share: null,
                            q: null, cap: null, press: press });
  if (!kd) return fail('접촉마다 양이 아니다');
  if (!lv || lv.status !== 'OK') return fail((lv && lv.status) || '입자 하중 자료 없음');
  const c = (lv.am || {})[se ? 'contacts_se' : 'contacts'];
  if (!c || !Array.isArray(c.rows) || !Array.isArray(c.fields)) {
    return fail('3D 데이터에 ' + pair + ' 접촉마다 목록이 없다 — 옛 캐시 (10-07 판 패치 · 캐시 스키마 13) — 새 발사 뒤 패치 (캐시 스키마 14) 를 '
                + '적용하면 다시 계산한다 · 칠하지 않는다');
  }
  const k = n => c.fields.indexOf(n);
  const i1 = k('id1'), i2 = k('id2'), iF = k('fn_uN'), iG = k('flag'), ix = k('ux'), iy = k('uy'), iz = k('uz'), iP = k('p_MPa');
  if (press && iP < 0) {
    return fail('3D 데이터의 ' + pair + ' 접촉마다 목록에 접촉 압력 열 (p_MPa) 이 없다 — 옛 캐시 (스키마 14) — 페이지를 새로 열면 캐시 스키마 15 로 '
                + '다시 계산한다 · 칠하지 않는다');
  }
  const comp = c.rows.filter(r => r[iG] === 1 && r[iF] > 0 && (!press || r[iP] > 0));   // 서버가 압축 (|Fn| 큰 순) 을 먼저 실었다
  const lim = (se && top !== 'all' && +top > 0) ? Math.min(comp.length, Math.floor(+top)) : comp.length;
  const rows = comp.slice(0, lim).map(r => (press
    ? { a: r[i1], b: r[i2], f: r[iP], u: [r[ix], r[iy], r[iz]], fn: r[iF], p: r[iP] }      // 색 값 f = 접촉 압력 (MPa) · fn = |Fn| µN
    : { a: r[i1], b: r[i2], f: r[iF], u: [r[ix], r[iy], r[iz]] }));
  let sDrawn = 0;
  rows.forEach(r => { sDrawn += press ? r.fn : r.f; });                                     // 힘 몫 = 그린 Σ|Fn| / 압축 전체 Σ|Fn| (두 양 같다)
  const sAll = +c.sum_fn_compressive_uN;
  return { ok: true, reason: '', pair: pair, capsPerContact: se ? 1 : 2, rows: rows, nDrawn: rows.length,
           nComp: +c.n_compressive || 0, nCompSent: comp.length, fSent: comp.map(r => (press ? r[iP] : r[iF])),
           nTension: +c.n_tension || 0, nOther: +c.n_other || 0, nTotal: +c.n_total || 0, nSent: c.rows.length,
           truncated: !!c.truncated, compComplete: !!c.compressive_complete, share: sAll > 0 ? sDrawn / sAll : null,
           q: press ? (c.p_MPa_stats || null) : (c.q_uN || null), cap: c.cap, press: press };
}

/* 색 범위 (log₁₀) — basis (10-08 저녁 · 1저자 "(1) 권고 사항으로"):
 *   'drawn' (기본) = 실제로 그린 접촉 (상위 N · '전부' = 실은 압축 행) 의 가장 가까운 순위 (amOnlyRange) — 상위 N 을 바꾸면 다시 계산 ·
 *   'all' (옛) = 그 목록의 압축 접촉 전체 (서버 q_uN · 가장 가까운 순위 · 상위 N 과 무관 · 서버 백분위가 없으면 실은 압축 행).
 *   실은 행이 상한으로 잘린 침대 (ps45 AM–SE = 압축 0.9–1.9 ×10⁵ 중 30000) 에서 'all' 은 그린 접촉을 눈금 위끝에 몬다.
 *   AM–AM 은 압축 전부를 그려서 두 기준이 같은 값이다 (서버 q = 같은 행의 같은 순위 · 유효 6 자리 반올림은 순서를 바꾸지 않는다). */
function amOnlyContactRange(cl, mode, basis) {
  if (!cl || !cl.ok) return null;
  if (basis !== 'all') return amOnlyRange(cl.rows.map(r => r.f), mode);
  const q = cl.q;
  if (q && q.min > 0 && q.max > 0 && q.p5 > 0 && q.p95 > 0) {
    return mode === 'minmax' ? [Math.log10(q.min), Math.log10(q.max)] : [Math.log10(q.p5), Math.log10(q.p95)];
  }
  return amOnlyRange(cl.fSent || [], mode);
}

/* 접촉마다 범례 — st = {nCaps, nSkipped, lo, hi, noRange} */
function amOnlyContactLegendHtml(lv, ui, st) {
  const esc = jeEscH, fj = netCurrentFmtJ;
  const kd = amOnlyContactKind(ui.metric) || { se: false, press: false };
  const se = kd.se, press = kd.press;                 // ★ 11-02 press = 접촉 압력 (MPa) 양
  const lin = !!(st && st.lin);                       // ★ 11-02 고정 범위 (선형 · 압력 양만)
  const f4 = v => ((+v >= 0.01 && +v < 1e5) ? String(Number((+v).toPrecision(4))) : fj(v));   // 압력 평균 · 중앙 — 유효 4 자리
  const basis = _amOnlyBasis(ui);
  const cl = loadViewAmContacts(lv, ui.metric, ui.top);
  const L = [];
  L.push('<b>AM 만 — ' + cl.pair + ' 접촉마다 (' + (press ? '접촉 압력 |Fn|/A · MPa' : '법선력 |Fn| · µN')
    + ')</b> <span style="color:#9ca3af">(SE 숨김 · AM 기본색 · 색 = 접촉 cap 만)</span>');
  L.push(_amOnlyControlsHtml(ui, { wall: false, top: se, basis: se && !lin, fixed: press }));
  if (!cl.ok) {
    L.push('<span style="color:#fbbf24">⚠ ' + esc(cl.reason) + '</span>');
    return L.join('<br>');
  }
  if (st.noRange || !cl.nComp) {
    L.push('<span style="color:#fbbf24">⚠ 칠할 압축 ' + cl.pair + ' 접촉이 없다 — 칠하지 않는다 (AM 기본색)</span>');
    return L.join('<br>');
  }
  const stops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  L.push('<div style="margin:3px 0 1px 0;height:9px;border-radius:3px;background:linear-gradient(90deg,' + stops.join(',') + ')"></div>');
  if (press) {
    const lo = lin ? st.lo : Math.pow(10, st.lo), hi = lin ? st.hi : Math.pow(10, st.hi);
    const q = cl.q || {};
    L.push('<b>' + cl.pair + ' 접촉 압력 |Fn|/A</b>: ' + fj(lo) + ' … ' + fj(hi) + ' MPa (jet · ' + (lin ? '선형' : 'log') + ')');
    L.push('압축 ' + cl.pair + ' 전체 ' + (q.n || cl.nComp) + ' 개 (상한과 무관): 평균 ' + f4(q.mean) + ' · 중앙 ' + f4(q.median) + ' MPa · p5 ' + f4(q.p5)
      + ' · p95 ' + f4(q.p95) + ' · 최소 ' + fj(q.min) + ' · 최대 ' + fj(q.max));
  } else {
    L.push('<b>' + cl.pair + ' 접촉 법선력 |Fn|</b>: ' + fj(Math.pow(10, st.lo)) + ' … ' + fj(Math.pow(10, st.hi)) + ' µN (jet · log)');
  }
  const rngTxt = ui.range === 'minmax' ? '최소–최대' : 'p5–p95';
  let basisTxt;
  if (lin) {
    // 범위 밖 수 (그린 접촉 · 접촉 단위) — 고정 눈금은 침대에 맞추지 않으니 잘린 몫을 적는다 (AM–AM 압력 ≈ 4000 MPa 는 기본 0 … 800 에서 다 잘린다)
    const nHi = cl.rows.filter(r => r.f > st.hi).length, nLo = cl.rows.filter(r => r.f < st.lo).length;
    basisTxt = '색 범위 = 고정 ' + fj(st.lo) + ' … ' + fj(st.hi) + ' MPa (선형 · 모든 케이스 공통 · 양마다 이 브라우저에 저장) · 그린 ' + cl.nDrawn
      + ' 개 (|Fn| 상위 · 압축 ' + cl.nComp + ') · 범위 밖: hi ' + fj(st.hi) + ' MPa 위 ' + nHi + ' 개 (맨 위 색) · lo ' + fj(st.lo) + ' MPa 아래 '
      + nLo + ' 개 (맨 아래 색)' + (nHi + nLo > 0 ? ' — 잘렸다 · lo · hi 를 고치면 이 브라우저에 저장된다' : '');
  } else if (!se) {
    basisTxt = '색 범위 = 그린 ' + cl.nDrawn + ' 개 (' + (cl.nDrawn === cl.nComp ? '압축 전부' : '압축 ' + cl.nComp + ' 중 · 실은 행 상한 ' + cl.cap)
      + ') 의 ' + rngTxt;
  } else if (basis === 'all') {
    basisTxt = '색 범위 = 압축 접촉 전체 ' + cl.nComp + ' 개의 ' + rngTxt + ' (상위 N 과 무관 · 옛 기준 — 실은 행이 상한 ' + cl.cap
      + ' 으로 잘리면 그린 접촉이 눈금 위끝에 몰린다)' + (cl.q ? '' : ' — ⚠ 서버 백분위 없음 · 실은 압축 행으로');
  } else {
    basisTxt = '색 범위 = 그린 ' + cl.nDrawn + ' 개의 ' + rngTxt + ' (|Fn| 상위 ' + cl.nDrawn + ' / 압축 ' + cl.nComp + ' · 실은 행 상한 ' + cl.cap + ')';
  }
  L.push(basisTxt + ' · AM–AM 과 AM–SE 는 한 눈금에 섞지 않는다');
  if (se) {
    L.push('그린 것 / 전체 (압축) = ' + cl.nDrawn + ' / ' + cl.nComp + ' · 힘 몫 ' + netCurrentPct(cl.share)
      + ' (그린 Σ|Fn| / 압축 전체 Σ|Fn|) · cap ' + st.nCaps + ' 개 — AM 표면에만 (SE 쪽을 향해)');
    if (cl.truncated) {
      L.push('<span style="color:#9ca3af;font-size:11px">3D 데이터에 실은 것 = ' + cl.nSent + ' 행 (상한 ' + cl.cap + ' · 압축 ' + cl.nCompSent + ' / '
        + cl.nComp + (cl.compComplete ? ' — 압축은 전부' : ' — 압축 상위만 · 더 그리려면 상한을 올려야 한다') + ')</span>');
    }
  } else {
    L.push('그린 접촉 ' + cl.nDrawn + ' (cap ' + st.nCaps + ' — 접촉마다 두 AM 표면에 하나씩)');
  }
  L.push('당김 ' + cl.nTension + ' 개 (접착) · 그 밖 ' + cl.nOther + ' 개 (δ ≤ 0 · 면적 0 · 힘 0 · 부호 판정 불가) — 칠하지 않고 뺐다'
    + (st.nSkipped ? ' · 입자를 못 찾은 cap ' + st.nSkipped + ' 개' : ''));
  if (press) {                                        // ★ 11-02 — 압력 한정어 (WEB-06 · Max contact pressure 보기와 같은 정의)
    L.push('<span style="color:#9ca3af;font-size:11px">patch = 접촉 위치 표지 (반각 ' + AMONLY_CONTACT_OPT.halfAngleDeg + '° 고정 · Brittle surface 꼴 — 접촉 면적이 아니다) · '
      + 'p = |Fn| / A (A = 덤프 접촉 면적 c_cpl[22] · × scale / 1e6 = MPa — Max contact pressure 보기와 같은 환산 · 같은 압축 접촉 · 같은 부호 규칙) · '
      + 'hooke/hysteresis 에서 압축 접촉의 p 는 쌍 유형마다 거의 일정 (p ≈ k/(2πR*) — 그 쌍의 접촉 강성을 따른다 · 50kg D1–D3 압축 중앙 AM–SE 337–415 · '
      + 'AM–AM 4075–4253 MPa) = 접촉 유형 · 강성 표지에 가깝고 '
      + '하중이 아니다 (WEB-06 · 하중 (z 차이) 은 입자 응력 (LW) 보기로) · 그린 접촉 = |Fn| 상위 (힘 양과 같은 행) · 입자–벽 접촉은 이 목록에 없다</span>');
  } else {
    L.push('<span style="color:#9ca3af;font-size:11px">patch = 접촉 위치 표지 (반각 ' + AMONLY_CONTACT_OPT.halfAngleDeg + '° 고정 · Brittle surface 꼴 — 접촉 면적이 아니다) · '
      + '|Fn| × 1e6 / scale = µN (calc_contact_force_distribution · 최대 AM–AM 힘과 같은 환산 · 같은 부호 규칙) · 모델 접촉력 (덱 축척 환산 — '
      + '조성 비교 절대값에 쓰지 않는다) · 하중 분담이 아니다 · 입자–벽 접촉은 이 목록에 없다</span>');
  }
  L.push('<button id="amonly-cbar" class="data-modal-btn" title="이 그림의 색 눈금을 논문용 6× PNG 로">컬러바 ⬇</button>');
  return L.join('<br>');
}

/* 접촉마다 컬러바 스펙 (영문 · 보고자료 원칙 — 천 단위 콤마 없음) · ★ 11-02 압력 (contact_p · contact_se_p) = amOnlyContactPressureColorbarSpec */
function amOnlyContactColorbarSpec(cl, ui, lo, hi) {
  const kd = amOnlyContactKind(ui.metric);
  if (kd && kd.press) return amOnlyContactPressureColorbarSpec(cl, ui, lo, hi, kd.se);
  const se = ui.metric === 'contact_se';
  const basis = _amOnlyBasis(ui);
  const rng = ui.range === 'minmax' ? 'min–max' : 'p5–p95';
  let range;
  if (!se) {
    range = 'Colour range = ' + rng + ' of the ' + cl.nDrawn + ' drawn contacts ('
      + (cl.nDrawn === cl.nComp ? 'all ' + cl.nComp + ' compressive AM–AM contacts' : 'of ' + cl.nComp + ' compressive; loaded rows capped at ' + cl.cap)
      + ').  ';
  } else if (basis === 'all') {
    range = 'Colour range = ' + rng + ' of all ' + cl.nComp + ' compressive AM–SE contacts (independent of top-N; loaded rows capped at '
      + cl.cap + ').  ';
  } else {
    range = 'Colour range = ' + rng + ' of the ' + cl.nDrawn + ' drawn contacts (top ' + cl.nDrawn + ' by |Fn| of ' + cl.nComp
      + ' compressive; loaded rows capped at ' + cl.cap + ').  ';
  }
  return {
    map: 'jet',
    title: 'AM only — ' + cl.pair + ' contact normal force |Fn| (µN)',
    ticks: netCurrentTicks(lo, hi, netCurrentFmtJ),
    sub: 'Per contact: |Fn|, compressive contacts only (attractive · δ ≤ 0 excluded).  ' + range
      + (se ? 'Drawn / total compressive = ' + cl.nDrawn + ' / ' + cl.nComp + ' (force share ' + netCurrentPct(cl.share) + '), patch on the AM surface only.  '
            : 'One patch on each AM surface of the contact.  ')
      + 'Patch = contact location marker (fixed ' + AMONLY_CONTACT_OPT.halfAngleDeg + '° cap, not the contact area).  '
      + 'Forces are model contact forces (deck-scaled) — not a load share, not for absolute comparison.  Log colour scale.',
  };
}

/* 접촉마다 압력 컬러바 스펙 (영문 · ★ 11-02 · 1저자) — p = |Fn| / A (MPa · Max contact pressure 보기와 같은 환산) · 고정 (선형 · 모든 케이스 공통) 또는
 * p5–p95 · 최소–최대 (log) · 그린 접촉 = |Fn| 상위 (힘 양과 같은 행) · WEB-06 한정어 (쌍 유형마다 거의 일정 = 하중 아님) */
function amOnlyContactPressureColorbarSpec(cl, ui, lo, hi, se) {
  const lin = ui.range === 'fixed' && lwFixedCapable(ui.metric);
  const basis = _amOnlyBasis(ui);
  const rng = ui.range === 'minmax' ? 'min–max' : 'p5–p95';
  const drawn = se ? 'top ' + cl.nDrawn + ' by |Fn| of ' + cl.nComp + ' compressive; loaded rows capped at ' + cl.cap
    : (cl.nDrawn === cl.nComp ? 'all ' + cl.nComp + ' compressive AM–AM contacts' : 'of ' + cl.nComp + ' compressive; loaded rows capped at ' + cl.cap);
  let range;
  if (lin) {
    range = 'Colour range = fixed ' + netCurrentFmtJ(lo) + '–' + netCurrentFmtJ(hi) + ' MPa, linear, common to all cases (' + cl.nDrawn
      + ' drawn contacts, ' + drawn + ').  ';
  } else if (se && basis === 'all') {
    range = 'Colour range = ' + rng + ' of all ' + cl.nComp + ' compressive AM–SE contacts (independent of top-N; loaded rows capped at '
      + cl.cap + ').  ';
  } else {
    range = 'Colour range = ' + rng + ' of the ' + cl.nDrawn + ' drawn contacts (' + drawn + ').  ';
  }
  return {
    map: 'jet',
    title: 'AM only — ' + cl.pair + ' contact pressure |Fn|/A (MPa)',
    ticks: lin ? lwLinTicks(lo, hi) : netCurrentTicks(lo, hi, netCurrentFmtJ),
    sub: 'Per contact: p = |Fn| / A with A = dump contact area (c_cpl[22]), × scale / 1e6 = MPa (same conversion as the max contact pressure view), '
      + 'compressive contacts only (attractive · δ ≤ 0 excluded).  ' + range
      + (se ? 'Drawn / total compressive = ' + cl.nDrawn + ' / ' + cl.nComp + ', patch on the AM surface only.  '
            : 'One patch on each AM surface of the contact.  ')
      + 'Patch = contact location marker (fixed ' + AMONLY_CONTACT_OPT.halfAngleDeg + '° cap, not the contact area).  '
      + 'Under hooke/hysteresis the pressure of a compressive contact is nearly constant per pair type (p ≈ k/(2πR*), set by the contact '
      + 'stiffness) — a contact-type / stiffness marker, not a load (WEB-06; load differences = particle stress view).  '
      + (lin ? 'Linear colour scale.' : 'Log colour scale.'),
  };
}

function _amOnlyCapDispose(state) {
  const g = state.amOnlyCapGroup;
  if (g) {
    if (state.scene) state.scene.remove(g);
    g.traverse(o => {
      if (o.isInstancedMesh && o.dispose) o.dispose();
      if (o.geometry) o.geometry.dispose();
      if (o.material) o.material.dispose();
    });
  }
  state.amOnlyCapGroup = null;
}

/* 접촉 cap 그리기 — InstancedMesh 하나 (단위 구 단면 · 인스턴스 축척 = host 입자 반경 · 색 = jet) · 센 접촉을 나중에 (겹치면 위) ·
 * lin (★ 11-02 · 접촉 압력 고정 범위) = 선형 색 축 (lwLinT · lo · hi = 값 그대로) · 아니면 log₁₀ (netCurrentT · 옛 그대로) */
function renderAmOnlyContactCaps(state, cl, lo, hi, lin) {
  _amOnlyCapDispose(state);
  const idx = state.idIndex || {};
  const ha = AMONLY_CONTACT_OPT.halfAngleDeg * Math.PI / 180;
  const R0 = 1.005;                                          // 입자 표면 바로 바깥 (Brittle surface 와 같은 1.005 — z 싸움 없음)
  const geo = new THREE.SphereGeometry(R0, 16, 6, 0, Math.PI * 2, 0, ha);
  const yMin = Math.cos(ha), P = geo.attributes.position, rgba = new Float32Array(P.count * 4);
  for (let i = 0; i < P.count; i++) {
    // 꼭지 (+Y = 접촉 쪽) 1 → 테두리 0 · 반경으로 나눠 입자 크기와 무관한 결 (구본 Brittle 은 나누지 않아 r > 1 µm 에서 사실상 불투명)
    const t = Math.max(0, Math.min(1, (P.array[i * 3 + 1] / R0 - yMin) / (1 - yMin)));
    rgba[i * 4] = 1; rgba[i * 4 + 1] = 1; rgba[i * 4 + 2] = 1;   // 흰색 × 인스턴스 색 (jet)
    rgba[i * 4 + 3] = 0.3 + 0.7 * t;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(rgba, 4));
  const caps = [];
  let nSkipped = 0;
  cl.rows.forEach(r => {
    const pa = idx[r.a];
    if (pa && pa.r > 0) caps.push([pa, r.u[0], r.u[1], r.u[2], r.f]); else nSkipped += 1;
    if (cl.capsPerContact === 2) {                           // AM–AM — 상대 AM 표면에도 (방향 = −u)
      const pb = idx[r.b];
      if (pb && pb.r > 0) caps.push([pb, -r.u[0], -r.u[1], -r.u[2], r.f]); else nSkipped += 1;
    }
  });
  caps.sort((x, y) => x[4] - y[4]);                          // 약한 것 먼저 · 센 것 나중 (겹치면 센 접촉이 위)
  const group = new THREE.Group();
  group.userData.isAmOnlyCaps = true;
  if (caps.length) {
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.FrontSide });
    const mesh = new THREE.InstancedMesh(geo, mat, caps.length);
    const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(), c = new THREE.Vector3(), sc = new THREE.Vector3();
    const q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), col = new THREE.Color();
    caps.forEach((x, i) => {
      const p = x[0];
      c.set(p.x, p.z, p.y);                                  // data (x, y, z) → THREE (x, z, y) — 입자 구와 같은 규약
      d.set(x[1], x[3], x[2]);
      if (!(d.lengthSq() > 0)) d.set(0, 1, 0);
      d.normalize();
      q.setFromUnitVectors(up, d);
      sc.set(p.r, p.r, p.r);
      m4.compose(c, q, sc);
      mesh.setMatrixAt(i, m4);
      col.setHex(jetColor(lin ? lwLinT(x[4], lo, hi) : netCurrentT(x[4], lo, hi)));
      mesh.setColorAt(i, col);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.frustumCulled = false;                              // 인스턴스가 상자 전체에 퍼진다
    mesh.renderOrder = 5;
    group.add(mesh);
  } else {
    geo.dispose();
  }
  if (state.scene) {
    state.scene.add(group);
    state.amOnlyCapGroup = group;
  }
  if (state.applyClip) state.applyClip();                    // 단면 뷰 — 새 재질에도 자르기 평면
  return { nCaps: caps.length, nSkipped: nSkipped, capsPerContact: cl.capsPerContact };
}

/* ── DEM 기공 (빈 공간 · 격자 추정) — View Mode "dem_pore" (2026-10-07) ──────────────────────────
 * 1저자 *"3D webapp 업데이트 해야되는 부분 있음 추가해봐"* — 보고 슬라이드용 DEM 기공 3D 그림.
 * 정의: 영역 = 상자 x·y (주기) × z [바닥 0, 판 z].  격자 칸 중심이 어느 구 안에도 없으면 빈 칸.
 *   = 케이스 표의 "ε_union 정확 (MC)" (lhs_union_webapp.coverage) 와 같은 정의를 무작위 점 대신 칸 중심으로 잰 것 —
 *     겹친 부피는 한 번 (합집합) · 바닥 아래 · 판 위로 나간 부피는 고체로 세지 않는다.  판 메시가 없으면 입자 윗면 최댓값
 *     (판 위치 아님 — 범례에 적는다).
 *   ⚠ 표시용 격자 추정 — 보고 porosity 는 표의 값.  계산 · 판정 코드는 건드리지 않는다 (웹앱 표시만 · J20-l).
 * 속도: 칸 점유 배열 (Uint8Array) 이 곧 공간 해시 — 구마다 자기 경계 상자 안 칸만 본다 (쌍 비교 없음).
 *   real_14 (33,289 입자) 보통 격자 (≈10⁶ 칸) 는 node 에서 1 초 안 (webapp/test_dem_pore_path_view.py D16).
 */
const DEM_PORE_COL = 0x38bdf8;                     // MPM "기공만 (pore — XCT처럼)" 과 같은 하늘색
const DEM_PORE_MAX_INSTANCES = 1500000;            // 칸 표시 상한 — 넘으면 고르게 솎고 범례에 적는다
const DEM_PORE_PRESETS = {                         // 격자 = 칸 수 목표 (상자 부피 / 목표 = 칸 부피) — 두꺼운 침대도 칸 수가 같은 급
  coarse: { label: '거침', target: 250000 },
  normal: { label: '보통', target: 1000000 },
  fine:   { label: '고움', target: 2500000 },
};

/* 빈 칸 격자 — 순수 함수 (node 시험).  particles = [{x, y, z, r}] (µm) · box = {x_min, x_max, y_min, y_max} ·
 * zTop = 영역 윗면 (판) · nx = x 방향 칸 수 (y · z 는 같은 칸 크기에 가장 가까운 정수 → 영역을 칸으로 정확히 나눈다).
 * opts.periodicXY (기본 true = DEM 덱 boundary p p f · 상자 밖 입자 부분은 반대쪽 면) · opts.zFloor (기본 0) ·
 * opts.centres = false 면 빈 칸 중심 배열을 만들지 않는다.
 * 반환: {nx, ny, nz, hx, hy, hz, x0, y0, z0, zTop, periodicXY, nTotal, nVoid, voidFraction, centres (Float32Array · µm x, y, z), nParticlesUsed} */
function computeVoidVoxels(particles, box, zTop, nx, opts) {
  opts = opts || {};
  const periodic = opts.periodicXY !== false;
  const x0 = Number(box.x_min) || 0, y0 = Number(box.y_min) || 0;
  const z0 = opts.zFloor != null ? Number(opts.zFloor) : 0;
  const Lx = Number(box.x_max) - x0, Ly = Number(box.y_max) - y0, Lz = Number(zTop) - z0;
  if (!(Lx > 0 && Ly > 0 && Lz > 0)) throw new Error(`computeVoidVoxels: 빈 영역 (Lx ${Lx} · Ly ${Ly} · Lz ${Lz})`);
  nx = Math.max(1, Math.round(nx));
  const hx = Lx / nx;
  const ny = Math.max(1, Math.round(Ly / hx)), hy = Ly / ny;
  const nz = Math.max(1, Math.round(Lz / hx)), hz = Lz / nz;
  const nxy = nx * ny, nTotal = nxy * nz;
  const occ = new Uint8Array(nTotal);
  const ix = new Int32Array(nx), dx2 = new Float64Array(nx);
  const jy = new Int32Array(ny), dy2 = new Float64Array(ny);
  const kz = new Int32Array(nz), dz2 = new Float64Array(nz);
  // 한 축: 중심 c 에서 r 안에 든 칸 중심의 (칸 번호, 거리²) 목록 → 개수.  주기 축은 번호를 감고 거리는 그 상 (image) 기준.
  const axis = (c, r, r2, a0, L, h, n, per, idx, d2) => {
    let m = 0;
    if (per && 2 * r + h >= L) {                   // 상자만 한 구 — 모든 칸 · 최소 영상 거리 (같은 칸을 두 번 보지 않는다)
      for (let i = 0; i < n; i++) {
        let d = a0 + (i + 0.5) * h - c;
        d -= L * Math.round(d / L);
        const q = d * d;
        if (q < r2) { idx[m] = i; d2[m] = q; m++; }
      }
      return m;
    }
    let i0 = Math.ceil((c - r - a0) / h - 0.5), i1 = Math.floor((c + r - a0) / h - 0.5);
    if (!per) { if (i0 < 0) i0 = 0; if (i1 > n - 1) i1 = n - 1; }
    for (let i = i0; i <= i1; i++) {
      const d = a0 + (i + 0.5) * h - c, q = d * d;
      if (q < r2) { idx[m] = per ? ((i % n) + n) % n : i; d2[m] = q; m++; }
    }
    return m;
  };
  let nUsed = 0;
  const N = (particles || []).length;
  for (let p = 0; p < N; p++) {
    const P = particles[p];
    const r = Number(P.r), cx = Number(P.x), cy = Number(P.y), cz = Number(P.z);
    if (!(r > 0) || !Number.isFinite(cx) || !Number.isFinite(cy) || !Number.isFinite(cz)) continue;
    if (cz + r <= z0 || cz - r >= z0 + Lz) continue;              // 전체가 바닥 아래 · 판 위
    const r2 = r * r;
    const mz = axis(cz, r, r2, z0, Lz, hz, nz, false, kz, dz2); if (!mz) continue;
    const my = axis(cy, r, r2, y0, Ly, hy, ny, periodic, jy, dy2); if (!my) continue;
    const mx = axis(cx, r, r2, x0, Lx, hx, nx, periodic, ix, dx2); if (!mx) continue;
    nUsed++;
    for (let c = 0; c < mz; c++) {
      const remZ = r2 - dz2[c], baseZ = kz[c] * nxy;
      for (let b = 0; b < my; b++) {
        const rem = remZ - dy2[b];
        if (rem <= 0) continue;
        const base = baseZ + jy[b] * nx;
        for (let a = 0; a < mx; a++) if (dx2[a] < rem) occ[base + ix[a]] = 1;
      }
    }
  }
  let nSolid = 0;
  for (let q = 0; q < nTotal; q++) nSolid += occ[q];
  const nVoid = nTotal - nSolid;
  let centres = null;
  if (opts.centres !== false) {
    centres = new Float32Array(3 * nVoid);
    let w = 0;
    for (let k = 0; k < nz; k++) {
      const zc = z0 + (k + 0.5) * hz;
      for (let j = 0; j < ny; j++) {
        const yc = y0 + (j + 0.5) * hy, base = k * nxy + j * nx;
        for (let i = 0; i < nx; i++) {
          if (occ[base + i]) continue;
          centres[w++] = x0 + (i + 0.5) * hx; centres[w++] = yc; centres[w++] = zc;
        }
      }
    }
  }
  return { nx, ny, nz, hx, hy, hz, x0, y0, z0, zTop: z0 + Lz, periodicXY: periodic,
           nTotal, nVoid, voidFraction: nVoid / nTotal, centres, nParticlesUsed: nUsed };
}

/* 영역 윗면 — 판 메시 (payload mesh_triangles = mesh_info 의 판 · µm) 꼭짓점 z 평균.  없거나 바닥 아래면 입자 윗면 최댓값
 * (max z + r — 판 위치가 아니다 · 범례에 적는다).  반환 {zTop, source: 'mesh' | 'particle_top' | 'none'}
 * ★ 10-07 — which = 'bed_top' 이면 판이 있어도 입자 윗면 최댓값 (source 'bed_top') — 판이 침대 위에 떠 있는 덜 다져진 프레임
 *   (atom + 판 메시만 올린 케이스 등) 에서 빈 머리 공간을 빼고 본다 (표의 '입자 윗면 기준' 공극률과 같은 영역).
 *   모든 반환에 particleTop (입자 윗면 최댓값) · 판이 있으면 plateZ 를 함께 싣는다 (범례의 머리 공간 안내). */
function demPoreDomainTop(data, which) {
  const tris = (data && data.mesh_triangles) || [];
  let n = 0, s = 0, lo = Infinity, hi = -Infinity;
  for (const t of tris) {
    for (const v of (t || [])) {
      const z = Number(v && v[2]);
      if (!Number.isFinite(z)) continue;
      s += z; n++;
      if (z < lo) lo = z;
      if (z > hi) hi = z;
    }
  }
  let top = -Infinity;
  for (const p of ((data && data.particles) || [])) {
    const v = Number(p.z) + Number(p.r);
    if (Number.isFinite(v) && v > top) top = v;
  }
  const pTop = (Number.isFinite(top) && top > 0) ? top : null;
  const plate = (n && s / n > 0) ? s / n : null;
  if (which === 'bed_top' && pTop != null) return { zTop: pTop, source: 'bed_top', plateZ: plate, particleTop: pTop };
  if (plate != null) return { zTop: plate, source: 'mesh', zMin: lo, zMax: hi, plateZ: plate, particleTop: pTop };
  return pTop != null ? { zTop: pTop, source: 'particle_top', particleTop: pTop } : { zTop: null, source: 'none' };
}

/* 격자 선택 → x 방향 칸 수 (칸 부피 = 영역 부피 / 목표 칸 수) */
function demPoreGridNx(box, zTop, preset) {
  const Lx = Number(box.x_max) - (Number(box.x_min) || 0), Ly = Number(box.y_max) - (Number(box.y_min) || 0);
  const tgt = (DEM_PORE_PRESETS[preset] || DEM_PORE_PRESETS.normal).target;
  const h = Math.cbrt(Lx * Ly * Number(zTop) / tgt);
  return Math.max(8, Math.min(600, Math.round(Lx / h)));
}

/* 범례 — 표시용 추정이라는 것 · 격자 빈 칸 비율 · 격자 크기 · 영역 · 정의 · 조작 (격자 · 기공 / 입자 불투명도 · 단면 판 두께) */
function demPoreLegendHTML(res, dom, ui) {
  ui = ui || {};
  const n = v => Number(v).toLocaleString('en-US');
  const pct = (100 * res.voidFraction).toFixed(1);
  const zt = Number(dom.zTop).toFixed(2);
  const src = dom.source === 'mesh'
    ? `판 z = 판 메시 (mesh_info)`
    : dom.source === 'bed_top'
      ? `윗면 = 입자 윗면 최댓값 (max z + r) — 판 메시 z ${dom.plateZ != null ? Number(dom.plateZ).toFixed(2) + ' µm ' : ''}대신 (표의 '입자 윗면 기준' 공극률과 같은 영역 · 윗면 요철 사이 빈 곳은 들어 있다)`
      : `<span style="color:#fbbf24">⚠ 판 메시 없음 → 입자 윗면 최댓값 (max z + r · 판 위치 아님)</span>`;
  //  ★ 10-07 — 판이 있으면 영역 윗면을 고른다 (판 · 입자 윗면) · 판이 입자 윗면보다 위면 빈 머리 공간 안내 (덜 다져진 프레임)
  const hasPlate = dom.source === 'mesh' || dom.plateZ != null;
  const topSel = hasPlate
    ? `<div style="margin-top:4px;display:flex;gap:6px;align-items:center;font-size:11.5px">영역 윗면
         <select id="dem-pore-top" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11.5px">
           <option value="plate"${dom.source !== 'bed_top' ? ' selected' : ''}>판 메시 (판 간격)</option>
           <option value="bed_top"${dom.source === 'bed_top' ? ' selected' : ''}>입자 윗면 최댓값 (max z + r)</option></select></div>` : '';
  const head = (dom.plateZ != null && dom.particleTop != null) ? Number(dom.plateZ) - Number(dom.particleTop) : NaN;
  const headNote = head > 0
    ? `<div style="margin-top:3px;color:#fbbf24;font-size:11px">⚠ 판 (z = ${Number(dom.plateZ).toFixed(2)} µm) 이 입자 윗면 최댓값
       (${Number(dom.particleTop).toFixed(2)} µm) 보다 ${head.toFixed(2)} µm 위 — 판 영역에는 빈 머리 공간이 들어 있다 (덜 다져진 프레임) ·
       영역 윗면 = 입자 윗면 으로 바꾸면 빠진다</div>`
    : (dom.source === 'bed_top' && head < 0)
      ? `<div style="margin-top:3px;color:#fbbf24;font-size:11px">⚠ 이 프레임은 판 (z = ${Number(dom.plateZ).toFixed(2)} µm) 이 입자 윗면
         최댓값보다 아래 (판이 침대에 닿음) — 입자 윗면 영역은 판 위로 나온 입자 끝 사이 빈 곳까지 넣는다 · 표의 값은 판 영역</div>` : '';
  const ph = ui.presetH || {};
  const opts = Object.keys(DEM_PORE_PRESETS).map(k => `<option value="${k}"${k === (ui.preset || 'normal') ? ' selected' : ''}>`
    + `${DEM_PORE_PRESETS[k].label}${ph[k] ? ` (칸 ${ph[k].toFixed(2)} µm)` : ''}</option>`).join('');
  const op = ui.poreOpacity != null ? ui.poreOpacity : 0.08, pop = ui.particleOpacity != null ? ui.particleOpacity : 0.15;
  const sl = Math.max(1, Math.round(ui.slabLayers || 1));
  return `<b>기공 (빈 공간 · 격자 추정)</b>
     <div style="margin-top:4px"><span style="color:#38bdf8">■</span> 빈 칸 ${n(res.nVoid)} / ${n(res.nTotal)} · 격자 빈 칸 비율 <b>${pct} %</b></div>
     <div style="margin-top:2px;color:#fbbf24">격자 추정 · 표시용 — 보고 porosity 는 표의 값</div>
     <div style="margin-top:3px;color:#9ca3af;font-size:11px">격자 ${res.nx}×${res.ny}×${res.nz} · 칸 ${Number(res.hx).toFixed(2)} µm`
       + `${ui.ms != null ? ` · 계산 ${n(ui.ms)} ms` : ''}</div>
     <div id="dem-pore-status" style="margin-top:3px;color:#cbd5e1;font-size:11px"></div>
     <div style="margin-top:3px;color:#9ca3af;font-size:11px">영역 = 상자 x·y (주기 — 상자 밖으로 나간 입자 부분은 반대쪽 면에) × z [0, ${zt} µm] · ${src}</div>${headNote}${topSel}
     <div style="margin-top:3px;color:#9ca3af;font-size:11px">정의: 칸 중심이 어느 구 안에도 없으면 빈 칸 — 겹친 부피는 한 번 (합집합) ·
       바닥 아래 · 판 위로 나간 부피는 세지 않는다.  판 메시가 있으면 표의 ε_union 정확 (MC) 과 같은 정의 (무작위 점 대신 칸 중심) ·
       표의 ε_sphere (구 부피 합 · 생산 규약) 와 다른 양.</div>
     <div style="margin-top:3px;color:#9ca3af;font-size:11px">단면 뷰 (Y-슬라이스) 를 켜면 그 자리의 빈 칸 층만 불투명으로 그린다 (기공 단면 · XCT 슬라이스처럼 —
       입자 단면과 함께) · 끄면 모든 빈 칸을 반투명 안개로.</div>
     <div style="margin-top:6px;display:flex;gap:6px;align-items:center;font-size:11.5px">격자
       <select id="dem-pore-grid" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11.5px">${opts}</select></div>
     <label style="display:block;margin-top:4px;font-size:11.5px">기공 불투명도 (단면 뷰 꺼짐) <span id="dem-pore-op-val">${op.toFixed(2)}</span></label>
     <input type="range" id="dem-pore-op" min="1" max="100" step="1" value="${Math.round(op * 100)}" style="accent-color:#38bdf8">
     <label style="display:block;margin-top:2px;font-size:11.5px">단면 판 두께 (단면 뷰 켬) <span id="dem-pore-slab-val">${sl} 층</span></label>
     <input type="range" id="dem-pore-slab" min="1" max="12" step="1" value="${sl}" style="accent-color:#38bdf8">
     <label style="display:block;margin-top:2px;font-size:11.5px">입자 불투명도 (3D · 단면 따로) <span id="dem-pore-pop-val">${pop.toFixed(2)}</span></label>
     <input type="range" id="dem-pore-pop" min="0" max="100" step="5" value="${Math.round(pop * 100)}">
     <div style="margin-top:4px;color:#9ca3af;font-size:10.5px">입자 숨김 = 위 AM_P · AM_S · SE 체크박스 · 판 메시는 이 보기에서 숨김 · Screenshot = PNG</div>`;
}

/* 표시 줄 — 지금 무엇을 그리는가 (단면 판 · 칸 층 수 · 불투명 / 모든 빈 칸 · 반투명 · 솎음) */
function demPoreStatusHTML(res, info) {
  info = info || {};
  const n = v => Number(v).toLocaleString('en-US');
  if (info.section) {
    const L = Math.max(1, Math.round(info.layers || 1));
    return `표시: 단면 y = ${Number(info.cut).toFixed(2)} µm 의 빈 칸 ${L} 층 (${(L * res.hy).toFixed(2)} µm) · ${n(info.shown)} 칸 · 불투명`;
  }
  const thin = (info.stride || 1) > 1
    ? ` · <span style="color:#fbbf24">${info.stride} 칸마다 1 개 (표시 상한 ${n(DEM_PORE_MAX_INSTANCES)} · 비율은 전체 칸)</span>` : '';
  return `표시: 모든 빈 칸 ${n(info.shown)} · 반투명 ${Number(info.opacity != null ? info.opacity : 0.08).toFixed(2)}${thin}`;
}

/* 입자 흐리게 — 처음 재질 값을 한 번 적어 두고 (되돌리기용) 불투명도 · 투명 · 깊이 쓰기 (끔 = 뒤의 기공이 비친다) 를 바꾼다.
 * repaint = 상별 본래 색으로 다시 칠한다 (앞 모드의 색이 남지 않게). */
function _demPoreFade(state, opacity, repaint) {
  ['AM_P', 'AM_S', 'SE', 'OTHER'].forEach(t => {
    const m = state.meshes && state.meshes[t];
    if (!m || !m.material) return;
    const mat = m.material;
    if (!mat.userData) mat.userData = {};
    if (!mat.userData._demPoreSaved) mat.userData._demPoreSaved = { opacity: mat.opacity, transparent: mat.transparent, depthWrite: mat.depthWrite };
    if (repaint && m.userData && m.userData.particles && m.setColorAt) {
      const base = new THREE.Color(m.userData.baseColor != null ? m.userData.baseColor : 0xffffff);
      m.userData.particles.forEach((_, i) => m.setColorAt(i, base));
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
    }
    mat.opacity = opacity;
    mat.transparent = opacity < 1;
    mat.depthWrite = opacity >= 1;
    mat.needsUpdate = true;
  });
}

/* 걷기 — 칸 묶음 제거 (GPU 자원 해제) · keepFade 가 아니면 입자 재질을 처음 값으로 */
function _teardownDemPore(state, keepFade) {
  const g = state.demPoreGroup;
  if (g) {
    if (state.scene) state.scene.remove(g);
    if (g.geometry) g.geometry.dispose();
    if (g.material) g.material.dispose();
    if (g.dispose) g.dispose();
    state.demPoreGroup = null;
  }
  if (keepFade) return;
  ['AM_P', 'AM_S', 'SE', 'OTHER'].forEach(t => {
    const m = state.meshes && state.meshes[t];
    const sv = m && m.material && m.material.userData && m.material.userData._demPoreSaved;
    if (!sv) return;
    m.material.opacity = sv.opacity;
    m.material.transparent = sv.transparent;
    m.material.depthWrite = sv.depthWrite;
    m.material.needsUpdate = true;
    delete m.material.userData._demPoreSaved;
  });
}

/* 그리기 — 격자 (격자 · 판 z 별로 한 번만 계산 · 캐시) · 범례 · 조작 · 칸 묶음. */
function renderDemPore(state) {
  const data = state.data || {};
  const box = data.box || {};
  // 입자 불투명도는 보기마다 따로 — 3D 안개 = 흐리게 (기공이 비친다) · 단면 = 불투명 (AM · SE · 기공 3 상 단면)
  const ui = state.demPore || (state.demPore = { preset: 'normal', poreOpacity: 0.08, particleOpacity: 0.15,
                                                 particleOpacitySection: 1, slabLayers: 1, top: 'plate' });
  if (state.meshes && state.meshes.MESH) state.meshes.MESH.visible = false;   // 판 메시 숨김 (MPM pore 와 같다 · 다음 모드에서 체크박스대로)
  _demPoreFade(state, ui.particleOpacity, true);
  const dom = demPoreDomainTop(data, ui.top);                // 영역 윗면 — 판 (기본) · 입자 윗면 (범례에서 고름 · 10-07)
  if (dom.zTop == null) {
    _teardownDemPore(state, true);
    state._demPoreRes = null;
    setLegend(state, '<b>기공 (빈 공간 · 격자 추정)</b><div style="margin-top:4px"><i>판 메시도 입자도 없어 영역을 정할 수 없다.</i></div>');
    return;
  }
  const nx = demPoreGridNx(box, dom.zTop, ui.preset);
  const key = `${ui.preset}|${nx}|${dom.zTop}`;
  state._demPoreCache = state._demPoreCache || {};
  let res = state._demPoreCache[key];
  if (!res) {
    const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
    const t0 = now();
    res = computeVoidVoxels(data.particles || [], box, dom.zTop, nx, { periodicXY: true, zFloor: 0 });
    res.ms = Math.round(now() - t0);
    state._demPoreCache[key] = res;
  }
  state._demPoreRes = res;
  const presetH = {};
  Object.keys(DEM_PORE_PRESETS).forEach(k => {
    presetH[k] = (Number(box.x_max) - (Number(box.x_min) || 0)) / demPoreGridNx(box, dom.zTop, k);
  });
  setLegend(state, demPoreLegendHTML(res, dom, { preset: ui.preset, ms: res.ms, presetH, slabLayers: ui.slabLayers,
                                                 poreOpacity: ui.poreOpacity, particleOpacity: ui.particleOpacity }));
  _demPoreWireControls(state);
  _demPoreBuildMesh(state);
}

/* 단면 뷰 판의 data y (Y-슬라이스 · scene 법선 −Z · constant = 자르는 자리) — 꺼져 있으면 null */
function _demPoreCutY(state) {
  const pl = state.clipPlanes && state.clipPlanes[0];
  if (!pl || !Number.isFinite(pl.constant)) return null;
  if (pl.normal && Math.abs(pl.normal.z + 1) > 1e-9) return null;
  return pl.constant;
}

/* 칸 묶음 짓기 — 단면 뷰가 켜져 있으면 그 자리 (data y = cut) 의 빈 칸 n 층만 불투명 (판을 품은 층 — 판이 칸 면에 걸리면
 * 그 아래 층 — 과 그 뒤 n − 1 층 · 칸 번호로 고른다 → 판이 그 층을 자르면 기공 단면이 또렷하다), 꺼져 있으면 모든 빈 칸을
 * 반투명 안개로 (시선 하나에 칸 ~20 겹 — 불투명도가 크면 통째로 덮인다).  단색 (MeshBasic) · 새 재질에 단면 판을 다시 건다. */
function _demPoreBuildMesh(state) {
  const res = state._demPoreRes;
  if (!res) return null;
  const ui = state.demPore;
  _teardownDemPore(state, true);                    // 옛 칸 묶음 — 입자 흐림은 그대로
  const C = res.centres;
  const cut = _demPoreCutY(state);
  const L = Math.max(1, Math.round(ui.slabLayers || 1));
  let pick = null, stride = 1, shown;
  if (cut != null) {
    // 칸 번호로 고른다 — 실수 창 [cut − ½h, cut + ½h) 는 판이 칸 면에 걸리면 (기본 50 % · ny 짝수) Float32 중심의 반올림에 따라
    // 0 층이나 2 층이 됐다.  kc = 자르는 자리를 품은 층 (면에 걸리면 그 아래 = 판 쪽에 온전히 남는 층) · j = 칸 중심의 층 번호.
    const kc = Math.max(0, Math.min(res.ny - 1, Math.ceil((cut - res.y0) / res.hy - 1e-9) - 1)), k0 = kc - (L - 1);
    pick = [];
    for (let q = 0; q < res.nVoid; q++) {
      const j = Math.round((C[3 * q + 1] - res.y0) / res.hy - 0.5);
      if (j >= k0 && j <= kc) pick.push(q);
    }
    shown = pick.length;
  } else {
    stride = Math.max(1, Math.ceil(res.nVoid / DEM_PORE_MAX_INSTANCES));
    shown = Math.ceil(res.nVoid / stride);
  }
  const opa = cut != null ? 1 : ui.poreOpacity;
  const opaque = opa >= 0.99;
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(res.hx, res.hz, res.hy),                // three 축: x · data z (위) · data y
    new THREE.MeshBasicMaterial({ color: DEM_PORE_COL, transparent: !opaque, opacity: opa, depthWrite: opaque }),
    shown);
  const A = mesh.instanceMatrix.array;
  for (let w = 0; w < shown; w++) {
    const q = pick ? pick[w] : w * stride, o = 16 * w;
    A[o] = 1; A[o + 5] = 1; A[o + 10] = 1; A[o + 15] = 1;          // 단위 크기 · 회전 없음
    A[o + 12] = C[3 * q]; A[o + 13] = C[3 * q + 2]; A[o + 14] = C[3 * q + 1];   // µm (x, y, z) → three (x, z, y)
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.frustumCulled = false;                       // 인스턴스 경계구 없이도 늘 그린다
  mesh.renderOrder = 2;
  mesh.userData.isDemPore = true;                   // 장식 (isDecoration) 이 아니다 → Screenshot PNG 에 들어간다
  mesh.userData.statusInfo = { section: cut != null, cut, layers: L, shown, stride, opacity: opa };
  state.demPoreGroup = mesh;
  if (state.scene) state.scene.add(mesh);
  const pop = cut != null ? ui.particleOpacitySection : ui.particleOpacity;          // 보기마다 따로 (조작 막대도 따라간다)
  _demPoreFade(state, pop, false);
  const popEl = document.getElementById('dem-pore-pop'), popV = document.getElementById('dem-pore-pop-val');
  if (popEl) popEl.value = String(Math.round(pop * 100));
  if (popV) popV.textContent = pop.toFixed(2);
  const st = document.getElementById('dem-pore-status');
  if (st) st.innerHTML = demPoreStatusHTML(res, mesh.userData.statusInfo);
  if (state.applyClip) state.applyClip();           // 단면 뷰 (Y-슬라이스) — 새 칸 재질에도
  return mesh;
}

/* 조작 — 격자 (다시 계산 · 캐시) · 기공 불투명도 · 단면 판 두께 · 입자 불투명도 · 단면 뷰 (켜기 · 위치) 를 따라 칸 묶음 다시 짓기 */
function _demPoreWireControls(state) {
  const ui = state.demPore;
  const sel = document.getElementById('dem-pore-grid');
  if (sel) sel.addEventListener('change', () => {
    ui.preset = sel.value;
    setLegend(state, '<b>기공 (빈 공간 · 격자 추정)</b><div style="margin-top:4px;color:#9ca3af">격자 계산 중…</div>');
    setTimeout(() => { if (state.viewMode === 'dem_pore') renderDemPore(state); }, 30);
  });
  const topSel = document.getElementById('dem-pore-top');     // 영역 윗면 — 판 · 입자 윗면 (10-07 · 덜 다져진 프레임의 빈 머리 공간)
  if (topSel) topSel.addEventListener('change', () => {
    ui.top = topSel.value === 'bed_top' ? 'bed_top' : 'plate';
    setLegend(state, '<b>기공 (빈 공간 · 격자 추정)</b><div style="margin-top:4px;color:#9ca3af">격자 계산 중…</div>');
    setTimeout(() => { if (state.viewMode === 'dem_pore') renderDemPore(state); }, 30);
  });
  const op = document.getElementById('dem-pore-op'), opv = document.getElementById('dem-pore-op-val');
  if (op) op.addEventListener('input', () => {
    ui.poreOpacity = Math.max(0.01, Math.min(1, Number(op.value) / 100));
    if (opv) opv.textContent = ui.poreOpacity.toFixed(2);
    const g = state.demPoreGroup, info = g && g.userData.statusInfo;
    if (state.viewMode !== 'dem_pore' || !info || info.section) return;          // 단면 판은 늘 불투명
    const opaque = ui.poreOpacity >= 0.99;            // 재질만 바꾼다 (칸 묶음은 그대로)
    g.material.opacity = ui.poreOpacity;
    g.material.transparent = !opaque;
    g.material.depthWrite = opaque;
    g.material.needsUpdate = true;
    info.opacity = ui.poreOpacity;
    const st = document.getElementById('dem-pore-status');
    if (st && state._demPoreRes) st.innerHTML = demPoreStatusHTML(state._demPoreRes, info);
  });
  const sl = document.getElementById('dem-pore-slab'), slv = document.getElementById('dem-pore-slab-val');
  if (sl) sl.addEventListener('input', () => {
    ui.slabLayers = Math.max(1, Math.min(12, Math.round(Number(sl.value) || 1)));
    if (slv) slv.textContent = `${ui.slabLayers} 층`;
    if (state.viewMode === 'dem_pore' && _demPoreCutY(state) != null) _demPoreBuildMesh(state);
  });
  const pop = document.getElementById('dem-pore-pop'), popv = document.getElementById('dem-pore-pop-val');
  if (pop) pop.addEventListener('input', () => {
    const v = Math.max(0, Math.min(1, Number(pop.value) / 100));
    if (_demPoreCutY(state) != null) ui.particleOpacitySection = v; else ui.particleOpacity = v;     // 지금 보기의 값
    if (popv) popv.textContent = v.toFixed(2);
    _demPoreFade(state, v, false);
  });
  // 단면 뷰 조작은 범례 밖 (늘 있는 요소) — 듣개는 한 번만.  wireControls 의 applyClip 이 먼저 돌아 state.clipPlanes 가 새 값이다.
  if (!state._demPoreClipHooked) {
    const onClip = () => {
      if (state.viewMode !== 'dem_pore' || !state._demPoreRes) return;
      const info = state.demPoreGroup && state.demPoreGroup.userData.statusInfo;
      if (_demPoreCutY(state) == null && info && !info.section) return;            // 단면 꺼진 채 막대만 — 모든 칸 묶음 그대로
      _demPoreBuildMesh(state);
    };
    const cOn = document.getElementById('clip-on'), cPos = document.getElementById('clip-pos');
    if (cOn) cOn.addEventListener('change', onClip);
    if (cPos) cPos.addEventListener('input', onClip);
    state._demPoreClipHooked = true;
  }
}

/* ── Tortuosity 후보 경로 여럿 — View Mode "tau_paths" + 그림 창 "All Paths View" (2026-10-07) ─────────────────────────
 * 1저자 보고 그림 (긴급) — 옛 판은 저장된 경로를 하나씩만 그렸다 (Percolating Path < > · Path Only View).
 * 입력 = se_clusters.json (scripts/analyze_contacts.py) 의 관통 클러스터마다 저장된 후보 경로 `paths[]` (최대 30 · τ 낮은 10 · 평균 근처 10 ·
 *   높은 10 — 바닥 · 판 띠 SE 쌍의 최단 경로 · `ids` = SE id 차례 · `tortuosity` = 경로 길이 ÷ 양 끝 z 거리 (x·y 주기 최소상 홉 길이)).
 *   ⇒ τ 는 표의 τ_Dij (calc_tortuosity · 무작위 짝 최대 200 쌍 평균) 와 **같은 정의의 경로별 값** (기하 τ) — 수송 tortuosity 아님 ·
 *   LHS 인계 tortuosity_SE_wall (벽 기준) 과 다른 정의.  값은 다시 계산하지 않는다 (저장값 그대로 · 시험이 식을 대조한다).
 * 그림: 관 = InstancedMesh 원기둥 (홉) + 구 (이음매) · 색 = 한 색상 (파랑) 순차 램프 — 밝음 → 어두움 = τ 작음 → 큼 (dataviz 기준 팔레트
 *   sequential blue 단계 250…700 · 밝은 바탕에서 가장 밝은 칸도 보이게 250 부터) · 가장 작은 τ 경로 = 금색 (COL.PATH · 한 경로 보기와 같은
 *   색) · 1.8 배 굵게.  주기 경계를 넘는 홉 = 양쪽 면에 반 토막씩 (최소상 변위의 절반 — 상자를 가로지르는 긴 관 없음).  SE · AM 흐리게 ·
 *   판 메시 · 한 경로 관 (Percolating Path) 숨김 — 모드를 떠나면 되돌린다.
 * PNG: 메인 Screenshot (화면 그대로 · 범례 빠짐) · 범례 "컬러바 ⬇" (따로 · 논문용 6×) · 그림 창 (투명 · 4× · 컬러바 넣기 = 선택 · 기본 끔 —
 *   랩 원칙: 범례 · 주석은 그림 밖에 둔다 · docs/report_making_principles.md §2).  시험 = webapp/test_tau_paths_view.py
 * ★ 2판 (10-07 · 1저자 "이거 여러개 갱신해서 나올 수 있게 해주고 png 다운로드 할때는 박스 안에서 모두 있게") — 그림 창만 (메인 그대로):
 *   창 안 고르기 (범위 · 경로 수 · τ 작은 순 / 무작위 · ↻ 갱신 = 그 자리에서 다른 경로) · 주기 경계 셋 (기본 = 단위 셀을 경로에 맞춰 옮김 ·
 *   원래 셀 = 면에서 정확히 자름 · 이어 그림 = 옛 펼침) · PNG 잘림 없게 맞춤 (찍는 동안만 시선 방향으로 뒤로).  ⚠ 저장 후보의 출발점이 적다 —
 *   analyze_contacts (L802–852) 는 섞은 바닥 SE 를 하나씩 정해 섞은 위 SE 최대 15 개와 짝지어 30 개가 차면 멈춘다 ⇒ 위 SE 가 15 개 이상이면 바닥
 *   SE 2 개에서만 출발 — 경로가 바닥 한두 점으로 모여 보이는 것은 표본의 성질이다 (그림 창의 고르기가 바꿀 수 없다). */
// 색 램프 (0xRRGGBB · 밝음 → 어두움) — 한 줄 상수 (시험이 잘라 쓴다 · 줄 끝 주석 금지)
const TAUP_RAMP = [0x86b6ef, 0x6da7ec, 0x5598e7, 0x3987e5, 0x2a78d6, 0x256abf, 0x1c5cab, 0x184f95, 0x104281, 0x0d366b];
// τ 작은 N 고르기 (0 = 경로 전부)
const TAUP_TOPS = [0, 5, 10, 20];
const TAUP_DEF_TXT = 'τ = 이 경로 하나의 기하 τ = SE 중심을 잇는 길이 ÷ 양 끝 z 거리 (x·y 주기 최소상 · 끝 = 바닥 · 판 띠의 SE) — 표의 τ_Dij 와 같은 정의 · 수송 tortuosity 아님 · LHS 인계 tortuosity_SE_wall (벽 기준) 과 다른 정의';
const TAUP_SAMPLE_TXT = '후보 = se_clusters.json 에 저장된 표본 — 관통 클러스터마다 바닥 · 판 띠 SE 쌍의 최단 경로 최대 30 개 (낮은 τ 10 · 평균 근처 10 · 높은 τ 10) · τ 분포의 대표 표본이 아니다 (표의 τ_Dij = 무작위 짝 최대 200 쌍의 평균)';
const TAUP_DEFAULT_OPT = { scope: 'all', top: 0, seOpacity: 0.08, amOpacity: 0.12, width: 1, ends: false };
// 그림 창 (All Paths View) 기본 — 경로 수 고르기 (0 = 전부) · 주기 경계 셋 (값 · 이름) · 셀 맞춤 격자 수 · 면 여유 (상자 폭 비) · PNG 맞춤 NDC 여백
const TAUP_VIEW_DEF = {
  ns: [5, 10, 15, 20, 30, 0],
  bounds: [['cell', '상자 안 · 단위 셀을 경로에 맞춰 옮김 (이어 그림)'], ['fold', '상자 안 · 원래 셀 (넘는 홉은 면에서 잘라 반대 면)'],
           ['unwrap', '이어 그림 · 상자 밖 허용']],
  grid: 360, clear: 0.05, margin: 0.04,
};

/* 저장 경로 고르기 — opt.scope = 'all' | 클러스터 번호 (clusters 배열 index · 문자열) · opt.top = 0 (전부) | N (τ 작은 N · 고른 범위 전체에서).
 * 관통 클러스터 (percolating) 의 paths (없으면 옛 형식 path 하나) 만 · id 2 개 미만 · τ 숫자 아님은 빼고 센다 (nSkipped).
 * 반환 {paths (τ 오름차순 · 같으면 먼저 나온 것 — 안정), lo, hi, best (= paths[0] · 금색), nAvail, nSkipped, nClusters,
 *        percClusters [{ci, size, n}] (범위 고르기 목록 — 범위와 무관하게 전부)} */
function tauPathsCollect(clusters, opt) {
  opt = opt || {};
  const scope = opt.scope == null ? 'all' : String(opt.scope);
  const out = [], perc = [];
  let nSkipped = 0;
  (clusters || []).forEach((c, ci) => {
    if (!c || !c.percolating) return;
    const ps = Array.isArray(c.paths) ? c.paths : (c.path ? [c.path] : []);
    const ok = [];
    ps.forEach((p, pi) => {
      const tau = Number(p && p.tortuosity);
      if (!p || !Array.isArray(p.ids) || p.ids.length < 2 || p.tortuosity == null || !Number.isFinite(tau)) { nSkipped++; return; }
      ok.push({ ci, pi, tau, ids: p.ids, category: p.category || '', path_length: p.path_length, z_distance: p.z_distance });
    });
    if (!ok.length) return;
    perc.push({ ci, size: c.size != null ? c.size : (Array.isArray(c.ids) ? c.ids.length : 0), n: ok.length });
    if (scope === 'all' || scope === String(ci)) ok.forEach(p => out.push(p));
  });
  const sorted = out.map((p, k) => [p, k]).sort((a, b) => (a[0].tau - b[0].tau) || (a[1] - b[1])).map(x => x[0]);
  const top = Math.max(0, Math.round(Number(opt.top) || 0));
  const sel = top > 0 ? sorted.slice(0, top) : sorted;
  return { paths: sel, lo: sel.length ? sel[0].tau : null, hi: sel.length ? sel[sel.length - 1].tau : null,
           best: sel.length ? sel[0] : null, nAvail: out.length, nSkipped,
           nClusters: new Set(sel.map(p => p.ci)).size, percClusters: perc };
}

/* 색 축 t = (τ − 최소)/(최대 − 최소) · [0, 1] 로 자른다 · 범위가 한 점이면 0.5 */
function tauPathT(tau, lo, hi) {
  const span = hi - lo;
  if (!(span > 1e-12)) return 0.5;
  return Math.max(0, Math.min(1, (tau - lo) / span));
}

/* t ∈ [0, 1] → 0xRRGGBB — TAUP_RAMP 칸 사이 sRGB 선형 보간 (모든 칸에서 R · G · B 가 줄어든다 = 휘도 단조 감소) · NaN = 밝은 끝 */
function tauPathColor(t) {
  t = Math.max(0, Math.min(1, Number(t) || 0));
  const n = TAUP_RAMP.length - 1, x = t * n, i = Math.min(n - 1, Math.floor(x)), f = x - i;
  const a = TAUP_RAMP[i], b = TAUP_RAMP[i + 1];
  const ch = s => Math.round(((a >> s) & 255) * (1 - f) + ((b >> s) & 255) * f);
  return (ch(16) << 16) | (ch(8) << 8) | ch(0);
}

/* 경로 하나 → 그릴 조각 (data µm [x, y, z]).  홉 = 최소상 변위 (x · y 주기 · z 비주기 — analyze_contacts 의 홉 길이와 같다).
 * unwrap = false: 넘는 홉 (최소상 변위 ≠ 단순 차) 은 a → a + d/2 · b − d/2 → b 두 반 토막 (상자를 가로지르는 긴 관 없음).
 * unwrap = true : 한 조각 — 첫 SE 자리에서 최소상 변위를 이어 붙인다 (Path Only View 와 같은 펼침).
 * 입자 목록에 없는 id 에서 끊는다 (점 하나만 남은 조각은 버림).
 * 반환 {pieces, nHops, nWrap, nMissing, lengthUm (= Σ 최소상 홉 길이 = path_length), dzUm (= |z_끝 − z_처음| = z_distance)} */
function tauPathPieces(ids, idIndex, box, unwrap) {
  box = box || {};
  const Lx = Number(box.x_max) - (Number(box.x_min) || 0), Ly = Number(box.y_max) - (Number(box.y_min) || 0);
  const mi = (d, L) => (L > 0 ? d - L * Math.round(d / L) : d);
  const pieces = [];
  let cur = null, prevRaw = null, prevDraw = null, first = null, last = null;
  let nHops = 0, nWrap = 0, nMissing = 0, len = 0;
  for (const id of (ids || [])) {
    const p = idIndex ? idIndex[id] : null;
    const x = p ? Number(p.x) : NaN, y = p ? Number(p.y) : NaN, z = p ? Number(p.z) : NaN;
    if (!(Number.isFinite(x) && Number.isFinite(y) && Number.isFinite(z))) {
      nMissing++;
      if (cur && cur.length >= 2) pieces.push(cur);
      cur = null; prevRaw = null; prevDraw = null;
      continue;
    }
    const raw = [x, y, z];
    if (first === null) first = raw;
    last = raw;
    if (!prevRaw) { cur = [raw.slice()]; prevRaw = raw; prevDraw = raw.slice(); continue; }
    const dxr = x - prevRaw[0], dyr = y - prevRaw[1];
    const d = [mi(dxr, Lx), mi(dyr, Ly), z - prevRaw[2]];
    const wrapped = Math.abs(d[0] - dxr) > 1e-9 || Math.abs(d[1] - dyr) > 1e-9;
    nHops++;
    len += Math.hypot(d[0], d[1], d[2]);
    if (unwrap) {
      const q = [prevDraw[0] + d[0], prevDraw[1] + d[1], prevDraw[2] + d[2]];
      cur.push(q);
      prevDraw = q;
      if (wrapped) nWrap++;
    } else if (wrapped) {
      nWrap++;
      cur.push([prevRaw[0] + d[0] / 2, prevRaw[1] + d[1] / 2, prevRaw[2] + d[2] / 2]);
      pieces.push(cur);
      cur = [[x - d[0] / 2, y - d[1] / 2, z - d[2] / 2], raw.slice()];
      prevDraw = raw.slice();
    } else {
      cur.push(raw.slice());
      prevDraw = raw.slice();
    }
    prevRaw = raw;
  }
  if (cur && cur.length >= 2) pieces.push(cur);
  return { pieces, nHops, nWrap, nMissing, lengthUm: len, dzUm: (first && last) ? Math.abs(last[2] - first[2]) : NaN };
}

/* 컬러바 눈금 — 끝 = 실제 최소 · 최대 (소수 둘째) · 안쪽 = 1·2·5 간격 (끝에서 0.15 이상 · 서로 0.15 이상) · 모두 5 개 이하 (7–8 개는 많다 —
 * report_making_principles §2) · 안쪽 라벨은 꼬리 0 없이 (1.50 → 1.5) */
function tauPathsTicks(lo, hi) {
  const f2 = v => Number(v).toFixed(2);
  if (!(Number.isFinite(lo) && Number.isFinite(hi))) return [];
  if (!(hi - lo > 1e-9)) return [{ p: 0.5, label: f2(lo) }];
  const span = hi - lo, raw = span / 3;
  const mag = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / mag;
  const step = (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * mag;
  const dec = Math.max(0, -Math.floor(Math.log10(step) + 1e-9));
  const out = [{ p: 0, label: f2(lo) }];
  let lastP = 0;
  for (let k = Math.ceil(lo / step - 1e-9); k * step < hi - 1e-9; k++) {
    const v = k * step, p = (v - lo) / span;
    if (p >= 0.15 && p <= 0.85 && p - lastP >= 0.15) {
      let s = v.toFixed(dec);
      if (s.indexOf('.') >= 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
      out.push({ p, label: s });
      lastP = p;
    }
  }
  out.push({ p: 1, label: f2(hi) });
  return out;
}

/* 논문용 컬러바 스펙 (그림 글자 = 영문) — 색 함수 = 관 색 (exportColorbarPNG · tauPathsCompositePNG 가 같은 사상).
 * 그림 창 고르기 (tauPathsViewCol · nScope 있음) 면 부제가 그 집합을 말한다: 무작위 = "n of N … (random subset, seed s); gold = lowest τ in this figure" ·
 * τ 작은 순 일부 = "n lowest-τ of N" · 전부 (또는 메인 고르기) = 옛 문구 그대로 */
function tauPathsColorbarSpec(col) {
  const n = (col && col.paths) ? col.paths.length : 0;
  const N = (col && col.nScope != null) ? col.nScope : n;
  const which = (col && col.mode === 'rand' && n < N)
    ? n + ' of ' + N + ' stored candidate paths (random subset, seed ' + col.seed + '); gold = lowest τ in this figure.'
    : (n < N ? n + ' lowest-τ of ' + N + ' stored candidate paths; gold = lowest τ.' : n + ' stored candidate paths; gold = lowest τ.');
  return {
    colorFn: tauPathColor,
    title: 'Geometric tortuosity τ of candidate SE paths (path length / Δz)',
    short: 'Geometric τ (path length / Δz)',
    ticks: tauPathsTicks(col ? col.lo : NaN, col ? col.hi : NaN),
    sub: 'Per-path value with the same definition as τ_Dij in the case table (SE centres, x·y periodic minimum image) — not the transport tortuosity.  '
       + which,
  };
}

/* PNG 파일 이름 — tau_paths_n<경로 수>_tau<최소>-<최대>.png · 그림 창 무작위 고르기 = …_rand<seed>.png (갱신해 이어 받아도 덮어쓰지 않게) */
function tauPathsPngName(col) {
  const f2 = v => Number(v).toFixed(2);
  const rand = (col && col.mode === 'rand' && col.seed != null) ? '_rand' + col.seed : '';
  return 'tau_paths_n' + ((col && col.paths) ? col.paths.length : 0) + '_tau' + f2(col && col.lo) + '-' + f2(col && col.hi) + rand + '.png';
}

/* 범례 — 조작 (범위 · τ 작은 N) · 수 · τ 범위 · 램프 · 금색 · 정의 · 표본 · 주기 반 토막 · 경고 · 막대 (SE · AM 불투명도 · 관 굵기) ·
 * 끝점 · 컬러바 ⬇ · 그림 창 · Screenshot 안내.  st = buildTauPathsGroup 의 st (없으면 그리기 전) */
function tauPathsLegendHtml(col, st, opt) {
  opt = Object.assign({}, TAUP_DEFAULT_OPT, opt || {});
  const css = 'background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:1px 2px;font-size:11px';
  const sel = (id, cur, opts) => '<select id="' + id + '" style="' + css + '">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('')
    + '</select>';
  const f2 = v => Number(v).toFixed(2);
  const L = ['<b>Tortuosity 후보 경로 (여럿)</b>'];
  const scopes = [['all', '모든 관통 클러스터']].concat((col.percClusters || []).map(c =>
    [String(c.ci), '클러스터 #' + c.ci + ' (' + c.size + ' SE · ' + c.n + ' 경로)']));
  L.push('<div style="display:flex;flex-wrap:wrap;gap:3px;align-items:center;margin:3px 0">' + sel('taup-scope', opt.scope, scopes)
    + sel('taup-top', opt.top, TAUP_TOPS.map(n => [n, n ? 'τ 작은 ' + n + ' 개' : '경로 전부'])) + '</div>');
  if (!col.paths || !col.paths.length) {
    L.push('<i style="color:#fbbf24">저장된 후보 경로 없음 — 이 범위에 관통 클러스터가 없거나 se_clusters.json 에 경로가 없다 '
      + '(접촉 분석 단계 산출물 · atom 만 올린 케이스에는 없다)</i>');
    return L.join('<br>');
  }
  const b = col.best;
  L.push('<b>경로 ' + col.paths.length + ' 개</b> (저장된 ' + col.nAvail + ' 개 중) · 관통 클러스터 ' + col.nClusters + ' 개 · τ '
    + f2(col.lo) + ' – ' + f2(col.hi));
  const grad = TAUP_RAMP.map(h => '#' + h.toString(16).padStart(6, '0')).join(', ');
  L.push('<span style="display:flex;align-items:center;gap:4px;margin:2px 0"><span>' + f2(col.lo) + '</span>'
    + '<span style="flex:1;height:9px;border-radius:2px;background:linear-gradient(to right, ' + grad + ')"></span>'
    + '<span>' + f2(col.hi) + '</span></span>');
  L.push('<span style="color:#ffd700">━</span> 금색 · 굵게 = 가장 작은 τ (' + f2(b.tau) + ' · 클러스터 #' + b.ci + ') · 나머지 = τ 색 '
    + '(밝음 → 어두움 = τ 작음 → 큼)');
  L.push('<span style="color:#9ca3af">' + TAUP_DEF_TXT + '</span>');
  L.push('<span style="color:#9ca3af">' + TAUP_SAMPLE_TXT + '</span>');
  if (st && st.nWrap) L.push('주기 경계를 넘는 홉 ' + st.nWrap + ' 개 = 양쪽 면에 반 토막씩 (상자를 가로지르는 긴 관 없음 · 그림 창의 "주기 경계" = '
    + '셀을 경로에 맞춰 옮김 · 면에서 잘라 반대 면 · 이어 그림)');
  if (st && st.nMissing) L.push('<span style="color:#fbbf24">⚠ 모르는 id ' + st.nMissing + ' 개 (입자 목록에 없음) — 그 자리에서 관을 끊었다</span>');
  if (col.nSkipped) L.push('<span style="color:#fbbf24">⚠ 쓸 수 없는 저장 경로 ' + col.nSkipped + ' 개 (id 2 개 미만 · τ 없음) 는 뺐다</span>');
  const pct = v => Math.round(Math.max(0, Math.min(1, Number(v))) * 100);
  L.push('<label style="display:block;margin-top:3px;font-size:11.5px">SE 불투명도 <span id="taup-se-op-val">' + f2(opt.seOpacity) + '</span></label>'
    + '<input type="range" id="taup-se-op" min="0" max="100" step="1" value="' + pct(opt.seOpacity) + '">'
    + '<label style="display:block;font-size:11.5px">AM 불투명도 (0 = 숨김) <span id="taup-am-op-val">' + f2(opt.amOpacity) + '</span></label>'
    + '<input type="range" id="taup-am-op" min="0" max="100" step="1" value="' + pct(opt.amOpacity) + '">'
    + '<label style="display:block;font-size:11.5px">관 굵기 <span id="taup-width-val">' + Number(opt.width).toFixed(1) + '×</span></label>'
    + '<input type="range" id="taup-width" min="50" max="300" step="10" value="' + Math.round(Number(opt.width) * 100) + '" style="accent-color:#ffd700">'
    + '<label style="display:block;font-size:11.5px"><input type="checkbox" id="taup-ends"' + (opt.ends ? ' checked' : '')
    + '> 끝점 (바닥 = 청록 · 위 = 빨강)</label>');
  L.push('<button id="taup-cbar" class="data-modal-btn" title="이 그림의 τ 색 눈금을 논문용 6× PNG 로 (그림과 따로 — 슬라이드에서 편집 가능)">컬러바 ⬇</button> '
    + '<button id="taup-modal" class="data-modal-btn" title="경로만 그린 창 — 창 안에서 경로 고르기 · ↻ 갱신 · 상자 안 (주기 셀 맞춤) · PNG 다운로드 (투명 · 4× · 잘림 없게 맞춤) · 컬러바 넣기 선택">🖼 그림 창 (PNG)</button>');
  L.push('<span style="color:#9ca3af;font-size:10.5px">Screenshot = 화면 그대로 PNG (범례 · 컬러바는 안 들어간다) — 컬러바는 "컬러바 ⬇" 로 따로 · '
    + '"🖼 그림 창" = 경로를 그린 창에서 PNG (컬러바 넣기 선택) · 판 메시 · 한 경로 관 (Percolating Path) 은 이 보기에서 숨김</span>');
  return L.join('<br>');
}

/* 관 굵기 기준 — 상자 x · y 중 긴 쪽 × 0.0045 (50 µm 상자 → 0.225 µm) */
function tauPathsBaseRadius(box) {
  box = box || {};
  const Lx = Number(box.x_max) - (Number(box.x_min) || 0), Ly = Number(box.y_max) - (Number(box.y_min) || 0);
  const L = Math.max(Lx > 0 ? Lx : 0, Ly > 0 ? Ly : 0);
  return L > 0 ? 0.0045 * L : 0.2;
}

/* 관 묶음 짓기 (메인 · 그림 창 공용) — col = tauPathsCollect 결과 · o = {width, ends, unwrap, radius, cell}.
 * 원기둥 = 홉 (조각의 이웃 점) · 구 = 이음매 (조각의 점) · 금색 경로 (col.best) 는 따로 (굵게 · 빛남) · 끝점 = 청록 (바닥) · 빨강 (위).
 * o.cell = {x0, y0, Lx, Ly} (그림 창 'cell' · 'fold') — 경로마다 이어 그린 뒤 그 셀 안으로 접는다 (넘는 홉 = 면에서 정확히 잘라 반대 면 ·
 *   tauPathsFoldPieces) · 없으면 옛 그대로 (메인 = 반 토막 · o.unwrap = 이어 그림).
 * 각 InstancedMesh userData.kind ('seg' · 'joint' · 'segBest' · 'jointBest' · 'ends') · instPath (인스턴스 → col.paths 번호).
 * 반환 {group, pts (그린 점 data µm — 이음매 · 끝점 · PNG 맞춤이 쓴다), st: {nSeg, nSegBest, nWrap, nMissing, nCut (면에서 자른 곳), nCutPaths, r0, rBest}} */
function buildTauPathsGroup(col, idIndex, box, o) {
  o = o || {};
  const r0 = (o.radius > 0 ? o.radius : tauPathsBaseRadius(box)) * (o.width > 0 ? o.width : 1), rBest = 1.8 * r0;
  const lists = { seg: [], joint: [], segBest: [], jointBest: [], ends: [] };
  let nWrap = 0, nMissing = 0, nCut = 0, nCutPaths = 0;
  (col.paths || []).forEach((p, k) => {
    const isBest = p === col.best;
    const pc = tauPathPieces(p.ids, idIndex, box, !!(o.unwrap || o.cell));
    nWrap += pc.nWrap; nMissing += pc.nMissing;
    let pieces = pc.pieces;
    if (o.cell) {
      const fp = tauPathsFoldPieces(pieces, o.cell);
      pieces = fp.pieces;
      nCut += fp.nCut;
      if (fp.nCut) nCutPaths++;
    }
    const color = isBest ? COL.PATH : tauPathColor(tauPathT(p.tau, col.lo, col.hi));
    const S = isBest ? lists.segBest : lists.seg, J = isBest ? lists.jointBest : lists.joint;
    pieces.forEach(piece => {
      for (let i = 0; i + 1 < piece.length; i++) S.push({ a: piece[i], b: piece[i + 1], color, k });
      piece.forEach(q => J.push({ a: q, color, k }));
    });
    if (o.ends && pieces.length) {
      const lp = pieces[pieces.length - 1];
      lists.ends.push({ a: pieces[0][0], color: 0x22d3ee, k }, { a: lp[lp.length - 1], color: 0xf87171, k });
    }
  });
  const group = new THREE.Group();
  group.userData.isTauPaths = true;
  const up = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(), B = new THREE.Vector3(), d = new THREE.Vector3();
  const mid = new THREE.Vector3(), sc = new THREE.Vector3(), m4 = new THREE.Matrix4(), col3 = new THREE.Color();
  const qI = new THREE.Quaternion(), q = new THREE.Quaternion();
  const mat = (best) => new THREE.MeshPhongMaterial(best
    ? { color: 0xffffff, emissive: COL.PATH, emissiveIntensity: 0.25, shininess: 40 }
    : { color: 0xffffff, shininess: 30 });
  const mk = (kind, list, cyl, r, best) => {
    if (!list.length) return;
    const geo = cyl ? new THREE.CylinderGeometry(1, 1, 1, 10, 1, false) : new THREE.SphereGeometry(1, 12, 8);
    const im = new THREE.InstancedMesh(geo, mat(best), list.length);
    list.forEach((e, i) => {
      A.set(e.a[0], e.a[2], e.a[1]);                          // data (x, y, z) → THREE (x, z, y) — 입자 구와 같은 규약
      if (cyl) {
        B.set(e.b[0], e.b[2], e.b[1]);
        d.subVectors(B, A);
        const len = d.length();
        if (len > 0) d.divideScalar(len); else d.copy(up);
        q.setFromUnitVectors(up, d);
        mid.addVectors(A, B).multiplyScalar(0.5);
        sc.set(r, Math.max(len, 1e-6), r);
        m4.compose(mid, q, sc);
      } else {
        sc.set(r, r, r);
        m4.compose(A, qI, sc);
      }
      im.setMatrixAt(i, m4);
      im.setColorAt(i, col3.setHex(e.color));
    });
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
    im.frustumCulled = false;                                  // 인스턴스가 상자 전체에 퍼진다 — 기본 경계구로 잘리지 않게
    im.renderOrder = best ? 4 : 3;
    im.userData.kind = kind;
    im.userData.instPath = list.map(e => e.k);
    group.add(im);
  };
  mk('seg', lists.seg, true, r0, false);
  mk('joint', lists.joint, false, r0, false);
  mk('segBest', lists.segBest, true, rBest, true);
  mk('jointBest', lists.jointBest, false, rBest, true);
  mk('ends', lists.ends, false, 2.2 * r0, false);
  const pts = lists.joint.concat(lists.jointBest, lists.ends).map(e => e.a);
  return { group, pts, st: { nSeg: lists.seg.length + lists.segBest.length, nSegBest: lists.segBest.length, nWrap, nMissing, nCut, nCutPaths, r0, rBest } };
}

/* 입자 흐리게 — 처음 재질 값을 한 번 적어 두고 (되돌리기용 · 그때 본래 색으로 다시 칠함) SE · AM (그 밖 이름 = AM 쪽) 불투명도.
 * 깊이 쓰기 끔 = 뒤의 관이 비친다 · 불투명도 0 = 숨김 (체크박스로 숨긴 상은 그대로 숨김). */
function _tauPathsFade(state, seOpa, amOpa) {
  ['AM_P', 'AM_S', 'SE', 'OTHER'].forEach(t => {
    const m = state.meshes && state.meshes[t];
    if (!m || !m.material) return;
    const mat = m.material;
    if (!mat.userData) mat.userData = {};
    if (!mat.userData._tauPathsSaved) {
      mat.userData._tauPathsSaved = { opacity: mat.opacity, transparent: mat.transparent, depthWrite: mat.depthWrite, visible: m.visible };
      if (m.userData && m.userData.particles && m.setColorAt) {          // 앞 모드의 색이 남지 않게 — 상별 본래 색 (atom 만 = 회색)
        const base = new THREE.Color(m.userData.baseColor != null ? m.userData.baseColor : 0xffffff);
        m.userData.particles.forEach((_, i) => m.setColorAt(i, base));
        if (m.instanceColor) m.instanceColor.needsUpdate = true;
      }
    }
    const o = Math.max(0, Math.min(1, Number(t === 'SE' ? seOpa : amOpa) || 0));
    mat.opacity = o;
    mat.transparent = o < 1;
    mat.depthWrite = o >= 1;
    mat.needsUpdate = true;
    const cb = (typeof document !== 'undefined' && document.querySelector)
      ? document.querySelector(`.viewer-controls input[data-layer="${t}"]`) : null;
    m.visible = o > 0 && (cb ? cb.checked : true);
  });
}

/* 걷기 — 관 묶음 제거 (GPU 자원 해제) · keepFade 가 아니면 입자 재질 · 보임을 처음 값으로 · 한 경로 관 다시 보이게 */
function _teardownTauPaths(state, keepFade) {
  const g = state.tauPathsGroup;
  if (g) {
    if (state.scene) state.scene.remove(g);
    g.traverse(o => {
      if (o.isInstancedMesh && o.dispose) o.dispose();
      if (o.geometry && o.geometry.dispose) o.geometry.dispose();
      if (o.material && o.material.dispose) o.material.dispose();
    });
    state.tauPathsGroup = null;
  }
  if (keepFade) return;
  if (state.pathGroup) state.pathGroup.visible = true;
  ['AM_P', 'AM_S', 'SE', 'OTHER'].forEach(t => {
    const m = state.meshes && state.meshes[t];
    const sv = m && m.material && m.material.userData && m.material.userData._tauPathsSaved;
    if (!sv) return;
    m.material.opacity = sv.opacity;
    m.material.transparent = sv.transparent;
    m.material.depthWrite = sv.depthWrite;
    m.material.needsUpdate = true;
    m.visible = sv.visible;
    delete m.material.userData._tauPathsSaved;
  });
}

/* 옵션 객체 — 객체 하나를 계속 쓴다 (범례 듣개가 붙잡은 객체 = 그리기 · 그림 창이 읽는 객체) · 빠진 키만 기본값으로 채운다.
 * ⚠ 새 객체로 바꾸면 범례를 다시 쓰지 않는 갱신 (굵기 · 끝점) 이 옛 객체를 고치고 그리기는 새 객체를 읽어 조작이 먹지 않는다 (시험 R10). */
function tauPathsOpt(state) {
  const opt = state._tauPathsOpt || (state._tauPathsOpt = {});
  Object.keys(TAUP_DEFAULT_OPT).forEach(k => { if (opt[k] === undefined) opt[k] = TAUP_DEFAULT_OPT[k]; });
  return opt;
}

/* 그리기 — 고르기 (없는 클러스터 번호면 모든 관통 클러스터) · 관 묶음 · 입자 흐림 · 판 · 한 경로 관 숨김 · 범례 · 조작 · 단면 판.
 * keepLegend = 범례를 다시 쓰지 않는다 (관 굵기 막대를 끄는 동안 막대 요소가 바뀌면 손에서 빠진다 · 끝점 — 범례 내용은 그대로) */
function renderTauPaths(state, keepLegend) {
  const opt = tauPathsOpt(state);
  _teardownTauPaths(state, true);
  const data = state.data || {};
  const clusters = ((data.clusters || {}).clusters) || [];
  let col = tauPathsCollect(clusters, opt);
  if (opt.scope !== 'all' && !(col.percClusters || []).some(c => String(c.ci) === String(opt.scope))) {
    opt.scope = 'all';
    col = tauPathsCollect(clusters, opt);
  }
  if (state.meshes && state.meshes.MESH) state.meshes.MESH.visible = false;   // 판 메시 숨김 (다음 모드에서 체크박스대로)
  if (state.pathGroup) state.pathGroup.visible = false;                     // 한 경로 관 (금색) 과 섞이지 않게
  _tauPathsFade(state, opt.seOpacity, opt.amOpacity);
  let st = null;
  if (col.paths.length) {
    const built = buildTauPathsGroup(col, state.idIndex || {}, data.box || {}, { width: opt.width, ends: opt.ends, unwrap: false });
    st = built.st;
    state.tauPathsGroup = built.group;
    if (state.scene) state.scene.add(built.group);
  }
  state._tauPathsLast = { col, st };
  if (!keepLegend) {
    setLegend(state, tauPathsLegendHtml(col, st, opt));
    _tauPathsWire(state);
  }
  if (state.applyClip) state.applyClip();                    // 단면 뷰 (Y-슬라이스) — 새 관 재질에도
}

/* 범례 조작 — 범위 · N · 굵기 · 끝점 = 다시 그림 · 불투명도 = 재질만 · 컬러바 ⬇ · 그림 창.  다른 모드에서는 아무것도 안 한다. */
function _tauPathsWire(state) {
  const opt = tauPathsOpt(state);
  const el = id => document.getElementById(id);
  const on = (id, ev, fn) => { const x = el(id); if (x) x.addEventListener(ev, () => { if (state.viewMode === 'tau_paths') fn(x); }); };
  on('taup-scope', 'change', x => { opt.scope = String(x.value || 'all'); renderTauPaths(state); });
  on('taup-top', 'change', x => { opt.top = Math.max(0, Math.round(Number(x.value) || 0)); renderTauPaths(state); });
  on('taup-se-op', 'input', x => {
    opt.seOpacity = Math.max(0, Math.min(1, Number(x.value) / 100));
    const v = el('taup-se-op-val'); if (v) v.textContent = opt.seOpacity.toFixed(2);
    _tauPathsFade(state, opt.seOpacity, opt.amOpacity);
  });
  on('taup-am-op', 'input', x => {
    opt.amOpacity = Math.max(0, Math.min(1, Number(x.value) / 100));
    const v = el('taup-am-op-val'); if (v) v.textContent = opt.amOpacity.toFixed(2);
    _tauPathsFade(state, opt.seOpacity, opt.amOpacity);
  });
  on('taup-width', 'input', x => {
    opt.width = Math.max(0.5, Math.min(3, Number(x.value) / 100));
    const v = el('taup-width-val'); if (v) v.textContent = opt.width.toFixed(1) + '×';
    renderTauPaths(state, true);                              // 관만 다시 — 범례 (끄는 막대) 는 그대로
  });
  on('taup-ends', 'change', x => { opt.ends = !!x.checked; renderTauPaths(state, true); });
  on('taup-cbar', 'click', () => {
    const l = state._tauPathsLast;
    if (l && l.col && l.col.paths.length) exportColorbarPNG(tauPathsColorbarSpec(l.col), 'colorbar_tau_paths.png');
  });
  on('taup-modal', 'click', () => showTauPathsView(state));
}

/* Percolating Path 조작의 "▦ 이 클러스터의 모든 후보 경로" — 화면에서 고른 클러스터 (없으면 모든 관통 클러스터) 로 View Mode 를 바꾼다 */
function tauPathsShowCluster(state, ci) {
  tauPathsOpt(state).scope = Number.isInteger(ci) ? String(ci) : 'all';
  const sel = document.getElementById('view-mode');
  if (sel) {
    sel.value = 'tau_paths';
    sel.dispatchEvent(new Event('change'));
  } else {
    applyViewMode(state, 'tau_paths');
  }
}

/* 컬러바 넣은 PNG — 찍은 그림 (투명) 을 그대로 두고 오른쪽에 세로 막대 (위 = 큰 τ · 어둡게) · 눈금 · 짧은 영문 제목.
 * 글꼴 = 다른 뷰어 컬러바와 같은 Arial (exportColorbarPNG).  반환 Promise<dataURL> */
function tauPathsCompositePNG(imgUrl, spec) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      try {
        const W = img.width, H = img.height, S = Math.max(1, H / 520);
        const gap = 26 * S, barW = 20 * S, labW = 64 * S, titleW = 34 * S, padR = 14 * S;
        const cv = document.createElement('canvas');
        cv.width = Math.round(W + gap + barW + labW + titleW + padR);
        cv.height = H;
        const cx = cv.getContext('2d');
        cx.drawImage(img, 0, 0);
        const x0 = Math.round(W + gap), y0 = Math.round(0.17 * H), y1 = Math.round(0.83 * H), bh = y1 - y0;
        for (let j = 0; j < bh; j++) {
          const t = 1 - j / Math.max(1, bh - 1);
          cx.fillStyle = '#' + spec.colorFn(t).toString(16).padStart(6, '0');
          cx.fillRect(x0, y0 + j, barW, 1.5);
        }
        cx.strokeStyle = '#111111';
        cx.lineWidth = 1.2 * S;
        cx.strokeRect(x0, y0, barW, bh);
        cx.fillStyle = '#111111';
        cx.font = (15 * S) + 'px Arial';
        cx.textAlign = 'left';
        cx.textBaseline = 'middle';
        (spec.ticks || []).forEach(tk => {
          const y = y1 - Math.max(0, Math.min(1, tk.p)) * bh;
          cx.beginPath(); cx.moveTo(x0 + barW, y); cx.lineTo(x0 + barW + 6 * S, y); cx.stroke();
          cx.fillText(String(tk.label), x0 + barW + 9 * S, y);
        });
        cx.save();
        cx.translate(x0 + barW + labW + titleW * 0.5, (y0 + y1) / 2);
        cx.rotate(-Math.PI / 2);
        cx.textAlign = 'center';
        cx.font = '600 ' + (15 * S) + 'px Arial';
        cx.fillText(spec.short || spec.title || 'τ', 0, 0);
        cx.restore();
        resolve(cv.toDataURL('image/png'));
      } catch (e) { reject(e); }
    };
    img.onerror = () => reject(new Error('PNG 를 다시 읽지 못했다'));
    img.src = imgUrl;
  });
}

/* ── 그림 창 (All Paths View) 도우미 — 2판 (10-07) · 순수 함수 (node 로 시험) ─────────────────────────────────────────── */

/* 그림 창 "무작위" 고르기의 난수 — mulberry32 (seed 정수 → [0, 1) 수열 · 같은 seed = 같은 수열 · 의존성 없음) */
function tauPathsRng(seed) {
  let a = Math.round(Number(seed) || 0) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* 그림 창 고르기 — sorted = 범위의 저장 경로 (τ 오름차순 · tauPathsCollect top 0) · n (0 = 전부) · mode 'tau' | 'rand' · seed (정수).
 * 'tau' = τ 작은 n 개 (지금 판 그대로) · 'rand' = 같은 seed 면 같은 n 개 (mulberry32 · 부분 Fisher–Yates) — τ 오름차순으로 돌려준다 (같은 τ 는 저장 차례 · 안정).
 * n = 0 또는 n ≥ 고를 수 있는 수 = 경로 전부 (all · 다른 조합 없음 — 무작위를 골라도 τ 순 같은 집합 · seed 없음).
 * 반환 {paths, all, mode (실제 · 'tau' | 'rand'), seed (무작위일 때만 · 아니면 null)} */
function tauPathsPick(sorted, n, mode, seed) {
  const src = sorted || [];
  const N = src.length;
  n = Math.max(0, Math.round(Number(n) || 0));
  if (!n || n >= N) return { paths: src.slice(), all: true, mode: 'tau', seed: null };
  if (mode !== 'rand') return { paths: src.slice(0, n), all: false, mode: 'tau', seed: null };
  const sd = Math.max(0, Math.round(Number(seed) || 0));
  const rnd = tauPathsRng(sd);
  const idx = src.map((_, i) => i);
  for (let i = 0; i < n; i++) {
    const j = i + Math.floor(rnd() * (N - i));
    const t = idx[i]; idx[i] = idx[j]; idx[j] = t;
  }
  return { paths: idx.slice(0, n).sort((a, b) => a - b).map(i => src[i]), all: false, mode: 'rand', seed: sd };
}

/* ↻ 갱신 — seed 를 하나씩 올려 지금 보이는 집합 (cur) 과 다른 무작위 집합이 나오는 첫 seed (최대 64 번 · 경로 정체 = 클러스터 번호 : 경로 번호).
 * 다를 수 없으면 (경로 전부) seed + 1 · changed = false.  반환 {seed, changed} */
function tauPathsRefreshSeed(sorted, n, seed, cur) {
  const key = ps => (ps || []).map(p => p.ci + ':' + p.pi).join(',');
  const k0 = key(cur);
  const s0 = Math.max(0, Math.round(Number(seed) || 0));
  for (let d = 1; d <= 64; d++) {
    const pk = tauPathsPick(sorted, n, 'rand', s0 + d);
    if (pk.all) break;
    if (key(pk.paths) !== k0) return { seed: s0 + d, changed: true };
  }
  return { seed: s0 + 1, changed: false };
}

/* 그림 창 고르기 묶음 — ws = 창 상태 {scope, n, mode, seed} (메인 옵션이 아니다).  빈 범위 (없는 클러스터 번호) 면 모든 관통 클러스터 (창 안에서만).
 * 반환 = tauPathsCollect 꼴 (paths · lo · hi · best (= paths[0]) · nAvail · nSkipped · nClusters · percClusters — buildTauPathsGroup · 컬러바 · PNG 이름이
 *   그대로 읽는다) + {scope (실제), nScope (범위의 경로 수), scopeBest (범위 전체의 가장 작은 τ 경로), bestIsScopeMin (금색 τ = 범위 최소 τ),
 *   mode (실제), want (고른 것), seed, all}.  금색 = paths[0] — τ 작은 순이면 범위의 가장 작은 τ · 무작위면 이 그림 안에서 가장 작은 τ */
function tauPathsViewCol(clusters, ws) {
  ws = ws || {};
  let scope = ws.scope == null ? 'all' : String(ws.scope);
  let full = tauPathsCollect(clusters, { scope, top: 0 });
  if (!full.paths.length && scope !== 'all') {
    scope = 'all';
    full = tauPathsCollect(clusters, { scope, top: 0 });
  }
  const pk = tauPathsPick(full.paths, ws.n, ws.mode, ws.seed);
  const ps = pk.paths;
  return {
    paths: ps, lo: ps.length ? ps[0].tau : null, hi: ps.length ? ps[ps.length - 1].tau : null, best: ps.length ? ps[0] : null,
    nAvail: full.nAvail, nSkipped: full.nSkipped, nClusters: new Set(ps.map(p => p.ci)).size, percClusters: full.percClusters,
    scope, nScope: full.paths.length, scopeBest: full.best, bestIsScopeMin: !!(ps.length && full.best && ps[0].tau === full.best.tau),
    mode: pk.mode, want: ws.mode === 'rand' ? 'rand' : 'tau', seed: pk.seed, all: pk.all,
  };
}

/* 접기 — 이어 그린 조각 (data µm) 을 x · y 주기 셀 [x0, x0 + Lx) × [y0, y0 + Ly) 안으로.  홉이 면 (x = x0 + m·Lx · y = y0 + n·Ly) 을 넘는 자리에서
 * 정확히 자르고 (면 위의 점) 반대 면의 같은 자리에서 잇는다 — 한 홉이 x · y 면을 다 넘으면 (모서리) 그 자리를 차례로 모두.  토막마다 상 (image) =
 * 그 토막 가운데 점의 floor ((v − x0) / L) — 면에 닿기만 하고 돌아가는 홉은 자르지 않는다 (반열린 셀 · 끝점 1e-9 안의 교차는 무시).  점 = 닫힌 셀
 * [x0, x0 + L] 안 (면 위 = 그 면 · 떠도는 수 오차는 면에 붙인다).  z 그대로 (비주기) · L ≤ 0 인 축은 접지 않는다.
 * 반환 {pieces, nCut (면에서 자른 곳 수)} — 자르기만 하므로 길이 합은 그대로 */
function tauPathsFoldPieces(pieces, cell) {
  cell = cell || {};
  const x0 = Number(cell.x0) || 0, y0 = Number(cell.y0) || 0, Lx = Number(cell.Lx), Ly = Number(cell.Ly);
  const px = Lx > 0, py = Ly > 0, EPS = 1e-9;
  const out = [];
  let nCut = 0;
  const cross = (ts, va, vb, o, L) => {
    const d = vb - va;
    if (!(Math.abs(d) > 0)) return;
    const ka = Math.floor((va - o) / L), kb = Math.floor((vb - o) / L);
    for (let m = Math.min(ka, kb) + 1; m <= Math.max(ka, kb); m++) {
      const t = (o + m * L - va) / d;
      if (t > EPS && t < 1 - EPS) ts.push(t);
    }
  };
  (pieces || []).forEach(pc => {
    if (!Array.isArray(pc) || pc.length < 2) return;
    let cur = null, ck = null;
    for (let i = 0; i + 1 < pc.length; i++) {
      const a = pc[i], b = pc[i + 1];
      const ts = [0, 1];
      if (px) cross(ts, a[0], b[0], x0, Lx);
      if (py) cross(ts, a[1], b[1], y0, Ly);
      ts.sort((u, v) => u - v);
      const at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
      for (let j = 0; j + 1 < ts.length; j++) {
        const t0 = ts[j], t1 = ts[j + 1];
        if (!(t1 - t0 > EPS)) continue;                          // 같은 자리에서 두 면을 넘음 (모서리) — 길이 0 토막은 건너뛴다
        const pm = at((t0 + t1) / 2);
        const kx = px ? Math.floor((pm[0] - x0) / Lx) : 0, ky = py ? Math.floor((pm[1] - y0) / Ly) : 0;
        const put = q => [px ? Math.min(x0 + Lx, Math.max(x0, q[0] - kx * Lx)) : q[0],
                          py ? Math.min(y0 + Ly, Math.max(y0, q[1] - ky * Ly)) : q[1], q[2]];
        if (!cur || kx !== ck[0] || ky !== ck[1]) {
          if (cur) { if (cur.length >= 2) out.push(cur); nCut++; }
          cur = [put(at(t0))];
          ck = [kx, ky];
        }
        cur.push(put(at(t1)));
      }
    }
    if (cur && cur.length >= 2) out.push(cur);
  });
  return { pieces: out, nCut };
}

/* 셀 맞춤 ('cell') — 이어 그린 경로 (pathsPieces = 경로마다 조각 배열 · data µm) 를 상자에 가장 잘 담는 x · y 주기 셀 자리.
 * 최소화 = 셀 [x_min + s, x_min + s + Lx) 밖에 놓이는 경로 길이 (3D 홉 길이 중 x 가 셀 밖인 몫) 의 합 — 경로마다 정수 상 (Lx 만큼 옮김) 은 따로
 *   (경로 가운데가 셀에 드는 상 · 그 상으로 다 들면 0 · 못 들면 그 상과 이웃 둘 중 최소).  y 도 같은 방식 (따로 — x 와 섞지 않는 분리 탐색).
 * 탐색 = 격자 s ∈ {0, L/G, …, (G−1)L/G} (G = TAUP_VIEW_DEF.grid) · 동률 (밖 길이 같음) 이면 면 여유 (경로 점 ↔ 옆면 최소 거리) 가
 *   TAUP_VIEW_DEF.clear × L 이상인 자리 중 원래 셀에 가장 가까운 것 (원 둘레 거리 · 같으면 먼저 나온 것) · 그런 자리가 없으면 여유가 가장 큰 것.
 * 밖 길이 = 전체 − 닫힌 구간 [A, A + L] 안 길이 — 경로마다 축 좌표를 따라 누적한 길이 (홉마다 길이를 그 좌표 폭에 고르게 · 좌표가 그대로인 홉 =
 *   한 점의 무게) 를 꺾임점 표로 한 번 만들어 이분 탐색 (평가 한 번 = O(log 홉 수) — 300 경로 × 홉 55 에서 수십 ms).
 * 셀보다 넓은 경로 · 어느 자리에서도 다 못 담는 경로는 밖 길이가 남는다 → 그리기가 tauPathsFoldPieces 로 면에서 잘라 반대 면 (상자 안 · 길이 그대로).
 * 반환 {sx, sy (그린 셀의 옮김 µm · (−L/2, L/2]), x0, y0, Lx, Ly, outX, outY (그 자리 밖 길이), outX0, outY0 (옮기지 않을 때), clearX, clearY, nWideX, nWideY} */
function tauPathsCellFit(pathsPieces, box) {
  box = box || {};
  const xmin = Number(box.x_min) || 0, ymin = Number(box.y_min) || 0;
  const Lx = Number(box.x_max) - xmin, Ly = Number(box.y_max) - ymin;
  const G = Math.max(8, Math.round(Number(TAUP_VIEW_DEF.grid) || 360));
  const last = (xs, u, strict) => {                             // xs (오름차순) 에서 u 이하 (strict = 미만) 인 마지막 번호 · 없으면 −1
    let lo = 0, hi = xs.length - 1, r = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (strict ? xs[m] < u : xs[m] <= u) { r = m; lo = m + 1; } else hi = m - 1; }
    return r;
  };
  const axis = (a, lo0, L) => {
    if (!(L > 0)) return { s: 0, out: 0, out0: 0, clear: Infinity, nWide: 0 };
    const P = [];
    (pathsPieces || []).forEach(pieces => {
      const us = [], ev = [], mass = [];
      let tot = 0;
      (pieces || []).forEach(pc => (pc || []).forEach((q, i) => {
        us.push(q[a] - lo0);
        const nx = pc[i + 1];
        if (!nx) return;
        const ua = q[a] - lo0, ub = nx[a] - lo0, len = Math.hypot(nx[0] - q[0], nx[1] - q[1], nx[2] - q[2]);
        tot += len;
        if (Math.abs(ub - ua) > 1e-12) { const m = Math.min(ua, ub), M = Math.max(ua, ub); ev.push([m, len / (M - m)], [M, -len / (M - m)]); }
        else mass.push([ua, len]);
      }));
      if (!us.length) return;
      ev.sort((p, q) => p[0] - q[0]);                          // 누적 길이 C(u) — 꺾임점 · 그 자리 C · 오른쪽 기울기
      const bx = [], bc = [], bs = [];
      let cum = 0, slope = 0;
      ev.forEach(([x, dd]) => {
        if (bx.length) cum += slope * (x - bx[bx.length - 1]);
        slope += dd;
        if (bx.length && x === bx[bx.length - 1]) { bs[bs.length - 1] = slope; } else { bx.push(x); bc.push(cum); bs.push(slope); }
      });
      mass.sort((p, q) => p[0] - q[0]);                        // 점 무게 — 자리 · 누적
      const mx = mass.map(m => m[0]), mc = [];
      mass.reduce((s0, m) => { mc.push(s0 + m[1]); return s0 + m[1]; }, 0);
      const C = u => { const i = last(bx, u, false); return i < 0 ? 0 : (i === bx.length - 1 ? bc[i] : bc[i] + bs[i] * (u - bx[i])); };
      const Mle = (u, strict) => { const i = last(mx, u, strict); return i < 0 ? 0 : mc[i]; };
      P.push({ lo: Math.min(...us), hi: Math.max(...us), tot, inside: (A, B) => C(B) - C(A) + Mle(B, false) - Mle(A, true) });
    });
    const one = (q, s) => {                                     // [밖 길이, 면 여유] — 상 k (가운데가 셀에 드는 상) · 그 이웃 둘
      const k = -Math.floor(((q.lo + q.hi) / 2 - s) / L);
      const lo = q.lo + k * L - s, hi = q.hi + k * L - s;
      if (lo >= 0 && hi <= L) return [0, Math.min(lo, L - hi)];
      let best = Infinity;
      for (let kk = k - 1; kk <= k + 1; kk++) { const A = s - kk * L; best = Math.min(best, q.tot - q.inside(A, A + L)); }
      return [Math.max(0, best), 0];
    };
    const cand = [];
    for (let g = 0; g < G; g++) {
      const s = g * L / G;
      let out = 0, clear = Infinity;
      P.forEach(q => { const r = one(q, s); out += r[0]; clear = Math.min(clear, r[1]); });
      cand.push({ s, out, clear, dist: Math.min(s, L - s) });
    }
    const omin = Math.min(...cand.map(c => c.out));
    const tol = 1e-9 * (1 + Math.max(...cand.map(c => c.out)));
    const tie = cand.filter(c => c.out <= omin + tol);
    const want = Number(TAUP_VIEW_DEF.clear) * L;
    const ok = tie.filter(c => c.clear >= want);
    const pick = ok.length ? ok.reduce((m, c) => (c.dist < m.dist ? c : m))
      : tie.reduce((m, c) => ((c.clear > m.clear + 1e-12 || (Math.abs(c.clear - m.clear) <= 1e-12 && c.dist < m.dist)) ? c : m));
    const s = pick.s > L / 2 ? pick.s - L : pick.s;
    return { s, out: pick.out, out0: cand[0].out, clear: pick.clear, nWide: P.filter(q => q.hi - q.lo > L).length };
  };
  const ax = axis(0, xmin, Lx), ay = axis(1, ymin, Ly);
  return { sx: ax.s, sy: ay.s, x0: xmin + ax.s, y0: ymin + ay.s, Lx, Ly, outX: ax.out, outY: ay.out, outX0: ax.out0, outY0: ay.out0,
           clearX: ax.clear, clearY: ay.clear, nWideX: ax.nWide, nWideY: ay.nWide };
}

/* 맥락 입자 (SE · AM) 를 그린 셀 안으로 — x' = x0 + ((x − x0) mod Lx) (y 같음 · z 그대로 · 반열린 셀).  셀 안 입자는 그대로 (같은 객체) ·
 * 하나도 안 바뀌면 같은 배열 (다시 짓지 않아도 된다) · 원본 입자는 고치지 않는다 (바뀐 것만 새 객체) */
function tauPathsWrapParticles(ps, cell) {
  ps = ps || [];
  if (!cell) return ps;
  const x0 = Number(cell.x0) || 0, y0 = Number(cell.y0) || 0, Lx = Number(cell.Lx), Ly = Number(cell.Ly);
  const w = (v, o, L) => ((!(L > 0) || (v >= o && v < o + L)) ? v : o + ((((v - o) % L) + L) % L));
  let changed = false;
  const out = ps.map(p => {
    const x = w(Number(p.x), x0, Lx), y = w(Number(p.y), y0, Ly);
    if (x === Number(p.x) && y === Number(p.y)) return p;
    changed = true;
    return Object.assign({}, p, { x, y });
  });
  return changed ? out : ps;
}

/* PNG 잘림 없게 맞춤 — 시점 cam = {pos, up, fov (도), aspect, near} 에서 target 을 본 채로 pts (three 좌표) 가 모두 NDC ±(1 − margin) 안 ·
 * 카메라 앞에 들도록 target 에서 뒤로 물러날 거리.  시선 방향으로만 움직이므로 x_c · y_c 는 그대로 · 깊이만 Δ 늘어난다 ⇒
 * Δ = max_p (필요 깊이 − 지금 깊이) (닫힌 꼴 · 되풀이 없음 · 딱 맞게).  필요 없으면 moved = false (당기지는 않는다).
 * 반환 {moved, pos (새 카메라 자리), dist0, dist, worst0 (지금 |NDC| 최대 · 뒤에 있으면 Infinity)} */
function tauPathsFrustumFit(cam, target, pts, margin) {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const nrm = a => { const l = Math.hypot(a[0], a[1], a[2]); return l > 1e-12 ? [a[0] / l, a[1] / l, a[2] / l] : null; };
  const pos = (cam && cam.pos) || [0, 0, 1];
  const f0 = sub(target, pos), dist0 = Math.hypot(f0[0], f0[1], f0[2]);
  const f = nrm(f0);
  if (!f) return { moved: false, pos: pos.slice(), dist0, dist: dist0, worst0: NaN };
  const r = nrm(crs(f, (cam && cam.up) || [0, 1, 0])) || nrm(crs(f, [0, 0, 1])) || [1, 0, 0];   // up ∥ 시선 (똑바로 내려다봄) — 다른 축으로
  const u = crs(r, f);
  const T = Math.tan((Number(cam && cam.fov) || 50) * Math.PI / 360), A = Number(cam && cam.aspect) || 1;
  const m = Math.max(0, Math.min(0.5, Number(margin) || 0)), near = Number(cam && cam.near) > 0 ? Number(cam.near) : 1e-3;
  let need = 0, worst0 = 0;
  (pts || []).forEach(p => {
    const v = sub(p, pos), z = dot(v, f), x = Math.abs(dot(v, r)), y = Math.abs(dot(v, u));
    worst0 = Math.max(worst0, z > near ? Math.max(x / (z * T * A), y / (z * T)) : Infinity);
    need = Math.max(need, Math.max(x / (T * A * (1 - m)), y / (T * (1 - m)), near * 1.01) - z);
  });
  if (!(need > 1e-9 * Math.max(1, dist0))) return { moved: false, pos: pos.slice(), dist0, dist: dist0, worst0 };
  return { moved: true, pos: [pos[0] - f[0] * need, pos[1] - f[1] * need, pos[2] - f[2] * need], dist0, dist: dist0 + need, worst0 };
}

/* 그림 창 정보 줄 — 수 · 고른 방식 · 클러스터 수 · τ 범위 · 금색 (τ 작은 순 = 범위의 가장 작은 τ / 무작위 = 이 그림 안에서 가장 작은 τ · 범위 최소와의
 * 관계) · 램프 · 경로 전부면 "다른 조합 없음" · 셀 옮김 (0 이 아닐 때) · 면에서 자른 곳 (있을 때) · 이어 그림 안내.
 * col = tauPathsViewCol · v = {bound, fit (tauPathsCellFit · 'cell' 때만), st (buildTauPathsGroup 의 st)} */
function tauPathsViewInfoHtml(col, v) {
  v = v || {};
  const f2 = x => Number(x).toFixed(2);
  const um = x => (Math.abs(x) < 0.005 ? '0 µm' : (x > 0 ? '+' : '−') + Math.abs(x).toFixed(2) + ' µm');
  const b = col.best;
  const how = col.all ? '범위의 경로 전부 · 다른 조합 없음'
    : (col.mode === 'rand' ? '범위의 ' + col.nScope + ' 개 중 무작위 · seed ' + col.seed : '범위의 ' + col.nScope + ' 개 중 τ 작은 순');
  const L = ['경로 ' + col.paths.length + ' 개 (' + how + ') · 관통 클러스터 ' + col.nClusters + ' 개 · τ ' + f2(col.lo) + ' – ' + f2(col.hi)];
  // 출발 · 도착 SE 의 서로 다른 수 — 저장 후보는 바닥 SE 몇 개에서만 출발한다 (analyze_contacts) · 경로가 바닥 한두 점으로 모여 보이는 까닭 (갱신이 바꾸지 못한다)
  const nSrc = new Set(col.paths.map(p => p.ids[0])).size, nDst = new Set(col.paths.map(p => p.ids[p.ids.length - 1])).size;
  L.push('출발 (바닥) SE ' + nSrc + ' 개 → 도착 (위) SE ' + nDst + ' 개');
  if (b && col.mode === 'rand') {
    L.push('<span style="color:#b8860b">금색</span> = 이 그림 안에서 가장 작은 τ (' + f2(b.tau) + ' · 클러스터 #' + b.ci + ')'
      + (col.bestIsScopeMin ? ' — 범위 전체의 가장 작은 τ 와 같다'
        : ' — 범위 전체의 가장 작은 τ ' + f2(col.scopeBest ? col.scopeBest.tau : NaN) + ' 는 이 그림에 없다'));
  } else if (b) {
    L.push('<span style="color:#b8860b">금색</span> = 가장 작은 τ (' + f2(b.tau) + ' · 클러스터 #' + b.ci + ')');
  }
  L.push('나머지 = 밝음 → 어두움 = τ 작음 → 큼');
  const f = v.fit, st = v.st || {};
  if (v.bound === 'cell' && f && (Math.abs(f.sx) >= 0.005 || Math.abs(f.sy) >= 0.005)) {
    L.push('x·y 주기 단위 셀을 ' + um(f.sx) + ' · ' + um(f.sy) + ' 옮겨 그림 (같은 침대 · 같은 크기 — 주기 경계라 동등)');
  }
  if ((v.bound === 'cell' || v.bound === 'fold') && st.nCut) {
    L.push((v.bound === 'cell' ? '셀에 다 담기지 않는 경로 ' : '주기 경계를 넘는 경로 ') + st.nCutPaths + ' 개 = 면에서 잘라 반대 면으로 이음 ('
      + st.nCut + ' 곳 · 상자 안)');
  }
  if (v.bound === 'unwrap') L.push('이어 그림 — 경로가 상자 밖으로 나갈 수 있다 (PNG 도 그대로)');
  return L.join(' · ');
}

/* ── Force Chain — 접촉 쌍 색 · 상대 힘 굵기 · 상자 안 (2026-10-07 · 1저자 보고 그림) ───────────────────────────────────────────────
 * 옛 판: 가장 센 5000 개를 노랑 → 빨강 · 굵기 · 불투명도 = (fn − 최소)/(최대 − 최소) → 극단 접촉 하나가 축을 다 차지해 나머지가 전부 옅은 노랑
 *   (PNG = 거의 다 옅은 노랑 · 빨간 토막 하나) · 접촉마다 TubeGeometry 하나 · 주기 경계를 넘는 접촉 = 상자를 가로지르는 긴 관.
 * 입력 = force_chains.json (scripts/analyze_contacts.py L938–961) — 법선력 fn 상위 10 % 접촉 · {p1, p2 (three 좌표 x · z · y · µm · 입자 중심), fn, type ('AM_P-SE' …)}.
 * ⚠ fn 표기는 같은 리포 힘 분포와 scale 배 다르다 — analyze_contacts L956 = fn × 1e6/scale² ("µN" 이라 적음) ↔ dem_analysis_core L1102 = F/scale [N]
 *   (= F × 1e6/scale µN · backfill_am_metrics L96) — 원장 WEB-04.  ⇒ 이 보기는 fn 을 **상대 크기로만** 쓴다 (고르기 · 굵기 · 몫) — 화면 · PNG 어디에도
 *   fn 절대값 · 힘 단위를 적지 않는다 (webapp/test_force_chain_view.py 가 강제).
 * 그림: 가장 센 N 개 (기본 5000 = 옛 판) · 색 = 접촉 쌍 묶음 (AM–AM · AM–SE · SE–SE · 기타) — dataviz 기준 팔레트 1–3 칸 (#2a78d6 · #eb6834 · #1baf7a ·
 *   validate_palette --pairs all: 색각 이상 ΔE 9.2 · 정상 24.0 · 흰 바탕 대비 3:1 아래 (청록 · 주황) 는 범례 글자 (이름 · 수 · 몫) 가 덜어 준다 — 색만으로
 *   가르지 않는다) · 기타 = 회색 · 색은 묶음을 따른다 (끄기 · 수가 바뀌어도 그대로) · "힘" 모드 = 옛 노랑 → 빨강 (HSL) — 단 축은 아래 상대 힘.
 *   굵기 = 상대 힘 t = (fn − p5)/(p95 − p5) 를 [0, 1] 로 자름 (고른 집합의 5 · 95 백분위 — 극단 하나가 나머지를 지우지 않는다) · 반지름 = r0 × (0.35 + 1.65 t) ·
 *   불투명도 = 1 (힘으로 흐리지 않는다).  주기 경계 (x · y) 를 넘는 접촉 = 최소상 변위로 이어 면에서 잘라 반대 면 (tauPathsFoldPieces · 상자 안).
 * 범례 = 묶음마다 수 · 고른 집합 fn 합의 몫 (%) · 고르기 규칙 — 메인 = 체크박스 아래 칸 (fc-panel) · 그림 창 "Force Chain View" = 맥락 SE · AM · 상자 ·
 *   PNG (투명 · 4× · 잘림 없게 맞춤) · 범례 PNG 따로 (랩 원칙: 범례는 그림 밖 — 넣기 = 선택 · 기본 끔). */
const FC_DEF = {
  groups: [['amam', 'AM–AM', 0x2a78d6, 'AM–AM'], ['amse', 'AM–SE', 0xeb6834, 'AM–SE'], ['sese', 'SE–SE', 0x1baf7a, 'SE–SE'], ['other', '기타', 0x898781, 'Other']],
  ns: [500, 1000, 2000, 5000, 0], nDefault: 5000, pLo: 5, pHi: 95,
  rule: '상위 10 % 접촉 (analyze_contacts) 중 가장 센 N 개 · 굵기 = 상대 힘 (5–95 백분위)',
};

/* 접촉 쌍 → 묶음 ('amam' · 'amse' · 'sese' · 'other') — type = 정렬된 두 상 이름 ('AM_P-SE') · AM_P · AM_S = AM · 모르는 이름 · 둘이 아니면 기타 */
function fcGroupOf(type) {
  const ph = String(type == null ? '' : type).split('-').map(s => ((s === 'AM_P' || s === 'AM_S') ? 'AM' : (s === 'SE' ? 'SE' : '')));
  if (ph.length !== 2 || !ph[0] || !ph[1]) return 'other';
  if (ph[0] === 'AM' && ph[1] === 'AM') return 'amam';
  if (ph[0] === 'SE' && ph[1] === 'SE') return 'sese';
  return 'amse';
}

/* 가장 센 n 개 (0 = 전부) — fn 내림차순 · 같으면 먼저 나온 것 (안정) · p1 · p2 (유한한 수 셋) · fn (유한 · ≥ 0) 이 아닌 행은 세고 뺀다.
 * 반환 {drawn, nAll (저장 행 수), nBad (뺀 행 수)} */
function fcSelect(chains, n) {
  const all = Array.isArray(chains) ? chains : [];
  const ok3 = p => Array.isArray(p) && p.length === 3 && p.every(v => typeof v === 'number' && Number.isFinite(v));
  const v = [];
  all.forEach((c, i) => { if (c && ok3(c.p1) && ok3(c.p2) && typeof c.fn === 'number' && Number.isFinite(c.fn) && c.fn >= 0) v.push([c, i]); });
  v.sort((a, b) => (b[0].fn - a[0].fn) || (a[1] - b[1]));
  n = Math.max(0, Math.round(Number(n) || 0));
  return { drawn: (n && n < v.length ? v.slice(0, n) : v).map(x => x[0]), nAll: all.length, nBad: all.length - v.length };
}

/* 백분위 (numpy linear 와 같은 식) — sorted = 오름차순 · q ∈ [0, 100] · 비면 NaN */
function fcPercentile(sorted, q) {
  const a = sorted || [], n = a.length;
  if (!n) return NaN;
  const pos = (n - 1) * Math.max(0, Math.min(100, Number(q))) / 100, lo = Math.floor(pos), hi = Math.ceil(pos);
  return a[lo] + (a[hi] - a[lo]) * (pos - lo);
}

/* 굵기 축 — 고른 집합 fn 의 5 · 95 백분위 (FC_DEF.pLo · pHi) */
function fcScale(drawn) {
  const v = (drawn || []).map(c => c.fn).sort((a, b) => a - b);
  const lo = fcPercentile(v, FC_DEF.pLo), hi = fcPercentile(v, FC_DEF.pHi);
  return { lo, hi };
}

/* 상대 힘 t = (fn − lo)/(hi − lo) 를 [0, 1] 로 자름 · 축이 한 점이면 0.5 */
function fcThickT(fn, lo, hi) {
  if (!(hi - lo > 1e-12)) return 0.5;
  return Math.max(0, Math.min(1, (fn - lo) / (hi - lo)));
}

/* 묶음별 수 · fn 합 · 몫 — 몫 = 묶음 fn 합 / 고른 집합 fn 합 × 100 (상대 · 단위 없음 · 합 100) · 표시 shareTxt = 소수 한 자리 (큰 나머지 반올림 — 합도 100.0).
 * topShare · topKey = 가장 센 접촉 하나의 몫 (%) · 그 묶음 — 몫은 fn 합이라 극단 하나에 끌린다 (굵기 축과 달리) → 범례가 쏠림을 말한다 (≥ 25 %).
 * 반환 {n, groups: [{key, label, color, labelEn, n, sum, share, shareTxt}] (FC_DEF 차례), lo, hi (굵기 축), topShare, topKey} */
function fcStats(drawn) {
  const d = drawn || [];
  const G = FC_DEF.groups.map(g => ({ key: g[0], label: g[1], color: g[2], labelEn: g[3], n: 0, sum: 0 }));
  const at = {};
  G.forEach((g, i) => { at[g.key] = i; });
  d.forEach(c => { const g = G[at[fcGroupOf(c.type)]]; g.n++; g.sum += c.fn; });
  const tot = G.reduce((s, g) => s + g.sum, 0);
  const groups = G.map(g => Object.assign(g, { share: tot > 0 ? 100 * g.sum / tot : 0 }));
  const tenths = groups.map(g => Math.floor(g.share * 10 + 1e-9));
  let left = tot > 0 ? 1000 - tenths.reduce((s, x) => s + x, 0) : 0;
  groups.map((g, i) => [g.share * 10 - tenths[i], i]).sort((a, b) => (b[0] - a[0]) || (a[1] - b[1]))
    .forEach(([_r, i]) => { if (left > 0) { tenths[i]++; left--; } });
  groups.forEach((g, i) => { g.shareTxt = (tenths[i] / 10).toFixed(1); });
  const sc = fcScale(d);
  const top = d.reduce((m, c) => (!m || c.fn > m.fn ? c : m), null);
  return { n: d.length, groups, lo: sc.lo, hi: sc.hi, topShare: (top && tot > 0) ? 100 * top.fn / tot : 0, topKey: top ? fcGroupOf(top.type) : null };
}

/* 접촉 → 그릴 토막 (data µm) — p1 · p2 (three 좌표 x · z · y) 를 data (x, y, z) 로 · 최소상 변위 (x · y 주기 · z 비주기) 로 이어 상자 셀에 접는다
 * (tauPathsFoldPieces — 주기 경계를 넘는 접촉 = 면에서 잘라 반대 면 · 상자를 가로지르는 관 없음 · 그린 길이 = 최소상 거리).
 * 반환 {segs: [{k (drawn 번호), pieces, nCut}], nWrap (최소상 ≠ 단순 차인 접촉 수), nCut (자른 곳 수)} */
function fcSegments(drawn, box) {
  box = box || {};
  const x0 = Number(box.x_min) || 0, y0 = Number(box.y_min) || 0;
  const Lx = Number(box.x_max) - x0, Ly = Number(box.y_max) - y0;
  const cell = { x0, y0, Lx, Ly };
  const mi = (d, L) => (L > 0 ? d - L * Math.round(d / L) : d);
  let nWrap = 0, nCut = 0;
  const segs = (drawn || []).map((c, k) => {
    const a = [Number(c.p1[0]), Number(c.p1[2]), Number(c.p1[1])];
    const b0 = [Number(c.p2[0]), Number(c.p2[2]), Number(c.p2[1])];
    const dx = b0[0] - a[0], dy = b0[1] - a[1], ex = mi(dx, Lx), ey = mi(dy, Ly);
    if (Math.abs(ex - dx) > 1e-9 || Math.abs(ey - dy) > 1e-9) nWrap++;
    const b = [a[0] + ex, a[1] + ey, b0[2]];
    const fp = tauPathsFoldPieces([[a, b]], cell);
    nCut += fp.nCut;
    return { k, pieces: fp.pieces, nCut: fp.nCut };
  });
  return { segs, nWrap, nCut };
}

/* "힘" 색 모드 — 옛 판 색 그대로 (HSL 0.15 → 0 · 채도 1 · 밝기 0.85 → 0.40 = 옅은 노랑 → 진한 빨강 · three.js setHSL 과 같은 hue2rgb) · t = 상대 힘 · 0xRRGGBB */
function fcForceHex(t) {
  t = Math.max(0, Math.min(1, Number(t) || 0));
  const h = 0.15 - t * 0.15, s = 1, l = 0.85 - t * 0.45;
  const q = l <= 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
  const f = x => {
    if (x < 0) x += 1;
    if (x > 1) x -= 1;
    return x < 1 / 6 ? p + (q - p) * 6 * x : (x < 1 / 2 ? q : (x < 2 / 3 ? p + (q - p) * 6 * (2 / 3 - x) : p));
  };
  const ch = v => Math.round(Math.max(0, Math.min(1, v)) * 255);
  return (ch(f(h + 1 / 3)) << 16) | (ch(f(h)) << 8) | ch(f(h - 1 / 3));
}

/* 관 색 — 'group' = 묶음 색 (t 와 무관) · 'force' = fcForceHex(t) */
function fcColorHex(mode, key, t) {
  if (mode === 'force') return fcForceHex(t);
  const g = FC_DEF.groups.find(x => x[0] === key) || FC_DEF.groups[FC_DEF.groups.length - 1];
  return g[2];
}

/* 관 굵기 기준 r0 — 상자 x · y 중 긴 쪽 × 0.004 (50 µm → 0.2 µm) · 상자 없으면 0.2 */
function fcBaseRadius(box) {
  box = box || {};
  const Lx = Number(box.x_max) - (Number(box.x_min) || 0), Ly = Number(box.y_max) - (Number(box.y_min) || 0);
  const L = Math.max(Lx > 0 ? Lx : 0, Ly > 0 ? Ly : 0);
  return L > 0 ? 0.004 * L : 0.2;
}

/* 범례 (메인 칸 = 어두운 바탕 · 조작 포함 / 그림 창 정보 줄 = 밝은 바탕 · 글만) — 머리 (가장 센 N · 저장 수 · 뺀 행) · 고르기 규칙 · (힘 모드) 띠 ·
 * 묶음마다 견본 · 이름 · 수 · 힘 합 몫 · 몫의 뜻 (상대 · 단위 없음) · 주기 경계 접기 · (메인) 범례 PNG · 그림 창.  글자 = 잉크 색 (견본만 묶음 색).
 * ⚠ fn 절대값 · 단위를 적지 않는다 (위 머리 주석) */
function fcLegendHtml(stats, sel, opt, st, light) {
  opt = opt || {};
  st = st || {};
  if (!stats || !stats.n) {
    return '<i style="color:' + (light ? '#b45309' : '#fbbf24') + '">Force chain 자료 없음 — force_chains.json (접촉 분석 단계 산출물) 이 없거나 비었다</i>';
  }
  const muted = light ? '#666' : '#9ca3af';
  const css = 'background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:1px 2px;font-size:11px';
  const selHtml = (id, cur, opts) => '<select id="' + id + '" style="' + css + '">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('') + '</select>';
  const force = opt.color === 'force';
  const head = '가장 센 ' + sel.drawn.length + ' 개';
  const L = ['<b>Force Chain</b> — ' + head + ' (저장 ' + sel.nAll + ' 개 중' + (sel.nBad ? ' · 쓸 수 없는 행 ' + sel.nBad + ' 개는 뺐다' : '') + ')'];
  L.push('<span style="color:' + muted + '">' + FC_DEF.rule + '</span>');
  if (!light) {
    L.push('<div style="display:flex;flex-wrap:wrap;gap:3px;align-items:center;margin:3px 0">'
      + selHtml('fc-color', force ? 'force' : 'group', [['group', '접촉 쌍'], ['force', '힘 (상대 · 옛 색)']])
      + selHtml('fc-n', opt.n, FC_DEF.ns.map(n => [n, n ? n + ' 개' : '전부'])) + '</div>');
  }
  if (force) {
    const grad = [0, 0.25, 0.5, 0.75, 1].map(t => '#' + fcForceHex(t).toString(16).padStart(6, '0')).join(', ');
    L.push('<span style="display:flex;align-items:center;gap:4px;margin:2px 0"><span>약함</span><span style="flex:1;height:9px;border-radius:2px;'
      + 'background:linear-gradient(to right, ' + grad + ')"></span><span>셈</span></span><span style="color:' + muted + '">(색 = 상대 힘 · 5–95 백분위)</span>');
  }
  stats.groups.filter(g => g.n > 0 || g.key !== 'other').forEach(g => {
    const sw = force ? '' : '<span style="display:inline-block;width:16px;height:4px;border-radius:2px;background:#'
      + g.color.toString(16).padStart(6, '0') + ';vertical-align:middle"></span> ';
    const txt = g.label + ' ' + g.n + ' 개 · 힘 합 ' + g.shareTxt + ' %';
    L.push(light ? sw + txt : '<label style="display:flex;align-items:center;gap:4px;font-size:11.5px"><input type="checkbox" id="fc-show-' + g.key + '"'
      + (opt.show && opt.show[g.key] === false ? '' : ' checked') + '> ' + sw + txt + '</label>');
  });
  L.push('<span style="color:' + muted + '">힘 합 = 고른 접촉의 fn 합에서 그 묶음 몫 (상대 · 단위 없음 — force_chains.json 의 fn 표기가 같은 리포 힘 분포와 scale 배 다르다)</span>');
  if (stats.topShare >= 25) {                                    // 몫은 fn 합 — 극단 하나에 끌린다 (굵기 축은 백분위라 그대로)
    const tg = stats.groups.find(g => g.key === stats.topKey);
    L.push('<span style="color:' + (light ? '#b45309' : '#fbbf24') + '">⚠ 가장 센 접촉 하나가 힘 합의 ' + stats.topShare.toFixed(0) + ' % ('
      + (tg ? tg.label : '?') + ') — 몫이 그 하나에 크게 끌린다 (굵기 축은 5–95 백분위라 영향 없음)</span>');
  }
  if (st.nWrap) L.push('<span style="color:' + muted + '">주기 경계를 넘는 접촉 ' + st.nWrap + ' 개 = 면에서 잘라 반대 면 (상자를 가로지르는 관 없음)</span>');
  if (!light) {
    L.push('<button id="fc-legend-png" class="data-modal-btn" title="범례 (묶음 색 · 수 · 몫 · 규칙) 를 논문용 6× PNG 로 — 그림과 따로 (슬라이드에서 편집)">범례 PNG</button> '
      + '<button id="fc-view" class="data-modal-btn" title="Force chain 만 그린 창 — 맥락 SE · AM · 상자 · PNG (투명 · 4× · 잘림 없게 맞춤) · 범례 넣기 선택">🖼 그림 창 (PNG)</button>');
  }
  return L.join(light ? ' · ' : '<br>');
}

/* 범례 PNG 스펙 (그림 글자 = 영문) — 제목 · 줄 (견본 색 · 이름 · 수 · 몫) · 힘 모드 띠 · 뜻 (relative only) — fn 값 · 단위 없음 */
function fcLegendSpec(stats, sel, opt) {
  opt = opt || {};
  const force = opt.color === 'force';
  return {
    title: 'Force chains — strongest ' + sel.drawn.length + ' of the top-10 % contacts',
    mode: force ? 'force' : 'group',
    ramp: force ? [fcForceHex(0), fcForceHex(0.5), fcForceHex(1)] : null,
    rows: stats.groups.filter(g => g.n > 0 || g.key !== 'other').map(g => ({ color: force ? null : g.color, label: g.labelEn, n: g.n, share: g.shareTxt })),
    note: 'Line width = relative normal force (clipped to the 5th–95th percentile of the drawn set); share = fraction of the summed force of the drawn contacts.  '
      + 'Relative values only.'
      + (stats.topShare >= 25 ? '  Note: the single strongest contact carries ' + stats.topShare.toFixed(0) + ' % of the summed force ('
        + ((stats.groups.find(g => g.key === stats.topKey) || {}).labelEn || '?') + ').' : ''),
  };
}

/* PNG 파일 이름 — force_chains_top<N>_<pair|force>[_<보인 묶음>].png (수가 있는 묶음을 하나라도 끄면 보인 묶음을 붙인다) */
function fcPngName(stats, sel, opt) {
  opt = opt || {};
  const show = opt.show || {};
  const has = ((stats && stats.groups) || []).filter(g => g.n > 0);
  const tag = { amam: 'AMAM', amse: 'AMSE', sese: 'SESE', other: 'OTHER' };
  const hidden = has.some(g => show[g.key] === false);
  return 'force_chains_top' + (sel ? sel.drawn.length : 0) + '_' + (opt.color === 'force' ? 'force' : 'pair')
    + (hidden ? '_' + has.filter(g => show[g.key] !== false).map(g => tag[g.key]).join('-') : '') + '.png';
}

/* 메인 옵션 객체 — 객체 하나를 계속 쓴다 (범례 듣개 · 그리기 · 그림 창의 처음 값) · 빠진 키만 기본값으로 */
function fcOpt(state) {
  const o = state._fcOpt || (state._fcOpt = {});
  const def = { color: 'group', n: FC_DEF.nDefault, show: { amam: true, amse: true, sese: true, other: true }, width: 1 };
  Object.keys(def).forEach(k => { if (o[k] === undefined) o[k] = def[k]; });
  return o;
}

/* 관 묶음 짓기 (메인 · 그림 창 공용) — 묶음마다 InstancedMesh 원기둥 (색 = 관 색 · 반지름 = r0 × width × (0.35 + 1.65 t) · 불투명도 1) ·
 * userData.kind 'fcSeg' · group (묶음) · instChain (인스턴스 → drawn 번호) · 보임 = o.show[묶음] (끄기 = 숨김 · 다시 짓지 않는다).
 * 반환 {group, pts: {묶음: [data 점 …]} (PNG 맞춤), st: {nSeg, r0}} */
function buildForceChainGroup(sg, drawn, stats, box, o) {
  o = o || {};
  const r0 = fcBaseRadius(box) * (o.width > 0 ? o.width : 1);
  const lists = {};
  FC_DEF.groups.forEach(g => { lists[g[0]] = []; });
  ((sg && sg.segs) || []).forEach(s => {
    const c = drawn[s.k];
    if (!c) return;
    const g = fcGroupOf(c.type), t = fcThickT(c.fn, stats.lo, stats.hi);
    const color = fcColorHex(o.color, g, t), r = r0 * (0.35 + 1.65 * t);
    s.pieces.forEach(pc => { for (let i = 0; i + 1 < pc.length; i++) lists[g].push({ a: pc[i], b: pc[i + 1], color, r, k: s.k }); });
  });
  const group = new THREE.Group();
  group.userData.isForceChains = true;
  const up = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(), B = new THREE.Vector3(), d = new THREE.Vector3();
  const mid = new THREE.Vector3(), sc = new THREE.Vector3(), m4 = new THREE.Matrix4(), col3 = new THREE.Color(), q = new THREE.Quaternion();
  const pts = {};
  let nSeg = 0;
  Object.keys(lists).forEach(g => {
    const list = lists[g];
    pts[g] = [];
    if (!list.length) return;
    const im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1, false),
      new THREE.MeshPhongMaterial({ color: 0xffffff, shininess: 30, transparent: false, opacity: 1 }), list.length);
    list.forEach((e, i) => {
      A.set(e.a[0], e.a[2], e.a[1]);                            // data (x, y, z) → THREE (x, z, y)
      B.set(e.b[0], e.b[2], e.b[1]);
      d.subVectors(B, A);
      const len = d.length();
      if (len > 0) d.divideScalar(len); else d.copy(up);
      q.setFromUnitVectors(up, d);
      mid.addVectors(A, B).multiplyScalar(0.5);
      sc.set(e.r, Math.max(len, 1e-6), e.r);
      m4.compose(mid, q, sc);
      im.setMatrixAt(i, m4);
      im.setColorAt(i, col3.setHex(e.color));
      pts[g].push(e.a, e.b);
    });
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
    im.frustumCulled = false;
    im.renderOrder = 3;
    im.userData.kind = 'fcSeg';
    im.userData.group = g;
    im.userData.instChain = list.map(e => e.k);
    im.visible = !(o.show && o.show[g] === false);
    group.add(im);
    nSeg += list.length;
  });
  return { group, pts, st: { nSeg, r0 } };
}

/* 걷기 — 관 묶음 제거 (GPU 자원 해제) */
function _teardownForceChains(state) {
  const g = state.forceChainGroup;
  if (!g) return;
  if (state.scene) state.scene.remove(g);
  g.traverse(o => {
    if (o.isInstancedMesh && o.dispose) o.dispose();
    if (o.geometry && o.geometry.dispose) o.geometry.dispose();
    if (o.material && o.material.dispose) o.material.dispose();
  });
  state.forceChainGroup = null;
}

/* 메인 그리기 — 고르기 · 묶음 · 굵기 축 · 상자 안 토막 · 관 · 범례 칸 (fc-panel) · 조작 */
function renderForceChains(state) {
  const opt = fcOpt(state);
  _teardownForceChains(state);
  const box = (state.data || {}).box || {};
  const sel = fcSelect(state._fcData || [], opt.n);
  const stats = fcStats(sel.drawn);
  const sg = fcSegments(sel.drawn, box);
  const built = buildForceChainGroup(sg, sel.drawn, stats, box, { color: opt.color, width: opt.width, show: opt.show });
  state.forceChainGroup = built.group;
  if (state.scene) state.scene.add(built.group);
  state._fcLast = { sel, stats, sg, built };
  if (state.applyClip) state.applyClip();                        // 단면 뷰 (Y-슬라이스) — 새 관 재질에도
  const panel = document.getElementById('fc-panel');
  if (panel) {
    panel.innerHTML = fcLegendHtml(stats, sel, opt, { nWrap: sg.nWrap, nCut: sg.nCut }, false);
    panel.style.display = 'block';
    _fcWire(state);
  }
}

/* 범례 칸 조작 — 색 · 수 = 다시 그림 · 묶음 끄기 = 숨김만 · 범례 PNG · 그림 창.  요소마다 한 번만 단다 (범례를 다시 쓰면 새 요소 = 다시 단다) */
function _fcWire(state) {
  const opt = fcOpt(state);
  const on = (id, ev, fn) => {
    const x = document.getElementById(id);
    if (!x || x['_fcWired_' + ev]) return;
    x['_fcWired_' + ev] = true;
    x.addEventListener(ev, () => fn(x));
  };
  on('fc-color', 'change', x => { opt.color = x.value === 'force' ? 'force' : 'group'; renderForceChains(state); });
  on('fc-n', 'change', x => { opt.n = Math.max(0, Math.round(Number(x.value) || 0)); renderForceChains(state); });
  FC_DEF.groups.forEach(g => on('fc-show-' + g[0], 'change', x => {
    opt.show[g[0]] = !!x.checked;
    if (state.forceChainGroup) state.forceChainGroup.traverse(m => { if (m.isInstancedMesh && m.userData.group === g[0]) m.visible = !!x.checked; });
  }));
  on('fc-legend-png', 'click', () => { const l = state._fcLast; if (l && l.sel.drawn.length) fcLegendPNG(fcLegendSpec(l.stats, l.sel, opt), 'legend_force_chains.png'); });
  on('fc-view', 'click', () => showForceChainView(state));
}

/* force_chains.json 불러오기 (3d-data → force-chains · live · archive 같은 꼴) — 배열이 아니면 빈 배열 */
function fcLoad(state) {
  const url = String(state.dataUrl || '').replace('/3d-data', '/force-chains');
  return fetch(url).then(r => r.json()).then(j => (Array.isArray(j) ? j : []));
}

/* Force Chain 체크박스 — 켬 = (처음 한 번) 불러와 그림 · 범례 칸 보임 / 끔 = 숨김.  stillOn = 불러오는 사이 껐는지 (껐으면 그리지 않는다) */
async function forceChainToggle(state, on, stillOn) {
  const panel = document.getElementById('fc-panel');
  if (!on) {
    if (state.forceChainGroup) state.forceChainGroup.visible = false;
    if (panel) panel.style.display = 'none';
    return;
  }
  if (!state._fcData) {
    try { state._fcData = await fcLoad(state); } catch (e) { console.warn('Force chain data not available:', e); state._fcData = []; }
  }
  if (stillOn && !stillOn()) return;
  if (state.forceChainGroup) {
    state.forceChainGroup.visible = true;
    if (panel) panel.style.display = 'block';
    return;
  }
  renderForceChains(state);
}

/* 범례 그리기 (범례 PNG · 범례 넣은 합성 공용) — cx (2D 문맥) 의 (x, y) 에서 폭 w · S = 배율 · spec = fcLegendSpec · 글자 = 잉크 색 (#111111 · #444444) ·
 * 견본 = 묶음 색 굵은 선 · 힘 모드 = 띠 (weak → strong) · draw = false 면 높이만 잰다.  반환 = 쓴 높이 */
function fcDrawLegend(cx, spec, x, y, w, S, draw) {
  const measure = (wt) => (txt, px) => { cx.font = wt + px + 'px Arial'; return cx.measureText(txt).width; };
  const tFit = fitTextLines(measure('600 '), spec.title, w, 13 * S, 9 * S, 2);
  const nFit = fitTextLines(measure(''), spec.note, w, 9.5 * S, 7 * S, 4);
  let yy = y;
  if (draw) { cx.fillStyle = '#111111'; cx.textAlign = 'left'; cx.textBaseline = 'alphabetic'; cx.font = '600 ' + tFit.px + 'px Arial'; }
  tFit.lines.forEach(ln => { yy += tFit.px * 1.2; if (draw) cx.fillText(ln, x, yy); });
  yy += 6 * S;
  if (spec.mode === 'force') {
    const bw = Math.round(w * 0.7), bh = 10 * S;
    if (draw) {
      for (let i = 0; i < bw; i++) { cx.fillStyle = '#' + fcForceHex(i / Math.max(1, bw - 1)).toString(16).padStart(6, '0'); cx.fillRect(x + i, yy, 1.5, bh); }
      cx.fillStyle = '#444444'; cx.font = 10.5 * S + 'px Arial';
      cx.textAlign = 'left'; cx.fillText('weak', x, yy + bh + 12 * S);
      cx.textAlign = 'right'; cx.fillText('strong', x + bw, yy + bh + 12 * S);
      cx.textAlign = 'left';
    }
    yy += bh + 18 * S;
  }
  (spec.rows || []).forEach(r => {
    const cy = yy + 11 * S;
    if (draw) {
      if (r.color != null) {
        cx.strokeStyle = '#' + r.color.toString(16).padStart(6, '0'); cx.lineWidth = 4 * S; cx.lineCap = 'round';
        cx.beginPath(); cx.moveTo(x + 3 * S, cy - 4 * S); cx.lineTo(x + 25 * S, cy - 4 * S); cx.stroke();
      }
      cx.fillStyle = '#111111'; cx.font = '600 ' + 11.5 * S + 'px Arial'; cx.fillText(r.label, x + 32 * S, cy);
      cx.fillStyle = '#444444'; cx.font = 10.5 * S + 'px Arial';
      cx.fillText('n = ' + r.n + ' · ' + r.share + ' % of summed force', x + 85 * S, cy);
    }
    yy += 18 * S;
  });
  yy += 4 * S;
  if (draw) { cx.fillStyle = '#444444'; cx.font = nFit.px + 'px Arial'; }
  nFit.lines.forEach(ln => { yy += nFit.px * 1.25; if (draw) cx.fillText(ln, x, yy); });
  return yy - y + 6 * S;
}

/* 범례 PNG (따로 · 6× · 흰 바탕 · exportColorbarPNG 와 같은 내려받기) */
function fcLegendPNG(spec, fname) {
  const S = 6, W = 380 * S, pad = 12 * S;
  const mcv = document.createElement('canvas');
  const mh = fcDrawLegend(mcv.getContext('2d'), spec, pad, pad, W - 2 * pad, S, false);
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = Math.round(mh + 2 * pad);
  const cx = cv.getContext('2d');
  cx.fillStyle = '#ffffff';
  cx.fillRect(0, 0, cv.width, cv.height);
  fcDrawLegend(cx, spec, pad, pad, W - 2 * pad, S, true);
  const a2 = document.createElement('a');
  a2.href = cv.toDataURL('image/png');
  a2.download = fname || 'legend_force_chains.png';
  document.body.appendChild(a2);
  a2.click();
  a2.remove();
}

/* 범례 넣은 PNG — 찍은 그림 (투명) 을 그대로 두고 오른쪽에 범례 (세로 가운데 · 배율 = 그림 높이 / 520 · tauPathsCompositePNG 와 같은 짜임).  반환 Promise<dataURL> */
function fcCompositePNG(imgUrl, spec) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      try {
        const W = img.width, H = img.height, S = Math.max(1, H / 520);
        const gap = 26 * S, lw = 300 * S, padR = 14 * S;
        const cv = document.createElement('canvas');
        cv.width = Math.round(W + gap + lw + padR);
        cv.height = H;
        const cx = cv.getContext('2d');
        cx.drawImage(img, 0, 0);
        const lh = fcDrawLegend(cx, spec, 0, 0, lw, S, false);
        fcDrawLegend(cx, spec, Math.round(W + gap), Math.max(0, Math.round((H - lh) / 2)), lw, S, true);
        resolve(cv.toDataURL('image/png'));
      } catch (e) { reject(e); }
    };
    img.onerror = () => reject(new Error('PNG 를 다시 읽지 못했다'));
    img.src = imgUrl;
  });
}

/* ── 반응 ↔ 기계(SE 소성변형·접촉) 공간 상관 팝업 ────────────────
 * Server-rendered figure (scripts/mech_reaction_correlation.py via
 * /mpm-lab/mech-reaction/<pid>.png).  OBSERVATIONAL: the model has NO
 * stress→reaction coupling — j_rxn–coverage is causal (contact = BV area),
 * j_rxn–strain is co-location at the separator side. */
function showMechReactionModal(state) {
  const du = state._dataUrl || '';
  if (!du.includes('/mpm-lab/data/')) {
    alert('반응↔변형 상관은 mpm-lab 저장 payload에서만 지원돼요 (현재 뷰는 미지원).');
    return;
  }
  const base = du.replace('/mpm-lab/data/', '/mpm-lab/mech-reaction/').split('?')[0];
  const png = base + '.png', csv = base + '.csv';
  const ov = document.createElement('div');
  ov.className = 'path-modal-overlay';
  ov.innerHTML =
    `<div class="path-modal" style="max-width:95vw">
      <div style="font-weight:bold;text-align:center;margin-bottom:6px">📊 반응 ↔ 기계(응력/변형·접촉) 공간 상관
        <span style="font-weight:400;color:#666;font-size:12px">— 관찰용 (모델에 응력→반응 커플링 없음)</span></div>
      <img src="${png}" alt="reaction vs mechanics correlation" style="background:#fff"
           onerror="this.insertAdjacentHTML('afterend','<div style=color:#b91c1c;padding:10px>그림 생성 실패 — 이 payload에 j_rxn/strain 데이터가 없을 수 있어요.</div>');this.remove();">
      <div class="path-modal-info">j_rxn–coverage = 접촉(=BV 반응면적) 링크 <b>(z-통제·within-slice 생존)</b> · j_rxn–strain = 분리막쪽 <b>공존</b>(인과 아님)</div>
      <div class="path-modal-actions">
        <a href="${csv}" download style="text-decoration:none;padding:5px 12px;background:#1f2937;color:#e5e7eb;border-radius:6px;font-size:13px">CSV ⬇</a>
        <a href="${png}" download style="text-decoration:none;padding:5px 12px;background:#1f2937;color:#e5e7eb;border-radius:6px;font-size:13px">PNG ⬇</a>
        <button style="padding:5px 14px;background:#374151;color:#e5e7eb;border:none;border-radius:6px;cursor:pointer;font-size:13px">닫기</button>
      </div>
    </div>`;
  const close = () => { ov.remove(); document.removeEventListener('keydown', onEsc); };
  const onEsc = (e) => { if (e.key === 'Escape') close(); };
  ov.addEventListener('click', (e) => { if (e.target === ov) close(); });
  ov.querySelector('.path-modal-actions button').addEventListener('click', close);
  document.addEventListener('keydown', onEsc);
  // no stacking: drop any prior mech-reaction modal before opening this one
  document.querySelectorAll('.path-modal-overlay[data-mech="1"]').forEach((e) => e.remove());
  ov.dataset.mech = '1';
  document.body.appendChild(ov);
}

/* ── MPM 분석 요약 (Analysis Summary) ──────────────────────────
 * Client-side, payload-only (no server round-trip).  One paper-style
 * small-multiples canvas: 전체 분포 (histograms over ALL AM), z별 분포
 * (depth profiles), 손실분담 bars + transport scalars.  Works on any
 * payload that already carries per-AM je/coverage/r/z + step3/econn. */
function showMPMAnalysisSummary(state) {
  const AMs = [];
  ['AM_P', 'AM_S'].forEach(ty => {
    const m = state.meshes && state.meshes[ty];
    if (m && m.userData && m.userData.particles) m.userData.particles.forEach(p => AMs.push(p));
  });
  const mm = (state.data && state.data.mpm_metrics) || {};
  const s3 = mm.step3 || (state.data && state.data.step3) || {};
  const ec = mm.econn_summary || (state.data && state.data.econn_summary) || {};
  const caseName = (state.data && state.data.case) || 'MPM 전극';
  const num = (arr) => arr.filter(v => v !== undefined && v !== null && isFinite(v));
  const covOf = (p) => (p.coverage == null ? NaN : (p.coverage <= 1 ? p.coverage * 100 : p.coverage));
  const jeV = num(AMs.map(p => p.je));
  const covPctAll = num(AMs.map(covOf));
  const rV = num(AMs.map(p => p.r));
  const porosity = (mm.porosity_mpm_pct != null ? mm.porosity_mpm_pct
    : mm.porosity_settled_pct != null ? mm.porosity_settled_pct : mm.porosity_at_target_pct);
  const thickness = (mm.thickness_um != null ? mm.thickness_um : mm.thickness_mpm_um);
  const zMax = Math.max(thickness || 0, ...AMs.map(p => p.z).filter(isFinite), 1);
  // shared 12-bin z-profile used by BOTH the depth charts AND the summary CSV (one source of truth)
  const NB = 12;
  const zbins = Array.from({ length: NB }, (_, i) =>
    ({ z_lo: zMax * i / NB, z_hi: zMax * (i + 1) / NB, jeS: 0, covS: 0, ecS: 0, n: 0, ecN: 0 }));
  AMs.forEach(p => {
    if (!isFinite(p.z)) return;
    const b = zbins[Math.min(NB - 1, Math.floor(p.z / zMax * NB))]; b.n++;
    if (isFinite(p.je)) b.jeS += p.je;
    const cv = covOf(p); if (isFinite(cv)) b.covS += cv;
    if (p.econn !== undefined) { b.ecS += p.econn; b.ecN++; }
  });
  const zJe = zbins.map(b => b.n ? b.jeS / b.n : 0);
  const zCov = zbins.map(b => b.n ? b.covS / b.n : 0);
  const zCnt = zbins.map(b => b.n);
  const zEc = zbins.map(b => b.ecN ? b.ecS / b.ecN : 0);

  // 칩(스칼라) — 집전체 시나리오는 SAME 구조 payload들이 갈리는 유일한 축이라 반드시 노출
  // (bare↔C-SUS 요약이 "차이 없음"으로 보이던 문제: 벌크는 동일한 게 물리 정답, 다른 건 이 두 칩).
  const selC = (s3.collector || {}).selected;
  const pore = s3.pore || {};                                // A6 pore-τ (payload step3.pore)
  const dAll = (mm.additive_dispersion || {}).conductive_all || {};   // A5 분산 (VGCF+SuperP+SDCP 합)
  const fse = s3.field_scale_e || {}, fsi = s3.field_scale_ion || {}, rxn = s3.rxn || {};  // 전류밀도장·STEP4
  const chips = [
    ['σ_e_eff (전자전도도·벌크)', s3.sigma_e_eff_S_cm != null ? Number(s3.sigma_e_eff_S_cm).toExponential(2) + ' S/cm' : '—'],
    ['σ_ion_eff (이온전도도)', s3.sigma_ion_eff_S_cm != null ? Number(s3.sigma_ion_eff_S_cm).toExponential(2) + ' S/cm' : '—'],
    ['κ_eff (열전도·多상, Kapitza무시 상한)', (() => {
      const th = s3.thermal;                                   // ★STEP3 열전도 (payload step3.thermal)
      if (!th || th.k_eff_W_mK == null) return '—';
      let s = Number(th.k_eff_W_mK).toFixed(2) + ' W/m·K';
      if (th.temp_drop_share) {                                // 열 병목 = ΔT/열저항 최대 상 (열류 아님)
        const top = Object.entries(th.temp_drop_share).sort((a, b) => b[1] - a[1])[0];
        if (top) s += ' · 병목 ' + top[0] + ' ' + Math.round(100 * top[1]) + '%';
      }
      return s;
    })()],
    ['R_geom (기하 계면저항)', rGeomText(s3) !== '—' ? rGeomText(s3) + ' Ω·cm²' : (() => {
      //  ★ RGL-01 — 값이 없는 이유 (collector_geom 상태) 를 칩에 남긴다 (unconverged = 보조 솔브 미수렴)
      const st = (((s3.manifest || {}).components || {}).collector_geom || {}).status;
      return (st && st !== 'complete' && st !== 'disabled') ? '— (collector_geom ' + st + ')' : '—';
    })()],
    ['porosity (공극률)', porosity != null ? Number(porosity).toFixed(2) + ' %' : '—'],
    ['thickness (두께)', thickness != null ? Number(thickness).toFixed(1) + ' µm' : '—'],
    ['N (AM 입자수)', String(mm.n_AM || AMs.length)],
    ['econn 연결', ec.connected_pct != null ? Number(ec.connected_pct).toFixed(1) + ' %' : '—'],
    ['carbon clusters', ec.n_carbon_clusters != null ? String(ec.n_carbon_clusters) : '—'],
    ['Coverage (AM 표면 SE 덮임)', (() => {
      // AM_P/AM_S 중 실제 존재하는(>0) 쪽 채택.  ?? 는 0을 통과시켜 버그였음
      // (mono-AM_P payload에선 coverage_AM_S_*=0.0 → H0.0/T0.0 로 나왔음).
      const pick = (a, b) => {
        const av = (typeof a === 'number' && a > 0) ? a : null;
        const bv = (typeof b === 'number' && b > 0) ? b : null;
        if (av != null && bv != null) return { p: av, s: bv };   // bimodal → 둘 다
        return av != null ? av : bv;                             // mono → 스칼라
      };
      const H = pick(mm.coverage_AM_P_hertz_pct, mm.coverage_AM_S_hertz_pct);   // 이온-유효 (≤0.13µm)
      const T = pick(mm.coverage_AM_P_tabor_pct, mm.coverage_AM_S_tabor_pct);   // 소성-퍼짐 (≤0.26µm)
      const f = v => (v && typeof v === 'object') ? ('P' + v.p.toFixed(0) + '/S' + v.s.toFixed(0)) : v.toFixed(1);
      if (H != null || T != null) {
        const parts = [];
        if (H != null) parts.push('Hertz ' + f(H) + '%');
        if (T != null) parts.push('Tabor ' + f(T) + '%');
        return parts.join(' / ');
      }
      const mu = covPctAll.length ? covPctAll.reduce((a, b) => a + b, 0) / covPctAll.length : null;  // fallback = 패널②
      return mu != null ? '⟨µ⟩ ' + mu.toFixed(1) + '%' : '—';
    })()],
    ['집전체 (시나리오 부하)', selC ? selC.name + ' · R_int ' + selC.R_int_ohm_cm2 + ' Ω·cm²' : '이상 접촉 (R_int 0)'],
    ['σ_apparent (전자·계면 포함)', selC && selC.sigma_apparent_S_cm != null
      ? Number(selC.sigma_apparent_S_cm).toExponential(2) + ' S/cm'
      : (s3.sigma_e_eff_S_cm != null ? '= σ_e_eff (이상 접촉)' : '—')],
    ['pore-τ (기공 확산굴곡·구조)', pore.tau != null
      ? Number(pore.tau).toFixed(2) + ' (ε ' + pore.eps_total_pct + '%)'
      : (pore.eps_total_pct != null ? '비퍼콜 · ε ' + pore.eps_total_pct + '% (기공 폐색)' : '—')],
    ['첨가제→SE 거리 (분산)', dAll.nn_med_um != null
      ? dAll.nn_med_um + ' µm (×' + dAll.nn_clustering + ' vs random)' : '—'],
    // SELF-45 (2026-09-22): 분모를 이름에 **못 박는다**.  옛 라벨 '⟨J⟩' 는 "그 분포의 평균"
    // 으로 읽혀 리뷰어가 Markov 상한(q₀.₉₉₈ ≤ 500·E[X]) 위반으로 신고했다 — 분모는 인가
    // 전류밀도 J_app = I/A(전 단면)이지 도체셀 평균이 아니다.  같은 모집단 비도 병기한다.
    ['전류 집중 e (p99.8 / J_app)', fse.focus_top != null
      ? '×' + Number(fse.focus_top).toPrecision(3) + ' J_app'
        + (fse.focus_over_local_mean != null
           ? '  (= ×' + Number(fse.focus_over_local_mean).toPrecision(3) + ' ⟨|J|⟩_도체셀)' : '') : '—'],
    ['전류 집중 ion (p99.8 / J_app)', fsi.focus_top != null
      ? '×' + Number(fsi.focus_top).toPrecision(3) + ' J_app'
        + (fsi.focus_over_local_mean != null
           ? '  (= ×' + Number(fsi.focus_over_local_mean).toPrecision(3) + ' ⟨|J|⟩_도체셀)' : '') : '—'],
    ['면적용량 (자동산출)', fse.areal_capacity_mAh_cm2 != null
      ? Number(fse.areal_capacity_mAh_cm2).toFixed(2) + ' mAh/cm² · 1C ' + Number(fse.j_1C_mA_cm2).toFixed(2) + ' mA/cm²' : '—'],
    ['반응 계면 (BV faces)', rxn.n_bv_faces != null
      ? Number(rxn.n_bv_faces).toLocaleString() + (rxn.active_am_pct != null ? ' · active ' + rxn.active_am_pct + '%' : '') : '—'],
    ['SE/solid · ρ_bulk', mm.SE_of_solid_pct != null
      ? Number(mm.SE_of_solid_pct).toFixed(1) + '% · ' + (mm.bulk_density_g_cm3 != null ? Number(mm.bulk_density_g_cm3).toFixed(2) + ' g/cm³' : '—') : '—'],
  ];
  // 창이 캔버스(고정 1080)보다 좁으면 브라우저가 비정수 축소를 해 글자가 뭉개짐 → 표시 폭에
  // 맞춰 그리기 (DPR=2 비트맵이 CSS 폭과 1:1 → 항상 crisp).  레이아웃은 전부 W에서 파생됨.
  const W = Math.max(780, Math.min(1080, (window.innerWidth || 1240) - 170)), pad = 18, cols = 3;
  const colW = (W - pad * (cols + 1)) / cols;
  const cellH = 198, vgap = 26, top0 = 46;
  const headH = Math.ceil(chips.length / 4) * 56 + 8;
  const gridTop = top0 + headH, gridH = 3 * cellH + 2 * vgap;
  const glossY = gridTop + gridH + 22, glossH = 232;         // 12 entries × 15.5px + header
  const H = glossY + glossH + 14;
  const cvs = document.createElement('canvas');
  const DPR = 2; cvs.width = W * DPR; cvs.height = H * DPR;
  const ctx = cvs.getContext('2d'); ctx.scale(DPR, DPR);
  ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, H);

  const fmtNum = (v) => {
    if (v === 0) return '0';
    const a = Math.abs(v);
    if (a >= 1e4 || a < 1e-2) return v.toExponential(1);
    if (a >= 100) return v.toFixed(0);
    if (a >= 1) return v.toFixed(1);
    return v.toFixed(2);
  };
  const median = (a) => {
    if (!a.length) return NaN;
    const s = [...a].sort((x, y) => x - y), m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : 0.5 * (s[m - 1] + s[m]);
  };
  function roundRect(x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  const cellXY = (idx) => [pad + (idx % cols) * (colW + pad), gridTop + Math.floor(idx / cols) * (cellH + vgap)];
  // frame = title + subtitle(unit·stats, no more overlap) + faint gridlines + axes → plot rect
  function frame(x, y, title, subtitle) {
    ctx.textAlign = 'left';
    ctx.fillStyle = '#111827'; ctx.font = 'bold 12.5px sans-serif'; ctx.fillText(title, x, y + 14);
    if (subtitle) { ctx.fillStyle = '#9ca3af'; ctx.font = '10px sans-serif'; ctx.fillText(subtitle, x, y + 29); }
    const px = x + 8, py = y + 40, pw = colW - 16, ph = cellH - 60;
    ctx.strokeStyle = '#f1f3f5'; ctx.lineWidth = 1;
    for (let g = 1; g <= 3; g++) { const gy = py + ph * g / 4; ctx.beginPath(); ctx.moveTo(px, gy); ctx.lineTo(px + pw, gy); ctx.stroke(); }
    ctx.strokeStyle = '#d1d5db';
    ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px, py + ph); ctx.lineTo(px + pw, py + ph); ctx.stroke();
    return [px, py, pw, ph];
  }
  function note(x, y, title, sub, msg) {
    ctx.textAlign = 'left'; ctx.fillStyle = '#111827'; ctx.font = 'bold 12.5px sans-serif'; ctx.fillText(title, x, y + 14);
    if (sub) { ctx.fillStyle = '#9ca3af'; ctx.font = '10px sans-serif'; ctx.fillText(sub, x, y + 29); }
    ctx.fillStyle = '#9ca3af'; ctx.font = '11px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText(msg, x + colW / 2, y + cellH / 2 + 6); ctx.textAlign = 'left';
  }
  function xticks(px, py, pw, ph, lo, hi, mid) {
    ctx.fillStyle = '#6b7280'; ctx.font = '9px sans-serif';
    ctx.textAlign = 'left'; ctx.fillText(lo, px, py + ph + 12);
    if (mid !== undefined) { ctx.textAlign = 'center'; ctx.fillText(mid, px + pw / 2, py + ph + 12); }
    ctx.textAlign = 'right'; ctx.fillText(hi, px + pw, py + ph + 12); ctx.textAlign = 'left';
  }
  function hist(idx, vals, title, unit, color) {
    const [x, y] = cellXY(idx);
    if (!vals.length) { note(x, y, title, unit, 'STEP3/데이터 없음'); return; }
    const lo = Math.min(...vals), hi = Math.max(...vals);
    const mean = vals.reduce((a, b) => a + b, 0) / vals.length, med = median(vals);
    if (hi - lo <= Math.abs(hi) * 1e-6) {                    // degenerate single value (mono-size AM)
      note(x, y, title, `${unit} · n ${vals.length}`, `단일값 ${fmtNum(lo)} (모든 입자 동일)`); return;
    }
    const [px, py, pw, ph] = frame(x, y, title, `${unit} · μ ${fmtNum(mean)} · med ${fmtNum(med)} · n ${vals.length}`);
    const nb = 24, span = hi - lo, bins = new Array(nb).fill(0);
    vals.forEach(v => { bins[Math.min(nb - 1, Math.floor((v - lo) / span * nb))]++; });
    const mx = Math.max(...bins) || 1, bw = pw / nb;
    ctx.fillStyle = color;
    bins.forEach((b, i) => { const bh = b / mx * ph; ctx.fillRect(px + i * bw + 0.5, py + ph - bh, Math.max(0.5, bw - 1), bh); });
    const mxp = px + (med - lo) / span * pw;                 // median dashed marker
    ctx.strokeStyle = '#111827'; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.moveTo(mxp, py); ctx.lineTo(mxp, py + ph); ctx.stroke(); ctx.setLineDash([]);
    xticks(px, py, pw, ph, fmtNum(lo), fmtNum(hi), fmtNum((lo + hi) / 2));
  }
  function zprof(idx, yv, title, unit, color) {
    const [x, y] = cellXY(idx);
    if (!yv.some(v => v > 0)) { note(x, y, title, unit, 'STEP3/데이터 없음'); return; }
    const ymx = Math.max(...yv, 1e-30);
    const [px, py, pw, ph] = frame(x, y, title, `${unit} · max ${fmtNum(ymx)}`);
    const bw = pw / yv.length;
    ctx.fillStyle = color;
    yv.forEach((v, i) => { const bh = v / ymx * ph; ctx.fillRect(px + i * bw + 0.5, py + ph - bh, Math.max(0.5, bw - 1), bh); });
    xticks(px, py, pw, ph, '0 하단', fmtNum(zMax) + 'µm 압축면');
  }
  function bars(idx, entries, title, unit) {
    const [x, y] = cellXY(idx);
    const es = Object.entries(entries || {}).filter(([k, v]) => isFinite(v) && v > 0).sort((a, b) => b[1] - a[1]);
    if (!es.length) { note(x, y, title, unit, '데이터 없음'); return; }
    const [px, py, pw, ph] = frame(x, y, title, unit);
    const rh = Math.min(30, (ph - 4) / es.length), gp = Math.min(9, rh * 0.3);
    const palb = ['#2563eb', '#dc2626', '#16a34a', '#d97706', '#7c3aed', '#0891b2'];
    es.forEach(([k, v], i) => {
      const yy = py + i * rh + 2, bh = rh - gp;
      ctx.fillStyle = palb[i % palb.length]; roundRect(px, yy, Math.max(2, v * pw), bh, 2); ctx.fill();
      ctx.fillStyle = '#111827'; ctx.font = '11px sans-serif'; ctx.textAlign = 'left';
      ctx.fillText(`${k}  ${(100 * v).toFixed(1)}%`, px + 5, yy + bh - 4);
    });
  }

  // ---- header + scalar chips ----
  ctx.fillStyle = '#111827'; ctx.font = 'bold 17px sans-serif'; ctx.textAlign = 'left';
  ctx.fillText('분석 요약 — ' + caseName + (s3.vox_um != null ? '   (STEP3 vox ' + s3.vox_um + 'µm)' : ''), pad, 27);
  const chipGap = 10, chipW = (W - pad * 2 - chipGap * 3) / 4, chipH = 48;
  chips.forEach((c, i) => {
    const x = pad + (i % 4) * (chipW + chipGap), y = top0 + Math.floor(i / 4) * (chipH + 8);
    ctx.fillStyle = '#f6f7f9'; roundRect(x, y, chipW, chipH, 7); ctx.fill();
    ctx.strokeStyle = '#eceef1'; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = '#6b7280'; ctx.font = '10.5px sans-serif'; ctx.textAlign = 'left'; ctx.fillText(c[0], x + 11, y + 18);
    ctx.fillStyle = '#111827';
    let fs = 15;                                             // 긴 값(집전체 이름 등)은 칩 폭에 맞게 자동 축소
    ctx.font = `bold ${fs}px sans-serif`;
    while (fs > 10 && ctx.measureText(c[1]).width > chipW - 22) { fs -= 0.5; ctx.font = `bold ${fs}px sans-serif`; }
    ctx.fillText(c[1], x + 11, y + 38);
  });

  // ---- 9 charts: 전체 분포 / z별 분포 / 손실분담 ----
  hist(0, jeV, '① |J_z| 전자전류밀도 분포 (전체 AM)', '상대 |J_z|', '#dc2626');
  hist(1, covPctAll, '② Coverage 분포 (AM 표면 SE 덮임)', 'coverage %', '#2563eb');
  hist(2, rV, '③ 입자 반경 r 분포', 'r µm', '#16a34a');
  zprof(3, zJe, '④ 평균 |J_z| vs z (깊이 프로파일)', '⟨|J_z|⟩ 상대', '#dc2626');
  zprof(4, zCov, '⑤ 평균 coverage vs z', '⟨coverage⟩ %', '#2563eb');
  zprof(5, zCnt, '⑥ AM 입자 수 vs z', 'count', '#6b7280');
  bars(6, s3.dissipation_share, '⑦ 전자 손실(발열) 분담', '각 상/계면의 전력손실 %');   // RINT-18 — 계면은 상이 아니다
  bars(7, s3.ion_dissipation_share, '⑧ 이온 손실 분담 (Li⁺ 경로)', '각 상/계면의 전력손실 %');
  zprof(8, zEc, '⑨ 집전체 연결 비율 vs z', '연결 fraction 0–1', '#7c3aed');

  // ---- 약어 (abbreviations) ----
  ctx.fillStyle = '#f6f7f9'; roundRect(pad, glossY, W - 2 * pad, glossH, 8); ctx.fill();
  ctx.strokeStyle = '#eceef1'; ctx.lineWidth = 1; ctx.stroke();
  ctx.textAlign = 'left'; ctx.fillStyle = '#374151'; ctx.font = 'bold 12px sans-serif';
  ctx.fillText('약어 (abbreviations) — STEP3 = 전도상 복셀 Kirchhoff σ 저항망 솔브', pad + 12, glossY + 20);
  const gloss = [
    ['|J_z| , je', '전자 전류밀도(z방향) · STEP3 AM 입자별 상대값(자기 p99.8 정규화, 같은 payload 내 비교) · je=wetted/primer 집전체 기준'
      + (jeDefNote(s3, true) ? ' · ' + jeDefNote(s3, true) : '')],   // RINT-03 정의 표지 (평문 — 캔버스)
    ['jb', 'bare 집전체(crown 접점만) 기준 |J_z| · je와의 차 = 바닥 접점 상실 시 전류 재분배 · 보조 두 솔브 수렴 뒤에만 (RGL-01)'],
    ['σ_e_eff / σ_ion_eff', '유효 전자 / 이온 전도도 (S/cm) · 전극 through-plane'],
    ['R_geom', '모델 기하 계면저항 (Ω·cm²) = L·(1/σ_bare − 1/σ_wetted) · 측정 R_int − R_geom = 화학/열화 몫 · wetted·bare 둘 다 수렴해야 게시 (RGL-01)'],
    ['coverage', 'AM 입자 표면이 SE로 덮인 비율 (%)'],
    ['econn', '집전체에 전기 연결(1) / 고립(0) · 100% = 모든 AM이 외부회로 도달'],
    ['z / 손실분담', 'z = 두께방향(0 하단 집전체 ~ 상단 압축면) · 손실(발열)분담 = 각 상/계면의 전력손실 % (∝ J²·R · 계면 = 상이 아닌 상 경계 r_int 몫)'],
    ['pore-τ', '기공(void)상 유효확산 tortuosity (D_eff/D0 = ε/τ) · 구조 지표 — Li⁺ 수송 τ 아님(수송은 SE 접촉망 σ_ion) · 비퍼콜 = 기공 폐색(기체 불투과)'],
    ['분산 D / nn', 'D = 셀별 첨가제 점수 분산/평균(AM-마스킹, 랜덤=1·응집↑, 같은 phase run간 비교) · nn = SE→최근접 첨가제 거리(µm), ×N = 동밀도 랜덤 대비'],
    ['전류 집중 (focus)', 'focus = J(p99.8) / J_app.  분자 = **도체 복셀만**의 |J| 99.8 백분위(장 전수 — 그림 점군 아님, SELF-45) · 분모 J_app = I/A = σ_eff·ΔV/L = **공극·SE 를 포함한 전 단면** 평균 인가 전류밀도.  ⇒ 분자·분모의 모집단이 다르므로 Markov 상한 500 이 걸리지 않는다.  같은 모집단 비 J(p99.8)/⟨|J|⟩_도체셀 은 정의상 ≤ 500 이고 옆에 같이 표시된다.  선형해라 바이어스 무관 · 낮을수록 균일=병목 해소 · 운전 국소 mA/cm² = focus×면적전류×C'],
    ['면적용량 / BV faces', '면적용량 = F·c_max·|Δx|·V_AM/면적 (Chen2020 창, 자동산출); 1C 전류밀도 = 면적용량/1h · BV faces = AM|SE·AM|SDCP 반응계면 수(STEP4), active% = 반응 참여 입자'],
    ['SE/solid · ρ_bulk', 'SE 부피 / 전 고체상 % · ρ_bulk = 침대 벌크 밀도 (g/cm³)'],
    ['사이클 열화 fade(N)', '진짜 열화 = ★정직 분해(frame[5]): ①접촉-기계 몫 = ledger(recontact-forbid: 충전상태 gap→δcr 접촉파단→R_ct↑, v1 MPM으로 gap 검증) ②화학 몫 = B-1 계면상(CEI). '
      + '⚠ 접촉-기계는 총 fade의 ~2%뿐(ledger R_ct 1.09× vs 실험 총 R_int 3.8~6.1×@1000cyc) = 화학(B-1)이 지배. '
      + 'MPM/ledger는 방향·기전, 크기·모양은 화학+실험(끝점비율 아닌 R_int(N) 곡선). N-스케일·포화모양 = ASSUMED-FORM(Miner, 실험곡선 앵커 대기). '
      + 'MPM v1(--cycle-deform)=충전상태(가역) 형상앵커; 영구 열화=ledger 이산파단. ★반복사이클 MPM(v2)은 물리상 불가로 기각(pin-mask 스프링백 불가·isochoric 영구손실 금지·sub-voxel).'],
  ];
  gloss.forEach((g, i) => {
    const gy = glossY + 40 + i * 15.5;
    ctx.fillStyle = '#111827'; ctx.font = 'bold 11px sans-serif'; ctx.textAlign = 'left'; ctx.fillText(g[0], pad + 12, gy);
    ctx.fillStyle = '#4b5563'; ctx.font = '11px sans-serif'; ctx.fillText(g[1], pad + 130, gy);
  });

  // ---- CSV builders (client-side, no server round-trip) ----
  const csv = (v) => {
    if (v == null || (typeof v === 'number' && !isFinite(v))) return '';
    const s = String(v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  function perAMCsv() {
    const out = ['id,type,x_um,y_um,z_um,r_um,coverage_pct,je_rel,jb_rel,econn'];
    AMs.forEach(p => out.push([p.id, p.type, p.x, p.y, p.z, p.r,
      (isFinite(covOf(p)) ? +covOf(p).toFixed(3) : ''), p.je, p.jb, p.econn].map(csv).join(',')));
    return out.join('\n');
  }
  function summaryCsv() {
    const out = ['section,key,v1,v2,v3,v4,v5,v6'];
    const row = (...vs) => out.push(vs.map(csv).join(','));
    row('case', 'name', caseName);
    row('scalar', 'sigma_e_eff_S_cm', s3.sigma_e_eff_S_cm);
    row('scalar', 'sigma_ion_eff_S_cm', s3.sigma_ion_eff_S_cm);
    row('scalar', 'R_geom_ohm_cm2', s3.collector_geometric && s3.collector_geometric.R_geom_ohm_cm2);
    //  ★ RGL-01 — 집전체 기하 상태 (complete · unconverged · failed · disabled) — 빈 R_geom 칸의 이유를 내보낸다
    row('scalar', 'collector_geom_status', (((s3.manifest || {}).components || {}).collector_geom || {}).status);
    row('scalar', 'porosity_pct', porosity);
    row('scalar', 'thickness_um', thickness);
    row('scalar', 'n_AM', mm.n_AM || AMs.length);
    row('scalar', 'econn_connected_pct', ec.connected_pct);
    row('scalar', 'carbon_clusters', ec.n_carbon_clusters);
    row('scalar', 'step3_vox_um', s3.vox_um);
    row('scalar', 'collector_selected', selC ? selC.name : 'ideal_R0');
    row('scalar', 'collector_R_int_ohm_cm2', selC ? selC.R_int_ohm_cm2 : 0);
    row('scalar', 'sigma_apparent_S_cm', selC ? selC.sigma_apparent_S_cm : s3.sigma_e_eff_S_cm);
    row('scalar', 'pore_tau', pore.tau);                     // A6 (null = 비퍼콜 기공)
    row('scalar', 'pore_eps_total_pct', pore.eps_total_pct);
    row('scalar', 'pore_eps_connected_pct', pore.eps_connected_pct);
    row('scalar', 'pore_D_rel', pore.D_rel);
    row('scalar', 'focus_top_e', fse.focus_top);             // 전류밀도장 (field_scale)
    row('scalar', 'focus_top_ion', fsi.focus_top);
    row('scalar', 'j_mean_e_A_cm2_per_V', fse.j_mean_z_A_cm2_per_V);
    row('scalar', 'j_mean_ion_A_cm2_per_V', fsi.j_mean_z_A_cm2_per_V);
    row('scalar', 'areal_capacity_mAh_cm2', fse.areal_capacity_mAh_cm2);
    row('scalar', 'j_1C_mA_cm2', fse.j_1C_mA_cm2);
    row('scalar', 'rxn_n_bv_faces', rxn.n_bv_faces);         // STEP4 반응 계면
    row('scalar', 'rxn_active_am_pct', rxn.active_am_pct);
    row('scalar', 'SE_of_solid_pct', mm.SE_of_solid_pct);
    row('scalar', 'bulk_density_g_cm3', mm.bulk_density_g_cm3);
    row('dispersion_header', 'cols', 'n_pts', 'index_of_dispersion', 'nn_med_um', 'nn_p90_um', 'nn_clustering', 'matrix_vol_frac');
    Object.entries(mm.additive_dispersion || {}).forEach(([ph, d]) => row('additive_dispersion', ph,
      d.n_pts, d.index_of_dispersion, d.nn_med_um, d.nn_p90_um, d.nn_clustering, d.matrix_vol_frac));
    Object.entries(s3.dissipation_share || {}).forEach(([k, v]) => row('e_dissipation_share', k, v));
    Object.entries(s3.ion_dissipation_share || {}).forEach(([k, v]) => row('ion_dissipation_share', k, v));
    row('zprofile_header', 'cols', 'z_lo_um', 'z_hi_um', 'mean_je_rel', 'mean_coverage_pct', 'count', 'econn_frac');
    zbins.forEach((b, i) => row('zprofile', 'bin_' + i, +b.z_lo.toFixed(2), +b.z_hi.toFixed(2),
      +zJe[i].toFixed(6), +zCov[i].toFixed(3), zCnt[i], +zEc[i].toFixed(3)));
    return out.join('\n');
  }
  function dlText(name, text) {
    const blob = new Blob(['﻿' + text], { type: 'text/csv;charset=utf-8' });   // BOM → Excel UTF-8
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  const slug = String(caseName).replace(/[^\w.-]+/g, '_').slice(0, 60);

  // ---- modal ----
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:${W + 60}px;max-width:97vw">
      <button class="path-modal-close">&times;</button>
      <div style="font-size:14px;font-weight:bold;text-align:center;margin-bottom:8px">📊 분석 요약</div>
      <div id="mpm-sum-wrap" style="max-height:78vh;overflow:auto;text-align:center"></div>
      <div class="path-modal-actions">
        <button id="mpm-sum-csv-am">CSV — 입자별</button>
        <button id="mpm-sum-csv-sum">CSV — 요약·z프로파일</button>
        <button id="mpm-sum-png">PNG</button>
        <button id="mpm-sum-close">닫기</button>
      </div>
    </div>`;
  document.body.appendChild(overlay);
  cvs.style.width = W + 'px'; cvs.style.height = H + 'px'; cvs.style.maxWidth = '100%';
  overlay.querySelector('#mpm-sum-wrap').appendChild(cvs);
  const close = () => overlay.remove();
  overlay.querySelector('.path-modal-close').addEventListener('click', close);
  overlay.querySelector('#mpm-sum-close').addEventListener('click', close);
  overlay.onclick = (e) => { if (e.target === overlay) close(); };
  overlay.querySelector('#mpm-sum-png').addEventListener('click', () => {
    const a = document.createElement('a'); a.href = cvs.toDataURL('image/png');
    a.download = 'mpm_summary_' + slug + '.png'; document.body.appendChild(a); a.click(); a.remove();
  });
  overlay.querySelector('#mpm-sum-csv-am').addEventListener('click', () => dlText('mpm_perAM_' + slug + '.csv', perAMCsv()));
  overlay.querySelector('#mpm-sum-csv-sum').addEventListener('click', () => dlText('mpm_summary_' + slug + '.csv', summaryCsv()));
}

/* ── 케이스 비교 팝업 (⚖) ─────────────────────────────────────
 * mpm-lab에서 payload 2개를 골라 나란히: 정량 표 (σ_e/σ_ion/분담/R_geom/구조, Δ%) +
 * 3D 뷰 2개 (카메라 동기화).  배선 강도는 두 케이스의 counts를 합쳐 만든 "공동 스케일"로
 * 색칠 → 색 차이 = 실제 배선 차이 (사이드패널의 per-payload 자동 스케일은 비교 무효).
 * 전류밀도 필드는 export 시 payload별 자기 p99.8 정규화라 패턴 비교용 (legend에 명시). */
function _wiringCounts(particles, addPts, addCounts, boxLx, boxLy) {
  let carbon = (addPts || []).filter(p => p[3] === 2 || p[3] === 3 || p[3] === 5 || p[3] === 6);
  const counts = new Float64Array((particles || []).length);
  const hits = new Array((particles || []).length);         // per-AM touching carbon pts (패치 렌더용)
  if (!carbon.length || !counts.length) return { counts, median: 0, hits };
  // 가중치는 반드시 ghost 복제 BEFORE 계산 — shown에 ghost가 들어가면 w=total/shown이 희석돼
  // 점밀도가 축소됨 (버그였음: 중앙값 348→290 하락의 원인).
  const PHN = { 2: 'VGCF', 3: 'SuperP', 5: 'SDCP', 6: 'SWCNT' };
  const shown = { 2: 0, 3: 0, 5: 0, 6: 0 };   // ★6=SWCNT 포함 (미포함 시 shown[6] undefined → NaN)
  carbon.forEach(p => { shown[p[3]]++; });
  const w = {};
  [2, 3, 5, 6].forEach(ph => {
    const tot = Number((addCounts || {})[PHN[ph]] || 0);
    w[ph] = (tot > 0 && shown[ph] > 0) ? tot / shown[ph] : 1;   // 서브샘플 가중 (⚠접점 아님)
  });
  // PERIODIC (x,y) — RVE 경계 너머로 닿는 접점을 ghost 복제로 포함 (경계 입자의 배선이
  // 잘려 보이던 문제).  margin = max(r)+band 안에 드는 이미지 점만 복제 (z는 비주기).
  if (boxLx > 0 && boxLy > 0) {
    const marg = Math.max(...particles.map(p => p.r || 0)) + 0.5;
    const ghosts = [];
    for (const q of carbon) {
      for (let sx = -1; sx <= 1; sx++) for (let sy = -1; sy <= 1; sy++) {
        if (!sx && !sy) continue;
        const gx = q[0] + sx * boxLx, gy = q[1] + sy * boxLy;
        if (gx >= -marg && gx <= boxLx + marg && gy >= -marg && gy <= boxLy + marg)
          ghosts.push([gx, gy, q[2], q[3]]);
      }
    }
    carbon = carbon.concat(ghosts);
  }
  const CELL = 3.0, BAND = 0.3;
  const hash = new Map();
  carbon.forEach(p => {
    const k = Math.floor(p[0] / CELL) + ',' + Math.floor(p[1] / CELL) + ',' + Math.floor(p[2] / CELL);
    let a = hash.get(k); if (!a) { a = []; hash.set(k, a); } a.push(p);
  });
  particles.forEach((p, ix) => {
    const rr = p.r + BAND, rr2 = rr * rr;
    let n = 0;
    const hh = [];
    const ci = Math.floor(p.x / CELL), cj = Math.floor(p.y / CELL), ck = Math.floor(p.z / CELL);
    const reach = Math.ceil(rr / CELL);
    for (let di = -reach; di <= reach; di++) for (let dj = -reach; dj <= reach; dj++)
      for (let dk = -reach; dk <= reach; dk++) {
        const cell = hash.get((ci + di) + ',' + (cj + dj) + ',' + (ck + dk));
        if (!cell) continue;
        for (const q of cell) {
          const dx = q[0] - p.x, dy = q[1] - p.y, dz = q[2] - p.z;
          if (dx * dx + dy * dy + dz * dz <= rr2) { n += (w[q[3]] || 1); hh.push(q); }
        }
      }
    counts[ix] = n;
    if (hh.length) hits[ix] = hh;
  });
  const s = [...counts].sort((a, b) => a - b);
  return { counts, median: s[Math.floor(s.length / 2)] || 0, hits };
}

/* 논문용 컬러바 PNG — 뷰어와 동일 감마·컬러맵 (⚖ 팝업 + 단독 뷰어 공용, 6× 인쇄 해상).
   spec.ticks = [{p:0..1, label}] 수치 눈금 (바 x축은 값에 선형 — 감마는 색에만 적용되므로
   눈금 위치는 선형 그대로가 정확); spec.sub = 부제(단위 환산) 한 줄. */
/* z-프로파일 크리스프 렌더 (인라인 미리보기 + 고해상 export 공용) — 어떤 캔버스 크기든
   선폭·폰트·여백을 120px 기준으로 스케일해 또렷하게 그린다 (확대-뭉갬 방지). */
/* PCHIP(Fritsch–Carlson 단조 3차) 평가기 — z-프로파일 표시/CSV 보간용.  knot를 정확히 통과(보간,
   회귀 아님)하고 단조 구간에서 오버슈트가 없어 전위/농도 프로파일에 안전.  f(x)는 knot 범위 밖 null. */
function pchipFn(zs, ys) {
  const n = zs.length;
  if (n === 0) return () => null;
  if (n === 1) return x => (Math.abs(x - zs[0]) < 1e-9 ? ys[0] : null);
  const h = [], d = [];
  for (let i = 0; i < n - 1; i++) {
    h.push(zs[i + 1] - zs[i]);
    d.push((ys[i + 1] - ys[i]) / Math.max(zs[i + 1] - zs[i], 1e-12));
  }
  const m = new Array(n).fill(0);
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;                      // 극값에서 기울기 0 (단조 보존)
    else { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); }
  }
  return x => {
    if (x < zs[0] - 1e-9 || x > zs[n - 1] + 1e-9) return null;
    let i = 0;
    while (i < n - 2 && x > zs[i + 1]) i++;
    const t = (x - zs[i]) / Math.max(h[i], 1e-12), t2 = t * t, t3 = t2 * t;
    return ys[i] * (2 * t3 - 3 * t2 + 1) + h[i] * m[i] * (t3 - 2 * t2 + t)
         + ys[i + 1] * (-2 * t3 + 3 * t2) + h[i] * m[i + 1] * (t3 - t2);
  };
}
/* 공통 조밀 z-그리드: knot 각 구간을 factor 분할.  knot 자체는 정확 포함(raw=1), 사이는 raw=0 —
   CSV에 src 플래그로 병기해 어느 행이 솔버 출력이고 어느 행이 표시용 보간인지 항상 구분. */
function pchipDenseGrid(zKnots, factor = 8) {
  const zs = [...zKnots].sort((a, b) => a - b).filter((v, i, arr) => i === 0 || v > arr[i - 1] + 1e-9);
  const Z = [], R = [];
  for (let i = 0; i < zs.length - 1; i++) {
    Z.push(zs[i]); R.push(1);
    for (let k = 1; k < factor; k++) { Z.push(zs[i] + (zs[i + 1] - zs[i]) * k / factor); R.push(0); }
  }
  if (zs.length) { Z.push(zs[zs.length - 1]); R.push(1); }
  return { z: Z, raw: R };
}

// ★ 한글 포함 폰트 스택 (2026-08-04).  'Inter,Arial,sans-serif' 는 한글 글리프가 없어 브라우저가
//   글자 단위로 대체 폰트를 끼워 넣는데, 그 대체 폰트의 ascent 가 다르면 **회전된** y축 라벨에서
//   한글 부분만 어긋나 보인다 (x축 라벨은 회전이 없어 멀쩡했다 = 회전 전용 증상).  스택에 한글
//   폰트를 명시해 대체를 결정적으로 만든다.  ★두 렌더러보다 위에 선언 (TDZ 회피).
const _FONT_KR = 'Inter,"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR","Nanum Gothic",Arial,sans-serif';

function drawZProfileCanvas(cv, curves, yLab, leftLab, rightLab) {
  // ★흰 배경 실선 (matplotlib 느낌) — 화면 미리보기·다운로드 톤 통일 (사용자 요청).
  const g = cv.getContext('2d'), W = cv.width, H = cv.height, k = H / 120;
  const mL = 6 * k, mR = 6 * k, mT = 6 * k, mB = 16 * k;
  const allY = curves.flatMap(c => c.ys), yMin = Math.min(...allY), yMax = Math.max(...allY, yMin + 1e-9);
  const zMax = Math.max(...curves.flatMap(c => c.zs), 1e-9);
  const MC = { '#f87171': '#d62728', '#a78bfa': '#7c3aed' };   // 흰 배경용 진한색
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
  g.strokeStyle = '#111827'; g.lineWidth = 1.2 * k; g.strokeRect(mL, mT, W - mL - mR, H - mT - mB);
  const PX = z => mL + z / zMax * (W - mL - mR), PY = y => mT + (1 - (y - yMin) / (yMax - yMin)) * (H - mT - mB);
  for (const c of curves) {
    g.strokeStyle = MC[c.color] || c.color; g.lineWidth = 1.8 * k; g.setLineDash(c.dash ? [4 * k, 3 * k] : []);
    g.beginPath();
    c.zs.forEach((z, i) => { const x = PX(z), y = PY(c.ys[i]); i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.stroke();
  }
  g.setLineDash([]);
  g.fillStyle = '#374151'; g.font = `${10.5 * k}px ${_FONT_KR}`;   // 미리보기는 회전 없음(가로 라벨)
  g.textAlign = 'left'; g.fillText(leftLab || '집전체', mL + 1.5 * k, H - 4.5 * k);
  g.textAlign = 'right'; g.fillText(rightLab || '분리막', W - mR - 1.5 * k, H - 4.5 * k);
  g.textAlign = 'left'; g.fillText(yLab, mL + 4 * k, mT + 11 * k);
}

/* 두께방향 프로파일 — matplotlib 느낌 "흰 배경 · 실선" 판 (★다운로드 전용; 인라인 미리보기는 위 다크판).
   축 프레임·눈금 숫자·격자·축 라벨·제목·범례를 갖춘 python plot 스타일.  곡선 색은 흰 배경용으로 진하게 매핑,
   실선(정본)/점선(bare) 구분은 물리적 의미라 유지. */
function drawZProfileMPL(cv, curves, yLab, leftLab, rightLab, title) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
  const mR = 30, mT = title ? 56 : 26, mB = 78;
  const allY = curves.flatMap(c => c.ys);
  let yMin = Math.min(...allY), yMax = Math.max(...allY);
  if (!(yMax > yMin)) yMax = yMin + 1e-9;
  const pad = (yMax - yMin) * 0.06; yMin -= pad; yMax += pad;      // matplotlib 축 여백
  const zMax = Math.max(...curves.flatMap(c => c.zs), 1e-9);
  const yr = yMax - yMin, yDec = yr < 0.2 ? 3 : yr < 2 ? 2 : yr < 50 ? 1 : 0;
  const zDec = zMax < 2 ? 2 : zMax < 50 ? 1 : 0;
  const nX = 6, nY = 5;
  // ★ 좌측 여백을 눈금 글자폭에서 **계산**한다 (2026-08-04).  mL 이 104 고정이라 3자리 소수 눈금
  //   ('0.463' ≈ 50px, 우측정렬 x=mL−10=94 → 44..94) 과 회전 y라벨(중심 34, 띠 두께 ~30 → 19..49)이
  //   5px 겹쳐 라벨이 숫자 위에 얹혔다.  한글 대체 폰트가 끼면 라벨 띠가 더 두꺼워져 더 겹친다.
  //   눈금을 그릴 때와 **같은 폰트로 실측**해 띄운다 → 자릿수·폰트가 바뀌어도 안 겹친다.
  const TICK_FONT = `20px ${_FONT_KR}`, LAB_BAND = 34, LAB_PAD = 8, LAB_GAP = 12;
  g.font = TICK_FONT;
  let tickW = 0;
  for (let i = 0; i <= nY; i++)
    tickW = Math.max(tickW, g.measureText((yMax - i / nY * (yMax - yMin)).toFixed(yDec)).width);
  const yLabX = LAB_PAD + LAB_BAND / 2;                            // 회전 라벨 띠의 중심
  const mL = Math.max(104, Math.ceil(LAB_PAD + LAB_BAND + LAB_GAP + tickW + 10));
  const pw = W - mL - mR, ph = H - mT - mB;
  const PX = z => mL + z / zMax * pw, PY = y => mT + (1 - (y - yMin) / (yMax - yMin)) * ph;
  g.strokeStyle = '#e5e7eb'; g.lineWidth = 1;                     // 격자
  for (let i = 0; i <= nY; i++) { const y = mT + i / nY * ph; g.beginPath(); g.moveTo(mL, y); g.lineTo(W - mR, y); g.stroke(); }
  for (let i = 0; i <= nX; i++) { const x = mL + i / nX * pw; g.beginPath(); g.moveTo(x, mT); g.lineTo(x, H - mB); g.stroke(); }
  g.strokeStyle = '#111827'; g.lineWidth = 1.4; g.strokeRect(mL, mT, pw, ph);   // 축 프레임
  g.fillStyle = '#111827'; g.font = TICK_FONT;                   // ★ 위 폭 실측과 동일 폰트여야 함
  g.textAlign = 'right'; g.textBaseline = 'middle';              // y 눈금 숫자
  for (let i = 0; i <= nY; i++) { const v = yMax - i / nY * (yMax - yMin), y = mT + i / nY * ph;
    g.fillText(v.toFixed(yDec), mL - 10, y); g.beginPath(); g.moveTo(mL - 5, y); g.lineTo(mL, y); g.stroke(); }
  g.textAlign = 'center'; g.textBaseline = 'top';                // x 눈금 숫자
  for (let i = 0; i <= nX; i++) { const v = i / nX * zMax, x = mL + i / nX * pw;
    g.fillText(v.toFixed(zDec), x, H - mB + 8); g.beginPath(); g.moveTo(x, H - mB); g.lineTo(x, H - mB + 5); g.stroke(); }
  g.font = `22px ${_FONT_KR}`; g.textAlign = 'center'; g.textBaseline = 'bottom';
  g.fillText(`z (µm)  —  ${leftLab || '집전체'}(좌) → ${rightLab || '분리막'}(우)`, mL + pw / 2, H - 18);
  // 회전 라벨은 textBaseline='middle' — 'top' 은 폰트 ascent 기준이라 대체 폰트가 끼면 그 구간만
  // 어긋난다.  'middle' 은 em-box 중앙 기준이라 폰트가 섞여도 안정적이고, 위 mL 계산이 가정한
  // '중심 yLabX, 두께 LAB_BAND' 띠와 정확히 일치한다.
  g.save(); g.translate(yLabX, mT + ph / 2); g.rotate(-Math.PI / 2); g.textBaseline = 'middle'; g.textAlign = 'center';
  g.fillText(yLab, 0, 0); g.restore();
  if (title) { g.font = `bold 24px ${_FONT_KR}`; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillText(title, W / 2, 16); }
  const MC = { '#f87171': '#d62728', '#a78bfa': '#7c3aed' };      // 흰 배경용 진한색
  curves.forEach(c => { g.strokeStyle = MC[c.color] || c.color; g.lineWidth = 2.6; g.setLineDash(c.dash ? [9, 6] : []);
    g.beginPath(); c.zs.forEach((z, i) => { const x = PX(z), y = PY(c.ys[i]); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); });
  g.setLineDash([]);
  if (curves.length > 1) {                                       // 범례 (실선 정본 / 점선 bare)
    const lx = W - mR - 232, ly = mT + 16; g.font = '18px Inter,Arial,sans-serif'; g.textBaseline = 'middle';
    const labs = ['실선: 정본', '점선: bare 집전체'];
    curves.slice(0, 2).forEach((c, i) => { const yy = ly + i * 27;
      g.strokeStyle = MC[c.color] || c.color; g.lineWidth = 2.6; g.setLineDash(c.dash ? [9, 6] : []);
      g.beginPath(); g.moveTo(lx, yy); g.lineTo(lx + 36, yy); g.stroke(); g.setLineDash([]);
      g.fillStyle = '#111827'; g.textAlign = 'left'; g.fillText(labs[i], lx + 44, yy); });
  }
}

/* 3D 뷰 고해상 캡처 — 렌더 버퍼를 일시적으로 scale배 키워 render→toDataURL 후 복원.
   CSS 표시크기는 그대로(updateStyle=false), 종횡비 불변이라 카메라 갱신 불필요. */
/* PNG 프레임(data URL 배열) → 서버 Pillow로 GIF 조립 → 다운로드.  st4 시간전개(3D·두께프로파일)용.
   btn = 진행표시용 버튼(⏳ 토글).  fps = 초당 체크포인트. */
async function st4FramesToGif(frames, fps, name, btn) {
  if (!frames || !frames.length) { alert('프레임이 없어요 (체크포인트 없음)'); return; }
  const orig = btn ? btn.textContent : '';
  if (btn) { btn.disabled = true; btn.textContent = '⏳'; }
  try {
    const r = await fetch('/mpm-lab/gif', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ frames, fps, name }) });
    if (!r.ok) { let e = {}; try { e = await r.json(); } catch (x) { /* */ } alert('GIF 실패: ' + (e.error || ('HTTP ' + r.status))); return; }
    const blob = await r.blob(), url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = name + '.gif';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (e) { alert('GIF 실패: ' + e.message); }
  finally { if (btn) { btn.disabled = false; btn.textContent = orig; } }
}

/* GIF 파일명에 붙일 사용자 라벨 (입력칸 id) — 있으면 '_라벨', 없으면 ''.  케이스명 자동식별과
   무관하게 두 다운로드를 확실히 구분(예: SBE/DBE).  안전문자만, 32자 컷. */
function _st4Label(id) {
  const v = ((document.getElementById(id) || {}).value || '').replace(/[^A-Za-z0-9._-]/g, '').slice(0, 32);
  return v ? '_' + v : '';
}

/* nChk 체크포인트를 sub배로 선형보간해 부드러운 프레임 시퀀스 캡처 (뷰어 재생과 동일한 보간).
   setPhase(소수 phase) = upd(phase), capture() = 프레임 캡처(dataURL).  sub=1이면 체크포인트만. */
function _st4GifFrames(nChk, sub, setPhase, capture) {
  const frames = [], s = Math.max(1, sub | 0), nF = (Math.max(1, nChk) - 1) * s + 1;
  for (let k = 0; k < nF; k++) { setPhase(k / s); const c = capture(); if (c) frames.push(c); }
  return frames;
}

function _captureHiRes(state, scale) {
  const r = state.renderer, cv = r.domElement;
  const pr = r.getPixelRatio(), dw = cv.width / pr, dh = cv.height / pr;   // CSS px
  r.setPixelRatio(1); r.setSize(dw * scale, dh * scale, false);
  r.render(state.scene, state.camera);
  const url = cv.toDataURL('image/png');
  r.setSize(dw, dh, false); r.setPixelRatio(pr);
  r.render(state.scene, state.camera);
  return url;
}

/* 캔버스 폭에 글줄을 맞춘다 — 글꼴을 줄이고, 그래도 안 맞으면 낱말 경계로 줄바꿈.
 * ★★ 2026-08-31 — 왜 생겼나: 컬러바 제목을 정직한 이름으로 고치자마자 **PNG 에서 잘렸다**
 *   (오른쪽 "— NOT a contact count" 가 통째로 사라졌다).  폭이 `470*S2` 로 고정인데 제목만
 *   길어졌기 때문이다.  ⚠ 이 실패 방식이 나쁜 이유는 **조용하다**는 것이다 — 잘린 PNG 는
 *   여전히 그럴듯해 보이고, 하필 잘려 나가는 부분이 **경고 문구**다.  라벨을 정직하게 쓸수록
 *   길어지므로 사람 눈에 기대면 안 된다.  ⇒ 폭에 맞추는 것을 코드가 한다.
 * `measure(text, px)` 를 주입받아 순수 함수로 둔다 (headless 검사 가능 — check_all 규율).
 */
export function fitTextLines(measure, text, maxW, basePx, minPx, maxLines) {
  const t = String(text == null ? '' : text).trim();
  if (!t) return { lines: [], px: basePx };
  const lim = Math.max(1, maxLines || 2);
  const wrapAt = (px) => {                       // 낱말 경계 greedy 줄바꿈
    const words = t.split(/\s+/);
    const out = [];
    let cur = '';
    for (const w of words) {
      const cand = cur ? cur + ' ' + w : w;
      if (cur && measure(cand, px) > maxW) { out.push(cur); cur = w; } else { cur = cand; }
    }
    if (cur) out.push(cur);
    return out;
  };
  for (let px = basePx; px >= minPx; px -= 0.5) {
    const ls = wrapAt(px);
    //  한 낱말이 혼자서도 폭을 넘으면 그 px 는 실패다 (greedy 가 못 자른다).
    if (ls.length <= lim && ls.every(l => measure(l, px) <= maxW)) return { lines: ls, px };
  }
  return { lines: wrapAt(minPx), px: minPx };    // 최후 — 줄이 늘어도 자르지는 않는다
}

function exportColorbarPNG(spec, fname) {
  const sp = spec || { map: 'jet', gamma: 1.6, title: '|J| (normalized)', left: '0', right: 'high' };
  const S2 = 6, W2 = 470 * S2;
  //  레이아웃을 **먼저 재고** 그 다음에 캔버스 높이를 정한다 (캔버스 크기를 바꾸면 컨텍스트가
  //  초기화되므로 그린 뒤에 늘릴 수 없다).
  const mcv = document.createElement('canvas');
  const mcx = mcv.getContext('2d');
  const mkMeasure = (weight) => (txt, px) => {
    mcx.font = `${weight}${px}px Arial`;
    return mcx.measureText(txt).width;
  };
  const innerW = W2 - 20 * S2;
  const tFit = fitTextLines(mkMeasure('600 '), sp.title, innerW, 13 * S2, 8.5 * S2, 2);
  const sFit = sp.sub ? fitTextLines(mkMeasure(''), sp.sub, innerW, 9.5 * S2, 7 * S2, 2)
                      : { lines: [], px: 9.5 * S2 };
  const tLH = tFit.px * 1.18, sLH = sFit.px * 1.22;
  const hasMk = !!(sp.markers && sp.markers.length);
  const mkPad = hasMk ? 24 * S2 : 0;
  const titleH = Math.max(1, tFit.lines.length) * tLH;
  const H2 = Math.round(titleH + 8 * S2 + mkPad + 25 * S2 + 20 * S2
                        + (sFit.lines.length ? sFit.lines.length * sLH + 4 * S2 : 0));
  const cv = document.createElement('canvas'); cv.width = W2; cv.height = H2;
  const cx = cv.getContext('2d');
  cx.fillStyle = '#ffffff'; cx.fillRect(0, 0, W2, H2);
  cx.fillStyle = '#111111'; cx.font = `600 ${tFit.px}px Arial`; cx.textAlign = 'left';
  tFit.lines.forEach((ln, i) => cx.fillText(ln, 10 * S2, tFit.px + i * tLH));
  const bx = 10 * S2, by = titleH + 8 * S2 + mkPad, bw = innerW, bh = 25 * S2;
  for (let i = 0; i < bw; i++) {
    const t = i / (bw - 1);
    //  sp.colorFn (t → 0xRRGGBB) 가 있으면 그 사상 (예: Tortuosity 후보 경로의 한 색상 램프 · 10-07) — 없으면 옛 그대로 (coolwarm · rdbu_r · jet)
    const hx = typeof sp.colorFn === 'function' ? sp.colorFn(t)
      : (sp.map === 'coolwarm' ? coolwarmColor(t)
      : (sp.map === 'rdbu_r' ? rdbuRColor(sp.gamma ? Math.pow(t, sp.gamma) : t)
      : jetColor(sp.gamma ? Math.pow(t, sp.gamma) : t)));
    cx.fillStyle = '#' + hx.toString(16).padStart(6, '0');
    cx.fillRect(bx + i, by, 1.5, bh);
  }
  cx.strokeStyle = '#111111'; cx.lineWidth = S2 * 0.7; cx.strokeRect(bx, by, bw, bh);
  if (hasMk) {
    const triH = 5.5 * S2, triW = 3.8 * S2;
    cx.font = `600 ${8.8 * S2}px Arial`;
    for (const mk of sp.markers) {
      if (!(mk && isFinite(mk.p)) || mk.p < 0 || mk.p > 1) continue;
      const mx = bx + mk.p * bw;
      cx.fillStyle = '#111111';
      cx.beginPath();
      cx.moveTo(mx, by - 0.8 * S2);
      cx.lineTo(mx - triW, by - 0.8 * S2 - triH);
      cx.lineTo(mx + triW, by - 0.8 * S2 - triH);
      cx.closePath();
      cx.fill();
      cx.save();
      cx.strokeStyle = 'rgba(17,17,17,0.55)'; cx.lineWidth = 0.5 * S2;
      cx.setLineDash([1.6 * S2, 1.3 * S2]);
      cx.beginPath(); cx.moveTo(mx, by + 0.5 * S2); cx.lineTo(mx, by + bh - 0.5 * S2); cx.stroke();
      cx.restore();
      if (mk.label) {
        const lbl = String(mk.label);
        const tw = cx.measureText(lbl).width;
        let al = mk.align || 'center';
        let lx = mx + (mk.dx || 0) * S2;
        if (al === 'right' && lx - tw < bx) { al = 'left'; lx = mx + 4 * S2; }
        else if (al === 'left' && lx + tw > bx + bw) { al = 'right'; lx = mx - 4 * S2; }
        else if (al === 'center') {
          if (lx - tw / 2 < bx) { al = 'left'; lx = bx; }
          else if (lx + tw / 2 > bx + bw) { al = 'right'; lx = bx + bw; }
        }
        cx.fillStyle = '#111111';
        cx.textAlign = al;
        cx.fillText(lbl, lx, by - triH - 3.2 * S2);
      }
    }
  }
  cx.fillStyle = '#111111'; cx.font = `${11.5 * S2}px Arial`;
  if (sp.ticks && sp.ticks.length) {                        // 수치 눈금 모드 (left/right 대신)
    cx.lineWidth = S2 * 0.55;
    for (const tk of sp.ticks) {
      const x = bx + Math.max(0, Math.min(1, tk.p)) * bw;
      cx.beginPath(); cx.moveTo(x, by + bh); cx.lineTo(x, by + bh + 5 * S2); cx.stroke();
      cx.textAlign = tk.p < 0.03 ? 'left' : (tk.p > 0.93 ? 'right' : 'center');
      cx.fillText(String(tk.label), x, by + bh + 15 * S2);
    }
  } else {
    cx.textAlign = 'left'; cx.fillText(sp.left != null ? String(sp.left) : '', bx, by + bh + 15 * S2);
    if (sp.mid != null) { cx.textAlign = 'center'; cx.fillText(String(sp.mid), bx + bw / 2, by + bh + 15 * S2); }
    cx.textAlign = 'right'; cx.fillText(sp.right != null ? String(sp.right) : '', bx + bw, by + bh + 15 * S2);
  }
  if (sFit.lines.length) {
    cx.fillStyle = '#444444'; cx.font = `${sFit.px}px Arial`; cx.textAlign = 'left';
    sFit.lines.forEach((ln, i) => cx.fillText(ln, bx, by + bh + 22 * S2 + sFit.px + i * sLH));
  }
  const a2 = document.createElement('a'); a2.href = cv.toDataURL('image/png');
  a2.download = fname || 'colorbar.png'; document.body.appendChild(a2); a2.click(); a2.remove();
}

/* 컬러바 눈금.  ★ 눈금 **개수**를 먼저 묶고 그로부터 간격을 정한다.
   ⚠ 옛 판은 간격 사다리를 `top > 60 → 20` 에서 멈췄다.  focusing 이 10 급일 때를
     가정한 코드인데 실제 전자 필드는 10³ 급이 나온다 — `top ≈ 1190` 이면 20 간격으로
     **51개**를 한 바에 찍어 라벨이 통째로 뭉개졌다 (2026-09-02 실측, SI 그림 export).
     그림은 조용히 망가진다: 값은 맞고 **읽을 수만 없다**.
   ⇒ 1-2-5 십진 사다리로 `MAX_TICKS` 이하가 되게 간격을 고른다 (어느 자릿수에서도 성립). */
const FOCUS_MAX_TICKS = 8;
function _focusTicks(f) {
  const top = Number(f && f.focus_top);
  if (!(top > 0) || !isFinite(top)) return null;
  const raw = top / FOCUS_MAX_TICKS;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const n = raw / mag;
  const step = (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * mag;
  if (!(step > 0) || !isFinite(step)) return null;           // fail-closed
  const dec = Math.max(0, -Math.floor(Math.log10(step)));    // 소수 간격이면 자릿수 유지
  const t = [{ p: 0, label: '0' }];
  for (let v = step; v < top * 0.86; v += step) {
    t.push({ p: v / top, label: '×' + Number(v.toFixed(dec)) });
  }
  t.push({ p: 1, label: '×' + Number(top.toPrecision(3)) + ' J_app' });
  return t;
}
/* ★ 2026-12-05 — 공동 스케일 상한 배율 (fCeil ≠ 1) 적용 시 컬러바 눈금 · 부제 · 제목 동기화 (영문 전용).
   fCeil === 1 에서는 호출하지 않아 기존 p99.8 동작과 비트 단위로 동일. */
function _scaleFieldCbar(sp, fscT, fCeil, is1C) {
  if (!sp || !fscT || !(fCeil > 0) || !isFinite(fCeil)) return sp;
  const scaledFocus = Number(fscT.focus_top) * fCeil;
  if (!(scaledFocus > 0) || !isFinite(scaledFocus)) return sp;
  const cStr = String(Number(fCeil.toPrecision(3)));
  const out = Object.assign({}, sp);
  out.right = '\u00d7' + Number(scaledFocus.toPrecision(3)) + ' J_app';
  const tks = _focusTicks({ focus_top: scaledFocus });
  if (tks) out.ticks = tks;
  if (typeof out.title === 'string') {
    out.title = out.title.replace('p99.8-normalized', 'p99.8\u00d7' + cStr + ' ceiling');
  }
  if (typeof out.sub === 'string') {
    let prefix = out.sub.split(' \u00b7 top(p99.8) = ')[0];
    if (fCeil < 1) {
      prefix = prefix.replace('no clipping', 'clipped at \u00d7' + cStr + ' p99.8');
    }
    if (is1C && fscT.j_1C_mA_cm2) {
      out.sub = prefix
        + ' \u00b7 top(\u00d7' + cStr + ' p99.8) = ' + Number(fscT.j_1C_mA_cm2 * scaledFocus).toPrecision(3)
        + ' mA/cm\u00b2 @1C \u00b7 \u27e8J\u27e9 = ' + Number(fscT.j_1C_mA_cm2).toPrecision(3) + ' mA/cm\u00b2';
    } else if (isFinite(Number(fscT.j_top_A_cm2_per_V))) {
      out.sub = prefix
        + ' \u00b7 top(\u00d7' + cStr + ' p99.8) = ' + Number(Number(fscT.j_top_A_cm2_per_V) * fCeil).toPrecision(3)
        + ' A/cm\u00b2 @\u0394V=1V'
        + (fscT.j_1C_mA_cm2 ? ' \u00b7 @1C top ' + Number(fscT.j_1C_mA_cm2 * scaledFocus).toPrecision(3) + ' mA/cm\u00b2' : '');
    }
  }
  return out;
}
/* ★ 2026-11-30 (`SELF-206` · 1저자 11-30 Q5 (가)) — 필드 점 값의 **색 분모**.
   SELF-45 뒤 payload 는 점 값을 장 전수 p99.8 로 이미 나눠 싣는다 (`percentile_basis = 'full_field'` ·
   scripts/mpm_webapp_payload.py 전자 L2608–2612 · 이온 L3066–3068 · 열류 · Joule 같은 규약) → 분모 = 1
   (1 을 넘는 점 = 색 포화 · 색 꼭대기 = 눈금 꼭대기 ×focus_top = 장 p99.8).  옛 판은 여기서 점군 p99.8 로 한 번 더
   나눴다 — 점군은 상위 35 % 를 전수 보존해 뜨거운 쪽으로 치우쳐, 실측 2.3–3.3 배 (SBE · DBE 전자 3.326 · 3.163 ·
   이온 2.305 · 2.277) 색이 눈금보다 위에 놓였다.  basis 가 없는 옛 payload (SELF-45 이전 = 점군 p99.8 로 나뉜 값)
   는 옛 동작 그대로. */
function _fieldColorDenom(vals, basis) {
  if (basis === 'full_field') return 1;
  const s = [...(vals || [])].sort((a, b) => a - b);
  return Math.max(s[Math.floor(0.998 * (s.length - 1))] || 0, 1e-9);
}
/* ★ 2026-11-30 (PV3R-P2-02 · Rint ② 전류밀도 그림 · scripts/rint2_current_density_figure.py) — 새 출처 필드 표지.
   그 도구가 만든 payload 꼴 JSON 은 field_scale_e / _ion 에 출처 (field_source) · 셀 |J| 범위 (cell_j_scope =
   "셀 |J| 는 복셀 면 및 면-인접 접합만 포함") · 면 아닌 접합 간선 몫 (nonface_junction_share — 단면마다 그 단면을
   건너는 면 아닌 접합 간선 전류의 부호 합 ÷ I_bot 과 절대 합 ÷ I_bot) 을 싣는다.  부호 합만 보이면 위 · 아래 반대
   방향이 상쇄돼 0 근처로 숨는다 (agy 반례 +0.4 · −0.4 → 0 대 0.8) → 둘 다 적는다.  색 분모 · 점 값은 건드리지 않는다
   (_fieldColorDenom 그대로).  옛 payload (field_source 없음) = 빈 문자열.  payload 문자열 = jeEscH · 값이 없거나
   유한이 아니면 '—' · 반올림 0 은 부호 없이 0.0 %.
   ★ 출처 블록 (provenance — 침대 · 킷 · env 덮어쓰기 · 그림 도구 capture 가 받은 그대로) 이 있으면 한 줄 더: 부록 팔 (arm1 =
   SIGMA_SDCP_OVERRIDE=0 · arm2 = 새 킷) 도 화면이 스스로 어느 칸인지 말한다 (킷 = 마지막 경로 이름만 · 전체는 JSON). */
function _fieldSourceNote(fsc) {
  if (!fsc || !fsc.field_source) return '';
  const pct = (v, signed) => {
    const x = (v === null || v === undefined || v === '') ? NaN : Number(v);
    if (!isFinite(x)) return '—';
    const y = Math.abs(100 * x) < 0.05 ? 0 : 100 * x;
    return (signed && y > 0 ? '+' : '') + y.toFixed(1) + '%';
  };
  const nj = fsc.nonface_junction_share || {};
  const secs = Array.isArray(nj.sections) ? nj.sections : [];
  const rows = secs.map(s => jeEscH(s && s.label != null ? s.label : '?') + ' 부호 ' + pct(s && s.signed, true)
                              + ' · 절대 ' + pct(s && s.abs, false)).join(' / ');
  const nE = (nj.n_nonface_junction_edges === null || nj.n_nonface_junction_edges === undefined) ? NaN : Number(nj.n_nonface_junction_edges);
  const mx = (nj.max_abs_all_planes != null || nj.max_abs_signed_all_planes != null)
    ? ' · 모든 단면 최대 |부호| ' + pct(nj.max_abs_signed_all_planes, false) + ' · 절대 ' + pct(nj.max_abs_all_planes, false) : '';
  const pv = (fsc.provenance && typeof fsc.provenance === 'object') ? fsc.provenance : null;
  let pvTxt = '';
  if (pv) {
    const kitParts = String(pv.kit == null ? '' : pv.kit).split('/');
    let kitName = kitParts.pop();
    if (!kitName) kitName = kitParts.pop() || '';               // 끝 '/' 하나는 건너뛴다
    const env = (pv.env_overrides && typeof pv.env_overrides === 'object') ? Object.entries(pv.env_overrides) : [];
    pvTxt = '<br>침대 <b>' + jeEscH(pv.bed == null ? '?' : pv.bed) + '</b> · 킷 ' + (kitName ? jeEscH(kitName) : '—')
      + ' · env ' + (env.length ? env.map(([k, v]) => jeEscH(k + '=' + v)).join(' · ') : '덮어쓰기 없음');
  }
  return '<div style="margin-top:3px;color:#9ca3af;font-size:10.5px">출처 <b>' + jeEscH(fsc.field_source) + '</b>'
    + (fsc.cell_j_scope ? ' · ' + jeEscH(fsc.cell_j_scope) : '')
    + '<br>면 아닌 접합 간선 몫 (÷ I_bot · 단면마다 부호 합 · 절대 합' + (isFinite(nE) ? ' · 간선 ' + nE : '') + '): '
    + (rows || '—') + mx + pvTxt + '</div>';
}
/* COMSOL식 표면 반응전류 필드 지오메트리 빌더 (단독뷰어 renderSt4Faces.buildSurface와 동일 문법).
   parts + faces(pos_um) → 정점색 가능 표면 mesh + per-정점 각도커널(cos^24, ≈15°) 면 테이블.
   면전류를 입자 표면에 방향-코사인 가중 보간 → 핫스팟이 국소 색점으로; 비접촉 표면 = 회색. */
function buildComsolSurfaceMesh(parts, F) {
  const n = F.pos_um.length, K = 6, CELL = 8.0;
  const tmpl = new THREE.SphereGeometry(1, 26, 19);
  const tPos = tmpl.getAttribute('position').array, tIdx = tmpl.index.array, nV = tPos.length / 3;
  const nVertTot = nV * parts.length;
  const hash = new Map();
  const keyOf = (x, y, z) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL) + ',' + Math.floor(z / CELL);
  parts.forEach((p, pi) => { const k = keyOf(p.x, p.y, p.z); let a = hash.get(k); if (!a) { a = []; hash.set(k, a); } a.push(pi); });
  const pFaces = parts.map(() => []);                        // 입자별 [면 idx, 단위방향 ux,uy,uz]
  for (let i = 0; i < n; i++) {
    const f = F.pos_um[i];
    let best = -1, bestScore = 1e9;
    const cx = Math.floor(f[0] / CELL), cy = Math.floor(f[1] / CELL), cz = Math.floor(f[2] / CELL);
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
      const a = hash.get((cx + dx) + ',' + (cy + dy) + ',' + (cz + dz));
      if (!a) continue;
      for (const pi of a) { const p = parts[pi]; const d = Math.hypot(f[0] - p.x, f[1] - p.y, f[2] - p.z); const sc = Math.abs(d - p.r); if (d < p.r + 1.2 && sc < bestScore) { bestScore = sc; best = pi; } }
    }
    if (best >= 0) { const p = parts[best]; const dx = f[0] - p.x, dy = f[1] - p.y, dz = f[2] - p.z; const L = Math.max(Math.hypot(dx, dy, dz), 1e-9); pFaces[best].push([i, dx / L, dy / L, dz / L]); }
  }
  const pos = new Float32Array(nVertTot * 3), idx = new Uint32Array(tIdx.length * parts.length);
  const vFace = new Int32Array(nVertTot * K).fill(-1), vW = new Float32Array(nVertTot * K), vDeg = new Uint8Array(nVertTot);
  parts.forEach((p, pi) => {
    const fl = pFaces[pi], base = pi * nV;
    for (let v = 0; v < nV; v++) {
      const ux = tPos[3 * v], uy = tPos[3 * v + 1], uz = tPos[3 * v + 2];
      pos[3 * (base + v)] = p.x + p.r * ux;
      pos[3 * (base + v) + 1] = p.z + p.r * uz;              // scene Y = payload z
      pos[3 * (base + v) + 2] = p.y + p.r * uy;
      if (!fl.length) continue;
      const bi = new Array(K).fill(-1), bw = new Array(K).fill(-1);
      for (let q = 0; q < fl.length; q++) {
        const d = ux * fl[q][1] + uy * fl[q][2] + uz * fl[q][3];   // payload 방향 직접 정렬 (템플릿 ux,uy,uz ↔ 면 dx,dy,dz)
        if (d <= bw[K - 1]) continue;
        let j = K - 1; while (j > 0 && bw[j - 1] < d) { bw[j] = bw[j - 1]; bi[j] = bi[j - 1]; j--; } bw[j] = d; bi[j] = fl[q][0];
      }
      let deg = 0;
      for (let k2 = 0; k2 < K; k2++) { if (bi[k2] < 0 || bw[k2] <= 0) break; vFace[(base + v) * K + k2] = bi[k2]; vW[(base + v) * K + k2] = Math.pow(bw[k2], 24); deg++; }
      vDeg[base + v] = deg;
    }
    for (let t2 = 0; t2 < tIdx.length; t2++) idx[pi * tIdx.length + t2] = base + tIdx[t2];
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeVertexNormals();
  const vColAttr = new THREE.BufferAttribute(new Float32Array(nVertTot * 3), 3);
  g.setAttribute('color', vColAttr);
  const surfMesh = new THREE.Mesh(g, new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 22, specular: 0x222222 }));
  return { surfMesh, vFace, vW, vDeg, nVertTot, vColAttr, K };
}
/* 표면필드 정점 색칠 — 보간된 면전류 arr(|i| 절대값 전) + 시점 p95 hi(정규화 기준). */
function paintComsolSurface(surf, arr, hi) {
  const { vColAttr, vDeg, vFace, vW, nVertTot, K } = surf, cArr = vColAttr.array, col = new THREE.Color();
  for (let v = 0; v < nVertTot; v++) {
    const deg = vDeg[v];
    if (!deg) { cArr[3 * v] = 0.16; cArr[3 * v + 1] = 0.17; cArr[3 * v + 2] = 0.19; continue; }  // 비접촉 = 회색
    let sw = 0, sv = 0;
    for (let k2 = 0; k2 < deg; k2++) { const fi = vFace[v * K + k2]; sw += vW[v * K + k2]; sv += vW[v * K + k2] * Math.abs(arr[fi]); }
    col.setHex(jetColor(Math.max(0, Math.min(1, (sv / Math.max(sw, 1e-30)) / hi))));
    cArr[3 * v] = col.r; cArr[3 * v + 1] = col.g; cArr[3 * v + 2] = col.b;
  }
  vColAttr.needsUpdate = true;
}
/* 비교 팝업 st4 모드 — A·B 두 케이스의 애니메이션(3D 양쪽) 2fps + 조건.
   SOC 코어-셸(인스턴스 구) / 표면 반응전류(COMSOL 표면필드) 토글, 프레임 보간.
   viz는 lab 저장분(/mpm-lab/st4/<pid>) 자동 로드; 없으면 📂.  전압곡선은 별도 팝업(📈 버튼). */
function buildSt4Compare(overlay, $, SA, SB, A, B, pidA, pidB, nameA, nameB) {
  const X0 = 0.2638452245913298, X100 = 0.853974674630047;
  const store = overlay._st4store || (overlay._st4store = {});   // {A:{viz,mesh,parts}, B:{...}}
  const metaOf = o => ({ c_rate: o.c_rate, charge: o.charge, v_min: o.v_min, v_max: o.v_max,
    cv_hold: o.cv_hold, i_cut_frac: o.i_cut_frac, end_reason: o.end_reason, x0: o.x0, x100: o.x100 });
  const buildSide = (key, S, payload, o) => {
    const parts = (payload.particles || []).filter(p => p.type === 'AM_P' || p.type === 'AM_S');   // 단독뷰어와 동일: AM만 (SE 제외 — SOC·면분포 오염 방지)
    if (S.grp) { S.scene.remove(S.grp); S.grp.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material && o.material.dispose) o.material.dispose(); }); S.grp = null; }   // GPU 버퍼 해제 (📂 재로드 누수 방지)
    const grp = new THREE.Group();
    const mesh = createInstancedSpheres(parts, 16, 0xffffff, 1.0, false);
    if (mesh) { mesh.material.shininess = 8; grp.add(mesh); }
    S.scene.add(grp); S.grp = grp;
    const nChk = (o.x_shell || []).length, F = o.faces;
    const hasRxn = !!(F && F.pos_um && F.i_rel && F.i_rel.length);
    // COMSOL 표면필드(surf)는 rxn 모드 첫 진입 때 지연 생성; frHi=프레임 p95 캐시, arrBuf=면전류 보간버퍼
    store[key] = { viz: o, meta: metaOf(o), parts, mesh, grp, nChk, F, hasRxn,
                   surf: null, frHi: [], arrBuf: hasRxn ? new Float32Array(F.pos_um.length) : null };
    if (S.meshes) ['AM_P', 'AM_S', 'MESH'].forEach(t => { if (S.meshes[t]) S.meshes[t].visible = false; });
  };
  const hiOf = (s, k) => { if (s.frHi[k] == null) { const abs = s.F.i_rel[k].map(Math.abs).sort((a, b) => a - b); s.frHi[k] = Math.max(abs[Math.floor(0.95 * (abs.length - 1))], 1e-9); } return s.frHi[k]; };
  const recolor = (frac) => {
    const c = new THREE.Color(), view = ($('cmp-st4-view') || {}).value || 'soc';
    ['A', 'B'].forEach(key => {
      const s = store[key]; if (!s || !s.mesh || !s.nChk) return;
      const rf = frac * (s.nChk - 1), t0 = Math.floor(rf), t1 = Math.min(s.nChk - 1, t0 + 1), fr = rf - t0;   // 프레임 보간
      if (view === 'rxn' && s.hasRxn) {
        if (!s.surf) { s.surf = buildComsolSurfaceMesh(s.parts, s.F); s.grp.add(s.surf.surfMesh); }  // 지연 생성
        s.mesh.visible = false; s.surf.surfMesh.visible = true;
        const nF = s.F.i_rel.length, k0 = Math.min(nF - 1, t0), k1 = Math.min(nF - 1, t1);
        const a0 = s.F.i_rel[k0], a1 = s.F.i_rel[k1], arr = s.arrBuf;
        for (let i = 0; i < arr.length; i++) arr[i] = (1 - fr) * a0[i] + fr * a1[i];   // 면전류 프레임 보간
        paintComsolSurface(s.surf, arr, (1 - fr) * hiOf(s, k0) + fr * hiOf(s, k1));
      } else {
        if (s.surf) s.surf.surfMesh.visible = false;
        s.mesh.visible = true;
        const lo = Math.min(s.meta.x0 ?? X0, s.meta.x100 ?? X100), hi = Math.max(s.meta.x0 ?? X0, s.meta.x100 ?? X100);
        const sh0 = s.viz.x_shell[t0], sh1 = s.viz.x_shell[t1], kSh = (s.viz.nr || 20) - 1;
        s.parts.forEach((p, i) => { const r0 = sh0[p.id], r1 = sh1[p.id];
          const xs = (r0 && r1) ? (1 - fr) * r0[kSh] + fr * r1[kSh] : lo;
          s.mesh.setColorAt(i, c.setHex(jetColor(Math.max(0, Math.min(1, (xs - lo) / Math.max(hi - lo, 1e-9)))))); });
        if (s.mesh.instanceColor) s.mesh.instanceColor.needsUpdate = true;
      }
    });
    const s0 = store.A || store.B;
    if (s0 && s0.nChk) { const rf = frac * (s0.nChk - 1), t0 = Math.floor(rf), t1 = Math.min(s0.nChk - 1, t0 + 1), fr = rf - t0;
      const tt = (1 - fr) * (s0.viz.t_s || [])[t0] + fr * (s0.viz.t_s || [])[t1];
      const xm = (1 - fr) * (s0.viz.x_mean || [])[t0] + fr * (s0.viz.x_mean || [])[t1];
      $('cmp-st4-t').textContent = `t=${isFinite(tt) ? tt.toFixed(0) : '?'}s · x̄=${isFinite(xm) ? xm.toFixed(4) : '?'}` + (view === 'rxn' ? ' · 반응 i/ī' : ' · SOC'); }
    if ($('cmp-st4-barlab')) $('cmp-st4-barlab').textContent = view === 'rxn' ? '|i/ī| 반응전류 (0–p95 → 핫스팟)' : 'SOC (x₀→x₁₀₀)';
  };
  const note = () => { $('cmp-st4-note').innerHTML = ['A', 'B'].map(k => { const s = store[k]; if (!s) return '';
    const m = s.meta, col = k === 'A' ? '#7dd3fc' : '#fbbf24';
    return `<span style="color:${col}">■ ${(k === 'A' ? nameA : nameB) || k}</span>: ${m.charge ? '충전' : '방전'} ${m.c_rate}C · ${m.v_min ?? '?'}–${m.v_max ?? '?'}V${m.r_int_ohm_cm2 > 0 ? ` · R_int ${m.r_int_ohm_cm2}` : ''}${_ppLab(m)}`
      + (m.charge && m.cv_hold ? ` CV종지${m.i_cut_frac}C` : '') + ` · 종료 ${m.end_reason || '?'}`; }).filter(Boolean).join('　'); };
  const loadInto = (key, o, fname) => {
    if (!o || o.kind !== 'step4_viz' || !o.x_shell) { alert((fname || key) + ': step4_viz(SOC) 아님'); return; }
    buildSide(key, key === 'A' ? SA : SB, key === 'A' ? A : B, o); note(); recolor(overlay._st4frac || 0);
  };
  const tryFetch = (key, pid) => { if (!pid || store[key]) return;
    fetch('/mpm-lab/st4/' + pid).then(r => r.ok ? r.json() : null).catch(() => null).then(o => { if (o) loadInto(key, o); }); };
  tryFetch('A', pidA); tryFetch('B', pidB);
  // 이미 로드된 게 있으면 즉시 재구성(모드 재진입)
  ['A', 'B'].forEach(k => { if (store[k]) buildSide(k, k === 'A' ? SA : SB, k === 'A' ? A : B, store[k].viz); });
  note();
  const pick = (key) => { const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json'; inp.style.display = 'none'; document.body.appendChild(inp);
    inp.onchange = e => { const f = e.target.files[0]; if (!f) { inp.remove(); return; } const rd = new FileReader();
      rd.onload = () => { let o; try { o = JSON.parse(rd.result); } catch (err) { alert('파싱 실패'); inp.remove(); return; } loadInto(key, o, f.name); inp.remove(); }; rd.readAsText(f); }; inp.click(); };
  $('cmp-st4-la').onclick = () => pick('A'); $('cmp-st4-lb').onclick = () => pick('B');
  // 2fps 자동재생 (모드 진입 시 기본 ON)
  const playBtn = $('cmp-st4-play'), fpsSel = $('cmp-st4-fps');
  const startTimer = () => { overlay._st4frac = overlay._st4frac || 0; playBtn.textContent = '⏸';
    overlay._cmpSt4Timer = setInterval(() => { if (!overlay.isConnected) { clearInterval(overlay._cmpSt4Timer); return; }
      const fps = +fpsSel.value || 2; overlay._st4frac = (overlay._st4frac + fps * 0.03 / Math.max(1, (store.A || store.B || {}).nChk - 1 || 11)) % 1;
      recolor(overlay._st4frac); }, 30); };
  playBtn.onclick = () => { if (overlay._cmpSt4Timer) { clearInterval(overlay._cmpSt4Timer); overlay._cmpSt4Timer = null; playBtn.textContent = '▶'; } else startTimer(); };
  if (!overlay._cmpSt4Timer) startTimer();
  $('cmp-st4-vprof').onclick = () => showVProfilePopup(store, nameA, nameB);
  if ($('cmp-st4-view')) $('cmp-st4-view').onchange = () => recolor(overlay._st4frac || 0);
  recolor(overlay._st4frac || 0);
}

/* 전압곡선 별도 팝업 — buildSt4Compare가 로드한 store{A,B}의 curve를 겹쳐 그림 + 조건 + PNG/CSV. */
function showVProfilePopup(store, nameA, nameB) {
  const X0 = 0.2638452245913298, X100 = 0.853974674630047;
  const have = ['A', 'B'].map(k => store[k]).filter(s => s && s.viz && s.viz.curve && s.viz.curve.V);
  if (!have.length) { alert('curve 데이터가 있는 viz가 없어요 (2C부터 자동; 1C는 curve-병합본 필요)'); return; }
  const ov = document.createElement('div'); ov.className = 'path-modal-overlay';
  ov.innerHTML = `<div class="path-modal" style="width:min(90vw,860px);background:#0d1117;color:#e5e7eb">
    <button class="path-modal-close" style="color:#9ca3af">&times;</button>
    <div style="display:flex;gap:10px;align-items:center;font-size:12px;margin-bottom:6px;flex-wrap:wrap">
      <b style="font-size:14px">📈 STEP4-v2 전압곡선 (A 실선 / B 점선)</b>
      <label>x축 <select id="vp-x" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:2px"><option value="cap">면적용량 mAh/cm²</option><option value="soc">SOC 창 %</option><option value="t">시간 min</option></select></label>
      <button id="vp-png" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:3px 10px;cursor:pointer">PNG</button>
      <button id="vp-csv" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:3px 10px;cursor:pointer">CSV</button></div>
    <canvas id="vp-cv" style="width:100%;height:420px;background:#fff;border-radius:6px"></canvas>
    <div id="vp-note" style="font-size:12px;margin-top:6px;line-height:1.8"></div></div>`;
  document.body.appendChild(ov);
  ov.querySelector('.path-modal-close').onclick = () => ov.remove();
  ov.onclick = e => { if (e.target === ov) ov.remove(); };
  const $$ = id => ov.querySelector('#' + id);
  const ser = ['A', 'B'].map((k, idx) => { const s = store[k]; if (!s || !s.viz.curve || !s.viz.curve.V) return null;
    return { key: k, name: (k === 'A' ? nameA : nameB) || k, cu: s.viz.curve, meta: s.meta, color: k === 'A' ? '#1f6fb2' : '#d1495b' }; }).filter(Boolean);
  const vtOf = s => s.cu.V_terminal || s.cu.V;   // 실측 대응 = 단자전압 (R_int=0이면 V_cell과 동일)
  const draw = () => { const cv = $$('vp-cv'), g = cv.getContext('2d'), dpr = 2; cv.width = cv.clientWidth * dpr; cv.height = cv.clientHeight * dpr; g.scale(dpr, dpr);
    const W = cv.clientWidth, H = cv.clientHeight, mL = 62, mR = 16, mT = 14, mB = 46, xmode = $$('vp-x').value;
    g.fillStyle = '#fff'; g.fillRect(0, 0, W, H);
    const xof = (s, i) => { const m = s.meta, win = Math.abs((m.x100 ?? X100) - (m.x0 ?? X0));
      const q = m.charge ? ((m.x100 ?? X100) - s.cu.x_mean[i]) : (s.cu.x_mean[i] - (m.x0 ?? X0));   // 충전 반전 방지
      if (xmode === 't') return s.cu.t_s[i] / 60; if (xmode === 'cap') return q / win * 3.1; return 100 * q / win; };
    let vlo = 9, vhi = 0, xlo = 1e9, xhi = -1e9;
    ser.forEach(s => vtOf(s).forEach((v, i) => { vlo = Math.min(vlo, v); vhi = Math.max(vhi, v); const x = xof(s, i); xlo = Math.min(xlo, x); xhi = Math.max(xhi, x); }));
    const PX = x => mL + (x - xlo) / (xhi - xlo + 1e-9) * (W - mL - mR), PY = v => mT + (1 - (v - vlo) / (vhi - vlo + 1e-9)) * (H - mT - mB);
    g.strokeStyle = '#e5e7eb'; g.lineWidth = 1; g.strokeRect(mL, mT, W - mL - mR, H - mT - mB);
    for (let k = 1; k < 5; k++) { const gy = mT + (H - mT - mB) * k / 5; g.strokeStyle = '#f3f4f6'; g.beginPath(); g.moveTo(mL, gy); g.lineTo(W - mR, gy); g.stroke(); }
    ser.forEach(s => { g.strokeStyle = s.color; g.lineWidth = 2.4; g.setLineDash(s.meta.charge ? [6, 4] : []); g.beginPath();
      vtOf(s).forEach((v, i) => { const x = PX(xof(s, i)), y = PY(v); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); });
    g.setLineDash([]); g.fillStyle = '#111'; g.font = '13px sans-serif'; g.textAlign = 'right';
    for (let k = 0; k <= 5; k++) { const v = vlo + (vhi - vlo) * k / 5; g.fillText(v.toFixed(2), mL - 6, PY(v) + 4); }
    g.textAlign = 'center';
    for (let k = 0; k <= 5; k++) { const x = xlo + (xhi - xlo) * k / 5; g.fillText(x.toFixed(xmode === 'cap' ? 2 : 0), PX(x), H - mB + 18); }
    g.fillText(xmode === 't' ? 'Time (min)' : xmode === 'cap' ? 'Delivered capacity (mAh cm⁻²)' : 'SOC window (%)', mL + (W - mL - mR) / 2, H - 6);
    g.save(); g.translate(14, mT + (H - mT - mB) / 2); g.rotate(-Math.PI / 2); g.textAlign = 'center'; g.fillText('Terminal voltage (V vs Li/Li⁺)', 0, 0); g.restore();
    let note = ser.map(s => { const m = s.meta;
      return `<span style="color:${s.color}">■</span> ${s.name}: ${m.charge ? '충전' : '방전'} ${m.c_rate}C · ${m.v_min ?? '?'}–${m.v_max ?? '?'}V${m.r_int_ohm_cm2 > 0 ? ` · R_int ${m.r_int_ohm_cm2}` : ''}${_ppLab(m)} · 종료 ${m.end_reason || '?'} · V_term ${vtOf(s)[0].toFixed(3)}→${vtOf(s)[vtOf(s).length - 1].toFixed(3)}`; }).join('<br>');
    // Δ(A−B) 정량 — 같은 프로토콜(충/방 동일) 두 곡선일 때 공통 SOC창 그리드에서 ΔV·Δη_kin 평균
    if (ser.length === 2 && !!ser[0].meta.charge === !!ser[1].meta.charge) {
      const socOf = s => { const m = s.meta, w = Math.abs((m.x100 ?? X100) - (m.x0 ?? X0)) || 1;
        return s.cu.x_mean.map(x => 100 * (m.charge ? ((m.x100 ?? X100) - x) : (x - (m.x0 ?? X0))) / w); };
      const prep = s => { let xs = socOf(s), vs = vtOf(s), ks = s.cu.eta_kin_mV || null;
        if (xs[0] > xs[xs.length - 1]) { xs = [...xs].reverse(); vs = [...vs].reverse(); ks = ks ? [...ks].reverse() : null; }
        return { xs, vs, ks }; };
      const A2 = prep(ser[0]), B2 = prep(ser[1]);
      const lo2 = Math.max(A2.xs[0], B2.xs[0]), hi2 = Math.min(A2.xs[A2.xs.length - 1], B2.xs[B2.xs.length - 1]);
      if (hi2 - lo2 > 5) {
        const itp = (xs, ys, q) => { let i = 1; while (i < xs.length && xs[i] < q) i++;
          if (i >= xs.length) return ys[ys.length - 1];
          const t = (q - xs[i - 1]) / Math.max(xs[i] - xs[i - 1], 1e-12); return ys[i - 1] + t * (ys[i] - ys[i - 1]); };
        const dV = [], dK = [];
        for (let q = lo2; q <= hi2 + 1e-9; q += (hi2 - lo2) / 24) {
          dV.push((itp(A2.xs, A2.vs, q) - itp(B2.xs, B2.vs, q)) * 1e3);
          if (A2.ks && B2.ks) dK.push(itp(A2.xs, A2.ks, q) - itp(B2.xs, B2.ks, q));
        }
        const mean = a => a.reduce((x, y) => x + y, 0) / Math.max(a.length, 1);
        note += `<br><b>Δ(A−B)</b> 공통 SOC ${lo2.toFixed(0)}–${hi2.toFixed(0)}%: <b>ΔV 평균 ${mean(dV) >= 0 ? '+' : ''}${mean(dV).toFixed(1)} mV</b>`
          + ` (${Math.min(...dV).toFixed(1)}…${Math.max(...dV).toFixed(1)})`
          + (dK.length ? ` · Δη_kin 평균 ${mean(dK) >= 0 ? '+' : ''}${mean(dK).toFixed(1)} mV` : '')
          + ' <span style="color:#9ca3af">— V=단자전압(V_cell+I·R_int); 낮은 쪽이 과전압 우위; 분해는 각 케이스 📈 곡선 PNG 2단 패널</span>';
      }
    }
    $$('vp-note').innerHTML = note; };
  $$('vp-x').onchange = draw;
  $$('vp-png').onclick = () => { const a = document.createElement('a'); a.href = $$('vp-cv').toDataURL('image/png'); a.download = 'step4_vprofile.png'; document.body.appendChild(a); a.click(); a.remove(); };
  $$('vp-csv').onclick = () => { const out = ['series,condition,step,t_s,V_terminal,V_cell,x_mean'];
    ser.forEach(s => s.cu.V.forEach((v, i) => out.push([JSON.stringify(s.name), `${s.meta.charge ? 'charge' : 'discharge'}_${s.meta.c_rate}C`, i + 1, s.cu.t_s[i], vtOf(s)[i], v, s.cu.x_mean[i]].join(','))));
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([out.join('\n')], { type: 'text/csv' })); a.download = 'step4_vprofile.csv'; document.body.appendChild(a); a.click(); a.remove(); };
  draw();
}
/* ⚖ 비교표 — **없는 AM 상** (그 침대에 그 상 입자 0 개) 의 칸 (2026-10-21 · 1저자 10-20 화면 · 수정표 F11).
 *   payload 의 coverage_AM_{P,S}_* 는 그 상 입자가 0 개여도 0.0 을 싣는다 — 분모 0 의 자리채움이지 측정이 아니다
 *   (scripts/mpm_webapp_payload.py deformed_coverage `max(len(idx), 1)` · scripts/mpm3d_compaction.py
 *    coverage_fraction `tot == 0 → 0.0` · 같은 경우 강체 짝 geometric_coverage 는 None).
 *   SDCP 침대 (NCM811 단일 크기) = AM_S 한 상인데 AM_P 행이 0.0000 으로 보였다 — 07-18 규칙 (929c26543) 은
 *   AM_S 가 없을 때만 행을 숨겼다 (그때 SDCP 침대는 AM_P 한 상).
 *   규칙 (상 판정 = payload `particles[].type` — 07-18 규칙과 같은 술어):
 *     · 두 침대 모두 그 상이 없으면 행 생략 + 알림 (조용히 숨기지 않는다)
 *     · 한쪽만 없으면 그 칸 = null → '—' (Δ 도 '—') + 알림 — 옛 표시 = 0.0000 · Δ −100.0 %
 *     · 있는 상의 0 은 그대로 (무접촉 0 ≠ 없는 상 N/A · DESC-05 부류)
 *   rows = [라벨, A 값, B 값, 설명 …] — 라벨에 'AM_P' / 'AM_S' 가 든 행이 그 상의 행.
 *   돌려주는 것 = { rows, notes } (notes = 표 밖에 붙일 평문 줄 · 고정 글 + 상 이름뿐 = payload 문자열 없음). */
function labCmpAbsentPhase(rows, A, B) {
  const has = (P, ph) => ((P || {}).particles || []).some(p => p.type === ph);
  const PH = ['AM_P', 'AM_S'];
  const pres = {};
  PH.forEach(ph => { pres[ph] = { A: has(A, ph), B: has(B, ph) }; });
  const out = [];
  for (const r of rows) {
    const ph = PH.find(x => String(r[0]).includes(x));
    if (!ph) { out.push(r); continue; }
    const p = pres[ph];
    if (!p.A && !p.B) continue;                                    // 두 침대 모두 없는 상 → 행 생략 (아래 알림)
    out.push([r[0], p.A ? r[1] : null, p.B ? r[2] : null, ...r.slice(3)]);
  }
  const notes = [];
  PH.forEach(ph => {
    const p = pres[ph];
    if (!rows.some(r => String(r[0]).includes(ph))) return;       // 그 상의 행이 애초에 없으면 알림도 없다
    if (!p.A && !p.B) {
      notes.push(ph + ' 행 생략 — 두 침대 모두 ' + ph + ' 입자 0 개 (없는 상 = N/A · payload 의 coverage_'
        + ph + '_* 0.0 은 측정값이 아니라 분모 0 의 자리채움)');
    } else if (!p.A || !p.B) {
      const s = p.A ? 'B' : 'A';
      notes.push(ph + ' 행의 ' + s + ' 칸 "—" = ' + s + ' 침대에 ' + ph + ' 입자 0 개 (없는 상 = N/A · 측정 0 % 아님 · Δ 없음)');
    }
  });
  return { rows: out, notes };
}
export async function showLabCompareModal(pidA, pidB, nameA, nameB) {
  injectCSS();
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:97vw;max-width:97vw;background:#0d1117;color:#e5e7eb">
      <button class="path-modal-close" style="color:#9ca3af">&times;</button>
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;flex-wrap:wrap">
        <b style="font-size:14px">⚖ 케이스 비교</b>
        <select id="cmp-mode" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:3px 6px;font-size:12px">
          <option value="wiring">전기 배선 — 탄소 접점 패치 (공동 스케일 ★)</option>
          <option value="wiring_delta">Δ 배선 — 접점 차이 A−B (같은 골격 전용 ★)</option>
          <option value="je_field">⚡ 전자 전류밀도 필드</option>
          <option value="ji_field">⚡ 이온 전류밀도 필드</option>
          <option value="kt_field">&#x1F525; 열류 필드 (|k∇T|)</option>
          <option value="je">전자 — AM 입자별 (je)</option>
          <option value="je_delta">Δ 재분배 — bare/wetted 비율</option>
          <option value="jrxn">🔋 반응 전류밀도 (STEP4)</option>
          <option value="st4_v2">🔋 STEP4-v2 충방전 곡선 (A·B 겹침 + 조건)</option>
          <option value="additives">도전재 — 전체</option>
          <option value="add_vgcf">　└ VGCF만</option>
          <option value="add_superp">　└ Super P만</option>
          <option value="add_ptfe">　└ PTFE만</option>
          <option value="add_sdcp">　└ SDCP만</option>
          <option value="add_swcnt">　└ SWCNT만</option>
          <option value="pore">기공 (pore)</option>
        </select>
        <label id="cmp-bb-wrap" style="display:none;font-size:11.5px;color:#e5e7eb;align-items:center;gap:4px">
          <input type="checkbox" id="cmp-bb-on" checked> 🔥백본
          <input type="range" id="cmp-bb-pct" min="30" max="95" step="5" value="80" style="width:88px;accent-color:#f97316">
          <span id="cmp-bb-lab" style="color:#9ca3af">80%</span></label>
        <label id="cmp-patch-wrap" style="font-size:11.5px;color:#e5e7eb;display:flex;align-items:center;gap:4px">
          패치 <input type="range" id="cmp-patch" min="0.5" max="3" step="0.25" value="1.5" style="width:70px;accent-color:#34d399">
          <span id="cmp-patch-lab" style="color:#9ca3af">1.5×</span></label>
        <label id="cmp-glow-wrap" style="font-size:11.5px;color:#e5e7eb;display:flex;align-items:center;gap:3px"
          title="x-ray 깊이누적 발광 (primer 논문 Fig4f 문법) — 겹칠수록 색이 짙어져 케이스 차이가 증폭됨. 필드 모드에선 고스트 없이 순수 볼륨 렌더">
          ✨<input type="checkbox" id="cmp-glow" checked>glow</label>
        <span id="cmp-wscale-wrap" style="font-size:11.5px;color:#e5e7eb;display:inline-flex;align-items:center;gap:5px;flex-wrap:wrap">
          <select id="cmp-wscale-mode" title="배선 공동 스케일 모드 — 원래 도메인 패치+glow 그대로 유지하며 정규화 하한/상한으로 즉시 이동 (jet 0.85–1.25 / 0.80–1.20 / RdBu_r 0.80–1.20 / jet 0.90–1.36)"
            style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px">
            <option value="default">기본 (p5–95 · γ1.6)</option>
            <option value="contrast">대비 강조 (p15–85 · γ1.0)</option>
            <option value="fig5a_085_125">Fig5a (jet 0.85–1.25)</option>
            <option value="fig5a_080_120">Fig5a (jet 0.80–1.20)</option>
            <option value="fig5a_bwr_080_120">Fig5a (파랑–흰–빨 0.80–1.20)</option>
            <option value="fig5a_090_136">Fig5a (jet 0.90–1.36)</option>
            <option value="norm_custom">정규화 범위 직접 지정</option>
            <option value="custom">백분위 직접 지정</option>
          </select>
          <span id="cmp-wpct-wrap" style="display:inline-flex;align-items:center;gap:4px">
            <label style="display:flex;align-items:center;gap:2px" title="공동 스케일 하한 백분위 (%)">하한<input type="number" id="cmp-wlo" min="0" max="45" step="1" value="5" style="width:40px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px">%</label>
            <label style="display:flex;align-items:center;gap:2px" title="공동 스케일 상한 백분위 (%)">상한<input type="number" id="cmp-whi" min="55" max="100" step="1" value="95" style="width:42px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px">%</label>
          </span>
          <span id="cmp-wnorm-wrap" style="display:inline-flex;align-items:center;gap:4px">
            <label style="display:flex;align-items:center;gap:2px" title="정규화 하한값 (SBE 중앙값=1.00 기준 — 값 바꾸면 바로 그 하한으로 적용)">min<input type="number" id="cmp-wnlo" min="0.1" max="2.0" step="0.01" value="0.85" style="width:50px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px"></label>
            <label style="display:flex;align-items:center;gap:2px" title="정규화 상한값 (SBE 중앙값=1.00 기준 — 값 바꾸면 바로 그 상한으로 적용)">max<input type="number" id="cmp-wnhi" min="0.5" max="3.0" step="0.01" value="1.25" style="width:50px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px"></label>
          </span>
          <label style="display:flex;align-items:center;gap:2px" title="컬러맵 감마 (1.0=선형, 1.6=기존)">γ<input type="number" id="cmp-wgam" min="0.5" max="2.5" step="0.1" value="1.6" style="width:44px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px"></label>
          <select id="cmp-wcmap" title="컬러맵 (jet 또는 파랑–흰색–빨강 RdBu_r)"
            style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px">
            <option value="jet">jet</option>
            <option value="rdbu_r">파랑–흰–빨 (RdBu_r)</option>
          </select>
          <label style="display:flex;align-items:center;gap:3px" title="불투명 전체구 단색 채색 (회색 바탕 · 접촉 패치 · glow 끔, opacity 1.0)">
            <input type="checkbox" id="cmp-wsolid">불투명 전체구</label>
          <button id="cmp-wcsv" type="button" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:4px;font-size:11px;padding:2px 7px;cursor:pointer"
            title="입자별 CA density (SBE/DBE 원값·정규화값) CSV 내려받기">입자 CSV</button>
        </span>
        <span id="cmp-add-wrap" style="display:none;font-size:11.5px;color:#e5e7eb;align-items:center;gap:4px">
          <select id="cmp-add-lock" title="첨가제(VGCF·PTFE·SDCP 등) 표시 모드 — 함량비 락은 두 패널의 표시 샘플링률을 실제 additive_counts 비율(예: VGCF 1:1, PTFE 2:1)에 맞춰 통일. 전부 표시는 payload 원본 가닥/점 그대로 표시"
            style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px">
            <option value="lock">함량비 락 (공통 샘플링률 ★)</option>
            <option value="all">전부 표시 (원본)</option>
          </select>
        </span>
        <span id="cmp-fldops-wrap" style="display:none;font-size:11.5px;color:#e5e7eb;align-items:center;gap:8px">
          <label style="display:flex;align-items:center;gap:3px"
            title="공동스케일: 두 필드를 같은 눈금으로 정렬 → 절대 세기 차이가 색으로 (끄면 자기 정규화=패턴만).  프레임: p99.8-max=두 패널 실측 p99.8 의 max(★기본, 클리핑 없음) / σ-max=σ_eff 비례 근사(⚠ 이온에서 깨진다 — σ 큰 쪽이 p99.8 큰 쪽이 아니다) / @1C-peak=운전 핫스팟">
            <input type="checkbox" id="cmp-joint">공동스케일</label>
          <select id="cmp-joint-ref" title="공동 스케일 기준(프레임·컬러 상단 앵커) — σ-max=@1V 수송(σ_eff, 클리핑없음) / @1C-peak=운전 핫스팟(focus×j_1C, 273 천장·SBE) / A·B=그 케이스 기준(반대쪽 넘치면 포화-클립)"
            style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 2px">
            <option value="p998">기준 p99.8-max (실측 천장 ★)</option><option value="max">기준 σ-max (@1V 수송 · 근사)</option><option value="1C">기준 @1C-peak (핫스팟)</option><option value="A">기준 A</option><option value="B">기준 B</option></select>
          <select id="cmp-fceil-preset" title="공동 스케일 상한 배율 — ×1 = p99.8 기본, ×2~×3 = 두 패널에 동일한 더 높은 상한을 적용해 상위 포화(빨강 쏠림)를 풀고 백본 대비를 선명하게 표현"
            style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 2px">
            <option value="1">상한 ×1 (p99.8 기본)</option><option value="2">상한 ×2 (대비 ★)</option><option value="2.4">상한 ×2.4</option><option value="3">상한 ×3</option><option value="custom">상한 직접</option></select>
          <label style="display:flex;align-items:center;gap:2px" title="공동 스케일 상한 배율 직접 입력 (0.5–10×)">×<input type="number" id="cmp-fceil" min="0.5" max="10" step="0.2" value="1"
            style="width:42px;background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;font-size:11px;padding:1px 3px"></label>
          <label style="display:flex;align-items:center;gap:3px"
            title="백본을 점 대신 복셀 큐브로 — 인접 복셀이 붙어 연속 통로로 보임 (COMSOL 볼륨 문법)">
            <input type="checkbox" id="cmp-cube" checked>이어짐</label>
          <label style="display:flex;align-items:center;gap:3px"
            title="AM 입자 고스트(밝은 종이-회색) — 전류가 어느 입자 사이를 지나는지 컨텍스트">
            <input type="checkbox" id="cmp-ghost" checked>AM</label></span>
        <label style="font-size:11.5px;color:#e5e7eb;display:flex;align-items:center;gap:4px">
          <input type="checkbox" id="cmp-clip"> 단면
          <input type="range" id="cmp-clip-pos" min="2" max="98" value="50" style="width:88px;accent-color:#6c8cff"></label>
        <span style="display:flex;align-items:center;gap:4px;font-size:11.5px;color:#e5e7eb">
          <button id="cmp-zo" style="background:#334155;color:#fff;border:none;border-radius:4px;width:22px;height:22px;cursor:pointer">−</button>
          <input type="range" id="cmp-zoom" min="30" max="350" value="200" step="5" style="width:88px;accent-color:#6c8cff">
          <button id="cmp-zi" style="background:#334155;color:#fff;border:none;border-radius:4px;width:22px;height:22px;cursor:pointer">+</button></span>
        <span id="cmp-status" style="font-size:12px;color:#fbbf24">payload 2개 로딩 중… (수십 MB — 수십 초 걸릴 수 있어요)</span>
        <span style="flex:1"></span>
        <button id="cmp-cbar" class="data-modal-btn" style="width:auto;margin:0;padding:5px 12px"
          title="현재 모드의 컬러바를 논문용 PNG로 (흰 배경·3× 인쇄 해상·뷰어와 동일 감마)">컬러바</button>
        <button id="cmp-legend" class="data-modal-btn" style="width:auto;margin:0;padding:5px 12px"
          title="컴포넌트 범례 시트 PNG (NCM/SE/VGCF/SuperP/PTFE/SDCP — 뷰어 색상, manuscript 범례 문법)">범례</button>
        <button id="cmp-png" class="data-modal-btn" style="width:auto;margin:0;padding:5px 12px"
          title="A|B 합성 한 장 (4× 고해상, 흰 배경+이름표)">PNG</button>
        <button id="cmp-shot" class="data-modal-btn" style="width:auto;margin:0;padding:5px 12px"
          title="A·B 각각 별도 파일 — 투명 배경 4× 고해상 (PPT/논문 오버레이용, 메인 뷰어 Screenshot과 동일 문법)">투명샷 ×2</button>
        <button id="cmp-shot-white" class="data-modal-btn" style="width:auto;margin:0;padding:5px 12px"
          title="A·B 각각 별도 파일 — 흰 배경(#ffffff) 가로 3000px 이상 고해상 PNG">흰바탕샷 ×2</button>
      </div>
      <div id="cmp-table" style="font-size:12px;margin-bottom:6px;overflow-x:auto"></div>
      <div id="cmp-st4-wrap" style="display:none;margin-bottom:8px">
        <div style="display:flex;gap:8px;align-items:center;font-size:12px;flex-wrap:wrap">
          <b style="color:#e5e7eb">🔋 STEP4-v2 애니메이션</b>
          <select id="cmp-st4-view" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:2px"><option value="soc" selected>입자 SOC 코어-셸</option><option value="rxn">표면 반응전류(면분포)</option></select>
          <button id="cmp-st4-play" title="재생/정지" style="background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:5px;padding:2px 9px;cursor:pointer;font-size:13px">⏸</button>
          <select id="cmp-st4-fps" style="background:#16192e;color:#e4e6f0;border:1px solid #2a2d3e;border-radius:4px;padding:2px"><option value="2" selected>2 fps</option><option value="4">4 fps</option><option value="8">8 fps</option></select>
          <span id="cmp-st4-t" style="color:#9ca3af"></span>
          <span style="flex:1"></span>
          <button id="cmp-st4-la" style="background:#1f2937;color:#7dd3fc;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer">📂 A viz</button>
          <button id="cmp-st4-lb" style="background:#1f2937;color:#fbbf24;border:1px solid #374151;border-radius:5px;padding:2px 8px;cursor:pointer">📂 B viz</button>
          <button id="cmp-st4-vprof" style="background:#16324a;color:#e5e7eb;border:1px solid #2563eb;border-radius:5px;padding:2px 10px;cursor:pointer">📈 전압곡선 팝업</button>
        </div>
        <div style="display:flex;align-items:center;gap:8px;margin-top:4px">
          <div style="flex:1;height:9px;border-radius:3px;background:linear-gradient(90deg,#0000ff,#00ffff,#00ff00,#ffff00,#ff0000)"></div>
          <span id="cmp-st4-barlab" style="color:#9ca3af;font-size:10px;white-space:nowrap">SOC (x₀→x₁₀₀)</span>
        </div>
        <div id="cmp-st4-note" style="color:#6b7280;font-size:11px;margin-top:3px"></div>
      </div>
      <div style="display:flex;gap:8px">
        <div style="flex:1;min-width:0">
          <div id="cmp-name-a" style="font-size:13px;font-weight:600;color:#7dd3fc;margin-bottom:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis"></div>
          <div id="cmp-view-a" style="height:56vh;background:#f4f5f8;border-radius:8px;overflow:hidden"></div>
          <div id="cmp-leg-a" style="font-size:11px;color:#9ca3af;margin-top:3px;min-height:26px"></div>
        </div>
        <div style="flex:1;min-width:0">
          <div id="cmp-name-b" style="font-size:13px;font-weight:600;color:#fbbf24;margin-bottom:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis"></div>
          <div id="cmp-view-b" style="height:56vh;background:#f4f5f8;border-radius:8px;overflow:hidden"></div>
          <div id="cmp-leg-b" style="font-size:11px;color:#9ca3af;margin-top:3px;min-height:26px"></div>
        </div>
      </div>
    </div>`;
  document.body.appendChild(overlay);
  const $ = (id) => overlay.querySelector('#' + id);
  // ── 논문용 컬러바/범례 내보내기 (user 2026-07-15: "manuscript 느낌의 컬러바 + 컴포넌트 이미지") ──
  let cbarSpec = null;                                       // rebuild()가 모드별로 채움
  const dlCanvas = (cv, name) => {
    const a2 = document.createElement('a'); a2.href = cv.toDataURL('image/png'); a2.download = name;
    document.body.appendChild(a2); a2.click(); a2.remove();
  };
  $('cmp-cbar').onclick = () => exportColorbarPNG(
    cbarSpec, 'colorbar_' + (($('cmp-mode') || {}).value || 'view') + '.png');
  $('cmp-legend').onclick = () => {
    // 컴포넌트 범례 시트 — manuscript 범례 문법(아이콘+라벨 한 줄), 색은 뷰어 실제 팔레트
    const items = [
      ['NCM (AM_P)', '#3a3a3a', 'sphere'], ['NCM (AM_S)', '#888888', 'sphere'],
      ['SE (Li₆PS₅Cl)', '#e8d68a', 'blob'], ['VGCF', '#22d3ee', 'fibre'],
      ['Super P', '#ec4899', 'dots'], ['PTFE', '#f59e0b', 'wave'], ['SDCP', '#ff3b30', 'dot'],
      ['SWCNT sheath', '#22c55e', 'fibre'],
    ];
    const S2 = 6, W2 = 830 * S2, H2 = 52 * S2;   // 논문 인쇄용 6× (~5000px)
    const cv = document.createElement('canvas'); cv.width = W2; cv.height = H2;
    const cx = cv.getContext('2d');
    cx.fillStyle = '#ffffff'; cx.fillRect(0, 0, W2, H2);
    let x = 14 * S2; const cy = 26 * S2;
    for (const [lab, col, kind] of items) {
      cx.strokeStyle = col; cx.fillStyle = col; cx.lineWidth = 2.6 * S2; cx.lineCap = 'round';
      if (kind === 'sphere') {
        const g2 = cx.createRadialGradient(x + 6 * S2, cy - 3 * S2, S2, x + 8 * S2, cy, 9 * S2);
        g2.addColorStop(0, '#ffffff'); g2.addColorStop(0.3, col); g2.addColorStop(1, col);
        cx.fillStyle = g2; cx.beginPath(); cx.arc(x + 8 * S2, cy, 8 * S2, 0, 7); cx.fill();
      } else if (kind === 'blob') {
        cx.globalAlpha = 0.85; cx.beginPath(); cx.arc(x + 8 * S2, cy, 8.5 * S2, 0, 7); cx.fill();
        cx.globalAlpha = 1;
      } else if (kind === 'fibre') {
        cx.beginPath(); cx.moveTo(x, cy + 5 * S2);
        cx.quadraticCurveTo(x + 8 * S2, cy - 8 * S2, x + 16 * S2, cy + 3 * S2); cx.stroke();
      } else if (kind === 'wave') {
        cx.beginPath(); cx.moveTo(x, cy + 3 * S2);
        cx.bezierCurveTo(x + 5 * S2, cy - 7 * S2, x + 11 * S2, cy + 9 * S2, x + 16 * S2, cy - 3 * S2); cx.stroke();
      } else if (kind === 'dots') {
        for (const [ox, oy] of [[3, -2], [8, 2], [12, -3]]) {
          cx.beginPath(); cx.arc(x + ox * S2, cy + oy * S2, 2.6 * S2, 0, 7); cx.fill();
        }
      } else {
        cx.beginPath(); cx.arc(x + 8 * S2, cy, 4 * S2, 0, 7); cx.fill();
      }
      cx.fillStyle = '#111111'; cx.font = `${11.5 * S2}px Arial`; cx.textAlign = 'left';
      cx.fillText(lab, x + 20 * S2, cy + 4 * S2);
      x += 20 * S2 + cx.measureText(lab).width + 18 * S2;
    }
    dlCanvas(cv, 'component_legend.png');
  };
  $('cmp-name-a').textContent = 'A · ' + (nameA || pidA);
  $('cmp-name-b').textContent = 'B · ' + (nameB || pidB);
  let stopped = false;
  const sides = [];
  const close = () => {
    stopped = true;
    sides.forEach(S => { try { S.ctrl.dispose(); S.renderer.dispose(); } catch (e) { /* ignore */ } });
    overlay.remove();
  };
  overlay.querySelector('.path-modal-close').addEventListener('click', close);
  overlay.onclick = (e) => { if (e.target === overlay) close(); };

  let A, B;
  try {
    [A, B] = await Promise.all([pidA, pidB].map(pid =>
      fetch('/mpm-lab/data/' + encodeURIComponent(pid))
        .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })));
  } catch (e) {
    $('cmp-status').textContent = '로딩 실패: ' + e.message;
    return;
  }
  if (!overlay.isConnected) return;                        // closed while loading
  $('cmp-status').textContent = '';
  try {                                                    // build errors → 모달 안에 표시 (silent-fail 금지)

  // ── 정량 표 ──
  const mmA = A.mpm_metrics || {}, mmB = B.mpm_metrics || {};
  const sA = mmA.step3 || {}, sB = mmB.step3 || {};
  const ecA = A.econn_summary || mmA.econn_summary || {}, ecB = B.econn_summary || mmB.econn_summary || {};
  const wireA = _wiringCounts(A.particles, A.additive_points, mmA.additive_counts,
                              (A.box || {}).x_max || 0, (A.box || {}).y_max || 0);
  const wireB = _wiringCounts(B.particles, B.additive_points, mmB.additive_counts,
                              (B.box || {}).x_max || 0, (B.box || {}).y_max || 0);
  const gsh = (s, k, ph) => 100 * (((s || {})[k] || {})[ph] || 0);
  //  ★★★ 2026-08-30 — **어느 팔을 보고 있는지 제목에 박는다.**
  //    뷰어는 payload **하나**만 읽으므로 여기 σ 는 그 팔(single origin)의 값이다.
  //    코호트 8팔 평균과 셋째 자리에서 갈리는데(예: 0.0545 vs 0.0540) 화면 값을 논문에
  //    인용하면 표와 어긋난다.  ⇒ origin 을 보여 **팔 값임을 자명하게** 만든다.
  //    ⚠ 8팔 평균을 여기 표시하지 않는다 — 로드한 파일에 없는 숫자를 그리는 것은
  //      이 리포가 반복해서 맞은 실패 유형이다.  평균이 필요하면 코호트 요약을 따로 싣는다.
  //  ⚠ 2026-08-30 (R15 J) — **fail-closed 로 고친다.**  초판은 ⓐ 결손을 조용히 숨기고
  //    (둘 다 없으면 태그가 사라졌다) ⓑ 0 이 아닌 값을 **검증 없이 ½ 로** 찍었다.
  //    ⇒ 결손은 `없음` 으로 **드러내고**, {0, vox/2} 가 아닌 값은 원값을 그대로 보인다.
  const _armTag = (a, b) => {
    const o = (s) => {
      const m = (s || {}).manifest || {};
      const v = m.origin_shift_um, vox = +m.vox_um;
      if (!Array.isArray(v) || v.length !== 3) return '없음';
      const half = (vox > 0) ? vox / 2 : null;
      return '(' + v.map((x) => {
        const n = +x;
        if (n === 0) return '0';
        if (half !== null && Math.abs(n - half) < 1e-9) return '½';
        return String(x);                      // ⚠ 등록 밖 값 — 숨기지 않고 그대로 보인다
      }).join(',') + ')';
    };
    const oa = o(a), ob = o(b);
    const bad = (oa === '없음' || ob === '없음');
    return '  ⟨팔 ' + oa + (ob !== oa ? ' / ' + ob : '')
         + (bad ? ' · ⚠ origin 기록 없음' : '') + ' · 코호트 평균 아님⟩';
  };
  // 운전(1C) 평균 전류밀도 = 면적용량[mAh/cm²]×1C = j_1C [mA/cm²] (payload field_scale_e.j_1C_mA_cm2).
  //   초표면(σ_eff/L) 평균 → 전류보존으로 전자·이온 동일값.  국소 피크는 ×focus(아래 집중 행).
  const jc1 = (s) => { const f = (s || {}).field_scale_e || {}; return (f.j_1C_mA_cm2 != null ? f.j_1C_mA_cm2 : f.areal_capacity_mAh_cm2); };
  // 축별 설명 카드 (hover) — 정의·유도식·논문 표현 팁 (분석 요약 문법)
  const rowsQ = [
    ['σ_e_eff (S/cm)' + _armTag(sA, sB), sA.sigma_e_eff_S_cm, sB.sigma_e_eff_S_cm,
     '유효 through-plane 전자전도도.\n복셀 Kirchhoff: ∇·(σ∇φ)=0, 플레이트 ΔV=1V, 측면 Neumann → σ_eff = I·L/(A·ΔV).\n전도상: AM + VGCF/SuperP + SDCP(250 S/cm 앵커).\n논문: "effective through-plane electronic conductivity".\n⚠ 여기 Δ% 는 **불러온 payload 의 침대·격자·스탬프 규약**에서 나온 값이다 — 헤드라인이 아니다.  옛 "+52 %" 는 vox 0.4 점-스탬프 산물로 2026-08-13 철회됐다 (claims.json CL-24).\n⚠⚠ **이 값은 불러온 payload 한 팔(single origin)의 값이다.**  origin factorial 코호트의 8팔 평균이 아니다 — 논문·표에는 **코호트 평균**을 쓴다 (원장 table_s3_data).  제목 옆 origin 태그로 어느 팔인지 확인할 것.'],
    ['σ_ion_eff (S/cm)' + _armTag(sA, sB), sA.sigma_ion_eff_S_cm, sB.sigma_ion_eff_S_cm,
     '유효 through-plane 이온전도도 (같은 솔브, 전도상 = SE + SDCP).\nSE는 t⁺≈1 단일이온 전도체 → 정상상태 이온망은 순수 옴 저항망.\n논문: Bazzoun 2026 RNM/EIS 축과 직접 비교 가능 — "effective ionic conductivity".'],
    ['⟨J_e⟩ 평균 (A/cm²@1V)', (sA.field_scale_e || {}).j_mean_z_A_cm2_per_V, (sB.field_scale_e || {}).j_mean_z_A_cm2_per_V,
     '평균 관통 전류밀도 ⟨J_z⟩ = σ_eff·ΔV/L (옴 항등식 — σ 행과 Δ% 동일해야 정상 = 자기검산 행).\n⚠ @1V = 수송능 프로브(선형, 운전점 아님) — 1V 물리 ≠ 1C 물리.  실운전 전류는 아래 @1C 행.\n논문: "mean through-plane current density @1V bias".'],
    ['⟨J_ion⟩ 평균 (A/cm²@1V)', (sA.field_scale_ion || {}).j_mean_z_A_cm2_per_V, (sB.field_scale_ion || {}).j_mean_z_A_cm2_per_V,
     '이온판 옴 항등식 ⟨J_z⟩ = σ_ion·ΔV/L.\n@1V은 σ_ion/L(전송능) → 전자와 10⁴× 격차나 이는 프로브값(1V 물리).  실운전(1C)에선 전류보존으로 전자와 같아지고, 격차는 과전위(분극)로 이동.'],
    ['⟨J_e⟩ 평균 (mA/cm²@1C)', jc1(sA), jc1(sB),
     '운전(1C) 전자 평균 전류밀도 = 면적용량[mAh/cm²]×1C = j_1C [mA/cm²] (payload j_1C_mA_cm2).\n@1V 프로브(σ_e/L=273 A/cm²)를 실운전 전류로 환산한 값 — 전류가 rate-고정이라 평균은 j_1C(~3 mA/cm²).\n전류보존으로 이온판과 동일값; σ 차이는 과전위 η=J·L/σ로 이동(이온이 10⁴× 비쌈). 국소 피크 = j_1C × 집중(focus 행).'],
    ['⟨J_ion⟩ 평균 (mA/cm²@1C)', jc1(sA), jc1(sB),
     '운전(1C) 이온 평균 전류밀도 = j_1C [mA/cm²] — 전류보존이라 전자판과 같은 값.\n@1V의 σ_ion/L(0.028 A/cm²)와 전자 273의 10⁴× 격차는 운전전류에선 사라짐(둘 다 총전류 j_1C를 나름).\n채널 차이는 평균이 아니라 국소 집중(focus 행)·과전위에서 드러남.'],
    ['e-집중 p99.8 (× J_app)', (sA.field_scale_e || {}).focus_top, (sB.field_scale_e || {}).focus_top,
     '전류 집중계수 focus = J(p99.8) / J_app — 선형해라 바이어스 무관(구조 고유량).\n분자 = 도체 복셀만의 |J| 99.8 백분위(장 전수) · 분모 J_app = I/A = σ_eff·ΔV/L = 공극·SE 포함 전 단면 인가 전류밀도 ⇒ **모집단이 다르다**(Markov 500 상한은 같은 모집단 비에만 걸린다 — 그 비는 "×⟨|J|⟩_도체셀" 로 따로 싣는다).\n국소 운전값 = focus × 면적전류 × C-rate [mA/cm²].\n↓ = 직렬 병목 해소(평균은 오르고 극단 핫스팟 의존은 준다).\n⚠ SELF-45 이전(2026-09-22)에 만들어진 payload 의 focus_top 은 **그림 점군**의 백분위라 과대다 (--field-max-points 의 함수) — scripts/repair_focus_top.py 로 고쳐 읽을 것.\n⚠ 옛 캡션의 "(+52%) / (−23%)" 숫자는 vox 0.4 점-스탬프 산물로 **철회**됐다 (CL-24) — 방향만 읽고 값은 payload 에서 볼 것. 논문: "current-focusing factor".'],
    ['ion-집중 p99.8 (× J_app)', (sA.field_scale_ion || {}).focus_top, (sB.field_scale_ion || {}).focus_top,
     '이온판 집중계수 — 최악 SE 목(constriction)의 국소 전류 / 인가 전류밀도 J_app(전 단면).\n↓ = SDCP 이온 우회로(분담 13.8%)가 SE 병목을 분산 → 국소 SE 과부하 완화 = 수명/안정성 축의 이득.\n⚠ 이온망은 SE 매트릭스가 모집단이라 도체셀 수 N 이 전자망보다 훨씬 크다 ⇒ SELF-45 의 옛 편향이 **채널마다 달랐다**.  전자↔이온 집중도를 나란히 비교하려면 둘 다 고친 값으로 할 것.\n논문: "peak constriction current −8%; the ionic counterpart of series-constriction relief".'],
    ['e-분담 SDCP (%)', gsh(sA, 'dissipation_share', 'SDCP'), gsh(sB, 'dissipation_share', 'SDCP'),
     'SDCP의 전자 줄열(소산) 분담 = P_SDCP/ΣP (Kirchhoff 해의 에너지 분해).\n병렬 전도라면 이득 ≈ 분담이어야 하는데 실제 분담은 그보다 훨씬 작다 = **직렬 병목 해소**의 시그니처.\n⚠ 옛 "분담 7.3%로 +52%" 짝은 vox 0.4 점-스탬프 산물로 **철회** (CL-24).  σ_SDCP 스윕의 분담↓·이득↑ 역행(방향)은 유지.'],
    ['ion-분담 SDCP (%)', gsh(sA, 'ion_dissipation_share', 'SDCP'), gsh(sB, 'ion_dissipation_share', 'SDCP'),
     'SDCP의 이온 소산 분담 (σ_ion_SDCP = 0.001 S/cm 훅 — SE의 1/3).\n"SDCP는 이온 절연체가 아니다" 원칙의 정량 발현.\n⚠ 옛 "이온 +5.6%" 는 **철회** — 격자를 조이면 이온 이득은 **부호가 뒤집힌다**(+7.42 → −0.92 %, CL-24).'],
    ['R_geom (Ω·cm²)', (sA.collector_geometric || {}).R_geom_ohm_cm2, (sB.collector_geometric || {}).R_geom_ohm_cm2,
     '집전체 기하 접촉저항 (모델 출력): 이중 솔브 R_geom = L·(1/σ_bare − 1/σ_wetted).\nbare = 바닥 실접촉 crown만 / wetted = 전면 접촉 가정.\n측정 R_int(Fig6e: SBE 110/DBE 46 Ω·cm²)와의 갭 = 화학/열화 몫 — 기하만으로는 µΩ급임을 보이는 축.\n보조 솔브 (wetted · bare) 가 둘 다 수렴해야 게시 — 미수렴 · 축퇴면 — (collector_geom 상태 unconverged · failed · RGL-01).'],
    ['porosity (%)', mmA.porosity_mpm_pct != null ? mmA.porosity_mpm_pct : mmA.porosity_settled_pct,
                     mmB.porosity_mpm_pct != null ? mmB.porosity_mpm_pct : mmB.porosity_settled_pct,
     'MPM 압밀 침대의 settled porosity (wallP 판독, 300 MPa hold).\nSBE 7.87 / DBE 7.39 = 레시피 효과(−0.5%p, PTFE 반감+SDCP 치밀화).\n⚠ 옛 "+52%를 설명하기엔…" 논증은 그 헤드라인이 **철회**돼 함께 내려간다 (CL-24) — porosity 로 σ_e 이득을 설명 못 한다는 **방향**만 유지.'],
    ['thickness (µm)', mmA.thickness_um != null ? mmA.thickness_um : mmA.thickness_mpm_um,
                       mmB.thickness_um != null ? mmB.thickness_um : mmB.thickness_mpm_um,
     '침대 두께 — VGCF prop-open(dilate-z 1.0711)이 고정 → 두 전극 동일(72.48µm).\n비교 규약의 held-fixed 축: 두께가 같아야 σ·⟨J⟩·R 비교가 순수 미세구조 효과가 됨.'],
    ['econn 연결률 (%)', ecA.connected_pct, ecB.connected_pct,
     '집전체까지 전자 경로가 이어진 AM 비율 (percolation 판정).\n100% = 고립 AM 없음 — dead-AM 반론 차단 축 (두 전극 모두 완전 연결이라 이득이 "연결 회복"이 아님을 증명).'],
    ['carbon clusters', ecA.n_carbon_clusters, ecB.n_carbon_clusters,
     '전도상(carbon+SDCP) 연결 성분 수.\n×2.7 (3,175→8,643) = 랜덤 분산 SDCP가 만든 새 브리지 단위들 — §3-② 기하 증거.\n논문: "the number of conductive clusters increases 2.7-fold".'],
    ['⚠ AM 근접 점유량 (접점 아님)', wireA.median, wireB.median,
     '⛔⛔ **이것은 접점 수가 아니다.**  2026-08-30 (Codex R15 A) 로 그 해석이 철회됐다.\n'
     + '실제로 세는 것: AM 중심에서 `d ≤ r+0.3µm` 안의 **가중 물질점 점유량** '
     + '(weighted near-AM material-point occupancy).\n'
     + '왜 접점이 아닌가 — ① `d ≥ r` **하한이 없어** AM 구 **안쪽 점까지 센다** '
     + '② **개체가 아니라 점**을 센다 (굵은 섬유 하나가 점 여럿 = 여럿으로 셈) '
     + '③ payload 는 상별 무작위 **120,000 점(약 6.3 %)** 만 담고 `total/shown` 으로 부풀린다 — '
     + '중앙값은 비선형이라 그 가중에 불편성이 없다.\n'
     + '★ 결정적 반례: 점 목록을 **좌표 그대로 2배 복제**하면 물리 접촉망은 그대로인데 '
     + '값이 정확히 2배가 된다 (876.650 → 1043.926).  접점 수라면 불변이어야 한다.\n'
     + '⛔ 이 값을 `contact` · `coordination number` 로 읽지 말 것.  원고 인용 금지.\n'
     + '✅ 원고용 접점 값은 **전수 침대**를 읽는 `scripts/cbd_contacts_per_am.py` 가 낸다 '
     + '(개체 단위 · AM 표면 **바깥** 껍질만): band 0.15 µm 에서 **74 → 86 (+16.2 %)**, '
     + 'band 0.30 µm 에서 89 → 112 (+25.8 %).  원장 table_s3_data §18.'],
    ['pore-τ (구조·확산)', (sA.pore || {}).tau, (sB.pore || {}).tau,
     '공극상 유효확산 tortuosity (TauFactor 규약: void σ=1 Laplace → D_eff/D0, τ=ε/D_rel).\n치밀 전극(ε~7%)은 공극이 비관통이라 τ 정의 불가(—)가 정상 — 액체전해질 침투 불가 = 전고체 서사 강화 축.\n⚠ ASSB Li⁺ 수송은 SE 접촉망(σ_ion)이 담당 — 이 τ를 수송식에 대입 금지.'],
    ['첨가제→SE nn_med (µm)', ((mmA.additive_dispersion || {}).conductive_all || {}).nn_med_um,
                              ((mmB.additive_dispersion || {}).conductive_all || {}).nn_med_um,
     '전도성 첨가제 점→최근접 SE 거리의 중앙값 (분산 통계).\n분산지수 D≈1(포아송)과 함께 "개별 랜덤 분산" 증빙 — 랜덤 배치가 틈 점유 확률을 최대화한다는 §3-② 기전의 정량 근거.'],
    ['반응 계면 BV faces', (sA.rxn || {}).n_bv_faces, (sB.rxn || {}).n_bv_faces,
     'AM|SE·AM|SDCP 반응 계면 수 (Butler–Volmer, STEP4).\n+18% = SDCP가 이온-소외됐던 AM 표면을 반응 가능하게 만든 것(절연 PTFE면 안 생김) — §3-② 반응면 이득의 원자료.  active% = 반응 참여 입자 비율.'],
    ['면적용량 (mAh/cm²)', (sA.field_scale_e || {}).areal_capacity_mAh_cm2, (sB.field_scale_e || {}).areal_capacity_mAh_cm2,
     'F·c_max·|x100−x0|·V_AM/면적 (Chen2020 창, 자동산출) — 1C 전류밀도 = 면적용량/1h.\n두 전극 미세차(3.107 vs 3.066)는 SDCP가 AM 경계 복셀 일부 덮은 래스터화 효과 — C-rate 정규화 시 참고.'],
    ['SE/solid (%)', mmA.SE_of_solid_pct, mmB.SE_of_solid_pct,
     'SE 부피 / 전 고체상 비율 — 이온망 재료 총량.\n두 전극 동일(46.7%)해야 정상(레시피는 carbon/binder만 다름) = 비교 규약의 held-fixed 축.'],
    ['SE덮임 AM_P Hertz (%)', mmA.coverage_AM_P_hertz_pct, mmB.coverage_AM_P_hertz_pct,
     'AM_P(대형 1차입자) 표면 중 SE와 Hertz-접촉(≤0.13µm, 꽉 눌린 tight 접촉)한 비율 = Li⁺가 실제 건너는 유효 이온 접촉면 (σ_ionic 폼이 쓰는 것).\n⚠ 이 A/B는 같은 MPM-압밀 SE-AM bed를 공유(coverage=SE-only) → Δ≈0이 정상이며 이는 물리 발견이 아니라 bed를 고정한 설정 산물.\n모델에선 PTFE가 AM에 draping(phase4)→SE와 표면 경쟁하므로, PTFE 실제 효과(0.99 vs 0.495)를 보려면 각각 MPM 재압밀 후 비교해야 함.'],
    ['SE덮임 AM_S Hertz (%)', mmA.coverage_AM_S_hertz_pct, mmB.coverage_AM_S_hertz_pct,
     'AM_S(소형 2차입자) 표면의 SE Hertz-접촉 비율.\n작은 입자는 표면적/부피비↑ → coverage가 이온망 접근성에 더 민감.'],
    ['SE덮임 AM_P Tabor (%)', mmA.coverage_AM_P_tabor_pct, mmB.coverage_AM_P_tabor_pct,
     'AM_P 표면의 SE Tabor-접촉(≤0.26µm, 소성으로 눌려 퍼진 넓은 자국) 비율 = 기계적 접촉면(전극 결합).\nHertz보다 넓지만 vdW 틈이라 이온 전도는 덜 됨.  Tabor−Hertz = MPM 소성 conforming 몫.'],
    ['SE덮임 AM_S Tabor (%)', mmA.coverage_AM_S_tabor_pct, mmB.coverage_AM_S_tabor_pct,
     'AM_S 표면의 SE Tabor-접촉(기계 접촉면) 비율.'],
    ['도전재덮임 AM_P (%)', mmA.coverage_AM_P_add_mpm_pct, mmB.coverage_AM_P_add_mpm_pct,
     'AM_P 표면 중 도전재(carbon/SDCP/PTFE)가 덮은 비율 — SE와 별개인 **전자-접촉 축**.\n★ PTFE→SDCP 교체가 드러나는 곳: SE coverage(이온 골격)는 불변이지만, 도전재 덮임은 여기서 갈림.\n(carbon-free 런은 —).'],
    ['도전재덮임 AM_S (%)', mmA.coverage_AM_S_add_mpm_pct, mmB.coverage_AM_S_add_mpm_pct,
     'AM_S 표면의 도전재 덮임 비율 (전자-접촉).'],
  ];
  // 없는 AM 상 (그 침대에 그 상 입자 0 개) — 두 침대 모두 없으면 행 생략 · 한쪽만 없으면 그 칸 '—' · 표 밖 알림
  //   (07-18 의 "mono-AM 침대 AM_S 행 숨김 · 0.0000 혼란 방지" 를 AM_P 와 한쪽 경우로 넓힘 — labCmpAbsentPhase)
  const _absent = labCmpAbsentPhase(rowsQ, A, B);
  const rowsQ2 = _absent.rows;
  const fmtQ = (v) => (v == null || !isFinite(+v)) ? '—'
    : (Math.abs(+v) >= 1e4 || (Math.abs(+v) < 1e-2 && v != 0)) ? (+v).toExponential(2)
    : (+v).toFixed(Math.abs(+v) >= 100 ? 0 : Math.abs(+v) >= 1 ? 2 : 4);
  // 세로로 길어 2열로 분할 (반씩) — 각 열이 독립 테이블, 가로 배치
  const oneTable = (rows) => '<table style="border-collapse:collapse;white-space:nowrap;flex:1;min-width:0">'
    + '<tr style="color:#9ca3af">' + ['축', 'A', 'B', 'Δ (B−A)/A'].map((h, i) =>
        `<th style="text-align:${i ? 'right' : 'left'};padding:2px 10px 2px 0;border-bottom:1px solid #2a2d3e">${h}</th>`).join('') + '</tr>'
    + rows.map(([lab, a, b, tip]) => {
        const d = (a != null && b != null && isFinite(+a) && isFinite(+b) && +a !== 0) ? (100 * (b - a) / Math.abs(+a)) : null;
        const dTxt = d == null ? '—' : (d >= 0 ? '+' : '') + d.toFixed(1) + '%';
        const dCol = d == null ? '#6b7280' : d > 0.5 ? '#34d399' : d < -0.5 ? '#f87171' : '#9ca3af';
        const tipAttr = tip ? ` data-tip="${tip.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/\n/g, '&#10;')}"` : '';
        return `<tr><td style="padding:2px 10px 2px 0;color:#cbd5e1${tip ? ';cursor:help;text-decoration:underline dotted #4b5563;text-underline-offset:3px' : ''}"${tipAttr}>${lab}</td>`
          + `<td style="text-align:right;padding:2px 10px 2px 0;color:#7dd3fc">${fmtQ(a)}</td>`
          + `<td style="text-align:right;padding:2px 10px 2px 0;color:#fbbf24">${fmtQ(b)}</td>`
          + `<td style="text-align:right;padding:2px 0;color:${dCol}">${dTxt}</td></tr>`;
      }).join('') + '</table>';
  const half = Math.ceil(rowsQ2.length / 2);
  $('cmp-table').innerHTML = '<div style="display:flex;gap:26px;align-items:flex-start">'
    + oneTable(rowsQ2.slice(0, half)) + oneTable(rowsQ2.slice(half)) + '</div>'
    + (_absent.notes.length
      ? '<div style="color:#9ca3af;font-size:11px;margin-top:3px">' + _absent.notes.join('<br>') + '</div>' : '');
  // ── 축 설명 카드: 커스텀 hover (native title은 ~1s 지연 + 스타일 없음 → 즉시 뜨는 카드) ──
  let tipCard = document.getElementById('cmp-tipcard');
  if (!tipCard) {
    tipCard = document.createElement('div');
    tipCard.id = 'cmp-tipcard';
    tipCard.style.cssText = 'position:fixed;z-index:3000;width:max-content;max-width:min(580px,64vw);'
      + 'background:#111827;border:1px solid #3b4252;border-radius:8px;padding:10px 13px;font-size:12.5px;'
      + 'line-height:1.6;color:#d1d5db;white-space:pre-line;word-break:keep-all;overflow-wrap:anywhere;'
      + 'box-shadow:0 8px 24px rgba(0,0,0,.55);pointer-events:none;display:none';
    document.body.appendChild(tipCard);
    document.addEventListener('click', () => { tipCard.style.display = 'none'; }, true);  // 모달 닫힘 잔존 방지
  }
  $('cmp-table').querySelectorAll('td[data-tip]').forEach(td => {
    td.onmouseenter = () => { tipCard.textContent = td.getAttribute('data-tip'); tipCard.style.display = 'block'; };
    td.onmousemove = e => {
      const w = tipCard.offsetWidth, h = tipCard.offsetHeight;
      let x = e.clientX + 14, y = e.clientY + 12;
      if (x + w > innerWidth - 8) x = Math.max(8, e.clientX - w - 14);
      if (y + h > innerHeight - 8) y = Math.max(8, e.clientY - h - 12);
      tipCard.style.left = x + 'px'; tipCard.style.top = y + 'px';
    };
    td.onmouseleave = () => { tipCard.style.display = 'none'; };
  });

  // ── 3D 두 쪽 ──
  const mkSide = (viewId, payload) => {
    const el = $(viewId);
    const W = el.clientWidth || 600, H = el.clientHeight || 480;
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(W, H);
    renderer.setClearColor(0xffffff, 1);                     // 논문 질감: 순백 배경 (ARTISTIC Fig-5B 문법)
    renderer.localClippingEnabled = true;                    // 단면 슬라이스 지원
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    // 스튜디오 조명 리그 — 밝은 무광 세라믹 구가 나오는 모델링-논문 렌더 문법
    scene.add(new THREE.AmbientLight(0xffffff, 0.35));
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8e97a3, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 0.85); key.position.set(1.6, 2.4, 1.2); scene.add(key);
    const fill = new THREE.DirectionalLight(0xffffff, 0.30); fill.position.set(-1.4, 0.8, -1.6); scene.add(fill);
    const box = payload.box || {};
    {                                                        // 얇은 박스 와이어프레임 (논문 figure 필수 요소)
      const bw = box.x_max || 50, bd = box.y_max || 50, bh = box.z_max || 50;
      const eg = new THREE.EdgesGeometry(new THREE.BoxGeometry(bw, bh, bd));
      const ln = new THREE.LineSegments(eg, new THREE.LineBasicMaterial({
        color: 0x2b3138, transparent: true, opacity: 0.55 }));
      ln.position.set(bw / 2, bh / 2, bd / 2);
      scene.add(ln);
    }
    const cx = (box.x_max || 50) / 2, cy = (box.y_max || 50) / 2, cz = (box.z_max || 50) / 2;
    const cam = new THREE.PerspectiveCamera(45, W / H, 0.1, 3000);
    const diag = Math.max(box.x_max || 50, box.z_max || 50);
    cam.position.set(cx + diag * 1.5, cz + diag * 1.1, cy + diag * 1.5);
    const ctrl = new OrbitControls(cam, renderer.domElement);
    ctrl.target.set(cx, cz * 0.9, cy); ctrl.update();
    const S = { renderer, scene, cam, ctrl, grp: null };
    sides.push(S);
    return S;
  };
  const SA = mkSide('cmp-view-a', A), SB = mkSide('cmp-view-b', B);
  let syncing = false;
  const link = (src, dst) => () => {
    if (syncing) return; syncing = true;
    dst.cam.position.copy(src.cam.position);
    dst.ctrl.target.copy(src.ctrl.target);
    dst.ctrl.update();
    syncing = false;
  };
  SA.ctrl.addEventListener('change', link(SA, SB));
  SB.ctrl.addEventListener('change', link(SB, SA));
  // ± 줌 게이지 (양쪽 동기 — 메인 뷰어와 같은 dist=380−v 모델)
  const setCmpZoom = (v) => {
    v = Math.max(30, Math.min(350, v));
    [SA, SB].forEach(S => {
      const dir = S.cam.position.clone().sub(S.ctrl.target).normalize();
      S.cam.position.copy(S.ctrl.target).addScaledVector(dir, 380 - v);
      S.ctrl.update();
    });
    if ($('cmp-zoom')) $('cmp-zoom').value = v;
  };
  {
    const d0 = SA.cam.position.distanceTo(SA.ctrl.target);
    if ($('cmp-zoom')) $('cmp-zoom').value = Math.max(30, Math.min(350, Math.round(380 - d0)));
  }
  if ($('cmp-zoom')) $('cmp-zoom').oninput = () => setCmpZoom(+$('cmp-zoom').value);
  if ($('cmp-zi')) $('cmp-zi').onclick = () => setCmpZoom(+($('cmp-zoom') || { value: 200 }).value + 20);
  if ($('cmp-zo')) $('cmp-zo').onclick = () => setCmpZoom(+($('cmp-zoom') || { value: 200 }).value - 20);
  SA.ctrl.addEventListener('change', () => {                 // 휠 줌도 게이지에 반영
    if ($('cmp-zoom')) $('cmp-zoom').value = Math.max(30, Math.min(350, Math.round(380 - SA.cam.position.distanceTo(SA.ctrl.target))));
  });
  // ── 패널 위 떠있는 ± 줌 (헤더 슬라이더가 스크롤로 안 보여도 항상 접근 — 양쪽 동기, 휠 줌과 병행) ──
  ['cmp-view-a', 'cmp-view-b'].forEach(id => {
    const cont = $(id); if (!cont) return;
    if (!cont.style.position) cont.style.position = 'relative';
    const z = document.createElement('div');
    z.style.cssText = 'position:absolute;left:8px;bottom:8px;display:flex;gap:4px;z-index:5';
    const mk = (t, d) => { const b = document.createElement('button'); b.textContent = t;
      b.title = '줌 (양쪽 동기 · 휠 줌도 가능)';
      b.style.cssText = 'background:rgba(31,41,55,.85);color:#e5e7eb;border:1px solid #374151;border-radius:5px;width:26px;height:26px;cursor:pointer;font-size:15px;line-height:1';
      b.onclick = () => setCmpZoom(+(($('cmp-zoom') || { value: 200 }).value) + d); return b; };
    z.appendChild(mk('−', -25)); z.appendChild(mk('+', 25));
    cont.appendChild(z);
  });

  const clearSide = (S) => {
    if (!S.grp) return;
    S.scene.remove(S.grp);
    S.grp.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material && o.material.dispose) o.material.dispose(); });
    S.grp = null;
  };
  const jstops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + jetColor(v).toString(16).padStart(6, '0'));
  const barHtml = (lab) => `<div style="margin:2px 0;height:8px;border-radius:3px;background:linear-gradient(90deg,${jstops.join(',')})"></div>
    <div style="display:flex;justify-content:space-between;font-size:10px"><span>${lab[0]}</span><span>${lab[1]}</span><span>${lab[2]}</span></div>`;
  function buildWiring(S, payload, wire, lo, hi, patchF, glowOn, gamma, cmapName, solidSphere) {
    // 최신 econn 문법: 기본 = AM 본색 + 표면 패치; solidSphere=true 시 불투명 전체 구(opacity 1.0)를 값 색으로 직접 채색 (회색 바탕·캡·glow 끔).
    const parts = payload.particles || [];
    const grp = new THREE.Group();
    const gm = (typeof gamma === 'number' && isFinite(gamma) && gamma > 0) ? gamma : 1.6;
    const colorFn = (cmapName === 'rdbu_r') ? rdbuRColor : jetColor;
    const segs = solidSphere ? 28 : 16;
    const mesh = createInstancedSpheres(parts, segs, 0xffffff, 1.0, false);
    if (mesh) {
      // 논문 질감: 동일 스튜디오 조명 + shininess 8 · specular 0x161616
      mesh.material.shininess = 8;
      if (mesh.material.specular) mesh.material.specular.setHex(0x161616);
      const c = new THREE.Color();
      if (solidSphere) {
        parts.forEach((p, i) => {
          const t = Math.max(0, Math.min(1, (wire.counts[i] - lo) / Math.max(hi - lo, 1e-9)));
          mesh.setColorAt(i, c.setHex(colorFn(Math.pow(t, gm))));
        });
      } else {
        const PAPER_AM = { AM_P: 0xaeb4bc, AM_S: 0xc7ccd2 };
        parts.forEach((p, i) => mesh.setColorAt(i, c.setHex(PAPER_AM[p.type] || 0xb4bac1)));
      }
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      grp.add(mesh);
    }
    if (solidSphere) {
      S.grp = grp; S.scene.add(grp);
      return;
    }
    // ── 접촉 DOMAIN 렌더 (점 뿌리기 → 융합 캡, user: "근접한 것들은 하나의 도메인으로") ──
    // 입자별 접점 방향들을 각도 클러스터링(임계 28°)해 클러스터당 구면 캡 하나를 만든다.
    // 캡 = 코팅 패치처럼 읽히는 매끈한 디스크 (Lambert 음영, 논문 질감).  캡 색 = 입자 배선
    // 등급(감마 jet/RdBu_r, 공동 스케일).  patchF 슬라이더 = 캡 각반경 배율.
    const f = (typeof patchF === 'number' ? patchF : 1.5);
    const SEG = 20, MERGE = Math.cos(28 * Math.PI / 180);
    const PADR = (3 + 3 * f) * Math.PI / 180, MINR = (5 + 3 * f) * Math.PI / 180, MAXR = 0.95;
    const capList = [];
    const c2 = new THREE.Color();
    parts.forEach((p, i) => {
      const hh = wire.hits && wire.hits[i]; if (!hh) return;
      const t = Math.max(0, Math.min(1, (wire.counts[i] - lo) / Math.max(hi - lo, 1e-9)));
      c2.setHex(colorFn(Math.pow(t, gm)));
      // 1) 단위 방향 클러스터링 (greedy, 평균 방향과 28° 이내면 병합)
      const cls = [];
      for (const q of hh) {
        let dx = q[0] - p.x, dy = q[1] - p.y, dz = q[2] - p.z;
        const L = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
        dx /= L; dy /= L; dz /= L;
        let best = null, bestDot = MERGE;
        for (const cl of cls) {
          const nl = Math.sqrt(cl.sx * cl.sx + cl.sy * cl.sy + cl.sz * cl.sz) || 1;
          const d = (dx * cl.sx + dy * cl.sy + dz * cl.sz) / nl;
          if (d > bestDot) { bestDot = d; best = cl; }
        }
        if (best) { best.sx += dx; best.sy += dy; best.sz += dz; best.m.push([dx, dy, dz]); }
        else cls.push({ sx: dx, sy: dy, sz: dz, m: [[dx, dy, dz]] });
      }
      // 2) 클러스터 파라미터 수집 (본체/glow 2-pass가 같은 캡을 공유)
      for (const cl of cls) {
        const nl = Math.sqrt(cl.sx * cl.sx + cl.sy * cl.sy + cl.sz * cl.sz) || 1;
        const nx = cl.sx / nl, ny = cl.sy / nl, nz = cl.sz / nl;
        let thMax = 0;
        for (const v of cl.m) thMax = Math.max(thMax, Math.acos(Math.max(-1, Math.min(1, v[0] * nx + v[1] * ny + v[2] * nz))));
        const th = Math.min(MAXR, Math.max(MINR, thMax + PADR));
        const ax = Math.abs(ny) < 0.9 ? [0, 1, 0] : [1, 0, 0];
        let t1x = ny * ax[2] - nz * ax[1], t1y = nz * ax[0] - nx * ax[2], t1z = nx * ax[1] - ny * ax[0];
        const t1l = Math.sqrt(t1x * t1x + t1y * t1y + t1z * t1z) || 1;
        t1x /= t1l; t1y /= t1l; t1z /= t1l;
        capList.push({ px: p.x, py: p.y, pz: p.z, r: p.r, nx, ny, nz, t1x, t1y, t1z,
                       t2x: ny * t1z - nz * t1y, t2y: nz * t1x - nx * t1z, t2z: nx * t1y - ny * t1x,
                       th, cr: c2.r, cg: c2.g, cb: c2.b });
      }
    });
    // 곡면 캡 emit — 정점을 구 반경 r+lift 위 각도 링(0 / 0.55θ / θ)에 놓아 표면을 감싼다.
    // winding: scene swap (x,z,y)=반사(det −1)라 역순으로 감아 바깥면이 front (컬링 버그 방지).
    const emitCaps = (lift, padE) => {
      const vtx = [], vcol = [], idx = [];
      for (const cp of capList) {
        const th = Math.min(MAXR, cp.th + padE), Rp = cp.r + lift;
        const base = vtx.length / 3;
        const pushV = (thk, ph) => {
          const rs = Rp * Math.sin(thk), hc = Rp * Math.cos(thk);
          const cph = Math.cos(ph), sph = Math.sin(ph);
          vtx.push(cp.px + cp.nx * hc + (cp.t1x * cph + cp.t2x * sph) * rs,
                   cp.pz + cp.nz * hc + (cp.t1z * cph + cp.t2z * sph) * rs,
                   cp.py + cp.ny * hc + (cp.t1y * cph + cp.t2y * sph) * rs);   // scene swap (x,z,y)
          vcol.push(cp.cr, cp.cg, cp.cb);
        };
        pushV(0, 0);
        for (let s = 0; s < SEG; s++) pushV(0.55 * th, 2 * Math.PI * s / SEG);
        for (let s = 0; s < SEG; s++) pushV(th, 2 * Math.PI * s / SEG);
        const r1 = base + 1, r2 = base + 1 + SEG;
        for (let s = 0; s < SEG; s++) {
          const sn = (s + 1) % SEG;
          idx.push(base, r1 + sn, r1 + s);
          idx.push(r1 + s, r2 + sn, r2 + s);
          idx.push(r1 + s, r1 + sn, r2 + sn);
        }
      }
      if (!vtx.length) return null;
      const g2 = new THREE.BufferGeometry();
      g2.setAttribute('position', new THREE.Float32BufferAttribute(vtx, 3));
      g2.setAttribute('color', new THREE.Float32BufferAttribute(vcol, 3));
      g2.setIndex(idx);
      g2.computeVertexNormals();
      return g2;
    };
    const gMain = emitCaps(0.06, 0);
    if (gMain) {
      const dom = new THREE.Mesh(gMain, new THREE.MeshLambertMaterial({
        vertexColors: true, side: THREE.DoubleSide }));
      dom.userData.keepDouble = true;                        // applyCmpClip의 FrontSide 강제에서 제외
      dom.renderOrder = 20; grp.add(dom);
    }
    if (gMain && glowOn !== false) {
      // ✨ glow = 깊이-누적 x-ray halo.  예전 점 버전에서 차이가 보였던 이유가 바로 이 누적
      // (따뜻한 도메인이 많은 쪽이 깊이 방향으로 겹치며 워시로 증폭) — 그 물리를 캡 기하로 재현:
      // depthTest OFF + 저불투명 → 겹칠수록 색이 짙어져 케이스 간 밀도 차이가 한눈에.
      const gGlow = emitCaps(0.20, 3 * Math.PI / 180);
      if (gGlow) {
        const gm = new THREE.Mesh(gGlow, new THREE.MeshBasicMaterial({
          vertexColors: true, transparent: true, opacity: 0.10,
          depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
        gm.userData.keepDouble = true;
        gm.renderOrder = 40; grp.add(gm);
      }
    }
    S.scene.add(grp); S.grp = grp;
  }
  function buildPore(S, payload) {
    const vp = payload.void_points || [];
    const grp = new THREE.Group();
    if (vp.length) {
      const pos = new Float32Array(vp.length * 3);
      for (let i = 0; i < vp.length; i++) {
        const p = vp[i];
        pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];
      }
      const gg = new THREE.BufferGeometry();
      gg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      grp.add(new THREE.Points(gg, new THREE.PointsMaterial({
        color: 0x38bdf8, size: 0.32, sizeAttenuation: true, transparent: true, opacity: 0.9 })));
    }
    S.scene.add(grp); S.grp = grp;
    return vp.length;
  }
  function buildField(S, payload, ionic, bbOn, bbPct, glowOn, scaleK, cubeOn, ghostOn) {
    // scaleK: σ-공동스케일 배율 (자기-p99.8 정규화 위에 σ_eff 비율을 곱해 절대 세기 차이를 색으로 —
    //         근사: 상위꼬리 모양 유사 가정, legend에 명시).  cubeOn: 백본을 점 대신 복셀 큐브로
    //         (인접 복셀이 면을 공유해 연속 통로로 읽힘 — user "점말고 이어지게").
    const kS = (typeof scaleK === 'number' && isFinite(scaleK) && scaleK > 0) ? scaleK : 1;
    const grp = new THREE.Group();
    const parts = payload.particles || [];
    if (ghostOn !== false) {                                 // AM 고스트 — glow와 독립 (user: "AM은 있되 칙칙하지 않게")
      const ghost = createInstancedSpheres(parts, 10, 0xffffff, 0.14, true);
      if (ghost) {
        const dk = new THREE.Color(0xd2d7dd);                // 어두운 베일 대신 밝은 종이-회색 → 캔버스가 안 칙칙해짐
        parts.forEach((_, i) => ghost.setColorAt(i, dk));
        if (ghost.instanceColor) ghost.instanceColor.needsUpdate = true;
        grp.add(ghost);
      }
    }
    const fldp = payload[ionic ? 'ionic_field' : 'electronic_field'] || [];
    let bbTxt = '';
    if (fldp.length) {
      const jv2 = fldp.map(p => p[3]);
      //  ★ 2026-11-30 (`SELF-206` · 1저자 Q5 (가)) — 이미 장 전수 p99.8 로 나뉜 값을 점군 p99.8 로 다시 나누지 않는다
      //    (옛 = 실측 2.3–3.3 배 → 원고 S14 · S15 의 색 ≠ 눈금).  basis = 그 채널 field_scale.
      const _s3f = ((payload.mpm_metrics || {}).step3) || payload.step3 || {};
      const _fsf = _s3f[ionic ? 'field_scale_ion' : 'field_scale_e'] || {};
      const hi2 = _fieldColorDenom(jv2, _fsf.percentile_basis);
      const gam2 = (t) => Math.pow(Math.max(0, Math.min(1, t / hi2)), 1.6);
      const pos = new Float32Array(fldp.length * 3), colr = new Float32Array(fldp.length * 3);
      const c = new THREE.Color();
      for (let i = 0; i < fldp.length; i++) {
        const p = fldp[i];
        pos[3 * i] = p[0]; pos[3 * i + 1] = p[2]; pos[3 * i + 2] = p[1];
        c.setHex(jetColor(gam2(p[3] * kS)));
        colr[3 * i] = c.r; colr[3 * i + 1] = c.g; colr[3 * i + 2] = c.b;
      }
      const gg = new THREE.BufferGeometry();
      gg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      gg.setAttribute('color', new THREE.BufferAttribute(colr, 3));
      for (const [sz, op] of [[0.9, 0.10], [0.45, 0.55]]) {   // 배경 반투명 (백본이 주인공)
        const pm = new THREE.Points(gg, new THREE.PointsMaterial({
          size: sz, vertexColors: true, sizeAttenuation: true, map: roundDotTex(),
          transparent: true, opacity: op, alphaTest: 0.02, depthWrite: false }));
        pm.renderOrder = 900; grp.add(pm);
      }
      if (bbOn) {                                            // 🔥 백본 — 메인 뷰어와 동일 문법
        const vox3 = (((payload.mpm_metrics || {}).step3) || {}).vox_um || 0.4;
        const order = Array.from({ length: fldp.length }, (_, i) => i).sort((a, b) => jv2[b] - jv2[a]);
        const tot = jv2.reduce((a, b) => a + b, 0) || 1;
        let acc = 0, nH = 0;
        while (nH < order.length && nH < 30000 && acc < (bbPct / 100) * tot) { acc += jv2[order[nH]]; nH++; }
        const hIdx = order.slice(0, nH);
        const hPos = new Float32Array(nH * 3), hCol = new Float32Array(nH * 3);
        const hotMap = new Map();
        hIdx.forEach((fi, k) => {
          const p = fldp[fi];
          hPos[3 * k] = p[0]; hPos[3 * k + 1] = p[2]; hPos[3 * k + 2] = p[1];
          c.setHex(jetColor(gam2(p[3] * kS)));
          hCol[3 * k] = c.r; hCol[3 * k + 1] = c.g; hCol[3 * k + 2] = c.b;
          hotMap.set(Math.round(p[0] / vox3 - 0.5) + ',' + Math.round(p[1] / vox3 - 0.5) + ','
                   + Math.round(p[2] / vox3 - 0.5), k);
        });
        if (cubeOn) {
          // 복셀 큐브 렌더 — 인접 백본 복셀이 면을 공유해 "이어진 통로"로 읽힘 (COMSOL 볼륨 문법,
          // 복셀-정직: 큐브 크기 = 실제 vox).  Lambert 음영이라 studio 라이트에서 입체감.
          const cubeGeo = new THREE.BoxGeometry(vox3 * 0.98, vox3 * 0.98, vox3 * 0.98);
          const im = new THREE.InstancedMesh(cubeGeo, new THREE.MeshLambertMaterial({ color: 0xffffff }), nH);
          // glow OFF에서도 칙칙하지 않게: Lambert(입체감) 위에 unlit 보강 패스 — 면 방향과 무관하게
          // 제 색을 유지 (COMSOL 볼륨 톤).  glow와 달리 depthTest 유지 = 기하-정직한 밝기.
          const im2 = new THREE.InstancedMesh(cubeGeo, new THREE.MeshBasicMaterial({
            color: 0xffffff, transparent: true, opacity: 0.40, depthWrite: false }), nH);
          const m4 = new THREE.Matrix4();
          for (let k = 0; k < nH; k++) {
            m4.setPosition(hPos[3 * k], hPos[3 * k + 1], hPos[3 * k + 2]);
            im.setMatrixAt(k, m4); im2.setMatrixAt(k, m4);
            c.setRGB(hCol[3 * k], hCol[3 * k + 1], hCol[3 * k + 2]);
            im.setColorAt(k, c); im2.setColorAt(k, c);
          }
          im.instanceMatrix.needsUpdate = true; im2.instanceMatrix.needsUpdate = true;
          if (im.instanceColor) im.instanceColor.needsUpdate = true;
          if (im2.instanceColor) im2.instanceColor.needsUpdate = true;
          im.renderOrder = 950; grp.add(im);
          im2.renderOrder = 951; grp.add(im2);
        } else {
          const hg = new THREE.BufferGeometry();
          hg.setAttribute('position', new THREE.BufferAttribute(hPos, 3));
          hg.setAttribute('color', new THREE.BufferAttribute(hCol, 3));
          const bbSz = nH <= 12000 ? [[1.7, 0.30], [0.85, 0.95]] : [[1.05, 0.20], [0.55, 0.92]];
          for (const [sz, op] of bbSz) {
            const pm = new THREE.Points(hg, new THREE.PointsMaterial({
              size: sz, vertexColors: true, sizeAttenuation: true, map: roundDotTex(),
              transparent: true, opacity: op, alphaTest: 0.03, depthWrite: false }));
            pm.renderOrder = 950; grp.add(pm);
          }
          const ePos = [], eCol = [];
          hIdx.forEach((fi, k) => {
            const p = fldp[fi];
            const ci = Math.round(p[0] / vox3 - 0.5), cj = Math.round(p[1] / vox3 - 0.5),
                  ck = Math.round(p[2] / vox3 - 0.5);
            for (const [di, dj, dk2] of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) {
              const nb = hotMap.get((ci + di) + ',' + (cj + dj) + ',' + (ck + dk2));
              if (nb === undefined) continue;
              ePos.push(hPos[3 * k], hPos[3 * k + 1], hPos[3 * k + 2], hPos[3 * nb], hPos[3 * nb + 1], hPos[3 * nb + 2]);
              eCol.push(hCol[3 * k], hCol[3 * k + 1], hCol[3 * k + 2], hCol[3 * nb], hCol[3 * nb + 1], hCol[3 * nb + 2]);
            }
          });
          if (ePos.length) {
            const eg = new THREE.BufferGeometry();
            eg.setAttribute('position', new THREE.Float32BufferAttribute(ePos, 3));
            eg.setAttribute('color', new THREE.Float32BufferAttribute(eCol, 3));
            const lm = new THREE.LineSegments(eg, new THREE.LineBasicMaterial({
              vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false }));
            lm.renderOrder = 940; grp.add(lm);
          }
        }
        bbTxt = ` · 🔥백본 ${nH.toLocaleString()}복셀=전류 ${Math.round(100 * acc / tot)}%`
              + (cubeOn ? ' · 복셀큐브' : '');
      }
    }
    S.scene.add(grp); S.grp = grp;
    return { n: fldp.length, bbTxt };
  }
  function matchAdditivePayloads(pA, pB, locked) {
    if (!locked) return [pA, pB];
    const PH = { 2: 'VGCF', 3: 'SuperP', 4: 'PTFE', 5: 'SDCP', 6: 'SWCNT' };
    const acA = (pA && pA.mpm_metrics && pA.mpm_metrics.additive_counts) || {};
    const acB = (pB && pB.mpm_metrics && pB.mpm_metrics.additive_counts) || {};
    const takeUniform = (arr, k) => {
      if (k >= arr.length) return arr;
      if (k <= 0) return [];
      const out = new Array(k);
      for (let i = 0; i < k; i++) out[i] = arr[Math.floor((i + 0.5) * arr.length / k)];
      return out;
    };
    const matchByPhase = (arrA, arrB, phFn) => {
      const gA = new Map(), gB = new Map(), phases = new Set();
      for (const x of (arrA || [])) { const ph = phFn(x); phases.add(ph); if (!gA.has(ph)) gA.set(ph, []); gA.get(ph).push(x); }
      for (const x of (arrB || [])) { const ph = phFn(x); phases.add(ph); if (!gB.has(ph)) gB.set(ph, []); gB.get(ph).push(x); }
      const outA = [], outB = [];
      for (const ph of phases) {
        const lA = gA.get(ph) || [], lB = gB.get(ph) || [];
        const nm = PH[ph];
        const tA = Number(nm ? acA[nm] : 0) || 0, tB = Number(nm ? acB[nm] : 0) || 0;
        if (lA.length > 0 && lB.length > 0 && tA > 0 && tB > 0) {
          const rCommon = Math.min(lA.length / tA, lB.length / tB);
          const kA = Math.max(1, Math.min(lA.length, Math.round(rCommon * tA)));
          const kB = Math.max(1, Math.min(lB.length, Math.round(rCommon * tB)));
          outA.push(...takeUniform(lA, kA));
          outB.push(...takeUniform(lB, kB));
        } else {
          outA.push(...lA);
          outB.push(...lB);
        }
      }
      return [outA, outB];
    };
    const [fibA, fibB] = matchByPhase(pA.additive_fibres, pB.additive_fibres, f => f.phase);
    const [ptsA, ptsB] = matchByPhase(pA.additive_points, pB.additive_points, q => q[3]);
    return [{ ...pA, additive_fibres: fibA, additive_points: ptsA },
            { ...pB, additive_fibres: fibB, additive_points: ptsB }];
  }
  function buildAdditives(S, payload, only) {
    // 개별(메인) 뷰어의 buildCarbonOverlay를 "그대로" 재사용 — fibre 폴리라인, periodic-wrap
    // chord 스킵, 두께→밝기, binder 톤 등 검증된 렌더 전부 (중복 구현 금지, user 지시).
    // shim state({data, scene})로 위임하고, 만들어진 그룹을 컨테이너로 옮겨 clearSide가 정리.
    const cont = new THREE.Group();
    const parts = payload.particles || [];
    const ghost = createInstancedSpheres(parts, 10, 0xffffff, 1.0, false);
    if (ghost) {                                             // SEM-black AM (개별 도전재 모드와 동일)
      const dk = new THREE.Color(0x141414);
      parts.forEach((_, i) => ghost.setColorAt(i, dk));
      if (ghost.instanceColor) ghost.instanceColor.needsUpdate = true;
      cont.add(ghost);
    }
    const shim = { data: payload, scene: S.scene };
    const nSeg = buildCarbonOverlay(shim, only, only ? 1.0 : 0.7, null);
    if (shim.additivePointGroup) {
      S.scene.remove(shim.additivePointGroup);
      cont.add(shim.additivePointGroup);
    }
    S.scene.add(cont); S.grp = cont;
    const nFib = (payload.additive_fibres || []).filter(f => !only || f.phase === only).length;
    return { nPts: nSeg, nFib };
  }
  function buildJe(S, payload, fldKey) {
    const parts = payload.particles || [];
    const grp = new THREE.Group();
    const mesh = createInstancedSpheres(parts, 16, 0xffffff, 1.0, false);
    if (mesh) {
      mesh.material.shininess = 8;
      if (mesh.material.specular) mesh.material.specular.setHex(0x161616);
      const vals = parts.map(p => p[fldKey]).filter(v => isFinite(v)).sort((a, b) => a - b);
      const hi2 = Math.max(vals[Math.floor(0.998 * (vals.length - 1))] || 1e-9, 1e-30);
      const c = new THREE.Color();
      parts.forEach((p, i) => {
        if (!isFinite(p[fldKey])) { mesh.setColorAt(i, c.setHex(0x333333)); return; }
        mesh.setColorAt(i, c.setHex(jetColor(Math.pow(Math.max(0, Math.min(1, p[fldKey] / hi2)), 1.6))));
      });
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      grp.add(mesh);
    }
    S.scene.add(grp); S.grp = grp;
  }
  function buildDelta(S, payload) {
    const parts = payload.particles || [];
    const grp = new THREE.Group();
    const mesh = createInstancedSpheres(parts, 16, 0xffffff, 1.0, false);
    if (mesh) {
      mesh.material.shininess = 8;
      if (mesh.material.specular) mesh.material.specular.setHex(0x161616);
      const je = parts.map(p => p.je).filter(v => isFinite(v)).sort((a, b) => a - b);
      const eps = Math.max(1e-30, (je[Math.floor(je.length / 2)] || 1e-6) * 1e-3);
      const dts = parts.map(p => (isFinite(p.je) && isFinite(p.jb)) ? Math.log2((p.jb + eps) / (p.je + eps)) : NaN);
      const absR = dts.filter(isFinite).map(Math.abs).sort((a, b) => a - b);
      const R = Math.min(3, Math.max(0.5, absR[Math.floor(0.99 * (absR.length - 1))] || 1));
      const c = new THREE.Color();
      parts.forEach((_, i) => {
        const d = dts[i];
        mesh.setColorAt(i, c.setHex(isFinite(d)
          ? coolwarmColor(0.5 + 0.5 * Math.max(-1, Math.min(1, d / R))) : 0x333333));
      });
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      grp.add(mesh);
    }
    S.scene.add(grp); S.grp = grp;
  }
  function buildWiringDelta(S, payload, d, R, thr) {
    // 입자별 Δ(A−B 탄소 점밀도, ⚠접점 아님) coolwarm 맵 — thr>0이면 |Δ|<thr 입자는 고스트.
    const parts = payload.particles || [];
    const grp = new THREE.Group();
    const mesh = createInstancedSpheres(parts, 16, 0xffffff, 1.0, false);
    if (mesh) {
      mesh.material.shininess = 8;
      if (mesh.material.specular) mesh.material.specular.setHex(0x161616);
      const c = new THREE.Color(), ghost = new THREE.Color(0xdcdfe4);
      parts.forEach((_, i2) => {
        const dv = d[i2];
        if (!isFinite(dv) || (thr > 0 && Math.abs(dv) < thr)) { mesh.setColorAt(i2, ghost); return; }
        mesh.setColorAt(i2, c.setHex(coolwarmColor(0.5 + 0.5 * Math.max(-1, Math.min(1, dv / R)))));
      });
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      grp.add(mesh);
    }
    S.scene.add(grp); S.grp = grp;
  }
  // 단면 슬라이스 (양쪽 동기, 각자 자기 박스 기준 분율)
  const clipSt = { on: false, frac: 0.5 };
  function applyCmpClip() {
    [[SA, A], [SB, B]].forEach(([S, P]) => {
      const box = P.box || {};
      const y0 = box.y_min || 0, y1 = box.y_max || 50;
      const planes = clipSt.on ? [new THREE.Plane(new THREE.Vector3(0, 0, -1), y0 + (y1 - y0) * clipSt.frac)] : null;
      if (S.grp) S.grp.traverse(o => {
        if (o.material) {
          o.material.clippingPlanes = planes;
          if (o.isMesh) o.material.side = (planes || (o.userData && o.userData.keepDouble))
            ? THREE.DoubleSide : THREE.FrontSide;            // 도메인 캡은 항상 DoubleSide
          o.material.needsUpdate = true;
        }
      });
    });
  }
  function rebuild() {
    const mode = $('cmp-mode').value;
    const bbWrap = $('cmp-bb-wrap');
    if (bbWrap) bbWrap.style.display = (mode === 'je_field' || mode === 'ji_field') ? 'inline-flex' : 'none';
    const pWrap = $('cmp-patch-wrap');
    if (pWrap) pWrap.style.display = (mode === 'wiring') ? 'flex' : 'none';
    const gWrap = $('cmp-glow-wrap');
    if (gWrap) gWrap.style.display = (mode === 'wiring') ? 'flex' : 'none';   // 필드에선 AM 체크가 대체
    const wWrap = $('cmp-wscale-wrap');
    if (wWrap) wWrap.style.display = (mode === 'wiring') ? 'inline-flex' : 'none';
    const addWrap = $('cmp-add-wrap');
    const isAddMode = (mode === 'additives' || mode.startsWith('add_'));
    if (addWrap) addWrap.style.display = isAddMode ? 'inline-flex' : 'none';
    const fWrap = $('cmp-fldops-wrap');
    if (fWrap) fWrap.style.display = (mode === 'je_field' || mode === 'ji_field') ? 'inline-flex' : 'none';
    const bbOn = $('cmp-bb-on') ? $('cmp-bb-on').checked : true;
    const bbPct = $('cmp-bb-pct') ? +$('cmp-bb-pct').value : 80;
    const patchF = $('cmp-patch') ? +$('cmp-patch').value : 1.5;
    const glowOn = $('cmp-glow') ? $('cmp-glow').checked : true;
    clearSide(SA); clearSide(SB);
    const st4Wrap = $('cmp-st4-wrap');
    if (st4Wrap) st4Wrap.style.display = (mode === 'st4_v2') ? 'block' : 'none';
    if (overlay._cmpSt4Timer) { clearInterval(overlay._cmpSt4Timer); overlay._cmpSt4Timer = null; }
    if (mode === 'st4_v2') { buildSt4Compare(overlay, $, SA, SB, A, B, pidA, pidB, nameA, nameB); return; }   // 3D 애니메이션 유지
    if (mode === 'wiring') {
      const _mA = (wireA && wireA.median > 0) ? wireA.median : 0;
      const _mB = (wireB && wireB.median > 0) ? wireB.median : 0;
      const _refIsA = !(_mB > 0 && _mA > 0 && _mB < _mA);
      const _ref = (_refIsA ? _mA : _mB) || 1;
      const _otherMed = (_refIsA ? _mB : _mA) || _ref;
      const _refNm = String((_refIsA ? nameA : nameB) || (_refIsA ? 'A' : 'B'))
                       .replace(/\s*arm\s*\d+\s*$/i, '').trim() || (_refIsA ? 'A' : 'B');
      const _othNm = String((_refIsA ? nameB : nameA) || (_refIsA ? 'B' : 'A'))
                       .replace(/\s*arm\s*\d+\s*$/i, '').trim() || (_refIsA ? 'B' : 'A');

      const wMode = $('cmp-wscale-mode') ? $('cmp-wscale-mode').value : 'default';
      const useNormFixed = (wMode.startsWith('fig5a_') || wMode === 'norm_custom');
      if ($('cmp-wpct-wrap')) $('cmp-wpct-wrap').style.display = useNormFixed ? 'none' : 'inline-flex';
      if ($('cmp-wnorm-wrap')) $('cmp-wnorm-wrap').style.display = 'inline-flex';
      const wGam = ($('cmp-wgam') && +$('cmp-wgam').value > 0) ? +$('cmp-wgam').value : 1.6;
      const wCmap = $('cmp-wcmap') ? $('cmp-wcmap').value : 'jet';
      const wSolid = !!($('cmp-wsolid') && $('cmp-wsolid').checked);
      if (pWrap) pWrap.style.display = wSolid ? 'none' : 'flex';
      if (gWrap) gWrap.style.display = wSolid ? 'none' : 'flex';

      let lo, hi, scaleDesc;
      if (useNormFixed) {
        const nLo = Math.max(0.01, $('cmp-wnlo') ? (+$('cmp-wnlo').value || 0.85) : 0.85);
        const nHi = Math.max(nLo + 0.02, $('cmp-wnhi') ? (+$('cmp-wnhi').value || 1.25) : 1.25);
        lo = nLo * _ref;
        hi = nHi * _ref;
        scaleDesc = `고정 정규화 ${nLo.toFixed(2)}–${nHi.toFixed(2)} (${wCmap === 'rdbu_r' ? 'RdBu_r' : 'jet'}, γ=${wGam}${wSolid ? ', 불투명 전체구' : ''})`;
      } else {
        const wLoPct = Math.max(0, Math.min(49, $('cmp-wlo') ? (+$('cmp-wlo').value || 0) : 5));
        const wHiPct = Math.max(wLoPct + 1, Math.min(100, $('cmp-whi') ? (+$('cmp-whi').value || 95) : 95));
        const joint = [...wireA.counts, ...wireB.counts].sort((a, b) => a - b);
        lo = joint.length ? joint[Math.floor((wLoPct / 100) * (joint.length - 1))] : 0;
        hi = joint.length ? Math.max(joint[Math.floor((wHiPct / 100) * (joint.length - 1))], lo + 1) : 1;
        if ($('cmp-wnlo')) $('cmp-wnlo').value = (lo / _ref).toFixed(2);
        if ($('cmp-wnhi')) $('cmp-wnhi').value = (hi / _ref).toFixed(2);
        scaleDesc = `공동 스케일 p${wLoPct}–p${wHiPct} (${(lo / _ref).toFixed(2)}–${(hi / _ref).toFixed(2)}, γ=${wGam}${wSolid ? ', 불투명 전체구' : ''})`;
      }
      buildWiring(SA, A, wireA, lo, hi, patchF, glowOn, wGam, wCmap, wSolid);
      buildWiring(SB, B, wireB, lo, hi, patchF, glowOn, wGam, wCmap, wSolid);

      const satStats = (w) => {
        const c = w.counts || [];
        let nLo = 0, nHi = 0;
        for (let i = 0; i < c.length; i++) { if (c[i] < lo) nLo++; else if (c[i] > hi) nHi++; }
        const n = c.length || 1;
        return { nLo, nHi, pLo: (100 * nLo / n).toFixed(2), pHi: (100 * nHi / n).toFixed(2), n: c.length };
      };
      const cmFn = (wCmap === 'rdbu_r') ? rdbuRColor : jetColor;
      const wStops = [0, 0.25, 0.5, 0.75, 1].map(v => '#' + cmFn(Math.pow(v, wGam)).toString(16).padStart(6, '0'));
      const wBarHtml = (lab) => `<div style="margin:2px 0;height:8px;border-radius:3px;background:linear-gradient(90deg,${wStops.join(',')})"></div>`
        + `<div style="display:flex;justify-content:space-between;font-size:10px"><span>${lab[0]}</span><span>${lab[1]}</span><span>${lab[2]}</span></div>`;
      const leg = (w) => {
        const st = satStats(w);
        const nMed = (w.median / _ref).toFixed(4);
        return `중앙값 <b>${nMed}</b> (원값 ${Math.round(w.median)}) · ${scaleDesc}`
          + ` · 포화 &lt;하한 <b>${st.pLo}%</b>(${st.nLo}/${st.n}) · &gt;상한 <b>${st.pHi}%</b>(${st.nHi}/${st.n})`
          + `<div style="margin-top:2px;color:#f59e0b;font-size:10px">⚠ <b>접점 수가 아니다</b> — r+0.3&nbsp;µm 안의 탄소 <b>점</b> 개수 × 부표본 가중.  두 패널 차이에는 “탄소가 더 많다”와 “다르게 표본됐다”가 섞인다 (SDCP 는 DBE 에만 있다).  <b>숫자 인용 금지</b> — 정량은 <code>cbd_contacts_per_am.py</code>.</div>`
          + wBarHtml([(lo / _ref).toFixed(2), `normalized to ${_refNm} median (1.00)`, (hi / _ref).toFixed(2)]);
      };
      $('cmp-leg-a').innerHTML = leg(wireA);
      $('cmp-leg-b').innerHTML = leg(wireB);

      const nLoBar = lo / _ref, nHiBar = hi / _ref, span = Math.max(nHiBar - nLoBar, 1e-9);
      const pRef = (1.0 - nLoBar) / span;
      const otherNorm = _otherMed / _ref;
      const pOth = (otherNorm - nLoBar) / span;
      const ticks = [{ p: 0, label: nLoBar.toFixed(2) }];
      if (pRef > 0.08 && pRef < 0.92) ticks.push({ p: pRef, label: '1.00' });
      ticks.push({ p: 1, label: nHiBar.toFixed(2) });
      const markers = [];
      if (useNormFixed) {
        const hasOth = (pOth >= 0 && pOth <= 1 && Math.abs(pOth - pRef) > 0.03);
        const refLeft = hasOth && pRef < pOth;
        if (pRef >= 0 && pRef <= 1) {
          markers.push({
            p: pRef,
            label: `${_refNm} median 1.00`,
            align: hasOth ? (refLeft ? 'right' : 'left') : 'center',
            dx: hasOth ? (refLeft ? -4 : 4) : 0,
          });
        }
        if (hasOth) {
          markers.push({
            p: pOth,
            label: `${_othNm} median ${otherNorm.toFixed(2)}`,
            align: refLeft ? 'left' : 'right',
            dx: refLeft ? 4 : -4,
          });
        }
      }
      cbarSpec = { map: wCmap, gamma: wGam,
                   title: `Conductive-additive density near AM (normalized to ${_refNm} median)`,
                   left: nLoBar.toFixed(2), right: nHiBar.toFixed(2),
                   ticks: useNormFixed ? ticks : null,
                   markers: markers.length ? markers : null };
    } else if (mode === 'wiring_delta') {
      // Δ 배선 — 같은 AM 골격(같은 케이스 파생) 두 payload의 입자별 접점 차이 (user: "차이 자체를 색칠")
      const partsA = A.particles || [], partsB = B.particles || [];
      const bById = new Map();
      partsB.forEach((p, i2) => bById.set(p.id != null ? p.id : i2, wireB.counts[i2]));
      const d = new Float64Array(partsA.length);
      let matched = 0;
      partsA.forEach((p, i2) => {
        const k = p.id != null ? p.id : i2;
        if (bById.has(k)) { d[i2] = wireA.counts[i2] - bById.get(k); matched++; } else d[i2] = NaN;
      });
      const frac = partsA.length ? matched / partsA.length : 0;
      if (frac < 0.8) {
        const warn = '⚠ 두 payload의 AM 골격이 달라 Δ 비교 불가 (id 매칭 ' + Math.round(100 * frac)
          + '%) — 같은 케이스에서 파생된 payload끼리 선택하세요';
        $('cmp-leg-a').innerHTML = warn; $('cmp-leg-b').innerHTML = warn;
      } else {
        const fin = [...d].filter(isFinite);
        const abs = fin.map(Math.abs).sort((x, y) => x - y);
        const R = Math.max(abs[Math.floor(0.99 * (abs.length - 1))] || 1, 5);
        const thr = abs[Math.floor(0.80 * (abs.length - 1))] || 0;
        const mean = fin.reduce((x, y) => x + y, 0) / Math.max(fin.length, 1);
        const nUp = fin.filter(v => v > 0).length;
        buildWiringDelta(SA, A, d, R, 0);
        buildWiringDelta(SB, A, d, R, thr);                  // 같은 골격 → A 좌표로 렌더
        $('cmp-leg-a').innerHTML = 'Δ = A−B 탄소 점밀도(임의단위) 전체맵 ⚠접점 아님 · 평균 ' + (mean >= 0 ? '+' : '') + mean.toFixed(1)
          + ' · Δ>0 입자 ' + Math.round(100 * nUp / Math.max(fin.length, 1)) + '% · 범위 ±' + Math.round(R)
          + ' (빨강 = A쪽 배선 보강)';
        $('cmp-leg-b').innerHTML = '|Δ| 상위 20% 핫스팟만 (임계 ' + Math.round(thr) + ') — 보강/약화가 어디 몰렸나';
      }
    } else if (mode === 'je_field' || mode === 'ji_field') {
      const ionic = mode === 'ji_field';
      const jointOn = $('cmp-joint') ? $('cmp-joint').checked : false;
      const cubeOn = $('cmp-cube') ? $('cmp-cube').checked : true;
      // σ-공동스케일: |J|의 자릿수는 σ_eff에 비례(같은 ΔV·유사 분포모양 가정) → 약한 쪽 색을
      // σ비율만큼 눌러 절대 세기 차이가 색으로 보이게.  근사임을 legend에 명시 (★).
      const sgA = ionic ? sA.sigma_ion_eff_S_cm : sA.sigma_e_eff_S_cm;
      const sgB = ionic ? sB.sigma_ion_eff_S_cm : sB.sigma_e_eff_S_cm;
      const refSel = ($('cmp-joint-ref') || {}).value || 'p998';
      // 정렬 프레임: '1C' = 운전 국소 피크(focus×j_1C, 핫스팟 — 피크 큰 SBE가 천장 273) ·
      //             else = σ_eff(@1V 수송 — σ-max=DBE가 천장).  두 프레임은 밝기 순서가 반대일 수 있음.
      const _fjA = ionic ? sA.field_scale_ion : sA.field_scale_e;
      const _fjB = ionic ? sB.field_scale_ion : sB.field_scale_e;
      const is1C = refSel === '1C';
      //  ★ 2026-09-22 — 공동 천장을 **σ-max 케이스**가 아니라 **두 패널 p99.8 의 max** 로.
      //    옛 'max' 프레임은 |J| 의 자릿수가 σ_eff 에 비례한다는 **근사**였는데, 실측이 그것을
      //    깼다: 이온 채널에서 σ_ion 은 DBE 가 크지만(5.580e-4 > 5.534e-4) p99.8 은 **SBE** 가
      //    크다 (0.886 vs 0.873 A/cm²@1V) ⇒ σ-max(DBE)를 천장으로 잡으면 SBE 상단이 1.5 %
      //    **잘린다**.  전자 채널은 우연히 순서가 같아 안 드러났다 (SBE 3.27e3 < DBE 3.70e3).
      //    payload 가 `j_top_A_cm2_per_V`(= 전수 p99.8 절대값)를 실으므로 근사가 필요 없다.
      const isP = refSel === 'p998';
      const _met = (f, sg) => is1C ? ((f && f.focus_top && f.j_1C_mA_cm2) ? f.focus_top * f.j_1C_mA_cm2 : 0)
                            : isP  ? ((f && f.j_top_A_cm2_per_V) ? f.j_top_A_cm2_per_V : (sg || 0))
                            : (sg || 0);
      const mA2 = _met(_fjA, sgA), mB2 = _met(_fjB, sgB);
      const smx = Math.max(mA2, mB2) || 1;
      // 앵커: max(1C면 @1C-peak-max=핫스팟천장 / σ면 σ-max)=클리핑없음 · A·B=그 케이스(반대쪽 넘치면 클립)
      const sref = (!is1C && refSel === 'A' && mA2) ? mA2 : (!is1C && refSel === 'B' && mB2) ? mB2 : smx;
      const kA2 = jointOn && mA2 ? mA2 / sref : 1, kB2 = jointOn && mB2 ? mB2 / sref : 1;
      const fCeilRaw = ($('cmp-fceil') && +$('cmp-fceil').value > 0) ? +$('cmp-fceil').value : 1;
      const fCeil = jointOn ? Math.max(0.5, Math.min(10, fCeilRaw)) : 1;
      const fCeilDim = jointOn ? '1' : '0.6';
      if ($('cmp-fceil-preset')) $('cmp-fceil-preset').style.opacity = fCeilDim;
      if ($('cmp-fceil')) $('cmp-fceil').style.opacity = fCeilDim;
      const kA2s = kA2 / fCeil, kB2s = kB2 / fCeil;
      const ghostOn = $('cmp-ghost') ? $('cmp-ghost').checked : true;
      const rA2 = buildField(SA, A, ionic, bbOn, bbPct, glowOn, kA2s, cubeOn, ghostOn),
            rB2 = buildField(SB, B, ionic, bbOn, bbPct, glowOn, kB2s, cubeOn, ghostOn);
      const cap = (r, s3x, k2) => {
        const fscX = ionic ? s3x.field_scale_ion : s3x.field_scale_e;   // 정량 스케일 (신 payload)
        const ceilTag = Math.abs(fCeil - 1) > 1e-6 ? ' · 상한 ×' + Number(fCeil.toPrecision(3)) : '';
        return (r.n ? `${r.n.toLocaleString()}점` : 'FIELD 없음 (payload 재생성 필요)') + r.bbTxt
          + ' · ' + (ionic ? 'σ_ion ' + fmtQ(s3x.sigma_ion_eff_S_cm) : 'σ_e ' + fmtQ(s3x.sigma_e_eff_S_cm)) + ' S/cm'
          + (fscX ? ` · p99.8 = ×${Number(fscX.focus_top).toPrecision(2)} ⟨J_z⟩ (${Number(fscX.j_top_A_cm2_per_V).toPrecision(2)} A/cm²@1V)` : '')
          + (jointOn ? ` · ${is1C ? '@1C-공동' : 'σ-공동'} ×${k2.toFixed(2)}${k2 > 1.001 ? ' ⚠상단 클립' : ''} (기준 ${refSel === 'p998' ? 'p99.8-max(실측)' : refSel === 'max' ? 'σ-max(@1V·근사)' : refSel === '1C' ? '@1C-peak(핫스팟)' : refSel}${ceilTag} · ${is1C ? '운전 국소전류 비례 ★핫스팟' : isP ? '전수 p99.8 절대값 ★클리핑 없음' : '@1V σ 비례 근사 ★색비교'})`
                     : ' · 자기 p99.8 정규화 — 패턴 비교용(절대는 σ)')
          + _fieldSourceNote(fscX);                         // PV3R-P2-02 — 새 출처 · 셀 |J| 범위 · 면 아닌 접합 몫 (옛 payload = '')
      };
      $('cmp-leg-a').innerHTML = cap(rA2, sA, kA2s);
      $('cmp-leg-b').innerHTML = cap(rB2, sB, kB2s);
      const fA3 = ionic ? sA.field_scale_ion : sA.field_scale_e;
      const fB3 = ionic ? sB.field_scale_ion : sB.field_scale_e;
      // 공동 스케일의 기준은 k=1.00인 케이스 (약한 쪽은 ×k로 눌림) — 컬러바 수치는
      // 그 기준 케이스의 focus/절대값.  자기-정규화(비공동)에서는 케이스별 상단이 달라
      // 수치 눈금이 성립 안 함 → 양쪽 상단을 부제에 병기.
      // ★ 2026-11-30 (PV3R-P203 = SELF-207 관찰) — 'p998' 도 '1C' 처럼 k 를 정한 지표 (mA2 · mB2 = j_top 큰 쪽) 로
      //   기준을 고른다.  옛 판은 p998 에서 σ 순서로 골라, σ 와 p99.8 순서가 다르면 (09-22 이온: σ DBE > SBE ·
      //   p99.8 SBE > DBE) 눈금 · 부제가 k = 1 이 아닌 패널의 값을 적었다.  'max' = σ 순서 그대로.
      const fscT = jointOn ? (refSel === 'A' ? (fA3 || fB3) : refSel === 'B' ? (fB3 || fA3)
                              : (((is1C || isP) ? (mB2 >= mA2) : ((sgB || 0) >= (sgA || 0))) ? (fB3 || fA3) : (fA3 || fB3))) : (fA3 || fB3);
      let subT;
      if (jointOn && fscT) {
        subT = is1C
          ? 'joint reference = @1C-peak max (case ' + (mB2 >= mA2 ? 'B' : 'A') + ', no clipping) · top(p99.8) = '
            + Number(fscT.j_1C_mA_cm2 * fscT.focus_top).toPrecision(3) + ' mA/cm² @1C · ⟨J⟩ = '
            + Number(fscT.j_1C_mA_cm2).toPrecision(3) + ' mA/cm²'
          : 'joint reference = ' + (refSel === 'max' ? 'σ-max case (@1V transport)'
                                    : isP ? 'p99.8-max (case ' + (mB2 >= mA2 ? 'B' : 'A') + ') · no clipping'   // sref = 두 패널 최대
                                    : 'case ' + refSel + ' (other panel may clip at top)')
             + ' · top(p99.8) = ' + Number(fscT.j_top_A_cm2_per_V).toPrecision(3)
             + ' A/cm² @ΔV=1V' + (fscT.j_1C_mA_cm2 ? ' · @1C top ' + Number(fscT.j_1C_mA_cm2 * fscT.focus_top).toPrecision(3) + ' mA/cm²' : '');
      } else if (fA3 && fB3) {
        subT = 'per-case self-normalized: A top ×' + Number(fA3.focus_top).toPrecision(3) + ' / B top ×'
             + Number(fB3.focus_top).toPrecision(3) + ' J_app (numeric ticks apply under joint scale)';
      }
      cbarSpec = { map: 'jet', gamma: 1.6,
                   title: (ionic ? '|J_ion|' : '|J_e|') + (fscT ? ' / ⟨J_z⟩ current-focusing' : ' relative current density')
                          + ' (p99.8-normalized' + (jointOn ? (is1C ? ', @1C-joint scale' : isP ? ', joint scale' : ', σ-joint scale') : '') + ')',
                   left: '0', right: fscT ? '×' + Number(fscT.focus_top).toPrecision(3) + ' J_app' : 'high',
                   ...(jointOn && fscT ? { ticks: _focusTicks(fscT) } : {}),
                   ...(subT ? { sub: subT } : {}) };
      if (jointOn && fscT && Math.abs(fCeil - 1) > 1e-6) {
        cbarSpec = _scaleFieldCbar(cbarSpec, fscT, fCeil, is1C);
      }
    } else if (mode === 'je') {
      buildJe(SA, A, 'je'); buildJe(SB, B, 'je');
      const jeMm = jeDefMismatch(sA, sB);                    // A/B 정의가 다르면 다른 양 (RINT-03)
      const cap = (s3x) => 'AM 입자별 |J_z| (wetted) · σ_e ' + fmtQ(s3x.sigma_e_eff_S_cm)
        + ' S/cm · 자기 p99.8+감마 — 패턴 비교용' + jeDefNote(s3x) + jeMm;
      $('cmp-leg-a').innerHTML = cap(sA);
      $('cmp-leg-b').innerHTML = cap(sB);
      cbarSpec = { map: 'jet', gamma: 1.6, title: '|J_z| per-AM relative (wetted collector, p99.8)',
                   left: '0', right: 'high' };
    } else if (mode === 'jrxn') {
      buildJe(SA, A, 'jrxn'); buildJe(SB, B, 'jrxn');
      const cap = (s3x) => {
        const rx = (s3x || {}).rxn || {};
        return '반응 전류 i/ī (STEP4 저율·선형화 BV) · active AM ' + (rx.active_am_pct != null ? rx.active_am_pct + '%' : '—')
          + (rx.n_bv_faces ? ' · BV faces ' + Number(rx.n_bv_faces).toLocaleString() : '')
          + ' · 자기 p99.8+감마 — 패턴 비교용 (payload에 jrxn 필요)' + rxnScopeNote(s3x);   // RINT-05
      };
      $('cmp-leg-a').innerHTML = cap(sA);
      $('cmp-leg-b').innerHTML = cap(sB);
      cbarSpec = { map: 'jet', gamma: 1.6, title: 'Reaction current i/\u012b (low-rate charging, p99.8)',
                   left: '0 (\ubc18\uc751 \uc18c\uc678)', right: 'hot' };
    } else if (mode === 'je_delta') {
      buildDelta(SA, A); buildDelta(SB, B);
      const jeMm = jeDefMismatch(sA, sB);                    // je · jb 둘 다 같은 정의 (RINT-03)
      const cap = (s3x) => {
        const cg2 = s3x.collector_geometric || {};
        return 'Δ 재분배 log₂(jb/je) — 파랑=냉각·빨강=가열·흰=불변'
          + (cg2.n_bottom_contacts ? ` · 접점 ${cg2.n_bottom_contacts.wetted}→${cg2.n_bottom_contacts.bare}` : '')
          + jeDefNote(s3x) + jeMm + collectorGeomNote(s3x);  // jb 없음 · 옛 payload 의 이유 (RGL-01)
      };
      $('cmp-leg-a').innerHTML = cap(sA);
      $('cmp-leg-b').innerHTML = cap(sB);
      cbarSpec = { map: 'coolwarm', title: '\u0394 redistribution log\u2082(j_bare/j_wetted)',
                   left: '\u00d70.71 \ub0c9\uac01', mid: '\ubcc0\ud654 \uc5c6\uc74c', right: '\u00d71.4 \uac00\uc5f4' };
    } else if (mode === 'pore') {
      const nA3 = buildPore(SA, A), nB3 = buildPore(SB, B);
      const cap = (n, mm2) => `${n.toLocaleString()} void voxels · porosity `
        + fmtQ(mm2.porosity_mpm_pct != null ? mm2.porosity_mpm_pct : mm2.porosity_settled_pct) + '%';
      $('cmp-leg-a').innerHTML = cap(nA3, mmA);
      $('cmp-leg-b').innerHTML = cap(nB3, mmB);
    } else {                                                 // additives family
      const only = mode === 'add_vgcf' ? 2 : mode === 'add_superp' ? 3 : mode === 'add_ptfe' ? 4
                 : mode === 'add_sdcp' ? 5 : mode === 'add_swcnt' ? 6 : 0;
      const addLocked = !$('cmp-add-lock') || $('cmp-add-lock').value !== 'all';
      const [mA, mB] = matchAdditivePayloads(A, B, addLocked);
      const rA3 = buildAdditives(SA, mA, only), rB3 = buildAdditives(SB, mB, only);
      const swatch = { 0: '전체', 2: 'VGCF', 3: 'SuperP', 4: 'PTFE', 5: 'SDCP', 6: 'SWCNT' };
      const tagLock = addLocked ? ' [함량비 락]' : ' [전부 표시]';
      const cap = (r3, mm2) => `${swatch[only]}${tagLock} — fibre ${r3.nFib.toLocaleString()}가닥 · ${r3.nPts.toLocaleString()} seg/점 (개별 뷰어 렌더러 재사용) · `
        + Object.entries(mm2.additive_counts || {}).map(([k, v]) => `${k} ${Number(v).toLocaleString()}`).join(' · ');
      $('cmp-leg-a').innerHTML = cap(rA3, mmA);
      $('cmp-leg-b').innerHTML = cap(rB3, mmB);
    }
    applyCmpClip();                                          // 새 재질에 단면 재적용
  }
  $('cmp-mode').onchange = rebuild;
  if ($('cmp-bb-on')) $('cmp-bb-on').onchange = rebuild;
  if ($('cmp-bb-pct')) {
    $('cmp-bb-pct').oninput = () => { if ($('cmp-bb-lab')) $('cmp-bb-lab').textContent = $('cmp-bb-pct').value + '%'; };
    $('cmp-bb-pct').onchange = rebuild;
  }
  if ($('cmp-clip')) $('cmp-clip').onchange = () => { clipSt.on = $('cmp-clip').checked; applyCmpClip(); };
  if ($('cmp-clip-pos')) $('cmp-clip-pos').oninput = () => { clipSt.frac = (+$('cmp-clip-pos').value) / 100; applyCmpClip(); };
  if ($('cmp-patch')) {
    $('cmp-patch').oninput = () => { if ($('cmp-patch-lab')) $('cmp-patch-lab').textContent = $('cmp-patch').value + '×'; };
    $('cmp-patch').onchange = rebuild;
  }
  if ($('cmp-glow')) $('cmp-glow').onchange = rebuild;
  if ($('cmp-joint')) $('cmp-joint').onchange = rebuild;
  if ($('cmp-joint-ref')) $('cmp-joint-ref').onchange = rebuild;
  if ($('cmp-fceil-preset')) {
    $('cmp-fceil-preset').onchange = () => {
      const v = $('cmp-fceil-preset').value;
      if (v !== 'custom') {
        if ($('cmp-fceil')) $('cmp-fceil').value = v;
        if (Math.abs(Number(v) - 1) > 1e-6 && $('cmp-joint') && !$('cmp-joint').checked) {
          $('cmp-joint').checked = true;
        }
      }
      rebuild();
    };
  }
  if ($('cmp-fceil')) {
    $('cmp-fceil').onchange = () => {
      const raw = Number($('cmp-fceil').value);
      const val = (isFinite(raw) && raw > 0) ? Math.max(0.5, Math.min(10, raw)) : 1;
      $('cmp-fceil').value = String(Number(val.toPrecision(3)));
      if ($('cmp-fceil-preset')) {
        const match = ['1', '2', '2.4', '3'].find(k => Math.abs(Number(k) - val) < 1e-6);
        $('cmp-fceil-preset').value = match || 'custom';
      }
      if (Math.abs(val - 1) > 1e-6 && $('cmp-joint') && !$('cmp-joint').checked) {
        $('cmp-joint').checked = true;
      }
      rebuild();
    };
  }
  if ($('cmp-add-lock')) $('cmp-add-lock').onchange = rebuild;
  if ($('cmp-wscale-mode')) {
    $('cmp-wscale-mode').onchange = () => {
      const v = $('cmp-wscale-mode').value;
      if (v === 'default') {
        if ($('cmp-wlo')) $('cmp-wlo').value = '5';
        if ($('cmp-whi')) $('cmp-whi').value = '95';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.6';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'jet';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      } else if (v === 'contrast') {
        if ($('cmp-wlo')) $('cmp-wlo').value = '15';
        if ($('cmp-whi')) $('cmp-whi').value = '85';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.0';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'jet';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      } else if (v === 'fig5a_085_125') {
        if ($('cmp-wnlo')) $('cmp-wnlo').value = '0.85';
        if ($('cmp-wnhi')) $('cmp-wnhi').value = '1.25';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.0';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'jet';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      } else if (v === 'fig5a_080_120') {
        if ($('cmp-wnlo')) $('cmp-wnlo').value = '0.80';
        if ($('cmp-wnhi')) $('cmp-wnhi').value = '1.20';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.0';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'jet';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      } else if (v === 'fig5a_bwr_080_120') {
        if ($('cmp-wnlo')) $('cmp-wnlo').value = '0.80';
        if ($('cmp-wnhi')) $('cmp-wnhi').value = '1.20';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.0';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'rdbu_r';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      } else if (v === 'fig5a_090_136') {
        if ($('cmp-wnlo')) $('cmp-wnlo').value = '0.90';
        if ($('cmp-wnhi')) $('cmp-wnhi').value = '1.36';
        if ($('cmp-wgam')) $('cmp-wgam').value = '1.0';
        if ($('cmp-wcmap')) $('cmp-wcmap').value = 'jet';
        if ($('cmp-wsolid')) $('cmp-wsolid').checked = false;
      }
      rebuild();
    };
  }
  for (const wid of ['cmp-wlo', 'cmp-whi']) {
    if ($(wid)) $(wid).onchange = () => {
      if ($('cmp-wscale-mode')) $('cmp-wscale-mode').value = 'custom';
      rebuild();
    };
  }
  for (const wid of ['cmp-wnlo', 'cmp-wnhi']) {
    if ($(wid)) $(wid).onchange = () => {
      if ($('cmp-wscale-mode')) $('cmp-wscale-mode').value = 'norm_custom';
      rebuild();
    };
  }
  if ($('cmp-wgam')) $('cmp-wgam').onchange = rebuild;
  if ($('cmp-wcmap')) $('cmp-wcmap').onchange = rebuild;
  if ($('cmp-wsolid')) $('cmp-wsolid').onchange = rebuild;
  if ($('cmp-wcsv')) {
    $('cmp-wcsv').onclick = () => {
      const pA = A.particles || [], pB = B.particles || [];
      const mA = (wireA && wireA.median > 0) ? wireA.median : 0;
      const mB = (wireB && wireB.median > 0) ? wireB.median : 0;
      const refIsA = !(mB > 0 && mA > 0 && mB < mA);
      const ref = (refIsA ? mA : mB) || 1;
      const mapB = new Map();
      pB.forEach((p, idx) => mapB.set(p.id != null ? p.id : idx, wireB.counts[idx]));
      const rows = ['am_id,x_um,y_um,z_um,r_um,ca_density_A_raw,ca_density_B_raw,ca_density_A_norm,ca_density_B_norm'];
      pA.forEach((p, idx) => {
        const pid = p.id != null ? p.id : idx;
        const cA = wireA.counts[idx];
        const cB = mapB.has(pid) ? mapB.get(pid) : NaN;
        rows.push([
          pid, Number(p.x).toFixed(4), Number(p.y).toFixed(4), Number(p.z).toFixed(4), Number(p.r).toFixed(4),
          cA.toFixed(6), isFinite(cB) ? cB.toFixed(6) : '',
          (cA / ref).toFixed(6), isFinite(cB) ? (cB / ref).toFixed(6) : '',
        ].join(','));
      });
      const blob = new Blob([rows.join('\n') + '\n'], { type: 'text/csv;charset=utf-8' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'wiring_ca_density_particles.csv';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 1500);
    };
  }
  if ($('cmp-cube')) $('cmp-cube').onchange = rebuild;
  if ($('cmp-ghost')) $('cmp-ghost').onchange = rebuild;
  rebuild();
  $('cmp-png').onclick = async () => {
    // 논문급 스크린샷: 각 쪽을 4× 슈퍼샘플로 재렌더(captureHighRes) 후 이름표와 함께 합성.
    const btn = $('cmp-png');
    btn.disabled = true; btn.textContent = '촬영 중…';
    try {
      const load = (u) => new Promise(res => { const im = new Image(); im.onload = () => res(im); im.src = u; });
      const [ia, ib] = await Promise.all([
        load(captureHighRes(SA.renderer, SA.scene, SA.cam, 4)),
        load(captureHighRes(SB.renderer, SB.scene, SB.cam, 4))]);
      const GAP = 24, HEAD = 76;
      const cv = document.createElement('canvas');
      cv.width = ia.width + ib.width + GAP;
      cv.height = Math.max(ia.height, ib.height) + HEAD;
      const x = cv.getContext('2d');
      x.fillStyle = '#ffffff'; x.fillRect(0, 0, cv.width, cv.height);
      x.drawImage(ia, 0, HEAD); x.drawImage(ib, ia.width + GAP, HEAD);
      x.fillStyle = '#111827'; x.font = 'bold 36px sans-serif';
      x.fillText('A · ' + (nameA || pidA), 10, 48);
      x.fillText('B · ' + (nameB || pidB), ia.width + GAP + 10, 48);
      const dl2 = document.createElement('a');
      dl2.href = cv.toDataURL('image/png');
      dl2.download = 'compare_' + $('cmp-mode').value + '.png';
      document.body.appendChild(dl2); dl2.click(); dl2.remove();
    } finally {
      btn.disabled = false; btn.textContent = 'PNG';
      SA.renderer.render(SA.scene, SA.cam); SB.renderer.render(SB.scene, SB.cam);
    }
  };
  $('cmp-shot').onclick = async () => {
    // 각 쪽을 별도 파일로 — 투명 배경 + 4× 슈퍼샘플 (메인 뷰어 Screenshot 문법: PPT/논문 오버레이용)
    const btn = $('cmp-shot');
    btn.disabled = true; btn.textContent = '촬영 중…';
    try {
      const shot = (S, tag, nm) => {
        const prevC = new THREE.Color(); S.renderer.getClearColor(prevC);
        const prevA = S.renderer.getClearAlpha();
        S.renderer.setClearColor(0x000000, 0);               // 투명 배경
        const url = captureHighRes(S.renderer, S.scene, S.cam, 4);
        S.renderer.setClearColor(prevC, prevA);
        S.renderer.render(S.scene, S.cam);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'shot_' + $('cmp-mode').value + '_' + tag + '_'
          + String(nm || '').replace(/[^\w.-]+/g, '_').slice(0, 40) + '.png';
        document.body.appendChild(a); a.click(); a.remove();
      };
      shot(SA, 'A', nameA);
      await new Promise(r => setTimeout(r, 500));            // 브라우저 연속 다운로드 여유
      shot(SB, 'B', nameB);
    } finally {
      btn.disabled = false; btn.textContent = '투명샷 ×2';
    }
  };
  if ($('cmp-shot-white')) {
    $('cmp-shot-white').onclick = async () => {
      // A·B 각각 별도 파일 — 흰 배경(#ffffff) · 가로 3000 px 이상 고해상 PNG
      const btn = $('cmp-shot-white');
      btn.disabled = true; btn.textContent = '촬영 중…';
      try {
        const shotW = (S, tag, nm) => {
          const sz = new THREE.Vector2(); S.renderer.getSize(sz);
          const sc = Math.max(4, Math.ceil(3200 / Math.max(sz.x || 600, 1)));
          const prevC = new THREE.Color(); S.renderer.getClearColor(prevC);
          const prevA = S.renderer.getClearAlpha();
          const prevBg = S.scene.background;
          S.scene.background = null;
          S.renderer.setClearColor(0xffffff, 1);
          const url = captureHighRes(S.renderer, S.scene, S.cam, sc);
          S.scene.background = prevBg;
          S.renderer.setClearColor(prevC, prevA);
          S.renderer.render(S.scene, S.cam);
          const a = document.createElement('a');
          a.href = url;
          a.download = 'shot_white_' + $('cmp-mode').value + '_' + tag + '_'
            + String(nm || '').replace(/[^\w.-]+/g, '_').slice(0, 40) + '.png';
          document.body.appendChild(a); a.click(); a.remove();
        };
        shotW(SA, 'A', nameA);
        await new Promise(r => setTimeout(r, 500));
        shotW(SB, 'B', nameB);
      } finally {
        btn.disabled = false; btn.textContent = '흰바탕샷 ×2';
      }
    };
  }
  (function anim() {
    if (stopped || !overlay.isConnected) return;
    SA.renderer.render(SA.scene, SA.cam);
    SB.renderer.render(SB.scene, SB.cam);
    requestAnimationFrame(anim);
  })();
  } catch (e) {
    console.error('compare modal build failed:', e);
    $('cmp-status').textContent = '오류: ' + ((e && e.message) || e);
  }
}

/* ── wire up control panel ─────────────────────────────────── */
function wireControls(ctrlDiv, renderer, camera, controls, scene, state) {
  /* View Mode dropdown */
  const modeSel = ctrlDiv.querySelector('#view-mode');
  if (modeSel) {
    modeSel.addEventListener('change', () => {
      applyViewMode(state, modeSel.value);
      if (state.applyClip) state.applyClip();              // mode switches create fresh materials
    });
  }

  /* Screenshot 배경 ☑ (#shot-transparent) — 모드를 바꾸면 그 모드의 기본값으로 (보이는 상태 = 찍힐 배경) */
  const shotCb = ctrlDiv.querySelector('#shot-transparent');
  const syncShotBg = () => { if (shotCb) shotCb.checked = shotTransparentDefault(modeSel ? modeSel.value : ''); };
  syncShotBg();
  if (modeSel) modeSel.addEventListener('change', syncShotBg);

  /* 단면 뷰 — clipping plane along µm-Y (scene Z): 논문 (b)/(e)식 단면/줌 구도를 어느 모드에서든 */
  const clipOn = ctrlDiv.querySelector('#clip-on'), clipPos = ctrlDiv.querySelector('#clip-pos');
  if (clipOn && clipPos) {
    renderer.localClippingEnabled = true;
    const applyClip = () => {
      const box = (state.data && state.data.box) || {};
      const y0 = box.y_min || 0, y1 = box.y_max || 50;
      const cut = y0 + (y1 - y0) * (parseFloat(clipPos.value) / 100);
      state.clipPlanes = clipOn.checked ? [new THREE.Plane(new THREE.Vector3(0, 0, -1), cut)] : null;
      scene.traverse(o => {
        if (o.material) {
          o.material.clippingPlanes = state.clipPlanes;
          if (state.clipPlanes) {                          // cut spheres read hollow with FrontSide —
            if (o.material.userData._baseSide === undefined) o.material.userData._baseSide = o.material.side;
            o.material.side = THREE.DoubleSide;            //   show interior surfaces at the cut
          } else if (o.material.userData._baseSide !== undefined) {
            o.material.side = o.material.userData._baseSide;
            delete o.material.userData._baseSide;
          }
          o.material.needsUpdate = true;
        }
      });
    };
    clipOn.addEventListener('change', applyClip);
    clipPos.addEventListener('input', applyClip);
    state.applyClip = applyClip;
  }

  ctrlDiv.querySelectorAll('input[type=checkbox]').forEach(cb => {
    cb.addEventListener('change', () => {
      const layer = cb.dataset.layer;
      if (layer === 'percolation') {
        applyPercolation(state, cb.checked);
      } else if (state.meshes[layer]) {
        state.meshes[layer].visible = cb.checked;
      }
    });
  });

  // Force chain — 체크박스 = 메인 겹쳐 그리기 (forceChainToggle · 접촉 쌍 색 · 상대 힘 굵기 · 범례 칸 fc-panel) · 그림 창 = "Force Chain View" 단추.
  // 옛 판 (10-07 까지): 노랑 → 빨강 · 굵기 · 불투명도 = (fn − 최소)/(최대 − 최소) · TubeGeometry 하나씩 — 극단 하나가 축을 다 차지했다 (Force Chain 머리 주석)
  const fcToggle = ctrlDiv.querySelector('#force-chain-toggle');
  if (fcToggle) fcToggle.addEventListener('change', () => forceChainToggle(state, fcToggle.checked, () => fcToggle.checked));

  ctrlDiv.querySelectorAll('button').forEach(btn => {
    const action = btn.dataset.action;
    btn.addEventListener('click', () => {
      if (action === 'resetView') {
        camera.position.copy(state.defaultCamPos);
        controls.target.copy(state.defaultTarget);
        controls.update();
      } else if (action === 'colorbar') {
        // 논문용 컬러바 PNG — 모드별 스펙 (econn은 applyViewMode가 실측 p5–p95를 state.cbarSpec에 저장)
        const _vm = (document.getElementById('view-mode') || {}).value || '';
        const _SPEC = {
          jrxn: { map: 'jet', gamma: 1.6, title: 'Reaction current i/\u012b (low-rate charging, p99.8)', left: '0', right: 'hot' },
          je_field: { map: 'jet', gamma: 1.6, title: '|J_e| relative current density (p99.8-normalized)', left: '0', right: 'high' },
          ji_field: { map: 'jet', gamma: 1.6, title: '|J_ion| relative current density (p99.8-normalized)', left: '0', right: 'high' },
          je: { map: 'jet', gamma: 1.6, title: '|J_z| per-AM relative (wetted collector, p99.8)', left: '0', right: 'high' },
          jb: { map: 'jet', gamma: 1.6, title: '|J_z| per-AM relative (bare collector, p99.8)', left: '0', right: 'high' },
          je_delta: { map: 'coolwarm', title: '\u0394 redistribution log\u2082(j_bare/j_wetted)', left: '\u00d70.71', mid: '1', right: '\u00d71.4' },
        };
        const _sp = (state.cbarSpec && (state.cbarSpecMode === _vm || _vm === 'econn'))
                    ? state.cbarSpec : _SPEC[_vm];
        if (_sp) exportColorbarPNG(_sp, 'colorbar_' + (_vm || 'view') + '.png');
        else alert('이 모드는 컬러바 스케일이 없어요 — 전류밀도/반응/econn/Δ 모드에서 사용하세요.');
      } else if (action === 'screenshot') {
        // 배경 = 조작판 ☑ "투명 배경 PNG" (#shot-transparent) — 처음 · 모드 전환 때 값은 모드별 옛 동작
        // (shotTransparentDefault: 구조 모드 투명 · 전류밀도 장 모드 뷰어 배경색).  장식 숨김 · 6× · 복구는 captureScreenshotPNG.
        const _mode = (ctrlDiv.querySelector('#view-mode') || {}).value || '';
        const _cb = ctrlDiv.querySelector('#shot-transparent');
        const dataUrl = captureScreenshotPNG(renderer, scene, camera, _cb ? _cb.checked : shotTransparentDefault(_mode));
        // Prompt user with Save As dialog (always asks destination)
        saveWithDialog(dataUrl, 'electrode_3d.png', btn, 'Screenshot');
      } else if (action === 'pathOnly') {
        showPathOnlyView(renderer, scene, camera, state);
      } else if (action === 'tauPathsView') {
        showTauPathsView(state);
      } else if (action === 'forceChainView') {
        showForceChainView(state);
      } else if (action === 'amCloseup') {
        showAMCloseupView(state);
      } else if (action === 'amContactCloseup') {
        showAMContactCloseup(state);
      } else if (action === 'analysisSummary') {
        showMPMAnalysisSummary(state);
      } else if (action === 'mechReaction') {
        showMechReactionModal(state);
      }
    });
  });

  /* zoom slider */
  const zoomDiv = ctrlDiv._zoomDiv;
  if (zoomDiv) {
    const slider = zoomDiv.querySelector('#zoom-slider');
    const zoomIn = zoomDiv.querySelector('#zoom-in');
    const zoomOut = zoomDiv.querySelector('#zoom-out');

    function setZoom(sliderVal) {
      sliderVal = Math.max(30, Math.min(350, sliderVal));
      const dist = 380 - sliderVal;  // slider↑ = closer
      const dir = camera.position.clone().sub(controls.target).normalize();
      camera.position.copy(controls.target).addScaledVector(dir, dist);
      controls.update();
      slider.value = sliderVal;
    }

    slider.addEventListener('input', () => setZoom(parseInt(slider.value)));
    zoomIn.addEventListener('click', () => setZoom(parseInt(slider.value) + 20));
    zoomOut.addEventListener('click', () => setZoom(parseInt(slider.value) - 20));

    // Sync slider when wheel zoom changes camera distance
    controls.addEventListener('change', () => {
      const dist = camera.position.distanceTo(controls.target);
      slider.value = Math.max(30, Math.min(350, 380 - Math.round(dist)));
    });
  }
}

/* ── Path Only View (interactive 3D popup) ───────────────── */
function showPathOnlyView(renderer, scene, camera, state) {
  if (!state.pathGroup) {
    alert('먼저 Percolating Path를 선택하세요.');
    return;
  }

  const clusters = ((state.data.clusters || {}).clusters) || [];
  const cidx = state.currentClusterIdx;                // highlightCluster 가 적은 화면의 선택 (옛 판: `|| 0` = 늘 0 번)
  const cluster = Number.isInteger(cidx) ? clusters[cidx] : null;
  if (!cluster) {
    alert('먼저 Percolating Path를 선택하세요.');
    return;
  }
  const pathIdx = state.currentPathIdx || 0;
  const allPaths = cluster ? (cluster.paths || (cluster.path ? [cluster.path] : [])) : [];
  const pathData = allPaths[pathIdx];

  if (!pathData || !pathData.ids) {
    alert('경로 데이터가 없습니다.');
    return;
  }

  // Build unwrapped path
  const box = state.data.box;
  const bx = box.x_max - box.x_min, by = box.y_max - box.y_min;
  const rawPts = pathData.ids.map(id => state.idIndex[id]).filter(Boolean);
  const unwrapped = [];
  let offX = 0, offY = 0;
  for (let i = 0; i < rawPts.length; i++) {
    const p = rawPts[i];
    let x = p.x + offX, y = p.y + offY;
    if (i > 0) {
      const prev = unwrapped[i-1];
      const dx = (p.x + offX) - prev.x;
      const dy = (p.y + offY) - prev.z;
      if (Math.abs(dx) > bx * 0.5) { offX -= Math.sign(dx) * bx; x = p.x + offX; }
      if (Math.abs(dy) > by * 0.5) { offY -= Math.sign(dy) * by; y = p.y + offY; }
    }
    unwrapped.push(new THREE.Vector3(x, p.z, y));
  }
  // Path is kept at its original (unwrapped) coordinates so that the bbox,
  // axis labels (X/Y/Z), and SE context cloud all share the same frame.
  // The unwrap above already removes periodic jumps; no extra centering.

  // Create modal with canvas
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  const cat = pathData.category || '';
  const catLabel = cat === 'best' ? 'Best' : cat === 'worst' ? 'Worst' : 'Mean';
  overlay.innerHTML = `
    <div class="path-modal" style="width:700px;max-width:90vw">
      <button class="path-modal-close" onclick="this.closest('.path-modal-overlay').remove()">&times;</button>
      <div style="font-size:14px;font-weight:bold;margin-bottom:8px;text-align:center">Li⁺ Ion Path (${catLabel})</div>
      <div id="path-viewer-container" style="width:100%;height:500px;border-radius:8px;overflow:hidden;background:#f5f5f5"></div>
      <div class="path-modal-info" style="text-align:center;margin-top:10px">
        Cluster #${cidx} | ${cluster.size} SE | τ = ${pathData.tortuosity} | Path: ${pathData.path_length} μm | Z: ${pathData.z_distance} μm
      </div>
      <div class="path-modal-tau-note" style="text-align:center;margin-top:3px;font-size:11px;color:#666">
        τ = 이 경로 하나의 기하 τ (SE 중심을 잇는 길이 ÷ 양 끝 z 거리 · 끝 = 바닥 · 판 띠의 SE — 표의 τ_Dij 와 같은 정의) ·
        수송 tortuosity 아님 · LHS 인계 tortuosity_SE_wall (벽 기준) 과 다른 정의
      </div>
      <div class="path-modal-context" style="display:flex;justify-content:center;align-items:center;gap:12px;margin-top:8px;font-size:13px;color:#444">
        <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer">
          <input type="checkbox" id="path-se-context-toggle" checked> SE context
        </label>
        <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer">
          opacity
          <input type="range" id="path-se-context-opacity" min="0" max="100" value="10" style="width:80px;vertical-align:middle">
          <span id="path-se-context-opacity-val" style="display:inline-block;width:30px;text-align:right">0.10</span>
        </label>
      </div>
      <div class="path-modal-actions">
        <button id="path-screenshot-btn">PNG 다운로드</button>
        <button onclick="this.closest('.path-modal-overlay').remove()">닫기</button>
      </div>
    </div>`;
  document.body.appendChild(overlay);
  overlay.onclick = (e) => { if (e.target === overlay) { cancelAnimationFrame(pathAnimId); overlay.remove(); }};

  // Create separate Three.js scene for path
  const container = document.getElementById('path-viewer-container');
  const r2 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r2.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r2.setSize(container.clientWidth, container.clientHeight);
  r2.setClearColor(0xf5f5f5, 1);
  container.appendChild(r2.domElement);

  const s2 = new THREE.Scene();
  const c2 = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 10000);
  const ctrl2 = new OrbitControls(c2, r2.domElement);
  ctrl2.enableDamping = true;
  ctrl2.dampingFactor = 0.12;
  ctrl2.enableZoom = true;
  ctrl2.zoomSpeed = 1.0;

  s2.add(new THREE.AmbientLight(0xffffff, 0.5));
  const dl = new THREE.DirectionalLight(0xffffff, 0.8);
  dl.position.set(1, 1.5, 1);
  s2.add(dl);

  // Bounding box
  const bw = box.x_max-box.x_min, bh = box.z_max-box.z_min, bd = box.y_max-box.y_min;
  const cx = (box.x_min+box.x_max)/2, cy = (box.z_min+box.z_max)/2, cz = (box.y_min+box.y_max)/2;
  const bbEdges = new THREE.EdgesGeometry(new THREE.BoxGeometry(bw, bh, bd));
  const bbLine = new THREE.LineSegments(bbEdges, new THREE.LineBasicMaterial({color: 0x999999}));
  bbLine.position.set(cx, cy, cz);
  bbLine.userData.isDecoration = true;
  bbLine.userData.isBbox = true;
  s2.add(bbLine);

  // Grid (kept in screenshots — provides spatial reference)
  const grid = new THREE.GridHelper(Math.max(bw,bd)*1.2, 20, 0xcccccc, 0xe0e0e0);
  grid.position.set(cx, box.z_min, cz);
  grid.userData.isDecoration = true;
  grid.userData.isGrid = true;
  s2.add(grid);

  // Translucent SE particles for spatial context (toggleable from modal UI).
  // Drawn before path tubes so the path renders on top with depth.
  // No position offset — path/bbox/axes/SE all share original coordinate frame.
  let seContextMesh = null;
  if (state.seParticles && state.seParticles.length) {
    seContextMesh = createInstancedSpheres(
      state.seParticles, 16, COL.SE, 0.10, true
    );
    if (seContextMesh) {
      seContextMesh.userData.isSEContext = true;
      seContextMesh.renderOrder = -1;
      s2.add(seContextMesh);
    }
  }

  // Path tubes
  for (let j = 0; j < unwrapped.length - 1; j++) {
    const seg = new THREE.TubeGeometry(new THREE.LineCurve3(unwrapped[j], unwrapped[j+1]), 1, 0.6, 6, false);
    s2.add(new THREE.Mesh(seg, new THREE.MeshPhongMaterial({color: COL.PATH, emissive: COL.PATH, emissiveIntensity: 0.5})));
  }
  // Start/end
  const mkS = (pos, color) => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(2, 12, 12), new THREE.MeshPhongMaterial({color}));
    s.position.copy(pos); return s;
  };
  s2.add(mkS(unwrapped[0], 0x22D3EE));
  s2.add(mkS(unwrapped[unwrapped.length-1], 0xF87171));

  // Wire up SE context toggle + opacity slider
  const seToggle = document.getElementById('path-se-context-toggle');
  const seOpaSlider = document.getElementById('path-se-context-opacity');
  const seOpaVal = document.getElementById('path-se-context-opacity-val');
  if (seToggle && seContextMesh) {
    seToggle.addEventListener('change', (e) => {
      seContextMesh.visible = e.target.checked;
    });
  }
  if (seOpaSlider && seContextMesh) {
    seOpaSlider.addEventListener('input', (e) => {
      const o = parseInt(e.target.value, 10) / 100;
      seContextMesh.material.opacity = o;
      seContextMesh.material.needsUpdate = true;
      if (seOpaVal) seOpaVal.textContent = o.toFixed(2);
    });
  }

  // Axis labels
  addAxisLabels(s2, box);

  // Camera
  const maxDim = Math.max(bw, bh, bd);
  c2.position.set(cx + maxDim*1.2, cy + maxDim*0.8, cz + maxDim*1.2);
  ctrl2.target.set(cx, cy, cz);
  ctrl2.update();

  // Zoom slider
  const zoomDiv = document.createElement('div');
  zoomDiv.style.cssText = 'position:absolute;bottom:10px;right:10px;display:flex;gap:4px;align-items:center;background:rgba(22,25,46,.8);padding:4px 8px;border-radius:6px;z-index:10';
  zoomDiv.innerHTML = '<button id="pv-zo" style="background:#555;color:#fff;border:none;border-radius:3px;width:20px;height:20px;cursor:pointer">−</button><input id="pv-zs" type="range" min="30" max="350" value="200" style="width:80px"><button id="pv-zi" style="background:#555;color:#fff;border:none;border-radius:3px;width:20px;height:20px;cursor:pointer">+</button>';
  container.style.position = 'relative';
  container.appendChild(zoomDiv);

  function setZoom2(sliderVal) {
    sliderVal = Math.max(30, Math.min(350, sliderVal));
    const dist = 380 - sliderVal;  // slider↑ = closer
    const dir = c2.position.clone().sub(ctrl2.target).normalize();
    c2.position.copy(ctrl2.target).addScaledVector(dir, dist);
    ctrl2.update();
    document.getElementById('pv-zs').value = sliderVal;
  }
  document.getElementById('pv-zs').addEventListener('input', e => setZoom2(parseInt(e.target.value)));
  document.getElementById('pv-zi').addEventListener('click', () => setZoom2(parseInt(document.getElementById('pv-zs').value) + 20));
  document.getElementById('pv-zo').addEventListener('click', () => setZoom2(parseInt(document.getElementById('pv-zs').value) - 20));

  // Sync slider when wheel zoom changes camera distance
  ctrl2.addEventListener('change', () => {
    const dist = c2.position.distanceTo(ctrl2.target);
    document.getElementById('pv-zs').value = Math.max(30, Math.min(350, 380 - Math.round(dist)));
  });

  // Screenshot — always prompts user with "Save As" dialog.
  // Path screenshot hides only the X/Y/Z axis text labels; bounding box and
  // grid are kept as spatial reference. Background is transparent so the PNG
  // overlays any PPT slide color cleanly.
  document.getElementById('path-screenshot-btn').addEventListener('click', async () => {
    const hidden = [];
    s2.traverse((obj) => {
      if (obj.userData && obj.userData.isAxisLabel && obj.visible) {
        obj.visible = false;
        hidden.push(obj);
      }
    });
    const prevBg = s2.background;
    const prevClear = new THREE.Color();
    r2.getClearColor(prevClear);
    const prevAlpha = r2.getClearAlpha();
    s2.background = null;
    r2.setClearColor(0x000000, 0);
    // 4× supersampled capture (publication-quality PNG)
    const dataUrl = captureHighRes(r2, s2, c2, 4);
    s2.background = prevBg;
    r2.setClearColor(prevClear, prevAlpha);
    hidden.forEach(obj => { obj.visible = true; });
    r2.render(s2, c2);
    const fname = `li_ion_path_${catLabel.toLowerCase()}_tau${pathData.tortuosity}.png`;
    await saveWithDialog(dataUrl, fname, document.getElementById('path-screenshot-btn'),
                         'PNG 다운로드');
  });

  // Animate
  let pathAnimId;
  function animPath() {
    pathAnimId = requestAnimationFrame(animPath);
    ctrl2.update();
    r2.render(s2, c2);
  }
  animPath();

  // Cleanup on close
  overlay.querySelector('.path-modal-close').addEventListener('click', () => {
    cancelAnimationFrame(pathAnimId);
    r2.dispose();
    overlay.remove();
  });
}

/* ── 그림 창 공용 (All Paths View · Force Chain View · 10-07) — 상자 · 맥락 입자 · PNG (투명 · 잘림 없게 맞춤) 를 한 곳에서 ────────────── */

/* 상자 (테두리) · 바닥 격자 · 축 글자를 셀 c ({x0, y0} · 크기 = 상자) 자리에 짓는다 — show = 상자 · 격자 보임 (축 글자는 PNG 에서만 숨김).
 * 반환 {group (장면에 붙이는 것은 부르는 쪽), bbLine, grid} */
function figFrameGroup(box, c, show) {
  const bw = box.x_max - box.x_min, bh = box.z_max - box.z_min, bd = box.y_max - box.y_min;
  const group = new THREE.Group();
  const fx = c.x0 + bw / 2, fy = (box.z_min + box.z_max) / 2, fz = c.y0 + bd / 2;
  const bbLine = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(bw, bh, bd)), new THREE.LineBasicMaterial({ color: 0x999999 }));
  bbLine.position.set(fx, fy, fz);
  bbLine.userData.isBbox = true;
  const grid = new THREE.GridHelper(Math.max(bw, bd) * 1.2, 20, 0xcccccc, 0xe0e0e0);
  grid.position.set(fx, box.z_min, fz);
  grid.userData.isGrid = true;
  bbLine.visible = !!show;
  grid.visible = !!show;
  group.add(bbLine);
  group.add(grid);
  addAxisLabels(group, { x_min: c.x0, x_max: c.x0 + bw, y_min: c.y0, y_max: c.y0 + bd, z_min: box.z_min, z_max: box.z_max });
  return { group, bbLine, grid };
}

/* 맥락 입자 — SE (본래 색 · 흐리게) · AM (상별 색 · 흐리게) · 관보다 먼저 (renderOrder −1) · wrap = 셀 c 안으로 접는다 (관이 입자를 꿴다).
 * 반환 {se (없으면 null), am []} — 장면에 붙이기 · 보임 (켬 ∧ 불투명도 > 0) 은 부르는 쪽 */
function figContextMeshes(state, c, wrap, seOpa, amOpa) {
  const wp = ps => (wrap ? tauPathsWrapParticles(ps || [], c) : (ps || []));
  const se = createInstancedSpheres(wp(state.seParticles), 12, COL.SE, seOpa, true);
  if (se) { se.userData.isSEContext = true; se.renderOrder = -1; }
  const am = [];
  [[state.amPParticles, COL.AM_P], [state.amSParticles, COL.AM_S]].forEach(([ps, cc]) => {
    const m = createInstancedSpheres(wp(ps), 16, cc, Math.max(0.01, amOpa), true);
    if (!m) return;
    m.userData.isAMContext = true;
    m.renderOrder = -1;
    am.push(m);
  });
  return { se, am };
}

/* PNG — 축 글자만 숨기고 투명 배경 · o.scale× (captureHighRes) · o.fit = 찍는 동안만 o.pts (three 좌표 — 상자 꼭짓점 · 그린 점 · 바닥 격자 · 맥락 입자
 * 빼고) 가 NDC ±(1 − o.margin) 안 · 카메라 앞에 들도록 시선 방향으로만 뒤로 (tauPathsFrustumFit) · 찍은 뒤 시점 · far · 배경 · 축 글자를 그대로 되돌린다.
 * 반환 {url, ff (맞춤 결과 · 끄면 null)} */
function figCapturePNG(r2, s2, c2, ctrl2, o) {
  o = o || {};
  const wantFit = !!o.fit;
  const hidden = [];
  s2.traverse(x => { if (x.userData && x.userData.isAxisLabel && x.visible) { x.visible = false; hidden.push(x); } });
  const prevBg = s2.background;
  const prevClear = new THREE.Color();
  r2.getClearColor(prevClear);
  const prevAlpha = r2.getClearAlpha();
  s2.background = null;
  r2.setClearColor(0x000000, 0);
  const cam0 = { pos: c2.position.clone(), far: c2.far };
  let ff = null;
  if (wantFit) {
    const up = c2.up || { x: 0, y: 1, z: 0 };
    ff = tauPathsFrustumFit({ pos: [c2.position.x, c2.position.y, c2.position.z], up: [up.x, up.y, up.z], fov: c2.fov, aspect: c2.aspect, near: c2.near },
                            [ctrl2.target.x, ctrl2.target.y, ctrl2.target.z], o.pts || [], o.margin);
    if (ff.moved) {
      c2.position.set(ff.pos[0], ff.pos[1], ff.pos[2]);
      const farNeed = ff.dist + 2 * (Number(o.maxDim) || 50);
      if (!(c2.far > farNeed)) { c2.far = farNeed; c2.updateProjectionMatrix(); }
      c2.updateMatrixWorld();
    }
  }
  let url;
  try {
    url = captureHighRes(r2, s2, c2, o.scale || 4);
  } finally {
    if (ff && ff.moved) {                                         // 시점을 정확히 되돌린다 (자리 · far)
      c2.position.copy(cam0.pos);
      if (c2.far !== cam0.far) { c2.far = cam0.far; c2.updateProjectionMatrix(); }
      c2.updateMatrixWorld();
    }
    s2.background = prevBg;
    r2.setClearColor(prevClear, prevAlpha);
    hidden.forEach(x => { x.visible = true; });
    r2.render(s2, c2);
  }
  return { url, ff };
}

/* PNG 안내 줄 — 맞춤 끔 · 물러나 찍음 (몇 배) · 그대로 */
function figPngNote(fitOn, ff) {
  if (!fitOn) return 'PNG = 화면 시점 그대로 (잘림 없게 맞춤 끔 — 화면 밖 내용은 잘린다)';
  if (ff && ff.moved) return 'PNG = 잘림 없게 화면 시점보다 ' + (ff.dist / Math.max(1e-9, ff.dist0)).toFixed(2) + ' 배 멀리서 찍음 (화면 시점은 그대로)';
  return 'PNG = 화면 시점 그대로 (상자 · 그린 내용이 다 화면 안)';
}

/* ── All Paths View — Tortuosity 후보 경로 여럿을 그린 그림 창 (2026-10-07 · 같은 날 2판) ─────────────────────────────────────
 * 처음 값 = 메인 View Mode "Tortuosity 후보 경로 (여럿)" 의 지금 값 (범위 · τ 작은 N · SE / AM 불투명도 · 관 굵기 · 끝점 — 없으면 기본) ·
 * 시점 = 메인 화면의 시점 (있으면).  ★ 창 상태 (ws) 는 창 안에서만 — 메인 옵션 객체를 고치지 않는다 (없는 범위여도 창 안에서만 모든 관통 클러스터).
 * 창 조작: 범위 · 경로 수 · 고르기 (τ 작은 순 / 무작위) · ↻ 갱신 (다른 경로 — 창을 다시 열지 않고 그 자리에서) · 주기 경계 · SE · AM 맥락 ·
 *   상자 · 바닥 격자 · 끝점 · 컬러바 넣기 · PNG 잘림 없게 맞춤.  고르기가 바뀌면 함께 바뀐다: 머리 수 · 정보 줄 · 관 · 셀 · 컬러바 스펙 · 합성 PNG ·
 *   PNG 이름 (무작위 = _rand<seed> — 이어 받아도 덮어쓰지 않게).
 * 주기 경계 (1저자 "png 다운로드 할때는 박스 안에서 모두"): 'cell' (기본) = 경로마다 이어 그린 뒤 단위 셀 자리를 옮겨 (tauPathsCellFit) 경로가
 *   셀에 담기게 · 그래도 넘는 곳은 면에서 잘라 반대 면 (tauPathsFoldPieces) · 상자 · 격자 · 축 글자 · 맥락 입자 (셀 안으로 접음) = 그 셀 · 시점도
 *   같은 만큼 옮겨 상자가 창에서 제자리 · 'fold' = 원래 셀 · 면에서 정확히 자름 (반 토막이 상자 밖으로 나오지 않는다) · 'unwrap' = 옛 "주기 펼침"
 *   (상자 밖 허용).  길이 · τ = 저장값 (그림만 다르다).
 * PNG 다운로드 = 투명 · 4× · 축 글자만 숨김 (상자 · 격자는 켬이면 남는다 — Path Only View 와 같다) · "PNG 잘림 없게 맞춤" (기본 켬) = 찍기 전에
 *   상자 꼭짓점 · 경로 점 · 끝점 (바닥 격자 · 맥락 입자는 빼고) 이 화면 밖이면 시선 방향으로 뒤로 물러나 찍고 (tauPathsFrustumFit) 시점을 그대로
 *   되돌린다 · 컬러바 넣기 = 기본 끔 (랩 원칙: 범례 · 주석은 그림 밖 — docs/report_making_principles.md §2) · 컬러바 PNG = 따로 (exportColorbarPNG). */
function showTauPathsView(state) {
  const opt = tauPathsOpt(state);                                // 읽기만 — 창은 메인 옵션을 고치지 않는다
  const data = state.data || {};
  const clusters = ((data.clusters || {}).clusters) || [];
  const box = data.box || {};
  const idIndex = state.idIndex || {};
  const VD = TAUP_VIEW_DEF;
  const top0 = Math.max(0, Math.round(Number(opt.top) || 0));
  const ws = { scope: opt.scope == null ? 'all' : String(opt.scope), n: top0, mode: 'tau', seed: 1, bound: 'cell', fit: true, frame: true,
               ends: !!opt.ends, seOn: true, seOpa: Math.max(0, Math.min(1, Number(opt.seOpacity) || 0)),
               amOn: Number(opt.amOpacity) > 0, amOpa: Math.max(0, Math.min(1, Number(opt.amOpacity) || 0)) };
  let col = tauPathsViewCol(clusters, ws);
  if (!col.paths.length) {
    alert('저장된 후보 경로가 없습니다 — 관통 클러스터와 se_clusters.json 의 경로 (접촉 분석 단계 산출물) 가 필요합니다.');
    return;
  }
  ws.scope = col.scope;
  const bw = box.x_max - box.x_min, bh = box.z_max - box.z_min, bd = box.y_max - box.y_min;
  const cell0 = { x0: Number(box.x_min) || 0, y0: Number(box.y_min) || 0, Lx: bw, Ly: bd };
  let fit = null;
  const cellFor = () => {                                         // 그릴 셀 — 'cell' = 고른 경로에 맞춘 셀 · 그 밖 = 원래 셀
    if (ws.bound !== 'cell') { fit = null; return cell0; }
    fit = tauPathsCellFit(col.paths.map(p => tauPathPieces(p.ids, idIndex, box, true).pieces), box);
    return { x0: fit.x0, y0: fit.y0, Lx: bw, Ly: bd };
  };
  cellFor();
  const f2 = v => Number(v).toFixed(2);
  const pct = v => Math.round(Math.max(0, Math.min(1, Number(v))) * 100);
  const sel = (id, cur, opts) => '<select id="' + id + '" style="font-size:12px">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('')
    + '</select>';
  const scopes = [['all', '모든 관통 클러스터']].concat((col.percClusters || []).map(c =>
    [String(c.ci), '클러스터 #' + c.ci + ' (' + c.size + ' SE · ' + c.n + ' 경로)']));
  const ns = VD.ns.indexOf(top0) >= 0 ? VD.ns : [top0].concat(VD.ns);
  const titleOf = c => 'Tortuosity 후보 경로 — ' + c.paths.length + ' 개 (τ 색)';
  const lab = 'display:inline-flex;align-items:center;gap:4px';
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:820px;max-width:94vw">
      <button class="path-modal-close">&times;</button>
      <div id="taup-m-title" style="font-size:14px;font-weight:bold;margin-bottom:8px;text-align:center">${titleOf(col)}</div>
      <div id="taup-viewer-container" style="width:100%;height:520px;border-radius:8px;overflow:hidden;background:#f5f5f5;position:relative"></div>
      <div class="path-modal-pick" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:8px;font-size:12.5px;color:#444">
        <label style="${lab}">범위 ${sel('taup-m-scope', ws.scope, scopes)}</label>
        <label style="${lab}">경로 수 ${sel('taup-m-n', ws.n, ns.map(n => [n, n ? n + ' 개' : '전부']))}</label>
        <label style="${lab}" title="τ 작은 순 = 범위에서 τ 가 작은 것부터 (금색 = 범위의 가장 작은 τ) · 무작위 = seed 로 고정한 무작위 집합 (금색 = 이 그림 안에서 가장 작은 τ)">고르기 ${sel('taup-m-pick', ws.mode, [['tau', 'τ 작은 순'], ['rand', '무작위']])}</label>
        <button id="taup-m-refresh" title="창을 다시 열지 않고 같은 범위 · 같은 경로 수에서 다른 무작위 집합 (seed 를 올린다 · PNG 이름에 seed — 이어 받아도 덮어쓰지 않는다)">↻ 갱신 (다른 경로)</button>
      </div>
      <div id="taup-m-info" class="path-modal-info" style="text-align:center;margin-top:6px">${tauPathsViewInfoHtml(col, { bound: ws.bound, fit })}</div>
      <div class="path-modal-tau-note" style="text-align:center;margin-top:3px;font-size:11px;color:#666">${TAUP_DEF_TXT}</div>
      <div style="text-align:center;margin-top:2px;font-size:11px;color:#666">${TAUP_SAMPLE_TXT}</div>
      <div class="path-modal-context" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:8px;font-size:12.5px;color:#444">
        <label style="${lab}"><input type="checkbox" id="taup-m-se" checked> SE context</label>
        <input type="range" id="taup-m-se-op" min="0" max="100" value="${pct(ws.seOpa)}" style="width:70px">
        <span id="taup-m-se-op-val" style="display:inline-block;width:30px">${f2(ws.seOpa)}</span>
        <label style="${lab}"><input type="checkbox" id="taup-m-am"${ws.amOn ? ' checked' : ''}> AM</label>
        <input type="range" id="taup-m-am-op" min="0" max="100" value="${pct(ws.amOpa)}" style="width:70px">
        <span id="taup-m-am-op-val" style="display:inline-block;width:30px">${f2(ws.amOpa)}</span>
        <label style="${lab}"><input type="checkbox" id="taup-m-frame" checked> 상자 · 바닥 격자</label>
        <label style="${lab}"><input type="checkbox" id="taup-m-ends"${ws.ends ? ' checked' : ''}> 끝점</label>
      </div>
      <div class="path-modal-context" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:6px;font-size:12.5px;color:#444">
        <label style="${lab}" title="셀 옮김 (기본) = 경로마다 이어 그린 뒤 x·y 주기 단위 셀 자리를 경로에 맞춰 옮겨 상자 안에 담는다 (같은 침대 · 같은 크기 — 주기 경계라 동등 · 셀보다 넓은 경로는 면에서 잘라 반대 면) · 원래 셀 = 넘는 홉을 면에서 정확히 잘라 반대 면 · 이어 그림 = 옛 주기 펼침 (상자 밖 허용)">주기 경계 ${sel('taup-m-bound', ws.bound, VD.bounds)}</label>
        <label style="${lab}" title="켬 (기본) = PNG 를 찍는 동안만 카메라를 시선 방향으로 뒤로 물려 상자 꼭짓점 · 경로 · 끝점이 다 들어가게 (바닥 격자 · 맥락 입자는 빼고 셈 · 찍은 뒤 화면 시점 그대로) · 끔 = 화면 시점 그대로 찍는다"><input type="checkbox" id="taup-m-fit" checked> PNG 잘림 없게 맞춤</label>
        <label style="${lab}" title="기본 끔 — 랩 원칙 (docs/report_making_principles.md §2): 범례 · 주석은 그림 밖에 두고 편집 가능하게.  컬러바는 '컬러바 PNG' 로 따로 받아 슬라이드에서 붙인다.  켜면 그림 오른쪽에 세로 컬러바를 넣은 한 장"><input type="checkbox" id="taup-m-cbar-in"> 컬러바 넣기</label>
      </div>
      <div style="text-align:center;margin-top:3px;font-size:10.5px;color:#888">범례는 그림 밖 (랩 원칙) — 기본 PNG = 경로 그림만 (투명 · 4×) · 컬러바 PNG 따로 · '컬러바 넣기' 를 켜면 한 장으로</div>
      <div class="path-modal-actions">
        <button id="taup-png-btn">PNG 다운로드</button>
        <button id="taup-cbar-btn">컬러바 PNG</button>
        <button class="taup-close">닫기</button>
      </div>
      <div id="taup-m-png-note" style="text-align:center;margin-top:3px;font-size:10.5px;color:#888"></div>
    </div>`;
  document.body.appendChild(overlay);

  const el = id => document.getElementById(id);
  const container = el('taup-viewer-container');
  const r2 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r2.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r2.setSize(container.clientWidth, container.clientHeight);
  r2.setClearColor(0xf5f5f5, 1);
  container.appendChild(r2.domElement);
  const s2 = new THREE.Scene();
  const c2 = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 10000);
  const ctrl2 = new OrbitControls(c2, r2.domElement);
  ctrl2.enableDamping = true;
  ctrl2.dampingFactor = 0.12;
  s2.add(new THREE.AmbientLight(0xffffff, 0.55));
  const dl = new THREE.DirectionalLight(0xffffff, 0.8);
  dl.position.set(1, 1.5, 1);
  s2.add(dl);
  const maxDim = Math.max(bw, bh, bd) || 50;

  // 시점 — 원래 셀 기준 (메인 화면의 시점 · 없으면 Path Only View 와 같은 기본) · 그린 셀을 옮기면 같은 만큼 옮긴다 (place)
  {
    const cx = (box.x_min + box.x_max) / 2, cy = (box.z_min + box.z_max) / 2, cz = (box.y_min + box.y_max) / 2;
    if (state.camera && state.controls && state.camera.position && state.controls.target) {
      c2.position.copy(state.camera.position);
      ctrl2.target.copy(state.controls.target);
    } else {
      c2.position.set(cx + maxDim * 1.2, cy + maxDim * 0.8, cz + maxDim * 1.2);
      ctrl2.target.set(cx, cy, cz);
    }
    ctrl2.update();
  }

  const dispose3 = g => {
    if (!g) return;
    g.traverse(o => {
      if (o.isInstancedMesh && o.dispose) o.dispose();
      if (o.geometry && o.geometry.dispose) o.geometry.dispose();
      if (o.material) {
        if (o.material.map && o.material.map.dispose) o.material.map.dispose();
        if (o.material.dispose) o.material.dispose();
      }
    });
  };

  // 상자 · 바닥 격자 · 축 글자 = 그린 셀 (Path Only View 와 같은 모양 · PNG 에 남는다 · 체크박스로 끔 — 축 글자는 PNG 에서만 숨김 · figFrameGroup)
  let cell = null, frame = null, bbLine = null, grid = null;
  const buildFrame = c => {
    if (frame) { s2.remove(frame); dispose3(frame); }
    const f = figFrameGroup(box, c, ws.frame);
    frame = f.group;
    bbLine = f.bbLine;
    grid = f.grid;
    s2.add(frame);
  };

  // 맥락 입자 — 'cell' · 'fold' = 그린 셀 안으로 접는다 (관이 입자를 꿴다 · figContextMeshes)
  let ctxKey = null, seCtx = null, amCtx = [];
  const seOn = () => { if (seCtx) seCtx.visible = ws.seOn && ws.seOpa > 0; };     // 보임 = 체크박스 켬 ∧ 불투명도 > 0
  const amOn = () => { amCtx.forEach(m => { m.visible = ws.amOn && ws.amOpa > 0; }); };
  const buildCtx = (c, wrap) => {
    const key = wrap ? c.x0 + ',' + c.y0 : 'raw';
    if (key === ctxKey) return;
    ctxKey = key;
    if (seCtx) { s2.remove(seCtx); dispose3(seCtx); seCtx = null; }
    amCtx.forEach(m => { s2.remove(m); dispose3(m); });
    const cm = figContextMeshes(state, c, wrap, ws.seOpa, ws.amOpa);
    seCtx = cm.se;
    amCtx = cm.am;
    if (seCtx) s2.add(seCtx);
    amCtx.forEach(m => s2.add(m));
    seOn();
    amOn();
  };

  // 셀 자리 · 맥락 입자 · 시점 (셀을 옮긴 만큼 — 상자가 창에서 제자리 · data (x, y) → three (x, z))
  const place = (nc, wrap) => {
    const prev = cell || cell0;
    const dx = nc.x0 - prev.x0, dy = nc.y0 - prev.y0;
    const first = !frame;
    cell = nc;
    if (first || dx !== 0 || dy !== 0) buildFrame(nc);
    buildCtx(nc, wrap);
    if (dx !== 0 || dy !== 0) {
      c2.position.x += dx; c2.position.z += dy;
      ctrl2.target.x += dx; ctrl2.target.z += dy;
      ctrl2.update();
    }
  };

  // 관 — 메인과 같은 묶음 짓기 (주기 경계 · 끝점 · 고르기가 바뀌면 다시 짓는다)
  let built = null;
  const buildPaths = () => {
    if (built) { s2.remove(built.group); dispose3(built.group); }
    built = buildTauPathsGroup(col, idIndex, box, { width: opt.width, ends: ws.ends, unwrap: ws.bound === 'unwrap',
                                                    cell: ws.bound === 'unwrap' ? null : cell });
    s2.add(built.group);
  };
  const setText = () => {
    const t = el('taup-m-title'); if (t) t.textContent = titleOf(col);
    const i = el('taup-m-info'); if (i) i.innerHTML = tauPathsViewInfoHtml(col, { bound: ws.bound, fit, st: built ? built.st : null });
  };
  const layout = () => {
    place(cellFor(), ws.bound !== 'unwrap');
    buildPaths();
    setText();
    const nt = el('taup-m-png-note'); if (nt) nt.textContent = '';  // 지난 PNG 안내는 지난 그림의 것 — 그림이 바뀌면 지운다
  };
  const reselect = () => {                                        // 고르기가 바뀜 — 창을 다시 열지 않고 그 자리에서 (머리 · 정보 줄 · 관 · 셀 함께)
    const c = tauPathsViewCol(clusters, ws);
    if (!c.paths.length) return;
    col = c;
    ws.scope = col.scope;
    const sc = el('taup-m-scope'); if (sc && sc.value !== col.scope) sc.value = col.scope;
    layout();
  };
  layout();

  // 조작
  const on = (id, ev, fn) => { const x = el(id); if (x) x.addEventListener(ev, () => fn(x)); };
  on('taup-m-scope', 'change', x => { ws.scope = String(x.value || 'all'); reselect(); });
  on('taup-m-n', 'change', x => { ws.n = Math.max(0, Math.round(Number(x.value) || 0)); reselect(); });
  on('taup-m-pick', 'change', x => { ws.mode = x.value === 'rand' ? 'rand' : 'tau'; reselect(); });
  on('taup-m-refresh', 'click', () => {                           // τ 작은 순에서 누르면 무작위로 · 지금 보이는 집합과 다른 첫 seed
    const full = tauPathsCollect(clusters, { scope: col.scope, top: 0 });
    ws.seed = tauPathsRefreshSeed(full.paths, ws.n, ws.seed, col.paths).seed;
    ws.mode = 'rand';
    const pk = el('taup-m-pick'); if (pk) pk.value = 'rand';
    reselect();
  });
  on('taup-m-bound', 'change', x => { ws.bound = VD.bounds.some(b => b[0] === x.value) ? x.value : 'cell'; layout(); });
  on('taup-m-se', 'change', x => { ws.seOn = !!x.checked; seOn(); });
  on('taup-m-se-op', 'input', x => {
    ws.seOpa = Math.max(0, Math.min(1, Number(x.value) / 100));
    if (seCtx) { seCtx.material.opacity = ws.seOpa; seCtx.material.needsUpdate = true; }
    const v = el('taup-m-se-op-val'); if (v) v.textContent = ws.seOpa.toFixed(2);
    seOn();
  });
  on('taup-m-am', 'change', x => { ws.amOn = !!x.checked; amOn(); });
  on('taup-m-am-op', 'input', x => {
    ws.amOpa = Math.max(0, Math.min(1, Number(x.value) / 100));
    amCtx.forEach(m => { m.material.opacity = Math.max(0.01, ws.amOpa); m.material.needsUpdate = true; });
    const v = el('taup-m-am-op-val'); if (v) v.textContent = ws.amOpa.toFixed(2);
    amOn();
  });
  on('taup-m-frame', 'change', x => { ws.frame = !!x.checked; if (bbLine) bbLine.visible = ws.frame; if (grid) grid.visible = ws.frame; });
  on('taup-m-ends', 'change', x => { ws.ends = !!x.checked; buildPaths(); setText(); });
  on('taup-m-fit', 'change', x => { ws.fit = !!x.checked; });

  // PNG 다운로드 — 축 글자만 숨기고 투명 배경 4× (Path Only View 와 같은 절차) · 잘림 없게 맞춤 (찍는 동안만) · 컬러바 넣기면 합성본
  const fitPoints = () => {                                       // three 좌표 — 상자 꼭짓점 (보일 때) · 경로 점 · 끝점 (바닥 격자 · 맥락 입자는 빼고)
    const pts = [];
    if (bbLine && bbLine.visible && cell) {
      [cell.x0, cell.x0 + bw].forEach(x => [box.z_min, box.z_max].forEach(z => [cell.y0, cell.y0 + bd].forEach(y => pts.push([x, z, y]))));
    }
    (built ? built.pts : []).forEach(q => pts.push([q[0], q[2], q[1]]));
    return pts;
  };
  const pngBtn = el('taup-png-btn');
  if (pngBtn) pngBtn.addEventListener('click', async () => {
    const cap = figCapturePNG(r2, s2, c2, ctrl2, { fit: ws.fit, pts: fitPoints(), margin: VD.margin, maxDim, scale: 4 });
    let url = cap.url;
    const note = el('taup-m-png-note');
    if (note) note.textContent = figPngNote(ws.fit, cap.ff);
    const cbIn = el('taup-m-cbar-in');
    if (cbIn && cbIn.checked) url = await tauPathsCompositePNG(url, tauPathsColorbarSpec(col));
    await saveWithDialog(url, tauPathsPngName(col), pngBtn, 'PNG 다운로드');
  });
  on('taup-cbar-btn', 'click', () => exportColorbarPNG(tauPathsColorbarSpec(col), 'colorbar_tau_paths.png'));

  let animId;
  const anim = () => { animId = requestAnimationFrame(anim); ctrl2.update(); r2.render(s2, c2); };
  anim();
  const close = () => { cancelAnimationFrame(animId); dispose3(s2); r2.dispose(); overlay.remove(); };
  overlay.onclick = (e) => { if (e.target === overlay) close(); };
  [overlay.querySelector('.path-modal-close'), overlay.querySelector('.taup-close')].forEach(x => { if (x) x.addEventListener('click', close); });
}

/* ── Force Chain View — force chain 만 그린 그림 창 (2026-10-07) ──────────────────────────────────────────────────────
 * 처음 값 = 메인 Force Chain 옵션 (색 · 수 · 묶음 · 굵기 — 없으면 기본) · 시점 = 메인 화면 시점 (있으면).  ★ 창 상태 (ws) 는 창 안에서만 — 메인 옵션을 고치지 않는다.
 * 창 조작: 색 (접촉 쌍 · 힘) · 수 · 묶음 끄기 · SE · AM 맥락 (불투명도) · 상자 · 바닥 격자 · PNG 잘림 없게 맞춤 (기본 켬) · 범례 넣기 (기본 끔).
 * 관 = 원래 셀 안 (주기 경계를 넘는 접촉 = 면에서 잘라 반대 면 · fcSegments) · 맥락 입자도 셀 안으로 접는다 (figContextMeshes) · PNG = 투명 · 4× · 축 글자 숨김 ·
 * 잘림 없게 맞춤 (figCapturePNG — 상자 꼭짓점 · 보이는 관 양 끝) · 범례 PNG = 따로 (fcLegendPNG) · 범례 넣기 = 합성 (fcCompositePNG — 랩 원칙: 기본은 범례 밖).
 * ⚠ fn 은 상대 크기로만 (Force Chain 머리 주석 — 화면 · PNG 에 절대값 · 단위 없음). */
async function showForceChainView(state) {
  if (!state._fcData) {
    try { state._fcData = await fcLoad(state); } catch (e) { console.warn('Force chain data not available:', e); state._fcData = []; }
  }
  const mopt = fcOpt(state);                                     // 읽기만 — 창은 메인 옵션을 고치지 않는다
  const box = (state.data || {}).box || {};
  const ws = { color: mopt.color === 'force' ? 'force' : 'group', n: mopt.n, show: Object.assign({}, mopt.show), width: mopt.width,
               fit: true, frame: true, legendIn: false, seOn: true, seOpa: 0.08, amOn: true, amOpa: 0.12 };
  let sel = fcSelect(state._fcData, ws.n);
  if (!sel.drawn.length) {
    alert('Force chain 자료가 없습니다 — force_chains.json (접촉 분석 단계 산출물) 이 필요합니다.');
    return;
  }
  let stats = fcStats(sel.drawn), sg = fcSegments(sel.drawn, box);
  const bw = box.x_max - box.x_min, bh = box.z_max - box.z_min, bd = box.y_max - box.y_min;
  const cell0 = { x0: Number(box.x_min) || 0, y0: Number(box.y_min) || 0, Lx: bw, Ly: bd };
  const f2 = v => Number(v).toFixed(2);
  const pct = v => Math.round(Math.max(0, Math.min(1, Number(v))) * 100);
  const lab = 'display:inline-flex;align-items:center;gap:4px';
  const selHtml = (id, cur, opts) => '<select id="' + id + '" style="font-size:12px">'
    + opts.map(o => '<option value="' + o[0] + '"' + (String(o[0]) === String(cur) ? ' selected' : '') + '>' + o[1] + '</option>').join('') + '</select>';
  const titleOf = () => 'Force Chain — ' + sel.drawn.length + ' 개 (상위 10 % 접촉 중 가장 센 순 · 색 = ' + (ws.color === 'force' ? '상대 힘' : '접촉 쌍') + ')';
  const gChecks = FC_DEF.groups.filter(g => g[0] !== 'other' || stats.groups[3].n > 0).map(g => '<label style="' + lab + '"><input type="checkbox" id="fcv-show-'
    + g[0] + '"' + (ws.show[g[0]] !== false ? ' checked' : '') + '> <span style="display:inline-block;width:14px;height:4px;border-radius:2px;background:#'
    + g[2].toString(16).padStart(6, '0') + '"></span> ' + g[1] + '</label>').join('');
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:820px;max-width:94vw">
      <button class="path-modal-close">&times;</button>
      <div id="fcv-title" style="font-size:14px;font-weight:bold;margin-bottom:8px;text-align:center">${titleOf()}</div>
      <div id="fcv-container" style="width:100%;height:520px;border-radius:8px;overflow:hidden;background:#f5f5f5;position:relative"></div>
      <div class="path-modal-pick" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:8px;font-size:12.5px;color:#444">
        <label style="${lab}">색 ${selHtml('fcv-color', ws.color, [['group', '접촉 쌍'], ['force', '힘 (상대)']])}</label>
        <label style="${lab}">수 ${selHtml('fcv-n', ws.n, FC_DEF.ns.map(n => [n, n ? n + ' 개' : '전부']))}</label>
        ${gChecks}
      </div>
      <div id="fcv-info" class="path-modal-info" style="text-align:center;margin-top:6px">${fcLegendHtml(stats, sel, ws, { nWrap: sg.nWrap, nCut: sg.nCut }, true)}</div>
      <div class="path-modal-context" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:8px;font-size:12.5px;color:#444">
        <label style="${lab}"><input type="checkbox" id="fcv-se" checked> SE context</label>
        <input type="range" id="fcv-se-op" min="0" max="100" value="${pct(ws.seOpa)}" style="width:70px">
        <span id="fcv-se-op-val" style="display:inline-block;width:30px">${f2(ws.seOpa)}</span>
        <label style="${lab}"><input type="checkbox" id="fcv-am" checked> AM</label>
        <input type="range" id="fcv-am-op" min="0" max="100" value="${pct(ws.amOpa)}" style="width:70px">
        <span id="fcv-am-op-val" style="display:inline-block;width:30px">${f2(ws.amOpa)}</span>
        <label style="${lab}"><input type="checkbox" id="fcv-frame" checked> 상자 · 바닥 격자</label>
      </div>
      <div class="path-modal-context" style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin-top:6px;font-size:12.5px;color:#444">
        <label style="${lab}" title="모든 관의 반지름에 곱한다 (0.5–3×) — 상대 힘 축 (5–95 백분위) 은 그대로">관 굵기</label>
        <input type="range" id="fcv-width" min="50" max="300" step="10" value="${Math.round(Number(ws.width) * 100)}" style="width:80px">
        <span id="fcv-width-val" style="display:inline-block;width:34px">${Number(ws.width).toFixed(1)}×</span>
        <label style="${lab}" title="켬 (기본) = PNG 를 찍는 동안만 카메라를 시선 방향으로 뒤로 물려 상자 꼭짓점 · 보이는 관이 다 들어가게 (바닥 격자 · 맥락 입자는 빼고 셈 · 찍은 뒤 화면 시점 그대로) · 끔 = 화면 시점 그대로 찍는다"><input type="checkbox" id="fcv-fit" checked> PNG 잘림 없게 맞춤</label>
        <label style="${lab}" title="기본 끔 — 랩 원칙 (docs/report_making_principles.md §2): 범례 · 주석은 그림 밖에 두고 편집 가능하게.  범례는 '범례 PNG' 로 따로 받아 슬라이드에서 붙인다.  켜면 그림 오른쪽에 범례를 넣은 한 장"><input type="checkbox" id="fcv-legend-in"> 범례 넣기</label>
      </div>
      <div style="text-align:center;margin-top:3px;font-size:10.5px;color:#888">범례는 그림 밖 (랩 원칙) — 기본 PNG = force chain 그림만 (투명 · 4×) · 범례 PNG 따로 · '범례 넣기' 를 켜면 한 장으로</div>
      <div class="path-modal-actions">
        <button id="fcv-png-btn">PNG 다운로드</button>
        <button id="fcv-legend-btn">범례 PNG</button>
        <button class="fcv-close">닫기</button>
      </div>
      <div id="fcv-png-note" style="text-align:center;margin-top:3px;font-size:10.5px;color:#888"></div>
    </div>`;
  document.body.appendChild(overlay);

  const el = id => document.getElementById(id);
  const container = el('fcv-container');
  const r2 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r2.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r2.setSize(container.clientWidth, container.clientHeight);
  r2.setClearColor(0xf5f5f5, 1);
  container.appendChild(r2.domElement);
  const s2 = new THREE.Scene();
  const c2 = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 10000);
  const ctrl2 = new OrbitControls(c2, r2.domElement);
  ctrl2.enableDamping = true;
  ctrl2.dampingFactor = 0.12;
  s2.add(new THREE.AmbientLight(0xffffff, 0.55));
  const dl = new THREE.DirectionalLight(0xffffff, 0.8);
  dl.position.set(1, 1.5, 1);
  s2.add(dl);
  const maxDim = Math.max(bw, bh, bd) || 50;
  {                                                               // 시점 — 메인 화면의 시점 (있으면) · 없으면 Path Only View 와 같은 기본
    const cx = (box.x_min + box.x_max) / 2, cy = (box.z_min + box.z_max) / 2, cz = (box.y_min + box.y_max) / 2;
    if (state.camera && state.controls && state.camera.position && state.controls.target) {
      c2.position.copy(state.camera.position);
      ctrl2.target.copy(state.controls.target);
    } else {
      c2.position.set(cx + maxDim * 1.2, cy + maxDim * 0.8, cz + maxDim * 1.2);
      ctrl2.target.set(cx, cy, cz);
    }
    ctrl2.update();
  }
  const dispose3 = g => {
    if (!g) return;
    g.traverse(o => {
      if (o.isInstancedMesh && o.dispose) o.dispose();
      if (o.geometry && o.geometry.dispose) o.geometry.dispose();
      if (o.material) {
        if (o.material.map && o.material.map.dispose) o.material.map.dispose();
        if (o.material.dispose) o.material.dispose();
      }
    });
  };

  // 상자 · 바닥 격자 · 축 글자 (원래 셀) · 맥락 입자 (셀 안으로 접음) · 관
  const fr = figFrameGroup(box, cell0, ws.frame);
  s2.add(fr.group);
  const cm = figContextMeshes(state, cell0, true, ws.seOpa, ws.amOpa);
  if (cm.se) s2.add(cm.se);
  cm.am.forEach(m => s2.add(m));
  const seOn = () => { if (cm.se) cm.se.visible = ws.seOn && ws.seOpa > 0; };      // 보임 = 체크박스 켬 ∧ 불투명도 > 0
  const amOn = () => { cm.am.forEach(m => { m.visible = ws.amOn && ws.amOpa > 0; }); };
  seOn();
  amOn();
  let built = null;
  const buildChains = () => {
    if (built) { s2.remove(built.group); dispose3(built.group); }
    built = buildForceChainGroup(sg, sel.drawn, stats, box, { color: ws.color, width: ws.width, show: ws.show });
    s2.add(built.group);
  };
  const setText = () => {
    const t = el('fcv-title'); if (t) t.textContent = titleOf();
    const i = el('fcv-info'); if (i) i.innerHTML = fcLegendHtml(stats, sel, ws, { nWrap: sg.nWrap, nCut: sg.nCut }, true);
    const nt = el('fcv-png-note'); if (nt) nt.textContent = '';    // 지난 PNG 안내는 지난 그림의 것
  };
  const reselect = () => { sel = fcSelect(state._fcData, ws.n); stats = fcStats(sel.drawn); sg = fcSegments(sel.drawn, box); buildChains(); setText(); };
  buildChains();
  setText();

  // 조작
  const on = (id, ev, fn) => { const x = el(id); if (x) x.addEventListener(ev, () => fn(x)); };
  on('fcv-color', 'change', x => { ws.color = x.value === 'force' ? 'force' : 'group'; buildChains(); setText(); });
  on('fcv-n', 'change', x => { ws.n = Math.max(0, Math.round(Number(x.value) || 0)); reselect(); });
  FC_DEF.groups.forEach(g => on('fcv-show-' + g[0], 'change', x => {
    ws.show[g[0]] = !!x.checked;
    if (built) built.group.traverse(m => { if (m.isInstancedMesh && m.userData.group === g[0]) m.visible = !!x.checked; });
  }));
  on('fcv-se', 'change', x => { ws.seOn = !!x.checked; seOn(); });
  on('fcv-se-op', 'input', x => {
    ws.seOpa = Math.max(0, Math.min(1, Number(x.value) / 100));
    if (cm.se) { cm.se.material.opacity = ws.seOpa; cm.se.material.needsUpdate = true; }
    const v = el('fcv-se-op-val'); if (v) v.textContent = ws.seOpa.toFixed(2);
    seOn();
  });
  on('fcv-am', 'change', x => { ws.amOn = !!x.checked; amOn(); });
  on('fcv-am-op', 'input', x => {
    ws.amOpa = Math.max(0, Math.min(1, Number(x.value) / 100));
    cm.am.forEach(m => { m.material.opacity = Math.max(0.01, ws.amOpa); m.material.needsUpdate = true; });
    const v = el('fcv-am-op-val'); if (v) v.textContent = ws.amOpa.toFixed(2);
    amOn();
  });
  on('fcv-frame', 'change', x => { ws.frame = !!x.checked; fr.bbLine.visible = ws.frame; fr.grid.visible = ws.frame; });
  on('fcv-width', 'input', x => {
    ws.width = Math.max(0.5, Math.min(3, Number(x.value) / 100));
    const v = el('fcv-width-val'); if (v) v.textContent = ws.width.toFixed(1) + '×';
    buildChains();
  });
  on('fcv-fit', 'change', x => { ws.fit = !!x.checked; });
  on('fcv-legend-in', 'change', x => { ws.legendIn = !!x.checked; });

  // PNG 다운로드 — 투명 4× · 축 글자 숨김 · 잘림 없게 맞춤 (상자 꼭짓점 · 보이는 관 양 끝 — 바닥 격자 · 맥락 입자 빼고) · 범례 넣기면 합성본
  const fitPoints = () => {
    const pts = [];
    if (fr.bbLine.visible) {
      [cell0.x0, cell0.x0 + bw].forEach(x => [box.z_min, box.z_max].forEach(z => [cell0.y0, cell0.y0 + bd].forEach(y => pts.push([x, z, y]))));
    }
    FC_DEF.groups.forEach(g => { if (ws.show[g[0]] !== false) ((built && built.pts[g[0]]) || []).forEach(q => pts.push([q[0], q[2], q[1]])); });
    return pts;
  };
  const pngBtn = el('fcv-png-btn');
  if (pngBtn) pngBtn.addEventListener('click', async () => {
    const cap = figCapturePNG(r2, s2, c2, ctrl2, { fit: ws.fit, pts: fitPoints(), margin: TAUP_VIEW_DEF.margin, maxDim, scale: 4 });
    let url = cap.url;
    const note = el('fcv-png-note'); if (note) note.textContent = figPngNote(ws.fit, cap.ff);
    if (ws.legendIn) url = await fcCompositePNG(url, fcLegendSpec(stats, sel, ws));
    await saveWithDialog(url, fcPngName(stats, sel, ws), pngBtn, 'PNG 다운로드');
  });
  on('fcv-legend-btn', 'click', () => fcLegendPNG(fcLegendSpec(stats, sel, ws), 'legend_force_chains.png'));

  let animId;
  const anim = () => { animId = requestAnimationFrame(anim); ctrl2.update(); r2.render(s2, c2); };
  anim();
  const close = () => { cancelAnimationFrame(animId); dispose3(s2); r2.dispose(); overlay.remove(); };
  overlay.onclick = (e) => { if (e.target === overlay) close(); };
  [overlay.querySelector('.path-modal-close'), overlay.querySelector('.fcv-close')].forEach(x => { if (x) x.addEventListener('click', close); });
}

/* ── AM Close-up View ───────────────────────────────────────
 * Pops a modal that centers on a chosen AM particle and renders
 * its local neighborhood (other AM + SE within a sphere of
 * radius `R_target × radiusFactor`). Useful for slide figures
 * showing one AM grain surrounded by SE & other AM particles.
 *
 * Default target = AM closest to box centroid (most "central").
 * UI lets user:
 *   - cycle target candidates (Prev / Next, ranked by centrality)
 *   - adjust neighborhood radius (radiusFactor slider 2× - 8×)
 *   - toggle AM_P / AM_S / SE visibility
 *   - PNG download (4× supersampled, transparent bg)
 */
function showAMCloseupView(state) {
  const amAll = state.amParticles || [];
  if (!amAll.length) {
    alert('AM particles not loaded.');
    return;
  }
  const seAll = state.seParticles || [];
  const box = state.data.box;
  const cx0 = (box.x_min + box.x_max) / 2;
  const cy0 = (box.y_min + box.y_max) / 2;
  const cz0 = (box.z_min + box.z_max) / 2;

  // Rank AM candidates by distance to box centroid (ascending)
  // Largest particles first when distance ties (more visually impactful)
  const ranked = amAll.map(p => {
    const d2 = (p.x - cx0)**2 + (p.y - cy0)**2 + (p.z - cz0)**2;
    return { p, d2 };
  }).sort((a, b) => {
    const da = a.d2, db = b.d2;
    if (Math.abs(da - db) < 1e-6) return b.p.r - a.p.r;
    return da - db;
  });

  let candIdx = 0;
  let radiusFactor = 4.0;  // neighbor sphere radius = R_target × this

  // Build modal HTML
  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:760px;max-width:92vw">
      <button class="path-modal-close">&times;</button>
      <div style="font-size:14px;font-weight:bold;margin-bottom:8px;text-align:center">
        AM Close-up — central particle + neighborhood
      </div>
      <div id="amcu-container" style="width:100%;height:520px;border-radius:8px;overflow:hidden;background:#f5f5f5;position:relative"></div>
      <div id="amcu-info" style="text-align:center;margin-top:10px;font-size:13px;color:#444"></div>
      <div style="display:flex;justify-content:center;align-items:center;gap:12px;margin-top:8px;font-size:13px;color:#444;flex-wrap:wrap">
        <button id="amcu-prev" style="padding:2px 8px">◀ Prev</button>
        <button id="amcu-next" style="padding:2px 8px">Next ▶</button>
        <label style="display:inline-flex;align-items:center;gap:6px">
          radius
          <input type="range" id="amcu-radius" min="20" max="80" value="40" step="2" style="width:90px;vertical-align:middle">
          <span id="amcu-radius-val" style="display:inline-block;width:30px;text-align:right">4.0×</span>
        </label>
        <label><input type="checkbox" id="amcu-am_p" checked> AM_P</label>
        <label><input type="checkbox" id="amcu-am_s" checked> AM_S</label>
        <label><input type="checkbox" id="amcu-se" checked> SE</label>
      </div>
      <div class="path-modal-actions">
        <button id="amcu-screenshot">PNG 다운로드</button>
        <button id="amcu-close">닫기</button>
      </div>
    </div>`;
  document.body.appendChild(overlay);

  const container = document.getElementById('amcu-container');
  const r3 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r3.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r3.setSize(container.clientWidth, container.clientHeight);
  r3.setClearColor(0xf5f5f5, 1);
  container.appendChild(r3.domElement);

  const s3 = new THREE.Scene();
  const c3 = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 10000);
  const ctrl3 = new OrbitControls(c3, r3.domElement);
  ctrl3.enableDamping = true;
  ctrl3.dampingFactor = 0.12;

  s3.add(new THREE.AmbientLight(0xffffff, 0.45));
  const dl = new THREE.DirectionalLight(0xffffff, 0.85);
  dl.position.set(1, 1.2, 1);
  s3.add(dl);

  // State holders for current scene contents — replaced on rebuild
  let activeMeshes = [];
  let centerHalo = null;

  function clearScene() {
    activeMeshes.forEach(m => {
      s3.remove(m);
      if (m.geometry) m.geometry.dispose();
      if (m.material) m.material.dispose();
    });
    activeMeshes = [];
    if (centerHalo) {
      s3.remove(centerHalo);
      centerHalo.geometry.dispose();
      centerHalo.material.dispose();
      centerHalo = null;
    }
  }

  function build() {
    clearScene();
    const target = ranked[candIdx].p;
    const tx = target.x, ty = target.y, tz = target.z;
    const r_neighbor = target.r * radiusFactor;
    const r2 = r_neighbor * r_neighbor;

    // Filter neighbors by Euclidean distance to target center
    const inRange = (arr) => arr.filter(p => {
      const dx = p.x - tx, dy = p.y - ty, dz = p.z - tz;
      return (dx*dx + dy*dy + dz*dz) <= r2;
    });

    const showAMP = document.getElementById('amcu-am_p').checked;
    const showAMS = document.getElementById('amcu-am_s').checked;
    const showSE  = document.getElementById('amcu-se').checked;

    const neighAMP = showAMP ? inRange(state.amPParticles || []) : [];
    const neighAMS = showAMS ? inRange(state.amSParticles || []) : [];
    const neighSE  = showSE  ? inRange(seAll) : [];

    // Always include the target itself, even when its type checkbox is off,
    // so the user can still see what's being centered.
    const tgtArr = [target];

    if (neighAMP.length) {
      const m = createInstancedSpheres(neighAMP, 16, COL.AM_P, 1.0, false);
      if (m) { s3.add(m); activeMeshes.push(m); }
    }
    if (neighAMS.length) {
      const m = createInstancedSpheres(neighAMS, 16, COL.AM_S, 1.0, false);
      if (m) { s3.add(m); activeMeshes.push(m); }
    }
    if (neighSE.length) {
      const m = createInstancedSpheres(neighSE, 14, COL.SE, 0.85, true);
      if (m) { s3.add(m); activeMeshes.push(m); }
    }
    // Highlight target with a slightly brighter halo (regardless of type)
    {
      const m = createInstancedSpheres(tgtArr, 24,
        target.type === 'AM_S' ? 0xb0b0b0 : 0x444444, 1.0, false);
      if (m) { s3.add(m); activeMeshes.push(m); }
    }
    // Translucent halo around target showing the neighborhood radius
    {
      const haloGeo = new THREE.SphereGeometry(r_neighbor, 32, 24);
      const haloMat = new THREE.MeshBasicMaterial({
        color: 0x4f9bff, transparent: true, opacity: 0.06,
        side: THREE.BackSide, depthWrite: false,
      });
      centerHalo = new THREE.Mesh(haloGeo, haloMat);
      centerHalo.position.set(tx, tz, ty);  // Z-up swap
      s3.add(centerHalo);
    }

    // Camera framing — fit the neighbor sphere
    const tCam = new THREE.Vector3(tx, tz, ty);
    ctrl3.target.copy(tCam);
    const camDist = r_neighbor * 2.4;
    c3.position.set(tx + camDist, tz + camDist * 0.55, ty + camDist);
    ctrl3.update();

    // Info text
    const info = document.getElementById('amcu-info');
    if (info) {
      const total = neighAMP.length + neighAMS.length + neighSE.length;
      info.innerHTML =
        `target: <b>${target.type}</b> id=${target.id}, R=${target.r.toFixed(2)}μm, ` +
        `pos=(${tx.toFixed(1)}, ${ty.toFixed(1)}, ${tz.toFixed(1)}) | ` +
        `neighbors within ${r_neighbor.toFixed(1)}μm: ` +
        `<span style="color:#222">AM_P=${neighAMP.length}</span>, ` +
        `<span style="color:#888">AM_S=${neighAMS.length}</span>, ` +
        `<span style="color:#bfa600">SE=${neighSE.length}</span>` +
        ` (total ${total}) — candidate ${candIdx + 1}/${ranked.length}`;
    }
  }

  build();

  // Wire up controls
  document.getElementById('amcu-prev').addEventListener('click', () => {
    candIdx = (candIdx - 1 + ranked.length) % ranked.length;
    build();
  });
  document.getElementById('amcu-next').addEventListener('click', () => {
    candIdx = (candIdx + 1) % ranked.length;
    build();
  });
  document.getElementById('amcu-radius').addEventListener('input', (e) => {
    radiusFactor = parseInt(e.target.value, 10) / 10;
    document.getElementById('amcu-radius-val').textContent = radiusFactor.toFixed(1) + '×';
    build();
  });
  ['amcu-am_p', 'amcu-am_s', 'amcu-se'].forEach(id => {
    document.getElementById(id).addEventListener('change', build);
  });

  // Screenshot
  document.getElementById('amcu-screenshot').addEventListener('click', async () => {
    const prevBg = s3.background;
    const prevClear = new THREE.Color();
    r3.getClearColor(prevClear);
    const prevAlpha = r3.getClearAlpha();
    s3.background = null;
    r3.setClearColor(0x000000, 0);
    const dataUrl = captureHighRes(r3, s3, c3, 4);
    s3.background = prevBg;
    r3.setClearColor(prevClear, prevAlpha);
    r3.render(s3, c3);
    const target = ranked[candIdx].p;
    const fname = `am_closeup_${target.type}_id${target.id}.png`;
    await saveWithDialog(dataUrl, fname,
      document.getElementById('amcu-screenshot'), 'PNG 다운로드');
  });

  // Animate
  let amcuAnimId;
  function animLoop() {
    amcuAnimId = requestAnimationFrame(animLoop);
    ctrl3.update();
    r3.render(s3, c3);
  }
  animLoop();

  // Cleanup
  function close() {
    cancelAnimationFrame(amcuAnimId);
    clearScene();
    r3.dispose();
    overlay.remove();
  }
  overlay.querySelector('.path-modal-close').addEventListener('click', close);
  document.getElementById('amcu-close').addEventListener('click', close);
  overlay.onclick = (e) => { if (e.target === overlay) close(); };
}


/* ══ 배위수 (CN) 보기 · AM 접촉 확대 — 2026-10-06 (1저자 · 보고 슬라이드 "활물질 주위 SE 배위수" · "Coverage 확대") ══
 * 자료 = /3d-data aux.cn_se_se · cn_am_se · cn_am_am (입자별 · 0 이면 항목 없음) · aux.cn_summary (상별 평균 — 케이스 표 배위수와
 *   같은 접촉 집합: contacts.csv 행 하나 = 접촉 하나 · scripts/viewer3d_data.CN_CONTACT_RULE) · /am-contacts?am_id= (AM 하나의 접촉 행 ·
 *   scripts/viewer3d_data.am_contact_closeup — 면적 · 합집합 = 생산 함수 그대로).
 * PC = AM_P (다결정 · 큰 입자) · SC = AM_S (단결정 · 작은 입자).  보기 전용 — 판정 · 계산을 바꾸지 않는다 (J20-l).
 * ⚠ 이 묶음의 정규식 · 안쪽 템플릿 글자에는 따옴표를 쓰지 않는다 (시험이 함수를 잘라 node 로 돌린다 — jeEscH 와 같은 이유). */

/* 구면 cap 반각 θ (rad) — cap 넓이 A = 2πR²(1 − cos θ) ⇒ cos θ = 1 − A/(2πR²).  A ≥ 2πR² 은 반구 (90°) 로 자른다
 * (생산 plastic_coverage.union_cap_coverage 와 같은 규칙) · 음수 · 비유한 · R ≤ 0 = cap 없음 (0). */
function capHalfAngle(area, radius) {
  const A = Number(area), R = Number(radius);
  if (!(A > 0) || !(R > 0) || !Number.isFinite(A) || !Number.isFinite(R)) return 0;
  return Math.acos(1 - Math.min(A / (2 * Math.PI * R * R), 1));
}

/* 상 이름표 — AM_P = PC (다결정) · AM_S = SC (단결정) · 그 밖은 그대로 (꺾쇠 · 따옴표는 뺀다). */
function cnPhaseLabel(name) {
  const s = String(name == null ? '' : name).replace(/[<>&\u0022\u0027]/g, '');
  return s === 'AM_P' ? 'AM_P (PC)' : s === 'AM_S' ? 'AM_S (SC)' : s;
}

/* CN 숫자 — 10 이상은 소수 첫째 · 아래는 둘째 자리 · 값 없으면 — (0 으로 채우지 않는다). */
function cnFmt(v) {
  if (v === null || v === undefined || !Number.isFinite(+v)) return '—';
  return Math.abs(+v) >= 10 ? (+v).toFixed(1) : (+v).toFixed(2);
}

/* 이산 색 구간 — 폭 = (최대 − 최소)/k 를 깔끔한 정수 (1 · 2 · 5 × 10ⁿ) 로 올림 · 시작 = 최솟값 이하의 폭 배수. */
function cnNiceBins(values, k) {
  const v = (values || []).filter(x => Number.isFinite(x));
  if (!v.length) return { start: 0, step: 1, n: 1, openTop: false };
  let lo = Infinity, hi = -Infinity;
  for (const x of v) { if (x < lo) lo = x; if (x > hi) hi = x; }
  const raw = Math.max((hi - lo) / Math.max(k || 1, 1), 1);
  let step = 1;
  for (let e = 1; e < 1e12; e *= 10) {
    const c = [1, 2, 5].map(m => m * e).find(s => s >= raw);
    if (c) { step = c; break; }
  }
  const start = Math.floor(lo / step) * step;
  return { start, step, n: Math.floor((hi - start) / step) + 1, openTop: false };
}

function cnBinIndex(v, b) {
  if (!b || !(b.step > 0)) return 0;
  return Math.max(0, Math.min(b.n - 1, Math.floor((v - b.start) / b.step)));
}

/* 구간 색 — AM = YlOrRd · SE = YlGnBu (ColorBrewer 순차 · 한 그림에서 상이 섞이지 않게 두 계열 · 가장 옅은 끝은 흰 바탕이라 버린다) ·
 * i < 0 = 접촉 0 (고립 — 보라). */
function cnClassColor(i, n, kind) {
  if (i < 0) return 0xc026d3;
  const P = kind === 'SE'
    ? [[0, 0xff, 0xff, 0xcc], [0.25, 0xa1, 0xda, 0xb4], [0.5, 0x41, 0xb6, 0xc4], [0.75, 0x2c, 0x7f, 0xb8], [1, 0x25, 0x34, 0x94]]
    : [[0, 0xff, 0xff, 0xb2], [0.25, 0xfe, 0xcc, 0x5c], [0.5, 0xfd, 0x8d, 0x3c], [0.75, 0xf0, 0x3b, 0x20], [1, 0xbd, 0x00, 0x26]];
  const t = 0.18 + 0.82 * (n > 1 ? i / (n - 1) : 1);
  for (let k = 0; k < P.length - 1; k++) {
    const a = P[k], b = P[k + 1];
    if (t <= b[0] + 1e-12) {
      const u = (t - a[0]) / (b[0] - a[0]);
      const ch = j => Math.round(a[j] + (b[j] - a[j]) * u);
      return (ch(1) << 16) | (ch(2) << 8) | ch(3);
    }
  }
  const l = P[P.length - 1];
  return (l[1] << 16) | (l[2] << 8) | l[3];
}

/* 배위수 보기 범례 — 상마다 평균 ± 표준편차 (n) · 이산 구간 · 접촉 정의. */
function cnLegendHtml(sm, bins) {
  const ph = (sm && sm.phases) || {};
  const sw = hex => '<span style="display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:3px;'
    + 'vertical-align:-1px;background:#' + (hex >>> 0).toString(16).padStart(6, '0') + '"></span>';
  const names = Object.keys(ph).sort((a, b) => ((ph[a].kind === 'SE') - (ph[b].kind === 'SE')) || a.localeCompare(b));
  let html = '<b>배위수 (CN) — 활물질 주위 SE · SE–SE</b>';
  for (const name of names) {
    const p = ph[name] || {};
    const se = p.kind === 'SE';
    const kind = se ? 'SE' : 'AM';
    const mean = se ? p.se_se_mean : p.am_se_mean, sd = se ? p.se_se_std : p.am_se_std;
    const n0 = (se ? p.se_se_n_zero : p.am_se_n_zero) || 0;
    const b = bins && bins[name];
    let chips = n0 ? '<span style="white-space:nowrap;margin-right:6px">' + sw(cnClassColor(-1, 1, kind)) + '0</span>' : '';
    if (b) {
      for (let i = 0; i < b.n; i++) {
        const lo = b.start + i * b.step;
        const lab = (b.openTop && i === b.n - 1) ? '≥' + lo : (b.step === 1 ? String(lo) : lo + '–' + (lo + b.step - 1));
        chips += '<span style="white-space:nowrap;margin-right:6px">' + sw(cnClassColor(i, b.n, kind)) + lab + '</span>';
      }
    }
    html += '<div style="margin-top:5px"><b>' + cnPhaseLabel(name) + '</b> · ' + (se ? 'SE–SE CN' : '활물질 주위 SE (AM–SE CN)')
      + ' 평균 <b>' + cnFmt(mean) + '</b> ± ' + cnFmt(sd) + ' (n = ' + p.n + ')' + (n0 ? ' · 접촉 0 = ' + n0 + ' 개' : '') + '</div>'
      + (chips ? '<div style="font-size:10.5px;line-height:1.7">' + chips + '</div>' : '');
  }
  html += '<div style="color:#9ca3af;font-size:10.5px;margin-top:6px;line-height:1.45">'
    + 'AM 전체 AM–SE CN 평균 ' + cnFmt(sm && sm.am_se_mean_all) + ' · AM–AM CN 평균 ' + cnFmt(sm && sm.am_am_mean_all)
    + ' (n = ' + (sm && sm.n_am_all) + ')<br>'
    + '접촉 = contacts.csv 행 하나 (δ · 면적으로 거르지 않는다) — 케이스 표 배위수 (SE-SE CN mean · AM_P-SE CN mean · AM_S-SE CN mean) 와 '
    + '같은 접촉 집합 · 평균은 접촉 0 인 입자 포함 · 벽 · 플래튼 접촉은 덤프에 없다<br>'
    + '색 = 상마다 따로 정한 구간 (PC · SC 의 AM–SE CN 은 자릿수가 다르다) · 보라 = 접촉 0<br>'
    + '한 상만 찍으려면 위 AM_P · AM_S · SE 체크박스로 나머지를 끄고 Screenshot (투명 PNG)</div>';
  return html;
}

/* View Mode 'cn' — AM 은 AM–SE CN (활물질 주위 SE) · SE 는 SE–SE CN 으로 칠한다 (applyViewMode 의 공통 정리 뒤에 탄다). */
function applyCnView(state) {
  const aux = (state.data && state.data.aux) || {};
  const sm = aux.cn_summary;
  if (!sm || !sm.phases) {
    setLegend(state, '<i>배위수 자료가 없어요 — 접촉 덤프가 없는 케이스 (atoms-only) 이거나 옛 캐시예요.  '
      + '옛 캐시면 페이지를 새로 열면 다시 계산합니다 (3D 데이터 캐시 스키마 12).</i>');
    return;
  }
  const mAM = aux.cn_am_se || {}, mSE = aux.cn_se_se || {};
  const cnOf = (m, id) => { const v = m[id]; return v === undefined ? 0 : +v; };
  const col = new THREE.Color();
  const bins = {};
  ['AM_P', 'AM_S'].forEach(t => {
    const m = state.meshes[t]; if (!m) return;
    const parts = m.userData.particles;
    const vals = parts.map(p => cnOf(mAM, p.id));
    const b = cnNiceBins(vals.filter(v => v > 0), 6);
    bins[t] = b;
    parts.forEach((p, i) => m.setColorAt(i, col.setHex(cnClassColor(vals[i] > 0 ? cnBinIndex(vals[i], b) : -1, b.n, 'AM'))));
    m.material.opacity = 1.0;
    m.material.transparent = false;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  });
  const se = state.meshes.SE;
  if (se) {
    const b = { start: 1, step: 1, n: 8, openTop: true };      // SE–SE CN = 0 · 1 … 7 · ≥ 8
    bins.SE = b;
    se.userData.particles.forEach((p, i) => {
      const v = cnOf(mSE, p.id);
      se.setColorAt(i, col.setHex(cnClassColor(v > 0 ? cnBinIndex(v, b) : -1, b.n, 'SE')));
    });
    se.material.opacity = OPA.SE;
    se.material.transparent = true;
    if (se.instanceColor) se.instanceColor.needsUpdate = true;
  }
  setLegend(state, cnLegendHtml(sm, bins));
}

/* AM 접촉 확대 후보 순서 — center = 상자 중심에 가까운 순 (옛 AM Close-up 과 같다) · typical = AM–SE CN 이 그 상 평균에 가까운 순. */
function amCloseupOrder(particles, box, cnMap, mode) {
  const cx = (box.x_min + box.x_max) / 2, cy = (box.y_min + box.y_max) / 2, cz = (box.z_min + box.z_max) / 2;
  const d2 = p => (p.x - cx) ** 2 + (p.y - cy) ** 2 + (p.z - cz) ** 2;
  const arr = (particles || []).slice();
  if (mode === 'typical' && cnMap) {
    const cn = p => { const v = cnMap[p.id]; return v === undefined ? 0 : +v; };
    const mean = arr.reduce((s, p) => s + cn(p), 0) / Math.max(arr.length, 1);
    return arr.sort((a, b) => (Math.abs(cn(a) - mean) - Math.abs(cn(b) - mean)) || (d2(a) - d2(b)));
  }
  return arr.sort((a, b) => (d2(a) - d2(b)) || ((b.r || 0) - (a.r || 0)));
}

/* AM 접촉 확대 범례 — SE 수 (= 이 AM 의 AM–SE CN) · 그림 노란 면적 (cap 합집합) · cap 단순 합 (겹침 두 번) · 보고 coverage. */
function amContactLegendHtml(r, rule) {
  const esc = v => String(v == null ? '' : v).replace(/[&<>\u0022\u0027]/g, ch => '&#' + ch.charCodeAt(0) + ';');
  const pct = v => (v === null || v === undefined || !Number.isFinite(+v)) ? '—' : (+v).toFixed(1) + ' %';
  const why = u => (u && u.status && u.status !== 'ok') ? ' <span style="color:#b45309">(' + esc(u.status) + ')</span>' : '';
  r = r || {};
  const am = r.am || {}, g2 = rule === 'g2';
  const U = (r.union_pct || {})[g2 ? 'g2' : 'hertz'] || {};
  const S = (r.cap_sum_pct || {})[g2 ? 'g2' : 'hertz'];
  const Ug2 = (r.union_pct || {}).g2 || {};
  const rep = r.reported || {};
  const nw = r.n_wrapped || 0, nbad = r.n_dir_inconsistent || 0;
  return '<div><b>' + cnPhaseLabel(am.type) + '</b> id ' + esc(am.id) + ' · R '
    + (Number.isFinite(+am.r) ? (+am.r).toFixed(2) : '—') + ' µm · SE 접촉 <b>' + r.n_se
    + '</b> 개 (= 이 AM 의 AM–SE CN · 노란 cap) · AM–AM 접촉 ' + r.n_am + ' 개 (회색 cap)'
    + (nw ? ' · 주기 경계 너머 상대 ' + nw + ' 개는 AM 옆 영상 (최소영상) 자리에 그림' : '')
    + (nbad ? ' · <span style="color:#b91c1c">⚠ 방향 검사 실패 ' + nbad + ' 접촉</span>' : '') + '</div>'
    + '<div>cap 넓이 = ' + (g2 ? 'Physics 세대 2 표면 면적 (film_area_g2 · 보고 규칙과 같은 cap)'
      : 'c_cpl[22] (LIGGGHTS 기하 교차 원판 · Hertz 계열 기하면적 — 이름만 Hertz)') + '</div>'
    + '<div>그림 노란 면적 = cap 합집합 <b>' + pct(U.value) + '</b> (겹침 한 번 · AM–AM 이 가린 표면은 분자 · 분모에서 뺀다)'
    + why(U) + (g2 && U.value != null ? ' = 보고 규칙 (이 AM)' : '') + '</div>'
    + '<div style="color:#555">cap 단순 합 ÷ AM 표면 (4πR²) = ' + pct(S)
    + ' — 접촉별 cap 넓이의 합 (그림 설명용 · 겹친 cap 을 두 번 셀 수 있다 · 보고 coverage 아님)</div>'
    + '<div>보고 coverage (케이스 표 · ⑥ Physics 합집합): 이 AM ' + pct(Ug2.value) + why(Ug2) + ' · 침대 평균 '
    + cnPhaseLabel(rep.label) + ' ' + pct(rep.union_mean_pct)
    + (rep.hertz_mean_pct != null ? ' · Hertz 계열 합-클립 (침대 평균) ' + pct(rep.hertz_mean_pct) : '') + '</div>'
    + '<div style="color:#777;font-size:11.5px">cap 각: cos θ = 1 − A/(2πR²) (A ≥ 2πR² 은 반구로 자름) · 중심 = AM → 상대 중심 방향 '
    + '(x · y 주기 최소영상)'
    + (r.box_source && r.box_source !== 'input_params'
      ? ' · ⚠ 상자 = 0.05 기본 (input_params.json 없음 — 보고 규칙 합집합은 빈칸)' : '') + '</div>';
}

/* ── AM 접촉 확대 모달 — AM 하나 + 닿은 SE · AM + 표면 접촉 cap (노랑 = SE · 회색 = AM–AM).  상대 입자를 끄면 cap 만
 *    (슬라이드 "Coverage 확대") · 켜면 "활물질 주위" · PC (AM_P) · SC (AM_S) 고르기 · 4× 투명 PNG (옛 AM Close-up 과 같은 내보내기). */
function showAMContactCloseup(state) {
  if (state.data && state.data.atoms_only) {
    alert('접촉 덤프가 없는 케이스 (atoms-only) 예요 — AM 접촉 확대는 contacts.csv 가 있어야 그립니다.');
    return;
  }
  const lists = { AM_P: state.amPParticles || [], AM_S: state.amSParticles || [] };
  if (!lists.AM_P.length && !lists.AM_S.length) { alert('AM particles not loaded.'); return; }
  const aux = (state.data && state.data.aux) || {};
  const cnMap = aux.cn_am_se || null;
  const box = state.data.box;
  const urlBase = (state.dataUrl || '').replace('/3d-data', '/am-contacts');
  const esc = v => String(v == null ? '' : v).replace(/[&<>\u0022\u0027]/g, ch => '&#' + ch.charCodeAt(0) + ';');
  let phase = lists.AM_P.length ? 'AM_P' : 'AM_S';
  let ranked = [], candIdx = 0, curResp = null, lastAmId = null, animId = 0, closed = false;
  const cache = new Map();                             // am_id → 응답 (cap 규칙 · 상대 보기 토글은 다시 받지 않는다)

  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:820px;max-width:94vw">
      <button class="path-modal-close">&times;</button>
      <div style="font-size:14px;font-weight:bold;margin-bottom:8px;text-align:center">
        AM 접촉 확대 — 활물질 주위 SE · Coverage cap
      </div>
      <div id="amcc-container" style="width:100%;height:520px;border-radius:8px;overflow:hidden;background:#f5f5f5;position:relative"></div>
      <div id="amcc-info" style="margin-top:8px;font-size:12.5px;color:#333;line-height:1.55"></div>
      <div style="display:flex;justify-content:center;align-items:center;gap:10px;margin-top:8px;font-size:13px;color:#444;flex-wrap:wrap">
        <select id="amcc-phase" title="PC = AM_P (다결정 · 큰 입자) · SC = AM_S (단결정 · 작은 입자)">
          <option value="AM_P">AM_P (PC) — 다결정 · 큰 입자</option>
          <option value="AM_S">AM_S (SC) — 단결정 · 작은 입자</option>
        </select>
        <select id="amcc-order" title="후보 순서">
          <option value="center">상자 중심에 가까운 순</option>
          <option value="typical">AM–SE CN 이 상 평균에 가까운 순</option>
        </select>
        <button id="amcc-prev" style="padding:2px 8px">◀ Prev</button>
        <span id="amcc-pos" style="min-width:70px;text-align:center"></span>
        <button id="amcc-next" style="padding:2px 8px">Next ▶</button>
        <label style="display:inline-flex;align-items:center;gap:4px">id <input type="number" id="amcc-id" style="width:72px"></label>
        <button id="amcc-goto" style="padding:2px 8px">가기</button>
      </div>
      <div style="display:flex;justify-content:center;align-items:center;gap:14px;margin-top:6px;font-size:13px;color:#444;flex-wrap:wrap">
        <label><input type="checkbox" id="amcc-partners" checked> 상대 입자 보기 (활물질 주위) — 끄면 cap 만 (Coverage 확대)</label>
        <label>cap 넓이 <select id="amcc-rule">
          <option value="hertz">c_cpl[22] 기하면적 (Hertz 계열)</option>
          <option value="g2" selected>Physics 세대 2 (보고 합집합과 같은 cap · 기본)</option>
        </select></label>
      </div>
      <div class="path-modal-actions">
        <button id="amcc-screenshot">PNG 다운로드 (4× · 투명)</button>
        <button id="amcc-close">닫기</button>
      </div>
    </div>`;
  document.body.appendChild(overlay);
  const $ = id => overlay.querySelector('#' + id);
  const container = $('amcc-container'), info = $('amcc-info'), posEl = $('amcc-pos');
  const phaseSel = $('amcc-phase'), orderSel = $('amcc-order'), ruleSel = $('amcc-rule'), partnersCb = $('amcc-partners');
  phaseSel.value = phase;
  ['AM_P', 'AM_S'].forEach(t => { if (!lists[t].length) phaseSel.querySelector('option[value=' + t + ']').disabled = true; });
  if (!cnMap) orderSel.querySelector('option[value=typical]').disabled = true;

  const r3 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r3.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  r3.setSize(container.clientWidth, container.clientHeight);
  r3.setClearColor(0xf5f5f5, 1);
  container.appendChild(r3.domElement);
  const s3 = new THREE.Scene();
  const c3 = new THREE.PerspectiveCamera(40, container.clientWidth / container.clientHeight, 0.01, 10000);
  const ctrl3 = new OrbitControls(c3, r3.domElement);
  ctrl3.enableDamping = true;
  ctrl3.dampingFactor = 0.12;
  s3.add(new THREE.AmbientLight(0xffffff, 0.8));
  const head = new THREE.DirectionalLight(0xffffff, 1.2);       // 카메라를 따라가는 빛 — 어느 쪽에서 봐도 cap 이 밝다
  s3.add(head);
  s3.add(head.target);

  let objs = [];
  const add = o => { if (o) { s3.add(o); objs.push(o); } };
  function clearScene() {
    objs.forEach(o => {
      s3.remove(o);
      o.traverse(x => {
        if (x.geometry) x.geometry.dispose();
        if (x.material) x.material.dispose();
        if (x.isInstancedMesh && x.dispose) x.dispose();
      });
    });
    objs = [];
  }
  function rerank(keepId) {
    ranked = amCloseupOrder(lists[phase], box, cnMap, orderSel.value);
    candIdx = 0;
    if (keepId != null) { const k = ranked.findIndex(p => p.id === keepId); if (k >= 0) candIdx = k; }
  }

  function draw(resp) {
    clearScene();
    curResp = resp;
    const am = resp.am, R = am.r, rule = ruleSel.value;
    const isP = am.type === 'AM_P';
    const body = new THREE.Mesh(new THREE.SphereGeometry(R, 72, 48),
      new THREE.MeshPhongMaterial({ color: isP ? 0x4a4a4a : 0xa8a8a8, shininess: 30 }));
    body.position.set(am.x, am.z, am.y);                         // Z-up: data (x, y, z) → three (x, z, y)
    add(body);
    const seMat = new THREE.MeshPhongMaterial({ color: 0xfacc15, shininess: 20, side: THREE.DoubleSide,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const amMat = new THREE.MeshPhongMaterial({ color: isP ? 0xd4d4d4 : 0x525252, shininess: 20, side: THREE.DoubleSide,
      polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
    const caps = new THREE.Group();
    const up = new THREE.Vector3(0, 1, 0);
    for (const c of resp.contacts || []) {
      const isSE = c.pair === 'AM_SE', isAM = c.pair === 'AM_AM';
      if (!isSE && !isAM) continue;
      const th = capHalfAngle(rule === 'g2' ? c.area_g2_um2 : c.area_um2, R);
      if (!(th > 0)) continue;
      const g = new THREE.SphereGeometry(R * (isSE ? 1.004 : 1.008), 40,
        Math.max(3, Math.ceil(18 * th / (Math.PI / 2))), 0, Math.PI * 2, 0, th);
      const m = new THREE.Mesh(g, isSE ? seMat : amMat);
      m.position.set(am.x, am.z, am.y);
      m.quaternion.setFromUnitVectors(up, new THREE.Vector3(c.x - am.x, c.z - am.z, c.y - am.y).normalize());
      caps.add(m);
    }
    add(caps);
    if (partnersCb.checked) {
      const se = [], amp = [];
      for (const c of resp.contacts || []) {
        const q = { id: c.partner_id, type: c.partner_type, x: c.x, y: c.y, z: c.z, r: c.partner_r };
        if (c.pair === 'AM_SE') se.push(q); else amp.push(q);
      }
      if (se.length) add(createInstancedSpheres(se, 20, COL.SE, 0.85, true));
      // 닿은 AM = 반투명 회색 — 큰 이웃 AM (PC 옆의 PC · SC 옆의 PC) 이 가운데 AM 을 가리지 않게
      if (amp.length) add(createInstancedSpheres(amp, 28, 0x9ca3af, 0.3, true));
    }
    if (lastAmId !== am.id) {                                      // 새 AM — 보는 방향은 지키고 중심 · 거리만 맞춘다
      const dir = lastAmId == null ? new THREE.Vector3(1, 0.55, 1).normalize()
        : c3.position.clone().sub(ctrl3.target).normalize();
      const rSE = (resp.contacts || []).reduce((mx, c) => (c.pair === 'AM_SE' ? Math.max(mx, c.partner_r || 0) : mx), 0);
      ctrl3.target.set(am.x, am.z, am.y);
      c3.position.copy(ctrl3.target).addScaledVector(dir, (R + 2 * rSE) * 3.0);
      ctrl3.update();
      lastAmId = am.id;
    }
    info.innerHTML = amContactLegendHtml(resp, rule);
  }

  async function build() {
    const p = ranked[candIdx];
    if (!p) { info.innerHTML = '이 상에 AM 이 없어요.'; return; }
    posEl.textContent = (candIdx + 1) + ' / ' + ranked.length;
    $('amcc-id').value = p.id;
    let resp = cache.get(p.id);
    if (!resp) {
      info.innerHTML = 'id ' + esc(p.id) + ' 접촉 불러오는 중…';
      try {
        const res = await fetch(urlBase + '?am_id=' + encodeURIComponent(p.id));
        const j = await res.json();
        if (!res.ok) throw new Error(j && j.error ? j.error : 'HTTP ' + res.status);
        resp = j;
        cache.set(p.id, j);
      } catch (e) {
        if (!closed && ranked[candIdx] === p) {
          info.innerHTML = '<span style="color:#b91c1c">불러오기 실패 — ' + esc(e && e.message ? e.message : e) + '</span>';
        }
        return;
      }
    }
    if (closed || ranked[candIdx] !== p) return;                  // 그 사이 다른 AM 으로 넘어갔거나 닫았다
    draw(resp);
  }

  $('amcc-prev').addEventListener('click', () => {
    if (!ranked.length) return;
    candIdx = (candIdx - 1 + ranked.length) % ranked.length;
    build();
  });
  $('amcc-next').addEventListener('click', () => {
    if (!ranked.length) return;
    candIdx = (candIdx + 1) % ranked.length;
    build();
  });
  phaseSel.addEventListener('change', () => { phase = phaseSel.value; rerank(); build(); });
  orderSel.addEventListener('change', () => { rerank(); build(); });
  $('amcc-goto').addEventListener('click', () => {
    const id = parseInt($('amcc-id').value, 10);
    const t = lists.AM_P.some(p => p.id === id) ? 'AM_P' : lists.AM_S.some(p => p.id === id) ? 'AM_S' : null;
    if (!t) {
      info.innerHTML = '<span style="color:#b91c1c">id ' + esc($('amcc-id').value) + ' 는 AM_P · AM_S 목록에 없어요</span>';
      return;
    }
    phase = t;
    phaseSel.value = t;
    rerank(id);
    build();
  });
  ruleSel.addEventListener('change', () => { if (curResp) draw(curResp); });
  partnersCb.addEventListener('change', () => { if (curResp) draw(curResp); });

  // PNG — 4× · 투명 배경 (지우기 알파 0 · scene.background 없음) · 옛 AM Close-up 과 같은 내보내기
  $('amcc-screenshot').addEventListener('click', async () => {
    if (!curResp) return;
    const prevBg = s3.background;
    const prevClear = new THREE.Color();
    r3.getClearColor(prevClear);
    const prevAlpha = r3.getClearAlpha();
    s3.background = null;
    r3.setClearColor(0x000000, 0);
    const dataUrl = captureHighRes(r3, s3, c3, 4);
    s3.background = prevBg;
    r3.setClearColor(prevClear, prevAlpha);
    r3.render(s3, c3);
    const a = curResp.am;
    await saveWithDialog(dataUrl, 'am_contact_' + a.type + '_id' + a.id + '_' + (partnersCb.checked ? 'partners' : 'caps')
      + '_' + ruleSel.value + '.png', $('amcc-screenshot'), 'PNG 다운로드 (4× · 투명)');
  });

  function animLoop() {
    if (closed) return;
    animId = requestAnimationFrame(animLoop);
    ctrl3.update();
    head.position.copy(c3.position);
    head.target.position.copy(ctrl3.target);
    r3.render(s3, c3);
  }
  function close() {
    closed = true;
    cancelAnimationFrame(animId);
    clearScene();
    ctrl3.dispose();
    r3.dispose();
    overlay.remove();
  }
  overlay.querySelector('.path-modal-close').addEventListener('click', close);
  $('amcc-close').addEventListener('click', close);
  overlay.onclick = (e) => { if (e.target === overlay) close(); };
  rerank();
  animLoop();
  build();
}


/* ── Save a Blob with native Save-As dialog (CSV / PNG / any mime) ───
 * Mirrors saveWithDialog() but starts from a Blob instead of a base64
 * dataURL, so binary streams from fetch() can be saved directly.
 */
async function saveBlobWithDialog(blob, defaultName, btn, resetLabel) {
  const flash = (msg) => {
    if (btn) {
      const orig = resetLabel || btn.textContent;
      btn.textContent = msg;
      setTimeout(() => { btn.textContent = orig; }, 1500);
    }
  };
  const ext = (defaultName.split('.').pop() || '').toLowerCase();
  const accept = {
    png: { description: 'PNG image', accept: { 'image/png': ['.png'] } },
    csv: { description: 'CSV file',  accept: { 'text/csv':  ['.csv'] } },
  }[ext] || { description: 'File', accept: { [blob.type || 'application/octet-stream']: ['.' + ext] } };
  if (window.showSaveFilePicker) {
    try {
      const handle = await window.showSaveFilePicker({
        suggestedName: defaultName,
        types: [accept],
      });
      const writable = await handle.createWritable();
      await writable.write(blob);
      await writable.close();
      flash('✓ Saved');
      return;
    } catch (e) {
      if (e.name === 'AbortError') return;
      console.warn('showSaveFilePicker failed, falling back:', e);
    }
  }
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = defaultName;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
  flash('✓ Downloaded');
}




/* ── Z-profile Data Hub ─────────────────────────────────────────
 * Single unified modal that consolidates the brittle, stress and
 * combined-overlay z-profile downloads behind a tab bar.  Each tab
 * shows its own data view and renders the PNG/CSV download buttons
 * pointing at the right Flask endpoint.
 *
 * Replaces the previous showBrittleZProfileModal /
 * showStressZProfileModal functions so every view-mode legend
 * button opens the same Hub; the `defaultTab` argument just selects
 * which tab is active on open.
 */
async function showZProfileDataHub(state, defaultTab) {
  const dataUrl = state.dataUrl || '';
  const urlOf   = (suffix) => dataUrl.replace('/3d-data', suffix);

  const overlay = document.createElement('div');
  overlay.className = 'path-modal-overlay';
  overlay.innerHTML = `
    <div class="path-modal" style="width:980px;max-width:96vw">
      <button class="path-modal-close">&times;</button>
      <div style="font-size:14px;font-weight:bold;margin-bottom:6px;text-align:center">
        Z-profile Data Hub
      </div>
      <div id="zh-summary" class="path-modal-info" style="text-align:center;margin-bottom:8px;font-size:12px">
        Loading…
      </div>
      <div style="display:flex;gap:4px;margin-bottom:8px;border-bottom:1px solid #e5e7eb">
        <button class="zh-tab" data-tab="brittle"   style="${tabStyle(false)}">Brittle stages</button>
        <button class="zh-tab" data-tab="stress"    style="${tabStyle(false)}" title="입자별 최대 |Fn|/A — 당김 (접착) 접촉 포함 (이 z 그림 · CSV 는 옛 계산 그대로) · 하중이 아니다 (쌍 유형 표지 · WEB-06)">Max contact pressure (|Fn|/A)</button>
        <button class="zh-tab" data-tab="coverage"  style="${tabStyle(false)}">Coverage (AM)</button>
        <button class="zh-tab" data-tab="combined"  style="${tabStyle(false)}">Combined overlay</button>
        <button class="zh-tab" data-tab="se"        style="${tabStyle(false)}">SE Diagnostics</button>
      </div>
      <div id="zh-content" style="max-height:58vh;overflow:auto;border:1px solid #e5e7eb;border-radius:6px">
        <div style="padding:30px;text-align:center;color:#888">Loading…</div>
      </div>
      <div class="path-modal-actions" style="justify-content:space-between">
        <span id="zh-context" style="color:#6b7280;font-size:12px;align-self:center">—</span>
        <span>
          <button id="zh-png-btn">PNG 다운로드</button>
          <button id="zh-csv-btn">CSV 다운로드</button>
          <button id="zh-close-btn">닫기</button>
        </span>
      </div>
    </div>`;
  document.body.appendChild(overlay);

  const close = () => overlay.remove();
  overlay.querySelector('.path-modal-close').addEventListener('click', close);
  document.getElementById('zh-close-btn').addEventListener('click', close);
  overlay.onclick = (e) => { if (e.target === overlay) close(); };

  /* Fetch brittle + stress + coverage data concurrently.  Coverage
   * is optional — older cases may not have coverage_per_am.csv yet,
   * so we treat a 404 there as "tab disabled" rather than fatal. */
  let brittle, stress, coverage = null, fetchErr;
  try {
    const [rB, rS, rC] = await Promise.all([
      fetch(urlOf('/brittle-z-data')),
      fetch(urlOf('/stress-z-data')),
      fetch(urlOf('/coverage-z-data')),
    ]);
    if (!rB.ok) throw new Error('brittle: HTTP ' + rB.status);
    if (!rS.ok) throw new Error('stress: HTTP ' + rS.status);
    brittle = await rB.json();
    stress  = await rS.json();
    if (rC.ok) coverage = await rC.json();
  } catch (e) {
    fetchErr = e;
  }
  if (fetchErr) {
    document.getElementById('zh-content').innerHTML =
      `<div style="padding:30px;color:#b91c1c">Failed to load: ${fetchErr.message || fetchErr}<br>
       <span style="color:#6b7280;font-size:12px">서버 로그(/tmp/flask.log) traceback 확인.</span></div>`;
    return;
  }

  /* Summary line (combines info from both endpoints) */
  const covSummary = coverage
    ? ` · coverage: ${coverage.n_with_cov} AM, mean ${(coverage.cMean || 0).toFixed(1)}%`
    : ' · coverage: no coverage_per_am.csv';
  document.getElementById('zh-summary').innerHTML =
    `<b>${brittle.case_name}</b> · thickness ${(brittle.thickness_um || 0).toFixed(1)} µm<br>`
    + `<span style="color:#6b7280">brittle: ${brittle.n_total} AM-AM contacts `
    + `(damaged ${brittle.n_damaged}, ${(brittle.damaged_pct || 0).toFixed(1)}%) · `
    + `stress: ${stress.n_with_stress} particles ≥ 0 MPa, median ${(stress.sMed || 0).toFixed(0)} / p95 ${(stress.sHi || 0).toFixed(0)} MPa`
    + `${covSummary}</span>`;

  /* Tab state machine — coverage tab disabled if no data */
  if (!coverage) {
    const covTab = overlay.querySelector('.zh-tab[data-tab="coverage"]');
    if (covTab) {
      covTab.disabled = true;
      covTab.style.opacity = '0.45';
      covTab.style.cursor = 'not-allowed';
      covTab.title = 'No coverage_per_am.csv for this case';
    }
  }
  const tabs = ['brittle', 'stress', 'coverage', 'combined', 'se'];
  let active = tabs.includes(defaultTab) ? defaultTab : 'brittle';
  if (active === 'coverage' && !coverage) active = 'brittle';
  /* SE tab is only meaningful when SE diagnostic data was computed
   * (state.data.aux.se_n_percolating > 0). If not, gray out. */
  const aux = (state.data && state.data.aux) || {};
  const seReady = (aux.se_n_percolating || 0) > 0;
  if (!seReady) {
    const seTab = overlay.querySelector('.zh-tab[data-tab="se"]');
    if (seTab) {
      seTab.disabled = true;
      seTab.style.opacity = '0.45';
      seTab.style.cursor = 'not-allowed';
      seTab.title = 'No SE percolation data — run reanalysis';
    }
    if (active === 'se') active = 'brittle';
  }
  const tabEls = overlay.querySelectorAll('.zh-tab');
  const content = document.getElementById('zh-content');
  const ctxEl = document.getElementById('zh-context');
  const pngBtn = document.getElementById('zh-png-btn');
  const csvBtn = document.getElementById('zh-csv-btn');

  function selectTab(name) {
    active = name;
    tabEls.forEach(el => el.setAttribute('style',
      tabStyle(el.dataset.tab === name)));
    /* SE tab has 5 file-specific buttons inside its own content — the
     * shared bottom PNG/CSV pair doesn't apply. Hide them there. */
    const onSE = (name === 'se');
    pngBtn.style.display = onSE ? 'none' : '';
    csvBtn.style.display = onSE ? 'none' : '';
    if (name === 'brittle') {
      content.innerHTML = renderBrittleTable(brittle);
      ctxEl.textContent = 'Lawn fracture stage counts per z-bin (force-based)';
    } else if (name === 'stress') {
      content.innerHTML = renderStressTable(stress);
      ctxEl.textContent = 'Per-particle max contact pressure (MPa) stats per z-bin';
    } else if (name === 'coverage') {
      content.innerHTML = coverage ? renderCoverageTable(coverage)
        : `<div style="padding:30px;color:#888">No coverage data — run scripts/coverage_physics_vs_hertzian.py first.</div>`;
      ctxEl.textContent = 'Per-AM SE-coverage % stats per z-bin (RdYlGn 5-class bands)';
    } else if (name === 'se') {
      content.innerHTML = renderSeDiagnosticsHub(state);
      ctxEl.textContent = 'SE network connectivity diagnostics — percolation, articulation, dead-ends, bottlenecks';
      /* Wire the 5 per-file download buttons to the existing
       * exportSeDiagnostics helper, which already routes by data-attr. */
      content.querySelectorAll('[data-sed-export]').forEach(b => {
        b.addEventListener('click', () => exportSeDiagnostics(state, b));
      });
    } else {
      content.innerHTML =
        `<div style="text-align:center;padding:10px">
           <img src="${urlOf('/combined-z-png')}" alt="Combined z-profile"
                style="max-width:100%;height:auto;border-radius:4px">
           <div style="font-size:12px;color:#6b7280;margin-top:6px">
             4-panel overlay — brittle stages + stress brackets +
             damage-vs-pressure correlation. PNG 다운로드로 고해상도 저장.
           </div>
         </div>`;
      ctxEl.textContent = 'Combined brittle + stress overlay (server-rendered)';
    }
  }
  tabEls.forEach(el => el.addEventListener('click',
    () => selectTab(el.dataset.tab)));
  selectTab(active);

  /* Download buttons route to whichever tab is active */
  pngBtn.addEventListener('click', async (ev) => {
    const btn = ev.currentTarget;
    btn.textContent = '… rendering';
    const suffix = active === 'brittle'  ? '/brittle-z-png'
                  : active === 'stress'   ? '/stress-z-png'
                  : active === 'coverage' ? '/coverage-z-png'
                  : '/combined-z-png';
    const prefix = active;
    try {
      const r = await fetch(urlOf(suffix));
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const blob = await r.blob();
      await saveBlobWithDialog(blob,
        `${prefix}_z_${brittle.case_name}.png`, btn, 'PNG 다운로드');
    } catch (e) {
      btn.textContent = 'Failed';
      console.error('PNG download failed', e);
      setTimeout(() => { btn.textContent = 'PNG 다운로드'; }, 1500);
    }
  });
  csvBtn.addEventListener('click', async (ev) => {
    const btn = ev.currentTarget;
    btn.textContent = '… fetching';
    const suffix = active === 'brittle'  ? '/brittle-z-csv'
                  : active === 'stress'   ? '/stress-z-csv'
                  : active === 'coverage' ? '/coverage-z-csv'
                  : '/combined-z-csv';
    const prefix = active;
    try {
      const r = await fetch(urlOf(suffix));
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const blob = await r.blob();
      await saveBlobWithDialog(blob,
        `${prefix}_z_${brittle.case_name}.csv`, btn, 'CSV 다운로드');
    } catch (e) {
      btn.textContent = 'Failed';
      console.error('CSV download failed', e);
      setTimeout(() => { btn.textContent = 'CSV 다운로드'; }, 1500);
    }
  });
}

function tabStyle(active) {
  return `flex:1;padding:7px 10px;border:none;background:${active?'#fff':'transparent'};
          color:${active?'#1f2937':'#6b7280'};
          border-bottom:2px solid ${active?'#2563eb':'transparent'};
          font:600 12px/1 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
          letter-spacing:.2px;cursor:pointer;border-radius:4px 4px 0 0;
          transition:background .15s,color .15s,border-color .15s`;
}

/* SE Diagnostics tab body — summary stats + 5 per-file download
 * buttons (CSV particles / bn / clusters + PNG z-profile / stats).
 * Buttons carry data-sed-export attrs that the existing
 * exportSeDiagnostics() helper dispatches on. */
function renderSeDiagnosticsHub(state) {
  const aux = (state.data && state.data.aux) || {};
  const nPerc      = aux.se_n_percolating         || 0;
  const artPts     = aux.se_articulation_points   || [];
  const bnEdges    = aux.se_bottleneck_edges      || [];
  const deadEnds   = aux.se_dead_end_clusters     || [];
  const nBnBelow   = aux.se_n_bn_below_threshold;
  const medianNorm = aux.se_bn_median_norm;
  const thresholdNorm = aux.se_bn_threshold_norm;
  const deadTop = deadEnds.filter(d => d.type === 'top_only').length;
  const deadBot = deadEnds.filter(d => d.type === 'bottom_only').length;
  const narrowest     = bnEdges[0]?.area_um2;
  const narrowestNorm = bnEdges[0]?.area_norm;
  const cutFrac = nPerc ? (artPts.length / nPerc) : 0;

  const fmt  = (x, d=4) => (typeof x === 'number') ? x.toFixed(d) : '—';
  const cell = (label, val, sw) =>
    `<div style="background:#fff;border:1px solid #e5e7eb;border-radius:6px;
                 padding:8px 10px;display:flex;align-items:center;gap:10px">
       <span style="width:10px;height:18px;background:${sw};border-radius:2px;flex:none"></span>
       <div style="display:flex;flex-direction:column;line-height:1.2;flex:1;min-width:0">
         <span style="color:#6b7280;font-size:11px">${label}</span>
         <span style="font-weight:600;color:#0f172a;font-size:13px">${val}</span>
       </div>
     </div>`;

  const dlBtn = (kind, color, label, hint) =>
    `<button data-sed-export="${kind}"
       style="background:${color};color:#fff;border:none;border-radius:5px;
              padding:8px 14px;font-size:13px;font-weight:600;cursor:pointer;
              display:flex;flex-direction:column;align-items:flex-start;gap:2px;
              min-width:170px"
       title="${hint}">
       <span>${label}</span>
       <span style="font-weight:400;font-size:11px;opacity:.85">${hint}</span>
     </button>`;

  return `
    <div style="padding:14px 16px;background:#f9fafb">
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px">
        ${cell('Percolating SE (backbone)',    nPerc,                                  '#14b8a6')}
        ${cell('Articulation points (cut)',    artPts.length,                          '#facc15')}
        ${cell('cut fraction',                 fmt(cutFrac, 4),                        '#facc15')}
        ${cell('Dead-end — top only',          deadTop + ' cluster',                    '#ec4899')}
        ${cell('Dead-end — bottom only',       deadBot + ' cluster',                    '#f97316')}
        ${cell('Bottleneck list (capped)',     bnEdges.length,                          '#dc2626')}
        ${cell('Below-threshold bn (uncapped)', nBnBelow ?? '—',                       '#dc2626')}
        ${cell('Narrowest A/r²',               typeof narrowestNorm === 'number' ? fmt(narrowestNorm, 5) : '—', '#dc2626')}
        ${cell('Narrowest area',               typeof narrowest === 'number' ? fmt(narrowest, 5) + ' μm²' : '—', '#dc2626')}
        ${cell('Corpus median A/r²',           typeof medianNorm === 'number' ? fmt(medianNorm, 4) : '—', '#444')}
        ${cell('bn threshold (10% × median)',  typeof thresholdNorm === 'number' ? fmt(thresholdNorm, 4) : '—', '#444')}
        ${cell('Median × 10% rule',            'A/r² < threshold = narrow',             '#9ca3af')}
      </div>

      <div style="border-top:1px solid #e5e7eb;padding-top:12px">
        <div style="font-size:12px;color:#374151;font-weight:600;margin-bottom:8px">
          📥 다운로드 — 파일별로 따로 (5종)
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          ${dlBtn('csv_particles', '#059669', 'CSV particles', 'id, x, y, z, radius, role')}
          ${dlBtn('csv_bn',        '#b91c1c', 'CSV bottleneck', 'id1, id2, area_um2, area_norm, r_min_um (+ header meta)')}
          ${dlBtn('csv_clusters',  '#7c3aed', 'CSV clusters',   'dead-end clusters: idx, type, size, ids')}
          ${dlBtn('png_zprofile',  '#2563eb', 'PNG z-profile',  '깊이별 cut / bn / dead-end 분포 차트')}
          ${dlBtn('png_stats',     '#374151', 'PNG stats',      '요약 통계 카드 (corpus percentile 포함)')}
        </div>
        <div style="margin-top:8px;font-size:11px;color:#6b7280;line-height:1.5">
          PNG stats는 corpus 비교 (cut_fraction / bn_below_frac percentile 막대)
          포함 — 27개 percolating case 중 이 case의 상대적 위치를 보여줍니다.<br>
          모든 파일은 클라이언트에서 실시간 생성. 서버 round-trip 없음.
        </div>
      </div>
    </div>`;
}

function renderBrittleTable(profile) {
  const stages = ['intact','microcrack','multicrack','fragmentation','pulverization'];
  const stageColor = {
    intact: '#d9d9d9', microcrack: '#ffeda0', multicrack: '#feb24c',
    fragmentation: '#f03b20', pulverization: '#800026',
  };
  const centers = profile.bin_centers_um || [];
  const edges   = profile.bin_edges_um   || [];
  const meanM   = profile.mean_m         || [];
  const cAll    = profile.counts         || {};
  const fmt = (x, d=2) => (typeof x === 'number' ? x.toFixed(d) : x);
  let html = `<table style="border-collapse:collapse;width:100%;font:11px 'JetBrains Mono',monospace;color:#222;background:#fff">
    <thead style="background:#f3f4f6;position:sticky;top:0">
      <tr>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">z<br>(µm)</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">z range<br>(µm)</th>`;
  stages.forEach(s => {
    html += `<th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd;background:${stageColor[s]};color:${s==='pulverization'?'#fff':'#000'}">${s}</th>`;
  });
  html += `<th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">total</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">damaged %</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">mean F/P_c</th>
      </tr></thead><tbody>`;
  for (let i = 0; i < centers.length; i++) {
    const ni = (cAll.intact||[])[i]||0, nu = (cAll.microcrack||[])[i]||0,
          nm = (cAll.multicrack||[])[i]||0, nf = (cAll.fragmentation||[])[i]||0,
          np = (cAll.pulverization||[])[i]||0;
    const tot = ni+nu+nm+nf+np;
    const dam = nu+nm+nf+np;
    const dpct = tot ? (100*dam/tot) : 0;
    html += `<tr${i%2 ? ' style="background:#fafafa"':''}>
      <td style="padding:4px 8px;text-align:right">${fmt(centers[i],2)}</td>
      <td style="padding:4px 8px;text-align:right;color:#777">${fmt(edges[i],2)}–${fmt(edges[i+1],2)}</td>
      <td style="padding:4px 8px;text-align:right">${ni}</td>
      <td style="padding:4px 8px;text-align:right">${nu}</td>
      <td style="padding:4px 8px;text-align:right">${nm}</td>
      <td style="padding:4px 8px;text-align:right">${nf}</td>
      <td style="padding:4px 8px;text-align:right">${np}</td>
      <td style="padding:4px 8px;text-align:right;font-weight:600">${tot}</td>
      <td style="padding:4px 8px;text-align:right">${dpct.toFixed(1)}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(meanM[i],3)}</td>
    </tr>`;
  }
  return html + '</tbody></table>';
}

function renderStressTable(profile) {
  const brackets = ['low','mid-low','mid','mid-high','high'];
  const brColors = {
    'low':       '#3b4cc0', 'mid-low':  '#7d97c5', 'mid': '#dddddd',
    'mid-high':  '#d6604d', 'high':     '#b40426',
  };
  const centers = profile.bin_centers_um || [];
  const edges   = profile.bin_edges_um   || [];
  const mean_   = profile.mean_MPa       || [];
  const med_    = profile.median_MPa     || [];
  const p95_    = profile.p95_MPa        || [];
  const max_    = profile.max_MPa        || [];
  const cpT     = profile.counts_per_type   || {};
  const cpB     = profile.counts_by_bracket || {};
  const fmt = (x, d=1) => (typeof x === 'number' ? x.toFixed(d) : x);
  let html = `<table style="border-collapse:collapse;width:100%;font:11px 'JetBrains Mono',monospace;color:#222;background:#fff">
    <thead style="background:#f3f4f6;position:sticky;top:0">
      <tr>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">z<br>(µm)</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">N</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">mean<br>MPa</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">median<br>MPa</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">p95<br>MPa</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">max<br>MPa</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">AM_P</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">AM_S</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">SE</th>`;
  brackets.forEach(b => {
    html += `<th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd;background:${brColors[b]};color:${(b==='mid')?'#000':'#fff'}">${b}</th>`;
  });
  html += `</tr></thead><tbody>`;
  for (let i = 0; i < centers.length; i++) {
    const nP = (cpT.AM_P||[])[i]||0, nS = (cpT.AM_S||[])[i]||0, nE = (cpT.SE||[])[i]||0;
    const tot = nP + nS + nE;
    html += `<tr${i%2 ? ' style="background:#fafafa"':''}>
      <td style="padding:4px 8px;text-align:right">${fmt(centers[i],1)}</td>
      <td style="padding:4px 8px;text-align:right;font-weight:600">${tot}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(mean_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(med_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(p95_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(max_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${nP}</td>
      <td style="padding:4px 8px;text-align:right">${nS}</td>
      <td style="padding:4px 8px;text-align:right">${nE}</td>`;
    brackets.forEach(b => {
      html += `<td style="padding:4px 8px;text-align:right">${(cpB[b]||[])[i]||0}</td>`;
    });
    html += '</tr>';
  }
  return html + '</tbody></table>';
}


/* Coverage table renderer for the Z-profile Data Hub.  Uses
 * ColorBrewer RdYlGn 5-class band colour headers so each bracket
 * column reads as the same bracket the 3D viewer paints. */
function renderCoverageTable(profile) {
  const bands = ['critical','low','mid','high','optimal'];
  const bandColors = {
    critical: '#d7191c', low: '#fdae61', mid: '#ffffbf',
    high:     '#a6d96a', optimal: '#1a9641',
  };
  const types = ['AM_P','AM_S'];
  const typeColors = { 'AM_P': '#444', 'AM_S': '#888' };

  const centers = profile.bin_centers_um || [];
  const edges   = profile.bin_edges_um   || [];
  const mean_   = profile.mean_pct       || [];
  const med_    = profile.median_pct     || [];
  const p5_     = profile.p5_pct         || [];
  const p95_    = profile.p95_pct        || [];
  const cpT     = profile.counts_per_type || {};
  const cpB     = profile.counts_by_band  || {};
  const fmt = (x, d=1) => (typeof x === 'number' ? x.toFixed(d) : x);

  let html = `<table style="border-collapse:collapse;width:100%;font:11px 'JetBrains Mono',monospace;color:#222;background:#fff">
    <thead style="background:#f3f4f6;position:sticky;top:0">
      <tr>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">z<br>(µm)</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">N</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">mean<br>%</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">median<br>%</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">p5<br>%</th>
        <th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd">p95<br>%</th>`;
  types.forEach(t => {
    html += `<th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd;background:${typeColors[t]};color:#fff">${t}</th>`;
  });
  bands.forEach(b => {
    const txtColor = (b === 'mid') ? '#000' : '#fff';
    html += `<th style="padding:6px 8px;text-align:right;border-bottom:1px solid #ddd;background:${bandColors[b]};color:${txtColor}">${b}</th>`;
  });
  html += `</tr></thead><tbody>`;

  for (let i = 0; i < centers.length; i++) {
    const nP = (cpT.AM_P||[])[i]||0, nS = (cpT.AM_S||[])[i]||0;
    const tot = nP + nS;
    html += `<tr${i%2 ? ' style="background:#fafafa"':''}>
      <td style="padding:4px 8px;text-align:right">${fmt(centers[i],1)}</td>
      <td style="padding:4px 8px;text-align:right;font-weight:600">${tot}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(mean_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(med_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(p5_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${fmt(p95_[i])}</td>
      <td style="padding:4px 8px;text-align:right">${nP}</td>
      <td style="padding:4px 8px;text-align:right">${nS}</td>`;
    bands.forEach(b => {
      html += `<td style="padding:4px 8px;text-align:right">${(cpB[b]||[])[i]||0}</td>`;
    });
    html += '</tr>';
  }
  return html + '</tbody></table>';
}
