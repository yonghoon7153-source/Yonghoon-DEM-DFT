#!/usr/bin/env python3
"""gpu_runtime_tally.py — 한 기간 동안 서버에서 돈 계산의 잡 수·실행 시간을 **출력 파일에 박힌 시간**으로 집계한다 (월별 증빙 · 스케줄러 없는 단일 노드).

    python3 tools/reports/gpu_runtime_tally.py --since 2026-09-01 --until 2026-10-01            # 기본 루트 /data/work/runs · /root/work/runs
    python3 tools/reports/gpu_runtime_tally.py --roots /data/work/runs --since … --until … --keys 3
    python3 tools/reports/gpu_runtime_tally.py --since 2026-10-01 --until 2026-11-01 --tracks tools/reports/tracks_2026_10.json
    python3 tools/reports/gpu_runtime_tally.py --selftest

읽는 것 (파일 안의 시간만 쓴다 — 추측하지 않는다):
  · QE pw.x/neb.x 출력 (이름에 .out · 'Program PWSCF'/'Program NEB'): 'starts on DDMonYYYY at HH:MM:SS' · 'terminated on' ·
    마지막 'PWSCF/NEB : … WALL' · 'JOB DONE.' · 'GPU acceleration is ACTIVE'(GPU) · 'Number of MPI processes'(랭크) ·
    'Program stopped by user request'(EXIT 로 세움). 끝 줄이 없으면(진행 중·중단) 시작~마지막 기록을 ≈ 로 쓴다.
  · ORCA 출력 ('O   R   C   A'): 'TOTAL RUN TIME: d days h hours m minutes s seconds' · 'ORCA TERMINATED NORMALLY' · 'parallel MPI-processes'
  · LOBSTER lobsterout: 'starting on host … on YYYY-MM-DD at HH:MM:SS' · 'using N threads' · 'finished in X h Y min Z s'
  · UMA MD (disorder_ensemble_diffusion): ensemble_results.json 의 runtime_min (끝난 런) · run_meta.json 만 있으면 진행/중단 (≈)
  · UMA 담금질 (melt_quench_uma): result.json 의 run.wall_min · plan.json 만 있으면 진행/중단 (≈)
  · UMA 이완 (relax_uma_d3): relax_meta.json 의 wall_s · calculator.device
  · UMA 어닐 (run_anneal · 2026-12-01 더함): anneal_results.json 의 구조마다 t_md_s + t_relax_s → 구조 하나 = 잡 하나 (≈).
    파일에 시작 시각이 없어서, 파일 마지막 기록에서 거꾸로 차례대로 이어 붙여 구간을 만든다 (한 큐는 한 번에 하나씩 돈다 · 사이 쉼 0 가정).
    시간이 없는 구조 (실패 등) 는 시간을 지어내지 않고 뺀다.
기간: 잡의 [시작, 끝] 이 [since, until) 와 겹치면 센다. 시간 합은 기간 안으로 자른 값이다. 'GPU 점유' 는 GPU 잡 구간의 합집합이다.
트랙: 루트 바로 아래 폴더 이름을 TRACKS 정규식으로 나눈다 (못 맞추면 '기타' — 버리지 않고 목록에 남긴다).
  기본 TRACKS 는 9 월 용도설명서 트랙이다 (9 월 결과지를 다시 내도 같게). 다른 달은 --tracks JSON ([[이름, 정규식], …] ·
  위에서부터 처음 맞는 것) 으로 바꿔 끼운다 (2026-11-02 · 10 월판). 형식이 틀리거나 정규식이 안 되면 시작하지 않는다.

⛔ 못 하는 것: 스케줄러 회계(sacct)가 아니다 — 파일에 박힌 시간이다 · 지운 출력은 못 센다 · 복사로 mtime 이 바뀐 파일은 기간이 틀릴 수 있다 ·
  같은 GPU 에 동시에 돈 잡은 잡-시간이 겹쳐 더해진다 (그래서 점유를 합집합으로 따로 낸다) · 랭크·스레드 수를 모르면 1 로 세고 그 수를 밝힌다 ·
  시작 시각이 파일에 없으면 끝 − 실행시간으로 추정한다 · 계산 결과(에너지·물성)는 읽지 않는다 ·
  UMA 포논 (요약 json) · MP 조회 (CPU 몇 분) 는 세지 않는다 (출력에 실행 시간이 없다).
  ⛔ 2026-12-01 사고: 런 폴더 안의 git worktree (판 고정 $R/src · dft_src_v2… · 저장소 통째) 가 품은 db/raw 사본 (옛 pw.out ·
  anneal_results.json …) 을 체크아웃 시각 (11 월) 때문에 11 월 잡으로 셌다 — 2,857 잡 · GPU 7,091 h (카드 하나 · 720 h 창).
  이제 '.git' 이 든 폴더 (소스 체크아웃) 와 'db/raw' 폴더 (저장소 원자료 사본) 는 내려가지 않고, 건너뛴 목록을 보고서에 찍는다.
"""
import argparse
import datetime as dt
import glob
import json
import os
import pwd
import grp
import re
import stat
import sys
import time

TRACKS = [
    ("① W_ad interface (DEM input)", r"^wad_"),
    ("② Nd cathode interface (CEI)", r"^(cei_|nd_|icohp|ndo_)"),
    ("③ glass small cell (Li transport)", r"^(lpscl_glass|lpscl_smallcell|glass_)"),
    ("④ crystalline transport · framework · elastic", r"^(b2o3|elastic_|gap_nscf|committee_|modelc_|lpsocl_|lpscl16_|highT_reseed)"),
    ("⑤ SDCP self-doping (molecular)", r"^sdcp_"),
    ("SEI · nitride protective-layer control (Aug carry-over)", r"^sei_"),
    ("LPSCl@Li2S interphase (closed 09-15)", r"^(g1_li2s|li2s_layer)"),
]
OTHER = "기타 (트랙 밖)"
SKIPPED = []   # scan() 이 건너뛴 소스 체크아웃 · 저장소 원자료 사본 (보고서에 찍는다 — 조용히 버리지 않는다)
PRUNE = re.compile(r"(\.save$|^tmp|^_tmp|^__pycache__$|^\.git$|^wfc)")
MON = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
HEAD, TAIL = 65536, 262144


def _read_ends(p):
    sz = os.path.getsize(p)
    with open(p, "rb") as f:
        h = f.read(HEAD)
        if sz > HEAD + TAIL:
            f.seek(sz - TAIL)
        t = f.read() if sz > HEAD else b""
    dec = lambda b: b.decode("utf-8", "replace")
    return dec(h), dec(h + t) if sz <= HEAD + TAIL else dec(h) + "\n" + dec(t)


def qe_clock(s):
    """QE 시간 문자열 ('1d 3h20m' · '2h33m' · '5m 4.96s' · '12.34s') → 초."""
    m = re.fullmatch(r"\s*(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:([\d.]+)s)?\s*", s)
    if not m or not any(m.groups()):
        return None
    d, h, mi, se = (float(x) if x else 0.0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def _epoch(y, mon, d, H, M, S):
    try:
        return time.mktime((int(y), int(mon), int(d), int(H), int(M), int(S), 0, 0, -1))
    except (ValueError, OverflowError):
        return None


def parse_qe(p, head, text):
    prog = "NEB" if "Program NEB" in head else "PWSCF"
    st = re.search(r"starts on\s+(\d{1,2})([A-Za-z]{3})(\d{4}) at\s+(\d{1,2}):\s*(\d{1,2}):\s*(\d{1,2})", head)
    start = _epoch(st.group(3), MON.get(st.group(2), 0), st.group(1), st.group(4), st.group(5), st.group(6)) if st and st.group(2) in MON else None
    tm = re.findall(r"terminated on:\s+(\d{1,2}):\s*(\d{1,2}):\s*(\d{1,2})\s+(\d{1,2})([A-Za-z]{3})(\d{4})", text)
    end = None
    if tm and tm[-1][4] in MON:
        H, M, S, d, mon, y = tm[-1]
        end = _epoch(y, MON[mon], d, H, M, S)
    walls = re.findall(prog + r"\s*:\s*(.+?)CPU\s+(.+?)WALL", text)
    wall = qe_clock(walls[-1][1]) if walls else None
    mtime = os.path.getmtime(p)
    if end is None:
        end = mtime
    approx = False
    if wall is None:
        if start is not None:
            wall, approx = max(0.0, end - start), True
        else:
            cpu = re.findall(r"total cpu time spent up to now is\s+([\d.]+)\s+secs", text)
            wall, approx = (float(cpu[-1]), True) if cpu else (None, True)
    if start is None and wall is not None:
        start = end - wall
    nproc = re.search(r"Number of MPI processes:\s+(\d+)", head)
    status = ("stopped" if re.search(r"Program stopped by user request|Maximum CPU time exceeded", text)
              else "done" if "JOB DONE." in text
              else "probe" if (not walls and "Estimated max dynamical RAM" in text and "iteration #" not in text)
              else "running/cut")            # probe = 메모리 추정 줄만 읽고 일부러 끝낸 출력 (SCF 반복 0)
    gpu, inferred = "GPU acceleration is ACTIVE" in head, False
    if prog == "NEB" and not gpu:
        # ⚠ 2026-11-02 — neb.x 의 neb.out 에는 'GPU acceleration' 줄이 없다 (상 출력이 따로 안 남는다) → CPU 로 잘못 셌다
        #   (gabia Li₂S 4×4×4 NEB 가 CPU 8.6 core·h 로 찍힘). 같은 폴더의 끝점 이완 출력 (같은 사슬 · 같은 QE 빌드) 이
        #   GPU 면 GPU 로 세고 'gpu_inferred' 로 표시한다 — 보고서에 추정이라고 적는다. 형제 출력이 없으면 CPU 그대로.
        d = os.path.dirname(p)
        for sib in sorted(glob.glob(os.path.join(d, "*", "relax.out")) + glob.glob(os.path.join(d, "*", "*.out"))):
            try:
                with open(sib, "rb") as f:
                    if b"GPU acceleration is ACTIVE" in f.read(HEAD):
                        gpu = inferred = True
                        break
            except OSError:
                continue
    return {"kind": "QE " + ("neb.x" if prog == "NEB" else "pw.x"), "gpu": gpu, "gpu_inferred": inferred,
            "start": start, "end": end, "wall_s": wall, "approx": approx, "nproc": int(nproc.group(1)) if nproc else None, "status": status}


def parse_orca(p, head, text):
    rt = re.findall(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", text)
    wall = (int(rt[-1][0]) * 86400 + int(rt[-1][1]) * 3600 + int(rt[-1][2]) * 60 + int(rt[-1][3])) if rt else None
    end = os.path.getmtime(p)
    npr = re.search(r"running with\s+(\d+)\s+parallel MPI-processes", text)
    return {"kind": "ORCA", "gpu": False, "start": (end - wall) if wall is not None else None, "end": end, "wall_s": wall,
            "approx": wall is None, "nproc": int(npr.group(1)) if npr else None,
            "status": "done" if "ORCA TERMINATED NORMALLY" in text else "running/cut"}


def parse_lobster(p, head, text):
    st = re.search(r"starting on host .*? on (\d{4})-(\d{2})-(\d{2}) at (\d{2}):(\d{2}):(\d{2})", head)
    start = _epoch(*st.groups()) if st else None
    fin = re.search(r"finished in\s+(\d+)\s*h\s+(\d+)\s*min\s+([\d.]+)\s*s", text)
    wall = int(fin.group(1)) * 3600 + int(fin.group(2)) * 60 + float(fin.group(3)) if fin else None
    end = os.path.getmtime(p)
    approx = False
    if wall is None and start is not None:
        wall, approx = max(0.0, end - start), True
    if start is None and wall is not None:
        start = end - wall
    th = re.search(r"using\s+(\d+)\s+threads", head)
    return {"kind": "LOBSTER", "gpu": False, "start": start, "end": end, "wall_s": wall, "approx": approx or wall is None,
            "nproc": int(th.group(1)) if th else None, "status": "done" if fin else "running/cut"}


def _newest_mtime(d):
    best = 0.0
    for e in os.scandir(d):
        try:
            if e.is_file(follow_symlinks=False):
                best = max(best, e.stat(follow_symlinks=False).st_mtime)
        except OSError:
            pass
    return best


def parse_json_job(p, name):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:  # noqa: BLE001 — 깨진 JSON 은 잡이 아니다
        return None
    if not isinstance(d, dict):
        return None
    end, folder = os.path.getmtime(p), os.path.dirname(p)
    if name == "ensemble_results.json":
        if "runtime_min" not in d:
            return None                     # 중간 저장본 — run_meta.json 쪽에서 진행 중으로 센다
        wall = float(d["runtime_min"]) * 60
        rm = os.path.join(folder, "run_meta.json")
        start = os.path.getmtime(rm) if os.path.exists(rm) else end - wall
        return {"kind": "UMA MD", "gpu": True, "start": min(start, end - wall), "end": end, "wall_s": wall, "approx": False, "nproc": None, "status": "done"}
    if name == "run_meta.json":
        er = os.path.join(folder, "ensemble_results.json")
        try:
            if os.path.exists(er) and "runtime_min" in json.load(open(er, encoding="utf-8")):
                return None                 # 끝난 런 — ensemble_results.json 쪽에서 센다
        except Exception:  # noqa: BLE001
            pass
        start, last = end, _newest_mtime(folder)
        for sub in os.scandir(folder):      # 온도 하위 폴더의 최신 기록까지
            if sub.is_dir(follow_symlinks=False):
                last = max(last, _newest_mtime(sub.path))
        return {"kind": "UMA MD", "gpu": True, "start": start, "end": max(last, start), "wall_s": max(0.0, last - start), "approx": True, "nproc": None, "status": "running/cut"}
    if name == "result.json" and isinstance(d.get("run"), dict) and "wall_min" in d["run"] and "plan" in d:
        wall = float(d["run"]["wall_min"]) * 60
        return {"kind": "UMA quench", "gpu": True, "start": end - wall, "end": end, "wall_s": wall, "approx": False, "nproc": None, "status": "done"}
    if name == "plan.json" and not os.path.exists(os.path.join(folder, "result.json")) and ("quench_rate" in json.dumps(d) or "T_melt" in json.dumps(d)):
        last = _newest_mtime(folder)
        return {"kind": "UMA quench", "gpu": True, "start": end, "end": max(last, end), "wall_s": max(0.0, last - end), "approx": True, "nproc": None, "status": "running/cut"}
    if name == "anneal_results.json":
        res = d.get("results")
        if not isinstance(res, list):
            return None
        rows = []
        for r in res:
            if not isinstance(r, dict):
                continue
            try:
                w = float(r.get("t_md_s") or 0) + float(r.get("t_relax_s") or 0)
            except (TypeError, ValueError):
                continue
            if w <= 0:
                continue                    # 시간이 없는 구조 (실패 등) — 지어내지 않는다
            st = {"converged": "done", "unconverged": "unconverged", "failed": "failed"}.get(r.get("status"), "done")
            rows.append((str(r.get("name") or len(rows)), w, st))
        out, t = [], end
        for nm, w, st in reversed(rows):    # 마지막 구조가 파일 마지막 기록에 끝났다고 보고 거꾸로 이어 붙인다
            out.append({"kind": "UMA anneal", "gpu": True, "start": t - w, "end": t, "wall_s": w, "approx": True,
                        "nproc": None, "status": st, "sub": nm})
            t -= w
        return out[::-1] or None
    if name == "relax_meta.json" and "wall_s" in d:
        wall = float(d["wall_s"])
        dev = str((d.get("calculator") or {}).get("device", "cuda")).lower()
        return {"kind": "UMA relax", "gpu": dev != "cpu", "start": end - wall, "end": end, "wall_s": wall, "approx": False, "nproc": None,
                "status": "done" if d.get("converged_fmax") else "unconverged"}
    return None


JSON_NAMES = ("ensemble_results.json", "run_meta.json", "result.json", "plan.json", "relax_meta.json", "anneal_results.json")


def scan(roots, since, until, prune=PRUNE, own_uid=None):
    """기간과 겹치는 잡을 찾는다. own_uid 를 주면 출력 파일 주인이 다른 잡(다른 기계에서 옮겨 온 산출물)은 따로 모아 돌려준다."""
    jobs, foreign = [], []
    SKIPPED.clear()
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            keep = []
            for d in dirnames:
                if prune.search(d):
                    continue
                full = os.path.join(dirpath, d)
                if os.path.lexists(os.path.join(full, ".git")):          # git 체크아웃 (worktree · clone) — 저장소 사본이지 런이 아니다
                    SKIPPED.append(("git checkout", os.path.relpath(full, root))); continue
                if d == "raw" and os.path.basename(dirpath) == "db":     # 저장소 원자료 사본 (db/raw)
                    SKIPPED.append(("db/raw copy", os.path.relpath(full, root))); continue
                keep.append(d)
            dirnames[:] = keep
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                try:
                    stt = os.stat(p, follow_symlinks=False)
                except OSError:
                    continue
                if not stat.S_ISREG(stt.st_mode) or stt.st_mtime < since:
                    continue                 # 끝이 기간 앞이면 겹칠 수 없다
                rec = None
                if fn in JSON_NAMES:
                    rec = parse_json_job(p, fn)
                elif fn == "lobsterout" or fn.startswith("lobsterout"):
                    head, text = _read_ends(p)
                    rec = parse_lobster(p, head, text) if "LOBSTER" in head or "finished in" in text else None
                elif re.search(r"\.out(\.|$)", fn):
                    head, text = _read_ends(p)
                    if "Program PWSCF" in head or "Program NEB" in head:
                        rec = parse_qe(p, head, text)
                    elif "O   R   C   A" in head:
                        rec = parse_orca(p, head, text)
                for rec in (rec if isinstance(rec, list) else [rec]):   # anneal_results.json 은 구조마다 잡 하나
                    if not rec or rec["start"] is None:
                        continue
                    if rec["start"] >= until or rec["end"] < since:
                        continue
                    rel = os.path.relpath(p, root)
                    rec.update(path=p, rel=rel + (f"#{rec['sub']}" if rec.get("sub") else ""), root=root,
                               top=rel.split(os.sep)[0], track=track_of(rel.split(os.sep)[0]))
                    rec["in_s"] = max(0.0, min(rec["end"], until) - max(rec["start"], since))
                    rec["uid"] = stt.st_uid
                    (foreign if (own_uid is not None and stt.st_uid != own_uid) else jobs).append(rec)
    return (jobs, foreign) if own_uid is not None else jobs


def track_of(top):
    for name, pat in TRACKS:
        if re.search(pat, top):
            return name
    return OTHER


def load_tracks(path):
    """--tracks JSON → [(이름, 정규식)]. 형식 · 정규식 · 이름 중복 · '기타' 이름과 겹침을 검사한다 (틀리면 ValueError)."""
    raw = json.load(open(path, encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("tracks")
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"{path}: 비어 있지 않은 [[이름, 정규식], …] 목록이어야 한다")
    out, seen = [], set()
    for i, t in enumerate(raw):
        if not (isinstance(t, (list, tuple)) and len(t) == 2 and all(isinstance(x, str) and x for x in t)):
            raise ValueError(f"{path}: {i} 번째 항목이 [이름, 정규식] 꼴이 아니다 — {t!r}")
        name, pat = t
        if name in seen or name == OTHER:
            raise ValueError(f"{path}: 트랙 이름 '{name}' 이 겹친다 (기타 이름 '{OTHER}' 도 못 쓴다)")
        try:
            re.compile(pat)
        except re.error as e:
            raise ValueError(f"{path}: '{name}' 의 정규식이 틀렸다 — {e}")
        seen.add(name); out.append((name, pat))
    return out


def union_hours(intervals):
    tot, cur = 0.0, None
    for a, b in sorted(intervals):
        if cur is None or a > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur:
        tot += cur[1] - cur[0]
    return tot / 3600


def fmt_dhms(s):
    s = int(round(s or 0)); d, r = divmod(s, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
    return f"{d}-{h:02d}:{m:02d}:{s:02d}"


def ls_line(p, root):
    st = os.stat(p)
    try:
        own, grpn = pwd.getpwuid(st.st_uid).pw_name, grp.getgrgid(st.st_gid).gr_name
    except KeyError:
        own, grpn = str(st.st_uid), str(st.st_gid)
    t = time.strftime("%b %d %H:%M", time.localtime(st.st_mtime))
    return f"{stat.filemode(st.st_mode)} {st.st_nlink} {own} {grpn} {st.st_size:>10d} {t} {os.path.relpath(p, root)}"


def summarize(jobs, since, until):
    from collections import Counter, OrderedDict
    by_kind = Counter(j["kind"] for j in jobs)
    status = Counter(j["status"] for j in jobs)
    gpu = [j for j in jobs if j["gpu"]]
    cpu = [j for j in jobs if not j["gpu"]]
    out = {"n_jobs": len(jobs), "by_kind": dict(by_kind), "status": dict(status),
           "gpu_job_h": sum(j["in_s"] for j in gpu) / 3600,
           "gpu_union_h": union_hours([(max(j["start"], since), min(j["end"], until)) for j in gpu if j["in_s"] > 0]),
           "window_h": (until - since) / 3600,
           "cpu_core_h": sum(j["in_s"] * (j["nproc"] or 1) for j in cpu) / 3600,
           "cpu_nproc_unknown": sum(1 for j in cpu if not j["nproc"]),
           "approx_n": sum(1 for j in jobs if j["approx"])}
    pick = lambda j: {"wall": j["wall_s"], "rel": j["rel"], "kind": j["kind"], "gpu": j["gpu"], "status": j["status"], "approx": j["approx"]}
    le = max((j for j in jobs if j["wall_s"] and not j["approx"]), key=lambda j: j["wall_s"], default=None)
    la = max((j for j in jobs if j["wall_s"] and j["approx"]), key=lambda j: j["wall_s"], default=None)
    out["longest"] = None if le is None else pick(le)            # 끝 줄(실행 시간)이 박힌 런만 — 추정은 헤드라인이 아니다
    out["longest_approx"] = None if la is None or (le and la["wall_s"] <= le["wall_s"]) else pick(la)
    tracks = OrderedDict((n, []) for n, _ in TRACKS + [(OTHER, None)])
    for j in jobs:
        tracks[j["track"]].append(j)
    out["tracks"] = tracks
    return out


def report(jobs, since, until, keys=3, title="GABIA GPU SERVER (RTX A6000)", foreign=None):
    s = summarize(jobs, since, until)
    bar = "=" * 62
    d0, d1 = dt.date.fromtimestamp(since), dt.date.fromtimestamp(until - 1)
    L = [bar, f"  Campaign total runtime ({d0} ~ {d1}) — {title}", bar, ""]
    if not jobs:
        L += ["> 기간 안에 걸린 계산 출력이 없다 (루트·기간을 확인)", bar]
        return "\n".join(L)
    order = ["QE pw.x", "QE neb.x", "UMA MD", "UMA anneal", "UMA quench", "UMA relax", "ORCA", "LOBSTER"]
    kinds = " · ".join(f"{k} {s['by_kind'][k]}" for k in order if k in s["by_kind"])
    st = s["status"]
    L += ["> Jobs in window",
          f"  jobs                    : {s['n_jobs']}  ({kinds})",
          f"  done / stopped (EXIT) / unconverged / memory probe / running-or-cut : {st.get('done', 0)} / {st.get('stopped', 0)} / {st.get('unconverged', 0)} / {st.get('probe', 0)} / {st.get('running/cut', 0)}"
          + (f"  · failed {st['failed']}" if st.get("failed") else ""),
          f"  time read from files    : exact {s['n_jobs'] - s['approx_n']} · approx {s['approx_n']} (no end line yet — start→last write)", ""]
    if SKIPPED:
        ex = ", ".join(r for _, r in SKIPPED[:6]) + (" …" if len(SKIPPED) > 6 else "")
        L += [f"> Skipped — source checkouts under the roots (git worktrees · repo raw-data copies — not runs, not counted)",
              f"  {len(SKIPPED)} folders · {ex}", ""]
    if foreign:
        from collections import Counter
        fc = Counter(j["track"] for j in foreign)
        fh = sum(j["in_s"] for j in foreign) / 3600
        L += [f"> Copied in from other machines (file owner uid ≠ this account) — excluded from every total below",
              f"  {len(foreign)} jobs · {fh:,.1f} job-hours · uid {sorted(set(j['uid'] for j in foreign))} · " + " · ".join(f"{k.split()[0]} {v}" for k, v in fc.items()), ""]
    L += [
          "> GPU (RTX A6000 · 1 card)",
          f"  GPU job-hours (in window) : {s['gpu_job_h']:,.1f} h  (jobs sharing the card are counted separately)",
          f"  GPU occupied (union)      : {s['gpu_union_h']:,.1f} h of {s['window_h']:,.0f} h ({100 * s['gpu_union_h'] / s['window_h']:.1f} %)"]
    ninf = sum(1 for j in jobs if j.get("gpu_inferred"))
    if ninf:
        L.append(f"  (neb.x {ninf} 잡: neb.out 에 GPU 줄이 없어 같은 폴더 끝점 이완 출력 (GPU 빌드) 으로 GPU 로 셌다 — 추정)")
    L += ["",
          "> CPU (MPI ranks / threads from the outputs)",
          f"  core-hours (in window)    : {s['cpu_core_h']:,.1f} core·h" + (f"  (rank count unknown → 1 : {s['cpu_nproc_unknown']} jobs)" if s["cpu_nproc_unknown"] else ""), ""]
    lg = s["longest"]
    if lg:
        L.append(f"> longest single run      : {fmt_dhms(lg['wall'])}  {lg['rel']}  ({lg['kind']} · {'GPU' if lg['gpu'] else 'CPU'} · {lg['status']})")
        la = s.get("longest_approx")
        if la:
            L.append(f"  (끝 줄 없는 런 중 최장 ≈ {fmt_dhms(la['wall'])}  {la['rel']} · {la['status']} — 시작~마지막 기록이라 헤드라인에서 뺐다)")
        L.append("")
    L.append("> By track (run folders under the roots · key output files = newest first)")
    for name, js in s["tracks"].items():
        if not js:
            continue
        g = sum(j["in_s"] for j in js if j["gpu"]) / 3600
        c = sum(j["in_s"] * (j["nproc"] or 1) for j in js if not j["gpu"]) / 3600
        from collections import Counter
        kc = Counter((j["kind"], "GPU" if j["gpu"] else "CPU") for j in js)
        dc = Counter((j["kind"], "GPU" if j["gpu"] else "CPU") for j in js if j["status"] == "done")
        pc = Counter((j["kind"], "GPU" if j["gpu"] else "CPU") for j in js if j["status"] == "probe")
        L.append(f"  {name}")
        L.append(f"    jobs {len(js)} · GPU {g:,.1f} h · CPU {c:,.1f} core·h · folders {len(set(j['top'] for j in js))}")
        L.append("    " + " · ".join(f"{k}({dev}) {n} (done {dc.get((k, dev), 0)}" + (f" · probe {pc[(k, dev)]}" if pc.get((k, dev)) else "") + ")"
                                  for (k, dev), n in sorted(kc.items())))
        for j in sorted(js, key=lambda j: (j["end"] >= until, -j["end"]))[:keys]:     # 기간 안에 끝난 것 먼저
            try:
                L.append("      " + ls_line(j["path"], j["root"]))
            except OSError:
                L.append(f"      (사라짐) {j['rel']}")
        if name == OTHER:
            L.append("    folders: " + ", ".join(sorted(set(j["top"] for j in js)))[:300])
    L.append(bar)
    return "\n".join(L)


def _day(s):
    return time.mktime(dt.datetime.strptime(s, "%Y-%m-%d").timetuple())


def _selftest():
    import tempfile
    ok = bad = 0

    def ck(name, cond, info=""):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print(f"  ✗ {name} {info}")
    ck("qe_clock '1d 3h20m' = 98400", qe_clock("1d 3h20m") == 98400)
    ck("qe_clock '5m 4.96s' = 304.96", abs(qe_clock("5m 4.96s") - 304.96) < 1e-9)
    ck("qe_clock '2h33m' = 9180", qe_clock("2h33m") == 9180)
    ck("⛔음성 qe_clock 빈 문자열 → None", qe_clock("   ") is None)
    since, until = _day("2026-09-01"), _day("2026-10-01")
    with tempfile.TemporaryDirectory() as T:
        R = os.path.join(T, "runs")

        def w(rel, txt, mt):
            p = os.path.join(R, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(txt); os.utime(p, (mt, mt)); return p
        ep = lambda s: time.mktime(dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple())
        # ① QE GPU 완주 (시작·끝 줄 있음 · 9월 안)
        w("wad_v4/V4_bound/pw.out", "     Program PWSCF v.7.4.1 starts on 27Sep2026 at 10:52:00\n     Number of MPI processes:                 1\n"
          "     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank\n ...\n     PWSCF        :   2h30m CPU   2h35m WALL\n\n"
          "   This run was terminated on:  13:27:00  27Sep2026\n\n=------------------------------------------------------------------------------=\n   JOB DONE.\n", ep("2026-09-27 13:27:00"))
        # ② QE CPU 8 랭크 · 8월 31일 시작 9월 1일 끝 (기간으로 잘림)
        w("cei_gap/NdPS4/nscf.out", "     Program PWSCF v.7.4.1 starts on 31Aug2026 at 20:00:00\n     Number of MPI processes:                 8\n"
          "     PWSCF        :   7h50m CPU   8h 0m WALL\n   This run was terminated on:   4:00:00   1Sep2026\n   JOB DONE.\n", ep("2026-09-01 04:00:00"))
        # ③ QE GPU EXIT 로 세움 (끝 줄 · stopped)
        w("elastic_m/strain_23_p.out.stopped_0927", "     Program PWSCF v.7.4.1 starts on 26Sep2026 at 18:11:00\n     GPU acceleration is ACTIVE.\n"
          "     Program stopped by user request\n     PWSCF        :   20h 0m CPU   21h 0m WALL\n   JOB DONE.\n", ep("2026-09-27 15:11:00"))
        # ④ QE GPU 진행 중 (끝 줄 없음 · 9월 30일 시작 · 10월 1일까지 씀 → 9월 안 시간만)
        w("elastic_m/strain_23_m.out", "     Program PWSCF v.7.4.1 starts on 30Sep2026 at 12:00:00\n     GPU acceleration is ACTIVE.\n"
          "     total cpu time spent up to now is     3600.0 secs\n", ep("2026-10-01 02:00:00"))
        # ⑤ ORCA 완주 (8 랭크)
        w("sdcp_n6b/n6.out", "                                 * O   R   C   A *\n   Program running with 8 parallel MPI-processes\n"
          "                             ****ORCA TERMINATED NORMALLY****\nTOTAL RUN TIME: 0 days 3 hours 0 minutes 0 seconds 12 msec\n", ep("2026-09-05 09:00:00"))
        # ⑥ LOBSTER 완주 (스레드 수 없음 → 1)
        w("nd_ppswap/lob/lobsterout", "LOBSTER v5.1.1\nstarting on host gabia on 2026-09-19 at 08:00:00.000 KST\n...\nfinished in 1 h 0 min 0 s 1 ms of wall time\n", ep("2026-09-19 09:00:00"))
        # ⑦ UMA MD 완주 (runtime_min 120) · ⑧ UMA MD 진행 중 (run_meta 만)
        w("b2o3_ev/s2/run_meta.json", json.dumps({"label": "s2"}), ep("2026-09-24 00:00:00"))
        w("b2o3_ev/s2/ensemble_results.json", json.dumps({"label": "s2", "runtime_min": 120.0}), ep("2026-09-24 02:00:00"))
        w("lpscl_glass_main/T550_s3/run_meta.json", json.dumps({"label": "x"}), ep("2026-09-29 10:00:00"))
        w("lpscl_glass_main/T550_s3/T550/msd.json", "{}", ep("2026-09-29 13:00:00"))
        w("lpscl_glass_main/T550_s3/ensemble_results.json", json.dumps({"label": "x", "levels": []}), ep("2026-09-29 12:00:00"))   # 중간 저장본
        # ⑨ UMA 담금질 완주 · ⑩ UMA 이완
        w("lpscl_glass_q/seed5/result.json", json.dumps({"plan": {"seed": 5}, "run": {"wall_min": 30.0}}), ep("2026-09-23 12:00:00"))
        w("wad_s2/V3_s_outer/A/relax/relax_meta.json", json.dumps({"wall_s": 99.0, "converged_fmax": True, "calculator": {"device": "cuda"}}), ep("2026-09-25 22:40:00"))
        # ⛔ 음성: 기간 밖 (8월에 끝남) · QE 도 ORCA 도 아닌 .out · 깨진 JSON · 무관한 result.json · .save 안의 출력(가지치기)
        w("wad_old/pw.out", "     Program PWSCF v.7.4.1 starts on 10Aug2026 at 10:00:00\n     PWSCF        :   1h CPU   1h 0m WALL\n   JOB DONE.\n", ep("2026-08-10 11:00:00"))
        w("cei_gap/notes.out", "just a log line\n", ep("2026-09-10 10:00:00"))
        w("cei_gap/relax_meta.json", "{broken", ep("2026-09-10 10:00:00"))
        w("cei_gap/x/result.json", json.dumps({"ok": 1}), ep("2026-09-10 10:00:00"))
        w("elastic_m/tmp/x.save/pw.out", "     Program PWSCF v.7.4.1 starts on 10Sep2026 at 10:00:00\n     PWSCF        :   1h CPU   1h 0m WALL\n   JOB DONE.\n", ep("2026-09-10 11:00:00"))
        w("misc_run/pw.out", "     Program PWSCF v.7.4.1 starts on 12Sep2026 at 10:00:00\n     PWSCF        :   1h CPU   1h 0m WALL\n   JOB DONE.\n", ep("2026-09-12 11:00:00"))
        jobs = scan([R], since, until)
        by = {j["rel"]: j for j in jobs}
        ck("잡 11 개 (양성 ①–⑩ + 기타 1 · 음성 5 제외)", len(jobs) == 11, sorted(by))
        a = by.get("wad_v4/V4_bound/pw.out", {})
        ck("① QE GPU 완주: WALL 2h35m · done · GPU · 트랙 ①", a.get("wall_s") == 9300 and a.get("status") == "done" and a.get("gpu") and a.get("track", "").startswith("①"), a)
        b = by.get("cei_gap/NdPS4/nscf.out", {})
        ck("② 8월 31일 시작 → 9월 안 4 h 만 · CPU 8 랭크", abs(b.get("in_s", 0) - 4 * 3600) < 1 and b.get("nproc") == 8 and not b.get("gpu"), b)
        c = by.get("elastic_m/strain_23_p.out.stopped_0927", {})
        ck("③ EXIT 로 세운 출력 = stopped (JOB DONE 이 있어도)", c.get("status") == "stopped" and c.get("wall_s") == 21 * 3600, c)
        d = by.get("elastic_m/strain_23_m.out", {})
        ck("④ 진행 중: 시작~마지막 기록 ≈ · 9월 안 12 h 로 잘림", d.get("approx") and d.get("status") == "running/cut" and abs(d.get("in_s", 0) - 12 * 3600) < 1, d)
        e = by.get("sdcp_n6b/n6.out", {})
        ck("⑤ ORCA: 3 h · 8 랭크 · done · 트랙 ⑤", e.get("wall_s") == 10800 and e.get("nproc") == 8 and e.get("status") == "done" and e.get("track", "").startswith("⑤"), e)
        f = by.get("nd_ppswap/lob/lobsterout", {})
        ck("⑥ LOBSTER: 1 h · done · 스레드 모름(None) · 트랙 ②", f.get("wall_s") == 3600 and f.get("nproc") is None and f.get("track", "").startswith("②"), f)
        g = by.get("b2o3_ev/s2/ensemble_results.json", {})
        ck("⑦ UMA MD 완주 runtime_min 120 → 2 h · 트랙 ④", g.get("wall_s") == 7200 and g.get("track", "").startswith("④"), g)
        h = by.get("lpscl_glass_main/T550_s3/run_meta.json", {})
        ck("⑧ UMA MD 진행 중: 중간 저장본은 끝난 런이 아니다 · 하위 폴더 최신 기록까지 3 h ≈", h.get("status") == "running/cut" and abs(h.get("wall_s", 0) - 3 * 3600) < 1
           and "lpscl_glass_main/T550_s3/ensemble_results.json" not in by, h)
        ck("⑨ UMA 담금질 30 min · ⑩ UMA 이완 99 s", by.get("lpscl_glass_q/seed5/result.json", {}).get("wall_s") == 1800
           and by.get("wad_s2/V3_s_outer/A/relax/relax_meta.json", {}).get("wall_s") == 99.0)
        ck("⛔음성: 8월에 끝난 출력 · 아무 .out · 깨진 JSON · 무관한 result.json · .save 안 출력은 안 센다",
           not any(k in by for k in ("wad_old/pw.out", "cei_gap/notes.out", "cei_gap/relax_meta.json", "cei_gap/x/result.json", "elastic_m/tmp/x.save/pw.out")))
        ck("트랙 밖 폴더는 버리지 않고 기타로", by.get("misc_run/pw.out", {}).get("track") == OTHER)
        s = summarize(jobs, since, until)
        gpu_in = (9300 + 21 * 3600 + 12 * 3600 + 7200 + 3 * 3600 + 1800 + 99) / 3600
        ck("GPU 잡-시간 합 = 각 GPU 잡의 9월 안 시간 합", abs(s["gpu_job_h"] - gpu_in) < 1e-6, (s["gpu_job_h"], gpu_in))
        ck("GPU 점유(합집합) ≤ 잡-시간 합 (겹친 잡을 두 번 안 센다)", s["gpu_union_h"] <= s["gpu_job_h"] + 1e-9)
        ck("CPU core·h = 4 h×8 + 3 h×8 + LOBSTER 1 h×1(모름) + 기타 1 h×1(모름)", abs(s["cpu_core_h"] - (32 + 24 + 1 + 1)) < 1e-6 and s["cpu_nproc_unknown"] == 2, (s["cpu_core_h"], s["cpu_nproc_unknown"]))
        ck("최장 런 = EXIT 로 세운 탄성 21 h", s["longest"]["rel"] == "elastic_m/strain_23_p.out.stopped_0927", s["longest"])
        ck("union_hours: [0,2]+[1,3]+[5,6] h = 4 h", abs(union_hours([(0, 7200), (3600, 10800), (18000, 21600)]) - 4) < 1e-9)
        txt = report(jobs, since, until)
        ck("보고서: 머리 · 트랙 ①–⑤ · 기타 · ls 줄", all(t in txt for t in ("Campaign total runtime", "① W_ad", "② Nd", "③ glass", "④ crystalline", "⑤ SDCP", OTHER, "-rw")), txt[:200])
        ck("⛔음성 빈 루트 → '출력이 없다' (0 으로 꾸미지 않는다)", "없다" in report(scan([os.path.join(T, "none")], since, until), since, until))
    with tempfile.TemporaryDirectory() as T2:
        R2 = os.path.join(T2, "runs")

        def w2(rel, txt, mt):
            p = os.path.join(R2, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(txt); os.utime(p, (mt, mt)); return p
        ep = lambda s: time.mktime(dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple())
        w2("cei_x/cpu_done/nscf.out", "     Program PWSCF v.7.4.1 starts on 10Sep2026 at 10:00:00\n     Number of MPI processes:                 8\n"
           "     PWSCF        :   1h 0m CPU   1h 0m WALL\n   JOB DONE.\n", ep("2026-09-10 11:00:00"))
        w2("cei_x/gpu_cut/pw.out", "     Program PWSCF v.7.4.1 starts on 11Sep2026 at 10:00:00\n     GPU acceleration is ACTIVE.\n", ep("2026-09-15 10:00:00"))
        w2("cei_x/gpu_late/pw.out", "     Program PWSCF v.7.4.1 starts on 30Sep2026 at 22:00:00\n     GPU acceleration is ACTIVE.\n"
           "     PWSCF        :   4h 0m CPU   4h 0m WALL\n   This run was terminated on:   2:00:00   1Oct2026\n   JOB DONE.\n", ep("2026-10-01 02:00:00"))
        fp = w2("lpscl_glass_main/seed2/T550/ensemble_results.json", json.dumps({"label": "kgy", "runtime_min": 600.0}), ep("2026-09-30 15:51:00"))
        root_ok = os.geteuid() == 0
        if root_ok:
            os.chown(fp, 1003, 1003)
        j2, fo2 = scan([R2], since, until, own_uid=os.geteuid())
        by2 = {j["rel"]: j for j in j2}
        if root_ok:
            ck("주인 uid 1003 (kgy 에서 옮겨 온) 런은 합계에서 빠지고 따로 모인다", "lpscl_glass_main/seed2/T550/ensemble_results.json" not in by2
               and [j["rel"] for j in fo2] == ["lpscl_glass_main/seed2/T550/ensemble_results.json"], (sorted(by2), [j["rel"] for j in fo2]))
            ck("⛔음성 주인 필터를 끄면 (own_uid None) 그 런도 센다", "lpscl_glass_main/seed2/T550/ensemble_results.json" in {j["rel"] for j in scan([R2], since, until)})
            ck("보고서에 '옮겨 온 산출물 — 제외' 줄", "Copied in from other machines" in report(j2, since, until, foreign=fo2))
        else:
            print("  (root 가 아니라 주인 필터 시험 셋은 건너뛴다 — gabia 는 root 로 돈다)")
        rt = report(j2, since, until)
        ck("done 은 (종류, 장치) 별로 센다 — CPU 1 (done 1) · GPU 2 (done 1)", "QE pw.x(CPU) 1 (done 1)" in rt and "QE pw.x(GPU) 2 (done 1)" in rt, rt[-600:])
        s2 = summarize(j2, since, until)
        ck("최장 런 = 끝 줄 있는 런 (4 h · 10월에 끝난 것도 실행시간은 박혀 있다) · 끝 줄 없는 4 일 ≈ 은 따로",
           s2["longest"]["rel"] == "cei_x/gpu_late/pw.out" and s2["longest_approx"]["rel"] == "cei_x/gpu_cut/pw.out", (s2["longest"], s2["longest_approx"]))
        blk = rt.split("② Nd cathode interface (CEI)", 1)[1]
        ck("대표 파일은 기간 안에 끝난 것 먼저 (10월에 끝난 출력은 뒤로)", blk.find("gpu_cut/pw.out") < blk.find("gpu_late/pw.out") and blk.find("gpu_cut/pw.out") >= 0, blk[:500])
        ck("highT_reseed 폴더는 ④", track_of("highT_reseed_221").startswith("④"))
        w2("wad_probe/V5_far/probe.out", "     Program PWSCF v.7.4.1 starts on 25Sep2026 at 20:00:00\n     Number of MPI processes:                 4\n"
           "     Estimated max dynamical RAM per process >      27.25 GB\n     Estimated total dynamical RAM >     108.99 GB\n", ep("2026-09-25 20:00:30"))
        w2("wad_probe/V5_cut/pw.out", "     Program PWSCF v.7.4.1 starts on 25Sep2026 at 20:00:00\n     Estimated max dynamical RAM per process >      27.25 GB\n"
           "     iteration #  1     ecut=    70.00 Ry     beta= 0.20\n", ep("2026-09-25 21:00:00"))
        j3 = {j["rel"]: j for j in scan([R2], since, until)}
        ck("메모리 프로브 (추정 줄만 · SCF 반복 0 · 끝 줄 없음) = probe", j3.get("wad_probe/V5_far/probe.out", {}).get("status") == "probe", j3.get("wad_probe/V5_far/probe.out"))
        ck("⛔음성 SCF 반복이 있으면 probe 가 아니라 running/cut", j3.get("wad_probe/V5_cut/pw.out", {}).get("status") == "running/cut", j3.get("wad_probe/V5_cut/pw.out"))
        ck("sei_* · li2s_layer 는 이름 붙은 묶음 (기타 아님)", track_of("sei_control").startswith("SEI") and track_of("g1_li2s_layer1").startswith("LPSCl@Li2S") and track_of("misc") == OTHER)
    # ── neb.x GPU 추정 (2026-11-02) — 형제 끝점 이완이 GPU 면 GPU · 없으면 CPU 그대로 ──────────────────────
    import tempfile as _tf
    with _tf.TemporaryDirectory() as td:
        nb = "     Program NEB v.7.4.1 starts on 31Oct2026 at 15:25:18\n     Number of MPI processes:                 1\n"
        for sub, sib in (("g", "     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank\n"), ("c", "     Program PWSCF v.7.4.1 starts\n")):
            os.makedirs(os.path.join(td, sub, "ep_initial"))
            open(os.path.join(td, sub, "neb.out"), "w").write(nb)
            open(os.path.join(td, sub, "ep_initial", "relax.out"), "w").write(sib)
        rg = parse_qe(os.path.join(td, "g", "neb.out"), nb, nb)
        rc = parse_qe(os.path.join(td, "c", "neb.out"), nb, nb)
        ck("neb.x: 끝점 이완이 GPU 면 GPU 로 세고 추정 표시", rg["gpu"] and rg["gpu_inferred"], rg)
        ck("⛔음성 neb.x: 형제 출력에 GPU 줄이 없으면 CPU 그대로 (추정 안 함)", (not rc["gpu"]) and not rc["gpu_inferred"], rc)
    # ── --tracks (2026-11-02 · 10 월판) — 바꿔 끼운 지도가 실제로 쓰이는가 · 틀린 지도는 거부하는가 ─────────
    import tempfile
    global TRACKS
    keep = TRACKS
    with tempfile.TemporaryDirectory() as td:
        good = os.path.join(td, "t.json")
        json.dump([["① glass", "^(lpscl_glass|li2s_k222)"], ["③ SEI", "^(sei_|li2s_neb|li2s444)"]], open(good, "w"))
        try:
            TRACKS = load_tracks(good)
            ck("--tracks: 바꾼 지도로 나눈다 (li2s_k222 → ① · li2s444 → ③ · elastic → 기타)",
               track_of("li2s_k222_gabia_2026_10_23") == "① glass" and track_of("li2s444_memprobe_1027") == "③ SEI"
               and track_of("elastic_modelc_2x") == OTHER)
            s3 = summarize([], 0, 1)
            ck("--tracks: 요약의 트랙 목록도 바꾼 지도를 따른다", list(s3["tracks"]) == ["① glass", "③ SEI", OTHER], list(s3["tracks"]))
        finally:
            TRACKS = keep
        ck("--tracks 를 안 주면 9 월 기본 지도 그대로 (li2s_layer → LPSCl@Li2S)", track_of("li2s_layer1").startswith("LPSCl@Li2S"))
        for nm, body in (("bad_re", [["x", "("]]), ("bad_shape", [["only-name"]]), ("dup", [["a", "^a"], ["a", "^b"]]),
                         ("other", [[OTHER, "^z"]]), ("empty", [])):
            bp = os.path.join(td, nm + ".json"); json.dump(body, open(bp, "w"))
            try:
                load_tracks(bp); refused = False
            except ValueError:
                refused = True
            ck(f"⛔음성 --tracks {nm} 는 거부", refused)
    # 2026-12-01 — UMA 어닐 (run_anneal · anneal_results.json): 구조마다 잡 하나 · 마지막 기록에서 거꾸로 이어 붙인 구간 (≈)
    with tempfile.TemporaryDirectory() as T4:
        R4 = os.path.join(T4, "runs")
        ep = lambda s: time.mktime(dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple())

        def w4(rel, obj, mt):
            p = os.path.join(R4, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(obj if isinstance(obj, str) else json.dumps(obj)); os.utime(p, (mt, mt)); return p
        w4("b2o3_bo_x/s8_anneal/anneal_results.json", {"results": [
            {"name": "c1", "status": "converged", "t_md_s": 3600.0, "t_relax_s": 120.0},
            {"name": "c2", "status": "unconverged", "t_md_s": 3600.0, "t_relax_s": 0},
            {"name": "c3", "status": "failed", "error": "x"},                       # 시간 없음 → 뺀다
            {"name": "c4", "status": "converged", "t_md_s": -5, "t_relax_s": 0}]},   # 음수 → 뺀다
           ep("2026-11-12 12:00:00"))
        w4("b2o3_bo_x/bad/anneal_results.json", {"results": "not-a-list"}, ep("2026-11-12 12:00:00"))
        w4("b2o3_bo_x/broken/anneal_results.json", "{broken", ep("2026-11-12 12:00:00"))
        j4 = scan([R4], _day("2026-11-01"), _day("2026-12-01"))
        b4 = {j["rel"]: j for j in j4}
        base = "b2o3_bo_x/s8_anneal/anneal_results.json"
        ck("UMA 어닐: 시간 있는 구조 2 개만 잡 (실패 · 음수 시간 · 목록 아님 · 깨진 JSON 은 뺀다)",
           sorted(b4) == [base + "#c1", base + "#c2"], sorted(b4))
        c1, c2 = b4.get(base + "#c1", {}), b4.get(base + "#c2", {})
        ck("UMA 어닐: 마지막 구조가 파일 마지막 기록에 끝나고 앞 구조는 그 앞에 이어 붙는다 (≈ · GPU · 상태 대응)",
           c2.get("end") == ep("2026-11-12 12:00:00") and c1.get("end") == c2.get("start") and c1.get("wall_s") == 3720.0
           and c1.get("status") == "done" and c2.get("status") == "unconverged" and c1.get("approx") and c1.get("gpu"), (c1, c2))
        t4 = report(j4, _day("2026-11-01"), _day("2026-12-01"))
        ck("보고서 잡 종류 줄에 UMA anneal 2", "UMA anneal 2" in t4, t4[:400])
        # ⛔ 2026-12-01 사고 재현: 런 폴더 안 git worktree 의 db/raw 사본 · .git 없는 db/raw 사본은 잡이 아니다 (건너뛴 목록은 찍는다)
        qe = ("     Program PWSCF v.7.4.1 starts on 10Sep2026 at 10:00:00\n     GPU acceleration is ACTIVE.\n"
              "     PWSCF        :   1h CPU   1h 0m WALL\n   JOB DONE.\n")
        w4("b2o3_bo_x/dft_src_v2/.git", "gitdir: /data/work/repo/.git/worktrees/dft_src_v2\n", ep("2026-11-14 10:00:00"))
        w4("b2o3_bo_x/dft_src_v2/db/raw/old_neb/c444/pw.out", qe, ep("2026-11-14 10:00:00"))
        w4("b2o3_bo_x/dft_src_v2/db/raw/b2o3_bo_stage1/anneal_results.json",
           {"results": [{"name": "z", "status": "converged", "t_md_s": 9999.0, "t_relax_s": 1.0}]}, ep("2026-11-14 10:00:00"))
        w4("b2o3_bo_x/plain_copy/db/raw/old/pw.out", qe, ep("2026-11-14 10:00:00"))
        w4("b2o3_bo_x/dft_src_v3/.git", "gitdir: /data/work/repo/.git/worktrees/dft_src_v3\n", ep("2026-11-14 10:00:00"))
        w4("b2o3_bo_x/dft_src_v3/runs/legacy/pw.out", qe, ep("2026-11-14 10:00:00"))   # db/raw 밖 — .git 규칙만 잡는다
        w4("b2o3_bo_x/sp/real/pw.out", qe.replace("10Sep2026", "14Nov2026"), ep("2026-11-14 11:00:00"))
        j5 = scan([R4], _day("2026-11-01"), _day("2026-12-01"))
        r5 = sorted(j["rel"] for j in j5)
        ck("⛔음성 git worktree · db/raw 사본 안의 출력은 잡이 아니다 (진짜 잡만 · 어닐 2 + pw 1)",
           r5 == sorted([base + "#c1", base + "#c2", "b2o3_bo_x/sp/real/pw.out"]), r5)
        t5 = report(j5, _day("2026-11-01"), _day("2026-12-01"))
        ck("건너뛴 체크아웃 · 사본은 조용히 버리지 않고 보고서에 찍는다",
           "Skipped" in t5 and "b2o3_bo_x/dft_src_v2" in t5 and "b2o3_bo_x/dft_src_v3" in t5 and "plain_copy/db/raw" in t5, t5[:600])
    print(f"{'✅' if bad == 0 else '⛔'} gpu_runtime_tally selftest {ok}/{ok + bad} 통과")
    return 0 if bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--roots", nargs="+", default=["/data/work/runs", "/root/work/runs"])
    ap.add_argument("--since", help="YYYY-MM-DD (포함)")
    ap.add_argument("--until", help="YYYY-MM-DD (제외)")
    ap.add_argument("--keys", type=int, default=3, help="트랙마다 찍을 대표 출력 파일 수")
    ap.add_argument("--title", default="GABIA GPU SERVER (RTX A6000)")
    ap.add_argument("--json", help="잡 목록을 JSON 으로도 저장")
    ap.add_argument("--all-owners", action="store_true", help="파일 주인이 달라도(다른 기계에서 옮겨 온 산출물) 센다 — 기본은 뺀다")
    ap.add_argument("--tracks", help="트랙 지도 JSON ([[이름, 정규식], …]) — 없으면 9 월 기본 TRACKS")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.tracks:
        global TRACKS
        try:
            TRACKS = load_tracks(a.tracks)
        except (OSError, ValueError) as e:
            ap.error(f"--tracks: {e}")
    if not (a.since and a.until):
        ap.error("--since · --until 이 필요하다")
    since, until = _day(a.since), _day(a.until)
    jobs, foreign = scan(a.roots, since, until, own_uid=None if a.all_owners else os.geteuid())
    print(report(jobs, since, until, a.keys, a.title, foreign))
    if a.json:
        json.dump([{k: v for k, v in j.items() if k != "root"} for j in jobs], open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
