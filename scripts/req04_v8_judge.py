#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 의 판정 — 침대가 남긴 파일을 다시 읽고 다시 세어 끝맺음 하나를 낸다: 완결 · 미완 · 보류 (까닭).

    python3 scripts/req04_v8_judge.py <req04_v8_result_N.tar.gz 이나 beds 폴더> [--rehearsal 200:3] [--write <새 폴더>]

받지 않는 것: 다른 시드 · 다른 LAMMPS · 다른 도구 · 다른 숫자 · 유지가 가라앉지 않은 등록 압력 · 닫히지 않는 입계 면 · 끝난 뒤 바뀐 파일 · 모자란 묶음.
침대가 스스로 적은 '넘음' 은 믿지 않는다 (유지는 기록에서, 면과 몫은 자리와 접촉에서 다시 센다).
화면에는 끝맺음과 까닭만 나온다 — 분포의 값은 찍지 않는다.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import tarfile
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_f0_runner as R  # noqa: E402
import req04_v8_press as press  # noqa: E402
import req04_v8_table as table_mod  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
OVERLAP_CAP = R.REG["overlap_max"].value                       # 등록 v7.2 L564 — 이 위에서는 접촉 법칙이 스스로 겹침을 고쳐 셈한다
ENDINGS = {"complete": "완결", "incomplete": "미완", "hold": "보류"}
TOOLS = ("scripts/req04_v8_run.py", "scripts/req04_v8_press.py", "scripts/req04_v8_faces.py", "scripts/req04_v8_table.py", "scripts/req04_v8_judge.py", "scripts/req04_f0_runner.py", "scripts/req04_f0_judge.py",
         "scripts/req04_weak_boundary.py", "scripts/req03_trackb_bpm_mapping.py", "scripts/check_req04_seal.py", R.CHOICES_FILE)


def tool_sums() -> Dict[str, str]:
    return {f: R.sha256(R.ROOT / f) for f in TOOLS}


def attempts(home: Path) -> List[Path]:
    """그 침대의 시도들 (오래된 것부터)."""
    return sorted((p for p in Path(home).glob("try*") if p.name[3:].isdigit()), key=lambda p: int(p.name[3:]))


def stop_name(P) -> str:
    return f"P{int(P):03d}"


def needed_files(case: press.Case) -> List[str]:
    """침대마다 남아야 하는 파일 — 묶음에 드는 것도 이것이다."""
    return ["receipt.json", "press.json", "records.tsv", "S0/start.data"] + [f"{stop_name(P)}_{what}" for P in case.all_stops() for what in ("atoms.tsv", "contacts.tsv", "state.json")]


def holds_from_records(text: str, case: press.Case, num: dict) -> Dict[int, str]:
    """멈춤 → '' (가라앉음) 이나 까닭.  기록 (100 걸음마다) 에서 다시 센다."""
    lines = [ln.split("\t") for ln in text.splitlines()]
    rows = [dict(zip(lines[0], ln)) for ln in lines[1:]]
    every, want, out, work = num["record_every"], num["hold_S1_steps"] // num["record_every"] + 1, {}, 0.0
    for P in case.all_stops():
        held = [r for r in rows if r["phase"] == f"hold_{P:g}"]
        steps = [int(r["step"]) for r in held]
        work += float(held[-1]["W_top_fJ"]) if held else 0.0
        off = [r for r in held if abs(float(r["P_top_MPa"]) - P) > num["band"] * P]
        out[P] = ("유지 기록이 모자라다" if len(held) != want or any(b - a != every for a, b in zip(steps, steps[1:])) else
                  f"유지 {len(held)} 기록 가운데 {len(off)} 이 ±1 % 밖이다" if off else
                  "유지 끝에 아직 움직인다" if not float(held[-1]["KE_fJ"]) <= num["ke_ratio"] * work else "")
    return out


def wide_pairs(atoms: Dict[int, tuple], contacts: Sequence[tuple]) -> Tuple[int, int, int]:
    """미는 쌍 가운데 (접촉 반지름 ÷ 작은 구 반지름 > 0.95 인 수, 한 쪽 겹침 ÷ 반지름 > 0.95 인 수, 미는 쌍의 수).  앞의 것이 먼저 걸린다 (겹침으로는 약 0.69)."""
    a95 = cap = n = 0
    for i, j, d, F, A in contacts:
        if F > 0.0:
            Ri, Rj = atoms[i][3], atoms[j][3]
            n += 1
            a95 += math.sqrt(A / math.pi) > table_mod.A95 * min(Ri, Rj)
            cap += max(x / r for x, r in zip(R.side_overlaps(max(0.0, Ri + Rj - d), Ri, Rj), (Ri, Rj))) > OVERLAP_CAP
    return a95, cap, n


def judge_bed(folder: Path, seed: int, case: press.Case, tools: Dict[str, str]) -> Tuple[List[str], List[dict], dict]:
    """끝난 침대 하나 → (까닭들, 멈춤마다의 상태, 영수증)."""
    folder = Path(folder)
    try:
        R.verified(folder, ["receipt.json"])
        early = json.loads((folder / "receipt.json").read_text(encoding="utf-8"))
        if early.get("state") == "stopped":
            return [f"기술 중지: {early.get('reason')}"], [], early
    except (R.TechnicalStop, ValueError):
        pass                                                   # 아래에서 까닭을 적는다
    gone = [n for n in needed_files(case) if not (folder / n).is_file()]
    if gone:
        return [f"파일이 없다: {' · '.join(gone)}"], [], {}
    try:
        R.verified(folder, needed_files(case))
    except R.TechnicalStop:
        return ["파일이 끝날 때 남긴 지문과 다르다"], [], {}
    rec = json.loads((folder / "receipt.json").read_text(encoding="utf-8"))
    if rec.get("state") != "finished":
        return [f"기술 중지: {rec.get('reason')}"], [], rec
    why, num = [], press.numbers_of(case)
    if rec.get("case") != case.name:
        why.append("등록 침대와 연습 침대가 섞였다")
    if case.name == "registered":
        try:
            R.read_go(rec.get("go"))
        except R.Refuse:
            why.append("1저자의 GO 글이 없다")
    if rec.get("seed") != seed:
        why.append(f"시드가 다르다: {rec.get('seed')} (이 침대는 {seed})")
    H0, R0 = R.derive(R.registered_numbers() if case.name == "registered" else press.small_numbers(case.N, case.L_um), 400)["H0_um"], num["R0_um"] * (1.0 + press.v8_choices()["s0_grow"])
    start = dict(enumerate(R.s0_positions(seed, case.N, case.L_um, H0, R0), 1))
    if (folder / "S0/start.data").read_text(encoding="utf-8") != R.atoms_data(f"f0 S0 start seed {seed}", start, R0, num["rho"], case.L_um, H0):
        why.append(f"처음 자리가 시드 {seed} 의 것이 아니다")
    lammps = rec.get("lammps") or {}
    if lammps.get("version") != R.PIN_VERSION or "GRANULAR" not in lammps.get("packages", ()):
        why.append(f"다른 LAMMPS 다: {lammps.get('version')} (등록 = {R.PIN_VERSION})")
    if rec.get("tools") != tools:
        why.append("도구의 지문이 이 판정기의 것과 다르다")
    if rec.get("numbers") != num:
        off = sorted(k for k in set(num) | set(rec.get("numbers") or {}) if num.get(k) != (rec.get("numbers") or {}).get(k))
        why.append(f"숫자가 등록과 다르다: {' · '.join(off)}")
    try:
        holds = holds_from_records((folder / "records.tsv").read_text(encoding="utf-8"), case, num)
    except (ValueError, KeyError, IndexError):
        return why + ["기록 파일이 꼴이 아니다"], [], rec
    why += [f"{P} MPa 유지가 가라앉지 않았다 — {holds[P]}" for P in case.stops if holds[P]]
    states = []
    for P in case.all_stops():
        try:
            got = press.faces_of(folder, P, save=False)
        except (R.Refuse, ValueError, ArithmeticError) as exc:
            why.append(f"{P} MPa 상태를 셀 수 없다: {exc}")
            continue
        atoms, contacts, st = got["atoms"], got["contacts"], got["state"]
        if len(atoms) != case.N or st["P_MPa"] != P or st["seed"] != seed or st["L_um"] != case.L_um:
            why.append(f"{P} MPa: 구 {len(atoms)} 개 · 상태의 이름표가 침대와 다르다 (구 {case.N} 개여야 한다)")
            continue
        if got["check"]["failed"]:
            why.append(f"{P} MPa 입계 면 점검이 닫히지 않았다: {' · '.join(got['check']['failed'])}")
            continue
        a95, cap, n_pairs = wide_pairs(atoms, contacts)
        kind = "registered" if P in case.stops else "extra"
        use, use_reason = table_mod.use_of(kind, not holds[P], a95, n_pairs)
        states.append({"P_MPa": P, "kind": kind, "seed": seed, "settled": not holds[P], "use": use, "use_reason": use_reason, "n_pairs": n_pairs, "n_pairs_a95": a95, "n_pairs_over_cap": cap,
                       "n_contact_without_face": got["info"]["n_contact_without_face"], "density_mass": case.N * R.derive(R.registered_numbers(), 400)["V0_um3"] / (case.L_um ** 2 * st["H_um"]),
                       "density_union": st["density_union"]["phi"], "lines": table_mod.lines_of(got["rows"])})
    return why, states, rec


def judge_set(beds: Path, case: press.Case, tools: Optional[Dict[str, str]] = None, say: Callable[[str], None] = lambda _: None) -> dict:
    """묶음 하나의 끝맺음.  보류 = 받지 않는 침대가 있다 · 미완 = 없는 침대나 끊긴 침대가 있다 · 완결 = 둘 다 아니다."""
    tools = tool_sums() if tools is None else tools
    refused, missing, states, info, binaries = [], [], [], {}, set()
    for label, seed in case.beds:
        tries = attempts(Path(beds) / label)
        if not tries:
            missing.append(f"{label}: 침대가 없다")
        elif not (tries[-1] / "SHA256SUMS").is_file():
            missing.append(f"{label}: 끊긴 뒤 끝나지 않았다")
        else:
            why, got, rec = judge_bed(tries[-1], seed, case, tools)
            refused += [f"{label}: {w}" for w in why]
            states += [dict(s, bed=label) for s in got]
            info[label] = {"seed": seed, "attempts": len(tries), "seconds": rec.get("seconds"), "refused": why}
            binaries.add((rec.get("lammps") or {}).get("sha256"))
        say(f"  {label}: " + ("받음" if label in info and not info[label]["refused"] else "받지 않음"))
    if len(binaries - {None}) > 1:
        refused.append(f"{case.beds[0][0]} …: LAMMPS 실행본이 침대마다 다르다")
    ending = "hold" if refused else "incomplete" if missing else "complete"
    return {"label": LABEL, "physics_result": False, "case": case.name, "ending": ending, "ending_ko": ENDINGS[ending], "reasons": refused + missing, "beds": info, "states": states}


def words(v: dict) -> str:
    n = {k: sum(s["use"] == k for s in v["states"]) for k in ("main", "reference_only", "extra")}
    return "\n".join([("연습 (등록 침대 아님) · " if v["case"] == "rehearsal" else "") + f"끝맺음 = {v['ending_ko']} · 표의 상태 {len(v['states'])} (본 {n['main']} · 참고 {n['reference_only']} · 더 적은 압력 {n['extra']})"] + [f"  - {r}" for r in v["reasons"]])


def write_result(v: dict, folder: Path) -> None:
    """판정은 늘 · 표는 완결일 때만."""
    R.write_json(folder / "verdict.json", {**v, "states": [{k: x for k, x in s.items() if k != "lines"} for s in v["states"]]})
    if v["ending"] == "complete":
        R.write_text(folder / "table.csv", table_mod.csv_text(table_mod.REQUESTER_COLUMNS, table_mod.requester_rows(v["states"])))
        R.write_text(folder / "summary.csv", table_mod.csv_text(table_mod.SUMMARY_COLUMNS, table_mod.summary_rows(v["states"])))


def unpack(tar: Path, folder: Path) -> Path:
    """묶음의 보통 파일만, 폴더 밖으로 나가지 않는 이름으로 푼다."""
    with tarfile.open(tar) as z:
        for m in z.getmembers():
            name = Path(m.name)
            if not m.isfile() or name.is_absolute() or ".." in name.parts:
                raise R.Refuse(f"묶음에 받지 않는 이름이 있다: {m.name!r}")
            dst = folder / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(z.extractfile(m).read())
    return folder / "req04_v8" / "beds"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--rehearsal", default="")
    ap.add_argument("--write", default="")
    a = ap.parse_args(argv)
    try:
        case = press.rehearsal_case(a.rehearsal) if a.rehearsal else press.registered_case()
        with tempfile.TemporaryDirectory() as t:
            src = Path(a.source)
            v = judge_set(src if src.is_dir() else unpack(src, Path(t)), case)
        print(words(v))
        if a.write:
            write_result(v, R.new_folder(Path(a.write)))
        return {"complete": 0, "incomplete": 1, "hold": 1}[v["ending"]]
    except R.Refuse as exc:
        print(f"거부: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
