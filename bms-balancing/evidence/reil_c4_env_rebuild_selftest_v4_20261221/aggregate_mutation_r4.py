"""변이 증명 조각 (mutation_proof_r4_<N>_summary.json) 을 합쳐 README §6-2 · 요청서 v4 · 원장의 수를 낸다 (읽기만 · 주 세션이 쓰는 v3 판
aggregate_mutation_r3.py 의 꼴 — v4: 조각 수는 인자 (기본 3 · 2 차) · 1 … N 을 차례로 찾고 빠진 조각을 보임 · 대조군 = 228 사례 · 겹친 변이 · 목록 밖 변이 ·
조각마다 기록 meta (mutation_proof_r4_<N>.meta.txt) 의 rc 0 · stderr 0 B · 그때의 시험 도구 바이트 = 지금 이 폴더의 바이트 · 대상 코드 sha = 아래 고정값 ·
변이마다 요약의 기대 사례 (must) = 지금 목록의 기대 · 기대 합 = 목록의 기대 합 (388) 을 함께 본다).
v4 판 2 차 (2026-12-21 · 주 세션 검토 MS-1–3): 대상 실행기 고정값 · 사례 224 · 기본 조각 3 · 변이 225 로만 바꿨다 (판정은 그대로).
v4 판 3 차 (2026-12-21 · 주 세션 검토 MS-4): 대상 실행기 고정값 (3 차 판) · 사례 228 · 변이 232 (기대 합 388) 으로만 바꿨다 (판정은 그대로).

  /usr/bin/python3.11 -I -B aggregate_mutation_r4.py <시험 폴더> [조각 수 (기본 3)]

출력은 stdout 만 (파일을 쓰지 않는다). rc 0 = 조각 모두 있음 · 변이 이름 = 변이 목록 232 와 같음 (겹침 0) · 모두 잡힘 · 대조군 모두 228 / 228 · 표지 0 ·
stderr 0 B · 시험 틀 예외 0 · meta 이상 0 · 기대 목록 어긋남 0. 아니면 rc 1 (수는 그대로 찍는다).
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

D = Path(sys.argv[1])
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3
CASES = 228
PIN = {"bms-balancing/scripts/reil_c4_env_rebuild_run.py": "e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4",
       "bms-balancing/scripts/reil_c4_env_rebuild_harness.py": "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528"}   # 요청서 v4 의 대상 (3 차 하위 작업 끝 sha)
TOOL = "in <시험 폴더>/"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "(없음)"


def meta_problems(n: int) -> list:
    """조각 n 의 기록 meta: rc 0 · stderr 0 B · 시험 도구 (LOCAL) 줄마다 그때 sha = 지금 이 폴더의 sha · mutation_proof_runner · selftest_runner 줄이 있음 · 대상 코드 둘 = PIN."""
    p = D / f"mutation_proof_r4_{n}.meta.txt"
    if not p.is_file():
        return [f"조각 {n}: meta 없음 ({p.name})"]
    kv = {}
    for ln in p.read_text(encoding="utf-8").splitlines():
        k, sep, v = ln.partition(": ")
        if sep and k not in kv:
            kv[k] = v
    bad = []
    if kv.get("rc") != "0":
        bad.append(f"조각 {n}: meta rc {kv.get('rc')!r}")
    if not (kv.get("stderr") or "").startswith("0 B "):
        bad.append(f"조각 {n}: meta stderr {kv.get('stderr')!r}")
    for need in ("mutation_proof_runner.py", "selftest_runner.py", "sandbox_lib.py"):
        if TOOL + need not in kv:
            bad.append(f"조각 {n}: meta 에 {need} 줄 없음")
    for k, v in kv.items():
        if k.startswith(TOOL) and v != f"sha256 {sha(D / k[len(TOOL):])}":
            bad.append(f"조각 {n}: {k[len(TOOL):]} 가 기록 뒤 바뀜 (meta {v[:19]}… · 지금 {sha(D / k[len(TOOL):])[:12]}…)")
    for rel, want_sha in PIN.items():
        if kv.get(f"in {rel}") != f"sha256 {want_sha}":
            bad.append(f"조각 {n}: 대상 {rel.rsplit('/', 1)[-1]} sha 가 고정값이 아님 ({(kv.get(f'in {rel}') or '없음')[:19]})")
    return bad


print(f"aggregate_mutation_r4.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}")
spec = importlib.util.spec_from_file_location("mpr_for_ids", D / "mutation_proof_runner.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
want = [M.mutant_id(m[0]) for m in M.MUTANTS]
must_now = {M.mutant_id(m[0]): list(m[2]) for m in M.MUTANTS}
want_exp = sum(len(v) for v in must_now.values())
print(f"mutation_proof_runner.py sha256 {hashlib.sha256((D / 'mutation_proof_runner.py').read_bytes()).hexdigest()} · 변이 목록 {len(want)} · 기대 합 {want_exp}")
meta_bad, must_bad = [], []
rows, tot = [], {"mut": 0, "caught": 0, "exp": 0, "fail": 0, "unr": 0, "other": 0, "extra_mut": 0, "extra_cases": 0,
                  "extra_unr": 0, "ctrl_ok": 0, "markers": 0, "stderr": 0, "errors": 0, "setup": 0}
names, missing = [], []
for n in range(1, N + 1):
    p = D / f"mutation_proof_r4_{n}_summary.json"
    if not p.is_file():
        print(f"조각 {n}: 요약 없음")
        missing.append(n)
        continue
    raw = p.read_bytes()
    print(f"입력 {p.name}: {len(raw)} B · sha256 {hashlib.sha256(raw).hexdigest()}")
    meta_bad += meta_problems(n)
    d = json.loads(raw.decode("utf-8"))
    res = d["results"]
    ctrl = [x for x in res if x.get("control")]
    muts = [x for x in res if not x.get("control")]
    c = {"mut": len(muts), "caught": sum(1 for x in muts if x.get("ok")), "exp": 0, "fail": 0, "unr": 0, "other": 0,
         "extra_mut": 0, "extra_cases": 0, "extra_unr": 0, "setup": 0}
    for x in muts:
        names.append(x["name"].split()[0])
        if x["name"].split()[0] in must_now and list(x.get("must") or []) != must_now[x["name"].split()[0]]:
            must_bad.append(x["name"].split()[0])
        if x.get("setup_error"):
            c["setup"] += 1
        c["exp"] += len(x.get("expected", {}))
        c["fail"] += len(x.get("expected_fail_executed", []))
        c["unr"] += len(x.get("expected_unreached", []))
        c["other"] += len(x.get("expected_still_pass", [])) + len(x.get("expected_missing", []))
        ex = x.get("extra", [])
        if ex:
            c["extra_mut"] += 1
            c["extra_cases"] += len(ex)
        tot["markers"] += len(x.get("markers_before", [])) + len(x.get("markers_after", []))
        tot["stderr"] += x.get("stderr_bytes", 0)
        tot["errors"] += len(x.get("errors") or [])
        unr_all = (x.get("counts") or {}).get("UNREACHED", 0)          # 덤까지 포함한 UNREACHED — 기대 몫을 빼면 덤의 UNREACHED
        c["extra_unr"] += unr_all - len(x.get("expected_unreached", []))
    ok_ctrl = len(ctrl) == 1 and ctrl[0]["ok"] and ctrl[0].get("counts") == {"PASS": CASES, "FAIL": 0, "UNREACHED": 0}
    for x in ctrl:
        tot["markers"] += len(x.get("markers_before", [])) + len(x.get("markers_after", []))
        tot["stderr"] += x.get("stderr_bytes", 0)
        tot["errors"] += len(x.get("errors") or [])
    rows.append((n, c, ctrl[0]["last"] if ctrl else None, ctrl[0]["elapsed_s"] if ctrl else None, ok_ctrl, d.get("quick")))
    for k in c:
        tot[k] += c[k]
    tot["ctrl_ok"] += int(ok_ctrl)
for n, c, last, el, ok, quick in rows:
    print(f"조각 {n}: 변이 {c['mut']} · 잡힘 {c['caught']} · 기대 {c['exp']} = 실행된 FAIL {c['fail']} + UNREACHED {c['unr']} (+ 그 밖 {c['other']}) · "
          f"덤 변이 {c['extra_mut']} (사례 {c['extra_cases']} · 그중 UNREACHED {c['extra_unr']}) · 설정 실패 {c['setup']} · 대조군 ok={ok} ({last} · {el} s) · quick={quick}")
dup = sorted({x for x in names if names.count(x) > 1})
absent = [x for x in want if x not in names]
foreign = sorted(set(names) - set(want))
print(f"합: 변이 {tot['mut']} · 잡힘 {tot['caught']} · 기대 {tot['exp']} = 실행된 FAIL {tot['fail']} + UNREACHED {tot['unr']} (+ 그 밖 {tot['other']}) · "
      f"덤 변이 {tot['extra_mut']} (사례 {tot['extra_cases']} · 그중 UNREACHED {tot['extra_unr']}) · 설정 실패 {tot['setup']} · 대조군 {tot['ctrl_ok']} / {len(rows)} · "
      f"표지 {tot['markers']} · stderr {tot['stderr']} B · 예외 {tot['errors']}")
print(f"변이 이름 {len(names)} · 겹침 {dup} · 목록에서 빠짐 {len(absent)} {absent[:12]} · 목록 밖 {foreign} · 요약 없는 조각 {missing}")
print(f"meta 이상 {len(meta_bad)}" + "".join(f"\n  {x}" for x in meta_bad))
print(f"기대 목록 어긋남 (요약의 must ≠ 지금 목록) {len(must_bad)} {must_bad[:12]} · 기대 합 {tot['exp']} / 목록 {want_exp}")
good = (not missing and not dup and not absent and not foreign and tot["caught"] == tot["mut"] == len(want) and tot["ctrl_ok"] == len(rows) == N
        and tot["markers"] == 0 and tot["stderr"] == 0 and tot["errors"] == 0 and tot["setup"] == 0 and tot["other"] == 0 and not any(q for *_, q in rows)
        and not meta_bad and not must_bad and tot["exp"] == want_exp)
print("판정: " + ("모두 잡힘 (rc 0)" if good else "미완 · 놓침 · 이상 있음 (rc 1)"))
sys.exit(0 if good else 1)
