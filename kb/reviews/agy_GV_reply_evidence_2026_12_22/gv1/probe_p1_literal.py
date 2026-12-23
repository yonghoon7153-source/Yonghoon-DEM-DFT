import os, re, subprocess, tempfile, shutil, sys

# Extract rd.py verbatim from commit 1957613ef Stage-2 collect block
md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
m = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", md, re.S)
assert m, "Could not extract rd.py"
rd_src = m.group(1)
rd_path = "/tmp/gv_agy_probe_1/extracted_rd.py"
open(rd_path, "w", encoding="utf-8").write(rd_src)

# Load ip_hits, v6_in, ver_spans directly by importing helper defs (up to md, a = sys.argv[1:])
helper_src = rd_src.split("md, a = sys.argv[1], sys.argv[2:]")[0]
ns = {}
exec(compile(helper_src, "rd_helpers", "exec"), ns)
ip_hits = ns["ip_hits"]
v6_in = ns["v6_in"]
ver_spans = ns["ver_spans"]

print("=== 1. IPv4 / IPv6 ADVERSARIAL PROBES (ip_hits) ===")
ip_cases = [
    # IPv4 standard & edge
    ("v4_basic", b"peer 192.0.2.1 ok", True),
    ("v4_zeros", b"0.0.0.0", True),
    ("v4_max", b"255.255.255.255", True),
    ("v4_out_of_range", b"256.0.0.1", False),
    ("v4_leading_zeros", b"192.000.002.001", True),
    ("v4_leading_zero_4digit", b"0192.0.2.1", True),
    ("v4_trailing_4digit", b"192.0.2.1000", False),
    ("v4_adj_alpha_prefix", b"host192.0.2.1", True),
    ("v4_adj_alpha_suffix", b"192.0.2.1host", True),
    ("v4_port", b"192.0.2.1:8080", True),
    ("v4_url", b"http://192.0.2.1/path", True),
    ("v4_underscore", b"peer_192.0.2.1_end", True),
    ("v4_trailing_dot", b"see 192.0.2.1.", True),
    ("v4_leading_dot", b".192.0.2.1", True),
    ("v4_five_octets", b"192.0.2.1.5", True),
    ("v4_qe_ver_741", b"Program PWSCF v.7.4.1 starts on 22Dec2026", False),
    ("v4_qe_ver_spoof", b"Program PWSCF v.192.0.2.1 starts on 22Dec2026", True),
    # IPv6 standard & edge
    ("v6_full", b"2001:0db8:0000:0000:0000:0000:0000:0001", True),
    ("v6_compressed", b"2001:db8::1", True),
    ("v6_upper", b"2001:DB8::A1B2", True),
    ("v6_loopback", b"host ::1 ok", True),
    ("v6_loopback_start", b"::1", True),
    ("v6_unspec_only", b"only :: here", False),
    ("v6_trailing_dcolon", b"2001:db8::", True),
    ("v6_ipv4_mapped", b"::ffff:192.0.2.1", True),
    ("v6_ipv4_mapped_upper", b"::FFFF:192.0.2.1", True),
    ("v6_ipv4_mapped_full", b"0:0:0:0:0:ffff:192.0.2.1", True),
    ("v6_zone_eth0", b"2001:db8::1%eth0", True),
    ("v6_zone_url_pct25", b"http://[2001:db8::1%25eth0]:8080/", True),
    ("v6_bracket_url", b"http://[2001:db8::1]:8080/a", True),
    ("v6_peer_eq", b"peer=2001:db8::7.conf", True),
    ("v6_peer_underscore", b"peer_2001:db8::7", True),
    ("v6_peer_underscore_2col", b"peer_2001::7", True),
    ("v6_dot_prefix_alpha", b"x.2001::7", True),
    ("v6_dot_prefix_alnum_2col", b"node1.2001::7", True),
    ("v6_dot_prefix_hex_2col", b"hosta.2001::7", True),
    ("v6_dot_prefix_ipv6_loopback", b"v6.::1", True),
    ("v6_dot_prefix_3col", b"node1.2001:db8::7", True),
    ("v6_alpha_prefix_3col", b"host2001:db8::7", True),
    ("v6_alpha_prefix_2col", b"host2001::7", True),
    ("v6_hex_prefix_2col_word", b"cafe2001::7", True),
    ("v6_hex_prefix_3col_word", b"cafe2001:db8::7", True),
    ("v6_hex_suffix_5digits", b"2001:db8::1234cpu", True),
    ("v6_hex_suffix_end", b"2001:db8::1234end", True),
    ("v6_hex_suffix_full8", b"2001:0db8:0:0:0:0:0:1234abc", True),
    ("v6_nonhex_suffix", b"2001:db8::1234node", True),
    ("v6_port_9groups", b"2001:db8:0:0:0:0:0:1:8080", True),
    ("v6_triple_colon_before", b"foo:::2001:db8::1", True),
    ("v6_triple_colon_after", b"2001:db8:::80", True),
    ("v6_cpp_double_colon", b"std::vector", False),
    ("v6_cpp_hex_double_colon", b"dead::beef", False),
    ("v6_cpp_hex_ident", b"foo_dead::beef", True),
    ("v6_long_dot_chain_before", b"1.2.3.4.5.6.7.8.9.10.2001:db8::1", True),
    ("v6_long_colon_chain_45", b"a:" * 30 + b"2001:db8::1", True),
    ("v6_filename_dot_csv", b"2001:db8::1.csv", True),
    ("v6_filename_dcolon_conf", b"2001:db8::.conf", True),
    ("v6_leading_zero_5digit_group", b"02001:db8::1", True),
]
for name, payload, expected in ip_cases:
    st = {"01_step.out"}
    spans = ver_spans("01_step.out", payload, st)
    hits = ip_hits(payload, spans)
    got = bool(hits)
    mark = "OK" if got == expected else "DIFF!"
    print(f"  [{mark:5s}] {name:30s} expected={str(expected):5s} got={str(got):5s} payload={payload!r}")

print("\n=== 2. FULL rd.py check PROBES (home, symlinks, user, host, filenames) ===")
base = tempfile.mkdtemp(prefix="rd_probe_", dir="/tmp/gv_agy_probe_1")
try:
    real_home = os.path.join(base, "real", "testuser")
    link_home = os.path.join(base, "link_home")
    os.makedirs(os.path.join(real_home, "work", "ibb_jobs", "gbrlx111_999"), exist_ok=True)
    os.symlink(real_home, link_home)

    # Also test symlink with .. in target and multi-hop symlink
    alt_dir = os.path.join(base, "a", "b")
    os.makedirs(alt_dir, exist_ok=True)
    os.symlink("../../real/testuser", os.path.join(alt_dir, "sym_home"))
    hop2 = os.path.join(base, "hop2")
    os.symlink(os.path.join(alt_dir, "sym_home"), hop2)

    def run_check(files_dict, home_env, ph, u="testuser", hn="login01.cluster.example.invalid"):
        g = tempfile.mkdtemp(dir=base)
        for fn, content in files_dict.items():
            open(os.path.join(g, fn), "wb").write(content)
        env = dict(os.environ)
        env["HOME"] = home_env
        p = subprocess.run(["python3", "-I", rd_path, "check", "gbrlx111_999", g, u, ph, hn],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return p.returncode, p.stdout.decode("utf-8", "replace").strip(), p.stderr.decode("utf-8", "replace").strip()

    check_cases = [
        ("clean", {"a.txt": b"hello world\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_symlink_body", {"a.txt": (link_home + "/x\n").encode()}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_realpath_body", {"a.txt": (real_home + "/x\n").encode()}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_double_slash_body", {"a.txt": (real_home.replace("/", "//") + "/x\n").encode()}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_trailing_slash_env", {"a.txt": (link_home + "\n").encode()}, link_home + "/", real_home + "/", "testuser", "login01.cluster.example.invalid"),
        ("home_case_upper", {"a.txt": (real_home.upper() + "/x\n").encode()}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_case_upper_no_user", {"a.txt": (os.path.join(base, "REAL", "other") + "\n").encode()}, os.path.join(base, "real", "other"), "", "alice", "login01.cluster.example.invalid"),
        ("home_hop2_intermediate", {"a.txt": (os.path.join(alt_dir, "sym_home") + "/x\n").encode()}, hop2, real_home, "testuser", "login01.cluster.example.invalid"),
        ("user_upper", {"a.txt": b"by TESTUSER ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("user_underscore", {"a.txt": b"job_testuser_1\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("user_attached_digit", {"a.txt": b"testuser2 ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("user_in_filename", {"testuser_out.txt": b"clean\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("host_fqdn", {"a.txt": b"on login01.cluster.example.invalid ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("host_short", {"a.txt": b"on login01 ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("host_short_upper", {"a.txt": b"on LOGIN01 ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("host_domain_only", {"a.txt": b"on cluster.example.invalid ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("host_when_hn_is_short_and_log_has_fqdn", {"a.txt": b"on login01.cluster.example.invalid ok\n"}, link_home, real_home, "testuser", "login01"),
        ("host_in_filename", {"login01.log": b"clean\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("ip_v4_in_filename", {"log_192.0.2.1.txt": b"clean\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("ip_v6_in_filename", {"2001:db8::1.txt": b"clean\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("ip_v6_node1_dot_in_body", {"a.txt": b"peer node1.2001::7 ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("ip_v6_5hex_suffix_in_body", {"a.txt": b"peer 2001:db8::1234cpu ok\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_bind_mount_other_prefix", {"a.txt": b"/mnt/data/otherhome/work/x\n"}, link_home, real_home, "testuser", "login01.cluster.example.invalid"),
        ("home_root_slash", {"a.txt": b"clean\n"}, "/", "", "testuser", "login01.cluster.example.invalid"),
        ("host_localhost_skipped", {"a.txt": b"localhost\n"}, link_home, real_home, "testuser", "localhost"),
        ("host_localhost_fqdn_short", {"a.txt": b"localhost.example.invalid\n"}, link_home, real_home, "testuser", "localhost.example.invalid"),
    ]
    for label, fd, he, ph, u, hn in check_cases:
        rc, out, err = run_check(fd, he, ph, u, hn)
        print(f"  {label:40s} rc={rc} out={out!r} err={err!r}")
finally:
    shutil.rmtree(base, ignore_errors=True)
