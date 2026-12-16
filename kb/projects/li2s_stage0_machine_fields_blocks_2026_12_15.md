---
title: Li₂S 양극 도핑 0 단계 — 매니페스트 기계 칸 30 개 붙여넣기 블록 (gabia A · kgy B · 여기 L1 · L2)
date: 2026-12-15
updated: 2026-12-16
tags: [li2s-cathode, li2s-doping, stage0, manifest, paste-blocks, gabia, kgy, uma, mp-snapshot]
status: B (kgy) 끝 12-16 (92b440808) · A (gabia) 끝 12-16 (푸시 951d6ceae · 해시 1865 + PP 6 · 누출 0) · 도구 괄호 화학식 고침 49cc63fa (eeb5c9d46 · 실제 원자료 사본 = 옛 판 막힘 · 새 판 통과) · L1 끝 12-16 (봉인 가능 · 매니페스트 740b249a…) · ✅ L2 봉인 12-16 (봉인 0ddb3b2d… · 파일 6c2a0c33… · 사용자 '권고대로 봉인해') · ⏭ 0 단계 대조 잡
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — 매니페스트 기계 칸 30 개 붙여넣기 블록

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자). 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` (안 고친다 · sha256 `5d3209d3…`) ·
매니페스트 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` (지금 sha256 `814bde23…` · D01–D16 채움 · 기계 칸 30 개 빔) ·
도구 `tools/doping/li2s_screen.py` (sha256 `49cc63fa…` = Codex GF 최종 GO 판 `9fd9ca0d…` + 12-16 괄호 화학식 고침 — 블록 A · B 는 옛 판 `9fd9ca0d…` 로 돌았고, 그 뒤 세 블록의 지문을 새 판으로 바꿨어요 (다시 돌릴 때 ② · ③ 에서 안 멈추게 · 고친 곳은 MP 화학식 세기뿐이라 A · B 원자료는 그대로 써요) · 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` §⏭.
**결과 전** — 이 노트에는 B₀ · V₀ · 격자 · MP 후보 같은 값이 없어요. 블록이 그 값을 화면에 찍지만 기계 칸이지 인용값이 아니에요.

## 한눈에 — 붙여넣는 것은 둘, 나머지는 여기서

| 순서 | 어디 | 블록 | 하는 일 | 돌아오는 길 |
|---|---|---|---|---|
| 1 (2 와 순서 없음 · 같이 돌려도 됨) | gabia (uma env · CPU · MP 키) | 블록 A | MP 껍질 받기 (32 계) · id 옮김 확인 · PP 여섯 모으기 · pymatgen 판 | **git** — 블록 마지막 줄이 푸시 · 화면 출력도 붙여 주세요 |
| 2 | kgy (uma env · GPU) | 블록 B | UMA 호스트 이완 · 7 점 E(V) · 체크포인트 해시 · QE 판 · fairchem · ase 판 | **git** — 블록 마지막 줄이 푸시 · 화면 출력도 붙여 주세요 |
| 3 | 여기 (Claude · `git pull` 뒤) | L1 | 받은 원자료로 매니페스트 사본에 30 칸 채움 → `manifest-check --official` 가 '봉인 가능' 일 때만 원본에 씀 | 커밋 |
| 4 | 여기 | L2 | `manifest-seal --official` → 다시 검사 → 커밋 → 0 단계 대조 잡 | 커밋 |

- 화면 출력은 **어디서 멈췄는지** 보려고 받아요 (멈추면 이유가 화면에만 있어요). 원자료 자체는 git 으로 와요.
- 두 블록 다 **푸시가 마지막 명령이고 그 뒤에 아무 줄도 없어요** — 푸시가 자격 증명을 물어요. 블록 끝 `== 끝` 줄이 나온 뒤에 묻는 게 정상이에요.
- 푸시만 실패했으면 블록을 다시 돌리지 말고 아래 '푸시만 다시' 한 줄만 쓰세요 (커밋은 그 worktree 에 남아 있어요).

## 30 칸 지도 — 어느 블록이 무엇을 채우나

| 칸 | 수 | 원자료를 내는 블록 · 기계 | 원자료 (저장소 `db/raw/li2s_cathode_doping_stage0_2026_12_15/` 아래) | L1 에서 채우는 명령 |
|---|---|---|---|---|
| `software.fairchem` · `software.ase` · `software.qe` | 3 | B · kgy | `kgy/software_kgy.json` (probe-software · QE 는 pw.x 머리 줄) | `manifest-set` |
| `software.uma_checkpoint.file` · `.sha256` | 2 | B · kgy | `kgy/software_kgy.json` + `kgy/uma_host_relax.json` (fairchem 이 실제로 읽은 파일과 같은지) | `manifest-set` (경로는 `~/…`) |
| `software.pymatgen` | 1 | A · gabia | `gabia/software_gabia.json` | `manifest-set` |
| `pseudopotentials.files.{Li,S,Zr,Cu,I,Se}.{file,sha256}` | 12 | A · gabia (Li · S 는 저장소 10-09 파일) | 새 폴더 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo/` + `gabia/pp_pick.json` (어디서 왔나) | `pp-fill` |
| `mp_snapshot.query_date` · `.db_version` · `.entries` · `.manifest_shell_sha256` | 4 | A · gabia | `gabia/mp/manifest_shell.json` (shell-fetch 원본 그대로) | `mp-fill` |
| `mp_snapshot.id_migration_note` | 1 | A · gabia | `gabia/mp_id_check.json` | `manifest-set` (+ 옛 id 가 옮겨졌으면 `mp_snapshot.legacy_ids`) |
| `host.uma.prim_cell_A` · `host.uma.a_conv_A` | 2 | B · kgy | `kgy/prim_cell_uma.json` | `host-fill` |
| `uma_li2s_B0.{volume_fractions,volumes_A3,energies_eV,B0_GPa,V0_A3}` | 5 | B · kgy | `kgy/ev7_uma.json` | `b0-fit` |

합계 3 + 2 + 1 + 12 + 4 + 1 + 2 + 5 = **30**. 소프트웨어 판은 두 기계에서 와요 — pymatgen 은 0 단계에서 쓰는 곳이 gabia 의 shell-fetch 뿐이라 gabia 판을,
fairchem · ase · QE · 체크포인트는 0 단계를 돌릴 kgy 판을 써요 (두 기계의 판 전부는 `software_*.json` 둘에 남아요).

## 결과 전 기준 — 무엇이 나오면 다음으로 가나

도구가 이미 거는 문 그대로예요. 새 문턱은 없어요.

- 블록 A: 빠진 부분계 0 · 조회 오류 0 · MP DB 판 있음 · 32 계 = 매니페스트 · 브라우저 UA 를 건 요청 > 0 건 · PP 여섯의 이름 · 해시가 겹치지 않음 · Li · S = 10-09 해시.
- 블록 B: 체크포인트 = 원장 `db/properties/uma_checkpoint_provenance_2026_09_13.json` 의 기준 해시 (`07068e9c…`) 이고 **fairchem 이 실제로 읽은 파일**도 그 해시 ·
  호스트 이완 수렴 (fmax ≤ 0.05 eV/Å) · 이완 셀이 fcc · 7 점 부피 = V_host × D11 (pm6 · 0.94–1.06) · B₀ 맞춤이 끝점 최소로 거부되지 않음.
- L1: `manifest-check --official` 출력이 정확히 '봉인 가능'.
- 걸리면: 환경 · 출처 문제 (키 없음 · 환경 틀림 · 지문 다름 · PP 모호 · GPU 사용 중 · 체크포인트 다름) 는 블록이 **그 자리에서 멈추고 아무것도 올리지 않아요**.
  도구 판정 문제 (mp-fill 시험 막힘 · 이완 미수렴 · fcc 아님 · B₀ 거부) 는 원자료를 **그대로 올리고 ⚠ 줄**을 찍어요 — L1 이 멈추고, 그 다음은 사용자와 정해요 (조용히 넘어가지 않아요).

## 블록 A — gabia (MP 껍질 · id 확인 · PP 여섯 · pymatgen 판 · 검사용 CPU · 푸시까지)

**검사용 (gabia CPU · MP 조회 · PP 해시 · 판 읽기 · run 아님 · 단계마다 timeout · 길어야 3,300 초 뒤 자동 종료)** — QE · UMA 를 돌리지 않아요.

- 돌리기 전: MP 키가 이 셸에 있어야 해요. 없으면 `export MP_API_KEY=…` 를 **따로 한 줄로** 친 다음 블록을 붙이세요 (키를 채팅 · 파일에 넣지 않아요 · 블록은 키 값을 찍지 않아요).
- ① worktree `/data/work/wt_li2s_s0` (있으면 그 worktree 에서 받고 바꿔요) · ② 지문 열 개 · ③ 키 · uma env (mp-api · pymatgen) · 올릴 폴더가 비었나 ·
  ④ PP 여섯 — Li · S 는 저장소의 10-09 파일 (`db/inputs/li2s_neb_cellconv_2026_10_09/pseudo/`) 을 그대로, Zr · Cu · I · Se 는 `/data/work/pseudo` 의 GBRV 꼴 이름 (SEI NEB 기본 폴더) ·
  원소마다 내용이 다른 후보가 둘 이상이면 고르지 않고 멈춰요 · GBRV 꼴이 없는 원소만 GBRV 배포 묶음 `all_pbe_UPF_v1.5.tar.gz` 에서 받는데, 그 묶음의 Li · S 가 10-09 해시와 같을 때만 써요 ·
  ⑤ `tools/cascade/dissolution_energy.py shell-fetch` (32 계 · 창 0.10) 를 브라우저 UA 를 건 채로 · 원본 검사 · mp-fill 시험 (사본) · ⑥ 옛 id `mp-1153` 으로 물어 지금 id 받기 · 새 꼴 id 목록 ·
  ⑦ `probe-software` · ⑧ 저장소로 옮기고 SHA256SUMS · 커밋 → 받기 → 얹기 → 푸시.
- 화면: 단계마다 `== ①` … `== 끝` · ④ 원소마다 `파일 · 해시 앞 12 자리 · 출처` · ⑤ `MP <판> · 계 32 · 후보상 N · missing []` 와 `UA 고정 요청 N 건` · ⑥ `mp-1153 → <지금 id>` · ⑦ pymatgen 판.

```bash
set +H; echo "검사용 (gabia CPU · MP 조회 · PP 해시 · 판 읽기 · run 아님 · 단계마다 timeout · 길어야 3300 초 뒤 자동 종료)"
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_li2s_s0; PY=/data/apps/miniforge3/envs/uma/bin/python; PPSRC=/data/work/pseudo; R=/data/work/runs/li2s_s0_gabia_$(date +%m%d_%H%M%S); M=db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json; P=db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo; O=db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia
mkdir -p $R && cat > $R/s0_gabia.py <<'PY'
import hashlib, json, os, re, runpy, shutil, subprocess, sys, tarfile
from datetime import datetime
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
GB = r'_pbe_v[\d.]+\.uspp\.'
EXP = {'Li': ('li_pbe_v1.4.uspp.F.UPF', '02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5'),
       'S': ('s_pbe_v1.4.uspp.F.UPF', '84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df')}
OTHER = ('Zr', 'Cu', 'I', 'Se')
GBRV_URL = 'https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz'
D1009 = 'db/inputs/li2s_neb_cellconv_2026_10_09/pseudo'
N = [0]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def stop(msg):
    print('⛔ ' + msg)
    sys.exit(2)


def gbrv(e, names):
    return [n for n in names if re.match(rf'^{e}[._-]', os.path.basename(n), re.I) and re.search(GB, os.path.basename(n))]


def ua_patch():
    import requests
    orig = requests.Session.request

    def req(self, method, url, *a, **kw):
        if len(a) >= 3:
            return orig(self, method, url, *a, **kw)
        h = {k: v for k, v in (kw.pop('headers', None) or {}).items() if k.lower() != 'user-agent'}
        h['User-Agent'] = UA
        N[0] += 1
        return orig(self, method, url, *a, headers=h, **kw)
    requests.Session.request = req


def cmd_ua(tool, *args):
    ua_patch()
    sys.argv = [tool, *args]
    rc = 0
    try:
        runpy.run_path(tool, run_name='__main__')
    except SystemExit as e:
        if e.code is None or isinstance(e.code, int):
            rc = e.code or 0
        else:
            print(e.code)
            rc = 1
    print(f'UA 고정 요청 {N[0]} 건')
    if N[0] == 0:
        stop('브라우저 UA 를 건 요청이 0 건 — mp_api 가 requests 를 안 거쳤다 (UA 를 확인 못 해 멈춘다)')
    sys.exit(rc)


def cmd_pp(W, src, out):
    if os.path.exists(out):
        stop(f'{out} 가 이미 있다')
    os.makedirs(out)
    rec = {}
    for e, (fn, h) in EXP.items():
        p = os.path.join(W, D1009, fn)
        if sha(p) != h:
            stop(f'{e} 10-09 PP 해시가 다르다 ({fn})')
        shutil.copy2(p, os.path.join(out, fn))
        rec[e] = {'file': fn, 'sha256': h, 'source': f'repo {D1009} (10-09 host vc-relax PP)'}
    files = sorted(f for f in os.listdir(src) if f.lower().endswith('.upf'))
    for e, (fn, h) in EXP.items():
        g = gbrv(e, files)
        same = sum(sha(os.path.join(src, f)) == h for f in g)
        print(f'  {e:2s} = 저장소 10-09 {fn} (gabia 폴더 GBRV 꼴 {len(g)} 개 중 같은 내용 {same})')
    need = []
    for e in OTHER:
        by = {}
        for f in gbrv(e, files):
            by.setdefault(sha(os.path.join(src, f)), []).append(f)
        if len(by) > 1:
            stop(f'{e}: gabia 폴더에 내용이 다른 GBRV 꼴 후보 {len(by)} 개 — 고르지 않는다 ({sorted(sum(by.values(), []))})')
        if by:
            (h, names), = by.items()
            fn = sorted(names)[0]
            shutil.copy2(os.path.join(src, fn), os.path.join(out, fn))
            rec[e] = {'file': fn, 'sha256': h, 'source': f'gabia {src}'}
        else:
            need.append(e)
    if need:
        tgz = os.path.join(os.path.dirname(out), 'gbrv_all_pbe_UPF_v1.5.tar.gz')
        print(f'  {"·".join(need)}: gabia 폴더에 GBRV 꼴이 없다 → GBRV 배포 묶음 받기')
        r = subprocess.run(['curl', '-fsSL', '-A', UA, '--max-time', '300', '-o', tgz, GBRV_URL])
        if r.returncode != 0 or not os.path.isfile(tgz):
            stop(f'GBRV 묶음 받기 실패 (curl {r.returncode}) — 빠진 원소 {need} · 화면을 돌려주면 다음 길을 정한다')
        th = sha(tgz)
        with tarfile.open(tgz, 'r:gz') as tf:
            names = [m.name for m in tf.getmembers() if m.isfile()]

            def cands(e):
                by = {}
                for n in gbrv(e, names):
                    b = tf.extractfile(tf.getmember(n)).read()
                    by.setdefault(hashlib.sha256(b).hexdigest(), []).append((os.path.basename(n), b))
                return by
            for e, (fn, h) in EXP.items():
                if list(cands(e)) != [h]:
                    stop(f'GBRV 묶음의 {e} 가 10-09 파일과 다르다 — 출처 대조 실패 · 묶음을 쓰지 않는다')
            for e in need:
                by = cands(e)
                if len(by) != 1:
                    stop(f'GBRV 묶음의 {e} 후보 내용 {len(by)} 가지 — 고르지 않는다')
                (h, items), = by.items()
                fn, b = sorted(items)[0]
                with open(os.path.join(out, fn), 'wb') as f:
                    f.write(b)
                rec[e] = {'file': fn, 'sha256': h, 'source': f'GBRV {GBRV_URL} (tar sha256 {th})'}
    if len({v['file'].lower() for v in rec.values()}) != 6 or len({v['sha256'] for v in rec.values()}) != 6:
        stop('PP 여섯의 이름 또는 해시가 겹친다')
    with open(os.path.join(os.path.dirname(out), 'pp_pick.json'), 'w', encoding='utf-8') as f:
        json.dump({'what': 'Li2S doping stage 0 - six PPs (block A)', 'date': datetime.now().strftime('%F %T'),
                   'gbrv_name_pattern': GB, 'elements': rec}, f, ensure_ascii=False, indent=1)
    for e in ('Li', 'S', *OTHER):
        print(f"  {e:2s} {rec[e]['file']} · {rec[e]['sha256'][:12]}… · {rec[e]['source'].split(' (')[0][:60]}")


def cmd_mpcheck(shell, man):
    sm = json.load(open(shell, encoding='utf-8'))
    want = json.load(open(man, encoding='utf-8'))['mp_snapshot']['chemsys']
    bad = []
    if sm.get('window_eV_per_atom') != 0.10:
        bad.append(f"창 {sm.get('window_eV_per_atom')} ≠ 0.10")
    if sm.get('missing'):
        bad.append(f"빠진 부분계 {len(sm['missing'])} 개 (앞 셋 {sm['missing'][:3]})")
    if sm.get('errors'):
        bad.append(f"조회 오류 {len(sm['errors'])} 건 (첫 {str(next(iter(sm['errors'].values())))[:120]})")
    dbv = sm.get('mp_database_version')
    if not (isinstance(dbv, str) and dbv.strip()):
        bad.append('MP DB 판이 없다')
    if sorted(sm.get('chemsys') or {}) != sorted(want):
        bad.append('계 목록 ≠ 매니페스트')
    if bad:
        stop('MP 껍질: ' + ' · '.join(bad))
    nd = sum(v['n_docs'] for v in sm['chemsys'].values())
    ids = {d['material_id'] for v in sm['chemsys'].values() for d in v['selected']}
    print(f"  MP {dbv} · 받은 시각 {sm['date']} · 계 {len(want)} · 문서 {nd} (계별 합) · 후보상 id {len(ids)}")


def cmd_idcheck(shell, outp):
    ua_patch()
    from mp_api.client import MPRester
    key = os.environ.get('MP_API_KEY') or os.environ.get('PMG_MAPI_KEY')
    if not key:
        stop('MP_API_KEY 가 없다')
    with MPRester(key) as r:
        docs = r.materials.summary.search(material_ids=['mp-1153'], fields=['material_id', 'formula_pretty'])
    got = sorted({(str(d.material_id), d.formula_pretty) for d in docs})
    sm = json.load(open(shell, encoding='utf-8'))
    sel = sorted({d['material_id'] for v in sm['chemsys'].values() for d in v['selected']})
    li2s = sorted({d['material_id'] for v in sm['chemsys'].values() for d in v['docs'] if d.get('formula_pretty') == 'Li2S'})
    new = [i for i in sel if not re.fullmatch(r'mp-\d+', i)]
    if N[0] == 0:
        stop('UA 고정 요청 0 건 — UA 를 확인 못 해 멈춘다')
    with open(outp, 'w', encoding='utf-8') as f:
        json.dump({'what': 'MP id migration check (block A)', 'date': datetime.now().strftime('%F %T'),
                   'asked': 'mp-1153', 'returned': [list(x) for x in got], 'li2s_ids_in_shell_docs': li2s,
                   'n_selected_ids': len(sel), 'new_style_selected': new, 'ua_fixed_requests': N[0]},
                  f, ensure_ascii=False, indent=1)
    print(f"  mp-1153 → {', '.join(x[0] for x in got) or '응답 없음'} · 껍질 문서의 Li2S id {li2s} · 후보 id {len(sel)} 개 중 새 꼴 {len(new)} 개")


def cmd_sw(p):
    d = json.load(open(p, encoding='utf-8'))
    if not d.get('pymatgen'):
        stop('uma env 에서 pymatgen 판을 못 읽었다')
    print(f"  pymatgen {d['pymatgen']} · ase {d.get('ase')} · fairchem {d.get('fairchem')} (gabia — 매니페스트에는 pymatgen 만 쓴다)")


if __name__ == '__main__':
    c, *a = sys.argv[1:]
    {'ua': cmd_ua, 'pp': cmd_pp, 'mpcheck': cmd_mpcheck, 'idcheck': cmd_idcheck, 'sw': cmd_sw}[c](*a)
PY
( echo "== ① 판 받기 — worktree $W (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ② 지문 — 도구 여섯 · 카드 · 매니페스트 · 10-09 Li/S PP" \
 && ( cd $W && printf '%s\n' \
   "49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa  tools/cascade/dissolution_energy.py" \
   "0369973016775f06511149da2778d2c6ffb85878a0ff239799dc60f540af6580  tools/cascade/element_effects.py" \
   "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py" \
   "fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464  tools/sei/electronic_class.py" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b  $M" \
   "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  db/inputs/li2s_neb_cellconv_2026_10_09/pseudo/li_pbe_v1.4.uspp.F.UPF" \
   "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df  db/inputs/li2s_neb_cellconv_2026_10_09/pseudo/s_pbe_v1.4.uspp.F.UPF" \
   | sha256sum -c --quiet - ) && echo "  ✓ 열" \
 && echo "== ③ MP 키 (값은 안 찍는다) · uma env · 올릴 폴더가 비었나" \
 && { [ -n "${MP_API_KEY:-}${PMG_MAPI_KEY:-}" ] || { echo "⛔ MP_API_KEY 가 이 셸에 없다 — 'export MP_API_KEY=…' 를 따로 한 줄로 친 뒤 이 블록을 다시 (키는 채팅 · 파일에 넣지 않는다)"; false; }; } \
 && timeout 120 $PY -c "import mp_api.client, pymatgen.core, requests; from importlib.metadata import version as v; print('  mp-api', v('mp-api'), '· pymatgen', v('pymatgen'), '· requests', v('requests'))" \
 && { [ ! -e $W/$O ] && [ ! -e $W/$P ] || { echo "⛔ $O 또는 $P 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ④ PP 여섯 — Li · S = 저장소 10-09 파일 · Zr · Cu · I · Se = $PPSRC 의 GBRV 꼴 (없는 원소만 GBRV 배포 묶음)" \
 && { [ -d $PPSRC ] || { echo "⛔ $PPSRC 가 없다 — gabia pseudo 폴더를 못 찾는다"; false; }; } \
 && timeout 600 $PY $R/s0_gabia.py pp $W $PPSRC $R/pp \
 && echo "== ⑤ MP 껍질 — 32 계 · 부분계 전부 · 창 0.10 · 브라우저 UA (로그 $R/shell_fetch.log)" \
 && CS=$($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1]))['mp_snapshot']['chemsys']))" $W/$M) \
 && ( cd $R && timeout 2400 $PY $R/s0_gabia.py ua $W/tools/cascade/dissolution_energy.py shell-fetch --out mp --window 0.10 --chemsys $CS > shell_fetch.log 2>&1; rc=$?; tail -n 2 shell_fetch.log; exit $rc ) \
 && timeout 120 $PY $R/s0_gabia.py mpcheck $R/mp/manifest_shell.json $W/$M \
 && { cp $W/$M $R/manifest_try.json && timeout 300 $PY $W/tools/doping/li2s_screen.py mp-fill --manifest $R/manifest_try.json --shell-manifest $R/mp/manifest_shell.json > $R/mpfill_try.log 2>&1 && echo "  mp-fill 시험 (사본) 통과" || { echo "  ⚠ mp-fill 시험 (사본) 이 막혔다 — 원자료는 그대로 올린다 · L1 에서 다시 본다:"; tail -n 3 $R/mpfill_try.log; }; } \
 && echo "== ⑥ id 옮김 확인 — 옛 id mp-1153 으로 물어 지금 id 를 받는다" \
 && ( cd $R && timeout 300 $PY $R/s0_gabia.py idcheck $R/mp/manifest_shell.json $R/mp_id_check.json ) \
 && echo "== ⑦ 판 — probe-software (gabia 에서는 pymatgen 칸만 쓴다)" \
 && ( cd $R && timeout 120 $PY $W/tools/doping/li2s_screen.py probe-software > $R/software_gabia.json ) && $PY $R/s0_gabia.py sw $R/software_gabia.json \
 && echo "== ⑧ 저장소로 옮김 — $O · $P (지문 SHA256SUMS)" \
 && mkdir -p $W/$O $W/$P && cp -r $R/mp $W/$O/ && cp $R/pp_pick.json $R/mp_id_check.json $R/software_gabia.json $W/$O/ && cp $R/pp/* $W/$P/ \
 && ( cd $W/$P && sha256sum $(ls) > SHA256SUMS ) && ( cd $W/$O && sha256sum $(find . -type f | sort) > SHA256SUMS ) \
 && echo "  원자료 $(find $W/$O -type f | wc -l) 개 · PP $(ls $W/$P | grep -ci '\.upf$') 개" \
 && echo "== 끝 — 다음 줄의 푸시가 자격 증명을 묻는다" \
) && cd $W && git add $O $P && git commit -q -m "li2s cathode doping stage 0: gabia raw for manifest machine fields (MP shell snapshot, id check, six PPs, pymatgen version)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

- ⑤ 의 브라우저 UA 는 CLAUDE.md MP 절 (Cloudflare 가 기본 UA 를 막는다) 때문이에요. mp_api 가 쓰는 `requests` 세션의 요청마다 UA 를 바꿔 끼우고 그 요청 수를 세요 — 0 건이면 (mp_api 가 다른 길로 요청했으면) UA 를 확인 못 한 것이라 멈춰요.
- ⑤ 는 MP 응답 속도에 따라 몇 분에서 수십 분이에요 (232 번 조회 · 구조 파일 쓰기). 그동안 화면이 조용한 게 정상이에요 — 진행은 `tail -f` 로 `$R/shell_fetch.log` 를 보면 돼요.
- GBRV 묶음 받기는 gabia 폴더에 GBRV 꼴이 없는 원소가 있을 때만 일어나요. 받은 묶음은 `$R` 에만 두고 `/data/work/pseudo` 에는 아무것도 쓰지 않아요.

### 끊겼을 때 (12-16 gabia 실측)

- ⑤ 는 화면이 오래 조용해서 SSH 가 끊길 수 있어요 (12-16 13:52 런 · `Broken pipe` · 푸시 없음). 끊기면 블록 나머지 (⑥–⑧ · 푸시) 는 안 돌고,
  ⑤ 의 파이썬은 `timeout` 이 따로 프로세스 그룹을 만들어서 **고아로 남아 끝까지 돌 수 있어요** (길어야 2,400 초).
- 정리는 **그 런 폴더 이름으로만** 해요 (`pkill -f "<그 런 폴더>/s0_gabia.py"` · 공용 이름 금지). 옛 런 폴더는 저장소 밖이라 그대로 둬도 돼요.
- 다시 돌릴 때는 **tmux 안에서**: `tmux new -A -s li2s_a` (처음이면 만들고 있으면 붙는다 · 끊긴 뒤 다시 들어올 때도 같은 줄) → (③ 에서 키가 없다고 멈추면) `export MP_API_KEY=…` 따로 한 줄 → 블록.
  블록은 ① 에서 있는 worktree 를 받아 쓰고 ③ 이 올릴 폴더가 비었는지 보니까 다시 돌려도 덮어쓰지 않아요 (끊긴 런은 ⑧ 전이라 폴더가 없다).
- 블록을 채팅에서 다시 붙이지 않고 저장소에서 꺼내 돌리는 한 줄 — 꺼낸 글자의 sha256 앞 16 자리가 `53e074d83c0b8bbc` (= 위 블록 · 225 줄) 일 때만 돌려요 (여기서 awk · mawk 둘 다 같은 바이트 확인 · 위 블록을 고치면 이 지문도 같이 고친다):

```bash
F=/data/work/runs/blockA_rerun.sh; rm -f $F; git -C /data/work/repo fetch -q origin claude/friendly-meitner-lldvar && git -C /data/work/repo show FETCH_HEAD:kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md | awk 'BEGIN{t="``" "`"} /^## 블록 A — gabia/{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' > $F; if [ "$(sha256sum < $F | cut -c1-16)" = 53e074d83c0b8bbc ]; then echo "  블록 A $(wc -l < $F) 줄 · 지문 맞음 — 시작"; bash $F; else echo "⛔ 꺼낸 블록 지문이 다르다 — 돌리지 않았다"; fi
```

## 블록 B — kgy (UMA 호스트 이완 · 7 점 E(V) · 체크포인트 · QE 판 · GPU · 푸시까지)

**kgy — UMA 이완 1 번 · 7 점 E(V) 는 GPU (모형 올리기 포함 수 분) · 나머지는 검사용 (판 읽기 · 해시 · pw.x 머리 읽기 · run 아님 · CPU 계산 없음 · 길어야 1,500 초 뒤 자동 종료)**.

- ① GPU — 합계 8,000 MiB 초과 또는 1,024 MiB 넘는 계산 프로세스가 있으면 멈춰요 (kgy 는 공유 · 다른 사람 화면 앱 몫 ≈ 3.8 GB 는 지나가요). ⑥ 바로 앞에서 한 번 더 봐요.
- ② worktree `~/work/wt_li2s_s0` · ③ 지문 여덟 (12-16 부터 QE 런타임 함수 `tools/lib/qe_gpu_runtime.sh` 포함) · ④ uma env (fairchem · CUDA 보임) · `~/.cache/fairchem` 에서 원장 해시와 같은 `uma-s-1p1.pt` 확인 · 올릴 폴더가 비었나 ·
  ⑤ QE 판 — GPU 빌드 pw.x 를 **빈 입력**으로 불러 머리 줄 `Program PWSCF v…` 만 읽어요 (런타임은 공용 함수 `qe_gpu_setup` 이 `ldd` 에서 맞춰요 — 링크된 libmpi 폴더를 맨 앞에 · `OMP_NUM_THREADS=1` · 60 초) ·
  ⑥ UMA — 10-09 DFT 셀 (`db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out`) 을 `li2s_screen.uma_relax` (FrechetCellFilter · FIRE · fmax 0.05 · 1500) 로 이완 →
  그 셀을 등방으로 D11 비율 (0.94 … 1.06) 에 맞춰 7 점 단일점 → B₀ 맞춤을 미리 봐요. `HF_HUB_OFFLINE=1` 이고, fairchem 이 실제로 연 체크포인트 파일을 가로채 해시를 다시 봐요 (원장과 다르면 멈춰요) ·
  ⑦ `probe-software` (체크포인트 경로는 HOME 기준 상대 · 홈 경로를 안 남겨요) · ⑧ 저장소로 옮기고 SHA256SUMS · 커밋 → 받기 → 얹기 → 푸시.
- 화면: ① GPU 사용량 · ④ `체크포인트 후보 N 개 · 원장 해시와 같은 것 K 개` · ⑤ `런타임 = pw.x 링크에서 … · mpirun ~/…` 와 `Program PWSCF v.…` 한 줄 · ⑥ `이완 수렴 · 걸음 · fmax · P · V (10-09 → UMA) · a_conv` 와 `B₀ 미리 보기` · ⑦ 판 넷.

```bash
set +H; echo "kgy — UMA 이완 1 번 · 7 점 E(V) 는 GPU · 나머지는 검사용 (판 읽기 · 해시 · pw.x 머리 읽기 · run 아님 · CPU 계산 없음 · 길어야 1500 초 뒤 자동 종료)"
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; CK=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a; R=$HOME/work/runs/li2s_s0_kgy_$(date +%m%d_%H%M%S); M=db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json; O=db/raw/li2s_cathode_doping_stage0_2026_12_15/kgy
gpu_free(){ GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits | head -1); GU=${GQ%%,*}; GA=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | grep '[0-9]'); echo "  GPU ${GU} / ${GQ#*, } MiB · 계산 프로세스 $(printf '%s' "$GA" | grep -c .) 개"; if [ "$GU" -le 8000 ] 2>/dev/null && ! printf '%s\n' "$GA" | awk -F', *' '$2+0 >= 1024 {f=1} END {exit !f}'; then return 0; fi; echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (합계 8000 MiB 초과 또는 1024 MiB 넘는 계산 프로세스) — 빌 때 다시"; printf '%s\n' "$GA"; return 1; }
mkdir -p $R && cat > $R/s0_kgy.py <<'PY'
import glob, hashlib, json, os, sys
from datetime import datetime
LEDGER = 'db/properties/uma_checkpoint_provenance_2026_09_13.json'
HOST = 'db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out'
MAN = 'db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json'
CKG = '.cache/fairchem/models--facebook--UMA/snapshots/*/checkpoints/uma-s-1p1.pt'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def stop(msg):
    print('⛔ ' + msg)
    sys.exit(2)


def dump(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))


def cmd_ckpt(W, CK):
    led = json.load(open(os.path.join(W, LEDGER), encoding='utf-8'))['기준_체크포인트']['sha256']
    if led != CK:
        stop('블록의 CK 가 원장 기준 체크포인트 해시와 다르다')
    c = sorted(glob.glob(os.path.join(os.path.expanduser('~'), CKG)))
    ok = [p for p in c if sha(p) == CK]
    print(f'  체크포인트 후보 {len(c)} 개 · 원장 해시와 같은 것 {len(ok)} 개')
    if not ok:
        stop('원장 해시와 같은 uma-s-1p1.pt 가 ~/.cache/fairchem 에 없다 — UMA 를 돌리지 않는다')


def cmd_uma(W, R, CK):
    if os.environ.get('HF_HUB_OFFLINE') != '1':
        stop('HF_HUB_OFFLINE=1 이 아니다 — 체크포인트를 새로 받지 않게 끄고 돈다')
    home = os.path.expanduser('~')
    import huggingface_hub as hh
    seen = []

    def wrap(f):
        def g(*a, **k):
            p = f(*a, **k)
            seen.append(os.path.abspath(str(p)))
            return p
        return g
    hh.hf_hub_download = wrap(hh.hf_hub_download)
    try:
        import huggingface_hub.file_download as fd
        fd.hf_hub_download = wrap(fd.hf_hub_download)
    except ImportError:
        pass
    sys.path.insert(0, os.path.join(W, 'tools', 'doping'))
    import numpy as np
    from ase.io import read
    import li2s_screen as S
    man = json.load(open(os.path.join(W, MAN), encoding='utf-8'))
    fr = S.b0_fractions(S.decisions_from_manifest(man))
    host = read(os.path.join(W, HOST), format='espresso-out', index=-1)
    if host.get_chemical_formula() != 'Li2S' or len(host) != 3:
        stop(f'10-09 셀이 Li2S 3 원자가 아니다 ({host.get_chemical_formula()})')
    v_dft = float(host.get_volume())
    calc = S.load_uma('cuda', 'omat')
    pts = sorted({p for p in seen if p.endswith('.pt')})
    if len(pts) != 1:
        stop(f'fairchem 이 연 체크포인트 파일을 하나로 못 잡았다 ({len(pts)} 개) — 어느 가중치인지 몰라 멈춘다')
    if sha(pts[0]) != CK:
        stop('fairchem 이 연 체크포인트 해시가 원장과 다르다')
    rel = os.path.relpath(pts[0], home)
    if rel.startswith('..'):
        stop('체크포인트가 HOME 밖이다')
    a = host.copy()
    rec = S.uma_relax(a, calc, cell_filter=True)
    cell = np.asarray(a.cell.array, float)
    try:
        a_conv, fcc = float(S.O.a_conv_from_prim(cell.tolist())), 'ok'
    except ValueError as e:
        a_conv, fcc = None, f'fcc 아님: {e}'
    v_host = float(abs(np.linalg.det(cell)))
    vols, enes = [], []
    for f in fr:
        b = a.copy()
        b.calc = calc
        b.set_cell(cell * f ** (1.0 / 3.0), scale_atoms=True)
        enes.append(float(b.get_potential_energy()))
        vols.append(float(b.get_volume()))
    try:
        r = S.fit_b0(vols, enes, expected_fractions=fr, v_ref=v_host)
        prev = {'status': 'ok', 'B0_GPa': r['B0_GPa'], 'V0_A3': r['V0_A3']}
    except Exception as e:
        prev = {'status': 'refused', 'why': f'{type(e).__name__}: {e}'}
    try:
        import torch
        dev = torch.cuda.get_device_name(0)
    except Exception as e:
        dev = f'? ({type(e).__name__})'
    dump(os.path.join(R, 'prim_cell_uma.json'), cell.tolist())
    dump(os.path.join(R, 'ev7_uma.json'), {'what': 'UMA Li2S 7-point E(V) (block B) - isotropic scaling of the UMA-relaxed primitive cell',
                                           'volume_fractions': fr, 'volumes_A3': vols, 'energies_eV': enes, 'v_host_A3': v_host})
    dump(os.path.join(R, 'uma_host_relax.json'), {
        'what': 'UMA Li2S host relax (block B) - 10-09 DFT cell, FrechetCellFilter + FIRE (li2s_screen.uma_relax)',
        'date': datetime.now().strftime('%F %T'), 'device': dev, 'start': {'source': HOST, 'V_prim_A3': v_dft},
        'relax': rec, 'cell_A': cell.tolist(), 'V_host_A3': v_host, 'a_conv_A': a_conv, 'fcc_check': fcc,
        'b0_preview': prev, 'checkpoint': {'file': rel, 'sha256': CK, 'loaded_by': 'fairchem get_predict_unit -> hf_hub_download (HF_HUB_OFFLINE=1)'}})
    with open(os.path.join(R, 'ckpt_rel.txt'), 'w') as f:
        f.write(rel + '\n')
    print(f"  이완 수렴 {rec['converged']} · 걸음 {rec['n_steps']} · fmax {rec['fmax_final']:.4f} · P {rec.get('P_GPa', float('nan')):+.3f} GPa · V {v_dft:.3f} → {v_host:.3f} Å³ · a_conv {a_conv} · {fcc}")
    print(f"  7 점 V/V_host {fr[0]}–{fr[-1]} · B₀ 미리 보기 {prev} · {dev}")
    if not rec['converged'] or fcc != 'ok' or prev['status'] != 'ok':
        print('  ⚠ 위 줄에 막힌 것이 있다 — 원자료는 그대로 올린다 · L1 이 멈추고 다음은 사용자와 정한다')


def cmd_sw(p, CK):
    d = json.load(open(p, encoding='utf-8'))
    ck = d.get('uma_checkpoint') or {}
    f = ck.get('file') or ''
    bad = [k for k in ('fairchem', 'ase', 'qe') if not d.get(k)]
    if ck.get('sha256') != CK:
        bad.append('체크포인트 해시')
    if not f or os.path.isabs(f) or f.startswith('~'):
        bad.append('체크포인트 경로 (HOME 기준 상대여야 한다)')
    if bad:
        stop('판 기록: ' + ' · '.join(bad))
    print(f"  fairchem-core {d['fairchem']} · ase {d['ase']} · QE {d['qe']} · 체크포인트 ~/{f} ({CK[:12]}…)")


if __name__ == '__main__':
    c, *a = sys.argv[1:]
    {'ckpt': cmd_ckpt, 'uma': cmd_uma, 'sw': cmd_sw}[c](*a)
PY
( echo "== ① GPU — 다른 잡이 이 카드를 쓰면 멈춘다" && gpu_free \
 && echo "== ② 판 받기 — worktree $W (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ③ 지문 — 도구 다섯 (QE 런타임 함수 포함) · 카드 · 매니페스트 · 10-09 호스트 출력" \
 && ( cd $W && printf '%s\n' \
   "49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py" \
   "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py" \
   "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b  $M" \
   "0bcb294b19b23c240c1b1a881277cee52d50d843493ac92b0b20388a1ff1f18e  db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out" \
   | sha256sum -c --quiet - ) && echo "  ✓ 여덟" \
 && echo "== ④ uma env (fairchem · CUDA) · 체크포인트 = 원장 해시 · 올릴 폴더가 비었나" \
 && timeout 180 $PY -c "import torch, fairchem.core; from importlib.metadata import version as v; assert torch.cuda.is_available(), 'CUDA 가 안 보인다'; print('  fairchem-core', v('fairchem-core'), '· ase', v('ase'), '· torch', torch.__version__)" \
 && timeout 300 $PY $R/s0_kgy.py ckpt $W $CK \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ⑤ QE 판 — 검사용 (GPU 빌드 pw.x 머리만 · 빈 입력이라 계산 없음 · 60 초 뒤 자동 종료)" \
 && { [ -x $PWX ] || { echo "⛔ $PWX 가 없다"; false; }; } \
 && ( cd $R && . $W/tools/lib/qe_gpu_runtime.sh '' && { qe_gpu_setup $PWX > qe_runtime.log 2>&1 || { cat qe_runtime.log; false; }; } \
   && echo "  런타임 = pw.x 링크에서 (qe_gpu_runtime.sh · libmpi 폴더 맨 앞) · mpirun ${QE_GPU_MPIRUN/#$HOME/\~}" \
   && : > empty.in && { OMP_NUM_THREADS=1 timeout 60 $QE_GPU_MPIRUN --oversubscribe -np 1 $PWX -nk 1 -in empty.in > qe_probe.out 2>&1; grep -a -m1 "Program PWSCF v" qe_probe.out \
   || { echo "⛔ pw.x 머리에 판 줄이 없다:"; tail -n 6 qe_probe.out; echo "  이 환경에서 잡히는 것 — pw.x 의 libmpi $(ldd $PWX | awk '/libmpi\.so/ {print $3}' | sed "s|^$HOME|~|") · mpirun 의 libopen-rte $(ldd $QE_GPU_MPIRUN | awk '/libopen-rte/ {print $3}' | sed "s|^$HOME|~|")"; false; }; } ) \
 && echo "== ⑥ UMA (GPU) — 10-09 DFT 셀 → 셀 + 이온 이완 → 7 점 E(V) (D11 = pm6 · 등방) · 직전에 GPU 다시" \
 && gpu_free && ( cd $HOME && HF_HUB_OFFLINE=1 timeout 900 $PY $R/s0_kgy.py uma $W $R $CK ) \
 && echo "== ⑦ 판 — probe-software (체크포인트 경로는 HOME 기준 상대)" \
 && ( cd $HOME && timeout 180 $PY $W/tools/doping/li2s_screen.py probe-software --qe-out $R/qe_probe.out --uma-checkpoint $(cat $R/ckpt_rel.txt) > $R/software_kgy.json ) && $PY $R/s0_kgy.py sw $R/software_kgy.json $CK \
 && echo "== ⑧ 저장소로 옮김 — $O (지문 SHA256SUMS)" \
 && mkdir -p $W/$O && cp $R/prim_cell_uma.json $R/ev7_uma.json $R/uma_host_relax.json $R/software_kgy.json $W/$O/ && ( cd $W/$O && sha256sum $(ls) > SHA256SUMS ) \
 && echo "  원자료 $(ls $W/$O | wc -l) 개" \
 && echo "== 끝 — 다음 줄의 푸시가 자격 증명을 묻는다" \
) && cd $W && git add $O && git commit -q -m "li2s cathode doping stage 0: kgy raw for manifest machine fields (UMA host relax, 7-point E(V), checkpoint, QE/fairchem/ase versions)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

- ⑥ 의 이완 판정 (fmax) 은 FrechetCellFilter 의 일반화된 힘이라 셀 쪽은 '응력 × 부피 ÷ 원자 수' 예요. 3 원자 셀이면 fmax 0.05 가 잔류 압력 ≈ 0.5 GPa 까지 지나가요 —
  카드 설정 그대로 두고, 화면 `P` 와 `uma_host_relax.json` 에 잔류 압력을 남겨요 (판단은 사용자 몫).
- ⑥ 은 kgy 에서 UMA 를 한 프로세스로 한 번만 올려요 (≈ 1.2 GB VRAM). gabia 에서는 돌리지 않아요.
- ⑤ 고친 이력 (12-16) — kgy 첫 실행이 ⑤ 에서 멈췄어요 (머리 줄 없음 · `timeout: the monitored command dumped core` = pw.x 가 아니라 **mpirun 자체**가 죽음 · ①–④ 통과 · 아무것도 안 올림).
  옛 ⑤ 는 `ldd` 에 나온 폴더를 **이름순**으로만 `LD_LIBRARY_PATH` 에 넣었어요. kgy pw.x 는 `~/apps/openmpi-4.1.6` 로 빌드됐고 scalapack 만 nvhpc 의 hpcx 폴더에서 와요 (CLAUDE.md 계산 자원) —
  그 폴더에도 자기 libmpi · libopen-rte 가 있는데 이름순으로 `~/apps/openmpi-4.1.6/lib` 보다 앞이라, 4.1.6 mpirun 이 다른 빌드의 MPI 라이브러리를 잡아 죽은 것으로 봐요
  (추정 — kgy 의 `ldd` 전체 출력은 아직 안 봤어요 · 다시 멈추면 화면 마지막 줄이 어느 libmpi · libopen-rte 가 잡혔는지 보여 줘요).
  고친 ⑤ 는 공용 함수 `tools/lib/qe_gpu_runtime.sh` 의 `qe_gpu_setup` 을 써요 (libmpi 폴더 맨 앞 · 원래 `LD_LIBRARY_PATH` 는 뒤에 · 빈 항목 없음 — `run_force_check_scf.sh` · DEM 03 ibb 러너와 같은 처방).
  함수는 고치지 않았어요 (DEM 03 가 이 파일을 해시로 묶어 둬요) · 블록이 ③ 에서 그 해시를 확인해요. 같은 꼴을 다시 쓰지 않게 시험의 가짜 `ldd` 에 이름순으로 앞서는 hpcx 미끼 폴더를 넣었어요.

### 푸시만 다시 (블록은 `== 끝` 까지 갔는데 푸시가 실패했을 때)

gabia — 12-16 부터: 커밋에 gabia 원자료가 있는지 · 올릴 파일에 이 기계 이름 · 주소 (`hostname -I`) · 홈 경로 · MP 키가 없는지 먼저 보고 깨끗할 때만 푸시 (패턴은 `<(printf …)` 로 넘겨 키가 프로세스 인자에 안 나온다 · 여기서 깨끗 2 · 막음 6 시험 · 12-16 실측: 블록 A 재실행이 `== 끝` 까지 갔고 자격 증명 빈칸으로 푸시만 실패):

```bash
cd /data/work/wt_li2s_s0 && git log --oneline -1 | cut -c1-90 && git show --shortstat --format= HEAD && { git cat-file -e HEAD:db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/SHA256SUMS || { echo "⛔ 이 커밋에 gabia 원자료가 없다 — 푸시 안 함"; false; }; } && { git grep -qIF -f <(printf '%s\n' "$(hostname)" "$HOME" ${MP_API_KEY:+"$MP_API_KEY"} ${PMG_MAPI_KEY:+"$PMG_MAPI_KEY"} $(hostname -I 2>/dev/null)) HEAD -- db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo; [ $? -eq 1 ] || { echo "⛔ 올릴 파일에 기계 이름 · 주소 · 홈 경로 · 키가 있거나 검사가 실패했다 — 푸시 안 함"; false; }; } && echo "  기계 이름 · 주소 · 홈 경로 · 키 0 — 푸시" && git fetch -q origin claude/friendly-meitner-lldvar && git rebase -q FETCH_HEAD && git push origin HEAD:claude/friendly-meitner-lldvar
```

kgy:

```bash
cd $HOME/work/wt_li2s_s0 && git fetch -q origin claude/friendly-meitner-lldvar && git rebase -q FETCH_HEAD && git push origin HEAD:claude/friendly-meitner-lldvar
```

## L1 — 여기 (Claude) · 받은 원자료로 사본에 채우고 공식 검사

A · B 둘 다 푸시된 뒤 이 저장소에서 `git pull` 하고 돌려요. 매니페스트 **사본**에 먼저 채우고, `manifest-check --official` 이 정확히 '봉인 가능' 일 때만 원본 매니페스트에 써요.
⛔ 이 단계에서 멈추면 원본 매니페스트는 그대로예요 (멈춘 이유를 사용자에게 보여 주고 정해요 — 다시 받기 · 카드 대로 두기).

```bash
set +H
set -euo pipefail
S=db/raw/li2s_cathode_doping_stage0_2026_12_15; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json; P=db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo; SH=$S/gabia/mp/manifest_shell.json; TD=$(mktemp -d)
echo "== L1 ① 받은 것 지문 · 매니페스트 · 카드 · 도구 그대로"
( cd $S/gabia && sha256sum -c --quiet SHA256SUMS )
( cd $S/kgy && sha256sum -c --quiet SHA256SUMS )
( cd $P && sha256sum -c --quiet SHA256SUMS )
printf '%s\n' "814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b  $M" \
  "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
  "49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914  tools/doping/li2s_screen.py" | sha256sum -c --quiet -
echo "== L1 ② 칸 값 모으기 (판 · 체크포인트 · id 메모) · 이완 · fcc · B₀ 미리 보기 확인"
python3 - "$S" "$TD/set.json" <<'PY'
import json, sys
S, out = sys.argv[1], sys.argv[2]
ld = lambda p: json.load(open(p, encoding='utf-8'))
kg, ga = ld(f'{S}/kgy/software_kgy.json'), ld(f'{S}/gabia/software_gabia.json')
hr, idc = ld(f'{S}/kgy/uma_host_relax.json'), ld(f'{S}/gabia/mp_id_check.json')
led = ld('db/properties/uma_checkpoint_provenance_2026_09_13.json')['기준_체크포인트']['sha256']
ck, hck = kg.get('uma_checkpoint') or {}, hr.get('checkpoint') or {}
bad = [f'kgy {k} 없음' for k in ('fairchem', 'ase', 'qe') if not kg.get(k)]
if not ga.get('pymatgen'):
    bad.append('gabia pymatgen 없음')
if ck.get('sha256') != led or hck.get('sha256') != led:
    bad.append('체크포인트 해시 ≠ 원장')
if not ck.get('file') or ck.get('file') != hck.get('file') or ck['file'].startswith(('/', '~')):
    bad.append('체크포인트 경로 (probe ≠ fairchem 이 연 파일 · 또는 절대경로)')
if not (hr.get('relax') or {}).get('converged'):
    bad.append('UMA 호스트 이완 미수렴')
if hr.get('fcc_check') != 'ok':
    bad.append(f"fcc 검사 {hr.get('fcc_check')}")
if (hr.get('b0_preview') or {}).get('status') != 'ok':
    bad.append(f"B0 미리 보기 {hr.get('b0_preview')}")
if bad:
    print('⛔ ' + ' · '.join(bad))
    sys.exit(2)
ret = [r[0] for r in idc.get('returned') or []]
new = idc.get('new_style_selected') or []
note = (f"{idc['date']} gabia MP 조회 (블록 A) — 옛 id mp-1153 으로 물으면 {', '.join(ret) or '응답 없음'} · "
        f"껍질 후보 id {idc['n_selected_ids']} 개 중 새 꼴 id {len(new)} 개" + (f" ({', '.join(new)})" if new else '') +
        " · MP 응답은 지금 id 만 준다 — 새 꼴 id 의 옛 id 는 응답에 없어 비워 둔다 (legacy_ids 는 옛 id 로 물어 본 것만)")
sets = {'software.fairchem': kg['fairchem'], 'software.ase': kg['ase'], 'software.qe': kg['qe'],
        'software.pymatgen': ga['pymatgen'], 'software.uma_checkpoint.file': '~/' + ck['file'],
        'software.uma_checkpoint.sha256': ck['sha256'], 'mp_snapshot.id_migration_note': note}
legacy = {r: 'mp-1153' for r in ret if r != 'mp-1153'}
if legacy:
    sets['mp_snapshot.legacy_ids'] = legacy
json.dump(sets, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in sets.items():
    print(f'  {k} = {str(v)[:100]}')
PY
echo "== L1 ③ 사본에 채우기 (manifest-set · pp-fill · mp-fill · host-fill · b0-fit)"
cp $M $TD/manifest.json
python3 tools/doping/li2s_screen.py manifest-set --manifest $TD/manifest.json --json $TD/set.json
python3 tools/doping/li2s_screen.py pp-fill --manifest $TD/manifest.json --pseudo-dir $P
python3 tools/doping/li2s_screen.py mp-fill --manifest $TD/manifest.json --shell-manifest $SH
python3 tools/doping/li2s_screen.py host-fill --manifest $TD/manifest.json --prim-cell $S/kgy/prim_cell_uma.json
python3 tools/doping/li2s_screen.py b0-fit --manifest $TD/manifest.json --ev $S/kgy/ev7_uma.json
echo "== L1 ④ 공식 검사 (원본 shell · 실제 PP 폴더 대조)"
python3 tools/doping/li2s_screen.py manifest-check --manifest $TD/manifest.json --official --shell-manifest $SH --pseudo-dir $P | tee $TD/check.txt
grep -qx '봉인 가능' $TD/check.txt
cp $TD/manifest.json $M
echo "== L1 끝 — 30 칸을 원본 매니페스트에 썼다 (봉인 전) · sha256 $(sha256sum $M | cut -c1-16)…"
```

### L1 실행 기록 (12-16)

- 원자료: gabia `951d6ceae` (SHA256SUMS 1865 줄 · PP 6 · `sha256sum -c` 통과) · kgy `92b440808` · 누출 검사 (홈 경로 · 주소 · 키 모양 문자열) 0 — 절대경로는 `pp_pick.json` 의 출처 표기 `gabia /data/work/pseudo` 하나 (작업 폴더 · 홈 아님).
- 실제 껍질 사본 재현: 옛 판 `9fd9ca0d…` mp-fill rc 2 (괄호 화학식 여섯 `Li(TaS2)2` · `Li(TiS2)2` · `Li(ZrS2)2` · `Li5(NbS2)7` · `Li7(Cu6S5)2` · `Li7(SbS)2` · 사본 그대로) · 새 판 `49cc63fa…` rc 0.
- L1 블록 (62 줄) rc 0 — ① 지문 · ② 칸 값 (판 넷 · 체크포인트 · id 메모) · ③ 사본 채움 · ④ 공식 검사 정확히 '봉인 가능' → 원본 매니페스트 `814bde23…` → `740b249a…` (봉인 전).
- 화면의 값 (판 · B₀ · V₀ 줄) 은 기계 칸이라 여기 옮기지 않아요 — 매니페스트에 있어요.

## L2 — 여기 (Claude) · 공식 봉인

L1 의 화면 (판 · 체크포인트 · id 메모 · `UMA Li₂S B₀ … · V₀ …` 줄) 을 사용자에게 보여 준 다음 돌려요. 봉인한 매니페스트는 도구가 더 고치지 못해요.

```bash
set +H
set -euo pipefail
S=db/raw/li2s_cathode_doping_stage0_2026_12_15; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json; P=db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo; SH=$S/gabia/mp/manifest_shell.json
echo "== L2 ① 봉인 전 공식 검사"
python3 tools/doping/li2s_screen.py manifest-check --manifest $M --official --shell-manifest $SH --pseudo-dir $P
echo "== L2 ② 공식 봉인"
python3 tools/doping/li2s_screen.py manifest-seal --manifest $M --official --shell-manifest $SH --pseudo-dir $P
echo "== L2 ③ 봉인 검증"
python3 tools/doping/li2s_screen.py manifest-check --manifest $M --official --shell-manifest $SH --pseudo-dir $P
echo "== L2 끝 — 커밋: 매니페스트 · (원자료는 A · B 가 이미 올렸다) → 0 단계 대조 잡"
```

### L2 실행 기록 (12-16)

- 사용자 12-16 *'ㅇㅇ 권고대로 봉인해'* — L1 화면을 본 뒤 · 좁은 반박은 따로 내지 않았다 (권고: 괄호 고침의 변이 + 실제 원자료 사본 재현으로 갈음).
- 봉인 전 길목: 변이 MP 관련 41/41 빨강 (예상 단언 실패 41 · 예외 종료 0 · 12-16 괄호 변이 넷 = 배수 곱 · 선행 0 · 빈 괄호 · 짝 안 맞는 괄호 포함 · 고른 식 `MP|mp-fill|mp_|스냅숏|화학식|shell|껍질|괄호|FZ P0-1`).
- L2 블록 rc 0 — ① '봉인 가능' ② 봉인 `0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe` (sealed_at 2026-12-16) ③ '봉인 검증 통과' · 매니페스트 파일 `740b249a…` → `6c2a0c33…` (바뀐 것은 `seal` 칸 하나) · 카드 `5d3209d3…` 그대로 · 도구 `49cc63fa…`.
- 나머지 변이 309 (고른 식의 여집합) 는 봉인 뒤에 돈다. 초록이 나오면 그 시험부터 고치고, 그 지킴이 봉인 검사 길 (`manifest_missing` · `verify_sealed`) 에 있으면 고친 도구로 `manifest-check --official` 을 다시 돌려 봉인을 검증한다 (결과 전 규칙 · 12-16).
- 12-16 첫 묶음 (조각 0–3 /28 · 45 개): 빨강 43 (예상 단언 42 · 예외 종료 1 = `G2 층 3 순위 밖` IndexError) · 초록 2 —
  `G0 ① 문턱` (옛 음성 `bad3` 은 ④ E2 요약 불일치로 먼저 막혀서 ① 을 따로 보지 않았다) ·
  `FH P0-2 G0 힘 좌표 UMA↔DFT 일치` (옛 음성은 forces[0] = CuI_cstar 를 바꿔서 ④ · ⑥ 끝점 검사가 같은 좌표를 한 번 더 봤다).
  둘 다 G0 판독 문이라 봉인 검사 길이 아니다 → 봉인 그대로. 시험 두 개를 더했다 — ① 만 갈리는 입력 (CuI second DFT 만 바꿔 MAE 0.12 · 경계 0.10 통과 · 같은 입력 pooled 0.06 통과) ·
  끝점이 아닌 CuI_second 의 DFT 좌표 한 원자 1e-3 Å (② 만 판정 불가) · 5e-5 Å (허용 1e-4 안 · 통과). 도구 `49cc63fa…` → `d0292a02…` (시험만 바뀜) ·
  selftest 160/160 · 두 변이 빨강 재확인 (2/2 · 새 단언에서). 앞 묶음의 빨강은 그대로 유효하다 (시험을 더해서 빨강이 초록이 되지는 않는다). 남은 조각 4–27 은 고친 도구로 돈다.
- 봉인 뒤에는 도구가 매니페스트를 고치지 않는다 (두 번째 봉인 거부 · 판독은 결과의 `manifest_sha256` 이 봉인 해시와 같을 때만). 카드 파일을 고치면 봉인 검증이 깨진다 — 진행 기록은 허브 · open_items 에만.

## 시험 — 이 세션 (가짜 HOME · 가짜 대역 · 진짜 도구)

`tools/doping/test_stage0_machine_blocks.sh` 가 이 노트에서 블록 넷을 그대로 꺼내 돌려요 (gabia 경로 · uma python · 체크포인트 해시만 시험용으로 바꿔요).
대역은 `mp_api` (요청이 실제 `requests` 세션을 지나가고 브라우저 UA 가 아니면 403) · `pymatgen` · `fairchem` (E(V) 조화 꼴 가짜 계산기 · `hf_hub_download` 로 체크포인트를 열어요) · `huggingface_hub` · `torch` ·
`nvidia-smi` · `ldd` · `mpirun` · `pw.x` · `curl` (가짜 GBRV 묶음) 이에요. `li2s_screen.py` · `dissolution_energy.py` · ASE · git (가짜 원격 · 슬림 트리 · 실제 푸시) 은 진짜예요.

- 양성: A (gabia 폴더에 넷 다 있음) · A (Cu · I 없음 → GBRV 묶음) · B · 그 뒤 L1 → L2 가 '봉인 가능' → 봉인 → 봉인 검증 통과 · 카드 해시 그대로.
- 음성: A — 키 없음 · uma env 에 mp_api 없음 · pseudo 폴더 없음 · Zr 후보 둘 · GBRV 묶음 Li 해시 다름 · 묶음 받기 실패 · 카드 바뀜 · 올릴 폴더 있음 · MP 조회 실패 (빠진 부분계) · MP DB 판 없음 /
  B — GPU 사용 중 · GPU 메모리 높음 · fairchem 없음 · CUDA 안 보임 · 체크포인트 해시 다름 · pw.x 없음 · ldd 에 libmpi 없음 · 카드 바뀜 · fairchem 이 다른 체크포인트를 엶 · 올릴 폴더 있음 ·
  양성 B 의 가짜 `ldd` 에는 이름순으로 앞서는 hpcx 미끼 폴더 (자기 libmpi · libopen-rte) 가 있고, 가짜 mpirun 은 `LD_LIBRARY_PATH` 순서로 잡힌 libopen-rte 가 자기 빌드 폴더가 아니면 kgy 처럼 죽어요 (옛 이름순 꼴은 변이로 빨강) /
  L1 — 카드 바뀜 · 원자료 지문 다름 · 이완 미수렴 · PP 하나 빠짐 (원본 매니페스트가 그대로인지도 봐요).
- 변이 (`--mutate`): 블록의 지킴 줄을 하나씩 지우면 짝 음성 (또는 양성) 이 빨강이 되는지.
- 숫자 (통과 · 빨강 수) 는 시험 출력이 정본이에요 — 이 노트에 박지 않아요.
- ⚠ 이 시험은 **A 가 원자료를 올리기 전 바탕** (`853d159e9` 까지 · 매니페스트 `814bde23`) 을 전제로 해요. A 원자료 (`951d6ceae`) · L1 (매니페스트 `740b249a`) 뒤의 HEAD 에서는 A 의 ③ (올릴 폴더가 이미 있음) · 매니페스트 지문에서 설계대로 빨강이 나요 — 다시 돌리려면 그 커밋의 임시 worktree 에서 돌려요 (`git worktree add --detach <임시> 853d159e9` → `bash <임시>/tools/doping/test_stage0_machine_blocks.sh` · 12-16 확인).

## 못 본 것 · 확인 못 한 것

- 진짜 MP 응답 (DB 판 문자열 · 문서 수 · id 옮김) · mp_api 가 실제로 `requests.Session.request` 를 지나가는지 (시험은 대역 — 0 건이면 블록이 멈추게만 해 뒀어요).
- GBRV 묶음 주소와 묶음 안 파일 이름 (이 세션에서는 그 사이트에 못 나가요) · gabia `/data/work/pseudo` 에 Zr · Cu · I · Se 의 GBRV 꼴 파일이 있는지 (Zr 은 11-16 [혁주] 에서 쓴 `Zr_pbe_v1.uspp.F.UPF` 가 있었어요).
- kgy pw.x 의 `ldd` 전체 출력 (12-16 첫 실행에서 pw.x 경로 · ①–④ 는 확인 · ⑤ 멈춘 원인은 추정 — 위 '⑤ 고친 이력') · kgy fairchem 이 체크포인트를 `hf_hub_download` 로 여는지 (아니면 ⑥ 이 멈춰요 — 조용히 넘어가지 않게).
- 진짜 UMA 의 이완 · E(V) · B₀ — 시험의 계산기는 가짜예요.
