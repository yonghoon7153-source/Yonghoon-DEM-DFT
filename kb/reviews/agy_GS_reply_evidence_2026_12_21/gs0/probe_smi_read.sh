#!/usr/bin/env bash
# probe_smi_read.sh — Adversarial red-team probe of GR P1-3 (smi_read) at 4a09b2d70
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
PY=/tmp/venv_agy_theta/bin/python
RUNNER=/tmp/gs_review_4a09b2d70/tools/wad/run_gb_theta_uma_kgy.sh
OUT_JSON=/tmp/gs_probe_0/probe_smi_read.json
W=/tmp/gs_probe_0/work_smi_read
rm -rf "$W"
mkdir -p "$W/in" "$W/bin"

# Extract smi_read verbatim from runne
sed -n '/^smi_read() {/,/^}/p' "$RUNNER" > "$W/smi_read.sh"
if [ ! -s "$W/smi_read.sh" ]; then
  echo "FATAL: failed to extract smi_read" >&2
  exit 2
fi

# Build test input files (RFC-safe synthetic numeric tables only)
: > "$W/in/empty"
printf '233, 2500\n' > "$W/in/tiny"
: > "$W/in/small_41"
for ((i = 0; i < 40; i++)); do printf '%d, 2\n' $((100000 + i)) >> "$W/in/small_41"; done
printf '233, 2500\n' >> "$W/in/small_41"

: > "$W/in/big_2401"
for ((i = 0; i < 2400; i++)); do printf '%d, 2\n' $((100000 + i)) >> "$W/in/big_2401"; done
printf '233, 2500\n' >> "$W/in/big_2401"

printf '3800, 50\0\n' > "$W/in/nul"
printf '3800, 50\r\n' > "$W/in/cr"
printf '3800,\t50\n' > "$W/in/tab"
printf '3800, 50\x1b[31m\n' > "$W/in/esc"
printf '3800, 50\x7f\n' > "$W/in/del"
printf '3800, 50\x80\n' > "$W/in/highbit"
printf 'a\\cb\\0c\\040d\\x41e%%s%%nf#g'\''h"i$(id)`id`\\\\\n\n' > "$W/in/tricky_printf"
printf 'a\x5c\x63b\x5c\x30c\x5c\x5c\n' > "$W/in/backslash_c"
mkdir -p "$W/in/adir"
printf '3800, 50\n' > "$W/in/unreadable"
chmod 000 "$W/in/unreadable"

# Prepare fake od variants
cat > "$W/bin/od_fail_partial" <<'EOF'
#!/usr/bin/env bash
printf ' 38 30 30 30 2c 20 31\n'
exit 1
EOF
cat > "$W/bin/od_fail_empty" <<'EOF'
#!/usr/bin/env bash
exit 1
EOF
cat > "$W/bin/od_trunc_hex" <<'EOF'
#!/usr/bin/env bash
printf ' 38 30 3\n'
exit 0
EOF
cat > "$W/bin/od_upper_hex" <<'EOF'
#!/usr/bin/env bash
printf ' 0A 2A 7E\n'
exit 0
EOF
cat > "$W/bin/od_garbage" <<'EOF'
#!/usr/bin/env bash
printf ' 38 zz 30\n'
exit 0
EOF
chmod +x "$W/bin"/od_*

"$PY" - "$W" "$RUNNER" "$OUT_JSON" <<'PYEOF'
import json, os, shutil, subprocess, sys

W, RUNNER, OUT_JSON = sys.argv[1], sys.argv[2], sys.argv[3]
fn_path = os.path.join(W, "smi_read.sh")
results = []

def run_smi(name, prelude, infile, env_extra=None, expect_rc=None, expect_match_file=False, expect_empty=False, fake_od=None):
    out_file = os.path.join(W, f"out_{name}")
    if os.path.exists(out_file):
        os.unlink(out_file)
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    if fake_od:
        od_dir = os.path.join(W, f"oddir_{name}")
        os.makedirs(od_dir, exist_ok=True)
        shutil.copy2(fake_od, os.path.join(od_dir, "od"))
        env["PATH"] = od_dir + ":" + env.get("PATH", "/usr/bin:/bin")
    cmd = f'{prelude}; . "$0"; z=SENTINEL; smi_read z "$1"; r=$?; printf "%s" "$z" > "$2"; exit "$r"'
    p = subprocess.run(
        ["bash", "--norc", "--noprofile", "-c", cmd, fn_path, infile, out_file],
        env=env, capture_output=True
    )
    got = open(out_file, "rb").read() if os.path.exists(out_file) else b""
    ok = True
    notes = []
    if expect_rc is not None and p.returncode != expect_rc:
        ok = False
        notes.append(f"rc={p.returncode} != expected {expect_rc}")
    if expect_empty and got != b"":
        ok = False
        notes.append(f"got {len(got)} bytes, expected empty")
    if expect_match_file:
        want = open(infile, "rb").read()
        if got != want:
            ok = False
            notes.append(f"content mismatch: got={got!r} want={want!r}")
    results.append({
        "case": name,
        "rc": p.returncode,
        "out_len": len(got),
        "stderr": p.stderr.decode("utf-8", "replace")[:200],
        "pass": ok,
        "notes": "; ".join(notes) if notes else "ok",
    })

# 1. GR P1-3 here-string / ulimit attacks
run_smi("compat50_ulimit_f1_small41", "BASH_COMPAT=50; ulimit -f 1; trap '' XFSZ", f"{W}/in/small_41", expect_rc=1, expect_empty=True)
run_smi("compat50_ulimit_f1_tiny", "BASH_COMPAT=50; ulimit -f 1; trap '' XFSZ", f"{W}/in/tiny", expect_rc=0, expect_match_file=True)
run_smi("compat50_ulimit_f1_empty", "BASH_COMPAT=50; ulimit -f 1; trap '' XFSZ", f"{W}/in/empty", expect_rc=0, expect_empty=True)
run_smi("default_ulimit_f32_big2401", "ulimit -f 32; trap '' XFSZ", f"{W}/in/big_2401", expect_rc=1, expect_empty=True)
run_smi("default_big2401_ok", "true", f"{W}/in/big_2401", expect_rc=0, expect_match_file=True)

# 2. File / byte classification / tricky printf %b attacks
run_smi("empty_file", "true", f"{W}/in/empty", expect_rc=0, expect_empty=True)
run_smi("missing_file", "true", f"{W}/in/does_not_exist", expect_rc=1, expect_empty=True)
run_smi("unreadable_file", "true", f"{W}/in/unreadable", expect_rc=1, expect_empty=True)
run_smi("directory_as_file", "true", f"{W}/in/adir", expect_rc=1, expect_empty=True)
run_smi("nul_byte", "true", f"{W}/in/nul", expect_rc=2, expect_empty=True)
run_smi("cr_byte", "true", f"{W}/in/cr", expect_rc=2, expect_empty=True)
run_smi("tab_byte", "true", f"{W}/in/tab", expect_rc=2, expect_empty=True)
run_smi("esc_byte", "true", f"{W}/in/esc", expect_rc=2, expect_empty=True)
run_smi("del_byte", "true", f"{W}/in/del", expect_rc=2, expect_empty=True)
run_smi("highbit_byte", "true", f"{W}/in/highbit", expect_rc=2, expect_empty=True)
run_smi("tricky_printf_escapes", "true", f"{W}/in/tricky_printf", expect_rc=0, expect_match_file=True)
run_smi("backslash_c_escape", "true", f"{W}/in/backslash_c", expect_rc=0, expect_match_file=True)

# 3. Full 256-byte sweep (classification + exact byte round-trip)
byte_dir = os.path.join(W, "bytes")
os.makedirs(byte_dir, exist_ok=True)
for i in range(256):
    open(os.path.join(byte_dir, f"b_{i}"), "wb").write(bytes([i]))
p256 = subprocess.run(
    ["bash", "--norc", "--noprofile", "-c",
     '. "$0"; bad=0; for ((i=0;i<256;i++)); do smi_read z "$1/b_$i"; r=$?; '
     'if [ "$i" = 10 ] || { [ "$i" -ge 32 ] && [ "$i" -le 126 ]; }; then w=0; else w=2; fi; '
     'if [ "$r" != "$w" ]; then echo "byte $i: rc=$r want=$w"; bad=$((bad+1)); '
     'elif [ "$r" = 0 ] && ! cmp -s <(printf "%s" "$z") "$1/b_$i"; then echo "byte $i: content mismatch"; bad=$((bad+1)); fi; '
     'done; echo "BAD=$bad"', fn_path, byte_dir],
    capture_output=True, text=True
)
results.append({
    "case": "sweep_256_bytes_rc_and_roundtrip",
    "rc": p256.returncode,
    "out_len": len(p256.stdout),
    "stderr": p256.stderr[:200],
    "pass": p256.stdout.strip() == "BAD=0",
    "notes": p256.stdout.strip(),
})

# 4. od failures / malformed od outputs
run_smi("od_fail_partial", "true", f"{W}/in/tiny", fake_od=f"{W}/bin/od_fail_partial", expect_rc=1, expect_empty=True)
run_smi("od_fail_empty", "true", f"{W}/in/tiny", fake_od=f"{W}/bin/od_fail_empty", expect_rc=1, expect_empty=True)
run_smi("od_trunc_hex", "true", f"{W}/in/tiny", fake_od=f"{W}/bin/od_trunc_hex", expect_rc=2, expect_empty=True)
run_smi("od_upper_hex", "true", f"{W}/in/tiny", fake_od=f"{W}/bin/od_upper_hex", expect_rc=2, expect_empty=True)
run_smi("od_garbage", "true", f"{W}/in/tiny", fake_od=f"{W}/bin/od_garbage", expect_rc=2, expect_empty=True)

# 5. Hostile caller IFS directly on smi_read (verifies local IFS=$' \t\n' at line 151)
for label, ifs_expr in [
    ("ifs_nl_tab", "IFS=$'\\n\\t'"),
    ("ifs_colon", "IFS=':'"),
    ("ifs_empty", "IFS=''"),
    ("ifs_a", "IFS='a'"),
    ("ifs_0", "IFS='0'"),
    ("ifs_hash", "IFS='#'"),
    ("ifs_space", "IFS=' '"),
    ("ifs_backslash", "IFS='\\\\'"),
]:
    run_smi(f"hostile_{label}_tiny", ifs_expr, f"{W}/in/tiny", expect_rc=0, expect_match_file=True)
    run_smi(f"hostile_{label}_nul", ifs_expr, f"{W}/in/nul", expect_rc=2, expect_empty=True)
    run_smi(f"hostile_{label}_compat50_f1", f"{ifs_expr}; BASH_COMPAT=50; ulimit -f 1; trap '' XFSZ",
            f"{W}/in/small_41", expect_rc=1, expect_empty=True)

# 6. Shell options: nocasematch, globasciiranges off, set -e
run_smi("opt_nocasematch_tiny", "shopt -s nocasematch", f"{W}/in/tiny", expect_rc=0, expect_match_file=True)
run_smi("opt_noglobasciiranges_utf8", "shopt -u globasciiranges", f"{W}/in/tiny",
        env_extra={"LC_ALL": "C.UTF-8"}, expect_rc=0, expect_match_file=True)
run_smi("opt_set_e_tiny", "set -e", f"{W}/in/tiny", expect_rc=0, expect_match_file=True)

# 7. Bash startup IFS reset check
p_ifs = subprocess.run(
    ["bash", "--norc", "--noprofile", "-c", 'printf "%q" "$IFS"'],
    env={**os.environ, "IFS": ":"},
    capture_output=True, text=True
)
results.append({
    "case": "bash_startup_resets_env_IFS",
    "rc": p_ifs.returncode,
    "out_len": len(p_ifs.stdout),
    "stderr": p_ifs.stderr[:200],
    "pass": p_ifs.stdout == "$' \\t\\n'",
    "notes": f"inherited env IFS=':' -> bash saw IFS={p_ifs.stdout}",
})

# Cleanup chmod 000
os.chmod(f"{W}/in/unreadable", 0o600)

runner_lines = open(RUNNER, encoding="utf-8").read().splitlines()
top_ifs = [i+1 for i, l in enumerate(runner_lines[:100]) if "IFS=" in l]
void_seal_lines = [(i+1, l) for i, l in enumerate(runner_lines) if 173 <= i+1 <= 180]
smi_read_lines = [(i+1, l) for i, l in enumerate(runner_lines) if 150 <= i+1 <= 160]

summary = {
    "probe": "probe_smi_read",
    "commit": "4a09b2d70",
    "runner": RUNNER,
    "top_100_IFS_lines": top_ifs,
    "smi_read_has_local_IFS": any("IFS=$' \\t\\n'" in l for _, l in smi_read_lines),
    "void_seal_uses_bare_read": any("while read -r" in l for _, l in void_seal_lines),
    "total": len(results),
    "passed": sum(1 for r in results if r["pass"]),
    "failed": [r for r in results if not r["pass"]],
    "results": results,
}
with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(f"probe_smi_read: {summary['passed']}/{summary['total']} passed; failed={[r['case'] for r in summary['failed']]}")
PYEOF
