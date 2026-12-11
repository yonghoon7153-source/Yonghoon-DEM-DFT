"""Verify the five nonblocking documentation closures from the isolated checkout root."""
from decimal import Decimal
from pathlib import Path
import json
import re

data = Path("docs/data/suyoung_3d_wave1f_20261211")
prior = Path("docs/reviews/codex_w1f_res_evidence_20261211")
readme = (data / "README.md").read_text(encoding="utf-8")
lines = readme.splitlines()

def read_json(path):
    return json.loads(path.read_bytes())

def line_with(*phrases):
    matches = [n for n, line in enumerate(lines, 1) if all(phrase in line for phrase in phrases)]
    assert len(matches) == 1, (phrases, matches)
    return matches[0]

# Use the prior audit's approved observations; no new physical calculation.
old = read_json(prior / "integrity.json")
before = read_json(prior / "readme.json")
threshold = "최저 물질점 ≥ 바닥면 − 0.6 dx"
floor_minima = [arm["min_se_floor_dx"] for arm in old["external_m3"].values()]
assert len(floor_minima) == 8 and (min(floor_minima), max(floor_minima)) == (-0.4609, -0.2881)
floor = line_with("로컬 8/8", threshold, "위반 `0/8`", "−0.4609 ~ −0.2881 dx")
xy = line_with("단일 수평 위상 시프트", "(+0.125, +0.125, 0.0) dx", "1.070%", "z_alignment_tested = false",
               "임의 위상 편향 완전 제거로 일반화하지 않음", threshold)
future = line_with("단일 시드 3격자의 단조 감소", "연속체 수렴을 보증하지 않으며", "시드·압력·속도·위상 집계·문턱을 결과 전 사전등록")
pressure = read_json(prior / "gate_arithmetic.json")["independent_gates"]["qs"]["pair_pressure_parity"]
assert f"{max(pressure.values()) * 100:.3f}" == "2.997"
unregistered = before["largest_unregistered_pair_if_all_pairs"]
assert f"{Decimal(unregistered[0]):.3f}" == "3.233" and unregistered[1:3] == ["2", "6"]
assert max(Decimal(k) for i in ("1", "2") for k in before["ke_by_arm"][i]) == Decimal("0.000253")
pairs = line_with("등록 비교쌍", "2.997%", "미등록 짝 ②–⑥", "3.233%")
ke = line_with("QS 두 팔 최대", "≤ 0.000253", "등록 상한")
layer = line_with("§5-2", "등가접촉반경 중앙값", "강체 대리 피복", "계면/피복률의 16-위상", "개별 등가접촉반경 분포", "보고 전용 · 미수록")

# Only inspect the two edited documents for new mentions of the recorded alias.
environment = next((data / "return_402802/out").glob("env*json"))
alias = read_json(environment)["machine_alias"]
pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(alias) + r"(?![A-Za-z0-9])", re.I)
manifest_path = data / "npz_external_manifest.json"
assert pattern.search(readme) is None
assert pattern.search(manifest_path.read_text(encoding="utf-8")) is None
assert old["hygiene"]["local_alias"] == {"hits": 31, "files": 23}
assert old["file_names_with_machine_alias"] == 1
hygiene = line_with("원 봉인본 해시를 보존", "23파일 31회", "파일명 1곳", "외부 공개 사본", "별칭만 비식별")
path = "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md"
ref = line_with("사전등록", path)
assert Path(path).is_file()
manifest = read_json(manifest_path)
total = sum(record["bytes"] for record in manifest["files"].values())
assert total == old["npz_sum_bytes"] == 2_238_172_372
assert f"{total:,} B; ~{total/10**9:.2f} GB / {total/2**30:.2f} GiB" in manifest["note"]
size = line_with("2,238,172,372 B", "2.24 GB", "2.08 GiB", "[미확인 · 외부 아카이브]")
note_line = next(i for i, line in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), 1) if '"note"' in line)
print(json.dumps({
    "W1F-03": {"status": "CLOSED", "readme_lines": [floor, xy, future]},
    "W1F-04": {"status": "CLOSED", "readme_lines": [pairs, ke], "qs_max_ke_over_work": 0.000253,
               "registered_pair_pct": 2.997, "unregistered_pair_pct": 3.233},
    "W1F-05": {"status": "CLOSED", "readme_line": layer, "end_rigid_proxy": "unreported",
               "coverage_interface_offset_cv": "unreported", "radius_distribution": "unreported"},
    "W1F-06": {"status": "CLOSED", "readme_line": hygiene, "prior_alias_text_files_hits": [23, 31],
               "prior_alias_filenames": 1, "alias_hits_in_two_edited_documents": 0},
    "W1F-07": {"status": "CLOSED", "readme_lines": [ref, size], "manifest_note_line": note_line,
               "reference_resolves": True, "size_metadata_bytes": total}
}, indent=2))