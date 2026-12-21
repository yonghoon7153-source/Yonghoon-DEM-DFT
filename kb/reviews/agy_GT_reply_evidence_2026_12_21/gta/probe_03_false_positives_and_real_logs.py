#!/usr/bin/env python3
"""Probe 03: Real stage-2 folder gbrlx010_402147 + realistic QE 7.4.1 / Slurm / MPI / UCX / CUDA false-positive sweep.
NEVER prints any separation-work (W, ΔW, σ̄) numerical values! Only filenames, exit codes, view counts, and hit labels.
"""
import json, os, re, subprocess, sys, tempfile, time

RD_PATH = "/tmp/gt_clean_run/gta/rd_bd8e7d0cf.py"
REAL_DIR = "/tmp/gt_review_bd8e7d0cf/db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147"
OUT_JSON = "/tmp/gt_clean_run/gta/probe_03_false_positives.json"

def load_rd_funcs():
    src = open(RD_PATH, encoding="utf-8").read()
    cut = src.index("\nmd, a = sys.argv[1], sys.argv[2:]")
    ns = {}
    exec(compile(src[:cut], RD_PATH, "exec"), ns)
    return ns

def run_rd_check_dir(g_dir, job="gbrlx010_402147", user="alice", host="login01.example.invalid", home="/home/alice"):
    env = dict(os.environ, HOME=home)
    t0 = time.monotonic()
    p = subprocess.run(
        [sys.executable, "-I", RD_PATH, "check", job, g_dir, user, home, host],
        capture_output=True, env=env, text=False,
    )
    dt = time.monotonic() - t0
    return p.returncode, p.stdout.decode("utf-8", "replace").strip(), p.stderr.decode("utf-8", "replace").strip(), round(dt, 4)

def main():
    ns = load_rd_funcs()

    # 1. Run rd.py check directly on real gbrlx010_402147 folder (READ-ONLY!) with RFC fake identity
    rc_real, out_real, err_real, dt_real = run_rd_check_dir(REAL_DIR)
    # Also count views per file in gbrlx010_402147 without printing any numeric physics values
    real_files_stats = []
    g3 = ns["grams"](["alice", "login01.example.invalid", "login01", "/home/alice"])
    for fn in sorted(os.listdir(REAL_DIR)):
        p = os.path.join(REAL_DIR, fn)
        b0 = open(p, "rb").read()
        fb, fbad = ns["forms"](b0)
        nv = 1
        if not fbad:
            for _ in fb:
                nv += 1
                if nv > ns["VCAP"]:
                    break
        g_hits = ns["guard"](b0.decode("utf-8", "surrogateescape"), g3)
        real_files_stats.append({
            "file": fn,
            "bytes": len(b0),
            "nameok": bool(ns["NAMEOK"].match(fn)),
            "views": nv,
            "fbad_count": len(fbad),
            "guard_hit_count": len(g_hits),
        })

    # 2. Realistic clean QE 7.4.1 / Slurm / OpenMPI / UCX / CUDA / sbatch / log lines
    clean_lines = [
        ("qe_header_step", "01_gb_relax.out", "     Program PWSCF v.7.4.1 starts on 21Dec2026 at  6:30:48 \n"),
        ("qe_namelist_control", "01_gb_relax.in", "&CONTROL\n  calculation = 'relax'\n  outdir = './tmp_01_gb_relax'\n/\n"),
        ("qe_species", "01_gb_relax.in", "ATOMIC_SPECIES\nCl 35.453 cl_pbe_v1.4.uspp.F.UPF\nLi 6.941 li_pbe_v1.4.uspp.F.UPF\nP 30.973762 P.pbe-n-rrkjus_psl.1.0.0.UPF\nS 32.065 s_pbe_v1.4.uspp.F.UPF\n"),
        ("qe_stdin_stars", "01_gb_relax.out", "     Reading input from <stdin>\n     *** convergence threshold 1.0d-6 ***\n     a__b = 0.00001234 Ry  eV/A  010_0.25 111_0.45 110_0.47\n"),
        ("qe_job_tag", "01_gb_relax.err", "slurmstepd: error: *** JOB 510111 ON gpu03 CANCELLED AT 2026-12-21T06:30:48+0900 ***\n"),
        ("mpi_lib_version", "01_gb_relax.err", "mpirun (Open MPI) 4.1.6 libmpi.so.40.30.7 cuda 12.4.1 slurm 23.02.7\n"),
        ("cpp_std_vec", "01_gb_relax.err", "terminate called after throwing an instance of 'std::bad_alloc' in std::vector<double>\n"),
        ("chain_log_normal", "chain.log", "[2026-12-21 06:30:48] 시작 01_gb_relax (gpumem 줄 0)\n[2026-12-21 08:12:40] 끝 01_gb_relax (relax · gpumem 줄 9)\n"),
        ("sacct_normal", "sacct_510111.txt", "JobID|JobName|State|ExitCode|Elapsed|Start|End\n510111|gbrlx111|COMPLETED|0:0|01:23:45|2026-12-21T06:30:48|2026-12-21T07:54:33\n"),
        ("node_txt_normal", "node.txt", "gpu03\nNVIDIA A100-PCIE-40GB, 550.54.15, 40960 MiB\n"),
        ("redaction_proof_normal", "redaction_proof.txt", "SCHEMA=gb_relax redaction-proof v1\nJOB=510111 gbrlx111\nBOUND 01_gb_relax.receipt OUT_SHA256 01_gb_relax.out raw=" + "a"*64 + " red=" + "b"*64 + "\n"),
        # Potential false-positive triggers in REAL cluster logs!
        ("fp_openmpi_ucx_colon", "01_gb_relax.err", "[gpu03:12345:0]: UCX WARN transport rc_mlx5 not available\n"),
        ("fp_openmpi_ucx_double_bracket", "01_gb_relax.err", "[1703123456.123456][gpu03:12345:0] UCX WARN ib0: link down\n"),
        ("fp_openmpi_ucx_short_ts", "01_gb_relax.err", "[12.34][gpu03:12345:0] UCX INFO initialized\n"),
        ("fp_bracket_timestamp_colon", "01_gb_relax.err", "[2026-12-21 06:30:48]: job step started\n"),
        ("fp_bracket_timestamp_and_call", "01_gb_relax.err", "[2026-12-21 06:30:48] step[0](ok)\n"),
        ("fp_pci_bus_bracket_colon", "01_gb_relax.err", "[0000:3b:00.0]: NVIDIA A100-PCIE-40GB initialized\n"),
        ("fp_cuda_pci_ucx", "01_gb_relax.err", "[gpu03:0000:3b:00.0] CUDA device 0 ready\n"),
        ("fp_openmpi_rank_paren", "01_gb_relax.err", "[gpu03:12345] [0] mpirun: rank [0](gpu03) exited\n"),
        ("fp_fortran_amp_param", "01_gb_relax.out", "namelist &param=1.2.3\n"),
        ("fp_qe_xml_version_tag", "01_gb_relax.out", "<qe_version>7.4.1</qe_version>\n"),
        ("fp_qe_xml_decimal", "01_gb_relax.out", "<etot>0.25</etot>\n"),
        ("fp_python_tb_angle", "01_gb_relax.err", "  File \"<stdin>\", line 12, in <module>\n"),
        ("fp_bash_heredoc_ver", "01_gb_relax.err", "version=7.4.1<eof>\n"),
        ("fp_cpp_template_num", "01_gb_relax.err", "std::array<double, 3> v = {1.0, 2.0, 3.0}\n"),
        ("fp_cpp_template_user_gram", "01_gb_relax.err", "error in std::map<int, int> (malice<int>)\n"),
        ("fp_qe_star_two_decimals", "01_gb_relax.out", "     scale = 0.25*0.50 + 1.0*2.0\n"),
        ("fp_openmpi_bracket_paren", "01_gb_relax.err", "[1,0]<stderr>: Warning: something](else)\n"),
        ("fp_regex_charclass_paren", "01_gb_relax.err", "sed: pattern [0-9](foo) matched\n"),
        ("fp_slurm_nodelist_paren", "01_gb_relax.err", "NodeList=gpu[01-04](alloc)\n"),
        ("fp_qe_pseudo_upf_header", "01_gb_relax.out", "<UPF version=\"2.0.1\">\n"),
        ("fp_qe_upf_tag_num", "01_gb_relax.out", "<PP_INFO>Generated using ld1.x 7.4.1</PP_INFO>\n"),
        ("fp_qe_star_math", "01_gb_relax.out", "     scale = 1.0*2 + 0.5*2 + 3.14*1.0\n"),
        ("fp_qe_star_3part_ver", "01_gb_relax.out", "     *** QE 7.4.1 ***\n"),
        ("fp_qe_star_3part_touch", "01_gb_relax.out", "     *7.4.1*\n"),
        ("fp_qe_star_3part_inner", "01_gb_relax.out", "     7.4*1.0*2.0\n"),
        ("fp_libmpi_so_4part", "01_gb_relax.err", "libmpi.so.40.30.7\n"),
        ("fp_libcuda_4part_ver", "01_gb_relax.err", "libcuda.so.550.54.15.0\n"),
        ("fp_sbatch_version_4part", "01_gb_relax.err", "GCC 11.4.0 loaded\n"),
        ("fp_qe_c_colon_time_bold", "01_gb_relax.err", "Elapsed *01:23:45* done\n"),
        ("fp_qe_bracket_mpi_stderr", "01_gb_relax.err", "[1,0]<stderr>: 0.25\n"),
        ("fp_qe_bracket_mpi_stderr_nospace", "01_gb_relax.err", "[1,0]<stderr>:0.25\n"),
        ("fp_qe_bracket_mpi_num", "01_gb_relax.err", "[01]<stdout>7.4.1\n"),
    ]

    fp_results = []
    for name, fn, txt in clean_lines:
        with tempfile.TemporaryDirectory(dir="/tmp/gt_clean_run/gta") as d:
            g = os.path.join(d, "g")
            os.mkdir(g)
            # Write SHA256SUMS for step header check when testing 01_gb_relax.out
            if fn == "01_gb_relax.out":
                with open(os.path.join(g, "SHA256SUMS"), "w") as sf:
                    sf.write("a"*64 + "  01_gb_relax.in\n")
            with open(os.path.join(g, fn), "w", encoding="utf-8") as f:
                f.write(txt)
            rc, out, err, dt = run_rd_check_dir(g, job="gbrlx111_510111")
            fp_results.append({
                "name": name,
                "file": fn,
                "rc": rc,
                "triggered": rc != 0,
                "stdout": out,
                "payload_repr": repr(txt),
            })

    summary = {
        "real_402147": {
            "rc": rc_real,
            "elapsed_s": dt_real,
            "stdout": out_real,
            "stderr": err_real,
            "files": real_files_stats,
        },
        "synthetic_clean_total": len(fp_results),
        "synthetic_triggered_count": sum(r["triggered"] for r in fp_results),
        "synthetic_triggered": [r for r in fp_results if r["triggered"]],
        "synthetic_all": fp_results,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"Real gbrlx010_402147: rc={rc_real}, elapsed={dt_real}s, max_views={max(f['views'] for f in real_files_stats)}")
    if out_real:
        print("  stdout:", out_real)
    print(f"\nSynthetic clean log false positives: {summary['synthetic_triggered_count']}/{len(fp_results)}")
    for r in summary["synthetic_triggered"]:
        print(f"  [FP] {r['name']:34s} | {r['stdout']}")

if __name__ == "__main__":
    main()
