#!/usr/bin/env bash
# watch_k1_queue.sh — K1 α(T) 캠페인 큐 (tools/modelc_v3/disorder_ensemble_diffusion.py --k1 queue) 감시 · 서버매니저 ⑤ 꼴 (개정 6 · kgy).
#   watch -n 30 'K1_TMUX=k1_q bash $HOME/work/runs/watch_k1_queue.sh $HOME/work/runs/<캠페인 루트>'
#   bash watch_k1_queue.sh --selftest      # 가짜 루트로 단계 표 · 지금 줄 · 결정 대기 · 경고 · 값 안 냄 (음성 포함)
# 읽는 것 (쓰지 않는다): <루트>/k1_plan.json (봉인 순서 · 무리) · k1_ledger.jsonl (런 상태 · GPU-h) · k1_env_reference.json ·
#   k1_stop.json · runs/<런>[__a<시도>]/thermo.csv 의 마지막 줄 (t_ps · phase · T_K 만) · logs/queue_*.log (가장 최근 것) · nvidia-smi 카드 전체.
# 못 하는 것: 부피 · 압력 · 에너지 값을 화면에 내지 않는다 (판독 전 결과 안 보기 — 판정은 k1_alpha.py 판독이 결과 전 규칙으로 한다) ·
#   런 상태는 장부 규칙 (k1_alpha.run_state) 을 따라 다시 센 것이라 장부가 깨지면 '⚠ 장부' 줄만 낸다 · 결정이 필요한지는 큐 로그의 ⏸ 줄로만 안다 ·
#   주소 · 계정을 찍지 않는다 · 경로는 ~ 로 줄인다.
set -u

show() {
  local R="$1" t
  echo "══ K1 α(T) 큐 · ${K1_MACHINE:-kgy} · $(date '+%m-%d %H:%M:%S') ══"
  local name="${K1_TMUX:-k1_q}" up=0
  if [ -n "${FAKE_TMUX+x}" ]; then t="$FAKE_TMUX"; elif tmux has-session -t "$name" 2>/dev/null; then t=up; else t=down; fi
  if [ "$t" = up ]; then echo "tmux   $name · 돌고 있음"; up=1; else echo "tmux   $name 없음 — 끝났거나 멈췄다"; fi
  case $R in "$HOME"/*) echo "폴더   ~${R#$HOME}";; *) echo "폴더   $R";; esac
  [ -f "$R/k1_plan.json" ] || { echo "봉인   아직 없음 (plan seal 전)"; return 0; }
  local gpu=""
  if [ -n "${FAKE_SMI+x}" ]; then gpu="$FAKE_SMI"; else gpu=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1); fi
  UP=$up GPU="$gpu" "${PY:-python3}" - "$R" <<'PY'
import json, os, sys, glob, re
R = sys.argv[1]
up = os.environ.get("UP") == "1"
plan = json.load(open(os.path.join(R, "k1_plan.json")))
S = plan["sealed"]
dec = plan.get("decisions") or []
print(f"봉인   해시 {plan.get('sealed_sha256', '?')[:12]}… · ① {len(S['stop_order']['1'])} · ② {len(S['stop_order']['2'])} 런 · 결정 {len(dec)} 건"
      + (f" (마지막 {dec[-1].get('key')})" if dec else ""))
ref = os.path.join(R, "k1_env_reference.json")
if os.path.exists(ref):
    try:
        print(f"지문   첫 잡 기준 있음 ({json.load(open(ref)).get('utc', '?')})")
    except Exception:                                                    # noqa: BLE001
        print("⚠      k1_env_reference.json 을 못 읽는다")
else:
    print("지문   첫 잡 기준 없음 (첫 잡 전)")
rows, bad = [], None
lp = os.path.join(R, "k1_ledger.jsonl")
if os.path.exists(lp):
    for i, ln in enumerate(open(lp), 1):
        if ln.strip():
            try:
                rows.append(json.loads(ln))
            except json.JSONDecodeError:
                bad = i
def state(rid):                                                         # k1_alpha.run_state 와 같은 규칙
    last = {}
    for r in rows:
        if r.get("run_id") != rid or r.get("status") in ("running", "crashed"):
            continue
        if r.get("status") == "missing":
            return "missing"
        last[int(r.get("attempt", 1))] = r.get("status")
    if any(v == "done" for v in last.values()):
        return "done"
    f = sum(1 for v in last.values() if v in ("g2_fail", "failed"))
    return "missing" if f >= 2 else ("retry" if f == 1 else "pending")
order = list(S["stop_order"]["1"]) + list(S["stop_order"]["2"])
cur = next((rid for rid in order if state(rid) in ("pending", "retry")), None)
NAME = {("stage0", "eos"): "G1 EOS", ("stage0", "phonons"): "G9 포논", ("stage0", "md"): "G-mode NVT", ("anneal", "anneal"): "담금질",
        ("pilot", "md"): "파일럿", ("stage0", "gmode"): "G-mode 판독", ("main", "md"): "주", ("G8", "md"): "G8 UMA", ("G8", "external"): "G8 DFT",
        ("C1", "md"): "C1", ("C2", "md"): "C2", ("outer", "md"): "바깥", ("C3", "anneal"): "C3 담금질", ("C3", "md"): "C3", ("C4", "md"): "C4",
        ("C5", "md"): "C5", ("C6", "anneal"): "C6 담금질", ("C6", "md"): "C6"}
def groups(ids):
    out = []
    for rid in ids:
        s = S["runs"].get(rid, {})
        key = NAME.get((s.get("group"), s.get("kind")), f"{s.get('group')}/{s.get('kind')}")
        if out and out[-1][0] == key:
            out[-1][1].append(rid)
        else:
            out.append((key, [rid]))
    parts = []
    for key, ids_ in out:
        st = [state(r) for r in ids_]
        mark = ""
        if cur in ids_:
            mark = "진행" if up else "멈춤"
        if len(ids_) == 1:
            lab = {"done": "끝", "missing": "결측"}.get(st[0]) or mark or "대기"
            parts.append(f"{key} [{lab}]")
        else:
            nd, nm = st.count("done"), st.count("missing")
            parts.append(f"{key} {nd}/{len(ids_)}" + (f" (결측 {nm})" if nm else "") + (f" [{mark}]" if mark else ""))
    return " · ".join(parts)
print(f"단계   ① {groups(S['stop_order']['1'])}")
print(f"       ② {groups(S['stop_order']['2'])}")
if cur:
    s = S["runs"].get(cur, {})
    dirs = sorted(glob.glob(os.path.join(R, "runs", cur)) + glob.glob(os.path.join(R, "runs", cur + "__a*")), key=os.path.getmtime)
    th = os.path.join(dirs[-1], "thermo.csv") if dirs else None
    line = f"지금   {cur} · {s.get('kind')}" + (" (재시도)" if state(cur) == "retry" else "")
    if th and os.path.exists(th):
        try:
            hdr, last = None, None
            for ln in open(th):
                if hdr is None and ln.startswith("step"):
                    hdr = ln.strip().split(",")
                elif ln.strip() and hdr:
                    last = ln.strip().split(",")
            if hdr and last:
                d = dict(zip(hdr, last))
                line += f" · t {float(d['t_ps']):.1f} ps · {d.get('phase', '?')} · T {float(d['T_K']):.0f} K"
        except Exception as e:                                           # noqa: BLE001
            line += f" · thermo 못 읽음 ({type(e).__name__})"
    print(line)
logs = sorted(glob.glob(os.path.join(R, "logs", "queue_*.log")), key=os.path.getmtime)
L = open(logs[-1], errors="replace").read().splitlines() if logs else []
wait = [x for x in L if x.startswith("⏸")]
stop = [x for x in L if x.startswith("⛔")]
tb = [i for i, x in enumerate(L) if x.startswith("Traceback") or re.match(r"^[A-Za-z0-9_.]*(Error|Exception|RefuseStart|StopReadout|MissingDecision|CampaignStopped)\b", x)]
if wait and (not up) and (not L or L[-1].startswith("⏸") or L[-1] == wait[-1]):
    print(f"결정   {wait[-1][:200]}")
for x in stop[-1:]:
    print(f"⚠      {x[:200]}")
if tb:
    print(f"⚠      큐 로그 오류: {L[tb[-1]][:180]}" + (f" — {L[-1][:120]}" if L and tb[-1] != len(L) - 1 else ""))
if bad:
    print(f"⚠      장부 {bad} 째 줄이 깨졌다 — 큐가 새 런을 시작하지 않는다")
if os.path.exists(os.path.join(R, "k1_stop.json")):
    try:
        k = json.load(open(os.path.join(R, "k1_stop.json")))
        print(f"⚠      k1_stop.json — {k.get('why', '?')} · 다음 런 {k.get('next_run', '?')}")
    except Exception:                                                    # noqa: BLE001
        print("⚠      k1_stop.json 을 못 읽는다")
cum = sum(float(r.get("gpu_h") or 0.0) for r in rows if r.get("status") != "running")
print(f"비용   누적 {cum:.2f} GPU-h / 상한 {float(S['cap_gpu_h']):.0f} (장부 {len(rows)} 행)")
g = os.environ.get("GPU", "")
m = re.match(r"\s*(\d+)\s*,\s*(\d+)", g)
if m:
    print(f"GPU    지금 {int(m.group(1)) / 1024:.1f} GB / {int(m.group(2)) / 1024:.0f} (카드 전체 — 다른 사람 화면 앱 포함)")
if not up:
    why = (wait[-1] if wait and L and L[-1] == wait[-1] else stop[-1] if stop else L[-1] if L else "로그 없음")
    if cur is None:
        print("끝     봉인 순서의 런이 모두 끝났다 (결측 포함) — 판독은 k1_alpha.py readout")
    elif not (wait and L and L[-1] == wait[-1]) and not stop and not tb:
        print(f"⚠      큐가 멈췄는데 ⏸ · ⛔ 이유 줄이 없다 — 로그 마지막: {why[:150]}")
    else:
        print(f"끝     큐 멈춤 — {why[:180]}")
PY
}

selftest() {
  local T ok=0 bad=0 o; T=$(mktemp -d)
  chk() { if echo "$o" | grep -q -- "$2"; then ok=$((ok + 1)); else bad=$((bad + 1)); echo "  ✗ $1 — '$2' 없음"; echo "$o" | sed 's/^/      /'; fi; }
  nchk() { if echo "$o" | grep -q -- "$2"; then bad=$((bad + 1)); echo "  ✗ [음성] $1 — '$2' 가 나왔다"; else ok=$((ok + 1)); fi; }
  local R="$T/work/runs/k1_alpha_kgy"; mkdir -p "$R/runs" "$R/logs"
  o=$(HOME="$T" FAKE_TMUX=down FAKE_SMI="3845, 24576" show "$R"); chk "봉인 전" "봉인   아직 없음"
  python3 - "$R" <<'PY'
import json, sys
R = sys.argv[1]
o1 = ["g1_eos", "g9_phonons", "gmode_nvt_T253.15", "gmode_nvt_T293.15", "gmode_nvt_T333.15", "anneal_c1", "anneal_c2", "anneal_c3",
      "pilot_c1_T333.15", "gmode_eval", "main_c3_T333.15", "main_c1_T293.15"]
o2 = ["main_c3_T233.15", "anneal_c3x3"]
gk = {"g1_eos": ("stage0", "eos"), "g9_phonons": ("stage0", "phonons"), "gmode_eval": ("stage0", "gmode"), "pilot_c1_T333.15": ("pilot", "md"),
      "anneal_c3x3": ("C3", "anneal"), "main_c3_T233.15": ("outer", "md")}
runs = {}
for r in o1 + o2:
    g, k = gk.get(r, ("stage0", "md") if r.startswith("gmode_nvt") else ("anneal", "anneal") if r.startswith("anneal") else ("main", "md"))
    runs[r] = {"run_id": r, "group": g, "kind": k}
json.dump({"sealed": {"stop_order": {"1": o1, "2": o2}, "runs": runs, "cap_gpu_h": 450.0}, "sealed_sha256": "bb6aa11d2b564caa" + "0" * 48,
           "decisions": []}, open(f"{R}/k1_plan.json", "w"))
PY
  # ① 첫 잡 도는 중: G1 끝 · G9 진행 · 지문 있음 · 장부 1 행
  echo '{"fingerprint": {}, "utc": "2026-12-07T01:00:00Z"}' > "$R/k1_env_reference.json"
  echo '{"run_id": "g1_eos", "attempt": 1, "status": "done", "gpu_h": 0.4}' > "$R/k1_ledger.jsonl"
  printf '  [g1_eos] 8 부피\n' > "$R/logs/queue_first.log"
  o=$(HOME="$T" FAKE_TMUX=up FAKE_SMI="9100, 24576" show "$R")
  chk "머리" "══ K1 α(T) 큐 · kgy"; chk "tmux" "tmux   k1_q · 돌고 있음"; chk "폴더 ~" "폴더   ~/work/runs/k1_alpha_kgy"
  chk "봉인 줄" "봉인   해시 bb6aa11d2b56… · ① 12 · ② 2 런 · 결정 0 건"; chk "지문" "지문   첫 잡 기준 있음"
  chk "단계 G1 끝 · G9 진행" "① G1 EOS \[끝\] · G9 포논 \[진행\] · G-mode NVT 0/3"; chk "지금" "지금   g9_phonons · phonons"
  chk "비용" "비용   누적 0.40 GPU-h / 상한 450 (장부 1 행)"; chk "GPU" "GPU    지금 8.9 GB / 24"; nchk "[음성] 도는 중엔 끝 줄 없음" "끝     "
  # ② 첫 잡이 결정 앞에서 멈춤 (⏸) — G9 끝 · G-mode NVT 첫 런 앞
  echo '{"run_id": "g9_phonons", "attempt": 1, "status": "done", "gpu_h": 1.1}' >> "$R/k1_ledger.jsonl"
  printf '⏸ gmode_nvt_T253.15: G1 통과 결정이 없다 — G1 이 떨어지거나 아직이면 MD 를 던지지 않는다 (§4 G1)\n' >> "$R/logs/queue_first.log"
  o=$(HOME="$T" FAKE_TMUX=down FAKE_SMI="3845, 24576" show "$R")
  chk "결정 대기 줄" "결정   ⏸ gmode_nvt_T253.15: G1 통과 결정이 없다"; chk "멈춤 표지" "G-mode NVT 0/3 \[멈춤\]"; chk "끝 줄" "끝     큐 멈춤 — ⏸ gmode_nvt_T253.15"
  chk "비용 둘" "누적 1.50 GPU-h"
  # ③ MD 진행: thermo 마지막 줄에서 t · phase · T 만 (V · P 는 안 낸다)
  printf '{"key": "g1", "value": true}\n' > /dev/null
  python3 - "$R" <<'PY'
import json, sys
R = sys.argv[1]
p = json.load(open(f"{R}/k1_plan.json")); p["decisions"] = [{"key": "g1", "value": True}]; json.dump(p, open(f"{R}/k1_plan.json", "w"))
PY
  mkdir -p "$R/runs/gmode_nvt_T253.15"; printf 'step,t_ps,phase,V_A3,P_total_GPa,P_pot_GPa,T_K,E_kin_eV\n0,0.0,eq,7777.7,0.123,0.1,253.1,1.7\n500,5.0,eq,7788.8,-0.456,0.1,252.6,1.69\n' > "$R/runs/gmode_nvt_T253.15/thermo.csv"
  o=$(HOME="$T" FAKE_TMUX=up FAKE_SMI="5000, 24576" show "$R")
  chk "MD 지금 줄" "지금   gmode_nvt_T253.15 · md · t 5.0 ps · eq · T 253 K"; chk "결정 1 건" "결정 1 건 (마지막 g1)"
  nchk "[음성] 부피 값 안 냄" "7788"; nchk "[음성] 압력 값 안 냄" "0.456"; nchk "[음성] 도는 중엔 결정 대기 줄 없음" "결정   ⏸"
  # ③b [음성] G2 한 번 실패 → 재시도 (끝으로 세지 않는다 · k1_alpha.run_state 규칙)
  echo '{"run_id": "gmode_nvt_T253.15", "attempt": 1, "status": "g2_fail", "gpu_h": 0.3}' >> "$R/k1_ledger.jsonl"
  o=$(HOME="$T" FAKE_TMUX=up FAKE_SMI="5000, 24576" show "$R")
  chk "[음성] G2 실패 → 재시도" "지금   gmode_nvt_T253.15 · md (재시도)"; chk "[음성] 재시도는 끝이 아니다" "G-mode NVT 0/3 \[진행\]"
  head -2 "$R/k1_ledger.jsonl" > "$R/l2" && mv "$R/l2" "$R/k1_ledger.jsonl"
  # ④ [음성] 이유 없이 멈춤 + Traceback · 장부 깨짐 · k1_stop.json
  printf 'Traceback (most recent call last):\nRuntimeError: CUDA error: an illegal memory access was encountered\n' >> "$R/logs/queue_first.log"
  echo '{"run_id": "gmode_nvt_T253.15", "status": ' >> "$R/k1_ledger.jsonl"
  o=$(HOME="$T" FAKE_TMUX=down FAKE_SMI="3845, 24576" show "$R")
  chk "[음성] 큐 로그 오류" "⚠      큐 로그 오류: RuntimeError: CUDA error"; chk "[음성] 장부 깨짐" "⚠      장부 3 째 줄이 깨졌다"
  nchk "[음성] 오류 뒤엔 결정 대기로 읽지 않는다" "결정   ⏸"
  echo '{"why": "상한 (§4c)", "next_run": "main_c3_T333.15"}' > "$R/k1_stop.json"; printf '⛔ 상한 — 새 런을 시작하지 않는다: 누적 449.0 + 견적 3.1 > 상한 450.0 GPU-h (k1_stop.json)\n' >> "$R/logs/queue_first.log"
  o=$(HOME="$T" FAKE_TMUX=down FAKE_SMI="" show "$R")
  chk "[음성] ⛔ 줄" "⚠      ⛔ 상한"; chk "[음성] k1_stop" "k1_stop.json — 상한 (§4c) · 다음 런 main_c3_T333.15"; nchk "[음성] GPU 값 없으면 GPU 줄 없음" "GPU    지금"
  # ⑤ [음성] 이유 줄 없이 tmux 가 사라짐
  rm -f "$R/k1_stop.json"; printf '  [gmode_nvt_T253.15 a1] 7500 스텝\n' > "$R/logs/queue_first.log"; head -2 "$R/k1_ledger.jsonl" > "$R/l2" && mv "$R/l2" "$R/k1_ledger.jsonl"
  o=$(HOME="$T" FAKE_TMUX=down FAKE_SMI="3845, 24576" show "$R"); chk "[음성] 이유 없는 멈춤" "⚠      큐가 멈췄는데 ⏸ · ⛔ 이유 줄이 없다"
  rm -rf "$T"; echo "selftest ${ok}/$((ok + bad))"; [ "$bad" = 0 ]
}

case "${1:-}" in
  --selftest) selftest;;
  "") echo "쓰는 법: bash watch_k1_queue.sh <캠페인 루트>"; exit 2;;
  *) show "$1";;
esac
