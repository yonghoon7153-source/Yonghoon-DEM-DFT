import hashlib, json, os, re, shutil, subprocess, sys, tempfile

DOC = "/tmp/gv_agy_1957613ef/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
OUT_ROOT = "/tmp/gv_agy_probe_2/p1_p2"
shutil.rmtree(OUT_ROOT, ignore_errors=True)
os.makedirs(OUT_ROOT, exist_ok=True)

text = open(DOC, encoding="utf-8").read()
secs = re.split(r"(?m)^(?=## )", text)
def fence(prefix):
    for s in secs:
        if s.startswith(prefix):
            return re.search(r"```bash\n(.*?)\n```", s, re.S).group(1)
    raise RuntimeError(prefix)

b4 = fence("## 4. ")
b41 = fence("## 4-1. ")

def extract_sq_var(block, name):
    m = re.search(rf"(?m)^{name}='(.*?)'(?:;|$)", block, re.S)
    assert m, f"missing {name}"
    return m.group(1)

RX = extract_sq_var(b4, "RX")
GV4 = extract_sq_var(b4, "GV")
GV41 = extract_sq_var(b41, "GV")
NMR4 = extract_sq_var(b4, "NMR")
NMR41 = extract_sq_var(b41, "NMR")
VWR4 = re.search(r"VWR='([^']*)'", b4).group(1)
VWR41 = re.search(r"VWR='([^']*)'", b41).group(1)
CR4 = extract_sq_var(b4, "CR")
CR41 = extract_sq_var(b41, "CR")
SJ4 = extract_sq_var(b4, "SJ")

print("=== 0. Consistency check §4 vs §4-1 ===")
print("GV identical:", GV4 == GV41)
print("NMR identical:", NMR4 == NMR41)
print("VWR identical:", VWR4 == VWR41)
print("CR identical:", CR4 == CR41)

# Helper to run RX scan/red
def run_rx(mode, path, extra=None, home="/tmp/gv_agy_probe_2/fakehome", hp=None, gh=None,
           names="testuser", hosts="kgy.example.invalid kgy", ips="192.0.2.10 2001:db8::10", env_extra=None):
    hp = hp or home
    gh = gh or home
    args = ["python3", "-I", "-c", RX, mode, home, hp, gh, names, hosts, ips, path]
    if extra:
        args.append(extra)
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    return p.returncode, p.stdout.strip(), p.stderr.strip()

print("\n=== 1. RX decoded JSON scanning tests ===")
jdir = os.path.join(OUT_ROOT, "rx_json")
os.makedirs(jdir, exist_ok=True)
cases = [
    ("obj_key_ip.json", json.dumps({r"\u003192.0.2.99": "ok"}).replace("\\\\u", "\\u")),
    ("obj_key_esc_host.json", '{"\\u006b\\u0067\\u0079": "ok"}'),
    ("obj_key_esc_user.json", '{"\\u0074estuser": "ok"}'),
    ("obj_key_esc_home.json", '{"\\u002ftmp\\u002fgv_agy_probe_2\\u002ffakehome": "ok"}'),
    ("nested_arr_obj.json", '{"a": [{"b": ["x", {"c": "\\u003192.0.2.42"}]}]}'),
    ("dup_key_first_bad.json", '{"k": "\\u003192.0.2.55", "k": "clean"}'),
    ("nan_with_esc_ip.json", '{"x": NaN, "y": Infinity, "z": "\\u003192.0.2.77"}'),
    ("UPPER.JSON", '{"z": "\\u003192.0.2.88"}'),
    ("non_json.log", '{"z": "\\u003192.0.2.88"}\n'),
    ("non_json.csv", 'ours, "\\u003192.0.2.88"\n'),
    ("broken_with_esc.json", '{"z": "\\u003192.0.2.88"'),
    ("esc_ctrl_only.json", '{"z": "\\u001b[31mred\\u001b[0m"}'),
    ("ipv6_glued_prefix.log", 'ip2001:0db8:0000:0000:0000:0000:0000:0001\n'),
    ("ipv6_glued_suffix.log", '2001:0db8:0000:0000:0000:0000:0000:0001z\n'),
    ("ipv6_comp_suffix.log", '2001:db8::1z\n'),
    ("ipv6_host_coloncolon.log", 'host::ffff:c000:0201\n'),
    ("ipv6_normal.log", 'peer=2001:db8::1\n'),
    ("ipv6_glued_in_json.json", '{"peer": "ip2001:0db8:0000:0000:0000:0000:0000:0001"}'),
    ("ipv4_glued.log", 'ip192.0.2.1z\n'),
    ("kgy_ok_name.log", 'tools/wad/run_gb_theta_uma_kgy.sh\n'),
    ("kgy_in_other_word.log", 'dem_req03_gb_theta_v1_kgy_20261221_063048\n'),
    ("kgy_bare.log", 'host kgy done\n'),
    ("cr_progress_with_ip.log", '0%\r100% 192.0.2.5\r\n'),
    ("cr_progress_clean.log", '0%|▏▎▍▌▋▊▉█| 15/15\r100%|████████| 15/15\n'),
]
for fn, content in cases:
    fp = os.path.join(jdir, fn)
    with open(fp, "wb") as f:
        f.write(content.encode("utf-8"))
    rc, out, err = run_rx("scan", fp)
    print(f"  {fn:28s} -> rc={rc} | {out or '(PASS)'} {err}")

print("\n=== 2. RX redaction with symlinked HOME and CR ===")
rdir = os.path.join(OUT_ROOT, "rx_red")
real_h = os.path.join(rdir, "real_home")
link_h = os.path.join(rdir, "link_home")
src_d = os.path.join(rdir, "src")
dst_d = os.path.join(rdir, "dst")
os.makedirs(real_h); os.makedirs(src_d); os.makedirs(dst_d)
os.symlink(real_h, link_h)
with open(os.path.join(src_d, "run.log"), "w", encoding="utf-8") as f:
    f.write(f"a={link_h}/work\rb={real_h}/apps\nc={link_h}\n")
rc1, o1, e1 = run_rx("red", src_d, extra=dst_d, home=link_h, hp=real_h, gh=link_h)
red_txt = open(os.path.join(dst_d, "run.log"), encoding="utf-8").read()
rc2, o2, e2 = run_rx("scan", dst_d, home=link_h, hp=real_h, gh=link_h)
print(f"  red rc={rc1}, text={red_txt!r}, post-scan rc={rc2} {o2}")

print("\n=== 3. GV gate tests on realistic 13+1 V1 files & adversarial mutations ===")
repo = os.path.join(OUT_ROOT, "gv_repo")
os.makedirs(repo)
subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
subprocess.run(["git", "-C", repo, "config", "user.name", "gbthv1"], check=True)
subprocess.run(["git", "-C", repo, "config", "user.email", "gbthv1@localhost"], check=True)

DST = "db/raw/dem_req03_gb_theta_v1_kgy_20261221_063048"
def make_commit(files_dict, modes=None):
    dpath = os.path.join(repo, DST)
    shutil.rmtree(dpath, ignore_errors=True)
    os.makedirs(dpath)
    for k, v in files_dict.items():
        fp = os.path.join(dpath, k)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        if modes and modes.get(k) == "symlink":
            os.symlink(v.decode() if isinstance(v, bytes) else v, fp)
        else:
            with open(fp, "wb") as fh:
                fh.write(v if isinstance(v, bytes) else v.encode("utf-8"))
            if modes and modes.get(k) == "exec":
                os.chmod(fp, 0o755)
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
    subprocess.run(["git", "-C", repo, "commit", "-q", "--allow-empty", "-m", "t"], check=True)
    return subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()

def add_rawsums(d):
    d = dict(d)
    lines = []
    for k in sorted(d):
        if k == "RAW_SHA256SUMS": continue
        b = d[k] if isinstance(d[k], bytes) else d[k].encode("utf-8")
        lines.append(f"{hashlib.sha256(b).hexdigest()}  {k}\n")
    d["RAW_SHA256SUMS"] = "".join(lines)
    return d

seal_json = json.dumps({
    "schema": "gb_theta_uma_v1/v1",
    "card": "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json",
    "tool": "tools/wad/gb_theta_uma.py v1-run",
    "driver_sha256": "0"*64,
    "made_at": "2026-12-21 06:31:40",
    "src": "~/work/runs/gbthv1_20261221_063048/in",
    "name": "010_0.25",
    "nat": 156,
    "area_A2": 100.0,
    "c0_A": 20.0,
    "calc": {"kind": "uma", "checkpoint_sha256": "1"*64},
    "settings": {"kind": "단일점 (이완 없음 · 셀 그대로 · pbc 3 축)", "corrections": "없음"},
    "points": [{"tag": "01_d00p00", "delta_A": 0.0, "E_eV": -100.0}],
    "⛔": "원자료 — 화면 · 로그 · kb 허브 · open_items 에 옮기지 않는다 · 판독은 1저자가 부를 때 (V1 = v1-judge · sha256 을 open_items · 카드에 먼저 적은 뒤)"
}, ensure_ascii=False)
seal_sha = hashlib.sha256(seal_json.encode("utf-8")).hexdigest()

base_files = add_rawsums({
    "v1_uma_energies.json": seal_json,
    "v1_uma_energies.json.sha256": f"{seal_sha}  v1_uma_energies.json\n",
    "done.txt": "RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n",
    "node.txt": "기계   공유 RTX 3090 한 장 (Slurm 없음 · tmux gbthv1)\n0, NVIDIA GeForce RTX 3090, 550.54.14, 24576 MiB\nMODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\npython 3.11.15 · torch 2.8.0+cu128 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6\nGPU 문턱 합계 ≤ 8000 MiB · 계산 프로세스마다 < 1024 MiB · 시작 때 ok\n",
    "gates.txt": "  홈     실제 경로 ✓\n  사본   tmux gbthv1 · 도는 θ V1 드라이버 · 실행기 · 봉인된 폴더 (무효 런 1 빼고) · 끝나지 않은 폴더 없음 ✓\n  체크포인트 uma-s-1p1.pt 1 개 · 1173759575 B · sha256 07068e9c76702ca1… = 원장 ✓\n  GPU    제한 갈래 ✓ — RTX 3090 · 합계 100 / 24576 MiB → 표본 3 개\n",
    "chain.log": "[2026-12-21 06:30:48] 시작 — 검사 (판 · 체크포인트 · 홈 · GPU · 사본)\n[2026-12-21 06:31:40] 끝 (봉인)\n",
    "run.log": "[06:31:10] v1 · 단일점 4/15 · 22 s\n0%|▏▎▍▌▋▊▉█| 1/15\r100%|████████| 15/15\n봉인 → ~/work/runs/gbthv1_20261221_063048/out/v1_uma_energies.json · sha256 " + seal_sha + "\n",
    "preflight.log": "preflight ✓ · 주 점 15 · 탐침 2 = 주 점 기하 (16_kp_d00p00→01_d00p00, 17_kp_d10p00→15_d10p00) · 단일점 15 · 넓이 · c · SHA256SUMS 대조 통과\n",
    "progress.txt": f"mode=v1-run\nstage_order=s6:V1 단일점,seal:봉인\nstage.s6=끝\nstage.seal=끝\nsealed_sha256={seal_sha}\nverdict=봉인 끝\n",
    "gpumem.csv": "0, 2500\n0, 5700\n",
    "gpu_ours.csv": "ours, 2100\nours, [N/A]\n",
    "gpu_util.csv": "0, 61\n",
    "progress.json": json.dumps({"job": "v1", "step": 15, "wall_s": 50.1, "state": "single_points", "at": "06:31:39"}),
})

def run_gv(com, env_extra=None):
    gv_py = os.path.join(OUT_ROOT, "gv.py")
    open(gv_py, "w", encoding="utf-8").write(GV4 + "\n")
    env = os.environ.copy()
    if env_extra: env.update(env_extra)
    p = subprocess.run(
        ["python3", "-I", "-c",
         'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
         gv_py, repo, com, DST, NMR4, VWR4],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

c_ok = make_commit(base_files)
rc, out, err = run_gv(c_ok)
print(f"  realistic_13+1_ok: rc={rc}, lines={len(out.splitlines())}, err={err!r}")
for l in out.splitlines():
    if l.startswith("== "):
        print("   ", l)

# Test LC_ALL=C + PYTHONCOERCECLOCALE=0 + PYTHONUTF8=0 on gv(), CR, SJ, RX
print("\n=== 4. LC_ALL=C + PYTHONCOERCECLOCALE=0 + PYTHONUTF8=0 (Python 3.6 simulation) ===")
c_env = {"LC_ALL": "C", "LANG": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"}
rc_c, out_c, err_c = run_gv(c_ok, env_extra=c_env)
print(f"  gv() under LC_ALL=C PYTHONUTF8=0: rc={rc_c}, identical_output={out_c == out}, err={err_c!r}")
# Test python3 -I -c "$CR" under LC_ALL=C PYTHONUTF8=0
card_p = os.path.join(OUT_ROOT, "card_c.json")
open(card_p, "w", encoding="utf-8").write(json.dumps({"V1_기록_봉인": {"런": "gbthv1_20261221_063048", "봉인_sha256": seal_sha, "status": "closed"}}))
p_cr = subprocess.run(["python3", "-I", "-c", CR4, card_p, "gbthv1_20261221_063048", seal_sha], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, **c_env))
print(f"  CR under LC_ALL=C PYTHONUTF8=0 (fail print): rc={p_cr.returncode}, out={p_cr.stdout!r}, err={p_cr.stderr!r}")

print("\n=== 5. GV negative & edge cases ===")
gv_cases = []
# 1) NaN in progress.json
f1 = dict(base_files); f1["progress.json"] = '{"step": NaN, "inf": Infinity}'
gv_cases.append(("json_nan_inf_progress", add_rawsums(f1), None))
# 2) dup key in progress.json
f2 = dict(base_files); f2["progress.json"] = '{"step": 1, "step": 2}'
gv_cases.append(("json_dupkey_progress", add_rawsums(f2), None))
# 3) broken progress.json
f3 = dict(base_files); f3["progress.json"] = '{"step": '
gv_cases.append(("json_broken_progress", add_rawsums(f3), None))
# 4) uppercase .JSON
f4 = dict(base_files); f4["PROGRESS.JSON"] = '{}'
gv_cases.append(("upper_JSON", add_rawsums(f4), None))
# 5) .err / .tainted / .out
for ext in ("extra.err", "run.tainted", "job.out", "MANIFEST", ".redaction_proof"):
    fx = dict(base_files); fx[ext] = "hello\n"
    gv_cases.append((f"bad_name_{ext}", add_rawsums(fx), None))
# 6) U+0304 combining macron (from gb_theta_uma.py σ̄)
f6 = dict(base_files); f6["run.log"] = "sigma bar σ\u0304\n"
gv_cases.append(("odd_char_U0304", add_rawsums(f6), None))
# 7) ANSI ESC / ZWSP / Bidi RLO / non-UTF8
f7 = dict(base_files); f7["run.log"] = "\x1b[31mred\x1b[0m\n"
gv_cases.append(("ansi_esc", add_rawsums(f7), None))
f8 = dict(base_files); f8["run.log"] = "ok\u200b192.0.2.1\n"
gv_cases.append(("zwsp_U200B", add_rawsums(f8), None))
f9 = dict(base_files); f9["run.log"] = "ok\u202ehi\n"
gv_cases.append(("bidi_U202E", add_rawsums(f9), None))
f10 = dict(base_files); f10["run.log"] = b"ok\xff\n"
gv_cases.append(("bad_utf8", add_rawsums(f10), None))
# 8) literal \u001b inside JSON string (accepted per doc L923)
f11 = dict(base_files); f11["progress.json"] = '{"note": "\\u001b[31m"}'
gv_cases.append(("json_literal_esc_u001b", add_rawsums(f11), None))
# 9) executable mode 100755
gv_cases.append(("exec_mode_100755", base_files, {"run.log": "exec"}))
# 10) symlink 120000
gv_cases.append(("symlink_120000", dict(base_files, **{"gpu_util.csv": "gpumem.csv"}), {"gpu_util.csv": "symlink"}))
# 11) RAW_SHA256SUMS missing one line
f12 = dict(base_files); f12["RAW_SHA256SUMS"] = "\n".join(base_files["RAW_SHA256SUMS"].splitlines()[:-1]) + "\n"
gv_cases.append(("rawsums_truncated", f12, None))
# 12) RAW_SHA256SUMS CRLF
f13 = dict(base_files); f13["RAW_SHA256SUMS"] = base_files["RAW_SHA256SUMS"].replace("\n", "\r\n")
gv_cases.append(("rawsums_crlf", f13, None))
# 13) No viewable log (only hidden files)
f14 = add_rawsums({k: base_files[k] for k in ("v1_uma_energies.json", "v1_uma_energies.json.sha256", "progress.json")})
gv_cases.append(("no_viewable_logs", f14, None))
# 14) Escaping check: backslash + CR + tab in run.log
f15 = dict(base_files); f15["run.log"] = "a\\b\tc\rd\\r\\t\n"
gv_cases.append(("escape_bs_cr_tab", add_rawsums(f15), None))

for label, fdict, modes in gv_cases:
    c = make_commit(fdict, modes=modes)
    rc, out, err = run_gv(c)
    summary = out.splitlines()[1].strip() if rc != 0 and len(out.splitlines()) > 1 else (out.splitlines()[0] if out else "")
    if label == "escape_bs_cr_tab":
        run_lines = [l for l in out.splitlines() if l.startswith("run.log:")]
        print(f"  {label:24s} -> rc={rc} | {run_lines}")
    else:
        print(f"  {label:24s} -> rc={rc} | {summary[:100]}")