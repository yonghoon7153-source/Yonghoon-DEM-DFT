"""2b 구현 요청서 v6 의 정정 기록 — 기록을 틀에서 짓고, 기록과 근거가 맞는지 보는 것. 구현이 아니고 판정 계산도 하지 않는다.

기록의 수와 표는 모두 두 근거 폴더 (요청서 v6 의 것 · 이 폴더) 의 출력에서 읽는다. 옛 수와 새 수를 같은 꼴로 읽는다. 틀 (`RECORD_TEMPLATE.md`) 의 `{{이름}}` 자리에 그것을 넣은 것이 기록이다. 보는 것:
  1. 요청서 v6 과 그 근거 폴더의 바이트가 보낸 그대로인가                2. 틀을 다시 채운 것이 기록과 바이트까지 같은가 · 표의 칸 수가 맞는가
  3. §3 의 '지금 글' 토막이 적힌 줄에 글자 그대로 있는가                  4. §4 의 옛 수가 나오는 줄 (요청서를 훑어 찾는다. 같은 숫자가 다른 뜻으로 적힌 줄은 이 도구에 적어 두고 뺀다)
  5. 바꾸기 (`edits_v6.py`) 를 옛 도구에 넣으면 이 폴더의 도구가 되는가   6. 새 보류의 이름 · 새 기록의 이름 · 기대가 바뀐 이름이 두 모형을 견준 것과 같은가 · 한 줄에 묶어 적은 이름들의 답이 정말 같은가
  7. 기록이 인용한 소스의 줄에 그 글자가 있는가 (저장소의 것은 늘 · COBYQA 원문은 `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만)
  8. 요청서의 수를 채우던 도구 (`numbers_v6.py`) 로 두 폴더를 읽어, 요청서를 다시 채우면 달라지는 줄을 모두 찾는다 — 그 줄이 모두 기록의 §3 · §4 에 있는가
  9. 칸 · 사본 · 사실의 표 셋을 요청서 v6 의 것과 자리마다 견줘, 답이 약해진 자리가 없는가 · 바뀐 줄만 모은 `TOOLS_v6_to_correction.diff` 가 두 폴더의 것과 같은가
출력끼리 맞는가 (부분의 합 · 같은 수가 두 출력에 있는 것) 는 읽는 동안 본다.

usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/check_correction.py [--cobyqa DIR] [--write 면 기록과 diff 를 쓴다]"""
import ast
import difflib
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SENT = HERE.parent / "reil_opts2_impl_request_v6_20261228"
DOCS = HERE.parent.parent / "docs"
REQUEST, RECORD, TEMPLATE = DOCS / "REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md", DOCS / "REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md", HERE / "RECORD_TEMPLATE.md"
LEDGER = DOCS / "REIL_PREREQUISITES_STATUS_20261004.md"
REQUEST_SHA, SENT_SHA, SENT_FILES = "cf352a6a829d21d25ba75bd3534664cc64a3d1ccc72956341bb36f464236c6be", "69178caffd38e0446638fbff19610d2e13226cdc6cb6c3e370e9838f58cb6c28", 36


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def digest(folder, names=None):
    """폴더의 파일 이름과 바이트를 이름 차례로 이은 것의 sha256."""
    files = sorted(p for p in folder.iterdir() if p.is_file() and (names is None or p.name in names))
    return hashlib.sha256("".join(f"{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()}\n" for p in files).encode("utf-8")).hexdigest(), len(files)


def n(v):
    return int(str(v).replace(",", ""))


def c(v):
    return f"{n(v):,}"


def one(pat, text):
    got = re.findall(pat, text)
    assert len(got) == 1, (pat, len(got), got[:5])
    return got[0]


# ---------------------------------------------------------------- 기록이 인용한 소스의 줄 — (파일, 줄) → 거기 있어야 하는 글
CITED = {
    ("cobyqa/problem.py", "736–737"): "self._scaling_factor = 0.5 * (self._bounds.xu - self._bounds.xl)", ("cobyqa/problem.py", "736–749"): "self._linear.a_ub @ np.diag(self._scaling_factor)",
    ("cobyqa/problem.py", "742–749"): "- self._linear.a_ub @ self._scaling_shift", ("cobyqa/problem.py", "809"): "maxcv_val = self.maxcv(x, cub_val, ceq_val)", ("cobyqa/problem.py", "819–873"): "maxcv_val < maxcv_filter",
    ("cobyqa/problem.py", "901–905"): "fun_val = BARRIER", ("cobyqa/problem.py", "1130–1148"): "return self._orig_bounds.project(x_full)", ("cobyqa/problem.py", "1150–1190"): "violation = self.violation(x, cub_val=cub_val, ceq_val=ceq_val)",
    ("cobyqa/problem.py", "1192–1296"): "fun_filter[finite_idx] + penalty * maxcv_filter[finite_idx]", ("cobyqa/problem.py", "1292–1296"): "self.bounds.project(x_filter[i, :])", ("cobyqa/main.py", "785–799"): "constants[Constants.RESOLUTION_FACTOR]",
    ("cobyqa/main.py", "1446"): "x, fun, maxcv = pb.best_eval(penalty)", ("cobyqa/main.py", "1447"): "success = success and np.isfinite(fun) and np.isfinite(maxcv)", ("cobyqa/main.py", "1447–1449"): "maxcv <= options[Options.FEASIBILITY_TOL]",
    ("cobyqa/main.py", "1471"): "result.x = pb.build_x(x)", ("cobyqa/main.py", "1441–1479"): "ExitStatus.LINALG_ERROR", ("cobyqa/models.py", "33–91"): "self._xpt", ("cobyqa/models.py", "568–571"): "ill_conditioned = ~np.all(large_eig_values, 0)",
    ("cobyqa/framework.py", "1061–1062"): "self.radius *= self._constants[Constants.DECREASE_RADIUS_FACTOR]", ("scripts/reil_c4_h.py", "468–471"): "return float(np.sqrt(f[1])), float(np.sqrt(f[3]))",
    ("scripts/reil_c4_h.py", "474–480"): "return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))", ("scripts/reil_c4_h.py", "589–590"): "val = float(np.sqrt(np.mean((v_sim - v_exp) ** 2)))",
    ("scripts/reil_c4_h.py", "780–803"): 'lab = {"n_out_PE": "미확인", "n_out_NE": "미확인"}', ("scripts/reil_c4_h.py", "868–872"): 'if row["termination"] == "unclassified":', ("scripts/reil_c4a_run.py", "172–179"): "return math.isfinite(v)",
    ("scripts/reil_c4a_run.py", "954–970"): "_finite(d[0]) and _finite(d[1])", ("scripts/reil_c4a_run.py", "964"): "_finite(d[0]) and _finite(d[1])", ("scripts/reil_c4a_run.py", "1244–1246"): 'fail("P6", "check_1_in_wave_sample"',
    ("scripts/reil_c5_pilot.py", "187–194"): 'return "unclassified"', ("scripts/reil_c4_h.py", "712–724"): "jv, jd = jv_jd(util, x, model, hc)", ("cobyqa/models.py", "655–677"): "x_eval = self.interpolation.point(k)",
    ("cobyqa/main.py", "565–576"): "# The construction of the initial interpolation set failed.", ("cobyqa/problem.py", "1213–1215"): "self(self.x0)", ("cobyqa/main.py", "615–643"): "enhance_resolution = n_short_steps >= 5 or n_very_short_steps >= 3",
    ("cobyqa/main.py", "785–812"): "framework.enhance_resolution(options)", ("cobyqa/main.py", "831"): "if improve_geometry:", ("cobyqa/framework.py", "1090–1106"): "self.resolution = np.sqrt(self.resolution",
    ("scripts/reil_c4a_run.py", "201"): "if _finite(v) else repr(v)", ("scripts/reil_c4a_run.py", "324"): 'not _finite(j.get("c"))', ("scripts/reil_c4a_run.py", "338"): "return _finite(w) and w >= 0", ("scripts/reil_c4a_run.py", "800"): "_finite(started[t])",
    ("scripts/reil_c4a_run.py", "815"): "_wall_ok(done[t])", ("scripts/reil_c4_h.py", "737–748"): "part.update(", ("scripts/reil_c4_h.py", "854–855"): "row.update(",
    ("scripts/reil_c4_h.py", "773–804"): "value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)", ("scripts/reil_c4_h.py", "875–877"): "row.update(_assess(task, ctx, x, prob, acc))", ("scripts/reil_c4_h.py", "823–831"): 'count["nonfinite"] += 1',
    ("scripts/reil_c4_h.py", "655–676"): 'origin = "util"', ("scripts/reil_c4_h.py", "861"): 'row.update(termination="solver_error"', ("cobyqa/main.py", "525–576"): "framework = TrustRegion(pb, options, constants)",
}


def cited(record, cobyqa):
    """기록에 적힌 `파일.py:줄` 이 모두 CITED 에 있고, 그 줄에 적어 둔 글이 있는가 → (본 것, 원문이 없어 보지 못한 것)."""
    seen, skipped = set(), set()
    full = {name.rsplit("/", 1)[-1]: name for name, _ in CITED}
    for line in record.split("\n"):
        last = None
        for name, at in re.findall(r"`((?:[\w/]+\.py)?):(\d+(?:–\d+)?)`", line):
            last = full[name.rsplit("/", 1)[-1]] if name else last
            if last is None:                                             # 요청서 v6 의 줄이다 (`:446`)
                continue
            path = DOCS.parent / last if last.startswith("scripts/") else cobyqa and Path(cobyqa) / last.rsplit("/", 1)[-1]
            if not path:
                skipped.add((last, at))
                continue
            a, b = (int(v) for v in (at.split("–") * 2)[:2])
            assert CITED[last, at] in "\n".join(path.read_text(encoding="utf-8").split("\n")[a - 1:b]), (last, at, CITED[last, at])
            seen.add((last, at))
    assert seen | skipped == set(CITED), set(CITED) - seen - skipped
    return len(seen), len(skipped)


# ---------------------------------------------------------------- 출력에서 읽는 수 — 두 폴더에 같은 꼴을 쓴다
def read(folder):
    """그 폴더의 출력 → {이름: 수의 글}."""
    N, out = {}, lambda name: (folder / f"{name}.out.txt").read_text(encoding="utf-8")
    jm = out("judge_model_v6")
    N["정상"], N["정상받음"], N["정상보류"] = one(r"(?m)^A\. 정상 기록 (\d+) — 받음 (\d+) · 보류 (\d+) · 거부 0\.", jm)      # 여기서 0 이라고 못박아 읽는 자리는 0 이 아니면 읽히지 않는다
    N["경우"], N["경우보류"], N["경우거부"] = one(r"(?m)^B\. 참이 아니거나 앞뒤가 어긋난 기록 (\d+) — 받음 0 · 보류 (\d+) · 거부 (\d+)\.", jm)
    parts = [(t, n(a), n(b), n(d)) for t, a, b, d in re.findall(r"(?m)^  (폴더의 사본으로도 보는 것|확인 함수를 바로 불러서만 보는 것|v\d 에서 더한 것|정정 기록에서 더한 것|줄인 표 밖의 unit 의 (?:부분 기록|완료 행) \([^)]*\)) (\d+) — 받음 0 · 보류 (\d+) · 거부 (\d+)$", jm)]
    assert sum(p[1] for p in parts) == n(N["경우"]) and sum(p[2] for p in parts) == n(N["경우보류"]) and sum(p[3] for p in parts) == n(N["경우거부"])
    direct, (_, N["밖부분"], N["밖부분보류"], N["밖부분거부"]), (_, N["밖행"], N["밖행보류"], N["밖행거부"]) = parts[:-2], parts[-2], parts[-1]
    N["폴더경우"], N["바로경우"] = parts[0][1], sum(p[1] for p in parts[1:])
    N["refuses"], N["refuses보류"], N["refuses거부"] = (sum(p[k] for p in parts[:-1]) for k in (1, 2, 3))
    N["refuses나머지"] = N["refuses"] - N["폴더경우"]
    N["이은경우"] = one(r"(?m)^  이은 표 — wave 일곱인 표 \(`JOINED`\) 로 다시 지은 정상 기록 " + N["정상"] + r" 과 경우 (\d+): 답(?:과 걸린 확인이 모두 줄인 표에서와 같다|은 모두 줄인 표에서와 같고) ", jm)      # 뒤의 것이 고친 글이다 (표 11)
    assert n(N["이은경우"]) == sum(p[1] for p in direct)
    N["줄인시험"] = one(r"A2 행의 예측에 A0 의 상자를 씀: 줄인 표의 시험 (\d+) 가운데 깨진 것 0 ", jm)
    assert n(N["줄인시험"]) == n(N["정상"]) + n(N["이은경우"])
    N["확인"], N["확인시작점"], N["확인옵션"], N["확인보류"] = one(r"(?m)^C\. 모형이 나눈 확인 (\d+) \(시작점 (\d+) · 옵션 (\d+) · 그 가운데 어긋나면 보류인 것 (\d+)\)", jm)
    N["확인거부"] = n(N["확인"]) - n(N["확인보류"])
    names = re.findall(r"(?m)^  ([a-z0-9_]+): start_match (?:받음|보류)", jm.split("\nB. ")[0])
    names = [k for k in names if not k.startswith("full_")]
    assert len(names) == len(set(names)) == n(N["정상"]), (len(names), N["정상"])
    N["무효"] = sum(k.startswith("invalid_") or k == "waves_zero" for k in names)
    N["유효"], N["폴더기록"] = n(N["정상"]) - N["무효"], n(N["정상"]) + 5
    N["깨진파일"] = one(r"(?m)^  읽지 못하거나 꼴이 다른 파일 15 × 5 = (\d+) — ", jm)
    ct = out("checks_table_v6")
    a, b, d, e, f, N["표의행"] = one(r"(?m)^확인 (\d+) \(시작점 (\d+) · 옵션 (\d+)\) = 거부 (\d+) · 보류 (\d+) · 표의 행 (\d+)$", ct)
    assert [n(v) for v in (a, b, d, e, f)] == [n(N[k]) for k in ("확인", "확인시작점", "확인옵션", "확인거부", "확인보류")]
    N["토막"] = one(r"(?m)^근거 줄 (\d+) 개의 토막이 그 자리에 있다$", ct)
    N["전제가"], N["전제나"], N["전제다"], N["전제라"] = one(r"(?m)^전제에 기대는 행: 가 (\d+) · 나 (\d+) · 다 (\d+) · 라 (\d+)$", ct)
    ft = out("field_table_v6")
    N["바탕"], covered, _, N["보류칸"], every = one(r"(?m)^0\. 바탕 (\d+) \(모두 받음\) 이 덮는 칸 (\d+) · 보류가 되는 정상 기록 (\d+) 에만 있는 칸 (\d+) — 둘을 합치면 정상 기록 " + N["정상"] + r" 의 칸 (\d+) 모두다$", ft)
    N["칸"], N["칸기록"], N["칸거부"], N["칸보류"], N["칸받음"] = map(c, one(r"(?m)^1\. 칸 (\d+) \(파일별 [^)]*\) · 바꾼 기록 (\d+) = 거부 (\d+) \+ 보류 (\d+) \+ 받음 (\d+)$", ft))
    assert n(N["칸기록"]) == n(N["칸거부"]) + n(N["칸보류"]) + n(N["칸받음"]) and n(covered) == n(N["칸"]) and n(every) == n(covered) + n(N["보류칸"])
    N["칸모두"], N["칸일부"], N["칸안봄"] = map(c, one(r"어떻게 바꿔도 받지 않음 (\d+) · 일부만 받지 않음 (\d+) · 보지 않음 (\d+) — ", ft))
    why = re.findall(r"(?m)^   (.+?) \((\d+ \+ \d+)\): ", ft.split("\n3. 받는 칸의 까닭")[1].split("\n4. ")[0])
    N["까닭"], N["까닭돌려준값"], N["까닭부분기록"] = dict(why), dict(why)["최적화기가 돌려준 값"], dict(why)["부분 기록의 수와 점"]
    assert len(why) == 7 and sum(n(v.split(" + ")[0]) for _, v in why) == n(N["칸안봄"]) and sum(n(v.split(" + ")[1]) for _, v in why) == n(N["칸일부"])
    _, N["보류칸기록"] = one(r"보류가 되는 정상 기록에만 있는 칸 (\d+) — 바꾼 기록 (\d+) = ", ft)
    _, N["이은칸"], N["이은칸기록"] = one(r"(?m)^   이은 표 \(wave (\d+)\) 의 바탕에서 SUPERVISOR_A · RULE_A · OPERATION · RESOURCES 의 칸 (\d+) 마다 마지막 자리를 값과 형으로 바꾼 기록 (\d+) — 답이 모두 위와 같다$", ft)
    N["모르는표"], N["모르는받음"] = one(r"(?m)^기록 안의 표 (\d+) — 모르는 칸이 하나 더 있어도 받는 표 (\d+): ", out("field_table_v6_shape"))
    fc = out("field_table_v6_checks")
    x = one(r"(?m)^확인을 하나씩 어디서나 뺀 판정기 (\d+) — 거부 · 보류 경우 (\d+) 이 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 사실 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)$", fc)
    assert x[0] == N["확인"] and sum(map(n, x[2:])) == n(x[0])
    N["뺌기준"], N["뺌경우"], N["뺌칸"], N["뺌사실"], N["뺌남음"], N["뺌알아챔"] = c(x[1]), *x[2:], n(x[0]) - n(x[5])
    N["무리확인"] = one(r"(?m)^   되풀이해서 부르는 확인 (\d+) · 무리마다: ", fc)
    y = one(r"(?m)^한 무리의 자리에서만 뺀 판정기 (\d+) — 거부 · 보류 경우 (\d+) 이 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)$", fc)
    assert y[1] == x[1] and sum(map(n, y[2:])) == n(y[0])
    N["무리"], N["무리경우"], N["무리칸"], N["무리남음"] = c(y[0]), y[2], y[3], y[4]
    fa, fp = out("facts_v6"), out("facts_v6_pieces")
    N["사실"], N["사실기록"], N["고정"], N["고정기록"] = map(c, one(r"라\. 한 사실로 적은 자리들 가운데 일부만 바꿔도 받는 조각 — 갈리는 사실 (\d+) 에서 0 \(판정한 기록 (\d+)\) · 고정한 사실 (\d+) 에서 0 \(판정한 기록 (\d+)\)", fp))
    N["사실시험"], N["고정시험"] = map(c, one(r"(?m)^등록 시험이 쓰는 것 갈리는 사실 (\d+) · 고정한 사실 (\d+) ", fa))
    x = one(r"(?m)^일부만 바꾼 기록 (\d+) = 거부 (\d+) \+ 보류 (\d+) \+ 받음 (0) · 등록한 값을 모두 바꾼 기록 (\d+) = 거부 (\d+) \+ 보류 (\d+) \+ 받음 0$", fa)
    N["일부받음"], x = x[3], x[:3] + x[4:]
    N["일부기록"], N["일부거부"], N["일부보류"], N["모두기록"], N["모두거부"], N["모두보류"] = map(c, x)
    assert n(x[0]) == n(x[1]) + n(x[2]) and n(x[3]) == n(x[4]) + n(x[5]) == n(N["고정"])
    cp = out("copies_v6")
    r1, a1, h1, w1 = one(r"(?m)^2\. 한 자리씩 바꾼 기록 ([\d,]+) \(묶음과 이름마다 처음과 마지막 자리\) — 묶음과 이름의 짝 [\d,]+ = 견줌 ([\d,]+) \(그 가운데 보류로만 걸리는 것 (\d+)\) \+ 밝힘 (\d+)$", cp)
    r2, a2, h2, w2 = one(r"(?m)^5 가\. 한 자리씩 바꾼 기록 ([\d,]+) \(묶음과 이름마다 처음과 마지막 자리\) — 묶음과 이름의 짝 [\d,]+ = 견줌 ([\d,]+) \(그 가운데 보류로만 걸리는 것 (\d+)\) \+ 밝힘 (\d+)$", cp)
    N["사본기록"], N["사본견줌"], N["사본보류"], N["사본밝힘"] = (c(n(a) + n(b)) for a, b in ((r1, r2), (a1, a2), (h1, h2), (w1, w2)))
    N["묶음"], N["묶음이름"] = one(r"(?m)^1\. 정상 기록 " + N["정상받음"] + r" — 두 곳 이상에 적힌 값 [\d,]+ · 자리 [\d,]+ · 적힌 자리의 이름이 다른 묶음 (\d+) · 자리의 이름 (\d+)$", cp)
    N["묶음쉬운"], N["묶음쉬운이름"] = one(r"(?m)^5\. 우연히 같기 쉬운 값 — 칸의 이름까지 같은 묶음 (\d+) · 자리의 이름 (\d+)$", cp)
    fl = out("filter_v6")
    N["거름묶음"], N["거름행"] = one(r"(?m)^하나\. 무작위 묶음 ([\d,]+) — 돌려받은 행 ([\d,]+) \(", fl)
    N["거름시작점"], N["거름꼴"], N["거름갈래"], N["거름결과"], takes, N["거름거부"], N["거름더받음"] = one(r"(?m)^둘\. 시작점 (\d+) — 꼴 (\d+), 꼴마다 갈래 ([\d,]+) \(.*?\) — 나올 수 있는 결과 ([\d,]+) · 식이 받는 결과 ([\d,]+) · 나오는데 거부한 것 (0) · 받는데 나오지 않는 것 (0)$", fl)
    assert takes == N["거름결과"]
    N["거름견줌"] = one(r"(?m)^   아는 값 하나와 견주기 ([\d,]+) — .* · 벌점을 훑어 본 것과 어긋난 것 0$", fl)
    N["거름조각"], N["거름기록"] = one(r"(?m)^넷\. 식의 조각 (\d+) — 조각을 하나씩 틀리게 바꾼 판정기로 등록한 기록 (\d+) 을 다시 판정했다: ", fl)
    rr = out("random_runs_v6")
    N["무작위"], N["무작위받음"], N["무작위보류"], N["무작위거부"] = one(r"(?m)^A\. 무작위 정상 실행 (\d+) — 받음 (\d+) · 보류 (\d+) · 잘못 거부 (0)$", rr)
    N["변조"], kinds, seen, N["변조놓침"] = one(r"(?m)^B\. 같은 실행에 변조 하나씩 (\d+) \(변조의 종류 (\d+)\) — 알아챔 (\d+) \(거부 \d+ · 새로 걸린 보류 \d+\) · 놓침 (0)$", rr)
    assert seen == N["변조"]
    cost = re.findall(r"(?m)^(.+?): 기록 ([\d,]+) · (\d+) s · 가장 많이 쓴 기억 장치 ([\d,]+) MiB$", out("cost_v6"))
    judged = [sum(n(N[k]) for k in keys.split()) for keys in ("칸기록 보류칸기록 이은칸기록", "사실시험 고정시험", "사본기록", "폴더기록 refuses 깨진파일", "줄인시험", "밖행")]
    assert [n(v[1]) for v in cost] == judged, (cost, judged)              # 시간을 잰 기록이 지금의 표와 목록의 것인가 (폴더기록 = 정상 + 전체 크기의 다섯)
    N["비용"], N["비용합"] = cost, sum(n(v[2]) for v in cost)
    return N


COUNTS = (  # 무엇 · 글의 꼴 · {수의 이름: 같은 숫자가 다른 뜻으로 적힌 줄} — 이름 앞에 '=' 가 붙은 것은 거꾸로 그 수가 이 뜻으로 적힌 줄이다 (흔한 숫자라서)
    ("확인 (새 두 항목)", "{확인} (시작점 {확인시작점} · 옵션 {확인옵션}) = 거부 {확인거부} · 보류 {확인보류}", {"확인": (), "확인거부": (), "확인시작점": (), "확인보류": (600, 774, 850, 1764)}),
    ("확인의 표 (`CHECKS_v6.json`)", "행 {표의행} · 근거 줄의 토막 {토막}", {"표의행": (), "토막": ()}),
    ("정상 기록", "{정상} = 받음 {정상받음} · 보류 {정상보류} (유효한 실행 {유효} · 유효하지 않지만 앞뒤가 맞는 것 {무효})", {"정상": (105, 190), "정상받음": (), "정상보류": (), "유효": (194, 1760)}),
    ("받지 않아야 하는 경우", "{경우} = 거부 {경우거부} · 보류 {경우보류} (폴더로도 보는 것 {폴더경우} · 함수를 바로 부르는 것 {바로경우})", {"경우": (201,), "경우거부": (), "경우보류": (), "바로경우": ()}),
    ("그 가운데 `refuses` 가 보는 것", "{refuses} (거부 {refuses거부} · 보류 {refuses보류} — 폴더로도 보는 {폴더경우} 을 빼면 {refuses나머지})", {"refuses": (), "refuses거부": (), "=refuses보류": (1287,), "refuses나머지": ()}),
    ("줄인 표 밖의 부분 기록", "{밖부분} (거부 {밖부분거부} · 보류 {밖부분보류})", {"=밖부분": (41, 89, 222, 1426, 1804, 1875)}),
    ("줄인 표 밖의 완료 행 (전체 크기)", "{밖행} (거부 {밖행거부} · 보류 {밖행보류})", {"=밖행": (41, 89, 167, 1325, 1338, 1426, 1804, 1875)}),
    ("이은 표에서 다시 보는 것", "정상 {정상} · 경우 {이은경우} (모두 {줄인시험})", {"이은경우": (), "줄인시험": ()}),
    ("모형의 기록을 폴더로 다시 지어 본 것", "{폴더기록} (정상 {정상} · 전체 크기 5)", {"=폴더기록": (181,)}),
    ("칸 표", "칸 {칸} · 바꾼 기록 {칸기록} = 거부 {칸거부} · 보류 {칸보류} · 받음 {칸받음} (어떻게 바꿔도 받지 않는 칸 {칸모두} · 일부만 {칸일부} · 보지 않는 칸 {칸안봄}) · 보류가 되는 정상 기록에만 있는 칸 {보류칸} 의 기록 {보류칸기록}",
     {"칸": (), "칸기록": (), "칸거부": (), "칸보류": (), "칸받음": (), "칸모두": (), "=칸일부": (211, 535, 827, 1753), "=칸안봄": (211, 535, 827, 1753), "=보류칸": (211, 1290, 1762), "=보류칸기록": (211, 1290)}),
    ("받는 칸의 까닭 가운데 '최적화기가 돌려준 값'", "보지 않는 칸 + 일부만 보는 칸 = {까닭돌려준값}", {"까닭돌려준값": ()}),
    ("받는 칸의 까닭 가운데 '부분 기록의 수와 점'", "보지 않는 칸 + 일부만 보는 칸 = {까닭부분기록}", {"까닭부분기록": ()}),
    ("사실 표", "갈리는 사실 {사실} · 시험의 기록 {사실시험} / 고정한 사실 {고정} · 시험의 기록 {고정시험}", {"=사실": (208, 1291), "사실시험": (), "=고정": (1291,), "고정시험": ()}),
    ("사실 표를 만들 때 판정한 것", "일부만 바꾼 기록 {일부기록} = 거부 {일부거부} · 보류 {일부보류} / 모두 바꾼 기록 {모두기록} = 거부 {모두거부} · 보류 {모두보류}", {"일부기록": (), "일부거부": (), "=일부보류": (203,), "=모두기록": (203,), "=모두거부": (203,), "=모두보류": (203,)}),
    ("사본 표", "기록 {사본기록} · 견줌 {사본견줌} (보류로만 걸리는 것 {사본보류}) · 밝힘 {사본밝힘}", {"사본기록": (), "사본견줌": (), "=사본보류": (204, 719), "=사본밝힘": (204, 719)}),
    ("사본 표의 묶음", "우연히 같기 어려운 값 {묶음} (자리의 이름 {묶음이름}) · 나머지 {묶음쉬운} ({묶음쉬운이름})", {"=묶음": (204, 718), "=묶음이름": (718,), "=묶음쉬운": (204, 718), "=묶음쉬운이름": (718,)}),
    ("확인을 하나씩 어디서나 뺀 판정기", "{확인} 가운데 {뺌알아챔} 을 알아챔 (등록한 시험 {뺌기준} 이 {뺌경우} · 칸 표가 더 {뺌칸} · 사실 표가 더 {뺌사실}) · 남은 {뺌남음}", {"뺌기준": (), "=뺌경우": (219,), "=뺌칸": (219,), "=뺌사실": (219,), "=뺌남음": (219, 1760), "뺌알아챔": ()}),
    ("한 무리의 자리에서만 뺀 판정기", "되풀이해서 부르는 확인 {무리확인} 에서 {무리} 개, 그 가운데 등록한 시험이 {무리경우} · 칸 표가 더 {무리칸} · 남은 {무리남음}", {"무리확인": (), "무리": (), "무리경우": (), "=무리칸": (43, 220), "=무리남음": (43, 220, 1760)}),
    ("거름 계산", "무작위 묶음 {거름묶음} (돌려받은 행 {거름행}) · 시작점의 꼴 {거름꼴} · 나올 수 있는 결과 {거름결과} · 아는 값 하나와 견준 것 {거름견줌} · 식의 조각 {거름조각} · 거기에 쓰는 등록 기록 {거름기록}",
     {"거름묶음": (), "거름행": (), "=거름꼴": (194, 454), "거름결과": (), "거름견줌": (), "=거름조각": (194, 1760), "=거름기록": (194,)}),
    ("무작위 정상 실행", "{무작위} = 받음 {무작위받음} · 보류 {무작위보류} (변조 {변조} 을 모두 알아챔)", {"무작위받음": (), "=무작위보류": (51, 193)}),
)


def places(value, request):
    """그 수가 적힌 줄 — 다른 수의 한 토막이나 줄 번호 (`:672` · `672–676`) 는 빼고."""
    pat = re.compile(rf"(?<![\d,.\-–/`:a-f]){re.escape(str(value))}(?![\d,–a-f]\d|\d|\.\d|[a-f])")
    return {i for i, line in enumerate(request.split("\n"), 1) if pat.search(line)}


def count_table(old, new, request):
    rows = ["| 무엇 | 요청서 v6 | 이 기록 | 나오는 줄 |", "|---|---|---|---|"]
    for what, form, where in COUNTS:
        a, b, at = form.format(**old), form.format(**new), set()
        for key, lines in where.items():
            only, key = key.startswith("="), key.lstrip("=")
            here = places(old[key], request)
            assert set(lines) <= here, (what, key, old[key], set(lines) - here)
            at |= (set(lines) if only else here - set(lines)) if str(old[key]) != str(new[key]) else set()
        assert (a == b) == (not at), (what, a, b, at)
        rows.append(f"| {what} | {a} | {'그대로' if a == b else f'**{b}**'} | {' · '.join(f':{i}' for i in sorted(at)) or '—'} |")
    return "\n".join(rows)


# ---------------------------------------------------------------- 요청서를 다시 채우면 달라지는 줄
READER = (  # `numbers_v6.py` 의 읽는 함수와 그것이 읽는 출력 — 그 도구의 `numbers` 와 같은 차례. v5 와 견준 것 (`against`) 은 요청서를 쓸 때의 기록으로 잰 것이라 뺀다
    ("judged", "judge_model_v6"), ("fields", "field_table_v6 field_table_v6_checks field_table_v6_shape"), ("replayed", "replay_v6"), ("filtered", "filter_v6"), ("rolled", "random_runs_v6"), ("copied", "copies_v6"),
    ("facts", "facts_v6"), ("pieces", "facts_v6_pieces"), ("checks", "checks_table_v6"), ("tables_of_cases", "cases_v6"), ("times", "cost_v6"))
READER_EDITS = (  # 새 출력에서 꼴이 달라진 자리 — 경우의 묶음이 하나 늘었고 (마지막 둘은 그대로 줄인 표 밖의 것이다), 이은 표의 글을 고쳤고 (표 11), 폭의 글이 바뀌었고, 거름 계산에서 뒤의 평가를 두 번까지 놓는 갈래를 적은 글과 행의 갈래 (일찍 돌아온 것 · 끊긴 것) 가 바뀌었다
    (r"답과 걸린 확인이 모두 줄인 표에서와 같다 \(받음 (\d+) · 보류 (\d+) · 거부 (\d+)\)\. ", r"답은 모두 줄인 표에서와 같고 \(받음 (\d+) · 보류 (\d+) · 거부 (\d+)\), 걸린 확인도 1 을 빼고 모두 같다\. "),
    ("str(some[5][1]), str(some[6][1])", "str(some[-2][1]), str(some[-1][1])"), ("for v in some[:6]))", "for v in some[:-1]))"), ("list(J.CASES.values())[5:]]", "list(J.CASES.values())[-2:]]"),
    (r"\(봐주는 것 2e-12\) · ", r"\(봐주는 것 [^)]+\) · "), (r"\(그 가운데 (\d+) 은 뒤의 평가 두 번까지, 나머지는 한 번까지\)", r"\(뒤의 평가 한 번까지 · .+? 에서는 갈래 (\d+) 을 두 번까지도\)"),
    ('("아홉을 마치기 앞에 돌아옴", "첫 평가가 실패함")', '("아홉을 마치기 앞에 돌아와 다른 행과 함께 놓음", "하나만 마치고 돌아옴", "첫 평가가 실패함")'), (r"아홉을 마친 뒤 ([\d,]+)\)$", r"아홉을 마친 뒤 ([\d,]+) · 작업이 util 안에서 멈춤 [\d,]+\)$"))


class Unasked(ast.NodeTransformer):
    """그 도구가 스스로 하는 확인 (assert) 은 v6 때의 수를 보는 것이라, 새 폴더를 읽을 때는 뺀다. 같은 수를 이 도구의 `read` 가 따로 읽어 견준다."""
    def visit_Assert(self, node):
        return ast.Pass()


def request_numbers(folder):
    """요청서 v6 을 채우던 도구로 그 폴더를 읽는다 → ({이름: 글}, 그 도구)."""
    text = (SENT / "numbers_v6.py").read_text(encoding="utf-8")
    for a, b in READER_EDITS if folder != SENT else ():
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    tree, mine = ast.parse(text), {k: sys.modules.pop(k) for k in ("copies_v6", "field_table_v6", "judge_model_v6", "facts_v6", "loop_v6", "checks_table_v6") if k in sys.modules}
    G, NUM = {"__name__": "numbers_of_the_request", "__file__": str(folder / "numbers_v6.py")}, {}
    exec(compile(tree if folder == SENT else ast.fix_missing_locations(Unasked().visit(tree)), "numbers_v6.py", "exec"), G)
    for step, names in READER:
        G[step](*map(G["out"], names.split()), NUM)
    for k in [k for k in sys.modules if k in ("copies_v6", "field_table_v6", "judge_model_v6", "facts_v6", "loop_v6", "checks_table_v6")]:
        del sys.modules[k]
    sys.modules.update(mine)
    return NUM, G


SAME_NUMBER = {k: k for k in ("정상 정상받음 정상보류 경우 경우보류 경우거부 폴더경우 바로경우 밖부분 밖행 이은경우 줄인시험 확인 확인시작점 확인옵션 확인거부 확인보류 바탕 보류칸 칸 칸기록 칸거부 칸보류 칸받음 칸일부 칸안봄 보류칸기록 이은칸 이은칸기록 "
                               "모르는표 모르는받음 뺌기준 뺌경우 뺌사실 뺌알아챔 무리확인 무리경우 무리칸 무리남음 거름묶음 거름행 거름조각 거름기록 무작위 무작위받음 무작위보류 변조").split()} | {
    "유효": "유효기록", "무효": "무효기록", "깨진파일": "깨짐", "표의행": "확인행", "토막": "확인토막", "무리": "무리판정기", "뺌칸": "뺌칸표", "뺌남음": "뺌겹침", "거름꼴": "지은꼴", "거름결과": "지은결과", "거름견줌": "견준값", "밖행거부": "밖행거부", "밖행보류": "밖행보류"}


def refilled(request, old, new):
    """요청서의 틀을 새 폴더의 수로 다시 채우면 달라지는 줄 → {요청서의 줄}. 두 도구가 같은 수를 같게 읽었는지도 본다."""
    (was, G), (now, _) = request_numbers(SENT), request_numbers(HERE)
    assert set(was) == set(now), set(was) ^ set(now)
    for N, theirs in ((old, was), (new, now)):
        assert [theirs[k] for k in ("시간합", "시간어림", "시간상한")] == [c(v) for v in (N["비용합"], *needed(N["비용합"]))], theirs["시간상한"]
    for mine, name in SAME_NUMBER.items():
        assert n(was[name]) == n(old[mine]) and n(now[name]) == n(new[mine]), (mine, name, was[name], old[mine], now[name], new[mine])
    whole, out = G["numbers"](), set()                                      # v5 와 견준 수 (그대로다) 와 도구들의 해시 (:112 — §8 의 표가 대신한다) 까지
    assert all(whole[k] == v for k, v in was.items()) and set(whole) - set(was) > {"도구들", "옛구멍"}
    whole |= {"함수": "57", "새이름": "226", "전체이름": "642", "RED이름": "466"}      # 시험의 함수와 이름의 수는 출력이 아니라 요청서 §6-1 에서 센 것이다 (check_request.py:437). 정정 기록은 시험의 이름을 더하지 않으므로 그대로다
    for form in json.loads((SENT / "TEMPLATES_v6.json").read_text(encoding="utf-8")):
        a, b = G["fill"](form, whole), G["fill"](form, {**whole, **now, "도구들": "§8"})
        found = [m.start() for m in re.finditer(re.escape(a), request)]
        assert found and "⟦" not in a, form[:200]                           # 옛 수로 채운 토막은 모두 요청서에 글자 그대로 있어야 한다
        if a != b:
            a, b = a.split("\n"), b.split("\n")
            gone = {k for tag, i, j, _, _ in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != "equal" for k in (range(i, j) if i < j else [max(i - 1, 0)])}
            out |= {request.count("\n", 0, at) + 1 + k for at in found for k in gone}
    return out


def told_lines(text):
    """그 글에 적힌 요청서의 줄 — `:446` · `:1360 – :1583`."""
    out = set()
    for a, b in re.findall(r"(?<![\w.`]):(\d+)(?:`? ?– ?`?:?(\d+))?", text):
        out |= set(range(int(a), int(b or a) + 1))
    return out


def shown(what, N):
    return next(form for name, form, _ in COUNTS if name == what).format(**N)


# ---------------------------------------------------------------- 두 모형의 답 — against_v6.out.txt
FEW = re.compile(r"(\d+) (\w+)(?: \(((?:[^()]|\([^()]*\))*)\))?")


def told(text):
    """'start_match 거부 6 row_type (수와 점) · options_binding 받음' → '거부 — 6 `row_type` '수와 점''."""
    item, option = re.fullmatch(r"start_match (.+) · options_binding (.+)", text).groups()
    assert option == "받음", text
    if item == "받음":
        return "받음"
    word, rest = item.split(" ", 1)
    return f"{word} — " + " · ".join(f"{no} `{name}`" + (f" '{where}'" if where else "") for no, name, where in FEW.findall(rest))


def answers():
    text = (HERE / "against_v6.out.txt").read_text(encoding="utf-8")
    return {m[1]: (told(m[2]), told(m[3])) for m in re.finditer(r"(?m)^   (\w+): v6 (start_match .+?) → (start_match .+)$", text)}, text


def registered(M, name, text):
    """기록에 적은 답이 그 모형이 그 이름에 적어 둔 기대 답과 같은가. 자리를 적지 않고 등록한 거부는 번호와 이름까지만 견준다."""
    show = lambda v: f"{v[0]} `{v[1]}`" + (f" '{v[2]}'" if len(v) > 2 and v[2] else "")
    want = M.WAITS.get(name, ()) if name in M.NORMAL else next(k[1] for k in M.EVERY if k[0] == name)["start_match"]
    if want and type(want[0]) is int:
        return text == "거부 — " + show(want) or len(want) == 2 and text.startswith("거부 — " + show(want) + " ")
    return text == ("보류 — " + " · ".join(map(show, want)) if want else "받음")


def failed_again(said, which):
    """재평가만 실패한 행 스물둘의 답을 확인마다 모아 적은 것 — 하나만 다른 답은 이름을 붙인다."""
    names = [k for k in said if re.match(r"(row|ratio)_failed_again_beside_", k)]
    assert len(names) == 22
    by = Counter(said[k][which] for k in names)
    show = [f"{k.removeprefix('거부 — ') if which else k} {v}" if v > 1 else f"{k} (`{next(x for x in names if said[x][which] == k)}`)" for k, v in by.most_common()]
    assert not which or all(k.startswith("거부 — ") for k in by)
    return ("거부 — " if which else "") + " · ".join(show)


def filled():
    """틀의 자리에 넣을 것 모두."""
    J, WAS = load("judge_model_v6", HERE / "judge_model_v6.py"), load("judge_model_as_sent", SENT / "judge_model_v6.py")
    old, new, request = read(SENT), read(HERE), REQUEST.read_text(encoding="utf-8")
    said, ag = answers()
    held = {(name, where) for want in J.WAITS.values() for _, name, where in want}
    left = [k for k in J.HOLD if k not in held]
    normals, cases = [k for k in J.NORMAL if k not in WAS.NORMAL], [k[0] for k in J.EVERY if k[0] not in {w[0] for w in WAS.EVERY}]
    assert set(WAS.NORMAL) < set(J.NORMAL) and {w[0] for w in WAS.EVERY} < {k[0] for k in J.EVERY} and set(normals + cases) <= set(said)
    rg = (HERE / "red_green_v6.out.txt").read_text(encoding="utf-8")
    first = one(r"(?m)^== 새 기록과 기대 답만 — 규칙은 요청서 v6 그대로 — 정상 (\d+): 기대대로 (\d+) · 아닌 것 (\d+) · 경우 (\d+): 기대대로 (\d+) · 아닌 것 (\d+)$", rg)
    steps = re.findall(r"(?m)^== (R\d+ .+?) — 정상 (\d+): 기대대로 (\d+) · 아닌 것 (\d+) · 경우 (\d+): 기대대로 (\d+) · 아닌 것 (\d+)$", rg)
    strayed = re.findall(r"(?m)^  기대에서 벗어난 것 (\d+)", rg)
    assert len(steps) == len(strayed) == 12 and steps[-1][3] == steps[-1][6] == "0" and set(strayed) == {"0"} and {t.split()[0] for t, *_ in steps} == {f"R{k}" for k in range(1, 12)}, (len(steps), strayed)
    ends = dict(re.findall(r"(받음|보류|거부) (\d+)", one(r"(?m)^== v6 의 모형이 지은 정상 기록 177 을 고친 판정기에 넣으면 — (.+)$", ag)))
    rebuilt = [one(rf"(?ms)^== {kind} \d+ \(v6.*?\n  있던 이름 가운데 기록의 내용이 바뀐 것 (\d+): ([^\n]*)\n", ag) for kind in ("정상 기록", "받지 않아야 하는 경우")]
    word = lambda some: " · ".join(f"`{k}`" for k in some)
    why = Counter()                                                         # 내용이 바뀐 기록의 까닭 — 두 무리를 더한 것
    for line, twice in re.findall(r"(?m)^  바뀐 까닭마다 기록의 수 — (.+) · 까닭이 둘인 기록 (\d+)$", ag):
        why.update({k: int(v) for k, v in (one(r"^(.+) (\d+)$", part) for part in line.split(" · "))} | {"둘": int(twice)})
    both = re.findall(r"(?m)^   \w+: ((?:돌려준 점의 끝자리|유한하지 않은 평가 2,000 번 → 1,000 번) \(행 \d+\)(?: · .+)?)$", ag)
    assert sum(" · " in v for v in both) == why["둘"] and sum(why.values()) - 2 * why["둘"] == n(rebuilt[0][0]) + n(rebuilt[1][0]), (why, rebuilt)
    strict = {k: v for k, *v in re.findall(r"(?m)^== (.+?) 의 정상 기록 (\d+) 과 전체 크기의 것 (\d+) — 셈의 차례 셋에서 다시 판정한 것 \d+ · 답이 달라진 기록 (\d+)$", (HERE / "possible_v6.out.txt").read_text(encoding="utf-8"))}
    assert set(strict) == {"요청서 v6", "이 폴더"} and strict["요청서 v6"][:2] == [old["정상"], "5"] and strict["이 폴더"] == [new["정상"], "5", "0"], strict
    fl, rp = ((HERE / f"{name}.out.txt").read_text(encoding="utf-8") for name in ("filter_v6", "replay_v6"))
    entry = one(r"(?m)^   처음 드는 값의 식 \(정정 기록의 R11\) 을 빼고 행을 하나씩 놓아 보면 — 더 받는 꼴 (\d+) \(영역 A1 의 시작점 (\d+)\) · 돌려받은 값 inf · 평가 2,000 번 가운데 유한하지 않은 것 ([\d,]+) – ([\d,]+) 번 · 덜 받는 꼴 0$", fl)
    V = {f"{which}:{name}": v[k] for name, v in said.items() for k, which in enumerate(("was", "now"))}
    V |= {"was:beside": failed_again(said, 0), "now:beside": failed_again(said, 1), "table_counts": count_table(old, new, request)}
    part = TEMPLATE.read_text(encoding="utf-8").split("\n## 3. ")[1].split("\n## 5. ")[0].replace("{{table_counts}}", V["table_counts"])
    need, more = needed(new["비용합"])
    V |= limit_words(need, more)
    part = part.replace("{{cost_word}}", V["cost_word"])                    # 상한을 적은 줄은 모자랄 때만 말한다
    again = refilled(request, old, new)
    table, changed = checks_table(request), set(table_lines(changed_checks()[0], request))
    assert changed <= again and len((again & table) - changed) <= len(changed_checks()[1]), (changed - again, (again & table) - changed)      # 확인의 표에서 달라지는 줄 = 까닭이나 근거 줄이 바뀐 행 + 새 행이 끼는 자리
    rest = sorted(again - told_lines(part) - table)                         # 근거의 셈을 적은 나머지 자리 — 표에도 글에도 없는 것. 확인의 표 (§4-12) 는 규칙이라 §3 의 '표 전체' 줄이 대신한다
    assert set(rest) == set(REST), rest                                     # 하나씩 눈으로 본 것만이다 — 표의 줄이 빠지면 그 줄이 여기로 흘러들어 온다
    V |= {"other_lines": " · ".join(f":{i}" for i in rest), "again": str(len(again))}
    V |= {k: str(new[v]) for k, v in {"group_left": "무리남음", "checks": "확인", "refuse": "확인거부", "hold": "확인보류", "normals": "정상", "normals_ok": "정상받음", "normals_held": "정상보류", "cases": "경우", "cases_refused": "경우거부", "cases_held": "경우보류", "direct": "refuses", "direct_refused": "refuses거부",
                                      "direct_held": "refuses보류", "joined_cases": "이은경우", "valid": "유효", "wide": "밖행", "wide_refused": "밖행거부", "wide_held": "밖행보류", "alone": "뺌남음", "premise_a": "전제가", "premise_b": "전제나", "premise_c": "전제다", "premise_d": "전제라", "rows": "표의행", "pieces": "토막", "f_starts": "거름시작점", "f_shapes": "거름꼴", "f_ways": "거름갈래", "f_results": "거름결과", "f_pieces": "거름조각", "f_records": "거름기록",
                                      "r_runs": "무작위", "r_ok": "무작위받음", "r_held": "무작위보류", "r_wrong": "변조", "far_cells": "이은칸", "far_changes": "이은칸기록"}.items()}
    same = {"broken": "깨진파일", "invalid": "무효"}                        # 기록이 '그대로' 라고 적는 것
    assert all(old[v] == new[v] for v in same.values()), [(v, old[v], new[v]) for v in same.values()]
    V |= {k: str(new[v]) for k, v in same.items()}
    assert all(old["까닭"][k] == new["까닭"][k] for k in old["까닭"] if k not in ("최적화기가 돌려준 값", "부분 기록의 수와 점")) and set(old["까닭"]) == set(new["까닭"]), (old["까닭"], new["까닭"])
    real = one(r"(?m)^정정 기록의 확인 — (돌려준 좌표 [\d,]+) 가운데 어느 축척한 좌표에서도 나오지 않는 것 (0) · J_V · J_D · J_Vs 의 값 가운데 배정도 실수의 제곱근이 아닌 것 (0) · 값이 하나도 없던 행 (0)$", rp)
    fell = one(r"(?m)^처음 아홉 평가에서 util 이 오류를 낸 \(자료 행, 점\) (\d+) — .+ · 같은 자료 행의 어느 행이든 그 점을 마쳤거나 값과 함께 돌려받은 것 (0)$", rp)
    V |= {f"wide_{k}": str(sum(name.startswith(k + "_") for name, *_ in J.WIDE_REFUSE)) for k in ("a2", "later", "a1")}
    V |= {f"rebuilt_{k}": str(why[v]) for k, v in {"edge": "돌려준 점의 끝자리", "lost": "유한하지 않은 평가 2,000 번 → 1,000 번", "root": "제곱근이 아니던 값", "rows": "다른 행으로", "twice": "둘"}.items()}
    V |= {"new_normals": str(len(normals)), "strict_old": str(n(old["정상"]) + 5), "strict_old_odd": strict["요청서 v6"][2], "strict_new": str(n(new["정상"]) + 5)}
    windows, found = of_the_rules(cases, said, ("R1", "R2")), of_the_rules(cases, said, ("R9", "R10"))      # 두 창의 차단을 막는 것 · 우리 검토자가 찾은 구멍을 막는 것
    assert found[0] == found[1] + found[2]                              # 요청서 v6 이 이미 거부하던 것은 우리가 찾은 구멍이 아니다
    V |= {"old_checks": old["확인"], "old_refuse": str(old["확인거부"]), "old_hold": old["확인보류"], "new_cases": str(len(cases)), "new_total": str(len(normals) + len(cases)), "new_ok_in_old": str(sum(said[k][0] == "받음" for k in cases)),
          "changed_rows": str(len(changed_checks()[0])), "hold_covered": str(len(J.HOLD) - len(left)), "hold_uncovered": " · ".join(f"`{a}`" + (f" '{b}'" if b else "") for a, b in left), "red_off": str(n(first[2]) + n(first[5])),
          "old_normals_now": " · ".join(f"{k} {ends[k]}" for k in ("받음", "보류", "거부")), "rebuilt_normals": rebuilt[0][0], "rebuilt_names": word(rebuilt[0][1].split(" · ")), "rebuilt_cases": rebuilt[1][0],
          "fields": shown("칸 표", new), "facts": shown("사실 표", new), "copies": shown("사본 표", new), "leave_one": shown("확인을 하나씩 어디서나 뺀 판정기", new),
          "real": f"{real[0]} 가 모두 나올 수 있는 수이고 (R1), J_V · J_D · J_Vs 의 값이 모두 배정도 실수의 제곱근이며 (R7), 값이 하나도 없던 행은 {real[3]} 이고 (R6), 처음 아홉 평가에서 `util` 이 오류를 낸 점 {n(fell[0]):,} (자료 행마다 따로 셈) 에 값을 적은 행은 {fell[1]} 이다 (R9)", "real_wrong": str(sum(map(n, (*real[1:], fell[1])))),
          "new_normals_word": KOREAN[len(normals)], "codex_cases": str(windows[0]), "codex_ok_in_old": str(windows[1]), "found_cases": str(found[0]), "found_ok_in_old": str(found[1]), "found_held_in_old": str(found[2]), "strict_new_odd": strict["이 폴더"][2], "r11_forms": f"{entry[0]} (시작점 {entry[1]} 에서)", "r11_lost": f"{entry[2]} – {entry[3]}", "red_end": str(n(steps[-1][3]) + n(steps[-1][6])), "red_strayed": "·".join(sorted(set(strayed))),
          "changed_lines": " · ".join(f":{i}" for i in table_lines(changed_checks()[0], request)), "f_refused": new["거름거부"], "f_extra": new["거름더받음"], "f_missed": one(r"(?m)^   알아채지 못한 조각 (0)$", fl), "facts_passed": new["일부받음"], "r_refused": new["무작위거부"], "r_missed": new["변조놓침"], "cost_sum": c(new["비용합"]), "cost_all": c(need),
          "cost_table": "\n".join(["| 시험 묶음 | 판정한 기록 | 시간 | 가장 많이 쓴 기억 장치 |", "|---|---|---|---|"] + [f"| {a} | {b} | {int(s):,} s | {m} MiB |" for a, b, s, m in new["비용"]]),
          "pinned": pinned(), "steps": step_table(first, steps)}
    assert needed(old["비용합"]) == (13881, 14400) and "여섯의 합은 6,639 s 다" in request and "13,881 s" in request
    return V, J, WAS, normals, cases, said, request


REST = {205: "한 칸만 바꿔도 받지 않는 칸 — 사실 표가 목록과 맞춰 본 수", 206: "한 사실의 조각을 찾으며 판정한 기록의 수", 221: "지름길을 쓴 판정과 쓰지 않은 판정을 견준 기록의 수", 558: ":205 와 같은 수", 725: "사본 표의 갈래 하나에 든 묶음과 이름의 수",
        815: "모두 함께 바꾸면 받는 묶음의 수", 852: "전제마다 확인의 표에 있는 행의 수"}      # 요청서에서 다시 채우면 달라지는 줄 가운데 정정 기록의 표와 글에 없는 것 — 모두 근거로 잰 셈이고 규칙이 아니다


KOREAN = {11: "열하나", 12: "열둘", 13: "열셋", 14: "열넷", 15: "열다섯", 16: "열여섯", 17: "열일곱", 18: "열여덟", 19: "열아홉"}


def checks_table(request):
    """요청서 §4-12 의 표의 줄 모두."""
    return {i for i, line in enumerate(request.split("\n"), 1) if re.match(r"\| (?:시작점|옵션) \d+ \| `\w+` \| ", line)}


def table_lines(keys, request):
    """요청서 §4-12 의 표에서 그 확인들 (번호, 이름, 자리) 이 적힌 줄."""
    rows = [(i, line.split(" | ")) for i, line in enumerate(request.split("\n"), 1) if re.match(r"\| (?:시작점|옵션) \d+ \| `\w+` \| ", line)]
    out = []
    for no, name, where in keys:
        at = [i for i, row in rows if row[0] == f"| 시작점 {no}" and row[1] == f"`{name}`" and (where in row[2].split(" · ") if where else row[2] in ("—", "(이름만)"))]
        assert len(at) == 1, (no, name, where, at)
        out += at
    return sorted(set(out))


def needed(total):
    """여섯 묶음의 합 → (M8 의 어림, 상한) — 요청서 :1340 의 셈: 판정기가 모형보다 두 배 느리고, 재지 못한 것이 2026-12-08 의 GREEN 전체 (120.6 s) 의 다섯 배라고 보고, 600 s 단위로 올린다 (numbers_v6.py 의 times)."""
    guess = 2 * total + 603
    return guess, -(-guess // 600) * 600


def limit_words(need, more, limit=14_400):
    """M8 의 시간 상한 (요청서 :1340 · :1649 · :1876) — 요청서의 셈으로 모자라면, 요청서의 방법대로 올린 수를 권하는 글."""
    if more <= limit:
        return {"cost_word": "그대로 둔다", "cost_word_short": "그대로다", "limit_note": "", "limit_ask": ""}
    more = c(more)
    return {"cost_word": f"모자란다. **1저자가 {more} s 로 올리면** :1340 · :1649 · :1876 의 14,400 s 를 그 수로 읽는다 (요청서가 상한을 잡은 방법 그대로 600 s 단위로 올린 수다 · 구현 승인 때 함께 정한다 · 권고: 올린다). 올리지 않으면 14,400 s 그대로이고, 넘으면 요청서대로 멈추고 보고한다", "cost_word_short": f"모자란다 — {more} s 로 올릴지를 AL2 에서 함께 여쭙는다",
            "limit_note": " — M8 의 시간 상한만 빼고 (§4)", "limit_ask": f" · M8 의 시간 상한은 14,400 s 에서 {more} s 로 올린다 (기록이 늘어 요청서의 셈으로 {c(need)} s 가 된다)"}


def of_the_rules(cases, said, rules):
    """이 규칙들의 새 경우 — 기록 §5-2 의 표에서 규칙이 그것인 줄의 이름 → (모두, 요청서 v6 의 규칙이 받던 것, 보류하던 것)."""
    part = TEMPLATE.read_text(encoding="utf-8").split("\n### 5-2")[1].split("\n### 5-3")[0]
    names = [k for row in re.findall(rf"(?m)^\| (`.+) \| (?:{'|'.join(rules)}) \|$", part) for k in re.findall(r"`([a-z0-9_]+)`", row.split(" | ")[0])]
    assert names and set(names) <= set(cases) and len(names) == len(set(names)), names
    return len(names), *(sum(said[k][0].split(" — ")[0] == way for k in names) for way in ("받음", "보류"))


def changed_checks():
    """확인의 표에서 답은 그대로인데 까닭 · 근거 줄 · 전제가 바뀐 확인 [(번호, 이름, 자리)] · 새 확인 [(번호, 이름, 자리, 답)]."""
    told_in = lambda f: {(r["item"], r["no"], r["check"], w): (r["answer"], r["why"], r["premise"], r["lines"]) for r in json.loads((f / "CHECKS_v6.json").read_bytes())["rows"] for w in r["where"]}
    a, b = told_in(SENT), told_in(HERE)
    assert set(a) < set(b) and all(a[k][0] == b[k][0] for k in a)
    return [k[1:] for k in a if a[k] != b[k]], [(*k[1:], b[k][0]) for k in b if k not in a]


def pinned():
    rows = ["| 파일 | 요청서 v6 의 것 | 이 폴더의 것 |", "|---|---|---|"]
    for name in ("judge_model_v6.py", "loop_v6.py", "field_table_v6.py", "FIELD_TABLE_v6.json", "copies_v6.py", "COPIES_v6.json", "facts_v6.py", "FACTS_v6.json", "checks_table_v6.py", "CHECKS_v6.json"):
        a, b = ((f / name).read_bytes() for f in (SENT, HERE))
        show = lambda raw: f"{len(raw):,} B `{hashlib.sha256(raw).hexdigest()}`"
        rows.append(f"| `{name}` | {show(a)[:-57]}…` | " + ("바이트까지 같다" if a == b else show(b)) + " |")
    return "\n".join(rows)


def step_table(first, steps):
    rows = ["| 넣은 것 | 정상 — 기대와 다른 것 | 경우 — 기대와 다른 것 |", "|---|---|---|", f"| 새 기록과 기대 답만 (규칙은 요청서 v6 그대로) | {first[2]} | {first[5]} |"]
    return "\n".join(rows + [f"| {t} | {a} | {b} |" for t, _, _, a, _, _, b in steps])


# ---------------------------------------------------------------- 표 셋이 약해지지 않았는가 · 바뀐 줄
STRICT = {"받음": 0, "보류": 1, "거부": 2}


def leaves(v, path=()):
    """JSON 의 잎 — (자리, 값). 칸 표의 갈래 (본다 · 일부만 본다 · 보지 않는다) 는 답에서 나온 것이라 자리에서 뺀다. 사본 표의 묶음은 적힌 자리의 이름들로 부르고, '밝힘' 은 받는 자리다."""
    if type(v) is dict and "견줌" in v:
        v = {**{k: x for k, x in v.items() if k not in ("견줌", "밝힘")}, "답": {k: v["견줌"].get(k, "받음") if k not in v["밝힘"] or k not in v["견줌"] else [v["견줌"][k], "받음"] for k in {**v["견줌"], **v["밝힘"]}}}
    if type(v) is dict:
        for k, x in v.items():
            yield from leaves(x, path if not path and k in ("본다", "일부만 본다", "보지 않는다") else path + (k,))
    elif type(v) is list and v and all(type(x) in (dict, list) for x in v):
        for i, x in enumerate(v):
            yield from leaves(x, path + (" · ".join(sorted({**x["견줌"], **x["밝힘"]})) if type(x) is dict and "견줌" in x else i,))
    else:
        yield path, v


def strict(v):
    """잎에 적힌 답의 엄한 정도 — 답이 아니면 빈 것. 처음 자리와 마지막 자리의 답이 다르면 둘이 적혀 있다."""
    out = [max((k for w, k in STRICT.items() if re.search(rf"(?:^|[ +]){w}(?: |$)", x)), default=None) for x in (v if type(v) is list else [v]) if type(x) is str]
    return [] if None in out else out


def compared(name):
    """그 표의 답이 적힌 자리를 옛 것과 견준다 → (견준 자리의 수, 새 자리, 엄해진 자리, 걸린 확인이 바뀐 자리, 답이 아닌 글이 바뀐 자리의 수). 약해졌거나 없어진 자리가 있으면 멈춘다."""
    a, b = (dict(leaves(json.loads((f / name).read_bytes()))) for f in (SENT, HERE))
    n_seen, new, up, moved, other = 0, [], [], [], 0
    for k in sorted(set(a) | set(b), key=str):
        x, y = strict(a.get(k)), strict(b.get(k))
        if not x and not y:
            other += a.get(k) != b.get(k)
        elif not x and k not in a:
            new.append(k)
        else:
            assert x and y, (name, "없어졌다", k, a.get(k), b.get(k))
            assert (all(i <= j for i, j in zip(x, y)) if len(x) == len(y) else min(x) <= min(y) and max(x) <= max(y)), (name, "약해졌다", k, a[k], b[k])
            n_seen += 1
            (up if (min(x), max(x)) != (min(y), max(y)) else moved).extend([k] if a[k] != b[k] else [])
    return n_seen, new, up, moved, other


def tools_diff(names):
    out = []
    for name in names:
        a, b = ((f / name).read_text(encoding="utf-8").splitlines(keepends=True) for f in (SENT, HERE))
        assert a[-1].endswith("\n") and b[-1].endswith("\n")
        out += difflib.unified_diff(a, b, f"{SENT.name}/{name}", f"{HERE.name}/{name}", n=0)
    return "".join(out)


# ---------------------------------------------------------------- 보기
def fragments(record, request):
    """§3 의 표 — 토막이 적힌 줄에 있는가."""
    lines, part, seen = request.split("\n"), record.split("\n## 3. ")[1].split("\n## 4. ")[0], 0
    for row in re.findall(r"(?m)^\| (:\d+.*?) \| (.+?) \| .+ \| .+ \|$", part):
        at, quotes = [int(v) for v in re.findall(r":(\d+)", row[0])], re.findall(r'"([^"]+)"', row[1])
        if row[1] == "표 전체":
            continue
        assert quotes and all(any(q in lines[i - 1] for i in at) for q in quotes), (row[0], [q for q in quotes if not any(q in lines[i - 1] for i in at)])
        assert all(any(q in lines[i - 1] for q in quotes) for i in at), (row[0], [i for i in at if not any(q in lines[i - 1] for q in quotes)])
        seen += len(quotes)
    return seen


ELSEWHERE = {"디스크 표본:", "빈 조각"}                                   # 요청서도 원장도 아니라 실행기의 글과 넘파이의 오류에서 온 따온 글
OURS = re.compile(r'\*\*R11 을 빼면 이 문장을 더한다:\*\* "[^"\n]+"')              # 따온 글이 아니라 우리가 적어 둔, 더할 문장


def quoted(record, request):
    """§3 밖에서 큰따옴표로 따온 글 — 요청서나 원장 (§237 까지) 에 글자 그대로 있는가. 그 줄에 요청서의 줄 번호가 적혀 있으면 먼저 그 줄을 본다 → (요청서의 것, 원장의 것)."""
    lines, ledger, left, seen = request.split("\n"), LEDGER.read_text(encoding="utf-8").split("\n## §238 ")[0], set(ELSEWHERE), [0, 0]
    rest = record.split("\n## 3. ")[0] + record.split("\n## 4. ")[1]
    assert len(OURS.findall(rest)) == 1
    for row in OURS.sub("", rest).split("\n"):
        at = [int(v) for v in re.findall(r"(?<![\w.`]):(\d{2,4})(?!\d)", row)]
        for q in re.findall(r'"([^"\n]+)"', row):
            if q in ELSEWHERE:
                left.discard(q)
                continue
            here = any(q in lines[i - 1] for i in at) if at else q in request
            assert here or q in ledger, (at, q)
            seen[not here] += 1
    assert not left, left
    return seen


def named(record, title, until):
    """그 절의 표에서 첫 칸의 이름들 — 한 줄에 여럿이면 함께."""
    part = record.split(f"\n### {title}")[1].split(f"\n### {until}")[0]
    return [re.findall(r"`([a-z0-9_]+)`", row.split(" | ")[0]) for row in re.findall(r"(?m)^\| (`.+?) \|$", part)]


def by_the_steps(record):
    """§5 의 표에 적은 규칙이, 규칙을 하나씩 넣어 돌렸을 때 그 기록이 기대대로가 된 단계의 규칙과 같은가 → 견준 이름의 수."""
    steps = re.findall(r"(?m)^== (R\d+) .+\n  기대대로가 된 것 (\d+): (.*)$", (HERE / "red_green_v6.out.txt").read_text(encoding="utf-8"))
    made = {k: rule for rule, count, names in steps for k in names.split(" · ") if k}
    assert len(steps) == 12 and sum(int(count) for _, count, _ in steps) >= len(made) > 0
    cell = {}
    for title, until in (("5-1", "5-2"), ("5-2", "5-3")):
        for row in re.findall(r"(?m)^\| (`.+) \|$", record.split(f"\n### {title}")[1].split(f"\n### {until}")[0]):
            cell |= {k: re.findall(r"R\d+", row.split(" | ")[-1]) for k in re.findall(r"`([a-z0-9_]+(?:_…)?)`", row.split(" | ")[0])}
    seen = 0
    for k, rule in made.items():
        at = cell.get(k) or next((v for name, v in cell.items() if name.endswith("_…") and k.startswith(name[:-1])), None)
        assert at is None or rule in at, (k, rule, at)
        seen += at is not None
    return seen, len(made)


def main():
    assert hashlib.sha256(REQUEST.read_bytes()).hexdigest() == REQUEST_SHA and digest(SENT) == (SENT_SHA, SENT_FILES), digest(SENT)
    print(f"1. 요청서 v6 과 그 근거 폴더의 파일 {SENT_FILES} 은 보낸 바이트 그대로다")
    V, J, WAS, normals, cases, said, request = filled()
    text = TEMPLATE.read_text(encoding="utf-8")
    used = set(re.findall(r"\{\{([^{}]+)\}\}", text))
    assert used <= set(V), used - set(V)
    text = re.sub(r"\{\{([^{}]+)\}\}", lambda m: V[m[1]], text)
    if "--write" in sys.argv:
        RECORD.write_text(text, encoding="utf-8")
    assert RECORD.read_text(encoding="utf-8") == text
    for block in re.findall(r"(?m)(?:^\|.*\n)+", text + "\n"):
        assert len({len(re.sub(r"\\\|", "", row).split("|")) for row in block.rstrip("\n").split("\n")}) == 1, block[:200]
    print(f"2. 틀의 자리 {len(used)} 를 두 폴더의 출력으로 다시 채운 것이 기록과 바이트까지 같다 · {len(text.encode('utf-8')):,} B · sha256 {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
    a, b = quoted(text, request)
    print(f"3. §3 의 '지금 글' 토막 {fragments(text, request)} 이 모두 적힌 줄에 글자 그대로 있다 · 다른 절에서 따온 글도 글자 그대로다 (요청서 {a} · 원장 {b})")
    print(f"4. §4 의 줄 {len(COUNTS)} — 옛 수의 토막이 모두 요청서에 있고, 옛 출력에서 읽은 수와 새 출력에서 읽은 수를 같은 꼴로 견줬다")
    E = load("edits_v6", HERE / "edits_v6.py")
    assert all(E.made(name).encode("utf-8") == (HERE / name).read_bytes() for name in E.FILES) and all((HERE / name).read_bytes() == (SENT / name).read_bytes() for name in E.SAME)
    left = told_lines(text.split("\n## 3. ")[1].split("\n## 5. ")[0])
    assert "other_lines" in used and V["other_lines"] and refilled(request, read(SENT), read(HERE)) <= left | checks_table(request)
    print(f"5. 바꾸기를 옛 도구에 넣으면 이 폴더의 도구 {len(E.FILES)} 가 되고, {len(E.SAME)} 은 옛 것과 바이트까지 같다")
    more, fresh = [k for k in J.HOLD if k not in WAS.HOLD], changed_checks()[1]
    rules = text.split("\n## 2. ")[1].split("\n## 3. ")[0]
    assert set(WAS.HOLD) < set(J.HOLD) and {k[1:3] for k in fresh if k[3] == "보류"} == set(more)
    assert Counter(re.findall(r"(?m)^\| \*\*R\d+\*\*[^|]* \| (\d+) `(\w+)` '([^']+)' \(\*\*새 이름\*\*\) \| (?:\*\*)?(거부|보류)", rules)) == Counter((str(a), *b) for a, *b in fresh) and rules.count("(**새 이름**)") == len(fresh) == 6, fresh
    first, second = named(text, "5-1", "5-2"), named(text, "5-2", "5-3")
    again = [k for k in cases if re.match(r"(row|ratio)_failed_again_beside_", k)]
    listed = [k for row in second for k in row if k in cases]
    assert [k for row in first for k in row] == normals and Counter(listed + again) == Counter(cases), (set(cases) ^ set(listed + again))
    for row in first + second:
        row = [k for k in row if k in cases or k in normals]
        assert len({said[k] for k in row}) <= 1, (row, {said[k] for k in row})
    was, now = ({**{k: tuple(M.WAITS.get(k, ())) for k in M.NORMAL}, **{k[0]: repr(k[1]) for k in M.EVERY}} for M in (WAS, J))
    moved = [k for k in was if was[k] != now[k]]
    part = text.split("\n### 5-3")[1].split("\n### 5-4")[0].split("**이름은 그대로인데")[0]
    rows = [re.findall(r"`([a-z0-9_]+)`", row.split(" | ")[0]) for row in re.findall(r"(?m)^\| (`.+?) \|$", part)]
    assert Counter(k for row in rows for k in row) == Counter(moved) and all(len({said[k] for k in row}) == 1 for row in rows), (set(moved) ^ {k for row in rows for k in row})
    for k in normals + cases + moved:                                       # 기록에 적은 답은 돌려서 나온 것이다 — 모형에 적어 둔 기대 답과도 같아야 한다
        assert registered(J, k, said[k][1]) and (k not in moved or registered(WAS, k, said[k][0])), (k, said[k])
    print(f"6. 새 확인 {len(fresh)} (보류 {len(more)} · 거부 {len(fresh) - len(more)}) · 새 정상 기록 {len(normals)} · 새 경우 {len(cases)} · 기대가 바뀐 이름 {len(moved)} 이 두 모형을 견준 것과 같고, 적은 답이 모형에 등록한 기대 답과 같으며, 한 줄에 묶어 적은 이름들은 답도 같다")
    print("   §5 의 표에 적은 규칙은, 규칙을 하나씩 넣어 돌렸을 때 그 기록이 기대대로가 된 단계의 것이다 — 견준 이름 {} (그 단계들에서 기대대로가 된 것 {} · 나머지는 이름은 그대로인데 내용이나 답이 바뀐 옛 기록이다)".format(*by_the_steps(text)))
    a, b = cited(text, sys.argv[sys.argv.index("--cobyqa") + 1] if "--cobyqa" in sys.argv else None)
    print(f"7. 기록이 인용한 소스의 자리 {a} 에 적어 둔 글이 있다" + (f" (COBYQA 원문의 자리 {b} 는 --cobyqa 없이 보지 않았다)" if b else " (COBYQA 원문까지)"))
    print(f"8. 요청서를 채우던 도구로 새 출력을 읽어 다시 채우면 달라지는 줄 {V['again']} — 모두 기록의 §3 · §4 에 있다 (그 가운데 '나머지 자리' 로 적은 것 {V['other_lines'].count(':')})")
    for name in ("FIELD_TABLE_v6.json", "COPIES_v6.json", "FACTS_v6.json"):
        seen, new, up, moved, other = compared(name)
        print(f"9. {name}: 답이 적힌 자리 {seen} 을 옛 것과 견줬다 — 약해진 것 0 · 엄해진 것 {len(up)} · 답은 같고 걸린 확인이 바뀐 것 {len(moved)} · 새 자리 {len(new)}")
        for word, some in (("엄해짐", up), ("확인이 바뀜", moved)):
            for k in some:
                print(f"     {word}: " + " | ".join(map(str, k))[:400])
    was, now = (json.loads((f / "FACTS_v6.json").read_bytes())["그대로 두어도 걸리는 보류"] for f in (SENT, HERE))
    more = sorted(set(now) - set(was))
    assert len(was) == 4 and {k: now.get(k) for k in was} == was and more == ["완료 행의 값이 유한한가"] and f"**다섯이다** — '{more[0]}' 를 더한다" in text, more
    print(f"   바탕 기록이 그대로 두어도 보류인 사실 {len(was)} → {len(now)} — 더해진 것은 '{more[0]}' 하나이고 ({now[more[0]]}) 나머지는 그대로다")
    diff = tools_diff(E.FILES).encode("utf-8")
    if "--write" in sys.argv:
        (HERE / "TOOLS_v6_to_correction.diff").write_bytes(diff)
    assert (HERE / "TOOLS_v6_to_correction.diff").read_bytes() == diff
    print(f"   TOOLS_v6_to_correction.diff 는 도구 {len(E.FILES)} 의 바뀐 줄 그대로다 — {len(diff):,} B")


if __name__ == "__main__":
    main()
