#!/usr/bin/env python3
"""믹서 런 재개 — 죽은 런의 `in.mixer` 를 체크포인트에서 잇는 `in.resume` 으로 바꾼다.

사용:
  python3 scripts/make_mixer_resume.py <run_dir>                 # in.resume · 영수증 · 보존 (띄우지는 않는다)
  python3 scripts/make_mixer_resume.py <run_dir> --smoke-steps 5000   # 시험용 — 체크포인트 + 5000 스텝에서 멈춘다
  python3 scripts/make_mixer_resume.py <copy_dir> --smoke-steps 5000 --progress-dump <run_dir>/post_pre_resume_<ckpt>/mix_<step>.liggghts
                                                                 # 시험 폴더 (post/ 가 비었고 로그가 늦게 끝난 사본) 에 진행 증거를 준다
  python3 scripts/make_mixer_resume.py --selftest

★ 왜 (2026-09-26): WSL 이 죽었다 다시 뜨면서 층상 캠페인 L 10 런이 53–61 % 에서 한꺼번에 끊겼다.
  `run_all.sh` 의 `FORCE=1` 은 **처음부터** 다시 돌려 로그·덤프를 덮는다 (런당 4 일 넘게 손실).  덱이
  `restart N restart/a.bin restart/b.bin` 로 체크포인트를 번갈아 남기므로 거기서 잇는다.

규칙
  ① 체크포인트 — 진행 step L, 간격 N, thermo 간격 T:  ckpt = ⌊L/N⌋·N.
     L < ckpt + T 이면 (체크포인트를 쓰다 죽었을 수 있다) 하나 앞 (ckpt − N) 을 쓴다.
     L = max(로그의 마지막 thermo step, post/ 에서 끝까지 쓰인 마지막 덤프 mix_<step>.liggghts 의 step).
     ★ 왜 덤프도 (2026-12-08): ibb 의 B2 세 팔이 TIMEOUT 으로 죽으면서 log.liggghts 의 버퍼에 남은 thermo 줄이 날아가
       세 로그가 모두 6,830,000 에서 끝났는데 덤프는 7,056,864 · 7,320,672 · 6,924,960 까지 있었다 (CLAUDE.md 재개
       체크리스트 ① — 진행은 restart · 덤프로 본다).  로그가 끝까지 있으면 (끊긴 step 까지 thermo 줄이 다 있으면) 결과는
       옛 규칙 (로그만) 과 같다 — T 가 N 을 나누면 (지금 덱 전부: 5,000 | 200,000) 덤프는 마지막 thermo 줄보다 T 미만
       늦을 뿐이라 그 사이에 체크포인트가 없다 (selftest 가 B2 간격으로 끊긴 step 6,000+ 곳을 대조).  덤프가 끝까지
       쓰였다 = 머리 9 줄 + 원자 줄 정확히 N 개 + 마지막 개행 + 파일 안 step = 이름 step.  덜 쓰인 늦은 덤프는 건너뛰고
       영수증에 적는다.  시험 폴더처럼 post/ 가 빈 사본에는 --progress-dump 로 원 폴더의 그 덤프를 준다.
     파일 = a/b 중 mtime 이 최신인 것이 ckpt, 다른 것이 ckpt − N (하나 앞을 쓰면 거꾸로).
     머리 대조 — 두 파일의 머리 (LIGGGHTS-PUBLIC 3.x write_restart.cpp header(): 플래그 int32 · 값, 매직 없음) 를 읽을 수
       있으면 고른 파일의 step = ckpt, 다른 파일 = ckpt ∓ N 이어야 한다 — 아니면 멈춘다.  못 읽으면 (형식이 다르면) 대조하지
       않고 영수증에 None 으로 적는다 → 덱이 `read_restart` 직후 `RESUME_STEP` 을 찍고, 스모크가 그것을 대조한다.
  ② 덱 — 원 덱의 줄을 **그대로** 쓰고 다음만 바꾼다:
       `create_box` (+ 그 region) → `read_restart restart/<file>` + `RESUME_STEP` print
       삭제: particletemplate · particledistribution · insert/* 와 그 region · 그 unfix · write_restart · shell mkdir ·
             마지막이 아닌 run
       마지막 run → `run <원 덱 run 합> upto`  (스모크: `run <ckpt + smoke> upto`)
  ③ 보존 — 쓰는 체크포인트를 `restart/resume_from_<ckpt>.bin` 으로 복사하고, ckpt 보다 뒤의 덤프는 지우지 않고
     `post_pre_resume_<ckpt>/` 로 옮긴다 (재개 뒤 같은 step 덤프와 `cmp` 하면 재개가 비트 단위로 같은지 공짜로 안다).
     같은 ckpt 로 두 번 잇게 되면 (재개한 런이 다음 체크포인트 전에 또 죽음) `…_2/` 처럼 새 폴더 — 먼저 옮긴 것을 덮지 않는다.
  ④ 거부 — ckpt 가 회전 시작보다 앞이면 (정착 중 죽음) 이 도구로 잇지 않는다.
"""
import argparse
import json
import math
import os
import re
import shutil
import struct
import sys

THERMO_RE = re.compile(r'^ +(\d+) +\d+ ')
DUMP_RE = re.compile(r'^mix_(\d+)\.liggghts$')
#: write_restart.cpp header() 의 enum 순서 (LIGGGHTS-PUBLIC 3.x · 공개 소스 3d5c00f ·
#: docs/reviews/codex_kg50_decks_review_20261026/evidence/kg50_restart/upstream_src_write_restart.cpp) — NATOMS 까지
_RESTART_FLAGS = ('VERSION', 'SMALLINT', 'TAGINT', 'BIGINT', 'UNITS', 'NTIMESTEP', 'DIMENSION', 'NPROCS',
                  'PROCGRID_0', 'PROCGRID_1', 'PROCGRID_2', 'NEWTON_PAIR', 'NEWTON_BOND', 'XPERIODIC', 'YPERIODIC',
                  'ZPERIODIC', 'BOUNDARY_00', 'BOUNDARY_01', 'BOUNDARY_10', 'BOUNDARY_11', 'BOUNDARY_20', 'BOUNDARY_21',
                  'ATOM_STYLE', 'NATOMS')


def logical_commands(text):
    """덱을 논리 명령 단위로 묶는다 — `&` 로 끝나는 줄은 다음 줄과 한 명령.  반환: [(first_line_idx, [lines])]"""
    lines = text.split('\n')
    out, i = [], 0
    while i < len(lines):
        start, block = i, [lines[i]]
        while block[-1].rstrip().endswith('&') and i + 1 < len(lines):
            i += 1
            block.append(lines[i])
        out.append((start, block))
        i += 1
    return out


def _tokens(block):
    s = ' '.join(l.rstrip().rstrip('&') for l in block)
    s = s.split('#', 1)[0]
    return s.split()


def transform(deck_text, ckpt_file, ckpt_step, smoke_steps=None):
    """원 덱 → 재개 덱.  반환 (text, info)."""
    cmds = logical_commands(deck_text)
    toks = [_tokens(b) for _, b in cmds]
    runs = [k for k, t in enumerate(toks) if t[:1] == ['run']]
    if not runs:
        raise SystemExit('⛔ 덱에 run 이 없다')
    run_total = sum(int(toks[k][1]) for k in runs)
    rot_start = run_total - int(toks[runs[-1]][1])
    cb = [k for k, t in enumerate(toks) if t[:1] == ['create_box']]
    if len(cb) != 1:
        raise SystemExit(f'⛔ create_box 가 {len(cb)} 개 — 덱 형식이 예상과 다르다')
    box_region = toks[cb[0]][2]
    drop_fix_ids, drop_regions = set(), {box_region}
    for t in toks:
        if t[:1] == ['fix'] and len(t) >= 4 and (t[3].startswith('particletemplate/')
                                                 or t[3].startswith('particledistribution/')
                                                 or t[3].startswith('insert/')):
            drop_fix_ids.add(t[1])
            if t[3].startswith('insert/') and 'region' in t:
                drop_regions.add(t[t.index('region') + 1])
    target = (ckpt_step + smoke_steps) if smoke_steps else run_total
    out, dropped = [], []
    header = [f'# ⚠ 재개 덱 — scripts/make_mixer_resume.py 가 in.mixer 에서 만들었다 (손으로 고치지 말 것)',
              f'#   체크포인트 {ckpt_file} · 기대 step {ckpt_step:,} · 목표 step {target:,}'
              + (f' (스모크 {smoke_steps:,} 스텝)' if smoke_steps else f' (원 덱 run 합)'),
              '#   원 덱과 다른 곳: create_box → read_restart · 삽입·정착·write_restart·shell mkdir·앞쪽 run 삭제 · 마지막 run → upto']
    for k, (_, block) in enumerate(cmds):
        t = toks[k]
        kw = t[0] if t else ''
        drop = False
        if kw == 'region' and len(t) > 1 and t[1] in drop_regions:
            drop = True
        elif kw == 'fix' and len(t) > 1 and t[1] in drop_fix_ids:
            drop = True
        elif kw == 'unfix' and len(t) > 1 and t[1] in drop_fix_ids:
            drop = True
        elif kw == 'write_restart':
            drop = True
        elif kw == 'shell' and t[1:2] == ['mkdir']:
            drop = True
        elif kw == 'run' and k != runs[-1]:
            drop = True
        if kw == 'create_box':
            out += [f'read_restart    {ckpt_file}',
                    'variable        resume_step equal step',
                    'print           "RESUME_STEP ${resume_step}"']
            dropped.append(' '.join(t))
            continue
        if kw == 'run' and k == runs[-1]:
            out.append(f'run {target} upto')
            dropped.append(' '.join(t))
            continue
        if drop:
            dropped.append(' '.join(t))
            continue
        out.extend(block)
    text = '\n'.join(header + out)
    if not text.endswith('\n'):
        text += '\n'
    return text, {'run_total': run_total, 'rotation_start': rot_start, 'target': target,
                  'dropped': dropped, 'dropped_fix_ids': sorted(drop_fix_ids),
                  'dropped_regions': sorted(drop_regions)}


def deck_params(deck_text):
    toks = [_tokens(b) for _, b in logical_commands(deck_text)]
    rs = [t for t in toks if t[:1] == ['restart'] and len(t) >= 4]
    th = [t for t in toks if t[:1] == ['thermo'] and len(t) == 2]
    if len(rs) != 1 or len(th) != 1:
        raise SystemExit('⛔ restart N a b / thermo N 줄이 하나씩이 아니다')
    return int(rs[0][1]), rs[0][2], rs[0][3], int(th[0][1])


def choose_checkpoint(last_step, every, thermo_every, rot_start):
    """반환 (ckpt_step, which) — which = 'newest' | 'older'."""
    ckpt = (last_step // every) * every
    which = 'newest'
    if last_step < ckpt + thermo_every:
        ckpt -= every
        which = 'older'
    if ckpt < rot_start:
        raise SystemExit(f'⛔ 체크포인트 step {ckpt:,} 가 회전 시작 {rot_start:,} 보다 앞이다 — 정착 중 죽은 런은 이 도구로 잇지 않는다')
    return ckpt, which


def last_thermo_step(log_text):
    last = None
    for ln in log_text.split('\n'):
        m = THERMO_RE.match(ln)
        if m:
            last = int(m.group(1))
    return last


def dump_complete(path):
    """LIGGGHTS custom 덤프 mix_<step>.liggghts 가 끝까지 쓰였나 → (step, 원자 수) · 아니면 None.
    머리 9 줄 (ITEM: TIMESTEP · step · ITEM: NUMBER OF ATOMS · N · ITEM: BOX BOUNDS … · 상자 3 줄 · ITEM: ATOMS …) +
    원자 줄 정확히 N 개 (첫 줄 · 끝 줄의 열 수 = ATOMS 머리) · 마지막 개행 · 파일 안 step = 이름의 step."""
    m = DUMP_RE.match(os.path.basename(path))
    if not m:
        return None
    try:
        with open(path, 'rb') as f:
            data = f.read()
    except OSError:
        return None
    if not data.endswith(b'\n'):
        return None
    lines = data[:-1].split(b'\n')
    if len(lines) < 9 or lines[0].strip() != b'ITEM: TIMESTEP' or lines[2].strip() != b'ITEM: NUMBER OF ATOMS':
        return None
    if not lines[4].startswith(b'ITEM: BOX BOUNDS') or not lines[8].startswith(b'ITEM: ATOMS'):
        return None
    try:
        step, n = int(lines[1]), int(lines[3])
    except ValueError:
        return None
    ncol = len(lines[8].split()) - 2
    body = lines[9:]
    if step != int(m.group(1)) or n < 0 or ncol < 1 or len(body) != n:
        return None
    if n and not (len(body[0].split()) == ncol and len(body[-1].split()) == ncol):
        return None
    return step, n


def dump_header(path):
    """덤프 머리 네 줄만 → (step, 원자 수) · 못 읽으면 None (끝까지 쓰였는지는 보지 않는다)."""
    try:
        with open(path, 'rb') as f:
            head = [f.readline() for _ in range(4)]
        if head[0].strip() != b'ITEM: TIMESTEP' or head[2].strip() != b'ITEM: NUMBER OF ATOMS':
            return None
        return int(head[1]), int(head[3])
    except (OSError, ValueError):
        return None


def last_complete_dump(paths, max_check=5):
    """덤프 경로들 (이름 mix_<step>.liggghts) 가운데 끝까지 쓰인 가장 늦은 것 →
    dict(step, file, natoms, incomplete=[그보다 늦은 덜 쓰인 이름 …]) · 이름 맞는 파일이 없으면 None.
    늦은 것부터 max_check 장까지만 연다 (끊긴 런은 맨 끝 한 장만 덜 쓰일 수 있다).  그 안에 온전한 것이 없으면 step None."""
    cands = []
    for q in paths:
        m = DUMP_RE.match(os.path.basename(q))
        if m:
            cands.append((int(m.group(1)), q))
    if not cands:
        return None
    cands.sort(reverse=True)
    bad = []
    for step, q in cands[:max_check]:
        got = dump_complete(q)
        if got is not None:
            return dict(step=step, file=q, natoms=got[1], incomplete=bad)
        bad.append(os.path.basename(q))
    return dict(step=None, file=None, natoms=None, incomplete=bad)


def progress_step(log_step, dump_step):
    """진행 step L = max(로그 마지막 thermo, 끝까지 쓰인 마지막 덤프) → (L, 'log' | 'dump') · 둘 다 없으면 (None, None)."""
    if dump_step is not None and (log_step is None or dump_step > log_step):
        return dump_step, 'dump'
    if log_step is not None:
        return log_step, 'log'
    return None, None


def restart_header(path, nbytes=4096):
    """LIGGGHTS-PUBLIC 3.x restart 머리 → dict(step, natoms, version, units, nprocs, atom_style).

    write_restart.cpp header(): 매직 없이 처음부터 (플래그 int32 · 값 · little-endian) — VERSION (int n + 문자 n 개 · NUL) ·
    SMALLINT · TAGINT · BIGINT (크기 int) · UNITS (문자열) · NTIMESTEP (bigint) · DIMENSION · NPROCS … (scripts/mixer_exact_frames.py
    restart_header 와 같은 규칙 — scripts/test_mixer_b2_resume.py U7 이 같은 값인지 본다).  어긋나면 ValueError — step 을 추정하지 않는다.
    natoms = 그 뒤 PROCGRID … BOUNDARY (int) · ATOM_STYLE (문자열) 바로 다음이 NATOMS 일 때만 (hybrid 이거나 atom style 설정이
    끼거나 플래그가 다르면 None — 오류 아님)."""
    with open(path, 'rb') as f:
        buf = f.read(nbytes)
    pos = [0]

    def take(n):
        if n < 0 or pos[0] + n > len(buf):
            raise ValueError(f'머리가 짧다 ({len(buf)} B) — LIGGGHTS 3.x restart 머리가 아니다')
        b = buf[pos[0]:pos[0] + n]
        pos[0] += n
        return b

    def i32():
        return struct.unpack('<i', take(4))[0]

    def flag(k):
        f_ = i32()
        if f_ != k:
            raise ValueError(f'머리 플래그 {f_} ≠ {k} ({_RESTART_FLAGS[k]}) — LIGGGHTS 3.x restart 머리가 아니다')

    def text():
        n = i32()
        if not 0 < n <= 1024:
            raise ValueError(f'머리 문자열 길이 {n} — LIGGGHTS 3.x restart 머리가 아니다')
        b = take(n)
        if b[-1:] != b'\0':
            raise ValueError('머리 문자열이 NUL 로 끝나지 않는다')
        return b[:-1].decode('ascii', errors='replace')

    flag(0)
    version = text()
    flag(1)
    i32()
    flag(2)
    i32()
    flag(3)
    bigint = i32()
    if bigint not in (4, 8):
        raise ValueError(f'머리 bigint 크기 {bigint}')
    flag(4)
    units = text()
    flag(5)
    step = struct.unpack('<q' if bigint == 8 else '<i', take(bigint))[0]
    flag(6)
    dim = i32()
    flag(7)
    nprocs = i32()
    if step < 0 or dim not in (2, 3) or nprocs < 1:
        raise ValueError(f'머리 값이 이상하다 (step {step} · dimension {dim} · nprocs {nprocs})')
    natoms, style = None, None
    try:
        for k in range(8, 22):
            flag(k)
            i32()
        flag(22)
        style = text()
        if style != 'hybrid':
            flag(23)
            v = struct.unpack('<q' if bigint == 8 else '<i', take(bigint))[0]
            natoms = int(v) if v >= 0 else None
    except ValueError:
        natoms = None
    return dict(step=int(step), natoms=natoms, version=version, units=units, nprocs=int(nprocs), atom_style=style)


def _rel(path, run_dir):
    """경로 → 런 폴더 안이면 상대 경로, 밖이면 절대 경로 (None 은 그대로)."""
    if path is None:
        return None
    ap, rd = os.path.abspath(path), os.path.abspath(run_dir)
    return os.path.relpath(ap, rd) if ap.startswith(rd + os.sep) else ap


def restart_headers(run_dir, files):
    """{파일: restart_header dict | None (못 읽음)}."""
    out = {}
    for f in files:
        try:
            out[f] = restart_header(os.path.join(run_dir, f))
        except (OSError, ValueError):
            out[f] = None
    return out


def header_problems(heads, chosen, other, ckpt, every, which):
    """머리 대조 → 어긋남 문장 목록.  고른 파일 = ckpt, 다른 파일 = ckpt − N (최신을 골랐을 때) 또는 ckpt + N (하나 앞).
    못 읽은 파일 (None) 은 대조하지 않는다."""
    want_other = ckpt - every if which == 'newest' else ckpt + every
    out = []
    hc, ho = heads.get(chosen), heads.get(other)
    if hc is not None and hc['step'] != ckpt:
        out.append(f'{chosen} 머리 step {hc["step"]:,} ≠ 고른 체크포인트 {ckpt:,}')
    if ho is not None and ho['step'] != want_other:
        out.append(f'{other} 머리 step {ho["step"]:,} ≠ {want_other:,} (번갈아 쓰는 다른 쪽)')
    return out


def prepare(run_dir, smoke_steps=None, move_dumps=True, progress_dump=None):
    deck_text = open(os.path.join(run_dir, 'in.mixer'), encoding='utf-8').read()
    every, fa, fb, thermo_every = deck_params(deck_text)
    last = last_thermo_step(open(os.path.join(run_dir, 'log.lmp'), encoding='utf-8', errors='replace').read())
    post = os.path.join(run_dir, 'post')
    paths = [os.path.join(post, f) for f in (sorted(os.listdir(post)) if os.path.isdir(post) else ()) if DUMP_RE.match(f)]
    if progress_dump is not None:
        if dump_complete(progress_dump) is None:
            raise SystemExit(f'⛔ --progress-dump {progress_dump} 이 끝까지 쓰인 mix_<step>.liggghts 덤프가 아니다')
        paths.append(os.path.abspath(progress_dump))
    ld = last_complete_dump(paths) or {}
    L, source = progress_step(last, ld.get('step'))
    if L is None:
        raise SystemExit(f'⛔ {run_dir}: log.lmp 에 thermo 줄이 없고 끝까지 쓰인 덤프도 없다')
    _, info0 = transform(deck_text, 'X', 0)
    ckpt, which = choose_checkpoint(L, every, thermo_every, info0['rotation_start'])
    pa, pb = (os.path.join(run_dir, f) for f in (fa, fb))
    for p in (pa, pb):
        if not os.path.isfile(p) or os.path.getsize(p) == 0:
            raise SystemExit(f'⛔ 체크포인트가 없거나 비었다: {p}')
    newest, older = (fa, fb) if os.path.getmtime(pa) >= os.path.getmtime(pb) else (fb, fa)
    chosen = newest if which == 'newest' else older
    sa, sb = os.path.getsize(pa), os.path.getsize(pb)
    if abs(sa - sb) > 0.2 * max(sa, sb):
        raise SystemExit(f'⛔ a/b 크기가 20 % 넘게 다르다 ({sa:,} vs {sb:,}) — 쓰다 잘린 파일일 수 있다.  손으로 확인할 것')
    heads = restart_headers(run_dir, (fa, fb))
    probs = header_problems(heads, chosen, fb if chosen == fa else fa, ckpt, every, which)
    if probs:
        raise SystemExit(f'⛔ restart 머리가 고른 체크포인트와 다르다 ({"; ".join(probs)}) — 진행 L {L:,} ({source}) · '
                         f'로그 · 덤프 · 두 파일을 손으로 확인할 것 (마지막 덤프 뒤에 쓰인 체크포인트일 수 있다)')
    text, info = transform(deck_text, chosen, ckpt, smoke_steps)
    receipt = {'run_dir': os.path.abspath(run_dir), 'last_logged_step': last,
               'last_complete_dump_step': ld.get('step'),
               'last_complete_dump_file': _rel(ld.get('file'), run_dir),
               'dumps_incomplete': ld.get('incomplete') or [], 'progress_step': L, 'progress_source': source,
               'progress_dump': os.path.abspath(progress_dump) if progress_dump is not None else None,
               'checkpoint_step': ckpt, 'checkpoint_file': chosen, 'checkpoint_choice': which,
               'restart_header_steps': {f: (h['step'] if h else None) for f, h in heads.items()},
               'restart_header_natoms': {f: (h['natoms'] if h else None) for f, h in heads.items()},
               'restart_every': every, 'thermo_every': thermo_every,
               **{k: info[k] for k in ('run_total', 'rotation_start', 'target')},
               'smoke_steps': smoke_steps, 'dropped_commands': info['dropped']}
    if not smoke_steps:
        backup = os.path.join(run_dir, os.path.dirname(chosen), f'resume_from_{ckpt}.bin')
        if not os.path.exists(backup):
            shutil.copy2(os.path.join(run_dir, chosen), backup)
        receipt['checkpoint_backup'] = os.path.relpath(backup, run_dir)
        moved = []
        dst = None
        if move_dumps and os.path.isdir(post):
            dst = os.path.join(run_dir, f'post_pre_resume_{ckpt}')
            n = 2
            while os.path.exists(dst):
                dst = os.path.join(run_dir, f'post_pre_resume_{ckpt}_{n}')
                n += 1
            for f in sorted(os.listdir(post)):
                m = DUMP_RE.match(f)
                if m and int(m.group(1)) > ckpt:
                    os.makedirs(dst, exist_ok=True)
                    shutil.move(os.path.join(post, f), os.path.join(dst, f))
                    moved.append(f)
        receipt['dumps_moved'] = moved
        receipt['dumps_moved_to'] = os.path.relpath(dst, run_dir) if moved else None
    name = 'in.resume' if not smoke_steps else 'in.smoke'
    open(os.path.join(run_dir, name), 'w', encoding='utf-8').write(text)
    rname = 'resume_receipt.json' if not smoke_steps else 'smoke_receipt.json'
    with open(os.path.join(run_dir, rname), 'w', encoding='utf-8') as fh:
        json.dump(receipt, fh, ensure_ascii=False, indent=1)
    return receipt


# ───────────────────────── selftest ─────────────────────────
def selftest():
    import importlib.util
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location('mmd', os.path.join(here, 'make_mixer_deck.py'))
    mmd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mmd)
    fails = []

    def chk(name, ok):
        print(('  ✓ ' if ok else '  ✗ ') + name)
        if not ok:
            fails.append(name)

    p = mmd.plan(8000)
    decks = {'LA (층상 삽입 둘)': mmd.deck(p, rpm=75, revolutions=8, arm='LA'),
             'E1 (삽입 하나)': mmd.deck(p, rpm=60, revolutions=5, arm='E1')}
    for label, dk in decks.items():
        toks = [_tokens(b) for _, b in logical_commands(dk)]
        runs = [int(t[1]) for t in toks if t[:1] == ['run']]
        rot = sum(runs) - runs[-1]
        out, info = transform(dk, 'restart/a.bin', rot + 400000)
        ot = [_tokens(b) for _, b in logical_commands(out)]
        kws = [t[0] for t in ot if t]
        print(f'── {label} ──')
        chk('read_restart 이 정확히 1 개 · create_box 0 개', kws.count('read_restart') == 1 and 'create_box' not in kws)
        chk('run 이 정확히 1 개이고 `run <원 run 합> upto`',
            [t for t in ot if t[:1] == ['run']] == [['run', str(sum(runs)), 'upto']])
        chk('삽입 · 템플릿 · 분포 fix 가 하나도 없다',
            not any(t[:1] == ['fix'] and len(t) > 3 and re.match(r'(insert|particletemplate|particledistribution)/', t[3])
                    for t in ot))
        chk('unfix · write_restart · shell mkdir 이 없다',
            not any(t[:1] in (['unfix'], ['write_restart']) or t[:2] == ['shell', 'mkdir'] for t in ot))
        chk('삽입 region 과 상자 region 이 없다', not any(t[:1] == ['region'] for t in ot))
        chk('read_restart 이 units 뒤 · 첫 fix 앞',
            kws.index('units') < kws.index('read_restart') < kws.index('fix'))
        chk('RESUME_STEP 을 찍는다 (read_restart 바로 뒤)',
            re.search(r'^read_restart .*\n^variable +resume_step equal step\n^print +"RESUME_STEP \$\{resume_step\}"$',
                      out, re.M) is not None)
        # 보존: 삭제 대상이 아닌 원 명령은 순서 그대로 한 글자도 안 바뀐다
        keep = []
        for (_, b), t in zip(logical_commands(dk), toks):
            kw = t[0] if t else ''
            if kw in ('create_box', 'run', 'unfix', 'write_restart') or t[:2] == ['shell', 'mkdir']:
                continue
            if kw == 'region':
                continue
            if kw == 'fix' and len(t) > 3 and re.match(r'(insert|particletemplate|particledistribution)/', t[3]):
                continue
            keep.append('\n'.join(b))
        body = [('\n'.join(b)) for _, b in logical_commands(out)][3:]
        body = [x for x in body if not x.startswith(('read_restart', 'variable        resume_step', 'print           "RESUME'))
                and not x.startswith('run ')]
        chk('나머지 명령은 순서 · 글자 그대로 (재료 · 접촉 · 메시 · 벽 · 적분 · 덤프 · restart · 회전)', body == keep)
        chk('회전 move/mesh 가 run 앞에 있다',
            max(i for i, t in enumerate(ot) if len(t) > 3 and t[3] == 'move/mesh')
            < max(i for i, t in enumerate(ot) if t[:1] == ['run']))
        chk('`restart N a b` 와 dump 가 남아 있다',
            any(t[:1] == ['restart'] for t in ot) and any(t[:1] == ['dump'] for t in ot))
        o2, i2 = transform(dk, 'restart/b.bin', rot + 400000, smoke_steps=5000)
        chk('스모크: `run <ckpt + 5000> upto`', f'run {rot + 400000 + 5000} upto' in o2)
        chk('& 이어진 줄이 반쯤 남지 않았다 (삭제 명령의 연속줄까지 같이 빠짐)',
            not any(ln.rstrip().endswith('&') and (j + 1 >= len(out.split('\n')) or not out.split('\n')[j + 1].strip())
                    for j, ln in enumerate(out.split('\n'))))

    print('── 체크포인트 선택 ──')
    chk('L 5,805,000 · N 200,000 · T 5,000 → 5,800,000 (최신)', choose_checkpoint(5_805_000, 200_000, 5_000, 385_337) == (5_800_000, 'newest'))
    chk('L 5,800,000 (체크포인트 step 에서 죽음) → 5,600,000 (하나 앞)', choose_checkpoint(5_800_000, 200_000, 5_000, 385_337) == (5_600_000, 'older'))
    try:
        choose_checkpoint(390_000, 200_000, 5_000, 385_337)
        chk('회전 시작 전 체크포인트는 거부', False)
    except SystemExit:
        chk('회전 시작 전 체크포인트는 거부', True)

    print('── 폴더 (보존 · 영수증) ──')
    with tempfile.TemporaryDirectory() as td:
        rd = os.path.join(td, 'LA_s1')
        os.makedirs(os.path.join(rd, 'restart'))
        os.makedirs(os.path.join(rd, 'post'))
        dk = decks['LA (층상 삽입 둘)']
        open(os.path.join(rd, 'in.mixer'), 'w', encoding='utf-8').write(dk)
        every, fa, fb, th = deck_params(dk)
        toks = [_tokens(b) for _, b in logical_commands(dk)]
        runs = [int(t[1]) for t in toks if t[:1] == ['run']]
        rot = sum(runs) - runs[-1]
        c = ((rot // every) + 3) * every
        with open(os.path.join(rd, 'log.lmp'), 'w') as fh:
            for s in range(c - 2 * th, c + 2 * th, th):
                fh.write(f'{s:>9d}   100000  1.0e-06  1.0e-07  2.7e-05\n')
        for f, age in ((fa, 100), (fb, 200)):
            pth = os.path.join(rd, f)
            open(pth, 'wb').write(b'x' * 1000)
            os.utime(pth, (1e9 + (1000 - age), 1e9 + (1000 - age)))
        for s in (c - 45333, c, c + 1000, c + 2000):
            open(os.path.join(rd, 'post', f'mix_{s}.liggghts'), 'w').write('x')
        r = prepare(rd)
        chk('최신 파일 (a) 을 고른다', r['checkpoint_file'] == fa and r['checkpoint_step'] == c)
        chk('사용 체크포인트를 복사 보존', os.path.exists(os.path.join(rd, 'restart', f'resume_from_{c}.bin')))
        chk('ckpt 보다 뒤 덤프만 post_pre_resume_<ckpt>/ 로 옮긴다 (지우지 않는다)',
            sorted(os.listdir(os.path.join(rd, f'post_pre_resume_{c}'))) == sorted([f'mix_{c + 1000}.liggghts', f'mix_{c + 2000}.liggghts'])
            and sorted(os.listdir(os.path.join(rd, 'post'))) == sorted([f'mix_{c - 45333}.liggghts', f'mix_{c}.liggghts']))
        chk('in.resume · resume_receipt.json 이 생긴다',
            os.path.exists(os.path.join(rd, 'in.resume')) and os.path.exists(os.path.join(rd, 'resume_receipt.json')))
        # 같은 ckpt 로 두 번째 재개 (다음 체크포인트 전에 또 죽음) — 먼저 옮긴 덤프를 덮지 않는다
        open(os.path.join(rd, 'post', f'mix_{c + 1000}.liggghts'), 'w').write('second')
        r2 = prepare(rd)
        chk('두 번째 재개는 새 폴더 (…_2) — 먼저 옮긴 덤프를 안 덮는다',
            r2['dumps_moved_to'] == f'post_pre_resume_{c}_2'
            and open(os.path.join(rd, f'post_pre_resume_{c}', f'mix_{c + 1000}.liggghts')).read() == 'x')
        # 변이: a 가 b 보다 훨씬 작다 (쓰다 잘림) → 거부
        open(os.path.join(rd, fa), 'wb').write(b'x' * 10)
        try:
            prepare(rd)
            chk('변이: 크기가 크게 다른 a/b 는 거부', False)
        except SystemExit:
            chk('변이: 크기가 크게 다른 a/b 는 거부', True)

    print('── 진행 step = max(로그 마지막 thermo, 끝까지 쓰인 마지막 덤프) ──')
    chk('(6,830,000 · 7,056,864) → 덤프 · (7,060,000 · 7,056,864) → 로그 · 한쪽만 있으면 그쪽 · 둘 다 없으면 None',
        progress_step(6_830_000, 7_056_864) == (7_056_864, 'dump') and progress_step(7_060_000, 7_056_864) == (7_060_000, 'log')
        and progress_step(None, 7_056_864) == (7_056_864, 'dump') and progress_step(6_830_000, None) == (6_830_000, 'log')
        and progress_step(None, None) == (None, None))
    kills = range(1_321_213, 7_716_595, 1_013)
    bad = [k for k in kills
           if choose_checkpoint(progress_step((k // 5_000) * 5_000, (k // 32_976) * 32_976)[0], 200_000, 5_000, 1_121_213)
           != choose_checkpoint((k // 5_000) * 5_000, 200_000, 5_000, 1_121_213)]
    chk(f'로그가 끝까지 있으면 (끊긴 step 까지 thermo 줄이 다 있으면) 새 규칙 = 옛 규칙 — B2 간격 · 끊긴 step {len(kills):,} 곳', not bad)

    def dump(path, step, n=3):
        rows = ''.join(f'{i} 1 0.{i} 0.5 0.5\n' for i in range(1, n + 1))
        open(path, 'w').write(f'ITEM: TIMESTEP\n{step}\nITEM: NUMBER OF ATOMS\n{n}\nITEM: BOX BOUNDS ff ff ff\n0 1\n0 1\n0 1\n'
                              f'ITEM: ATOMS id type x y z\n{rows}')

    def head(step, natoms=3):
        def fi(f, v):
            return struct.pack('<ii', f, v)

        def fs(f, s):
            b = s.encode() + b'\0'
            return struct.pack('<ii', f, len(b)) + b
        return (fs(0, 'LIGGGHTS-PUBLIC 3.x (selftest)') + fi(1, 4) + fi(2, 4) + fi(3, 8) + fs(4, 'si')
                + struct.pack('<iq', 5, step) + fi(6, 3) + fi(7, 20) + b''.join(fi(k, 1) for k in range(8, 22))
                + fs(22, 'granular') + struct.pack('<iq', 23, natoms) + b'\x5a' * 900)

    print('── 폴더: 로그 꼬리가 버퍼째 날아감 (12-08 ibb B2 꼴 — 덤프는 더 감) ──')
    with tempfile.TemporaryDirectory() as td:
        rd = os.path.join(td, 'B2_like')
        os.makedirs(os.path.join(rd, 'restart'))
        os.makedirs(os.path.join(rd, 'post'))
        dk = decks['LA (층상 삽입 둘)']
        open(os.path.join(rd, 'in.mixer'), 'w', encoding='utf-8').write(dk)
        every, fa, fb, th = deck_params(dk)
        toks = [_tokens(b) for _, b in logical_commands(dk)]
        runs = [int(t[1]) for t in toks if t[:1] == ['run']]
        rot = sum(runs) - runs[-1]
        c = ((rot // every) + 5) * every
        de = 32_976
        stale = c - 3 * every
        with open(os.path.join(rd, 'log.lmp'), 'w') as fh:
            for s in range(c - 4 * every, stale + th, th):
                fh.write(f'{s:>9d}   100000  1.0e-06  1.0e-07  2.7e-05\n')
            fh.write('  ' + str(stale + th)[:4])
        steps = [k * de for k in range(-(-(c - 2 * every) // de), (c + every // 2) // de + 1)]
        for s in steps:
            dump(os.path.join(rd, 'post', f'mix_{s}.liggghts'), s)
        after = [s for s in steps if s > c]
        for f, st, age in ((fa, c, 100), (fb, c - every, 200)):
            pth = os.path.join(rd, f)
            open(pth, 'wb').write(head(st))
            os.utime(pth, (1e9 + (1000 - age), 1e9 + (1000 - age)))
        old_rule = choose_checkpoint(stale, every, th, rot)
        r = prepare(rd)
        chk(f'로그만 보면 {old_rule[0]:,} ({old_rule[1]}) — 덤프 {steps[-1]:,} 로 진행 L → {c:,} ← {fa} (최신) · 출처 dump',
            r['checkpoint_step'] == c and r['checkpoint_file'] == fa and r['checkpoint_choice'] == 'newest'
            and r['progress_source'] == 'dump' and r['progress_step'] == steps[-1] and r['last_logged_step'] == stale
            and r['last_complete_dump_step'] == steps[-1] and r['last_complete_dump_file'] == f'post/mix_{steps[-1]}.liggghts'
            and old_rule[0] != c)
        chk('영수증: 두 파일 머리 step (최신 = ckpt · 다른 쪽 = ckpt − N) · 머리 원자 수',
            r['restart_header_steps'] == {fa: c, fb: c - every} and r['restart_header_natoms'] == {fa: 3, fb: 3})
        chk('ckpt 보다 뒤 덤프 (로그 끝보다 뒤) 를 전부 옮긴다',
            r['dumps_moved'] == [f'mix_{s}.liggghts' for s in after] and r['dumps_moved_to'] == f'post_pre_resume_{c}')
        # 시험 폴더 꼴: 로그 (늦게 끝남) · restart 사본 · 빈 post/ → 진행 증거를 --progress-dump 로 준다
        sd = os.path.join(td, 'smoke_like')
        os.makedirs(os.path.join(sd, 'restart'))
        os.makedirs(os.path.join(sd, 'post'))
        for f in ('in.mixer', 'log.lmp', fa, fb):
            shutil.copy2(os.path.join(rd, f), os.path.join(sd, f))
        ev = os.path.join(rd, f'post_pre_resume_{c}', f'mix_{steps[-1]}.liggghts')
        try:
            prepare(sd, smoke_steps=5000)
            no_ev = 'ran'
        except SystemExit as e:
            no_ev = '머리' if '머리' in str(e) else str(e)
        no_ev_deck = os.path.exists(os.path.join(sd, 'in.smoke'))
        r_ev = prepare(sd, smoke_steps=5000, progress_dump=ev)
        chk('시험 폴더: 증거 없이는 로그만 → 머리 대조에 걸려 멈춤 · --progress-dump (보존한 마지막 덤프) → 같은 ckpt · post/ 그대로 빔',
            no_ev == '머리' and not no_ev_deck
            and r_ev['checkpoint_step'] == c and r_ev['checkpoint_file'] == fa
            and r_ev['progress_dump'] == os.path.abspath(ev) and r_ev['last_complete_dump_file'] == os.path.abspath(ev)
            and not os.listdir(os.path.join(sd, 'post')))
        open(os.path.join(td, 'mix_1.liggghts'), 'w').write('x')
        try:
            prepare(sd, smoke_steps=5000, progress_dump=os.path.join(td, 'mix_1.liggghts'))
            chk('--progress-dump 가 온전한 덤프가 아니면 거부', False)
        except SystemExit:
            chk('--progress-dump 가 온전한 덤프가 아니면 거부', True)
        # 덤프 맨 끝 장이 반쯤 쓰임 → 그 앞 장
        rd2 = os.path.join(td, 'B2_like_2')
        shutil.copytree(rd, rd2)
        shutil.rmtree(os.path.join(rd2, f'post_pre_resume_{c}'))
        for f in os.listdir(os.path.join(rd, f'post_pre_resume_{c}')):
            shutil.copy2(os.path.join(rd, f'post_pre_resume_{c}', f), os.path.join(rd2, 'post', f))
        for f in ('in.resume', 'resume_receipt.json', os.path.join('restart', f'resume_from_{c}.bin')):
            os.remove(os.path.join(rd2, f))
        last = os.path.join(rd2, 'post', f'mix_{steps[-1]}.liggghts')
        txt = open(last).read()
        open(last, 'w').write(txt[:len(txt) - 9])
        r2 = prepare(rd2)
        chk('마지막 덤프가 반쯤 쓰였으면 그 앞 장으로 L · 덜 쓰인 장 이름을 적고 그 장도 옮긴다',
            r2['last_complete_dump_step'] == steps[-2] and r2['dumps_incomplete'] == [f'mix_{steps[-1]}.liggghts']
            and r2['checkpoint_step'] == c and f'mix_{steps[-1]}.liggghts' in r2['dumps_moved'])
        # 머리 대조: 최신 파일 머리가 ckpt + N (마지막 덤프 뒤에 쓰인 체크포인트) → 멈춘다
        rd3 = os.path.join(td, 'B2_like_3')
        os.makedirs(os.path.join(rd3, 'restart'))
        os.makedirs(os.path.join(rd3, 'post'))
        for f in ('in.mixer', 'log.lmp'):
            shutil.copy2(os.path.join(rd, f), os.path.join(rd3, f))
        for s in steps:
            dump(os.path.join(rd3, 'post', f'mix_{s}.liggghts'), s)
        for f, st, age in ((fa, c + every, 100), (fb, c, 200)):
            pth = os.path.join(rd3, f)
            open(pth, 'wb').write(head(st))
            os.utime(pth, (1e9 + (1000 - age), 1e9 + (1000 - age)))
        try:
            prepare(rd3)
            chk('최신 파일 머리가 ckpt 가 아니면 (마지막 덤프 뒤에 쓰인 체크포인트) 멈춘다 · 아무것도 안 옮김', False)
        except SystemExit as e:
            chk('최신 파일 머리가 ckpt 가 아니면 (마지막 덤프 뒤에 쓰인 체크포인트) 멈춘다 · 아무것도 안 옮김',
                '머리' in str(e) and not os.path.exists(os.path.join(rd3, 'in.resume'))
                and len(os.listdir(os.path.join(rd3, 'post'))) == len(steps))
        # 머리를 못 읽는 파일 (형식이 다름) 은 대조하지 않는다 — 옛 동작 그대로
        for f in (fa, fb):
            pth = os.path.join(rd3, f)
            st_ = os.stat(pth)
            open(pth, 'wb').write(b'x' * 1000)
            os.utime(pth, (st_.st_atime, st_.st_mtime))
        r3 = prepare(rd3, smoke_steps=5000)
        chk('머리를 못 읽으면 대조 안 함 (None 으로 적음) — 옛 동작 그대로 mtime 으로 고른다',
            r3['restart_header_steps'] == {fa: None, fb: None} and r3['checkpoint_file'] == fa and r3['checkpoint_step'] == c)

    print(f'\n{"✓ 전부 통과" if not fails else "✗ 실패 " + str(len(fails))}')
    return 0 if not fails else 1


def main():
    ap = argparse.ArgumentParser(description='믹서 런 재개 덱 (in.resume) 생성 — 띄우지는 않는다')
    ap.add_argument('run_dir', nargs='?')
    ap.add_argument('--smoke-steps', type=int, default=None, help='시험: 체크포인트 + N 스텝에서 멈추는 in.smoke')
    ap.add_argument('--progress-dump', default=None,
                    help='진행 증거로 쓸 끝까지 쓰인 덤프 (시험 폴더처럼 post/ 가 빈 사본에서 — 보통 post_pre_resume_<ckpt>/ 의 마지막 장)')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.run_dir:
        ap.error('run_dir 이 필요하다')
    r = prepare(a.run_dir, smoke_steps=a.smoke_steps, progress_dump=a.progress_dump)

    def num(v):
        return '없음' if v is None else f'{v:,}'
    print(f"✓ {os.path.basename(os.path.abspath(a.run_dir))}  로그 마지막 {num(r['last_logged_step'])} · 마지막 온전한 덤프 "
          f"{num(r['last_complete_dump_step'])} → 진행 {r['progress_step']:,} ({r['progress_source']}) → 체크포인트 "
          f"{r['checkpoint_file']} (step {r['checkpoint_step']:,}, {r['checkpoint_choice']}) → 목표 {r['target']:,}"
          + (f"  · 덤프 {len(r.get('dumps_moved', []))} 개 → {r.get('dumps_moved_to')}" if not a.smoke_steps else ''))


if __name__ == '__main__':
    main()
