#!/usr/bin/env python3
"""Test-only stand-ins for two W_ad modules that are NOT in this repository.

이 리포에는 ``carbon_peel_stage6_bonus_run.py`` 와 ``carbon_peel_stage7_physics_run.py`` 의
원본이 없다 (agy 로컬 작업 폴더에만 있다 · 대응표
``docs/collab/claude_to_agy/20261206-2010_intake-master-handoff-sha-map.md`` ·
허용목록 ``docs/reviews/doc_refs_allowlist.tsv`` 의 ``external`` 줄).  그래서
``carbon_peel_followup_23run_pack.py`` 는 이 리포에서 import 조차 되지 않는다.

이 모듈은 **시험 전용 대역** 이다:

* ``install_if_missing()`` 는 원본 모듈이 import 경로에 **없을 때만** 대역을 ``sys.modules`` 에
  넣는다.  원본이 있는 기계 (서버 · agy PC 의 번들) 에서는 아무것도 하지 않는다.
* 대역은 팩이 부르는 함수의 **모양** 만 흉내 낸다 (물리 아님 · LAMMPS 덱 아님).
  - s101 초기 CNF = 리포의 정본 정착 CNF (``_settled_nonwoven_cnf_s101.json``) 의 원자 번호 ·
    종류 · 섬유 · 지름 · 밀도 · 섬유 안 결합 · 각도를 그대로 쓴다.
  - s202 · s303 = 같은 위상에 시드별 결정적 섭동 (주기 중복 검사를 넘을 만큼).
  - Ag–C 층 = 실제 ``carbon_peel_stage1_run.build_stage1_bed`` 의 CB · Ag 입자를 옮겨 붙인 것.
  - Stage 7 덱 = Stage 7B 가 찾는 문자열 (그립 블록 · 제하 블록) 을 품은 **가짜 덱 글**
    (모의 LAMMPS 실행기가 표지 문자열만 본다).
* 대역으로 통과한 시험은 원본 모듈로 통과한다는 증거가 **아니다**.  원본이 있는 곳에서
  같은 시험을 다시 돌려야 한다 (등록 문서의 서버 절차).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
import sys
import types
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
CANONICAL_S101_REL = Path("docs/reviews/dft_carbon_peel_stage6_bonus_20261201/_settled_nonwoven_cnf_s101.json")

STANDIN_MODULE_NAMES = ("carbon_peel_stage6_bonus_run", "carbon_peel_stage7_physics_run")
STANDINS_ACTIVE: dict[str, bool] = {name: False for name in STANDIN_MODULE_NAMES}
_STANDIN_TAG = "TEST_STANDIN_NOT_PRODUCTION"


def _standin_source_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Stand-in for carbon_peel_stage6_bonus_run (s6)
# ---------------------------------------------------------------------------
_CANON_CACHE: dict[str, Any] | None = None


def _canonical_s101() -> dict[str, Any]:
    global _CANON_CACHE
    if _CANON_CACHE is None:
        _CANON_CACHE = json.loads((REPO_ROOT / CANONICAL_S101_REL).read_text(encoding="utf-8"))
    return _CANON_CACHE


def build_nonwoven_initial_cnf(seed: int = 101) -> dict[str, Any]:
    """Stand-in: canonical s101 topology; seeds != 101 get a deterministic non-rigid perturbation."""
    canon = _canonical_s101()
    lx, ly = float(canon["Lx"]), float(canon["Ly"])
    atoms: list[tuple[Any, ...]] = []
    if int(seed) == 101:
        for a in canon["atoms"]:
            atoms.append((int(a[0]), int(a[1]), float(a[2]), float(a[3]), float(a[4]), float(a[5]), float(a[6]), int(a[7])))
        angles = [float(v) for v in canon["angles_deg"]]
    else:
        rng = random.Random(int(seed) * 7919)
        dx = 0.137 * (int(seed) % 11)
        dy = 0.091 * (int(seed) % 13)
        for a in canon["atoms"]:
            x = (float(a[2]) + dx) % lx
            y = (float(a[3]) + dy) % ly
            z = float(a[4]) + 0.002 + 0.03 * rng.random()
            atoms.append((int(a[0]), int(a[1]), round(x, 6), round(y, 6), round(z, 6), float(a[5]), float(a[6]), int(a[7])))
        # 정본 시험 test_20 · test_23 이 쓰는 성질: 섬유 각도 목록은 시드와 무관 (원본 모듈 동작 [추정])
        angles = [float(v) for v in canon["angles_deg"]]
    intra = [tuple(int(t) for t in b) for b in canon["bonds"] if int(b[0]) == 1]
    z_max = max(a[4] + 0.5 * a[5] for a in atoms)
    return {
        "Lx": lx,
        "Ly": ly,
        "A_app_um2": float(canon["A_app_um2"]),
        "z_cnf_max_init": z_max,
        "z_top_start": z_max + 0.05,
        "z_box_hi": z_max + 1.20,
        "n_cnf": len(atoms),
        "n_cb": 0,
        "n_ag": 0,
        "n_total": len(atoms),
        "n_bonds": len(intra),
        "angles_deg": angles,
        "atoms": atoms,
        "bonds": intra,
        "standin": _STANDIN_TAG,
    }


def add_agc_layer_on_cnf(settled_nw: dict[str, Any], seed: int = 101) -> dict[str, Any]:
    """Stand-in: put the real Stage 1 CB+Ag particles (1797 + 1146) on top of the given CNF mat."""
    import carbon_peel_stage1_run as s1  # real module (in repo)

    s1bed = s1.build_stage1_bed(seed=int(seed), include_agc=True)
    cnf = [tuple(a) for a in settled_nw["atoms"]]
    agc_src = [a for a in s1bed["atoms"] if int(a[1]) in (2, 3)]
    z_top = max(float(a[4]) + 0.5 * float(a[5]) for a in cnf)
    z_lo = min(float(a[4]) - 0.5 * float(a[5]) for a in agc_src)
    shift = z_top + 0.01 - z_lo
    next_id = max(int(a[0]) for a in cnf) + 1
    agc = [
        (next_id + k, int(a[1]), float(a[2]), float(a[3]), float(a[4]) + shift, float(a[5]), float(a[6]), 0)
        for k, a in enumerate(agc_src)
    ]
    atoms = cnf + agc
    bonds = [tuple(int(t) for t in b) for b in settled_nw["bonds"]]
    z_all_top = max(float(a[4]) + 0.5 * float(a[5]) for a in atoms)
    z_box_hi = z_all_top + 1.5
    return {
        "Lx": float(settled_nw["Lx"]),
        "Ly": float(settled_nw["Ly"]),
        "A_app_um2": float(settled_nw["A_app_um2"]),
        "z_cnf_max_init": z_top,
        "z_top_start": z_all_top + 0.05,
        "z_box_hi": z_box_hi,
        "n_cnf": len(cnf),
        "n_cb": sum(1 for a in agc if a[1] == 2),
        "n_ag": sum(1 for a in agc if a[1] == 3),
        "n_total": len(atoms),
        "n_bonds": len(bonds),
        "bot_grip_ids": list(settled_nw["bot_grip_ids"]),
        "atoms": atoms,
        "bonds": bonds,
        "standin": _STANDIN_TAG,
    }


def parse_states(stdout_text: str) -> dict[str, dict[str, float]]:
    """Stand-in: STATE_<KEY> k=v ... lines -> {STATE_<KEY>: {k: float}} (last line wins)."""
    out: dict[str, dict[str, float]] = {}
    for ln in stdout_text.splitlines():
        s = ln.strip()
        if not s.startswith("STATE_"):
            continue
        parts = s.split()
        d: dict[str, float] = {}
        for tok in parts[1:]:
            if "=" not in tok:
                continue
            k, v = tok.split("=", 1)
            try:
                fv = float(v)
            except ValueError:
                continue
            if math.isfinite(fv):
                d[k] = fv
        out[parts[0]] = d
    return out


def gravity_settle_nonwoven_cnf(*_args: Any, **_kwargs: Any) -> dict[str, Any]:
    raise RuntimeError("test stand-in: gravity_settle_nonwoven_cnf is not available (real module missing)")


# ---------------------------------------------------------------------------
# Stand-in for carbon_peel_stage7_physics_run (s7)
# ---------------------------------------------------------------------------
def _s7b_anchor_block(var_name: str) -> str:
    """Return the exact anchor text Stage 7B looks for (read from the real s7b source, not copied)."""
    src = (SCRIPT_DIR / "carbon_peel_stage7b_multiseed_run.py").read_text(encoding="utf-8")
    marker = f'{var_name} = """'
    i0 = src.index(marker) + len(marker)
    i1 = src.index('"""', i0)
    return src[i0:i1]


def write_lammps_data_ntypes(bed: dict[str, Any], path: Path, n_bond_types: int = 2) -> None:
    lines = [
        f"STAND-IN data file ({_STANDIN_TAG})",
        "",
        f"{bed['n_total']} atoms",
        f"{bed['n_bonds']} bonds",
        "3 atom types",
        f"{int(n_bond_types)} bond types",
        "",
        f"0.0 {float(bed['Lx']):.8f} xlo xhi",
        f"0.0 {float(bed['Ly']):.8f} ylo yhi",
        f"-0.25 {float(bed['z_box_hi']):.8f} zlo zhi",
        "",
        "Atoms # bpm/sphere",
        "",
    ]
    for aid, atype, x, y, z, diam, rho, mol in bed["atoms"]:
        lines.append(f"{aid} {mol} {atype} {diam:.8f} {rho:.6f} {x:.8f} {y:.8f} {z:.8f}")
    lines += ["", "Bonds", ""]
    for bi, (bt, a1, a2) in enumerate(bed["bonds"], 1):
        lines.append(f"{bi} {bt} {a1} {a2}")
    lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def extract_first_dump_frame(src_path: Path, dst_path: Path) -> int:
    lines = Path(src_path).read_text(encoding="utf-8").splitlines(keepends=True)
    starts = [i for i, ln in enumerate(lines) if ln.strip() == "ITEM: TIMESTEP"]
    if not starts:
        raise ValueError(f"No ITEM: TIMESTEP frames found in {src_path}")
    ends = starts[1:] + [len(lines)]
    Path(dst_path).parent.mkdir(parents=True, exist_ok=True)
    Path(dst_path).write_text("".join(lines[starts[0] : ends[0]]), encoding="utf-8", newline="\n")
    return len(starts)


def build_stage7_peel_deck(spec: dict[str, Any], bed: dict[str, Any], ptbl: Any) -> str:
    """Stand-in deck TEXT only (never run): carries the markers the mock LAMMPS runner reads."""
    p_lam = float(spec["P_form_MPa"])
    return "\n".join(
        [
            f"# {_STANDIN_TAG} Stage 7 deck (text only; real carbon_peel_stage7_physics_run missing)",
            f"# case {spec['case_id']} seed {int(spec['seed'])}",
            f"# B2 P_lam={p_lam:.1f} MPa",
            f"# n_total {bed['n_total']} A_app {float(bed['A_app_um2']):.4f}",
            _s7b_anchor_block("old_grip"),
            "",
            _s7b_anchor_block("old_u"),
            "",
            "dump_modify dpair_pk first yes",
            'fix ftrace all print 200 "$(step) ${t_us} ${disp_band} ${disp_grip} ${F_top} ${F_bot} $(ke)" file pull_trace.txt',
            "",
        ]
    )


# ---------------------------------------------------------------------------
# Installer
# ---------------------------------------------------------------------------
def install_if_missing() -> dict[str, bool]:
    """Register stand-ins ONLY for modules that cannot be found on the import path."""
    for name in STANDIN_MODULE_NAMES:
        if name in sys.modules:
            continue
        if importlib.util.find_spec(name) is not None:
            continue
        mod = types.ModuleType(name)
        mod.__doc__ = f"{_STANDIN_TAG}: stand-in for missing {name}"
        mod.__file__ = __file__
        if name == "carbon_peel_stage6_bonus_run":
            for fn in (build_nonwoven_initial_cnf, add_agc_layer_on_cnf, parse_states, gravity_settle_nonwoven_cnf):
                setattr(mod, fn.__name__, fn)
        else:
            for fn in (write_lammps_data_ntypes, extract_first_dump_frame, build_stage7_peel_deck):
                setattr(mod, fn.__name__, fn)
        mod.IS_TEST_STANDIN = True
        sys.modules[name] = mod
        STANDINS_ACTIVE[name] = True
        print(f"[TEST-STANDIN] {name} missing -> using {Path(__file__).name} (test only)", file=sys.stderr, flush=True)
    return dict(STANDINS_ACTIVE)


def any_active() -> bool:
    return any(STANDINS_ACTIVE.values())


def patch_pack_code_hashes(pack_mod: Any) -> None:
    """When stand-ins are active, hash a labelled token for the missing source files (pack needs 10 files)."""
    if not any_active():
        return
    orig = pack_mod.collect_code_hashes
    if getattr(orig, "_wad_standin_wrapped", False):
        return
    tag_sha = _standin_source_sha256()

    def _collect() -> dict[str, str]:
        out: dict[str, str] = {}
        for name in pack_mod.SOURCE_SCRIPTS_FOR_HASH:
            p = pack_mod.SCRIPT_DIR / name
            if p.is_file():
                out[name] = pack_mod._sha256_file(p)
            elif name[:-3] in STANDIN_MODULE_NAMES and STANDINS_ACTIVE.get(name[:-3]):
                out[name] = hashlib.sha256(f"{_STANDIN_TAG}:{name}:{tag_sha}".encode("utf-8")).hexdigest()
            else:
                raise FileNotFoundError(f"Required script missing: {p}")
        return out

    _collect._wad_standin_wrapped = True  # type: ignore[attr-defined]
    pack_mod.collect_code_hashes = _collect
