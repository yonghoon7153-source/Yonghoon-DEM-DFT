"""MGN-V2-RECHECK-1221. Read only the listed Git blobs. No model or result arithmetic."""
import hashlib
import os
import re
import subprocess
import sys
from functools import lru_cache

BASE = "c56802b8e24f7470d256a01879f57329bfc89094"
V1 = "80dd72ded7432b86bde1324031d710767b2914e1"
V2 = "729f2fff7b83212621ea6fd063e925fbbabcd0b5"
PAIR = "4721f770b61b264eb0edf989bd6f5142e558e87b"
LAB = "18c0a7ce539aa1557b111bad9b8666323d72c583"
CARD = "c32e89830e05b2d588c9d4d0f2bf6c8e62e58f7e"
FILES = {
    "pre": "docs/reviews/mixer_b2_prereg_20261124/registration.md",
    "lad": "docs/reviews/mixer_b2_prereg_20261124/ladder.md",
    "pair": "docs/reviews/mixer_b2_pair_return_20261124/README.md",
    "flow": "docs/reviews/mixer_b2_flow_20261124/README.md",
    "note": "docs/collab/codex_to_claude/20261124-1648_mixer-b2-preread-scope.md",
    "gap": "docs/data/mixer_lit_matrix_20261123/gap_check.md",
    "matrix": "docs/data/mixer_lit_matrix_20261123/matrix.tsv",
    "info": "docs/data/mixer_lit_matrix_20261123/README.md",
    "d3": "docs/reviews/mixer_d3_se_flowability_anchor_design_20261015.md",
    "q": "docs/reviews/codex_mixer_gap_novelty_request_20261124.md",
    "deck": "docs/reviews/mixer_b2_prereg_20261124/pair_readback.md",
    "fr": "docs/reviews/mixer_b2_prereg_20261124/fr.md",
    "b1": "docs/reviews/mixer_b1_pair_return_20261122/README.md",
    "design": "docs/reviews/mixer_b2_flow_20261124/mixer_next_design.md",
    "du": "docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/PRECAL_R1_B2_U/in.mixer",
    "dc": "docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/PRECAL_R1_B2_C/in.mixer",
    "internal": "docs/reviews/mixer_problem_gap_novelty_review1_20261124.md",
    "th": "docs/hetero_thesis.md",
    "source": "docs/reviews/mixer_b2_flow_20261124/b1_b2_u_contacts.json",
    "review": "docs/reviews/codex_review_mixer_gap_novelty_20261124.md",
    "request": "docs/reviews/rebuttal_mgn_v2_recheck_request_20261221.md",
    "m": "docs/reviews/mixer_problem_gap_novelty_20261124.md",
    "fig": "litdb/papers/figueroa2009_vdw_adhesion_mixing_segregation_bond_number_phase_diagram.md",
    "yl": "litdb/papers/lee2026_mechanical_halogen_argyrodite_drycoating.md",
    "jl": "litdb/papers/lee2026_unveiling_ptfe_dry_electrode_digital_twin.md",
    "li5": "litdb/papers/li2005_cohesive_mixing_phase_diagrams_bond_ratio_dem_validation.md",
    "li6": "litdb/papers/li2006_cohesive_mixing_shear_cell_collision_number_phase_diagram.md",
    "li3": "litdb/papers/li2003_cohesive_mixing_segregation_pairwise_bond_hierarchy.md",
    "hay": "litdb/papers/hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode.md"
}
os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="file", GIT_OPTIONAL_LOCKS="0")


def git(*args):
    return subprocess.check_output(["git", "--no-pager", *args])


def out(*parts):
    sys.stdout.buffer.write((" ".join(map(str, parts)) + "\n").encode("utf-8"))


def pin(key):
    return CARD if FILES[key].startswith("litdb/") else BASE


@lru_cache(None)
def data(key, rev=None):
    return git("show", (rev or pin(key)) + ":" + FILES[key])


def rows(key, rev=None):
    return data(key, rev).decode("utf-8").splitlines()


def clean(s):
    return re.sub(r"[\s*]+", "", s)


def quote(key, no, *tokens, rev=None):
    row = rows(key, rev)[no - 1]
    for token in tokens:
        if clean(token) not in clean(row):
            raise ValueError((key, rev, no, token))
    out((rev or pin(key))[:9], key, "L" + str(no), " | ".join(tokens))


def history():
    out("[직접 재현] 고정 파일과 변경 구간. 다음은 원문 Git blob의 SHA-256이다.")
    for k in FILES:
        out(pin(k)[:9], k, hashlib.sha256(data(k)).hexdigest(), FILES[k])
    path = FILES["m"]
    refs = sorted(set(re.findall(r"`(docs/[^`\n ]+)`", data("m").decode())))
    for ref in refs:
        if ref not in list(FILES.values()) + ["docs/data/mixer_lit_matrix_20261123/",
                "docs/reviews/mixer_b2_flow_20261124/", "docs/reviews/mixer_direction_feedback_20261123.md",
                "docs/handoff_return_to_stoic_knuth_20261124.md"]:
            raise ValueError(ref)
        # Verify pointer metadata only. Do not enumerate directory contents.
        git("rev-parse", "--verify", BASE + ":" + ref.rstrip("/"))
        out("tree pointer", ref)
    assert data("m", "a3c58a739d959ebf4026823795935b350ad49e7a") == data("m", V1)
    out("a3c58a739 = 80dd72ded (target bytes)")
    for left, right in [(V1, V2), (V2, PAIR), (PAIR, LAB), (LAB, BASE)]:
        delta = git("diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                    "-U0", left, right, "--", path).decode("utf-8").splitlines()
        out(left, "->", right, hashlib.sha256(data("m", right)).hexdigest())
        out("hunks", " ".join(r.split("@@")[1].strip() for r in delta if r.startswith("@@")) or "none")
        # Character strings, not magnitude comparisons. Include trailing zeroes.
        def decimals(ref):
            return set(re.findall(r"(?<![a-zA-Z\d])\d+\.\d+(?![a-zA-Z\d])",
                                  data("m", ref).decode("utf-8")))
        out("new decimal spellings", *sorted(decimals(right) - decimals(left)))
        out("removed spellings", *sorted(decimals(left) - decimals(right)))
    assert git("log", "--format=%H", V2 + ".." + BASE, "--", path).decode().splitlines() == [LAB, PAIR]
    assert data("m", LAB) == data("m")
    for k, origin in [("pre", "44f7edbd38957d08332d52111fc33db1ac013ab9"),
                      ("note", "a5af8ffe85441d863fa56b6658eb5ebf673163fb")]:
        imported = git("log", "-1", "--format=%H", BASE, "--", FILES[k]).decode().strip()
        assert ("cherry picked from commit " + origin) in git("log", "-1", "--format=%B", imported).decode()
        out(k, origin, "->", imported)
    assert not git("ls-tree", V2, "--", FILES["note"])
    out("note not yet in V2 tree, present at review pin")
    assert b"3.16" not in data("note") and b"3.16" not in data("pair")
    out("3.16 literal absent in note and pair. See square-root form in sources.")
    for k in ["pre", "lad"]:
        assert data(k, V1) == data(k)
        out(k, "unchanged V1..base")
    prior = rows("review")[10].split("“")[1].split("”")[0]
    assert clean(prior) == clean(rows("m")[42].lstrip(">"))
    out("Q1 replacement matches after whitespace normalization")
    for key in ["du", "dc"]:
        assert hashlib.sha256(data(key)).hexdigest() in rows("note")[20]
        out(key, "raw deck SHA-256 matches note L21")


def sources():
    out("[원자료 대조] 아래는 고정 줄에 포함되는 문자열이다. 공백과 강조 기호는 무시했다.")
    quote("info", 4, "정본 카드 67", "제목만) 10")
    quote("internal", 26, "W_AS/W_SS = 0.316", "γ 비 0.10")
    quote("d3", 32, "Bo_po = Bo_code / 6.75")
    quote("d3", 33, r"R\*_ij/R\*_SS")
    quote("d3", 148, "보정 ≠ 검증")
    quote("d3", 221, "T3", "T2 다른 속도")
    quote("pre", 3, "제출 후, 반환 판독 전")
    quote("pre", 5, "SE 군집 몫 < 0", "AM 접촉 몫 > 0", "38.435%")
    quote("pre", 9, "21.2 > SE–AM_P 12.1", "38.2 > SE–SE 21.2", "CGF 151.4")
    quote("pre", 20, "134–233", "100장")
    quote("pre", 21, "두 부호", "0이면", "프레임 간 산포")
    quote("lad", 7, "21.244", "0.20·0.31·0.50", "0.00256")
    quote("lad", 9, "0.309", "[0.20, 0.50]")
    quote("lad", 15, "크기 ≥2")
    quote("lad", 16, "AM_P 또는 AM_S", "한 번")
    quote("lad", 17, "이 열만 미측정")
    quote("lad", 18, "같은 벽 부품", "연속 3장", "체류의 지표")
    quote("lad", 23, "한 시드", "독립 초기배치는 한 쌍")
    quote("lad", 25, "2.0%p", "3쌍 이상", "양측 95% 대응 t 구간", "프레임을 표본 수에 더하지 않는다")
    quote("lad", 27, "0.20→0.50", "사전 주대조", "다시 고르지 않는다")
    quote("lad", 31, "F₀,ij", "R*ij/R*SS")
    quote("lad", 34, "유효 곡률")
    quote("lad", 33, "허용 집합", "T3·다른 속도 T2")
    quote("fr", 3, "결과를 보고 회전수를 고르지 않는다")
    quote("fr", 29, "세 개 이상")
    quote("design", 31, "같은 SE 콜로이드 탐침")
    quote("note", 9, "0.1→1.0", "0.00256")
    quote("note", 17, "F₀는 약 √10배", "배제 못 함")
    quote("note", 25, "21.2·12.1·38.2", "Bo_code/6.75")
    quote("note", 37, "두 사전 대조", "연속 세 프레임")
    for k, fp, fs, cp, cs in [("du", "1.78862e-07", "7.94942e-08", "106179", "139133"),
                               ("dc", "5.65611e-07", "2.51383e-07", "155849", "204220")]:
        quote(k, 30, "γ_W/γ_SE 0.00256")
        quote(k, 37, "AM_P–WALL", cp, fp)
        quote(k, 40, "AM_S–WALL", cs, fs)
        quote(k, 42, "SE–WALL", "143362", "6.28457e-08")
        quote(k, 91, cp)
        quote(k, 92, cs)
        quote(k, 94, cp+" "+cs+" 143362 0")
    quote("b1", 27, "43.148%", "43.484%", "38.435%")
    quote("b1", 31, "겹친다")
    quote("flow", 15, "35.80°")
    quote("flow", 16, "0.291", "85/100")
    quote("flow", 17, "3.66 mm")
    quote("flow", 22, "41.19°")
    quote("flow", 32, "43.15%", "74.08%")
    quote("flow", 34, "8.30%", "10.99%")
    quote("source", 2, "DEVELOPMENT_DATA_ONLY")
    for n, v in [(29, "0.43147582645878285"), (35, "0.7407567720204119"),
                 (74, "0.08297293208818247"), (80, "0.10993384295770388")]:
        quote("source", n, v)
    quote("pair", 7, "−1.815%p", "−1.856 ~ −1.773%p", "1.151%p")
    quote("pair", 8, "+4.004%p", "+3.912 ~ +4.108%p", "0.952%p")
    quote("pair", 10, "한 쌍", "시드 간 산포는 미측정")
    quote("pair", 12, "134–233번 100장")
    quote("pair", 14, "약 √10배")
    quote("gap", 161, "0.58–6.8", "측정 아님")
    quote("matrix", 13, "압출", "배치", "NCM 크기")
    quote("matrix", 14, "Lee, Y.", "5 조성")
    quote("matrix", 17, "Lee, J.", "PTFE", "FIB")
    quote("matrix", 21, "500 ± 100")
    quote("matrix", 42, "충돌 수")
    quote("matrix", 64, "표면장력", "회전 속도")
    quote("fig", 80, "DEM", "농도 표준편차")
    quote("fig", 172, "0.24", "0.14")
    quote("li3", 32, "21.2", "12.1", "38.2")
    quote("li3", 328, "판독 전에")
    quote("li3", 329, "0.556", "0.309", "0.111", "0.625", "0.391", "0.250")
    quote("li5", 29, "크기비 0.25")
    quote("li5", 39, "액체 다리")
    quote("li6", 360, "0.34")
    quote("hay", 255, "14.5 → 27.1 %")
    quote("yl", 3, "our-lab")
    quote("yl", 94, "실리콘 프로브")
    quote("yl", 95, "후퇴곡선")
    quote("yl", 135, "잔류 SE 분율")
    quote("yl", 505, "공선성")
    quote("jl", 8, "FIB-SEM")
    quote("jl", 14, "Yonsei", "Georgia Institute", "Korea Institute of Science and Technology")


def claims():
    out("[직접 재현] 문구 위치 확인용. 판단과 논리 반례는 판정문에 있다.")
    quote("m", 67, "잰 힘 비 0.316", rev=V1)
    quote("m", 67, "군집을 못 바꿈", rev=V1)
    quote("m", 81, "AM 위 SE 피복", rev=V1)
    quote("m", 82, "비가 무력", rev=V1)
    quote("m", 71, "가정한 접착일 비", rev=V2)
    quote("m", 79, "배타적", rev=V2)
    quote("m", 85, "AM–벽", "3.16", rev=V2)
    quote("m", 86, "시드별 구간", rev=V2)
    quote("m", 87, "대립 둘", "따로", rev=V2)
    quote("m", 108, "Jongjun", "우리 랩 공저", rev=V2)
    quote("m", 5, "결과 0 건")
    quote("m", 9, "P-0 결과 한 줄")
    quote("m", 48, "제출 뒤", "반환 판독 전")
    quote("m", 50, "후속 가설")
    quote("m", 53, "67 + 제목 10")
    quote("m", 60, "Figueroa 2009 건식 상태도", "저자들은 부착의 역할을 제안했다")
    quote("m", 61, "Yeokyung Lee 2026", "Hayakawa · Lee 2026")
    quote("m", 72, "군집을 못 바꿈", "가정한 접착일 비", "유일하게 환산할 수 없다")
    quote("m", 73, "0.00256", "Bo_code/6.75")
    quote("m", 74, "세 프레임", "집합을 유지", "사후 선택하지 않는다")
    quote("m", 75, "비식별")
    quote("m", 79, "비 축 효과 미관측")
    quote("m", 80, "8.30 → 10.99", "배타적", "직접 반례")
    quote("m", 85, "21.2", "12.1", "38.2")
    quote("m", 86, "3.16", "√10", "배제 못 함")
    quote("m", 87, "−1.815", "−1.856 ~ −1.773", "+4.004", "+3.912 ~ +4.108", "한 쌍")
    quote("m", 88, "0.20 → 0.50", "2 %p", "시드별 구간", "판독기 결손 허용")
    quote("m", 89, "대립 둘", "따로 시험")
    quote("m", 102, "0.5 아래")
    quote("m", 90, "두 사전 대조", "손실 질량")
    quote("m", 91, "공동 판정", "보조")
    quote("m", 110, "Jongjun", "공저가 아니다")
    quote("m", 112, "독립 인과효과를 식별할 수 없다")
    quote("m", 115, "한쪽 증가가 다른 쪽 감소")
    quote("m", 117, "미검출 ≠ 동등성")
    quote("m", 124, "청정 계면 모형의 경향")
    quote("m", 127, "같지 않다")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    {"history": history, "sources": sources, "claims": claims}[sys.argv[1]]()
