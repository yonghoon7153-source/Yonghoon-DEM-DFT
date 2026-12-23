#!/usr/bin/env python3
"""믹서 D3 탐색 팔 R1_B3 짝 판독 블록 시험 (docs/reviews/mixer_d3_exploration_arm_launch_20261221/readout_block/).

    python3 -B scripts/test_mixer_d3_r1b3_readout_block.py                       # 도구 = 이 인터프리터
    D3READ_TEST_PY=<python3.8> python3 -B scripts/test_mixer_d3_r1b3_readout_block.py   # 도구 = 다른 인터프리터
    D3READ_TEST_REAL=1 python3 -B scripts/test_mixer_d3_r1b3_readout_block.py RealSize  # 100,000 알갱이 한 번 (디스크 약 3 GB · 몇 분)

개발 자료 · 판정 아님.  서버 · 제출 · 시뮬레이션 덤프는 쓰지 않는다 — 가짜 홈 · 가짜 sbatch/squeue/sacct/scancel ·
손으로 만든 프레임뿐이다.

합성 런이 진짜 관측기를 지나는 법: 덱 · 메타 = 커밋된 11-09 후보 (진짜 바이트) · 로그 = 커밋된 회수 로그 (계정 이름만 가린
진짜 로그) · 프레임 = 알갱이 300 개 (덩이 10 개 · 답을 손으로 셀 수 있다) · E0 덱과 메타 = 준비 도구의 레시피 (진짜 바이트) ·
E0 로그와 t0 프레임만 합성.  그래서 판독 도구 사본에서 바꾸는 것은 셋뿐이다: E0 로그와 t0 프레임의 sha256 두 개 + 알갱이 수
(validate_case 는 그대로 부르고 계획 수만 300 으로).  RealSize 는 sha256 두 개만 바꾼다.
"""
import base64
import functools
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
LAUNCH = REPO / 'docs/reviews/mixer_d3_exploration_arm_launch_20261221'
BLOCK_DIR = LAUNCH / 'readout_block'
MAKE = BLOCK_DIR / 'make_block.py'
TOOL = BLOCK_DIR / 'd3read.py'
WRAP = BLOCK_DIR / 'd3read.sh'
BLOCK = BLOCK_DIR / 'block.txt'
RET = REPO / 'docs/data/mixer_d3_r1b3_return_20261223'
CAND = REPO / 'docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets'
READ_TOOL = REPO / 'scripts/mixer_precal_map_readout.py'
MIXING_TOOL = REPO / 'docs/reviews/mixer_b2_multiseed_20261202/mixing_block/mixer_b2_mixing.py'
N0_REL = 'docs/reviews/nonrint_go_returns_20261120/n0/observation_receipt.json'
CELLS_REL = 'docs/reviews/mixer_precal_map_draft_evidence_20261104/proposed_cells.tsv'
DEST = 'mixer_d3_r1b3_readout_20261223'
CASES = {'U': 'PRECAL_R1_B3_U', 'C': 'PRECAL_R1_B3_C'}
JOBS = {'U': '435177', 'C': '435178'}
CHECKED_FILES = ('in.mixer', 'deck_meta.json', 'log.liggghts', 'job_start.json', 'job_end.json', 'submission.receipt.json')
LABELS = 'DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT'
HEADER = LABELS.split()
NAME = '보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님'
MAP_ID = 'precal-map-1104'
MODULES = ('mixer_precal_observe', 'mixer_precal_prepare', 'mixer_contact_reader', 'measure_mixing_index',
           'measure_bed_aspect', 'make_mixer_deck', 'mixer_deck_readback', 'mixer_deck_diff', 'make_mixer_resume')
RESUME_COMMIT = '974181de3'
DE = 32976
ALL_STEPS = [DE * i for i in range(1, 235)]
T0 = 1121184
BIN = list(range(4418784, 7683408 + 1, DE))
USED = [T0] + BIN
E0_T0 = 1121000
E0_FRAME = 'post/mix_%d.liggghts' % E0_T0
USER = 'synthuser'
PY = sys.executable
TOOL_PY = os.environ.get('D3READ_TEST_PY') or PY
VALUE_WORDS = ('bin1_mean', 'se_frac', 'se_attached', 'se_per_am', 'C_minus_U', 'U_minus_N0', 'M_mean', 'rounding_range',
               'largest_frac', 'mean_size_number', '%p')

# ───────────────────────── 합성 프레임 (덩이 10 개 · 덩이 안에서는 모두 겹치고 덩이끼리는 멀다) ─────────────────────────
N_AT = 300
TYPES = [1] * 30 + [2] * 60 + [3] * 210
RADII = {1: 0.0006813, 2: 0.0003028, 3: 7.57e-05}
R_DRUM = 0.01258325
YZ = ((4, 22), (10, 10), (10, 34), (16, 16), (16, 28), (22, 4), (22, 40), (28, 22), (34, 10), (34, 34))
AM_T0 = (30, 30, 30, 0, 0, 0, 0, 0, 0, 0)            # 층상 — AM 이 세 덩이에 몰림
AM_E0 = (9, 9, 9, 9, 9, 9, 9, 9, 12, 6)
AM_U = ((29, 13, 12, 9, 9, 6, 6, 3, 3, 0), (18, 15, 12, 9, 9, 9, 6, 6, 3, 3), (30, 12, 12, 9, 9, 9, 9, 0, 0, 0))
AM_C = ((12, 12, 9, 9, 9, 9, 9, 9, 6, 6), (15, 12, 12, 9, 9, 9, 9, 9, 6, 0))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def sha_file(p):
    return sha(Path(p).read_bytes())


def jbytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def am_counts(arm, step):
    if step == T0:
        return AM_T0
    if step == E0_T0:
        return AM_E0
    table = AM_U if arm == 'U' else AM_C
    k = step // DE
    row = table[k % len(table)]
    return row[k % 10:] + row[:k % 10]


def frame_bytes(arm, step):
    """한 프레임 — 열 12 개 (진짜 덱의 dump 줄 그대로) · 알갱이 번호와 상은 모든 프레임에서 같다."""
    counts = am_counts(arm, step)
    assert sum(counts) == 90
    rng = np.random.default_rng(int(sha(('SYNTHETIC|%s|%d' % (arm, step)).encode())[:12], 16))
    am = list(rng.permutation(np.arange(1, 91)))
    se = list(rng.permutation(np.arange(91, 301)))
    rows = []
    for b, (j, k) in enumerate(YZ):
        members = [am.pop() for _ in range(counts[b])] + [se.pop() for _ in range(30 - counts[b])]
        c = ((-1) ** b * 0.002, -R_DRUM + 2 * R_DRUM * (j + 0.5) / 48, -R_DRUM + 2 * R_DRUM * (k + 0.5) / 48)
        for m in members:
            x, y, z = (float(v) for v in np.array(c) + rng.uniform(-1e-5, 1e-5, 3))
            rows.append('%d %d %.9g %.9g %.9g 0 0 0 0 0 0 %.17g ' % (m, TYPES[m - 1], x, y, z, RADII[TYPES[m - 1]]))
    order = rng.permutation(len(rows))
    head = ('ITEM: TIMESTEP\n%d\nITEM: NUMBER OF ATOMS\n%d\nITEM: BOX BOUNDS ff ff ff\n-0.0126 0.0126\n-0.0126 0.0126\n'
            '-0.0126 0.0126\nITEM: ATOMS id type x y z vx vy vz fx fy fz radius \n' % (step, N_AT))
    return (head + '\n'.join(rows[i] for i in order) + '\n').encode('ascii')


def hand_fractions(arm):
    """손으로 센 bin1 평균 — 덩이에 SE 가 둘 이상이면 군집 · AM 이 하나라도 있으면 부착."""
    cl = at = 0
    for s in BIN:
        c = am_counts(arm, s)
        cl += sum(30 - a for a in c if 30 - a >= 2)
        at += sum(30 - a for a in c if a >= 1)
    return cl / (210.0 * len(BIN)), at / (210.0 * len(BIN))


@functools.lru_cache(maxsize=None)
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_tool():
    return load(READ_TOOL, 'mixer_precal_map_readout_for_block_test')


def approved_bytes(name):
    if name == 'make_mixer_resume':
        return subprocess.run(['git', '-C', str(REPO), 'show', RESUME_COMMIT + ':scripts/make_mixer_resume.py'],
                              stdout=subprocess.PIPE, check=True).stdout
    return (REPO / 'scripts' / (name + '.py')).read_bytes()


@functools.lru_cache(maxsize=None)
def e0_files(real=False):
    """E0 네 파일 — 덱 · 메타 = 준비 도구 레시피 (E0 수령 기록의 sha256 과 같은 바이트) · 로그 · t0 프레임 = 합성."""
    tpo = load(REPO / 'scripts/test_mixer_precal_observe.py', 'test_mixer_precal_observe_for_block_test')
    item = tpo.O.preparation.prepare_case('PRECAL_E0')
    log = tpo.actual_log(item['deck'].decode('utf-8'), {'ins': 100000}).encode('utf-8')
    return {'in.mixer': item['deck'], 'deck_meta.json': jbytes(item['meta']), 'log.liggghts': log,
            E0_FRAME: real_frame(E0_T0, 'e0') if real else frame_bytes('E0', E0_T0)}


SMALL_PATCH = '''
def _synthetic_counts(obs):
    """SYNTHETIC test copy only: the real recipe check runs, only the planned particle numbers become 300."""
    real = obs.validate_case

    def bind(case_id, deck, meta):
        B = real(case_id, deck, meta)
        B.update(n_planned=300, expected_counts={'1': 30, '2': 60, '3': 210})
        B['frame_pm'] = dict(B['frame_pm'], n_planned=300)
        return B
    obs.validate_case = bind
    return obs


def main(argv=None):
'''


def patched_read_tool(files, small=True, e0_pins=True):
    """판독 도구 사본 — 합성 E0 의 sha256 두 개 (로그 · t0) 와 (small) 알갱이 수만 바꾼다."""
    text = READ_TOOL.read_text(encoding='utf-8')
    if e0_pins:
        for rel in ('log.liggghts', E0_FRAME):
            old = read_tool().E0_REFERENCE['files'][rel]
            assert text.count(old) == 1
            text = text.replace(old, sha(files[rel]))
    if small:
        assert text.count('\ndef main(argv=None):\n') == 1 and text.count('obs = load_observer(a.observer)') == 1
        text = text.replace('\ndef main(argv=None):\n', SMALL_PATCH)
        text = text.replace('obs = load_observer(a.observer)', 'obs = _synthetic_counts(load_observer(a.observer))')
    return text.encode('utf-8')


# ───────────────────────── 가짜 Slurm ─────────────────────────
FAKES = {
    'sbatch': r'''#!@PY@
import json, os, subprocess, sys
from pathlib import Path
S = Path(os.environ["FAKE_STATE"])
args = sys.argv[1:]
with open(S / "sbatch_calls.jsonl", "a") as f:
    f.write(json.dumps({"argv": args, "sbatch_env": sorted(k for k in os.environ if k.startswith("SBATCH_"))}) + "\n")
if os.environ.get("FAKE_SBATCH_FAIL") == "1":
    sys.stderr.write("sbatch: error: fake refusal\n"); sys.exit(1)
if os.environ.get("FAKE_SBATCH_REPLY"):
    print(os.environ["FAKE_SBATCH_REPLY"]); sys.exit(0)
opts, script = {}, None
for x in args:
    if x.startswith("--"):
        k, eq, v = x[2:].partition("=")
        opts[k] = v if eq else True
    else:
        script = x
nid = S / "next_id"
jid = int(nid.read_text()) if nid.exists() else 700001
nid.write_text(str(jid + 1))
(S / "jobs").mkdir(exist_ok=True)
rec = {"id": str(jid), "name": opts.get("job-name"), "state": "RUNNING", "exit": "0:0"}
(S / "jobs" / ("%d.json" % jid)).write_text(json.dumps(rec))
if os.environ.get("FAKE_SBATCH_DEFER") == "1":
    print(jid); sys.exit(0)
if os.environ.get("FAKE_SBATCH_HOOK"):
    subprocess.run(["bash", "-c", os.environ["FAKE_SBATCH_HOOK"]], check=True)
env = dict(os.environ, SLURM_JOB_ID=str(jid), SLURM_CPUS_PER_TASK=str(opts.get("cpus-per-task", "1")), SLURM_NTASKS="1")
with open(opts["output"], "w") as o, open(opts["error"], "w") as e:
    rc = subprocess.run(["bash", script], cwd=opts["chdir"], stdout=o, stderr=e, env=env).returncode
rec.update(state="COMPLETED" if rc == 0 else "FAILED", exit="%d:0" % rc)
(S / "jobs" / ("%d.json" % jid)).write_text(json.dumps(rec))
print(jid)
''',
    'squeue': r'''#!@PY@
import os, sys
if os.environ.get("FAKE_SQUEUE_FAIL") == "1":
    sys.stderr.write("slurm_load_jobs error: Socket timed out\n"); sys.exit(1)
a = sys.argv[1:]
rows = [r for r in (os.environ.get("FAKE_SQUEUE_ROWS") or "").split(";") if r.strip()]
if "-j" in a:
    hit = [r for r in rows if r.split("|")[0] == a[a.index("-j") + 1]]
    if hit:
        print(hit[0].split("|")[2]); sys.exit(0)
    sys.stderr.write("slurm_load_jobs error: Invalid job id specified\n"); sys.exit(1)
for r in rows:
    print(r)
''',
    'sacct': r'''#!@PY@
import json, os, sys
from pathlib import Path
a = sys.argv[1:]
p = Path(os.environ["FAKE_STATE"]) / "jobs" / (a[a.index("-j") + 1] + ".json")
if p.exists():
    j = json.loads(p.read_text())
    print("%s|%s|%s|00:00:05|2026-12-23T00:00:00|2026-12-23T00:00:05" % (j["id"], j["state"], j["exit"]))
''',
    'scancel': r'''#!@PY@
import os, sys
open(os.path.join(os.environ["FAKE_STATE"], "scancel_calls"), "a").write(" ".join(sys.argv[1:]) + "\n")
''',
}


# ───────────────────────── 틀 (한 번 만들어 장면마다 베낀다) ─────────────────────────
@functools.lru_cache(maxsize=None)
def small_arm(arm):
    """한 팔의 case 폴더 바이트 — {상대 경로: 바이트}."""
    case, short = CASES[arm], arm
    files = {f: (CAND / case / f).read_bytes() for f in ('in.mixer', 'deck_meta.json', 'Drum.stl', 'Front.stl', 'Back.stl')}
    for f in ('log.liggghts', 'job_start.json', 'job_end.json', 'submission.claim.json', 'submission.receipt.json'):
        files[f] = (RET / short / f).read_bytes()
    files.update({'run.sbatch': b'# SYNTHETIC runner\n', 'simulator.stdout': b'SYNTHETIC\n', 'simulator.stderr': b'',
                  'restart/a.bin': b'SYNTHETIC a', 'restart/b.bin': b'SYNTHETIC b', 'restart/settled.bin': b'SYNTHETIC s',
                  'logs/%s_%s.out' % (case, JOBS[arm]): b''})
    used = set(USED)
    for s in ALL_STEPS:
        files['post/mix_%d.liggghts' % s] = frame_bytes(arm, s) if s in used else b'SYNTHETIC frame outside the window %d\n' % s
    return files


def manifest_bytes(files):
    rows = ['name\tbytes\tsha256']
    for rel in sorted(files):
        if rel.startswith('post/'):
            rows.append('%s\t%d\t%s' % (rel[5:], len(files[rel]), sha(files[rel])))
    return ('\n'.join(rows) + '\n').encode('ascii')


def tgz_bytes(members):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode='w') as t:
            for name, data in members:
                ti = tarfile.TarInfo(name)
                ti.size = len(data)
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def put(base, files):
    for rel, data in files.items():
        p = Path(base) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


STUB_HEAD = b'''import json, sys, time
print("DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT", flush=True)
if "check-observer" in sys.argv:
    print(json.dumps(dict(status="OK", modules={})))
    sys.exit(0)
'''
CRASH_TOOL = STUB_HEAD + b'''
raise RuntimeError("SYNTHETIC crash under " + sys.argv[sys.argv.index("--u") + 1] + " value 0.123456")
'''
HANG_TOOL = STUB_HEAD + b'''
time.sleep(60)
'''
OTHER_TOOL = STUB_HEAD + b'''
arm = dict(status="OK", codes=[], reasons=[], provenance=dict(inputs={"run/in.mixer": "0" * 64}, frames=dict(
    count=101, first_step=1, last_step=2, step_sha256_list_digest="0" * 64)))
out = dict(header=["DEVELOPMENT_DATA_ONLY", "PRECAL_MAP", "NOT_A_VERDICT"], status="OK", codes=[], reasons=[], arms=dict(U=arm, C=arm))
open(sys.argv[sys.argv.index("--out") + 1], "w").write(json.dumps(out) + "\\n")
'''
LEAK_TOOL = STUB_HEAD + b'''
a = sys.argv
out = dict(header=["DEVELOPMENT_DATA_ONLY", "PRECAL_MAP", "NOT_A_VERDICT"], status="INCOMPLETE", codes=["leak_test"], reasons=[],
           arms={x: dict(status="TECH", codes=["leak_test"], reasons=[a[a.index("--" + x.lower()) + 1], "%s"], provenance=None)
                 for x in ("U", "C")})
open(a[a.index("--out") + 1], "w").write(json.dumps(out, indent=1) + "\\n")
sys.exit(2)
''' % USER.encode()


class Template:
    """가짜 홈 한 벌 + 시험용 블록 (같은 생성기 · 같은 도구 바이트 · 핀만 합성 자료 것)."""

    def __init__(self, variant):
        self.dir = Path(tempfile.mkdtemp(prefix='d3read_tpl_%s_' % variant, dir=str(tmp_root())))
        self.home = self.dir / 'home'
        self.arms = {a: dict(small_arm(a)) for a in 'UC'}
        e0 = dict(e0_files())
        if variant == 'tech':                    # 바이트는 목록과 같지만 기술적으로 못 쓰는 프레임 (알갱이 번호 하나가 겹침)
            rel = 'post/mix_%d.liggghts' % BIN[7]
            lines = self.arms['C'][rel].decode('ascii').split('\n')
            a, b = lines[9].split(' ', 1), lines[10].split(' ', 1)
            lines[10] = a[0] + ' ' + b[1]
            self.arms['C'][rel] = '\n'.join(lines).encode('ascii')
        for a in 'UC':
            put(self.home / 'mixer_d3_r1b3/cases' / CASES[a], self.arms[a])
        (self.home / 'mixer_d3_r1b3/receipts').mkdir()
        self.e0 = self.home / 'SYNTHETIC_e0root/B/cases/PRECAL_E0'
        extra = {'post/mix_1000.liggghts': b'SYNTHETIC early E0 frame\n', 'restart/a.bin': b'SYNTHETIC'}
        self.members = [('run/' + k, v) for k, v in sorted(dict(e0, **extra).items())]
        arc = tgz_bytes(self.members + [('source/x.bin', hashlib.sha256(b'SYNTHETIC').digest())])
        if variant != 'archive':
            put(self.e0, dict(e0, **extra))
        else:
            put(self.home / 'SYNTHETIC_e0root/returns', {'e0_full_result.tar.gz': arc})
        self.e0_bytes, self.archive = e0, arc
        tool = {'crash': CRASH_TOOL, 'hang': HANG_TOOL, 'leak': LEAK_TOOL, 'other': OTHER_TOOL}.get(variant) \
            or patched_read_tool(e0, e0_pins=variant != 'refuse')
        src = self.dir / 'spec'
        put(src, {'tool.py': tool, 'U.tsv': manifest_bytes(self.arms['U']), 'C.tsv': manifest_bytes(self.arms['C'])})
        pins = dict(arms={a: dict(files={f: sha(self.arms[a][f]) for f in CHECKED_FILES}) for a in 'UC'},
                    e0=dict(files={k: sha(v) for k, v in e0.items()}, sizes={k: len(v) for k, v in e0.items()},
                            archive_bytes=len(arc), archive_sha256=sha(arc)))
        if variant == 'hang':
            pins['limits'] = dict(read_timeout_s=3)
        spec = dict(label='TEST BUNDLE (SYNTHETIC frames)', pins=pins,
                    files={'scripts/mixer_precal_map_readout.py': str(src / 'tool.py'),
                           'receipts/U/post_manifest.tsv': str(src / 'U.tsv'), 'receipts/C/post_manifest.tsv': str(src / 'C.tsv')})
        (src / 'spec.json').write_bytes(jbytes(spec))
        self.block = self.dir / 'block_test.txt'
        r = subprocess.run([PY, '-B', str(MAKE), '--test-bundle', str(src / 'spec.json'), '--out', str(self.block)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        if r.returncode:
            raise AssertionError('generator failed: ' + r.stdout[-2000:])
        self.bin = self.dir / 'bin'
        self.bin.mkdir()
        for name, text in FAKES.items():
            (self.bin / name).write_text(text.replace('@PY@', PY), encoding='utf-8')
            (self.bin / name).chmod(0o755)
        s = Scene(self, how='in_place')
        self.before = s.tree()
        self.install = s.bash_block(self.block)
        self.after = s.tree()


@functools.lru_cache(maxsize=None)
def tmp_root():
    base = os.environ.get('D3READ_TEST_TMP')
    d = tempfile.mkdtemp(prefix='d3read_test_', dir=base)
    import atexit
    atexit.register(shutil.rmtree, d, True)
    return Path(d)


@functools.lru_cache(maxsize=None)
def template(variant='good'):
    return Template(variant)


class Scene:
    """틀의 사본 하나 — 여기서 망가뜨리고 돌린다.  HOME 은 링크다 (서버의 집 폴더도 공유 저장소로 가는 링크)."""

    def __init__(self, tpl, how='copy', root=None):
        self.tpl = tpl
        self.root = root or (tpl.dir if how == 'in_place' else Path(tempfile.mkdtemp(prefix='scene_', dir=str(tmp_root()))))
        self.home, self.link, self.state = self.root / 'home', self.root / 'homelink', self.root / 'state'
        if how == 'copy':
            shutil.copytree(str(tpl.home), str(self.home), symlinks=True)
        self.home.mkdir(exist_ok=True)
        os.symlink(str(self.home), str(self.link))
        self.state.mkdir()
        self.dest = self.home / DEST

    def env(self, **extra):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('D3READ_', 'FAKE_', 'SBATCH_', 'SLURM_'))}
        e.update(HOME=str(self.link), USER=USER, LOGNAME=USER, PATH=str(self.tpl.bin) + os.pathsep + os.environ.get('PATH', ''),
                 FAKE_STATE=str(self.state), D3READ_PY=TOOL_PY, OMP_NUM_THREADS='1')
        e.update({k: str(v) for k, v in extra.items() if v is not None})
        for k, v in extra.items():
            if v is None:
                e.pop(k, None)
        return e

    def _run(self, argv, timeout=1800, **extra):
        r = subprocess.run(argv, cwd=str(self.home), env=self.env(**extra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout)
        r.text = r.stdout.decode('utf-8', 'replace')
        return r

    def bash_block(self, block, **extra):
        return self._run(['bash', str(block)], **extra)

    def cmd(self, *args, **extra):
        return self._run(['bash', str(self.dest / 'd3read.sh')] + list(args), **extra)

    def case(self, arm):
        return self.home / 'mixer_d3_r1b3/cases' / CASES[arm]

    def dump(self, arm, step=BIN[3]):
        return self.case(arm) / ('post/mix_%d.liggghts' % step)

    def run_dir(self, n=1):
        return self.dest / 'runs' / ('read_%d' % n)

    def calls(self):
        p = self.state / 'sbatch_calls.jsonl'
        return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    def receipt(self, n=1):
        return json.loads((self.run_dir(n) / 'out/receipt.json').read_bytes().decode('utf-8'))

    def readout(self, n=1):
        p = self.run_dir(n) / 'out/readout.json'
        return json.loads(p.read_bytes().decode('utf-8')) if p.is_file() else None

    def tree(self, skip=()):
        out = {}
        for p in sorted(self.home.rglob('*')):
            rel = p.relative_to(self.home).as_posix()
            if any(rel == s or rel.startswith(s + '/') for s in skip):
                continue
            st = os.lstat(str(p))
            out[rel] = ('d',) if p.is_dir() and not p.is_symlink() else (st.st_size, st.st_mtime_ns, st.st_ino)
        return out


def codes_of(text):
    m = re.search(r'(?m)^STOP codes=(\S+)$', text)
    return m.group(1).split(',') if m else None


def decimals(text):
    """화면에는 정수 (잡 번호 · 장 수) 와 sha256 만 나온다 — 소수점 숫자가 있으면 값이 샌 것이다."""
    return re.findall(r'(?<![0-9A-Za-z_])[-+]?[0-9]+\.[0-9]+', text)


def flip(path):
    """같은 크기 · 다른 바이트 (좌표 한 자리)."""
    raw = bytearray(Path(path).read_bytes())
    i = len(raw) - 40
    while not 48 <= raw[i] <= 57:
        i -= 1
    raw[i] = 48 + (raw[i] - 48 + 1) % 10
    Path(path).write_bytes(bytes(raw))


class Base(unittest.TestCase):
    maxDiff = None

    def scene(self, variant='good'):
        s = Scene(template(variant))
        self.addCleanup(shutil.rmtree, str(s.root), True)
        return s

    def assertStops(self, s, code, only=True, **env):
        """check 와 start 가 같은 코드로 멈추고 아무것도 내지 않는다."""
        before = s.tree()
        for cmd in ('check', 'start'):
            r = s.cmd(cmd, **env)
            got = codes_of(r.text)
            self.assertEqual(r.returncode, 2, r.text)
            self.assertIsNotNone(got, r.text)
            self.assertTrue(r.text.rstrip('\n').split('\n')[-1].startswith('STOP codes='), r.text)
            self.assertIn(code, got, r.text)
            if only:
                self.assertEqual(got, [code], r.text)
            self.assertNotIn('CHECK_OK', r.text)
            self.assertNotIn('START_OK', r.text)
            self.assertEqual(decimals(r.text), [], r.text)
        self.assertEqual(s.calls(), [])
        self.assertEqual(s.tree(), before, 'check · start wrote or changed something')


# ═════════════════════════════════ 블록 글 ═════════════════════════════════
def outside_heredocs(text):
    out, end = [], None
    for line in text.split('\n'):
        if end is not None:
            if line == end:
                end = None
            continue
        out.append(line)
        m = re.search(r"<<(\S+)$", line)
        if m:
            end = m.group(1).strip("'")
    return out


class BlockText(Base):
    def text(self):
        self.assertTrue(BLOCK.is_file(), 'block.txt missing')
        return BLOCK.read_text(encoding='utf-8')

    def test_01_first_line_and_forbidden_bytes(self):
        t = self.text()
        self.assertEqual(t.split('\n', 1)[0], 'set +H')
        for bad in (chr(33), '\t', '\r'):
            self.assertNotIn(bad, t)
        heads = re.findall(r"(?m)<<(\S+)$", t)
        self.assertGreaterEqual(len(heads), 3)
        for h in heads:
            self.assertRegex(h, r"^'[A-Z0-9_]+'$")
            self.assertEqual(t.split('\n').count(h.strip("'")), 1)

    def test_02_only_check_runs_and_only_behind_the_gate(self):
        lines = [x for x in outside_heredocs(self.text()) if x.strip()]
        for x in lines[1:-1]:
            self.assertRegex(x, r"^(mkdir -p|cat > |base64 -d > )~?/?")
        last = lines[-1]
        self.assertTrue(last.startswith('if '), last[:80])
        self.assertGreaterEqual(last.count('md5sum'), 5)
        self.assertIn('d3read.sh check; else', last)
        self.assertNotIn('start', last)

    def test_03_committed_block_is_fresh(self):
        r = subprocess.run([PY, '-B', str(MAKE), '--check'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def payload(self):
        m = re.search(r"base64 -d > \S+payload\.tgz <<'(\w+)'\n(.*?)\n\1\n", self.text(), re.S)
        self.assertIsNotNone(m)
        with tarfile.open(fileobj=io.BytesIO(base64.b64decode(m.group(2))), mode='r:gz') as t:
            return {x.name: t.extractfile(x).read() for x in t.getmembers()}

    def test_04_committed_payload_is_the_repository_bytes(self):
        p = self.payload()
        want = {'scripts/%s.py' % n: approved_bytes(n) for n in MODULES}
        want['scripts/mixer_precal_map_readout.py'] = READ_TOOL.read_bytes()
        for rel in (N0_REL, CELLS_REL):
            want[rel] = (REPO / rel).read_bytes()
        for a in 'UC':
            want['receipts/%s/post_manifest.tsv' % a] = (RET / a / 'post_manifest.tsv').read_bytes()
        self.assertEqual(sorted(p), sorted(list(want) + ['pins.json']))
        for k, v in want.items():
            self.assertEqual(sha(p[k]), sha(v), k)
        for n, h in read_tool().APPROVED_OBSERVER_SHA256.items():
            self.assertEqual(sha(p['scripts/%s.py' % n]), h)
        pins = json.loads(p['pins.json'].decode('utf-8'))
        self.assertEqual(pins['bundle'], 'production')
        self.assertEqual(pins['payload'], {k: sha(v) for k, v in want.items()})

    def test_05_install_then_check_ok_and_nothing_else_touched(self):
        tpl = template()
        r = tpl.install
        self.assertEqual(r.returncode, 0, r.text)
        self.assertEqual(r.text.rstrip('\n').split('\n')[-1], 'CHECK_OK arms=2 dumps=468 e0=folder')
        self.assertTrue(r.text.startswith(LABELS), r.text[:200])
        self.assertIn(NAME, r.text.split('\n')[0])
        for a in 'UC':
            self.assertRegex(r.text, r'(?m)^CHECK_ARM %s job=%s dumps=234/234 ' % (CASES[a], JOBS[a]))
        self.assertEqual(decimals(r.text), [], r.text)
        same = {k: v for k, v in tpl.after.items() if not (k == DEST or k.startswith(DEST + '/'))}
        self.assertEqual(same, tpl.before)
        self.assertFalse((tpl.dir / 'state/sbatch_calls.jsonl').exists())
        self.assertFalse((tpl.home / DEST / 'runs').exists())
        self.assertEqual((tpl.home / DEST / 'd3read.py').read_bytes(), TOOL.read_bytes())
        self.assertEqual((tpl.home / DEST / 'd3read.sh').read_bytes(), WRAP.read_bytes())

    def damaged(self, make):
        s = Scene(template(), how='empty')
        self.addCleanup(shutil.rmtree, str(s.root), True)
        bad = s.root / 'bad.txt'
        bad.write_text(make(s.tpl.block.read_text(encoding='utf-8')), encoding='utf-8')
        return s.bash_block(bad)

    def test_06_broken_paste_runs_nothing(self):
        def one_char(marker):
            def make(t):
                lines = t.split('\n')
                i = next(k for k, x in enumerate(lines) if marker in x and '<<' in x) + 6
                lines[i] = lines[i][:-1] + ('A' if not lines[i].endswith('A') else 'B')
                return '\n'.join(lines)
            return make
        for name, make in (('tool text', one_char('/d3read.py')), ('wrapper text', one_char('/d3read.sh')),
                           ('payload text', one_char('/payload.tgz')), ('module list', one_char('/bundle.md5'))):
            with self.subTest(name):
                r = self.damaged(make)
                self.assertIn('md5', r.text)
                self.assertNotIn('CHECK_', r.text)
                self.assertNotIn('STOP codes', r.text)
        for name, cut in (('cut in the payload', 0.7), ('last line lost', None)):
            with self.subTest(name):
                r = self.damaged(lambda t: t[:int(len(t) * cut)] if cut else t.rstrip('\n').rsplit('\n', 1)[0] + '\n')
                self.assertNotIn('CHECK_', r.text)
                self.assertNotIn('STOP codes', r.text)

    def test_07_paste_again_leaves_a_good_bundle_alone(self):
        s = self.scene()
        before = {k: v for k, v in s.tree().items() if k.startswith(DEST + '/bundle/')}
        r = s.bash_block(s.tpl.block)
        self.assertIn('CHECK_OK', r.text)
        self.assertEqual({k: v for k, v in s.tree().items() if k.startswith(DEST + '/bundle/')}, before)
        p = s.dest / 'bundle/scripts/measure_bed_aspect.py'
        p.write_bytes(p.read_bytes() + b'\n')
        r = s.bash_block(s.tpl.block)                               # 망가진 꾸러미는 다시 풀린다
        self.assertIn('CHECK_OK', r.text)
        self.assertEqual(sha_file(p), read_tool().APPROVED_OBSERVER_SHA256['measure_bed_aspect'])

    def test_10_the_committed_block_itself_in_an_empty_home(self):
        s = Scene(template(), how='empty')
        self.addCleanup(shutil.rmtree, str(s.root), True)
        r = s.bash_block(BLOCK)
        self.assertIn('bundle=production', r.text)
        self.assertIn('CHECK_TOOLS bundle=ok files=15 observer=ok', r.text)
        self.assertEqual(codes_of(r.text), ['case_missing', 'e0_missing'], r.text)
        self.assertEqual(s.calls(), [])
        self.assertEqual(codes_of(s.cmd('start').text), ['case_missing', 'e0_missing'])
        self.assertFalse((s.dest / 'runs').exists())

    def test_09_readme_names_this_block(self):
        t = (BLOCK_DIR / 'README.md').read_text(encoding='utf-8')
        self.assertTrue(hashlib.md5(BLOCK.read_bytes()).hexdigest() in t, 'README names another block')
        self.assertIn(LABELS, t)
        self.assertIn(NAME, t)
        at = [t.index('d3read.sh ' + c) for c in ('start', 'status', 'show')]
        self.assertEqual(at, sorted(at))
        self.assertLess(t.index('bash ~/block_d3read.txt'), at[0])

    def test_08_public_text(self):
        files = sorted(p for p in BLOCK_DIR.iterdir() if p.is_file()) + [Path(__file__)]
        self.assertGreaterEqual(len(files), 6)
        model = '|'.join(('cla' + 'ude-', 'op' + 'us', 'son' + 'net', 'hai' + 'ku', 'fa' + 'ble', 'gp' + 't-', 'gem' + 'ini'))
        for p in files:
            t = p.read_text(encoding='utf-8')
            for what, pat in (('home path', r'/(?:lustre/)?home/(?![<{%])[A-Za-z0-9_]'), ('e-mail', r'[\w.+-]+@[\w-]+\.[a-z]{2,}'),
                              ('address', r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])'), ('model name', r'(?i)\b(?:%s)' % model)):
                self.assertEqual(re.findall(pat, t), [], '%s: %s' % (p.name, what))


# ═════════════════════════════════ 핀 = 커밋된 기록 ═════════════════════════════════
class Pins(Base):
    def pins(self):
        return json.loads(BlockText('payload').payload()['pins.json'].decode('utf-8'))

    def test_01_arms_are_the_returned_receipts(self):
        p = self.pins()
        self.assertEqual(p['header'], HEADER)
        self.assertEqual((p['name'], p['map_id'], p['pair']), (NAME, MAP_ID, 'R1_B3'))
        sums = {}
        for line in (RET / 'SHA256SUMS').read_text().splitlines():
            h, n = line.split('  ', 1)
            sums[n] = h
        launch = json.loads((LAUNCH / 'launch_manifest.json').read_bytes().decode('utf-8'))['pack']['files']
        self.assertEqual(sorted(p['arms']), ['C', 'U'])
        for a, e in p['arms'].items():
            self.assertEqual((e['case'], e['job']), (CASES[a], JOBS[a]))
            want = {f: launch['cases/%s/%s' % (CASES[a], f)] for f in ('in.mixer', 'deck_meta.json')}
            want.update({f: sums['%s/%s' % (CASES[a], f)] for f in ('log.liggghts', 'job_start.json', 'job_end.json', 'submission.receipt.json')})
            self.assertEqual(e['files'], want)
            self.assertEqual(p['payload']['receipts/%s/post_manifest.tsv' % a], sums['%s/post_manifest.tsv' % CASES[a]])
            self.assertEqual(want['in.mixer'], read_tool().RUN_ASSETS[CASES[a]]['in.mixer'])
            self.assertEqual(want['deck_meta.json'], read_tool().RUN_ASSETS[CASES[a]]['deck_meta.json'])

    def test_02_manifests_hold_the_planned_dumps(self):
        for a in 'UC':
            rows = (RET / a / 'post_manifest.tsv').read_text().splitlines()
            names = {r.split('\t')[0] for r in rows[1:]}
            self.assertEqual(names, {'mix_%d.liggghts' % s for s in ALL_STEPS})
            self.assertEqual(len(rows), 235)

    def test_03_e0_is_the_reading_tools_e0_and_the_mixing_blocks_e0(self):
        e = self.pins()['e0']
        self.assertEqual(e['files'], read_tool().E0_REFERENCE['files'])
        inv = {f['path']: f['bytes'] for f in json.loads((REPO / 'docs/data/mixer_e0_pilot_20261116_return/case_inventory.json').read_bytes())['files']}
        self.assertEqual(e['sizes'], {k: inv[k] for k in e['files']})
        mix = load(MIXING_TOOL, 'mixer_b2_mixing_for_block_test').M_EMBEDDED['e0']
        for k in ('files', 'sizes', 'archive_name', 'archive_bytes', 'archive_sha256', 'archive_prefix', 't0_step', 'case', 'job'):
            self.assertEqual(e[k], mix[k], k)

    def test_04_generator_refuses_records_that_disagree(self):
        mb = load(MAKE, 'd3read_make_block_for_test')
        tmp = Path(tempfile.mkdtemp(prefix='ret_', dir=str(tmp_root())))
        for what, change in (('manifest', lambda d: flip_text(d / 'U/post_manifest.tsv')),
                             ('pair not complete', lambda d: sub_text(d / 'return.json', '"pair": "TECH_COMPLETE"', '"pair": "TECH_MISSING"')),
                             ('job number', lambda d: sub_text(d / 'return.json', '"435178"', '"435179"'))):
            with self.subTest(what):
                d = tmp / what.replace(' ', '_')
                shutil.copytree(str(RET), str(d))
                change(d)
                with self.assertRaises(SystemExit):
                    mb.build(ret=d)
        self.assertEqual(mb.build(like=BLOCK.read_text(encoding='utf-8')), BLOCK.read_text(encoding='utf-8'))


def flip_text(p):
    t = p.read_text()
    p.write_text(t.replace('a', 'b', 1) if t.count('a') else t + 'x')


def sub_text(p, a, b):
    t = p.read_text(encoding='utf-8')
    assert a in t
    p.write_text(t.replace(a, b), encoding='utf-8')


# ═════════════════════════════════ check · start 가 멈추는 자리 ═════════════════════════════════
class Stops(Base):
    def test_01_dump_missing(self):
        s = self.scene()
        s.dump('C').unlink()
        self.assertStops(s, 'frame_missing')

    def test_02_dump_of_another_size(self):
        s = self.scene()
        p = s.dump('U')
        p.write_bytes(p.read_bytes() + b'\n')
        self.assertStops(s, 'frame_size')

    def test_03_extra_dump(self):
        s = self.scene()
        shutil.copy(str(s.dump('U')), str(s.case('U') / 'post/mix_04517712.liggghts'))
        self.assertStops(s, 'frame_extra')

    def test_04_dump_or_folder_is_a_link(self):
        s = self.scene()
        p = s.dump('U')
        real = s.home / 'elsewhere.liggghts'
        shutil.move(str(p), str(real))
        os.symlink(str(real), str(p))
        self.assertStops(s, 'frame_kind')
        s = self.scene()
        shutil.move(str(s.case('C') / 'post'), str(s.home / 'post_c'))
        os.symlink(str(s.home / 'post_c'), str(s.case('C') / 'post'))
        self.assertStops(s, 'case_missing')

    def test_05_u_and_c_swapped(self):
        s = self.scene()
        u, c, t = s.case('U'), s.case('C'), s.home / 'tmp_swap'
        shutil.move(str(u), str(t))
        shutil.move(str(c), str(u))
        shutil.move(str(t), str(c))
        self.assertStops(s, 'arm_swapped', only=False)
        self.assertIn('arm_swapped', codes_of(s.cmd('check').text))

    def test_06_deck_meta_log_job_end(self):
        for f in ('in.mixer', 'deck_meta.json', 'log.liggghts', 'job_end.json'):
            with self.subTest(f):
                s = self.scene()
                flip(s.case('U') / f) if f != 'job_end.json' else sub_text(s.case('U') / f, JOBS['U'], '435179')
                self.assertStops(s, 'case_files')
        s = self.scene()
        (s.case('C') / 'job_end.json').unlink()
        self.assertStops(s, 'case_files')

    def test_07_case_folder_missing(self):
        s = self.scene()
        shutil.rmtree(str(s.case('C')))
        self.assertStops(s, 'case_missing')

    def test_08_e0_missing_or_changed(self):
        s = self.scene()
        shutil.rmtree(str(s.home / 'SYNTHETIC_e0root'))
        self.assertStops(s, 'e0_missing')
        s = self.scene()
        flip(s.home / 'SYNTHETIC_e0root/B/cases/PRECAL_E0' / E0_FRAME)
        self.assertStops(s, 'e0_missing')

    def test_09_bundle_changed(self):
        def add(p):
            p.write_bytes(p.read_bytes() + b'\n')
        for rel in ('scripts/mixer_precal_map_readout.py', 'scripts/mixer_contact_reader.py', N0_REL, CELLS_REL,
                    'receipts/U/post_manifest.tsv', 'pins.json'):
            with self.subTest(rel):
                s = self.scene()
                add(s.dest / 'bundle' / rel)
                self.assertStops(s, 'bundle')
        s = self.scene()
        (s.dest / 'bundle/scripts/numpy.py').write_text('raise SystemExit("shadow")\n')
        self.assertStops(s, 'bundle')
        s = self.scene()
        (s.dest / 'bundle/scripts/make_mixer_deck.py').unlink()
        self.assertStops(s, 'bundle')

    def test_10_queue(self):
        s = self.scene()
        self.assertStops(s, 'same_name', FAKE_SQUEUE_ROWS='99|mxd3read|PENDING|2|cpu-60|cpu|0:00|3:00:00')
        self.assertStops(s, 'capacity', FAKE_SQUEUE_ROWS='98|a|RUNNING|40|cpu-60|cpu|1:00|1:00;97|b|PENDING|19|cpu-60|cpu|0:00|1:00')
        self.assertStops(s, 'squeue', FAKE_SQUEUE_FAIL='1')
        self.assertStops(s, 'squeue', FAKE_SQUEUE_ROWS='not a row')
        ok = '98|a|RUNNING|58|cpu-60|cpu|1:00|1:00;97|gpu|RUNNING|16|rtx3090-5|gpu|1:00|1:00'
        self.assertIn('CHECK_OK', s.cmd('check', FAKE_SQUEUE_ROWS=ok).text)

    def test_11_python_without_numpy(self):
        bare = next((p for p in ('/usr/bin/python3.12', '/usr/bin/python3.13', '/usr/bin/python3') if os.path.exists(p) and subprocess.run(
            [p, '-I', '-c', 'import numpy, scipy'], stderr=subprocess.DEVNULL).returncode), None)
        if bare is None:
            self.skipTest('every python here has numpy and scipy')
        self.assertStops(self.scene(), 'env', D3READ_PY=bare)

    def test_12_scheduler_variables_that_change_the_request(self):
        self.assertStops(self.scene(), 'scheduler_env', SBATCH_ARRAY_INX='1-4')

    def test_13_no_space(self):
        m = load(TOOL, 'd3read_for_unit_test')
        self.assertEqual(m.disk_problem(m.NEED_BYTES), [])
        self.assertEqual([c for c, _ in m.disk_problem(m.NEED_BYTES - 1)], ['disk'])

    def test_14_unknown_command(self):
        s = self.scene()
        for args in ((), ('cancel',), ('start', '--force')):
            self.assertEqual(s.cmd(*args).returncode, 2)
        self.assertEqual(s.calls(), [])


# ═════════════════════════════════ start ═════════════════════════════════
class Start(Base):
    def test_01_exact_request(self):
        s = self.scene()
        r = s.cmd('start', FAKE_SBATCH_DEFER='1')
        self.assertEqual(r.returncode, 0, r.text)
        self.assertRegex(r.text, r'(?m)^START_OK job=700001 run=~/%s/runs/read_1$' % DEST)
        run = str(s.run_dir())
        self.assertEqual(len(s.calls()), 1)
        self.assertEqual(s.calls()[0]['argv'], [
            '--parsable', '--no-requeue', '--partition=cpu', '--qos=cpu-60', '--nodes=1', '--ntasks=1', '--cpus-per-task=2',
            '--time=0-03:00:00', '--job-name=mxd3read', '--chdir=' + run, '--output=' + run + '/slurm.out',
            '--error=' + run + '/slurm.err', run + '/job.sh'])
        st = s.cmd('status', FAKE_SQUEUE_ROWS='700001|mxd3read|RUNNING|2|cpu-60|cpu|0:10|2:50')
        self.assertRegex(st.text, r'(?m)^STATUS job=700001 state=RUNNING .*outputs=no run=~/%s/runs/read_1$' % DEST)
        sh = s.cmd('show')
        self.assertEqual(sh.returncode, 2)
        self.assertIn('SHOW nothing finished', sh.text)
        for t in (r.text, st.text, sh.text):
            self.assertTrue(t.startswith(LABELS), t[:120])
            self.assertEqual(decimals(t), [])

    def test_02_used_run_name_and_second_start(self):
        s = self.scene()
        s.cmd('start', FAKE_SBATCH_DEFER='1')
        r = s.cmd('start')
        self.assertEqual((r.returncode, codes_of(r.text)), (2, ['previous_run']), r.text)
        self.assertEqual(codes_of(s.cmd('check').text), ['previous_run'])
        r = s.cmd('start', '--again', FAKE_SBATCH_DEFER='1')
        self.assertRegex(r.text, r'(?m)^START_OK job=700002 run=~/%s/runs/read_2$' % DEST)
        self.assertEqual(len(s.calls()), 2)
        s = self.scene()                                             # 이름만 쓰인 빈 폴더도 덮지 않는다
        s.run_dir().mkdir(parents=True)
        (s.run_dir() / 'keep.txt').write_text('mine\n')
        r = s.cmd('start')
        self.assertEqual((r.returncode, codes_of(r.text)), (2, ['previous_run']), r.text)
        self.assertEqual([p.name for p in s.run_dir().iterdir()], ['keep.txt'])
        self.assertEqual(s.calls(), [])

    def test_03_again_without_a_first_run(self):
        s = self.scene()
        r = s.cmd('start', '--again', FAKE_SBATCH_DEFER='1')
        self.assertRegex(r.text, r'(?m)^START_OK job=700001 run=~/%s/runs/read_1$' % DEST)

    def test_04_sbatch_refusal_or_unclear_reply_is_never_retried(self):
        for env in (dict(FAKE_SBATCH_FAIL='1'), dict(FAKE_SBATCH_REPLY='Submitted something')):
            with self.subTest(**env):
                s = self.scene()
                r = s.cmd('start', **env)
                self.assertEqual((r.returncode, codes_of(r.text)), (2, ['sbatch']), r.text)
                self.assertEqual(len(s.calls()), 1)
                self.assertFalse((s.run_dir() / 'start.json').exists())
                self.assertIn('not submitted', s.cmd('status').text)
                self.assertEqual(codes_of(s.cmd('start').text), ['previous_run'])
                self.assertEqual(len(s.calls()), 1)

    def test_06_the_job_step_runs_once_and_only_inside_a_job(self):
        s = self.scene()
        s.cmd('start', FAKE_SBATCH_DEFER='1')
        before = s.tree()
        r = s.cmd('job', '--run-dir', str(s.run_dir()))
        self.assertEqual((r.returncode, codes_of(r.text)), (2, ['not_in_job']), r.text)
        self.assertEqual(s.tree(), before)
        (s.run_dir() / 'out').mkdir()                                # 이미 쓴 판 — 같은 잡이 다시 돌아도 덮지 않는다
        before = s.tree()
        r = s.cmd('job', '--run-dir', str(s.run_dir()), SLURM_JOB_ID='700001')
        self.assertEqual((r.returncode, codes_of(r.text)), (2, ['not_in_job']), r.text)
        self.assertEqual(s.tree(), before)

    def test_05_status_and_show_before_any_start(self):
        s = self.scene()
        self.assertIn('STATUS no read started', s.cmd('status').text)
        self.assertEqual(s.cmd('show').returncode, 2)


# ═════════════════════════════════ 끝까지 도는 판 ═════════════════════════════════
@functools.lru_cache(maxsize=None)
def good():
    s = Scene(template())
    s.inputs_before = s.tree(skip=(DEST,))
    s.started = s.cmd('start')
    s.status = s.cmd('status')
    s.shown = s.cmd('show')
    s.inputs_after = s.tree(skip=(DEST,))
    s.slurm_out = (s.run_dir() / 'slurm.out').read_text(encoding='utf-8') if (s.run_dir() / 'slurm.out').is_file() else ''
    return s


class GoodRun(Base):
    def test_01_one_job_and_an_ok_read(self):
        s = good()
        self.assertEqual(s.started.returncode, 0, s.started.text)
        self.assertEqual(len(s.calls()), 1)
        self.assertRegex(s.status.text, r'(?m)^STATUS job=700001 state=COMPLETED exit=0:0 stage=done dumps=468/468 outputs=yes ')
        self.assertRegex(s.shown.text, r'(?m)^READ status=OK codes=-$')
        for a in 'UC':
            self.assertRegex(s.shown.text, r'(?m)^READ_ARM %s job=%s dumps=234/234 receipts=same status=OK codes=- used=101 used_receipts=same$'
                             % (CASES[a], JOBS[a]))
        self.assertRegex(s.shown.text, r'(?m)^READ_E0 source=folder receipts=same$')
        self.assertEqual(s.shown.returncode, 0)

    def test_02_readout_is_the_reading_tools_own_bytes(self):
        s = good()
        out = s.root / 'direct.json'
        b = s.dest / 'bundle'
        r = subprocess.run([TOOL_PY, '-I', '-B', str(b / 'scripts/mixer_precal_map_readout.py'), 'read', '--pair', 'R1_B3', '--observer',
                            str(b / 'scripts'), '--u', str(s.case('U')), '--c', str(s.case('C')), '--reference', str(s.home / 'SYNTHETIC_e0root/B/cases/PRECAL_E0'),
                            '--n0', str(b / N0_REL), '--cells', str(b / CELLS_REL), '--out', str(out)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode('utf-8', 'replace'))
        self.assertEqual(out.read_bytes(), (s.run_dir() / 'out/readout.json').read_bytes())

    def test_03_values_are_the_hand_count(self):
        d = good().readout()
        for a in 'UC':
            cl, at = hand_fractions(a)
            self.assertAlmostEqual(d['indicators']['main']['se_frac_in_clusters'][a]['bin1_mean'], cl, places=12)
            self.assertAlmostEqual(d['indicators']['main']['se_attached_any_frac'][a]['bin1_mean'], at, places=12)
        self.assertNotEqual(hand_fractions('U'), hand_fractions('C'))

    def test_04_labels_on_top_of_every_output(self):
        s = good()
        out = s.run_dir() / 'out'
        names = sorted(p.name for p in out.iterdir())
        self.assertEqual(names, ['SHA256SUMS', 'frames_C.tsv', 'frames_U.tsv', 'readout.json', 'receipt.json'])
        for n in names:
            t = (out / n).read_text(encoding='utf-8')
            if n.endswith('.json'):
                d = json.loads(t)
                self.assertEqual((list(d)[0], d['header']), ('header', HEADER), n)
            else:
                self.assertTrue(t.startswith('# ' + LABELS), n)
        for t in (s.started.text, s.status.text, s.shown.text, s.slurm_out, s.tpl.install.text):
            self.assertTrue(t.startswith(LABELS), t[:120])
        rec = s.receipt()
        self.assertEqual((rec['name'], rec['map_id'], rec['registered'], rec['execution_authorized']), (NAME, MAP_ID, None, False))
        reg = json.loads((LAUNCH / 'launch_manifest.json').read_bytes().decode('utf-8'))['registration']
        self.assertEqual(rec['plan'], dict(path=reg['repo_path'], sha256=reg['sha256'], commit=reg['commit'], label=reg['label']))

    def test_05_no_value_on_any_screen(self):
        s = good()
        for t in (s.tpl.install.text, s.started.text, s.status.text, s.shown.text, s.slurm_out,
                  (s.run_dir() / 'slurm.err').read_text(encoding='utf-8')):
            self.assertEqual(decimals(t), [], t)
            self.assertEqual([w for w in VALUE_WORDS if w in t], [], t)

    def test_06_receipt_says_what_was_read(self):
        s = good()
        rec = s.receipt()
        self.assertEqual((rec['status'], rec['codes'], rec['pair'], rec['bundle']), ('OK', [], 'R1_B3', 'TEST BUNDLE (SYNTHETIC frames)'))
        for a in 'UC':
            e = rec['arms'][a]
            files = s.tpl.arms[a]
            self.assertEqual((e['case'], e['job']), (CASES[a], JOBS[a]))
            self.assertEqual(e['files'], {f: sha(files[f]) for f in CHECKED_FILES})
            self.assertEqual((e['frames']['count'], e['frames']['bytes']), (234, sum(len(v) for k, v in files.items() if k.startswith('post/'))))
            self.assertIs(e['frames']['same_as_receipt'], True)
            lines = ''.join('%d %s\n' % (st, sha(files['post/mix_%d.liggghts' % st])) for st in USED)
            self.assertEqual(e['used']['digest'], sha(lines.encode('ascii')))
            self.assertEqual(e['used']['digest'], s.readout()['arms'][a]['provenance']['frames']['step_sha256_list_digest'])
            self.assertEqual((e['used']['count'], e['used']['same_as_receipt'], e['read_status'], e['read_codes']), (101, True, 'OK', []))
            rows = (s.run_dir() / ('out/frames_%s.tsv' % a)).read_text().splitlines()
            self.assertEqual(rows[1], 'name\tbytes\tsha256\tsame_as_receipt\tread_by_tool')
            self.assertEqual(rows[2:], ['mix_%d.liggghts\t%d\t%s\tyes\t%s' % (
                st, len(files['post/mix_%d.liggghts' % st]), sha(files['post/mix_%d.liggghts' % st]), 'yes' if st in USED else 'no') for st in ALL_STEPS])
        self.assertEqual(rec['e0']['files'], {k: sha(v) for k, v in s.tpl.e0_bytes.items()})
        self.assertEqual((rec['e0']['source'], rec['e0']['job']), ('folder', '366423'))
        self.assertEqual(rec['n0']['sha256'], read_tool().N0_RECEIPT['sha256'])
        self.assertEqual(rec['cells']['sha256'], read_tool().CELLS_PIN['sha256'])
        t = rec['tools']
        self.assertEqual(t['d3read.py'], sha_file(TOOL))
        self.assertEqual(t['d3read.sh'], sha_file(WRAP))
        for n in MODULES:
            self.assertEqual(t['bundle/scripts/%s.py' % n], read_tool().APPROVED_OBSERVER_SHA256[n])
        self.assertEqual(t['bundle/scripts/mixer_precal_map_readout.py'], s.readout()['provenance']['tool_sha256'])
        self.assertEqual(rec['read_tool']['out_sha256'], sha_file(s.run_dir() / 'out/readout.json'))
        self.assertEqual((rec['job']['slurm_job_id'], rec['job']['cpus'], rec['job']['run']), ('700001', 2, 'read_1'))
        self.assertGreater(rec['job']['read_peak_rss_mb'], 10)
        self.assertGreater(rec['job']['read_s'], 0)
        for k in ('python', 'numpy', 'scipy'):
            self.assertTrue(rec['runtime'][k])

    def test_07_nothing_is_judged(self):
        rec = good().receipt()
        text = json.dumps({k: v for k, v in rec.items() if k != 'header'}, ensure_ascii=False)
        for w in ('threshold', 'practical', 'significan', 'verdict', 'category', 'direction', 'better', 'worse', 'interval', '문턱', '범주'):
            self.assertNotIn(w, text)
        self.assertEqual([k for k in VALUE_WORDS if k in text], [])

    def test_08_one_file_to_bring_back(self):
        s = good()
        tgz = s.run_dir() / 'out.tgz'
        self.assertRegex(s.shown.text, r'(?m)^OUT_TGZ %s  ~/%s/runs/read_1/out\.tgz$' % (sha_file(tgz), DEST))
        there = Path(tempfile.mkdtemp(prefix='recv_', dir=str(tmp_root())))
        with tarfile.open(str(tgz), 'r:gz') as t:
            ms = t.getmembers()
            self.assertTrue(all(m.isfile() and m.name.startswith('out/') and '..' not in m.name for m in ms))
            self.assertEqual({(m.mtime, m.uid, m.gid, m.uname, m.gname) for m in ms}, {(0, 0, 0, '', '')})
            for m in ms:
                put(there, {m.name: t.extractfile(m).read()})
        self.assertEqual(sorted(p.name for p in (there / 'out').iterdir()), sorted(p.name for p in (s.run_dir() / 'out').iterdir()))
        r = subprocess.run(['sha256sum', '--strict', '-c', 'SHA256SUMS'], cwd=str(there / 'out'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(r.stdout.count(': OK'), 4, r.stdout)

    def test_09_no_home_account_or_host(self):
        s = good()
        words = [str(s.home), str(s.link), str(s.root), USER, socket.gethostname(), 'SYNTHETIC_e0root']
        for p in (s.run_dir() / 'out').iterdir():
            t = p.read_text(encoding='utf-8')
            self.assertEqual([w for w in words if w and w in t], [], p.name)
        self.assertEqual(s.receipt()['masked'], [])

    def test_10_inputs_untouched_scratch_removed_nothing_cancelled(self):
        s = good()
        self.assertEqual(s.inputs_after, s.inputs_before)
        self.assertFalse((s.run_dir() / 'stage').exists())
        self.assertFalse((s.state / 'scancel_calls').exists())
        self.assertEqual([p for p in s.dest.rglob('__pycache__')], [])


# ═════════════════════════════════ 자료가 망가진 판 ═════════════════════════════════
class DamagedData(Base):
    def assertNotRead(self, s, code, r=None):
        rec = s.receipt()
        self.assertEqual((rec['status'], rec['codes']), ('NOT_READ', [code]))
        self.assertIsNone(s.readout())
        sh = s.cmd('show')
        self.assertRegex(sh.text, r'(?m)^READ status=NOT_READ codes=%s\n⛔ ' % code)
        self.assertRegex(sh.text, r'(?m)^OUT_TGZ [0-9a-f]{64}  ~/')
        self.assertEqual(decimals(sh.text), [])
        self.assertEqual(len(s.calls()), 1)
        with tarfile.open(str(s.run_dir() / 'out.tgz'), 'r:gz') as t:
            self.assertIn('out/receipt.json', t.getnames())
            self.assertNotIn('out/readout.json', t.getnames())
        return rec

    def test_01_one_dump_changed_same_size(self):
        s = self.scene()
        flip(s.dump('C'))
        self.assertIn('CHECK_OK', s.cmd('check').text)              # 크기만 보는 check 는 못 본다 · 잡 안 sha256 이 본다
        s.cmd('start')
        rec = self.assertNotRead(s, 'dump_sha256')
        self.assertIs(rec['arms']['C']['frames']['same_as_receipt'], False)
        self.assertIs(rec['arms']['U']['frames']['same_as_receipt'], True)
        self.assertEqual(rec['arms']['C']['frames']['differ'], [s.dump('C').name])
        rows = (s.run_dir() / 'out/frames_C.tsv').read_text().splitlines()
        self.assertEqual([r.split('\t')[0] for r in rows if r.split('\t')[3:4] == ['no']], [s.dump('C').name])
        self.assertTrue(all(r.split('\t')[4] == 'no' for r in rows[2:]))

    def test_02_an_unused_dump_changed_also_stops_the_read(self):
        s = self.scene()
        p = s.dump('U', ALL_STEPS[5])
        raw = bytearray(p.read_bytes())
        raw[0] ^= 1
        p.write_bytes(bytes(raw))
        s.cmd('start')
        self.assertNotRead(s, 'dump_sha256')

    def test_03_changes_between_check_and_job(self):
        u, c = ('$HOME/mixer_d3_r1b3/cases/' + CASES[a] for a in 'UC')
        for code, hook in (('frame_missing', 'rm %s/post/mix_%d.liggghts' % (c, BIN[9])),
                           ('case_files', 'echo >> %s/log.liggghts' % u),
                           ('case_missing', 'mv %s $HOME/moved' % c),
                           ('e0_file', 'echo >> $HOME/SYNTHETIC_e0root/B/cases/PRECAL_E0/' + E0_FRAME),
                           ('e0_file', 'printf Z | dd of=$HOME/SYNTHETIC_e0root/B/cases/PRECAL_E0/%s bs=1 seek=400 conv=notrunc 2>/dev/null' % E0_FRAME),
                           ('bundle', 'echo >> $HOME/%s/bundle/scripts/mixer_contact_reader.py' % DEST),
                           ('bundle', 'echo "# changed" >> $HOME/%s/d3read.py' % DEST)):
            with self.subTest(hook):
                s = self.scene()
                s.cmd('start', FAKE_SBATCH_HOOK=hook)
                self.assertNotRead(s, code)

    def test_04_swapped_between_check_and_job(self):
        s = self.scene()
        d = '$HOME/mixer_d3_r1b3/cases/'
        s.cmd('start', FAKE_SBATCH_HOOK='mv {0}{1} {0}t && mv {0}{2} {0}{1} && mv {0}t {0}{2}'.format(d, CASES['U'], CASES['C']))
        rec = s.receipt()
        self.assertEqual(rec['status'], 'NOT_READ')
        self.assertIn('arm_swapped', rec['codes'])
        self.assertIsNone(s.readout())


# ═════════════════════════════════ 판독 도구가 거부하거나 멈춘 판 = 그것이 결과 ═════════════════════════════════
class ToolSaysNo(Base):
    def run_variant(self, variant):
        s = self.scene(variant)
        r = s.cmd('start')
        self.assertEqual(r.returncode, 0, r.text)
        return s, s.receipt(), s.cmd('show').text

    def test_01_technical_arm_is_packed_as_it_is(self):
        s, rec, shown = self.run_variant('tech')
        self.assertEqual((rec['status'], rec['arms']['U']['read_status'], rec['arms']['C']['read_status']), ('INCOMPLETE', 'OK', 'TECH'))
        self.assertRegex(shown, r'(?m)^READ status=INCOMPLETE codes=-$')
        self.assertRegex(shown, r'(?m)^READ_ARM %s .* status=TECH codes=observer_status ' % CASES['C'])
        self.assertEqual(s.readout()['arms']['C']['status'], 'TECH')
        self.assertEqual(s.readout()['indicators']['main']['se_frac_in_clusters']['C'], None)
        self.assertEqual(rec['read_tool']['rc'], 2)
        self.assertEqual(decimals(shown), [])

    def test_02_refusal_is_packed_as_it_is(self):
        s, rec, shown = self.run_variant('refuse')
        self.assertEqual((rec['status'], rec['codes']), ('REFUSED', ['e0_pin']))
        self.assertRegex(shown, r'(?m)^READ status=REFUSED codes=e0_pin$')
        self.assertEqual(s.readout()['status'], 'REFUSED')
        self.assertEqual(len(s.calls()), 1)

    def test_03_crash(self):
        s, rec, shown = self.run_variant('crash')
        self.assertEqual((rec['status'], rec['codes']), ('READ_FAILED', ['read_crashed']))
        self.assertRegex(shown, r'(?m)^READ status=READ_FAILED codes=read_crashed$')
        self.assertIn('RuntimeError', rec['read_tool']['stderr_tail'])
        self.assertNotIn(str(s.home), json.dumps(rec))
        self.assertEqual(decimals(shown + (s.run_dir() / 'slurm.out').read_text(encoding='utf-8')), [])

    def test_04_hang_is_stopped_at_the_limit(self):
        t = time.time()
        s, rec, shown = self.run_variant('hang')
        self.assertEqual((rec['status'], rec['codes']), ('READ_FAILED', ['read_timeout']))
        self.assertLess(time.time() - t, 120)

    def test_08_refusal_before_any_output_keeps_its_code(self):
        """The real tool, given a folder without the observer, writes no JSON file: its code comes from its screen."""
        m = load(TOOL, 'd3read_for_unit_test')
        run = Path(tempfile.mkdtemp(prefix='call_', dir=str(tmp_root())))
        (run / 'out').mkdir()
        r = subprocess.run([TOOL_PY, '-I', '-B', '-X', 'utf8', str(READ_TOOL), 'read', '--observer', str(run), '--reference', str(run), '--out',
                            str(run / 'out/readout.json')], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        call = dict(rc=r.returncode, screen=r.stdout.decode('utf-8').splitlines(), out_sha256=None)
        self.assertEqual(m.read_outcome(run, call), ('REFUSED', ['observer_pin'], None))
        self.assertEqual(m.read_outcome(run, dict(call, screen=call['screen'][:1])), ('READ_FAILED', ['read_crashed'], None))
        self.assertEqual(m.read_outcome(run, dict(call, rc=-9)), ('READ_FAILED', ['read_crashed'], None))
        (run / 'out/readout.json').write_text('{"header": ["OTHER"]}')
        self.assertEqual(m.read_outcome(run, dict(call, rc=0)), ('READ_FAILED', ['read_output'], None))

    def test_07_time_is_always_left_to_pack(self):
        m = load(TOOL, 'd3read_for_unit_test')
        d, h, mi, s = re.fullmatch(r'(\d+)-(\d+):(\d+):(\d+)', m.WALL).groups()
        self.assertEqual(m.WALL_S, int(d) * 86400 + int(h) * 3600 + int(mi) * 60 + int(s))
        limit = Pins('pins').pins()['limits']['read_timeout_s']
        for elapsed, want in ((0, limit), (2400, m.WALL_S - 600 - 2400), (m.WALL_S, 1)):
            self.assertEqual(m.read_limit(dict(limits=dict(read_timeout_s=limit)), elapsed), want)
        self.assertLess(limit + 600, m.WALL_S)

    def test_05_a_path_or_account_in_the_json_is_masked_and_recorded(self):
        s, rec, shown = self.run_variant('leak')
        raw = (s.run_dir() / 'out/readout.json').read_text(encoding='utf-8')
        self.assertNotIn(str(s.home), raw)
        self.assertNotIn(USER, raw)
        self.assertEqual([m['file'] for m in rec['masked']], ['readout.json'])
        self.assertEqual(rec['masked'][0]['sha256_original'], rec['read_tool']['out_sha256'])
        self.assertEqual(json.loads(raw)['status'], 'INCOMPLETE')
        self.assertEqual((rec['status'], rec['codes']), ('INCOMPLETE', ['leak_test']))


    def test_06_a_result_from_other_bytes_is_not_an_ok_read(self):
        s, rec, shown = self.run_variant('other')
        self.assertEqual((rec['status'], rec['codes']), ('READ_FAILED', ['used_files']))
        self.assertRegex(shown, r'(?m)^READ_ARM %s .* used_receipts=differ$' % CASES['U'])


# ═════════════════════════════════ E0 찾기 = 혼합지수 블록과 같은 법 ═════════════════════════════════
class E0Search(Base):
    def test_01_archive_only(self):
        s = self.scene('archive')
        self.assertRegex(s.cmd('check').text, r'(?m)^CHECK_OK arms=2 dumps=468 e0=archive$')
        s.cmd('start')
        rec = s.receipt()
        self.assertEqual((rec['status'], rec['e0']['source']), ('OK', 'archive'))
        self.assertEqual(rec['e0']['files'], {k: sha(v) for k, v in s.tpl.e0_bytes.items()})
        self.assertEqual((s.run_dir() / 'out/readout.json').read_bytes(), (good().run_dir() / 'out/readout.json').read_bytes())

    def test_02_damaged_archive_of_the_right_size(self):
        s = self.scene('archive')
        p = s.home / 'SYNTHETIC_e0root/returns/e0_full_result.tar.gz'
        raw = bytearray(p.read_bytes())
        raw[len(raw) // 2] ^= 0xFF
        p.write_bytes(bytes(raw))
        s.cmd('start')
        rec = s.receipt()
        self.assertEqual((rec['status'], rec['codes']), ('NOT_READ', ['e0_archive']))

    def test_05_archive_with_another_extra_file(self):
        """The four files inside are right, but the archive is not the recorded one."""
        s = self.scene('archive')
        p = s.home / 'SYNTHETIC_e0root/returns/e0_full_result.tar.gz'
        size = p.stat().st_size
        other = next(a for a in (tgz_bytes(s.tpl.members + [('source/x.bin', hashlib.sha256(b'%d' % i).digest())]) for i in range(400))
                     if len(a) == size)
        p.write_bytes(other)
        s.cmd('start')
        rec = s.receipt()
        self.assertEqual((rec['status'], rec['codes']), ('NOT_READ', ['e0_archive']))
        self.assertIsNone(s.readout())

    def test_03_same_answer_as_the_mixing_blocks_search(self):
        mix = load(MIXING_TOOL, 'mixer_b2_mixing_for_block_test')
        m = load(TOOL, 'd3read_for_unit_test')
        e0 = dict(self.pins_e0())
        prof = dict(e0=e0)
        good_dir, arc = template().e0, template().archive

        def tree(d, build):
            root = Path(tempfile.mkdtemp(prefix='e0_%s_' % d, dir=str(tmp_root())))
            build(root)
            return root

        def folder(at):
            return lambda root: shutil.copytree(str(good_dir), str(root / at))

        def broken(root):
            shutil.copytree(str(good_dir), str(root / 'a/PRECAL_E0'))
            flip(root / 'a/PRECAL_E0' / E0_FRAME)
        deep = '/'.join('d%d' % i for i in range(9))
        cases = dict(one=folder('x/PRECAL_E0'), pruned=folder('runs/PRECAL_E0'), hidden=folder('.cache/PRECAL_E0'), edge=folder(deep),
                     beyond=folder(deep + '/e'), broken=broken, empty=lambda root: None,
                     archive=lambda root: put(root / 'r', {e0['archive_name']: arc}),
                     both=lambda root: (folder('b/PRECAL_E0')(root), folder('a/PRECAL_E0')(root), put(root / 'r', {e0['archive_name']: arc})))
        seen = set()
        for name, build in cases.items():
            with self.subTest(name):
                root = tree(name, build)
                a, b = mix.locate_e0(prof, root), m.locate_e0(e0, root)
                self.assertEqual((a['source'], a['folder'], a['count'], a['archives']), (b['source'], b['folder'], b['count'], b['archives']))
                seen.add(a['source'])
        self.assertEqual(seen, {'folder', 'archive', 'missing'})
        self.assertEqual(m.E0_MAXDEPTH, mix.E0_MAXDEPTH)
        self.assertTrue(set(mix.E0_PRUNE) <= set(m.E0_PRUNE))

    def pins_e0(self):
        return json.loads((template().home / DEST / 'bundle/pins.json').read_bytes().decode('utf-8'))['e0']

    def test_04_staged_copy_waits_for_steady_file_times(self):
        m = load(TOOL, 'd3read_for_unit_test')
        d = Path(tempfile.mkdtemp(prefix='steady_', dir=str(tmp_root())))
        p = d / 'x'
        p.write_bytes(b'abc')
        seen = []

        def sleep(_):
            seen.append(1)
            if len(seen) < 3:
                os.utime(str(p), ns=(len(seen), len(seen)))        # 파일 시스템이 시각을 늦게 고치는 흉내
        m.wait_steady([(p, sha(b'abc'))], sleep=sleep)
        self.assertGreaterEqual(len(seen), 3)
        with self.assertRaises(m.Refuse):
            m.wait_steady([(p, sha(b'other'))], sleep=lambda _: None)


# ═════════════════════════════════ 감싸개 ═════════════════════════════════
class Wrapper(Base):
    def test_01_conda_environment_as_in_the_earlier_blocks(self):
        s = self.scene()
        (s.home / 'cenv').mkdir()
        os.symlink(TOOL_PY, str(s.home / 'cenv/python3'))
        (s.home / '.bashrc').write_text('conda() { [ "$1 $2" = "activate myenv" ] && export PATH="$HOME/cenv:$PATH"; }\n')
        r = s.cmd('check', D3READ_PY=None)
        self.assertIn('CHECK_OK', r.text)
        (s.home / '.bashrc').write_text('conda() { return 1; }\n')
        r = s.cmd('check', D3READ_PY=None)
        self.assertEqual(r.returncode, 3)
        self.assertNotIn('CHECK_OK', r.text)

    def test_02_plain_shell_syntax(self):
        self.assertTrue(WRAP.is_file())
        self.assertEqual(subprocess.run(['bash', '-n', str(WRAP)]).returncode, 0)


# ═════════════════════════════════ 진짜 크기 한 번 (따로 켠다) ═════════════════════════════════
@functools.lru_cache(maxsize=None)
def real_body(kind):
    """알갱이 100,000 개 · 열 12 개 · %.17g — SE 는 촘촘한 격자 (이웃마다 살짝 겹침) · AM 은 t0 에서 아래쪽 · 나머지에서 고르게."""
    rng = np.random.default_rng({'t0': 1, 'mix': 2, 'e0': 3}[kind])
    n = {1: 143, 2: 699, 3: 99158}
    step = 1.5e-4
    xs = (np.arange(33) - 16) * step
    pts, have = [], 0
    for z in np.arange(-R_DRUM + step, R_DRUM, step):
        ys = np.arange(-R_DRUM + step, R_DRUM - step, step)
        ys = ys[ys ** 2 + z * z < (R_DRUM - step) ** 2]
        pts.append(np.stack(np.meshgrid(xs, ys, [z], indexing='ij'), -1).reshape(-1, 3))
        have += len(pts[-1])
        if have >= n[3]:
            break
    se = np.concatenate(pts)[:n[3]]
    top = se[:, 2].max()

    def am(k):
        out = []
        while len(out) < k:
            y, z = rng.uniform(-R_DRUM, R_DRUM), rng.uniform(-R_DRUM, top)
            if y * y + z * z < (0.93 * R_DRUM) ** 2 and (kind != 't0' or (z + R_DRUM) / (top + R_DRUM) <= 0.35):
                out.append((rng.uniform(xs[0], xs[-1]), y, z))
        return np.array(out)
    P = np.concatenate([am(n[1]), am(n[2]), se])
    t = np.concatenate([np.full(n[k], k) for k in (1, 2, 3)])
    rows = np.column_stack([P, rng.normal(0, 1e-2, (len(P), 3)), rng.normal(0, 1e-6, (len(P), 3))])
    return ('\n'.join('%d %d ' % (i + 1, t[i]) + ' '.join('%.17g' % v for v in rows[i]) + ' %.17g ' % RADII[int(t[i])]
                      for i in rng.permutation(len(P))) + '\n').encode('ascii')


def real_frame(step, kind):
    return ('ITEM: TIMESTEP\n%d\nITEM: NUMBER OF ATOMS\n100000\nITEM: BOX BOUNDS ff ff ff\n-0.0126 0.0126\n-0.0126 0.0126\n-0.0126 0.0126\n'
            'ITEM: ATOMS id type x y z vx vy vz fx fy fz radius \n' % step).encode('ascii') + real_body(kind)


@unittest.skipUnless(os.environ.get('D3READ_TEST_REAL') == '1', 'D3READ_TEST_REAL=1 로 켠다 (디스크 약 3 GB · 몇 분)')
class RealSize(Base):
    """알갱이 수와 글자 수가 진짜와 같은 합성 짝 — 시간 · 메모리 · 판독 도구가 이 크기에서 도는지.  U 와 C 는 같은 파일 (하드 링크)."""

    def test_01_whole_way(self):
        root = Path(tempfile.mkdtemp(prefix='real_', dir=str(tmp_root())))
        self.addCleanup(shutil.rmtree, str(root), True)
        home, src = root / 'home', root / 'spec'
        home.mkdir()
        cu, cc = (home / 'mixer_d3_r1b3/cases' / CASES[a] for a in 'UC')
        for a, d in (('U', cu), ('C', cc)):
            put(d, {k: v for k, v in small_arm(a).items() if not k.startswith('post/')})
            (d / 'post').mkdir()
        rows = ['name\tbytes\tsha256']
        for s in ALL_STEPS:
            p = cu / 'post' / ('mix_%d.liggghts' % s)
            h, n = hashlib.sha256(), 0
            with open(str(p), 'wb') as f:
                raw = real_frame(s, 't0' if s == T0 else 'mix') if s in USED or s % 5 == 0 else b'SYNTHETIC frame outside the window %d\n' % s
                f.write(raw)
                h.update(raw)
                n += len(raw)
            os.link(str(p), str(cc / 'post' / p.name))
            rows.append('%s\t%d\t%s' % (p.name, n, h.hexdigest()))
        e0 = e0_files(real=True)
        put(home / 'SYNTHETIC_e0root/PRECAL_E0', e0)
        man = ('\n'.join([rows[0]] + sorted(rows[1:])) + '\n').encode('ascii')
        put(src, {'tool.py': patched_read_tool(e0, small=False), 'M.tsv': man})
        pins = dict(arms={a: dict(files={f: sha(small_arm(a)[f]) for f in CHECKED_FILES}) for a in 'UC'},
                    e0=dict(files={k: sha(v) for k, v in e0.items()}, sizes={k: len(v) for k, v in e0.items()}))
        (src / 'spec.json').write_bytes(jbytes(dict(label='TEST BUNDLE (SYNTHETIC real-size frames)', pins=pins, files={
            'scripts/mixer_precal_map_readout.py': str(src / 'tool.py'), 'receipts/U/post_manifest.tsv': str(src / 'M.tsv'),
            'receipts/C/post_manifest.tsv': str(src / 'M.tsv')})))
        block = root / 'block.txt'
        r = subprocess.run([PY, '-B', str(MAKE), '--test-bundle', str(src / 'spec.json'), '--out', str(block)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout)
        s = Scene(template(), how='in_root', root=root)
        self.assertIn('CHECK_OK arms=2 dumps=468 e0=folder', s.bash_block(block).text)
        s.cmd('start', timeout=7200)
        shown = s.cmd('show').text
        self.assertRegex(shown, r'(?m)^READ status=OK codes=-$')
        rec = s.receipt()
        gb = sum(rec['arms'][a]['frames']['bytes'] for a in 'UC') / 1e9
        print('\nREAL SIZE: dumps %.1f GB · sha256 %.0f s · read %.0f s · read tool peak %d MB · job %.0f s' % (
            gb, rec['job']['verify_s'], rec['job']['read_s'], rec['job']['read_peak_rss_mb'], rec['job']['elapsed_s']), flush=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
