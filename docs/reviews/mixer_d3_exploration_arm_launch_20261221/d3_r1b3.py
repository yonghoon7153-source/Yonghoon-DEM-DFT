# d3_r1b3.py — 믹서 D3 탐색 팔 R1_B3 짝 (PRECAL_R1_B3_U · PRECAL_R1_B3_C) 발사 실행기 · ibb CPU (cpu-60 · NP20)
# 보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님 (precal-map-1104) · 처음부터 72 h · 재개 없음 · 자동 재제출 없음
# 원본 = 리포 scripts/mixer_d3_r1b3_executor.py · 핀 (PINS) 은 scripts/make_mixer_d3_r1b3_launch.py 가 채운다 (손으로 고치지 않는다)
# 쓰는 법 = python3 -I -B ~/d3_r1b3.py <명령>
#   unpack    짐 sha256 확인 뒤 고정 자리 ~/mixer_d3_r1b3 에 풀기 · 덮어쓰지 않음
#   check     제출 전 관문 (읽기 · 조회만 · 제출 없음)
#   start     관문을 다시 통과하면 두 팔 제출 · 한 번만 (다시 내지 않음)
#   status    읽기 전용 한 화면 (watch -n 30 python3 -I -B ~/d3_r1b3.py status)
#   endcheck  팔마다 끝 판정 (기술 완주 · 기술 결측 · 아직)
#   collect   작은 글 회수 묶음 (덤프 · restart 는 서버에 남김)
# 환경 = D3_LMP · D3_MPIRUN (절대 경로 · sha256 이 런타임 기준과 같아야 함) · 선택 D3_PACK (D3_ROOT = 거부 · 잡도 같은 자리를 보게)
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tarfile
import time

PINS = json.loads(r"""
{
 "cases": [
  "PRECAL_R1_B3_U",
  "PRECAL_R1_B3_C"
 ],
 "expect": {
  "cpu_cap": 60,
  "disk_floor_per_arm": 32193231348,
  "dump_every": 32976,
  "end_step": 7716595,
  "n_frames": 234,
  "n_runs": 4,
  "np": 20,
  "partition": "cpu",
  "qos": "cpu-60",
  "time": "72:00:00",
  "time_seconds": 259200
 },
 "files": {
  "PACK.json": "eb2fceca9f18923f61f70c1a12a457e0ce6a47cb4e08acfc89487cac87d6824c",
  "SHA256SUMS": "e0ad08b8a88701e4340058e0fad789d73165ecae6ba3446c658dca7cc8993c10",
  "cases/PRECAL_R1_B3_C/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
  "cases/PRECAL_R1_B3_C/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
  "cases/PRECAL_R1_B3_C/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
  "cases/PRECAL_R1_B3_C/deck_meta.json": "755215549c0288d9c2770bcd313fd388b8111733d139c8c6025fbcf9da32777c",
  "cases/PRECAL_R1_B3_C/in.mixer": "26bf0b8c9f90225be813025650678b8e16697cbab415981201e07f1259431d62",
  "cases/PRECAL_R1_B3_C/run.sbatch": "d247ba8ff0ef450a6a34862d516fc566e3db88e6c1ab26ce85c0752a7b926f4f",
  "cases/PRECAL_R1_B3_U/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
  "cases/PRECAL_R1_B3_U/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
  "cases/PRECAL_R1_B3_U/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
  "cases/PRECAL_R1_B3_U/deck_meta.json": "d0135c16fd7372c0d5e7a9ad56d198cd097434cba6a0da24c88561c8eb1ed5fd",
  "cases/PRECAL_R1_B3_U/in.mixer": "caa3cda3179602a16215295ac170737124919e42d43aa58ad5a31670c7576745",
  "cases/PRECAL_R1_B3_U/run.sbatch": "7e81a9dbd506b9946cedd0a0b8d1254f368ec930aebe3d58e98bedd4a36354dc",
  "registration/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md": "741c8537993f7f5ad6e57fc6e7c9e82932938e50f1f1d9aa23cd0e186e71eb6e",
  "runtime/runtime_reference.json": "c30eeb8b6b52a7276e292421f37ce213a950f273f67ea14e2fba802e8efd82da"
 },
 "labels": [
  "DEVELOPMENT_DATA_ONLY",
  "PRECAL_MAP",
  "NOT_A_VERDICT"
 ],
 "map_id": "precal-map-1104",
 "name": "보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님",
 "pack_name": "d3_r1b3_pack.tar",
 "pack_sha256": "63f87bcb2207e92c47422418d8555c0d1550e37425fe9f549796b356fa6e8495",
 "pack_top": "mixer_d3_r1b3",
 "registration": {
  "commit": "96e5584c618ffaec41f99d6104be07af40273276",
  "commit_note": "세션이 반입 때 적는다 (Q8 · 첫 제출 전 그 시점 커밋)",
  "label": "개발 자료 · 결과 전 등록",
  "pack_path": "registration/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md",
  "repo_path": "docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md",
  "sha256": "741c8537993f7f5ad6e57fc6e7c9e82932938e50f1f1d9aa23cd0e186e71eb6e"
 },
 "root_name": "mixer_d3_r1b3",
 "runtime": {
  "binary_sha256": "ee2d77261bac9e7fa4e9311c8709e74bf7583a13225a5bc35a791bef9be60a3f",
  "mpi_sha256": "407990f94f9d3863be273b44e6e8fc96b9a015a3b14763ae0aab60857d1ee72d",
  "reference_sha256": "c30eeb8b6b52a7276e292421f37ce213a950f273f67ea14e2fba802e8efd82da"
 },
 "test_bundle": false
}
""")

ACTIVE = {'RUNNING', 'PENDING', 'CONFIGURING', 'COMPLETING', 'SUSPENDED', 'RESIZING', 'REQUEUED', 'REQUEUE_FED',
          'SIGNALING', 'STAGE_OUT'}
TERMINAL = {'COMPLETED', 'FAILED', 'CANCELLED', 'TIMEOUT', 'OUT_OF_MEMORY', 'NODE_FAIL', 'PREEMPTED', 'BOOT_FAIL',
            'DEADLINE', 'REVOKED', 'SPECIAL_EXIT'}
OUTPUT_NAMES = ('post', 'restart', 'log.liggghts', 'job_start.json', 'job_end.json', 'simulator.stdout',
                'simulator.stderr', 'submission.claim.json', 'submission.receipt.json')
FORBIDDEN = r'read_restart|\bresume\b|--requeue\b|--array|--dependency|\bsbatch\b|\bscancel\b'
TEXT_CAP = 20 * 1024 * 1024


class Hold(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Hold(why)


def say(msg):
    sys.stdout.flush()
    sys.stdout.buffer.write((msg + '\n').encode('utf-8'))
    sys.stdout.buffer.flush()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()


def home():
    return os.path.expanduser('~')


def root_dir():
    # 고정 자리 — 잡 안 (제한된 환경 · D3_ 변수 없음) 도 HOME 으로 같은 폴더를 본다
    need(not os.environ.get('D3_ROOT'), 'D3_ROOT is not supported (root fixed at ~/%s so the job sees the same folder)'
         % PINS['root_name'])
    return os.path.abspath(os.path.join(home(), PINS['root_name']))


def pack_path():
    return os.path.abspath(os.environ.get('D3_PACK') or os.path.join(home(), PINS['pack_name']))


def case_dir(root, case):
    return os.path.join(root, 'cases', case)


def run(argv, env=None, timeout=60):
    try:
        p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, errors='replace',
                           env=env, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, '', str(exc)


def exclusive_json(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(value, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())


def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def stamp():
    return time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '_%d' % os.getpid()


def wall_seconds(tok):
    tok = (tok or '').strip()
    if tok == '':
        return None
    if tok.upper() in ('UNLIMITED', 'INFINITE'):
        return float('inf')
    m = re.fullmatch(r'(?:(\d+)-)?(\d+):(\d{2}):(\d{2})', tok)
    need(m is not None, 'unknown time ' + tok)
    return int(m.group(1) or 0) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))


# ------------------------------------------------------------------ 러너 · 덱 검사 (재개 없음 · NP 짝 · 72 h)
def directives(text):
    out = []
    for line in text.split('\n'):
        if not line.startswith('#SBATCH'):
            continue
        tok = line[len('#SBATCH'):].strip()
        m = re.fullmatch(r'-n\s+(\S+)', tok)
        if m:
            out.append(('ntasks', m.group(1)))
            continue
        m = re.fullmatch(r'--([a-z-]+)(?:=(\S+))?', tok)
        out.append((m.group(1), m.group(2)) if m else ('?', tok))
    return out


def lint_runner(text, case):
    e = PINS['expect']
    bad = []
    d = directives(text)
    want = dict(partition=e['partition'], qos=e['qos'], nodes='1', ntasks=str(e['np']), **{'cpus-per-task': '1'})
    keys = [k for k, _ in d]
    for k in sorted(set(keys) | set(want) | {'no-requeue', 'time', 'output', 'error'}):
        n = keys.count(k)
        if k not in want and k not in ('no-requeue', 'time', 'output', 'error'):
            bad.append('runner directive not allowed: ' + k)
        elif not n == 1:
            bad.append('runner directive %s count %d' % (k, n))
    vals = dict(d)
    for k, v in want.items():
        if k in vals and not vals[k] == v:
            bad.append('runner %s=%s (want %s)' % (k, vals[k], v))
    if keys.count('time') == 1:
        try:
            ws = wall_seconds(vals['time'])
        except Hold as exc:
            ws = str(exc)
        if not ws == e['time_seconds']:
            bad.append('runner time %s is not 72 h (%s s)' % (vals['time'], e['time_seconds']))
    for k in ('output', 'error'):
        if k in vals and not str(vals[k]).startswith('logs/'):
            bad.append('runner %s outside logs/' % k)
    mp = [l for l in text.split('\n') if '--oversubscribe' in l]
    pat = (r'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 "\$2" --oversubscribe --bind-to none '
           r'-np (\d+) "\$1" -in in\.mixer > simulator\.stdout 2> simulator\.stderr')
    m = re.fullmatch(pat, mp[0]) if len(mp) == 1 else None
    if m is None:
        bad.append('runner mpirun line count %d or form differs' % len(mp))
    elif not (m.group(1) == str(e['np']) and vals.get('ntasks') == m.group(1)):
        bad.append('runner -n %s <-> -np %s mismatch (want %s)' % (vals.get('ntasks'), m.group(1), e['np']))
    for word, tail in (('_jobstart', r'"\$1" "\$2"'), ('_jobend', r'"\$rc"')):
        hits = re.findall(r'(?m)^python3 -I -B "\$HOME/d3_r1b3\.py" ' + word + r' (\S+) ' + tail + r'$', text)
        calls = len([l for l in text.split('\n') if word in l and not l.startswith('#')])
        if not (hits == [case] and calls == 1):
            bad.append('runner %s case %s (want %s)' % (word, hits, case))
    if re.search(FORBIDDEN, text):
        bad.append('runner has forbidden word (%s)' % re.search(FORBIDDEN, text).group(0))
    return bad


def lint_deck(text):
    e = PINS['expect']
    bad = []
    body = [l.split('#', 1)[0].strip() for l in text.split('\n')]
    if any(re.search(r'\bread_restart\b', l) for l in body):
        bad.append('deck has read_restart (no resume)')
    runs = [int(m.group(1)) for m in (re.fullmatch(r'run\s+(\d+)', l) for l in body) if m]
    if not (sum(runs) == e['end_step'] and len(runs) == e['n_runs']):
        bad.append('deck run lines %s do not give end step %d' % (runs, e['end_step']))
    dumps = [m.group(1) for m in (re.match(r'dump\s+\S+\s+all\s+custom\s+(\d+)\s+post/mix_\*\.liggghts', l) for l in body) if m]
    if not dumps == [str(e['dump_every'])]:
        bad.append('deck dump every %s (want %d)' % (dumps, e['dump_every']))
    return bad


# ------------------------------------------------------------------ 짐 풀기
def verify_files(root, only=None):
    bad = []
    for rel, want in sorted(PINS['files'].items()):
        if only and not any(rel.startswith(o) for o in only):
            continue
        p = os.path.join(root, rel)
        if os.path.islink(p) or not os.path.isfile(p):
            bad.append(rel + ' missing')
        elif not sha256_file(p) == want:
            bad.append(rel + ' sha256 differs')
    return bad


def cmd_unpack():
    root, pack = root_dir(), pack_path()
    if os.path.lexists(root):
        bad = verify_files(root)
        need(not bad, 'unpack: root exists and differs from the pack (no overwrite): ' + '; '.join(bad[:4]))
        say('UNPACK ALREADY %s (same bytes · no overwrite)' % root)
        return 0
    need(os.path.isfile(pack), 'unpack: pack file not found: ' + pack)
    got = sha256_file(pack)
    need(got == PINS['pack_sha256'], 'unpack: pack sha256 %s differs from pinned %s' % (got, PINS['pack_sha256']))
    top = PINS['pack_top'] + '/'
    files, dirs = {}, []
    with tarfile.open(pack, 'r:') as t:
        for m in t.getmembers():
            name = m.name
            need(name.startswith(top) or name == PINS['pack_top'], 'unpack: member outside top: ' + name)
            rel = name[len(top):] if name.startswith(top) else ''
            need(not rel.startswith('/') and '..' not in rel.split('/'), 'unpack: unsafe member ' + name)
            if m.isdir():
                dirs.append(rel)
            elif m.isfile():
                files[rel] = t.extractfile(m).read()
            else:
                raise Hold('unpack: member type not allowed ' + name)
    need(set(files) == set(PINS['files']), 'unpack: pack file list differs from pins')
    os.mkdir(root, 0o755)
    for rel in sorted(dirs):
        if rel:
            os.makedirs(os.path.join(root, rel), exist_ok=True)
    for rel, data in sorted(files.items()):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'xb') as f:
            f.write(data)
    os.mkdir(os.path.join(root, 'receipts'), 0o755)
    bad = verify_files(root)
    need(not bad, 'unpack: verify after extract failed: ' + '; '.join(bad))
    say('UNPACK OK %s (%d files · pack sha256 %s)' % (root, len(files), got))
    return 0


# ------------------------------------------------------------------ 제출 전 관문
def runtime_paths():
    out = {}
    for key in ('D3_LMP', 'D3_MPIRUN'):
        v = os.environ.get(key, '')
        need(os.path.isabs(v), key + ' not set to an absolute path')
        real = os.path.realpath(v)
        need(os.path.isfile(real), key + ' not a file')
        out[key] = (v, real, sha256_file(real))
    ref = PINS['runtime']
    need(out['D3_LMP'][2] == ref['binary_sha256'], 'D3_LMP sha256 %s differs from runtime reference %s' % (out['D3_LMP'][2], ref['binary_sha256']))
    need(out['D3_MPIRUN'][2] == ref['mpi_sha256'], 'D3_MPIRUN sha256 %s differs from runtime reference %s' % (out['D3_MPIRUN'][2], ref['mpi_sha256']))
    return out


def scheduler_ok(user):
    e = PINS['expect']
    rc, out, err = run(['sinfo', '-h', '-p', e['partition'], '-o', '%P|%a|%l'])
    need(rc == 0, 'sinfo failed: ' + err.strip())
    rows = [l.split('|') for l in out.splitlines() if l.strip()]
    need(len(rows) == 1 and len(rows[0]) == 3 and rows[0][0].rstrip('*') == e['partition'], 'sinfo partition row not parsed: ' + out.strip())
    need(rows[0][1] == 'up', 'partition %s is %s' % (e['partition'], rows[0][1]))
    lim = wall_seconds(rows[0][2])
    need(lim is not None and lim >= e['time_seconds'], 'partition time limit %s < 72 h' % rows[0][2])
    rc, out, err = run(['sacctmgr', '-n', '-P', 'show', 'qos', e['qos'], 'format=Name,MaxWall,MaxTRESPU'])
    need(rc == 0, 'sacctmgr qos failed: ' + err.strip())
    rows = [l.split('|') for l in out.splitlines() if l.strip()]
    need(len(rows) == 1 and len(rows[0]) >= 3 and rows[0][0] == e['qos'], 'QoS row not parsed: ' + out.strip())
    need(re.search(r'(^|,)cpu=%d(,|$)' % e['cpu_cap'], rows[0][2]) is not None, 'QoS CPU cap is not cpu=%d' % e['cpu_cap'])
    lim = wall_seconds(rows[0][1])
    need(lim is None or lim >= e['time_seconds'], 'QoS MaxWall %s < 72 h' % rows[0][1])
    rc, out, err = run(['sacctmgr', '-n', '-P', 'show', 'assoc', 'where', 'user=' + user, 'format=User,QOS,MaxWall'])
    need(rc == 0, 'sacctmgr assoc failed: ' + err.strip())
    rows = [l.split('|') for l in out.splitlines() if l.strip()]
    ok = [r for r in rows if len(r) >= 3 and r[0] == user and e['qos'] in r[1].split(',')]
    need(ok, 'association with QoS %s not found' % e['qos'])
    for r in ok:
        lim = wall_seconds(r[2])
        need(lim is None or lim >= e['time_seconds'], 'association MaxWall %s < 72 h' % r[2])
    return 'partition up · limits (partition · QoS MaxWall · association MaxWall) >= 72 h or blank'


def queue_rows(user):
    rc, out, err = run(['squeue', '-h', '-u', user, '-o', '%i|%j|%T|%C|%q|%P|%Z'])
    need(rc == 0, 'squeue failed: ' + err.strip())
    rows = []
    for line in out.splitlines():
        if not line.strip():
            continue
        r = line.split('|')
        need(len(r) == 7 and r[3].isdigit(), 'unparsed squeue row: ' + line)
        need(r[2] in ACTIVE, 'unknown live scheduler state ' + r[2])
        rows.append(r)
    return rows


def df_avail(path):
    rc, out, err = run(['df', '-PB1', path])
    need(rc == 0, 'df failed: ' + err.strip())
    rows = [l.split() for l in out.splitlines()[1:] if l.strip()]
    need(len(rows) == 1 and len(rows[0]) >= 6 and rows[0][3].isdigit(), 'df not parsed')
    return int(rows[0][3])


def gates(root):
    e = PINS['expect']
    res = []

    def gate(name, fn):
        try:
            detail = fn()
            res.append((name, True, detail or ''))
        except Hold as exc:
            res.append((name, False, str(exc)))
        except Exception as exc:  # 모르는 실패도 멈춤
            res.append((name, False, '%s: %s' % (type(exc).__name__, exc)))

    def g_env():
        bad = [k for k in os.environ if k.startswith(('SBATCH_', 'SLURM_', 'SALLOC_', 'SRUN_'))]
        need(not bad, 'scheduler variables present: ' + ','.join(sorted(bad)))
        return 'no SBATCH_/SLURM_/SALLOC_/SRUN_ variables'

    def g_pack():
        p = pack_path()
        if not os.path.isfile(p):
            return 'pack file absent (unpacked files are checked below)'
        got = sha256_file(p)
        need(got == PINS['pack_sha256'], 'pack sha256 %s differs from pinned %s' % (got, PINS['pack_sha256']))
        return 'pack sha256 ' + got

    def g_files():
        need(os.path.isdir(root), 'root %s not unpacked' % root)
        bad = verify_files(root)
        need(not bad, '; '.join(bad))
        return '%d files = pins (deck · STL · meta = G3 · G2 pins · runner · registration · runtime reference)' % len(PINS['files'])

    def g_reg():
        reg = PINS['registration']
        p = os.path.join(root, reg['pack_path'])
        need(os.path.isfile(p), 'registration copy missing')
        got = sha256_file(p)
        need(got == reg['sha256'], 'registration sha256 %s differs from pinned %s' % (got, reg['sha256']))
        return 'registration v3 sha256 %s (%s)' % (got, reg['label'])

    def g_commit():
        c = PINS['registration'].get('commit')
        need(isinstance(c, str) and re.fullmatch(r'[0-9a-f]{7,40}', c) is not None,
             'reg_commit not pinned — the session fills it at intake (generator --reg-commit) · start is refused until then')
        return 'registration pin commit %s (%s)' % (c, PINS['registration']['label'])

    def g_runner():
        bad = []
        for c in PINS['cases']:
            p = os.path.join(case_dir(root, c), 'run.sbatch')
            need(os.path.isfile(p), c + ' runner missing')
            bad += [c + ': ' + b for b in lint_runner(open(p, encoding='utf-8').read(), c)]
        need(not bad, '; '.join(bad))
        return '--ntasks=%d <-> -np %d · --time=%s (%d s) · --qos=%s · --partition=%s · --no-requeue · no resume' % (
            e['np'], e['np'], e['time'], e['time_seconds'], e['qos'], e['partition'])

    def g_deck():
        bad = []
        for c in PINS['cases']:
            bad += [c + ': ' + b for b in lint_deck(open(os.path.join(case_dir(root, c), 'in.mixer'), encoding='utf-8').read())]
        need(not bad, '; '.join(bad))
        return 'no read_restart · run lines sum %d (%d runs) · dump every %d' % (e['end_step'], e['n_runs'], e['dump_every'])

    def g_fresh():
        bad = []
        for c in PINS['cases']:
            d = case_dir(root, c)
            bad += [c + '/' + n for n in OUTPUT_NAMES if os.path.lexists(os.path.join(d, n))]
            logs = os.path.join(d, 'logs')
            if not os.path.isdir(logs) or os.listdir(logs):
                bad.append(c + '/logs not an empty folder')
        need(not bad, 'outputs already exist: ' + ', '.join(bad))
        return 'no post · restart · log · job/submission records in either case'

    def g_runtime():
        r = runtime_paths()
        return 'binary sha256 %s · mpirun sha256 %s = runtime reference' % (r['D3_LMP'][2][:12], r['D3_MPIRUN'][2][:12])

    def g_libs():
        # 잡과 같은 제한 환경 (LD_LIBRARY_PATH 없음) 에서 동적 라이브러리가 다 잡히는지 — 한 번뿐인 start 를 잃지 않게
        bad, notes = [], []
        for key in ('D3_LMP', 'D3_MPIRUN'):
            rc, out, err = run(['ldd', os.path.realpath(os.environ.get(key, ''))], env=restricted_env(), timeout=30)
            if rc is None:
                notes.append(key + ' ldd not run')
                continue
            bad += ['%s: %s' % (key, l.strip()) for l in (out + err).splitlines() if 'not found' in l]
        need(not bad, 'libraries not found under the job environment: ' + '; '.join(bad[:4]))
        return 'ldd under the job environment: no "not found"' + ((' · ' + ' · '.join(notes)) if notes else '')

    user = os.environ.get('USER', '')
    rows_box = {}

    def g_sched():
        need(user, 'USER not set')
        return scheduler_ok(user)

    def g_queue():
        rows_box['rows'] = queue_rows(user)
        return '%d active job(s) of this user' % len(rows_box['rows'])

    def g_same():
        rows = rows_box.get('rows')
        need(rows is not None, 'queue not read')
        dirs = {os.path.realpath(case_dir(root, c)) for c in PINS['cases']}
        hit = [r[0] + ':' + r[1] for r in rows if r[1] in PINS['cases'] or (r[6] and os.path.realpath(r[6]) in dirs)]
        need(not hit, 'same-name job present: ' + ', '.join(hit))
        return 'no job named %s' % ' / '.join(PINS['cases'])

    def g_cpu():
        rows = rows_box.get('rows')
        need(rows is not None, 'queue not read')
        used = sum(int(r[3]) for r in rows)
        add = e['np'] * len(PINS['cases'])
        need(used + add <= e['cpu_cap'], 'user CPUs %d + %d > %d' % (used, add, e['cpu_cap']))
        return 'user CPUs %d + %d <= %d' % (used, add, e['cpu_cap'])

    def g_disk():
        avail = df_avail(root)
        floor = e['disk_floor_per_arm'] * len(PINS['cases'])
        need(avail >= floor, 'available %d B < floor %d B (%d B x %d arms)' % (avail, floor, e['disk_floor_per_arm'], len(PINS['cases'])))
        return 'available %d B >= floor %d B' % (avail, floor)

    for name, fn in (('scheduler_env', g_env), ('pack', g_pack), ('files', g_files), ('registration', g_reg),
                     ('reg_commit', g_commit), ('runner', g_runner), ('deck', g_deck), ('fresh', g_fresh),
                     ('runtime', g_runtime), ('libs', g_libs), ('scheduler', g_sched), ('queue', g_queue), ('same_name', g_same),
                     ('cpu_sum', g_cpu), ('disk', g_disk)):
        gate(name, fn)
    return res


def info_lines(root):
    out = []
    rc, o, _ = run(['df', '-Pi', root])
    if rc == 0:
        out.append('inodes (info · not a gate): ' + ' '.join(o.splitlines()[-1].split()[1:4]))
    rc, o, _ = run(['lfs', 'quota', '-u', os.environ.get('USER', ''), root], timeout=30)
    out.append('lfs quota (info · not a gate): ' + ('read' if rc == 0 else 'not available'))
    me = os.path.abspath(__file__)
    out.append('executor md5 %s · sha256 %s' % (md5_file(me), sha256_file(me)))
    return out


def report(root, res, write=True):
    for name, ok, detail in res:
        say(('✅ ' if ok else '⛔ ') + name + ': ' + detail)
    for line in info_lines(root):
        say('   ' + line)
    bad = [n for n, ok, _ in res if not ok]
    rec = dict(time_utc=stamp(), gates=[dict(name=n, ok=ok, detail=d) for n, ok, d in res], hold=bad,
               labels=PINS['labels'], test_bundle=PINS.get('test_bundle', False))
    if write and os.path.isdir(os.path.join(root, 'receipts')):
        exclusive_json(os.path.join(root, 'receipts', 'check_%s.json' % stamp()), rec)
    return bad


def banner():
    say('== %s · %s' % (PINS['name'], ' · '.join(PINS['labels'])))
    if PINS.get('test_bundle'):
        say('== TEST BUNDLE (시험용 런타임 기준) — ibb 에 쓰지 않는다')


def cmd_check():
    root = root_dir()
    banner()
    bad = report(root, gates(root))
    if bad:
        say('CHECK HOLD %d: %s' % (len(bad), ', '.join(bad)))
        return 2
    say('CHECK PASS (제출 없음 · 제출은 start 한 줄)')
    return 0


# ------------------------------------------------------------------ 제출 (한 번만)
def restricted_env():
    return {k: os.environ[k] for k in ('PATH', 'HOME', 'USER', 'LOGNAME', 'LANG', 'LC_ALL', 'TMPDIR') if k in os.environ}


def cmd_start():
    root = root_dir()
    banner()
    rec_dir = os.path.join(root, 'receipts')
    if os.path.lexists(os.path.join(rec_dir, 'start.json')):
        say('START REFUSED: already started once (no resubmission · no resume) — see receipts/start.json')
        return 2
    bad = report(root, gates(root))
    if bad:
        say('START REFUSED: CHECK HOLD %d: %s' % (len(bad), ', '.join(bad)))
        return 2
    rt = runtime_paths()
    me = os.path.abspath(__file__)
    e = PINS['expect']
    head = dict(time_utc=stamp(), executor_sha256=sha256_file(me), pack_sha256=PINS['pack_sha256'],
                registration=PINS['registration'], lmp_sha256=rt['D3_LMP'][2], mpirun_sha256=rt['D3_MPIRUN'][2],
                labels=PINS['labels'], cases=PINS['cases'], automatic_retry=False, resume=False)
    exclusive_json(os.path.join(rec_dir, 'start.json'), dict(head, state='STARTING'))
    jobs = {}
    for c in PINS['cases']:
        d = case_dir(root, c)
        exclusive_json(os.path.join(d, 'submission.claim.json'), dict(head, case=c))
        argv = ['sbatch', '--parsable', '--no-requeue', '--partition=' + e['partition'], '--qos=' + e['qos'],
                '--nodes=1', '--ntasks=%d' % e['np'], '--cpus-per-task=1', '--time=' + e['time'], '--job-name=' + c,
                '--output=' + d + '/logs/%x_%j.out', '--error=' + d + '/logs/%x_%j.err', '--chdir=' + d,
                '--export=ALL', d + '/run.sbatch', rt['D3_LMP'][0], rt['D3_MPIRUN'][0]]
        rc, out, err = run(argv, env=restricted_env(), timeout=60)
        ok = rc == 0 and re.fullmatch(r'[1-9][0-9]*(;[A-Za-z0-9_.-]+)?\n?', out) is not None
        jid = out.strip().split(';')[0] if ok else None
        receipt = dict(case=c, argv=argv, returncode=rc, stdout=out, stderr=err, job_id=jid,
                       state='SUBMITTED' if ok else 'AMBIGUOUS_OR_FAILED_HOLD', time_utc=stamp())
        exclusive_json(os.path.join(d, 'submission.receipt.json'), receipt)
        if not ok:
            exclusive_json(os.path.join(rec_dir, 'start_result.json'), dict(state='HOLD', jobs=jobs, failed=c))
            say('START HOLD: %s sbatch failed or ambiguous (rc %s) — never retried · check squeue by hand · %s' % (c, rc, err.strip()))
            return 2
        jobs[c] = jid
        say('SUBMITTED %s job %s' % (c, jid))
    exclusive_json(os.path.join(rec_dir, 'start_result.json'), dict(state='SUBMITTED', jobs=jobs))
    say('START DONE (%s) · watch: watch -n 30 python3 -I -B ~/d3_r1b3.py status' % ', '.join('%s=%s' % kv for kv in jobs.items()))
    return 0


# ------------------------------------------------------------------ 잡 안 (러너가 부른다)
def cmd_jobstart(case, lmp, mpirun):
    e = PINS['expect']
    need(case in PINS['cases'], 'unknown case')
    env = os.environ
    need(env.get('SLURM_JOB_ID', '').isdigit(), 'not a Slurm job')
    for k, v in (('SLURM_NTASKS', str(e['np'])), ('SLURM_JOB_PARTITION', e['partition']), ('SLURM_JOB_QOS', e['qos']),
                 ('SLURM_CPUS_PER_TASK', '1'), ('SLURM_JOB_NUM_NODES', '1')):
        need(env.get(k) == v, 'allocation %s=%s (want %s)' % (k, env.get(k), v))
    need(not any(k.startswith(('SLURM_ARRAY_', 'SLURM_HET_')) for k in env), 'array/heterogeneous allocation')
    root = root_dir()
    d = case_dir(root, case)
    need(os.path.realpath(os.getcwd()) == os.path.realpath(d), 'job cwd is not the case folder')
    claim = read_json(os.path.join(d, 'submission.claim.json'))
    me = sha256_file(os.path.abspath(__file__))
    need(claim.get('executor_sha256') == me, 'executor changed since start')
    bad = verify_files(root, only=['cases/' + case + '/'])
    need(not bad, 'case files drift: ' + '; '.join(bad))
    for n in OUTPUT_NAMES[:7]:
        need(not os.path.lexists(os.path.join(d, n)), 'not fresh: ' + n)
    shas = {}
    for name, p, want in (('lmp', lmp, PINS['runtime']['binary_sha256']), ('mpirun', mpirun, PINS['runtime']['mpi_sha256'])):
        need(os.path.isabs(p) and os.path.isfile(os.path.realpath(p)), name + ' path')
        shas[name] = sha256_file(os.path.realpath(p))
        need(shas[name] == want and shas[name] == claim.get(name + '_sha256'), name + ' sha256 differs')
    argv = [mpirun, '--oversubscribe', '--bind-to', 'none', '-np', str(e['np']), lmp, '-in', 'in.mixer']
    exclusive_json(os.path.join(d, 'job_start.json'), dict(job_id=env['SLURM_JOB_ID'], case=case, argv=argv,
                   start_unix=time.time(), executor_sha256=me, lmp_sha256=shas['lmp'], mpirun_sha256=shas['mpirun']))
    return 0


def cmd_jobend(case, rc):
    need(case in PINS['cases'], 'unknown case')
    d = case_dir(root_dir(), case)
    code = int(rc)
    exclusive_json(os.path.join(d, 'job_end.json'), dict(job_id=os.environ.get('SLURM_JOB_ID'), case=case,
                   returncode=code, end_unix=time.time(), state='EXITED_OK' if code == 0 else 'EXITED_NONZERO'))
    return 0


# ------------------------------------------------------------------ 읽기 (status · endcheck)
def log_scan(path):
    out = dict(last_step=None, loop_time=0, error_lines=0, first_atoms=None, last_atoms=None, last_row=None)
    if not os.path.isfile(path):
        return out
    active = False
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            c = line.split()
            if line.startswith('ERROR'):
                out['error_lines'] += 1
            if c[:2] == ['Step', 'Atoms']:
                active = True
                continue
            if line.startswith('Loop time'):
                out['loop_time'] += 1
                active = False
                continue
            if active and len(c) == 5 and c[0].isdigit() and c[1].isdigit():
                out['last_step'] = int(c[0])
                out['last_atoms'] = int(c[1])
                out['last_row'] = line.strip()
                if out['first_atoms'] is None:
                    out['first_atoms'] = int(c[1])
    return out


def post_names(d):
    p = os.path.join(d, 'post')
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


def expected_frames():
    e = PINS['expect']
    return sorted('mix_%d.liggghts' % (i * e['dump_every']) for i in range(1, e['n_frames'] + 1))


def latest_restart(d):
    p = os.path.join(d, 'restart')
    if not os.path.isdir(p):
        return None
    names = [n for n in os.listdir(p) if os.path.isfile(os.path.join(p, n))]
    if not names:
        return None
    n = max(names, key=lambda x: os.path.getmtime(os.path.join(p, x)))
    st = os.stat(os.path.join(p, n))
    return dict(name=n, bytes=st.st_size, mtime_utc=time.strftime('%m-%d %H:%M', time.gmtime(st.st_mtime)))


def job_id(d):
    p = os.path.join(d, 'submission.receipt.json')
    return read_json(p).get('job_id') if os.path.isfile(p) else None


def cmd_status():
    root = root_dir()
    say('== status %s · %s UTC (읽기 전용)' % (PINS['name'], time.strftime('%m-%d %H:%M', time.gmtime())))
    for c in PINS['cases']:
        d = case_dir(root, c)
        jid = job_id(d)
        q = 'not submitted'
        if jid:
            rc, out, _ = run(['squeue', '-h', '-j', jid, '-o', '%T|%M|%l'])
            q = ('queue ' + out.strip()) if (rc == 0 and out.strip()) else 'not in queue (ended or unknown)'
        lg = log_scan(os.path.join(d, 'log.liggghts'))
        n = len([x for x in post_names(d) if x.startswith('mix_')])
        rs = latest_restart(d)
        say('%s job %s · %s · step %s/%d · loop %d/%d · post %d/%d · restart %s' % (
            c, jid, q, lg['last_step'], PINS['expect']['end_step'], lg['loop_time'], PINS['expect']['n_runs'], n,
            PINS['expect']['n_frames'], ('%s %d B %s' % (rs['name'], rs['bytes'], rs['mtime_utc'])) if rs else '-'))
    return 0


def parse_sacct(text, jid):
    rows = [l.split('|') for l in text.splitlines() if l.split('|')[0] == jid]
    if not len(rows) == 1 or len(rows[0]) < 4:
        return None
    r = rows[0]
    return dict(state=r[1].split()[0].rstrip('+') if r[1].split() else '', exit_code=r[2], elapsed=r[3], raw='|'.join(r))


def arm_verdict(root, c):
    e = PINS['expect']
    d = case_dir(root, c)
    jid = job_id(d)
    rec = dict(case=c, job_id=jid, verdict='NOT_TERMINAL', reasons=[], sacct_raw='')
    if not jid:
        rec['reasons'].append('not submitted')
        return rec
    rc, out, err = run(['sacct', '-n', '-P', '-j', jid, '--format=JobIDRaw,State,ExitCode,Elapsed,Start,End'])
    rec['sacct_raw'] = out
    s = parse_sacct(out, jid) if rc == 0 else None
    if s is None or s['state'] in ACTIVE or s['state'] not in TERMINAL:
        rec['reasons'].append('scheduler state %s' % (s['state'] if s else 'unknown'))
        return rec
    r = rec['reasons']
    if s['state'] == 'TIMEOUT':
        r.append('TIMEOUT — 72 h 넘김 = 기술 결측')
    elif not s['state'] == 'COMPLETED':
        r.append('state ' + s['state'])
    if not s['exit_code'] == '0:0':
        r.append('exit_code ' + s['exit_code'])
    try:
        el = wall_seconds(s['elapsed'])
        if el is not None and el > e['time_seconds']:
            r.append('elapsed %s > 72 h' % s['elapsed'])
    except Hold:
        r.append('elapsed unparsed ' + s['elapsed'])
    end = os.path.join(d, 'job_end.json')
    if not os.path.isfile(end):
        r.append('job_end.json missing')
    else:
        je = read_json(end)
        if not (je.get('job_id') == jid and je.get('returncode') == 0):
            r.append('job_end returncode %s' % je.get('returncode'))
    lg = log_scan(os.path.join(d, 'log.liggghts'))
    if not lg['last_step'] == e['end_step']:
        r.append('end_step %s/%d' % (lg['last_step'], e['end_step']))
    if not lg['loop_time'] == e['n_runs']:
        r.append('loop_time %d/%d' % (lg['loop_time'], e['n_runs']))
    names = [x for x in post_names(d)]
    if not names == expected_frames():
        r.append('frames %d/%d (exact names)' % (len([x for x in names if x in set(expected_frames())]), e['n_frames']))
    rec.update(state=s['state'], exit_code=s['exit_code'], elapsed=s['elapsed'],
               info=dict(error_lines=lg['error_lines'], first_atoms=lg['first_atoms'], last_atoms=lg['last_atoms'],
                         restart_latest=latest_restart(d)))
    rec['verdict'] = 'TECH_COMPLETE' if not r else 'TECH_MISSING'
    return rec


def evaluate(root):
    arms = {c: arm_verdict(root, c) for c in PINS['cases']}
    v = [a['verdict'] for a in arms.values()]
    if all(x == 'TECH_COMPLETE' for x in v):
        pair = 'TECH_COMPLETE'
    elif any(x == 'NOT_TERMINAL' for x in v):
        pair = 'NOT_TERMINAL'
    else:
        pair = 'TECH_MISSING'
    return arms, pair


def cmd_endcheck():
    root = root_dir()
    say('== endcheck %s · %s' % (PINS['name'], ' · '.join(PINS['labels'])))
    arms, pair = evaluate(root)
    for c, a in arms.items():
        say('ARM %s %s job %s %s' % (c, a['verdict'], a['job_id'], ('· ' + '; '.join(a['reasons'])) if a['reasons'] else ''))
    tail = {'TECH_COMPLETE': '두 팔 기술 완주 · 판독 = G4 관측기 따로 (이 묶음은 계산하지 않는다)',
            'NOT_TERMINAL': '아직 안 끝남 · 기다린다 (취소 · 재제출 안 함)',
            'TECH_MISSING': '기술 결측 팔 있음 · 재개 없음 · 자동 재제출 없음 · 다음 = 1저자 · 세션 결정'}[pair]
    say('PAIR %s — %s' % (pair, tail))
    if os.path.isdir(os.path.join(root, 'receipts')):
        exclusive_json(os.path.join(root, 'receipts', 'endcheck_%s.json' % stamp()), dict(arms=arms, pair=pair, labels=PINS['labels']))
    return 3 if pair == 'NOT_TERMINAL' else 0


# ------------------------------------------------------------------ 회수 (작은 글 · 덤프 · restart 는 서버에)
def copy_capped(src, dst, notes):
    size = os.path.getsize(src)
    with open(src, 'rb') as f:
        if size > TEXT_CAP:
            f.seek(size - TEXT_CAP)
            notes.append('%s cut to last %d B of %d B' % (os.path.basename(dst), TEXT_CAP, size))
        data = f.read()
    with open(dst, 'xb') as g:
        g.write(data)


def manifest_tsv(folder, dst):
    rows = ['name\tbytes\tsha256']
    if os.path.isdir(folder):
        for n in sorted(os.listdir(folder)):
            p = os.path.join(folder, n)
            if os.path.isfile(p) and not os.path.islink(p):
                rows.append('%s\t%d\t%s' % (n, os.path.getsize(p), sha256_file(p)))
    with open(dst, 'x', encoding='utf-8') as f:
        f.write('\n'.join(rows) + '\n')


def cmd_collect():
    root = root_dir()
    ret = os.path.join(root, 'returns')
    folder = os.path.join(ret, 'd3_r1b3_return')
    tgz = folder + '.tar.gz'
    if os.path.lexists(folder) or os.path.lexists(tgz):
        say('COLLECT REFUSED: return bundle already exists (no overwrite) — ' + tgz)
        return 2
    arms, pair = evaluate(root)
    if pair == 'NOT_TERMINAL':
        say('COLLECT REFUSED: not terminal yet (%s)' % ', '.join('%s=%s' % (c, a['verdict']) for c, a in arms.items()))
        return 3
    os.makedirs(ret, exist_ok=True)
    os.mkdir(folder)
    notes = []
    for c, a in arms.items():
        d, out = case_dir(root, c), os.path.join(folder, c)
        os.mkdir(out)
        for n in ('log.liggghts', 'job_start.json', 'job_end.json', 'submission.claim.json', 'submission.receipt.json',
                  'simulator.stdout', 'simulator.stderr'):
            p = os.path.join(d, n)
            if os.path.isfile(p) and not os.path.islink(p):
                copy_capped(p, os.path.join(out, n), notes)
        logs = os.path.join(d, 'logs')
        for n in sorted(os.listdir(logs)) if os.path.isdir(logs) else []:
            p = os.path.join(logs, n)
            if os.path.isfile(p) and not os.path.islink(p):
                copy_capped(p, os.path.join(out, 'slurm_' + n), notes)
        with open(os.path.join(out, 'sacct.txt'), 'x', encoding='utf-8') as f:
            f.write(a.get('sacct_raw', ''))
        manifest_tsv(os.path.join(d, 'post'), os.path.join(out, 'post_manifest.tsv'))
        manifest_tsv(os.path.join(d, 'restart'), os.path.join(out, 'restart_manifest.tsv'))
    with open(os.path.join(folder, 'endcheck.json'), 'x', encoding='utf-8') as f:
        json.dump(dict(arms=arms, pair=pair), f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    words = {k: v for k, v in (('home', home()), ('user', os.environ.get('USER', '')), ('host', socket.gethostname())) if len(v) >= 3}
    hyg = {}
    for base, _, files in os.walk(folder):
        for n in files:
            p = os.path.join(base, n)
            text = open(p, 'rb').read().decode('utf-8', 'replace')
            hits = {k: text.count(v) for k, v in words.items() if text.count(v)}
            if hits:
                hyg[os.path.relpath(p, folder)] = hits
    me = os.path.abspath(__file__)
    files = []
    for base, _, fs in os.walk(folder):
        files += [os.path.relpath(os.path.join(base, n), folder) for n in fs]
    files = sorted(files + ['hygiene.json', 'return.json'])
    with open(os.path.join(folder, 'hygiene.json'), 'x', encoding='utf-8') as f:
        json.dump(dict(note='counts of home path / user name / host name per file — redact before any repo intake',
                       files=hyg), f, indent=1, sort_keys=True)
        f.write('\n')
    summary = dict(schema='mixer_d3_r1b3_return/1', labels=PINS['labels'], name=PINS['name'], map_id=PINS['map_id'],
                   pack_sha256=PINS['pack_sha256'], executor_sha256=sha256_file(me), registration=PINS['registration'],
                   pair=pair, arms={c: dict(job_id=a['job_id'], verdict=a['verdict'], reasons=a['reasons']) for c, a in arms.items()},
                   notes=notes + ['post dumps and restart files stay on the server (manifests only)',
                                  'no readout and no map value is computed here (G4 observer · after the run)'],
                   files=files, time_utc=stamp(), test_bundle=PINS.get('test_bundle', False))
    with open(os.path.join(folder, 'return.json'), 'x', encoding='utf-8') as f:
        json.dump(summary, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(folder, 'SHA256SUMS'), 'x', encoding='utf-8') as f:
        for rel in files:
            f.write('%s  %s\n' % (sha256_file(os.path.join(folder, rel)), rel))
    with tarfile.open(tgz, 'x:gz') as t:
        for rel in sorted(files + ['SHA256SUMS']):
            info = t.gettarinfo(os.path.join(folder, rel), arcname='d3_r1b3_return/' + rel)
            info.uid = info.gid = 0
            info.uname = info.gname = ''
            info.mode = 0o644
            with open(os.path.join(folder, rel), 'rb') as f:
                t.addfile(info, f)
    h = sha256_file(tgz)
    with open(tgz + '.sha256', 'x', encoding='utf-8') as f:
        f.write('%s  %s\n' % (h, os.path.basename(tgz)))
    say('RETURN %s sha256 %s · pair %s · hygiene files %d' % (tgz, h, pair, len(hyg)))
    return 0


COMMANDS = dict(unpack=cmd_unpack, check=cmd_check, start=cmd_start, status=cmd_status, endcheck=cmd_endcheck,
                collect=cmd_collect)


def main(argv):
    if len(argv) >= 2 and argv[1] == '_jobstart' and len(argv) == 5:
        return cmd_jobstart(argv[2], argv[3], argv[4])
    if len(argv) >= 2 and argv[1] == '_jobend' and len(argv) == 4:
        return cmd_jobend(argv[2], argv[3])
    if len(argv) == 2 and argv[1] in COMMANDS:
        return COMMANDS[argv[1]]()
    say('usage: python3 -I -B ~/d3_r1b3.py {unpack|check|start|status|endcheck|collect}')
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except Hold as exc:
        say('HOLD ' + str(exc))
        sys.exit(2)
