"""B: the runner under a gate.  A command of the runner is stopped at its k-th simple command (bash DEBUG trap, put in from outside
through BASH_ENV - the runner's file is not touched), somebody else does something, and it goes on, or it is gone for good.

Every command runs in a PID namespace of its own (unshare -pf --mount-proc), one shell above it: its own process number ($$) is 2 in
every one of them - two login nodes that gave two commands the same number.  'gone for good' = the namespace ends (the kernel takes
everything in it away at once, like a reboot or a lost node); this script sends no signal.

Stand-in Slurm: one state per job, answers as real ones would be (-o State: '<STATE>', -o JobID,State: '<job>|<STATE>'); every
submission gets its own number and keeps its script.  The arm function is a stand-in; nothing is submitted anywhere.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import common

GATE_SH = r'''
case "$0" in
  */r3_run.sh)
    if [ -n "${GATE:-}" ]; then
      __gate() {
          local n
          n=0
          read -r n < "$GATE/n" 2>/dev/null
          n=$((n + 1))
          printf '%s\n' "$n" > "$GATE/n"
          if [ -n "${GATE_LOG:-}" ]; then printf '%s\t%s\t%s\t%s\n' "$n" "$1" "$BASH_SUBSHELL" "${2//$'\n'/ }" >> "$GATE/steps"; fi
          if [ "$n" = "${GATE_AT:-0}" ]; then
              printf '%s\t%s\t%s\n' "$n" "$1" "${2//$'\n'/ }" > "$GATE/reached.new"
              /bin/mv "$GATE/reached.new" "$GATE/reached"
              while [ ! -e "$GATE/go" ]; do /bin/sleep 0.01; done
          fi
      }
      set -o functrace
      trap '__gate "$LINENO" "$BASH_COMMAND"' DEBUG
    fi
    ;;
esac
'''
ONE_UP = 'r=$1; shift; bash "$r" "$@"; exit $?'                       # the runner's own number is 2 in the namespace
ONE_UP_OTHER = 'r=$1; shift; /bin/true; /bin/true; bash "$r" "$@"; exit $?'  # ... and 4 here


def shm() -> str | None:
    return "/dev/shm" if os.path.isdir("/dev/shm") else None


class Site:
    """One run folder with its stand-in Slurm."""

    def __init__(self, t, drv, suite, *, launch: str | None = "999123", states: dict | None = None, wait: bool = False) -> None:
        self.t, self.drv = t, drv
        self.root = Path(tempfile.mkdtemp(prefix="atkb_", dir=shm()))
        self.slurm, self.run, self.out, self.env = t._v28_folder(drv, self.root, suite, launch=launch)
        if suite is None:
            st = drv.prelaunch_rule(t._probe_rec(36, drv.C0_PROBE_MS[36]), t._probe_rec(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32, steps=200)
            (self.run / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
            (self.run / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
        t._v29_slurm(self.slurm)
        d, b = self.slurm.d, self.slurm.fake.bin
        self.d = d
        nap = "/bin/sleep 0.0$((RANDOM % 6))\n" if wait else ""
        t._mkexe(b / "sacct", nap + 'j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")\n'
                 f'if [ -f "{d}/down" ]; then exit 1; fi\nif [ ! -s "{d}/state_$j" ]; then exit 0; fi\ns=$(cat "{d}/state_$j")\n'
                 'case "$*" in *JobID,State*) echo "$j|${s%|}" ;; *) echo "${s%|}" ;; esac\n' + nap)
        if os.environ.get("ATK_BASH"):       # <folder with another bash in it>[:<folder with its library>]
            other, _, lib = os.environ["ATK_BASH"].partition(":")
            (b / "bash").symlink_to(Path(other) / "bash")
            self.env["LD_LIBRARY_PATH"] = lib
        self.truth = {k: {v} for k, v in (states or {}).items()}
        for j, s in (states or {}).items():
            self.slurm.over(j, s)
        self._quick_check()
        self.log_n = 0

    def _quick_check(self) -> None:
        """The driver's --check answer is asked once and given again (it does not look at the run folder)."""
        real = self.env["S3R3_PY"]
        keep = Path(os.environ["COAT_ATK_WORK"]) / f"check_{Path(self.drv.__file__).resolve().parents[1].name}.json"
        if not keep.is_file():
            p = subprocess.run([real, "-I", str(self.drv.__file__), "--check"], capture_output=True, text=True, timeout=600)
            assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
            keep.write_text(p.stdout, encoding="utf-8")
        w = self.root / "py"
        w.write_text("#" + chr(33) + f'/bin/bash\ncase "$*" in *" --check") cat "{keep}"; exit 0 ;; esac\nexec "{real}" "$@"\n', encoding="utf-8")
        w.chmod(0o755)
        self.env["S3R3_PY"] = str(w)

    def argv(self, cmd, other: bool = False) -> list[str]:
        return ["unshare", "-pf", "--mount-proc", "bash", "-c", ONE_UP_OTHER if other else ONE_UP, "above", str(self.t.RUNNER), *cmd]

    def sh(self, *cmd, other: bool = False, timeout: float = 300) -> subprocess.CompletedProcess:
        return subprocess.run(self.argv(cmd, other), env=self.env, capture_output=True, text=True, timeout=timeout)

    def steps(self, *cmd) -> list[tuple[int, int, int, str]]:
        """Every simple command of one whole run: (number, line, depth, text)."""
        g = self._gate()
        p = subprocess.run(self.argv(cmd), env=dict(self.env, BASH_ENV=str(g / "gate.sh"), GATE=str(g), GATE_LOG="1"), capture_output=True, text=True, timeout=600)
        self.last = p
        return [(int(a), int(b), int(c), d) for a, b, c, d in (ln.split("\t", 3) for ln in (g / "steps").read_text(encoding="utf-8", errors="replace").splitlines())]

    def _gate(self) -> Path:
        self.log_n += 1
        g = self.root / f"gate{self.log_n}"
        g.mkdir()
        (g / "gate.sh").write_text(GATE_SH, encoding="utf-8")
        return g

    def at(self, k: int, cmd, act, gone: bool = False) -> tuple[int | None, str, str]:
        """cmd is stopped before its k-th simple command; act() happens; then it goes on, or is gone for good.
        -> (its exit code, what it said, where it was stopped)"""
        g = self._gate()
        env = dict(self.env, BASH_ENV=str(g / "gate.sh"), GATE=str(g), GATE_AT=str(k))
        said = self.root / f"said{self.log_n}"
        with open(said, "wb") as fh:
            if gone:
                # the namespace's first process ends as soon as the runner has come to its place: the kernel ends the rest of it
                inner = ('r=$1; shift; bash "$r" "$@" & \nfor i in $(seq 1 60000); do if [ -e "$GATE/reached" ]; then exit 99; fi; '
                         'if [ -z "$(jobs -r)" ]; then wait $(jobs -p) 2>/dev/null; exit 98; fi; /bin/sleep 0.005; done\n')
                p = subprocess.Popen(["unshare", "-pf", "--mount-proc", "bash", "-c", inner, "above", str(self.t.RUNNER), *cmd], env=env, stdout=fh, stderr=subprocess.STDOUT)
                rc = p.wait(timeout=600)
                where = (g / "reached").read_text(encoding="utf-8", errors="replace").strip() if (g / "reached").exists() else ""
                act()
            else:
                p = subprocess.Popen(self.argv(cmd), env=env, stdout=fh, stderr=subprocess.STDOUT)
                t0 = time.time()
                while not (g / "reached").exists() and p.poll() is None and time.time() - t0 < 600:
                    time.sleep(0.005)
                where = (g / "reached").read_text(encoding="utf-8", errors="replace").strip() if (g / "reached").exists() else ""
                try:
                    act()
                finally:
                    (g / "go").touch()
                    rc = p.wait(timeout=600)
        return rc, said.read_text(encoding="utf-8", errors="replace"), where

    def false_lines(self) -> list[tuple[str, str]]:
        """Every line of an accounting text anywhere in the run folder that is no true answer for its job."""
        bad = []
        for p in sorted(self.run.rglob("*")):
            if p.is_file() and ("accounting" in p.name or p.name == "answers"):
                for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
                    w = ln.split()[-2:]
                    if len(w) != 2 or w[1] not in self.truth.get(w[0], ()):
                        bad.append((p.relative_to(self.run).as_posix(), ln))
        return bad

    def left(self) -> list[str]:
        """What a command must not leave behind."""
        return sorted(p.name for p in self.run.iterdir() if p.name.startswith(".s3r3_") and p.name not in (".s3r3_stage_marker", ".s3r3_probe_status"))

    def keep(self) -> None:
        for name in ("run", "jobs"):
            shutil.rmtree(self.root / f"keep_{name}", ignore_errors=True)
            shutil.copytree(self.root / name, self.root / f"keep_{name}", symlinks=True)

    def back(self) -> None:
        for name in ("run", "jobs"):
            shutil.rmtree(self.root / name, ignore_errors=True)
            shutil.copytree(self.root / f"keep_{name}", self.root / name, symlinks=True)

    def close(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


def pick(steps, skip_lines=()) -> list[int]:
    """The step numbers worth a stop: the first and the last time a (line, text) is run (loops over 20 pins, 9 arms are cut short)."""
    first, last = {}, {}
    for n, line, _depth, text in steps:
        key = (line, text if len(text) < 200 else text[:200])
        first.setdefault(key, n)
        last[key] = n
    seen_line: dict[int, int] = {}
    out = set()
    for key, n in first.items():
        seen_line[key[0]] = seen_line.get(key[0], 0) + 1
        if seen_line[key[0]] <= 2:            # one line with ever new text (a loop variable): two of them are enough
            out |= {n, last[key]}
    return sorted(out)
