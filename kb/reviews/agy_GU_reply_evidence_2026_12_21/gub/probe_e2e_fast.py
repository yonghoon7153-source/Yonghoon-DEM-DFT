#!/tmp/venv_agy_theta/bin/python
"""Fast E2E chain verification using git --shared clones (<5s total) to verify
exact v1-judge execution from §5 on commit 4a09b2d70 -> §4 -> §4-1 -> §5."""

import hashlib, json, os, re, shutil, subprocess, sys, tempfile

ROOT = "/tmp/gu_review_7c8400ae7"
THETA_DOC = os.path.join(ROOT, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
OUT_JSON = "/tmp/gu_probe_B/e2e_fast_report.json"
BRANCH = "claude/evac-2026-12-16"
RUN_ID = "20261221_120000"
VOID_RUN = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_SENTINEL = b"GU_PROBE_B_VOID_STUB_SENTINEL\n"

sys.path.insert(0, os.path.join(ROOT, "tools/wad"))
import gb_theta_uma as T
import relax_uma_d3 as U


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git(cwd, *args, check=True):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=check)


def check_venv_isolated():
    p = subprocess.run(
        ["/tmp/venv_agy_theta/bin/python", "-I", "-c", "import numpy, ase; print(numpy.__version__, ase.__version__)"],
        capture_output=True, text=True
    )
    return {"rc": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip()}


def build_synthetic_seal(drv_sha, ck_sha):
    ref_shas, ref_man = T.stage1_ref_shas()
    w_sha = "e" * 64
    aux_loads = [{"relpath": rel, "sha256": h, "count": 1} for rel, h in sorted(U._UMA_AUX_PKG_SHA256.items())]
    main_pts = [p for p in ref_man["points"] if p.get("kind") == "main"]
    pts = [
        {"tag": p["tag"], "delta_A": float(p["delta_A"]), "in_sha256": ref_shas[p["tag"] + ".in"], "E_eV": 0.0}
        for p in main_pts
    ]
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
            "checkpoint": {"path": "~/.cache/fairchem/uma-s-1p1.pt", "sha256": ck_sha, "bytes": 1173759575, "source": "loaded_calc"},
            "loaded_checkpoint_evidence": {
                "successful_loads": 1, "failed_loads": 0,
                "verified_load_kind": "load_predict_unit+torch_load",
                "verified_read_sha256": ck_sha,
                "checkpoint_weights_sha256": w_sha, "active_model_weights_sha256": w_sha,
                "weights_match": True,
                "weight_param_count": 1, "checkpoint_weight_key_count": 1, "missing_checkpoint_key_count": 0,
                "extra_live_buffer_keys": [],
                "weight_transform": "model_state_dict->predictor.weights:single_param(w)",
                "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": w_sha,
                "pre_seal_weights_verified": True, "pre_seal_active_model_weights_sha256": w_sha,
                "aux_package_loads": aux_loads,
            },
        },
        "points": pts,
    }
    raw = (json.dumps(seal, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return raw, sha256_bytes(raw)


def make_shims(shim_dir, home_dir):
    os.makedirs(shim_dir, exist_ok=True)
    # NOTE: Use a wrapper script instead of symlink so sys.prefix / pyvenv.cfg resolves inside /tmp/venv_agy_theta!
    open(os.path.join(shim_dir, "python3"), "w").write('#!/bin/sh\nexec /tmp/venv_agy_theta/bin/python "$@"\n')
    os.chmod(os.path.join(shim_dir, "python3"), 0o755)
    shims = {
        "id": '#!/bin/sh\nif [ "$1" = "-un" ]; then echo alice; else exec /usr/bin/id "$@"; fi\n',
        "hostname": '#!/bin/sh\ncase "$1" in -I) echo "192.0.2.10";; -s) echo "node01";; *) echo "node01.example.invalid";; esac\n',
        "getent": f'#!/bin/sh\nif [ "$1" = "passwd" ]; then echo "alice:x:1000:1000:::{home_dir}:/bin/bash" | sed "s/:::/::/"; else exec /usr/bin/getent "$@"; fi\n',
        "tmux": '#!/bin/sh\nexit 1\n',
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


def run_fast_e2e(s4, s41, s5, seal_bytes, seal_sha, card_mutator=None):
    with tempfile.TemporaryDirectory(prefix="gu_e2ef_") as td:
        home = os.path.join(td, "home")
        shim = os.path.join(td, "shim")
        origin = os.path.join(td, "origin.git")
        kgy_wt = os.path.join(home, "work", "wt_gbth")
        cloud = os.path.join(td, "cloud")
        os.makedirs(os.path.join(home, "work", "runs"), exist_ok=True)
        make_shims(shim, home)

        c4a = git(ROOT, "rev-parse", "4a09b2d70").stdout.strip()
        runner_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:tools/wad/run_gb_theta_uma_kgy.sh"])
        drv_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:tools/wad/gb_theta_uma.py"])
        doc_4a = subprocess.check_output(["git", "-C", ROOT, "cat-file", "blob", f"{c4a}:kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"]).decode("utf-8")
        code_sha_4a = re.search(r"^CODE_SHA=([0-9a-f]{64})$", doc_4a, re.M).group(1)
        drv_sha_4a = sha256_bytes(drv_4a)
        run_sha_4a = sha256_bytes(runner_4a)

        # Ultra-fast bare shared clone of ROOT pointing branch at 4a09b2d70!
        subprocess.run(["git", "clone", "--bare", "--shared", "-q", ROOT, origin], check=True)
        git(origin, "update-ref", f"refs/heads/{BRANCH}", c4a)
        git(origin, "symbolic-ref", "HEAD", f"refs/heads/{BRANCH}")

        # Shared clone for cloud (instant — hardlinks/alternates, zero copying of packfiles!)
        subprocess.run(["git", "clone", "--shared", "-q", "-b", BRANCH, origin, cloud], check=True)
        git(cloud, "config", "user.name", "main")
        git(cloud, "config", "user.email", "main@example.invalid")
        card_path = os.path.join(cloud, CARD_REL)
        card_obj = json.load(open(card_path, encoding="utf-8"))
        for k in [k for k in list(card_obj) if k.startswith("V1_기록_봉인")]:
            del card_obj[k]
        card_obj["V1_기록_봉인 (synthetic E2E)"] = {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": seal_sha}
        if card_mutator:
            card_mutator(card_obj)
        open(card_path, "w", encoding="utf-8").write(json.dumps(card_obj, ensure_ascii=False, indent=1) + "\n")
        with open(os.path.join(cloud, "kb/open_items.md"), "a", encoding="utf-8") as fh:
            fh.write(f"\n- synthetic E2E record gbthv1_{RUN_ID} seal {seal_sha}\n")
        git(cloud, "add", CARD_REL, "kb/open_items.md")
        git(cloud, "commit", "-q", "-m", "synthetic E2E V1 record pair")
        git(cloud, "push", "-q", "origin", BRANCH)
        pre_tip = git(origin, "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()

        subprocess.run(["git", "clone", "--shared", "-q", "-b", BRANCH, origin, kgy_wt], check=True)
        git(kgy_wt, "config", "user.name", "alice")
        git(kgy_wt, "config", "user.email", "alice@example.invalid")

        os.makedirs(os.path.join(home, "work", "runs", VOID_RUN, "out"), exist_ok=True)
        open(os.path.join(home, "work", "runs", VOID_RUN, "out", "v1_uma_energies.json"), "wb").write(VOID_SENTINEL)

        rdir = os.path.join(home, "work", "runs", f"gbthv1_{RUN_ID}")
        os.makedirs(os.path.join(rdir, "in"), exist_ok=True)
        os.makedirs(os.path.join(rdir, "out"), exist_ok=True)
        inp_src = os.path.join(cloud, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25")
        for fn in os.listdir(inp_src):
            shutil.copy2(os.path.join(inp_src, fn), os.path.join(rdir, "in", fn))
        open(os.path.join(rdir, "out", "v1_uma_energies.json"), "wb").write(seal_bytes)
        open(os.path.join(rdir, "out", "v1_uma_energies.json.sha256"), "w").write(f"{seal_sha}  v1_uma_energies.json\n")
        open(os.path.join(rdir, "done.txt"), "w").write("RC=0 WALL_S=42 START=2026-12-21T12:00:00+0900 END=2026-12-21T12:00:42+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
        open(os.path.join(rdir, "node.txt"), "w").write(
            f"공유 RTX 3090 한 장\ncommit {c4a} · 드라이버 sha256 {drv_sha_4a}\n실행기 sha256 {run_sha_4a}\n"
            f"코드 사본 sha256 목록 {code_sha_4a} (블록 핀 · 시작 직전 다시 대조)\nMODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
        )
        open(os.path.join(rdir, "gates.txt"), "w").write("all gates ok\n")
        open(os.path.join(rdir, "chain.log"), "w").write(f"[2026-12-21 12:00:00] workdir={home}/work/runs/gbthv1_{RUN_ID}\n")
        open(os.path.join(rdir, "run.log"), "w").write("synthetic run complete\n")
        open(os.path.join(rdir, "preflight.log"), "w").write("preflight ok\n")
        open(os.path.join(rdir, "out", "progress.txt"), "w").write(f"mode=v1-run\nverdict=봉인 끝\nsealed_sha256={seal_sha}\n")
        open(os.path.join(rdir, "run.pid"), "w").write("999999\n")

        env = {"PATH": f"{shim}:/usr/local/bin:/usr/bin:/bin", "HOME": home, "USER": "alice", "LC_ALL": "C.UTF-8"}
        p4 = subprocess.run(["bash", "-c", s4], capture_output=True, text=True, env=env)
        dg = re.search(r"DG=([0-9a-f]{64})", p4.stdout).group(1) if p4.returncode == 0 else None
        p41 = subprocess.run(["bash", "-c", f"ID={RUN_ID} DG={dg}\n" + s41], capture_output=True, text=True, env=env) if dg else None
        git(cloud, "pull", "-q", "--ff-only", "origin", BRANCH)
        p5 = subprocess.run(["bash", "-c", f"ID={RUN_ID}; SHA={seal_sha};\n" + s5], cwd=cloud, capture_output=True, text=True, env=env)
        jdirs = [d for d in os.listdir(os.path.join(cloud, "db/raw")) if d.startswith(f"dem_req03_gb_theta_v1_kgy_{RUN_ID}_judge_")]
        jfiles, jsums = [], False
        if len(jdirs) == 1:
            jp = os.path.join(cloud, "db/raw", jdirs[0])
            jfiles = sorted(os.listdir(jp))
            jsums = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=jp).returncode == 0
        # Sanitize stdout: never include any numeric W/dE/RMSE values (v1-judge stdout doesn't emit them anyway, still verify)
        s5_lines = [l for l in p5.stdout.splitlines() if not re.search(r"\b\d+\.\d{3,}\b", l)]
        return {
            "s4_rc": p4.returncode,
            "s41_rc": p41.returncode if p41 else None,
            "s5_rc": p5.returncode,
            "s5_stderr": p5.stderr.strip(),
            "s5_stdout_sanitized": s5_lines,
            "judge_dir_count": len(jdirs),
            "judge_files": jfiles,
            "judge_sha256sums_ok": jsums,
            "origin_moved": git(origin, "rev-parse", f"refs/heads/{BRANCH}").stdout.strip() != pre_tip,
        }


def main():
    lines = open(THETA_DOC, encoding="utf-8").read().splitlines()
    s4 = "\n".join(lines[284:954]) + "\n"
    s41 = "\n".join(lines[969:1002]) + "\n"
    s5 = "\n".join(lines[1033:1145]) + "\n"
    drv_sha = sha256_bytes(open(os.path.join(ROOT, "tools/wad/gb_theta_uma.py"), "rb").read())
    ck_sha = T.ledger_ckpt_sha()
    seal_bytes, seal_sha = build_synthetic_seal(drv_sha, ck_sha)

    def mut_status_void(c):
        v = c.pop("V1_기록_봉인 (synthetic E2E)")
        v["status"] = "void"
        c["V1_기록_봉인 (무효 · draft)"] = v

    res = {
        "venv_isolated_check": check_venv_isolated(),
        "positive_e2e_full": run_fast_e2e(s4, s41, s5, seal_bytes, seal_sha),
        "status_void_e2e_full": run_fast_e2e(s4, s41, s5, seal_bytes, seal_sha, card_mutator=mut_status_void),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print("WROTE:", OUT_JSON)


if __name__ == "__main__":
    main()
