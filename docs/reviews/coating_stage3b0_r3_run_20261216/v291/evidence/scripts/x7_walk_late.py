"""The review's random operator walks (w1_walk.py) with one more fault: only the runner's own process ends (kill / kill -9) while its sbatch is at
work, and the job is accepted a moment later: nobody has recorded it, and for the launch no command can (CA29-02).  The operator goes on at
random, the job runs, waits or is cancelled.  Asked as in w1_walk.py: an attempt computed twice, a finished result changed, the stage stuck.
argv as for w1_walk.py: seed, walks, steps, prompt"""
import sys
from pathlib import Path
s = Path(__file__).with_name("w1_walk.py").read_text(encoding="utf-8")
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)
rep("            sig, where, twice = how\n", "            sig, where, twice = how; late = twice == 'late'; twice = twice is True\n")
rep("                    os.killpg(p.pid, sig)\n                    if twice:", "                    os.kill(p.pid, sig) if late else os.killpg(p.pid, sig)\n                    if twice:")
rep("        new = [j for j in self.slurm.submitted() if j not in before]; self.new_jobs()\n",
    "        if how not in ('none', 'refuse', 'lost', 'lost_silent') and how[2] == 'late': T._v291_until(lambda: set(self.slurm.submitted()) - before, 5.0); tally['late jobs'] += 1\n"
    "        new = [j for j in self.slurm.submitted() if j not in before]; self.new_jobs()\n")
rep("(signal.SIGKILL, \"before\", False)), (8, 1, 2, 2, 2, 1, 2, 1, 2, 1))[0]", "(signal.SIGKILL, \"before\", False), (signal.SIGTERM, \"before\", \"late\"), (signal.SIGKILL, \"before\", \"late\")), (6, 1, 2, 2, 2, 1, 2, 1, 2, 1, 5, 5))[0]")
exec(compile(s, "w1_walk_late", "exec"), {"__name__": "__main__", "__file__": __file__})
