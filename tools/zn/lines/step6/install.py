# 6 단계의 시작 스크립트 · 문서를 설정 하나에서 만들어 사본에 넣는다.  python3 install.py <사본> <설정.json>
# 설정: {"묶음": "6a"|"6b", "세트": 이름, "날짜": "2026-12-30", "훑기_기록": 경로, "기계": [{"이름": "hit2", "앞": "zn3b", "앞_폴더": "zn3b_2026_12_30", "종": [...], "말": "…", "시간": 40}, …]}
import hashlib, json, os, re, sys
D, CFG = sys.argv[1:3]; L = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: open(p, encoding="utf-8").read(); fp = lambda b: hashlib.sha256(b).hexdigest()
c = json.load(open(CFG, encoding="utf-8")); k = c["묶음"]; NAME = "zn" + k; setp = "db/inputs/" + c["세트"]; tag = {"6a": "iodine_paa", "6b": "iodine_pvdf"}[k]; day = c["날짜"]
doc = f"kb/projects/zn_step{k}_{tag}_{day.replace('-', '_')}.md"
what = {"6a": ("6 단계의 앞 묶음 (I₂ · I₃⁻ 가 PAA 에 붙나)", "6 단계 앞 묶음"), "6b": ("6 단계의 뒤 묶음 (I₂ · I₃⁻ 가 PVDF · 셀룰로스에 붙나)", "6 단계 뒤 묶음")}[k]
ms = c["기계"]; names = [m["이름"] for m in ms]
order = [s["name"] for s in json.load(open(os.path.join(D, setp, "FUNNEL.json"), encoding="utf-8"))["species"]]
assert sorted(sum((m["종"] for m in ms), [])) == sorted(order) and all(m["종"] == [n for n in order if n in m["종"]] for m in ms), "기계들의 종을 합친 것이 세트와 다르거나 차례가 다르다"
s = rd(L + "/start.tmpl.sh"); cases = "\n".join(f'  {m["이름"]}) QT={m["앞"]}; Q={m["앞_폴더"]}; SP="{" ".join(m["종"])}"; WHAT="{m["말"]}";;' for m in ms)
for a, b in {"@NAMES_KO@": " · ".join(names), "@NAMES@": "|".join(names), "@NAME@": NAME, "@TITLE@": what[0], "@SHORT@": what[1], "@AHEADS@": " · ".join(f"{m['이름']} = {m['앞']}" for m in ms), "@CASES@": cases, "@DOC@": doc, "@SET@": setp, "@SUF@": "s" + k, "@RUN@": c["세트"].replace("zn_step", "zn")}.items():
    assert a in s, a
    s = s.replace(a, b)
s = re.sub(r"(?:@SHA@|[0-9a-f]{64})(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(D, m[1].strip()), "rb").read()) + m[1], s)
assert not re.findall(r"@[A-Z_]+@", s), re.findall(r"@[A-Z_]+@", s)
SAY = {"i2": "홀로인 I₂ (뺄 값)", "i3": "홀로인 I₃⁻ (뺄 값)", "iodide": "홀로인 I⁻ (I₂ + I⁻ → I₃⁻ 를 잰 값과 견줄 때만)", "paa3rr_h": "PAA 산 꼴의 맨 토막 — 2 단계의 구조에 확인 단일점만", "paa3rr_m": "PAA –COO⁻ 꼴의 맨 토막 — 2 단계의 구조에 확인 단일점만",
       "zn_paa3rr_m": "Zn²⁺ 를 단 –COO⁻ 토막 — 2 단계의 구조에 확인 단일점만", "i3_paa3rr_h": "산 꼴 곁의 I₃⁻ — 2 단계의 구조에 확인 단일점만", "i3_paa3rr_m": "–COO⁻ 꼴 곁의 I₃⁻ — 2 단계의 구조에 확인 단일점만", "i2_paa3rr_h": "산 꼴 곁의 I₂", "i2_paa3rr_m": "–COO⁻ 꼴 곁의 I₂",
       "i3_zn_paa3rr_m": "Zn²⁺ 를 단 –COO⁻ 곁의 I₃⁻", "i2_zn_paa3rr_m": "Zn²⁺ 를 단 –COO⁻ 곁의 I₂", "i3_2paa3rr_h": "산 사슬 둘이 I₃⁻ 를 감싸는 시작 구조 하나 (판정하지 않는다)", "pvdf": "PVDF 의 맨 토막 — 3 단계의 구조에 확인 단일점만", "cell": "셀룰로스의 맨 토막 — 3 단계의 구조에 확인 단일점만",
       "i3_pvdf": "PVDF 곁의 I₃⁻ (시작의 반은 F 에 · 반은 CH₂ 에 닿게)", "i2_pvdf": "PVDF 곁의 I₂ (시작은 I₃⁻ 와 같은 법)", "i3_cell": "셀룰로스 곁의 I₃⁻", "i2_cell": "셀룰로스 곁의 I₂"}
at = {n: m["이름"] for m in ms for n in m["종"]}; AH = {"zn2e": "2 단계의 두 배 세트", "zn3a": "3 단계 앞부분", "zn3b": "3 단계 나머지", "zn4": "4 단계", "zn6a": "6 단계 앞 묶음"}
HOME = {"hit2": ("$HOME/work/zn_day1_repo", "$HOME/work", " --depth 1"), "gabia": ("/data/work/repo", "/data/work", ""), "kgy": ("$HOME/lldvar", "$HOME/work", "")}
d = f"""---
title: "Zn 배터리 {what[0]} — {' · '.join(names)}"
date: {day}
updated: {day}
tags: [zn-battery, Zn 배터리, orca, cpu, iodine, binder, runbook]
status: 줄 나감 · 결과 0 건
kind: runbook
system: Zn 배터리 (MOF-808 · PAA 바인더)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# {what[0]}

채정이 부탁한 네 가지 가운데 넷째 (요오드종의 결합 에너지) 예요. 양극에서 나온 I₂ 와 I₃⁻ 가 분리막의 바인더에 붙잡히는지, 밀려나는지, 어느 쪽인지 가르지 못하는지를 토막마다 하나로 적어요.
말하는 규칙은 결과가 하나도 없을 때 적어 뒀어요 (`db/properties/zn_step6_iodine_prereg_2026_12_28.json` · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` 2 절 ④). 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md`.

- 앞에 걸어 둔 계산이 아직 돌고 있으면 기다렸다가 저절로 시작해요. 도는 것은 건드리지 않아요. 기계마다 줄이 달라요.
- GPU 는 안 써요. 어림은 {' · '.join(f"{m['이름']} {m['시간']} 시간" for m in ms)}이에요. 전에 잰 시간을 구조 크기로 늘려 잡은 것이라 반이거나 두 배일 수 있어요.

## 1. 무엇을 재나

결합 에너지 = (토막과 요오드가 붙은 것) − (맨 토막) − (홀로인 요오드) 예요. 셋을 저마다 물속에서 이완해요. 음수면 붙는 쪽이에요.
이완하는 동안 요오드가 토막에서 5 Å 밖으로 나가면 '이 자리에는 붙지 않는다' 로 적어요. 그것을 '밀어냈다' 로 적지 않아요.

## 2. 돌리는 종 — {len(order)} 개

| 이름 | 무엇 | 기계 |
|---|---|---|
""" + "\n".join(f"| `{n}` | {SAY[n]} | {at[n]} |" for n in order) + f"""

시작은 묶음 둘에서 Zn 이 있는 종은 480 개씩, 없는 종은 120 개씩 놓고 xTB 로 줄 세워 묶음마다 24 개까지 넘겼어요 (기록 `{c['훑기_기록']}`). ORCA 는 두 고르기를 다 돌려요.

## 3. 말하는 규칙 — 결과 전에 정했다

- **붙는다**: ΔE 와 ΔG 가 다 문턱보다 아래이고, 다른 범함수 (ωB97X-D4) 로도 음수예요. Zn²⁺ 가 있으면 Zn 의 반지름을 1.39 Å 로 바꿔도, 맨 –COO⁻ 면 0.38 eV 를 옮겨도 그대로여야 해요.
- **밀려난다**: 요오드가 닿은 채 남아 있는데 ΔE 와 ΔG 가 다 문턱보다 위예요.
- **가르지 못한다**: 나머지 전부예요. 까닭을 같이 적어요.

문턱은 0.05 eV 이고, 토막이나 요오드가 전하를 띠면 0.10 eV 예요. 훑기 폭이 더 넓으면 그 폭을 써요.
"""
for i, m in enumerate(ms, 4):
    M, K, dep = HOME[m["이름"]]; F = f"{K}/{NAME}_start.sh"
    d += f"""
## {i}. 붙이는 줄 — {m['이름']}

앞 계산은 {AH[m['앞']]} (`{m['앞']}`) 이에요. 시작하는 줄이에요. 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이에요. 끝난 잡은 다시 안 돌아요.

```bash
set +H; M={M}; F={F}; git -C $M fetch -q{dep} origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/{NAME}_start.sh > $F && echo "{fp(s.encode())}  $F" | sha256sum -c --quiet - && bash $F {m['이름']} || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash {F} {m['이름']} watch'
```

올리는 줄이에요. 러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash {F} {m['이름']} upload
```

세우는 줄이에요.

```bash
bash {F} {m['이름']} stop
```
"""
n = 4 + len(ms)
d += f"""
## {n}. 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/{c['세트']}/<런> --to <새 폴더>            (기계마다)
bash tools/zn/lines/day_page.sh iodine <YYYY-MM-DD> <N> <단계 표의 글 JSON> zn_step6a_<날짜>=<푼 폴더,…> zn_step6b_<날짜>=<푼 폴더,…>
```

두 묶음 (PAA 쪽 · PVDF 와 셀룰로스 쪽) 이 다 올라온 뒤에 한꺼번에 읽어요. 하나만 있으면 값의 표를 내지 않아요.

## {n + 1}. 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `이 아직 돈다` | 앞에 걸어 둔 계산을 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 앞 계산이 멈췄어요. 그 계산의 보는 줄 화면을 보내 주세요. 그것이 이어져 끝나면 이것도 저절로 시작해요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `못 냄` | 확인 잡의 낱말을 ORCA 가 안 받았어요. 그 칸만 비우고 나머지는 이어 돌아요. 할 일이 없어요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |
| `기계 이름이 없다` | `bash $F` 뒤의 기계 이름이 빠졌어요. 이 문서의 줄을 그대로 다시 붙여요 |

## {n + 2}. 못 하는 것

- I₃⁻ 를 밀어내는 힘의 크기나 셔틀을 막는지는 말하지 못해요. 2 M 전해질의 이온 세기와 막이 모형에 없어요.
- 짧은 토막 하나와 요오드 하나의 값이에요. 막 전체나 바인더의 양은 말하지 못해요.
- 시험은 가짜 기계 (진짜 tmux · 옛 git 2.25.1 · 파이썬 3.8 · 가짜 ORCA) 에서만 했어요 ({' · '.join(f'`tools/zn/test_zn4_start.py --line={k}-{x}`' for x in names)}).
"""
open(os.path.join(D, f"tools/zn/{NAME}_start.sh"), "w", encoding="utf-8").write(s); os.chmod(os.path.join(D, f"tools/zn/{NAME}_start.sh"), 0o755 if os.access(os.path.join(D, "tools/zn/zn4_start.sh"), os.X_OK) else 0o644)
open(os.path.join(D, doc), "w", encoding="utf-8").write(d)
print("스크립트", fp(s.encode())[:16], "· 문서", doc, "· 줄", d.count(fp(s.encode())))
