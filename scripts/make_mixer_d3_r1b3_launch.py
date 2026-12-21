#!/usr/bin/env python3
"""믹서 D3 탐색 팔 R1_B3 짝 발사 묶음 생성기 — 블록 · 실행기 · 배포 짐 (개발 자료 · 판정 아님).

등록판 v3 (`docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md`) 의 첫 런 = R1_B3 짝 2 팔
(PRECAL_R1_B3_U · PRECAL_R1_B3_C) 을 ibb CPU 에 올릴 묶음을 만든다.  실제 제출 · 서버 접속 없음.

  python3 -B scripts/make_mixer_d3_r1b3_launch.py --out <짐 폴더> [--reg-commit <sha>]
      → 리포 산출물 (docs/reviews/mixer_d3_exploration_arm_launch_20261221/ 의 d3_r1b3.py · d3_r1b3_block.txt ·
        launch_manifest.json) + 짐 (<짐 폴더>/d3_r1b3_pack.tar · .sha256)
  python3 -B scripts/make_mixer_d3_r1b3_launch.py --check [--out <짐 폴더>]
      → 리포 소스에서 다시 만들어 커밋된 산출물 (그리고 주면 짐) 과 바이트 대조 · 다르면 rc 1

짐 = 11-09 후보 덱 · 메타 · STL (G3 27/27 · G2 핀과 같은 바이트) + 팔마다 러너 + 등록판 v3 사본 + 런타임 기준
(E0 발사 `runtime_reference.json` · B1 · B2 와 같은 바이너리 신원).  tar 는 압축 없이 결정적 (mtime 0 · uid 0) 이라
같은 커밋에서 다시 만들면 sha256 이 같다.  등록 핀 커밋은 세션이 반입 때 `--reg-commit` 로 넣는다 (그 전 블록은
`start` 가 거부한다).
"""
import argparse
import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_DEFAULT = REPO / 'docs/reviews/mixer_d3_exploration_arm_launch_20261221'
TEMPLATE = REPO / 'scripts/mixer_d3_r1b3_executor.py'
ASSETS = REPO / 'docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets'
REG = REPO / 'docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md'
REG_SHA256 = '741c8537993f7f5ad6e57fc6e7c9e82932938e50f1f1d9aa23cd0e186e71eb6e'   # HEAD d25228086 의 v3
REG_LABEL = '개발 자료 · 결과 전 등록'
RUNTIME_REF = REPO / 'docs/reviews/mixer_e0_pilot_launch_20261116/runtime_reference.json'
PLANNED_SUMS = REPO / 'docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/SHA256SUMS'
CASES = ('PRECAL_R1_B3_U', 'PRECAL_R1_B3_C')
# G3 README · check_g3_output.txt L8–L9 (덱 · 메타) — 27/27 이 본 바이트
G3_PINS = {
    'PRECAL_R1_B3_U/in.mixer': 'caa3cda3179602a16215295ac170737124919e42d43aa58ad5a31670c7576745',
    'PRECAL_R1_B3_U/deck_meta.json': 'd0135c16fd7372c0d5e7a9ad56d198cd097434cba6a0da24c88561c8eb1ed5fd',
    'PRECAL_R1_B3_C/in.mixer': '26bf0b8c9f90225be813025650678b8e16697cbab415981201e07f1259431d62',
    'PRECAL_R1_B3_C/deck_meta.json': '755215549c0288d9c2770bcd313fd388b8111733d139c8c6025fbcf9da32777c',
}
STL = ('Drum.stl', 'Front.stl', 'Back.stl')     # G2 = 11-06 planned_assets SHA256SUMS L23–L25 · L28–L30 와 같은 바이트
PACK_NAME, PACK_TOP, ROOT_NAME = 'd3_r1b3_pack.tar', 'mixer_d3_r1b3', 'mixer_d3_r1b3'
LABELS = ['DEVELOPMENT_DATA_ONLY', 'PRECAL_MAP', 'NOT_A_VERDICT']
NAME = '보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님'
MAP_ID = 'precal-map-1104'
EXPECT = dict(np=20, partition='cpu', qos='cpu-60', cpu_cap=60, time='72:00:00', time_seconds=259200,
              disk_floor_per_arm=32193231348, n_frames_precedent=234)
DELIM = 'D3_R1B3_EOF'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def need(ok, why):
    if not ok:
        raise SystemExit('generator HOLD: ' + why)


def planned_sums():
    out = {}
    for line in PLANNED_SUMS.read_text(encoding='utf-8').splitlines():
        h, name = line.split(None, 1)
        out[name.strip()] = h
    return out


def runner_text(case):
    e = EXPECT
    return '\n'.join([
        '#!/usr/bin/env bash',
        '#SBATCH --partition=' + e['partition'],
        '#SBATCH --qos=' + e['qos'],
        '#SBATCH --nodes=1',
        '#SBATCH --ntasks=%d' % e['np'],
        '#SBATCH --cpus-per-task=1',
        '#SBATCH --no-requeue',
        '#SBATCH --time=' + e['time'],
        '#SBATCH --output=logs/%x_%j.out',
        '#SBATCH --error=logs/%x_%j.err',
        '# %s — %s (%s)' % (case, NAME, MAP_ID),
        '# 처음부터 72 h · 재개 없음 · 자동 재제출 없음 (등록판 v3 §8-1 Q3) · 제출은 ~/d3_r1b3.py start 한 번',
        '# $1 = LIGGGHTS 바이너리 · $2 = mpirun (절대 경로 · sha256 = 런타임 기준 · _jobstart 가 확인)',
        'set -euo pipefail',
        'python3 -I -B "$HOME/d3_r1b3.py" _jobstart %s "$1" "$2"' % case,
        'set +e',
        'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 "$2" --oversubscribe --bind-to none -np %d '
        '"$1" -in in.mixer > simulator.stdout 2> simulator.stderr' % e['np'],
        'rc=$?',
        'set -e',
        'python3 -I -B "$HOME/d3_r1b3.py" _jobend %s "$rc"' % case,
        'exit "$rc"',
        ''])


def deck_expect(deck, meta):
    body = [l.split('#', 1)[0].strip() for l in deck.split('\n')]
    runs = [int(m.group(1)) for m in (re.fullmatch(r'run\s+(\d+)', l) for l in body) if m]
    dumps = [int(m.group(1)) for m in (re.match(r'dump\s+\S+\s+all\s+custom\s+(\d+)\s+post/mix_\*\.liggghts', l) for l in body) if m]
    need(len(dumps) == 1, 'one dump line')
    need(not any('read_restart' in l for l in body), 'deck must not resume')
    st = meta['steps']
    end = sum(runs)
    need(end == st['insert'] + 2 * st['fill'] + st['run'] and dumps[0] == st['dump_every'], 'deck <-> meta step plan')
    return dict(end_step=end, n_runs=len(runs), dump_every=dumps[0], n_frames=end // dumps[0],
                restart_every=st['restart_every'], seed=meta['seed'])


def build(reg_commit, runtime_ref):
    need(sha(REG.read_bytes()) == REG_SHA256, 'registration v3 sha256 differs from pin')
    need(reg_commit is None or re.fullmatch(r'[0-9a-f]{7,40}', reg_commit) is not None, '--reg-commit must be hex')
    sums = planned_sums()
    files = {}
    expect = None
    for case in CASES:
        for n in ('in.mixer', 'deck_meta.json') + STL:
            b = (ASSETS / case / n).read_bytes()
            key = case + '/' + n
            if n in STL:
                need(sums.get(key) == sha(b), key + ' differs from 11-06 SHA256SUMS (G2)')
            else:
                need(G3_PINS[key] == sha(b), key + ' differs from G3 pin')
            files['cases/' + key] = b
        meta = json.loads(files['cases/%s/deck_meta.json' % case])
        ex = deck_expect(files['cases/%s/in.mixer' % case].decode(), meta)
        need(expect is None or ex == expect, 'U and C step plans differ')
        expect = ex
        files['cases/%s/run.sbatch' % case] = runner_text(case).encode()
    need(expect['n_frames'] == EXPECT['n_frames_precedent'] and expect['seed'] == 32452843, 'frames 234 · seed 32452843')
    reg_rel = 'registration/' + REG.name
    files[reg_rel] = REG.read_bytes()
    ref_bytes = Path(runtime_ref).read_bytes()
    ref = json.loads(ref_bytes)
    need(re.fullmatch(r'[0-9a-f]{64}', ref.get('binary_sha256', '')) and re.fullmatch(r'[0-9a-f]{64}', ref.get('mpi_sha256', '')),
         'runtime reference shas')
    files['runtime/runtime_reference.json'] = ref_bytes
    test_bundle = Path(runtime_ref).resolve() != RUNTIME_REF.resolve()
    exp = dict(EXPECT, **{k: expect[k] for k in ('end_step', 'n_runs', 'dump_every', 'n_frames')})
    exp.pop('n_frames_precedent')
    registration = dict(repo_path=str(REG.relative_to(REPO)), pack_path=reg_rel, sha256=REG_SHA256, label=REG_LABEL,
                        commit=reg_commit, commit_note='세션이 반입 때 적는다 (Q8 · 첫 제출 전 그 시점 커밋)')
    pack_json = dict(schema='mixer_d3_r1b3_pack/1', name=NAME, map_id=MAP_ID, labels=LABELS, cases=list(CASES),
                     expect=exp, registration=registration, seed=expect['seed'], restart_every=expect['restart_every'],
                     sources=dict(assets=str(ASSETS.relative_to(REPO)), runtime_reference=('TEST' if test_bundle else str(RUNTIME_REF.relative_to(REPO))),
                                  stl_list=str(PLANNED_SUMS.relative_to(REPO))),
                     note='보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님 · 재개 없음 · 자동 재제출 없음 · 판독 = G4 따로')
    files['PACK.json'] = (json.dumps(pack_json, indent=1, sort_keys=True, ensure_ascii=False) + '\n').encode()
    files['SHA256SUMS'] = ''.join('%s  %s\n' % (sha(files[k]), k) for k in sorted(files)).encode()
    pack = tar_bytes(files)
    pins = dict(name=NAME, map_id=MAP_ID, labels=LABELS, cases=list(CASES), expect=exp, registration=registration,
                runtime=dict(binary_sha256=ref['binary_sha256'], mpi_sha256=ref['mpi_sha256'], reference_sha256=sha(ref_bytes)),
                files={k: sha(v) for k, v in sorted(files.items())}, pack_name=PACK_NAME, pack_top=PACK_TOP,
                pack_sha256=sha(pack), root_name=ROOT_NAME, test_bundle=test_bundle)
    executor = executor_text(pins)
    block = block_text(executor)
    manifest = dict(schema='mixer_d3_r1b3_launch/1', labels=LABELS, name=NAME, map_id=MAP_ID,
                    status='개발 자료 · 판정 아님 · 실행 = 1저자 승인 뒤만 (등록판 v3 §8-2)',
                    pack=dict(name=PACK_NAME, sha256=sha(pack), bytes=len(pack), files=pins['files']),
                    block=dict(file='d3_r1b3_block.txt', md5=hashlib.md5(block.encode()).hexdigest(),
                               lines=block.count('\n')),
                    block_md5_body=hashlib.md5(executor.encode()).hexdigest(), executor_sha256=sha(executor.encode()),
                    registration=registration, runtime_reference=dict(path=pack_json['sources']['runtime_reference'],
                    sha256=sha(ref_bytes), binary_sha256=ref['binary_sha256'], mpi_sha256=ref['mpi_sha256']),
                    expect=exp, test_bundle=test_bundle,
                    generator=dict(path='scripts/make_mixer_d3_r1b3_launch.py', sha256=sha(Path(__file__).read_bytes()),
                                   template='scripts/mixer_d3_r1b3_executor.py', template_sha256=sha(TEMPLATE.read_bytes())))
    outputs = {'d3_r1b3.py': executor.encode(), 'd3_r1b3_block.txt': block.encode(),
               'launch_manifest.json': (json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=False) + '\n').encode()}
    return outputs, pack


def tar_bytes(files):
    buf = io.BytesIO()
    dirs = {PACK_TOP}
    for k in files:
        parts = k.split('/')[:-1]
        for i in range(1, len(parts) + 1):
            dirs.add(PACK_TOP + '/' + '/'.join(parts[:i]))
    for case in CASES:
        dirs.add(PACK_TOP + '/cases/' + case + '/logs')
    entries = [(d, None) for d in dirs] + [(PACK_TOP + '/' + k, v) for k, v in files.items()]
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as t:
        for name, data in sorted(entries, key=lambda x: x[0]):
            info = tarfile.TarInfo(name)
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ''
            if data is None:
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                t.addfile(info)
            else:
                info.size, info.mode = len(data), 0o644
                t.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def executor_text(pins):
    src = TEMPLATE.read_text(encoding='utf-8')
    marker = 'PINS = {}  # @PINS@'
    need(src.count(marker) == 1, 'template marker')
    blob = json.dumps(pins, indent=1, sort_keys=True, ensure_ascii=False)
    need('"""' not in blob and not blob.endswith('\\'), 'pins json quoting')
    text = src.replace(marker, 'PINS = json.loads(r"""\n' + blob + '\n""")')
    lint_paste(text)
    compile(text, 'd3_r1b3.py', 'exec')
    return text


def lint_paste(text):
    need(chr(33) not in text, 'executor has an exclamation mark (interactive paste history expansion)')
    need('\t' not in text and '\r' not in text, 'executor has tab or CR')
    need(DELIM not in text.split('\n'), 'executor has the heredoc delimiter line')
    need('/home/' not in text and re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', text) is None, 'executor public-safety')
    need(text.endswith('\n'), 'executor must end with newline')


def block_text(executor):
    md5 = hashlib.md5(executor.encode()).hexdigest()
    gate = ('if [ "$(md5sum < ~/d3_r1b3.py | cut -c1-32)" = %s ]; then python3 -I -B ~/d3_r1b3.py unpack && '
            'python3 -I -B ~/d3_r1b3.py check; else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi' % md5)
    block = 'set +H\n' + "cat > ~/d3_r1b3.py <<'%s'\n" % DELIM + executor + DELIM + '\n' + gate + '\n'
    need(chr(33) not in block and '\t' not in block, 'block paste safety')
    return block


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', help='짐 폴더 (리포 밖) — d3_r1b3_pack.tar · .sha256 를 쓴다')
    ap.add_argument('--outputs', default=str(OUT_DEFAULT), help='리포 산출물 폴더 (기본 = 결과 폴더)')
    ap.add_argument('--reg-commit', default=None, help='등록 핀 커밋 (세션이 반입 때) — 없으면 start 가 거부')
    ap.add_argument('--runtime-reference', default=str(RUNTIME_REF), help='(시험용) 런타임 기준 JSON')
    ap.add_argument('--check', action='store_true', help='다시 만들어 커밋된 산출물 · 짐과 바이트 대조')
    a = ap.parse_args(argv)
    outdir = Path(a.outputs)
    if a.check:
        man_path = outdir / 'launch_manifest.json'
        commit = json.loads(man_path.read_text(encoding='utf-8'))['registration']['commit'] if man_path.is_file() else None
        outputs, pack = build(commit, a.runtime_reference)
        bad = []
        for name, data in outputs.items():
            p = outdir / name
            if not (p.is_file() and p.read_bytes() == data):
                bad.append(name)
        if a.out:
            p = Path(a.out) / PACK_NAME
            if not (p.is_file() and p.read_bytes() == pack):
                bad.append(str(p.name))
        for name in bad:
            print('DIFF ' + name)
        print(('CHECK OK' if not bad else 'CHECK FAIL') + ' · pack sha256 %s · block md5 %s · executor md5 %s' % (
            sha(pack), hashlib.md5(outputs['d3_r1b3_block.txt']).hexdigest(), hashlib.md5(outputs['d3_r1b3.py']).hexdigest()))
        return 0 if not bad else 1
    need(a.out, '--out (pack folder outside the repo) is required')
    outputs, pack = build(a.reg_commit, a.runtime_reference)
    outdir.mkdir(parents=True, exist_ok=True)
    for name, data in outputs.items():
        (outdir / name).write_bytes(data)
    pd = Path(a.out)
    pd.mkdir(parents=True, exist_ok=True)
    (pd / PACK_NAME).write_bytes(pack)
    (pd / (PACK_NAME + '.sha256')).write_text('%s  %s\n' % (sha(pack), PACK_NAME), encoding='utf-8')
    print('WROTE outputs %s · pack %s sha256 %s (%d B) · block md5 %s · executor md5 %s' % (
        outdir, pd / PACK_NAME, sha(pack), len(pack), hashlib.md5(outputs['d3_r1b3_block.txt']).hexdigest(),
        hashlib.md5(outputs['d3_r1b3.py']).hexdigest()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
