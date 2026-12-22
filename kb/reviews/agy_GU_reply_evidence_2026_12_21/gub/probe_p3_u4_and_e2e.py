#!/tmp/venv_agy_theta/bin/python
"""GU-B P3 (U4) Red-Team + Independent E2E Chain (4a09b2d70 -> §4 -> §4-1 -> §5 + real v1-judge).
Strict hygiene: RFC test addresses, fake user alice, fake host node01, zero real V1 values.
Never modifies /tmp/gu_review_7c8400ae7.
"""

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = "/tmp/gu_review_7c8400ae7"
THETA_DOC = os.path.join(ROOT, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
OUT_JSON = "/tmp/gu_probe_B/p3_u4_e2e_report.json"
BRANCH = "claude/evac-2026-12-16"
RUN_ID = "20261221_120000"
RUN_NAME = f"gbthv1_{RUN_ID}"
VOID_RUN = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_SENTINEL = b"GU_PROBE_B_VOID_STUB_SENTINEL\n"

sys.path.insert(0, os.path.join(ROOT, "tools/wad"))
import gb_theta_uma as T  # noqa: E402
import relax_uma_d3 as U  # noqa: E402


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def extract_sections():
    lines = open(THETA_DOC, encoding="utf-8").read().splitlines()
    s4 = "\n".join(lines[284:954]) + "\n"
    s41 = "\n".join(lines[969:1002]) + "\n"
    s5 = "\n".join(lines[1033:1145]) + "\n"
    # Extract CR from §4 (L846-L872) and §5 (L1083-L1109)
    cr4_lines = lines[845:872]
    cr5_lines = lines[1082:1109]
    assert cr4_lines[0].startswith("CR='") and cr4_lines[-1].endswith("'")
    assert cr5_lines[0].startswith("CR='") and cr5_lines[-1].endswith("'")
    cr4 = "\n".join([cr4_lines[0][4:]] + cr4_lines[1:-1] + [cr4_lines[-1][:-1]])
    cr5 = "\n".join([cr5_lines[0][4:]] + cr5_lines[1:-1] + [cr5_lines[-1][:-1]])
    return s4, s41, s5, cr4, cr5


def run_cr(cr_src, card_raw, rn, sh):
    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as tf:
        tf.write(card_raw if isinstance(card_raw, bytes) else card_raw.encode("utf-8"))
        tp = tf.name
    try:
        p = subprocess.run(
            ["/tmp/venv_agy_theta/bin/python", "-I", "-c", cr_src, tp, rn, sh],
            capture_output=True, text=True
        )
        return p.returncode, (p.stdout + p.stderr).strip()
    finally:
        os.unlink(tp)


def test_cr_unit(cr4, cr5):
    good_sha = "1" * 64
    other_sha = "2" * 64
    cases = {
        "u01_exact_match": (json.dumps({"V1_기록_봉인 (test)": {"런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u02_same_run_diff_seal": (json.dumps({"V1_기록_봉인 (test)": {"런": RUN_NAME, "봉인_sha256": other_sha}}), RUN_NAME, good_sha),
        "u03_diff_run_same_seal": (json.dumps({"V1_기록_봉인 (test)": {"런": "gbthv1_20261221_111111", "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u04_dup_top_key": ('{"a": 1, "a": 2, "V1_기록_봉인": {"런": "' + RUN_NAME + '", "봉인_sha256": "' + good_sha + '"}}', RUN_NAME, good_sha),
        "u05_dup_inner_key": ('{"V1_기록_봉인": {"런": "' + RUN_NAME + '", "봉인_sha256": "' + other_sha + '", "봉인_sha256": "' + good_sha + '"}}', RUN_NAME, good_sha),
        "u06_dup_nested_unrelated": ('{"meta": {"x": 1, "x": 2}, "V1_기록_봉인": {"런": "' + RUN_NAME + '", "봉인_sha256": "' + good_sha + '"}}', RUN_NAME, good_sha),
        "u07_zero_keys": (json.dumps({"other": {"런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u08_two_keys": (json.dumps({"V1_기록_봉인_1": {"런": RUN_NAME, "봉인_sha256": good_sha}, "V1_기록_봉인_2": {"런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u09_nested_only": (json.dumps({"outer": {"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": good_sha}}}), RUN_NAME, good_sha),
        "u10_top_list": (json.dumps([{"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": good_sha}}]), RUN_NAME, good_sha),
        "u11_top_null": ("null", RUN_NAME, good_sha),
        "u12_val_list": (json.dumps({"V1_기록_봉인": [RUN_NAME, good_sha]}), RUN_NAME, good_sha),
        "u13_val_null": (json.dumps({"V1_기록_봉인": None}), RUN_NAME, good_sha),
        "u14_run_wrong_type_int": (json.dumps({"V1_기록_봉인": {"런": 123, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u15_sha_wrong_type_null": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": None}}), RUN_NAME, good_sha),
        "u16_sha_wrong_type_list": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": [good_sha]}}), RUN_NAME, good_sha),
        "u17_card_sha_upper": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": "A" * 64}}), RUN_NAME, "a" * 64),
        "u18_arg_sha_upper": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": "A" * 64}}), RUN_NAME, "A" * 64),
        "u19_card_sha_whitespace": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": " " + good_sha}}), RUN_NAME, good_sha),
        "u20_card_sha_non64hex": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": "g" * 64}}), RUN_NAME, good_sha),
        "u21_arg_trailing_nl": (json.dumps({"V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME + "\n", good_sha),
        "u22_sha_elsewhere_only": (json.dumps({"memo": good_sha, "V1_기록_봉인": {"런": RUN_NAME, "봉인_sha256": other_sha}}), RUN_NAME, good_sha),
        "u23_status_void": (json.dumps({"V1_기록_봉인 (무효)": {"status": "void", "런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u24_status_superseded": (json.dumps({"V1_기록_봉인 (superseded)": {"status": "superseded", "런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
        "u25_status_draft": (json.dumps({"V1_기록_봉인 (draft)": {"status": "draft", "런": RUN_NAME, "봉인_sha256": good_sha}}), RUN_NAME, good_sha),
    }
    out = {"cr4_equals_cr5": cr4 == cr5, "cases": {}}
    for k, (raw, rn, sh) in cases.items():
        rc, msg = run_cr(cr4, raw, rn, sh)
        out["cases"][k] = {"rc": rc, "msg": msg}
    return out


def build_synthetic_seal(drv_sha, ck_sha):
    """Build a 100% synthetic v1_uma_energies.json (zero real V1 numbers, constant dummy 0.0 eV)
    that passes all structural/provenance checks of real gb_theta_uma.py v1-judge."""
    ref_shas, ref_man = T.stage1_ref_shas()
    w_sha = "e" * 64
    aux_loads = [
        {"relpath": rel, "sha256": h, "count": 1}
        for rel, h in sorted(U._UMA_AUX_PKG_SHA256.items())
    ]
    main_pts = [p for p in ref_man["points"] if p.get("kind") == "main"]
    pts = []
    for p in main_pts:
        tag = p["tag"]
        pts.append({
            "tag": tag,
            "delta_A": float(p["delta_A"]),
            "in_sha256": ref_shas[tag + ".in"],
            "E_eV": 0.0,  # Pure synthetic placeholder (zero real V1 value)
        })
    seal = {
        "schema": T.V1_SCHEMA,
        "driver_sha256": drv_sha,
        "area_A2": float(ref_man["area_A2"]),
        "inputs_sha256": ref_shas,
        "calc": {
            "calc": "uma",
            "model": "uma-s-1p1",
            "task": "omat",
            "inference_settings": "default",
            "fairchem.core": U._UMA_PROVEN_FAIRCHEM_VERSION,
            "checkpoint_sha256": ck_sha,
            "loaded_checkpoint_sha256": ck_sha,
            "loaded_checkpoint_conflicts": [],
            "checkpoint": {
                "path": "~/.cache/fairchem/uma-s-1p1.pt",
                "sha256": ck_sha,
                "bytes": 1173759575,
                "source": "loaded_calc",
            },
            "loaded_checkpoint_evidence": {
                "successful_loads": 1,
                "failed_loads": 0,
                "verified_load_kind": "load_predict_unit+torch_load",
                "verified_read_sha256": ck_sha,
                "checkpoint_weights_sha256": w_sha,
                "active_model_weights_sha256": w_sha,
                "weights_match": True,
                "weight_param_count": 1,
                "checkpoint_weight_key_count": 1,
                "missing_checkpoint_key_count": 0,
                "extra_live_buffer_keys": [],
                "weight_transform": "model_state_dict->predictor.weights:single_param(w)",
                "pre_eval_weights_verified": True,
                "pre_eval_active_model_weights_sha256": w_sha,
                "pre_seal_weights_verified": True,
                "pre_seal_active_model_weights_sha256": w_sha,
                "aux_package_loads": aux_loads,
            },
        },
        "points": pts,
    }
    raw = (json.dumps(seal, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return raw, sha256_bytes(raw)


def git(cwd, *args, check=True, env=None):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=check, env=env)


def make_shims(shim_dir, home_dir):
    os.makedirs(shim_dir, exist_ok=True)
    # 1. python3 -> venv python (with numpy + ase)
    os.symlink("/tmp/venv_agy_theta/bin/python", os.path.join(shim_dir, "python3"))
    # 2. id / hostname / getent / tmux (strict RFC/fake hygiene!)
    shims = {
        "id": '#!/bin/sh\nif [ "$1" = "-un" ]; then echo alice; else exec /usr/bin/id "$@"; fi\n',
        "hostname": '#!/bin/sh\ncase "$1" in -I) echo "192.0.2.10";; -s) echo "node01";; *) echo "node01.example.invalid";; esac\n',
        "getent": f'#!/bin/sh\nif [ "$1" = "passwd" ]; then echo "alice:x:1000:1000:::{home_dir}:/bin/bash" | sed "s/:::/::/"; else exec /usr/bin/getent "$@"; fi\n',
        "tmux": '#!/bin/sh\nexit 1\n',
        # sha256sum shim: returns VOID_SHA ONLY for the exact VOID_SENTINEL stdin, else delegates to real /usr/bin/sha256sum
        "sha256sum": (
            '#!/tmp/venv_agy_theta/bin/python\n'
            'import os, sys, subprocess\n'
            f'SENT = {VOID_SENTINEL!r}\n'
            f'VSHA = {VOID_SHA!r}\n'
            'if len(sys.argv) == 1:\n'
            '    data = sys.stdin.buffer.read()\n'
            '    if data == SENT:\n'
            '        print(VSHA + "  -")\n'
            '        sys.exit(0)\n'
            '    p = subprocess.run(["/usr/bin/sha256sum"], input=data)\n'
            '    sys.exit(p.returncode)\n'
            'os.execv("/usr/bin/sha256sum", ["/usr/bin/sha256sum"] + sys.argv[1:])\n'
        ),
    }
    for name, body in shims.items():
        p = os.path.join(shim_dir, name)
        open(p, "w", encoding="utf-8").write(body)
        os.chmod(p, 0o755)


def setup_e2e_env(td, seal_bytes, seal_sha, card_mutator=None, add_open_items=True, run_id=RUN_ID):
    """Create isolated bare origin + kgy worktree + cloud clone rooted at commit 4a09b2d70,
    plus synthetic V1 run folder under ~/work/runs/gbthv1_<run_id>."""
    home = os.path.join(td, "home")
    shim = os.path.join(td, "shim")
    origin = os.path.join(td, "origin.git")
    kgy_wt = os.path.join(home, "work", "wt_gbth")
    cloud = os.path.join(td, "cloud")
    os.makedirs(os.path.join(home, "work", "runs"), exist_ok=True)
    make_shims(shim, home)

    # Verify 4a09b2d70 full commit sha and frozen hashes
    c4a = git(ROOT, "rev-parse", "4a09b2d70").stdout.strip()
    runner_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:tools/wad/run_gb_theta_uma_kgy.sh"])
    drv_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:tools/wad/gb_theta_uma.py"])
    doc_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"]).decode("utf-8")
    # Extract §2 sha256 at 4a09b2d70
    m_s2 = re.search(r"## 2\. 제출 블록.*?```bash\n(.*?)\n```", doc_4a, re.S)
    s2_sha_4a = sha256_bytes((m_s2.group(1) + "\n").encode("utf-8")) if m_s2 else None
    m_cs = re.search(r"^CODE_SHA=([0-9a-f]{64})$", doc_4a, re.M)
    code_sha_4a = m_cs.group(1)
    drv_sha_4a = sha256_bytes(drv_4a)
    run_sha_4a = sha256_bytes(runner_4a)

    # Create bare origin with branch claude/evac-2026-12-16 at 4a09b2d70
    subprocess.run(["git", "init", "--bare", "-q", origin], check=True)
    subprocess.run(["git", "-C", ROOT, "push", "-q", origin, f"{c4a}:refs/heads/{BRANCH}"], check=True)

    # Clone cloud workspace and register synthetic V1_기록_봉인 + open_items on top of 4a09b2d70
    subprocess.run(["git", "clone", "-q", "-b", BRANCH, origin, cloud], check=True)
    git(cloud, "config", "user.name", "main")
    git(cloud, "config", "user.email", "main@example.invalid")
    card_path = os.path.join(cloud, CARD_REL)
    card_obj = json.load(open(card_path, encoding="utf-8"))
    # Remove any pre-existing V1_기록_봉인* keys
    for k in [k for k in list(card_obj) if k.startswith("V1_기록_봉인")]:
        del card_obj[k]
    card_obj["V1_기록_봉인 (synthetic E2E)"] = {
        "런": f"gbthv1_{run_id}",
        "봉인_sha256": seal_sha,
    }
    if card_mutator:
        card_mutator(card_obj)
    open(card_path, "w", encoding="utf-8").write(json.dumps(card_obj, ensure_ascii=False, indent=1) + "\n")
    if add_open_items:
        oi_path = os.path.join(cloud, "kb/open_items.md")
        with open(oi_path, "a", encoding="utf-8") as fh:
            fh.write(f"\n- synthetic E2E record gbthv1_{run_id} seal {seal_sha}\n")
    git(cloud, "add", CARD_REL, "kb/open_items.md")
    git(cloud, "commit", "-q", "-m", "synthetic E2E V1 record pair")
    git(cloud, "push", "-q", "origin", BRANCH)
    pre_collect_origin_tip = git(origin, "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()

    # Clone kgy worktree ~/work/wt_gbth
    subprocess.run(["git", "clone", "-q", "-b", BRANCH, origin, kgy_wt], check=True)
    git(kgy_wt, "config", "user.name", "alice")
    git(kgy_wt, "config", "user.email", "alice@example.invalid")

    # Populate VOID run stub in ~/work/runs/gbthv1_20261218_091154
    vdir = os.path.join(home, "work", "runs", VOID_RUN, "out")
    os.makedirs(vdir, exist_ok=True)
    open(os.path.join(vdir, "v1_uma_energies.json"), "wb").write(VOID_SENTINEL)

    # Populate synthetic V1 run folder ~/work/runs/gbthv1_<run_id>
    rdir = os.path.join(home, "work", "runs", f"gbthv1_{run_id}")
    os.makedirs(os.path.join(rdir, "in"), exist_ok=True)
    os.makedirs(os.path.join(rdir, "out"), exist_ok=True)
    # Copy stage-1 pinned inputs from 4a09b2d70 checkout (cloud)
    inp_src = os.path.join(cloud, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25")
    for fn in os.listdir(inp_src):
        shutil.copy2(os.path.join(inp_src, fn), os.path.join(rdir, "in", fn))
    # Write seal + .sha256
    open(os.path.join(rdir, "out", "v1_uma_energies.json"), "wb").write(seal_bytes)
    open(os.path.join(rdir, "out", "v1_uma_energies.json.sha256"), "w", encoding="utf-8").write(f"{seal_sha}  v1_uma_energies.json\n")
    # Write required run records (no leaks; home path included in chain.log to also verify redaction!)
    open(os.path.join(rdir, "done.txt"), "w", encoding="utf-8").write(
        "RC=0 WALL_S=42 START=2026-12-21T12:00:00+0900 END=2026-12-21T12:00:42+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n"
    )
    open(os.path.join(rdir, "node.txt"), "w", encoding="utf-8").write(
        "공유 RTX 3090 한 장\n"
        f"commit {c4a} · 드라이버 sha256 {drv_sha_4a}\n"
        f"실행기 sha256 {run_sha_4a}\n"
        f"코드 사본 sha256 목록 {code_sha_4a} (블록 핀 · 시작 직전 다시 대조)\n"
        "MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
    )
    open(os.path.join(rdir, "gates.txt"), "w", encoding="utf-8").write("all gates ok\n")
    open(os.path.join(rdir, "chain.log"), "w", encoding="utf-8").write(f"[2026-12-21 12:00:00] workdir={home}/work/runs/gbthv1_{run_id}\n")
    open(os.path.join(rdir, "run.log"), "w", encoding="utf-8").write("synthetic run complete\n")
    open(os.path.join(rdir, "preflight.log"), "w", encoding="utf-8").write("preflight ok\n")
    open(os.path.join(rdir, "out", "progress.txt"), "w", encoding="utf-8").write(
        f"mode=v1-run\nverdict=봉인 끝\nsealed_sha256={seal_sha}\n"
    )
    open(os.path.join(rdir, "run.pid"), "w", encoding="utf-8").write("999999\n")

    env = {
        "PATH": f"{shim}:/usr/local/bin:/usr/bin:/bin",
        "HOME": home,
        "USER": "alice",
        "LC_ALL": "C.UTF-8",
    }
    return {
        "home": home, "shim": shim, "origin": origin, "kgy_wt": kgy_wt, "cloud": cloud,
        "env": env, "pre_origin_tip": pre_collect_origin_tip,
        "c4a": c4a, "s2_sha_4a": s2_sha_4a, "drv_sha_4a": drv_sha_4a, "run_sha_4a": run_sha_4a,
    }


def main():
    s4, s41, s5, cr4, cr5 = extract_sections()
    drv_sha = sha256_bytes(open(os.path.join(ROOT, "tools/wad/gb_theta_uma.py"), "rb").read())
    ck_sha = T.ledger_ckpt_sha()
    seal_bytes, seal_sha = build_synthetic_seal(drv_sha, ck_sha)

    cr_unit = test_cr_unit(cr4, cr5)
    e2e = {}

    # 1. FULL POSITIVE E2E CHAIN: 4a09b2d70 -> §4 -> §4-1 -> §5 + real v1-judge
    with tempfile.TemporaryDirectory(prefix="gu_e2e_pos_") as td:
        fx = setup_e2e_env(td, seal_bytes, seal_sha)
        # Step A: Run unmodified §4
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        origin_after_s4 = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        lr_after_s4 = git(fx["kgy_wt"], "rev-parse", "-q", "--verify", f"refs/gbthv1/collect/{RUN_ID}", check=False)
        m_dg = re.search(r"ID=([0-9_]+) DG=([0-9a-f]{64})", p4.stdout)
        dg = m_dg.group(2) if m_dg else None

        # Step B: Run unmodified §4-1
        p41 = subprocess.run(
            ["bash", "-c", f"ID={RUN_ID} DG={dg}\n" + s41],
            capture_output=True, text=True, env=fx["env"]
        ) if dg else None
        origin_after_s41 = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        lr_after_s41 = git(fx["kgy_wt"], "rev-parse", "-q", "--verify", f"refs/gbthv1/collect/{RUN_ID}", check=False)

        # Step C: Cloud pull --ff-only + unmodified §5 driving real gb_theta_uma.py v1-judge
        git(fx["cloud"], "pull", "-q", "--ff-only", "origin", BRANCH)
        p5 = subprocess.run(
            ["bash", "-c", f"ID={RUN_ID}; SHA={seal_sha};\n" + s5],
            cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
        )
        # Verify judge output directory created and SHA256SUMS passes (DO NOT read or emit any numeric W values!)
        judge_dirs = [
            d for d in os.listdir(os.path.join(fx["cloud"], "db/raw"))
            if d.startswith(f"dem_req03_gb_theta_v1_kgy_{RUN_ID}_judge_")
        ]
        judge_sums_ok = False
        judge_files = []
        if len(judge_dirs) == 1:
            jpath = os.path.join(fx["cloud"], "db/raw", judge_dirs[0])
            judge_files = sorted(os.listdir(jpath))
            judge_sums_ok = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=jpath).returncode == 0
        # Also verify redacted chain.log in pushed commit has ~ and no real temp home path
        pushed_chain = git(fx["origin"], "cat-file", "blob", f"{origin_after_s41}:db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}/chain.log").stdout

        e2e["positive_chain"] = {
            "c4a_commit": fx["c4a"],
            "s2_sha_at_4a09b2d70": fx["s2_sha_4a"][:16],
            "runner_sha_at_4a09b2d70": fx["run_sha_4a"][:16],
            "s4_rc": p4.returncode,
            "s4_pushed_to_origin": origin_after_s4 != fx["pre_origin_tip"],
            "s4_local_ref_created": lr_after_s4.returncode == 0,
            "s4_dg_emitted": bool(dg),
            "s41_rc": p41.returncode if p41 else None,
            "s41_pushed_to_origin": origin_after_s41 != fx["pre_origin_tip"],
            "s41_local_ref_deleted": lr_after_s41.returncode != 0,
            "redacted_chain_has_tilde": "~/work/runs/" in pushed_chain and fx["home"] not in pushed_chain,
            "s5_rc": p5.returncode,
            "s5_judge_dir_count": len(judge_dirs),
            "s5_judge_files": judge_files,
            "s5_judge_sha256sums_ok": judge_sums_ok,
            "s5_stdout_sanitized": [l for l in p5.stdout.splitlines() if l.startswith(("==", "  v1-judge", "✅", "⛔"))],
        }

    # 2. NEGATIVE E2E 1: Same run name, different seal in card -> §4 stops with ZERO commit/ref/push!
    with tempfile.TemporaryDirectory(prefix="gu_e2e_neg1_") as td:
        def mut_diff_seal(c):
            c["V1_기록_봉인 (synthetic E2E)"]["봉인_sha256"] = "0" * 64
        fx = setup_e2e_env(td, seal_bytes, seal_sha, card_mutator=mut_diff_seal)
        head_before = git(fx["kgy_wt"], "rev-parse", "HEAD").stdout.strip()
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        head_after = git(fx["kgy_wt"], "rev-parse", "HEAD").stdout.strip()
        origin_after = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        lr_exists = git(fx["kgy_wt"], "rev-parse", "-q", "--verify", f"refs/gbthv1/collect/{RUN_ID}", check=False).returncode == 0
        e2e["neg1_s4_same_run_diff_seal"] = {
            "s4_rc": p4.returncode,
            "zero_commit": head_after == head_before,
            "zero_local_ref": not lr_exists,
            "zero_push": origin_after == fx["pre_origin_tip"],
            "stdout_tail": "\n".join(p4.stdout.splitlines()[-4:]),
        }

    # 3. NEGATIVE E2E 2: Different run name, same seal in card -> §4 stops with ZERO commit/ref/push!
    with tempfile.TemporaryDirectory(prefix="gu_e2e_neg2_") as td:
        def mut_diff_run(c):
            c["V1_기록_봉인 (synthetic E2E)"]["런"] = "gbthv1_20261221_111111"
        fx = setup_e2e_env(td, seal_bytes, seal_sha, card_mutator=mut_diff_run)
        head_before = git(fx["kgy_wt"], "rev-parse", "HEAD").stdout.strip()
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        head_after = git(fx["kgy_wt"], "rev-parse", "HEAD").stdout.strip()
        origin_after = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        lr_exists = git(fx["kgy_wt"], "rev-parse", "-q", "--verify", f"refs/gbthv1/collect/{RUN_ID}", check=False).returncode == 0
        e2e["neg2_s4_diff_run_same_seal"] = {
            "s4_rc": p4.returncode,
            "zero_commit": head_after == head_before,
            "zero_local_ref": not lr_exists,
            "zero_push": origin_after == fx["pre_origin_tip"],
            "stdout_tail": "\n".join(p4.stdout.splitlines()[-4:]),
        }

    # 4. NEGATIVE E2E 3: §4 fetched card matches, pushed, then cloud HEAD card differs -> §5 stops at ②!
    with tempfile.TemporaryDirectory(prefix="gu_e2e_neg3_") as td:
        fx = setup_e2e_env(td, seal_bytes, seal_sha)
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        dg = re.search(r"DG=([0-9a-f]{64})", p4.stdout).group(1)
        p41 = subprocess.run(["bash", "-c", f"ID={RUN_ID} DG={dg}\n" + s41], capture_output=True, text=True, env=fx["env"])
        assert p4.returncode == 0 and p41.returncode == 0
        git(fx["cloud"], "pull", "-q", "--ff-only", "origin", BRANCH)
        # Mutate HEAD card on cloud so seal is in unrelated memo key, NOT V1_기록_봉인!
        cp = os.path.join(fx["cloud"], CARD_REL)
        co = json.load(open(cp, encoding="utf-8"))
        co["V1_기록_봉인 (synthetic E2E)"]["봉인_sha256"] = "0" * 64
        co["unrelated_memo"] = seal_sha
        open(cp, "w", encoding="utf-8").write(json.dumps(co, ensure_ascii=False, indent=1) + "\n")
        git(fx["cloud"], "add", CARD_REL)
        git(fx["cloud"], "commit", "-q", "-m", "mismatch card on HEAD")
        p5 = subprocess.run(
            ["bash", "-c", f"ID={RUN_ID}; SHA={seal_sha};\n" + s5],
            cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
        )
        jdirs = [d for d in os.listdir(os.path.join(fx["cloud"], "db/raw")) if "_judge_" in d]
        e2e["neg3_s5_head_card_mismatch"] = {
            "s5_rc": p5.returncode,
            "zero_judge_dir": len(jdirs) == 0,
            "stdout_tail": "\n".join(p5.stdout.splitlines()[-4:]),
        }

    # 5. E2E PROBE 4: V1_기록_봉인 has status="void" (NOT in VOID pin) -> DO §4 AND §5 ACCEPT IT?!
    with tempfile.TemporaryDirectory(prefix="gu_e2e_status_") as td:
        def mut_status_void(c):
            v = c.pop("V1_기록_봉인 (synthetic E2E)")
            v["status"] = "void"
            c["V1_기록_봉인 (무효 · draft)"] = v
        fx = setup_e2e_env(td, seal_bytes, seal_sha, card_mutator=mut_status_void)
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        m_dg = re.search(r"DG=([0-9a-f]{64})", p4.stdout)
        p41_rc, p5_rc = None, None
        if m_dg:
            p41 = subprocess.run(["bash", "-c", f"ID={RUN_ID} DG={m_dg.group(1)}\n" + s41], capture_output=True, text=True, env=fx["env"])
            p41_rc = p41.returncode
            if p41_rc == 0:
                git(fx["cloud"], "pull", "-q", "--ff-only", "origin", BRANCH)
                p5 = subprocess.run(
                    ["bash", "-c", f"ID={RUN_ID}; SHA={seal_sha};\n" + s5],
                    cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
                )
                p5_rc = p5.returncode
        e2e["probe4_status_void_on_v1_record_key"] = {
            "s4_rc": p4.returncode,
            "s41_rc": p41_rc,
            "s5_rc": p5_rc,
        }

    # 6. E2E PROBE 5: Card V1_기록_봉인 points to VOID run -> verify BOTH §4 and §5 stop at ① (VOID wins!)
    with tempfile.TemporaryDirectory(prefix="gu_e2e_void_") as td:
        def mut_void_in_card(c):
            c["V1_기록_봉인 (synthetic E2E)"] = {"런": VOID_RUN, "봉인_sha256": VOID_SHA}
        fx = setup_e2e_env(td, seal_bytes, seal_sha, card_mutator=mut_void_in_card)
        # In §5, try judging the VOID run ID / VOID_SHA even though card lists it
        p5_void = subprocess.run(
            ["bash", "-c", f"ID=20261218_091154; SHA={VOID_SHA};\n" + s5],
            cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
        )
        # In §4, try collecting a non-void run whose seal equals VOID_SHA (replace run seal with VOID_SENTINEL!)
        rdir = os.path.join(fx["home"], "work", "runs", f"gbthv1_{RUN_ID}")
        open(os.path.join(rdir, "out", "v1_uma_energies.json"), "wb").write(VOID_SENTINEL)
        open(os.path.join(rdir, "out", "v1_uma_energies.json.sha256"), "w").write(f"{VOID_SHA}  v1_uma_energies.json\n")
        p4_void = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        e2e["probe5_card_vs_void_conflict"] = {
            "s5_void_rc": p5_void.returncode,
            "s5_void_msg": "\n".join(p5_void.stdout.splitlines()[-3:]),
            "s4_void_seal_rc": p4_void.returncode,
            "s4_void_seal_msg": "\n".join(p4_void.stdout.splitlines()[-3:]),
        }

    # 7. E2E PROBE 6: §4 & §5 shell hygiene under nocasematch / set -f / failglob / readonly GLOBIGNORE
    with tempfile.TemporaryDirectory(prefix="gu_e2e_sh_") as td:
        fx = setup_e2e_env(td, seal_bytes, seal_sha)
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=fx["env"])
        dg = re.search(r"DG=([0-9a-f]{64})", p4.stdout).group(1)
        p41 = subprocess.run(["bash", "-c", f"ID={RUN_ID} DG={dg}\n" + s41], capture_output=True, text=True, env=fx["env"])
        git(fx["cloud"], "pull", "-q", "--ff-only", "origin", BRANCH)
        # Test §5 with shopt -s nocasematch and UPPERCASE SHA (does L1113 regex accept uppercase?)
        p5_nc_up = subprocess.run(
            ["bash", "-c", f"shopt -s nocasematch; ID={RUN_ID}; SHA={seal_sha.upper()};\n" + s5],
            cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
        )
        # Test §5 with set -f + nullglob + failglob + nocaseglob + IFS=$'\n\t' + readonly GLOBIGNORE='*'
        p5_hostile = subprocess.run(
            ["bash", "-c", f"set -f; shopt -s nullglob failglob nocaseglob; IFS=$'\\n\\t'; readonly GLOBIGNORE='*'; ID={RUN_ID}; SHA={seal_sha};\n" + s5],
            cwd=fx["cloud"], capture_output=True, text=True, env=fx["env"]
        )
        # Test h64() directly under shopt -s nocasematch with uppercase hex!
        p_h64 = subprocess.run(
            ["bash", "-c", 'shopt -s nocasematch; o=$(printf "%064X" 1); [[ $o =~ ^[0-9a-f]{64}$ ]] && echo ACCEPTED_UPPER || echo REJECTED_UPPER'],
            capture_output=True, text=True
        )
        e2e["probe6_shell_hygiene"] = {
            "s5_nocasematch_upper_sha_rc": p5_nc_up.returncode,
            "s5_nocasematch_upper_sha_tail": "\n".join(p5_nc_up.stdout.splitlines()[-4:]),
            "s5_hostile_globs_ro_globignore_rc": p5_hostile.returncode,
            "h64_regex_under_nocasematch": p_h64.stdout.strip(),
        }

    report = {"cr_unit": cr_unit, "e2e": e2e}
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    print("CR4 == CR5:", cr_unit["cr4_equals_cr5"])
    for k, v in cr_unit["cases"].items():
        print(f"  {k:28s} | rc={v['rc']} | {v['msg']}")
    print("\n=== E2E SUMMARY ===")
    for k, v in e2e.items():
        print(f"  {k}: {json.dumps(v, ensure_ascii=False)}")
    print("WROTE:", OUT_JSON)


if __name__ == "__main__":
    main()
