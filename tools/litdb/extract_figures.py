#!/usr/bin/env python3
"""extract_figures.py — 논문 PDF 에서 **그림/표를 캡션 기준으로 잘라** litdb 에 등록.

1저자 요청(2026-08-06): "논문 에이전트도 figure 크로핑해서 저장해두면 보기 좋지 않나."
digest(`litdb/papers/<slug>.md`) 본문에 `Fig. 5e` 같은 언급이 나오면 webapp 이 그 그림을
오른쪽 여백에 띄운다 — 그 그림들을 만드는 도구다.

왜 "임베디드 이미지 추출"이 아니라 **캡션 앵커 + 영역 렌더**인가
  ACS/RSC/Elsevier 논문의 상당수가 그림을 **벡터**로 넣는다. `page.get_images()` 는
  이 경우 아무것도(또는 조각난 래스터만) 돌려준다. 반대로 캡션은 어떤 저널이든 텍스트라
  안정적으로 잡힌다 → 캡션 위(그림) / 아래(표) 영역을 통째로 **렌더**하면 벡터·래스터·
  혼합 어느 쪽이든 똑같이 나온다.

오탐 방지 (이게 핵심)
  본문에도 "Figure 2a shows a representative..." 처럼 Figure 로 시작하는 문단이 많다.
  실측(Kraft 2017 p4)에서 캡션 4개 중 2개가 이런 본문 문단이었다. 두 겹으로 막는다:
    ① 구두점 규칙 — 번호 뒤가 `.`/`|`/`:` 이거나 대문자로 시작해야 캡션
       ("Figure 3 shows" 는 소문자 동사라 탈락, "Figure 2a" 는 번호에 소문자가 붙어 탈락)
    ② **기하 검증** — 잘라낼 영역에 실제 그래픽(배치 이미지 or 벡터 경로)이 있어야 한다.
       본문 문단 위에는 본문 문단밖에 없으므로 여기서 확실히 걸린다.

라벨 · 키 · 파일 이름 (2026-12-01 정리)
  Figure 3 → f3 · fig_3.png · SI 는 fS3 · fig_S3.png · 표 t · tab_ · 도식 s · sch_ · 장-항 'Figure 2-1.' → f2-1 · fig_2-1.png.
  같은 번호 캡션이 둘 이상이면 **크롭을 다 남긴다** — 가장 큰 크롭이 본 키 (f3 · fig_3.png) · 나머지는 쪽 꼬리표
  (f3p6 · fig_3_p6.png · 라벨 '3 (p.6)') · 둘 다 duplicate_label · figures.json duplicate_labels · 실행 보고 ⚠ 줄.

⛔ 이 도구가 못 하는 것 (모르는 채로 쓰면 틀린 그림을 인용한다)
  · 장-항 번호는 **단수 키워드 + 붙임표 (hyphen-minus · U+2010 · U+2011) + 캡션 머리** 일 때만 받는다.
    en-dash 'Figure 2–1.' 은 'Figure 2' + 구분자로 읽는다 (구분자 'Figure 2 – Schematic' 과 글만으로 못 가른다) — 같은 장에
    둘 이상이면 같은 번호 경고 (duplicate_labels) 로 드러난다 · 빈칸을 둔 'Figure 2 - 1' 도 'Figure 2' 다 ·
    복수 'Figs. 2-4' · 'Figures 2–4' 는 늘 범위 (본문) 다 · 장-항 문서 안의 본문 'Figure 2-4' 는 범위였어도 항으로 읽는다.
  · 같은 번호 둘 중 어느 쪽이 본문이 말하는 그 그림인지 고르지 않는다 (크기로만 본 키를 정한다).
  · 그림 안 글 (라벨 줄 · 누운 축 제목 · 쪽 맨 위 패널 기호) 은 글 꼴 + 기하로 가른다 (`_figure_text`) — 문장처럼 보이는
    그림 안 범례 · 그래픽과 12 pt 넘게 떨어진 라벨 줄은 여전히 경계로 읽혀 그림이 잘릴 수 있다.
  · 한 단 캡션 + 쪽 폭 그림 (Nature 꼴) 은 옆 단 그래픽으로 넓히지만 (`_widen_across`), 옆 단이 본문이거나 다른 캡션의 영역이면
    넓히지 않는다 · 그래픽 없이 글만 있는 옆 단 그림 조각 · 쪽 끝까지 번진 조각은 못 넣는다.
  · 쪽 위 · 아래 9 % 띠의 짧은 글은 그림 그래픽이 그 높이까지 와 있으면 그림 안 글로 본다 (`_band_reach`) — 잘린 그림의 배치
    사각형이 보이는 것보다 크면 러닝헤드도 그림 글로 볼 수 있고, 그래픽보다 위에 따로 떠 있는 띠 안 기호는 여전히 잘린다.
  · 그림 · 도식은 그림이 캡션 단보다 12 pt 넘게 안쪽이면 그 쪽을 그래픽 + 그림 안 짧은 글 + 거기 붙은 가는 선 (축 틀 · 눈금 ·
    괘선 · `_tight_extent`) 에 맞춰 자른다 — 그 바깥에 있는 긴 문장 꼴 그림 글 (산문으로 읽히는 범례) · 그림에 안 붙은 가는 선은
    잘린다 · 표는 종전대로 캡션 단 폭이다.
  · 캡션과 그림이 다른 쪽인 배치 · 두 쪽에 걸친 표 · 그림 · docx SI 는 손 크롭이다 (manual_crop 표지).
  · 글 블록 **가운데**에서 시작하는 캡션 (그림 속 라벨 줄과 한 블록으로 묶인 캡션) 은 그 줄에서 블록을 나눠 읽는다
    (2026-12-02 · `doc_page_blocks`). 막이 (MID_GUARDS) 에 걸린 줄은 안 나눈다 — 앞 줄이 본문 꼴이고 문장 중간에서 끊김 ·
    같은 블록 캡션 문장 안 · 약한 머리 ('Fig. 8 Distribution …' · 쉼표 · en-dash) · 같은 번호 블록 머리 캡션이 이미 있음 ·
    같은 번호 가운데 줄이 둘 이상. 앞 셋은 머리가 굵고 앞 줄 끝이 안 굵으면 풀린다 · 굵기를 못 읽는 PDF 는 그 줄의 머리 · 뒤 글꼴 짝이
    이 문서에서 글로 받은 캡션 짝과 같고 앞 줄 끝 글꼴이 머리와 다르면 풀린다 (②b) — 글꼴 정보가 없는 스캔 · OCR 본은 글로만 가른다.
    한 줄 가운데서 시작하는 캡션 ('… text. Figure 5. …') 은 여전히 못 읽는다.
  · 본문 표지 낱말로 시작하는 블록 머리 캡션 ('Fig. S2 We plot …' · RSC 꼴) 은 머리 (키워드 + 번호) 가 굵고 뒤 첫 글자가 안 굵을 때만
    캡션으로 받는다 (2026-12-02 · `_typo_register` · `_TYPO_CAPS`). 굵기 정보가 없는 스캔 · OCR 본 · 머리와 뒤를 같은 굵기로
    찍는 저널은 여전히 본문이다 · 소문자로 시작하는 뒤 글 ('Figure 3 shows …') 은 굵어도 본문이다.
  · 번호에 붙은 괄호 패널 ('Figure 2(a): …') 은 바로 뒤가 . : | 일 때만 캡션 머리로 받고 라벨은 번호만이다 — (a) · (b) 가 따로
    캡션이면 같은 번호 둘 (duplicate_labels · 큰 크롭이 본 키) 이 된다. 블록이 수식 글꼴에서 갈려 머리만 남은 조각
    ('Fig. 5. ˜V' · chen2011) 은 여전히 too_short 로 떨어진다 (손 크롭).

usage — 보통은 이 두 줄이면 끝난다 (inbox 를 훑어 digest 와 자동으로 짝지어 준다)
  python3 tools/litdb/extract_figures.py --inbox           # 어느 PDF ↔ 어느 논문인지 표만
  python3 tools/litdb/extract_figures.py --inbox --run     # 실제로 자르기

한 편만 콕 집을 때 (⚠ <slug> 는 자리표시자다 — litdb/papers/ 의 실제 파일 이름을 넣는다)
  python3 tools/litdb/extract_figures.py --slug kraft2017_lattice_polarizability_argyrodite_Li6PS5X \\
      --pdf "litdb/inbox/31. ….pdf" --pdf "litdb/inbox/31. Sup) ….pdf" --clean

잘림 진단 (그림이 일부만 잘렸을 때 · 2026-12-01)
  python3 tools/litdb/extract_figures.py --slug <slug> --pdf "<본문 PDF>" --why --why_key f2
    → 그 캡션의 위 · 아래 경계를 만든 블록 · 경계로 안 쓴 그림 안 글 · 옆 단 넓힘 (또는 막힌 사유) · 최종 크롭 · 앞뒤 블록

빠진 그림 묶음 진단 (여러 논문을 한 번에 · 읽기만 · 2026-12-02)
  python3 tools/litdb/extract_figures.py --why_gaps --inbox_dir <PDF 폴더> [--only <slug 일부>]
    → --audit 의 번호 구멍 중 digest 가 그 번호를 다루는 논문 + 그림 0 개 논문 · 빠진 키마다 원인 (GAP_CAUSES) ·
      litdb/_curation/crop_gaps_why_<YYYY_MM_DD>.json (화면은 원인별 개수 · 예만). 크롭 · figures.json · digest 는 안 고친다.
    · 원본 대조 (2026-12-08 · 늘 켜짐): 파일마다 링크 대상 · 크기 · sha16 · 쪽 · 'Fig' 낱말 수 (pdf_facts) · 본문=SI 같은 파일 ·
      그 쪽 저장 행을 지금 같은 키 · 같은 쪽으로 다시 자르는 수 (source_check) → 절반 못 넘으면 그 쪽 키는 pdf_mismatch (원본을 다시 잇는다)
    · --why_pages <폴더>      실패 키 (캡션 · 후보 줄 있는 것) 의 쪽을 표시 (캡션 · 경계 · 크롭 · 그래픽) 를 그린 JPEG 로
    · --pdf_roots <폴더> …    의심 쪽 PDF 와 이름이 같은 파일을 그 폴더들에서 찾아 저장 행과 대조 (relink · 원본 후보)

빠진 것만 채우는 다시 자르기 (같은 대상 · 지금 추출기가 자르는 빠진 키만 · 2026-12-02)
  python3 tools/litdb/extract_figures.py --fill_gaps --inbox_dir <PDF 폴더> [--only <slug 일부>]           # 미리보기 (아무것도 안 씀)
  python3 tools/litdb/extract_figures.py --fill_gaps --inbox_dir <PDF 폴더> [--only <slug 일부>] --apply   # PNG · 행을 더한다
    → 있는 행 · PNG (recrop · manual_crop) · 다른 키는 안 건드린다 · 더한 행에 gap_fill 표지 · litdb/_curation/crop_gaps_fill_<날짜>.json
      sparse 작업 폴더는 그 편의 PNG 를 먼저 꺼낸다 (보고의 needs_checkout → git sparse-checkout add '/litdb/figures/<slug>/*.png' ·
      ⚠ '/litdb/figures/<slug>/' 꼴은 '!/litdb/figures/**/*.png' 를 못 이겨 PNG 가 안 나온다 — 12-02 임시 저장소 실측).

출력
  litdb/figures/<slug>/fig_<label>.png ...
  litdb/figures/<slug>/figures.json     ← webapp 이 읽는 색인
"""
import argparse
import contextlib
import faulthandler
import hashlib
import io
import json
import math
import multiprocessing
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections import Counter
from pathlib import Path

try:
    import fitz                                # PyMuPDF
except ImportError:                            # ⚠ Ubuntu 24.04+ 는 PEP 668 로 시스템 pip 이 막힌다
    sys.exit(
        "⛔ PyMuPDF 가 없다. Ubuntu 24.04(WSL)는 시스템 pip 이 막혀 있어(PEP 668) venv 를 쓴다:\n"
        "     python3 -m venv ~/.venvs/litdb\n"
        "     ~/.venvs/litdb/bin/pip install -q pymupdf pillow\n"
        "   그 다음부터는 python3 대신 이걸로 실행:\n"
        "     ~/.venvs/litdb/bin/python3 tools/litdb/extract_figures.py --inbox\n"
        "   (자주 쓸 거면 ~/.bashrc 에)  alias litfig='~/.venvs/litdb/bin/python3 "
        "~/Yonghoon-DEM-DFT/tools/litdb/extract_figures.py'")

ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "litdb" / "figures"

# ① 캡션 후보. 번호 뒤에 소문자가 바로 붙으면(2a) 본문 참조이므로 (?![a-z]) 로 막는다.
#   ⚠ "Supplementary Fig. 1." 처럼 접두어가 붙는 저널이 있다(실측: Zhou 2026 SI 는 이것 때문에
#     27쪽에서 0개가 나왔다). 접두어가 붙으면 번호에 S 가 없어도 SI 번호로 취급한다.
#   ⚠ 옛 스캔 저널의 OCR 은 글자를 숫자로 읽는다 — 실측(Thornton & Ning 1998, Powder Tech.):
#     "Fig. 3." → **"F19. 3."** (i→1, g→9, o→0, s→5, l→1). 캡션은 멀쩡한데 키워드만 깨져
#     9쪽짜리 논문에서 캡션 인정 0건이었다. 키워드 철자만 관대하게 받는다 (번호는 진짜 숫자).
SI_PRE = r"(?:Supplementary|Supplemental|Supporting|Extended\s+Data|Extended|Online)\s+"
#   ⚠ 키워드 **뒤**에 콜론을 붙이는 SI 양식이 있다 — 실측(Barai 2021 Chem. Mater. SI):
#     `Table: S-I.` / `Figure: S1.` 형식이라 25쪽 SI 에서 **0 개**가 나왔다.
#     키워드 뒤 `[.:]?` 로 받는다.
#   ⛔⛔ 2026-11-24 실측 (lepley2015 Phys. Rev. B · APS 꼴) — `TABLE I.` · `TABLE II.` 를 표로 못 찾아 손으로 잘랐다
#     (`table_caption_vote` 0/0). **표만** 로마 숫자 라벨 (I–XXXIX · `S-I` · `SII`) 을 받아 아라비아 키 (t1 · tS2) 로 바꾼다 —
#     그림 · 도식은 여전히 아라비아 숫자만 받는다 (is_caption 이 로마 숫자 그림을 버린다 · --selftest 음성).
#   ⛔⛔ 2026-12-01 — **장-항 번호** (`Figure 2-1.` · `Fig. 3-2:` · `Table 2-1` · 보고서 · 학위논문 · NASA 규격 · 장비 사양서) 를
#     못 읽었다. 번호 뒤 `-` 가 구분자 목록에 없어서 CAP_RE 가 통째로 안 맞았고 (캡션도 후보도 아님 → 흔적 없이 사라짐),
#     JPL D-101146 (65 쪽) 은 그림 13 · 표 12 를 손으로 잘랐다 (figures.json `manual_crop` · 키 f2-1 · 파일 fig_2-1.png).
#     붙임표 (hyphen-minus · U+2010 · U+2011) 로 이은 `N-M` 을 라벨 하나로 받는다 → 키 f2-1 · 파일 fig_2-1.png (그 손 크롭과 같은 꼴).
#     ⚠ **단수** 키워드 + 캡션 머리에서만이다 — `Figs. 2-4` (복수) 는 범위라 본문 (is_caption) · 문장 가운데는 원래 캡션이 아니다.
#     ⚠ en-dash `Figure 2–1` 은 종전대로 'Figure 2' + 구분자로 읽는다 (구분자인지 장-항인지 글만으로 못 가른다 · 아래 '못 하는 것').
CHAP_HYPH = "-‐‑"
#   캡션 머리 (키워드 + 번호) 만 — CAP_RE 는 이 뒤에 구분자 + 글을 더 요구한다. 머리만 맞고 CAP_RE 가 안 맞으면
#   'Figure 5' 한 줄 (번호만 있는 줄 · 캡션 글은 다른 블록) 이다 (`_caption_verdict` 의 no_separator · `--why_gaps` 후보 줄 · 2026-12-02).
CAP_HEAD = (r"^\s*(?P<si>" + SI_PRE + r")?"
            r"(?P<kind>F[i1l][gq9](?:ure|s)?[.:]?|Tab[l1]e[.:]?|Sche[mn]e[.:]?)\s*"
            r"(?P<label>(?:ST|S)?\d+(?:[" + CHAP_HYPH + r"]\d+)?|(?:S-?)?[IVX]{1,6})(?![a-z0-9])")
#   ⛔⛔ 2026-12-02 실측 (pranami2015 SI p2 · 빠진 그림 ③) — `Figure 2(a): Distribution of D …` · `Figure 2(b): …` 를 번호 바로 뒤
#     '(' 때문에 구분자 없는 머리 (no_separator) 로 떨궜다 (그림 S2 가 통째로 안 나왔다). 번호에 **붙은** 괄호 패널 한 글자는
#     강한 구분자 (. : |) 가 바로 이어질 때만 받는다 — 라벨은 2 그대로 (패널 둘이면 같은 번호 둘 → duplicate_labels 로 둘 다 남는다).
#     `Figure 2(a) shows …` · `Figure 2(a), (b) and (c) …` 는 이 꼴이 아니라 종전대로 no_separator 다 (--selftest 음성).
PANEL_SUFFIX = r"(?:\((?P<panel>[a-z])\)(?=\s*[.:|]))?"
CAP_RE = re.compile(CAP_HEAD + PANEL_SUFFIX + r"\s*(?P<sep>[.|:,–—]|\s)\s*(?P<rest>.*)", re.S | re.I)
CAP_HEAD_RE = re.compile(CAP_HEAD, re.S | re.I)
CHAP_RE = re.compile(r"\d[" + CHAP_HYPH + r"]\d")     # 라벨이 장-항 꼴인가 ('2-1' · 'S2-1')
#   ⚠ `Table ST1:` 양식 (2026-09-24 schlautmann2023 SI 실측) — 라벨이 `S?\d+` 뿐이라 **SI 표 4장이
#     통째로** 안 나왔다.  ST 를 받고 is_caption 에서 S 로 정규화한다 (파일명은 여전히 tab_S1).
# 본문 문단이 흔히 쓰는 동사 — 구두점이 없을 때 최종 판별
VERBS = re.compile(
    r"^(shows?|displays?|presents?|illustrates?|summari[sz]es?|gives?|depicts?|compares?|"
    r"plots?|reports?|indicates?|reveals?|lists?|contains?|provides?|demonstrates?|"
    r"and|in|of|for|to|is|are|was|were|we|it|this|which|shown|show|see|from)\b", re.I)
# ⛔⛔ 2026-09-09 실측 — 여기 `the` 가 있어서 **관사로 시작하는 캡션이 통째로 탈락**했다.
#   `Fig. 6 The self-part of the van Hove correlation function …` (jang2025) 가 본문으로
#   오판돼 그림이 아예 안 나왔고, 하필 그 논문의 기전 근거 그림이었다.
#   RSC·Nature 계열에 `Fig. N The …` 는 흔한 형식이라 **다른 논문에서도 샜을 가능성이 크다.**
#   소문자 `the` 는 바로 위 `rest[:1].islower()` 가 이미 잡으므로, VERBS 에서 빼도
#   본문 오판이 늘지 않는다 (아래 --selftest 가 그 음성 경로를 지킨다).
# ⛔⛔ 2026-09-27 실측 (gao2026 Electrochem. Energy Rev. · Springer) — `Fig. 12 a Schematic illustration …`
#   처럼 **번호 뒤에 소문자 패널 기호**가 오고 곧바로 대문자 문장이 이어지는 캡션을 `rest[:1].islower()` 가
#   본문으로 떨궜다. 게다가 is_caption 이 None 이면 extract 는 그 블록을 **제외 목록에도 안 올려**
#   Fig. 12·17 이 흔적 없이 사라졌다 (큐레이터가 손으로 보충). 패널 기호 한 글자(+ `)`·`.`) 뒤에 공백과
#   **대문자·숫자·여는 괄호**가 오면 캡션으로 받는다. `Figure 3 a shows …`(소문자 동사)·`Fig. 5 a–c show …`
#   (범위)·`Fig. 2 a and b …` 는 여전히 본문이다 (--selftest 음성).
PANEL_RE = re.compile(r"^[a-z][).]?\s+[A-Z0-9(]")
# ⛔⛔ 2026-11-16 실측 (liu2026 Adv. Funct. Mater. SI · In³⁺ 치환 LSPS) — `Figure S3␣␣In 3d XPS …` 가 통째로 탈락했다.
#   번호 뒤 구분자가 공백이라 VERBS 판별로 갔고, VERBS 는 re.I 라 **원소 기호 `In`** 을 전치사 `in` 으로 읽었다.
#   `Fig. 3 In situ Raman …` (Springer · Nature 꼴) 도 같은 길로 샌다. 소문자 `in` 은 바로 위 `rest[:1].islower()` 가
#   이미 본문으로 떨구므로, **대문자로 시작하는 `In`** 만 본문 표지에서 뺀다 (VERBS 의 다른 낱말 And · We · This … 는 그대로).
#   ⚠ 남는 위험: 구두점 없이 `Figure 3 In …` 으로 시작하는 본문 문단 — 문법상 드물고, 그림은 ② 기하 검증이 한 번 더 거른다.
ELEMENT_IN = re.compile(r"In\b")                # 대소문자 구분 (re.I 아님) — 'In 3d' · 'In-doped' · 'In situ'


def _roman_int(s):
    """정식 꼴 로마 숫자 (I–XXXIX) → 정수 · 아니면 None ('IIII' · 'VX' 는 None)."""
    s = (s or "").upper()
    if not s or set(s) - set("IVX"):
        return None
    val = {"I": 1, "V": 5, "X": 10}
    tot = prev = 0
    for ch in reversed(s):
        v = val[ch]
        tot = tot - v if v < prev else tot + v
        prev = max(prev, v)
    out, n = "", tot
    for v, sym in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + sym, n - v
    return tot if out == s else None


def _norm_label(raw, kind):
    """CAP_RE 의 label → 파일 키에 쓰는 라벨 · 버릴 것이면 None.
    ST1 → S1 · 아라비아 숫자는 그대로 · 장-항 번호는 붙임표를 ASCII '-' 로 (2‐1 → 2-1 · 2026-12-01) ·
    **표만** 로마 숫자 (IV → 4 · S-II / SII → S2) · 로마 숫자 그림 · 도식 → None."""
    raw = raw.replace("‐", "-").replace("‑", "-")
    m = re.fullmatch(r"ST(\d+(?:-\d+)?)", raw, re.I)
    if m:
        return "S" + m.group(1)
    if any(ch.isdigit() for ch in raw):
        return raw
    if kind != "table":
        return None
    m = re.fullmatch(r"(S-?)?([IVX]+)", raw.upper())
    n = _roman_int(m.group(2)) if m else None
    return None if n is None else ("S" if m.group(1) else "") + str(n)


def _plural_kw(m):
    """CAP_RE 매치의 키워드가 복수 그림 ('Figs.' · 'FIGS') 인가 — 'Figure' 는 s 로 끝나지 않는다 · 'Tables' 는 CAP_RE 에 안 맞는다."""
    kw = m.group("kind").lower().rstrip(".:")
    return kw.startswith("f") and kw.endswith("s")


def is_chapter_label(label):
    """'2-1' · 'S2-1' 같은 장-항 라벨인가 (is_caption 이 낸 라벨 · 키 둘 다 받는다)."""
    return bool(CHAP_RE.search(str(label or "")))


def _label_sortkey(label):
    """라벨 → 정렬 키 (S 여부, 번호 튜플, 꼬리). '2-1' → (False, (2, 1), '') · 'S3' → (True, (3,), '') ·
    '3 (p.6)' (같은 번호 둘의 쪽 꼬리표) → (False, (3,), ' (p.6)'). 장-항은 장 → 항 순 (예전 int('21') 은 2-10 을 9-9 뒤로 보냈다)."""
    m = re.match(r"(S?)(\d+)(?:-(\d+))?(.*)$", str(label or ""), re.S)
    if not m:
        return (str(label or "").startswith("S"), (0,), str(label or ""))
    s, a, b, rest = m.groups()
    return (bool(s), (int(a),) + ((int(b),) if b else ()), rest)


# ⛔⛔ 2026-12-02 실측 (yang2021 flat-Li SI p8) — 쉼표가 '캡션 확정' 구분자 목록에 있어서, 본문 참조 줄
#   `Table S1, Supporting Information …` 이 표 S1 캡션으로 읽혔다 (진짜 표 S1 과 겹쳐 같은 번호 경고 tS1p8 로만 드러났다).
#   같은 길로 `Figure 2, which shows …` 같은 본문 문장도 캡션이 됐다. 쉼표 뒤가 SI 머리말 (Supporting · Supplementary …) ·
#   소문자 · 본문 동사면 본문 참조다. 쉼표 뒤가 대문자 문장 (`Figure 1, Schematic …`) 이면 종전처럼 캡션으로 받는다 (--selftest 양성 · 음성).
COMMA_REF_RE = re.compile(r"(?:Supporting|Supplementary|Supplemental|Electronic\s+Supplementary|Extended\s+Data|Online|ESI|SI)\b", re.I)


def is_caption(text):
    """캡션이면 (kind, label, si) 아니면 None. si=True 면 SI 번호(S를 붙인다).
    장-항 라벨 ('Figure 2-1.' → '2-1') 은 단수 키워드일 때만 · 복수 + 범위 · 목록 ('Figs. 2–4') 은 본문 (2026-12-01).
    판정은 `_caption_verdict` 한 곳이다 (떨군 갈래 이름까지 낸다 · `--why_gaps`)."""
    return _caption_verdict(text)[0]


# is_caption 이 캡션 머리 꼴 글을 떨군 갈래 — **고정 어휘** (`--why_gaps` 보고 파일의 branch · 원인별로 묶는 열쇠 · 2026-12-02).
#   'no_head' (키워드 + 번호로 시작하지 않는다) 는 캡션 후보가 아니라 보고에 안 나온다.
CAPTION_BRANCHES = {
    "no_separator": "키워드 + 번호 뒤에 구분자 · 글이 없다 ('Figure 5' 한 줄 — 캡션 글이 다른 블록에 있을 수 있다 · "
                    "번호에 붙은 패널 'Figure 2(a)' 는 바로 뒤가 . : | 일 때만 캡션)",
    "plural_range": "복수 키워드 + 범위 · 목록 ('Figs. 2–4') — 본문 참조로 본다",
    "comma_ref": "번호 뒤 쉼표 + SI 머리말 · 소문자 · 본문 동사 ('Table S1, Supporting …') — 본문 참조로 본다",
    "lowercase_rest": "번호 뒤가 소문자 ('Figure 3 shows …') — 본문으로 본다",
    "verb_rest": "번호 뒤가 본문 표지 낱말 (VERBS · 'Figure 3 And …' · 'Fig. 2 We …') — 본문으로 본다 "
                 "(머리 굵음 + 뒤 보통인 블록 머리는 캡션 · 여기 남은 것은 글꼴로도 못 가른 것)",
    "too_short": "12 자 미만 조각 ('Fig. 5.' 만) — 상호참조 조각으로 본다",
    "roman_label": "로마 숫자 그림 · 도식 라벨이거나 정식 꼴이 아닌 로마 숫자",
}


# ── 굵은 머리 캡션 (2026-12-02 · 빠진 그림 ③ · 사용자 '개선할 수 있는부분이면 끝까지가도 되고') ─────────────────────────
# lab 진단 (`litdb/_curation/crop_gaps_why_2026_12_02_mid.json` caption_rejected · 갈래 verb_rest 5 키): kahle2020 (EES · RSC 꼴) 의
#   캡션이 `Fig. S2 We plot the diffusion coefficient …` · `Fig. 2` ↵ 다음 줄 글 처럼 **본문 표지 낱말 (We …) 로 시작**해서 본문
#   ('Figure 3 We present …') 으로 떨어졌다 — 그림 2 · 5 · S1 · S2 · S3 이 통째로 안 나왔다.
# 글만으로는 둘을 못 가른다. 글꼴로 가른다: 블록 머리의 캡션 머리 (키워드 + 번호) 글자가 **다 굵고**, 그 뒤 첫 글자는 **안 굵으면**
#   조판이 머리를 따로 찍은 캡션이다 (본문 참조는 머리와 뒤 글이 같은 글꼴). 확인된 블록 글 (빈칸 정규화) 을 여기 적어 두고
#   `_caption_verdict` 가 verb_rest 갈래에서만 본다 — 판정은 여전히 한 곳 · 적는 곳도 한 곳 (`text_blocks` → `_typo_register`).
#   ⚠ 갈래 verb_rest (대문자 표지 낱말) 만 푼다 — lowercase_rest ('Figure 3 shows …') 는 그대로 본문이다
#     (Angew 처럼 본문 참조 'Figure 2' 를 굵게 찍는 저널이 있다 · 'Figure 2 We …' 로 문단을 여는 본문은 문법상 드물다).
#   ⚠ 열쇠가 글이라 같은 실행 안에서 같은 글이면 어느 문서에서 왔든 캡션이다 — extract · why 가 논문마다 비운다.
#   ⛔ 못 하는 것: 굵기 정보가 없는 스캔 · OCR 본 · 머리와 뒤 글을 같은 굵기로 찍는 저널 · 머리 글자가 span 에 다 안 들어 있는 블록
#     (dict 줄을 blocks 와 못 맞추면 안 푼다).
# ⛔⛔ 2026-12-02 lab 진단 (`crop_gaps_caprej_regress_2026_12_02.json` · spans) — kahle2020 **본문** (RSC 출판 PDF) 은 글꼴 이름이 가려져
#   있다 ('AdvOTd3a5f740' · 굵음 깃발 없음) — 머리 'Fig. 2' 와 뒤 글은 **다른 글꼴**인데 굵은지는 못 읽어 그림 2 · 5 가 그대로 남았다.
#   그래서 두 번째 근거를 둔다: 머리 (한 글꼴) 와 뒤 첫 글자의 **글꼴 짝이 같은 문서에서 글로 받은 캡션의 짝과 같으면** 캡션이다
#   (`_doc_caption_styles` · 그 논문의 'Fig. 6 Li-Ionic density …' 가 같은 짝 AdvOTd3a5f740 → AdvOT9b12cd41). 같은 글꼴 짝 (머리 = 뒤) 은
#   근거가 아니다. 근거는 기록의 how ('bold' · 'doc_style') 에 남는다.
_TYPO_CAPS = {}
_TYPO_STYLE = {}                               # (id(doc), 이름, 쪽 수) → {(머리 글꼴, 뒤 글꼴)} — 글로 받은 캡션의 글꼴 짝 (논문마다 비움)


def _typo_reset():
    """굵은 머리 · 글꼴 짝 기록을 비운다 — extract · why 가 논문 (PDF 묶음) 마다 부른다."""
    _TYPO_CAPS.clear()
    _TYPO_STYLE.clear()


def _caption_verdict(text):
    """is_caption 의 판정 본체 → (hit, 갈래). hit = (kind, label, si) or None · 갈래 = 'caption' · 'no_head' · CAPTION_BRANCHES 의 열쇠.
    ⚠ 판정은 이 한 곳이다 — 갈래를 알려고 조건을 다른 데 다시 쓰지 않는다 (같은 판정이 두 곳이면 갈린다)."""
    t = " ".join(text.split())
    m = CAP_RE.match(t)
    if not m:
        return None, ("no_separator" if CAP_HEAD_RE.match(t) else "no_head")
    kw = m.group("kind").lower()
    kind = "table" if kw.startswith("tab") else \
           ("scheme" if kw.startswith("sch") else "figure")
    rest, sep = m.group("rest"), m.group("sep")
    # 복수 키워드 + 범위 · 목록 = 본문 참조 (2026-12-01) — 'Figs. 2–4 show' 는 종전에 en-dash 가 구분자로 읽혀
    #   **캡션 f2 로 인정됐다** (기하 검증만 막아 줬다) · 'Figs. 2-4' 는 장-항 꼴이지만 복수라 범위다.
    if _plural_kw(m) and (CHAP_RE.search(m.group("label")) or (sep in ",–—" and rest[:1].isdigit())):
        return None, "plural_range"
    if sep in ".|:–—":               # "Figure 1." / "Figure 5 |" → 캡션 확정
        pass
    elif sep == "," and not PANEL_RE.match(rest) and (COMMA_REF_RE.match(rest) or rest[:1].islower() or (VERBS.match(rest) and not ELEMENT_IN.match(rest))):
        return None, "comma_ref"               # "Table S1, Supporting Information …" · "Figure 2, which shows …" → 본문 (위 COMMA_REF_RE 주석)
    elif sep == ",":                           # 쉼표 뒤가 대문자 문장 ("Figure 1, Schematic …") 이면 종전처럼 캡션
        pass
    elif PANEL_RE.match(rest):                 # "Fig. 12 a Schematic …" → 캡션 (위 PANEL_RE 주석)
        pass
    elif rest[:1].islower():                   # "Figure 3 shows ..." → 본문
        return None, "lowercase_rest"
    elif VERBS.match(rest) and not ELEMENT_IN.match(rest) and t not in _TYPO_CAPS:
        return None, "verb_rest"               # "Figure 3 And …" → 본문 ('In 3d' · 'In situ' 는 캡션 · 위 ELEMENT_IN 주석)
        #   _TYPO_CAPS = 머리 굵음 + 뒤 보통이 확인된 블록 글 ('Fig. S2 We plot …' · 아래 _TYPO_CAPS 주석) → 캡션
    if len(t) < 12:                            # "Figure 1" 만 있는 상호참조 조각
        return None, "too_short"
    label = _norm_label(m.group("label"), kind)   # "Table ST1" → S1 · "TABLE II." → 2 (위 CAP_RE 주석)
    if label is None:                          # 로마 숫자 그림 · 정식 꼴이 아닌 로마 숫자
        return None, "roman_label"
    return (kind, label, bool(m.group("si"))), "caption"


def caption_rotation(page, cap_bbox):
    """캡션 줄의 **쓰기 방향**으로 회전을 판정. 0 이면 정상, 90 이면 옆으로 누운 표.

    왜 (2026-08-19, de Klerk 2016 SI 에서 잡음): Wiley/ACS SI 는 넓은 표를
    `sidewaystable` 로 **90° 눕혀** 싣는 일이 잦다. 그러면 캡션 줄의 dir 이
    (0,−1) 이 되고 bbox 가 **세로로 긴 띠**가 된다(실측 x 113–125 · y 72–720).
    "캡션 아래가 표" 라는 기하 논리가 통째로 깨져서 표가 **한 장도 안 잘린다**
    (de Klerk Tables S1–S3 가 정확히 그렇게 누락돼 있었다).
    """
    x0, y0, x1, y1 = cap_bbox
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            bx0, by0, bx1, by1 = l["bbox"]
            if bx1 < x0 - 2 or bx0 > x1 + 2 or by1 < y0 - 2 or by0 > y1 + 2:
                continue
            d = l.get("dir", (1, 0))
            if abs(d[0]) < 0.5 and abs(d[1]) > 0.5:
                return 90
    return 0


def text_blocks(page):
    """쪽의 글 블록. 블록 머리가 본문 표지 낱말 (verb_rest) 로 떨어지는 블록은 여기서 글꼴을 한 번 더 본다 (`_typo_register` ·
    위 _TYPO_CAPS 주석) — 블록을 읽는 모든 길 (extract · why · why_gaps · fill_gaps) 이 같은 판정을 받게 읽는 곳 하나에 둔다."""
    blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()]
    _typo_register(page, blocks)
    return blocks


def _ink_lines(page):
    """쪽의 글줄 bbox — 공백뿐인 줄은 뺀다 (`tighten_caption_tops` 용)."""
    out = []
    for bl in page.get_text("dict")["blocks"]:
        if bl.get("type", 0) != 0:
            continue
        for ln in bl.get("lines", []):
            if "".join(s.get("text", "") for s in ln.get("spans", [])).strip():
                out.append(fitz.Rect(ln["bbox"]))
    return out


def tighten_caption_tops(blocks, ink):
    """캡션 블록의 위 끝 y 를 **첫 글줄의 위 끝**으로 내린다 — 공백뿐인 머리 줄을 뺀다.

    ⚠ 왜 (2026-11-16 실측 · 사용자 '권고대로 하고'): 일부 SI (wei2026 *ACS Nano* SI · chen2024 *AEM* SI) 는
      캡션 블록이 실제 'Fig. Sx' 줄보다 14–18 pt 위의 **빈 줄** (단 오른쪽 끝의 공백 글자 하나) 에서 시작한다.
      `_side_rect(up=True)` 는 그림 영역 아래 끝을 '캡션 블록 위 끝 − 2' 로 자르므로, 그 빈 줄 높이만큼
      그림 아래 (축 라벨 · 스케일 막대 · 값 라벨) 가 잘렸다 — 그래픽이 크롭 아래로 1 pt 넘게 나간 것
      wei2026 SI 57 장 중 56 · chen2024 SI 33 장 중 8 (두 편은 손으로 다시 렌더했다 · figures.json `bbox_extractor`).
    고치는 범위: **캡션 블록의 위 끝만**. 본문 블록과 캡션 아래 끝 (꼬리 빈 줄) 은 안 건드린다 —
      아래 끝을 바꾸면 merge_caption 의 이어붙이기 간격 (14 pt) 이 바뀌어 다른 회귀가 난다. 위 끝은 내리기만 한다.
    못 하는 것: 블록 bbox 안에서 글줄을 하나도 못 찾으면 (회전 캡션 등) 그대로 둔다 ·
      블록 안에 다른 블록의 글줄 (그림 속 라벨) 이 겹쳐 있으면 그 줄을 첫 글줄로 보아 **덜** 내린다 (보수 쪽) ·
      그림이 캡션 글줄 2 pt 안까지 내려오면 그 2 pt 는 여전히 잘린다 (`_side_rect` 의 여백 그대로).
    """
    out = []
    for b in blocks:
        if is_caption(b[4]):
            x0, y0, x1, y1 = b[:4]
            ys = [r.y0 for r in ink
                  if x0 - 1 <= (r.x0 + r.x1) / 2 <= x1 + 1 and y0 - 1 <= (r.y0 + r.y1) / 2 <= y1 + 1]
            if ys and min(ys) > y0 + 0.5:
                b = (x0, min(ys)) + tuple(b[2:])
        out.append(b)
    return out


def page_blocks(page):
    """`text_blocks` + 캡션 위 끝 보정 (`tighten_caption_tops`). 캡션이 없는 쪽은 dict 추출을 안 한다.

    그림 영역을 만드는 두 곳 (`extract` · `why`) 이 이것을 쓴다 — 한쪽만 고치면 `--why` 진단이 실제 크롭과 갈린다.
    """
    blocks = text_blocks(page)
    if any(is_caption(b[4]) for b in blocks):
        blocks = tighten_caption_tops(blocks, _ink_lines(page))
    return blocks


# ── 덩어리 가운데 캡션 나누기 (2026-12-02 · 빠진 그림 ② · 사용자 '개선할 수 있는부분이면 끝까지가도 되고') ─────────────
# lab 진단 (`litdb/_curation/crop_gaps_why_2026_12_02_found.json`): 빠진 키 15 개가 캡션 줄이 글 블록 **가운데** 있어서 못 잡혔다.
#   PyMuPDF 가 그림 속 라벨 줄 (축 이름 · 눈금 · 범례 · 순서도 글) 과 그 아래 캡션을 한 블록으로 묶는다
#   (huang2022 p2 블록 9 번째 줄 'Figure 2. (a) …' · kahle2020 p9 머리만 있는 줄 'Fig. 7' · zaby2026 p12 'FIGURE 5' …).
#   is_caption 은 블록 **머리**만 본다 — 그 줄은 캡션 판정을 받아 본 적이 없다.
# 고침 (doc_page_blocks): 블록의 둘째 줄부터, 그 줄 ~ 블록 끝이 캡션 판정 (is_caption · 같은 한 곳) 을 받으면 그 줄에서 블록을 나눈다.
#   본문 줄바꿈 ('… are shown in ↵ Fig. 4. The …') · 캡션 글 속 'Fig. 2' 줄을 캡션으로 나누지 않게 아래 막이를 건다.
#   막이에 걸린 줄은 종전대로 블록 가운데 글이다 (`--why_gaps` 원인 caption_mid_block · 갈래 = 막이 열쇠) ·
#   나눈 줄 · 안 나눈 줄을 다 기록한다 (extract diag 'mid_split' · `--why` 가 찍는다).
MID_GUARDS = {
    "weak_head": "머리 뒤가 약한 구분 (쉼표 · 빈칸 · en-dash — 'Figure 7, Schematic' · 'Fig. 8 Distribution' · 'Fig. 2–4') 이고 "
                 "머리 글꼴이 앞 줄과 다르지 않다 (굵은 머리 + 앞 줄 끝은 안 굵음 · 또는 문서 캡션 글꼴 짝 + 앞 줄 끝 글꼴 ≠ 머리 가 아니다)",
    "prose_wrap": "앞 줄이 본문 꼴 (30 자 · 5 낱말 이상 · 낱말 비율 0.5 이상) 이고 . ! ? 없이 끝난다 — "
                  "'… shown in ↵ Fig. 3. The …' 일 수 있다 (머리가 굵고 앞 줄 끝이 안 굵으면 · 또는 머리 · 뒤 글꼴 짝이 이 문서 캡션 짝이고 "
                  "앞 줄 끝 글꼴이 머리와 다르면 나눈다)",
    "in_caption": "같은 블록의 캡션 글 안이다 (블록 머리 · 앞 가운데 캡션 뒤로 . ! ? 로 끝난 줄이 아직 없다) — 캡션 속 "
                  "'Fig. 2. …' 로 시작하는 줄일 수 있다 (머리가 굵고 앞 줄 끝이 안 굵으면 나눈다)",
    "key_has_caption": "이 PDF 에 같은 번호의 블록 머리 캡션이 이미 있다 — 그 캡션이 이긴다 (가운데 줄은 본문 · 이어지는 쪽일 수 있다)",
    "ref_lead": "앞 줄이 참조 이끔말 ('(cf.' · 'cf.' · 'see' · 'e.g.' · 'i.e.' · 'viz.' · 'compare') 로 끝난다 — 본문 속 그림 참조 "
                "('… (cf. ↵ Figure S5: 0% Al-LCO).' · clausnitzer SI 2026-12-08) 다 (글꼴 근거와 상관없이 안 나눈다)",
    "key_ambiguous": "막이를 통과한 같은 번호 가운데 줄이 이 PDF 에 둘 이상 — 어느 것이 캡션인지 모른다 (둘 다 안 나눈다)",
    "no_line_geometry": "줄 좌표를 못 맞췄다 (dict 블록 번호 · bbox · 빈 줄 뺀 줄 글이 blocks 와 다르다) — 나누지 않는다",
}
_BOLD_FONT = re.compile(r"bold|black|heavy|demi|semibold|[-,](?:b|bd|bi|bo)$", re.I)


def _mid_head_kind(line):
    """블록 가운데 줄이 캡션 머리로 시작하는가 → 'head_only' (머리만 — 'Fig. 7' · 'FIGURE 5' · 'Fig. 1.') ·
    'strong' (머리 뒤 '.' · '|' · ':' · '—' — 'Fig. 13. The …' · 'Figure 5 | …' · 'Figure 3: …') · 'weak' (그 밖 — 쉼표 · 빈칸 ·
    en-dash ('Fig. 2–4' 범위와 글로 못 가른다)) · None (머리 아님). 순수 문자열 함수."""
    t = " ".join((line or "").split())
    m = CAP_HEAD_RE.match(t)
    if not m:
        return None
    tail = t[m.end():].lstrip()
    if tail in ("", ".", ":", "|", "—"):
        return "head_only"
    return "strong" if tail[:1] in ".|:—" else "weak"


_REF_LEAD = re.compile(r"(?:^|[\s(\[])(?:cf|c\.f|see(?:\s+also)?|e\.g|i\.e|viz|compare|cp)\.?,?\s*$", re.I)


def _mid_ref_lead(prev):
    """앞 줄이 참조 이끔말로 끝나는가 ('… (cf.' · '… see' · '… e.g.,' — MID_GUARDS ref_lead) · 순수 문자열 함수.
    ⛔ 못 하는 것: 이끔말 없이 끊긴 참조 ('… shown in' ↵ 'Fig. 3.') 는 prose_wrap 몫이다 · 'Fig.' 머리가 블록 경계에서 갈린 것은 못 본다."""
    return bool(_REF_LEAD.search(" ".join((prev or "").split())))


def _mid_prose_wrap(prev):
    """앞 줄이 '문장 가운데서 끊긴 본문 줄' 인가 — 본문 꼴 (30 자 · 5 낱말 이상 · _wordy ≥ 0.5) 이고 . ! ? 로 안 끝난다.
    그림 라벨 줄 ('Time (ps)' · '0 10 20 30') 은 짧거나 숫자라 아니다 · 문단 끝 줄 ('… of the bulk phase.') 도 아니다."""
    p = " ".join((prev or "").split())
    if len(p) < 30 or len(p.split()) < 5 or _wordy(p) < 0.5:
        return False
    return p[-1:] not in ".!?"


def _span_bold(sp):
    return bool((sp.get("flags") or 0) & 16) or bool(_BOLD_FONT.search(sp.get("font") or ""))


def _head_bold(spans, line):
    """줄 머리 ('Fig. 4') 글자를 담은 span 이 다 굵은가 → True · False · None (span 이 머리 글자 수보다 모자람)."""
    t = " ".join((line or "").split())
    m = CAP_HEAD_RE.match(t)
    need = sum(not ch.isspace() for ch in (t[:m.end()] if m else ""))
    got, bold = 0, None
    for sp in spans or ():
        b = _span_bold(sp)
        for ch in sp.get("text", ""):
            if got >= need:
                break
            if not ch.isspace():
                got += 1
                bold = b if bold is None else (bold and b)
        if got >= need:
            break
    return bold if need and got >= need else None


def _end_bold(spans):
    """줄 끝 (글자가 있는 마지막 span) 이 굵은가 → True · False · None (글자 없음)."""
    for sp in reversed(list(spans or ())):
        if (sp.get("text") or "").strip():
            return _span_bold(sp)
    return None


def _dict_lines_by_block(page):
    """쪽의 글 블록 번호 → (bbox, [(줄 글, 줄 bbox, spans)]) — get_text('blocks') 와 **같은 깃발**로 뽑아 번호가 맞게 한다
    (dict 기본 깃발은 그림 블록을 보존해 번호가 밀릴 수 있다 · 깃발 상수가 없는 옛 PyMuPDF 면 기본 깃발 + 아래 bbox · 글 대조)."""
    fl = getattr(fitz, "TEXTFLAGS_BLOCKS", None)
    d = page.get_text("dict", flags=fl) if fl is not None else page.get_text("dict")
    out = {}
    for bl in d.get("blocks", []):
        if bl.get("type", 0) != 0:
            continue
        out[bl.get("number")] = (tuple(bl["bbox"]), [("".join(sp.get("text", "") for sp in ln.get("spans", [])),
                                                       tuple(ln["bbox"]), ln.get("spans", [])) for ln in bl.get("lines", [])])
    return out


def _block_dict_lines(b, by_no):
    """text_blocks 의 블록 b 에 맞는 dict 줄 (빈 줄 뺌) → [(글, bbox, spans)] · 못 맞추면 None.
    맞춤 = 블록 번호 (b[5]) · bbox 의 x0 · x1 · y1 (y0 는 tighten_caption_tops 가 내렸을 수 있다) · 빈 줄 뺀 줄 글이 하나하나 같다."""
    e = by_no.get(b[5]) if len(b) > 5 else None
    if e is None or any(abs(e[0][j] - b[j]) > 0.5 for j in (0, 2, 3)):
        return None
    dl = [x for x in e[1] if x[0].strip()]
    tl = [x for x in (" ".join(y.split()) for y in (b[4] or "").split("\n")) if x]
    if len(dl) != len(tl) or any(" ".join(x[0].split()) != t for x, t in zip(dl, tl)):
        return None
    return dl


def _typo_head(dl, text):
    """블록 머리의 캡션 머리 (키워드 + 번호) 글자가 다 굵고 그 뒤 첫 글자는 안 굵은가 → (판정, 머리 글꼴, 뒤 글꼴).
    판정 True · False · None (dl 이 None · 머리 꼴이 아님 · span 글자가 머리 + 1 자보다 모자람). dl = `_block_dict_lines` 결과
    (빈 줄 뺀 줄 · 줄 글이 blocks 와 같다) — 줄을 건너 span 글자를 차례로 세어 머리 글자 수만큼이 머리다
    ('Fig.' ↵ 'S1 We plot …' 처럼 머리가 두 줄에 갈려도 센다). 순수 함수 (dict span 만 본다)."""
    t = " ".join((text or "").split())
    m = CAP_RE.match(t)
    if dl is None or not m:
        return None, None, None
    need = sum(not ch.isspace() for ch in t[:m.end("label")])
    got, hb, hf, rb, rf = 0, None, None, None, None
    for _txt, _bb, spans in dl:
        for sp in spans:
            b = _span_bold(sp)
            for ch in sp.get("text", ""):
                if ch.isspace():
                    continue
                if got < need:
                    got += 1
                    hb = b if hb is None else (hb and b)
                    hf = hf or sp.get("font")
                    continue
                rb, rf = b, sp.get("font")
                break
            if rb is not None:
                break
        if rb is not None:
            break
    if hb is None or rb is None:
        return None, hf, rf
    return bool(hb and not rb), hf, rf


def _head_rest_fonts(dl, text):
    """블록 머리 캡션의 (머리 글꼴, 뒤 첫 글자 글꼴) — 머리 (키워드 + 번호) 글자가 한 글꼴이 아니면 머리는 None · 뒤 글이 없거나
    span 글자가 모자라면 뒤는 None. 뒤 첫 글자 = CAP_RE 의 rest 첫 글자 (구분자 '.' ':' 는 건너뛴다). 순수 함수."""
    t = " ".join((text or "").split())
    m = CAP_RE.match(t)
    if dl is None or not m:
        return None, None
    nh = sum(not ch.isspace() for ch in t[:m.end("label")])
    nr = sum(not ch.isspace() for ch in t[:m.start("rest")]) if m.group("rest") else None
    i, hf, rf, mixed = 0, None, None, False
    for _txt, _bb, spans in dl:
        for sp in spans:
            for ch in sp.get("text", ""):
                if ch.isspace():
                    continue
                if i < nh:
                    f = sp.get("font")
                    mixed = mixed or (hf is not None and f != hf)
                    hf = f if hf is None else hf
                elif nr is not None and i == nr:
                    rf = sp.get("font")
                i += 1
    if i < nh:
        hf = None
    return (None if mixed else hf), rf


def _doc_caption_styles(doc):
    """문서에서 **글로 받은** 블록 머리 캡션들의 (머리 글꼴, 뒤 글꼴) 짝 (머리 ≠ 뒤 인 것만) — `_TYPO_STYLE` 에 논문마다 한 번.
    블록은 get_text('blocks') 로 따로 읽는다 (text_blocks 를 부르면 다시 이리 들어온다). 캡션이 있는 쪽만 dict 를 뽑는다."""
    k = (id(doc), doc.name, doc.page_count)
    if k not in _TYPO_STYLE:
        st = set()
        for pno in range(doc.page_count):
            page = doc[pno]
            caps = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip() and _caption_verdict(b[4])[0]]
            if not caps:
                continue
            by_no = _dict_lines_by_block(page)
            for b in caps:
                hf, rf = _head_rest_fonts(_block_dict_lines(b, by_no), b[4])
                if hf and rf and hf != rf:
                    st.add((hf, rf))
        _TYPO_STYLE[k] = st
    return _TYPO_STYLE[k]


def _typo_register(page, blocks):
    """쪽의 블록 중 판정 갈래가 verb_rest 인 것만 글꼴로 다시 본다 — ① 머리 굵음 + 뒤 보통 (how 'bold') · 아니면 ② 머리 (한 글꼴) ≠ 뒤
    글꼴이고 그 짝이 같은 문서의 글로 받은 캡션 짝 (`_doc_caption_styles`) 이면 (how 'doc_style') `_TYPO_CAPS` 에 적는다
    (열쇠 = 빈칸 정규화한 블록 글 · 값 = 쪽 · 블록 · 글꼴 근거 · how). verb_rest 블록이 없는 쪽은 dict 추출을 안 한다.
    줄 좌표를 못 맞추면 (`_block_dict_lines` None) 적지 않는다 — 보수 쪽 (종전처럼 본문)."""
    cand = [b for b in blocks if _caption_verdict(b[4])[1] == "verb_rest"]
    if not cand:
        return
    by_no = _dict_lines_by_block(page)
    for b in cand:
        dl = _block_dict_lines(b, by_no)
        ok, hf, rf = _typo_head(dl, b[4])
        how = "bold"
        if not ok:
            h2, r2 = _head_rest_fonts(dl, b[4])
            if h2 and r2 and h2 != r2 and (h2, r2) in _doc_caption_styles(page.parent):
                ok, hf, rf, how = True, h2, r2, "doc_style"
        if ok:
            _TYPO_CAPS[" ".join(b[4].split())] = {"src": Path(page.parent.name or "").name, "page": page.number + 1,
                                                   "block": _r1(b[:4]), "head_font": hf, "rest_font": rf, "how": how}


def _typo_log(dblocks, si_file):
    """쪽별 블록 중 굵은 머리로 받은 블록 머리 캡션 → [{page, block, key, text, head_font, rest_font}] (extract diag 'typo_head' ·
    `--why` 가 찍는다 · 회귀 대조가 하나하나 본다). 읽기만 한다."""
    out = []
    for pno, bl in enumerate(dblocks):
        for b in bl:
            ev = _TYPO_CAPS.get(" ".join((b[4] or "").split()))
            h = is_caption(b[4]) if ev else None
            if h:
                out.append({"page": pno + 1, "block": _r1(b[:4]), "key": _cap_key(h, si_file)[0],
                            "text": " ".join(b[4].split())[:120], "head_font": ev["head_font"], "rest_font": ev["rest_font"],
                            "how": ev.get("how")})
    return out


def _split_block(b, dl, points):
    """블록 b 를 빈 줄 뺀 줄 번호 points (1 ≤ i < 줄 수) 에서 나눈 블록 튜플 목록. bbox = 그 조각 줄들의 합 ·
    글 = 원래 줄 그대로 (조각마다 줄 끝 '\n') · 블록 번호 · 종류는 원래 것. 줄 좌표 수가 다르거나 points 가 범위 밖이면 None."""
    raw = (b[4] or "").split("\n")
    ridx = [j for j, x in enumerate(raw) if x.strip()]
    n, pts = len(ridx), sorted(set(points or ()))
    if n != len(dl) or not pts or pts[0] < 1 or pts[-1] >= n:
        return None
    cuts, out = [0] + pts + [n], []
    for a, c in zip(cuts, cuts[1:]):
        r0 = 0 if a == 0 else ridx[a]
        txt = "\n".join(raw[r0:ridx[c]]) + "\n" if c < n else "\n".join(raw[r0:])
        rs = [x[1] for x in dl[a:c]]
        out.append((min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs), txt)
                   + tuple(b[5:]))
    return out


def _end_font(spans):
    """줄 끝 (글자가 있는 마지막 span) 의 글꼴 이름 · 글자 없으면 None."""
    for sp in reversed(list(spans or ())):
        if (sp.get("text") or "").strip():
            return sp.get("font")
    return None


def _mid_style_distinct(doc, dl, i):
    """블록 가운데 줄 i 가 글꼴로 따로 찍힌 캡션 머리인가 (②b · 2026-12-02) — 그 줄부터의 머리 (한 글꼴) · 뒤 첫 글자 글꼴 짝이 이 문서에서
    **글로 받은** 캡션들의 짝 (`_doc_caption_styles`) 이고 (머리 ≠ 뒤) 앞 줄 끝 글꼴이 머리 글꼴과 다르다.
    왜: kahle2020 본문 (RSC 출판 PDF) 은 글꼴 이름이 가려져 ('AdvOT…') 굵은 머리 근거 (`_head_bold`) 가 안 선다 — 그림 7 · 13 의 머리만 있는
    가운데 줄 ('Fig. 7' ↵ 캡션 글) 이 앞 줄이 본문 꼴이라 prose_wrap 막이에 걸려 남았다. 본문 줄바꿈 참조 ('… shown in ↵ Fig. 3. The …') 는
    머리가 앞 줄과 같은 본문 글꼴이라 여기 안 걸린다. ⛔ 못 하는 것: 글로 받은 캡션이 하나도 없는 문서 · 캡션 머리를 본문 글꼴로 찍는 문서."""
    sub = dl[i:]
    h, r = _head_rest_fonts(sub, " ".join(x[0] for x in sub))
    if not (h and r and h != r):
        return False
    pe = _end_font(dl[i - 1][2]) if i >= 1 else None
    return pe is not None and pe != h and (h, r) in _doc_caption_styles(doc)


def doc_page_blocks(doc, si_file, log=None):
    """문서 전체의 쪽별 블록 = 쪽마다 page_blocks + **덩어리 가운데 캡션 줄에서 나눈 블록** (2026-12-02 · 위 MID_GUARDS 주석).

    extract · why 가 이것을 쓴다 (`--why_gaps` 는 extract 의 diag 블록을 그대로 받는다) — 한쪽만 나누면 진단이 크롭과 갈린다.
    문서 단위인 까닭: 막이 key_has_caption · key_ambiguous 는 그 PDF 의 다른 쪽을 봐야 정한다.
    log = list 를 주면 후보 줄마다 {page, block, line, key, text, head, split, why, by} 를 더한다 (why = MID_GUARDS 열쇠 · 나눴으면 None ·
    by = 글꼴 근거 'bold' (굵은 머리 + 앞 줄 끝 안 굵음) · 'doc_style' (문서 캡션 글꼴 짝 + 앞 줄 끝 글꼴 ≠ 머리 · ②b) · None ·
    line = 그 블록의 빈 줄 뺀 줄 번호 · `--why_gaps` 후보 줄과 같은 셈).
    가운데 캡션 후보가 없는 문서는 page_blocks 그대로다 (dict 추출도 안 한다).
    ⛔ 못 하는 것: 한 줄 가운데서 시작하는 캡션 ('… text. Figure 5. …') · 블록 경계에서 갈린 머리 ('Fig.' ↵ 다음 블록 '5') ·
      굵기 정보가 없는 스캔 · OCR 본의 약한 머리 · 본문 꼴 앞 줄 뒤 캡션 (보수 쪽 — 안 나눈다) · 나눈 뒤 위쪽 조각 (그림 글) 이
      본문 꼴이면 그 조각이 위 경계가 되어 그림이 잘릴 수 있다 (`_figure_text` 가 그림 안 글로 못 보면 · `--why --why_key` 로 본다).
    """
    pages = [page_blocks(doc[p]) for p in range(doc.page_count)]
    have = {_cap_key(h, si_file)[0] for bl in pages for b in bl if (h := is_caption(b[4]))}
    cands = []
    for pno, bl in enumerate(pages):
        for bi, b in enumerate(bl):
            tl = [x for x in (" ".join(y.split()) for y in (b[4] or "").split("\n")) if x]
            in_cap = bool(tl) and bool(is_caption(b[4]))
            for i in range(1, len(tl)):
                in_cap = in_cap and tl[i - 1][-1:] not in ".!?"      # 앞 줄이 . ! ? 로 끝나면 캡션 문장이 끝났다
                hk = _mid_head_kind(tl[i])
                hit = is_caption(" ".join(tl[i:])) if hk else None
                if hit:
                    cands.append({"pno": pno, "bi": bi, "i": i, "head": hk, "key": _cap_key(hit, si_file)[0],
                                  "text": tl[i], "prev": tl[i - 1], "in_cap": in_cap, "why": None, "block": b[:4]})
                    in_cap = True                                    # 이 줄부터는 (나누든 말든) 캡션 꼴 글이다
    if not cands:
        return pages
    dcache, dlines = {}, {}
    for c in cands:
        if c["key"] in have:
            c["why"] = "key_has_caption"
            continue
        if _mid_ref_lead(c["prev"]):           # '(cf. ↵ Figure S5: …' — 본문 속 참조 (2026-12-08 · 굵기와 상관없이)
            c["why"] = "ref_lead"
            continue
        pno, bi = c["pno"], c["bi"]
        if pno not in dcache:
            dcache[pno] = _dict_lines_by_block(doc[pno])
        if (pno, bi) not in dlines:
            dlines[(pno, bi)] = _block_dict_lines(pages[pno][bi], dcache[pno])
        dl = dlines[(pno, bi)]
        if dl is None:
            c["why"] = "no_line_geometry"
            continue
        distinct = _head_bold(dl[c["i"]][2], c["text"]) is True and _end_bold(dl[c["i"] - 1][2]) is False
        c["by"] = "bold" if distinct else None
        if not distinct and _mid_style_distinct(doc, dl, c["i"]):     # 굵기를 못 읽는 PDF (글꼴 이름이 가려짐 · ②b)
            distinct, c["by"] = True, "doc_style"
        if not distinct:
            if c["head"] == "weak":
                c["why"] = "weak_head"
            elif c["in_cap"]:
                c["why"] = "in_caption"
            elif _mid_prose_wrap(c["prev"]):
                c["why"] = "prose_wrap"
    nk = {}
    for c in cands:
        if c["why"] is None:
            nk[c["key"]] = nk.get(c["key"], 0) + 1
    for c in cands:
        if c["why"] is None and nk[c["key"]] > 1:
            c["why"] = "key_ambiguous"
    at = {}
    for c in cands:
        if c["why"] is None:
            at.setdefault((c["pno"], c["bi"]), []).append(c["i"])
    for pno in sorted({p for p, _b in at}):
        nb = []
        for bi, b in enumerate(pages[pno]):
            segs = _split_block(b, dlines[(pno, bi)], at[(pno, bi)]) if (pno, bi) in at else None
            if (pno, bi) in at and segs is None:   # 줄 수는 위에서 맞췄다 — 오면 안 되는 길 (그래도 조용히 나누지 않는다)
                for c in cands:
                    if (c["pno"], c["bi"]) == (pno, bi) and c["why"] is None:
                        c["why"] = "no_line_geometry"
            nb.extend(segs or [b])
        pages[pno] = nb
    if log is not None:
        log.extend({"page": c["pno"] + 1, "block": _r1(c["block"]), "line": c["i"], "key": c["key"], "text": c["text"][:120],
                    "head": c["head"], "split": c["why"] is None, "why": c["why"], "by": c.get("by")} for c in cands)
    return pages


def merge_caption(blocks, cap, gap=14.0):
    """캡션이 여러 블록으로 쪼개진 경우 아래로 이어붙인다 → (합친 bbox, 합친 글).

    ⚠ 왜 (2026-08-06 실측, Zhou 2026 SI): 캡션이 그림 **위**에 오는 SI 에서 캡션 본문이
      2~3 블록으로 쪼개져 있었다. 첫 블록만 캡션으로 보면 "그 아래 영역"이 두 번째 캡션
      줄까지밖에 안 돼(높이 3 pt) 그림을 통째로 놓친다.
    ⛔ 2026-12-08 (lab 렌더 · peng2023 Fig. 1 · adeli Fig. 1): 두 단 쪽에서 왼 단 캡션 바로 밑의 **쪽 너비 꼬리글**이 '좁은 쪽 기준'
      겹침 1.0 이라 이어 붙어 합친 캡션이 x 35–559 (두 단) 가 됐다 → 위 영역이 옆 단 본문에 막혀 '영역 없음'. 이제 옆 단 글
      (지금까지 합친 캡션과 같은 높이 · 가로로 COL_GUTTER 넘게 떨어진 블록) 과 가로로 겹치는 블록은 캡션 꼬리가 아니다 (거기서 멈춘다).
      좁은 머리 ('Figure 1' 만 한 블록) 다음의 넓은 본문은 그대로 붙는다 (같은 줄 나머지는 간격이 COL_GUTTER 보다 좁아 옆 단이 아니다).
    못 하는 것: 같은 줄 나머지 블록이 머리보다 **위에서** 시작하면 (y0 가 더 작으면) 정렬 순서상 머리 앞이라 캡션 글에 안 들어간다
      (영역은 머리 기준이라 크롭은 그대로 · 캡션 글만 짧다 · selftest M3 는 머리 다음에 오는 꼴만 본다).
    """
    order = sorted(blocks, key=lambda b: (b[1], b[0]))
    try:
        i = order.index(cap)
    except ValueError:
        return fitz.Rect(cap[:4]), " ".join(cap[4].split())
    r = fitz.Rect(cap[:4])
    txt = [cap[4]]
    for b in order[i + 1:]:
        if b[1] - r.y1 > gap or b[1] < r.y0:
            break
        if band_overlap((r.x0, r.x1), (b[0], b[2])) < 0.5:
            break
        if is_caption(b[4]):                   # 다음 그림 캡션이면 멈춘다
            break
        if any(c[1] < r.y1 - 0.5 and c[3] > r.y0 + 0.5 and (c[0] >= r.x1 + COL_GUTTER or c[2] <= r.x0 - COL_GUTTER)
               and band_overlap((b[0], b[2]), (c[0], c[2])) > 0.2 for c in blocks if c is not b):
            break                              # 옆 단까지 걸친 블록 (쪽 너비 꼬리글 · 2026-12-08) — 캡션 꼬리가 아니다
        r |= fitz.Rect(b[:4])
        txt.append(b[4])
    return r, " ".join(" ".join(txt).split())


COL_GUTTER = 6.0          # pt — 합친 캡션과 이만큼 넘게 가로로 떨어진 같은 높이 글 = 옆 단 (merge_caption 이 그 단까지 걸친 블록을 안 붙인다)


_GCACHE = {}


def graphics(page):
    """이 쪽의 그래픽 bbox 들 — 배치 이미지 + 벡터 경로. (쪽당 1회만: get_drawings 가 느리다)

    ⚠ 캐시 키에 **id(page.parent) 를 쓰면 안 된다** (2026-08-06, 53편 배치에서 발각):
      문서를 닫고 다음 걸 열면 CPython 이 같은 주소를 재사용해서 키가 충돌한다
      (실측 2편 6회 반복 → 27건 충돌). 그러면 뒤 논문의 쪽이 **앞 논문의 그래픽**을
      물려받아 기하 검증이 엉뚱하게 통과/탈락한다.
      증상: 한 편만 돌리면 4장인데 배치로 돌리면 1장(huang2022), sendek2017 fig_2·3 소실.
      파일 경로로 키를 잡고, 문서마다 캐시를 비운다.
    """
    ck = (page.parent.name, page.number)
    if ck in _GCACHE:
        return _GCACHE[ck]
    out, thin, dots = [], [], []
    for it in page.get_image_info():
        out.append(("img", fitz.Rect(it["bbox"])))
    for d in page.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.width > 1.5 and r.height > 1.5:   # 밑줄·괘선 같은 1픽셀 요소 제외
            out.append(("draw", r))
        elif r.width > 1.5 or r.height > 1.5:  # 가는 선 (축 틀 · 눈금 · 표 괘선) — 그래픽엔 안 넣고 tight 가로 범위에만 쓴다
            thin.append(r)
        elif r.width > 0 and r.height > 0:     # 점 (두 변 다 ≤ 1.5 pt · 입자 · 산점 그림 — klar2016 f17 · 12-08) — 약한 그림 판정 (_gfx_ok) 의 구조 근거로만 센다
            dots.append(r)
    _GCACHE[ck] = out
    _GCACHE[("thin",) + ck] = thin
    _GCACHE[("dots",) + ck] = dots
    return out


WORD_DIAG = 6.0           # 낱말 상자의 가로 · 세로가 **둘 다** 쪽 낱말 높이 중앙값의 이만큼을 넘으면 대각 워터마크 낱말 (아래 `_page_words`)


def _page_words(page):
    """이 쪽의 낱말 상자 (fitz.Rect) — 그림 위 글 판정 (`_figure_text` ③) · 잉크 판정 (`_ink_outside_text`) 이 쓴다 (쪽당 1 회 · 같은 캐시).
    ⛔⛔ 2026-12-08 lab (kurniawan2025 f5 · 'Accepted Manuscript' 대각 워터마크): 기울어 쓴 큰 낱말은 축 맞춤 상자가 정사각형에 가깝게
      커져 (실측 'Manuscript' 가 그림 영역을 통째로 덮음) 잉크 판정이 그림을 다 가려 잉크 0 · '그래픽 없음' 이 됐다.
      ⇒ 가로 · 세로가 둘 다 낱말 높이 중앙값 × WORD_DIAG 를 넘는 낱말은 여기서 빼고 따로 둔다 (`_ink_masks` 가 그 글자 상자로 가린다).
    ⛔ 못 하는 것: 작게 기울인 글 (45° 눈금 글자 · 짧은 낱말) 은 문턱을 못 넘어 그대로 낱말이다 (그 상자가 가리는 그림 칠은 종전대로 못 센다) ·
      글자 크기가 본문만 한 대각 글은 못 가른다 · 낱말이 거의 다 세로 글인 쪽은 중앙값이 커져 거르지 않는다 (보수적)."""
    ck = ("words", page.parent.name, page.number)
    if ck not in _GCACHE:
        ws = [fitz.Rect(w[:4]) for w in page.get_text("words")]
        hs = sorted(r.height for r in ws if r.height > 0)
        lim = WORD_DIAG * hs[len(hs) // 2] if hs else 0.0
        diag = [r for r in ws if lim and r.width > lim and r.height > lim]
        _GCACHE[ck] = [r for r in ws if not (lim and r.width > lim and r.height > lim)]
        _GCACHE[("diagw",) + ck[1:]] = diag
    return _GCACHE[ck]


def _ink_masks(page):
    """잉크 판정 (`_ink_outside_text`) 이 가릴 글 상자 — `_page_words` + 대각 워터마크 낱말의 **글자** 상자
    (기울어진 줄 · 글자 중심이 그 낱말 상자 안). 글자 상자는 기운 글자 하나의 축 맞춤 상자라 낱말 상자보다 훨씬 작다 —
    워터마크 칠은 가리고 (회색 실측 ≈ 178 · 잉크 문턱 200 아래라 안 가리면 잉크로 센다) 그 사이의 그림 칠은 센다.
    대각 낱말이 없는 쪽은 `_page_words` 그대로 (rawdict 를 안 부른다)."""
    ck = ("inkmask", page.parent.name, page.number)
    if ck not in _GCACHE:
        ms = list(_page_words(page))
        diag = _GCACHE.get(("diagw", page.parent.name, page.number), [])
        if diag:
            for b in page.get_text("rawdict").get("blocks", ()):
                for ln in b.get("lines", ()):
                    dx, dy = ln.get("dir", (1.0, 0.0))
                    if abs(dx) < 0.05 or abs(dy) < 0.05:        # 가로 · 세로 줄은 낱말 상자가 이미 맞다
                        continue
                    for sp in ln.get("spans", ()):
                        for ch in sp.get("chars", ()):
                            r = fitz.Rect(ch["bbox"])
                            c = fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
                            if any(w.contains(c) for w in diag):
                                ms.append(r)
        _GCACHE[ck] = ms
    return _GCACHE[ck]


# ── 약한 그림 (2026-12-08 · lab 렌더 30 장 중 9 장 — 사용자 '개선할 수 있는부분이면 끝까지가도 되고') ─────────────────────────
# 크롭 상자는 맞았는데 '그래픽 없음' 으로 버린 그림: 단순한 벡터 그래프는 get_drawings 의 두 변 > 1.5 pt 경로가 6 개 (min_draw) 보다
#   적다 (kim2026 SI 막대 2–4 · zaby2026 4 · peng2023 XRD 3 · shenouda2020 도식 5 — 축 · 눈금은 가는 선이라 안 센다) ·
#   입자 그림은 점 (두 변 ≤ 1.5 pt) 이라 하나도 안 센다 (klar2016 f17 img0/draw0).
# 고침: 강한 판정 (이미지 · 벡터 ≥ min_draw) 을 못 넘으면 약한 판정 — 구조 근거 (벡터 + 가는 선 + 점 ≥ GFX_MIN_ITEMS) 와
#   글 밖 잉크 (낱말 상자 밖 어두운 픽셀 비율 ≥ INK_MIN) 가 둘 다 있거나, 글 밖 잉크가 INK_STRONG 이상이거나,
#   구조 근거가 GFX_MANY_ITEMS 이상이고 잉크가 INK_FLOOR 이상이면 (점 그림) 그림이다.
#   본문 문단 오탐 (캡션 꼴 본문 줄 위의 글 영역) 은 잉크가 다 낱말 상자 안이라 0 에 가깝다 — 그 막이는 그대로다.
# 고침 2 (같은 날 · 합성 고침 뒤 lab 렌더 `litdb/_curation/crop_gaps_pages_2026_12_08b/` 에서 실제 PDF 다섯 편이 그대로 실패):
#   대각 워터마크 낱말 (WORD_DIAG · `_page_words` · `_ink_masks` · kurniawan2025 f5) · 쪽만 한 스캔 이미지의 백지 문턱 (SCAN_IMG ·
#   `_keep_blank_for` · storakers1997 f7) · 두 바탕에 걸친 라벨 줄 (`_figure_text` ③ · kim2026 SI 13) · 소제목 줄과 캡션의 틈
#   (SUBCAP_CAP_GAP · ④ · deklerk2018 SI 4 · 5) · 짧은 옆캡션 (BESIDE_ENV_* · `_beside_rect` · roman2026 · mazhnik2019) —
#   합성 시험 L1–L6 은 그 꼴을 본뜬 것이라 **lab 재진단으로만 확인된다** (실제 PDF 는 클라우드에 없다).
INK_MIN = 0.01           # 글 밖 잉크 비율 (72 dpi 회색 < 200 · 낱말 상자 ± 1 pt 를 뺀 넓이 기준) — 구조 근거와 같이
INK_STRONG = 0.05         # 이 이상이면 구조 근거 없이도 그림 (get_drawings 가 안 돌려주는 음영 · 메시 칠 · 점 그림)
GFX_MIN_ITEMS = 3         # 벡터 (draw) + 가는 선 + 점 — 중심이 영역 안에 든 것
GFX_MANY_ITEMS = 40       # 구조 근거가 이만큼 많으면 (점 그림 · 입자 그림) 잉크는 INK_FLOOR 만 넘으면 된다 —
INK_FLOOR = 0.002         #   72 dpi 는 작은 점 (지름 ≤ 1.5 pt) 의 칠을 덜 센다 (합성 점 1.3 pt × 150 개 = 0.0025 · × 700 = 0.012) · 흰 점은 0
KEEP_BLANK_GFX = 0.995    # 쪽만 하지 않은 그래픽이 크롭에 걸쳐 있으면 '거의 백지' 문턱을 이만큼 올린다 (가는 선 그림 · mesarovicfleck2000 f6 0.985)


def _ink_outside_text(page, rect, dpi=72, masks=None):
    """rect 안에서 **낱말 상자 밖** 어두운 픽셀 (회색 < 200) 비율 (0–1) — 글이 아닌 칠 (선 · 막대 · 점 · 사진) 의 양.
    글 상자 (`_ink_masks` · masks 를 주면 그것 — 시험이 종전 가림을 재현할 때) 를 사방 1 pt 넓혀 가린다 (글자 가장자리 번짐) ·
    분모는 가리지 않은 픽셀 수.
    ⛔ 못 하는 것: 돌린 쪽 (page.rotation ≠ 0) 은 픽스맵 방향이 달라 0 을 돌려준다 (약한 판정을 안 한다) · 글 층이 없는 글
      (윤곽선으로 그린 글 · 스캔) 은 잉크로 센다 (스캔 쪽은 쪽 이미지가 있어 강한 판정에서 이미 통과한다) · 워터마크 글자 상자가 덮은
      자리의 그림 칠은 못 센다 (그 밖의 픽셀로만 비율을 낸다)."""
    if page.rotation:
        return 0.0
    rect = fitz.Rect(rect) & page.rect
    if rect.is_empty or rect.width < 2 or rect.height < 2:
        return 0.0
    pix = page.get_pixmap(clip=rect, dpi=dpi, colorspace=fitz.csGRAY, alpha=False)
    w, h = pix.width, pix.height
    if w * h == 0:
        return 0.0
    sx, sy = w / rect.width, h / rect.height
    mask = bytearray(w * h)
    for wr in (_ink_masks(page) if masks is None else masks):
        if not wr.intersects(rect):
            continue
        c0, c1 = max(0, int((wr.x0 - 1 - rect.x0) * sx)), min(w, int(math.ceil((wr.x1 + 1 - rect.x0) * sx)))
        r0, r1 = max(0, int((wr.y0 - 1 - rect.y0) * sy)), min(h, int(math.ceil((wr.y1 + 1 - rect.y0) * sy)))
        if c1 > c0:
            for rr in range(r0, r1):
                mask[rr * w + c0: rr * w + c1] = b"\x01" * (c1 - c0)
    s = pix.samples
    ink = tot = 0
    for i in range(w * h):
        if not mask[i]:
            tot += 1
            ink += s[i] < 200
    return ink / tot if tot else 0.0


def _gfx_ok(page, rect, ni, nd, min_draw=6, diag=None):
    """그림 영역 판정 — 강한 판정 (이미지 · 벡터 ≥ min_draw · 종전 그대로) 이거나 약한 판정 (위 주석) 이면 True.
    diag = dict 를 주면 약한 판정 재료 {ink, thin, dots, items, ok} 를 채운다 (`--why_gaps` 보고 · 크롭 기록 weak_gfx).
    ⛔ 못 하는 것: 그림 방향은 모른다 — 캡션이 그림 위인 문서에서 위 영역의 남의 그림도 통과한다 (방향은 extract 의 문서 다수결이 정한다 ·
      `_weak_region`) · 표 (글이 대부분) 에는 쓰지 않는다."""
    if ni or nd >= min_draw:
        return True
    if rect is None:
        return False
    rect = fitz.Rect(rect)
    graphics(page)
    ck = (page.parent.name, page.number)

    def _in(r):
        return rect.contains(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    n_thin = sum(1 for r in _GCACHE.get(("thin",) + ck, ()) if _in(r))
    n_dots = sum(1 for r in _GCACHE.get(("dots",) + ck, ()) if _in(r))
    items = nd + n_thin + n_dots
    ink = _ink_outside_text(page, rect)
    ok = (ink >= INK_STRONG or (items >= GFX_MIN_ITEMS and ink >= INK_MIN)
          or (items >= GFX_MANY_ITEMS and ink >= INK_FLOOR))
    if diag is not None:
        diag.update(ink=round(ink, 4), thin=n_thin, dots=n_dots, items=items, ok=ok)
    return ok


def _weak_tight(page, rect, blocks, margin=6.0):
    """약한 판정으로 통과한 영역에 이미지 · 벡터가 하나도 안 걸렸으면 (`_side_rect` 가 그래픽에 못 맞춘 날 영역 — 점 그림 · 가는 선
    그림) 그 안의 가는 선 · 점 (중심이 영역 안) 과 영역 안에 통째로 든 글 블록 (라벨 — 경계가 아닌 글) 의 합에 맞춘다 (사방 margin).
    영역보다 넓어지지 않는다 · 가는 선 · 점이 하나도 없으면 그대로. ⚠ 좌표로 모은다 (두께 0 인 선의 Rect 는 비어서 `|=` 가 무시한다)."""
    rect = fitz.Rect(rect)
    graphics(page)
    ck = (page.parent.name, page.number)
    pts = [r for r in list(_GCACHE.get(("thin",) + ck, ())) + list(_GCACHE.get(("dots",) + ck, ()))
           if rect.contains(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))]
    if not pts:
        return rect
    pts += [fitz.Rect(b[:4]) for b in blocks if rect.contains(fitz.Rect(b[:4]))]
    u = fitz.Rect(min(r.x0 for r in pts), min(r.y0 for r in pts), max(r.x1 for r in pts), max(r.y1 for r in pts))
    return fitz.Rect(u.x0 - margin, u.y0 - margin, u.x1 + margin, u.y1 + margin) & rect


def _keep_blank_for(page, rect, kind, keep_blank, weak=None):
    """이 크롭의 '거의 백지' 문턱 — 그림 · 도식에 쪽만 하지 않은 그래픽 (이미지 · 벡터) 이 걸쳐 있거나 약한 판정으로 들어왔으면
    `KEEP_BLANK_GFX` 까지 올린다 (가는 선 그림 · 2026-12-08 mesarovicfleck2000 f6 0.985) · 표 · 그래픽 없는 크롭은 종전 문턱.
    스캔 쪽 (쪽 넓이의 SCAN_IMG 를 넘는 **이미지**가 크롭에 걸침) 도 올린다 — 쪽만 한 그래픽은 위 조건에서 빠지는데 스캔한 선 그림이 바로 그
      이미지 위에 있다 (2026-12-08 lab storakers1997 f7 0.988 · 흰 바탕 선 그래프). 쪽만 한 **벡터** (쪽 틀 · 배경 칠) 는 그대로 안 센다.
    ⛔ 못 하는 것: 흰 칠 상자 (가림막) 도 그래픽이라 문턱이 올라간다 — 그래도 KEEP_BLANK_GFX 를 넘는 백지는 그대로 버린다 ·
      스캔 쪽의 빈 자리라도 얼룩 · 번짐이 0.5 % 를 넘으면 크롭으로 남는다 (쪽 방향은 region_for 가 정한다 — 이 문턱은 방향을 안 바꾼다)."""
    if kind == "table":
        return keep_blank
    area = page.rect.get_area()
    big, scan = PAGE_GFX * area, SCAN_IMG * area
    if weak or any(r.intersects(rect) and (r.get_area() < big or (k == "img" and r.get_area() >= scan))
                   for k, r in graphics(page)):
        return max(keep_blank, KEEP_BLANK_GFX)
    return keep_blank


def _thin_lines(page):
    """이 쪽의 가는 선 (한 변 ≤ 1.5 pt · 다른 변 > 1.5 pt) bbox 들 — `graphics` 가 그래픽에서 뺀 것 (같은 get_drawings 한 번 · 같은 캐시)."""
    graphics(page)
    return _GCACHE.get(("thin", page.parent.name, page.number), [])


def band_overlap(a, b):
    """가로 구간 겹침 비율 (좁은 쪽 기준)."""
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    w = min(a[1] - a[0], b[1] - b[0])
    return max(0.0, hi - lo) / w if w > 0 else 0.0


def table_rect(page, cap, tables, stop_y=1e9, margin=5.0):
    """표는 **본문과 같은 텍스트**라 '그래픽 검증'이 안 통한다 → PyMuPDF 표 검출을 쓴다.

    ⚠ 캡션 블록이 표 앞부분을 통째로 삼키는 쪽이 있다(실측: Hargreaves SI p21 에서
      캡션 bbox 가 첫 표를 덮었다). 그래서 "캡션 **아래**"가 아니라 "캡션 시작선 이후"에
      걸리는 표를 전부 합집합한다 — 한 캡션이 이어진 두 조각을 거느리는 경우까지 잡힌다.
      단 stop_y(= 같은 쪽의 다음 캡션 y0)에서 끊는다 — 안 그러면 Table S6 크롭에 S7 까지
      딸려 들어간다(실측: Kraft 2017 SI p8).
    """
    x0, y0, x1, y1 = cap[:4]
    hit = [fitz.Rect(t) for t in tables]
    hit = [t for t in hit if t.y1 > y0 + 2 and band_overlap((x0, x1), (t.x0, t.x1)) > 0.30
           and t.y0 < stop_y]                   # ⚠ 다음 캡션 앞에서 끊는다
    if not hit:
        return None
    u = fitz.Rect(hit[0])
    for t in hit[1:]:
        u |= t
    u |= fitz.Rect(x0, y0, x1, y1)              # 표는 캡션까지 넣어야 스스로 설명된다
    return (fitz.Rect(u.x0 - margin, u.y0 - margin,
                      u.x1 + margin, u.y1 + margin) & page.rect)


# ⛔⛔ 2026-11-16 실측 (warren2026 J. Mater. Chem. A SI) — 표 캡션이 표 **아래**에 붙는 양식이라 표 11 장 중 10 장이
#   빠지거나 엉뚱하게 잘렸다 (캡션 아래만 보니 본문이나 **다음 표 격자**가 들어왔다: tab_S8 = S8 캡션 + 본문 + S9 격자).
#   로컬 6 편 실측: 표 바로 위 (≤ 20 pt) 에 붙은 캡션은 warren SI 만 8 개 (간격 15.1–15.2 pt) · 나머지는 바로 아래 (5–34 pt)
#   또는 앞 표와 38 pt 이상 떨어져 있었다. 그래서 **문서 단위 다수결**로 양식을 정하고, 아래 캡션 문서만 위를 본다.
TABLE_ADJ_GAP = 20.0                            # pt — 표 끝 ↔ 캡션 끝 간격이 이 안이면 '붙어 있다'


def table_caption_below(pages, gap=TABLE_ADJ_GAP):
    """문서 하나의 표 캡션이 표 **아래**에 붙는 양식인가 (다수결) → (caption_below, n_above, n_below).

    pages = [(caps, tabs), …] — caps 는 [(block, is_caption 결과), …] · tabs 는 그 쪽의 표 bbox 목록
    (extract 첫 바퀴의 값 그대로 · PDF 없이 시험할 수 있다). 표 캡션마다 같은 단 (가로 겹침 > 0.30) 의 표가
    캡션 바로 **위**에 붙어 있으면 n_above, 바로 **아래**에 붙어 있으면 n_below 를 센다.
    n_above ≥ 2 이고 n_below 보다 많을 때만 True — 아니면 종전 (캡션 아래) 그대로다.

    ⛔ 못 하는 것: 한 PDF 안에서 양식이 섞이면 (본문 표는 위 캡션 · 부록 표는 아래 캡션) 다수 쪽 하나로 간다 ·
      표 검출이 안 된 쪽 (표 0 개) 은 세지 않는다 · 표 캡션이 하나뿐인 문서는 늘 종전대로 간다.
    """
    n_above = n_below = 0
    for caps, tabs in pages:
        for b, h in caps:
            if not (h and h[0] == "table"):
                continue
            x0, y0, x1, y1 = b[:4]
            band = [t for t in tabs if band_overlap((x0, x1), (t[0], t[2])) > 0.30]
            if any(-2.0 <= y0 - t[3] <= gap for t in band):
                n_above += 1
            if any(-2.0 <= t[1] - y1 <= gap for t in band):
                n_below += 1
    return (n_above >= 2 and n_above > n_below), n_above, n_below


def _owned_by_caption_below(t, blocks, gap=2 * TABLE_ADJ_GAP):
    """표 t 바로 아래 (gap 안 · 같은 단) 에 **표 캡션**이 붙어 있으면 True — 아래 캡션 문서에서 그 표는 그 캡션의 몫이다."""
    x0, _y0, x1, y1 = t[:4]
    for b in blocks:
        h = is_caption(b[4])
        if h and h[0] == "table" and -2.0 <= b[1] - y1 <= gap \
                and band_overlap((x0, x1), (b[0], b[2])) > 0.30:
            return True
    return False


def table_rect_above(page, cap, tables, start_y=-1e9, margin=5.0):
    """아래 캡션 문서 (table_caption_below 가 True) 의 표 영역 — 캡션 **위**의 표들 합집합 + 캡션.

    start_y = 같은 쪽 같은 단에서 이 캡션 위에 있는 **다른 캡션의 아래 끝** — 그 위는 앞 표의 몫이라 끊는다
    (warren SI p18: S8 · S9 두 표가 한 쪽에 있다). table_rect 의 stop_y 를 위아래로 뒤집은 것이다.
    ⛔ 못 하는 것: 표가 앞 쪽에서 시작해 이 쪽으로 이어지면 이 쪽 조각만 잡는다 (두 쪽 이어붙이기는 손 크롭) ·
      표 검출이 안 되면 None (그때 region_for 가 캡션 위 영역으로 떨어진다).
    """
    x0, y0, x1, y1 = cap[:4]
    hit = [fitz.Rect(t) for t in tables]
    hit = [t for t in hit if t.y1 <= y0 + 2 and t.y0 >= start_y - 2
           and band_overlap((x0, x1), (t.x0, t.x1)) > 0.30]
    if not hit:
        return None
    u = fitz.Rect(hit[0])
    for t in hit[1:]:
        u |= t
    u |= fitz.Rect(x0, y0, x1, y1)              # 캡션까지 넣는다 (table_rect 와 같다)
    return (fitz.Rect(u.x0 - margin, u.y0 - margin,
                      u.x1 + margin, u.y1 + margin) & page.rect)


LABEL_ROW_GAP = 12.0      # pt — 낱말 수 산문 꼴 블록 바로 위 (아래) 에서 그래픽이 이 안에 끝나면 (시작하면) 그림 안 글
HEAD_LABEL_GAP = 6.0      # pt — 머리글 띠 블록 바로 아래 (위) 에서 이 안에 그래픽이 시작하면 (끝나면) 그 그림의 패널 기호
SUBCAP_MAX_H = 30.0       # pt — 패널 소제목 · 범례 줄로 볼 블록 높이 상한 (두세 줄 · deklerk2018 '(c) Activation energies …' 두 줄 22 pt)
SUBCAP_CAP_GAP = 16.0     # pt — ④ 소제목 줄과 **캡션** 사이 허용 (그래픽 쪽은 LABEL_ROW_GAP 그대로) · deklerk2018 SI 4 · 5 실측 12.4 pt (12-08 lab)
ON_FIG_FRAC = 0.8         # 블록 낱말 중 이 비율 이상이 이미지 (또는 그림 틀) 안이면 그림 위 글
ON_FIG_PAD = 3.0          # pt — 그림 위 글 블록은 바탕 (이미지 · 그림 틀) 하나를 사방 이만큼 넓힌 안에 통째로 들어야 한다
SCAN_IMG = 0.6            # 쪽 넓이의 이만큼 넘는 이미지가 있으면 스캔 쪽 (OCR 글 층)
SCAN_WORDY = 0.35         # 스캔 쪽에서 낱말 꼴 비율이 이보다 낮은 낱말 수 산문 꼴 블록 = OCR 눈금 · 범례 줄 ('0.825V 0.76V …' 0 · 본문 ≈ 0.7)


def _wordy(t):
    """낱말 꼴 토큰 비율 — 글자가 3 개 이상이고 그 토큰의 70 % 이상이 글자인 것 ('interlayer' · 'Li6PS5Cl' · '(mAh' ○ /
    '0.3' · 'µm' · 'cm–2' · 'of' ×). 본문 문단은 0.5 를 크게 넘고 (짧은 기능어 of · in · a 를 빼도), 눈금 · 스케일 막대 ·
    패널 제목 줄은 숫자 · 단위가 대부분이라 낮다 (실측: ko2025 '0.3 µm 0.5 µm …' 0.00 · 'Ag = 200 nm Li-Ag alloy …' 0.07)."""
    toks = (t or "").split()
    if not toks:
        return 0.0
    n = 0
    for w in toks:
        core = w.strip(".,;:()[]{}|")
        a = sum(ch.isalpha() for ch in core)
        n += a >= 3 and a >= 0.7 * len(core)
    return n / len(toks)


def _figure_text(blocks, gfx, pr, up=True, tables=(), gk=None, words=None, scan=False):
    """그림 **안**에 있는 글 블록 → {bbox 튜플} (경계로 쓰지 않을 것 · 크롭에는 그림 안 라벨로 넣는다).

    ⛔⛔ 2026-12-08 (lab 렌더 30 장 · `litdb/_curation/crop_gaps_pages_2026_12_08/`) — 아래 ①② 를 다 피한 그림 안 글 셋이
      경계가 되어 '영역 없음' (또는 캡션 아래 빈칸을 잘라 '그래픽 없음 · 거의 백지') 이 났다 — 셋 다 글 꼴은 산문 (_wordy ≥ 0.5):
      ③ **그림 위 글**: 이미지 위에 얹힌 라벨 ('Current collector 20 µm' · 글머리 '• ρgh: Gravitational forces' · kim2026 SI 12 · 13) ·
         벡터 틀 상자 안 글머리 목록 (schreiner2020 Fig. 1 모듈 상자) → 블록 낱말의 ON_FIG_FRAC 이상이 이미지 안이거나
         **다른 그래픽을 품은** 벡터 틀 안이면 (gk · words 를 줄 때만 · 쪽만 한 이미지는 빼고 — 스캔 쪽은 다 그 안이다).
         바탕 하나에 안 담기는 블록은 낱말을 품은 바탕이 둘 이상이고 그 합이 블록을 품으면 된다 (나란한 두 패널의 같은 높이 라벨이
         한 블록 — 12-08 lab kim2026 SI 13 이 그 꼴로 경계에 남았다).
      ④ **패널 소제목 · 범례 줄**: '(a) Bootstrap ensemble (b) Dropout ensemble …' · 'Through Pores (96%) Dead-end Pores (4%)'
         (aqib2026 SI 8 · kurniawan2025 Fig. 3 · nguyen2020 Fig. 5 · deklerk2018 SI 4 · 5) → 낮은 블록 (≤ SUBCAP_MAX_H) 이 같은 단
         그래픽 바로 아래 (LABEL_ROW_GAP 안) 이고 바로 밑에 다른 그래픽 (LABEL_ROW_GAP 안) 이나 캡션 (SUBCAP_CAP_GAP 안) 이 붙어
         있으면 (위 · 아래 뒤집은 꼴도) — 캡션 쪽 틈은 deklerk2018 SI 4 · 5 실측 12.4 pt 라 12 에서 16 으로 넓혔다 (12-08 lab).
      ⑤ **스캔 쪽 OCR 눈금 · 범례**: 쪽만 한 이미지 (scan) 위의 OCR 글 'I I I I I . . . . "~ 500 500 700 900 300' · '0.825V 0.76V …'
         (patil1987 · storakers1997) — 그래픽이 쪽 이미지 하나라 ① 의 기하 근거가 없다 → 낱말 꼴 비율 < SCAN_WORDY 면 그림 안 글.

    ⛔⛔ 2026-12-01 (lu2024 *Nature* Fig. 2 · 위 패널 a · b 잘림 — 같은 꼴을 inbox 의 Nature 계열 PDF 둘에서 재현:
      ko2025 *Nat. Commun.* p6 Fig. 3 · sandoval2025 *Nat. Mater.* p3 · p6 · 큐레이터 손 크롭 `recrop` 이 있는 그 그림들):
      is_prose 는 '낱말 8 개 · 45 자 이상' 이거나 '쪽 위 · 아래 9 % 띠' 면 경계로 봤다. 그림 안의 두 가지가 거기 걸렸다 —
      ① **라벨 줄**: 스케일 막대 · 눈금 · 패널 제목이 한 블록으로 묶여 낱말 수를 넘는다 (ko2025 '0.3 µm 0.5 µm 1 µm …' 17 낱말)
         → _up_limit 이 그림 한가운데서 멈춰 아래 패널 e 만 잘렸다 (y 312–387 · 큐레이터 45–387).
      ② **머리글 띠의 패널 기호**: 쪽 맨 위 그림의 'a' · 'Pristine' · 패널 제목 줄이 러닝헤드로 읽혀 기호가 잘렸다
         (sandoval p3 · p6 · ko2025 p6 · p9 · 큐레이터가 y0 를 손으로 올림).
    무엇을 그림 안 글로 보나 (둘 다 **글 꼴 + 기하** 를 같이 본다 — 하나만으로는 표 · 소속 · 제목 줄을 잘못 뺀다):
      ① 낱말 수 산문 꼴 (≥ 8 · ≥ 45 자) 인데 _wordy < 0.5 이고, 같은 단 그래픽이 블록과 세로로 겹치거나
         up 이면 바로 위 · 아래 영역이면 바로 아래 LABEL_ROW_GAP 안에서 이어진다 (그림이 그 줄 너머로 계속된다).
         좁고 긴 블록 (폭 ≤ 16 pt · 높이 ≥ 폭 × 3) 은 **누운 축 제목** — 글자마다 갈려 뽑혀 낱말 수를 넘는다
         (ko2025 p5 Fig. 2 '). b r a ( y ti s n e t n I' 가 경계가 되어 '영역 없음' · 큐레이터 손 크롭) — 옆 30 pt 안 그래픽이
         그 높이의 절반 이상 겹치면 그림 안 글이다.
      ② 머리글 띠 블록인데 그보다 바깥 (위 띠면 위 · 아래 띠면 아래) 에 다른 글이 있고 (= 러닝헤드가 아니다),
         옆 40 pt 안 그래픽이 블록과 세로로 겹치며 띠 밖까지 이어지거나 HEAD_LABEL_GAP 안에서 바로 이어진다.
      쪽 넓이 절반 이상인 그래픽 (스캔본의 쪽 그림 · 쪽 테두리) 은 기하 근거로 안 쓴다 · 캡션은 (merge_caption 으로 이어 붙인
      꼬리 조각까지) 늘 경계 · 표 검출 영역 (tables) 안의 글은 늘 경계 (줄무늬 음영 표가 ① 에 걸리지 않게).
    ⛔ 못 하는 것: 글 꼴이 문장처럼 보이는 그림 안 범례 (_wordy ≥ 0.5 · 예 'Allegro MACE NequIP PET …') 는 여전히 경계다 ·
      그래픽과 떨어진 (12 pt 넘게) 라벨 줄 · 맨 바깥 줄인 패널 기호 (그 위에 러닝헤드가 없는 쪽) 도 그렇다.
    """
    z = 0.09 * pr.height
    big = 0.5 * pr.get_area()
    g = [fitz.Rect(r) for r in gfx if fitz.Rect(r).get_area() < big]
    tabs = [fitz.Rect(t) for t in tables or ()]
    # 캡션 (이어 붙인 꼬리까지 · merge_caption) 안의 글도 늘 경계 — 아래첨자 · 위첨자에서 갈린 캡션 꼬리
    #   ('g = 0.067), and (d) high-conductivity SE (κel' · chatterjee2025 SI p10 Fig. S4) 가 숫자 · 기호뿐이라 ① 에 걸렸다 (inbox 대조).
    capregs = [merge_caption(blocks, c)[0] for c in blocks if is_caption(c[4])]
    # ③ 그림 위 글의 바탕 — 쪽만 하지 않은 이미지 · 다른 그래픽을 통째로 품은 벡터 틀 (같은 사각형의 칠 · 획 겹침은 품은 것으로 안 본다)
    imgs = [fitz.Rect(r) for k, r in (gk or ()) if k == "img" and fitz.Rect(r).get_area() < big]
    draws = [fitz.Rect(r) for k, r in (gk or ()) if k == "draw" and fitz.Rect(r).get_area() < big]
    frames = [d for d in draws if any(d.contains(o) and o.get_area() < 0.9 * d.get_area() for o in imgs + draws)]
    bases = imgs + frames
    wpts = [fitz.Point((w.x0 + w.x1) / 2, (w.y0 + w.y1) / 2) for w in (words or ())]

    def _near(b, rs, above, gap=LABEL_ROW_GAP):
        return any(band_overlap((b[0], b[2]), (r.x0, r.x1)) > 0.2
                   and (-0.5 <= b[1] - r.y1 <= gap if above else -0.5 <= r.y0 - b[3] <= gap) for r in rs)

    def _band_outer(b):
        """머리글 · 꼬리글 띠 (쪽 위 · 아래 z) 블록이면 (띠 안인가, 그보다 바깥에 다른 글이 있는가) — ② · ③ 이 같이 쓴다."""
        top, bot = b[3] <= pr.y0 + z, b[1] >= pr.y1 - z
        if top:
            return True, top, any(c is not b and c[3] <= b[1] + 0.5 and band_overlap((b[0], b[2]), (c[0], c[2])) > 0
                                  for c in blocks)
        if bot:
            return True, top, any(c is not b and c[1] >= b[3] - 0.5 and band_overlap((b[0], b[2]), (c[0], c[2])) > 0
                                  for c in blocks)
        return False, False, False
    out = set()
    for b in blocks:
        t = " ".join((b[4] or "").split())
        if not t or is_caption(t):
            continue
        br = fitz.Rect(b[:4])
        if any((br & tb).get_area() > 0.5 * max(br.get_area(), 1e-6) for tb in tabs + capregs):
            continue
        if bases and wpts:                     # ③ 그림 위 글 (2026-12-08)
            # 블록이 바탕 하나 안 (± ON_FIG_PAD) 에 들고 낱말 중심의 ON_FIG_FRAC 이상이 바탕 안이어야 한다 · 띠의 맨 바깥 줄
            #   (러닝헤드 · 쪽번호) 은 안 된다 — 배치 사각형이 러닝헤드 높이까지 올라온 잘린 이미지 (lu_longrh 시험 꼴) 가 그 줄을 덮는다.
            inb = [pt for pt in wpts if br.contains(pt)]
            host = [r for r in bases if fitz.Rect(r.x0 - ON_FIG_PAD, r.y0 - ON_FIG_PAD,
                                                   r.x1 + ON_FIG_PAD, r.y1 + ON_FIG_PAD).contains(br)]
            if not host and inb:
                # 바탕 둘 이상에 걸친 한 블록 (나란한 패널의 같은 높이 라벨이 한 줄로 묶임 · 12-08 lab kim2026 SI 13
                #   'Current collector 20 μm Current collector 20 μm') — 낱말 중심을 품은 바탕이 둘 이상이고 그 합 (± ON_FIG_PAD) 이
                #   블록을 통째로 품으면 그 바탕들이 host 다 (낱말 비율 조건은 아래 그대로).
                hs = [r for r in bases if any(r.contains(pt) for pt in inb)]
                if len(hs) >= 2:
                    hu = fitz.Rect(hs[0])
                    for r in hs[1:]:
                        hu |= r
                    if fitz.Rect(hu.x0 - ON_FIG_PAD, hu.y0 - ON_FIG_PAD, hu.x1 + ON_FIG_PAD, hu.y1 + ON_FIG_PAD).contains(br):
                        host = hs
            inband, _top, outer = _band_outer(b)
            if (inb and host and (outer or not inband)
                    and sum(1 for pt in inb if any(r.contains(pt) for r in host)) >= ON_FIG_FRAC * len(inb)):
                out.add(tuple(b[:4]))
                continue
        if br.height <= SUBCAP_MAX_H:          # ④ 패널 소제목 · 범례 줄 (2026-12-08) — 그래픽 바로 아래 + 바로 밑 캡션 · 그래픽 (뒤집은 꼴도)
            ga, gb = _near(b, g, True), _near(b, g, False)
            if (ga and (gb or _near(b, capregs, False, SUBCAP_CAP_GAP))) or (gb and _near(b, capregs, True, SUBCAP_CAP_GAP)):
                out.add(tuple(b[:4]))
                continue
        if len(t.split()) >= 8 and len(t) >= 45:
            if _wordy(t) >= 0.5:
                continue
            if scan and _wordy(t) < SCAN_WORDY:   # ⑤ 스캔 쪽 OCR 눈금 · 범례 (2026-12-08)
                out.add(tuple(b[:4]))
                continue
            tall = br.width <= 16 and br.height >= 3 * br.width   # 누운 축 제목 (글자마다 갈려 낱말 수를 넘는다 · ko2025 p5)
            for r in g:
                if tall:
                    if (r.x0 - b[2] <= 30 and b[0] - r.x1 <= 30
                            and min(r.y1, b[3]) - max(r.y0, b[1]) >= 0.5 * br.height):
                        out.add(tuple(b[:4]))
                        break
                    continue
                if band_overlap((b[0], b[2]), (r.x0, r.x1)) <= 0.2:
                    continue
                if (r.y0 < b[3] - 0.5 and r.y1 > b[1] + 0.5) or \
                        (0 <= b[1] - r.y1 <= LABEL_ROW_GAP if up else 0 <= r.y0 - b[3] <= LABEL_ROW_GAP):
                    out.add(tuple(b[:4]))
                    break
            continue
        inband, top, outer = _band_outer(b)
        if not inband:
            continue
        bot = not top
        if not outer:
            continue
        for r in g:
            if r.x0 > b[2] + 40 or r.x1 < b[0] - 40:
                continue
            vov = r.y0 < b[3] - 0.5 and r.y1 > b[1] + 0.5
            if top and ((vov and r.y1 > pr.y0 + z + 2) or 0 <= r.y0 - b[3] <= HEAD_LABEL_GAP):
                out.add(tuple(b[:4]))
                break
            if bot and ((vov and r.y0 < pr.y1 - z - 2) or 0 <= b[1] - r.y1 <= HEAD_LABEL_GAP):
                out.add(tuple(b[:4]))
                break
    return out


def is_prose(b, pr=None, fig=None):
    """이 블록이 **경계로 쓸 수 있는가** (본문 문단 · 다른 캡션 · 머리글/꼬리글).

    ⚠ 왜 (2026-08-06 실측, son2025·rao2011): 그림 **안**의 축 라벨·범례·눈금도 텍스트
      블록으로 추출된다. 그걸 경계로 삼으면 캡션 바로 위 2~11 pt 만 남아 그림이 통째로
      버려진다("영역 없음"). son2025 는 본문 5장 전부, rao2011 은 Fig 1 이 이렇게 날아갔다.
        son2025 p3: 캡션 (40,532,…) 바로 위 = "Energy (eV)" (162,517,197,526) → 높이 2 pt
        rao2011 p2: 캡션 (306,726,…) 바로 위 = "20 40 60 80 100 -2000" → 높이 11 pt
      산문은 낱말이 많다 — 축 라벨·범례는 짧다. 다른 그림의 캡션은 낱말 수와 무관하게
      진짜 경계이므로 그대로 인정한다.
    fig = `_figure_text` 결과 (2026-12-01) — 거기 든 블록 (그림 안 라벨 줄 · 머리글 띠의 패널 기호) 은 경계가 아니다.
      None 이면 종전과 똑같다 (PDF 없는 시험 · _beside_rect 는 이걸 안 넘긴다).
    """
    t = " ".join((b[4] or "").split())
    if bool(is_caption(t)):
        return True
    if fig and tuple(b[:4]) in fig:
        return False
    if len(t.split()) >= 8 and len(t) >= 45:
        return True
    # 학술지 머리글("Journal of the American Chemical Society")·쪽번호는 짧지만 진짜 경계다.
    #   안 넣으면 크롭 맨 위에 러닝헤드가 딸려 들어온다 (2026-08-06 kraft2017 실측).
    if pr is not None:
        z = 0.09 * pr.height
        if b[3] <= pr.y0 + z or b[1] >= pr.y1 - z:
            return True
    return False


def _up_bound(cap, blocks, pr, fig=None):
    """캡션 **위** 영역의 위쪽 경계 → (y, 그 경계를 만든 블록 or None = 쪽 위 24 pt). `--why` 가 '어디서 멈췄나' 를 찍는다."""
    x0, y0, x1, y1 = cap[:4]
    band = (x0, x1)
    lim, who = pr.y0 + 24, None
    for b in blocks:
        if b[3] <= y0 + 1 and band_overlap(band, (b[0], b[2])) > 0.45 and is_prose(b, pr, fig):
            yb = b[3]
            if is_caption(b[4]):
                yb = max(yb, min(_caption_tail_y1(blocks, b), y0 + 1))
            if yb > lim:
                lim, who = yb, b
    return lim, who


def _up_limit(cap, blocks, pr, fig=None):
    """캡션 **위** 영역의 위쪽 경계 y — 같은 단에서 가장 가까운 경계 블록(산문·캡션·머리글)의 아래 끝.

    PDF 없이 시험할 수 있게 `_side_rect` 에서 떼어냈다 (blocks 는 `text_blocks` 형식 튜플,
    pr 은 쪽 사각형). fig = `_figure_text` (그림 안 글은 경계가 아니다 · 2026-12-01 · None 이면 종전과 같다).
    """
    return _up_bound(cap, blocks, pr, fig)[0]


def _caption_tail_y1(blocks, cap):
    """위 그림 캡션 블록의 **이어진 한 줄짜리 블록들**까지 포함한 아래 끝 y.

    ⚠ 2026-09-24 (schlautmann2023 SI S2·S5·S7·S9 실측): 캡션이 **줄마다 다른 블록**이면 짧은 마지막
      줄("3.4 µm.")이 is_prose 를 못 넘어 경계에서 빠지고, 크롭 맨 위에 딸려 들어왔다.
    ⛔ merge_caption(14 pt 안이면 무엇이든)을 쓰면 **안 된다** — 첫 수정이 그랬다가 캡션 뒤 본문 문단과
      다음 그림의 패널 라벨 "(a) (b)" 까지 삼켜 Fig. 8 머리를 잘랐다 (79b422f7 임피던스 논문 p12 실측,
      --selftest 음성 검사).  쪼개진 캡션의 이음줄만 받는다: **한 줄짜리** · 캡션과 **왼쪽 끝이 맞음**
      (±3 pt) · 간격 ≤ 한 줄 높이 · 캡션이 아님.  가운데 정렬 캡션의 꼬리는 못 잡는다 (예전 동작 그대로).
    """
    txt = (cap[4] or "").strip()
    lh = (cap[3] - cap[1]) / max(1, txt.count("\n") + 1)       # 캡션 한 줄 높이
    y1 = cap[3]
    for c in sorted(blocks, key=lambda c: (c[1], c[0])):
        if c[1] < y1 - 0.5:
            continue
        if band_overlap((cap[0], cap[2]), (c[0], c[2])) < 0.5:
            continue                                            # 다른 단
        ct = (c[4] or "").strip()
        if (c[1] - y1 > lh or is_caption(ct) or "\n" in ct
                or c[3] - c[1] > 1.5 * lh or abs(c[0] - cap[0]) > 3):
            break
        y1 = c[3]
    return y1


def _down_bound(cap, blocks, pr, fig=None):
    """캡션 **아래** 영역의 아래쪽 경계 → (y, 그 경계를 만든 블록 or None = 쪽 아래 24 pt). _up_bound 의 거울."""
    x0, y0, x1, y1 = cap[:4]
    lim, who = pr.y1 - 24, None
    for b in blocks:
        if b[1] >= y1 - 1 and band_overlap((x0, x1), (b[0], b[2])) > 0.45 and is_prose(b, pr, fig):
            if b[1] < lim:
                lim, who = b[1], b
    return lim, who


WIDEN_GAP = 24.0          # pt — 캡션 단 그림과 옆 단 그래픽 사이가 이 안이면 한 그림으로 잇는다 (단 사이 여백 ≈ 10–20 pt)


def _widen_across(u, rect, gfx, blocks, pr, cap, fig=None, margin=6.0, gap=WIDEN_GAP):
    """캡션 단 밖으로 이어진 그림 (쪽 폭 그림 + **한 단 캡션** · Nature 꼴) → (넓힌 u, 넣은 그래픽 [(kind, rect)], 사유).

    ⛔⛔ 2026-12-01 (lu2024 *Nature* · 크롭 4 장이 다 x 34–326 · 366 · 346 · 426 에서 잘림 — sandoval2025 *Nat. Mater.* p5 Fig. 3
      에서 같은 꼴 재현: 큐레이터 '왼쪽 단만 잘림 · b · c · d 패널 빠짐'): Nature 계열은 그림이 쪽 폭인데 캡션은 **왼쪽 단**에만 있고
      오른쪽 단은 캡션 높이부터 본문이다. `_side_rect` 는 캡션 단 (가로 띠) 과 겹치는 그래픽만 모아서 오른쪽 절반을 버렸다.
    무엇을 더하나: 세로로 절반 이상이 캡션 단의 위 · 아래 경계 (rect 의 y 범위) 안에 있고, 지금 그림과 세로로 겹치며 가로로
      gap 안에 이어진 그래픽 (사슬로 이어 간다 · 쪽 넓이 절반 이상인 그래픽은 뺀다).
    ⛔ 막는 것 (하나라도 걸리면 **넓히지 않는다** — 종전 크롭 그대로):
      ① 늘어날 크롭 띠 (새 가로 범위 − 옛 가로 범위 × 크롭 세로 범위) 에 **본문 문단 · 다른 캡션**이 걸린다
         (낱말 수 산문 꼴 · 캡션 · 그림 안 글 (fig) 은 빼고 — 짧은 패널 기호 · 라벨은 막지 않는다)
      ② 넣을 그래픽이 **다른 캡션의 영역** (그 캡션 단에서 위 · 아래 경계까지 · `_up_bound` · `_down_bound`) 안에 있다 —
         그 그래픽은 그 캡션의 그림이다. 바로 밑 캡션 (옆 단 그림 + 제 캡션) 도, 멀리 있는 캡션의 긴 그림 꼭대기 조각도 같은 길로 잡는다
         (kasemchainan2019 p3: Fig. 3 이 왼쪽 단 Fig. 2 의 윗부분을 물었다 · 그 캡션은 400 pt 아래 · inbox 대조에서 나옴)
    쪽 가장자리 (3 pt 안) 에 닿는 그래픽 · 머리글 · 꼬리글 띠 (쪽 위 · 아래 9 %) 안에만 있는 그래픽은 넣지 않는다 — Cell Press 계열
      쪽 끝 탭 · 머리 로고 (kazyak2020 · kotakadi2025 · wang2019 · shi2026 실측: 크롭이 x 0 · 603 까지 · 로고까지 번졌다).
    사유: None = 넓힐 것 없음 · '넓힘 …' · '막힘: …' (`--why` 가 찍는다).
    ⛔ 못 하는 것: 옆 단 그래픽이 캡션 단 경계보다 위로 올라간 부분은 그 경계에서 자른다 (캡션 단 기준 세로 범위) ·
      다른 쪽에 캡션이 있는 옆 단 그림 (①② 다 못 봄) 은 잘못 붙일 수 있다 · 옆 단이 그래픽 없이 글만 있는 그림 부분은 못 넣는다 ·
      쪽 끝까지 번진 (블리드) 옆 단 그림 조각은 못 넣는다 · 쪽 폭 캡션 아래 한 단 캡션이 섞인 쪽은 ② 가 보수적으로 막는다 (넓히지 않는다).
    """
    lo, hi = rect.y0, rect.y1
    big = 0.5 * pr.get_area()
    pool = [(k, fitz.Rect(r)) for k, r in gfx
            if fitz.Rect(r).get_area() < big and r.height > 0
            and min(r.y1, hi) - max(r.y0, lo) >= 0.5 * r.height
            and r.x0 > pr.x0 + 3 and r.x1 < pr.x1 - 3            # 쪽 끝 탭 · 블리드는 뺀다
            and r.y1 > pr.y0 + 0.09 * pr.height and r.y0 < pr.y1 - 0.09 * pr.height]   # 머리글 · 꼬리글 띠 안에만 있는 로고 · 괘선도
    bx0, bx1 = min(rect.x0, u.x0), max(rect.x1, u.x1)     # 종전 크롭의 가로 범위 (그 안 그래픽은 이미 hit 이다)
    pool = [(k, r) for k, r in pool if not (r.x0 >= bx0 - 0.5 and r.x1 <= bx1 + 0.5)]
    w, added, used = fitz.Rect(u), [], set()
    grown = True
    while grown:                                       # 사슬 — 옆 단에서 아래 · 위 패널로도 이어 간다
        grown = False
        for i, (k, r) in enumerate(pool):
            if i in used or r.y1 < w.y0 or r.y0 > w.y1 or r.x0 > w.x1 + gap or r.x1 < w.x0 - gap:
                continue                               # 세로로 안 겹치거나 가로로 떨어져 있다
            w |= r
            added.append((k, r))
            used.add(i)
            grown = True
    if not added:
        return u, [], None
    w = fitz.Rect(w.x0, max(w.y0, lo), w.x1, min(w.y1, hi))
    Y0, Y1 = max(w.y0 - margin, lo), min(w.y1 + margin, hi)
    ox0, ox1 = min(rect.x0, u.x0) - margin, max(rect.x1, u.x1) + margin
    nx0, nx1 = min(rect.x0, w.x0) - margin, max(rect.x1, w.x1) + margin
    strips = ([fitz.Rect(nx0, Y0, ox0, Y1)] if nx0 < ox0 - 0.5 else []) + \
             ([fitz.Rect(ox1, Y0, nx1, Y1)] if nx1 > ox1 + 0.5 else [])
    for b in blocks:
        if tuple(b[:4]) == tuple(cap[:4]) or (fig and tuple(b[:4]) in fig):
            continue
        t = " ".join((b[4] or "").split())
        capb = bool(is_caption(t))
        if not (capb or (len(t.split()) >= 8 and len(t) >= 45)):
            continue
        br = fitz.Rect(b[:4])
        for s in strips:
            if br.intersects(s):
                ov = br & s
                if ov.height > min(4.0, 0.3 * br.height) and ov.width > 3.0:   # 좁은 띠라도 문단을 조금이라도 물면 막는다
                    return u, [], f"막힘: 늘어날 띠에 {'캡션' if capb else '본문'} {t[:40]!r}"
        if capb:
            ulim = _up_bound(b, blocks, pr, fig)[0]     # ② 그 캡션의 영역 (그 단에서 위 · 아래 경계까지)
            dlim = _down_bound(b, blocks, pr, fig)[0]
            for _k, r in added:
                cy = (r.y0 + r.y1) / 2
                if band_overlap((br.x0, br.x1), (r.x0, r.x1)) > 0.5 and (ulim <= cy <= br.y0 or br.y1 <= cy <= dlim):
                    return u, [], f"막힘: 넓힐 그래픽이 다른 캡션의 영역 안 {t[:40]!r}"
    return w, added, f"넓힘 x {u.x0:.0f}–{u.x1:.0f} → {w.x0:.0f}–{w.x1:.0f} (옆 단 그래픽 {len(added)})"


def _band_reach(blocks, w, pr, cap, up, fig):
    """머리글 · 꼬리글 띠 (쪽 위 · 아래 9 %) 의 **짧은 경계 블록** 중 그림 그래픽 합 w 가 닿은 것 → {bbox} (그림 안 글로 돌린다).

    ⛔⛔ 2026-12-01 저녁 (lu2024 *Nature* 재크롭 · 사용자 랩 기계 `--why --why_key f1 · f2 · f4`): 러닝헤드가 **없는** 쪽
      (그림이 쪽 위 여백에서 바로 시작) 에서 패널 제목 · 기호 · 눈금 ('Vehicular mechanism a b c Structural mechanism' ·
      '100' · 'a b' · 'MBO') 이 **맨 바깥 줄**이라 `_figure_text` ② (그보다 바깥에 다른 글이 있어야 한다) 를 못 넘어
      러닝헤드로 남았다 → 경계 y 65 · 68 · 59 에서 잘려 위 10–20 pt (패널 기호 · 맨 윗줄) 가 빠졌다. 그때 캡션 위 그래픽 합은
      이미 y 61 · 60 · 50 까지 올라와 있었다.
    무엇을 돌리나: 띠 안 · 캡션의 그림 쪽 · 캡션 · 낱말 수 산문 꼴 (≥ 8 낱말 · 본문 첫 줄일 수 있다) 이 아닌 블록 중
      w 와 가로로 겹치거나 WIDEN_GAP (24 pt) 안에 붙어 있고 (패널 기호 'a' 는 축 틀 **왼쪽**에 붙는다 · lu2024 f2 꼴)
      w 가 그 블록의 세로 범위까지 들어온 것 (위 띠: w.y0 < 블록 아래 끝 · 아래 띠: w.y1 > 블록 위 끝).
      진짜 러닝헤드는 그림이 그 **아래에서** 시작한다 (w.y0 ≥ 머리글 아래 끝) — 그대로 경계다.
    w 에는 쪽만 한 그래픽 (PAGE_GFX · 쪽 틀 · 배경 · 스캔 한 장) 을 안 넣는다 (`_side_rect` 가 거른다).
    ⛔ 못 하는 것: 그래픽 bbox 가 보이는 것보다 큰 (잘린 그림의 배치 사각형 · 쪽만 하지는 않은) 쪽에서는 러닝헤드도 닿은 것으로 본다 ·
      그래픽보다 위에 따로 떠 있는 띠 안 기호 (그래픽 합이 안 닿는다) 는 그대로 경계다.
    """
    z = 0.09 * pr.height
    out = set()
    for b in blocks:
        key = tuple(b[:4])
        if fig and key in fig:
            continue
        t = " ".join((b[4] or "").split())
        if not t or is_caption(t) or (len(t.split()) >= 8 and len(t) >= 45):
            continue
        if up:
            if not (b[3] <= pr.y0 + z and b[3] <= cap[1] + 1 and w.y0 < b[3] - 0.5):
                continue
        elif not (b[1] >= pr.y1 - z and b[1] >= cap[3] - 1 and w.y1 > b[1] + 0.5):
            continue
        if b[2] >= w.x0 - WIDEN_GAP and b[0] <= w.x1 + WIDEN_GAP:   # 가로로 겹치거나 바로 옆 (패널 기호는 축 틀 왼쪽에 붙는다)
            out.add(key)
    return out


TIGHT_GAP = 12.0          # pt — 그래픽 (+ 그림 안 글) 이 캡션 단 가장자리보다 이만큼 넘게 안쪽이면 그 쪽은 그림에 맞춰 자른다
PAGE_GFX = 0.9            # 쪽 넓이의 이만큼 넘는 그래픽 (쪽 틀 · 배경 · 스캔 한 장) 은 머리글 띠 닿음 판정 (`_band_reach`) 에 안 쓴다


def _tight_extent(page, u, blocks, pr, fig, ox0, ox1, y_lo, y_hi, gap=2.0):
    """tight 가로 범위 → Rect. u (그래픽 + 그림 안 글) 에 **종전 크롭에 보이던 그림 조각** 을 더한다 — 가로로 줄여도 안 잘리게.

    ⛔ 2026-12-01 밤 (tight 를 inbox 43 편에 dry 로 돌리고 옛 크롭에서 빠진 띠를 픽셀로 대조 · 바뀐 크롭 360 중 5 에 잉크):
      ① 가는 선 — `graphics` 가 1.5 pt 문턱으로 뺀 축 틀 · 눈금 · 표 괘선이 잘렸다 (becker2026 SI Fig. S9 오른쪽 축 틀 x 409 ·
         shen2026 SI Fig. S2 · S3 x 축 끝 · lee2020 SI Fig. S11 표 괘선 끝).
      ② 반 넘게 안 든 그림 안 글 — 누운 축 제목 'Coulombic efficiency' (wang2020 Fig. 2 · 크롭 안 49 %) 가 잘렸다.
    무엇을 더하나 (종전 가로 범위 ox0–ox1 를 넘지 않는다):
      ① 크롭 (세로 y_lo–y_hi · 가로 ox0–ox1) 에 걸치는 가는 선 중 지금 범위에 gap (2 pt) 안으로 닿는 것 (크롭으로 잘라서) —
         더 닿는 게 없을 때까지 (축 틀 아래 선 → 오른쪽 세로선 → 눈금). 그림에서 떨어진 쪽 세로줄 (Nature 꼴 x ≈ 36) 은 안 닿아서 안 든다
         (닿는 쪽 · 단 사이 줄이 들어도 종전 범위까지다 — 덜 줄일 뿐 더 넓히지 않는다).
      ② 경계가 아닌 글 (산문 · 캡션 · 머리글 띠 · 경계 블록이 아닌 것) 중 세로 범위에 걸치는 것 — 반 넘게 안 들어도.
    ⛔ 못 하는 것: 세로 범위는 안 바꾼다 (위 · 아래로 삐져나온 축 틀 선은 종전처럼 잘릴 수 있다) · 산문 꼴 (≥ 8 낱말) 그림 안 글 ·
      가는 선이 아닌 그래픽 중 `_side_rect` 의 겹침 문턱 (12 %) 을 못 넘은 것은 모른다.
    """
    # ⚠ 좌표로 넓힌다 — 두께 0 인 선의 Rect 는 비어 있어서 `|=` 가 무시한다 (그대로 두면 아무것도 안 더하고 루프가 안 끝난다)
    ex0, ey0, ex1, ey1 = u.x0, u.y0, u.x1, u.y1
    for b in blocks:
        if is_prose(b, pr, fig):
            continue
        bx0, by0, bx1, by1 = b[:4]
        if by1 > y_lo + 1 and by0 < y_hi - 1 and bx1 > ox0 and bx0 < ox1:
            ex0, ey0 = min(ex0, max(bx0, ox0)), min(ey0, max(by0, y_lo))
            ex1, ey1 = max(ex1, min(bx1, ox1)), max(ey1, min(by1, y_hi))
    # 종전 범위 밖으로 뻗은 선 (단 끝을 넘는 x 축 선) 도 버리지 않고 **잘라서** 넣는다 — 버리면 안쪽 토막까지 잘린다
    lines = [(max(r.x0, ox0), max(r.y0, y_lo), min(r.x1, ox1), min(r.y1, y_hi)) for r in _thin_lines(page)
             if r.y1 >= y_lo and r.y0 <= y_hi and r.x1 >= ox0 and r.x0 <= ox1]
    grow = True
    while grow:                                   # 끝남: 선마다 한 번 들면 (잘린 좌표라) 다시 조건을 못 맞춘다 · e 는 늘기만 한다
        grow = False
        for lx0, ly0, lx1, ly1 in lines:
            if (lx0 < ex0 or lx1 > ex1) and lx1 >= ex0 - gap and lx0 <= ex1 + gap and ly1 >= ey0 - gap and ly0 <= ey1 + gap:
                ex0, ey0, ex1, ey1 = min(ex0, lx0), min(ey0, ly0), max(ex1, lx1), max(ey1, ly1)
                grow = True
    return fitz.Rect(ex0, ey0, ex1, ey1)


def _side_rect(page, cap, blocks, up, margin=6.0, tables=(), diag=None, tight=False):
    """캡션 기준 위(up=True)/아래 영역 → (rect, 이미지수, 벡터수).

    세로 경계는 "같은 단(column)에서 가장 가까운 **본문 문단**" — 위에 다른 그림의
    캡션이 있으면 거기서 끊긴다. 그다음 그래픽 + 그림 안 텍스트로 실제 범위를 잡는다.
    2026-12-01: 그림 안 글 (라벨 줄 · 머리글 띠의 패널 기호 · `_figure_text`) 은 경계로 안 쓰고 크롭에 넣는다 ·
      캡션 단 밖으로 이어진 그림은 옆 단까지 넓힌다 (`_widen_across`). tables = 이 쪽의 표 검출 영역 (그 안 글은 늘 경계) ·
      diag = dict 를 주면 경계 · 그림 안 글 · 넓힘 사유를 채운다 (`--why`).
    2026-12-01 저녁 (lu2024 재크롭에 남은 결함 둘):
      · 머리글 띠의 짧은 블록에 그림 그래픽 합이 닿아 있으면 그림 안 글로 돌리고 경계 · 영역 · 그래픽을 **한 번 더** 잡는다 (`_band_reach`).
      · tight (그림 · 도식 · region_for 가 켠다) — 그래픽 + 그림 안 글 (+ 거기 붙은 가는 선 · `_tight_extent`) 이 캡션 단
        가장자리보다 TIGHT_GAP 넘게 안쪽이면 그 쪽은 그림에 맞춰 자른다. 종전엔 크롭이 늘 캡션 단 폭을 품어서
        Nature 꼴 (캡션 x 40 · 그림 x 101–108) 에서 빈 왼쪽 여백과 쪽 세로줄 (x ≈ 34–40) 이 딸려 왔다.
        종전보다 넓어지는 일은 없다 · 표 (글이 대부분 · 꺼 둔다) 는 종전 그대로.
    """
    x0, y0, x1, y1 = cap[:4]
    band, pr = (x0, x1), page.rect
    gk = graphics(page)
    scan = any(k == "img" and r.get_area() >= SCAN_IMG * pr.get_area() for k, r in gk)
    fig = _figure_text(blocks, [r for _k, r in gk], pr, up=up, tables=tables, gk=gk, words=_page_words(page), scan=scan)
    for again in (False, True):
        if up:
            lim, who = _up_bound(cap, blocks, pr, fig)
            rect = fitz.Rect(x0, lim + 2, x1, y0 - 2)
        else:
            lim, who = _down_bound(cap, blocks, pr, fig)
            rect = fitz.Rect(x0, y1 + 2, x1, lim - 2)
        if diag is not None:
            diag.update(lim=lim, by=who, widen=None, fig_all=fig,
                        fig=[b for b in blocks if tuple(b[:4]) in fig
                             and band_overlap(band, (b[0], b[2])) > 0.45
                             and ((b[3] <= y0 + 1) if up else (b[1] >= y1 - 1))])
        if rect.height < 36:
            return None, 0, 0
        # ⚠ 분모를 그래픽 넓이로만 잡으면 **스캔본**에서 무너진다 (2026-08-06 실측, Thornton 1998):
        #   스캔 PDF 는 쪽 전체가 이미지 1장이라, 그림 영역이 아무리 맞아도 "쪽 넓이의 12%"를
        #   못 넘으면 '그래픽 없음' 으로 버려진다 — 10장 중 7장이 그렇게 날아갔다.
        #   둘 중 **작은 쪽** 기준으로 본다: 큰 그래픽이 영역을 덮는 경우도 통과한다.
        hit = [(k, r) for k, r in gk if r.intersects(rect) and
               (r & rect).get_area() > 0.12 * min(r.get_area(), rect.get_area())]
        if not hit:
            break
        u = hit[0][1]
        for _k, r in hit[1:]:
            u |= r
        old_x = (min(rect.x0, u.x0), max(rect.x1, u.x1))
        w, added, note = _widen_across(u, rect, gk, blocks, pr, cap, fig, margin)
        if diag is not None:
            diag["widen"] = note
        # 닿음 판정은 **자르지 않은** 그래픽 합으로 (넓힘의 w 는 단 경계에서 잘려 있다) · 쪽만 한 그래픽 (쪽 틀 · 배경 · 스캔 한 장) 은
        #   빼고 — 그게 들면 띠의 모든 글이 닿는다 (alharbi2026 preprints.org 쪽 틀 0–595 × 0–842 → 쪽 번호 '3 of 34' 가 크롭에 들었다)
        g_all = fitz.Rect()
        for _k, r in hit + added:
            if r.get_area() < PAGE_GFX * pr.get_area():
                g_all |= r
        reach = set() if again or g_all.is_empty else _band_reach(blocks, g_all, pr, cap, up, fig)
        if not reach:
            break
        fig = fig | reach                              # 머리글 띠의 그림 글 → 경계 · 영역 · 그래픽을 다시 잡는다 (한 번만)
    if hit:
        hit, u = hit + added, w
        # 그림 안의 짧은 텍스트(축 라벨·범례)도 그림의 일부다 — 안 넣으면 잘려 나간다
        #   (넓힌 옆 단의 라벨은 넓힌 그래픽의 세로 범위 근처 것만 — 옆 단의 짧은 소제목이 딸려 오지 않게)
        rect_l = fitz.Rect(min(rect.x0, u.x0), rect.y0, max(rect.x1, u.x1), rect.y1)
        for b in blocks:
            if is_prose(b, pr, fig):
                continue
            br = fitz.Rect(b[:4])
            if not (br.intersects(rect_l) and (br & rect_l).get_area() > 0.5 * max(br.get_area(), 1e-6)):
                continue
            cx = (br.x0 + br.x1) / 2
            if (cx < old_x[0] or cx > old_x[1]) and not (
                    br.y1 >= w.y0 - LABEL_ROW_GAP and br.y0 <= w.y1 + LABEL_ROW_GAP):
                continue
            u |= br
        # 그래픽(+그림 안 라벨)에 **딱 맞춘다**. 예전엔 min/max 로 느슨한 후보 사각형과
        # 합쳤는데, 그러면 그림 위 빈 칸이 통째로 딸려 와 크롭이 반쯤 백지가 된다
        # (2026-08-06 kraft2017 fig_S1 실측: 위쪽 절반이 여백).
        y_lo = max(u.y0 - margin, (lim + 2) if up else (y1 + 2))
        y_hi = min(u.y1 + margin, (y0 - 2) if up else (lim - 2))
        # 가로: 종전엔 캡션 단 폭을 늘 품었다 (빈 여백 · 쪽 세로줄). tight 면 그림이 단 가장자리보다 TIGHT_GAP 넘게 안쪽인 쪽만
        #   그림 (그래픽 + 그림 안 글 + 거기 붙은 가는 선 · `_tight_extent`) 에 맞춘다 — 종전 범위 (ox0–ox1) 보다 넓어지지 않는다.
        ox0, ox1 = min(rect.x0, u.x0), max(rect.x1, u.x1)
        e = _tight_extent(page, u, blocks, pr, fig, ox0, ox1, y_lo, y_hi) if tight else u
        cx0 = e.x0 if tight and e.x0 - rect.x0 > TIGHT_GAP else ox0
        cx1 = e.x1 if tight and rect.x1 - e.x1 > TIGHT_GAP else ox1
        rect = fitz.Rect(cx0 - margin, y_lo, cx1 + margin, y_hi) & pr
    ks = [k for k, _r in hit]
    return (rect if rect.height >= 36 else None), ks.count("img"), ks.count("draw")


BESIDE_ENV_TOL = 6.0      # pt — 짧은 옆캡션: 씨앗 그래픽의 위 · 아래 끝이 캡션 위 · 아래 끝에서 이만큼 안 (캡션을 세로로 감싼다)
BESIDE_ENV_TALL = 1.2     # 짧은 옆캡션: 씨앗 그래픽 높이 ≥ 캡션 높이 × 이만큼 (roman2026 f2 106 / 64 = 1.66 · mazhnik2019 f1 ≈ 3)


def _beside_rect(page, cap, blocks, margin=6.0, max_cap_frac=0.35, min_tall=0.6):
    """**옆캡션** 배치 (Springer side caption) → (rect, 이미지수, 벡터수) 또는 (None, 0, 0).

    ⛔⛔ 2026-09-27 실측 (gao2026 p21·p24 · Fig. 13·15): 캡션이 왼쪽 **좁은 단**(x 51–162 · 폭 111 pt ·
      높이 143 pt)에 있고 그림은 그 **오른쪽**(x 184–544 · y 58–519)에 있다. 위·아래만 보는 `_side_rect` 는
      캡션 단 안에서만 그래픽을 찾으니 "그래픽 없음" 으로 버렸다 — 하필 그 리뷰의 ML 그림 두 장이었다.
    언제 보나: `region_for` 가 위·아래 둘 다 그래픽을 못 찾았을 때만. 그리고 캡션 모양이 옆캡션일 때만 —
      **폭 < 쪽 폭의 35 %** (두 단 조판의 보통 캡션 · 폭 240 pt 는 여기 안 온다). **높이 ≥ 폭 × 0.6** (좁고 긴 블록) 이면
      그대로 보고, 그보다 짧으면 (짧은 옆캡션 · 아래 12-08) 그림이 캡션을 세로로 감쌀 때만 받는다.
    무엇을 잡나: 캡션 옆 띠(오른쪽 먼저, 그다음 왼쪽)에서 **캡션과 세로로 겹치는 그래픽**을 씨앗으로,
      세로로 10 pt 안에 이어진 그래픽을 더한다. 캡션 단의 위·아래 **다른 캡션**이 세로 한계다
      (한 쪽에 옆캡션 그림이 둘일 때).
    ⛔ 막는 것: ① 잡은 영역이 **본문 문단과 겹치면** 그 옆은 버린다 ② 잡은 그래픽 바로 위·아래(40 pt 안)에
      **다른 캡션**이 있으면 그 캡션의 그림이다 — 가져오지 않는다 (캡션과 그림이 다른 쪽인 논문에서
      옆 단 그림을 엉뚱하게 붙이는 사고 방지).
    ⛔⛔ 2026-12-08 lab (roman2026 *Matter* f2 · f4 · f5 · mazhnik2019 *J. Appl. Phys.* f1): **짧은 옆캡션** — 그림 오른쪽 위에
      붙은 넓적한 캡션 (폭 115–155 pt · 높이 44–93 pt · 높이 < 폭 × 0.6) 이 모양 문턱에 걸려 여기 오지도 못했다.
      ⇒ 짧은 캡션은 **씨앗 그래픽 (캡션 높이 ± 10 pt 에 걸친 것들) 의 합이 캡션을 세로로 감쌀 때만** 받는다 (위 · 아래 끝이 캡션
      끝에서 BESIDE_ENV_TOL 안 · 높이가 캡션의 BESIDE_ENV_TALL 배 이상) — 옆 단 그림이 캡션보다 아래에서 시작하거나 높이가
      비슷하면 그대로 안 받는다. 받은 뒤의 막이 ① ② 는 같다 (옆 단 그림에 제 캡션이 40 pt 안에 붙어 있으면 ② 가 막는다).
    ⛔ 못 하는 것: 캡션이 그림 **아래·위이면서** 옆으로 비껴 있는 배치, 캡션과 그림이 다른 쪽인 배치 · 그림이 캡션보다 낮게
      시작하는 짧은 옆캡션 (캡션이 그림 아래쪽에 붙은 꼴).
    """
    x0, y0, x1, y1 = cap[:4]
    pr = page.rect
    w, h = x1 - x0, y1 - y0
    if w <= 0 or w >= max_cap_frac * pr.width:
        return None, 0, 0
    short = h < min_tall * w                            # 짧은 옆캡션 (12-08) — 씨앗이 캡션을 세로로 감쌀 때만
    lo, hi = pr.y0 + 0.05 * pr.height, pr.y1 - 0.05 * pr.height
    caps_other = []
    for b in blocks:
        if tuple(b[:4]) == tuple(cap[:4]) or not is_caption(b[4]):
            continue
        caps_other.append(fitz.Rect(b[:4]))
        if band_overlap((x0, x1), (b[0], b[2])) > 0.45:
            if b[3] <= y0 + 1:
                lo = max(lo, b[3])
            elif b[1] >= y1 - 1:
                hi = min(hi, b[1])
    for side in ("right", "left"):
        sx0, sx1 = (x1 + 4, pr.x1 - 12) if side == "right" else (pr.x0 + 12, x0 - 4)
        if sx1 - sx0 < 72:
            continue
        strip = fitz.Rect(sx0, lo, sx1, hi)
        hits = [(k, r) for k, r in graphics(page)
                if r.intersects(strip) and (r & strip).get_area() > 0.5 * max(r.get_area(), 1e-6)]
        taken = [i for i, (_k, r) in enumerate(hits) if r.y0 <= y1 + 10 and r.y1 >= y0 - 10]
        if not taken:
            continue
        if short:                                       # 씨앗 (캡션 높이에 걸친 그래픽들) 의 합이 캡션을 세로로 감싸야 한다
            sy0, sy1 = min(hits[i][1].y0 for i in taken), max(hits[i][1].y1 for i in taken)
            if not (sy0 <= y0 + BESIDE_ENV_TOL and sy1 >= y1 - BESIDE_ENV_TOL and sy1 - sy0 >= BESIDE_ENV_TALL * h):
                continue
        u = fitz.Rect(hits[taken[0]][1])
        for i in taken[1:]:
            u |= hits[i][1]
        grown = True
        while grown:                                    # 세로로 이어진 그래픽 (10 pt 안)
            grown = False
            for i, (_k, r) in enumerate(hits):
                if i not in taken and r.y0 <= u.y1 + 10 and r.y1 >= u.y0 - 10:
                    u |= r; taken.append(i); grown = True
        if any(band_overlap((u.x0, u.x1), (b[0], b[2])) > 0.45 and fitz.Rect(b[:4]).intersects(u)
               for b in blocks if is_prose(b, pr) and not is_caption(b[4])):
            continue                                    # ① 본문 문단과 겹친다
        if any(band_overlap((u.x0, u.x1), (c.x0, c.x1)) > 0.45
               and (0 <= c.y0 - u.y1 <= 40 or 0 <= u.y0 - c.y1 <= 40) for c in caps_other):
            continue                                    # ② 다른 캡션의 그림이다
        for b in blocks:                                # 그림 안 라벨·범례
            if is_prose(b, pr):
                continue
            br = fitz.Rect(b[:4])
            if br.intersects(u):
                u |= br
        rect = fitz.Rect(u.x0 - margin, u.y0 - margin, u.x1 + margin, u.y1 + margin) & pr
        ks = [hits[i][0] for i in taken]
        return (rect if rect.height >= 36 else None), ks.count("img"), ks.count("draw")
    return None, 0, 0


def _fname_prefix(kind):
    """kind → 파일이름 접두사. **scheme 은 fig 와 갈라야 한다.**

    🐛 2026-08-29 (han2025 실측): `Scheme 1` 과 `Figure 1` 이 둘 다 `fig_1.png` 로 저장돼
    **먼저 쓴 Scheme 1 이 통째로 사라졌다.** figures.json 에는 `s1`·`f1` 두 행이 남아 있어
    "7장 추출" 로 보이는데 실제 PNG 는 6장이고, webapp `_fig_keys()` 는 파일이름을 키로 쓰므로
    한쪽 주석이 통째로 다른 그림에 붙는다. dedupe 는 `key` 로 묶어서 이걸 못 잡는다.
    ⚠ 이미 만들어 둔 폴더는 소급되지 않는다 — `--clean` 으로 다시 돌려야 고쳐진다.
    """
    return {"table": "tab", "scheme": "sch"}.get(kind, "fig")


def region_for(page, cap, kind, blocks, tables=(), min_draw=6, stop_y=1e9,
               cap_below=False, start_y=-1e9, info=None):
    """캡션 블록 → (잘라낼 사각형, 이미지수, 벡터수).

    figure/scheme 는 캡션 **위**가 기본. ⚠ SI 는 캡션을 그림 **위**에 두는 쪽이 많다
    (실측: Zhou 2026 SI 의 Fig S1/S2/S12 는 캡션이 쪽 맨 위 y=76 이고 그림이 그 아래).
    위가 비면 아래로 한 번 더 본다 — 표는 처음부터 아래.
    단 cap_below (문서가 표 캡션을 표 아래에 붙이는 양식 · table_caption_below) 면 표는 **위**를 본다 (2026-11-16).
    info = dict 를 주면 그림 · 도식의 강한 판정이 통과한 쪽 (side = 'up' · 'down' · 'beside' · 못 넘으면 None) 을 적는다
      (extract 가 문서 다수결로 약한 그림 (`_weak_region`) 의 방향을 정한다 · 2026-12-08). 표는 안 적는다.
    """
    if kind == "table" and caption_rotation(page, cap) == 90:
        # 누운 표는 쪽 전체를 잡는다. 표가 쪽을 거의 다 채우므로 잘라내다 잘릴 위험이
        # 옆띠를 계산하는 것보다 크다. 방향은 렌더 뒤 PIL 로 세운다.
        pr = page.rect
        return (fitz.Rect(pr.x0 + 6, pr.y0 + 6, pr.x1 - 6, pr.y1 - 6), 1, 0)
    if kind == "table" and cap_below:
        r = table_rect_above(page, cap, tables, start_y)
        if r is not None and r.height >= 36:
            return r, 1, 0
        # 아래 캡션 문서 안에도 위 캡션 표가 섞인다 (warren SI Table S2 — 캡션 400–413 · 표 427–521 · 위는 Fig. S5 캡션).
        #   위에 표가 없을 때만 아래를 보되, 바로 아래에 **다른 표 캡션이 붙은 표**는 그 캡션 몫이라 뺀다
        #   (S8 캡션 아래의 S9 격자 — 종전 tab_S8 크롭에 딸려 들어온 그 표).
        free = [t for t in tables if not _owned_by_caption_below(t, blocks)]
        r = table_rect(page, cap, free, stop_y)
        if r is not None and r.height >= 36:
            return r, 1, 0
        return _side_rect(page, cap, blocks, up=True, tables=tables)   # 아래 캡션 문서에서 막연히 아래를 보면 본문 · 다음 표가 들어온다
    if kind == "table":
        r = table_rect(page, cap, tables, stop_y)
        if r is not None and r.height >= 36:
            return r, 1, 0
        return _side_rect(page, cap, blocks, up=False, tables=tables)

    info = {} if info is None else info
    r, ni, nd = _side_rect(page, cap, blocks, up=True, tables=tables, tight=True)
    if r is not None and (ni or nd >= min_draw):
        info["side"] = "up"
        return r, ni, nd
    r2, ni2, nd2 = _side_rect(page, cap, blocks, up=False, tables=tables, tight=True)
    if r2 is not None and (ni2 or nd2 >= min_draw):
        info["side"] = "down"
        return r2, ni2, nd2
    r3, ni3, nd3 = _beside_rect(page, cap, blocks)      # 옆캡션 (위·아래가 다 비었을 때만 · 2026-09-27)
    if r3 is not None and (ni3 or nd3 >= min_draw):
        info["side"] = "beside"
        return r3, ni3, nd3
    info["side"] = None
    # 위 · 아래 영역이 다 없고 옆 영역만 있으면 그것을 돌려준다 (12-08) — 약한 판정 (`_weak_region`) 까지 가게 ('영역 없음' 으로 끝나지 않게)
    return (r, ni, nd) if r is not None else (r2, ni2, nd2) if r2 is not None else (r3, ni3, nd3)


def _weak_region(page, cap, blocks, tables=(), order=("up", "down"), min_draw=6, info=None):
    """강한 판정 (이미지 · 벡터 ≥ min_draw) 이 위 · 아래 · 옆 다 못 넘은 그림 · 도식 캡션 → 약한 판정 (`_gfx_ok`) 으로 위 · 아래를
    order 차례로 다시 본다 → (rect, 이미지수, 벡터수) 또는 None. info = dict 면 {side, weak (= _gfx_ok 재료)} 를 적는다.
    order = extract 의 문서 다수결 (강한 판정이 통과한 쪽이 아래가 더 많으면 아래부터 — 캡션이 그림 위인 SI 에서 위 영역의
      **앞 그림**을 잡지 않게) · 다수결이 없으면 (--why · 강한 판정 0 개) 위부터.
    위 · 아래가 다 못 넘으면 옆캡션 영역 (`_beside_rect` · 벡터가 min_draw 보다 적은 옆 그림 — 12-08 lab mazhnik2019 f1 산점도 벡터 2) 도
      약한 판정으로 본다 (side = 'beside').
    ⛔ 못 하는 것: 강한 판정이 하나도 없는 문서에서 캡션이 그림 위이면 위 영역의 앞 그림을 잡을 수 있다 (크롭 기록 weak_gfx 로 표시 —
      눈으로 확인) · 옆 영역은 위 · 아래보다 늦게 본다 (위 · 아래 빈칸이 잉크로 통과하면 그쪽이다)."""
    for side in tuple(order) + ("beside",):
        if side == "beside":
            r, ni, nd = _beside_rect(page, cap, blocks)
        else:
            r, ni, nd = _side_rect(page, cap, blocks, up=side == "up", tables=tables, tight=True)
        d = {}
        if r is not None and _gfx_ok(page, r, ni, nd, min_draw, diag=d):
            if info is not None:
                info.update(side=side, weak=d)
            return (_weak_tight(page, r, blocks) if not (ni or nd) else r), ni, nd
    return None


def _upright(path, deg):
    """누운 표 PNG 를 세운다. PIL 없으면 **조용히 넘어가지 않고** 알린다."""
    try:
        from PIL import Image
    except Exception:
        print(f"    ⚠ PIL 없음 — {Path(path).name} 이 {deg}° 누운 채 저장됐다")
        return
    im = Image.open(path)
    im.rotate(-deg, expand=True).save(path, "PNG", optimize=True)


def _shrink(path):
    """PNG 재압축 — 선화(line art)는 팔레트로 줄이면 60~80% 작아진다. PIL 없으면 그냥 둔다."""
    try:
        from PIL import Image
    except Exception:
        return
    try:
        im = Image.open(path).convert("RGB")
        # ⛔⛔ 2026-08-25 (codex D 리뷰) — 여기가 **정확히 반대로** 동작했다.
        #   `getcolors(maxcolors=4096)` 은 4096 색을 넘으면 **None** 을 돌려준다.
        #   `or []` 가 그걸 빈 목록으로 바꿔 len=0 → `0 > 3500` 거짓 → else 로 가서
        #   **256 색으로 양자화**했다. 즉 **색이 가장 풍부한 이미지가 가장 심하게 뭉개졌다.**
        #   스캔 자료집의 글자·미세 범례·열지도 판독을 해친다. talks 뿐 아니라
        #   **모든 그림 추출**에 걸려 있었다. None = "너무 많다" 로 읽는다.
        cols = im.getcolors(maxcolors=4096)
        if cols is None or len(cols) > 3500:
            im.save(path, "PNG", optimize=True)
        else:
            # ⛔ 2026-09-24 — 위 수정(08-25) 때 이 줄이 **같이 지워져** `q` 가 미정의였다.  NameError 를
            #   아래 `except: pass` 가 삼켜 선화 재압축이 한 달 동안 **한 번도** 안 돌았다 (--selftest (c)).
            q = im.quantize(colors=256, method=Image.MEDIANCUT)
            q.save(path, "PNG", optimize=True)
    except Exception:
        pass


def blank_ratio(pix):
    """거의 흰 픽셀 비율 — 빈 영역(=오탐) 걸러내기."""
    s = pix.samples
    n = pix.width * pix.height
    if n == 0:
        return 1.0
    stride, white = pix.n, 0
    step = max(1, n // 20000)                  # 성능: 최대 2만 점만 표본
    cnt = 0
    for i in range(0, n, step):
        j = i * stride
        if s[j] > 244 and s[j + 1] > 244 and s[j + 2] > 244:
            white += 1
        cnt += 1
    return white / max(cnt, 1)


def orphans_if_cleaned(slug, new_paths, out_root=None):
    """`--clean` 이 **되살릴 수 없게** 지우는 그림을 미리 찾는다 → [(파일명, src), …].

    ⛔⛔ 2026-09-22 실측 사고. `lee2026_microcrack…` 의 SI 그림 **23장**이 이 경로로 날아갔다.
      그 23장은 SI(.docx)에서 나왔는데 이 도구에는 **docx 경로가 없다** — 즉 같은 명령을
      다시 돌려도 안 나온다. 게다가 대체 경로(PyMuPDF 없는 컨테이너)가 만든 **.jpg** 라
      `*.png` 로 세는 점검에도 안 걸려서 "원래 없었다" 로 오독하기까지 했다.
      ⇒ 지우기 **전에** 기존 색인의 `src` 를 보고, 이번 원본 목록에 없는 것이 있으면 멈춘다.

    ⛔ 이 함수가 **못 하는 것**: 같은 원본에서 나온 그림이 이번 실행에서 *더 적게* 나오는
      경우(캡션 규칙이 바뀌었다든가)는 못 잡는다. src 가 같으면 재생 가능으로 본다.
    """
    root = Path(out_root) if out_root else OUT_ROOT
    idx = root / slug / "figures.json"
    if not idx.exists():
        return []
    try:
        meta = json.loads(idx.read_text(encoding="utf-8"))
    except Exception:
        return []                                   # 못 읽는 색인은 판단 근거가 아니다
    have = {Path(p).name for p in new_paths}
    out = []
    for f in meta.get("figures", []):
        if not isinstance(f, dict):
            continue
        src = f.get("src")
        if src and Path(str(src)).name not in have:
            out.append((f.get("file", "?"), Path(str(src)).name))
    return out


def _marked(v):
    """손작업 표지의 참/거짓 — 값이 설명 문자열이어도 표지다 (정본 manual_crop 24장 중 23장이 문자열)."""
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "none")
    return bool(v)


def handwork_if_cleaned(slug, out_root=None):
    """폴더를 지우면 **이 도구로는 다시 못 만드는 손작업** → [(파일명, 사유), …].

    ⛔⛔ 2026-09-27 실측. `qin2026_bilayer…` 의 f8 은 캡션(p25)과 그림(p24)이 다른 쪽이라 도구가
      건너뛰었고 큐레이터가 손으로 넣었다(`manual_crop`). 나머지 7장도 저자 래스터의 테두리를
      빼고 다시 잘랐다(`recrop`). 같은 PDF 를 다시 주면 `orphans_if_cleaned` 는 src 가 같아
      **[] 를 낸다** → `--clean` 이 fig_8.png 를 지우고, 재추출은 7장만 낸다.
      `--inbox --run` · `--refresh --apply` 는 가드가 아예 없었다. 게다가 `--refresh` 는 장수가
      달라진 논문을 고르므로, **손으로 한 장 보탠 논문을 골라서** 지운다.
      정본 실측(09-27): recrop 128장(12편) · manual_crop 24장(11편).
    사유는 'manual_crop'(도구가 못 만든 그림)을 'recrop'(도구 크롭을 손으로 고친 것)보다 먼저 적는다.
    ⛔ 못 하는 것: 표지를 안 단 손작업은 모른다 — 손으로 자르면 figures.json 에 표지를 단다.
    """
    root = Path(out_root) if out_root else OUT_ROOT
    idx = root / slug / "figures.json"
    if not idx.exists():
        return []
    try:
        meta = json.loads(idx.read_text(encoding="utf-8"))
    except Exception:
        return []                                   # 못 읽는 색인은 판단 근거가 아니다
    out = []
    for f in meta.get("figures", []):
        if not isinstance(f, dict):
            continue
        if _marked(f.get("manual_crop")):
            out.append((f.get("file", "?"), "manual_crop"))
        elif _marked(f.get("recrop")):
            out.append((f.get("file", "?"), "recrop"))
    return out


def clean_blockers(slug, new_paths, out_root=None):
    """폴더를 지우기 전에 막을 목록 = (src 고아, 손작업). 지우는 경로 셋이 모두 이것을 본다 —
    `--slug … --clean` · `--inbox --run` · `--refresh --apply`. 넘기려면 `--force_clean`."""
    return orphans_if_cleaned(slug, new_paths, out_root), handwork_if_cleaned(slug, out_root)


def _clean_refusal(lost, hand):
    """clean_blockers 결과를 사람이 읽는 거부문으로."""
    msg = ["⛔⛔ **폴더 지우기를 멈췄다 — 다시 뽑아도 되살릴 수 없는 그림이 있다.**"]
    if lost:
        msg.append(f"   ① 기존 색인의 그림 {len(lost)}장이 **지금 --pdf 로 준 원본에서 나온 것이 아니다**:")
        msg += [f"     {f}  ← src: {s}" for f, s in lost[:12]]
        if len(lost) > 12:
            msg.append(f"     … 외 {len(lost) - 12}장")
        msg.append("   2026-09-22 실측: SI 가 .docx 인 논문에서 이 경로로 **SI 그림 23장이 날아갔다**\n"
                   "   (대체 경로로 만든 .jpg 였고, 확장자가 달라 `*.png` 점검에도 안 걸렸다).")
    if hand:
        msg.append(f"   ② **손작업 {len(hand)}장** — 이 도구는 다시 못 만든다 "
                   "(manual_crop = 도구가 못 뽑은 그림 · recrop = 손으로 고친 크롭):")
        msg += [f"     {f}  ← {why}" for f, why in hand[:12]]
        if len(hand) > 12:
            msg.append(f"     … 외 {len(hand) - 12}장")
        msg.append("   2026-09-27 실측: qin2026 f8 (캡션 p25 · 그림 p24) 은 재추출에서 아예 빠진다.")
    msg.append("   ⇒ 빠진 원본을 --pdf 로 같이 주든가, 정말 버릴 거면 --force_clean 을 쓴다.")
    return "\n".join(msg)


# extract 의 '제외' 사유 머리 — `--why_gaps` 가 원인 어휘 (GAP_CAUSES) 로 옮긴다. 말을 바꾸면 여기 한 곳만 바꾼다 (2026-12-02).
SKIP_NO_REGION, SKIP_NO_GFX, SKIP_BLANK = "영역 없음", "그래픽 없음", "거의 백지"


def _cap_key(hit, si_file):
    """is_caption 결과 → (키, 라벨) — SI 파일 · SI 머리말 캡션이면 S 를 붙인다 ('Figure 3' in SI → ('fS3', 'S3')).
    extract · why · `--why_gaps` 가 같이 쓴다 (키 규칙이 갈리면 figures.json 키와 진단 키가 어긋난다)."""
    kind, label, cap_si = hit
    if (si_file or cap_si) and not label.upper().startswith("S"):
        label = "S" + label                    # SI 의 "Figure 3" 은 곧 Fig S3
    return f"{kind[0]}{label.upper()}", label


def _near_key(text, si_file, chapter=False, head_only=False):
    """캡션 **모양**(키워드+번호로 시작)인데 is_caption 이 떨군 블록 → 'f12' 같은 키, 아니면 None.
    extract 의 키 규칙(SI 파일이면 S 를 붙인다 · ST→S)과 같게 만든다 — 갈리면 번호 공백 대조가 헛돈다.
    chapter = 이 문서가 장-항 캡션을 쓰나 (extract 가 첫 바퀴 뒤에 정한다 · 2026-12-01). 아니면 'Figure 2-4 shows …' 의
      '2-4' 를 후보로 안 낸다 — 종전 (CAP_RE 가 '-' 를 못 받았다) 과 같다 · 복수 'Figs. 2-4' 는 늘 범위라 안 낸다.
    head_only = 캡션 머리 (CAP_HEAD) 만 맞아도 키를 낸다 — 'Figure 5' 한 줄 (구분자 없음) 까지. `--why_gaps` 후보 줄만 켠다
      (extract 의 near 는 종전 그대로 CAP_RE)."""
    m = (CAP_HEAD_RE if head_only else CAP_RE).match(" ".join((text or "").split()))
    if not m:
        return None
    kw = m.group("kind").lower()
    kind = "table" if kw.startswith("tab") else ("scheme" if kw.startswith("sch") else "figure")
    if CHAP_RE.search(m.group("label")) and (not chapter or _plural_kw(m)):
        return None
    label = _norm_label(m.group("label"), kind)
    if label is None:
        return None
    if (si_file or m.group("si")) and not label.upper().startswith("S"):
        label = "S" + label
    return f"{kind[0]}{label.upper()}"


# 본문 참조 (2026-11-23 · pandey2026 Fig. 19) — 끝 번호 대조용. 'Fig. 19' · 'Figure 19 presents' · 'FIGURE 19 |' ·
#   'Figs. 3 and 19' · 'Figures 17–19' · 'Table 2' · 'Scheme 1' · 'Supplementary Fig. 3' · 'Fig. S3'.
#   ⚠ 쉼표 · and 목록은 **복수 키워드** (Figs. · Figures · Tables · Schemes) 뒤에서만 받는다 — 단수 'Fig. 2, 20 mg' 의
#     20 을 그림 번호로 읽지 않으려고. 단수는 첫 번호와 범위 (– · — · - · to) 만.
#   ⚠ 150 넘는 번호는 버린다 (연도 · 쪽 번호 같은 숫자가 키워드 뒤에 붙는 우연).
#   ⚠ 키워드 첫 글자는 대문자만 (F · T · S — 나머지는 대소문자 무관이라 'FIGURE' · 'TABLE' 은 받는다) — 소문자 'periodic table 3d' ·
#     'scheme 2' 를 참조로 읽지 않으려고. 소문자 'fig. 3' 를 쓰는 옛 저널은 그래서 안 센다 (못 하는 것).
REF_HEAD = re.compile(r"(?<![A-Za-z])(?P<si>" + SI_PRE + r")?"
                      r"(?P<kw>(?-i:F)ig(?:ure)?s?\.?|(?-i:T)ables?|(?-i:S)chemes?)\s*(?=S?\s?\d)", re.I)
REF_NUM = re.compile(r"\s*(?P<s>S\s?)?(?P<n>\d+)(?:[a-z](?![a-z]))?")
# 장-항 문서 (2026-12-01) — 'Figure 2-1' 은 2 와 1 의 범위가 아니라 항 하나다. 붙임표가 번호에 **붙어 있을 때만** (빈칸 없이).
REF_NUM_CH = re.compile(r"\s*(?P<s>S\s?)?(?P<n>\d+)(?:[" + CHAP_HYPH + r"](?P<m>\d+))?(?:[a-z](?![a-z]))?")
REF_SEP_RANGE = re.compile(r"\s*(?:–|—|-|to\b)\s*", re.I)
REF_SEP_LIST = re.compile(r"\s*(?:,\s*and\b|,|and\b|&|–|—|-|to\b)\s*", re.I)
REF_MAX = 150


def text_refs(text, si_file, chapter=False):
    """본문 글에서 그림 · 표 · 스킴 참조 키 → ['f19', 'fS3', 't2', …] (같은 키가 여러 번 나오면 여러 번).

    키 규칙은 `_near_key` · extract 와 같다 (SI 파일이면 S 를 붙인다). 캡션 자신의 번호도 참조로 센다 —
    캡션 글이 있다는 것 자체가 그 번호가 있다는 뜻이다.
    chapter = 이 문서가 장-항 캡션을 쓰나 (2026-12-01 · extract 가 첫 바퀴 뒤에 정한다). True 면 'Figure 2-1' → f2-1 ·
      'Figures 2-1 and 2-3' → f2-1 · f2-3. False (기본) 면 종전대로 'Figure 2-1' 은 2 와 1 의 범위 (f2 · f1) 다.
    ⛔ 못 하는 것: 남의 논문 그림을 가리키는 'Figure 3 of ref. 12' 도 센다 (확인 대상으로만 쓴다) ·
      단수 키워드 뒤 쉼표 목록 ('Fig. 3, 4') 은 첫 번호만 · 로마 숫자 ('TABLE I') · 소문자 키워드 ('fig. 3') 는 안 센다 ·
      'Extended Data' 는 SI 로 친다 (CAP_RE 와 같다) · 블록 경계에서 갈린 'Supplementary' ↵ 'Table 2' 는 본문 표로 읽힌다 ·
      장-항 문서에서 장-항 '범위' ('Figures 2-1–2-4') 는 양 끝만 센다 · 장-항 문서 안의 '2-4' 가 정말 범위였어도 항으로 읽는다.
    """
    # 줄 끝 하이픈을 먼저 잇는다 — 'Supple-\nmentary Table 2' (liu2026 Li-In-S p4 실측) 가 본문 'Table 2' 로 읽혀
    #   표가 없는 논문에 t1 · t2 누락이 떴다. 소프트 하이픈 (\xad) 도 같은 자리에 온다 (pandey2026 'sche\xad').
    t = re.sub(r"\xad\s*", "", text or "")
    t = re.sub(r"(?<=[a-z])-[ \t]*\n\s*(?=[a-z])", "", t)
    t = " ".join(t.split())
    out = []
    for m in REF_HEAD.finditer(t):
        kw = m.group("kw").lower()
        kind = "t" if kw.startswith("tab") else ("s" if kw.startswith("sch") else "f")
        plural = kw.rstrip(".").endswith("s")          # figs · figures · tables · schemes
        sep = REF_SEP_LIST if plural else REF_SEP_RANGE
        pos, first = m.end(), True
        while True:
            if not first:
                s = sep.match(t, pos)
                if not s:
                    break
                pos = s.end()
            n = (REF_NUM_CH if chapter else REF_NUM).match(t, pos)
            if not n:
                break
            pos, first = n.end(), False
            num = int(n.group("n"))
            item = n.groupdict().get("m")
            if not 0 < num <= REF_MAX or (item is not None and not 0 < int(item) <= REF_MAX):
                continue
            si_ = bool(si_file or m.group("si") or n.group("s"))
            out.append(f"{kind}{'S' if si_ else ''}{num}" + (f"-{int(item)}" if item is not None else ""))
    return out


def _key_parts(k):
    """그림 키 → (종류, SI?, 장 or None, 번호) — 'f2-1' → ('f', False, 2, 1) · 'fS3' → ('f', True, None, 3).
    그 꼴이 아니면 None (같은 번호 쪽 꼬리표 키 'f3p6' · 손으로 붙인 키) — 번호 대조에서 뺀다."""
    m = re.fullmatch(r"([fts])(S?)(\d+)(?:-(\d+))?", str(k or ""))
    if not m:
        return None
    kind, s, a, b = m.groups()
    return (kind, bool(s), int(a), int(b)) if b is not None else (kind, bool(s), None, int(a))


def _group_order(g):
    """missing_labels 묶음 (종류, SI, 장) 의 정렬 키 — 장 없는 묶음 (None) 이 먼저 (None 과 int 는 바로 못 견준다)."""
    return (g[0], g[1], -1 if g[2] is None else g[2])


def _key_order(k):
    """키 정렬 — 종류 · SI · 장 · 번호 순 (꼴이 다른 키는 끝으로)."""
    kp = _key_parts(k)
    return (kp[0], kp[1], -1 if kp[2] is None else kp[2], kp[3]) if kp else (str(k)[:1], True, 10 ** 6, 0)


def missing_labels(found_keys, near, skipped, refs=None, si_given=False):
    """추출 결과의 **번호 공백**과 **규칙에 떨어진 캡션 후보** → [{key, why, skipped, near_miss[, refs]}, …].

    ⛔⛔ 2026-09-27 (gao2026 실측): Fig. 12·13·15·17 이 빠졌는데 추출 출력만 봐서는 몰랐다 — 12·17 은
      is_caption 이 떨궈 **제외 목록에도 없었고**, 13·15 는 '그래픽 없음' 한 줄로 18 행 제한 속에 묻혔다.
      번호 구멍 검사는 `--audit` 에만 있어서 추출 직후엔 아무도 돌리지 않았다. 추출이 스스로 말한다:
      ① 종류·본문/SI 별로 1..최대 번호 중 빠진 번호 ② 캡션 모양인데 떨어진 후보 중 끝내 추출 안 된 번호.
    ⛔⛔ 2026-11-23 (pandey2026 실측): 마지막 그림 Fig. 19 가 **보고 없이** 빠졌다 — 캡션은 인정됐는데 자르기에서
      '영역 없음' 으로 떨어졌고, ① 은 1..18 만 봤고, 제외 목록의 번호는 ① 의 공백일 때만 붙었다. 그래서 더 본다:
      ③ 본문 참조 (`text_refs`) 의 최댓값이 추출 최댓값보다 크면 그 사이 번호 (끝 번호) · 한 장도 안 나온 종류는 1..최댓값
      ④ 캡션으로 인정됐는데 자르기에서 떨어진 번호 중 끝내 추출 안 된 것 (위치와 상관없이).
      SI 번호의 ③ 은 SI 가 입력에 있을 때만 (si_given · 또는 SI 번호가 하나라도 추출됨) — 본문은 SI 를 늘 참조하는데
      SI 파일이 없는 경우가 많아서, 안 그러면 매번 SI 전체가 '누락' 으로 뜬다.
    found_keys = {'f1','fS3',…} · near = [(key, page, text)] · skipped = [(key, page, why)] ·
      refs = [(key, page)] (`text_refs`) · si_given = 입력 파일 중 SI 파일이 있었나.
    장-항 키 (f2-1 · 2026-12-01) 는 **장마다 따로** 센다 — 묶음 (종류, SI, 장) 안에서 1..최대 항. 종전처럼 숫자만 이어 붙이면
      'f2-1' 이 21 이 되어 1..20 이 통째로 '번호 공백' 으로 떴다. 같은 번호 쪽 꼬리표 키 (f3p6) 처럼 꼴이 다른 키는 세지 않는다.
    ⛔ 못 하는 것: 본문이 한 번도 안 가리키고 캡션도 안 잡힌 마지막 번호는 여전히 모른다 · ②④ 는 본문 참조나
      본문 문단 오탐일 수도 있고 ③ 은 남의 논문 그림 참조일 수도 있다 (그렇게 적는다 — 확인 대상이지 판정이 아니다) ·
      그림이 한 장도 없는 장 (예: 1 장) 은 공백으로 안 본다 (장 번호 자체의 공백은 세지 않는다).
    """
    have = {}
    for k in found_keys:
        kp = _key_parts(k)
        if kp:
            have.setdefault(kp[:3], set()).add(kp[3])
    near_by, skip_by, ref_by = {}, {}, {}
    for k, p, t in near:
        near_by.setdefault(k, []).append({"page": p, "text": t[:90]})
    for k, p, why in skipped:
        skip_by.setdefault(k, []).append(f"p{p} {why}")
    ref_max = {}
    for k, p in (refs or ()):
        kp = _key_parts(k)
        if not kp:
            continue
        ref_by.setdefault(k, [])
        if p not in ref_by[k]:
            ref_by[k].append(p)
        ref_max[kp[:3]] = max(ref_max.get(kp[:3], 0), kp[3])
    si_seen = si_given or any(g[1] for g in have)
    out, seen = [], set()

    def key_of(g, n):
        kind, si_, ch = g
        return f"{kind}{'S' if si_ else ''}{'' if ch is None else f'{ch}-'}{n}"

    def add(key, why):
        seen.add(key)
        rec = {"key": key, "why": why, "skipped": skip_by.get(key, []), "near_miss": near_by.get(key, [])}
        if ref_by.get(key):
            rec["refs"] = [f"p{p}" for p in ref_by[key][:4]]
        out.append(rec)

    for g in sorted(set(have) | {g for g in ref_max if not g[1] or si_seen}, key=_group_order):
        kind, si_, ch = g
        nums = have.get(g, set())
        top_have = max(nums) if nums else 0
        top_ref = ref_max.get(g, 0) if (not si_ or si_seen) else 0
        lab = f"{({'f': 'Fig.', 't': 'Table', 's': 'Scheme'})[kind]} {key_of(g, top_ref)[1:]}"
        what = "이 종류가" if ch is None else f"{ch} 장 번호가"
        for n in range(1, max(top_have, top_ref) + 1):
            if n in nums:
                continue
            key = key_of(g, n)
            if n <= top_have:
                add(key, "번호 공백 — 이 번호가 추출되지 않았다")
            elif nums:
                add(key, f"끝 번호 — 본문이 {lab} 까지 가리키는데 추출 최대는 {top_have if ch is None else f'{ch}-{top_have}'} "
                         f"(남의 논문 그림 참조일 수도 있다 · 확인)")
            else:
                add(key, f"{what} 한 장도 추출되지 않았는데 본문이 {lab} 까지 가리킨다 "
                         f"(남의 논문 참조일 수도 있다 · 확인)")
    for key in sorted(skip_by, key=_key_order):
        if key in found_keys or key in seen:
            continue
        add(key, "캡션으로 인정됐는데 자르기에서 떨어졌고 추출 0 — 본문 문단 오탐일 수도 있다 (제외 사유 확인)")
    for key, lst in sorted(near_by.items()):
        if key in found_keys or key in seen:
            continue
        add(key, "캡션 모양 후보가 규칙에 떨어졌고 추출 0 — 본문 참조일 수도 있다 (확인)")
    return out


DUP_RULE = ("같은 번호 캡션이 둘 이상 — 크롭은 다 남겼다: 가장 큰 크롭이 본 키 · 파일 (종전 '큰 쪽만' 의 그 크롭 · 단 "
            "'Cont’d' · '(continued)' 이어지는 쪽은 본 키를 안 가져간다) · 나머지는 쪽 꼬리표 (키 f3p6 · 파일 fig_3_p6.png · "
            "라벨 '3 (p.6)'). 어느 쪽이 본문의 그 번호인지는 사람이 본다.")
CONT_RE = re.compile(r"^\W*cont(?:inued|['’]?d|\.)?\b", re.I)


def _is_cont(caption):
    """캡션이 '이어지는 쪽' 인가 — 'Fig. S23 Cont’d' · 'Table S1 (continued)' · 'Figure 3. Continued.' (번호 뒤 글로 본다)."""
    m = CAP_RE.match(" ".join((caption or "").split()))
    return bool(m and CONT_RE.match(m.group("rest") or ""))


def _dup_demote(rec, taken, out_dir=None):
    """같은 번호 캡션의 **본 키가 아닌** 크롭에 쪽 꼬리표를 붙인다 (2026-12-01) — rec 을 제자리에서 고친다.

    키 f3 → f3p6 · 파일 fig_3.png → fig_3_p6.png · 라벨 '3' → '3 (p.6)' (Starcloud 큐레이터 손 정리와 같은 꼴).
    같은 쪽에 같은 번호가 또 있으면 _2 · _3 을 더 붙인다. out_dir 를 주면 **이미 쓴 PNG 를 새 이름으로 옮긴다**
    (본 키를 뒤에 온 큰 크롭에 넘길 때 — 옮기지 않으면 그 큰 크롭이 같은 이름으로 덮어쓴다 · 종전 사고).
    ⛔ 못 하는 것: 어느 크롭이 본문이 말하는 그 번호인지 고르지 않는다 (크기로만 정한다 · 결정론적 타이브레이크).
    """
    stem = rec["file"][:-4] if rec["file"].endswith(".png") else rec["file"]
    for n in range(1, 1000):
        tail = f"p{rec['page']}" + ("" if n == 1 else f"_{n}")
        fn = f"{stem}_{tail}.png"
        if fn not in taken:
            break
    if out_dir is not None and (Path(out_dir) / rec["file"]).exists():
        os.replace(Path(out_dir) / rec["file"], Path(out_dir) / fn)
    rec.update(key=rec["key"] + tail, file=fn,
               label=f"{rec['label']} (p.{rec['page']}{'' if n == 1 else f' #{n}'})")
    taken.add(fn)


def extract(pdf_paths, slug, dpi=200, dry=False, min_draw=6, keep_blank=0.985,
            maxpx=1500, relto=None, diag=None):
    """diag = dict 를 주면 PDF 마다 이 실행의 판정 재료를 담는다 (`--why_gaps` · 2026-12-02) —
      diag['by_src'] = [{src, si, chapter, pages, chars, blocks, near, refs, skipped, mid_split, typo_head}, …] (near · refs · skipped 는
      아래 목록의 그 PDF 몫 그대로 · blocks = 쪽마다 쓴 블록 (doc_page_blocks) · mid_split = 덩어리 가운데 캡션 줄 기록 (나눔 · 막이) ·
      typo_head = 굵은 머리로 받은 블록 머리 캡션 (`_typo_log` · 2026-12-02 ③)).
      None 이면 종전과 똑같다 (아무것도 안 담는다 · 판정은 안 바뀐다)."""
    out_dir = OUT_ROOT / slug
    found, seen, skipped, near, votes, refs = [], {}, [], [], [], []
    taken = set()                              # 이번 실행에서 쓴 파일 이름 — 같은 번호 꼬리표가 겹치지 않게 (_dup_demote)
    _typo_reset()                              # 굵은 머리 · 글꼴 짝 기록은 논문 (이 실행의 PDF 묶음) 마다 새로 (위 _TYPO_CAPS 주석)
    si_given = any(SI_TAG.search(Path(p).stem) for p in pdf_paths)   # SI 번호의 끝 번호 대조는 SI 가 있을 때만
    for pdf_path in pdf_paths:
        _GCACHE.clear()                        # 문서마다 비운다 (위 주석 참고)
        n0 = (len(near), len(refs), len(skipped))   # diag: 이 PDF 몫의 시작 자리
        doc = fitz.open(pdf_path)
        # ⚠ 여기 예전에 `\bsup|\bsi\b|…` 라는 **별도 정규식**이 있었다 (2026-08-06 실측 사고):
        #   `\bsup` 이 "**Sup**erionic"·"**sup**erconductor" 를 잡아, 제목에 그 낱말이 든
        #   논문 11편의 **본문 그림이 통째로 S 번호**로 붙었다(kraft2017 본문 8장 → SI 8장).
        #   SI_TAG 하나만 쓴다 — 매칭 쪽과 판정이 갈리면 이런 사고가 또 난다.
        si = bool(SI_TAG.search(Path(pdf_path).stem))
        # 첫 바퀴 (2026-11-16): 쪽마다 블록 · 캡션 · 표를 먼저 다 모은다 — 표 캡션이 표 위/아래 어느 쪽에 붙는
        #   양식인지 **문서 단위 다수결** (table_caption_below) 로 정한 뒤 자른다. 표 검출은 여기서 한 번만 한다.
        pre = []
        mid_log = []                           # 덩어리 가운데 캡션 줄 (나눔 · 안 나눔 + 막이) — diag 'mid_split' (2026-12-02)
        dblocks = doc_page_blocks(doc, si, log=mid_log)
        for pno in range(doc.page_count):
            page = doc[pno]
            blocks = dblocks[pno]              # page_blocks (캡션 위 끝 = 첫 글줄) + 덩어리 가운데 캡션 줄에서 나눈 블록 (why 와 같은 길)
            caps = [(b, is_caption(b[4])) for b in blocks]
            tabs = ()
            if any(h and h[0] == "table" for _b, h in caps):
                # 표가 있는 쪽에서만 (검출이 느리다). 괘선 없는 표는 lines 전략이 못 잡아서
                # text 전략으로 한 번 더 본다 (실측: SI 의 정렬-텍스트 표들이 전부 여기서 나왔다).
                for strat in ("lines", "text"):
                    try:
                        tabs = [t.bbox for t in page.find_tables(strategy=strat).tables]
                    except Exception:
                        tabs = ()
                    if tabs:
                        break
            pre.append((blocks, caps, tabs))
        # 장-항 문서인가 (2026-12-01) — 캡션 하나라도 'Figure 2-1' 꼴이면 본문 참조 · 후보의 'N-M' 도 항으로 읽는다
        #   (아니면 종전대로 'Figure 2-4' 는 2 와 4 의 범위). 그래서 참조 · 후보 모으기를 첫 바퀴 **뒤**로 옮겼다.
        chap_doc = any(h and is_chapter_label(h[1]) for _b, caps, _t in pre for _c, h in caps)
        for pno, (blocks, caps, _t) in enumerate(pre):
            for b in blocks:                   # 본문 참조 번호 — 끝 번호 대조 (2026-11-23 · missing_labels ③)
                refs.extend((k, pno + 1) for k in text_refs(b[4], si, chapter=chap_doc))
            for b, h in caps:                  # 캡션 모양인데 떨어진 블록 — 번호 공백 보고에 쓴다 (조용히 버리지 않는다)
                if h is None:
                    nk = _near_key(b[4], si, chapter=chap_doc)
                    if nk:
                        near.append((nk, pno + 1, " ".join(b[4].split())))
        cap_below, n_above, n_below = table_caption_below([(c, t) for _b, c, t in pre])
        votes.append({"src": Path(pdf_path).name, "above_adjacent": n_above,
                      "below_adjacent": n_below, "caption_below": cap_below})
        # 둘째 바퀴 앞 (2026-12-08 · 약한 그림): 캡션마다 영역을 먼저 다 잡고, 그림 · 도식의 **강한 판정이 통과한 쪽** (위 · 아래) 을
        #   문서 다수결로 센다 → 강한 판정을 못 넘은 캡션은 그 쪽부터 약한 판정 (`_weak_region`) 을 본다. 캡션이 그림 위인 SI 에서
        #   위 영역 (= 앞 그림) 을 잡지 않게. 영역 계산은 종전과 같은 한 번이다 (두 번째 바퀴는 이 값을 쓴다).
        regs, fig_side = {}, Counter()
        for pno, (blocks, caps, tabs) in enumerate(pre):
            page = doc[pno]
            for ci, (cap, hit) in enumerate(caps):
                if not hit:
                    continue
                kind = hit[0]
                cr, caption = merge_caption(blocks, cap)
                # 같은 쪽에서 이 캡션 다음에 오는 캡션의 시작선 — 표 크롭의 아래 한계
                stop_y = min([b[1] for b, h in caps
                              if h and b[1] > cr.y1 + 1
                              and band_overlap((cr.x0, cr.x1), (b[0], b[2])) > 0.30] or [1e9])
                # 같은 쪽에서 이 캡션 **위**에 있는 캡션의 아래 끝 — 아래 캡션 문서의 표 크롭 위 한계 (table_rect_above)
                start_y = max([b[3] for b, h in caps
                               if h and b[3] < cr.y0 - 1
                               and band_overlap((cr.x0, cr.x1), (b[0], b[2])) > 0.30] or [-1e9])
                inf = {}
                rect, n_img, n_draw = region_for(page, tuple(cr), kind, blocks, tabs,
                                                 min_draw=min_draw, stop_y=stop_y,
                                                 cap_below=cap_below, start_y=start_y, info=inf)
                regs[(pno, ci)] = (cr, caption, stop_y, start_y, rect, n_img, n_draw)
                if kind != "table" and inf.get("side") in ("up", "down"):
                    fig_side[inf["side"]] += 1
        weak_order = ("down", "up") if fig_side["down"] > fig_side["up"] else ("up", "down")
        for pno, (blocks, caps, tabs) in enumerate(pre):
            page = doc[pno]
            for ci, (cap, hit) in enumerate(caps):
                if not hit:
                    continue
                kind = hit[0]
                key, label = _cap_key(hit, si)  # SI 의 "Figure 3" 은 곧 Fig S3
                cr, caption, stop_y, start_y, rect, n_img, n_draw = regs[(pno, ci)]
                if rect is None:
                    skipped.append((key, pno + 1, SKIP_NO_REGION))
                    continue
                # ② 기하 검증 — 그래픽이 없으면 본문 문단 오탐 · 강한 판정을 못 넘으면 약한 판정 (2026-12-08 · 문서 다수결 방향부터)
                weak = None
                if kind != "table" and n_img == 0 and n_draw < min_draw:
                    wi = {}
                    wk = _weak_region(page, tuple(cr), blocks, tabs, weak_order, min_draw, info=wi)
                    if wk is None:
                        skipped.append((key, pno + 1, f"{SKIP_NO_GFX}(img{n_img}/draw{n_draw})"))
                        continue
                    rect, n_img, n_draw = wk
                    weak = {k: v for k, v in (wi.get("weak") or {}).items() if k != "ok"}
                    weak.update(side=wi.get("side"), order="→".join(weak_order))
                # 긴 변이 maxpx 를 넘지 않도록 이 그림만 dpi 를 낮춘다.
                #   ⚠ repo 에 커밋하는 파일이라 크기가 중요하다: 200 dpi 고정이면 논문 1편에
                #     11 MB 까지 갔다(Zhou 2026, 25장). 화면 판독에는 긴 변 1500 px 면 충분.
                d_eff = dpi
                if maxpx:
                    long_pt = max(rect.width, rect.height)
                    if long_pt > 0:
                        d_eff = min(dpi, max(72, int(maxpx * 72.0 / long_pt)))
                rot = caption_rotation(page, tuple(cr)) if kind == "table" else 0
                pix = page.get_pixmap(clip=rect, dpi=d_eff)
                br = blank_ratio(pix)
                keep_b = _keep_blank_for(page, rect, kind, keep_blank, weak)
                fallback = None
                if br > keep_blank and kind == "table" and not cap_below:
                    # ⛔ 2026-11-24 실측 (choi2025 Nat. Commun. SI Table S1–S3) — 표를 표로 못 찾은 문서는 다수결이
                    #   '캡션 위' 로 남아 캡션 **아래** 빈칸을 자르고 '거의 백지' 로 버렸다. 이 표만 캡션이 표 아래인 꼴로 보고
                    #   캡션 **위**를 한 번 더 본다 (같은 쪽 · 위 경계 = 가장 가까운 본문 · 캡션). 거기도 백지면 종전대로 버린다.
                    r2 = table_rect_above(page, tuple(cr), tabs, start_y)
                    if r2 is None or r2.height < 36:
                        r2 = _side_rect(page, tuple(cr), blocks, up=True, tables=tabs)[0]
                    if r2 is not None and r2.height >= 36:
                        d2 = dpi if not maxpx else min(dpi, max(72, int(maxpx * 72.0 / max(r2.width, r2.height))))
                        pix2 = page.get_pixmap(clip=r2, dpi=d2)
                        if blank_ratio(pix2) <= keep_blank:
                            rect, pix, d_eff, br = r2, pix2, d2, blank_ratio(pix2)
                            fallback = "아래가 거의 백지라 캡션 위를 잘랐다 (이 표만 캡션이 표 아래인 꼴로 추정 · 눈으로 확인)"
                if br > keep_b:
                    skipped.append((key, pno + 1, f"{SKIP_BLANK}({br:.3f})"))
                    continue
                fn = f"{_fname_prefix(kind)}_{label.upper()}.png"
                rec = {"key": key, "kind": kind, "label": label.upper(), "page": pno + 1,
                       "file": fn, "caption": caption[:900], "rotated_deg": rot,
                       "bbox": [round(v, 1) for v in rect],
                       "w": pix.width, "h": pix.height, "px": pix.width * pix.height, "dpi": d_eff,
                       "src": Path(pdf_path).name, "blank": round(br, 3)}
                if fallback:
                    rec["auto_fallback"] = fallback
                if weak:                       # 약한 판정으로 들어온 크롭 (2026-12-08) — 눈으로 볼 목록 · 재료 {ink, thin, dots, items, side, order}
                    rec["weak_gfx"] = weak
                if key in seen:
                    # ⛔⛔ 2026-12-01 — 같은 번호 캡션이 또 나오면 종전엔 '큰 쪽만' 남겼다: 작은 쪽은 제외 목록 한 줄 (18 행 안에 묻힘 ·
                    #   figures.json 엔 흔적 없음) · 큰 쪽이 뒤에 오면 앞 크롭의 PNG 를 **같은 이름으로 덮어쓰고 색인 행도 지웠다**.
                    #   Starcloud 백서 (Figure 3 · 4 가 두 번씩 · 서로 다른 그림) 에서 큐레이터가 손으로 되살렸다 (f3p6 · f4p7).
                    #   이제 **둘 다 남긴다** — 큰 크롭이 본 키 · 파일 (f3 · fig_3.png · 종전 '큰 쪽' 과 같은 것) 을 갖고,
                    #   나머지는 쪽 꼬리표 (f3p6 · fig_3_p6.png · 라벨 '3 (p.6)' · 그 손 정리와 같은 꼴) 로 간다.
                    #   둘 다 duplicate_label 을 달고, figures.json duplicate_labels · 실행 보고 ⚠ 에 올린다.
                    #   ⚠ dedupe 의 dup_of (바이트 동일 크롭을 지운 표지) 와는 다른 뜻이라 이름을 따로 쓴다.
                    #   ⚠ 'Fig. S23 Cont’d' · 'Table S1 (continued)' (이어지는 쪽) 은 크기와 상관없이 본 키를 안 가져간다 — inbox 대조
                    #     (chu2026 SI): 종전 '큰 쪽만' 이 2 px 큰 Cont'd 쪽을 남기고 **캡션 본문이 있는 첫 쪽을 지웠다**.
                    old = seen[key]
                    if (not _is_cont(caption), rec["px"]) > (not _is_cont(old["caption"]), old["px"]):
                        # 새 크롭이 크다 (또는 옛 것만 이어지는 쪽) → 본 키를 넘겨받고 옛 크롭은 꼬리표 이름으로 옮긴다 (지우지 않는다)
                        _dup_demote(old, taken, None if dry else out_dir)
                        seen[key] = rec
                    else:
                        _dup_demote(rec, taken)
                    old["duplicate_label"] = rec["duplicate_label"] = label.upper()
                else:
                    seen[key] = rec
                taken.add(rec["file"])
                found.append(rec)
                if not dry:
                    out_dir.mkdir(parents=True, exist_ok=True)
                    pix.save(out_dir / rec["file"])
                    if rot:
                        _upright(out_dir / rec["file"], rot)
                    _shrink(out_dir / rec["file"])
        if diag is not None:                   # 이 PDF 몫 판정 재료 (읽기만 · 위 목록을 그대로 자른다)
            diag.setdefault("by_src", []).append({
                "src": str(pdf_path), "si": si, "chapter": chap_doc, "pages": doc.page_count,
                "chars": sum(len(b[4]) for blocks_, _c, _t in pre for b in blocks_),
                "blocks": [blocks_ for blocks_, _c, _t in pre],   # 쪽마다 extract 가 쓴 그 블록 (page_blocks) — 진단이 다시 안 읽게
                "near": near[n0[0]:], "refs": refs[n0[1]:], "skipped": skipped[n0[2]:], "mid_split": mid_log,
                "typo_head": _typo_log(dblocks, si)})
        doc.close()

    def sortkey(r):                            # 장-항 (2-1 · 2-10) · 같은 번호 꼬리표 ('3 (p.6)') 까지 (2026-12-01 · _label_sortkey)
        return (r["kind"] != "figure",) + _label_sortkey(r["label"]) + (r["page"],)
    found.sort(key=sortkey)
    for r in found:
        r.pop("px", None)
    dupl = {}
    for r in found:
        if r.get("duplicate_label"):
            dupl.setdefault((r["kind"], r["duplicate_label"]), []).append(r)
    duplicates = [{"kind": kd, "label": lab, "keys": [r["key"] for r in rs], "pages": [r["page"] for r in rs],
                   "files": [r["file"] for r in rs], "src": sorted({r["src"] for r in rs}),
                   "rule": DUP_RULE} for (kd, lab), rs in dupl.items()]
    meta = {"slug": slug, "dpi": dpi, "maxpx": maxpx,
            "generated": time.strftime("%Y-%m-%d"),
            # ⚠ 원본 PDF 는 repo 에 없다(litdb/inbox 는 .gitignore). 그래서 **어느 하위 폴더의
            #   어느 파일**이었는지를 남긴다 — 다른 머신에서도 --inbox_dir 만 맞추면 다시 찾는다.
            "sources": [_relto(p, relto) for p in pdf_paths],
            "figures": found,
            # 번호 공백·떨어진 캡션 후보 (2026-09-27) — 빈 목록이 정상. 있으면 손 크롭(manual_crop) 대상 후보다.
            # 2026-11-23: 본문 참조 최댓값과의 끝 번호 대조 · 자르기에서 떨어진 번호도 위치와 상관없이 (pandey2026 Fig. 19).
            "missing_labels": missing_labels({r["key"] for r in found}, near, skipped, refs, si_given=si_given),
            # 같은 번호 캡션 묶음 (2026-12-01) — 빈 목록이 정상. 있으면 크롭은 다 남았고, 어느 쪽이 본문의 그 번호인지 사람이 본다.
            "duplicate_labels": duplicates,
            # PDF 마다 표 캡션 양식 다수결 (2026-11-16) — caption_below 가 True 인 파일만 표를 캡션 **위**에서 잘랐다.
            "table_caption_vote": votes}
    if not dry:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "figures.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta, skipped



def extract_slides(pdf_path, slug, dpi=150, dry=False, maxpx=1600,
                   keep_blank=0.995, relto=None, nup=1):
    """발표 덱(PPT→PDF)을 **슬라이드 1장 = 그림 1장**으로 자른다 (`--slides`).

    왜 별도 모드인가 — 본체 extract() 는 "Fig. 1." 같은 **저널 캡션을 앵커**로 쓴다.
    PPT 덱에는 그런 캡션이 아예 없어서 본체를 돌리면 **0장**이 나온다(litdb/talks 4편 실측).
    덱은 슬라이드 자체가 그림이므로 쪽을 통째로 렌더하는 게 맞다.

    캡션 = 그 슬라이드의 상단 텍스트(제목·불릿 앞부분). digest 에서 `Fig. 7` 로 쓰면
    **슬라이드 7**을 가리키게 라벨을 쪽번호로 맞춘다 (덱 자체 인쇄 번호와 다를 수 있으니
    digest 에 "PDF 쪽 = 슬라이드" 를 명시할 것).

    ⭐ `nup=2` (2026-08-25) — **2-up 인쇄 자료집**(한 쪽에 슬라이드 2장)을 위·아래로
      나눈다. 심포지엄 자료집이 대개 이 꼴이라 쪽 렌더만 하면 슬라이드 두 장이 한 그림에
      뭉쳐 digest 가 "Fig. 3" 으로 무엇을 가리키는지 모호해진다.
      라벨은 `<쪽>a` / `<쪽>b` 로 준다 — 덱 자체 인쇄 번호와 다를 수 있으므로
      digest 에 **"PDF 쪽-위치 ↔ 덱 인쇄번호"** 대응을 반드시 적을 것.
      ⚠ 반쪽이 거의 백지면(간지·마지막 홀수 슬라이드) 그 반쪽만 버린다.

    이 모드가 못 하는 것: 한 슬라이드 안의 여러 패널을 나누지 않는다(a/b/c 분해 없음).
      nup 은 **균등 분할**이라 위아래 여백이 다른 레이아웃에서는 경계가 어긋날 수 있다 —
      결과를 눈으로 확인할 것.
    """
    out_dir = OUT_ROOT / slug
    doc = fitz.open(pdf_path)
    found, skipped = [], []
    for pno in range(doc.page_count):
        page = doc[pno]
        d_eff = dpi
        if maxpx:
            long_pt = max(page.rect.width, page.rect.height)
            if long_pt > 0:
                d_eff = min(dpi, max(72, int(maxpx * 72.0 / long_pt)))
        # ── nup 분할 (2-up 자료집) ─────────────────────────────────────
        if nup > 1:
            # ⚠ 2026-08-25 — 여백 자동탐지를 붙였다가 **되돌렸다.** digest 작성 쪽에서
            #   "크롭이 반 슬라이드 어긋난다" 는 보고가 왔지만, fig_3a·fig_15b 를 직접
            #   열어 보니 슬라이드가 온전하고 하단 소번호("1", "26")도 들어 있었다 —
            #   **보고가 틀렸다.** 그리고 흰 띠 신호 자체가 못 믿을 것이었다
            #   (중앙영역 최장 띠 중심이 쪽마다 362/568/316/431 로 제각각).
            #   없는 버그를 고치려 불안정한 탐지기를 넣는 것이 더 나쁘다 → 균등 분할 유지.
            #   레이아웃이 실제로 어긋나는 덱을 만나면 --nup-offset 을 여는 것이 맞다.
            h = page.rect.height / nup
            for k in range(nup):
                clip = fitz.Rect(page.rect.x0, page.rect.y0 + k * h,
                                 page.rect.x1, page.rect.y0 + (k + 1) * h)
                sub = page.get_pixmap(dpi=d_eff, clip=clip)
                sbr = blank_ratio(sub)
                # ⛔ 2026-08-25 (codex D) — `'ab cdef'[2]` 가 **공백**이라 nup=3 에서
                #   라벨이 `1a, 1b, "1 "` 이 됐다. 문자열 슬라이싱 대신 목록으로.
                _SUF = "abcdefgh"
                sublab = f"{pno + 1}{_SUF[k]}" if k < len(_SUF) else f"{pno + 1}_{k}"
                # ⛔ 2026-08-25 (codex D·E) — 여기서 `continue` 로 **슬롯을 버렸다.**
                #   26쪽×2 = 52 슬롯인데 manifest 엔 50개뿐이었고(2a·2b 소멸) 이유가
                #   어디에도 안 남았다. skipped 는 콘솔로만 나가 기록이 아니다.
                #   판정: blank_score 는 **삭제 기준이 아니라 검토 우선순위 점수**다.
                #   전 슬롯·전 PNG 를 남기고, 사람이 확인해야 blank_confirmed 가 된다.
                blank_cand = sbr > keep_blank
                cap = " / ".join(
                    " ".join(b[4].split()) for b in sorted(text_blocks(page), key=lambda b: b[1])
                    if b[4].strip() and clip.y0 <= b[1] < clip.y1)[:900]
                fn = f"fig_{sublab}.png"
                found.append({"key": f"F{sublab}", "kind": "figure", "label": sublab,
                              "slot_id": sublab,
                              "page": pno + 1, "file": fn, "caption": cap,
                              "rotated_deg": 0,
                              "bbox": [round(v, 1) for v in clip],
                              "w": sub.width, "h": sub.height, "dpi": d_eff,
                              "src": Path(pdf_path).name, "blank": round(sbr, 3),
                              "blank_score": round(sbr, 3),
                              # 자동 분류일 뿐 확정 아님 — 확정은 사람만 한다
                              "content_status": "blank_candidate" if blank_cand else "content",
                              "artifact_retained": True,
                              "digest_included": not blank_cand,
                              "reviewed": False,
                              "slide": True, "nup": nup, "nup_index": k})
                if blank_cand:
                    skipped.append((f"F{sublab}", pno + 1,
                                    f"백지 후보({sbr:.3f}) — 보존됨, 검토 대기"))
                if not dry:
                    out_dir.mkdir(parents=True, exist_ok=True)
                    sub.save(out_dir / fn)
                    _shrink(out_dir / fn)
            continue

        pix = page.get_pixmap(dpi=d_eff)
        br = blank_ratio(pix)
        blank_cand = br > keep_blank             # 표지 뒤 백지·간지 — **버리지 않는다**
        # 캡션 = 위에서부터 텍스트 블록을 이어붙인다 (제목 + 첫 불릿이면 충분)
        cap = " / ".join(
            " ".join(b[4].split()) for b in sorted(text_blocks(page), key=lambda b: b[1])
            if b[4].strip())[:900]
        label = str(pno + 1)
        fn = f"fig_{label}.png"
        found.append({"key": f"F{label}", "kind": "figure", "label": label,
                      "slot_id": label,
                      "page": pno + 1, "file": fn, "caption": cap, "rotated_deg": 0,
                      "bbox": [round(v, 1) for v in page.rect],
                      "w": pix.width, "h": pix.height, "dpi": d_eff,
                      "src": Path(pdf_path).name, "blank": round(br, 3),
                      "blank_score": round(br, 3),
                      "content_status": "blank_candidate" if blank_cand else "content",
                      "artifact_retained": True,
                      "digest_included": not blank_cand,
                      "reviewed": False,
                      "slide": True})
        if blank_cand:
            skipped.append((f"F{label}", pno + 1,
                            f"백지 후보({br:.3f}) — 보존됨, 검토 대기"))
        if not dry:
            out_dir.mkdir(parents=True, exist_ok=True)
            pix.save(out_dir / fn)
            _shrink(out_dir / fn)
    doc.close()
    meta = {"slug": slug, "dpi": dpi, "maxpx": maxpx, "mode": "slides", "nup": nup,
            "generated": time.strftime("%Y-%m-%d"),
            "sources": [_relto(Path(pdf_path), relto)], "figures": found}
    if not dry:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "figures.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta, skipped


# ── inbox 자동 매칭 ─────────────────────────────────────────────────────
#   1저자가 `--slug <slug>` 를 그대로 붙여넣어 bash 오류를 냈다(2026-08-06).
#   자리표시자를 직접 채우게 하지 말고, inbox 를 훑어 digest 와 자동으로 짝지어 준다.
INBOX = ROOT / "litdb" / "inbox"
PAPERS = ROOT / "litdb" / "papers"
PDF_MAP = ROOT / "litdb" / "pdf_map.tsv"


def load_map():
    """손으로 지정한 slug ↔ PDF 짝 (litdb/pdf_map.tsv). 자동 매칭보다 **우선**한다.

    ⚠ 왜 필요한가 (2026-08-06): digest 제목이 원제를 의역한 경우가 많아 파일명과 토큰이
      안 겹친다. 문턱을 낮추면 다른 데서 오탐이 터진다(실측: 본문 색인을 넓히면 6건 중
      3건은 붙고 다른 1건은 오히려 밀렸다). 자동으로 안 되는 것만 여기 적는다.
      형식: `<slug>\t<PDF 파일명 일부>`  (# 은 주석). 파일명은 **부분 일치**면 된다.
    """
    if not PDF_MAP.exists():
        return []
    out = []
    for ln in PDF_MAP.read_text(encoding="utf-8").splitlines():
        ln = ln.split("#")[0].strip()
        if not ln or "\t" not in ln:
            continue
        slug, pat = (x.strip() for x in ln.split("\t", 1))
        if slug and pat:
            out.append((slug, pat.lower()))
    return out


def pdf_roots(inbox_dir=""):
    """PDF 를 찾을 곳들 (순서대로).

    ⚠ 왜 업로드 폴더까지 (2026-08-06 1저자 요청 "논문 에이전트 먹이면 자동으로"):
      채팅에 올린 PDF 는 litdb/inbox/ 가 아니라 Claude Code 업로드 폴더에 떨어진다.
      inbox 에만 의존하면 "방금 올린 논문"을 못 찾아 매번 --pdf 로 경로를 줘야 한다.
    """
    out = []
    if inbox_dir:
        out.append(Path(inbox_dir).expanduser())
    else:
        out.append(INBOX)
    env = os.environ.get("CLAUDE_UPLOAD_DIR", "")
    if env:
        out.append(Path(env).expanduser())
    up = Path.home() / ".claude" / "uploads"
    if up.is_dir():                             # 세션별 폴더 — 최근 것부터
        try:
            out += sorted((d for d in up.iterdir() if d.is_dir()),
                          key=lambda d: -d.stat().st_mtime)
        except OSError:
            pass
    seen, uniq = set(), []
    for d in out:
        if d.is_dir() and d not in seen:
            seen.add(d); uniq.append(d)
    return uniq
# SI 판별. ⚠ `si` 를 느슨하게 잡으면 **원소 기호 Si** 를 SI 로 오인한다 — 실측(2026-08-06):
#   "43. Phase stability … of the Li10±1MP2X12 (M = Ge, Si, Sn …)" 이 SI 로 분류돼
#   본문이 사라지고 그림 번호가 전부 S1,S2… 로 잘못 붙었다.
#   그래서 sup/mmc 계열은 느슨하게, **si·esi 는 파일명 구분자(_ - .)로 둘러싸인 때만** 본다
#   (tz4c02029_si_001.pdf ○ / ", Si," ×).
SI_TAG = re.compile(
    r"(?:(?:^|[^a-z])sup(?:p|pl|porting|plementary|plement|pmat)?(?:[^a-z]|$)"
    r"|(?:^|[^a-z])mmc(?:[^a-z]|$)"
    r"|(?:^|[_\-.])e?si(?:[_\-.0-9]|$))", re.I)
STOP = set("""the a an of on in for and or to with by from as at is are was were be been its
their this that these those we our using via toward towards into over under between among
new novel high low high- ultra super study investigation effect effects influence role
based enabling enables enabled behavior behaviour properties property analysis review
paper article letter communication sup supporting information supplementary supplement
""".split())


# ⚠ \b 를 쓰면 안 된다: `_` 가 단어문자라 'Minnmann_2021_J' 에서 연도를 못 잡는다(실측).
#   앞뒤에 **숫자만** 없으면 되고(긴 숫자열 속 우연한 20xx 는 제외), _ - . 공백은 경계로 본다.
YEAR_RE = re.compile(r"(?<![0-9])(?:19|20)\d{2}(?![0-9])")


def _years(t):
    return set(YEAR_RE.findall(t or ""))


def _toks(s):
    """제목/파일명 → 비교용 토큰 집합.

    ⚠ 인접 토큰을 이어붙인 것도 넣는다: 파일명은 구두점이 지워져 `solidstate` 인데
      제목은 `solid-state` 라 그냥 토큰만 쓰면 안 겹친다(실측: inbox #39, #4, #50 미배정).
    """
    s = re.sub(r"[^0-9a-zA-Z]+", " ", s.lower())
    seq = [t for t in s.split() if len(t) > 2 and t not in STOP and not t.isdigit()]
    out = set(seq)
    out |= {a + b for a, b in zip(seq, seq[1:])}
    return out


def _paper_index():
    """slug → (제목 토큰, inbox 번호 or None)."""
    out = {}
    for f in sorted(PAPERS.glob("*.md")):
        if f.name.startswith("_"):
            continue
        head = f.read_text(encoding="utf-8", errors="ignore")[:4000]
        title = next((ln.lstrip("# ").strip() for ln in head.splitlines()
                      if ln.startswith("# ")), f.stem)
        m = re.search(r"inbox\s*#\s*(\d+)", head)
        out[f.stem] = (_toks(title) | _toks(f.stem), int(m.group(1)) if m else None)
    return out


def _idf(papers):
    """토큰 희소도. `batteries`·`lithium` 처럼 어느 논문에나 있는 말은 증거가 못 된다.

    ⚠ 왜 (2026-08-06 실측): `batteries-12-00060-v2.pdf`(MDPI 파일명, 제목 정보 0)가
      살아남은 토큰 `batteries` 하나로 엉뚱한 논문에 "제목 100%" 로 붙었다.
      단순 개수 대신 **희소한 토큰이 맞았는가**로 점수를 매긴다.
    """
    df = {}
    for tt, _n in papers.values():
        for t in tt:
            df[t] = df.get(t, 0) + 1
    n = max(len(papers), 1)
    return df, (lambda t: math.log(1.0 + n / df.get(t, 0.5)))


def match_inbox(inbox=INBOX, min_score=0.45, min_hits=4, rare=3):
    """inbox PDF → slug 매칭. (배정, 미배정) 반환.

    앵커 세 가지: ① digest 메타의 `inbox #NN` ↔ 파일명 맨 앞 번호 (정확), 흔치 않다(160편 중 20).
                 ② 제목 토큰 겹침 — **IDF 가중**(흔한 말은 거의 0점)
                 ③ 그래도 못 찾으면 PDF 1쪽 본문
    """
    papers = _paper_index()
    df, idf = _idf(papers)

    def score(ft, tt):
        """맞은 토큰의 희소도 합 / 파일명 토큰 전체의 희소도 합."""
        den = sum(idf(t) for t in ft)
        if den <= 0:
            return 0.0, set()
        hit = ft & tt
        return sum(idf(t) for t in hit) / den, hit
    bynum = {n: s for s, (_t, n) in papers.items() if n}
    assign, orphan = {}, []
    # ⚠ rglob: 논문은 보통 주제·교수님별 하위 폴더로 나뉘어 있다(2026-08-06 1저자 폴더 실측).
    #   최상위만 보면 한 편도 못 찾는다. 숨김/휴지통성 폴더는 건너뛴다.
    manual = load_map()
    # 지도의 오타가 조용히 묻히지 않게 — 없는 slug / 아무 파일도 못 맞춘 패턴을 보고한다
    bad_slug = [s for s, _pat in manual if not (PAPERS / f"{s}.md").exists()]
    used = set()

    # ⚠ **번호가 유일할 때만 번호를 쓴다** (2026-08-06 1저자 발견).
    #   폴더가 주제별로 나뉘어 있고(DEM 논문/·DFT 먹인 논문/·이상욱 교수님/…) **폴더마다 01 부터
    #   다시 매겨진다**. 그래서 `#33` 이 서로 다른 논문 두 편을 가리켰고, 둘 다 같은 slug 로 붙어
    #   argyrodite 논문 그림 목록에 DEM 그림 20장이 섞였다(adeli2019: 37장 중 20장이 남의 것,
    #   같은 라벨끼리 덮어써서 원래 Fig 1 은 사라졌다). 전체 112편 중 19편이 이 상태였다.
    #   → 번호가 여러 폴더에서 겹치면 번호는 열쇠가 아니다. 제목 토큰으로만 판정한다.
    _num_cores = {}
    for _p in inbox.rglob("*.pdf"):
        if any(d.startswith((".", "~$")) or d in ("$RECYCLE.BIN", "node_modules")
               for d in _p.relative_to(inbox).parts[:-1]):
            continue
        if (mm := re.match(r"\s*(\d+)\s*[.)]", _p.stem)):
            core = re.sub(r"^\s*\d+\s*[.)]\s*", "", _p.stem)
            core = SI_TAG.sub(" ", core).strip().lower()[:45]   # 같은 논문의 SI 판본은 한 편으로
            _num_cores.setdefault(int(mm.group(1)), set()).add(core)
    dup_nums = {n for n, cores in _num_cores.items() if len(cores) > 1}
    for p in sorted(inbox.rglob("*.pdf")):
        if any(d.startswith((".", "~$")) or d in ("$RECYCLE.BIN", "node_modules")
               for d in p.relative_to(inbox).parts[:-1]):
            continue
        name = p.stem
        num = int(m.group(1)) if (m := re.match(r"\s*(\d+)\s*[.)]", name)) else None
        si = bool(SI_TAG.search(name))
        slug, why = None, ""
        low = str(p.relative_to(inbox)).lower()
        for m_slug, pat in manual:            # ① 손으로 지정한 것이 최우선
            if pat in low:
                slug, why = m_slug, "수동 지정"
                used.add(pat)
                break
        if slug:
            pass
        elif num is not None and num in bynum and num not in dup_nums:
            slug, why = bynum[num], f"inbox #{num}"
        else:
            core = re.sub(r"^\s*\d+\s*[.)]\s*", "", name)
            ft = _toks(core)
            fyears = _years(core)
            need = min(min_hits, len(ft))
            best, bs = None, 0.0
            for s, (tt, _n) in papers.items():
                # ⚠ 연도가 어긋나면 같은 저자의 **다른 논문**이다 (2026-08-06 실측:
                #   'Minnmann_2021_J.Electrochem.Soc' 이 minnmann2024 digest 에 100% 로 붙었다
                #   — 파일명에 남은 토큰이 'minnmann' 하나뿐이라 만점이 나왔다).
                sy = _years(s)
                if sy and fyears and not (sy & fyears):
                    continue
                sc, hit = score(ft, tt)
                if len(hit) < need or sc <= bs:
                    continue
                # 토큰이 min_hits 에 못 미치면(ECERD2600097 처럼 짧은 파일명) **희소한**
                # 토큰이 맞았을 때만, 그것도 **거의 다 맞았을 때만** 인정한다.
                #   ⚠ 느슨하면 'Minnmann_2021_J.Electrochem.Soc'(digest 없는 논문)가
                #     electrochem/soc 몇 개로 엉뚱한 digest 에 56% 로 붙는다 (2026-08-06 실측).
                if len(hit) < min_hits and not (
                        sc >= 0.75 and any(df.get(t, 0) <= rare for t in hit)):
                    continue
                best, bs = s, sc
            if best and bs >= min_score:
                slug, why = best, f"제목 {bs:.0%}"
        if slug:
            assign.setdefault(slug, {"main": [], "si": [], "why": why})
            assign[slug]["si" if si else "main"].append(p)
        else:
            orphan.append((p, si))

    # 파일명이 출판사 해시인 것들(admi202200011sup0001suppmat.pdf, 1s2.0S…mmc1.pdf)은
    # 이름으로는 못 잡는다 → **1쪽 본문**을 읽어 한 번 더 시도한다.
    still = []
    for p, si in orphan:
        try:
            with fitz.open(p) as d:
                head = d[0].get_text()[:600] if d.page_count else ""
        except Exception:
            head = ""
        ft = _toks(head)
        best, bs = None, 0.0
        for s, (tt, _n) in papers.items():
            # 여긴 **제목 쪽** 기준으로 본다 (1쪽 본문이 제목보다 훨씬 길다)
            sc, hit = score(tt, ft)
            if len(hit) >= 5 and sc > bs:
                best, bs = s, sc
        if best and bs >= 0.45:
            assign.setdefault(best, {"main": [], "si": [], "why": f"1쪽 본문 {bs:.0%}"})
            assign[best]["si" if si else "main"].append(p)
        else:
            still.append((p, si))
    dead = [(s, pat) for s, pat in manual if pat not in used]
    if bad_slug or dead:
        print("⚠ litdb/pdf_map.tsv 점검")
        for s in bad_slug:
            print(f"   없는 slug: {s}")
        # 일부 폴더만 훑을 땐 대부분 안 맞는 게 정상이라 목록을 줄여 낸다
        for s, pat in dead[:10]:
            print(f"   아무 PDF 도 못 맞춘 패턴: {s}  ←  '{pat[:52]}'")
        if len(dead) > 10:
            print(f"   … 외 {len(dead)-10}개 (이 폴더에 그 PDF 가 없으면 정상)")
        print()
    return assign, still


def _relto(p, base):
    """inbox 기준 상대경로 (없으면 파일명만)."""
    p = Path(p)
    if base:
        try:
            return str(p.relative_to(base))
        except ValueError:
            pass
    return p.name


def _show(p, box, width=76):
    """inbox 기준 상대경로. 길면 **파일명 쪽을** 줄인다 — 어느 하위 폴더였는지가 더 중요하다."""
    t = _relto(p, box)
    if len(t) <= width:
        return t
    head, _, tail = t.rpartition("/")
    keep = width - len(head) - 2
    return (head + "/" + tail[:max(keep, 12)] + "…") if head and keep > 12 else t[:width - 1] + "…"


def _read_plan(slug, meta, top=8):
    """**에이전트가 다음에 할 일**을 출력에 박아 넣는다.

    ⚠ 왜 (2026-08-06 1저자 요청): "논문 먹이면 저절로 되게". 규칙을 에이전트 프롬프트에만
      적어두면 잊는다. 자른 직후 화면에 '이 파일들을 Read 하라'가 경로째로 찍혀 있으면
      그게 다음 행동이 된다. 사람이 볼 때도 어느 그림부터 볼지 안내가 된다.
    표(tab_*)는 뺀다 — 글자라서 이미지로 읽는 것보다 PDF 텍스트가 정확하다.
    """
    figs = [r for r in meta["figures"] if r["kind"] != "table"]
    if not figs:
        return
    main = [r for r in figs if not r["label"].startswith("S")]
    si = [r for r in figs if r["label"].startswith("S")]
    pick = (main + si)[:top]
    ntab = len(meta["figures"]) - len(figs)
    print()
    print("┌─ 다음 단계 (필수) — 잘라낸 그림을 **Read 로 실제로 본다** ─────────────")
    print("│  캡션만 읽고 쓰면 축·단위·마커 위치를 지어내게 된다. 보고 나서 digest 를 쓴다.")
    for r in pick:
        cap = r["caption"][:58].replace("\n", " ")
        print(f"│  Read litdb/figures/{slug}/{r['file']}   ({cap}…)")
    if len(figs) > top:
        print(f"│  … 본문 그림 {len(main)} + SI {len(si)} 중 위 {len(pick)}장이 우선. "
              f"나머지는 필요할 때만.")
    if ntab:
        print(f"│  표 {ntab}장(tab_*.png)은 이미지로 안 읽는다 — PDF 텍스트가 정확하다.")
    print("│  본 그림에서만 읽은 값은 digest 에 `figure-read ≈` 로 표시하고,")
    print("│  무엇을 보고 무엇을 안 봤는지 사용자에게 밝힌다.")
    print("└──────────────────────────────────────────────────────────────────")


def _report(slug, meta, skipped, dry):
    print(f"=== {slug} — {len(meta['figures'])}개 추출"
          f"{' (dry-run, 안 씀)' if dry else ''}")
    print("key    p   크기         공백  캡션")
    for r in meta["figures"]:
        print(f"{r['key']:<6} {r['page']:<3} {r['w']}x{r['h']:<7} "
              f"{r['blank']:.2f}  {r['caption'][:64]}")
    if skipped:
        print(f"--- 제외 {len(skipped)}건 (오탐 방지)")
        for k, p, why in skipped[:18]:
            print(f"  {k:<6} p{p:<3} {why}")
    dup = meta.get("duplicate_labels") or []
    if dup:                                    # 묶음마다 한 줄 — 종전엔 이 경로가 앞 크롭을 말없이 지웠다 (2026-12-01)
        print(f"--- ⚠ 같은 번호 캡션 {len(dup)}묶음 — 크롭은 다 남겼다 (큰 크롭 = 본 키 · 나머지 = 쪽 꼬리표) · "
              f"어느 쪽이 본문의 그 번호인지 확인할 것")
        for g in dup:
            print(f"  {g['keys'][0]:<6} " + " · ".join(f"{k} p{p} {f}" for k, p, f in zip(g["keys"], g["pages"], g["files"])))
    miss = meta.get("missing_labels") or []
    if miss:                                   # 18 행 제한 없이 전부 — 놓친 그림은 묻히면 안 된다
        print(f"--- ⚠ 번호 공백·끝 번호·놓친 캡션 후보 {len(miss)}건 — 조용히 넘기지 말고 확인할 것 "
              f"(손으로 자르면 figures.json 에 manual_crop 사유)")
        for m in miss:
            sk = f" · 제외: {'; '.join(m['skipped'][:2])}" if m["skipped"] else ""
            nm = m["near_miss"][0] if m["near_miss"] else None
            rf = f" · 본문 참조 {' '.join(m['refs'])}" if m.get("refs") else ""
            print(f"  {m['key']:<6} {m['why']}{sk}{rf}"
                  + (f" · 후보 p{nm['page']}: {nm['text'][:56]!r}" if nm else ""))
    if not dry:
        print(f"→ litdb/figures/{slug}/  (figures.json 포함)")
        _read_plan(slug, meta)


def suggest(inbox):
    """그림이 없는 digest × 짝 못 찾은 PDF → **후보 표**를 만들어 준다.

    자동 매칭이 못 붙인 것을 손으로 채우기 쉽게, pdf_map.tsv 에 그대로 붙일 수 있는
    형태로 낸다. 사람이 보고 틀린 줄만 지우면 된다.
    """
    papers = _paper_index()
    df, idf = _idf(papers)
    have = {d.name for d in OUT_ROOT.iterdir()
            if d.is_dir() and (d / "figures.json").exists()} if OUT_ROOT.is_dir() else set()
    assign, orphan = match_inbox(inbox)
    pool = [p for p, _si in orphan]
    todo = [s for s in papers if s not in have and s not in assign]
    print(f"=== 후보 제안: 그림 없는 digest {len(todo)}편 × 짝 못 찾은 PDF {len(pool)}개\n")
    print("# 아래를 litdb/pdf_map.tsv 에 붙이고 **틀린 줄은 지운다** (slug<TAB>파일명 일부)")
    n = 0
    for s in sorted(todo):
        tt = papers[s][0]
        best = []
        for p in pool:
            ft = _toks(re.sub(r"^\s*\d+\s*[.)]\s*", "", p.stem))
            den = sum(idf(t) for t in ft)
            hit = ft & tt
            sc = (sum(idf(t) for t in hit) / den) if den else 0
            if sc > 0.12:
                best.append((sc, p))
        best.sort(key=lambda x: -x[0])
        if not best:
            continue
        n += 1
        for sc, p in best[:3]:
            mark = "" if sc >= 0.3 else "#  ⚠낮음 "
            print(f"{mark}{s}\t{p.stem[:74]}   # {sc:.0%}")
        print()
    print(f"# 후보가 있는 digest {n}편 — 나머지는 PDF 가 이 폴더에 없다")
    return 0


REFRESH_TIMEOUT = 1800.0                       # --refresh 의 편 하나 dry 비교 제한 (초 · `--refresh_timeout`) — 편마다 fork 자식 (`_timed`) 에서 돈다


REFRESH_BBOX_TOL = 2.0    # pt — --refresh 미리보기: 같은 키의 크롭 영역이 (네 변 중 하나라도) 이만큼 넘게 옮겨 가면 '영역 바뀜' (12-08)


def _dry_count(pdfs, slug, dpi, maxpx):
    """refresh 의 자식 몫 — dry 추출의 그림마다 (키 · 영역) 만 부모에게 돌려준다 (meta 통째보다 가볍다).
    키가 있어야 장수가 같아도 바뀐 장 (더한 키 · 뺀 키) 을 이름으로 보이고, 영역으로 같은 키의 크롭이 옮겨 갔는지 본다
    (12-08 lab 미리보기: liu2025 +6 · vanberkel2026 +2 가 **어느 장**인지 장수만으로는 몰랐다)."""
    meta, _sk = extract(pdfs, slug, dry=True, dpi=dpi, maxpx=maxpx)
    return [(str(f.get("key")), tuple(f.get("bbox") or ())) for f in meta["figures"]]


def _key_diff(old, new):
    """(더한 키 · 뺀 키) — 키 목록 둘의 다중집합 차 (같은 키가 두 번이면 두 번 센다) · 각각 정렬."""
    a, b = Counter(old), Counter(new)
    return sorted((b - a).elements()), sorted((a - b).elements())


def _moved_keys(ofigs, got, tol=None):
    """같은 키 (옛 색인 · 새 dry 에 한 번씩) 의 크롭 영역이 tol pt 넘게 옮겨 간 키 → 정렬 목록.
    ⛔ 안 보는 것: 손 크롭 · 손 고침 (manual_crop · recrop — 손으로 정한 영역이라 다른 게 정상) · 영역이 없는 옛 행 ·
      같은 키가 두 번 이상인 행 (어느 것끼리 견줄지 모른다) · 쪽 번호 · 해상도 (영역만 본다)."""
    tol = REFRESH_BBOX_TOL if tol is None else tol
    oc, nc = Counter(str(f.get("key")) for f in ofigs), Counter(k for k, _b in got)
    nb = dict(got)
    out = []
    for f in ofigs:
        k = str(f.get("key"))
        if oc[k] != 1 or nc.get(k) != 1 or _marked(f.get("manual_crop")) or _marked(f.get("recrop")):
            continue
        ob, b = f.get("bbox"), nb[k]
        if not isinstance(ob, (list, tuple)) or len(ob) != 4 or len(b) != 4:
            continue
        try:
            far = max(abs(float(x) - float(y)) for x, y in zip(ob, b)) > tol
        except (TypeError, ValueError):            # 숫자가 아닌 옛 영역 — 견주지 않는다 (부모에서 돌아 예외면 표 전체가 죽는다)
            continue
        if far:
            out.append(k)
    return sorted(out)


def _keys_txt(tag, ks, cap=8):
    """' · 더함 f2 fS3' 꼴 (cap 넘으면 ' …') · 빈 목록이면 ''."""
    return f" · {tag} {' '.join(ks[:cap])}{' …' if len(ks) > cap else ''}" if ks else ""


def refresh(box, apply_it=False, dpi=300, maxpx=3000, force=False, timeout=None):
    """추출기를 고친 뒤 **결과가 달라지는 논문만** 골라 다시 뽑는다.

    ⚠ 왜 (2026-08-06): 전체 재생성은 PNG 가 통째로 새 blob 이 되어 .git 이 한 번에
      수백 MB 늘어난다(실측: 재생성 4회에 .git 972 MB). 고친 규칙이 실제로 영향을 준
      논문만 다시 뽑으면 히스토리가 그만큼만 는다.
    먼저 dry-run 으로 **키** 를 비교해 표를 내고, --apply 를 줘야 실제로 덮어쓴다.

    키 단위 (2026-12-08 lab 미리보기 뒤): 종전엔 장수만 견줘서 ① 한 장 빠지고 한 장 생겨 장수가 같은 편은 **표에 안 나왔고**
      ② +6 · +2 가 어느 장인지 몰라 --apply 전에 판단할 수 없었다. 이제 옛 색인과 dry 의 키 다중집합이 다르면 재추출 대상이고,
      표 줄에 '· 더함 <키…> · 뺌 <키…>' 를 단다 (8 개 넘으면 '…').
      키는 같고 크롭 영역만 REFRESH_BBOX_TOL pt 넘게 옮겨 간 편은 **재추출 대상이 아니다** — 따로 'ℹ 영역만 옮겨 간 편' 으로 알린다
      (추출기 고침이 멀쩡한 크롭을 건드렸는지 보는 회귀 신호 · --apply 는 안 건드린다 · 한 편만 다시 뽑으려면 --slug).

    편마다 자식 (2026-12-08 lab 실측): 45 편 dry 비교가 한 편의 PyMuPDF 안 SIGSEGV 로 **통째로** 죽었다 (rc 139 · 표 없음 ·
      예외가 아니라 신호라 아래 except 가 못 잡는다). 이제 편마다 `_timed` 자식에서 돌리고, 죽거나 timeout 초
      (`--refresh_timeout` · 기본 REFRESH_TIMEOUT) 를 넘은 편은 '비교 못 한 편' 으로 따로 적은 뒤 나머지로 표를 낸다 —
      그 편은 표에 없으니 --apply 도 안 건드린다 · 하나라도 있으면 반환 5 (표는 냈지만 빠진 편이 있다).
      자식 안에서는 faulthandler 가 켜져 죽은 자리의 파이썬 스택이 stderr 에 남는다.
    ⛔ 못 하는 것: fork 가 없는 곳 (Windows 원판 파이썬) 에서는 `_timed` 가 이 프로세스에서 돌려 예전처럼 한 편의 SIGSEGV 가 전체를 죽인다 ·
      --apply 의 실제 추출 (렌더 · 쓰기) 은 이 프로세스에서 돈다 — dry 를 넘긴 편이 실제 추출에서 죽으면 그 편 폴더는 지운 채 멈춘다
      (`git checkout -- litdb/figures/<slug>` 로 되돌린다) · 비교 못 한 편을 다시 돌리지 않는다 (사람이 그 편만 따로 본다) ·
      timeout 이 0 이하면 거부한다 (반환 2 · 0 은 `_timed` 에서 '자식 없이 이 프로세스' 라 격리가 조용히 빠진다) ·
      키 · 영역만 본다 — 같은 키의 쪽 · 캡션 글 · 해상도만 바뀐 편은 안 잡는다 · 영역만 옮겨 간 편은 알리기만 한다 (다시 안 뽑는다).
    """
    tmo = REFRESH_TIMEOUT if timeout is None else timeout
    if not tmo or tmo <= 0:
        print(f"⛔ --refresh_timeout {tmo!r} 거부 — 0 보다 커야 편마다 자식 프로세스에서 돈다 (0 이면 격리 없이 이 프로세스)")
        return 2
    assign, _o = match_inbox(box)
    todo = [d for d in sorted(OUT_ROOT.glob("*/figures.json")) if d.parent.name in assign]
    print(f"훑는 중… PDF 가 있는 {len(todo)}편을 dry-run 으로 비교한다 "
          f"(렌더링은 안 하지만 쪽 분석은 실제와 같아 몇 분 걸린다 · 편마다 자식 프로세스 · 한 편 {tmo:g} s 제한)")
    rows, lost, moved = [], [], []
    for k, d in enumerate(todo, 1):
        slug = d.parent.name
        v = assign[slug]
        # 진행이 보이게 — 안 그러면 몇 분 동안 화면이 멈춘 것처럼 보인다
        print(f"\r  [{k}/{len(todo)}] {slug[:52]:<52}", end="", flush=True)
        try:
            ofigs = [f for f in json.loads(d.read_text(encoding="utf-8")).get("figures", []) if isinstance(f, dict)]
            oldk = [str(f.get("key")) for f in ofigs]
        except (OSError, ValueError, AttributeError):
            ofigs, oldk = [], None                   # 못 읽는 색인 — 견줄 키가 없다 (종전과 같이 재추출 대상 · 옛 장수 -1)
        old = len(oldk) if oldk is not None else -1
        pdfs = [str(q) for q in v["main"] + v["si"]]
        try:
            got = _timed(_dry_count, tmo, pdfs, slug, dpi, maxpx)
        except _CandTimeout as e:
            lost.append((slug, f"시간 초과 ({e})"))
            print(f"\n   ⏱ {slug}: 시간 초과 ({e}) — 비교 못 함")
            continue
        except Exception as e:
            lost.append((slug, f"{type(e).__name__}: {e}"))
            print(f"\n   ⛔ {slug}: {type(e).__name__}: {e} — 비교 못 함")
            continue
        newk = [kk for kk, _b in got]
        add, rem = _key_diff(oldk or [], newk)
        mv = _moved_keys(ofigs, got)
        if oldk is None or add or rem:
            rows.append((slug, old, len(newk), pdfs, add, rem, mv))
        elif mv:
            moved.append((slug, len(newk), mv))
    print(f"\r{' ' * 68}\r", end="")
    print(f"=== 재추출 대상: {len(rows)}편 (PDF 가 있는 {len(todo)}편 중 · 비교 못 함 {len(lost)})")
    if lost:
        print(f"⚠ 비교 못 한 편 {len(lost)} — 자식 프로세스에서 죽거나 시간을 넘었다 (아래 표에 없다 · --apply 도 안 건드린다 · 반환 5):")
        for slug, why in lost:
            print(f"   {slug[:56]:<56} {why}")
    rc_ok = 5 if lost else 0
    # ⛔ 키가 달라진 논문을 고르므로 **손으로 한 장 보탠 논문이 골라진다** (2026-09-27, qin2026 f8 · 그때는 장수).
    #   가드에 걸리는 논문은 표에 🔒 로 보이고, --apply 에서도 건너뛴다 (--force_clean 로만 넘김).
    block = {slug: clean_blockers(slug, pdfs) for slug, _o, _n, pdfs, *_r in rows}
    for slug, old, new, _p, add, rem, mv in rows:
        lost, hand = block[slug]
        lock = f"  🔒 손작업 {len(hand)} · 원본 빠짐 {len(lost)}" if (lost or hand) else ""
        print(f"   {slug[:56]:<56} {old:>3} → {new:>3}  ({new-old:+d})"
              f"{_keys_txt('더함', add)}{_keys_txt('뺌', rem)}{_keys_txt('영역 바뀜', mv)}{lock}")
    if moved:
        print(f"ℹ 키는 같고 영역만 옮겨 간 편 {len(moved)} — 재추출 대상 아님 (--apply 도 안 건드린다 · 한 편만 다시 뽑으려면 --slug) · "
              f"같은 키 크롭이 {REFRESH_BBOX_TOL:g} pt 넘게 옮겨 감 (손 크롭 · 손 고침은 안 봄):")
        for slug, n, mv in moved:
            print(f"   {slug[:56]:<56} {n:>3}장 중 {len(mv)}{_keys_txt('영역 바뀜', mv)}")
    if not rows:
        print("   바뀌는 게 없다 — 다시 뽑을 필요 없음" + (" (비교 못 한 편은 모른다)" if lost else ""))
        return rc_ok
    if not apply_it:
        print("\n※ 표만 냈다. 실제로 덮어쓰려면 --apply 를 붙인다.")
        return rc_ok
    print()
    for i, (slug, _o, _n, pdfs, *_r) in enumerate(rows, 1):
        print(f"[{i}/{len(rows)}] {slug}")
        lost, hand = block[slug]
        if (lost or hand) and not force:
            print(f"   ⛔ 건너뜀 — 손작업 {len(hand)} · 원본 빠짐 {len(lost)} "
                  "(`--slug <slug> --clean` 으로 목록 확인, 버릴 때만 --force_clean)\n")
            continue
        shutil.rmtree(OUT_ROOT / slug, ignore_errors=True)
        meta, skipped = extract(pdfs, slug, dpi=dpi, maxpx=maxpx, relto=box)
        _report(slug, meta, skipped, dry=False)
        print()
    return rc_ok if _write_sources_index() else 3


def _write_sources_index(force=False):
    """slug → 원본 PDF (inbox 상대경로) 한눈 색인.

    PDF 본체는 repo 에 없으므로(저작권·용량), **어디서 왔는지**만이라도 추적 가능하게 둔다.
    figures.json 마다 들어 있는 sources 를 모아 litdb/figures/_sources.json 로 쓴다.

    ⛔ 2026-11-29 — 일부만 보이는 작업 폴더 (다른 세션이 켠 sparse-checkout) 에서 이 함수가 돌아
      **보이는 폴더만으로** 색인을 덮어썼다: 679 편 → 몇 편 (5,033 줄 사라짐 · 오류 없음 · 조용히 틀린 경로).
      그래서 기존 색인의 편이 디스크에서 한꺼번에 많이 사라졌으면 (5 편 넘게 · 10 % 넘게) **쓰지 않는다**.
      한두 편 지우는 정상 정리는 그대로 된다. 정말 크게 줄이려면 force=True 또는 LITDB_FORCE_SOURCES=1.
    반환: True = 썼다 (또는 쓸 것이 없다) · False = 거부했다 → 호출부가 0 이 아닌 종료 코드로 알린다.
    """
    idx = {}
    for j in sorted(OUT_ROOT.glob("*/figures.json")):
        try:
            m = json.loads(j.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        idx[m.get("slug", j.parent.name)] = {"pdfs": m.get("sources", []),
                                             "figures": len(m.get("figures", [])),
                                             "generated": m.get("generated")}
    path = OUT_ROOT / "_sources.json"
    old = {}
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            old = {}                          # 깨진 색인은 지켜 줄 것이 없다 — 새로 쓴다
        if not isinstance(old, dict):
            old = {}
    lost = sorted(set(old) - set(idx))
    if (idx and len(old) >= 20 and len(lost) > max(5, 0.1 * len(old))
            and not force and not os.environ.get("LITDB_FORCE_SOURCES")):
        print(f"⛔ litdb/figures/_sources.json 을 쓰지 않았다 — 기존 {len(old)} 편 중 {len(lost)} 편의 폴더가 "
              f"디스크에 안 보인다 (예: {', '.join(lost[:3])}). 일부만 보이는 작업 폴더 "
              "(sparse-checkout · 덜 받은 clone) 일 수 있다 — `git sparse-checkout list` 로 확인한다. "
              "정말 줄이려면 LITDB_FORCE_SOURCES=1.", file=sys.stderr)
        return False
    if idx:
        path.write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        print(f"→ litdb/figures/_sources.json  ({len(idx)}편: 어느 PDF 에서 왔는지 색인)")
    return True


# 경계 블록의 종류 — **고정 어휘** (`--why` 가 찍는 말 · `--why_gaps` 보고 파일의 limit_kind · 2026-12-02)
BOUND_KINDS = {"page_edge": "쪽 끝 24 pt (경계 블록 없음)", "caption": "캡션",
               "prose": "산문 (낱말 수)", "band": "머리글 띠"}


def _bound_kind(b):
    """경계 블록 → BOUND_KINDS 의 열쇠 (None = 쪽 위 · 아래 24 pt). is_prose 가 경계로 받는 세 갈래 (캡션 · 낱말 수 · 머리글 띠)."""
    if b is None:
        return "page_edge"
    t = " ".join((b[4] or "").split())
    return "caption" if is_caption(t) else ("prose" if len(t.split()) >= 8 and len(t) >= 45 else "band")


def _bound_why(b, pr):
    """경계 블록이 왜 경계인가 — '캡션' · '산문 (낱말 수)' · '머리글 띠' · None = 쪽 위 · 아래 24 pt."""
    k = _bound_kind(b)
    if b is None:
        return BOUND_KINDS[k]
    return f"{BOUND_KINDS[k]} {' '.join((b[4] or '').split())[:56]!r}"


def _why_caption(page, blocks, cap, kind, detail=False, weak_order=("up", "down")):
    """캡션 하나의 `--why` 진단 → dict (why() 가 찍고 `--why_gaps` 가 `_why_json` 으로 보고 파일에 싣는다 · 계산은 이 한 곳).

    extract 와 같은 블록 (page_blocks 를 부르는 쪽이 준다) · 같은 병합 (merge_caption) · 같은 위 · 아래 영역 (_side_rect · diag) ·
    같은 최종 크롭 (region_for · 그림 · 도식만) 이다. detail = 성공해도 쪽 그래픽 · 캡션 위 그래픽 · 앞뒤 블록 · 캡션 회전까지
    (`--why_key`) — 실패 (ok 거짓) 면 늘 담는다.
    2026-12-08 — 강한 판정이 위 · 아래 · 옆 다 못 넘은 그림 · 도식은 약한 판정 (`_gfx_ok`) 을 위 · 아래 영역마다 재서 쪽 diag 에 'weak'
      ({ink, thin, dots, items, ok}) 를 싣고, weak_order 차례로 처음 통과한 쪽을 최종 크롭 · ok 로 삼는다 (r['weak'] = 재료 + side).
    ⛔ 못 하는 것: 표의 최종 크롭 (문서 단위 다수결 · 표 검출은 extract 의 첫 바퀴) · 옆캡션 (_beside_rect) 의 막힌 사유 ·
      '거의 백지' (렌더해야 안다 — extract 가 판정한다) · 약한 그림의 **방향 다수결** (extract 는 문서의 강한 판정이 통과한 쪽을 세어
      아래가 많으면 아래부터 본다 · 여기는 캡션 하나만 보므로 weak_order (기본 위부터) — 캡션이 그림 위인 SI 에서 extract 와 다를 수 있다).
    """
    cr, captxt = merge_caption(blocks, cap)
    du, dw = {}, {}
    up, ui, ud = _side_rect(page, tuple(cr), blocks, up=True, diag=du, tight=kind != "table")
    dn, di, dd = _side_rect(page, tuple(cr), blocks, up=False, diag=dw, tight=kind != "table")
    ok = (up is not None and (ui or ud >= 6)) or (dn is not None and (di or dd >= 6))
    inf, weak = {}, None
    final = region_for(page, tuple(cr), kind, blocks, info=inf)[0] if kind != "table" else None
    if inf.get("side") == "beside":                     # 옆캡션이 강한 판정으로 통과 — extract 도 그 크롭을 낸다 (12-08 · 종전엔 ok 거짓으로 찍혔다)
        ok = True
    if kind != "table" and inf.get("side") is None:     # 강한 판정이 다 못 넘었다 → 약한 판정 (extract 의 `_weak_region` 과 같은 영역)
        by = {"up": (up, ui, ud, du), "down": (dn, di, dd, dw)}
        for nm in weak_order:
            rect_, ni_, nd_, dg = by[nm]
            if rect_ is None:
                continue
            d = {}
            if _gfx_ok(page, rect_, ni_, nd_, diag=d) and weak is None:
                weak, ok = {k: v for k, v in d.items() if k != "ok"}, True
                final = _weak_tight(page, rect_, blocks) if not (ni_ or nd_) else rect_   # extract `_weak_region` 과 같다
                weak["side"] = nm
            dg["weak"] = d
        if weak is None:                                # 옆 영역의 약한 판정 (extract `_weak_region` 의 마지막 차례와 같다 · 12-08)
            bs, bi, bd = _beside_rect(page, tuple(cr), blocks)
            d = {}
            if bs is not None and _gfx_ok(page, bs, bi, bd, diag=d):
                weak, ok = {k: v for k, v in d.items() if k != "ok"}, True
                final = _weak_tight(page, bs, blocks) if not (bi or bd) else bs
                weak["side"] = "beside"
    r = {"ok": ok, "kind": kind, "cap": cap, "merged": cr, "caption": captxt, "page_rect": page.rect,
         "sides": (("위", up, ui, ud, du), ("아래", dn, di, dd, dw)),
         "final": final, "weak": weak,
         "detail": bool(not ok or detail)}
    if r["detail"]:
        g = graphics(page)
        above = [x for _k, x in g if x.y1 <= cr.y0 + 1 and x.get_area() < 0.5 * page.rect.get_area()]
        ua = None
        if above:
            ua = fitz.Rect(above[0])
            for x in above[1:]:
                ua |= x
        fig_up, fig_dn = du.get("fig_all") or set(), dw.get("fig_all") or set()   # 캡션 위 블록은 위 방향 판정으로
        top = min(du.get("lim", cr.y0), cr.y0 - 260) if detail else cr.y0 - 260   # detail: 위 경계부터 (큰 그림도 다 보이게)
        near = [b for b in sorted(blocks, key=lambda b: b[1]) if top - 10 <= b[1] < cr.y0 + 260]
        marks = [(b, "그림안" if tuple(b[:4]) in (fig_up if b[1] < cr.y0 else fig_dn)
                  else ("경계" if is_prose(b, page.rect) else "라벨")) for b in near]
        r.update(graphics=g, above=above, above_union=ua, near=marks,
                 rotated_deg=caption_rotation(page, tuple(cr)))   # get_text('dict') 가 비싸서 detail 때만
    return r


def _r1(x):
    """Rect · 튜플 → [x0, y0, x1, y1] (소수 1 자리) · None 은 None."""
    return None if x is None else [round(float(v), 1) for v in tuple(x)[:4]]


def _why_json(r):
    """`_why_caption` 결과 → 보고 파일용 dict (같은 값을 글 대신 칸으로 · 쪽 좌표는 pt)."""
    out = {"ok": bool(r["ok"]), "caption_block": _r1(r["cap"]), "merged": _r1(r["merged"]),
           "caption": r["caption"][:200], "page_rect": _r1(r["page_rect"]), "final": _r1(r["final"])}
    if r.get("weak"):                          # 약한 판정으로 통과 (2026-12-08) — 그 쪽 · 재료
        out["weak"] = dict(r["weak"])
    for nm, rect, ni, nd, dg in r["sides"]:
        side = {"limit_y": round(dg["lim"], 1) if "lim" in dg else None,
                "limit_kind": _bound_kind(dg.get("by")) if "lim" in dg else None,
                "limit_text": " ".join((dg["by"][4] or "").split())[:80] if dg.get("by") is not None else None,
                "fig_text": [" ".join((b[4] or "").split())[:40] for b in (dg.get("fig") or [])[:4]],
                "rect": _r1(rect), "img": int(ni), "draw": int(nd), "widen": dg.get("widen")}
        if dg.get("weak"):                     # 약한 판정 재료 {ink, thin, dots, items, ok} (2026-12-08 · 강한 판정을 못 넘은 쪽만)
            side["weak"] = dict(dg["weak"])
        if "lim" in dg:                        # 그래픽에 맞추기 전 빈 높이 (경계 ↔ 캡션 · _side_rect 가 ±2 pt 를 뺀다)
            side["space"] = round((r["merged"].y0 - dg["lim"] if nm == "위" else dg["lim"] - r["merged"].y1) - 4, 1)
        out["up" if nm == "위" else "down"] = side
    if r["detail"]:
        out.update(graphics_on_page=len(r["graphics"]), graphics_above=len(r["above"]),
                   above_union=_r1(r["above_union"]), rotated_deg=r["rotated_deg"])
    return out


def why(slug, pdfs, key=None):
    """왜 그 그림이 버려졌는지 (또는 짧게 잘렸는지) 좌표째로 — 원인을 눈으로 본다.

    캡션은 찾았는데 위/아래 어느 쪽도 36 pt 를 못 넘으면 버린다. 그 판단에 쓰인
    병합 캡션 bbox·경계선·후보 사각형·주변 그래픽을 전부 찍는다.
    2026-12-01 — 캡션마다 **경계를 만든 블록** (산문 · 캡션 · 머리글 띠) · 경계로 안 쓴 그림 안 글 · 옆 단 넓힘 (또는 막힌 사유) ·
      extract 와 같은 길로 낸 **최종 크롭** 을 찍는다. key (`--why_key f2`) 를 주면 그 캡션만 · 그리고 성공해도 캡션 앞뒤 블록 ·
      그래픽까지 찍는다 (lu2024 Fig. 2 처럼 '잘리긴 했는데 일부만' 인 그림은 종전 출력 (실패 때만 블록 목록) 으로 원인이 안 보였다).
    2026-12-02 — 계산은 `_why_caption` 으로 옮겼다 (`--why_gaps` 가 같은 진단을 보고 파일에 싣는다) · 여기는 찍기만 한다.
      캡션이 누운 쪽 (90°) 이면 한 줄 더 찍는다 (detail 때만 잰다).
    ⛔ 못 하는 것: 표의 최종 크롭은 안 찍는다 (문서 단위 다수결 · 표 검출이 extract 의 첫 바퀴에 있다) · 옆캡션 (_beside_rect) 의
      막힌 사유는 안 찍는다 (최종 크롭으로만 보인다).
    """
    _typo_reset()                              # extract 와 같다 — 굵은 머리 · 글꼴 짝 기록은 논문마다 새로
    for pdf_path in pdfs:
        _GCACHE.clear()
        doc = fitz.open(pdf_path)
        si_file = bool(SI_TAG.search(Path(pdf_path).stem))
        print(f"\n##### {Path(pdf_path).name[:78]}  (SI 파일? {si_file})")
        mid_log = []
        dblocks = doc_page_blocks(doc, si_file, log=mid_log)   # extract() 와 같은 블록 (덩어리 가운데 캡션 줄에서 나눔 · 2026-12-02)
        for e in _typo_log(dblocks, si_file):
            if key and e["key"] != key:
                continue
            basis = (f"머리 굵음 ({e['head_font']}) · 뒤 보통 ({e['rest_font']})" if e.get("how") == "bold" else
                     f"머리 · 뒤 글꼴 짝 ({e['head_font']} → {e['rest_font']}) 이 이 문서의 다른 캡션과 같음")
            print(f"  p{e['page']} {e['key']} 굵은 머리 캡션 — 본문 표지 낱말 (verb_rest) 로 시작하지만 {basis} → 캡션 · {e['text'][:60]!r}")
        for e in mid_log:
            if key and e["key"] != key:
                continue
            print(f"  p{e['page']} {e['key']} 덩어리 가운데 캡션 (블록 {e['line'] + 1}번째 줄) — "
                  + ("나눔" if e["split"] else f"안 나눔 [{e['why']}] {MID_GUARDS.get(e['why'], '')[:70]}")
                  + f" · {e['text'][:60]!r}")
        for pno in range(doc.page_count):
            page = doc[pno]
            blocks = dblocks[pno]              # extract() 와 같은 블록 — 진단이 실제 크롭과 갈리지 않게
            caps = [(b, is_caption(b[4])) for b in blocks]
            for cap, hit in caps:
                if not hit:
                    continue
                kind, cap_si = hit[0], hit[2]
                k = _cap_key(hit, si_file)[0]  # extract · figures.json 과 같은 키
                if key and k != key:
                    continue
                r = _why_caption(page, blocks, cap, kind, detail=bool(key))
                cr = r["merged"]
                print(f"  p{pno+1} {k}{' (SI캡션)' if cap_si else ''} "
                      f"{'OK' if r['ok'] else '⛔'}")
                print(f"      쪽 {tuple(round(v) for v in page.rect)} · "
                      f"캡션블록 {tuple(round(v) for v in cap[:4])} → 병합 "
                      f"{tuple(round(v) for v in cr)}")
                for nm, rr, ni, nd, dg in r["sides"]:
                    if "lim" in dg:
                        print(f"      {nm} 경계 y={dg['lim']:.0f} ← {_bound_why(dg.get('by'), page.rect)}")
                    if dg.get("fig"):
                        print(f"        그림 안 글 (경계로 안 씀) {len(dg['fig'])}: "
                              + " · ".join(repr(' '.join(b[4].split())[:28]) for b in dg["fig"][:4]))
                    if rr is None:
                        print(f"      {nm}: 없음 (높이 36 pt 미만)")
                    else:
                        print(f"      {nm}: {tuple(round(v) for v in rr)} "
                              f"h={rr.height:.0f} 이미지{ni} 벡터{nd}"
                              + (f" · {dg['widen']}" if dg.get("widen") else "")
                              + (f" · 약한 판정 {'통과' if dg['weak'].get('ok') else '탈락'} (글 밖 잉크 {dg['weak'].get('ink')} · "
                                 f"선 {dg['weak'].get('thin')} · 점 {dg['weak'].get('dots')} · 구조 {dg['weak'].get('items')})"
                                 if dg.get("weak") else ""))
                if kind != "table":
                    fin = r["final"]
                    print(f"      최종 (extract 와 같은 길): {tuple(round(v) for v in fin) if fin is not None else '없음'}"
                          + (f" · 약한 그림 ({'위' if r['weak']['side'] == 'up' else '아래'} · 방향 다수결은 extract 만)" if r.get("weak") else ""))
                if r["detail"]:
                    g = r["graphics"]
                    if r["rotated_deg"]:
                        print(f"      캡션 회전 {r['rotated_deg']}° — 누운 캡션 (위 · 아래 영역 판정이 안 맞는다)")
                    print(f"      쪽 전체 그래픽 {len(g)}개: "
                          + ", ".join(f"{gk}{tuple(round(v) for v in gr)}" for gk, gr in g[:4]))
                    if r["above"]:
                        print(f"      캡션 위 그래픽 {len(r['above'])}개 · 합 {tuple(round(v) for v in r['above_union'])} "
                              f"(캡션 단 x {cr.x0:.0f}–{cr.x1:.0f})")
                    near = r["near"]
                    print(f"      캡션 앞뒤 블록 {len(near)}개 ([경계] = 경계로 쓰일 수 있음 · [그림안] = 경계로 안 씀 · [라벨] = 짧은 글):")
                    for b, mark in near[:80]:
                        print(f"        {tuple(round(v) for v in b[:4])} [{mark}] "
                              f"{' '.join(b[4].split())[:56]}")
                    if len(near) > 80:
                        print(f"        … 외 {len(near) - 80}개")
        doc.close()
    return 0


# ── 빠진 그림 묶음 진단 (`--why_gaps` · 2026-12-02) ────────────────────────────────
#   `--audit` 의 번호 구멍 (그림 0 개 포함) 중 digest 가 그 번호를 다루는 것만 골라, 빠진 키마다 `--why` 와 같은 길로 원인을 적는다.
#   읽기만 한다 — extract 는 dry 로만 부르고 (크롭 · figures.json 안 씀) · _sources.json 도 안 쓴다 · 쓰는 것은 보고 파일 하나.
# 빠진 키 하나의 원인 — **고정 어휘** (보고 파일의 cause · 원인별로 묶는 열쇠). 차례 = 판정 차례 (앞에서 걸리면 그것).
GAP_CAUSES = {
    "pdf_error": "PDF 를 열거나 읽다가 오류 (error 칸)",
    "pdf_mismatch": "그 쪽 (본문 / SI) PDF 가 크롭을 만든 원본과 다른 듯하다 — 그 쪽 저장 행 (손 크롭 빼고) 의 절반 넘게를 지금 같은 키 · "
                    "같은 쪽으로 못 자른다 · 또는 본문과 SI 가 같은 파일 (pdf_facts 의 sha16 · link · 쪽 수를 본다 → 원본을 다시 잇는다 · "
                    "found_now 보다 먼저 본다 — 다른 문서에서 잘린 같은 번호는 그 그림이 아니다 · 2026-12-08)",
    "found_now":"지금 추출기로는 잘린다 — figures.json 이 옛 판 (그 논문만 --slug <slug> --clean 으로 다시 · 손작업 가드 확인)",
    "crop_rotated": "캡션이 누운 쪽 (90°) 이라 위 · 아래 영역이 안 맞았다 (그림은 표와 달리 쪽 통째 처리가 없다)",
    "crop_no_region": "캡션은 찾았는데 위 · 아래 영역이 36 pt 미만 — 경계 블록이 막았다 (extract '영역 없음')",
    "crop_no_graphics": "캡션은 찾았는데 영역 안에 그래픽이 없다 (extract '그래픽 없음' · 그림이 다른 쪽 · 글로 된 그림 · 본문 오탐)",
    "crop_blank": "캡션은 찾았는데 크롭이 거의 백지 (extract '거의 백지')",
    "crop_other": "캡션은 찾았는데 추출 기록에 사유가 없다 (예상 밖 — 도구 결함 후보)",
    "caption_mid_block": "캡션 꼴 줄이 블록 가운데에 있고 나누기 막이에 걸렸다 (branch = MID_GUARDS 열쇠) — 막이를 통과한 줄은 "
                         "2026-12-02 부터 그 줄에서 블록을 나눠 캡션으로 읽는다 (doc_page_blocks)",
    "caption_rejected": "캡션 머리 꼴 줄을 is_caption 이 떨궜다 — 갈래는 branch (CAPTION_BRANCHES) · 본문 문단일 수도 있다",
    "pdf_not_found": "그 키 쪽 PDF (본문 / SI) 를 못 찾았다 (inbox 매처 · pdf_map · figures.json sources)",
    "refs_only": "그 번호를 가리키는 본문 참조만 있고 캡션 꼴 줄이 없다 (캡션이 이미지 · 그림 속 글 · 다른 판 PDF)",
    "no_text_layer": "PDF 글 층이 거의 없다 (쪽당 50 자 미만 · 스캔본)",
    "no_text": "그 번호를 가리키는 글이 PDF 에 없다 (번호가 정말 없거나 다른 판 PDF)",
}
SKIP_CAUSES = ((SKIP_NO_REGION, "crop_no_region"), (SKIP_NO_GFX, "crop_no_graphics"), (SKIP_BLANK, "crop_blank"))
# 후보 줄의 꼴 — 'mid_caption' (블록 가운데 줄부터 읽으면 캡션) · 'head_rejected' (블록 머리가 캡션 머리 꼴인데 떨굼 = extract 의 near) ·
#   'line_label' (블록 가운데 'Figure 5' · 'Fig. 5.' 만 있는 줄) · 'ref' (그 밖의 본문 참조). 보고 파일은 이 차례로 싣는다.
CAND_ORDER = ("mid_caption", "head_rejected", "line_label", "ref")
NO_TEXT_CPP = 50                               # 쪽당 글자 수가 이보다 적으면 글 층이 없는 PDF (스캔본) 로 본다
GAP_MAX_LINES = 6                              # 키마다 보고 파일에 싣는 후보 줄 수 (개수는 n_lines 에 다 센다)
# 한글 그림 · 표 참조 — digest 는 '그림 5' 를 많이 쓴다 (2026-12-02 실측: 'Fig. N' 53k 곳 · '그림 N' 8.6k 곳). 낱말 가운데 ('지표 2') 는 안 본다.
KO_REF_RE = re.compile(r"(?<![가-힣A-Za-z])(그림|표)(?=\s*S?\s?\d)")


def digest_mentions(text, chapter=False):
    """digest 글 → Counter{키: 언급 수} ('f5' · 'fS3' · 't2' …). 키 판정은 `text_refs` 한 곳 (PDF 본문 참조와 같은 판정) —
    한글 '그림 N' · '표 N' 만 그 앞에서 'Fig.' · 'Table' 로 바꿔 읽는다.
    ⛔ 못 하는 것: text_refs 의 한계 그대로 (단수 쉼표 목록 'Fig. 3, 4' 는 첫 번호만 · 범위 'Figs. 3–5' 는 양 끝만 · 소문자 'fig. 3' 은
      안 센다 · 남의 논문 그림 'Fig. 3 of ref. 12' 도 센다) · '보충 그림 3' 은 본문 그림 3 으로 센다 · Figure set 표 첫 칸의 맨 번호
      ('| 5 |') 는 안 센다 — 셈은 '다루는가' 거름용이지 정확한 인용 수가 아니다."""
    t = KO_REF_RE.sub(lambda m: "Fig. " if m.group(1) == "그림" else "Table ", text or "")
    return Counter(text_refs(t, False, chapter=chapter))


def _gap_scan(pdf_path, keys, si_file, chapter, blocks_by_page, mid_log=None, keep=False):
    """빠진 키들을 PDF 한 벌에서 찾는다 → {key: {"captions": [...], "lines": [...]}} (읽기만).
    keep = 캡션 dict 에 `_why_caption` 원본 결과를 '_r' 로 남긴다 (`--why_pages` 가 그린다 · 보고 파일에 쓰기 전에 뺀다).

    blocks_by_page = extract 가 그 PDF 에 쓴 쪽별 블록 (diag · 같은 블록을 다시 안 읽는다).
    captions = is_caption 이 받은 그 키의 캡션 (블록 머리) 마다 `_why_caption` 진단 (`_why_json` · detail) — `--why --why_key` 와 같은 길.
    lines = 그 키를 가리키는 줄 (cand = CAND_ORDER 하나 · branch = `_caption_verdict` 갈래 · 블록 bbox · 몇째 줄).
      mid_log = extract diag 의 mid_split — 블록 가운데 캡션 줄 (mid_caption) 의 branch 에 나누지 않은 막이 (MID_GUARDS 열쇠) 를 단다.
    ⛔ 못 하는 것: 한 줄 가운데서 시작하는 캡션 ('… text. Figure 5. Schematic …') 은 본문 참조로 본다 · 블록 경계에서 갈린 참조
      ('Fig.' ↵ 다음 블록 '5') 는 못 센다.
    """
    keys = set(keys)
    out = {k: {"captions": [], "lines": []} for k in keys}
    mwhy = {(e["page"], e["text"]): e["why"] for e in (mid_log or ()) if not e.get("split")}
    name = Path(pdf_path).name
    _GCACHE.clear()
    doc = None
    try:
        for pno, blocks in enumerate(blocks_by_page):
            for b in blocks:
                hit = is_caption(b[4])
                if hit and _cap_key(hit, si_file)[0] in keys:
                    if doc is None:
                        doc = fitz.open(pdf_path)
                    wr = _why_caption(doc[pno], blocks, b, hit[0], detail=True)
                    out[_cap_key(hit, si_file)[0]]["captions"].append({"src": name, "page": pno + 1, **_why_json(wr),
                                                                       **({"_r": wr} if keep else {})})
                if not set(text_refs(b[4], si_file, chapter)) & keys:
                    continue                   # 이 블록은 빠진 키를 안 가리킨다 ('Figure 5' 한 줄도 text_refs 가 f5 로 센다)
                lines = [x for x in (" ".join(y.split()) for y in (b[4] or "").split("\n")) if x]
                got = set()

                def add(k, i, ln, cand, branch):
                    out[k]["lines"].append({"src": name, "page": pno + 1, "block": _r1(b[:4]), "line": i,
                                            "text": ln[:120], "cand": cand, "branch": branch})
                    got.add(k)
                for i, ln in enumerate(lines):
                    seg = " ".join(lines[i:])  # 이 줄부터 블록 끝까지 — 블록이 여기서 시작했으면 캡션인가
                    k = _near_key(seg, si_file, chapter, head_only=True)
                    if k in keys:
                        v, branch = _caption_verdict(seg)
                        if v and i == 0:       # 블록 머리 캡션 = 위 captions (is_caption 이 받았다)
                            got.add(k)
                            continue
                        add(k, i, ln, "mid_caption" if v else "head_rejected" if i == 0
                            else "line_label" if branch in ("no_separator", "too_short") else "ref",
                            mwhy.get((pno + 1, ln[:120])) if v else branch)
                        continue
                    for rk in dict.fromkeys(text_refs(ln, si_file, chapter)):
                        if rk in keys:
                            add(rk, i, ln, "ref", None)
                for rk in sorted((set(text_refs(b[4], si_file, chapter)) & keys) - got):
                    add(rk, None, " ".join((b[4] or "").split()), "ref", None)   # 줄을 건너 갈린 참조 ('Fig.' ↵ '5')
    finally:
        if doc is not None:
            doc.close()
    return out


def _gap_targets(only="", slug=None):
    """`--why_gaps` 대상 → (대상 [{slug, zero, keys, gap_keys, mentions, digest, sources}], 뺀 논문 {사유: [...]}).

    번호 구멍 (`audit_one`) 이 있는 논문 중 digest 가 그 빠진 번호를 한 번이라도 다루는 것 (keys = 그 번호만) +
    그림 0 개 논문 (keys = digest 가 대는 번호 · 없으면 빈 목록 → 논문 단위로 본다). 뺀 논문도 사유와 함께 돌려준다 (조용히 안 버린다).
    """
    tg, out = [], {"no_digest_mention": [], "no_digest": [], "unreadable_json": []}
    for j in sorted(OUT_ROOT.glob("*/figures.json")):
        s = j.parent.name
        if (slug and s != slug) or (only and only.lower() not in s.lower()):
            continue
        try:
            m = json.loads(j.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            out["unreadable_json"].append(s)
            continue
        a = audit_one(m, j.parent, files=False)
        if not a["gap_keys"] and not a["zero"]:
            continue
        md = PAPERS / f"{s}.md"
        text = md.read_text(encoding="utf-8", errors="ignore") if md.is_file() else None
        chapter = any(is_chapter_label(r.get("label")) for r in m.get("figures", []))
        men = digest_mentions(text, chapter=chapter) if text is not None else Counter()
        base = {"slug": s, "zero": a["zero"], "gap_keys": a["gap_keys"], "digest": text is not None,
                "sources": m.get("sources") or [], "generated": m.get("generated"),
                "figs": [r for r in m.get("figures", []) if isinstance(r, dict)],   # 원본 대조 (_source_check) 의 저장 행
                "ident": _digest_ident(text) if text is not None else None}       # `--pdf_find` 열쇠 (제목 · DOI · sha256 앞자리)
        if a["zero"]:
            tg.append(dict(base, keys=sorted((k for k in men if _key_parts(k)), key=_key_order), mentions=men))
        elif text is None:
            out["no_digest"].append({"slug": s, "gap_keys": a["gap_keys"]})
        elif not any(men.get(k) for k in a["gap_keys"]):
            out["no_digest_mention"].append({"slug": s, "gap_keys": a["gap_keys"]})
        else:
            tg.append(dict(base, keys=[k for k in a["gap_keys"] if men.get(k)], mentions=men))
    return tg, out


def _sh(x):
    """셸 한 낱말로 (빈칸 · 따옴표가 든 PDF 이름 · 'litdb/inbox/31. Sup) ….pdf').

    홈 아래 경로는 '~/' + 나머지로 쓴다 — why_cmd 가 보고 파일에 들어가 저장소에 올라간다 (2026-12-08: 올라간 보고 25 개에
      lab 홈 경로 1,712 곳 · 계정 이름 포함). '~/' 를 따옴표 **밖**에 두어 bash 가 그대로 펼친다 (복사해 붙여도 돈다).
    ⛔ 못 하는 것: /mnt/<드라이브>/Users/<이름> 은 `_tilde` 처럼 '<드라이브>:~' 로 가린다 — 그 줄은 그대로는 안 돈다 (이름을 싣지 않는 쪽을 골랐다)."""
    x, h = str(x), str(Path.home())
    if h not in ("", "/") and (x == h or x.startswith(h + "/")):
        rest = x[len(h) + 1:]
        return "~" if not rest else "~/" + _sh_word(rest)
    return _sh_word(_tilde(x) if x.startswith("/mnt/") else x)


def _sh_word(x):
    return x if re.fullmatch(r"[A-Za-z0-9_./=:+-]+", x) else "'" + x.replace("'", "'\\''") + "'"


# ── 원본 PDF 대조 (`--why_gaps` pdf_facts · pdf_mismatch · `--fill_gaps` 거르기 · `--pdf_roots` · 2026-12-08) ───────────────────────
#   12-02 진단에서 lab 링크 폴더 (~/litdb_gap_inbox) 의 12 편이 '지금 그림 0 개 · 0.1 s' 로 끝났고 (저장 행은 20–46 개) · luo2022 SI p1 은
#   남의 문서 ('Two-transistor analogy of the p-n-p-n diode') 였다 — 그 쪽에서 자른 fS2 를 --fill_gaps 가 넣었고 사람이 열어 보고 뺐다.
#   ⇒ 그 쪽 (본문 / SI) 의 **저장 행** (손 크롭 뺀 것) 을 지금 추출기가 **같은 키 · 같은 쪽** 으로 다시 자르는지로 원본인지 본다.
MISMATCH_MIN = 3                               # 그 쪽 저장 행이 이보다 적으면 비율로 판정하지 않는다 (같은 파일 규칙만)
MISMATCH_FRAC = 0.5                            # 같은 키 · 같은 쪽으로 다시 잘린 비율이 이보다 작으면 그 쪽 PDF 를 의심한다
FIG_WORD_RE = re.compile(r"(?i)(?<![a-z])fig(?:ure)?s?(?![a-z])")
GAP_RENDER_DPI = 80                            # --why_pages 쪽 그림 해상도 (A4 ≈ 660 × 940 px · JPEG 품질 70)
GAP_RENDER_CAUSES = ("crop_rotated", "crop_no_region", "crop_no_graphics", "crop_blank", "crop_other",
                     "caption_mid_block", "caption_rejected", "refs_only")
ROOT_SKIP_DIRS = {"AppData", "$Recycle.Bin", "node_modules", "__pycache__", "site-packages"}
_ROOT_INDEX = {}                               # --pdf_roots 훑기 캐시 (뿌리 묶음 → {소문자 파일 이름: [경로]})
_ROOT_STATS = {}                               # 같은 열쇠 → [{root, exists, pdfs}] (보고 파일 pdf_roots_index — '못 찾음' 과 '안 훑음 · 없는 뿌리' 를 가른다)
# 내용으로 원본 찾기 (`--pdf_find` · 2026-12-08) — lab 실측: 13 편 링크가 교재 풀이 1 쪽 · 카톡 받은 파일을 가리켰고 같은 이름 원본은 0.
#   digest 머리의 DOI · 제목 (· sha256 앞자리) 을 뿌리 PDF 의 첫 FIND_PAGES 쪽 글에서 찾고, 찾은 것은 저장 행 대조 (`_source_check`) 로 확인한다.
FIND_PAGES = 2
FIND_TITLE_MIN = 25                            # 정규화 (영숫자 소문자) 제목이 이보다 짧으면 제목으로 찾지 않는다 (흔한 말 충돌)
FIND_TITLE_LEN = 60                            # 정규화 제목 앞 이만큼이 글에 있으면 제목 일치
FIND_DOI_MIN = 10                              # 정규화 DOI 가 이보다 짧으면 DOI 로 찾지 않는다
FIND_TIMEOUT = 300.0                           # 후보 한 장의 파일 사실 읽기 · 대조 추출이 각각 이 초를 넘으면 자식 프로세스를 끝내고 '시간 초과 · 대조 안 함'
#   으로 남긴다 (`_timed` · `--find_timeout`) — 2026-12-08 lab 실측: kang2025 의 후보 한 장 (바탕화면 11 MB · 첫 쪽에 DOI · 제목) 의
#   dpi 300 dry 추출이 2 시간 반 넘게 안 끝나 43 편 실행이 7 번째 편에 묶였다 (MuPDF 가 C 안에서 돌면 Ctrl-C 도 안 듣는다).
_HEAD_CACHE = {}                               # 경로 → 첫 쪽들 정규화 글 ('' = 못 읽음)
REDACTED = "(가림 · 원본이 아닌 듯한 파일)"       # 의심 쪽 파일의 링크 대상 · 첫 쪽 글은 보고에 안 싣는다 (개인 파일일 수 있다 · lab 실측 12-08)
REDACTED_UNCHECKED = "(가림 · 시간 초과로 대조 못 한 파일)"   # 원본인지 모르는 후보 — 경로는 안 싣고 sha16 · 바이트 · 쪽만 남긴다


def _side_of(k):
    """키 → '본문' / 'SI' (krec 의 side 와 같은 말) — _key_parts 가 못 읽는 꼬리표 키 ('fS2b' · 'f3p6') 는 머리 꼴로 본다."""
    kp = _key_parts(k)
    if kp:
        return "SI" if kp[1] else "본문"
    return "SI" if re.match(r"[fts]S\d", str(k or "")) else "본문"


def _tilde(p):
    """경로 → 홈을 '~' 로 · Windows 사용자 폴더 (/mnt/<드라이브>/Users/<이름>) 를 '<드라이브>:~' 로 —
    보고 파일이 저장소에 올라간다 (계정 이름을 새로 싣지 않는다)."""
    s, h = str(p), str(Path.home())
    if h not in ("", "/") and (s == h or s.startswith(h + "/")):
        s = "~" + s[len(h):]
    return re.sub(r"^/mnt/([a-z])/Users/[^/]+", lambda m: f"{m.group(1).upper()}:~", s)


def _sha16(p):
    """파일 → (sha256 앞 16 자, 바이트 수, 앞 1024 바이트) — 1 MiB 씩 읽는다."""
    h, n, first = hashlib.sha256(), 0, b""
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            if not n:
                first = chunk[:1024]
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest()[:16], n, first


def _file_facts(p, box=None):
    """PDF 파일 하나의 사실 (읽기만) → dict: path (box 기준 상대 · 없으면 이름) · link (링크면 실제 대상 · ~ 로 줄임) · exists · bytes ·
    sha16 · pdf_header (앞 1024 바이트에 %PDF-) · pages · chars · fig_words ('Fig' · 'Figure' 낱말 수 · 대소문자 무관) ·
    head (1 쪽 글 앞 160 자) · error.
    ⛔ 못 하는 것: 같은 논문의 다른 판 (쪽수 · 그림 번호가 다른 판) 인지는 sha 로 못 가른다 — 그건 `_source_check` 가 저장 행으로 본다 ·
      OneDrive 의 '클라우드에만 있음' 파일은 여는 순간 내려받거나 읽기 오류가 난다 (error 칸)."""
    p = Path(p)
    f = {"path": _relto(p, box) if box else p.name, "link": None, "exists": p.exists(), "bytes": None, "sha16": None,
         "pdf_header": None, "pages": None, "chars": None, "fig_words": None, "head": None}
    if p.is_symlink():
        f["link"] = _tilde(os.path.realpath(p))
    if not f["exists"]:
        return f
    try:
        sha, n, first = _sha16(p)
        f.update(bytes=n, sha16=sha, pdf_header=b"%PDF-" in first)
    except OSError as e:
        f["error"] = f"{type(e).__name__}: {e}"
        return f
    try:
        doc = fitz.open(str(p))
        try:
            texts = [pg.get_text() for pg in doc]
        finally:
            doc.close()
        f.update(pages=len(texts), chars=sum(len(t) for t in texts),
                 fig_words=sum(len(FIG_WORD_RE.findall(t)) for t in texts),
                 head=" ".join((texts[0] if texts else "").split())[:160])
    except Exception as e:                     # 깨진 파일 · PDF 가 아닌 파일 — 사실로 적고 넘어간다
        f["error"] = f"{type(e).__name__}: {e}"
    return f


def _same_sha(a, b):
    """두 묶음 (_file_facts 목록) 에 sha16 이 같은 파일이 있나 — 본문과 SI 가 같은 파일 (lab 링크 실측 roman2026 · liu2026)."""
    sa = {f["sha16"] for f in a if f.get("sha16")}
    return bool(sa & {f["sha16"] for f in b if f.get("sha16")})


def _source_check(figs, now_figs, same_file=False, present=None):
    """저장 행 ↔ 지금 추출 행 → {'본문': {...}, 'SI': {...}} — 그 쪽 PDF 가 크롭을 만든 원본인가 (`--why_gaps` pdf_mismatch ·
    `--fill_gaps` 거르기 · `--pdf_roots` 후보가 같은 판정).
    쪽마다 stored = 저장 행 (손 크롭 manual_crop 뺀 것 · 키 있는 행) · same_key = 지금도 잘리는 키 · same_page = 그중 같은 쪽 번호 ·
    suspect = (stored ≥ MISMATCH_MIN 이고 same_page < MISMATCH_FRAC × stored) 또는 (본문과 SI 가 같은 파일이고 그 쪽이 비율로 '맞다' 가 아님).
    present = {'본문': bool, 'SI': bool} (그 쪽에 PDF 가 있나) — 주면 PDF 가 없는 쪽은 suspect 가 아니고 no_pdf (원인은 pdf_not_found ·
      lab 실측 12-08: kang2025 SI · liu2024 SI · park2026 본문이 PDF 없이 '다른 듯' 으로 셌다).
    ⛔ 못 하는 것: 그 쪽 저장 행이 MISMATCH_MIN 개 미만이면 같은 파일 규칙밖에 없다 · 추출기가 그 PDF 에서 **퇴행** 해도 (같은 원본인데
      지금 못 자름) 의심으로 보인다 — 그래서 원인 이름이 '다른 듯하다' 이고 pdf_facts (sha · 쪽 수 · 링크) 를 같이 본다 ·
      손 크롭만 있는 쪽은 판정할 재료가 없다 (stored 0)."""
    now = {}
    for r in now_figs or ():
        now.setdefault(r.get("key"), r)
    out = {}
    for side in ("본문", "SI"):
        rows = [r for r in figs or () if r.get("key") and _side_of(r["key"]) == side and not _marked(r.get("manual_crop"))]
        sk = [r for r in rows if r["key"] in now]
        sp = sum(1 for r in sk if _int_page(r) is not None and _int_page(r) == _int_page(now[r["key"]]))
        n = len(rows)
        ok_ratio = n >= MISMATCH_MIN and sp >= MISMATCH_FRAC * n
        out[side] = {"stored": n, "same_key": len(sk), "same_page": sp,
                     "suspect": bool((n >= MISMATCH_MIN and not ok_ratio) or (same_file and not ok_ratio))}
        if present is not None and not present.get(side):
            out[side].update(suspect=False, no_pdf=True)
    return out


def _confirmed(sc_side):
    """후보 한 쪽의 대조 → True (원본 · 저장 행 MISMATCH_MIN 이상 중 MISMATCH_FRAC 이상이 같은 키 · 같은 쪽) · False · None (저장 행이 적어 판정 못 함)."""
    n = sc_side.get("stored") or 0
    if n < MISMATCH_MIN:
        return None
    return (sc_side.get("same_page") or 0) >= MISMATCH_FRAC * n


def _digest_ident(text):
    """digest 머리 (앞 6000 자) → {title, doi, sha} — `--pdf_find` 의 열쇠. 제목 = 첫 '# ' 줄의 ' — ' 앞 · DOI = 'DOI `10.…`' ·
    sha = 'sha256 `<앞자리 12+>`' 들 (본문 · SI 구분 없이). 없으면 None · 빈 목록.
    ⛔ 못 하는 것: 머리 꼴이 다른 digest (제목 줄이 한국어 요약 · DOI 없음) 는 열쇠가 비어 내용으로 못 찾는다 (보고에 ident 로 남는다)."""
    head = (text or "")[:6000]
    m = re.search(r"(?m)^#\s+(.+?)\s*$", head)
    title = re.split(r"\s+[—–]\s+", m.group(1))[0].strip() if m else None
    m = re.search(r"\bDOI\s*[`:]?\s*`?(10\.\d{4,9}/[^\s`·)]+)", head, re.I)
    doi = m.group(1).rstrip(".,;") if m else None
    return {"title": title, "doi": doi, "sha": sorted(set(re.findall(r"sha256\s*`([0-9a-f]{12,64})", head)))}


def _norm_alnum(s):
    """NFKC · 소문자 · 영숫자만 ('Li₂S-modified' → 'li2smodified') — 줄바꿈 · 하이픈 · 빈칸에 안 흔들리게 맞춘다."""
    return re.sub(r"[^0-9a-z]+", "", unicodedata.normalize("NFKC", s or "").lower())


def _pdf_heads(paths):
    """PDF 들 → 첫 FIND_PAGES 쪽 정규화 글 (_HEAD_CACHE · 못 여는 파일은 '') → (새로 읽은 수, 못 읽은 수). MuPDF 경고는 잠깐 끈다."""
    tools_ = getattr(fitz, "TOOLS", None)
    prev = None
    try:
        prev = tools_.mupdf_display_errors(False) if tools_ is not None else None
    except Exception:
        tools_ = None
    new = bad = 0
    try:
        for p in paths:
            if p in _HEAD_CACHE:
                continue
            new += 1
            try:
                doc = fitz.open(p)
                try:
                    t = " ".join(doc[i].get_text() for i in range(min(FIND_PAGES, doc.page_count)))
                finally:
                    doc.close()
            except Exception:
                t, bad = "", bad + 1
            _HEAD_CACHE[p] = _norm_alnum(t)
    finally:
        if tools_ is not None:
            try:
                tools_.mupdf_display_errors(True if prev is None else prev)
            except Exception:
                pass
    return new, bad


def _ident_match(ident, norm):
    """digest 열쇠 ↔ 첫 쪽들 정규화 글 → 일치 사유 ['doi', 'title'] (빈 목록 = 안 맞음)."""
    why = []
    nd = _norm_alnum((ident or {}).get("doi"))
    if len(nd) >= FIND_DOI_MIN and nd in norm:
        why.append("doi")
    nt = _norm_alnum((ident or {}).get("title"))
    if len(nt) >= FIND_TITLE_MIN and nt[:FIND_TITLE_LEN] in norm:
        why.append("title")
    return why


def _pdf_index(roots):
    """roots 아래 PDF → {소문자 파일 이름: [경로 …]} (한 번만 훑는다 · 숨김 폴더 · ROOT_SKIP_DIRS · 링크 폴더는 안 따라간다)."""
    key = tuple(str(Path(r).expanduser()) for r in roots)
    if key not in _ROOT_INDEX:
        idx, stats = {}, []
        for r in key:
            st = {"root": _tilde(r), "exists": os.path.isdir(r), "pdfs": 0}
            stats.append(st)
            if not st["exists"]:
                continue
            for dp, dns, fns in os.walk(r):
                dns[:] = sorted(d for d in dns if not d.startswith(".") and d not in ROOT_SKIP_DIRS)
                for fn in fns:
                    if fn.lower().endswith(".pdf"):
                        idx.setdefault(fn.lower(), []).append(os.path.join(dp, fn))
                        st["pdfs"] += 1
        _ROOT_INDEX[key], _ROOT_STATS[key] = idx, stats
    return _ROOT_INDEX[key]


def _side_names(sources):
    """figures.json sources → {'본문': [이름 …], 'SI': [이름 …]} (.pdf 만 · SI 판별은 SI_TAG) — PDF 없는 쪽의 찾을 이름 · 새 링크 이름."""
    out = {"본문": [], "SI": []}
    for x in sources or ():
        n = Path(str(x)).name
        if n.lower().endswith(".pdf"):
            out["SI" if SI_TAG.search(Path(n).stem) else "본문"].append(n)
    return out


class _CandTimeout(Exception):
    """`_timed` 의 시간 초과 (후보 한 장의 읽기 · 대조 · `--refresh` 의 편 하나 dry 비교가 제한을 넘었다)."""


def _no_core_dump():
    """이 프로세스가 신호로 죽을 때 코어를 안 남기게 한다 (`_timed` 의 자식이 맨 먼저 부른다 · 부모는 안 건드린다) → 'prctl' | 'rlimit' | None.
    왜 (2026-12-08 lab selftest 444/1 — `--refresh` 자식 시험 하나만 빨강 · 이 컨테이너는 core_pattern 'core' · ulimit -c 0 이라 초록):
      core_pattern 이 파이프면 (WSL2 의 충돌 수집기 · apport 등) `ulimit -c 0` 이 안 듣고, 죽는 자식은 제 메모리 전체를 그 파이프로 다
      흘려보낸 뒤에야 끝난다. 큰 부모를 fork 한 자식이면 몇 초가 걸려, 부모가 시간 제한 안에 '값 없이 끝남 (SIGSEGV)' 을 못 받고
      '시간 초과' 로 읽는다 (같은 일이 실제 `--refresh` 의 PyMuPDF SIGSEGV 편에서도 난다 · 그때마다 큰 코어 파일이 생긴다).
    Linux 는 prctl(PR_SET_DUMPABLE, 0) — 파일 · 파이프 core_pattern 둘 다 코어를 안 만든다. 그게 없으면 RLIMIT_CORE 를 0 으로 (파일 코어만 막는다).
    ⛔ 못 하는 것: Linux 가 아니고 core_pattern 이 파이프면 못 막는다 · 덤프 불가 프로세스는 같은 사용자의 ptrace (gdb · py-spy) 와
      /proc/<pid>/exe readlink 도 막힌다 (짧은 추출 자식이라 쓰지 않는다) · faulthandler 의 파이썬 스택은 그대로 남는다 (그게 우리가 읽는 것) ·
      lab 의 core_pattern 이 실제로 파이프인지는 이 도구가 확인하지 않는다 (lab 블록이 찍는다)."""
    try:
        import ctypes
        u_ = ctypes.c_ulong
        if ctypes.CDLL(None, use_errno=True).prctl(ctypes.c_int(4), u_(0), u_(0), u_(0), u_(0)) == 0:     # PR_SET_DUMPABLE = 4 · 0 = 코어 없음
            return "prctl"
    except Exception:
        pass
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CORE, (0, resource.getrlimit(resource.RLIMIT_CORE)[1]))
        return "rlimit"
    except Exception:
        return None


def _dumpable():
    """이 프로세스의 PR_GET_DUMPABLE 값 (1 = 코어를 남긴다 · 0 = 안 남긴다) · 못 읽으면 None (Linux 아님 등) — selftest 용."""
    try:
        import ctypes
        u_ = ctypes.c_ulong
        return int(ctypes.CDLL(None, use_errno=True).prctl(ctypes.c_int(3), u_(0), u_(0), u_(0), u_(0)))   # PR_GET_DUMPABLE = 3
    except Exception:
        return None


def _timed(fn, timeout, *args, **kw):
    """fn(*args, **kw) 를 fork 한 자식 프로세스에서 돌려 timeout 초 안에 끝나면 그 값 (pickle 되는 것) · 넘으면 자식을 끝내고 _CandTimeout.
    자식에서 난 예외는 RuntimeError ('<이름>: <글>') 로 · 자식이 값 없이 죽으면 RuntimeError ('종료 코드 N' · 신호로 죽었으면
    '종료 코드 -11 · SIGSEGV' 처럼 신호 이름을 붙인다).
    자식 안에서는 faulthandler 를 켠다 — C 안에서 죽으면 (PyMuPDF SIGSEGV 등) 죽은 자리의 파이썬 스택이 stderr 에 남는다 (2026-12-08 lab
      `--refresh` rc 139: 진행 줄을 걸러 둔 로그로는 어느 편 · 어느 함수에서 죽었는지 못 읽었다).
    끝낼 때는 SIGTERM → 5 s 뒤에도 살아 있으면 SIGKILL (MuPDF 가 C 안에서 돌면 SIGINT · 파이썬 예외로는 못 세운다).
    자식은 코어를 안 남긴다 (`_no_core_dump` · 2026-12-08 — 파이프 core_pattern 에서 죽는 자식이 코어를 다 흘릴 때까지 안 끝나 SIGSEGV 가 '시간 초과' 로 읽혔다).
    ⛔ 못 하는 것: fork 가 없는 곳 (Windows 원판 파이썬) · timeout 이 None · 0 이하면 시간 제한 없이 이 프로세스에서 돈다 (자식도 faulthandler 도 없다) ·
      부모가 SIGKILL 로 죽으면 돌던 자식이 남을 수 있다 (daemon 정리는 부모가 정상 종료할 때만) ·
      stderr 가 진짜 파일이 아니면 (StringIO 등) faulthandler 를 못 켠다 (조용히 건너뛴다 · 결과는 같다)."""
    try:
        ctx = multiprocessing.get_context("fork")
    except ValueError:
        ctx = None
    if ctx is None or not timeout or timeout <= 0:
        return fn(*args, **kw)
    r, w = ctx.Pipe(duplex=False)

    def _child():
        r.close()
        _no_core_dump()                        # 죽어도 코어를 안 흘린다 — 흘리는 동안 안 끝나 시간 초과로 읽힌다 (부모는 그대로)
        try:                                   # 죽은 자리의 파이썬 스택을 stderr 에 (부모 프로세스는 안 건드린다)
            faulthandler.enable(file=sys.__stderr__ or sys.stderr)
        except Exception:
            pass
        try:
            w.send(("ok", fn(*args, **kw)))
        except BaseException as e:             # noqa: BLE001 — 자식 안 실패는 다 부모에게 넘긴다
            try:
                w.send(("err", f"{type(e).__name__}: {e}"))
            except Exception:
                pass
        finally:
            w.close()
    for s_ in (sys.stdout, sys.stderr):        # 버퍼에 남은 줄이 자식 종료 때 한 번 더 써지지 않게
        try:
            s_.flush()
        except Exception:
            pass
    p = ctx.Process(target=_child, daemon=True)
    p.start()
    w.close()
    try:
        if not r.poll(timeout):
            raise _CandTimeout(f"{timeout:g} s 넘음")
        try:
            kind, val = r.recv()
        except EOFError:
            p.join(5)
            code, sig = p.exitcode, ""
            if isinstance(code, int) and code < 0:
                try:
                    sig = f" · {signal.Signals(-code).name}"
                except ValueError:
                    sig = ""
            raise RuntimeError(f"자식이 값 없이 끝남 (종료 코드 {code}{sig})") from None
        if kind != "ok":
            raise RuntimeError(val)
        return val
    finally:
        r.close()
        if p.is_alive():
            p.terminate()
            p.join(5)
        if p.is_alive():
            p.kill()
        p.join(5)


def _cand_check(link, slug, figs, side, dpi, maxpx):
    """후보 한 장 대조 (`_find_candidates` 가 `_timed` 로 자식 프로세스에서 부른다) → `_source_check` 의 그 쪽 칸 (pickle 되는 dict)."""
    meta, _sk = extract([link], slug, dry=True, dpi=dpi, maxpx=maxpx)
    return _source_check(figs, meta["figures"])[side]


def _find_candidates(slug, side, names, figs, roots, dpi, maxpx, skip_sha=(), ident=None, find=False, timeout=FIND_TIMEOUT):
    """그 쪽 (본문 / SI) 원본 후보를 roots 에서 찾아 저장 행과 대조 (`--pdf_roots` · `--pdf_find` · 읽기만 · extract 는 dry) →
    [{path (~ 로 줄임), match ['name' · 'doi' · 'title' · 'sha'], bytes, sha16, pages, stored, same_key, same_page, confirmed, error,
    timeout, elapsed_s, _path}]
    — 확인된 것 → same_page 많은 차례 (대조 못 한 후보는 맨 뒤). _path = 실제 경로 (`--relink_apply` 용 · 보고 파일에 쓰기 전에 뺀다).
    시간 제한 (2026-12-08 · `--find_timeout`): 후보마다 파일 사실 읽기 (`_file_facts`) 와 대조 추출 (`_cand_check`) 을 따로 `_timed` 자식에서
      돌린다 — 넘으면 timeout True · confirmed None (링크를 안 건다) · 경로 가림 (REDACTED_UNCHECKED · 원본인지 모른다) · sha16 · 바이트 · 쪽은 남김.
      같은 파일 묶기 · 건너뛰기는 그 전에 sha (바이트만 읽는다 · MuPDF 안 씀) 로 한다.
    찾는 길: ① names (지금 링크 이름 · figures.json sources 의 그 쪽 이름) 과 **같은 파일 이름** (대소문자 무시) ② find 면 digest 열쇠
      (ident · `_digest_ident`) 의 DOI · 제목이 첫 FIND_PAGES 쪽 글에 있는 PDF (_HEAD_CACHE — why_gaps 가 미리 읽는다) ·
      'sha' = 찾은 후보의 sha16 이 ident.sha 앞자리와 같음 (찾은 후보에만 붙인다 · 전수 해시 아님).
    대조: 후보를 임시 이름 (SI 쪽이면 ' Sup)' 를 붙이고 본문 쪽이면 안 붙임) 으로 걸어 extract — SI 판별이 파일 이름이라 SI 표지가 없는
      출판사 이름 (예 'adma…-sup-0001' 아닌 것) 도 그 쪽 키 (fS…) 로 잘린다 · confirmed = `_confirmed`.
    skip_sha = 지금 쓰는 파일 sha (같은 파일은 후보가 아니다) · 같은 sha 사본은 하나로 묶고 찾은 사유를 합친다.
    ⛔ 못 하는 것: 이름도 다르고 첫 쪽들에 DOI · 제목이 없는 파일 (스캔본 · 표지 없는 SI) 은 못 찾는다 · 저장 행이 MISMATCH_MIN 개 미만인
      쪽은 확인 못 한다 (confirmed None) · 후보 하나만 넣은 추출이라 본문 · SI 를 같이 넣었을 때와 키가 다를 수 있다 ·
      시간 초과 후보는 원본이어도 안 건다 (사람이 --find_timeout 을 늘려 다시 돌린다) · 후보마다 자식 프로세스 하나 (fork) 를 더 쓴다."""
    idx = _pdf_index(roots)
    cand = {}
    for nm in names:
        for c in idx.get(Path(nm).name.lower(), []):
            cand.setdefault(c, set()).add("name")
    if find and ident:
        for ps in idx.values():
            for c in ps:
                why = _ident_match(ident, _HEAD_CACHE.get(c, ""))
                if why:
                    cand.setdefault(c, set()).update(why)
    out, by_sha = [], {}
    skip = set(x for x in skip_sha if x)
    with tempfile.TemporaryDirectory() as td:
        for i, c in enumerate(sorted(cand)):
            t_c = time.time()
            try:
                sha0, n0, _h0 = _sha16(c)      # 바이트만 읽는다 (MuPDF 안 씀 · 안 막힌다) — 같은 파일 묶기 · 건너뛰기를 자식보다 먼저
            except OSError:
                sha0, n0 = None, None
            if sha0 and sha0 in skip:
                continue
            if sha0 and sha0 in by_sha:        # 같은 파일 사본 — 사유만 합친다
                by_sha[sha0]["match"] = sorted(set(by_sha[sha0]["match"]) | cand[c])
                continue
            tmo = None
            if sha0 is None:                   # 못 읽은 파일 (깨진 링크 · 권한 · 클라우드에만 있음) — MuPDF 까지 안 간다
                ff = _file_facts(c)
            else:
                try:
                    ff = _timed(_file_facts, timeout, c)
                except _CandTimeout as e:
                    tmo, ff = f"파일 읽기 {e}", {"bytes": n0, "sha16": sha0, "pages": None, "error": None}
                except Exception as e:         # 자식 실패 — 행은 남기고 대조는 해 본다
                    ff = {"bytes": n0, "sha16": sha0, "pages": None, "error": f"{type(e).__name__}: {e}"}
            sha = ff.get("sha16")
            mt = set(cand[c])
            if sha and any(sha.startswith(x[:16]) or x.startswith(sha) for x in (ident or {}).get("sha") or ()):
                mt.add("sha")
            row = {"path": _tilde(c), "match": sorted(mt), "bytes": ff["bytes"], "sha16": sha, "pages": ff["pages"],
                   "error": ff.get("error"), "stored": None, "same_key": None, "same_page": None, "confirmed": None,
                   "timeout": False, "elapsed_s": None, "_path": c}
            if not sha:                        # 못 읽은 후보 (깨진 링크 · 클라우드에만 있음 · 권한) — 조용히 버리지 않고 남긴다 (대조는 못 함)
                row["error"] = row["error"] or "파일 없음 (깨진 링크 · 지워진 파일)"
                out.append(row)
                continue
            by_sha[sha] = row
            if tmo is None:
                link = Path(td) / f"c{i}{' Sup)' if side == 'SI' else ''}.pdf"
                try:
                    os.symlink(os.path.abspath(c), link)
                    sc = _timed(_cand_check, timeout, str(link), slug, figs, side, dpi, maxpx)
                    row.update(stored=sc["stored"], same_key=sc["same_key"], same_page=sc["same_page"], confirmed=_confirmed(sc))
                except _CandTimeout as e:
                    tmo = f"대조 추출 {e}"
                except Exception as e:         # 후보 하나가 깨져도 나머지는 본다
                    row["error"] = f"{type(e).__name__}: {e}"
            if tmo is not None:                # 원본인지 모른다 — 경로는 가린다 (개인 파일일 수 있다) · 링크는 안 건다 (confirmed None)
                row.update(timeout=True, path=REDACTED_UNCHECKED,
                           error=f"시간 초과 ({tmo}) — 대조 안 함 · 늘리려면 --find_timeout <초>")
            row["elapsed_s"] = round(time.time() - t_c, 1)
            if row["confirmed"] is False:      # 원본이 아닌 파일 (같은 이름 · DOI 를 인용한 남의 문서) — 경로는 싣지 않는다 (개인 파일일 수 있다)
                row["path"] = REDACTED
            out.append(row)
    out.sort(key=lambda x: (x.get("same_page") is None, x.get("confirmed") is not True, -(x.get("same_page") or 0),
                            -(x.get("same_key") or 0), "sha" not in x["match"], x["path"]))
    return out                                 # 대조 못 한 후보 (same_page None) 는 맨 뒤


def _apply_relink(box, t, rec):
    """`--relink_apply` — 쪽마다 확인된 첫 후보 (confirmed True) 로 box 의 링크를 바꿔 건다 → [{slug, side, link, new, old, match,
    same_page, stored, done, skip}]. 바꾸는 곳: 그 쪽 지금 링크 (하나일 때) · PDF 없는 쪽이면 figures.json sources 의 그 쪽 이름 (하나일 때) 으로 새 링크.
    old 는 의심 쪽이면 가린다 (REDACTED — 원본이 아닌 파일 경로 · 개인 파일일 수 있다).
    ⛔ 안 하는 것: 진짜 파일 (링크 아님) 을 덮지 않는다 · box 밖에 안 쓴다 · 링크 이름이 그 논문 sources · 크롭 src 에 없으면 안 바꾼다
      (매처가 남의 파일을 붙였을 수 있다) · 확인 못 한 후보 (False · None) 로는 안 건다 · 확인이 약한 후보 (같은 키 · 같은 쪽 < MISMATCH_MIN ·
      저장 3 중 2 처럼 비율만 넘은 것) 로도 안 건다 (skip 으로 남긴다) · 같은 실행 안에서 다시 진단하지 않는다 (한 번 더 돌린다)."""
    exp = _side_names(t.get("sources"))
    known = set(exp["본문"] + exp["SI"]) | {r.get("src") for r in t.get("figs") or () if r.get("src")}
    acts = []
    for side, rows in (rec.get("relink") or {}).items():
        best = next((r for r in rows if r.get("confirmed") is True and r.get("_path")), None)
        if best is None:
            continue
        cur = (rec.get("pdf") or {}).get("si" if side == "SI" else "main") or []
        act = {"slug": t["slug"], "side": side, "link": None, "new": best["path"], "old": None, "match": best["match"],
               "same_page": best["same_page"], "stored": best["stored"], "done": False, "skip": None}
        acts.append(act)
        if (best.get("same_page") or 0) < MISMATCH_MIN:   # 저장 3 중 2 처럼 비율만 넘은 확인 — DOI 를 인용한 남의 문서가 우연히 맞을 수 있다
            act["skip"] = f"확인 약함 (같은 키 · 같은 쪽 {best.get('same_page')} < {MISMATCH_MIN}) — 사람이 열어 보고 건다"
            continue
        if len(cur) > 1 or (not cur and len(exp[side]) != 1):
            act["skip"] = "링크 이름을 하나로 못 정함 (" + (f"지금 {len(cur)} 개" if cur else f"sources 의 {side} 이름 {len(exp[side])} 개") + ")"
            continue
        lp = Path(box) / (cur[0] if cur else exp[side][0])
        act["link"] = lp.name
        if lp.name not in known:
            act["skip"] = "링크 이름이 이 논문 sources · 크롭 src 에 없다 (매처가 남의 파일을 붙였을 수 있다)"
            continue
        if Path(box).resolve() not in lp.parent.resolve().parents and lp.parent.resolve() != Path(box).resolve():
            act["skip"] = "box 밖"
            continue
        if lp.exists() and not lp.is_symlink():
            act["skip"] = "진짜 파일 (링크 아님) — 안 건드린다"
            continue
        if lp.is_symlink() and os.path.realpath(lp) == os.path.realpath(best["_path"]):
            act["skip"] = "이미 그 파일"
            continue
        old = os.readlink(lp) if lp.is_symlink() else None
        tmp = lp.with_name(f".relink_{os.getpid()}_{lp.name}")
        os.symlink(os.path.abspath(best["_path"]), tmp)
        os.replace(tmp, lp)
        act.update(done=True, old=(REDACTED if (old and (rec.get("source_check") or {}).get(side, {}).get("suspect"))
                                   else (_tilde(old) if old else None)))
    return acts


def _gap_render(pdf_path, pno, out, r=None, block=None, dpi=GAP_RENDER_DPI):
    """빠진 키 하나의 쪽 → 표시를 그린 JPEG (`--why_pages` · 사람이 눈으로 원인을 본다 · 읽기만 · 쓰는 것은 out 하나) → 바이트 수.
    r = `_why_caption` 결과 (캡션 · 병합 캡션 · 위 · 아래 후보 영역 · 경계 선 · 앞뒤 블록 표지 · 최종 크롭 · 쪽 그래픽) · block = 후보 줄의 블록 bbox.
    그림 글은 영어만 (뷰어 한글 글꼴 · CLAUDE.md) · 쪽 위에 범례 두 줄 띠를 덧붙인다 (쪽 글을 안 가린다).
    ⛔ 못 하는 것: '거의 백지' 판정 (extract 가 렌더해서 본다) 은 다시 안 한다 · 누운 쪽은 쪽 회전대로 그린다 (좌표는 회전 행렬로 옮긴다)."""
    from PIL import Image, ImageDraw
    doc = fitz.open(str(pdf_path))
    try:
        page = doc[pno]
        pix = page.get_pixmap(dpi=dpi, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        mat = page.rotation_matrix * fitz.Matrix(dpi / 72.0, dpi / 72.0)
        gk = graphics(page) if r is None else (r.get("graphics") or graphics(page))
    finally:
        doc.close()
    band = 26
    canvas = Image.new("RGB", (im.width, im.height + band), (255, 255, 255))
    canvas.paste(im, (0, band))
    dr = ImageDraw.Draw(canvas)

    def box(rect, col, w=1):
        if rect is None:
            return
        q = fitz.Rect(tuple(rect)[:4]) * mat
        if q.is_empty or q.is_infinite:
            return
        dr.rectangle([q.x0, q.y0 + band, q.x1, q.y1 + band], outline=col, width=w)
    for kd, g in gk:
        box(g, (0, 150, 0) if kd == "img" else (150, 150, 150))
    if r is not None:
        for b, mk in r.get("near") or []:
            box(b[:4], {"경계": (235, 120, 0), "그림안": (0, 170, 210)}.get(mk, (200, 200, 200)))
        mx0, mx1 = r["merged"][0], r["merged"][2]
        for _nm, rect_, _ni, _nd, dg in r["sides"]:
            box(rect_, (110, 110, 255))
            if "lim" in dg:
                p0, p1 = fitz.Point(mx0, dg["lim"]) * mat, fitz.Point(mx1, dg["lim"]) * mat
                dr.line([p0.x, p0.y + band, p1.x, p1.y + band], fill=(235, 120, 0), width=3)
        box(r["merged"], (220, 0, 0), 2)
        box(r["final"], (0, 0, 255), 3)
    if block is not None:
        box(block, (210, 0, 210), 3)
    dr.text((3, 1), "caption red | final crop blue | side box light blue | limit line orange", fill=(0, 0, 0))
    dr.text((3, 13), "prose orange | fig text cyan | label gray | image green | drawing gray | candidate magenta", fill=(0, 0, 0))
    canvas.save(str(out), "JPEG", quality=70)
    return Path(out).stat().st_size


def _gap_render_key(slug, kr, byname, pages_dir):
    """키 기록 하나 → 그 캡션 (없으면 첫 후보 줄) 의 쪽 그림 파일 이름 · (None, 오류 글) — `_gap_render` 를 부른다."""
    cap = kr["captions"][0] if kr.get("captions") else None
    cand = kr["candidates"][0] if kr.get("candidates") else None
    hit = cap or cand
    if not hit or hit.get("src") not in byname:
        return None, "쪽을 모른다 (캡션 · 후보 줄 없음)"
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", kr["key"].replace("*", "all"))
    name = f"{slug}__{safe}__p{hit['page']}.jpg"
    try:
        _gap_render(byname[hit["src"]], hit["page"] - 1, Path(pages_dir) / name,
                    r=cap.get("_r") if cap else None, block=None if cap else hit.get("block"))
    except Exception as e:                     # 그림 하나가 안 그려져도 진단은 계속
        return None, f"{type(e).__name__}: {e}"
    return name, None


def _gap_detail(cause, kr):
    """원인 한 줄 설명 (보고 파일 detail · 화면 예) — 칸에 있는 값만 쓴다."""
    cap = kr["captions"][0] if kr.get("captions") else None
    cand = kr["candidates"][0] if kr.get("candidates") else None

    def side(nm, sd):
        if not sd or sd.get("limit_y") is None:
            return f"{nm} ?"
        lim = BOUND_KINDS.get(sd.get("limit_kind"), "?") + (f" {sd['limit_text'][:40]!r}" if sd.get("limit_text") else "")
        return f"{nm} 공간 {sd.get('space')} pt ← {lim}"
    if cause == "pdf_mismatch" and kr.get("mismatch"):
        m = kr["mismatch"]
        fx = m.get("facts") or {}
        return (f"{m['side']} PDF 가 원본과 다른 듯 — 저장 행 {m['stored']} (손 크롭 빼고) 중 같은 키 · 같은 쪽으로 다시 잘림 "
                f"{m['same_page']} (같은 키 {m['same_key']})" + (" · 본문과 SI 가 같은 파일" if m.get("same_file") else "")
                + (f" · {fx.get('path')} {fx.get('pages')} 쪽 · {(fx.get('bytes') or 0) // 1024} KB · 'Fig' {fx.get('fig_words')}"
                   if fx else ""))
    if cause == "found_now" and kr.get("now"):
        n = kr["now"]
        wg = n.get("weak_gfx")
        return (f"{n['src']} p{n['page']} 지금 크롭 {n['bbox']}"
                + (f" · 약한 그림 ({wg.get('side')} · 잉크 {wg.get('ink')} · 선 {wg.get('thin')} · 점 {wg.get('dots')})" if wg else ""))
    if cause in ("crop_no_region", "crop_rotated") and cap:
        return (f"{cap['src']} p{cap['page']} " + (f"캡션 {cap.get('rotated_deg')}° · " if cause == "crop_rotated" else "")
                + side("위", cap.get("up")) + " · " + side("아래", cap.get("down")))
    if cause == "crop_no_graphics" and cap:
        u, d = cap.get("up") or {}, cap.get("down") or {}

        def wk(sd):                            # 약한 판정 재료 (2026-12-08 · 영역이 있을 때만)
            w = sd.get("weak")
            return f" (잉크 {w.get('ink')} · 선 {w.get('thin')} · 점 {w.get('dots')})" if w else ""
        return (f"{cap['src']} p{cap['page']} 쪽 그래픽 {cap.get('graphics_on_page')} · 캡션 위 그래픽 {cap.get('graphics_above')} · "
                f"위 영역 img{u.get('img')}/draw{u.get('draw')}{wk(u)} · 아래 img{d.get('img')}/draw{d.get('draw')}{wk(d)}")
    if cause in ("crop_blank", "crop_other") and kr.get("skipped"):
        return "; ".join(kr["skipped"][:2])
    if cause in ("caption_mid_block", "caption_rejected") and cand:
        at = "블록에 걸친 참조" if cand["line"] is None else f"블록 {cand['line'] + 1}번째 줄"
        return f"{cand['src']} p{cand['page']} {at} [{cand.get('branch') or 'caption'}] {cand['text'][:70]!r}"
    if cause == "pdf_not_found":
        return f"{kr.get('side')} PDF 없음" + (f" · 본문 참조 {sum(kr['n_lines'].values())} 줄" if kr.get("n_lines") else "")
    if cause == "refs_only" and cand:
        return f"참조 {sum(kr['n_lines'].values())} 줄 · 첫 {cand['src']} p{cand['page']} {cand['text'][:60]!r}"
    if cause == "no_text_layer":
        return f"글 {kr.get('chars')} 자 / {kr.get('pages')} 쪽"
    if cause == "pdf_error":
        return kr.get("error") or ""
    return ""


def _why_gaps_paper(t, v, box, dpi=300, maxpx=3000, pages_dir=None, roots=None, find=False, find_timeout=FIND_TIMEOUT):
    """대상 한 편 → 보고 파일의 논문 항목 (읽기만 · extract 는 dry).

    t = `_gap_targets` 의 한 항목 · v = match_inbox 의 그 slug 짝 ({main, si, why}) or None. v 가 없으면 figures.json 의 sources
    (그 크롭을 만든 원본의 inbox 상대경로) 가 box 에 그대로 있는지 본다.
    2026-12-08 — pdf_facts (파일마다 링크 · 크기 · sha16 · 쪽 · 글자 · 'Fig' 낱말 · 1 쪽 머리) · pdf_same_file · source_check (`_source_check`)
      를 싣고, 의심 쪽 키는 pdf_mismatch (found_now 보다 먼저) · pages_dir = `--why_pages` 쪽 그림 · roots = `--pdf_roots` 후보 (relink).
      의심 쪽 파일의 링크 대상 · 1 쪽 머리 · 그 PDF 가 자른 캡션은 싣지 않는다 (REDACTED — lab 실측 12-08: 남의 개인 파일이었다) ·
      PDF 가 없는 쪽은 의심이 아니라 no_pdf (그 쪽 키는 pdf_not_found 쪽으로 간다) · find = `--pdf_find` (내용으로도 찾는다).
    """
    slug, keys = t["slug"], list(t["keys"])

    def relink(sc_, cur, skip):
        """원본 후보를 찾는 쪽: 의심 쪽 (PDF 가 있는데 원본이 아닌 듯) · PDF 없는 쪽 (저장 행이 있거나 sources 에 그 쪽 이름이 있다)."""
        names = _side_names(t.get("sources"))
        out = {}
        for side in ("본문", "SI"):
            paths, scs = cur[side], sc_.get(side) or {}
            if (paths and scs.get("suspect")) or (not paths and ((scs.get("stored") or 0) >= 1 or names[side])):
                nm = list(dict.fromkeys([p.name for p in paths] + names[side]))
                out[side] = _find_candidates(slug, side, nm, t.get("figs"), roots, dpi, maxpx, skip_sha=skip,
                                             ident=t.get("ident"), find=find, timeout=find_timeout)
        return out
    main, si, how = ([Path(p) for p in v["main"]], [Path(p) for p in v["si"]], v["why"]) if v else ([], [], None)
    if not main and not si:
        for rel in t.get("sources") or []:
            p = Path(box) / rel
            if p.is_file() and p.suffix.lower() == ".pdf":
                (si if SI_TAG.search(p.stem) else main).append(p)
        how = "figures.json sources" if (main or si) else None
    rec = {"slug": slug, "zero_figures": t["zero"], "digest": t["digest"], "figures_json_generated": t.get("generated"),
           "gap_keys": t["gap_keys"], "gap_keys_not_mentioned": [k for k in t["gap_keys"] if k not in keys],
           "pdf": {"main": [_relto(p, box) for p in main], "si": [_relto(p, box) for p in si], "how": how},
           "now_figures": None, "error": None, "keys": [], "ident": t.get("ident")}

    def krec(k, **kw):
        kp = _key_parts(k)
        r = {"key": k, "side": "SI" if kp and kp[1] else "본문", "digest_mentions": t["mentions"].get(k, 0),
             "pdf_found": bool(main or si), "cause": None, "branch": None, "detail": "", "captions": [], "skipped": [],
             "now": None, "candidates": [], "n_lines": {}}
        r.update(kw)
        return r
    if not main and not si:
        sc0 = _source_check(t.get("figs"), [], present={"본문": False, "SI": False})
        rec["source_check"] = sc0
        for k in keys or ["*"]:
            kr = krec(k, cause="pdf_not_found")
            kr["detail"] = "본문 · SI PDF 둘 다 없음 (inbox 매처 · pdf_map · figures.json sources)"
            rec["keys"].append(kr)
        if roots:
            rec["relink"] = relink(sc0, {"본문": [], "SI": []}, [])
        return rec
    fm, fs = [_file_facts(p, box) for p in main], [_file_facts(p, box) for p in si]
    same = _same_sha(fm, fs)
    rec.update(pdf_facts={"main": fm, "si": fs}, pdf_same_file=same)
    d = {}
    try:
        meta, _skipped = extract([str(p) for p in main + si], slug, dry=True, dpi=dpi, maxpx=maxpx, diag=d)
    except Exception as e:                     # 한 편이 깨져도 나머지는 계속 (그 편은 pdf_error 로 남긴다)
        rec["error"] = f"{type(e).__name__}: {e}"
        for k in keys or ["*"]:
            rec["keys"].append(krec(k, cause="pdf_error", detail=rec["error"]))
        return rec
    src = d.get("by_src", [])
    found = {}
    for r in meta["figures"]:
        found.setdefault(r["key"], r)
    rec["now_figures"] = len(meta["figures"])
    sc = _source_check(t.get("figs"), meta["figures"], same_file=same, present={"본문": bool(main), "SI": bool(si)})
    rec["source_check"] = sc
    for side, fx in (("본문", fm), ("SI", fs)):
        if sc[side]["suspect"]:                # 원본이 아닌 듯한 파일 — 링크 대상 · 첫 쪽 글은 싣지 않는다 (개인 파일일 수 있다 · lab 12-08)
            for f in fx:
                f.update(link=REDACTED if f.get("link") else None, head=None, redacted=True)
    chars, pages = sum(s["chars"] for s in src), sum(s["pages"] for s in src)
    notext = chars < NO_TEXT_CPP * max(1, pages)
    if t["zero"] and not keys:                 # digest 가 번호를 안 대는 그림 0 개 논문 — PDF 가 스스로 대는 번호로 본다
        pk = set(found)
        for s in src:
            pk |= {x[0] for x in s["near"] + s["skipped"]} | {x[0] for x in s["refs"]}
        keys = sorted((k for k in pk if _key_parts(k)), key=_key_order)[:30]
        rec["keys_from"] = "PDF"
    if not keys:                               # 깊이 볼 명령은 키 없이 --why (그 PDF 의 캡션 전부)
        rec["keys"].append(krec("*", cause="no_text_layer" if notext else "no_text", chars=chars, pages=pages,
                                detail=f"글 {chars} 자 / {pages} 쪽 · 캡션 꼴 · 참조 번호 0",
                                why_cmd=" ".join(_sh(x) for x in [sys.executable, str(Path(__file__).resolve()), "--why",
                                                                  "--slug", slug, "--pdf"] + [str(q) for q in main + si])))
        return rec
    pending = [k for k in keys if k not in found]
    scan = {k: {"captions": [], "lines": []} for k in pending}
    for s in src if pending else ():
        for k, x in _gap_scan(s["src"], pending, s["si"], s["chapter"], s["blocks"], s.get("mid_split"),
                              keep=bool(pages_dir)).items():
            scan[k]["captions"] += x["captions"]
            scan[k]["lines"] += x["lines"]
    for k in keys:
        kr = krec(k)
        side_ok = bool(si) if kr["side"] == "SI" else bool(main)
        scs = sc.get(kr["side"]) or {}
        if scs.get("suspect"):                 # 그 쪽 PDF 가 원본이 아닌 듯 — 거기서 잘리든 말든 그 키의 원인은 PDF 다 (found_now 보다 먼저)
            fx = (fs if kr["side"] == "SI" else fm) or [{}]
            kr.update(cause="pdf_mismatch", mismatch=dict(scs, side=kr["side"], same_file=same,
                                                            facts={x: fx[0].get(x) for x in ("path", "pages", "bytes", "fig_words")}))
            if k in found:                     # 그 PDF 가 그 번호로 자른 것 (참고 — 다른 문서의 같은 번호일 수 있다 · luo2022 fS2)
                r = found[k]                   # 캡션 글은 싣지 않는다 (원본이 아닌 듯한 파일의 글 · REDACTED)
                kr["now"] = {"src": r["src"], "page": r["page"], "bbox": r["bbox"], "caption": REDACTED}
        elif k in found:
            r = found[k]
            kr.update(cause="found_now", now={"src": r["src"], "page": r["page"], "bbox": r["bbox"],
                                              "caption": r["caption"][:160], "w": r["w"], "h": r["h"]})
            if r.get("weak_gfx"):              # 약한 그림 판정으로 들어온 크롭 (2026-12-08) — 눈으로 볼 표지
                kr["now"]["weak_gfx"] = r["weak_gfx"]
        else:
            sk = [(Path(s["src"]).name, p, w) for s in src for kk, p, w in s["skipped"] if kk == k]
            caps, lines = scan[k]["captions"], scan[k]["lines"]
            lines.sort(key=lambda x: (CAND_ORDER.index(x["cand"]), x["src"], x["page"]))
            kr.update(captions=caps, skipped=[f"{n} p{p} {w}" for n, p, w in sk], candidates=lines[:GAP_MAX_LINES],
                      n_lines={c: n for c in CAND_ORDER if (n := sum(1 for x in lines if x["cand"] == c))})
            cap0 = next((c for c in caps if sk and (c["src"], c["page"]) == sk[0][:2]), caps[0] if caps else None)
            if cap0 is not None and kr["captions"][0] is not cap0:
                kr["captions"] = [cap0] + [c for c in caps if c is not cap0]   # 떨어진 그 캡션을 맨 앞에 (detail 이 그걸 쓴다)
            mid = [x for x in lines if x["cand"] == "mid_caption"]
            rej = [x for x in lines if x["cand"] in ("head_rejected", "line_label")]
            if sk:
                m_ = cap0 and cap0.get("merged")
                if cap0 and cap0.get("rotated_deg") == 90 and m_ and (m_[3] - m_[1]) > (m_[2] - m_[0]):
                    kr["cause"] = "crop_rotated"   # 누운 캡션 (세로로 긴 띠) — 사유 글보다 이게 뿌리다
                else:
                    kr["cause"] = next((c for h, c in SKIP_CAUSES if sk[0][2].startswith(h)), "crop_other")
            elif caps:
                kr["cause"] = "crop_other"     # 캡션은 받았는데 크롭도 제외 기록도 없다 — 있으면 안 되는 길
            elif mid:
                kr.update(cause="caption_mid_block", branch=mid[0]["branch"])   # branch = 나누지 않은 막이 (MID_GUARDS)
            elif rej:
                kr.update(cause="caption_rejected", branch=rej[0]["branch"])
            elif not side_ok:
                kr["cause"] = "pdf_not_found"
            elif lines:
                kr["cause"] = "refs_only"
            elif notext:
                kr.update(cause="no_text_layer", chars=chars, pages=pages)
            else:
                kr["cause"] = "no_text"
        kr["detail"] = _gap_detail(kr["cause"], kr)
        # 한 키를 깊이 볼 명령 (`--why --why_key`) — 그 캡션 · 후보가 나온 PDF (없으면 그 쪽 PDF) · 지금 돌린 파이썬 · 절대 경로
        byname = {p.name: p for p in main + si}
        hit_src = [x["src"] for x in kr["captions"] + kr["candidates"] if x.get("src") in byname]
        pdf_k = [byname[hit_src[0]]] if hit_src else ((si if kr["side"] == "SI" else main) or main + si)
        kr["why_cmd"] = " ".join(_sh(x) for x in [sys.executable, str(Path(__file__).resolve()), "--why", "--why_key", k,
                                                  "--slug", slug, "--pdf"] + [str(q) for q in pdf_k])
        if pages_dir and kr["cause"] in GAP_RENDER_CAUSES:
            kr["render"], err = _gap_render_key(slug, kr, byname, pages_dir)
            if err:
                kr["render_error"] = err
        for c in kr["captions"]:
            c.pop("_r", None)                  # 보고 파일에는 칸 (_why_json) 만
        rec["keys"].append(kr)
    if roots:                                  # 맨 끝에 — 후보 extract 가 굵은 머리 기록 (_TYPO_CAPS) 을 바꾸므로 이 편 판정이 다 끝난 뒤
        rec["relink"] = relink(sc, {"본문": main, "SI": si}, [f.get("sha16") for f in fm + fs])
    return rec


def why_gaps(box, only="", slug=None, out_path=None, dpi=300, maxpx=3000, pages_dir=None, roots=None, find=False,
             relink_apply=False, find_timeout=FIND_TIMEOUT):
    """빠진 그림 묶음 진단 (`--why_gaps`) — `--audit` 의 번호 구멍 · 그림 0 개 논문을 한 번에 `--why` 처럼 본다 (읽기만).

    ① 대상: `_gap_targets` (번호 구멍 중 digest 가 그 번호를 다루는 것 + 그림 0 개 · `--only` 부분 일치 · `--slug` 정확히)
    ② PDF: match_inbox (box = `--inbox_dir` · pdf_map.tsv 우선) → 없으면 figures.json sources → 없으면 pdf_not_found 로 적는다
    ③ 원인: extract(dry) 가 지금 그 키를 자르나 (found_now) · 제외 사유 (영역 없음 · 그래픽 없음 · 거의 백지) · 캡션을 못 찾았으면
       그 번호를 가리키는 줄 (블록 가운데 캡션 · 떨어진 캡션 머리 + is_caption 갈래 · 본문 참조) — 어휘는 GAP_CAUSES · CAPTION_BRANCHES
    ④ 출력: 보고 파일 (기본 litdb/_curation/crop_gaps_why_<YYYY_MM_DD>.json) · 화면은 논문마다 한 줄 + 원인별 개수 + 원인마다 예 2 개
    ⑤ 원본 대조 (2026-12-08): 논문마다 pdf_facts · pdf_same_file · source_check — 의심 쪽 키는 pdf_mismatch (화면에 의심 편 목록) ·
       pages_dir (`--why_pages`) = 캡션 · 후보 줄이 있는 실패 키 (GAP_RENDER_CAUSES) 의 쪽 그림 JPEG · roots (`--pdf_roots`) = 의심 쪽 PDF 와
       같은 이름 파일을 그 뿌리들에서 찾아 저장 행과 대조 (relink 칸 · same_page 많은 차례 = 원본 후보) · PDF 없는 쪽 (저장 행 ·
       sources 이름이 있는 쪽) 도 찾는다.
    ⑥ find (`--pdf_find`) = 이름이 달라도 digest 머리의 DOI · 제목이 첫 FIND_PAGES 쪽 글에 있는 PDF 를 후보로 (뿌리 PDF 전부를 한 번 읽는다) ·
       relink_apply (`--relink_apply`) = 확인된 첫 후보 (confirmed True) 로 box 의 링크를 바꿔 건다 (`_apply_relink` · box 는 링크만 든 폴더 ·
       litdb/inbox 는 거부) — 바꾼 뒤의 진단은 다음 실행에서 본다 · find_timeout (`--find_timeout` · 기본 FIND_TIMEOUT 초) = 후보 한 장의
       읽기 · 대조가 이걸 넘으면 끊고 '시간 초과' 로 남긴다 (화면 ⏱ · summary cand_timeouts · `_timed`).
    반환 0 · 보고 파일 · 쪽 그림 폴더가 그림 폴더 · digest 폴더 안이면 2 (쓰지 않는다) · find · relink_apply 인데 roots 가 없거나
      relink_apply 인데 box 가 litdb/inbox 이거나 진짜 PDF 가 들었으면 2 (아무것도 안 쓴다).
    ⛔ 못 하는 것: 크롭을 고치거나 다시 자르지 않는다 (원인만 적는다) · found_now 는 '지금 판으로 다시 돌리면 생긴다' 는 뜻이지 그 크롭이
      맞는 그림이라는 뜻이 아니다 · 매처가 엉뚱한 PDF 를 붙이면 원인도 엉뚱하다 (pdf.how 칸을 본다) · 캡션과 그림이 다른 쪽인 배치 ·
      두 쪽에 걸친 그림은 crop_no_graphics · crop_no_region 으로만 보인다 · 번호 구멍은 그림만 (표 · 도식 · 끝 번호는 대상 아님) ·
      digest 언급 수는 `digest_mentions` 의 셈 (정확한 인용 수 아님) · pdf_mismatch 의 한계는 `_source_check` (추출기 퇴행도 의심으로 보인다 ·
      저장 행 3 개 미만인 쪽은 같은 파일 규칙만) · relink 는 이름이 같은 파일 (find 면 + 첫 쪽들에 DOI · 제목이 있는 파일) 만 찾는다 ·
      스캔본 (글 없음) 원본은 내용으로 못 찾는다.
    """
    box = Path(box)
    out_path = Path(out_path) if out_path else ROOT / "litdb" / "_curation" / f"crop_gaps_why_{time.strftime('%Y_%m_%d')}.json"
    for what, pth in (("보고 파일", out_path), ("쪽 그림 폴더", pages_dir)):
        if pth is None:
            continue
        op = Path(pth).resolve()
        for guard in (OUT_ROOT, PAPERS):
            g = Path(guard).resolve()
            if op == g or g in op.parents:
                print(f"⛔ {what}을 {guard} 안에 쓰지 않는다 (--why_gaps 는 읽기만 — 크롭 · figures.json · digest 를 안 건드린다): {pth}")
                return 2
    if (find or relink_apply) and not roots:
        print("⛔ --pdf_find · --relink_apply 는 --pdf_roots <폴더> … 와 같이 쓴다 (어디서 찾을지가 없다)")
        return 2
    if relink_apply:                           # 링크를 바꾸는 유일한 길 — 링크만 든 따로 폴더에서만 (진짜 inbox · 진짜 PDF 는 안 건드린다)
        if box.resolve() == INBOX.resolve():
            print(f"⛔ --relink_apply 는 litdb/inbox 에 안 쓴다 — 링크만 든 따로 폴더 (예 ~/litdb_gap_inbox) 를 --inbox_dir 로: {box}")
            return 2
        real = sorted(q.name for q in box.rglob("*") if q.suffix.lower() == ".pdf" and not q.is_symlink() and q.is_file())
        if real:
            print(f"⛔ --relink_apply 는 링크만 든 폴더에서만 — 진짜 PDF {len(real)} 개 (예 {real[0]}) · 아무것도 안 바꾼다")
            return 2
    if pages_dir is not None:
        try:
            import PIL                         # noqa: F401 — 쪽 그림은 PIL 로 그린다 · 없으면 시작 전에 멈춘다 (조용히 빈 폴더 금지)
        except ImportError:
            print("⛔ --why_pages 는 PIL (pillow) 이 있어야 한다 — ~/.venvs/litdb/bin/pip install -q pillow")
            return 2
        Path(pages_dir).mkdir(parents=True, exist_ok=True)
    targets, excluded = _gap_targets(only, slug)
    buf, assign = io.StringIO(), {}
    if targets:                                # 대상이 없으면 inbox 를 안 훑는다 (랩 inbox 는 수백 편 · 1 쪽씩 연다)
        with contextlib.redirect_stdout(buf):  # pdf_map 점검 줄은 보고 파일로 (화면에는 개수만)
            assign, _orphan = match_inbox(box)
    notes = [ln.rstrip() for ln in buf.getvalue().splitlines() if ln.strip()]
    nkey = sum(len(t["keys"]) or 1 for t in targets)
    print(f"=== --why_gaps: 대상 {len(targets)}편 (번호 공백 + digest 언급 {sum(1 for t in targets if not t['zero'])} · "
          f"그림 0 개 {sum(1 for t in targets if t['zero'])}) · 빠진 키 {nkey} · inbox {box}")
    print(f"   뺀 논문: digest 가 빠진 번호를 안 다룸 {len(excluded['no_digest_mention'])} · digest 없음 {len(excluded['no_digest'])}"
          f" · 색인 못 읽음 {len(excluded['unreadable_json'])} (목록은 보고 파일)"
          + (f" · pdf_map 점검 {len(notes)} 줄 (보고 파일)" if notes else ""))
    root_stats, root_s = None, None
    if roots and targets:                      # 뿌리는 맨 앞에 한 번 훑는다 — 의심 편이 없어도 (보고에 '훑었는데 없음' 과 '없는 뿌리' 를 가른다)
        t_r = time.time()
        _pdf_index(roots)
        root_stats = _ROOT_STATS[tuple(str(Path(r).expanduser()) for r in roots)]
        root_s = round(time.time() - t_r, 1)
        miss = [s["root"] for s in root_stats if not s["exists"]]
        print(f"   --pdf_roots: 뿌리 {len(root_stats)} · PDF {sum(s['pdfs'] for s in root_stats)} 개 · {root_s} s"
              + (f" · ⚠ 없는 뿌리 {len(miss)}: {' · '.join(miss)}" if miss else ""))
    heads = None
    if find and roots and targets:             # 내용으로 찾기 — 뿌리 PDF 의 첫 쪽들을 한 번만 읽는다 (편마다 다시 안 읽는다)
        t_h = time.time()
        allp = sorted({c for ps in _pdf_index(roots).values() for c in ps})
        new, bad = _pdf_heads(allp)
        heads = {"files": len(allp), "read": new, "unreadable": bad, "pages": FIND_PAGES, "s": round(time.time() - t_h, 1)}
        print(f"   --pdf_find: 첫 {FIND_PAGES} 쪽 글 {len(allp)} 개 · 못 읽음 {bad} · {heads['s']} s · 후보 한 장 시간 제한 {find_timeout:g} s",
              flush=True)
    papers, t_all = [], time.time()
    for i, t in enumerate(targets, 1):
        print(f"[{i}/{len(targets)}] {t['slug'][:60]} … ", end="", flush=True)
        t0 = time.time()
        try:
            rec = _why_gaps_paper(t, assign.get(t["slug"]), box, dpi=dpi, maxpx=maxpx, pages_dir=pages_dir, roots=roots,
                                  find=find, find_timeout=find_timeout)
        except Exception as e:                 # 진단 쪽 결함 — 그 편만 pdf_error 로 남기고 계속
            rec = {"slug": t["slug"], "error": f"{type(e).__name__}: {e}", "keys": [
                {"key": k, "cause": "pdf_error", "branch": None, "detail": f"진단 오류 {type(e).__name__}: {e}",
                 "digest_mentions": t["mentions"].get(k, 0)} for k in (t["keys"] or ["*"])]}
        if relink_apply and rec.get("relink"):
            try:
                rec["relinked"] = _apply_relink(box, t, rec)
            except Exception as e:             # 한 편의 링크 바꾸기가 깨져도 나머지는 계속 (그 편은 오류로 남긴다)
                rec["relinked_error"] = f"{type(e).__name__}: {e}"
        rec["elapsed_s"] = round(time.time() - t0, 1)
        papers.append(rec)
        pdf = rec.get("pdf") or {}
        nto = sum(1 for rows in (rec.get("relink") or {}).values() for r in rows if r.get("timeout"))
        print(f"({len(pdf.get('main', []))}+{len(pdf.get('si', []))} PDF · {rec['elapsed_s']} s) "
              + " · ".join(f"{x['key']} {x['cause']}{'/' + x['branch'] if x.get('branch') else ''}" for x in rec["keys"][:6])
              + (f" · 외 {len(rec['keys']) - 6}" if len(rec["keys"]) > 6 else "")
              + (f" · ⏱ 후보 시간 초과 {nto}" if nto else ""), flush=True)
    for p in papers:                           # 실제 경로 (_path · 링크 바꾸기 용) 는 보고 파일에 안 싣는다 (확인 못 한 후보 경로는 이미 가렸다)
        for rows in (p.get("relink") or {}).values():
            for r in rows:
                r.pop("_path", None)
    keys = [(p["slug"], x) for p in papers for x in p["keys"]]
    by = Counter(x["cause"] for _s, x in keys)
    br = Counter(x["branch"] for _s, x in keys if x["cause"] == "caption_rejected")
    sides = [(p, side, v) for p in papers for side, v in (p.get("source_check") or {}).items()]
    acts = [a for p in papers for a in p.get("relinked") or ()]
    report = {
        "generated": time.strftime("%Y-%m-%d %H:%M"), "tool": "tools/litdb/extract_figures.py --why_gaps",
        "inbox": _tilde(box), "only": only or None, "slug": slug or None, "dpi": dpi, "maxpx": maxpx,
        "elapsed_s": round(time.time() - t_all, 1),
        "causes": GAP_CAUSES, "caption_branches": CAPTION_BRANCHES, "mid_guards": MID_GUARDS, "bound_kinds": BOUND_KINDS,
        "summary": {"papers": len(papers), "keys": len(keys), "by_cause": dict(by.most_common()),
                    "caption_rejected_by_branch": dict(br.most_common()),
                    "papers_pdf_not_found": sum(1 for p in papers if p.get("pdf") and not (p["pdf"]["main"] or p["pdf"]["si"])),
                    "papers_pdf_suspect": sum(1 for p in papers if any(v.get("suspect") for v in (p.get("source_check") or {}).values())),
                    "papers_same_file": sum(1 for p in papers if p.get("pdf_same_file")),
                    "sides_no_pdf": sum(1 for _p, _sd, v in sides if v.get("no_pdf") and v.get("stored")),
                    "sides_searched": sum(1 for _p, sd, _v in sides if sd in (_p.get("relink") or {})),
                    "sides_confirmed": sum(1 for _p, sd, _v in sides
                                           if any(r.get("confirmed") is True for r in (_p.get("relink") or {}).get(sd) or ())),
                    "relinked_done": sum(1 for a in acts if a.get("done")),
                    "relinked_skipped": sum(1 for a in acts if not a.get("done")),
                    "cand_timeouts": sum(1 for p in papers for rows in (p.get("relink") or {}).values() for r in rows
                                         if r.get("timeout"))},
        "mismatch_rule": {"min_stored": MISMATCH_MIN, "frac_same_page": MISMATCH_FRAC},
        "pages_dir": _tilde(Path(pages_dir).resolve()) if pages_dir is not None else None,
        "pages_written": sum(1 for _s, x in keys if x.get("render")),
        "pdf_roots": [_tilde(Path(r).expanduser()) for r in roots] if roots else None,
        "pdf_roots_index": root_stats, "pdf_roots_s": root_s,
        "find": bool(find), "find_rule": {"pages": FIND_PAGES, "title_min": FIND_TITLE_MIN, "title_len": FIND_TITLE_LEN,
                                          "doi_min": FIND_DOI_MIN, "timeout_s": find_timeout} if find else None, "pdf_heads": heads,
        "cand_timeout_s": find_timeout if roots else None,
        "relink_apply": bool(relink_apply), "box_resolved": _tilde(box.resolve()) if relink_apply else None,
        "excluded": excluded, "match_notes": notes, "papers": papers}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n=== 원인별 (키 {len(keys)} 개 · {len(papers)} 편 · {report['elapsed_s']} s)")
    for c in GAP_CAUSES:
        if by.get(c):
            sub = (" (" + " · ".join(f"{b} {n}" for b, n in br.most_common()) + ")") if c == "caption_rejected" else ""
            print(f"  {c:<18} {by[c]:>4}{sub}")
    print("=== 원인마다 예 (2 개씩 · 나머지는 보고 파일)")
    for c in GAP_CAUSES:
        for s, x in [(s, x) for s, x in keys if x["cause"] == c][:2]:
            print(f"  {c:<18} {s[:40]} {x['key']}: {x.get('detail', '')[:110]}")
    def cand_line(p, side):
        rl = (p.get("relink") or {}).get(side)
        if rl is None:
            return ""
        if not rl:
            return " · 후보 0"
        b = rl[0]
        ok = {True: "✓", False: "✗"}.get(b.get("confirmed"), "?")
        nt = sum(1 for r in rl if r.get("timeout"))
        return (f" · 후보 {len(rl)} (최선 {ok} {b.get('same_page')}/{b.get('stored')} {'+'.join(b.get('match') or [])} "
                f"{str(b.get('path'))[-56:]})" + (f" · ⏱ 시간 초과 {nt}" if nt else ""))
    sus = [(p, side, v) for p, side, v in sides if v.get("suspect")]
    if sus:
        print(f"=== 원본과 다른 듯한 PDF (쪽 {len(sus)} · 편 {report['summary']['papers_pdf_suspect']} · 본문=SI 같은 파일 "
              f"{report['summary']['papers_same_file']}) — 저장 행 중 같은 키 · 같은 쪽으로 다시 잘린 수 · 후보 ✓ = 원본 확인")
        for p, side, v in sus[:12]:
            print(f"  {p['slug'][:44]:<44} {side:<3} {v['same_page']}/{v['stored']}" + cand_line(p, side))
        if len(sus) > 12:
            print(f"  … 외 {len(sus) - 12} (보고 파일)")
    nop = [(p, side, v) for p, side, v in sides if v.get("no_pdf") and side in (p.get("relink") or {})]
    if nop:
        print(f"=== PDF 없는 쪽 (저장 행 · sources 이름이 있는 쪽 {len(nop)}) — 원본 후보")
        for p, side, v in nop[:12]:
            print(f"  {p['slug'][:44]:<44} {side:<3} 저장 {v['stored']}" + cand_line(p, side))
        if len(nop) > 12:
            print(f"  … 외 {len(nop) - 12} (보고 파일)")
    if relink_apply:
        done = [a for a in acts if a.get("done")]
        print(f"=== 링크 바꿈 (--relink_apply · {report['box_resolved']}): 바꿈 {len(done)} · 안 바꿈 {len(acts) - len(done)}"
              + (" — 바뀐 링크의 진단은 다음 실행에서 본다" if done else ""))
        for a in acts[:20]:
            print(f"  {a['slug'][:40]:<40} {a['side']:<3} {a.get('link')} → "
                  + (str(a['new'])[-60:] if a.get("done") else f"(안 바꿈: {a.get('skip')})"))
        for p in papers:
            if p.get("relinked_error"):
                print(f"  ⚠ {p['slug'][:40]} 링크 바꾸기 오류: {p['relinked_error']}")
    if report["summary"]["cand_timeouts"]:
        print(f"⏱ 후보 시간 초과 {report['summary']['cand_timeouts']} 장 ({find_timeout:g} s) — 대조 안 함 · 링크 안 걸었다 · 경로 가림 "
              "(sha16 · 바이트 · 쪽은 보고 파일) · 늘리려면 --find_timeout <초>")
    if pages_dir is not None:
        print(f"→ 쪽 그림 {report['pages_written']} 장 · {report['pages_dir']}")
    try:
        shown = out_path.relative_to(ROOT)
    except ValueError:
        shown = out_path
    print(f"→ {shown}")
    return 0


# ── 빠진 것만 채우는 다시 자르기 (`--fill_gaps` · 2026-12-02 · 대피 세션 · 인계 카드 §2 다음 1) ─────────────────────────────
#   대상 · PDF 찾기는 `--why_gaps` 와 같은 길 (_gap_targets · match_inbox → figures.json sources).
#   ① extract(dry) 로 지금 잘리는 빠진 키를 고르고 ② 그런 키가 있는 논문만 extract 를 **임시 폴더**에 그대로 돌려 (OUT_ROOT 를 잠깐
#   바꾼다 — 보통 실행과 같은 PNG 바이트) ③ 지금 figures.json 에 없는 키만 PNG · 색인 행으로 옮긴다.
#   있는 행 · PNG (recrop · manual_crop 포함) · 다른 키 · 맨 위 칸은 안 건드린다 — figures.json 은 줄이 더해질 뿐이다 (같은 꼴로 못 쓰면 그 편은 안 쓴다).
#   기본은 미리보기 (보고 파일만 · 크롭 · figures.json · _sources.json 안 씀) · --apply 로 실제로 더한다.
# 키를 안 옮긴 사유 — **고정 어휘** (보고 파일의 skip · 사유별로 묶는 열쇠). 차례 = 거르는 차례.
FILL_SKIPS = {
    "no_keys": "채울 키가 없다 (digest 가 번호를 안 대는 그림 0 개 논문)",
    "pdf_not_found": "본문 · SI PDF 를 못 찾았다 (inbox 매처 · pdf_map · figures.json sources) · 또는 그 키 쪽 (본문 / SI) PDF 만 없다 "
                     "(그 쪽 키만 · withdrawn 다음 · pdf_mismatch 앞에 거른다 · lab 실측 12-08: PDF 없는 쪽이 pdf_mismatch 로 셌다)",
    "pdf_error": "PDF 를 열거나 자르다가 오류 · 미리보기와 실제 추출이 다름 (detail 칸)",
    "key_present": "figures.json 에 이미 그 키가 있다 — 덮어쓰지 않는다",
    "withdrawn": "사람이 판정해서 뺀 키다 (figures.json withdrawn · 판정 기록) — 다시 잘려도 넣지 않는다 (손으로 다시 자르거나 "
                 "사람이 withdrawn 항목을 지운 뒤 · 실측 2026-12-02 ② 미리보기가 ① 에서 뺀 zaby2026 fS2 · fS17 을 도로 넣으려 했다)",
    "pdf_mismatch": "그 쪽 (본문 / SI) PDF 가 크롭 원본과 다른 듯하다 (`_source_check` — 저장 행의 절반 넘게를 같은 키 · 같은 쪽으로 못 자름 · "
                    "또는 본문과 SI 가 같은 파일) — 그 쪽 키는 잘려도 옮기지 않는다 (실측 2026-12-02 luo2022 fS2 = 남의 문서 쪽 · 2026-12-08)",
    "not_cropped_now": "지금 추출기로도 안 잘린다 — 원인은 --why_gaps 보고",
    "dup_label": "새 추출에서 같은 번호 캡션이 둘 이상 — 어느 쪽이 그 번호인지 사람이 고른다 (옮기지 않는다 · 캡션마다 패널 글자가 "
                 "다른 묶음 'Figure 2(a):' · 'Figure 2(b):' 은 한 그림의 패널이라 묶음째 더한다 · 2026-12-02 ③ pranami2015 fS2)",
    "src_mismatch": "새 크롭의 PDF 가 이 논문의 기존 크롭 · sources 의 PDF 와 다르다 (매처가 다른 판 · 다른 논문을 붙였을 수 있다)",
    "page_order": "새 크롭의 쪽이 번호 차례를 깬다 (같은 PDF · 같은 종류 · 같은 계열 (본문 / S) 의 앞 번호보다 앞 쪽 · 뒤 번호보다 뒤 쪽) — "
                  "다른 문서의 같은 번호를 잘랐을 수 있다 (실측 2026-12-02 luo2022 fS2 = SI p1 의 남의 'Figure 2')",
    "overlap": "새 그림 크롭이 같은 쪽 기존 그림 크롭 (다른 번호 · 추출기가 자른 행) 과 크게 겹친다 (작은 쪽 넓이의 절반 이상) — "
               "둘 중 하나는 틀렸다 · 어느 쪽인지 도구는 모른다 (실측 2026-12-02 nisar2024 f5 · zaby2026 fS2/fS3)",
    "file_taken": "그 파일 이름이 이미 있다 (디스크 · 다른 행 · git 색인) — 덮어쓰지 않는다",
    "png_not_on_disk": "이 폴더의 기존 PNG 가 디스크에 없다 (sparse-checkout?) — 그 편은 안 쓴다 (git sparse-checkout add '/litdb/figures/<slug>/*.png' 뒤 다시)",
    "json_format": "figures.json 을 같은 꼴 (들여쓰기 · 이스케이프 · 끝 줄바꿈) 로 다시 쓸 수 없다 (손으로 고친 꼴) — 그 편은 안 쓴다",
}
GAP_FILL_TAG = "--fill_gaps"                   # 더한 행의 gap_fill 값 = '<날짜> --fill_gaps'
FILL_OVERLAP = 0.5                             # overlap 문턱 — 겹친 넓이 / 두 크롭 중 작은 넓이 (이 값 이상이면 옮기지 않는다)
_LABEL_NUM_RE = re.compile(r"(S?)(\d+)(?:-(\d+))?(.*)$", re.S)


def _label_num(label):
    """라벨 → (S 여부, 번호 튜플) · 번호로 시작하지 않는 라벨 ('eq1' · 'V1' · 없음) 은 None — 차례 견주기에서 뺀다.
    (_label_sortkey 는 못 읽는 라벨을 번호 0 으로 두는데, 그대로 쓰면 그 행이 모든 번호의 '앞 번호' 가 된다.)"""
    m = _LABEL_NUM_RE.match(str(label or ""))
    if not m:
        return None
    s, a, b, _ = m.groups()
    return (bool(s), (int(a),) + ((int(b),) if b else ()))


def _int_page(r):
    try:
        return int(r.get("page"))
    except (TypeError, ValueError):
        return None


def _panel_letter(caption):
    """캡션 머리의 번호에 붙은 괄호 패널 글자 ('Figure 2(a): …' → 'a') · 없으면 None (CAP_RE 의 panel · 2026-12-02 ③)."""
    m = CAP_RE.match(" ".join((caption or "").split()))
    return m.group("panel").lower() if m and m.group("panel") else None


def _panel_group(meta, r):
    """새 추출의 같은 번호 묶음 (duplicate_labels) 중 r 이 든 묶음이 **한 그림의 패널들**이면 그 행들 (meta 차례) · 아니면 None.
    패널 묶음 = 묶음의 모든 캡션이 번호에 붙은 패널 글자를 갖고 ('Figure 2(a):' · 'Figure 2(b):') 그 글자가 다 다르다.
    ⛔ 못 하는 것: 패널 글자 없이 같은 번호인 묶음 (두 문서 · 이어지는 쪽 · 오인) 은 여전히 사람이 고른다 (dup_label)."""
    for d_ in meta.get("duplicate_labels") or []:
        ks = list(d_.get("keys") or [])
        if r.get("key") not in ks:
            continue
        rows = [x for x in meta.get("figures") or [] if x.get("key") in ks]
        lets = [_panel_letter(x.get("caption")) for x in rows]
        if len(rows) == len(ks) >= 2 and all(lets) and len(set(lets)) == len(lets):
            return rows
        return None
    return None


def _fill_page_order(r, figs):
    """새 행 r 의 쪽이 기존 행들의 번호 차례를 깨면 그 사정 (str) · 아니면 None.

    견주는 행 = 같은 PDF (src) · 같은 종류 (kind) · 같은 계열 (본문 / S) · 번호로 읽히는 라벨 · 쪽이 있는 행.
    앞 번호들 중 가장 뒤 쪽보다 앞이거나 · 뒤 번호들 중 가장 앞 쪽보다 뒤면 깬다 (같은 쪽은 통과 · 같은 번호 (패널 꼬리) 는 안 견준다).
    ⛔ 못 하는 것: 2 단 조판에서 폭 넓은 그림 (figure*) 이 다음 쪽으로 밀려 번호 차례가 정말로 뒤바뀐 논문도 막는다 (보고에 남는다 ·
      사람이 본다 — 2026-12-02 기존 행 전수에서 이런 행이 6 편 32 행) · 기존 행 하나가 틀린 쪽에 있으면 맞는 새 크롭도 막힌다 (detail 에 그 행)."""
    kr, p = _label_num(r.get("label")), _int_page(r)
    if kr is None or p is None:
        return None
    lo = hi = None
    for x in figs:
        if x.get("key") == r.get("key") or x.get("src") != r.get("src") or x.get("kind") != r.get("kind"):
            continue
        kx, px = _label_num(x.get("label")), _int_page(x)
        if kx is None or px is None or kx[0] != kr[0] or kx[1] == kr[1]:
            continue
        if kx[1] < kr[1] and (lo is None or px > lo[1]):
            lo = (x.get("key"), px)
        if kx[1] > kr[1] and (hi is None or px < hi[1]):
            hi = (x.get("key"), px)
    if lo and p < lo[1]:
        return f"새 {r.get('key')} p{p} < 앞 번호 {lo[0]} p{lo[1]}"
    if hi and p > hi[1]:
        return f"새 {r.get('key')} p{p} > 뒤 번호 {hi[0]} p{hi[1]}"
    return None


def _pt_bbox(b):
    """[x0, y0, x1, y1] 이 유한한 수 넷이고 넓이가 있으면 그대로 · 아니면 None."""
    if not (isinstance(b, (list, tuple)) and len(b) == 4):
        return None
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in b):
        return None
    return list(b) if b[2] > b[0] and b[3] > b[1] else None


def _fill_overlap(r, figs, frac=FILL_OVERLAP):
    """새 그림 행 r 의 크롭이 같은 PDF · 같은 쪽 기존 그림 크롭 (다른 번호) 과 겹친 넓이 / 작은 쪽 넓이 ≥ frac 이면 그 사정 (str) · 아니면 None.

    다른 번호 두 그림이 같은 자리를 차지할 수는 없다 — 둘 중 하나는 틀렸다. 어느 쪽인지는 도구가 모른다 (2026-12-02 실측:
    nisar2024 f5 는 새 크롭이 그림 6 자리였고 · zaby2026 fS3 · fS5 · fS18 은 기존 fS2 · fS4 · fS17 이 옆 그림을 잘라 놓은 것이었다).
    견주지 않는 행: 표 (표 크롭은 쪽 전체로 잡히는 일이 흔하다) · 손 크롭 (manual_crop — bbox 가 픽셀 단위인 행이 있다) ·
    같은 번호 (패널 · 부분 크롭 'f2c' 등) · bbox 가 없거나 깨진 행. 새 행이 표면 견주지 않는다."""
    b = _pt_bbox(r.get("bbox"))
    if r.get("kind") != "figure" or b is None:
        return None
    kr, p = _label_num(r.get("label")), _int_page(r)
    best = None
    for x in figs:
        if (x.get("key") == r.get("key") or x.get("kind") != "figure" or x.get("manual_crop")
                or x.get("src") != r.get("src") or _int_page(x) != p):
            continue
        kx = _label_num(x.get("label"))
        if kr is not None and kx is not None and kx == kr:
            continue                           # 같은 번호의 패널 · 부분 크롭은 안에 들어 있는 게 맞다
        c = _pt_bbox(x.get("bbox"))
        if c is None:
            continue
        iw, ih = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
        if iw <= 0 or ih <= 0:
            continue
        q = iw * ih / min((b[2] - b[0]) * (b[3] - b[1]), (c[2] - c[0]) * (c[3] - c[1]))
        if q >= frac and (best is None or q > best[1]):
            best = (x.get("key"), q, c)
    if best is None:
        return None
    return f"기존 {best[0]} 와 {best[1]:.0%} 겹침 (쪽 {p} · 새 {[round(v, 1) for v in b]} · 기존 {[round(v, 1) for v in best[2]]})"


def _dump_like(old_text, obj):
    """old_text 와 같은 꼴로 obj 를 쓴 글 → str · 그 꼴을 못 찾으면 None.

    꼴 = json.dumps 의 indent (1 · 2 · 4 · None) × ensure_ascii × 끝 줄바꿈 유무. old 를 읽은 것을 그 꼴로 다시 쓰면 old 와 바이트가
    같아야 그 꼴이다 (extract 는 indent=1 · ensure_ascii=False · 끝 줄바꿈 없음). 손으로 고친 꼴이면 None — 그대로 다시 쓰면 더한 줄
    말고도 바뀌는 줄이 생긴다 (리뷰가 어렵고 머지가 꼬인다)."""
    try:
        old_obj = json.loads(old_text)
    except ValueError:
        return None
    for indent in (1, 2, 4, None):
        for ea in (False, True):
            s = json.dumps(old_obj, ensure_ascii=ea, indent=indent)
            for tail in ("", "\n"):
                if s + tail == old_text:
                    return json.dumps(obj, ensure_ascii=ea, indent=indent) + tail
    return None


def _git_tracked(d):
    """폴더 d 바로 아래에서 git 색인에 있는 파일 이름 → set · git 저장소가 아니거나 못 물으면 None.

    sparse-checkout (랩 ~/wt_litdb_gaps 는 PNG 를 안 꺼낸다) 은 PNG 를 디스크에 안 두고 색인에만 둔다 — 디스크만 보면 '빈 이름' 으로
    착각해 같은 이름 PNG 를 새로 쓰고, 그 뒤 `git add --sparse` 가 원래 크롭을 덮어쓴다."""
    try:
        r = subprocess.run(["git", "-C", str(d), "ls-files", "-z", "--", "."], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return {x for x in r.stdout.decode("utf-8", "surrogateescape").split("\0") if x and "/" not in x}


def _fig_sortkey(r):
    """extract 의 정렬과 같은 키 (그림 먼저 · 라벨 · 쪽) — 읽을 수 없는 행은 None (그 행과는 안 견준다)."""
    try:
        return (r.get("kind") != "figure",) + _label_sortkey(r.get("label")) + (int(r.get("page") or 0),)
    except (TypeError, ValueError, AttributeError):
        return None


def _insert_sorted(figs, new):
    """figs (기존 행 · 순서 그대로) 에 new 를 정렬 자리에 끼운 새 목록 — 기존 행끼리의 순서는 안 바꾼다 (손으로 뒤에 붙인 행도 그 자리)."""
    out = list(figs)
    for r in sorted(new, key=_fig_sortkey):
        k = _fig_sortkey(r)
        i = next((j for j, x in enumerate(out) if (kx := _fig_sortkey(x)) is not None and kx > k), len(out))
        out.insert(i, r)
    return out


def _fill_paper(t, v, box, dpi=300, maxpx=3000, apply_it=False, today=None):
    """대상 한 편 → 보고 파일의 논문 항목. apply_it 이면 고른 키의 PNG · 행을 실제로 더한다 (아니면 아무것도 안 쓴다).

    t = `_gap_targets` 의 한 항목 · v = match_inbox 의 그 slug 짝 ({main, si, why}) or None (그러면 figures.json sources 로 찾는다).
    dpi · maxpx 는 그 figures.json 에 적힌 값이 있으면 그것 (기존 크롭과 같은 해상도) · 없으면 인자."""
    global OUT_ROOT
    today = today or time.strftime("%Y-%m-%d")
    slug, keys = t["slug"], list(t["keys"])
    main, si, how = ([Path(p) for p in v["main"]], [Path(p) for p in v["si"]], v["why"]) if v else ([], [], None)
    if not main and not si:
        for rel in t.get("sources") or []:
            p = Path(box) / rel
            if p.is_file() and p.suffix.lower() == ".pdf":
                (si if SI_TAG.search(p.stem) else main).append(p)
        how = "figures.json sources" if (main or si) else None
    sd = OUT_ROOT / slug
    fj = sd / "figures.json"
    rec = {"slug": slug, "pdf": {"main": [_relto(p, box) for p in main], "si": [_relto(p, box) for p in si], "how": how},
           "keys": keys, "added": [], "skipped": [], "needs_checkout": False, "written": False, "error": None}

    def skip(k, why, detail=""):
        rec["skipped"].append({"key": k, "skip": why, "detail": detail})
    if not keys:
        skip("*", "no_keys")
        return rec
    if not main and not si:
        for k in keys:
            skip(k, "pdf_not_found")
        return rec
    old_text = fj.read_text(encoding="utf-8")
    m = json.loads(old_text)
    figs = list(m.get("figures") or [])
    have = {r.get("key") for r in figs}
    wd = {x.get("key"): x for x in (m.get("withdrawn") or []) if isinstance(x, dict) and x.get("key")}   # 사람이 뺀 키 (판정 기록)
    used = {r.get("file") for r in figs if r.get("file")}
    known = {Path(x).name for x in (m.get("sources") or [])} | {r["src"] for r in figs if r.get("src")}
    # ⚠ `m.get("maxpx") or maxpx` 로 쓰면 안 된다 — maxpx 0 (상한 없음) 이 유효한 값이다 (CLAUDE.md 조용히 틀린 경로).
    dpi = m["dpi"] if isinstance(m.get("dpi"), int) and m["dpi"] > 0 else dpi
    maxpx = m["maxpx"] if isinstance(m.get("maxpx"), int) and m["maxpx"] >= 0 else maxpx
    rec.update(known_src=sorted(known), dpi=dpi, maxpx=maxpx)
    pdfs = [str(p) for p in main + si]

    def pick(meta):
        newby = {}
        for r in meta["figures"]:
            newby.setdefault(r["key"], r)
        dup = {k for d_ in meta.get("duplicate_labels") or [] for k in d_.get("keys", [])}
        tracked = _git_tracked(sd)
        out, sk = [], []

        def check(r):                          # 한 행의 거르기 (src · 쪽 차례 · 겹침 · 파일 이름) → (사유, 사정) or None
            if known and r["src"] not in known:
                return "src_mismatch", f"새 {r['src']} · 기존 {', '.join(sorted(known))}"[:200]
            if (po_ := _fill_page_order(r, figs)):
                return "page_order", po_
            if (ov_ := _fill_overlap(r, figs)):
                return "overlap", ov_
            if r["file"] in used or (sd / r["file"]).exists() or (tracked is not None and r["file"] in tracked):
                where = ("다른 행" if r["file"] in used else "디스크" if (sd / r["file"]).exists()
                         else "git 색인 (디스크에는 없다 · sparse?)")
                return "file_taken", f"{r['file']} ← {where}"
            return None
        for k in keys:
            r = newby.get(k)
            if k in have:
                sk.append((k, "key_present", ""))
            elif k in wd:
                sk.append((k, "withdrawn", f"{wd[k].get('date') or '?'} · {' '.join(str(wd[k].get('why') or '').split())[:90]}"))
            elif scx[_side_of(k)].get("no_pdf"):
                sk.append((k, "pdf_not_found", f"{_side_of(k)} PDF 가 없다 (다른 쪽 PDF 에서 같은 번호가 잘려도 옮기지 않는다)"))
            elif scx[_side_of(k)]["suspect"]:
                v_ = scx[_side_of(k)]
                sk.append((k, "pdf_mismatch", f"{_side_of(k)} 저장 행 {v_['stored']} 중 같은 키 · 같은 쪽 {v_['same_page']}"
                           + (" · 본문과 SI 가 같은 파일" if same else "")))
            elif r is None:
                sk.append((k, "not_cropped_now", ""))
            else:
                grp = [r]
                if k in dup or r.get("duplicate_label"):
                    grp = _panel_group(meta, r)
                    if grp is None:
                        sk.append((k, "dup_label", f"같은 번호 {r.get('duplicate_label') or r.get('label')}"))
                        continue
                    present = [g["key"] for g in grp if g["key"] in have]
                    if present:                # 패널 하나만 이미 있으면 묶음이 어긋났다 — 통째로 안 옮긴다
                        sk.append((k, "key_present", f"패널 묶음의 {', '.join(present)} 이 이미 있다"))
                        continue
                bad = next((b_ for g in grp if (b_ := check(g))), None)
                if bad:
                    sk.append((k,) + bad)      # 묶음은 통째로 — 패널 하나라도 걸리면 다 안 옮긴다
                else:
                    out.extend(g for g in grp if g not in out)
        return out, sk, tracked
    try:
        meta0, _sk0 = extract(pdfs, slug, dry=True, dpi=dpi, maxpx=maxpx)      # ① 고르기 — 아무것도 안 쓴다
    except Exception as e:                     # 한 편이 깨져도 나머지는 계속 (그 편은 pdf_error 로 남긴다)
        rec["error"] = f"{type(e).__name__}: {e}"
        for k in keys:
            skip(k, "pdf_error", rec["error"])
        return rec
    try:                                       # 원본 대조 (2026-12-08) — 의심 쪽 키는 pick 이 pdf_mismatch 로 거른다
        same = bool({_sha16(p)[0] for p in main} & {_sha16(p)[0] for p in si})
    except OSError:
        same = False
    scx = _source_check(figs, meta0["figures"], same_file=same, present={"본문": bool(main), "SI": bool(si)})
    rec.update(source_check=scx, pdf_same_file=same)
    cand, sk, tracked = pick(meta0)
    rec["git_index"] = tracked is not None
    for k, w, d_ in sk:
        skip(k, w, d_)
    if not cand:
        return rec
    missing = [r.get("file") for r in figs if r.get("file") and not (sd / r["file"]).is_file()]
    if missing:                                # sparse 로 PNG 가 안 꺼내진 폴더 — 쓰지 않는다 (덮어쓰기 · 깨진 폴더를 막는다)
        rec["needs_checkout"] = True
        for r in cand:
            skip(r["key"], "png_not_on_disk", f"기존 PNG {len(missing)} 장이 디스크에 없다 (예 {missing[0]})")
        return rec
    with tempfile.TemporaryDirectory(prefix="fill_gaps_") as td:
        keep = OUT_ROOT
        OUT_ROOT = Path(td)                    # ② 보통 실행과 같은 길 — PNG 는 임시 폴더에 생긴다
        try:
            meta1, _sk1 = extract(pdfs, slug, dpi=dpi, maxpx=maxpx, relto=box)
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
            for r in cand:
                skip(r["key"], "pdf_error", rec["error"])
            return rec
        finally:
            OUT_ROOT = keep
        cand1, _s1, _t1 = pick(meta1)
        same = {r["key"]: r for r in cand1}
        add = []
        for r in cand:
            r1 = same.get(r["key"])
            if r1 is None or (r1["page"], r1["bbox"], r1["file"], r1["src"]) != (r["page"], r["bbox"], r["file"], r["src"]):
                skip(r["key"], "pdf_error", "미리보기 (dry) 와 실제 추출의 크롭이 다르다")
                continue
            row = dict(r1)
            row["gap_fill"] = f"{today} {GAP_FILL_TAG}"
            add.append(row)
        if not add:
            return rec
        new_m = dict(m)                        # 칸 순서 그대로 — figures 는 제자리 · 새 칸은 끝에
        new_m["figures"] = _insert_sorted(figs, add)
        if not m.get("sources"):
            new_m["sources"] = meta1["sources"]
        keys_added = {r["key"] for r in add}
        if m.get("missing_labels"):            # 큐레이터 손 크롭과 같은 꼴 — 그 번호 공백 항목에 'resolved' 한 칸 (선례 wang2026 · agarwal2026)
            ml = []
            for x in m["missing_labels"]:
                if isinstance(x, dict) and x.get("key") in keys_added and not x.get("resolved"):
                    fn = next(r["file"] for r in add if r["key"] == x["key"])
                    x = dict(x, resolved=f"gap_fill {fn} ({today}, extract_figures.py {GAP_FILL_TAG}) - see figures[{x['key']}].gap_fill")
                ml.append(x)
            new_m["missing_labels"] = ml
        new_m["gap_fill_log"] = list(m.get("gap_fill_log") or []) + [
            {"date": today, "tool": f"tools/litdb/extract_figures.py {GAP_FILL_TAG}", "keys": [r["key"] for r in add],
             "src": sorted({r["src"] for r in add}), "dpi": dpi, "maxpx": maxpx}]
        new_text = _dump_like(old_text, new_m)
        if new_text is None:
            for r in add:
                skip(r["key"], "json_format", "figures.json 을 같은 꼴로 다시 쓸 수 없다")
            return rec
        for r in add:
            png = Path(td) / slug / r["file"]
            rec["added"].append({"key": r["key"], "file": r["file"], "page": r["page"], "src": r["src"], "bbox": r["bbox"],
                                 "w": r["w"], "h": r["h"], "bytes": png.stat().st_size,
                                 "sha256": hashlib.sha256(png.read_bytes()).hexdigest()})
        rec["figures_json_sha256"] = {"before": hashlib.sha256(old_text.encode("utf-8")).hexdigest(),
                                      "after": hashlib.sha256(new_text.encode("utf-8")).hexdigest()}
        if apply_it:
            late = [r["file"] for r in add if (sd / r["file"]).exists()]
            if late or fj.read_text(encoding="utf-8") != old_text:   # 그 사이 바뀌었으면 아무것도 안 쓴다
                rec["error"] = f"쓰기 직전에 폴더가 바뀌었다 ({', '.join(late) or 'figures.json'}) — 아무것도 안 썼다"
                rec["added"] = []
                return rec
            for r in add:
                shutil.copyfile(Path(td) / slug / r["file"], sd / r["file"])
            tmp = fj.with_name(fj.name + ".fill_tmp")
            tmp.write_text(new_text, encoding="utf-8")
            os.replace(tmp, fj)
            rec["written"] = True
    return rec


def fill_gaps(box, only="", slug=None, out_path=None, dpi=300, maxpx=3000, apply_it=False):
    """빠진 것만 채우는 다시 자르기 (`--fill_gaps`) — `--why_gaps` 대상 중 지금 추출기가 자르는 빠진 키만 figures.json · PNG 에 더한다.

    ① 대상 · PDF: `--why_gaps` 와 같다 (_gap_targets · match_inbox → figures.json sources · `--only` · `--slug`)
    ② 논문마다 extract(dry) 로 고르고 → 고른 키가 있으면 extract 를 임시 폴더에 그대로 돌려 그 키의 PNG 만 옮긴다
    ③ 거르기 (FILL_SKIPS 차례): 이미 있는 키 · 지금도 안 잘림 · 같은 번호 둘 · 기존 크롭과 다른 PDF · 번호 차례를 깨는 쪽 ·
       같은 쪽 기존 그림 크롭과 크게 겹침 · 이미 있는 파일 이름 (디스크 · 다른 행 · git 색인) · 기존 PNG 가 디스크에 없는 폴더 (sparse) ·
       같은 꼴로 다시 못 쓰는 figures.json
    ④ 더한 행에 gap_fill = '<날짜> --fill_gaps' · 그 번호의 missing_labels 항목에 resolved · 맨 위에 gap_fill_log 한 줄 —
       다른 행 · 칸은 그대로 (figures.json 은 줄이 더해질 뿐이다)
    ⑤ 보고 파일 (기본 litdb/_curation/crop_gaps_fill_<YYYY_MM_DD>.json · 미리보기에도 쓴다) · --apply 로 쓴 편이 있으면 _sources.json 도 다시 쓴다
    반환 0 · 보고 파일이 그림 · digest 폴더 안이면 2 · 출처 색인 쓰기를 거부하면 3.
    ⛔ 못 하는 것: 새 크롭이 **맞는 그림인지는 모른다** — 더한 뒤 PNG 를 열어 본다 (CLAUDE.md litdb 규칙 · 본 그림 / 안 본 그림 ·
      2026-12-02 첫 적용 21 장 중 2 장이 틀렸다 → page_order · overlap 을 더했지만 둘 다 '이상하다' 신호일 뿐이다) ·
      overlap 은 표 · 손 크롭 (manual_crop) 과는 안 견준다 (쪽 전체 표 크롭 · 픽셀 단위 bbox) — 그 자리에 잘못 잘린 새 그림은 못 막는다 ·
      overlap 으로 막힌 짝은 어느 쪽이 틀렸는지 모른다 (기존 크롭이 틀린 경우도 있다 — 보고의 detail 로 둘 다 본다) ·
      found_now 밖의 원인 (덩어리 가운데 캡션 · 그래픽 없음 · 영역 막힘 · …) 은 못 채운다 (추출기를 고친 뒤 다시) · 기존 크롭을 고치거나
      지우지 않는다 · 손작업 (recrop · manual_crop) 이 같은 그림을 다른 키로 갖고 있으면 못 알아본다 · 그림 0 개 논문은 digest 가 대는
      번호만 본다 (번호를 안 대면 no_keys) · git 색인 확인은 git 저장소 안에서만 (밖이면 디스크 · 다른 행만 본다 — 보고 git_index 칸).
    """
    box = Path(box)
    out_path = Path(out_path) if out_path else ROOT / "litdb" / "_curation" / f"crop_gaps_fill_{time.strftime('%Y_%m_%d')}.json"
    op = out_path.resolve()
    for guard in (OUT_ROOT, PAPERS):
        g = Path(guard).resolve()
        if op == g or g in op.parents:
            print(f"⛔ 보고 파일을 {guard} 안에 쓰지 않는다 (그림 · digest 폴더): {out_path}")
            return 2
    targets, excluded = _gap_targets(only, slug)
    buf, assign = io.StringIO(), {}
    if targets:
        with contextlib.redirect_stdout(buf):  # pdf_map 점검 줄은 보고 파일로 (화면에는 개수만)
            assign, _orphan = match_inbox(box)
    notes = [ln.rstrip() for ln in buf.getvalue().splitlines() if ln.strip()]
    mode = "쓰기 (--apply)" if apply_it else "미리보기 (아무것도 안 쓴다 · --apply 로 쓴다)"
    print(f"=== --fill_gaps {mode}: 대상 {len(targets)}편 · inbox {box}")
    papers, t_all, today = [], time.time(), time.strftime("%Y-%m-%d")
    for i, t in enumerate(targets, 1):
        print(f"[{i}/{len(targets)}] {t['slug'][:60]} … ", end="", flush=True)
        t0 = time.time()
        try:
            rec = _fill_paper(t, assign.get(t["slug"]), box, dpi=dpi, maxpx=maxpx, apply_it=apply_it, today=today)
        except Exception as e:                 # 도구 쪽 결함 — 그 편만 pdf_error 로 남기고 계속
            rec = {"slug": t["slug"], "error": f"{type(e).__name__}: {e}", "added": [], "written": False, "needs_checkout": False,
                   "skipped": [{"key": k, "skip": "pdf_error", "detail": f"{type(e).__name__}: {e}"} for k in (t["keys"] or ["*"])]}
        rec["elapsed_s"] = round(time.time() - t0, 1)
        papers.append(rec)
        print(" · ".join([f"+{x['key']}" for x in rec["added"]] + [f"{x['key']} {x['skip']}" for x in rec["skipped"][:6]])
              + (f" · 외 {len(rec['skipped']) - 6}" if len(rec["skipped"]) > 6 else "") + f" ({rec['elapsed_s']} s)", flush=True)
    by = Counter(x["skip"] for p in papers for x in p["skipped"])
    n_add = sum(len(p["added"]) for p in papers)
    need = [p["slug"] for p in papers if p.get("needs_checkout")]
    written = [p["slug"] for p in papers if p.get("written")]
    report = {
        "generated": time.strftime("%Y-%m-%d %H:%M"), "tool": f"tools/litdb/extract_figures.py {GAP_FILL_TAG}",
        "apply": bool(apply_it), "inbox": _tilde(box), "only": only or None, "slug": slug or None, "dpi": dpi, "maxpx": maxpx,
        "elapsed_s": round(time.time() - t_all, 1), "skips": FILL_SKIPS,
        "summary": {"papers": len(papers), "keys": sum(len(p.get("keys") or []) or 1 for p in papers), "added": n_add,
                    "papers_with_added": sum(1 for p in papers if p["added"]), "papers_written": len(written),
                    "by_skip": dict(by.most_common())},
        "needs_checkout": need, "written": written, "excluded": excluded, "match_notes": notes, "papers": papers}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n=== {'더함' if apply_it else '더할 것'} {n_add} 키 ({report['summary']['papers_with_added']} 편)"
          + (f" · 쓴 편 {len(written)}" if apply_it else "") + " · 안 옮긴 사유: "
          + (" · ".join(f"{k} {n}" for k, n in by.most_common()) or "없음"))
    if need:
        print(f"⚠ PNG 가 디스크에 없는 폴더 {len(need)} 편 (sparse?) — 꺼낸 뒤 다시 (git sparse-checkout add): "
              + " ".join(f"'/litdb/figures/{s}/*.png'" for s in need)[:400])
    try:
        shown = out_path.relative_to(ROOT)
    except ValueError:
        shown = out_path
    print(f"→ {shown}")
    if apply_it and written:
        return 0 if _write_sources_index() else 3
    return 0


def audit_src():
    """**남의 논문 그림이 섞였는지** 점검 (2026-08-06 1저자 발견 뒤 신설).

    폴더마다 번호가 01 부터 다시 매겨져 `#33` 이 두 편을 가리키면 둘 다 같은 slug 로 붙었다
    (매칭은 고쳤다 — 아래는 **이미 만들어 둔 데이터** 점검용).
    그림마다 어느 PDF 에서 왔는지 `src` 가 남아 있으므로, 그 파일명이 그 논문 제목과
    얼마나 겹치는지(IDF 가중)로 가른다. 재크로핑 뒤 0 이 나와야 정상.

    ⚠ 출판사 해시 이름 SI(`anie…-sup-0001-misc_information.pdf`)는 제목 토큰이 없어
      낮게 나온다 — 그런 건 `(?)` 로 따로 표시하고 오염으로 세지 않는다.
    """
    papers = _paper_index()
    _df, idf = _idf(papers)

    def sc(ft, tt):
        den = sum(idf(t) for t in ft)
        return (sum(idf(t) for t in (ft & tt)) / den) if den > 0 else 0.0

    bad_tot = n_slug = 0
    for j in sorted(OUT_ROOT.glob("*/figures.json")):
        slug = j.parent.name
        if slug not in papers:
            continue
        try:
            figs = json.loads(j.read_text(encoding="utf-8")).get("figures", [])
        except (OSError, ValueError):
            continue
        per = {}
        for f in figs:
            per.setdefault(f.get("src", ""), []).append(f.get("key", "?"))
        if len(per) < 2:
            continue
        tt = papers[slug][0]
        score = {}
        for s in per:
            core = re.sub(r"^\s*\d+\s*[.)]\s*", "", Path(s).name)
            score[s] = sc(_toks(SI_TAG.sub(" ", core)), tt)
        best = max(score.values())
        # 제목과 거의 안 겹치는데 **다른 출처는 잘 겹치는** 경우만 남의 것으로 본다
        bad = {s: v for s, v in per.items() if score[s] < 0.20 < best}
        if not bad:
            continue
        # 파일명이 출판사 해시(anie202007621-sup-0001-misc…)면 그 논문 SI 일 수 있다 → 판정 보류.
        # 가름: **다른 논문 제목에도 쓰이는 낱말**(df ≥ 1)이 3개 이상이어야 '알아볼 수 있는 제목'.
        def known(s):
            return sum(1 for t in _toks(Path(s).name) if _df.get(t, 0) >= 1)
        sure = {s: v for s, v in bad.items() if known(s) >= 3}
        n_bad = sum(len(v) for v in sure.values())
        if n_bad:
            n_slug += 1
            bad_tot += n_bad
        print(f"{'⛔' if n_bad else '？'} {slug}: {len(figs)}장 중 {n_bad}장 남의 것")
        for s, keys in sorted(per.items(), key=lambda kv: -score[kv[0]]):
            mark = "✓" if s not in bad else ("✗" if s in sure else "？")
            print(f"     {mark} [{score[s]:4.0%}] {Path(s).name[:66]}  ({len(keys)}장)")
    print(f"\n== 남의 그림이 섞인 논문 {n_slug}편 · 총 {bad_tot}장"
          + ("  ✅ 깨끗함" if not bad_tot else "  → 재크로핑 필요"))
    return 1 if bad_tot else 0


def dup_groups(slug_dir):
    """한 slug 폴더 안에서 **바이트가 똑같은** PNG 묶음을 찾는다.

    같은 크롭이 서로 다른 번호로 두 번 나오면 그 번호 중 하나(이상)는
    **실제로 잘린 적이 없다** — 여러 쪽에 걸친 표, 회전된 표, 캡션이 두 번 나오는 배치에서 생긴다.
    돌려주는 값: [[keep_path, dup_path, ...], ...]
    첫 번째 = 남길 것 = **자연순(숫자 인식) 최소** — `fig_9` 가 `fig_10` 보다 앞이다
    (사전순이면 fig_10 이 앞이라 번호가 큰 쪽을 남기는 오류가 난다).

    이 함수가 못 하는 것:
      · **내용이 같지만 바이트가 다른** 크롭(다시 자른 것, 1픽셀 차이)은 못 잡는다.
        픽셀 비교나 근사해시(dHash)는 하지 않는다 — 오탐이 진짜를 가린다.
      · **어느 쪽이 진짜인지는 못 고른다.** 자연순 최소를 남기는 건 결정론적 타이브레이크일 뿐이고,
        묶음에 그림과 표가 섞이면(예: `fig_11` ≡ `tab_1`) 사람이 봐야 한다 — 그래서 `dedupe` 가
        지운 쪽에 `dup_of` 를 남긴다.
    """
    def natkey(p):
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name)]
    by_hash = {}
    for p in sorted(Path(slug_dir).glob("*.png"), key=natkey):
        h = hashlib.sha1(p.read_bytes()).hexdigest()
        by_hash.setdefault(h, []).append(p)
    return [v for v in by_hash.values() if len(v) > 1]


def dedupe(apply_it=False):
    """바이트 동일 크롭을 지우고 figures.json 에 `dup_of` 표식을 남긴다.

    표식을 남기는 이유: 파일만 지우면 "그 표는 애초에 없었다"로 읽히는데,
    사실은 **캡션은 찾았고 크롭이 틀린 것**이다. 다시 자를 대상 목록이 사라지면 안 된다.
    """
    hit = tot = 0
    for j in sorted(OUT_ROOT.glob("*/figures.json")):
        groups = dup_groups(j.parent)
        if not groups:
            continue
        try:
            m = json.loads(j.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print(f"⛔ {j.parent.name}: figures.json 을 못 읽는다")
            continue
        idx = {r.get("file"): r for r in m.get("figures", [])}
        hit += 1
        for grp in groups:
            keep, dups = grp[0].name, [p.name for p in grp[1:]]
            tot += len(dups)
            kl = (idx.get(keep) or {}).get("label", "?")
            dl = ",".join((idx.get(d) or {}).get("label", "?") for d in dups)
            print(f"{'삭제' if apply_it else '삭제예정'} {j.parent.name}: "
                  f"{keep}(label {kl}) 유지 ← {', '.join(dups)} (label {dl})")
            if not apply_it:
                continue
            for d in dups:
                (j.parent / d).unlink(missing_ok=True)
                r = idx.get(d)
                if r is not None:
                    r["file"] = None
                    r["dup_of"] = keep
                    r["note"] = ((r.get("note") or "") + " | "
                                 f"크롭이 {keep} 와 바이트 동일 → 이 번호는 실제로 잘린 적이 "
                                 f"없다. 삭제하고 재추출 대상으로 남김.").strip(" |")
        if apply_it:
            j.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{'지웠다' if apply_it else '지울 것'}: 중복 {tot}장 / {hit}편"
          + ("" if apply_it else "  (실제 삭제는 --apply)"))
    return 0


def selftest():
    """dup_groups/dedupe 자체 점검 — **음성 경로 포함**.

    dup_groups 는 바이트만 보므로 진짜 PNG 가 필요 없다.  임시 폴더에 바이트를 써서 검사한다.

    ⛔⛔ 2026-09-09 — 여기 *"캡션 탐지는 PDF 가 있어야 하므로 안 본다"* 라고 적혀 있었고,
      **그 문장이 틀렸다.** `is_caption()` 은 순수 문자열 함수라 PDF 가 필요 없다.
      그 면제 때문에 `VERBS` 의 `the` 가 **관사로 시작하는 캡션을 전부 탈락**시키는 버그가
      살아남았다(jang2025 `Fig. 6` 이 통째로 안 나왔다). 이제 여기서 본다.
      ⚠ **영역 산정**은 여전히 PDF 가 필요해서 못 본다 — 그건 `--audit` 이 맡는다.
    """
    import tempfile
    global OUT_ROOT, PAPERS, PDF_MAP, INBOX
    ok = fail = 0

    def chk(name, cond, why=None):
        """why: 실패했을 때만 한 줄 더 찍는다 (여러 조건을 묶은 시험이 어느 조건에서 떨어졌는지 — 2026-12-08 lab 444/1 은 이름만 찍혀 못 갈랐다)."""
        nonlocal ok, fail
        print(("  ⭕ " if cond else "  ⛔ ") + name)
        if not cond and why:
            print("      ↳ " + (why() if callable(why) else str(why)))
        ok, fail = ok + bool(cond), fail + (not cond)

    # --- 파일이름 접두사 (2026-08-29 han2025 회귀: Scheme 1 이 Figure 1 을 덮어썼다)
    chk("양성: figure → fig_", _fname_prefix("figure") == "fig")
    chk("양성: table → tab_", _fname_prefix("table") == "tab")
    chk("양성: scheme → sch_", _fname_prefix("scheme") == "sch")
    chk("음성⑩: scheme 과 figure 의 접두사가 **다르다** (같으면 같은 번호끼리 덮어쓴다)",
        _fname_prefix("scheme") != _fname_prefix("figure"))
    chk("음성⑪: 모르는 kind 는 fig 로 떨어진다 (예외로 죽지 않는다)",
        _fname_prefix("plate") == "fig")

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # --- 양성: 같은 바이트 3장 → 한 묶음, 이름순 첫 장을 남긴다
        d1 = root / "paper_a"; d1.mkdir()
        for n in ("tab_S1.png", "tab_S2.png", "tab_S3.png"):
            (d1 / n).write_bytes(b"\x89PNG-same")
        g = dup_groups(d1)
        chk("양성: 동일 3장 → 묶음 1개", len(g) == 1)
        chk("양성: 묶음 크기 3", len(g[0]) == 3)
        chk("양성: 남길 것은 이름순 첫 장(tab_S1)", g[0][0].name == "tab_S1.png")

        # --- 양성: 자연순 — fig_9 가 fig_10 보다 앞 (사전순이면 뒤집힌다)
        d0 = root / "paper_nat"; d0.mkdir()
        for n in ("fig_9.png", "fig_10.png"):
            (d0 / n).write_bytes(b"\x89PNG-nat")
        chk("양성: 자연순 — fig_9 를 남긴다 (사전순이면 fig_10)",
            dup_groups(d0)[0][0].name == "fig_9.png")

        # --- 음성 ①: 서로 다른 바이트는 절대 묶이면 안 된다
        d2 = root / "paper_b"; d2.mkdir()
        (d2 / "fig_1.png").write_bytes(b"\x89PNG-aaa")
        (d2 / "fig_2.png").write_bytes(b"\x89PNG-bbb")
        chk("음성①: 다른 2장 → 묶음 0개", dup_groups(d2) == [])

        # --- 음성 ②: 1바이트만 달라도 안 묶인다 (문서화된 한계 — 근사해시 안 씀)
        d3 = root / "paper_c"; d3.mkdir()
        (d3 / "fig_1.png").write_bytes(b"\x89PNG-same")
        (d3 / "fig_2.png").write_bytes(b"\x89PNG-samf")
        chk("음성②: 1바이트 차 → 안 묶인다 (한계를 고정)", dup_groups(d3) == [])

        # --- 음성 ③: 1장뿐 / 빈 폴더
        d4 = root / "paper_d"; d4.mkdir()
        (d4 / "fig_1.png").write_bytes(b"\x89PNG-solo")
        chk("음성③: 1장뿐 → 묶음 0개", dup_groups(d4) == [])
        d5 = root / "paper_e"; d5.mkdir()
        chk("음성③: 빈 폴더 → 묶음 0개", dup_groups(d5) == [])

        # --- dedupe: --apply 없이는 아무것도 지우면 안 된다 (음성 ④)
        for d in (d1, d2, d3, d4):
            (d / "figures.json").write_text(json.dumps({
                "slug": d.name,
                "figures": [{"key": p.stem, "kind": "table", "label": p.stem.split("_")[-1],
                             "file": p.name} for p in sorted(d.glob("*.png"))]},
                ensure_ascii=False), encoding="utf-8")
        keep_root, OUT_ROOT = OUT_ROOT, root
        try:
            dedupe(apply_it=False)
            chk("음성④: --apply 없으면 파일이 그대로", len(list(d1.glob("*.png"))) == 3)
            dedupe(apply_it=True)
            chk("양성: --apply 로 2장 삭제", sorted(p.name for p in d1.glob("*.png")) == ["tab_S1.png"])
            chk("음성⑤: 중복 없던 폴더는 안 건드림", len(list(d2.glob("*.png"))) == 2)
            m = json.loads((d1 / "figures.json").read_text(encoding="utf-8"))
            marks = [r for r in m["figures"] if r.get("dup_of") == "tab_S1.png"]
            chk("양성: figures.json 에 dup_of 표식 2개", len(marks) == 2)
            chk("양성: 지운 항목의 file 은 None (기록은 남는다)",
                all(r["file"] is None for r in marks))
            chk("양성: 남긴 항목은 표식이 없다",
                [r for r in m["figures"] if r["file"] == "tab_S1.png"][0].get("dup_of") is None)
        finally:
            OUT_ROOT = keep_root

        # --- --slides 모드 (덱): 백지 슬라이드도 **버리지 않는다** (2026-08-25 codex E)
        #     옛 판은 여기서 "1장만 남는다" 를 검사했다 — 그건 **버리던 시절의 계약**이다.
        #     계약이 바뀌면 그 계약을 주장하던 테스트도 같이 고쳐야 한다.
        deck = root / "deck.pdf"
        d = fitz.open()
        p1 = d.new_page(width=720, height=540)          # 내용 있는 슬라이드
        p1.insert_text((60, 90), "Design variables D50 Dseed", fontsize=28)
        p1.draw_rect(fitz.Rect(60, 140, 660, 480), fill=(0.2, 0.4, 0.9))
        d.new_page(width=720, height=540)               # 백지 간지 (음성 경로)
        d.save(deck); d.close()
        keep_root, OUT_ROOT = OUT_ROOT, root
        try:
            m, sk = extract_slides(str(deck), "deck_test", dpi=72, maxpx=900, relto=root)
            chk("양성(--slides): 슬롯 2개가 **전부** 남는다 (백지도 버리지 않는다)",
                len(m["figures"]) == 2)
            _blank = [f for f in m["figures"]
                      if f.get("content_status") == "blank_candidate"]
            chk("양성(--slides): 백지는 blank_candidate 로 **표시**된다 (삭제 아님)",
                len(_blank) == 1 and _blank[0]["artifact_retained"] is True)
            chk("음성⑧(--slides): 백지 후보는 digest 에서만 빠진다 (행·PNG 는 남는다)",
                _blank[0]["digest_included"] is False)
            chk("음성⑨(--slides): 자동 분류는 **확정이 아니다** (reviewed=False)",
                _blank[0]["reviewed"] is False
                and _blank[0]["content_status"] != "blank_confirmed")
            chk("양성(--slides): 라벨=쪽번호, 파일명 fig_1.png",
                m["figures"][0]["label"] == "1" and m["figures"][0]["file"] == "fig_1.png")
            chk("양성(--slides): 캡션에 슬라이드 텍스트가 들어간다",
                "D50" in m["figures"][0]["caption"])
            chk("양성(--slides): mode 표시가 남는다", m.get("mode") == "slides")
            chk("음성⑥(--slides): 백지는 '보존됨, 검토 대기' 로 사유가 남는다",
                len(sk) == 1 and "검토 대기" in sk[0][2])
            chk("음성⑦(--slides): PNG 는 **2장 다** 쓰인다 (사람이 열어봐야 하므로)",
                len(list((root / "deck_test").glob("*.png"))) == 2)
        finally:
            OUT_ROOT = keep_root

    # ── 캡션 탐지 (PDF 불필요 — 순수 문자열) ────────────────────────────────
    #   ⛔ 2026-09-09 이전에는 이 절이 통째로 없었고, 그래서 `VERBS` 의 `the` 가
    #     관사로 시작하는 캡션을 전부 탈락시키는 버그가 살아남았다.
    for txt, want, why in (
        ("Fig. 6 The self-part of the van Hove correlation function for Li",
         True, "★관사 캡션 (jang2025 실측 — 종전에 탈락했다)"),
        ("Figure 2 The crystal structure of argyrodite", True, "관사 캡션"),
        ("Figure S3 A parity plot of forces", True, "관사(A) SI 캡션"),
        ("Fig. 1. Schematic of the workflow", True, "마침표 구분"),
        ("Figure 5 | Conductivity versus inversion", True, "파이프 구분 (Nature 계열)"),
        ("Figure 3 shows the trajectory of Li ions in the cell",
         False, "⛔음성: 본문 (shows)"),
        ("Figure 3 the results are summarized below in this section",
         False, "⛔음성: 본문 (소문자 the)"),
        ("Figure 4 and Figure 5 are discussed together in the text",
         False, "⛔음성: 본문 (and)"),
        ("Figure 2 is shown in the appendix of this manuscript",
         False, "⛔음성: 본문 (is)"),
        # ── 키워드 뒤 콜론 양식 (2026-09-22 Barai 2021 SI 실측 — 종전에 25쪽 0개였다)
        ("Figure: S1. Demonstration of the cathode computational domain",
         True, "★키워드 뒤 콜론 SI 캡션 (barai2021 실측)"),
        ("Table: S-II. List of parameters used in the continuum model",
         True, "★로마숫자 표 라벨(S-II)도 받는다 — 2026-11-24 부터 표만 (lepley2015 · barai2021 꼴)"),
        ("Figure: S-II. List of parameters used in the continuum model",
         False, "⛔음성: 로마숫자 **그림** 라벨은 여전히 안 받는다"),
        ("Figure: 3. Comparison between the performance curves",
         True, "키워드 뒤 콜론 + 본문 번호"),
        ("Figure: 3 shows the trajectory of Li ions in the cell",
         False, "⛔음성: 콜론이 있어도 본문은 본문 (shows)"),
        # ── 쉼표 구분 (2026-12-02 yang2021 SI p8 실측 — 본문 참조 줄이 표 S1 캡션으로 읽혔다)
        ("Table S1, Supporting Information summarizes the vacancy energies",
         False, "⛔음성: 쉼표 + SI 머리말 = 본문 참조 (yang2021 tS1p8)"),
        ("Table S1, Supplementary Information.", False, "⛔음성: 쉼표 + Supplementary"),
        ("Figure 2, which shows the cell after cycling", False, "⛔음성: 쉼표 + 소문자 = 본문"),
        ("Figure 4, shows the impedance of the cells", False, "⛔음성: 쉼표 + 본문 동사"),
        ("Figure 1, Schematic illustration of the cell stack", True, "쉼표 + 대문자 문장 = 캡션 (종전 그대로)"),
        ("Fig. 3, a) Cross-section of the composite cathode", True, "쉼표 + 패널 기호 = 캡션"),
        ("Table S2, Comparison of the Li vacancy formation energy", True, "쉼표 + 대문자 (SI 표) = 캡션"),
    ):
        chk(f"캡션판정 {why}", (is_caption(txt) is not None) == want)

    # ── orphans_if_cleaned — **이 가드가 없어서 SI 그림 23장이 날아갔다** (2026-09-22) ──
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "slg").mkdir(parents=True)
        idx = root / "slg" / "figures.json"
        w = lambda figs: idx.write_text(json.dumps({"slug": "slg", "figures": figs},
                                                   ensure_ascii=False), encoding="utf-8")
        MAIN, SI = "paper_MAIN.pdf", "paper_SI.docx"
        w([{"file": "fig_1.png", "src": MAIN}, {"file": "fig_S1.jpg", "src": SI}])
        chk("clean 양성: 원본을 **다 주면** 막지 않는다",
            orphans_if_cleaned("slg", [f"litdb/inbox/{MAIN}", f"x/{SI}"], root) == [])
        chk("⛔음성: 빠진 원본의 그림을 **이름으로 집어낸다** (SI 23장 사고의 그 경로)",
            orphans_if_cleaned("slg", [f"litdb/inbox/{MAIN}"], root) == [("fig_S1.jpg", SI)])
        chk("⛔음성: **확장자가 달라도** 잡는다 (.jpg 라 `*.png` 점검에 안 걸렸던 것이 사고의 절반)",
            orphans_if_cleaned("slg", [f"z/{SI}"], root) == [("fig_1.png", MAIN)])
        chk("⛔음성: 경로가 달라도 **파일명이 같으면** 재생 가능으로 본다",
            orphans_if_cleaned("slg", [f"/other/dir/{MAIN}", f"/q/{SI}"], root) == [])
        w([{"file": "fig_1.png"}])
        chk("⛔음성: src 가 없는 옛 색인은 막지 않는다 (판단 근거가 없다 ≠ 고아다)",
            orphans_if_cleaned("slg", [], root) == [])
        idx.write_text("{ 깨진 json", encoding="utf-8")
        chk("⛔음성: 색인이 깨져도 죽지 않는다", orphans_if_cleaned("slg", [], root) == [])
        chk("⛔음성: 색인이 아예 없으면 빈 목록", orphans_if_cleaned("없는슬러그", [], root) == [])

    # ── handwork_if_cleaned — 손 크롭은 **src 가 같아서** 위 가드를 통과한다 (2026-09-27) ──
    #   qin2026 f8 실측 경로: 캡션 p25 · 그림 p24 라 도구가 건너뛰어 손으로 넣었다.  같은 PDF 를
    #   다시 주면 src 가드는 [] 를 내고 fig_8.png 가 지워진다 — 재추출은 7장뿐이다.
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "slg").mkdir(parents=True)
        idx = root / "slg" / "figures.json"
        w = lambda figs: idx.write_text(json.dumps({"slug": "slg", "figures": figs},
                                                   ensure_ascii=False), encoding="utf-8")
        MAIN = "paper_MAIN.pdf"
        HAND = [("fig_2.png", "recrop"), ("fig_8.png", "manual_crop")]
        w([{"file": "fig_1.png", "src": MAIN},
           {"file": "fig_2.png", "src": MAIN, "recrop": "raster-bound clip (xref 77)"},
           {"file": "fig_8.png", "src": MAIN, "recrop": "full-page raster", "manual_crop": True}])
        chk("재현: 같은 원본을 주면 src 가드는 **통과시킨다** (그래서 f8 이 지워졌다)",
            orphans_if_cleaned("slg", [f"litdb/inbox/{MAIN}"], root) == [])
        chk("★손작업 가드: manual_crop · recrop 을 이름과 사유로 집어낸다 (manual 이 우선)",
            handwork_if_cleaned("slg", root) == HAND)
        chk("★막는 목록 = (src 고아, 손작업) — 세 삭제 경로가 같은 것을 본다",
            clean_blockers("slg", [f"litdb/inbox/{MAIN}"], root) == ([], HAND))
        chk("막는 목록: 원본이 빠지면 둘 다 나온다",
            clean_blockers("slg", [], root) == ([(f, MAIN) for f in ("fig_1.png", "fig_2.png", "fig_8.png")], HAND))
        w([{"file": "fig_1.png", "src": MAIN, "manual_crop": "tight crop to the embedded raster"}])
        chk("손작업 가드: 설명 문자열도 표지다 (정본 manual_crop 24장 중 23장이 문자열)",
            handwork_if_cleaned("slg", root) == [("fig_1.png", "manual_crop")])
        w([{"file": "fig_1.png", "src": MAIN, "manual_crop": False, "recrop": ""},
           {"file": "fig_2.png", "src": MAIN, "manual_crop": "false"}])
        chk("⛔음성: 거짓·빈 표지는 손작업이 아니다", handwork_if_cleaned("slg", root) == [])
        w([{"file": "fig_1.png", "src": MAIN}])
        chk("⛔음성: 표지 없는 자동 크롭만 있으면 막지 않는다",
            clean_blockers("slg", [MAIN], root) == ([], []))
        idx.write_text("{ 깨진 json", encoding="utf-8")
        chk("⛔음성: 색인이 깨져도 죽지 않는다 (손작업)", handwork_if_cleaned("slg", root) == [])
        chk("⛔음성: 색인이 없으면 빈 목록 (손작업)", handwork_if_cleaned("없는슬러그", root) == [])

    # ── 2026-09-24 schlautmann2023 SI 실측 — 결함 셋의 재현 ─────────────────────────
    # (a) `Table ST1:` 양식.  라벨 정규식이 `S?\d+` 라 ST 를 못 받아 SI 표 4장이 통째로 빠졌다.
    h = is_caption("Table ST1: Microstructure model parameters. Void space of the composite")
    chk("★ST 표 라벨 → table · S1 로 정규화 (schlautmann2023 SI 실측 — 종전엔 0장)",
        h is not None and h[0] == "table" and h[1] == "S1")
    chk("⛔음성: ST 라벨이어도 본문은 본문 (shows)",
        is_caption("Table ST2 shows the statistical input for the particle sizes") is None)
    # (b) 위 그림의 캡션이 **줄마다 다른 블록**이면 짧은 마지막 줄이 산문 판정을 못 넘어
    #     경계에서 빠진다 → 크롭 맨 위에 그 줄이 딸려 들어왔다 (S2·S5·S7·S9).  좌표는 실측.
    pr = fitz.Rect(0, 0, 595, 842)
    prev1 = (72, 246.3, 523, 261.0, "Figure S1: Scanning electron microscopy of "
             "LiNi0.83Co0.11Mn0.06O2 particles with a D50vol value of", 0, 0)
    prev2 = (72, 268.4, 140, 283.1, "3.4 µm.", 1, 0)
    cur = (72, 647.1, 523, 661.8, "Figure S2: Scanning electron microscopy of Li6PS5Cl", 2, 0)
    chk("★위 캡션의 짧은 마지막 줄까지 경계로 (S2 실측 283.1 — 종전 261.0)",
        abs(_up_limit(cur, [prev1, prev2, cur], pr) - 283.1) < 1e-3)
    lbl = (80, 300.0, 95, 310.0, "a)", 3, 0)
    chk("⛔음성: 캡션과 떨어진 그림 속 라벨은 경계를 끌어내리지 않는다",
        abs(_up_limit(cur, [prev1, prev2, lbl, cur], pr) - 283.1) < 1e-3)
    # 첫 수정(merge_caption 재사용)의 회귀를 고정 — 79b422f7 임피던스 논문 p12 실측 좌표.
    #   Fig. 7 캡션(4줄) 뒤 본문 문단(8줄)과 Fig. 8 패널 라벨 "(a) (b)" 를 삼켜 경계가 552.0 이 됐다.
    cap7 = (72, 330.9, 542.8, 384.0, "Fig. 7. Effect of individual SEI-phase conductivity on\n"
            "predicted impedance\nline three\nline four", 0, 0)
    para = (72, 393.6, 543.0, 520.9, "\n".join(["Finally, all three SEI decomposition products "
            "(Li2S, Li3P, and LiCl) were considered together"] * 8), 1, 0)
    ab = (84.4, 532.6, 339.0, 552.0, "(a)\n(b)", 2, 0)
    cur8 = (72, 662.0, 543.0, 690.0, "Fig. 8. Impedance of the full cell with all SEI phases", 3, 0)
    chk("⛔음성: 캡션 뒤 **본문 문단·다음 그림 라벨**은 캡션 꼬리가 아니다 (경계 = 문단 끝 520.9, 첫 수정은 552.0)",
        abs(_up_limit(cur8, [cap7, para, ab, cur8], pr) - 520.9) < 1e-3)
    # (c) `_shrink` 팔레트 분기.  2026-08-25 수정 때 `q = im.quantize(...)` 한 줄이 빠져
    #     NameError 를 `except: pass` 가 삼켰다 → 선화 재압축이 **한 번도** 안 돌았다.
    try:
        from PIL import Image as _Im
    except Exception:
        _Im = None
    if _Im is None:
        chk("PIL 없음 — _shrink 검사 건너뜀 (도구도 PIL 없으면 재압축을 안 한다)", True)
    else:
        import random as _rnd
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "line.png"
            im = _Im.new("RGB", (64, 64), "white")
            im.paste((0, 0, 0), (10, 10, 50, 12))
            im.save(p1)
            _shrink(p1)
            chk("★선화(색 2개)는 팔레트(P)로 저장된다 — 종전엔 조용히 RGB 그대로", _Im.open(p1).mode == "P")
            p2 = Path(td) / "rich.png"
            g = _rnd.Random(0)
            im2 = _Im.new("RGB", (80, 80))
            im2.putdata([(g.randrange(256), g.randrange(256), g.randrange(256)) for _ in range(6400)])
            im2.save(p2)
            _shrink(p2)
            chk("⛔음성: 색이 많은 그림(4096 초과)은 RGB 로 남는다 (양자화 금지)", _Im.open(p2).mode == "RGB")

    # ── 2026-09-27 gao2026 실측 — 조용한 누락 두 경로 + 번호 공백 보고 ─────────────────────
    # (a) 번호 뒤 소문자 패널 기호 캡션 (Springer) — 종전엔 is_caption 이 떨궜고 제외 목록에도 없었다
    for txt, want, why in (
        ("Fig. 12 a Schematic illustration of the fabrication of PRC framework", True, "★패널 기호 캡션 (gao2026 Fig. 12 실측 — 종전 탈락)"),
        ("Fig. 17 a Increasing energy densities and reducing critical minerals", True, "★패널 기호 캡션 (gao2026 Fig. 17)"),
        ("Figure 3 a) SEM image of the cathode composite after cycling", True, "패널 기호 + 괄호"),
        ("Figure 3 a shows the trajectory of Li ions in the cell", False, "⛔음성: 패널 뒤 소문자 동사는 본문"),
        ("Fig. 5 a–c show the impedance spectra of the three cells", False, "⛔음성: 패널 범위(a–c)는 본문"),
        ("Fig. 2 a and b are compared in the text below here", False, "⛔음성: 'a and b' 는 본문"),
    ):
        chk(f"캡션판정 {why}", (is_caption(txt) is not None) == want)
    # (b) 캡션 모양인데 떨어진 블록의 키 — extract 의 키 규칙과 같아야 번호 공백 대조가 맞는다
    chk("near-key: 본문 파일 'Figure 3 shows' → f3", _near_key("Figure 3 shows the data here", False) == "f3")
    chk("near-key: SI 파일이면 S 를 붙인다 → fS3", _near_key("Figure 3 shows the data here", True) == "fS3")
    chk("near-key: ST 라벨 → tS2", _near_key("Table ST2 lists the parameters used", False) == "tS2")
    chk("⛔음성: 키워드로 시작하지 않으면 후보 아님", _near_key("The Figure 3 shows the data", False) is None)
    # (c) missing_labels — 번호 공백 · 떨어진 후보 · 이미 추출된 번호는 조용히
    ml = missing_labels({"f1", "f3", "fS1", "fS2"}, [("f2", 4, "Figure 2 shows the phase diagram")],
                        [("f2", 4, "그래픽 없음(img0/draw0)")])
    chk("★번호 공백: f1·f3 사이의 f2 를 짚고, 제외 사유·후보 문장을 붙인다",
        [m["key"] for m in ml] == ["f2"] and ml[0]["skipped"] and ml[0]["near_miss"][0]["page"] == 4)
    chk("⛔음성: 후보 번호가 이미 추출됐으면 보고하지 않는다 (본문 참조일 뿐)",
        missing_labels({"f1", "f2"}, [("f2", 3, "Figure 2 shows")], []) == [])
    ml2 = missing_labels({"f1", "f2"}, [("f3", 9, "Fig. 3 a shows the later result")], [])
    chk("마지막 번호 뒤의 떨어진 후보도 보고한다 (공백 검사가 못 보는 자리) — '본문 참조일 수도' 표시",
        [m["key"] for m in ml2] == ["f3"] and "본문 참조" in ml2[0]["why"])
    chk("⛔음성: 빠진 게 없으면 빈 목록", missing_labels({"f1", "f2", "t1"}, [], []) == [])
    # (c2) 끝 번호 · 자르기에서 떨어진 번호 (2026-11-23 · pandey2026 Fig. 19 — 캡션 인정 · '영역 없음' · 1..18 만 봐서 침묵)
    chk("본문 참조: 'FIGURE 19 |' 캡션 꼴도 참조로 센다", text_refs("FIGURE 19 | Schematic summary of", False) == ["f19"])
    chk("본문 참조: 'Figure 19 presents …' → f19", text_refs("Figure 19 presents a schematic summary", False) == ["f19"])
    chk("본문 참조: 복수 목록 'Figs. 3 and 19' → f3 · f19", text_refs("as in Figs. 3 and 19, the", False) == ["f3", "f19"])
    chk("본문 참조: 복수 범위 'Figures 17–19' → f17 · f19", text_refs("Figures 17–19 show", False) == ["f17", "f19"])
    chk("본문 참조: 'Figs. 3,4' (빈칸 없는 쉼표) → f3 · f4", text_refs("see Figs. 3,4 for", False) == ["f3", "f4"])
    chk("⛔음성: 단수 'Fig. 2, 20 mg' 의 20 은 그림 번호가 아니다", text_refs("in Fig. 2, 20 mg of powder", False) == ["f2"])
    chk("⛔음성: 패널 범위 'Fig. 2a–c' 는 f2 하나", text_refs("Fig. 2a–c show", False) == ["f2"])
    chk("⛔음성: 150 넘는 번호 ('Table 2025') 는 버린다", text_refs("Table 2025 data", False) == [])
    chk("⛔음성: 소문자 'periodic table 3d' · 'scheme 2 times' 는 참조가 아니다 (대문자 'FIGURE 3' 은 참조)",
        text_refs("the periodic table 3d metals and the doping scheme 2 times", False) == []
        and text_refs("FIGURE 3 | caption", False) == ["f3"])
    chk("⛔음성: 줄 끝 하이픈 'Supple-↵mentary Table 2' 는 SI 표 (tS2) — 본문 t2 가 아니다 (liu2026 Li-In-S p4)",
        text_refs("results (Supple-\nmentary Table 2).", False) == ["tS2"]
        and text_refs("Supple\xad\nmentary Fig. 4", False) == ["fS4"])
    chk("⛔음성: 번호 없는 'Table of Contents' · 'Figure of merit' 는 참조 아님",
        text_refs("Table of Contents and Figure of merit", False) == [])
    chk("본문 참조: SI 표기 — 'Fig. S3' · 'Supplementary Table 2' · SI 파일의 'Figure 3'",
        text_refs("Fig. S3 and Supplementary Table 2", False) == ["fS3", "tS2"]
        and text_refs("Figure 3 shows", True) == ["fS3"])
    ml3 = missing_labels({f"f{n}" for n in range(1, 19) if n not in (5, 11)}, [],
                         [("f5", 9, "영역 없음"), ("f11", 17, "영역 없음"), ("f19", 25, "영역 없음")],
                         [("f19", 25), ("f5", 9), ("f11", 17)])
    chk("★pandey 꼴: 공백 f5 · f11 + 끝 번호 f19 (제외 사유 · 본문 참조 쪽 붙음)",
        [m["key"] for m in ml3] == ["f5", "f11", "f19"] and "끝 번호" in ml3[2]["why"]
        and ml3[2]["skipped"] == ["p25 영역 없음"] and ml3[2]["refs"] == ["p25"])
    ml4 = missing_labels({"f1", "f2"}, [], [("f3", 7, "그래픽 없음(img0/draw2)")])
    chk("★자르기에서 떨어진 끝 번호는 본문 참조가 없어도 보고한다 (종전 침묵)",
        [m["key"] for m in ml4] == ["f3"] and "자르기에서 떨어졌고" in ml4[0]["why"])
    ml5 = missing_labels({"f1", "f2"}, [], [], [("f4", 6)])
    chk("★본문이 Fig. 4 까지 가리키면 f3 · f4 를 끝 번호로 보고한다",
        [m["key"] for m in ml5] == ["f3", "f4"] and all("끝 번호" in m["why"] for m in ml5))
    chk("⛔음성: 본문 참조 최댓값이 추출 최댓값 이하면 아무것도 안 더한다",
        missing_labels({"f1", "f2", "f3"}, [], [], [("f2", 3), ("f3", 4)]) == [])
    chk("⛔음성: SI 가 입력에 없으면 본문의 'Fig. S12' 참조로 SI 를 누락이라 하지 않는다",
        missing_labels({"f1", "f2"}, [], [], [("fS12", 5)]) == [])
    ml6 = missing_labels({"f1", "f2"}, [], [], [("fS2", 5)], si_given=True)
    chk("SI 가 입력에 있으면 SI 참조도 대조한다 (fS1 · fS2)", [m["key"] for m in ml6] == ["fS1", "fS2"])
    ml7 = missing_labels({"f1", "f2"}, [], [], [("t2", 4)])
    chk("★표가 한 장도 안 나왔는데 본문이 Table 2 까지 가리키면 t1 · t2 보고 ('한 장도' 문구)",
        [m["key"] for m in ml7] == ["t1", "t2"] and all("한 장도" in m["why"] for m in ml7))
    chk("⛔음성: 이미 추출된 번호의 제외 기록 ('중복(작은 쪽)') 은 보고하지 않는다",
        missing_labels({"f1", "f2"}, [], [("f2", 8, "중복(작은 쪽)")]) == [])
    # (d) 옆캡션 — 합성 PDF 로 실제 영역 산정 경로를 시험한다 (gao2026 p21 좌표)
    def _pix():
        pm = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 40, 40), False)
        pm.clear_with(120)
        return pm
    SIDE = ("Fig. 13 Representative machine learning frameworks. a Scheme of ML-DFT calculations and "
            "experimentally driven discovery of new materials. b Workflow of the composition screening "
            "with gradient boosting and random forest models validated by molecular dynamics.")
    PROSE = ("Composition-driven machine learning has emerged as an effective strategy for the discovery "
             "of new solid electrolytes with high ionic conductivity and good stability in practice. ") * 2
    with tempfile.TemporaryDirectory() as td:
        def _doc(name, build):
            d = fitz.open(); p = d.new_page(width=595, height=791); build(p)
            path = str(Path(td) / name); d.save(path); d.close()
            return path
        # ⚠ 2026-11-16: keep_proportion=False — 40×40 정사각 픽스맵을 비율대로 넣으면 그림이 y 108.5–468.5 에만 그려져
        #   아래 bbox[3] > 515 기대가 시험 재료 탓으로 실패했다 (PyMuPDF 2.1 · MuPDF 1.28.6 실측 · 도구 결함 아님).
        side = _doc("side.pdf", lambda p: (p.insert_textbox(fitz.Rect(51, 55, 162, 260), SIDE, fontsize=8),
                                           p.insert_image(fitz.Rect(184, 58, 544, 519), pixmap=_pix(),
                                                          keep_proportion=False),
                                           p.insert_textbox(fitz.Rect(51, 560, 292, 720), PROSE, fontsize=9)))
        m, _sk = extract([side], "side_test", dry=True)
        f13 = [f for f in m["figures"] if f["key"] == "f13"]
        chk("★옆캡션(왼쪽 좁은 단 · 그림 오른쪽) → 그림을 잡는다 (gao2026 Fig. 13 — 종전 '그래픽 없음')",
            len(f13) == 1 and f13[0]["bbox"][0] > 170 and f13[0]["bbox"][2] > 540 and f13[0]["bbox"][3] > 515)
        wide = _doc("wide.pdf", lambda p: (p.insert_textbox(fitz.Rect(51, 55, 300, 95), "Fig. 13 A wide caption "
                                                            "that spans a whole column of this page.", fontsize=9),
                                           p.insert_image(fitz.Rect(310, 58, 544, 519), pixmap=_pix())))
        m, sk = extract([wide], "wide_test", dry=True)
        chk("⛔음성: 넓은 캡션(쪽 폭 35 % 이상)은 옆을 보지 않는다 → 옆 단 그림을 안 붙인다",
            not m["figures"] and any(k == "f13" for k, _p, _w in sk))
        owned = _doc("owned.pdf", lambda p: (p.insert_textbox(fitz.Rect(51, 55, 162, 260), SIDE, fontsize=8),
                                             p.insert_image(fitz.Rect(184, 58, 544, 300), pixmap=_pix()),
                                             p.insert_textbox(fitz.Rect(184, 306, 544, 336), "Fig. 14. The right-hand "
                                                              "figure has its own caption directly below it.", fontsize=9)))
        m, sk = extract([owned], "owned_test", dry=True)
        keys = {f["key"]: f for f in m["figures"]}
        chk("⛔음성: 옆 그림 바로 아래에 **다른 캡션**이 있으면 그 캡션의 그림이다 — f13 에 안 붙인다 (f14 는 제자리)",
            "f13" not in keys and "f14" in keys and keys["f14"]["bbox"][0] > 170)
        chk("번호 공백 보고: 합성 PDF 의 f13 누락이 missing_labels 에 제외 사유와 함께 올라온다",
            any(x["key"] == "f13" and x["skipped"] for x in m["missing_labels"]))
        # 호출부 결속 (2026-11-23) — 함수만 시험하면 extract 가 refs 를 안 넘겨도 초록이다 (2026-09-13 '호출부만 되돌림' 함정).
        endref = _doc("endref.pdf", lambda p: (p.insert_textbox(fitz.Rect(51, 55, 162, 260), SIDE, fontsize=8),
                                               p.insert_image(fitz.Rect(184, 58, 544, 519), pixmap=_pix(),
                                                              keep_proportion=False),
                                               p.insert_textbox(fitz.Rect(51, 560, 544, 600), "The outlook in Figure 15 "
                                                                "summarizes the remaining challenges.", fontsize=9)))
        m, _sk = extract([endref], "endref_test", dry=True)
        e15 = [x for x in m["missing_labels"] if x["key"] == "f15"]
        chk("★호출부: 합성 PDF 본문의 'Figure 15' 참조가 extract → missing_labels 로 넘어가 f15 를 끝 번호로 보고",
            any(f["key"] == "f13" for f in m["figures"]) and len(e15) == 1
            and "끝 번호" in e15[0]["why"] and e15[0].get("refs") == ["p1"])
        prose_over = _doc("prose.pdf", lambda p: (p.insert_textbox(fitz.Rect(51, 55, 162, 260), SIDE, fontsize=8),
                                                  p.insert_image(fitz.Rect(184, 58, 544, 519), pixmap=_pix()),
                                                  p.insert_textbox(fitz.Rect(190, 300, 540, 380), PROSE, fontsize=9)))
        _GCACHE.clear()
        dd = fitz.open(prose_over); pg = dd[0]; bl = text_blocks(pg)
        capb = [b for b in bl if is_caption(b[4])][0]
        chk("⛔음성: 옆 영역이 **본문 문단과 겹치면** 그 옆은 버린다",
            _beside_rect(pg, tuple(merge_caption(bl, capb)[0]), bl)[0] is None)
        dd.close()
        gap = _doc("gap.pdf", lambda p: (p.insert_image(fitz.Rect(60, 60, 280, 240), pixmap=_pix()),
                                         p.insert_textbox(fitz.Rect(60, 246, 290, 270), "Fig. 1. First figure of "
                                                          "the synthetic paper.", fontsize=9),
                                         p.insert_textbox(fitz.Rect(60, 300, 290, 380), "Figure 2 shows the results of "
                                                          "the analysis in considerable detail for all samples.", fontsize=9),
                                         p.insert_image(fitz.Rect(320, 60, 540, 240), pixmap=_pix()),
                                         p.insert_textbox(fitz.Rect(320, 246, 550, 270), "Fig. 3. Third figure of "
                                                          "the synthetic paper.", fontsize=9)))
        m, _sk = extract([gap], "gap_test", dry=True)
        mk = {x["key"]: x for x in m["missing_labels"]}
        chk("★추출 직후 번호 공백 보고: f1·f3 사이 f2 · 규칙에 떨어진 후보 문장('Figure 2 shows…')을 같이 싣는다",
            sorted(f["key"] for f in m["figures"]) == ["f1", "f3"] and "f2" in mk
            and mk["f2"]["near_miss"] and mk["f2"]["near_miss"][0]["text"].startswith("Figure 2 shows"))

        # (e) 캡션 블록 머리의 공백 줄 (2026-11-16 · tighten_caption_tops) — wei2026 SI p.4 실측 꼴 그대로:
        #     단 오른쪽 끝 (x 545) 의 굵은 Times 공백 한 칸이 캡션 블록을 15 pt 위로 늘렸고, 그만큼 그림 아래가 잘렸다.
        def _blankhead(p):
            p.insert_image(fitz.Rect(54, 100, 547, 452), pixmap=_pix())          # 그림이 공백 줄 높이 안까지 내려온다
            p.insert_text((545.2, 455.0), " ", fontsize=10, fontname="tibo")
            p.insert_text((54.0, 469.0), "Fig. S2: SQS configurations of twenty synthetic alloys.",
                          fontsize=11, fontname="tiro")
        bh = _doc("blankhead.pdf", _blankhead)
        _GCACHE.clear()
        dd = fitz.open(bh); pg = dd[0]
        capr = [b for b in text_blocks(pg) if is_caption(b[4])]
        capt = [b for b in page_blocks(pg) if is_caption(b[4])]
        dd.close()
        chk("재현 확인: 합성 캡션 블록이 실제 SI 처럼 공백 머리 줄을 품는다 (블록 위 끝 < 그림 아래 끝 452)",
            len(capr) == 1 and capr[0][1] < 452.0 and capr[0][4].startswith(" \n"))
        chk("★캡션 위 끝 = 첫 글줄 위 끝 (공백 머리 줄 제외) — 그림 아래 끝 + 2 보다 아래 · 나머지 칸은 그대로",
            len(capt) == 1 and capt[0][1] > 454.0 and capt[0][2:] == capr[0][2:] and capt[0][0] == capr[0][0])
        m, _sk = extract([bh], "blankhead_test", dry=True)
        fs2 = [f for f in m["figures"] if f["key"] == "fS2"]
        chk("★공백 머리 줄 캡션 → 그림 아래 끝 (452) 까지 자른다 (고치기 전 442.6 — 9 pt 잘림)",
            len(fs2) == 1 and fs2[0]["bbox"][3] >= 452.0)
        chk("⛔음성: 그래도 캡션 글줄은 크롭에 안 들어간다 (크롭 아래 끝 < 첫 글줄 위 끝)",
            len(fs2) == 1 and len(capt) == 1 and fs2[0]["bbox"][3] < capt[0][1])
        prose_b = (54.0, 444.6, 547.7, 472.1, " \nThe results of the synthetic alloys are shown here.", 0, 0)
        cap_ok = (54.0, 458.9, 547.7, 472.1, "Fig. S3: A normal caption without a blank head line.", 1, 0)
        cap_bh = (54.0, 444.6, 547.7, 472.1, " \nFig. S4: A caption with a blank head line.", 2, 0)
        got = tighten_caption_tops([prose_b, cap_ok, cap_bh], [fitz.Rect(54.0, 458.9, 300.0, 472.1)])
        chk("⛔음성: 캡션이 아닌 블록은 공백 머리 줄이 있어도 안 건드린다 (본문 경계는 그대로)", got[0] == prose_b)
        chk("⛔음성: 공백 머리 줄 없는 캡션은 그대로 (같은 튜플)", got[1] == cap_ok)
        chk("양성: 순수 함수 — 공백 머리 줄 캡션의 위 끝만 첫 글줄로 내린다",
            got[2][1] == 458.9 and got[2][0] == cap_bh[0] and got[2][2:] == cap_bh[2:])
        chk("⛔음성: 글줄이 블록 밖 (가운데가 단 밖) 이면 안 내린다",
            tighten_caption_tops([cap_bh], [fitz.Rect(560.0, 458.9, 590.0, 472.1)])[0] == cap_bh)
        chk("⛔음성: 위 끝은 내리기만 한다 — 첫 글줄이 블록 위 끝보다 위면 그대로",
            tighten_caption_tops([cap_ok], [fitz.Rect(54.0, 457.0, 300.0, 470.0)])[0] == cap_ok)

        # (f) 원소 기호 'In' 캡션 (2026-11-16 · liu2026 SI Fig. S3 · warren2026 Fig. 2 — 종전 탈락)
        for txt, want, why in (
            ("Figure S3  In 3d XPS spectra of the Li metal surface after cycling", True, "★원소 기호 In (liu2026 SI 실측)"),
            ("Fig. 3 In situ Raman spectra of the precursor solution over time", True, "★'In situ' 캡션 (Springer · Nature 꼴)"),
            ("Figure 4 In-doped samples were annealed at 500 °C for 2 h", True, "★'In-doped' 캡션"),
            ("Figure 3 in the main text compares the two compositions directly", False, "⛔음성: 소문자 in 은 여전히 본문"),
            ("Figure 2 And the corresponding EDS maps are shown in the inset", False, "⛔음성: 대문자 And 는 여전히 본문 (VERBS 그대로)"),
            ("Figure 4 We compare the cycling of the two cells in detail here", False, "⛔음성: 대문자 We 는 여전히 본문"),
            ("Figure 5 Into the cathode we add carbon additive for this test", True, "Into 는 VERBS 낱말이 아니다 (종전과 같음)"),
        ):
            chk(f"캡션판정 {why}", (is_caption(txt) is not None) == want)

        # (g) 표 캡션이 표 아래에 붙는 문서 (2026-11-16 · warren2026 SI) — 다수결 · 위 영역 · 몫 판정
        def cap(y0, y1, lab, kind="Table", x0=85.0, x1=530.0):
            t = f"{kind} {lab}. A synthetic {kind.lower()} caption for the vote test."
            return ((x0, y0, x1, y1, t, 0, 0), is_caption(t))
        below_doc = [([cap(300, 312, "S1")], [(85, 150, 530, 285)]),          # 표 끝 285 → 캡션 300 (15 pt)
                     ([cap(400, 412, "S2")], [(85, 250, 530, 385)]),
                     ([cap(200, 212, "S3")], [(85, 60, 530, 185)])]
        chk("★다수결: 표 바로 위 (15 pt) 에 붙은 표 캡션 3 개 → 아래 캡션 문서", table_caption_below(below_doc) == (True, 3, 0))
        above_doc = [([cap(140, 152, "S1")], [(85, 50, 530, 95), (85, 162, 530, 300)]),   # 앞 표와 45 pt · 자기 표 10 pt
                     ([cap(140, 152, "S2")], [(85, 162, 530, 300)]),
                     ([cap(140, 152, "S3")], [(85, 165, 530, 300)])]
        chk("⛔음성: 표가 캡션 바로 아래 (10–13 pt) · 앞 표는 45 pt 위 → 종전대로 (아래 캡션 아님)",
            table_caption_below(above_doc) == (False, 0, 3))
        chk("⛔음성: 위 붙음 1 개뿐이면 바꾸지 않는다 (≥ 2 · 과반)", table_caption_below(below_doc[:1])[0] is False)
        chk("⛔음성: 위 붙음 = 아래 붙음 (2 대 2) 이면 바꾸지 않는다",
            table_caption_below(below_doc[:2] + above_doc[1:3])[0] is False)
        chk("⛔음성: 그림 캡션은 세지 않는다 (표 위에 붙은 Figure 캡션 3 개)",
            table_caption_below([([cap(300, 312, f"S{i}", kind="Figure")], [(85, 150, 530, 285)])
                                 for i in (1, 2, 3)]) == (False, 0, 0))
        chk("⛔음성: 다른 단 (가로 겹침 없음) 의 표는 세지 않는다",
            table_caption_below([([cap(300, 312, f"S{i}", x0=85, x1=290)], [(310, 150, 530, 285)])
                                 for i in (1, 2, 3)]) == (False, 0, 0))
        tp = fitz.open(); tpg = tp.new_page(width=595, height=842)
        r = table_rect_above(tpg, (85, 600, 530, 612), [(85, 100, 530, 280), (85, 420, 530, 585), (85, 640, 530, 760)],
                             start_y=300.0)
        chk("★위 영역: 이 캡션과 위 캡션 (아래 끝 300) 사이의 표만 + 캡션 — 그 위 표 · 아래 표는 안 붙인다",
            r is not None and 410 < r.y0 < 420 and 612 < r.y1 < 620)
        chk("⛔음성: 캡션 위에 표가 없으면 None", table_rect_above(tpg, (85, 600, 530, 612), [(85, 640, 530, 760)]) is None)
        tp.close()
        own_blocks = [(85.0, 300.0, 530.0, 312.0, "Table S9. The caption that owns the grid right above it.", 0, 0)]
        chk("★몫 판정: 표 바로 아래 (15 pt) 에 표 캡션 → 그 캡션의 표", _owned_by_caption_below((85, 150, 530, 285), own_blocks))
        chk("⛔음성: 바로 아래가 표 캡션이 아닌 제목이면 주인 없음",
            not _owned_by_caption_below((85, 150, 530, 285),
                                        [(85.0, 300.0, 530.0, 312.0, "Reduction series and spin-density analysis", 0, 0)]))

        # (h) 합성 PDF 로 extract 경로 전체 (첫 바퀴 다수결 → 위 영역 · 섞인 위 캡션 표 · 몫 · 종전 문서 불변)
        def _grid(p, y0, y1, x0=100, x1=500):
            # ⚠ 칸마다 글자가 있어야 PyMuPDF 가 표로 잡는다 — 2×2 칸에 글자 하나면 lines · text 둘 다 0 개였다 (2026-11-16 실측)
            nr, nc = 4, 3
            xs = [x0 + (x1 - x0) * i / nc for i in range(nc + 1)]
            ys = [y0 + (y1 - y0) * j / nr for j in range(nr + 1)]
            sh = p.new_shape()
            for y in ys:
                sh.draw_line((x0, y), (x1, y))
            for x in xs:
                sh.draw_line((x, y0), (x, y1))
            sh.finish(color=(0, 0, 0), width=0.8)
            sh.commit()
            words = (("Compound", "Calc (ppm)", "Exp (ppm)"), ("P4S10", "236.4", "56.8"),
                     ("P4S3", "251.8", "64.6"), ("H3PO4", "304.7", "0.0"))
            for j in range(nr):
                for i in range(nc):
                    p.insert_text((xs[i] + 5, ys[j] + (y1 - y0) / nr / 2 + 3), words[j][i], fontsize=9)

        def _cap(p, y, lab):
            p.insert_textbox(fitz.Rect(100, y, 500, y + 26), f"Table {lab}. Calculated shielding of the reference "
                                                             f"standards used for scaling (synthetic).", fontsize=9)

        def _mdoc(name, builds):
            d = fitz.open()
            for b in builds:
                b(d.new_page(width=595, height=842))
            path = str(Path(td) / name); d.save(path); d.close()
            return path

        bdoc = _mdoc("capbelow.pdf", [
            lambda p: (_grid(p, 120, 260), _cap(p, 272, "S1")),
            lambda p: (_grid(p, 100, 220), _cap(p, 232, "S2"),                    # 한 쪽에 표 둘 (start_y)
                       _grid(p, 330, 470), _cap(p, 482, "S3")),
            lambda p: (p.insert_textbox(fitz.Rect(100, 90, 500, 150), PROSE, fontsize=9),
                       _cap(p, 160, "S4"), _grid(p, 200, 330),                    # 섞인 위 캡션 표 (warren S2 꼴)
                       p.insert_textbox(fitz.Rect(100, 360, 500, 380), "Reduction series and spin-density "
                                                                          "analysis", fontsize=10)),
            lambda p: (p.insert_textbox(fitz.Rect(100, 90, 500, 170), PROSE, fontsize=9),
                       _cap(p, 176, "S5"),                                         # 자기 표가 검출 안 된 캡션
                       _grid(p, 240, 380), _cap(p, 392, "S6")),
        ])
        m, sk = extract([bdoc], "capbelow_test", dry=True)
        got = {f["key"]: f for f in m["figures"]}
        vote = m["table_caption_vote"][0]
        chk("★합성 아래 캡션 문서: 다수결 caption_below=True (위 붙음 ≥ 2 · 아래 붙음보다 많다)",
            vote["caption_below"] is True and vote["above_adjacent"] >= 3)
        chk("★tS1: 캡션 **위** 격자 (120–260) + 캡션 — 종전처럼 캡션 아래를 자르지 않는다",
            "tS1" in got and got["tS1"]["bbox"][1] < 125 and 284 < got["tS1"]["bbox"][3] < 300)   # 캡션 블록 272–284.4 (한 줄)
        chk("★tS3: 같은 쪽 위 캡션 (S2 · 아래 끝 ≈258) 위의 격자는 안 붙인다 (start_y)",
            "tS3" in got and got["tS3"]["bbox"][1] > 300 and got["tS3"]["bbox"][3] > 482)
        chk("★tS4: 아래 캡션 문서 안의 **위 캡션 표** (warren S2 꼴) 도 잡는다 — 위에 표가 없으면 아래 표",
            "tS4" in got and got["tS4"]["bbox"][1] < 165 and got["tS4"]["bbox"][3] > 325)
        chk("⛔음성: tS5 (자기 표 미검출) 는 아래 격자 (S6 몫 · 바로 아래에 S6 캡션) 를 가져가지 않는다",
            "tS5" not in got or got["tS5"]["bbox"][3] < 245)
        chk("★tS6: 그 격자는 제 주인 (S6) 에게 간다", "tS6" in got and got["tS6"]["bbox"][1] < 245)
        adoc = _mdoc("capabove.pdf", [
            lambda p: (_cap(p, 100, "S1"), _grid(p, 138, 278)),
            lambda p: (_cap(p, 100, "S2"), _grid(p, 138, 278)),
            lambda p: (_cap(p, 100, "S3"), _grid(p, 138, 278)),
        ])
        m, sk = extract([adoc], "capabove_test", dry=True)
        got = {f["key"]: f for f in m["figures"]}
        chk("⛔음성: 위 캡션 문서는 다수결 False · 종전처럼 캡션 아래 격자를 자른다 (tS1–S3)",
            m["table_caption_vote"][0]["caption_below"] is False
            and all(k in got and got[k]["bbox"][1] < 105 and got[k]["bbox"][3] > 275 for k in ("tS1", "tS2", "tS3")))

        # 로마 숫자 표 캡션 (2026-11-24 lepley2015 · APS 꼴 `TABLE I.`) — 표만 받고 아라비아 키로
        for txt, want in (("TABLE I. Computed lattice constants of the phases", ("table", "1", False)),
                          ("TABLE IV: Energies of the interface models", ("table", "4", False)),
                          ("Table S-II. Fitted parameters of the strain model", ("table", "S2", False)),
                          ("Table SII. Fitted values of the strain energy", ("table", "S2", False))):
            chk(f"★로마 숫자 표 캡션 {txt[:16]!r} → {want}", is_caption(txt) == want)
        for txt in ("Figure II. Something big happened in the cell", "TABLE IIII. Wrong numeral form in this text",
                    "Table I shows the data in the main text here", "Table It is clear that the values agree"):
            chk(f"⛔음성: {txt[:22]!r} 는 캡션이 아니다", is_caption(txt) is None)
        chk("★_near_key 도 같은 키 (TABLE III. → t3 · 번호 공백 대조가 같은 키를 쓴다)",
            _near_key("TABLE III. Interface energies of the models", False) == "t3")

        # 표 캡션 아래가 거의 백지 (2026-11-24 choi2025 SI — 표를 못 찾은 문서의 아래 캡션 표)
        def _rows(p, y0):
            rows = (("Metal", "CCD", "R_int"), ("Cu", "0.26", "7.78"), ("Au", "1.13", "4.38"),
                    ("Ag", "0.65", "17.06"), ("Pt", "1.16", "1.27"))
            for j, row in enumerate(rows):
                for i, w in enumerate(row):
                    p.insert_text((110 + 130 * i, y0 + 18 * j), w, fontsize=9)

        fdoc = _mdoc("blankbelow.pdf", [
            lambda p: (p.insert_textbox(fitz.Rect(100, 80, 500, 140), PROSE, fontsize=9), _rows(p, 170), _cap(p, 272, "S1")),
            lambda p: (_cap(p, 100, "S2"), _rows(p, 150)),
            lambda p: (p.insert_textbox(fitz.Rect(100, 80, 500, 140), PROSE, fontsize=9), _cap(p, 300, "S3")),
        ])
        m, sk = extract([fdoc], "blankbelow_test", dry=True)
        got = {f["key"]: f for f in m["figures"]}
        chk("★표 캡션 아래가 거의 백지 → 캡션 위 (표 글자 ≈160–242) 를 잡고 auto_fallback 을 단다 (tS1)",
            "tS1" in got and got["tS1"]["bbox"][1] < 165 and 272 < got["tS1"]["bbox"][3] < 300   # 캡션 272–284 까지 · 그 아래 빈칸은 안 든다
            and "auto_fallback" in got["tS1"])
        chk("⛔음성: 보통 위 캡션 표 (tS2) 는 종전대로 아래 표를 자르고 표시가 없다",
            "tS2" in got and got["tS2"]["bbox"][3] > 215 and "auto_fallback" not in got["tS2"])
        chk("⛔음성: 위 · 아래 다 비면 (tS3) 종전대로 '거의 백지' 로 뺀다",
            "tS3" not in got and any(s[0] == "tS3" and "백지" in s[2] for s in sk))

        # ── 2026-12-01 결함 셋 (복귀 카드 handoff_2026_12_01 · 우주배터리 큐레이션에서 나온 것) ──────────────
        import contextlib as _cl, io as _io
        # (i) 장-항 번호 'Figure 2-1' (JPL D-101146 · 손 크롭 25 장) — 캡션 판정 · 키 · 참조 · 번호 공백 · 정렬
        for txt, want, why_ in (
            ("Figure 2-1. Outer planet mission destinations", ("figure", "2-1", False), "★장-항 그림 캡션 (JPL 실측 꼴)"),
            ("Fig. 3-2: Chemistry of a Li-CFx primary cell", ("figure", "3-2", False), "★장-항 + 콜론"),
            ("Table 2-1. Energy storage system needs of future outer planet missions", ("table", "2-1", False), "★장-항 표"),
            ("Figure 2‐1. Unicode hyphen between chapter and item", ("figure", "2-1", False),
             "★U+2010 붙임표도 장-항 · 라벨은 ASCII '-' (파일 fig_2-1.png)"),
            ("Table ST2-1. Chapter numbered SI table caption", ("table", "S2-1", False), "★ST + 장-항 → S2-1"),
            ("Figure 2–1. En-dash chapter item stays ambiguous", ("figure", "2", False),
             "한계 고정: en-dash 'Figure 2–1.' 은 종전대로 'Figure 2' + 구분자 (장-항인지 못 가른다 · 같은 번호 경고로 드러난다)"),
        ):
            chk(f"캡션판정 {why_}", is_caption(txt) == want)
        for txt, why_ in (
            ("Figs. 2–4 show the impedance spectra of the three cells", "★복수 + en-dash 범위 — 종전엔 **캡션 f2 로 인정**됐다 (고침)"),
            ("Figures 2-4 show the impedance spectra of the three cells", "복수 'Figures' + 범위"),
            ("Figs. 2-4. Comparison of the three cells in this work", "복수 + 장-항 꼴 = 범위 (캡션 아님)"),
            ("Figs. 2, 3 and 4 compare the cycling of the three cells", "복수 + 쉼표 목록"),
            ("Figure 2-1 shows the outer planet destinations in detail", "단수 장-항이어도 소문자 동사면 본문"),
            ("Figure 2-1a shows the outer planet destinations", "장-항 + 패널 글자 (2-1a) 는 본문 참조"),
        ):
            chk(f"⛔음성: 캡션 아님 — {why_}", is_caption(txt) is None)
        chk("near-key: 장-항 문서면 'Figure 2-4 shows …' → f2-4 · 아니면 종전대로 None (CAP_RE 가 '-' 를 못 받던 때와 같다)",
            _near_key("Figure 2-4 shows the data here", False, chapter=True) == "f2-4"
            and _near_key("Figure 2-4 shows the data here", False) is None)
        chk("⛔음성: near-key — 복수 'Figs. 2-4 show' 는 장-항 문서에서도 후보 아님 · en-dash 'Figs. 2–4' 는 종전대로 f2",
            _near_key("Figs. 2-4 show the data here", False, chapter=True) is None
            and _near_key("Figs. 2–4 show the data here", False) == "f2")
        chk("본문 참조: 장-항 문서 'Figure 2-1 · Table 3-2 · Figures 2-1 and 2-3' → f2-1 · t3-2 · f2-1 · f2-3",
            text_refs("Figure 2-1 and Table 3-2", False, chapter=True) == ["f2-1", "t3-2"]
            and text_refs("Figures 2-1 and 2-3 show", False, chapter=True) == ["f2-1", "f2-3"])
        chk("⛔음성: 장-항 아닌 문서는 종전대로 'Figure 2-1' = 2 와 1 의 범위 (f2 · f1)",
            text_refs("Figure 2-1 and Table 3-2", False) == ["f2", "f1", "t3", "t2"])
        mlc = missing_labels({"f2-1", "f2-3", "f4-1", "t1", "t2-1"}, [], [], [("f4-2", 9), ("t2-1", 5)])
        chk("★번호 공백은 장마다: f2-2 (공백) · f4-2 (끝 번호) 만 — 종전 셈 (int('21')) 이면 f1–f20 이 '공백' 으로 쏟아졌다",
            [m["key"] for m in mlc] == ["f2-2", "f4-2"] and "끝 번호" in mlc[1]["why"] and "4-1" in mlc[1]["why"])
        chk("⛔음성: 같은 번호 꼬리표 키 (f3p6) 는 번호 대조에 안 들어간다 (36 으로 읽혀 공백이 쏟아지지 않는다)",
            missing_labels({"f1", "f2", "f3", "f3p6"}, [], []) == [])
        chk("★정렬: 장 → 항 (2-1 · 2-2 · 2-10 · 3 · 3 (p.6) · 10-1 · S1) — 종전 int('210') 은 2-10 을 9-9 뒤로 보냈다",
            sorted(["2-10", "10-1", "2-2", "3 (p.6)", "S1", "2-1", "3"], key=_label_sortkey)
            == ["2-1", "2-2", "2-10", "3", "3 (p.6)", "10-1", "S1"])
        chap = _mdoc("chapter.pdf", [
            lambda p: (p.insert_image(fitz.Rect(60, 60, 540, 300), pixmap=_pix(), keep_proportion=False),
                       p.insert_textbox(fitz.Rect(60, 310, 540, 340), "Figure 2-1. Outer planet mission destinations "
                                                                       "and their thermal environments.", fontsize=9),
                       p.insert_textbox(fitz.Rect(60, 380, 540, 440), "As Figure 2-2 shows, the inner planets need "
                                                                       "a different storage system.", fontsize=9)),
            lambda p: (p.insert_image(fitz.Rect(60, 60, 540, 300), pixmap=_pix(), keep_proportion=False),
                       p.insert_textbox(fitz.Rect(60, 310, 540, 340), "Figure 2-2. Inner planet mission destinations "
                                                                       "and their radiation environments.", fontsize=9)),
            lambda p: (_cap(p, 100, "2-1"), _grid(p, 138, 278)),
        ])
        m, sk = extract([chap], "chapter_test", dry=True)
        got = {f["key"]: f for f in m["figures"]}
        chk("★합성 장-항 문서: 키 f2-1 · f2-2 · t2-1 · 파일 fig_2-1.png (JPL 손 크롭과 같은 꼴) · 장-항 순서",
            [f["key"] for f in m["figures"]] == ["f2-1", "f2-2", "t2-1"] and got["f2-1"]["file"] == "fig_2-1.png"
            and got["t2-1"]["file"] == "tab_2-1.png" and got["f2-1"]["label"] == "2-1")
        chk("★호출부: 장-항 문서의 본문 'Figure 2-2' 는 f2-2 참조 — 번호 공백 · 끝 번호 보고 0 (종전이면 f1 · f2 가 '한 장도' 로 떴다)",
            m["missing_labels"] == [])

        # (j) 같은 번호 캡션 둘 — 앞 크롭이 기록 없이 지워지던 길 (Starcloud 백서 Figure 3 · 4 · 큐레이터 손 복구)
        def _dupdoc(name, sizes, same_page=False):
            def page(p, rects):
                for i, r in enumerate(rects):
                    p.insert_image(fitz.Rect(r), pixmap=_pix(), keep_proportion=False)
                    p.insert_textbox(fitz.Rect(r[0], r[3] + 8, 540, r[3] + 40),
                                     f"Figure 3. A synthetic figure with a repeated number, copy {i + 1}.", fontsize=9)
            if same_page:
                return _mdoc(name, [lambda p: page(p, sizes)])
            return _mdoc(name, [(lambda rr: (lambda p: page(p, [rr])))(r) for r in sizes]
                         + [lambda p: (p.insert_image(fitz.Rect(60, 60, 400, 300), pixmap=_pix(), keep_proportion=False),
                                       p.insert_textbox(fitz.Rect(60, 310, 540, 340), "Figure 4. The figure after "
                                                                                       "the repeated pair.", fontsize=9))])
        keep_root, OUT_ROOT = OUT_ROOT, Path(td) / "dupout"
        try:
            dd = _dupdoc("dup_small_first.pdf", [(60, 60, 300, 250), (60, 60, 540, 500)])   # 작은 것이 먼저 · 큰 것이 뒤
            m, sk = extract([dd], "dup_test", dpi=72, maxpx=0)
            got = {f["key"]: f for f in m["figures"]}
            for k_ in ("f3", "f3p1", "f4"):                # 빈 dict 로 채워 둔다 — 깨진 판에서도 시험이 KeyError 로 죽지 않게
                got.setdefault(k_, {"w": 0})
            od = OUT_ROOT / "dup_test"
            chk("★같은 번호 둘 → 둘 다 남는다: f3 = 큰 크롭 (p2 · fig_3.png) · f3p1 = 앞 크롭 (fig_3_p1.png · 라벨 '3 (p.1)')",
                {f["key"] for f in m["figures"]} == {"f3", "f3p1", "f4"} and got["f3"].get("page") == 2
                and got["f3"].get("file") == "fig_3.png"
                and got["f3p1"].get("file") == "fig_3_p1.png" and got["f3p1"].get("label") == "3 (p.1)")
            chk("★앞 크롭 PNG 가 지워지지 않았다 (종전엔 큰 쪽이 같은 이름으로 덮어썼다) · 크기도 색인과 맞다",
                (od / "fig_3_p1.png").exists() and (od / "fig_3.png").exists()
                and fitz.Pixmap(str(od / "fig_3.png")).width == got["f3"]["w"]
                and fitz.Pixmap(str(od / "fig_3_p1.png")).width == got["f3p1"]["w"] < got["f3"]["w"])
            chk("★figures.json 에 기록: 두 행 다 duplicate_label '3' · duplicate_labels 묶음 1 (키 f3 · f3p1 · 쪽 2 · 1)",
                got["f3"].get("duplicate_label") == got["f3p1"].get("duplicate_label") == "3"
                and len(m["duplicate_labels"]) == 1 and m["duplicate_labels"][0]["keys"] == ["f3", "f3p1"]
                and m["duplicate_labels"][0]["pages"] == [2, 1]
                and json.loads((od / "figures.json").read_text(encoding="utf-8"))["duplicate_labels"] == m["duplicate_labels"])
            buf = _io.StringIO()
            with _cl.redirect_stdout(buf):
                _report("dup_test", m, sk, dry=True)
            chk("★실행 보고에 ⚠ 같은 번호 캡션 줄 (키 · 쪽 · 파일) — 제외 목록 18 행에 묻히지 않는다",
                "같은 번호 캡션 1묶음" in buf.getvalue() and "f3p1 p1 fig_3_p1.png" in buf.getvalue())
            chk("⛔음성: 같은 번호가 아닌 그림 (f4) 에는 표지가 없다 · 제외 목록에 '중복(작은 쪽)' 이 없다",
                "duplicate_label" not in got["f4"] and not any("중복" in s[2] for s in sk))
            m2, _ = extract([_dupdoc("dup_big_first.pdf", [(60, 60, 540, 500), (60, 60, 300, 250)])], "dup_test2", dpi=72, maxpx=0)
            g2 = {f["key"]: f for f in m2["figures"]}
            chk("★큰 것이 먼저면 그대로 본 키 (p1 · fig_3.png) · 뒤 작은 것이 f3p2",
                g2.get("f3", {}).get("page") == 1 and g2.get("f3p2", {}).get("file") == "fig_3_p2.png"
                and (OUT_ROOT / "dup_test2" / "fig_3_p2.png").exists())
            m3, _ = extract([_dupdoc("dup_same.pdf", [(60, 60, 300, 200), (60, 300, 400, 500), (60, 560, 250, 700)],
                                     same_page=True)], "dup_test3", dpi=72, maxpx=0)
            chk("★한 쪽에 같은 번호 셋 → 파일 셋이 다 다르다 (fig_3 · fig_3_p1 · fig_3_p1_2) · 묶음 하나",
                sorted(f["file"] for f in m3["figures"]) == ["fig_3.png", "fig_3_p1.png", "fig_3_p1_2.png"]
                and len(m3["duplicate_labels"]) == 1 and len(m3["duplicate_labels"][0]["keys"]) == 3
                and len(list((OUT_ROOT / "dup_test3").glob("*.png"))) == 3)
            m4, _ = extract([gap], "dup_none", dry=True)
            chk("⛔음성: 번호가 다 다른 문서는 duplicate_labels 빈 목록 · 표지 없음",
                m4["duplicate_labels"] == [] and not any("duplicate_label" in f for f in m4["figures"]))
            cont = _mdoc("dup_cont.pdf", [
                lambda p: (p.insert_image(fitz.Rect(60, 60, 400, 300), pixmap=_pix(), keep_proportion=False),
                           p.insert_textbox(fitz.Rect(60, 310, 540, 340),
                                            "Figure S5. Atomic configurations of the stripped alloy systems.", fontsize=9)),
                lambda p: (p.insert_image(fitz.Rect(60, 60, 540, 320), pixmap=_pix(), keep_proportion=False),
                           p.insert_textbox(fitz.Rect(60, 330, 540, 350), "Figure S5 Cont’d", fontsize=9))])
            m5, _ = extract([cont], "dup_cont", dry=True)
            g5 = {f["key"]: f for f in m5["figures"]}
            for k_ in ("fS5", "fS5p2"):                # 깨진 판에서도 KeyError 로 죽지 않게
                g5.setdefault(k_, {"w": 0, "h": 0})
            chk("★이어지는 쪽 ('Figure S5 Cont’d') 은 더 커도 본 키를 안 가져간다 — fS5 = 캡션 본문 쪽 (p1) · fS5p2 = 이어지는 쪽 "
                "(chu2026 SI 실측: 종전엔 2 px 큰 Cont'd 를 남기고 첫 쪽을 지웠다)",
                g5.get("fS5", {}).get("page") == 1 and g5.get("fS5p2", {}).get("page") == 2
                and g5["fS5p2"]["w"] * g5["fS5p2"]["h"] > g5["fS5"]["w"] * g5["fS5"]["h"])
            chk("_is_cont: Cont’d · (continued) · Continued. 은 이어짐 / ⛔ Contour · Contact 는 아님",
                _is_cont("Fig. S23 Cont’d") and _is_cont("Table S1 (continued)") and _is_cont("Figure 3. Continued.")
                and not _is_cont("Figure 3. Contour maps of the potential") and not _is_cont("Figure 4. Contact angle of Li on Ag"))
            same = OUT_ROOT / "dup_bytes"
            same.mkdir(parents=True)
            for n in ("fig_3.png", "fig_3_p6.png"):
                (same / n).write_bytes(b"\x89PNG-identical")
            chk("⛔음성: 바이트 동일 정리 (dup_groups) 는 그대로 — 꼬리표 파일과 같으면 본 키 파일 (fig_3.png) 을 남긴다",
                [p.name for p in dup_groups(same)[0]] == ["fig_3.png", "fig_3_p6.png"])
        finally:
            OUT_ROOT = keep_root

        # (k) Nature 꼴 위 패널 잘림 (lu2024 Fig. 2 · 크롭 bbox [33.7, 199.5, 326.2, 529.4] = 왼쪽 단 + 아래 패널만)
        #     같은 꼴을 inbox 의 Nature 계열 실물 둘에서 재현했다 (ko2025 p6 Fig. 3 · sandoval2025 p5 Fig. 3 — 큐레이터 recrop).
        #     세 갈래: ① 캡션 단 밖 그래픽을 버림 ② 그림 안 라벨 줄이 경계 ③ 쪽 맨 위 패널 기호가 머리글로 읽힘.
        RH = "Article https://doi.org/10.1038/s41586-024-07045-4"
        NCAP = ("Fig. 2 | Physical properties and ion-transport mechanism of the electrolyte. a, Ionic conductivities "
                "with different concentrations. b, Conductivities from 60 °C to −70 °C. c, Solvation environment.")
        TICKS = "0.5     1.0     1.5     2.0     2.5     3.0     3.5     4.0     4.5     5.0     5.5     6.0"   # 낱말 12 · 47 자

        def _img(p, r):
            p.insert_image(fitz.Rect(r), pixmap=_pix(), keep_proportion=False)

        def _lu(p, ticks=True, label_a=True, right=True):
            p.insert_text((40, 30), RH, fontsize=8)
            if label_a:
                p.insert_text((42, 60), "a", fontsize=10)
            _img(p, (52, 50, 290, 175))                                    # a (왼쪽 위)
            if right:
                p.insert_text((300, 60), "b", fontsize=10)
                _img(p, (310, 50, 555, 175))                               # b (오른쪽 위)
            if ticks:
                p.insert_text((55, 186), TICKS, fontsize=6)                # a 의 눈금 줄 — 낱말 8 · 45 자 이상 (종전 경계)
            _img(p, (52, 200, 280, 330))                                   # c 왼쪽 (분자 그림)
            if right:
                _img(p, (300, 200, 555, 330))                              # c 오른쪽 (궤적 그림)
                _img(p, (310, 340, 555, 520))                              # e
            _img(p, (52, 340, 290, 520))                                   # d
            p.insert_textbox(fitz.Rect(40, 535, 290, 600), NCAP, fontsize=7)   # 캡션 = 왼쪽 단만
            p.insert_textbox(fitz.Rect(305, 535, 555, 760), PROSE * 3, fontsize=8)  # 오른쪽 단 본문 (캡션 높이부터)

        def _crop(path, key="f2"):
            _GCACHE.clear()
            mm, _s = extract([path], "lu_test", dry=True)
            return {f["key"]: f for f in mm["figures"]}.get(key, {}).get("bbox")

        b = _crop(_doc("lu.pdf", _lu))
        chk("★lu2024 꼴 합성 (왼쪽 단 캡션 · 쪽 폭 그림 · 눈금 줄 · 쪽 맨 위 패널 기호) → 그림 전체 (x 34–561 · y ≤ 50 · 아래 ≥ 515)",
            b is not None and b[0] < 40 and b[2] > 550 and b[1] < 50 and b[3] > 515)
        dl = fitz.open(_doc("lu_probe.pdf", _lu)); pl = dl[0]; bl = page_blocks(pl)
        cb = [x for x in bl if is_caption(x[4])][0]
        crl = tuple(merge_caption(bl, cb)[0])
        fg = _figure_text(bl, [r for _k, r in graphics(pl)], pl.rect, up=True)
        tick_b = [x for x in bl if x[4].strip().startswith("0.5")]
        chk("재현 확인: 그림 안 글 없이 (종전 경계) 는 눈금 줄 아래 끝에서 멈춘다 — lu2024 의 y 199.5 와 같은 꼴",
            len(tick_b) == 1 and abs(_up_limit(crl, bl, pl.rect) - tick_b[0][3]) < 0.5)
        chk("★눈금 줄 · 패널 기호 'a' 는 그림 안 글 → 경계는 러닝헤드 (y < 35)",
            tuple(tick_b[0][:4]) in fg and any(x[4].split()[:1] == ["a"] and tuple(x[:4]) in fg for x in bl)
            and _up_limit(crl, bl, pl.rect, fg) < 35)
        dl.close()
        b1 = _crop(_doc("lu_m1.pdf", lambda p: _lu(p, ticks=False, label_a=False)))
        chk("★① 만 (눈금 줄 · 패널 기호 없음): 오른쪽 단 그래픽까지 넓힌다 (x1 > 550 · 종전 ≈ 296)",
            b1 is not None and b1[2] > 550)
        b2 = _crop(_doc("lu_m2.pdf", lambda p: _lu(p, label_a=False, right=False)))
        chk("★② 만 (오른쪽 없음): 눈금 줄을 넘어 위 패널까지 (y0 < 52 · 종전 ≈ 188)", b2 is not None and b2[1] < 52)
        b3 = _crop(_doc("lu_m3.pdf", lambda p: _lu(p, ticks=False, right=False)))
        chk("★③ 만: 쪽 맨 위 패널 기호 'a' (머리글 띠) 를 크롭에 넣는다 (y0 ≤ 51) · 러닝헤드는 안 든다 (y0 > 32)",
            b3 is not None and 32 < b3[1] <= 51)
        b4 = _crop(_doc("lu_hdr2.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                  p.insert_text((40, 44), "Nature | Vol 627 | 7 March 2024", fontsize=8),
                                                  _img(p, (52, 62, 540, 300)),
                                                  p.insert_textbox(fitz.Rect(40, 320, 540, 350), NCAP, fontsize=7))))
        chk("⛔음성③: 러닝헤드 아래 둘째 머리글 줄 (그림과 16 pt 떨어짐) 은 그대로 경계 — 크롭에 안 든다 (y0 ≥ 46)",
            b4 is not None and b4[1] >= 46)
        b5 = _crop(_doc("lu_prose.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                   p.insert_textbox(fitz.Rect(40, 60, 555, 110), PROSE, fontsize=8),
                                                   _img(p, (52, 116, 540, 300)),
                                                   p.insert_textbox(fitz.Rect(40, 320, 540, 350), NCAP, fontsize=7))))
        chk("⛔음성②: 그림 바로 위 본문 문단은 그대로 경계 — 크롭에 안 든다 (y0 ≥ 100)", b5 is not None and b5[1] >= 100)
        b6 = _crop(_doc("lu_table.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                   p.insert_text((60, 96), "1.25   2.50   3.75   5.00   6.25   7.50   8.75   "
                                                                           "10.00   11.25   12.50", fontsize=8),
                                                   _img(p, (52, 106, 540, 300)),
                                                   p.insert_textbox(fitz.Rect(40, 320, 540, 350), NCAP, fontsize=7))))
        chk("⛔음성②: 그래픽이 위에 없는 숫자 줄 (글 표의 행) 은 숫자뿐이어도 경계 — 크롭에 안 든다 (y0 ≥ 95)",
            b6 is not None and b6[1] >= 95)
        b7 = _crop(_doc("lu_eq.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                _img(p, (52, 50, 290, 300)),
                                                p.insert_textbox(fitz.Rect(305, 50, 555, 150), PROSE, fontsize=8),
                                                _img(p, (305, 155, 330, 175)),                # 오른쪽 단 본문 속 작은 식 그림
                                                p.insert_textbox(fitz.Rect(305, 180, 555, 300), PROSE, fontsize=8),
                                                p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7))))
        chk("⛔음성①: 옆 단이 본문이면 (그 속 작은 그림이 24 pt 안이어도) 넓히지 않는다 — 크롭 x1 < 300",
            b7 is not None and b7[2] < 300)
        b8 = _doc("lu_owned.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                             _img(p, (52, 50, 290, 300)), _img(p, (300, 50, 555, 270)),
                                             p.insert_textbox(fitz.Rect(300, 276, 555, 306), "Fig. 3 | The right-hand "
                                                              "figure has its own caption directly below it.", fontsize=7),
                                             p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7)))
        c2, c3 = _crop(b8, "f2"), _crop(b8, "f3")
        chk("⛔음성①: 옆 단 그림 바로 아래에 다른 캡션 (Fig. 3) 이 있으면 그 캡션의 그림 — f2 는 왼쪽만 (x1 < 300) · f3 는 제자리",
            c2 is not None and c2[2] < 300 and c3 is not None and c3[0] > 290)
        b9 = _doc("lu_far.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                           _img(p, (52, 50, 290, 110)), _img(p, (52, 120, 290, 480)),   # 왼쪽 단 긴 그림 (조각 둘 · 캡션은 400 pt 아래)
                                           p.insert_textbox(fitz.Rect(40, 490, 290, 530), "Fig. 2 | The tall left-column "
                                                            "figure has its caption far below its top.", fontsize=7),
                                           _img(p, (300, 50, 555, 120)),                    # 오른쪽 단 위 그림
                                           p.insert_textbox(fitz.Rect(300, 130, 555, 160), "Fig. 3 | A short right-column "
                                                            "figure with its caption just below.", fontsize=7)))
        c3f = _crop(b9, "f3")
        chk("⛔음성②: 옆 단 긴 그림의 꼭대기 조각은 그 캡션 (400 pt 아래) 의 영역 — f3 크롭이 왼쪽 단으로 안 번진다 (kasemchainan2019 p3 꼴)",
            c3f is not None and c3f[0] > 290)
        b10 = _crop(_doc("lu_tab.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                  p.draw_rect(fitz.Rect(0, 50, 45, 85), color=None, fill=(0.8, 0.2, 0.2)),
                                                  _img(p, (52, 60, 290, 300)),
                                                  p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7))))
        chk("⛔음성: 쪽 가장자리 탭 (Cell Press 쪽 끝 띠) 은 넓힘에 안 쓴다 — 크롭 x0 ≈ 34 (inbox 실측: x 0 까지 번졌다)",
            b10 is not None and b10[0] > 30)
        b14 = _crop(_doc("lu_logo.pdf", lambda p: (_img(p, (52, 45, 290, 300)),
                                                   p.draw_rect(fitz.Rect(300, 40, 360, 62), color=None, fill=(0.1, 0.5, 0.8)),
                                                   p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7))))
        chk("⛔음성: 머리글 띠 안에만 있는 그래픽 (쪽 머리 로고) 은 넓힘에 안 쓴다 — 크롭 x1 < 300 (kotakadi2025 Joule 머리 로고 꼴)",
            b14 is not None and b14[2] < 300)
        b11 = _crop(_doc("lu_head.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                   _img(p, (52, 50, 290, 300)), _img(p, (300, 50, 555, 280)),
                                                   p.insert_text((305, 330), "Methods", fontsize=9),   # 오른쪽 단 소제목 (그림과 40 pt)
                                                   p.insert_textbox(fitz.Rect(40, 340, 290, 400), NCAP, fontsize=7))))
        chk("⛔음성: 넓힌 옆 단의 짧은 소제목 ('Methods' · 그림과 떨어짐) 은 크롭에 안 끌려 온다 — 크롭 y1 < 315 · x1 > 550",
            b11 is not None and b11[3] < 315 and b11[2] > 550)
        b12 = _crop(_doc("lu_down.pdf", lambda p: (p.insert_textbox(fitz.Rect(40, 60, 555, 90), "Figure S3. A caption placed "
                                                                    "above its figure, as many SI files do.", fontsize=8),
                                                   _img(p, (52, 100, 540, 200)),
                                                   p.insert_text((55, 229), TICKS, fontsize=6),   # 아래 패널 바로 위 눈금 줄
                                                   _img(p, (52, 236, 540, 360)))), "fS3")
        chk("★아래 방향 (캡션이 그림 위 · SI 꼴): 눈금 줄 너머 아래 패널까지 (y1 > 355 · 종전은 눈금 줄에서 멈춤)",
            b12 is not None and b12[3] > 355)
        b13 = _crop(_doc("lu_rhtouch.pdf", lambda p: (p.insert_text((40, 30), RH, fontsize=8),
                                                      _img(p, (52, 35, 540, 300)),          # 러닝헤드 바로 밑 (3 pt) 에서 시작
                                                      p.insert_textbox(fitz.Rect(40, 320, 540, 350), NCAP, fontsize=7))))
        chk("⛔음성③: 맨 바깥 줄 (러닝헤드) 은 그림이 바로 밑에 붙어 있어도 경계 — 크롭에 안 든다 (y0 ≥ 33)",
            b13 is not None and b13[1] >= 33)

        # (l) 2026-12-01 저녁 — lu2024 재크롭에 남은 결함 둘 (사용자 랩 기계 --why f1 · f2 · f4 좌표로 다시 짠 쪽)
        #     러닝헤드 없음 · 그림이 쪽 위 여백 (y 50) 에서 시작 · 캡션 = 왼쪽 단 (x 40) · 그래픽은 x 114 부터 · 쪽 세로줄 x 36.
        def _lu_top(p, head=None, gtop=50):
            p.draw_line((36, 40), (36, 760), color=(0.3, 0.3, 0.3), width=0.8)      # 쪽 세로줄 (그래픽 아님 · 렌더엔 보인다)
            if head:
                p.insert_text((114, 48), head, fontsize=8)                        # 진짜 러닝헤드 (맨 바깥 줄)
            p.insert_text((100, gtop + 9), "a", fontsize=10)                       # 패널 기호 — 맨 바깥 줄 · 머리글 띠
            p.insert_text((273, gtop + 16), "100", fontsize=6)                     # 눈금 — 머리글 띠 · 그래픽과 같은 높이
            p.insert_text((300, gtop + 9), "b", fontsize=10)
            p.draw_rect(fitz.Rect(114, gtop + 10, 290, 250), color=(0, 0, 0), width=1.0)   # a 의 축 틀 (벡터)
            p.draw_rect(fitz.Rect(310, gtop, 500, 250), color=(0, 0, 0), width=1.0)        # b
            p.insert_text((110, 170), "Ionic conductivity", fontsize=7, rotate=90)  # 그래픽 왼쪽의 누운 축 제목
            _img(p, (114, 270, 290, 520)); _img(p, (310, 270, 500, 520))           # 아래 패널
            p.insert_textbox(fitz.Rect(40, 540, 296, 618), NCAP, fontsize=7)        # 캡션 = 왼쪽 단만
            p.insert_textbox(fitz.Rect(305, 540, 555, 760), PROSE * 2, fontsize=8)  # 오른쪽 단 본문

        lt = _crop(_doc("lu_top.pdf", _lu_top))
        dl = fitz.open(_doc("lu_top_probe.pdf", _lu_top)); pl = dl[0]; bl = page_blocks(pl)
        crt = tuple(merge_caption(bl, [x for x in bl if is_caption(x[4])][0])[0])
        lim_old = _up_limit(crt, bl, pl.rect, _figure_text(bl, [r for _k, r in graphics(pl)], pl.rect, up=True))
        dl.close()
        chk("재현 확인: 러닝헤드 없는 쪽에서 맨 바깥 줄 (패널 기호 · 눈금 '100') 이 머리글로 남는다 — 첫 바퀴 경계 y ≈ 66 (lu2024 f2 의 68 꼴)",
            60 < lim_old < 70)
        chk("★결함 A: 그래픽 합이 닿은 머리글 띠 블록은 그림 안 글 — 크롭 위 끝 ≤ 50 (패널 기호 · 맨 윗줄 포함 · 고치기 전 ≈ 68)",
            lt is not None and lt[1] <= 50)
        chk("★결함 B: 그림이 캡션 단보다 안쪽이면 그 쪽은 그림에 맞춘다 — 크롭 x0 ≈ 94 (그래픽 114 · 누운 축 제목 104 · 기호 100 · "
            "고치기 전 34 = 빈 여백 + 쪽 세로줄 x 36)",
            lt is not None and 88 < lt[0] <= 100 and lt[2] > 495)
        lh = _crop(_doc("lu_top_head.pdf", lambda p: _lu_top(p, head="Nature | Vol 627 | 7 March 2024", gtop=58)))
        chk("⛔음성 A: 그림이 **아래에서** 시작하는 진짜 러닝헤드 (y 41–50 · 그래픽 58 부터) 는 그대로 경계 — 크롭에 안 든다 (y0 ≥ 50)",
            lh is not None and lh[1] >= 50)
        lr = _crop(_doc("lu_longrh.pdf", lambda p: (
            p.insert_text((40, 48), "Article | Electro-chemo-mechanics of lithium in solid state batteries", fontsize=8),
            _img(p, (52, 44, 290, 300)),                       # 배치 사각형이 러닝헤드 높이까지 올라온 그림 (잘린 그림 꼴)
            p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7))))
        chk("⛔음성 A 산문 꼴: 낱말 8 개 이상 긴 머리글 줄 (긴 러닝헤드 · 본문 첫 줄) 은 그래픽 bbox 가 닿아도 경계 — 크롭에 안 든다 (y0 ≥ 49)",
            lr is not None and lr[1] >= 49)
        pf = _crop(_doc("lu_pageframe.pdf", lambda p: (
            p.draw_rect(fitz.Rect(0, 0, 595, 791), color=(0.6, 0.6, 0.6), width=0.5),   # 쪽만 한 틀 (그래픽 하나 · preprints.org 꼴)
            p.insert_text((280, 45), "3 of 34", fontsize=8),                          # 쪽 번호 — 머리글 띠
            _img(p, (101, 75, 494, 300)),
            p.insert_textbox(fitz.Rect(40, 320, 555, 360), NCAP, fontsize=7))))
        chk("⛔음성 A 쪽만 한 그래픽: 쪽 틀 · 배경 (alharbi2026 preprints.org 실측 0–595 × 0–842) 이 띠에 닿는 건 닿음이 아니다 — "
            "쪽 번호 '3 of 34' 는 그대로 경계 (y0 ≥ 46)", pf is not None and pf[1] >= 46)
        near = _crop(_doc("lu_near.pdf", lambda p: (_img(p, (48, 60, 290, 300)),
                                                     p.insert_textbox(fitz.Rect(40, 320, 290, 380), NCAP, fontsize=7))))
        chk("⛔음성 B: 그림이 캡션 단 가장자리 TIGHT_GAP (12 pt) 안이면 종전 그대로 (x0 = 캡션 x0 − 6 = 34) — 크롭이 출렁이지 않게",
            near is not None and abs(near[0] - 34) < 0.5)
        mid = _crop(_doc("lu_mid.pdf", lambda p: (_img(p, (150, 60, 400, 300)),
                                                   p.insert_textbox(fitz.Rect(40, 320, 555, 360), NCAP, fontsize=7))))
        chk("★결함 B 양쪽: 쪽 폭 캡션 아래 가운데 그림 (x 150–400) 은 양쪽 다 그림에 맞춘다 — 크롭 x 144–406 (종전 34–561)",
            mid is not None and abs(mid[0] - 144) < 0.5 and abs(mid[2] - 406) < 0.5)
        dt = fitz.open(); tpg = dt.new_page(width=595, height=791)
        tpg.insert_image(fitz.Rect(150, 60, 400, 300), pixmap=_pix(), keep_proportion=False)
        tpg.insert_textbox(fitz.Rect(40, 320, 555, 360), "Table 3. A synthetic table caption over a narrow grid.", fontsize=8)
        tb = page_blocks(tpg)
        tcap = tuple(merge_caption(tb, [x for x in tb if is_caption(x[4])][0])[0])
        _GCACHE.clear()
        r_t = _side_rect(tpg, tcap, tb, up=True)[0]                 # 표 경로 (tight 꺼짐 · 기본값)
        r_f = _side_rect(tpg, tcap, tb, up=True, tight=True)[0]
        dt.close()
        chk("⛔음성 B 표: tight 를 안 켠 길 (표 · 기본값) 은 종전처럼 캡션 단 폭을 품는다 — 표 글 칸이 잘리지 않게",
            r_t is not None and r_f is not None and r_t.x0 < 40 and r_f.x0 > 140)
        # tight 를 inbox 43 편에 돌려 옛 크롭에서 빠진 띠를 픽셀로 대조했더니 5 곳에서 그림 조각이 잘렸다 (`_tight_extent`)
        def _box(p, stray=False, long_=False):
            # becker2026 SI Fig. S9 꼴: 상자 그림 (그래픽) 둘레의 축 틀 · 오른쪽 눈금이 가는 선뿐 · 캡션은 쪽 폭
            _img(p, (200, 120, 250, 280)); _img(p, (330, 140, 390, 290))
            xb = 580 if long_ else 420                                              # long_: 아래 축 선이 캡션 단 끝 (555) 너머까지
            for a_, b_ in (((180, 95), (420, 95)), ((180, 300), (xb, 300)), ((180, 95), (180, 300)), ((420, 95), (420, 300))):
                p.draw_line(a_, b_, color=(0, 0, 0), width=0.6)                     # 축 틀 (가는 선 넷)
            for yy in (120, 160, 200, 240, 280):
                p.draw_line((415, yy), (420, yy), color=(0, 0, 0), width=0.6)       # 오른쪽 눈금 (틀에 붙은 짧은 선)
            for yy, t in ((100, "6"), (200, "3"), (298, "0")):
                p.insert_text((168, yy), t, fontsize=7)                            # 왼쪽 눈금 글
            if stray:
                p.draw_line((60, 90), (60, 310), color=(0, 0, 0), width=0.6)        # 그림에 안 붙은 세로줄 (캡션 단 안)
            p.insert_textbox(fitz.Rect(40, 320, 555, 380), "Figure S9. Aspect ratio (height / width) of the Li grains plated "
                             "on each interlayer, measured on cross-sections after the first plating step; boxes show the "
                             "quartiles and whiskers 1.5 IQR.", fontsize=8)
        bx = _crop(_doc("lu_box.pdf", _box), "fS9")
        chk("★tight 가는 선 (becker2026 SI Fig. S9 꼴): 그래픽 밖의 축 틀 · 오른쪽 눈금 (가는 선) 은 크롭 안 — x1 ≥ 425 (틀 420 + 6) · "
            "왼쪽은 그래도 줄인다 (x0 ≈ 162 · 종전 34)", bx is not None and bx[2] >= 425 and 150 < bx[0] < 170)
        bs = _crop(_doc("lu_box_stray.pdf", lambda p: _box(p, stray=True)), "fS9")
        chk("⛔음성 tight 가는 선: 그림에 안 닿는 세로줄 (x 60 · 캡션 단 안) 은 안 넣는다 — x0 는 그대로 ≈ 162",
            bs is not None and 150 < bs[0] < 170)
        bl_ = _crop(_doc("lu_box_long.pdf", lambda p: _box(p, long_=True)), "fS9")
        chk("⛔음성 tight 가는 선 자르기: 캡션 단 끝 너머까지 뻗은 축 선 (x 180–580) 은 버리지 않고 단 끝에서 잘라 넣는다 — "
            "그 쪽은 안 줄인다 (x1 = 캡션 블록 끝 541 + 6 = 종전 · 버리면 426 이라 420–541 토막이 잘린다)", bl_ is not None and bl_[2] > 540)
        _GCACHE.clear()
        dtt = fitz.open(); pg_t = dtt.new_page(width=595, height=791)          # 빈 쪽 (가는 선 없음)
        rot_p = (127.0, 120.0, 134.0, 260.0, "Coulombic efficiency", 0, 0)     # 세로 범위 (200–306) 에 43 % 만 걸친 누운 축 제목
        far = (90.0, 100.0, 120.0, 190.0, "Voltage", 0, 0)                      # 세로 범위 밖
        prs = (60.0, 230.0, 140.0, 290.0, PROSE, 0, 0)                           # 산문 꼴 (경계) — 걸쳐도 안 넣는다
        et = _tight_extent(pg_t, fitz.Rect(150, 206, 400, 300), [rot_p, far, prs], pg_t.rect, set(), 40, 555, 200, 306)
        dtt.close(); _GCACHE.clear()
        chk("★tight 반만 든 그림 안 글 (wang2020 Fig. 2 꼴 'Coulombic efficiency' · 크롭 안 49 %) 은 가로 범위에 넣는다 · "
            "⛔ 세로 범위 밖 글 · 산문 꼴은 안 넣는다", abs(et.x0 - 127) < 0.01 and abs(et.x1 - 400) < 0.01)
        dn = _crop(_doc("lu_bottom.pdf", lambda p: (p.insert_textbox(fitz.Rect(40, 60, 555, 90), "Figure S3. A caption above "
                                                                     "its figure that runs to the bottom margin.", fontsize=8),
                                                    _img(p, (52, 100, 540, 760)),
                                                    p.insert_text((200, 748), "10 um", fontsize=7))), "fS3")
        # ⚠ '10 um' 은 캡션 단 (x 40–280) 안에 둔다 — 단 밖 (x 480) 이면 `_down_bound` 가 애초에 경계로 안 봐서
        #   아래 띠 판정을 꺼도 초록이었다 (깨기 '아래 띠 끔' 이 살아남아 찾았다 · 헛것을 재던 시험).
        chk("★결함 A 아래 띠 (캡션이 그림 위 · SI 꼴): 그래픽이 닿은 꼬리글 띠의 스케일 표기 '10 um' 은 그림 안 글 — 크롭 아래 끝 > 755",
            dn is not None and dn[3] > 755)
        pn = _crop(_doc("lu_pageno.pdf", lambda p: (p.insert_textbox(fitz.Rect(40, 60, 555, 90), "Figure S4. A caption above "
                                                                     "its figure that ends above the page number.", fontsize=8),
                                                    _img(p, (52, 100, 540, 740)),
                                                    p.insert_text((290, 762), "12", fontsize=8))), "fS4")
        chk("⛔음성 A 아래 띠: 그림이 그 위에서 끝나는 쪽 번호 ('12' · y 755–763) 는 그대로 경계 — 크롭 아래 끝 < 755",
            pn is not None and pn[3] < 755)
        # 순수 함수 — 글 꼴 · 누운 축 제목 · 표 영역
        chk("_wordy: 스케일 막대 줄 0 · 본문 문장 > 0.5", _wordy("0.3 µm 0.5 µm 1 µm 1 µm") == 0.0
            and _wordy("Interlayers were free of large pores or delamination after cycling") > 0.5)
        pr8 = fitz.Rect(0, 0, 595, 791)
        rot = (75.0, 176.0, 83.0, 391.0, "). b r a ( y ti s n e t n I ). b r a ( y ti s n e t n I", 0, 0)
        chk("★누운 축 제목 (글자마다 갈린 'Intensity (arb.)' · ko2025 p5 Fig. 2 실측 좌표) 은 그림 안 글",
            tuple(rot[:4]) in _figure_text([rot], [fitz.Rect(92, 58, 540, 396)], pr8))
        chk("⛔음성: 옆 30 pt 안에 그래픽이 없으면 누운 줄이어도 경계 (쪽 여백의 세로 내려받기 표기 등)",
            not _figure_text([rot], [fitz.Rect(200, 58, 540, 396)], pr8))
        cap4 = (85.0, 357.8, 527.1, 388.7, "Fig. S4. Simulation domain for the simulations with polycrystal SE "
                "separators. (a) Spatial distribution of the electrolyte", 0, 0)
        tail4 = (85.0, 379.7, 527.0, 400.7, "g = 0.067), and (d) high-conductivity SE (κel", 1, 0)   # chatterjee2025 SI p10 실측
        g4 = [fitz.Rect(-49.9, 96.3, 293.5, 389.4)]
        chk("⛔음성: 캡션 바로 밑 꼬리 조각 (위 · 아래첨자에서 갈린 '…(κel') 은 숫자 · 기호뿐이어도 경계 (캡션 영역 안)",
            tuple(tail4[:4]) in _figure_text([tail4], g4, pr8) and not _figure_text([cap4, tail4], g4, pr8))
        para = (60.0, 200.0, 540.0, 240.0, PROSE, 0, 0)
        chk("⛔음성: 음영 상자 위의 본문 문단 (그래픽과 겹침) 은 낱말 꼴이라 경계 — 소속 · 제목 · 본문을 그림 안 글로 안 뺀다",
            not _figure_text([para], [fitz.Rect(50, 190, 550, 250)], pr8))
        row = (60.0, 180.0, 500.0, 187.0, TICKS, 0, 0)
        chk("⛔음성: 표 검출 영역 안의 숫자 줄은 그래픽 (음영 행) 과 겹쳐도 경계 — 표가 그림 크롭에 딸려 들지 않게",
            tuple(row[:4]) in _figure_text([row], [fitz.Rect(52, 175, 540, 190)], pr8)
            and not _figure_text([row], [fitz.Rect(52, 175, 540, 190)], pr8, tables=[(55, 170, 520, 200)]))
        buf = _io.StringIO()
        with _cl.redirect_stdout(buf):
            globals()["why"]("lu_test", [_doc("lu_why.pdf", _lu)], key="f2")   # selftest 안의 루프 변수 why 가 함수를 가린다
        wv = buf.getvalue()
        chk("★--why --why_key f2: 경계 블록 · 그림 안 글 · 넓힘 · 최종 크롭 · 앞뒤 블록을 찍는다 (WSL 에서 lu2024 를 볼 길)",
            "위 경계 y=" in wv and "그림 안 글" in wv and "넓힘 x" in wv and "최종 (extract 와 같은 길)" in wv
            and "[그림안]" in wv and wv.count("  p1 f2 ") == 1)

    # ── 출처 색인 덮어쓰기 가드 (2026-11-29 · sparse-checkout 사고) ───────────────────
    import contextlib, io
    with tempfile.TemporaryDirectory() as td:
        sroot = Path(td)
        for i in range(30):
            dd = sroot / f"slug{i:02d}"
            dd.mkdir()
            (dd / "figures.json").write_text(json.dumps({"slug": dd.name, "sources": [f"p{i}.pdf"], "figures": []}),
                                             encoding="utf-8")
        keep_root, OUT_ROOT = OUT_ROOT, sroot
        saved_env = os.environ.pop("LITDB_FORCE_SOURCES", None)
        try:
            src = sroot / "_sources.json"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                r1 = _write_sources_index()
            chk("양성: 처음 쓰기 → 30 편", r1 is True and len(json.loads(src.read_text(encoding="utf-8"))) == 30)
            shutil.rmtree(sroot / "slug00")
            with contextlib.redirect_stdout(buf):
                r2 = _write_sources_index()
            chk("양성: 한 편 지운 정상 정리는 쓴다 (29 편)", r2 is True and len(json.loads(src.read_text(encoding="utf-8"))) == 29)
            for i in range(1, 26):
                shutil.rmtree(sroot / f"slug{i:02d}")
            before = src.read_text(encoding="utf-8")
            ebuf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(ebuf):
                r3 = _write_sources_index()
            chk("⛔음성: 29 편 중 25 편이 디스크에서 사라짐 (일부만 보이는 폴더) → 쓰지 않는다 · 파일 그대로 · 이유를 알린다",
                r3 is False and src.read_text(encoding="utf-8") == before and "쓰지 않았다" in ebuf.getvalue())
            os.environ["LITDB_FORCE_SOURCES"] = "1"
            with contextlib.redirect_stdout(buf):
                r4 = _write_sources_index()
            chk("양성: LITDB_FORCE_SOURCES=1 이면 줄여서 쓴다 (4 편)", r4 is True and len(json.loads(src.read_text(encoding="utf-8"))) == 4)
            os.environ.pop("LITDB_FORCE_SOURCES", None)
            src.write_text("{깨진", encoding="utf-8")
            with contextlib.redirect_stdout(buf):
                r5 = _write_sources_index()
            chk("양성: 깨진 옛 색인은 지킬 것이 없다 → 새로 쓴다", r5 is True and len(json.loads(src.read_text(encoding="utf-8"))) == 4)
        finally:
            OUT_ROOT = keep_root
            if saved_env is not None:
                os.environ["LITDB_FORCE_SOURCES"] = saved_env
            else:
                os.environ.pop("LITDB_FORCE_SOURCES", None)


    # ── --why_gaps (2026-12-02) — 빠진 그림 묶음 진단 · 읽기만 ───────────────────────────────────
    #   갈래 어휘 · digest 언급 셈 · audit_one (--audit 과 같은 판정) · 합성 PDF 로 (a) 캡션은 있는데 그래픽 없는 쪽 · (b) 본문 줄 꼴 캡션 ·
    #   (c) 공백 없는 논문 · (d) PDF 못 찾음 · (e) digest 가 그 번호를 안 다룸 · (f) 지금은 잘린다 · (g) 블록 가운데 캡션 줄 ·
    #   (h) 그림 0 개 + digest 'Table 1' · 글 층 없는 PDF · 전후 해시 (읽기만) · 보고 파일 거부 가드 · CLI 결속 (--slug 가 자동 탐색으로 안 샌다)
    gv_seen = set()
    for txt, want in (("Figure 5", "no_separator"), ("Figs. 2–4 show the impedance of the cells", "plural_range"),
                      ("Table S1, Supporting Information summarizes the energies", "comma_ref"),
                      ("Figure 3 shows the trajectory of Li ions in the cell", "lowercase_rest"),
                      ("Figure 3 We present the data for all of the cells", "verb_rest"), ("Fig. 5.", "too_short"),
                      ("Figure: S-II. List of parameters used in the model", "roman_label"),
                      ("The Figure 3 shows the data", "no_head"), ("Fig. 1. Schematic of the workflow", "caption")):
        v_, b_ = _caption_verdict(txt)
        gv_seen.add(b_)
        chk(f"갈래 {want}: {txt[:36]!r}", b_ == want and ((v_ is not None) == (want == "caption")))
    chk("갈래 어휘: 떨군 갈래는 다 CAPTION_BRANCHES 열쇠 (보고 파일에서 묶는 이름이 갈리지 않는다)",
        gv_seen - {"caption", "no_head"} == set(CAPTION_BRANCHES))
    dm = digest_mentions("Fig 5 와 그림 5 · Figs. 3 and 5 · Supplementary Fig. 4 · Fig. S4 · 표 S2 참고")
    chk("digest 언급: 'Fig 5' · '그림 5' · 'Figs. 3 and 5' → f5 3 · 'Supplementary Fig. 4' · 'Fig. S4' → fS4 2 · '표 S2' → tS2",
        dm["f5"] == 3 and dm["f3"] == 1 and dm["fS4"] == 2 and dm["tS2"] == 1)
    chk("⛔음성: 낱말 가운데 '목표 3' · '지표 2' · '그림자 4' 는 참조가 아니다 (ascend_horizon '목표 3' 실측)",
        not digest_mentions("목표 3 · 지표 2 · 그림자 4 · 대표 5"))
    with tempfile.TemporaryDirectory() as td:
        sd = Path(td) / "au"
        sd.mkdir()
        figs_ = [{"key": k, "kind": "figure", "label": lb, "file": f"fig_{lb}.png", "w": 10, "h": 10}
                 for k, lb in (("f1", "1"), ("f2", "2"), ("f4", "4"), ("fS1", "S1"), ("fS3", "S3"))]
        (sd / "fig_1.png").write_bytes(b"\x89PNG-same")
        (sd / "fig_2.png").write_bytes(b"\x89PNG-same")
        (sd / "figures.json").write_text(json.dumps({"slug": "au", "figures": figs_}), encoding="utf-8")
        a1, a0 = audit_one({"slug": "au", "figures": figs_}, sd), audit_one({"slug": "au", "figures": figs_}, sd, files=False)
        chk("audit_one: 번호 구멍 키 f3 · fS2 · 깃발은 --audit 그대로 ('번호 구멍 3,S2' · 중복 크롭)",
            a1["gap_keys"] == ["f3", "fS2"] and "번호 구멍 3,S2" in a1["flags"] and any("중복 크롭" in f for f in a1["flags"]))
        chk("audit_one files=False: PNG 를 안 읽는다 — 중복 크롭 깃발만 빠지고 번호 구멍은 같다",
            a0["gap_keys"] == a1["gap_keys"] and not any("중복 크롭" in f for f in a0["flags"]))
        chk("audit_one: 그림 0 개 → zero", audit_one({"slug": "z", "figures": []}, sd, files=False)["zero"] is True
            and audit_one({"slug": "au", "figures": figs_}, sd, files=False)["zero"] is False)
        keep_root, OUT_ROOT = OUT_ROOT, Path(td)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                audit()
            chk("★호출부: --audit 이 audit_one 의 깃발을 찍는다 ('번호 구멍 3,S2' · 중복 크롭)",
                "번호 구멍 3,S2" in buf.getvalue() and "중복 크롭 1장" in buf.getvalue())
        finally:
            OUT_ROOT = keep_root
    with tempfile.TemporaryDirectory() as td:
        T = Path(td)
        froot, pap, box, rep = T / "figures", T / "papers", T / "inbox", T / "rep"
        for d_ in (froot, pap, box, rep):
            d_.mkdir()

        def _wpdf(name, pages):
            dd_ = fitz.open()
            for build in pages:
                build(dd_.new_page(width=595, height=791))
            dd_.save(str(box / name))
            dd_.close()

        def _gimg(p, r):
            p.insert_image(fitz.Rect(*r), pixmap=_pix(), keep_proportion=False)

        def _gtb(p, r, t):
            p.insert_textbox(fitz.Rect(*r), t, fontsize=9)

        def _gfig(n):
            return lambda p: (_gimg(p, (60, 60, 540, 320)),
                              _gtb(p, (60, 326, 540, 360), f"Fig. {n}. Synthetic figure number {n} of the test paper."))
        GPROSE = "The synthetic paper reports measured data for all cells and compares them in detail here. " * 3
        _wpdf("gpa_main.pdf", [_gfig(1), lambda p: (_gtb(p, (60, 300, 540, 340), "Fig. 2. Second figure caption with no "
                                                     "drawing anywhere on this page of the paper."),
                                                     _gtb(p, (60, 400, 540, 470), GPROSE)), _gfig(3)])
        _wpdf("gpb_main.pdf", [_gfig(1), lambda p: (_gimg(p, (60, 60, 540, 320)),
                                                     _gtb(p, (60, 326, 540, 360), "Figure 2 shows the measured voltage "
                                                          "profile of the synthetic cell in detail.")), _gfig(3)])
        _wpdf("gpf_main.pdf", [_gfig(1), _gfig(2), _gfig(3)])
        _wpdf("gpg_main.pdf", [_gfig(1), lambda p: (_gimg(p, (60, 60, 540, 320)),
                                                     _gtb(p, (60, 326, 540, 372), "a   b   c\nFig. 2. Mid-block caption of "
                                                          "the synthetic figure after a label line.")), _gfig(3)])
        # ② 막이 (2026-12-02): 본문 꼴 앞 줄이 문장 중간에서 끊긴 가운데 'Fig. 2.' 줄은 안 나눈다 → caption_mid_block · 갈래 prose_wrap
        _wpdf("gpm_main.pdf", [_gfig(1), lambda p: (_gimg(p, (60, 60, 540, 320)),
                                                     _gtb(p, (60, 326, 540, 372), "The synthetic paper reports the measured "
                                                          "voltage data that are shown in\nFig. 2. Mid-block line after a prose "
                                                          "line that ends without a period.")), _gfig(3)])
        _wpdf("gpy_main.pdf", [lambda p: None])
        _wpdf("gph_main.pdf", [_gfig(1), lambda p: (_gimg(p, (60, 60, 540, 320)), p.insert_text((60, 336), "Figure 2", fontsize=9),
                                                     _gtb(p, (60, 356, 540, 390), "Schematic of the synthetic cell stack with all "
                                                          "of its layers.")), _gfig(3)])
        _wpdf("gpr_main.pdf", [_gfig(1), lambda p: p.insert_text((300, 700), "Fig. 2. Rotated caption of a sideways figure "
                                                                 "on a landscape page.", fontsize=9, rotate=90), _gfig(3)])
        (T / "pdf_map.tsv").write_text("".join(f"{s_}\t{s_.split('_')[0]}_main\n" for s_ in
                                               ("gpa_nogfx", "gpb_bodycap", "gpf_now", "gpg_mid", "gpm_mid", "gpy_blank", "gpr_rot",
                                                "gph_label")),
                                       encoding="utf-8")

        def _gjson(slug_, labs):
            (froot / slug_).mkdir()
            (froot / slug_ / "figures.json").write_text(json.dumps({"slug": slug_, "figures": [
                {"key": f"f{lb}", "kind": "figure", "label": lb, "file": f"fig_{lb}.png", "w": 10, "h": 10} for lb in labs]}),
                encoding="utf-8")
        for slug_, labs, men_ in (("gpa_nogfx", ["1", "3"], "Fig. 2 와 그림 2 를 본다."), ("gpb_bodycap", ["1", "3"], "Fig. 2 참고."),
                                  ("gpc_clean", ["1", "2"], "Fig. 2 참고."), ("gpd_nopdf", ["1", "3"], "Fig. 2 · Fig. 2b."),
                                  ("gpe_nomention", ["1", "3"], "Fig. 1 만 본다."), ("gpf_now", ["1", "3"], "Fig. 2 참고."),
                                  ("gpg_mid", ["1", "3"], "Fig. 2 참고."), ("gpm_mid", ["1", "3"], "Fig. 2 참고."),
                                  ("gpz_zero", [], "Table 1 · Table 1 의 값."),
                                  ("gpr_rot", ["1", "3"], "그림 2 참고."), ("gph_label", ["1", "3"], "Fig. 2 참고."),
                                  ("gpy_blank", [], "")):
            _gjson(slug_, labs)
            (pap / f"{slug_}.md").write_text(f"# {slug_} synthetic\n\n{men_}\n", encoding="utf-8")

        def _ghash():
            return {str(q.relative_to(T)): hashlib.sha1(q.read_bytes()).hexdigest()
                    for q in sorted(T.rglob("*")) if q.is_file() and rep not in q.parents}
        keep = (OUT_ROOT, PAPERS, PDF_MAP)
        OUT_ROOT, PAPERS, PDF_MAP = froot, pap, T / "pdf_map.tsv"
        try:
            h0 = _ghash()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = why_gaps(box, out_path=rep / "r.json", dpi=72, maxpx=0)
            h1 = _ghash()
            rj = json.loads((rep / "r.json").read_text(encoding="utf-8"))
            P = {p_["slug"]: p_ for p_ in rj["papers"]}
            K = {(s_, x["key"]): x for s_, p_ in P.items() for x in p_["keys"]}
            chk("★읽기만: why_gaps 전후로 그림 폴더 · figures.json · digest · PDF · pdf_map 해시가 같다 · 새 파일은 보고 파일 하나",
                rc == 0 and h0 == h1 and sorted(q.name for q in rep.iterdir()) == ["r.json"])
            ka = K.get(("gpa_nogfx", "f2"), {})
            ca = (ka.get("captions") or [{}])[0]
            chk("★(a) 캡션은 있는데 그 쪽에 그래픽이 없다 → crop_no_graphics · 쪽 · 위 경계 = 쪽 끝 · 아래 경계 = 산문 · 쪽 그래픽 0",
                ka.get("cause") == "crop_no_graphics" and ca.get("page") == 2 and ca.get("graphics_on_page") == 0
                and (ca.get("up") or {}).get("limit_kind") == "page_edge" and (ca.get("down") or {}).get("limit_kind") == "prose"
                and ka.get("digest_mentions") == 2 and "그래픽 없음" in " ".join(ka.get("skipped") or []))
            kb = K.get(("gpb_bodycap", "f2"), {})
            cb = (kb.get("candidates") or [{}])[0]
            chk("★(b) 본문 줄처럼 쓴 캡션 → caption_rejected · 갈래 lowercase_rest · 후보 줄 (쪽 2 · 블록 머리 · 글)",
                kb.get("cause") == "caption_rejected" and kb.get("branch") == "lowercase_rest" and cb.get("page") == 2
                and cb.get("line") == 0 and cb.get("cand") == "head_rejected" and cb.get("text", "").startswith("Figure 2 shows"))
            chk("(c) 공백 없는 논문은 대상이 아니다 · ⛔음성 (e) digest 가 빠진 번호를 안 다루면 빼고 '뺀 논문' 에 적는다",
                "gpc_clean" not in P and "gpe_nomention" not in P
                and [x["slug"] for x in rj["excluded"]["no_digest_mention"]] == ["gpe_nomention"])
            kd = K.get(("gpd_nopdf", "f2"), {})
            chk("★(d) PDF 를 못 찾으면 '못 찾음' 으로 적는다 (조용히 안 뺀다) · pdf_found 거짓 · digest 언급 2",
                kd.get("cause") == "pdf_not_found" and kd.get("pdf_found") is False and kd.get("digest_mentions") == 2)
            kf = K.get(("gpf_now", "f2"), {})
            chk("(f) 지금 추출기로는 잘린다 → found_now (쪽 2 · 크롭 좌표)",
                kf.get("cause") == "found_now" and (kf.get("now") or {}).get("page") == 2)
            kg = K.get(("gpg_mid", "f2"), {})
            chk("★(g) 블록 가운데 캡션 줄 (라벨 줄 뒤 'Fig. 2.') → 2026-12-02 부터 그 줄에서 나눠 잘린다 → found_now (쪽 2 · 캡션 'Fig. 2.' 부터)",
                kg.get("cause") == "found_now" and (kg.get("now") or {}).get("page") == 2
                and (kg.get("now") or {}).get("caption", "").startswith("Fig. 2. Mid-block"))
            km = K.get(("gpm_mid", "f2"), {})
            cm = (km.get("candidates") or [{}])[0]
            chk("★(g2) 막이에 걸린 가운데 줄 (본문 꼴 앞 줄 'shown in' 뒤 'Fig. 2.') → caption_mid_block · 갈래 prose_wrap (둘째 줄 · 그 줄 글)",
                km.get("cause") == "caption_mid_block" and km.get("branch") == "prose_wrap" and cm.get("cand") == "mid_caption"
                and cm.get("line") == 1 and cm.get("branch") == "prose_wrap" and cm.get("text", "").startswith("Fig. 2.")
                and "prose_wrap" in rj.get("mid_guards", {}))
            kz, ky = K.get(("gpz_zero", "t1"), {}), K.get(("gpy_blank", "*"), {})
            chk("(h) 그림 0 개 논문은 따로 넣는다 — digest 의 'Table 1' → t1 (PDF 없음) · 번호도 글도 없으면 '*' · 글 층 없음",
                P.get("gpz_zero", {}).get("zero_figures") is True and kz.get("cause") == "pdf_not_found"
                and ky.get("cause") == "no_text_layer")
            kh = K.get(("gph_label", "f2"), {})
            ch_ = (kh.get("candidates") or [{}])[0]
            chk("(j) 번호만 있는 블록 'Figure 2' (캡션 글은 다음 블록 · extract 는 흔적 없이 놓친다) → caption_rejected · 갈래 no_separator",
                kh.get("cause") == "caption_rejected" and kh.get("branch") == "no_separator" and ch_.get("text") == "Figure 2")
            kr_ = K.get(("gpr_rot", "f2"), {})
            chk("(i) 누운 캡션 (90° · 세로로 긴 띠) 이 떨어졌으면 → crop_rotated (사유 글 '그래픽 없음' 보다 회전이 뿌리)",
                kr_.get("cause") == "crop_rotated" and (kr_.get("captions") or [{}])[0].get("rotated_deg") == 90
                and "그래픽 없음" in " ".join(kr_.get("skipped") or []))
            chk("어휘: 모든 원인은 GAP_CAUSES · caption_rejected 의 갈래는 CAPTION_BRANCHES · caption_mid_block 의 갈래는 MID_GUARDS",
                all(x.get("cause") in GAP_CAUSES for x in K.values())
                and all(x.get("branch") in CAPTION_BRANCHES for x in K.values() if x.get("cause") == "caption_rejected")
                and all(x.get("branch") in MID_GUARDS for x in K.values() if x.get("cause") == "caption_mid_block"))
            scr = buf.getvalue()
            exl = [ln.split()[0] for ln in scr.split("=== 원인마다 예")[-1].splitlines()[1:] if ln.startswith("  ")]
            chk("화면: 논문마다 진행 줄 하나 · 원인별 개수 · 예는 원인마다 2 줄 이하 · 깊이 볼 명령 (why_cmd) · 후보 목록은 파일에만",
                "=== 원인별" in scr and sum(1 for ln in scr.splitlines() if ln.startswith("[")) == len(P) == 10
                and exl and max(Counter(exl).values()) <= 2 and "--why_key" not in scr and "head_rejected" not in scr
                and all((x.get("why_cmd") or "").count("--why_key") == (x["key"] != "*") and " --why " in x["why_cmd"]
                        for x in K.values() if x.get("cause") != "pdf_not_found"))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_c = why_gaps(box, only="gpc", out_path=rep / "c.json", dpi=72, maxpx=0)
            chk("(c) --only 로 공백 없는 논문만 고르면 빈 보고 (papers 0 · keys 0)",
                rc_c == 0 and json.loads((rep / "c.json").read_text(encoding="utf-8"))["summary"]["keys"] == 0)
            fj = froot / "gpa_nogfx" / "figures.json"
            before = fj.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()):
                g1 = why_gaps(box, out_path=fj, dpi=72, maxpx=0)
                g2 = why_gaps(box, out_path=pap / "x.json", dpi=72, maxpx=0)
            chk("⛔음성: 보고 파일이 그림 폴더 (figures.json 자리) · digest 폴더 안이면 거부 (2) · 그 파일은 그대로 · 새 파일 없음",
                g1 == 2 and g2 == 2 and fj.read_bytes() == before and not (pap / "x.json").exists())
            argv_keep = sys.argv
            sys.argv = ["extract_figures.py", "--why_gaps", "--slug", "gpa_nogfx", "--inbox_dir", str(box),
                        "--why_out", str(rep / "cli.json"), "--dpi", "72", "--maxpx", "0"]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_m = main()
            except SystemExit as e:            # 다른 길로 새면 (예: --slug 자동 PDF 탐색) 여기서 빨간불로 남긴다 (selftest 가 죽지 않게)
                rc_m = f"SystemExit {e}"
            finally:
                sys.argv = argv_keep
            cj = json.loads((rep / "cli.json").read_text(encoding="utf-8")) if (rep / "cli.json").exists() else {}
            chk("★호출부: CLI --why_gaps --slug 은 그 한 편만 (자동 PDF 탐색 · 추출 길로 안 샌다)",
                rc_m == 0 and [p_["slug"] for p_ in cj.get("papers", [])] == ["gpa_nogfx"] and _ghash() == h0)
        finally:
            OUT_ROOT, PAPERS, PDF_MAP = keep

    # ── 원본 대조 (2026-12-08) — pdf_facts · pdf_mismatch · --why_pages · --pdf_roots · --fill_gaps 거르기 ──────────────────────────
    #   (X) 다른 문서 (그림 7–9) 가 붙은 편 → pdf_mismatch · relink 후보가 원본 (4/4) · 숨김 폴더 · 같은 sha 사본은 후보 아님 ·
    #   ⛔(N) 원본이 붙은 편은 no_text 그대로 · ⛔(Q) 손 크롭은 저장 행에서 뺀다 (자동 1 개 < 3 → 의심 아님) ·
    #   (S) 본문=SI 같은 파일 (링크) → SI 키는 found_now 보다 pdf_mismatch · ⛔ 본문은 비율이 맞아 의심 아님 ·
    #   (R) --why_pages: 실패 쪽 JPEG (빨간 캡션 표시) · ⛔ pdf_mismatch · no_text 는 안 그린다 · 그림 폴더 안이면 거부 ·
    #   (F) --fill_gaps: 의심 쪽 키는 pdf_mismatch 로 거른다 · ⛔ 맞는 편의 빠진 키는 그대로 더한다 (미리보기) · CLI 결속
    chk("_tilde: 홈 → '~' · /mnt/c/Users/<이름> → 'C:~' · 그 밖은 그대로",
        _tilde(Path.home() / "a" / "b.pdf") == "~/a/b.pdf" and _tilde("/mnt/c/Users/Bob/Desktop/x.pdf") == "C:~/Desktop/x.pdf"
        and _tilde("/data/x.pdf") == "/data/x.pdf")
    sc0 = _source_check([{"key": "f1"}, {"key": "f2"}, {"key": "f3"}], [{"key": "f1"}, {"key": "f2"}, {"key": "f3"}])
    chk("⛔음성 _source_check: 쪽 번호가 없는 행끼리는 '같은 쪽' 이 아니다 (None == None 함정) → same_page 0 · 의심",
        sc0["본문"]["same_key"] == 3 and sc0["본문"]["same_page"] == 0 and sc0["본문"]["suspect"] is True
        and sc0["SI"] == {"stored": 0, "same_key": 0, "same_page": 0, "suspect": False})
    with tempfile.TemporaryDirectory() as td:
        T = Path(td)
        froot, pap, box, rep, alt, pages = T / "figures", T / "papers", T / "inbox", T / "rep", T / "alt", T / "pages"
        for d_ in (froot, pap, box, rep, alt):
            d_.mkdir()

        def _xpdf(path, labels):
            dd_ = fitz.open()
            for lb in labels:
                p = dd_.new_page(width=595, height=791)
                if isinstance(lb, str):
                    p.insert_image(fitz.Rect(60, 60, 540, 320), pixmap=_pix(), keep_proportion=False)
                    p.insert_textbox(fitz.Rect(60, 326, 540, 360), f"Fig. {lb}. Synthetic figure number {lb} of the test paper.",
                                     fontsize=9)
                else:
                    lb(p)
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            dd_.save(str(path))
            dd_.close()
        XPROSE = "The synthetic paper reports measured data for all cells and compares them in detail here. " * 3
        _xpdf(box / "gx_main.pdf", ["7", "8", "9"])
        _xpdf(box / "gn_main.pdf", ["1", "2", "4", "5"])
        _xpdf(box / "gq_main.pdf", ["7", "8", "9"])
        _xpdf(box / "gs_main.pdf", ["1", "2", "4"])
        os.symlink("gs_main.pdf", box / "gs_main Sup).pdf")          # lab 링크 폴더 꼴 — SI 이름이 본문 파일을 가리킨다
        _xpdf(box / "gr_main.pdf", ["1", lambda p: (p.insert_textbox(fitz.Rect(60, 300, 540, 340), "Fig. 2. Second figure caption "
                                                                     "with no drawing anywhere on this page of the paper.", fontsize=9),
                                                    p.insert_textbox(fitz.Rect(60, 400, 540, 470), XPROSE, fontsize=9)), "3"])
        _xpdf(box / "gb_main.pdf", ["1", lambda p: (p.insert_image(fitz.Rect(60, 60, 540, 320), pixmap=_pix(), keep_proportion=False),
                                                    p.insert_textbox(fitz.Rect(60, 326, 540, 360), "Figure 2 shows the measured voltage "
                                                                     "profile of the synthetic cell in detail.", fontsize=9)), "3"])
        _xpdf(box / "gf_main.pdf", ["1", "2", "3", "4"])
        _xpdf(alt / "gx_main.pdf", ["1", "2", "4", "5"])              # 원본 (같은 이름 · 다른 폴더)
        _xpdf(alt / "sub" / "gx_main.pdf", ["6", "7"])                # 같은 이름 · 다른 문서
        _xpdf(alt / ".hid" / "gx_main.pdf", ["1", "2", "4", "5", "6"])   # 숨김 폴더 — 후보가 아니다
        (alt / "copy").mkdir()
        shutil.copyfile(box / "gx_main.pdf", alt / "copy" / "gx_main.pdf")   # 지금 쓰는 파일과 같은 sha — 후보가 아니다
        (alt / "broken").mkdir()
        os.symlink(str(T / "gone.pdf"), alt / "broken" / "gx_main.pdf")    # 못 읽는 후보 (깨진 링크) — 버리지 않고 오류로 남긴다
        (T / "pdf_map.tsv").write_text("".join(f"{s_}\t{s_.split('_')[0]}_main\n" for s_ in
                                               ("gx_mismatch", "gn_notext", "gq_manual", "gs_same", "gr_render", "gb_render",
                                                "gf_ok")), encoding="utf-8")

        def _xjson(slug_, rows, men_):
            (froot / slug_).mkdir()
            figs_ = []
            for k_, pg, src_, man in rows:
                lb = k_[1:]
                row = {"key": k_, "kind": "figure", "label": lb, "file": f"fig_{lb}.png", "page": pg, "src": src_,
                       "bbox": [60.0, 60.0, 540.0, 320.0], "w": 10, "h": 10}
                if man:
                    row["manual_crop"] = "hand crop (selftest)"
                figs_.append(row)
                (froot / slug_ / f"fig_{lb}.png").write_bytes(b"\x89PNG-" + slug_.encode() + lb.encode())
            (froot / slug_ / "figures.json").write_text(json.dumps({"slug": slug_, "figures": figs_}, ensure_ascii=False, indent=1),
                                                        encoding="utf-8")
            (pap / f"{slug_}.md").write_text(f"# {slug_} synthetic\n\n{men_}\n", encoding="utf-8")
        four = [("f1", 1), ("f2", 2), ("f4", 3), ("f5", 4)]
        _xjson("gx_mismatch", [(k_, p_, "gx_main.pdf", False) for k_, p_ in four], "Fig. 3 참고.")
        _xjson("gn_notext", [(k_, p_, "gn_main.pdf", False) for k_, p_ in four], "Fig. 3 참고.")
        _xjson("gq_manual", [(k_, p_, "gq_main.pdf", k_ != "f1") for k_, p_ in four], "Fig. 3 참고.")
        _xjson("gs_same", [("f1", 1, "gs_main.pdf", False), ("f2", 2, "gs_main.pdf", False), ("f4", 3, "gs_main.pdf", False),
                           ("fS1", 1, "gs_main Sup).pdf", False), ("fS3", 2, "gs_main Sup).pdf", False)], "Fig. 3 · Fig. S2 참고.")
        _xjson("gr_render", [("f1", 1, "gr_main.pdf", False), ("f3", 3, "gr_main.pdf", False)], "Fig. 2 참고.")
        _xjson("gb_render", [("f1", 1, "gb_main.pdf", False), ("f3", 3, "gb_main.pdf", False)], "Fig. 2 참고.")
        _xjson("gf_ok", [("f1", 1, "gf_main.pdf", False), ("f3", 3, "gf_main.pdf", False), ("f4", 4, "gf_main.pdf", False)],
               "Fig. 2 참고.")

        def _xhash():
            return {str(q.relative_to(T)): hashlib.sha1(q.read_bytes()).hexdigest()
                    for q in sorted(T.rglob("*")) if q.is_file() and rep not in q.parents and pages not in q.parents}
        keep = (OUT_ROOT, PAPERS, PDF_MAP)
        OUT_ROOT, PAPERS, PDF_MAP = froot, pap, T / "pdf_map.tsv"
        try:
            h0 = _xhash()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = why_gaps(box, out_path=rep / "r.json", dpi=72, maxpx=0, pages_dir=pages, roots=[alt, T / "nope"])
            rj = json.loads((rep / "r.json").read_text(encoding="utf-8")) if (rep / "r.json").exists() else {"papers": []}
            P = {p_["slug"]: p_ for p_ in rj["papers"]}
            K = {(s_, x["key"]): x for s_, p_ in P.items() for x in p_["keys"]}
            chk("★읽기만 (원본 대조 · 쪽 그림 · 후보 찾기를 켜도): 그림 폴더 · figures.json · digest · PDF · 후보 폴더 해시가 같다 · "
                "새 파일은 보고 파일 하나 + 쪽 그림 폴더",
                rc == 0 and _xhash() == h0 and sorted(q.name for q in rep.iterdir()) == ["r.json"])
            px_ = P.get("gx_mismatch", {})
            kx = K.get(("gx_mismatch", "f3"), {})
            chk("★(X) 다른 문서가 붙은 편 (저장 f1 f2 f4 f5 · 붙은 PDF 는 그림 7–9) → source_check 본문 4 중 같은 쪽 0 · 의심 · "
                "f3 = pdf_mismatch (no_text 가 아니다) · detail 에 저장 행 · 다시 잘림 수",
                (px_.get("source_check") or {}).get("본문") == {"stored": 4, "same_key": 0, "same_page": 0, "suspect": True}
                and kx.get("cause") == "pdf_mismatch" and "저장 행 4" in kx.get("detail", "")
                and "다시 잘림 0" in kx.get("detail", "") and (kx.get("mismatch") or {}).get("side") == "본문")
            rl = (px_.get("relink") or {}).get("본문") or []
            chk("★(X) --pdf_roots: 같은 이름 원본 (다른 폴더 · 4/4 · 확인 ✓ · 사유 name) 이 첫 후보 · 다른 문서 (0/4 · ✗) 는 뒤 · "
                "⛔ 확인 못 한 (✗) 후보 경로는 가린다 · 보고에 실제 경로 칸 (_path) 없음 · ⛔ 숨김 폴더 · 같은 sha 사본은 후보 아님",
                len(rl) == 3 and rl[0]["same_page"] == 4 and rl[0]["stored"] == 4 and rl[0]["confirmed"] is True
                and rl[0]["match"] == ["name"] and rl[0]["path"].endswith("alt/gx_main.pdf") and rl[1]["same_page"] == 0
                and rl[1]["confirmed"] is False and rl[1]["path"] == REDACTED
                and '"_path"' not in (rep / "r.json").read_text(encoding="utf-8"))
            chk("⛔(X) 못 읽는 후보 (깨진 링크) 는 조용히 버리지 않는다 — 맨 뒤에 오류 · sha 없음 · 대조 없음 (same_page None)",
                len(rl) == 3 and rl[2]["path"].endswith("alt/broken/gx_main.pdf") and rl[2]["sha16"] is None
                and "깨진 링크" in str(rl[2].get("error") or "") and rl[2]["same_page"] is None)
            ri = rj.get("pdf_roots_index") or [{}, {}]
            chk("★(X) 보고 pdf_roots_index: 뿌리마다 있음 · 훑은 PDF 수 (숨김 폴더 빼고 4 = 원본 · 다른 문서 · 사본 · 깨진 링크) · "
                "⛔ 없는 뿌리는 exists False · 0 (못 찾음 ≠ 없는 뿌리) · 화면에 '없는 뿌리'",
                len(ri) == 2 and ri[0].get("exists") is True and ri[0].get("pdfs") == 4 and str(ri[0].get("root")).endswith("alt")
                and ri[1].get("exists") is False and ri[1].get("pdfs") == 0 and str(ri[1].get("root")).endswith("nope")
                and isinstance(rj.get("pdf_roots_s"), float) and "--pdf_roots: 뿌리 2 · PDF 4 개" in buf.getvalue()
                and "없는 뿌리 1" in buf.getvalue())
            kn, kq = K.get(("gn_notext", "f3"), {}), K.get(("gq_manual", "f3"), {})
            chk("⛔(N) 원본이 붙은 편 (4 중 같은 쪽 4) 은 의심 아님 → f3 은 no_text 그대로 · relink 안 찾음",
                (P.get("gn_notext", {}).get("source_check") or {}).get("본문", {}).get("suspect") is False
                and kn.get("cause") == "no_text" and not P.get("gn_notext", {}).get("relink"))
            chk("⛔(Q) 손 크롭 (manual_crop) 은 저장 행에서 뺀다 — 자동 행 1 개 < 3 → 의심 아님 → f3 은 no_text",
                (P.get("gq_manual", {}).get("source_check") or {}).get("본문", {}).get("stored") == 1
                and kq.get("cause") == "no_text")
            ps_ = P.get("gs_same", {})
            fsm, fss = (ps_.get("pdf_facts") or {}).get("main") or [{}], (ps_.get("pdf_facts") or {}).get("si") or [{}]
            ks2, ks3 = K.get(("gs_same", "fS2"), {}), K.get(("gs_same", "f3"), {})
            chk("★(S) 본문=SI 같은 파일 (SI 이름이 본문 파일 링크) → pdf_same_file · 두 sha16 같음 · 의심 쪽 (SI) link 는 가림 · "
                "1 쪽 글 없음 · 본문 (의심 아님) 은 그대로 · fS2 는 그 파일에서 잘려도 (now p2 · 캡션 글 가림) found_now 가 아니라 pdf_mismatch",
                ps_.get("pdf_same_file") is True and fsm[0].get("sha16") and fsm[0].get("sha16") == fss[0].get("sha16")
                and fss[0].get("link") == REDACTED and fss[0].get("head") is None and fss[0].get("redacted") is True
                and fsm[0].get("link") is None and str(fsm[0].get("head") or "").startswith("Fig. 1.")
                and not fsm[0].get("redacted")
                and ks2.get("cause") == "pdf_mismatch" and (ks2.get("now") or {}).get("page") == 2
                and (ks2.get("now") or {}).get("caption") == REDACTED
                and (ks2.get("mismatch") or {}).get("same_file") is True and "같은 파일" in ks2.get("detail", ""))
            chk("⛔(S) 같은 파일이어도 본문은 비율이 맞으면 (3 중 같은 쪽 3) 의심 아님 → f3 은 no_text · SI 후보 찾기는 빈 목록",
                (ps_.get("source_check") or {}).get("본문", {}).get("suspect") is False and ks3.get("cause") == "no_text"
                and ps_.get("relink") == {"SI": []})
            fx_ = (px_.get("pdf_facts") or {}).get("main") or [{}]
            fn_ = (P.get("gn_notext", {}).get("pdf_facts") or {}).get("main") or [{}]
            chk("pdf_facts: 쪽 수 · %PDF 머리 · 'Fig' 낱말 수 (쪽마다 'Fig. 7.' + 'figure' = 2 · 3 쪽 6) · 크기 · 링크 아님 (붙은 다른 문서 "
                "gx_main) · ⛔ 의심 쪽이라 1 쪽 글은 싣지 않는다 (redacted) · 의심 아닌 편 (gn) 은 1 쪽 글을 싣는다",
                fx_[0].get("pages") == 3 and fx_[0].get("pdf_header") is True and fx_[0].get("fig_words") == 6
                and fx_[0].get("head") is None and fx_[0].get("redacted") is True and (fx_[0].get("bytes") or 0) > 0
                and fx_[0].get("link") is None and str(fn_[0].get("head") or "").startswith("Fig. 1.")
                and not fn_[0].get("redacted"))
            kr_, kb_ = K.get(("gr_render", "f2"), {}), K.get(("gb_render", "f2"), {})
            jr = pages / str(kr_.get("render") or "-")
            red = 0
            if jr.is_file():
                from PIL import Image
                with Image.open(jr) as im_:
                    red = sum(1 for (r_, g_, b_) in im_.convert("RGB").getdata() if r_ > 170 and g_ < 80 and b_ < 80)
            chk("★(R) --why_pages: crop_no_graphics 쪽 → '<slug>__f2__p2.jpg' (JPEG) · 빨간 캡션 표시가 그려져 있다 · "
                "caption_rejected 쪽도 (후보 블록) · 보고 칸 render · pages_written",
                kr_.get("cause") == "crop_no_graphics" and kr_.get("render") == "gr_render__f2__p2.jpg"
                and jr.is_file() and jr.read_bytes()[:2] == b"\xff\xd8" and red > 50
                and kb_.get("cause") == "caption_rejected" and kb_.get("render") == "gb_render__f2__p2.jpg"
                and (pages / "gb_render__f2__p2.jpg").is_file() and rj.get("pages_written") == 2)
            chk("⛔(R) pdf_mismatch · no_text · found_now 키는 쪽 그림을 안 그린다 · 보고 파일에 캡션 원본 ('_r') 이 안 샌다",
                not kx.get("render") and not kn.get("render") and not ks2.get("render")
                and not K.get(("gf_ok", "f2"), {}).get("render")
                and sorted(q.name for q in pages.iterdir()) == ["gb_render__f2__p2.jpg", "gr_render__f2__p2.jpg"]
                and '"_r"' not in (rep / "r.json").read_text(encoding="utf-8"))
            scr = buf.getvalue()
            chk("화면: 원본과 다른 듯한 PDF 목록 (gx_mismatch 본문 0/4 · 후보 3 · 최선 4/4 · gs_same SI) · 쪽 그림 2 장",
                "=== 원본과 다른 듯한 PDF" in scr and "gx_mismatch" in scr and "0/4 · 후보 3 (최선 ✓ 4/4 name" in scr
                and "gs_same" in scr and "→ 쪽 그림 2 장" in scr
                and rj.get("summary", {}).get("papers_pdf_suspect") == 2 and rj.get("summary", {}).get("papers_same_file") == 1)
            chk("어휘: pdf_mismatch 도 GAP_CAUSES 열쇠 (보고 파일 causes 에 실린다)",
                all(x.get("cause") in GAP_CAUSES for x in K.values()) and "pdf_mismatch" in rj.get("causes", {}))
            with contextlib.redirect_stdout(io.StringIO()):
                g3 = why_gaps(box, out_path=rep / "g.json", dpi=72, maxpx=0, pages_dir=froot / "pp")
            chk("⛔음성: 쪽 그림 폴더가 그림 폴더 안이면 거부 (2) · 폴더 · 보고 파일 안 생김",
                g3 == 2 and not (froot / "pp").exists() and not (rep / "g.json").exists())
            with contextlib.redirect_stdout(io.StringIO()):
                rcf = fill_gaps(box, out_path=rep / "f.json", dpi=72, maxpx=0)
            fj_ = json.loads((rep / "f.json").read_text(encoding="utf-8")) if (rep / "f.json").exists() else {"papers": []}
            FS = {(p_["slug"], x["key"]): x["skip"] for p_ in fj_["papers"] for x in p_.get("skipped") or []}
            FA = {(p_["slug"], x["key"]) for p_ in fj_["papers"] for x in p_.get("added") or []}
            chk("★(F) --fill_gaps: 의심 쪽 키는 pdf_mismatch 로 거른다 (gx f3 · gs fS2 — 그 파일에서 잘려도 안 옮긴다)",
                rcf == 0 and FS.get(("gx_mismatch", "f3")) == "pdf_mismatch" and FS.get(("gs_same", "fS2")) == "pdf_mismatch"
                and ("gs_same", "fS2") not in FA)
            chk("⛔(F) 맞는 편은 그대로 — gf_ok f2 는 더한다 (미리보기 added) · gn f3 · gs f3 은 not_cropped_now · 파일은 안 바뀐다",
                ("gf_ok", "f2") in FA and FS.get(("gn_notext", "f3")) == "not_cropped_now"
                and FS.get(("gs_same", "f3")) == "not_cropped_now" and "pdf_mismatch" in fj_.get("skips", {})
                and _xhash() == h0)
            argv_keep = sys.argv
            sys.argv = ["extract_figures.py", "--why_gaps", "--slug", "gr_render", "--inbox_dir", str(box),
                        "--why_out", str(rep / "cli.json"), "--why_pages", str(T / "pages2"), "--pdf_roots", str(alt),
                        "--dpi", "72", "--maxpx", "0"]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_m = main()
            except SystemExit as e:
                rc_m = f"SystemExit {e}"
            finally:
                sys.argv = argv_keep
            cj = json.loads((rep / "cli.json").read_text(encoding="utf-8")) if (rep / "cli.json").exists() else {}
            chk("★호출부: CLI --why_pages · --pdf_roots 가 why_gaps 에 닿는다 (쪽 그림 1 장 · 보고 pdf_roots 칸)",
                rc_m == 0 and (T / "pages2" / "gr_render__f2__p2.jpg").is_file() and cj.get("pages_written") == 1
                and (cj.get("pdf_roots") or [""])[0].endswith("alt"))
        finally:
            OUT_ROOT, PAPERS, PDF_MAP = keep

    # ── 내용으로 원본 찾기 · 링크 바꾸기 · PDF 없는 쪽 (2026-12-08 · lab 실측: 13 편 링크가 남의 파일 · 같은 이름 원본 0) ─────────
    #   (M) PDF 없는 쪽 (SI 링크 없음 · 저장 SI 행 3) → SI no_pdf · 의심 아님 · fS3 = pdf_not_found (pdf_mismatch 아님) · fill 도 pdf_not_found
    #   (K) 이름이 다른 원본 — 본문은 DOI (+ digest sha256 앞자리) · SI 는 제목 (SI 표지 없는 이름 · 캡션 'Figure 1' → 강제 SI 이름으로 대조) ·
    #       DOI 를 인용한 남의 문서는 ✗ (경로 가림) · --relink_apply 가 본문 링크를 바꾸고 SI 링크를 새로 건다 → 다시 돌리면 found_now ·
    #   ⛔ 진짜 PDF 가 든 폴더 · litdb/inbox · 뿌리 없음 → 2 (아무것도 안 바뀐다) · find 를 끄면 이름으로만 (후보 0)
    with tempfile.TemporaryDirectory() as td:
        T = Path(td)
        froot, pap, box, rep, alt, store, realbox = (T / "figures", T / "papers", T / "box", T / "rep", T / "alt", T / "store",
                                                     T / "realbox")
        for d_ in (froot, pap, box, rep, alt, store, realbox):
            d_.mkdir()
        KDOI, KTITLE = "10.1234/abcd.5678", "Synthetic anode-free interlayer test paper for content search"

        def _kpdf(path, first, labels, word="Fig."):
            dd_ = fitz.open()
            for i_, lb in enumerate(labels):
                p = dd_.new_page(width=595, height=791)
                if i_ == 0 and first:
                    p.insert_textbox(fitz.Rect(60, 20, 540, 56), first, fontsize=9)
                if lb:
                    p.insert_image(fitz.Rect(60, 60, 540, 320), pixmap=_pix(), keep_proportion=False)
                    p.insert_textbox(fitz.Rect(60, 326, 540, 360), f"{word} {lb}. Synthetic figure number {lb} of the synthetic "
                                     "test paper for this check.", fontsize=9)
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            dd_.save(str(path))
            dd_.close()
        _kpdf(store / "wrong.pdf", "Lecture handout page.", ["7", "8", "9"])                     # 지금 링크가 가리키는 남의 파일
        _kpdf(alt / "papers" / "10.1234_x.pdf", f"https://doi.org/{KDOI}", ["1", "2", "4", "5", "3"])   # 본문 원본 (DOI)
        _kpdf(alt / "supp" / "attach_0007.pdf", f"Supporting information for {KTITLE}", ["", "1", "2", "4", "3"],
              word="Figure")                                                                     # SI 원본 (제목 · 'Figure 1')
        _kpdf(alt / "cites" / "review.pdf", f"We compare with ref. 12 (doi {KDOI}).", ["", "", "", "1", "2"])   # DOI 를 인용한 남의 문서
        _kpdf(store / "gm_main.pdf", "", ["1", "2", "4", "5"])
        _kpdf(alt / "gone" / "gz_main.pdf", "", ["1", "2", "4", "3"])                              # PDF 가 하나도 없는 편의 원본 (같은 이름)
        ksha = hashlib.sha256((alt / "papers" / "10.1234_x.pdf").read_bytes()).hexdigest()[:16]
        os.symlink(str(store / "wrong.pdf"), box / "gk_main.pdf")
        os.symlink(str(store / "gm_main.pdf"), box / "gm_main.pdf")
        shutil.copyfile(store / "wrong.pdf", realbox / "gk_main.pdf")
        (T / "pdf_map.tsv").write_text("gk_find\tgk_main\ngm_nosi\tgm_main\ngz_gone\tgz_main\n", encoding="utf-8")

        def _kjson(slug_, rows, srcs, md):
            (froot / slug_).mkdir()
            figs_ = [{"key": k_, "kind": "figure", "label": k_[1:], "file": f"fig_{k_[1:]}.png", "page": pg, "src": sr,
                      "bbox": [60.0, 60.0, 540.0, 320.0], "w": 10, "h": 10} for k_, pg, sr in rows]
            for r_ in figs_:
                (froot / slug_ / r_["file"]).write_bytes(b"\x89PNG-" + slug_.encode() + r_["label"].encode())
            (froot / slug_ / "figures.json").write_text(json.dumps({"slug": slug_, "sources": srcs, "figures": figs_},
                                                                   ensure_ascii=False, indent=1), encoding="utf-8")
            (pap / f"{slug_}.md").write_text(md, encoding="utf-8")
        _kjson("gk_find", [("f1", 1, "gk_main.pdf"), ("f2", 2, "gk_main.pdf"), ("f4", 3, "gk_main.pdf"), ("f5", 4, "gk_main.pdf"),
                           ("fS1", 2, "gk_main Sup).pdf"), ("fS2", 3, "gk_main Sup).pdf"), ("fS4", 4, "gk_main Sup).pdf")],
               ["gk_main.pdf", "gk_main Sup).pdf"],
               f"# {KTITLE} — Test et al. (2026)\n\n> DOI `{KDOI}` · PDF sha256 `{ksha}`\n\nFig. 3 · Fig. S3 참고.\n")
        _kjson("gm_nosi", [("f1", 1, "gm_main.pdf"), ("f2", 2, "gm_main.pdf"), ("f4", 3, "gm_main.pdf"),
                           ("fS1", 1, "gm_main Sup).pdf"), ("fS2", 2, "gm_main Sup).pdf"), ("fS4", 3, "gm_main Sup).pdf")],
               ["gm_main.pdf", "gm_main Sup).pdf"], "# gm_nosi synthetic\n\nFig. 3 · Fig. S3 참고.\n")
        _kjson("gz_gone", [("f1", 1, "gz_main.pdf"), ("f2", 2, "gz_main.pdf"), ("f4", 3, "gz_main.pdf")], ["gz_main.pdf"],
               "# gz_gone synthetic\n\nFig. 3 참고.\n")

        def _khash(d_):
            return {str(q.relative_to(d_)): (os.readlink(q) if q.is_symlink() else hashlib.sha1(q.read_bytes()).hexdigest())
                    for q in sorted(Path(d_).rglob("*")) if q.is_symlink() or q.is_file()}
        keep = (OUT_ROOT, PAPERS, PDF_MAP, INBOX)
        OUT_ROOT, PAPERS, PDF_MAP = froot, pap, T / "pdf_map.tsv"
        try:
            chk("_digest_ident: 제목 = 첫 '# ' 줄의 ' — ' 앞 · DOI · sha256 앞자리 · ⛔ 머리가 없으면 None",
                _digest_ident((pap / "gk_find.md").read_text(encoding="utf-8")) == {"title": KTITLE, "doi": KDOI, "sha": [ksha]}
                and _digest_ident("본문만 있다") == {"title": None, "doi": None, "sha": []})
            chk("⛔음성 _ident_match: 짧은 제목 (25 자 미만) · 짧은 DOI 로는 안 찾는다 · 줄바꿈 · 하이픈이 달라도 찾는다",
                _ident_match({"title": "Short title", "doi": "10.1/x"}, _norm_alnum("short title 10.1/x")) == []
                and _ident_match({"title": KTITLE, "doi": None}, _norm_alnum("Synthetic anode-\nfree inter layer test paper "
                                                                             "for content search")) == ["title"])
            wbox = T / "wbox"
            wbox.mkdir()
            tw = {"slug": "gw", "sources": ["gw_main Sup).pdf"], "figs": []}
            aw = _apply_relink(wbox, tw, {"pdf": {"main": [], "si": []}, "source_check": {}, "relink": {"SI": [
                {"confirmed": True, "same_page": 2, "stored": 3, "match": ["doi"], "path": "~/x.pdf",
                 "_path": str(alt / "cites" / "review.pdf")}]}})
            chk("⛔음성 _apply_relink: 비율만 넘은 확인 (저장 3 중 같은 쪽 2) 으로는 안 건다 — skip '확인 약함' · 링크 안 생김",
                len(aw) == 1 and aw[0]["done"] is False and "확인 약함" in str(aw[0]["skip"]) and not any(wbox.iterdir()))
            os.symlink(str(store / "wrong.pdf"), wbox / "zz Sup).pdf")
            aw2 = _apply_relink(wbox, tw, {"pdf": {"main": [], "si": ["zz Sup).pdf"]}, "source_check": {"SI": {"suspect": True}},
                                           "relink": {"SI": [{"confirmed": True, "same_page": 3, "stored": 3, "match": ["title"],
                                                              "path": "~/y.pdf", "_path": str(alt / "supp" / "attach_0007.pdf")}]}})
            chk("⛔음성 _apply_relink: 링크 이름이 그 논문 sources · 크롭 src 에 없으면 안 바꾼다 (남의 링크 · 매처 오인)",
                len(aw2) == 1 and aw2[0]["done"] is False and "sources" in str(aw2[0]["skip"])
                and os.readlink(wbox / "zz Sup).pdf") == str(store / "wrong.pdf"))
            (wbox / "gw_main Sup).pdf").write_bytes(b"%PDF-1.4 real file")
            aw3 = _apply_relink(wbox, tw, {"pdf": {"main": [], "si": ["gw_main Sup).pdf"]}, "source_check": {"SI": {"suspect": True}},
                                           "relink": {"SI": [{"confirmed": True, "same_page": 3, "stored": 3, "match": ["title"],
                                                              "path": "~/y.pdf", "_path": str(alt / "supp" / "attach_0007.pdf")}]}})
            chk("⛔음성 _apply_relink: 그 이름이 진짜 파일 (링크 아님) 이면 안 덮는다 — skip '진짜 파일' · 내용 그대로",
                len(aw3) == 1 and aw3[0]["done"] is False and "진짜 파일" in str(aw3[0]["skip"])
                and (wbox / "gw_main Sup).pdf").read_bytes() == b"%PDF-1.4 real file"
                and not (wbox / "gw_main Sup).pdf").is_symlink())
            for cf_ in (False, None):
                aw4 = _apply_relink(wbox, dict(tw, sources=["gv_main.pdf"]), {
                    "pdf": {"main": [], "si": []}, "source_check": {},
                    "relink": {"본문": [{"confirmed": cf_, "same_page": 0 if cf_ is False else None, "stored": 4, "match": ["doi"],
                                        "path": "~/z.pdf", "_path": str(alt / "cites" / "review.pdf")}]}})
                chk(f"⛔음성 _apply_relink: 확인 안 된 후보 (confirmed {cf_}) 로는 안 건다 — 행동 0 · 링크 안 생김",
                    aw4 == [] and not (wbox / "gv_main.pdf").exists())
            h_box, h_store = _khash(box), _khash(store)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc0 = why_gaps(box, out_path=rep / "r0.json", dpi=72, maxpx=0, roots=[alt])
            r0 = json.loads((rep / "r0.json").read_text(encoding="utf-8")) if (rep / "r0.json").exists() else {"papers": []}
            P0 = {p_["slug"]: p_ for p_ in r0["papers"]}
            chk("⛔음성 find 를 끄면 이름으로만 찾는다 — 이름이 다른 원본은 후보 0 (본문 · SI 둘 다 찾기는 한다)",
                rc0 == 0 and (P0.get("gk_find") or {}).get("relink") == {"본문": [], "SI": []})
            gm0 = P0.get("gm_nosi") or {}
            K0 = {(p_["slug"], x["key"]): x for p_ in r0["papers"] for x in p_["keys"]}
            chk("★(M) PDF 없는 쪽 (SI · 저장 3) → no_pdf · 의심 아님 · fS3 = pdf_not_found (pdf_mismatch 아님) · 본문 f3 은 그대로 판정 · "
                "summary sides_no_pdf · SI 는 이름으로 찾았고 후보 0",
                (gm0.get("source_check") or {}).get("SI") == {"stored": 3, "same_key": 0, "same_page": 0, "suspect": False,
                                                              "no_pdf": True}
                and (gm0.get("source_check") or {}).get("본문", {}).get("suspect") is False
                and K0.get(("gm_nosi", "fS3"), {}).get("cause") == "pdf_not_found"
                and K0.get(("gm_nosi", "f3"), {}).get("cause") == "no_text"
                and gm0.get("relink") == {"SI": []} and r0.get("summary", {}).get("sides_no_pdf") == 3)
            gz0 = P0.get("gz_gone") or {}
            rz = (gz0.get("relink") or {}).get("본문") or []
            chk("★(M) PDF 가 하나도 없는 편 → 키는 pdf_not_found · source_check 두 쪽 no_pdf (저장 3 · 0) · 본문은 sources 이름으로 찾아 3/3 ✓ · "
                "SI 는 저장 · 이름이 없어 안 찾는다",
                K0.get(("gz_gone", "f3"), {}).get("cause") == "pdf_not_found"
                and (gz0.get("source_check") or {}).get("본문", {}).get("no_pdf") is True
                and (gz0.get("source_check") or {}).get("본문", {}).get("stored") == 3
                and (gz0.get("source_check") or {}).get("SI", {}).get("no_pdf") is True
                and list((gz0.get("relink") or {}).keys()) == ["본문"] and len(rz) == 1 and rz[0]["confirmed"] is True
                and rz[0]["same_page"] == 3 and rz[0]["match"] == ["name"] and rz[0]["path"].endswith("alt/gone/gz_main.pdf"))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc1 = why_gaps(box, out_path=rep / "r1.json", dpi=72, maxpx=0, roots=[alt], find=True)
            r1 = json.loads((rep / "r1.json").read_text(encoding="utf-8")) if (rep / "r1.json").exists() else {"papers": []}
            gk1 = {p_["slug"]: p_ for p_ in r1["papers"]}.get("gk_find") or {}
            rm, rs = (gk1.get("relink") or {}).get("본문") or [], (gk1.get("relink") or {}).get("SI") or []
            chk("★(K) --pdf_find 본문: DOI 로 찾은 원본 (이름 다름) 이 첫 후보 · 4/4 ✓ · 사유 doi + sha (digest 앞자리) · "
                "DOI 를 인용한 남의 문서 · SI 원본은 ✗ (경로 가림)",
                rc1 == 0 and len(rm) == 3 and rm[0]["confirmed"] is True and rm[0]["same_page"] == 4
                and rm[0]["match"] == ["doi", "sha"] and rm[0]["path"].endswith("alt/papers/10.1234_x.pdf")
                and all(x["confirmed"] is False and x["path"] == REDACTED for x in rm[1:]))
            chk("★(K) --pdf_find SI (PDF 없는 쪽): 제목으로 찾은 SI 원본 (SI 표지 없는 이름 · 캡션 'Figure 1') 이 강제 SI 이름 대조로 3/3 ✓ · "
                "본문 원본 · 인용 문서는 ✗",
                len(rs) == 3 and rs[0]["confirmed"] is True and rs[0]["same_page"] == 3 and rs[0]["stored"] == 3
                and rs[0]["match"] == ["title"] and rs[0]["path"].endswith("alt/supp/attach_0007.pdf")
                and all(x["confirmed"] is False for x in rs[1:]))
            fk_ = (gk1.get("pdf_facts") or {}).get("main") or [{}]
            chk("★(K) 의심 본문 (링크가 남의 파일) — 링크 대상 · 1 쪽 글 가림 · 보고 파일에 남의 파일 글 ('Lecture handout') · 경로 ('store/') 없음 · "
                "보고 find · pdf_heads (뿌리 PDF 3 · 못 읽음 0) · 화면 줄",
                fk_[0].get("link") == REDACTED and fk_[0].get("head") is None
                and "Lecture handout" not in (rep / "r1.json").read_text(encoding="utf-8")
                and "wrong.pdf" not in (rep / "r1.json").read_text(encoding="utf-8")
                and r1.get("find") is True and (r1.get("pdf_heads") or {}).get("files") == 4
                and (r1.get("pdf_heads") or {}).get("unreadable") == 0
                and "--pdf_find: 첫 2 쪽 글 4 개" in buf.getvalue() and "최선 ✓ 4/4 doi+sha" in buf.getvalue()
                and "=== PDF 없는 쪽" in buf.getvalue() and r1.get("summary", {}).get("sides_confirmed") == 3)
            chk("★읽기만 (find 를 켜도 · apply 없이): 링크 폴더 · 남의 파일 그대로 · 링크 바꿈 0",
                _khash(box) == h_box and _khash(store) == h_store and not gk1.get("relinked")
                and r1.get("summary", {}).get("relinked_done") == 0)
            # ── 보고 파일에 홈 경로 없음 (2026-12-08: 올라간 crop_gaps 보고 25 개에 lab 홈 경로 1,712 곳 — "inbox" · why_cmd · 계정 이름 포함)
            h_keep = os.environ.get("HOME")
            os.environ["HOME"] = str(T)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_h = why_gaps(box, out_path=rep / "rh.json", dpi=72, maxpx=0)
                sh1, sh2 = _sh(str(T / "x y" / "33. A'b.pdf")), _sh(str(T / ".venvs" / "py3"))
                sh3, sh4 = _sh("/mnt/c/Users/Someone/Desktop/a b.pdf"), _sh("/opt/x y.pdf")
                ex1 = subprocess.run(["bash", "-c", f"printf %s {sh1}"], capture_output=True, text=True,
                                     env=dict(os.environ, HOME=str(T))).stdout
            finally:
                if h_keep is None:
                    os.environ.pop("HOME", None)
                else:
                    os.environ["HOME"] = h_keep
            rh_txt = (rep / "rh.json").read_text(encoding="utf-8") if (rep / "rh.json").exists() else ""
            rh = json.loads(rh_txt) if rh_txt else {"papers": []}
            cmds_h = [k_["why_cmd"] for p_ in rh["papers"] for k_ in p_.get("keys") or () if k_.get("why_cmd")]   # PDF 없는 편은 why_cmd 없음
            chk("⛔음성 보고 파일에 홈 경로 없음 (HOME = 임시 폴더): inbox '~/box' · why_cmd 의 --pdf 는 '~/' 로 시작 · 보고 글에 홈 0 곳",
                rc_h == 0 and rh.get("inbox") == "~/box" and str(T) not in rh_txt and len(cmds_h) >= 4
                and all("--pdf ~/box/" in c_ for c_ in cmds_h))
            chk("_sh: 홈 아래 = '~/' + 따옴표 낀 나머지 (bash 가 펼쳐 원래 경로 · 작은따옴표도) · /mnt/<드라이브>/Users/<이름> → 'C:~' · 홈 밖 그대로",
                sh1 == "~/'x y/33. A'\\''b.pdf'" and ex1 == str(T / "x y" / "33. A'b.pdf") and sh2 == "~/.venvs/py3"
                and sh3 == "'C:~/Desktop/a b.pdf'" and sh4 == "'/opt/x y.pdf'")
            # ── 후보 시간 제한 (2026-12-08 lab 실측: 후보 한 장의 dpi 300 dry 추출이 2 시간 반 넘게 안 끝나 43 편 실행이 7 번째 편에 묶였다)
            in_child_ = _timed(os.getpid, 20) != os.getpid()
            chk("_timed: 제한 0 이면 이 프로세스 · 있으면 fork 자식 (pid 로 가른다) · 값은 그대로 돌아온다",
                _timed(os.getpid, 0) == os.getpid() and in_child_ and _timed(sorted, 20, [3, 1, 2]) == [1, 2, 3])
            # ── 자식은 코어를 안 남긴다 (2026-12-08 lab 444/1: 파이프 core_pattern 에서 SIGSEGV 자식이 코어를 다 흘릴 때까지 안 끝나 '시간 초과' 로 읽혔다)
            dmp_p0 = _dumpable()
            dmp_c = _timed(_dumpable, 20)
            dmp_p1 = _dumpable()
            if dmp_p0 is None:                          # prctl 이 없는 곳 (Linux 아님) — 잴 수 없다 · 자식에서 부르기만 해도 죽지 않는지만
                chk("⚪ _timed 자식 코어 끔: prctl 없음 (Linux 아님) — 잴 수 없어 '자식에서 불러도 죽지 않음' 만", dmp_c is None)
            else:
                chk("★⛔음성 _timed 자식은 코어를 안 남긴다 (자식 PR_GET_DUMPABLE 0) · 부모 값은 그대로 (1 → 1 · 부모에서 끄면 빨강)",
                    dmp_p0 == 1 and dmp_c == 0 and dmp_p1 == dmp_p0, why=f"부모 {dmp_p0} → {dmp_p1} · 자식 {dmp_c}")

            def _boom():
                raise ValueError("boom")
            errs_ = []
            for fn_, a_ in ((_boom, ()), (os._exit, (3,))):
                if fn_ is os._exit and not in_child_:   # 자식이 아니면 이 selftest 가 죽는다 — 부르지 않고 실패로 남긴다
                    errs_.append(None)
                    continue
                try:
                    _timed(fn_, 20, *a_)
                    errs_.append(None)
                except Exception as e:
                    errs_.append(e)
            chk("⛔음성 _timed: 자식 예외는 RuntimeError ('ValueError: boom') · 값 없이 죽은 자식은 종료 코드를 단 RuntimeError (시간 초과 아님)",
                isinstance(errs_[0], RuntimeError) and "ValueError: boom" in str(errs_[0])
                and isinstance(errs_[1], RuntimeError) and "종료 코드 3" in str(errs_[1])
                and not isinstance(errs_[1], _CandTimeout))
            # ── --refresh 편마다 자식 (2026-12-08 lab 실측: 45 편 dry 비교가 한 편의 PyMuPDF 안 SIGSEGV 로 통째로 죽었다 · rc 139 · 표 없음)
            r_parent = os.getpid()

            def _segv():
                if os.getpid() == r_parent:            # 격리가 빠져 부모에서 불리면 selftest 가 죽지 않게 예외로 (시험은 빨간불)
                    raise RuntimeError("SIGSEGV 를 부모에서 부르려 했다 (격리 없음)")
                os.kill(os.getpid(), signal.SIGSEGV)   # 진짜 신호 — 자식 안에서만 (pid 는 자식이 스스로 읽는다)
            def _rf(i, **k_):
                return dict({"key": f"f{i}", "file": f"fig_{i}.png"}, **k_)
            # 옛 색인 — f_swap: 장수는 같고 (3) 키가 다르다 (f9 → f2) · g_move: 키 같음 · f1 만 6 pt 옮김 (⛔ f0 1 pt · f2 손 고침 18 pt)
            rroot = T / "refresh_out"
            r_old = {"a_boom": [_rf(0), _rf(1)], "b_segv": [_rf(0), _rf(1)], "c_hang": [_rf(0), _rf(1)], "d_diff": [_rf(0), _rf(1)],
                     "e_same": [_rf(0), _rf(1), _rf(2)], "f_swap": [_rf(0), _rf(1), _rf(9)],
                     "g_move": [_rf(0, bbox=[11.0, 10.0, 100.0, 100.0]), _rf(1, bbox=[10.0, 17.0, 100.0, 100.0]),
                                _rf(2, bbox=[10.0, 30.0, 100.0, 100.0], recrop="hand")]}
            for s_, fs_ in r_old.items():
                (rroot / s_).mkdir(parents=True)
                (rroot / s_ / "figures.json").write_text(json.dumps({"slug": s_, "figures": fs_}), encoding="utf-8")
                (rroot / s_ / "fig_0.png").write_bytes(b"\x89PNG-keep")
            r_hash0, r_hash1 = {s_: _khash(rroot / s_) for s_ in r_old}, None

            def _fake_rx(paths, slug, *a_, dry=False, **k_):
                if slug == "a_boom":
                    raise ValueError("boom-refresh")
                if slug == "b_segv":
                    _segv()
                if slug == "c_hang":
                    time.sleep(12)
                return {"figures": [{"key": f"f{i}", "kind": "figure", "label": str(i + 1), "page": 1, "w": 10, "h": 10,
                                     "bbox": [10.0, 10.0 + i, 100.0, 100.0],
                                     "blank": 0.0, "caption": "Figure", "file": f"fig_{i}.png"} for i in range(3)]}, []
            r_assign = {s_: {"main": [T / f"{s_}.pdf"], "si": []} for s_ in r_old}
            r_sel = [r_assign]
            _gr = globals()
            saved_r = {k_: _gr[k_] for k_ in ("extract", "match_inbox", "_write_sources_index")}
            keep_out, outs_, rcs_ = OUT_ROOT, [], []
            errf = T / "refresh_stderr.txt"
            sys.stdout.flush()
            sys.stderr.flush()
            fd2, t_r0 = os.dup(2), time.time()
            try:
                _gr["extract"] = _fake_rx
                _gr["match_inbox"] = lambda box_, *a_, **k_: (dict(r_sel[0]), [])
                _gr["_write_sources_index"] = lambda *a_, **k_: True
                OUT_ROOT = rroot
                with open(errf, "wb") as ef_:
                    os.dup2(ef_.fileno(), 2)         # 자식의 faulthandler 스택을 이 파일로 받는다 (selftest 화면에 'Fatal Python error' 가 안 찍히게)
                    try:
                        for sel_, kw_ in ((r_assign, dict()), (r_assign, dict(apply_it=True)),
                                          ({s_: r_assign[s_] for s_ in ("d_diff", "e_same")}, dict()),
                                          (r_assign, dict(timeout=0))):
                            r_sel[0] = sel_
                            b_ = io.StringIO()
                            with contextlib.redirect_stdout(b_):
                                rcs_.append(refresh(T, dpi=72, maxpx=0, **dict({"timeout": 1.5}, **kw_)))
                            outs_.append(b_.getvalue())
                            if len(rcs_) == 1:
                                r_hash1 = {s_: _khash(rroot / s_) for s_ in r_old}
                    finally:
                        sys.stderr.flush()
                        os.dup2(fd2, 2)
            finally:
                os.close(fd2)
                _gr.update(saved_r)
                OUT_ROOT = keep_out
            dt_r, left_r = time.time() - t_r0, multiprocessing.active_children()
            err_txt = errf.read_text(encoding="utf-8", errors="replace") if errf.exists() else ""
            o0, o1 = (outs_ + ["", ""])[:2]
            lost_blk = o0.split("⚠ 비교 못 한 편", 1)[1] if "⚠ 비교 못 한 편" in o0 else ""
            mv_blk = o0.split("ℹ 키는 같고 영역만 옮겨 간 편", 1)[1].split("※", 1)[0] if "ℹ 키는 같고 영역만 옮겨 간 편" in o0 else ""
            r_parts = {"반환 5": rcs_[:1] == [5],
                       "머리줄 (2 편 · 7 편 중 · 비교 못 함 3)": "=== 재추출 대상: 2편 (PDF 가 있는 7편 중 · 비교 못 함 3)" in o0,
                       "d_diff 줄": re.search(r"^\s+d_diff\s+2 →\s+3\s+\(\+1\) · 더함 f2$", o0, re.M) is not None,
                       "e_same 없음": not re.search(r"^\s+e_same\s+\d+ →", o0, re.M),
                       "a_boom = ValueError": re.search(r"^\s+a_boom\s+RuntimeError: ValueError: boom-refresh$", lost_blk, re.M) is not None,
                       "b_segv = 종료 코드 -11 · SIGSEGV":
                           re.search(r"^\s+b_segv\s+RuntimeError: 자식이 값 없이 끝남 \(종료 코드 -11 · SIGSEGV\)$", lost_blk, re.M) is not None,
                       "c_hang = 시간 초과 1.5 s": re.search(r"^\s+c_hang\s+시간 초과 \(1\.5 s 넘음\)$", lost_blk, re.M) is not None,
                       "dry 폴더 그대로": r_hash1 == r_hash0, "< 20 s": dt_r < 20, "자식 안 남음": not left_r}

            def _r_why():
                bad_ = [k_ for k_, v_ in r_parts.items() if not v_]
                seg_ = [re.sub(r"\s+", " ", l_.strip()) for l_ in lost_blk.splitlines() if re.match(r"^\s+(a_boom|b_segv|c_hang)\s", l_)]
                return (f"떨어진 조건: {' · '.join(bad_)} | 걸린 시간 {dt_r:.1f} s · 남은 자식 {len(left_r)} · 반환 {rcs_[:2]} | "
                        f"비교 못 한 줄: {' / '.join(seg_) or '없음'}")
            chk("★--refresh 편마다 자식: 예외 · SIGSEGV · 시간 초과인 편이 있어도 끝까지 비교해 표를 낸다 — 반환 5 · 재추출 대상 2 "
                "(d_diff 2 → 3 · 더함 f2 · 죽은 편 뒤) · 비교 못 함 3 (ValueError · 종료 코드 -11 · SIGSEGV · 시간 초과) · e_same 표에 없음 · "
                "dry 는 폴더 그대로 · 자식 안 남음 · < 20 s",
                all(r_parts.values()), why=_r_why)
            chk("★--refresh 키 단위 (12-08): 장수가 같아도 (3 → 3) 키가 바뀐 편 (f_swap · f9 빠지고 f2 생김) 이 재추출 대상 · 줄에 '더함 f2 · 뺌 f9' · "
                "⛔ 종전 (장수만) 이면 표에 없었다",
                re.search(r"^\s+f_swap\s+3 →\s+3\s+\(\+0\) · 더함 f2 · 뺌 f9$", o0, re.M) is not None)
            chk("★--refresh 영역만 옮겨 간 편: g_move (키 같음 · f1 영역 6 pt) 는 재추출 대상이 아니고 'ℹ 영역만' 목록에 한 줄 · "
                "⛔ REFRESH_BBOX_TOL 안 (f0 1 pt) · 손 고침 (f2 recrop · 18 pt) · 옛 영역 없는 편 (e_same) 은 안 잡는다",
                not re.search(r"^\s+g_move\s+\d+ →", o0, re.M) and "ℹ 키는 같고 영역만 옮겨 간 편 1 " in o0
                and re.search(r"^\s+g_move\s+3장 중 1 · 영역 바뀜 f1$", mv_blk, re.M) is not None
                and "e_same" not in mv_blk and "f0" not in mv_blk and "f2" not in mv_blk)
            chk("★--refresh --apply: 비교 못 한 편 (a_boom · b_segv · c_hang) · 같은 편 (e_same) · 영역만 옮겨 간 편 (g_move) 폴더는 그대로 · "
                "바뀐 편 (d_diff · f_swap) 만 지우고 다시 뽑는다 · 반환 5",
                rcs_[1:2] == [5] and not (rroot / "d_diff").exists() and not (rroot / "f_swap").exists()
                and all(_khash(rroot / s_) == r_hash0[s_] for s_ in ("a_boom", "b_segv", "c_hang", "e_same", "g_move"))
                and "[1/2] d_diff" in o1 and "[2/2] f_swap" in o1 and "=== d_diff — 3개 추출" in o1 and "=== f_swap — 3개 추출" in o1)
            kd1, kd2 = _key_diff(["f0", "f1", "f1"], ["f1", "f2"]), _key_diff(["f0", "f1"], ["f1", "f0"])
            mk = _moved_keys([{"key": "f1", "bbox": [0, 0, 10, 10]}, {"key": "f1", "bbox": [0, 0, 10, 10]},
                              {"key": "f3", "bbox": [0, 0, 10, 10], "manual_crop": "hand"}, {"key": "f4"}, {"key": "f5", "bbox": [0, 0, 10, 10]}],
                             [("f1", (5.0, 0, 10, 10)), ("f3", (9.0, 0, 10, 10)), ("f4", (0, 0, 1, 1)), ("f5", (0, 0, 10, 12.5))])
            chk("양성 · ⛔음성 _key_diff · _moved_keys · _keys_txt: 다중집합 차 (f1 두 번 → 한 번 = 뺌 f1 하나) · 순서만 다르면 차 없음 · "
                "같은 키 두 번 · 손 크롭 · 옛 영역 없음은 안 견준다 · 2.5 pt 옮김만 잡는다 · 8 개 넘으면 '…'",
                kd1 == (["f2"], ["f0", "f1"]) and kd2 == ([], []) and mk == ["f5"]
                and _keys_txt("더함", [f"f{i}" for i in range(10)]) == " · 더함 f0 f1 f2 f3 f4 f5 f6 f7 …" and _keys_txt("뺌", []) == "")
            chk("★--refresh 자식 faulthandler: SIGSEGV 편의 파이썬 스택이 stderr 에 남는다 (Segmentation fault · 죽은 함수 _segv · 부른 _fake_rx)",
                "Segmentation fault" in err_txt and "_segv" in err_txt and "_fake_rx" in err_txt)
            chk("양성 --refresh: 비교 못 한 편이 없으면 반환 0 (e_same 만 남음 · 바뀌는 게 없다)",
                rcs_[2:3] == [0] and "비교 못 함 0" in (outs_ + ["", "", ""])[2] and "바뀌는 게 없다 — 다시 뽑을 필요 없음\n" in (outs_ + ["", "", ""])[2])
            chk("⛔음성 --refresh_timeout 0: 거부 (반환 2) — 0 은 `_timed` 에서 '자식 없이 이 프로세스' 라 격리가 조용히 빠진다",
                rcs_[3:4] == [2] and "거부" in (outs_ + ["", "", "", ""])[3] and "훑는 중" not in (outs_ + ["", "", "", ""])[3])
            alt2 = T / "alt2"
            _kpdf(alt2 / "slow" / "hang_notes.pdf", f"Reading notes, doi {KDOI}.", ["", "1"])   # 첫 쪽에 DOI 가 있는 남의 파일 · 대조가 안 끝나는 척
            _g, _ex = globals(), extract

            def _slow_extract(paths, *a_, **k_):
                if any(os.path.realpath(x).endswith("hang_notes.pdf") for x in paths):
                    time.sleep(12)
                return _ex(paths, *a_, **k_)
            _g["extract"] = _slow_extract
            buf, t_h0 = io.StringIO(), time.time()
            try:
                with contextlib.redirect_stdout(buf):
                    rc_t = why_gaps(box, out_path=rep / "rt.json", dpi=72, maxpx=0, roots=[alt, alt2], find=True, find_timeout=1.5)
            finally:
                _g["extract"] = _ex
            dt_h, left_ = time.time() - t_h0, multiprocessing.active_children()
            rt = json.loads((rep / "rt.json").read_text(encoding="utf-8")) if (rep / "rt.json").exists() else {"papers": []}
            gkt = {p_["slug"]: p_ for p_ in rt["papers"]}.get("gk_find") or {}
            rmt, rst = (gkt.get("relink") or {}).get("본문") or [], (gkt.get("relink") or {}).get("SI") or []
            hm, hs = [x for x in rmt if x.get("timeout")], [x for x in rst if x.get("timeout")]
            chk("⛔음성 시간 제한: 대조가 안 끝나는 후보 (첫 쪽에 DOI 가 있는 남의 파일) 는 1.5 s 에 끊고 행으로 남긴다 — 본문 · SI 한 장씩 · "
                "확인 None · 경로 가림 · sha16 · 쪽 2 남김 · 맨 뒤 · 원본은 그대로 첫 후보 (본문 4/4 · SI 3/3 ✓) · 실행은 끝까지 (< 15 s) · "
                "자식 안 남음 · 화면 ⏱ · 보고 timeout_s · cand_timeouts 2 · 읽기만",
                rc_t == 0 and len(hm) == 1 and len(hs) == 1 and len(rmt) == 4 and len(rst) == 4
                and all(x["confirmed"] is None and x["path"] == REDACTED_UNCHECKED and x["sha16"] and x["pages"] == 2
                        and "시간 초과" in str(x["error"]) and x["elapsed_s"] is not None for x in hm + hs)
                and rmt[-1] is hm[0] and rst[-1] is hs[0]
                and rmt[0]["confirmed"] is True and rmt[0]["same_page"] == 4 and rst[0]["confirmed"] is True
                and rst[0]["same_page"] == 3 and dt_h < 15 and not left_
                and re.search(r"\[\d+/\d+\] gk_find … \(.*· ⏱ 후보 시간 초과 2$", buf.getvalue(), re.M)
                and "⏱ 후보 시간 초과 2 장 (1.5 s)" in buf.getvalue() and "후보 한 장 시간 제한 1.5 s" in buf.getvalue()
                and (rt.get("find_rule") or {}).get("timeout_s") == 1.5
                and rt.get("summary", {}).get("cand_timeouts") == 2
                and "hang_notes" not in (rep / "rt.json").read_text(encoding="utf-8")
                and _khash(box) == h_box)
            for nm_, kw_ in (("뿌리 없음", dict(find=True)), ("뿌리 없음 apply", dict(relink_apply=True)),
                             ("진짜 PDF 폴더", dict(roots=[alt], find=True, relink_apply=True, box_=realbox)),
                             ("litdb/inbox", dict(roots=[alt], find=True, relink_apply=True, inbox_=True))):
                bx_ = kw_.pop("box_", box)
                if kw_.pop("inbox_", False):
                    INBOX = box
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_n = why_gaps(bx_, out_path=rep / "n.json", dpi=72, maxpx=0, **kw_)
                INBOX = keep[3]
                chk(f"⛔음성 --relink_apply · --pdf_find 거부 ({nm_}) → 2 · 보고 파일 · 링크 폴더 · 진짜 폴더 그대로",
                    rc_n == 2 and not (rep / "n.json").exists() and _khash(box) == h_box
                    and _khash(realbox) == {"gk_main.pdf": h_store["wrong.pdf"]})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc2 = why_gaps(box, out_path=rep / "r2.json", dpi=72, maxpx=0, roots=[alt], find=True, relink_apply=True)
            r2 = json.loads((rep / "r2.json").read_text(encoding="utf-8")) if (rep / "r2.json").exists() else {"papers": []}
            acts = {(a_["slug"], a_["side"]): a_ for p_ in r2["papers"] for a_ in p_.get("relinked") or ()}
            chk("★(K) --relink_apply: 본문 링크 (gk_main.pdf) 를 원본으로 바꾸고 · SI 링크 ('gk_main Sup).pdf' = sources 이름) 를 새로 건다 · "
                "old 는 가림 (남의 파일) · 남의 파일 · 진짜 파일 그대로 · gm (확인 후보 없음) 은 안 건드린다",
                rc2 == 0 and acts.get(("gk_find", "본문"), {}).get("done") is True
                and acts.get(("gk_find", "본문"), {}).get("old") == REDACTED
                and acts.get(("gk_find", "SI"), {}).get("done") is True
                and acts.get(("gk_find", "SI"), {}).get("link") == "gk_main Sup).pdf"
                and acts.get(("gz_gone", "본문"), {}).get("done") is True and acts.get(("gz_gone", "본문"), {}).get("old") is None
                and ("gm_nosi", "SI") not in acts
                and os.path.realpath(box / "gk_main.pdf") == os.path.realpath(alt / "papers" / "10.1234_x.pdf")
                and os.path.realpath(box / "gk_main Sup).pdf") == os.path.realpath(alt / "supp" / "attach_0007.pdf")
                and (box / "gk_main.pdf").is_symlink() and _khash(store) == h_store
                and os.readlink(box / "gm_main.pdf") == str(store / "gm_main.pdf")
                and sorted(q.name for q in box.iterdir()) == ["gk_main Sup).pdf", "gk_main.pdf", "gm_main.pdf", "gz_main.pdf"]
                and os.path.realpath(box / "gz_main.pdf") == os.path.realpath(alt / "gone" / "gz_main.pdf")
                and r2.get("summary", {}).get("relinked_done") == 3 and "=== 링크 바꿈" in buf.getvalue()
                and '"_path"' not in (rep / "r2.json").read_text(encoding="utf-8"))
            with contextlib.redirect_stdout(io.StringIO()):
                rc3 = why_gaps(box, out_path=rep / "r3.json", dpi=72, maxpx=0)
            r3 = json.loads((rep / "r3.json").read_text(encoding="utf-8")) if (rep / "r3.json").exists() else {"papers": []}
            K3 = {(p_["slug"], x["key"]): x for p_ in r3["papers"] for x in p_["keys"]}
            sc3 = ({p_["slug"]: p_ for p_ in r3["papers"]}.get("gk_find") or {}).get("source_check") or {}
            chk("★(K) 바꾼 뒤 다시 진단: 본문 4/4 · SI 3/3 의심 아님 · f3 · fS3 found_now (원본에 있던 그림)",
                rc3 == 0 and sc3.get("본문", {}).get("same_page") == 4 and sc3.get("SI", {}).get("same_page") == 3
                and not sc3.get("본문", {}).get("suspect") and not sc3.get("SI", {}).get("suspect")
                and K3.get(("gk_find", "f3"), {}).get("cause") == "found_now"
                and K3.get(("gk_find", "fS3"), {}).get("cause") == "found_now"
                and K3.get(("gz_gone", "f3"), {}).get("cause") == "found_now")
            with contextlib.redirect_stdout(io.StringIO()):
                rc4 = why_gaps(box, out_path=rep / "r4.json", dpi=72, maxpx=0, roots=[alt], find=True, relink_apply=True)
            r4 = json.loads((rep / "r4.json").read_text(encoding="utf-8")) if (rep / "r4.json").exists() else {"papers": []}
            chk("⛔음성 두 번째 apply: 의심 · PDF 없는 쪽이 없으니 찾지도 바꾸지도 않는다 (gk relink 빈 칸 · 바꿈 0)",
                rc4 == 0 and not ({p_["slug"]: p_ for p_ in r4["papers"]}.get("gk_find") or {}).get("relink")
                and r4.get("summary", {}).get("relinked_done") == 0)
            with contextlib.redirect_stdout(io.StringIO()):
                rcf = fill_gaps(box, out_path=rep / "f.json", dpi=72, maxpx=0)
            fj_ = json.loads((rep / "f.json").read_text(encoding="utf-8")) if (rep / "f.json").exists() else {"papers": []}
            FS = {(p_["slug"], x["key"]): x["skip"] for p_ in fj_["papers"] for x in p_.get("skipped") or []}
            chk("★(M) --fill_gaps: PDF 없는 쪽 키 (gm fS3) 는 pdf_not_found 로 거른다 (pdf_mismatch 아님)",
                rcf == 0 and FS.get(("gm_nosi", "fS3")) == "pdf_not_found")
            argv_keep = sys.argv
            sys.argv = ["extract_figures.py", "--why_gaps", "--slug", "gk_find", "--inbox_dir", str(box), "--why_out",
                        str(rep / "cli.json"), "--pdf_roots", str(alt), "--pdf_find", "--dpi", "72", "--maxpx", "0",
                        "--find_timeout", "7"]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_m = main()
            except SystemExit as e:
                rc_m = f"SystemExit {e}"
            finally:
                sys.argv = argv_keep
            cj = json.loads((rep / "cli.json").read_text(encoding="utf-8")) if (rep / "cli.json").exists() else {}
            chk("★호출부: CLI --pdf_find · --find_timeout 이 why_gaps 에 닿는다 (보고 find True · pdf_heads · timeout_s 7)",
                rc_m == 0 and cj.get("find") is True and (cj.get("pdf_heads") or {}).get("files") == 4
                and (cj.get("find_rule") or {}).get("timeout_s") == 7.0 and cj.get("cand_timeout_s") == 7.0)
        finally:
            OUT_ROOT, PAPERS, PDF_MAP, INBOX = keep

    # ── --fill_gaps (2026-12-02) — 빠진 것만 채우는 다시 자르기 ───────────────────────────────────────────────────────
    #   (A) 빠진 키만 더한다 · 있는 행 (recrop 포함) · PNG 바이트 · 맨 위 칸 그대로 · 줄만 더해진다 · gap_fill 표지 · missing_labels resolved ·
    #   음성: (B) 같은 이름 파일 · (C) 다른 PDF · (D) 기존 PNG 가 디스크에 없는 폴더 (sparse) · (E) 손으로 고친 꼴 · (F) 지금도 안 잘림 ·
    #   (G) 이미 있는 키 · (H) git 색인에만 있는 이름 (호출부) · (I) 같은 번호 둘 · 미리보기는 아무것도 안 쓴다 · 보고 파일 가드 · CLI 결속 ·
    #   (J) 미리보기와 실제 추출이 다름 · 해상도는 그 figures.json 값 · 두 번째 적용은 0 · _sources 장수 ·
    #   (K) 번호 차례를 깨는 쪽 (page_order) · (L) 같은 쪽 다른 번호 그림 크롭과 겹침 (overlap) · 두 판정 함수의 '막으면 안 되는 것'
    import difflib
    with tempfile.TemporaryDirectory() as td:
        T = Path(td)
        froot, pap, box, rep = T / "figures", T / "papers", T / "inbox", T / "rep"
        for d_ in (froot, pap, box, rep):
            d_.mkdir()

        def _fpdf(name, pages):
            dd_ = fitz.open()
            for build in pages:
                build(dd_.new_page(width=595, height=791))
            dd_.save(str(box / name))
            dd_.close()

        def _ffig(n):
            return lambda p: (p.insert_image(fitz.Rect(60, 60, 540, 320), pixmap=_pix(), keep_proportion=False),
                              p.insert_textbox(fitz.Rect(60, 326, 540, 360),
                                               f"Fig. {n}. Synthetic figure number {n} of the test paper.", fontsize=9))
        FPROSE = "The synthetic paper reports measured data for all cells and compares them in detail here. " * 3
        for s_ in ("gfa", "gfb", "gfc", "gfd", "gfe"):
            _fpdf(f"{s_}_main.pdf", [_ffig(1), _ffig(2), _ffig(3)])
        _fpdf("gff_main.pdf", [_ffig(1), lambda p: (
            p.insert_textbox(fitz.Rect(60, 300, 540, 340), "Fig. 2. Second figure caption with no drawing anywhere on this "
                             "page of the paper.", fontsize=9),
            p.insert_textbox(fitz.Rect(60, 400, 540, 470), FPROSE, fontsize=9)), _ffig(3)])
        _fpdf("gfg_main.pdf", [_ffig(1), _ffig(2), _ffig(2), _ffig(3)])          # (I) 같은 번호 캡션이 두 쪽에
        _fpdf("gfh_main.pdf", [_ffig(2), _ffig(1), _ffig(3)])          # (K) 남의 'Fig. 2' 쪽이 맨 앞에 (luo2022 SI p1 꼴)
        _fpdf("gfi_main.pdf", [_ffig(1), _ffig(2), _ffig(3)])          # (L) 그림 2 자리에 다른 번호 기존 크롭 (zaby2026 fS2 꼴)
        names = {"gfa": "gfa_fill", "gfb": "gfb_taken", "gfc": "gfc_src", "gfd": "gfd_sparse", "gfe": "gfe_format",
                 "gff": "gff_nocrop", "gfg": "gfg_dup", "gfh": "gfh_order", "gfi": "gfi_overlap"}
        (T / "pdf_map.tsv").write_text("".join(f"{v_}\t{k_}_main\n" for k_, v_ in names.items()), encoding="utf-8")

        def _row(lb, src, **kw):
            return dict({"key": f"f{lb}", "kind": "figure", "label": lb, "page": int(lb), "file": f"fig_{lb}.png",
                         "caption": f"Fig. {lb}. old crop", "w": 10, "h": 10, "src": src}, **kw)
        for k_, slug_ in names.items():
            src_ = "other_main.pdf" if k_ == "gfc" else f"{k_}_main.pdf"
            rows_ = [_row("1", src_), _row("3", src_, recrop="hand fixed (selftest)")]
            if k_ == "gfh":                    # (K) 기존 f1 은 진짜로 쪽 2 에 있다 — 새 'Fig. 2' 는 쪽 1 (앞 번호보다 앞)
                rows_[0]["page"] = 2
            if k_ == "gfi":                    # (L) 기존 f3 크롭이 쪽 2 의 그림 2 자리에 잘못 놓여 있다
                rows_[1].update(page=2, bbox=[60.0, 60.0, 540.0, 320.0])
            m_ = {"slug": slug_, "dpi": 72, "maxpx": 0, "generated": "2026-01-01", "sources": [src_],
                  "figures": rows_,
                  "missing_labels": [{"key": "f2", "why": "번호 공백 — 이 번호가 추출되지 않았다", "skipped": [], "near_miss": []}]}
            (froot / slug_).mkdir()
            txt_ = json.dumps(m_, ensure_ascii=False, indent=1)
            if k_ == "gfe":                    # (E) 손으로 고친 꼴 — 한 줄만 들여쓰기가 다르다
                txt_ = txt_.replace('\n "generated"', '\n    "generated"')
            (froot / slug_ / "figures.json").write_text(txt_, encoding="utf-8")
            for lb in ("1", "3"):
                if not (k_ == "gfd" and lb == "1"):     # (D) sparse 꼴 — fig_1.png 가 디스크에 없다
                    (froot / slug_ / f"fig_{lb}.png").write_bytes(f"\x89PNG-old-{slug_}-{lb}".encode())
            (pap / f"{slug_}.md").write_text(f"# {slug_}\n\nFig. 2 참고.\n", encoding="utf-8")
        (froot / "gfb_taken" / "fig_2.png").write_bytes(b"\x89PNG-orphan")   # (B) 행은 없는데 같은 이름 파일이 있다

        def _fhash():
            return {q.relative_to(T).as_posix(): hashlib.sha1(q.read_bytes()).hexdigest()
                    for q in sorted(T.rglob("*")) if q.is_file() and rep not in q.parents}
        keep = (OUT_ROOT, PAPERS, PDF_MAP)
        keep_gt = _git_tracked
        OUT_ROOT, PAPERS, PDF_MAP = froot, pap, T / "pdf_map.tsv"
        try:
            h0, h_keep2 = _fhash(), os.environ.get("HOME")
            os.environ["HOME"] = str(T)                # 보고에 홈 경로가 안 들어가는지 같이 본다 (아래 ⛔음성)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_d = fill_gaps(box, out_path=rep / "dry.json", dpi=72, maxpx=0)
            finally:
                if h_keep2 is None:
                    os.environ.pop("HOME", None)
                else:
                    os.environ["HOME"] = h_keep2
            rd = json.loads((rep / "dry.json").read_text(encoding="utf-8"))
            chk("⛔음성 --fill_gaps 보고에 홈 경로 없음 (HOME = 임시 폴더): inbox '~/<폴더>' · 보고 글에 홈 0 곳",
                box.parent == T and rd.get("inbox") == "~/" + box.name
                and str(T) not in (rep / "dry.json").read_text(encoding="utf-8"))
            P = {p_["slug"]: p_ for p_ in rd["papers"]}
            S = {(s_, x["key"]): x["skip"] for s_, p_ in P.items() for x in p_["skipped"]}
            ga = P.get("gfa_fill", {}).get("added") or [{}]
            chk("★미리보기: 아무것도 안 쓴다 (그림 폴더 · figures.json · digest · PDF 해시 그대로 · 새 파일은 보고 하나)",
                rc_d == 0 and _fhash() == h0 and sorted(q.name for q in rep.iterdir()) == ["dry.json"] and rd["apply"] is False)
            chk("(A) 미리보기 보고: gfa_fill 은 f2 를 더할 것 (fig_2.png · 쪽 2 · sha256) · 쓴 편 0",
                [x.get("key") for x in ga] == ["f2"] and ga[0].get("file") == "fig_2.png" and ga[0].get("page") == 2
                and len(ga[0].get("sha256", "")) == 64 and rd["written"] == [])
            chk("⛔음성 (B) 행은 없는데 같은 이름 파일이 디스크에 있으면 file_taken (덮어쓰지 않는다)",
                S.get(("gfb_taken", "f2")) == "file_taken")
            chk("⛔음성 (C) 새 크롭의 PDF 가 기존 크롭 · sources 의 PDF 와 다르면 src_mismatch",
                S.get(("gfc_src", "f2")) == "src_mismatch")
            chk("⛔음성 (D) 기존 PNG 가 디스크에 없는 폴더 (sparse) → png_not_on_disk · needs_checkout 에 오른다",
                S.get(("gfd_sparse", "f2")) == "png_not_on_disk" and rd["needs_checkout"] == ["gfd_sparse"])
            chk("⛔음성 (E) 손으로 고친 꼴 (같은 꼴로 다시 못 씀) → json_format", S.get(("gfe_format", "f2")) == "json_format")
            chk("⛔음성 (F) 지금 추출기로도 안 잘리면 (캡션 쪽에 그래픽 없음) → not_cropped_now",
                S.get(("gff_nocrop", "f2")) == "not_cropped_now")
            chk("⛔음성 (I) 새 추출에서 같은 번호 캡션이 둘 (두 쪽) 이면 dup_label — 어느 쪽인지 사람이 고른다",
                S.get(("gfg_dup", "f2")) == "dup_label")
            D = {(s_, x["key"]): x["detail"] for s_, p_ in P.items() for x in p_["skipped"]}
            chk("★⛔음성 (K) 새 크롭 쪽이 번호 차례를 깨면 (앞 번호 f1 이 p2 인데 새 f2 가 p1 — 남의 'Fig. 2' 쪽) → page_order · detail 에 그 행",
                S.get(("gfh_order", "f2")) == "page_order" and "f1 p2" in D.get(("gfh_order", "f2"), ""))
            chk("★⛔음성 (L) 새 그림 크롭이 같은 쪽 다른 번호 기존 그림 크롭 (f3) 과 겹치면 → overlap · detail 에 f3 · 아무것도 안 더함",
                S.get(("gfi_overlap", "f2")) == "overlap" and "f3" in D.get(("gfi_overlap", "f2"), "")
                and not P.get("gfi_overlap", {}).get("added") and not P.get("gfh_order", {}).get("added"))
            chk("어휘: 모든 사유는 FILL_SKIPS 열쇠 · 대상 아홉 편", all(v_ in FILL_SKIPS for v_ in S.values()) and len(P) == 9)
            # page_order · overlap 판정 함수 자체 — 막아야 할 것과 막으면 안 되는 것 (표 · 손 크롭 · 패널 · 다른 쪽 · 다른 PDF · 다른 계열)
            def _R(key, lab, page, **kw):
                return dict({"key": key, "label": lab, "page": page, "src": "a.pdf", "kind": "figure"}, **kw)
            po = _fill_page_order
            chk("page_order: 앞 번호보다 앞 쪽 · 뒤 번호보다 뒤 쪽은 잡는다 (양쪽) · 장-항 번호 (1-3 p4 뒤의 2-1 p3) 도",
                "f1 p2" in (po(_R("f2", "2", 1), [_R("f1", "1", 2), _R("f3", "3", 3)]) or "")
                and "f3 p3" in (po(_R("f2", "2", 4), [_R("f1", "1", 1), _R("f3", "3", 3)]) or "")
                and "f1-3 p4" in (po(_R("f2-1", "2-1", 3), [_R("f1-3", "1-3", 4)]) or ""))
            chk("⛔음성 page_order 가 막으면 안 되는 것: 같은 쪽 · 사이 쪽 · 다른 PDF · 다른 종류 · 다른 계열 (본문 / S) · 못 읽는 라벨 · 같은 번호 패널",
                po(_R("f2", "2", 2), [_R("f1", "1", 2), _R("f3", "3", 2)]) is None
                and po(_R("f2", "2", 2), [_R("f1", "1", 1), _R("f3", "3", 3)]) is None
                and po(_R("f2", "2", 1), [_R("f1", "1", 5, src="b.pdf")]) is None
                and po(_R("f2", "2", 1), [_R("t1", "1", 5, kind="table")]) is None
                and po(_R("fS2", "S2", 1), [_R("f1", "1", 5)]) is None and po(_R("f2", "2", 1), [_R("fS1", "S1", 5)]) is None
                and po(_R("f2", "2", 1), [_R("e1", "eq1", 9)]) is None and po(_R("f2", "2", 1), [_R("f2c", "2c", 5)]) is None)
            ov, bx = _fill_overlap, [60.0, 60.0, 540.0, 320.0]
            chk("overlap: 같은 쪽 다른 번호 그림 크롭과 겹치면 잡는다 · 문턱은 '이상' (작은 쪽 넓이의 정확히 절반이면 잡고 49 % 면 안 잡는다)",
                "f3" in (ov(_R("f2", "2", 2, bbox=bx), [_R("f3", "3", 2, bbox=bx)]) or "")
                and ov(_R("f2", "2", 2, bbox=[0, 0, 100, 100]), [_R("f3", "3", 2, bbox=[0, 50, 100, 150])]) is not None
                and ov(_R("f2", "2", 2, bbox=[0, 0, 100, 100]), [_R("f3", "3", 2, bbox=[0, 51, 100, 151])]) is None)
            chk("⛔음성 overlap 이 막으면 안 되는 것: 다른 쪽 · 다른 PDF · 표 크롭 (쪽 전체) · 손 크롭 (픽셀 bbox) · 같은 번호 패널 · 깨진 bbox · 새 행이 표",
                ov(_R("f2", "2", 2, bbox=bx), [_R("f3", "3", 3, bbox=bx)]) is None
                and ov(_R("f2", "2", 2, bbox=bx), [_R("f3", "3", 2, bbox=bx, src="b.pdf")]) is None
                and ov(_R("f2", "2", 2, bbox=bx), [_R("t1", "1", 2, kind="table", bbox=[30, 30, 565, 760])]) is None
                and ov(_R("f2", "2", 2, bbox=bx), [_R("f7", "7", 2, bbox=[50, 50, 2250, 1330], manual_crop="hand")]) is None
                and ov(_R("f2", "2", 2, bbox=bx), [_R("f2c", "2c", 2, bbox=bx)]) is None
                and ov(_R("f2", "2", 2, bbox=bx), [_R("f3", "3", 2, bbox=[60, 60, float("nan"), 320]),
                                                    _R("f6", "6", 2, bbox=[60, 60, float("inf"), 320]),   # json.loads 는 Infinity 를 받는다
                                                    _R("f4", "4", 2, bbox=[60, 60, 540]), _R("f5", "5", 2)]) is None
                and ov(_R("t2", "2", 2, kind="table", bbox=bx), [_R("t3", "3", 2, kind="table", bbox=bx)]) is None
                and ov(_R("t2", "2", 2, kind="table", bbox=bx), [_R("f3", "3", 2, bbox=bx)]) is None)
            tg_ = {"slug": "gfa_fill", "keys": ["f1", "f2"], "sources": ["gfa_main.pdf"], "zero": False}
            with contextlib.redirect_stdout(io.StringIO()):
                rg_ = _fill_paper(tg_, None, box, dpi=300, maxpx=3000)  # v=None → figures.json sources 로 PDF 를 찾는다
            chk("⛔음성 (G) 이미 있는 키 f1 은 key_present (다시 잘려도 안 옮긴다) · f2 만 더할 것 · 미리보기라 안 씀",
                [x["skip"] for x in rg_["skipped"] if x["key"] == "f1"] == ["key_present"]
                and [x["key"] for x in rg_["added"]] == ["f2"] and _fhash() == h0)
            chk("해상도는 그 figures.json 의 값 (dpi 72 · maxpx 0 — 0 은 '상한 없음' 이라 유효 · 인자 300 · 3000 이 아니다)",
                rg_.get("dpi") == 72 and rg_.get("maxpx") == 0)
            fjw_ = froot / "gfa_fill" / "figures.json"
            raw_w = fjw_.read_bytes()
            mw_ = json.loads(raw_w)
            mw_["withdrawn"] = [{"key": "f2", "file": "fig_2.png", "date": "2026-12-02", "why": "사람이 본 판정 — 옆 그림의 위쪽만"}]
            fjw_.write_text(json.dumps(mw_, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rw_ = _fill_paper(tg_, None, box, dpi=300, maxpx=3000)
            finally:
                fjw_.write_bytes(raw_w)
            chk("⛔음성 (G2) 사람이 뺀 키 (figures.json withdrawn) 는 다시 잘려도 안 넣는다 → withdrawn (날짜 · 사유) · 더할 것 0 "
                "(2026-12-02 ② 미리보기가 ① 에서 뺀 zaby2026 fS2 · fS17 을 도로 넣으려 했다)",
                [x["skip"] for x in rw_["skipped"] if x["key"] == "f2"] == ["withdrawn"] and rw_["added"] == []
                and "2026-12-02" in next((x["detail"] for x in rw_["skipped"] if x["key"] == "f2"), "") and _fhash() == h0)
            keep_ex = extract

            def _ex_shift(pdfs, slug_, dry=False, **kw):   # (J) 실제 추출만 크롭이 1 pt 어긋나는 꼴
                m0, s0 = keep_ex(pdfs, slug_, dry=dry, **kw)
                if not dry:
                    for r_ in m0["figures"]:
                        r_["bbox"] = [v_ + 1.0 for v_ in r_["bbox"]]
                return m0, s0
            globals()["extract"] = _ex_shift
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rj_ = _fill_paper(dict(tg_, keys=["f2"]), None, box, dpi=72, maxpx=0, apply_it=True)
            finally:
                globals()["extract"] = keep_ex
            chk("⛔음성 (J) 미리보기 (dry) 와 실제 추출의 크롭이 다르면 pdf_error · 적용이어도 아무것도 안 쓴다",
                [x["skip"] for x in rj_["skipped"]] == ["pdf_error"] and "미리보기" in rj_["skipped"][0]["detail"]
                and not rj_["added"] and not rj_["written"] and _fhash() == h0)
            # ⚠ 맨 이름에 대입하면 selftest 안에서 _git_tracked 가 지역 이름이 된다 — globals() 로만 바꾼다
            globals()["_git_tracked"] = lambda d: {"fig_2.png"} if Path(d).name == "gfa_fill" else None
            with contextlib.redirect_stdout(io.StringIO()):
                rh_ = _fill_paper(dict(tg_, keys=["f2"]), None, box, dpi=72, maxpx=0)
            globals()["_git_tracked"] = keep_gt
            chk("★⛔음성 (H) git 색인에만 있는 이름 (sparse 로 디스크에 없다) → file_taken — 디스크만 보면 '빈 이름' 으로 착각해 덮어쓴다",
                [x["skip"] for x in rh_["skipped"]] == ["file_taken"] and "git 색인" in rh_["skipped"][0]["detail"]
                and not rh_["added"])
            fj_ = froot / "gfa_fill" / "figures.json"
            with contextlib.redirect_stdout(io.StringIO()):
                g1 = fill_gaps(box, out_path=fj_.parent / "r.json", dpi=72, maxpx=0)
                g2 = fill_gaps(box, out_path=pap / "r.json", dpi=72, maxpx=0)
            chk("⛔음성: 보고 파일이 그림 폴더 · digest 폴더 안이면 거부 (2) · 아무것도 안 씀", g1 == 2 and g2 == 2 and _fhash() == h0)
            argv_keep = sys.argv
            sys.argv = ["extract_figures.py", "--fill_gaps", "--slug", "gfa_fill", "--inbox_dir", str(box),
                        "--fill_out", str(rep / "cli.json"), "--dpi", "72", "--maxpx", "0"]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_m = main()
            except SystemExit as e:            # 다른 길로 새면 (예: --slug 자동 PDF 탐색) 빨간불로 남긴다
                rc_m = f"SystemExit {e}"
            finally:
                sys.argv = argv_keep
            cj = json.loads((rep / "cli.json").read_text(encoding="utf-8")) if (rep / "cli.json").exists() else {}
            chk("★호출부: CLI --fill_gaps --slug 은 그 한 편만 · --apply 없으면 미리보기 (아무것도 안 씀)",
                rc_m == 0 and [p_["slug"] for p_ in cj.get("papers", [])] == ["gfa_fill"] and cj.get("apply") is False
                and _fhash() == h0)
            old_txt = fj_.read_text(encoding="utf-8")
            old_m = json.loads(old_txt)
            with contextlib.redirect_stdout(io.StringIO()):
                rc_a = fill_gaps(box, out_path=rep / "apply.json", dpi=72, maxpx=0, apply_it=True)
            ra = json.loads((rep / "apply.json").read_text(encoding="utf-8"))
            h1 = _fhash()
            new_txt = fj_.read_text(encoding="utf-8")
            new_m = json.loads(new_txt)
            nf = {r["key"]: r for r in new_m["figures"]}
            png2 = froot / "gfa_fill" / "fig_2.png"
            ra_a = next((p_["added"] for p_ in ra["papers"] if p_["slug"] == "gfa_fill"), None) or [{}]
            chk("★(A) 적용: fig_2.png 생김 (보고 sha256 과 같다) · 행 f2 에 gap_fill 표지 · 차례 f1 f2 f3 · 쓴 편 gfa_fill 하나",
                rc_a == 0 and png2.is_file() and hashlib.sha256(png2.read_bytes()).hexdigest() == ra_a[0].get("sha256")
                and str(nf.get("f2", {}).get("gap_fill", "")).endswith(GAP_FILL_TAG)
                and [r["key"] for r in new_m["figures"]] == ["f1", "f2", "f3"] and ra["written"] == ["gfa_fill"])
            chk("★(A) 있는 행 그대로 (f1 · f3 · recrop 표지까지) · 맨 위 칸 그대로 · gap_fill_log 한 줄 · missing_labels f2 에 resolved",
                nf["f1"] == old_m["figures"][0] and nf["f3"] == old_m["figures"][1] and bool(nf["f3"].get("recrop"))
                and all(new_m[k_] == old_m[k_] for k_ in ("slug", "dpi", "maxpx", "generated", "sources"))
                and [x.get("keys") for x in new_m.get("gap_fill_log", [])] == [["f2"]]
                and "gap_fill fig_2.png" in str(new_m["missing_labels"][0].get("resolved", "")))
            ops_ = [ln for ln in difflib.unified_diff(old_txt.splitlines(), new_txt.splitlines(), lineterm="", n=0)
                    if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
            ca_ = Counter(ln[1:] for ln in ops_ if ln.startswith("+"))
            rm_ok = True
            for r_ in (ln[1:] for ln in ops_ if ln.startswith("-")):
                if ca_[r_] > 0:
                    ca_[r_] -= 1               # 맞춤이 엇갈려 지웠다 다시 쓴 같은 줄
                elif ca_[r_ + ","] > 0:
                    ca_[r_ + ","] -= 1         # 목록 · 객체 끝에 더해 쉼표가 붙은 줄
                else:
                    rm_ok = False
            chk("★(A) figures.json 은 줄이 더해질 뿐 — 지운 줄은 모두 그대로 또는 끝 ',' 만 붙어 돌아온다 (손으로 고친 행 · 줄바꿈 바뀜 없음)",
                bool(ops_) and rm_ok)
            chk("★(A) 기존 PNG 바이트 그대로 · 다른 편 (B–I) 은 하나도 안 바뀜 · 새 파일은 fig_2.png 와 _sources.json 뿐",
                all(h1.get(k_) == v_ for k_, v_ in h0.items() if k_ != "figures/gfa_fill/figures.json")
                and set(h1) - set(h0) <= {"figures/gfa_fill/fig_2.png", "figures/_sources.json"})
            sj = json.loads((froot / "_sources.json").read_text(encoding="utf-8")) if (froot / "_sources.json").exists() else {}
            chk("(A) 쓴 편이 있으면 _sources.json 장수를 다시 쓴다 (gfa_fill 3 장)", sj.get("gfa_fill", {}).get("figures") == 3)
            with contextlib.redirect_stdout(io.StringIO()):
                rc_2 = fill_gaps(box, out_path=rep / "again.json", dpi=72, maxpx=0, apply_it=True)
            r2 = json.loads((rep / "again.json").read_text(encoding="utf-8"))
            chk("두 번째 적용은 더할 것 0 · 쓴 편 0 · 폴더 그대로 (gfa_fill 은 이제 빈 번호가 없어 대상도 아니다)",
                rc_2 == 0 and r2["summary"]["added"] == 0 and r2["written"] == [] and _fhash() == h1
                and "gfa_fill" not in [p_["slug"] for p_ in r2["papers"]])
            # (M) 패널 캡션 묶음 (2026-12-02 ③ · pranami2015 SI 꼴) — 같은 번호 둘이어도 캡션마다 패널 글자가 다르면 묶음째 더한다
            mp_ = {"figures": [{"key": "f2", "caption": "Figure 2(b): small"}, {"key": "f2p2", "caption": "Figure 2(a): large"}],
                   "duplicate_labels": [{"keys": ["f2", "f2p2"]}]}
            chk("_panel_group: 패널 글자가 다 다르면 묶음 행 · ⛔ 같은 글자 둘 · 패널 없는 캡션 하나 · 묶음 밖 키 → None",
                [x["key"] for x in (_panel_group(mp_, mp_["figures"][0]) or [])] == ["f2", "f2p2"]
                and _panel_group(dict(mp_, figures=[dict(mp_["figures"][0], caption="Figure 2(a): x"), mp_["figures"][1]]),
                                 mp_["figures"][0]) is None
                and _panel_group(dict(mp_, figures=[dict(mp_["figures"][0], caption="Figure 2: x"), mp_["figures"][1]]),
                                 mp_["figures"][0]) is None
                and _panel_group(mp_, {"key": "f9"}) is None)
            _fpdf("gfj_main.pdf", [_ffig(1), lambda p: (
                p.insert_image(fitz.Rect(60, 60, 540, 240), pixmap=_pix(), keep_proportion=False),
                p.insert_textbox(fitz.Rect(60, 246, 540, 270), "Figure 2(a): Distribution of D for the large synthetic cell.", fontsize=9),
                p.insert_image(fitz.Rect(60, 300, 540, 560), pixmap=_pix(), keep_proportion=False),
                p.insert_textbox(fitz.Rect(60, 566, 540, 590), "Figure 2(b): Distribution of D for the small synthetic cell.", fontsize=9)),
                _ffig(3)])
            sdj = froot / "gfj_panel"
            sdj.mkdir()
            mj_ = {"slug": "gfj_panel", "dpi": 72, "maxpx": 0, "generated": "2026-01-01", "sources": ["gfj_main.pdf"],
                   "figures": [_row("1", "gfj_main.pdf"), _row("3", "gfj_main.pdf")],
                   "missing_labels": [{"key": "f2", "why": "번호 공백 — 이 번호가 추출되지 않았다", "skipped": [], "near_miss": []}]}
            (sdj / "figures.json").write_text(json.dumps(mj_, ensure_ascii=False, indent=1), encoding="utf-8")
            for lb in ("1", "3"):
                (sdj / f"fig_{lb}.png").write_bytes(f"\x89PNG-old-gfj-{lb}".encode())
            tj_ = {"slug": "gfj_panel", "keys": ["f2"], "sources": ["gfj_main.pdf"], "zero": False}
            with contextlib.redirect_stdout(io.StringIO()):
                rjp = _fill_paper(tj_, None, box, dpi=72, maxpx=0)
                rja = _fill_paper(tj_, None, box, dpi=72, maxpx=0, apply_it=True)
            mj2 = json.loads((sdj / "figures.json").read_text(encoding="utf-8"))
            chk("★(M) 패널 캡션 묶음 ('Figure 2(a):' · 'Figure 2(b):' 같은 쪽) → dup_label 이 아니라 묶음째 더한다 (f2 = 큰 크롭 · f2p2) · "
                "적용하면 PNG 둘 · 행 둘 (gap_fill) · 차례 f1 f2 f2p2 f3",
                sorted(x["key"] for x in rjp["added"]) == ["f2", "f2p2"] and not rjp["skipped"]
                and rja.get("written") is True and all((sdj / f_).is_file() for f_ in ("fig_2.png", "fig_2_p2.png"))
                and [r_["key"] for r_ in mj2["figures"]] == ["f1", "f2", "f2p2", "f3"]
                and all(r_.get("gap_fill") for r_ in mj2["figures"] if r_["key"] in ("f2", "f2p2")))
            mj3 = dict(mj2, figures=[r_ for r_ in mj2["figures"] if r_["key"] != "f2"])
            (sdj / "figures.json").write_text(json.dumps(mj3, ensure_ascii=False, indent=1), encoding="utf-8")
            (sdj / "fig_2.png").unlink()
            with contextlib.redirect_stdout(io.StringIO()):
                rjq = _fill_paper(tj_, None, box, dpi=72, maxpx=0)
            chk("⛔음성 (M2) 패널 하나 (f2p2) 만 이미 있으면 묶음이 어긋났다 → 통째로 안 옮긴다 (key_present · 사정에 f2p2)",
                [(x["key"], x["skip"]) for x in rjq["skipped"]] == [("f2", "key_present")] and "f2p2" in rjq["skipped"][0]["detail"]
                and not rjq["added"])
        finally:
            globals()["_git_tracked"] = keep_gt
            OUT_ROOT, PAPERS, PDF_MAP = keep
    if shutil.which("git"):                    # _git_tracked 자체 — sparse 로 디스크에 없는 파일도 색인에 있으면 낸다 · git 밖이면 None
        with tempfile.TemporaryDirectory() as td:
            g_ = Path(td)
            subprocess.run(["git", "init", "-q", str(g_)], check=True)
            (g_ / "fig_9.png").write_bytes(b"x")
            (g_ / "sub").mkdir()
            (g_ / "sub" / "fig_8.png").write_bytes(b"y")
            subprocess.run(["git", "-C", str(g_), "add", "fig_9.png", "sub/fig_8.png"], check=True)
            (g_ / "fig_9.png").unlink()
            gt_ = _git_tracked(g_)
        with tempfile.TemporaryDirectory() as td:
            gn_ = _git_tracked(Path(td))
        chk("_git_tracked: 디스크에서 지운 (sparse 꼴) 파일도 색인에 있으면 이름을 낸다 · 하위 폴더 파일은 안 낸다 · git 밖이면 None",
            gt_ == {"fig_9.png"} and gn_ is None)
    else:
        print("  ⚠ git 이 없어 _git_tracked 시험은 건너뛴다")

    # --- 덩어리 가운데 캡션 나누기 (2026-12-02 · 빠진 그림 ② · doc_page_blocks · MID_GUARDS) — 음성 경로 포함
    chk("_mid_head_kind: 머리만 → head_only · '.' '|' ':' 구분 → strong · 쉼표 · 빈칸 · en-dash → weak · 라벨 줄 · 'Fig. 7a' → None",
        [_mid_head_kind(x) for x in ("Fig. 7", "FIGURE 5", "Fig. 1.", "Fig. 13. The MPR predicted", "Figure 5 | Young’s modulus",
                                     "Figure 3: Application of", "Supplementary Fig. 7 | Linear sweep", "Figure 1, Schematic of",
                                     "Fig. 8 Distribution of", "Fig. 2–4 show the cells", "Time (ps)", "Fig. 7a shows")]
        == ["head_only", "head_only", "head_only", "strong", "strong", "strong", "strong", "weak", "weak", "weak", None, None])
    chk("_mid_prose_wrap: 본문 꼴 + 문장 중간 끝 → True · ⛔ 라벨 줄 · 숫자 줄 · 마침표로 끝난 본문 · 짧은 줄 → False",
        _mid_prose_wrap("the diffusion data for all temperatures are shown in") is True
        and not any(_mid_prose_wrap(x) for x in ("Time (ps)", "0 10 20 30 40 50 60 70 80 90 100 110 120",
                                                 "This completes the analysis of the bulk phase.", "see also")))
    sp_b = [{"text": "Fig. 4.", "font": "Helvetica-Bold", "flags": 16}, {"text": " The second", "font": "Helvetica", "flags": 0}]
    sp_n = [{"text": "Fig.", "font": "TimesNewRoman,Bold", "flags": 0}, {"text": " 4. The", "font": "Times", "flags": 0}]
    chk("_head_bold: 머리 글자 span 이 다 굵으면 True · ⛔ 머리 가운데 안 굵은 글자 ('Fig.' 만 굵음) · 보통 → False · span 모자람 → None",
        _head_bold(sp_b, "Fig. 4. The second") is True and _head_bold(sp_n, "Fig. 4. The") is False
        and _head_bold([{"text": "Fig. 4. The second", "font": "Helvetica", "flags": 0}], "Fig. 4. The second") is False
        and _head_bold([{"text": "Fi", "flags": 16}], "Fig. 4.") is None)
    chk("_end_bold: 줄 끝 글자 span 의 굵기 (빈 span 은 건너뜀) · 글자 없으면 None",
        _end_bold([{"text": "shown in", "flags": 0}, {"text": "  ", "flags": 16}]) is False
        and _end_bold([{"text": "Label", "flags": 16}]) is True and _end_bold([]) is None)
    b0 = (10.0, 100.0, 300.0, 160.0, "Time (ps)\n0 10 20\nFig. 3. Caption here.\nMore caption.\n", 7, 0)
    dl0 = [("Time (ps)", (10.0, 100.0, 60.0, 110.0), []), ("0 10 20", (10.0, 110.0, 50.0, 120.0), []),
           ("Fig. 3. Caption here.", (10.0, 125.0, 300.0, 135.0), []), ("More caption.", (10.0, 135.0, 120.0, 145.0), [])]
    chk("_split_block: 줄 2 에서 나눔 → 두 조각 · bbox = 조각 줄의 합 · 글 그대로 (조각 끝 줄바꿈) · 블록 번호 · 종류 유지",
        _split_block(b0, dl0, [2]) == [(10.0, 100.0, 60.0, 120.0, "Time (ps)\n0 10 20\n", 7, 0),
                                       (10.0, 125.0, 300.0, 145.0, "Fig. 3. Caption here.\nMore caption.\n", 7, 0)])
    chk("⛔음성 _split_block: 줄 좌표 수가 다르면 · 0 번 줄 · 범위 밖 · 빈 points 면 None (조용히 엉뚱하게 안 나눈다)",
        _split_block(b0, dl0[:3], [2]) is None and _split_block(b0, dl0, [0]) is None
        and _split_block(b0, dl0, [4]) is None and _split_block(b0, dl0, []) is None)
    byno = {7: ((10.0, 100.0, 300.0, 160.0), dl0)}
    chk("_block_dict_lines: 번호 · bbox (x0 · x1 · y1) · 줄 글이 맞으면 줄 목록 (y0 는 캡션 위 끝 보정으로 달라도 된다) · "
        "⛔ 줄 글이 다르면 · 번호가 없으면 · x1 이 다르면 None",
        _block_dict_lines(b0, byno) == dl0 and _block_dict_lines((10.0, 104.0, 300.0, 160.0) + b0[4:], byno) == dl0
        and _block_dict_lines(b0[:4] + ("Time (ps)\n0 10 20\nFig. 3. Other text.\nMore caption.\n",) + b0[5:], byno) is None
        and _block_dict_lines(b0[:5] + (8, 0), byno) is None
        and _block_dict_lines((10.0, 100.0, 280.0, 160.0) + b0[4:], byno) is None)

    with tempfile.TemporaryDirectory() as td:
        def _mdoc(name, builds):
            d = fitz.open()
            for bu in builds:
                bu(d.new_page(width=595, height=791))
            path = str(Path(td) / name)
            d.save(path)
            d.close()
            return path

        def _img(p, r=(60, 60, 540, 300)):
            p.insert_image(fitz.Rect(*r), pixmap=_pix(), keep_proportion=False)

        def _mid(path, si=False):
            dd = fitz.open(path)
            lg = []
            try:
                pb = doc_page_blocks(dd, si, log=lg)
                base = [page_blocks(dd[i]) for i in range(dd.page_count)]
            finally:
                dd.close()
            return pb, base, lg

        def _txt(y, t, fs=8, x=60, font="helv"):
            return lambda p: p.insert_text((x, y), t, fontsize=fs, fontname=font)
        LBL = "0 10 20 30 40\nTime (ps)\n"
        t0 = _mdoc("mid_t0.pdf", [lambda p: (_img(p), _txt(318, "Fig. 1. A normal caption at the head of its block.")(p))])
        pb, base, lg = _mid(t0)
        chk("⛔음성: 가운데 캡션 후보가 없는 문서는 page_blocks 그대로 (블록 · 순서 같음) · 기록 없음", pb == base and lg == [])
        t1 = _mdoc("mid_t1.pdf", [lambda p: (_img(p), _txt(318, LBL + "Fig. 3. Mean squared displacement of Li in the synthetic "
                                                         "glass.\nThe dashed line marks the fit window.")(p))])
        pb, base, lg = _mid(t1)
        m1, _s1 = extract([t1], "mid_t1", dry=True)
        f3 = [f for f in m1["figures"] if f["key"] == "f3"]
        chk("★가운데 캡션 (라벨 줄 + 'Fig. 3.' 한 블록 · huang2022 · zaby2026 꼴) → 그 줄에서 나눠 f3 를 자른다 · 크롭 = 캡션 위 그림 · "
            "캡션 글은 'Fig. 3.' 부터 · 기록 split (strong · 셋째 줄)",
            len(f3) == 1 and f3[0]["caption"].startswith("Fig. 3. Mean") and f3[0]["bbox"][3] <= 330 and f3[0]["bbox"][1] < 80
            and len(pb[0]) == len(base[0]) + 1 and [(e["key"], e["split"], e["head"], e["line"]) for e in lg] == [("f3", True, "strong", 2)])
        chk("SI 파일이면 가운데 캡션 'Fig. 3.' 의 키도 fS3 (extract 와 같은 _cap_key)", [e["key"] for e in _mid(t1, si=True)[2]] == ["fS3"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            globals()["why"]("mid_t1", [t1], key="f3")   # selftest 안에서 why 는 지역 이름 (for txt, want, why …)
        wo = buf.getvalue()
        chk("--why 도 같은 블록 — 나눈 캡션의 진단 (캡션블록 · 최종 크롭 줄) 과 '덩어리 가운데 캡션 … 나눔' 줄을 찍는다",
            "캡션블록" in wo and "최종 (extract 와 같은 길): (" in wo and "덩어리 가운데 캡션" in wo and "— 나눔" in wo)
        PR = "the diffusion data for all temperatures of the cells are shown in"
        t2 = _mdoc("mid_t2.pdf", [lambda p: (_img(p), _txt(318, PR + "\nFig. 4. The second panel shows the fitted curves for "
                                                         "every sample.", fs=9)(p))])
        pb, base, lg = _mid(t2)
        chk("⛔음성 prose_wrap: 본문 꼴 앞 줄이 'shown in' 으로 끊기고 'Fig. 4.' 가 같은 글꼴 → 안 나눈다 (기록 why=prose_wrap)",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f4", False, "prose_wrap")])
        t3 = _mdoc("mid_t3.pdf", [lambda p: (_img(p), _txt(318, PR, fs=9)(p), _txt(329, "Fig. 4.", fs=9, font="hebo")(p),
                                             _txt(329, " The second panel shows the fitted curves for every sample.", fs=9, x=88)(p))])
        pb, base, lg = _mid(t3)
        chk("굵은 머리 'Fig. 4.' + 앞 줄 끝 보통 → 본문 꼴 앞 줄이어도 나눈다 (기록 split · 블록 하나 더)",
            [(e["key"], e["split"]) for e in lg] == [("f4", True)] and len(pb[0]) == len(base[0]) + 1)
        t3b = _mdoc("mid_t3b.pdf", [lambda p: (_img(p), _txt(318, PR, fs=9, font="hebo")(p), _txt(329, "Fig. 4.", fs=9, font="hebo")(p),
                                               _txt(329, " The second panel shows the fitted curves for every sample.", fs=9, x=88)(p))])
        pb, base, lg = _mid(t3b)
        chk("⛔음성: 앞 줄 끝도 굵으면 굵은 머리가 구별 근거가 아니다 → 글 규칙대로 prose_wrap (안 나눔)",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f4", False, "prose_wrap")])
        t4 = _mdoc("mid_t4.pdf", [lambda p: (_img(p), _txt(318, "Fig. 5. The real caption at the head of its block.")(p)),
                                  lambda p: (_img(p), _txt(318, LBL + "Fig. 5. A second line with the same number inside a label "
                                                           "block.")(p))])
        pb, base, lg = _mid(t4)
        chk("⛔음성 key_has_caption: 같은 번호 블록 머리 캡션이 다른 쪽에 있으면 가운데 줄은 안 나눈다",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f5", False, "key_has_caption")])
        t5 = _mdoc("mid_t5.pdf", [lambda p: (_img(p), _txt(318, LBL + "Fig. 6. First mid-block line with this number.")(p)),
                                  lambda p: (_img(p), _txt(318, LBL + "Fig. 6. Second mid-block line with this number.")(p))])
        pb, base, lg = _mid(t5)
        chk("⛔음성 key_ambiguous: 막이를 통과한 같은 번호 가운데 줄이 둘 → 둘 다 안 나눈다",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f6", False, "key_ambiguous")] * 2)
        t6 = _mdoc("mid_t6.pdf", [lambda p: (_img(p), _txt(318, LBL + "Figure 7, Schematic of the synthetic cell stack.")(p))])
        pb, base, lg = _mid(t6)
        chk("⛔음성 weak_head: 'Figure 7, Schematic …' (쉼표 · 같은 글꼴) → 안 나눈다",
            pb == base and [(e["key"], e["split"], e["why"], e["head"]) for e in lg] == [("f7", False, "weak_head", "weak")])
        t7 = _mdoc("mid_t7.pdf", [lambda p: (_img(p), _txt(318, "0 10 20 30 40")(p), _txt(329, "Fig. 8", font="hebo")(p),
                                             _txt(329, " Distribution of particle sizes in the mixer.", x=84)(p))])
        pb, base, lg = _mid(t7)
        m7, _s7 = extract([t7], "mid_t7", dry=True)
        chk("약한 머리라도 굵은 'Fig. 8' (Springer 꼴 'Fig. 8 Distribution …') + 앞 줄 끝 보통 → 나눠 f8 을 자른다",
            [(e["key"], e["split"], e["head"]) for e in lg] == [("f8", True, "weak")] and [f["key"] for f in m7["figures"]] == ["f8"])
        t8 = _mdoc("mid_t8.pdf", [lambda p: (_img(p, (60, 60, 540, 200)), _txt(318, "0 10 20\nFig. 9. First caption of the stacked "
                                                                             "pair ends here.\na b c\nFig. 10. Second caption of "
                                                                             "the stacked pair ends here.")(p))])
        pb, base, lg = _mid(t8)
        chk("한 블록에 가운데 캡션 둘 (앞 캡션이 마침표로 끝남 · 사이에 라벨 줄) → 두 줄 다 나눈다 (조각 셋)",
            [(e["key"], e["split"]) for e in lg] == [("f9", True), ("f10", True)] and len(pb[0]) == len(base[0]) + 2)
        t9 = _mdoc("mid_t9.pdf", [lambda p: (_img(p), _txt(318, "Fig. 11. Same as in\nFig. 12. The other cell at 600 K.")(p))])
        pb, base, lg = _mid(t9)
        chk("⛔음성 in_caption: 블록 머리 캡션 문장 안 ('Fig. 11. Same as in ↵ Fig. 12. …' · 앞 줄이 짧아 본문 꼴 아님) → 안 나눈다",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f12", False, "in_caption")])
        t9b = _mdoc("mid_t9b.pdf", [lambda p: (_img(p), _txt(318, "0 10 20\nFig. 14. First caption as in\nFig. 15. The other "
                                                                  "cell at 600 K.")(p))])
        pb, base, lg = _mid(t9b)
        chk("⛔음성 in_caption: 앞 가운데 캡션 줄 ('Fig. 14. First caption as in') 의 문장 안 'Fig. 15.' 줄은 안 나눈다 (f14 만 나눔)",
            [(e["key"], e["split"], e["why"]) for e in lg] == [("f14", True, None), ("f15", False, "in_caption")]
            and len(pb[0]) == len(base[0]) + 1)
        t10 = _mdoc("mid_t10.pdf", [lambda p: (_img(p), _txt(318, LBL + "Fig. 13\nDistribution of the particle size in the mixer "
                                                                  "at 60 rpm.")(p))])
        pb, base, lg = _mid(t10)
        m10, _s10 = extract([t10], "mid_t10", dry=True)
        cap10 = " ".join((m10["figures"][0]["caption"] if m10["figures"] else "").split())
        chk("머리만 있는 가운데 줄 'Fig. 13' (kahle2020 꼴) + 다음 줄 캡션 글 → 나눠 f13 을 자른다 · 캡션은 두 줄을 잇는다",
            [(e["key"], e["split"], e["head"]) for e in lg] == [("f13", True, "head_only")]
            and [f["key"] for f in m10["figures"]] == ["f13"] and cap10.startswith("Fig. 13 Distribution"))

        # --- 굵은 머리 캡션 · 괄호 패널 (2026-12-02 · 빠진 그림 ③ · _TYPO_CAPS · PANEL_SUFFIX) — 음성 경로 포함
        WE = " We plot the diffusion coefficient estimated from the total mean squared displacement."
        c1 = _mdoc("typo_c1.pdf", [lambda p: (_img(p), _txt(318, "Fig. 2", font="hebo")(p), _txt(318, WE, x=86)(p))])
        m1, _s1 = extract([c1], "typo_c1", dry=True, diag=(dg1 := {}))
        t1k = [k for k in _TYPO_CAPS]
        th1 = [e for s_ in dg1.get("by_src", []) for e in s_.get("typo_head", [])]
        chk("★굵은 머리 'Fig. 2' + 보통 'We plot …' (kahle2020 RSC 꼴 · 종전 verb_rest 로 탈락) → 캡션 f2 를 자른다 · "
            "diag typo_head 한 줄 (키 · 글꼴 근거)",
            [f["key"] for f in m1["figures"]] == ["f2"] and m1["figures"][0]["caption"].startswith("Fig. 2 We plot")
            and len(t1k) == 1 and [(e["key"], "Bold" in e["head_font"], "Bold" in (e["rest_font"] or "")) for e in th1]
            == [("f2", True, False)])
        c2 = _mdoc("typo_c2.pdf", [lambda p: (_img(p), _txt(318, "Fig. 2")(p), _txt(318, WE, x=86)(p))])
        m2, _s2 = extract([c2], "typo_c2", dry=True)
        chk("⛔음성: 같은 글을 머리까지 보통 글꼴로 → 종전대로 본문 (verb_rest) · 그림 없음 · 앞 실행 (c1) 의 기록이 안 샌다 "
            "(extract 가 논문마다 _TYPO_CAPS 를 비운다)",
            m2["figures"] == [] and _TYPO_CAPS == {} and _caption_verdict("Fig. 2" + WE)[1] == "verb_rest")
        c3 = _mdoc("typo_c3.pdf", [lambda p: (_img(p), _txt(318, "Fig. 2")(p), _txt(318, WE, x=86, font="hebo")(p))])
        m3, _s3 = extract([c3], "typo_c3", dry=True)
        c3b = _mdoc("typo_c3b.pdf", [lambda p: (_img(p), _txt(318, "Fig. 2", font="hebo")(p), _txt(318, WE, x=86, font="hebo")(p))])
        m3b, _s3b = extract([c3b], "typo_c3b", dry=True)
        chk("⛔음성: 머리 보통 + 뒤 굵음 · 머리 · 뒤 다 굵음 → 머리가 따로 찍힌 게 아니다 → 본문 (그림 없음)",
            m3["figures"] == [] and m3b["figures"] == [])
        c4 = _mdoc("typo_c4.pdf", [lambda p: (_img(p), _txt(318, "Fig. 3", font="hebo")(p),
                                              _txt(318, " shows the diffusion coefficient estimated from the total MSD.", x=86)(p))])
        m4, _s4 = extract([c4], "typo_c4", dry=True)
        chk("⛔음성: 굵은 머리여도 뒤가 소문자 ('Fig. 3 shows …' · lowercase_rest) 는 본문 — 굵은 본문 참조 저널 (Angew 꼴) 이 있다",
            m4["figures"] == [] and _TYPO_CAPS == {})
        c5 = _mdoc("typo_c5.pdf", [lambda p: (_img(p), _txt(318, "Fig. 4", font="hebo")(p),
                                              _txt(329, "We show the provenance graph of the screening workflow.")(p))])
        m5, _s5 = extract([c5], "typo_c5", dry=True)
        chk("머리만 있는 첫 줄 'Fig. 4' (굵음) ↵ 'We show …' (보통 · kahle2020 그림 2 · 5 꼴) → 줄을 건너 세어 캡션 f4",
            [f["key"] for f in m5["figures"]] == ["f4"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            globals()["why"]("typo_c1", [c1], key="f2")
        chk("--why 도 같은 판정 — '굵은 머리 캡션 … → 캡션' 줄 + 그 캡션의 최종 크롭 줄을 찍는다",
            "굵은 머리 캡션" in buf.getvalue() and "최종 (extract 와 같은 길): (" in buf.getvalue())
        sp_h = [{"text": "Fig.", "font": "Helvetica-Bold", "flags": 16}]
        sp_r = [{"text": "S1", "font": "Helvetica-Bold", "flags": 16}, {"text": " We plot", "font": "Helvetica", "flags": 0}]
        chk("_typo_head: 두 줄에 갈린 머리 ('Fig.' ↵ 'S1 We …') 도 센다 → True · ⛔ 'S1' 이 보통 → False · 뒤 글자 없음 · dl None → None",
            _typo_head([("Fig.", (0, 0, 1, 1), sp_h), ("S1 We plot", (0, 1, 1, 2), sp_r)], "Fig.\nS1 We plot")[0] is True
            and _typo_head([("Fig.", (0, 0, 1, 1), sp_h), ("S1 We plot", (0, 1, 1, 2),
                                                             [{"text": "S1 We plot", "font": "Helvetica", "flags": 0}])],
                           "Fig.\nS1 We plot")[0] is False
            and _typo_head([("Fig. S1", (0, 0, 1, 1), [{"text": "Fig. S1", "flags": 16}])], "Fig. S1 We")[0] is None
            and _typo_head(None, "Fig. S1 We plot")[0] is None)
        chk("⛔음성 _typo_head: 머리 일부만 굵음 ('Fig.' 보통 · 'S1' 굵음 · 뒤 보통) → False (머리 글자가 **다** 굵어야 한다)",
            _typo_head([("Fig.", (0, 0, 1, 1), [{"text": "Fig.", "font": "Helvetica", "flags": 0}]), ("S1 We plot", (0, 1, 1, 2), sp_r)],
                       "Fig.\nS1 We plot")[0] is False)
        extract([c1], "typo_c1", dry=True)                 # 기록에 c1 의 글이 남은 채로 —
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            globals()["why"]("typo_c2", [c2], key="f2")   # 같은 글 · 보통 글꼴 문서를 why 로 본다
        chk("⛔음성: --why 도 논문마다 기록을 비운다 — 앞 실행 (c1 · 굵은 머리) 의 같은 글이 보통 글꼴 문서 (c2) 를 캡션으로 만들지 않는다",
            "굵은 머리 캡션" not in buf.getvalue() and "최종 (extract 와 같은 길)" not in buf.getvalue())
        chk("괄호 패널 'Figure 2(a): …' (pranami2015 SI 꼴) → 캡션 · 라벨 2 · 'Table 3(b). …' → 표 3 · ⛔ 'Figure 2(a) shows …' · "
            "'Figure 2(a), (b) and (c) …' · 'Figure 2(ab): …' 는 종전대로 no_separator",
            is_caption("Figure 2(a): Distribution of D for L = 11.26, N=1000. Red curve represents a fit.") == ("figure", "2", False)
            and is_caption("Table 3(b). Lattice parameters of the relaxed cells") == ("table", "3", False)
            and [_caption_verdict(x)[1] for x in ("Figure 2(a) shows the distribution of D for all of the cells",
                                                  "Figure 2(a), (b) and (c) display the data for the cells",
                                                  "Figure 2(ab): Distribution of D for the cells")] == ["no_separator"] * 3)
        c6 = _mdoc("typo_c6.pdf", [lambda p: (_img(p, (60, 60, 540, 240)),
                                              _txt(258, "Figure 2(a): Distribution of D for L = 11.26, N=1000.")(p),
                                              _img(p, (60, 280, 540, 520)),
                                              _txt(538, "Figure 2(b): Distribution of D for a given L = 5.63, N = 125.")(p))])
        m6, _s6 = extract([c6], "typo_c6", dry=True)
        chk("패널 캡션 둘 (같은 쪽 'Figure 2(a):' · 'Figure 2(b):') → 크롭 둘 다 남는다 (같은 번호 · 본 키 f2 + 쪽 꼬리표 f2p1) · "
            "duplicate_labels",
            sorted(f["key"] for f in m6["figures"]) == ["f2", "f2p1"] and bool(m6.get("duplicate_labels")))
        # 글꼴 이름이 가려진 PDF (kahle2020 본문 'AdvOT…' 꼴) — 머리 · 뒤 글꼴 짝이 같은 문서의 글로 받은 캡션 짝과 같으면 캡션 (how doc_style)
        SCH = " Schematic of the synthetic cell stack used in this test paper."
        WS = " We show the MSD of Li in the synthetic glass at 600 K for every seed."
        d1 = _mdoc("typo_d1.pdf", [lambda p: (_img(p), _txt(318, "Fig. 1", font="tiro")(p), _txt(318, SCH, x=84)(p)),
                                   lambda p: (_img(p), _txt(318, "Fig. 2", font="tiro")(p), _txt(318, WS, x=84)(p))])
        md1, _sd1 = extract([d1], "typo_d1", dry=True, diag=(dgd := {}))
        thd = [e for s_ in dgd.get("by_src", []) for e in s_.get("typo_head", [])]
        chk("★글꼴 짝 (머리 Times · 뒤 Helvetica · 굵지 않음) 이 같은 문서의 캡션 'Fig. 1 Schematic …' 과 같으면 'Fig. 2 We show …' 도 캡션 "
            "(kahle2020 본문 그림 2 · 5 꼴) · 기록 how doc_style",
            sorted(f["key"] for f in md1["figures"]) == ["f1", "f2"] and [(e["key"], e["how"]) for e in thd] == [("f2", "doc_style")])
        d2 = _mdoc("typo_d2.pdf", [lambda p: (_img(p), _txt(318, "Fig. 1", font="cour")(p), _txt(318, SCH, x=90)(p)),
                                   lambda p: (_img(p), _txt(318, "Fig. 2", font="tiro")(p), _txt(318, WS, x=84)(p))])
        md2, _sd2 = extract([d2], "typo_d2", dry=True)
        chk("⛔음성: 문서의 캡션 짝 (Courier → Helvetica) 과 후보 짝 (Times → Helvetica) 이 다르면 본문 (f1 만)",
            [f["key"] for f in md2["figures"]] == ["f1"])
        d3 = _mdoc("typo_d3.pdf", [lambda p: (_img(p), _txt(318, "Fig. 1" + SCH)(p)),
                                   lambda p: (_img(p), _txt(318, "Fig. 2" + WS)(p))])
        md3, _sd3 = extract([d3], "typo_d3", dry=True)
        chk("⛔음성: 머리와 뒤가 같은 글꼴 (캡션도 후보도 Helvetica 한 글꼴) 은 짝 근거가 아니다 → 본문 (f1 만)",
            [f["key"] for f in md3["figures"]] == ["f1"])
        chk("_head_rest_fonts: 머리 한 글꼴 · 뒤 첫 글자 글꼴 · 구분자 '.' 는 건너뛴다 · ⛔ 머리 글꼴이 섞이면 머리 None · 머리 꼴 아님 · dl None → None",
            _head_rest_fonts([("x", None, [{"text": "Fig. 2", "font": "A"}, {"text": " We show", "font": "B"}])], "Fig. 2 We show")
            == ("A", "B")
            and _head_rest_fonts([("x", None, [{"text": "Fig. 2.", "font": "A"}, {"text": " The cell", "font": "B"}])],
                                 "Fig. 2. The cell") == ("A", "B")
            and _head_rest_fonts([("x", None, [{"text": "Fig.", "font": "A"}, {"text": " 2", "font": "C"},
                                               {"text": " We", "font": "B"}])], "Fig. 2 We") == (None, "B")
            and _head_rest_fonts([("x", None, [{"text": "Fig. 2", "font": "A"}])], "Fig. 2") == (None, None)
            and _head_rest_fonts(None, "Fig. 2 We show") == (None, None))
        # ②b 가운데 줄 — 굵기를 못 읽는 PDF 는 머리 · 뒤 글꼴 짝이 문서 캡션 짝이고 앞 줄 끝 글꼴 ≠ 머리면 나눈다 (kahle2020 그림 7 · 13 꼴)
        SC1 = " Schematic of the synthetic cell stack used in this test paper."
        DIS = "Distribution of the particle size in the mixer at 60 rpm."

        def _p1(head_font, rest_font="helv", x=84):
            return lambda p: (_img(p), _txt(318, "Fig. 1", font=head_font)(p), _txt(318, SC1, x=x, font=rest_font)(p))

        def _p2(prev_font="helv", head_font="tiro", rest_font="helv"):
            return lambda p: (_img(p), _txt(318, PR, fs=9, font=prev_font)(p), _txt(329, "Fig. 2", fs=9, font=head_font)(p),
                              _txt(340, DIS, fs=9, font=rest_font)(p))
        t11 = _mdoc("mid_t11.pdf", [_p1("tiro"), _p2()])
        pb, base, lg = _mid(t11)
        m11, _s11 = extract([t11], "mid_t11", dry=True)
        chk("★②b 머리만 있는 가운데 줄 'Fig. 2' (Times · 굵지 않음) ↵ 캡션 글 (Helvetica) · 앞 줄은 본문 꼴 (Helvetica) — 문서 캡션 'Fig. 1 …' 이 "
            "같은 짝 (Times → Helvetica) → 나눠 f2 를 자른다 · 기록 by doc_style (kahle2020 그림 7 · 13 꼴)",
            [(e["key"], e["split"], e["by"]) for e in lg] == [("f2", True, "doc_style")] and sorted(f["key"] for f in m11["figures"]) == ["f1", "f2"])
        t12 = _mdoc("mid_t12.pdf", [_p1("cour", x=90), _p2()])
        pb, base, lg = _mid(t12)
        chk("⛔음성 ②b: 문서 캡션 짝 (Courier → Helvetica) 과 가운데 줄 짝 (Times → Helvetica) 이 다르면 → 종전대로 prose_wrap (안 나눔)",
            pb == base and [(e["key"], e["split"], e["why"], e["by"]) for e in lg] == [("f2", False, "prose_wrap", None)])
        t13 = _mdoc("mid_t13.pdf", [_p1("tiro"), _p2(prev_font="tiro")])
        pb, base, lg = _mid(t13)
        chk("⛔음성 ②b: 앞 줄 끝도 머리와 같은 글꼴 (Times) 이면 머리가 따로 찍힌 근거가 아니다 → prose_wrap (안 나눔)",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f2", False, "prose_wrap")])
        t14 = _mdoc("mid_t14.pdf", [_p1("helv"), _p2(prev_font="cour", head_font="helv")])
        pb, base, lg = _mid(t14)
        chk("⛔음성 ②b: 머리와 뒤가 같은 글꼴 (문서 캡션도 가운데 줄도 Helvetica 한 글꼴 · 앞 줄만 Courier) 은 짝 근거가 아니다 → prose_wrap (안 나눔)",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("f2", False, "prose_wrap")])

        # ── 2026-12-08 크롭 고침 (lab 렌더 30 장의 실패 꼴 · litdb/_curation/crop_gaps_pages_2026_12_08) ──
        #   약한 그림 (벡터 < min_draw 인 선 · 점 그림) · '거의 백지' 문턱 · 그림 안 글 ③④⑤ · 쪽 너비 꼬리글 · 참조 이끔말.
        #   재현 줄 (⛔재현) = 고치기 전 길이 이 픽스처에서 실제로 틀렸음을 같은 함수로 보인다 (헛것을 재지 않게).
        G = globals()
        CPR = ("Composition-driven machine learning has emerged as an effective strategy for the discovery "
               "of new solid electrolytes with high ionic conductivity and good stability in practice. ") * 2
        CLC = (" The figure is drawn with vector paths only and has no embedded raster image at all, "
               "which is common for plots exported from analysis software.")

        def _box(p, r, t, fs=9):
            p.insert_textbox(fitz.Rect(*r), t, fontsize=fs)

        def _bars(p, y0, y1, x0=100, x1=400):
            """축 (가는 선) · 눈금 · 막대 셋 · 축 제목 — 벡터 3 개라 강한 판정 (≥ min_draw) 을 못 넘는 그림."""
            p.draw_line((x0, y1), (x1, y1), width=0.6)
            p.draw_line((x0, y1), (x0, y0), width=0.6)
            for x in range(x0 + 50, x1, 50):
                p.draw_line((x, y1), (x, y1 + 4), width=0.5)
            for i, f in enumerate((0.45, 0.8, 0.6)):
                bx = x0 + 40 + i * 80
                p.draw_rect(fitz.Rect(bx, y1 - f * (y1 - y0), bx + 40, y1), color=(0, 0, 0), fill=(0.3, 0.3, 0.8), width=0.5)
            p.insert_text(((x0 + x1) / 2 - 15, y1 + 16), "Time (ps)", fontsize=7)

        def _cap1(path):
            dd = fitz.open(path)
            pg = dd[0]
            bl = page_blocks(pg)
            cap = [b for b in bl if is_caption(b[4])][0]
            return dd, pg, bl, cap

        def _crop(path, slug, key):
            _GCACHE.clear()
            m, sk = extract([path], slug, dry=True)
            return {f["key"]: f for f in m["figures"]}.get(key), sk

        # W1 막대 그림 (벡터 3 · 가는 선 7) — 약한 판정으로 받는다
        w1 = _mdoc("weak_w1.pdf", [lambda p: (_box(p, (60, 40, 540, 120), CPR), _bars(p, 150, 330),
                                              _box(p, (60, 360, 540, 410), "Fig. 1. A simple bar chart with three bars." + CLC),
                                              _box(p, (60, 430, 540, 530), CPR))])
        fw1, sw1 = _crop(w1, "weak_w1", "f1")
        dd, pg, bl, cap = _cap1(w1)
        inf = {}
        _r, ni, nd = region_for(pg, tuple(merge_caption(bl, cap)[0]), "figure", bl, info=inf)
        chk("⛔재현 W1: 막대 셋 그림은 강한 판정 (이미지 0 · 벡터 3 < 6) 을 위 · 아래 다 못 넘는다 (종전 = '그래픽 없음' 으로 버림)",
            ni == 0 and nd == 3 and inf.get("side") is None)
        chk("★W1 약한 그림: 막대 셋 + 가는 축선 → 크롭 (위 · 기록 weak_gfx {ink, thin, dots, items, side, order} · ok 는 안 싣는다) · "
            "크롭이 제일 높은 막대 (y 186) 를 담고 위 본문 · 캡션은 안 담는다",
            fw1 is not None and not sw1 and set(fw1.get("weak_gfx") or {}) == {"ink", "thin", "dots", "items", "side", "order"}
            and fw1["weak_gfx"]["side"] == "up" and fw1["weak_gfx"]["order"] == "up→down" and fw1["weak_gfx"]["ink"] >= INK_STRONG
            and 110 < fw1["bbox"][1] <= 186 and fw1["bbox"][3] <= 362)
        chk("_ink_outside_text: 본문 문단 영역은 글 상자를 빼면 ≈ 0 · 막대 영역은 INK_STRONG 이상",
            _ink_outside_text(pg, fitz.Rect(60, 40, 540, 125)) < 0.005
            and _ink_outside_text(pg, fitz.Rect(100, 150, 400, 335)) >= INK_STRONG)
        dd.close()

        # W1b 선 그림 (곡선 경로 2 · 축 · 눈금 가는 선) — 구조 ≥ GFX_MIN_ITEMS · 잉크 INK_MIN–INK_STRONG 가지
        def _w1b(p):
            _box(p, (60, 40, 540, 120), CPR)
            p.draw_line((100, 330), (400, 330), width=0.6)
            p.draw_line((100, 330), (100, 150), width=0.6)
            for x in range(150, 400, 50):
                p.draw_line((x, 330), (x, 334), width=0.5)
            for c in range(2):
                p.draw_polyline([(105 + i * 7.5, 320 - 150 * (i / 39.0) ** (1.5 + c)) for i in range(40)], color=(0, 0, 0), width=1.2)
            _box(p, (60, 360, 540, 410), "Fig. 1. Two measured curves drawn as single vector paths." + CLC)
            _box(p, (60, 430, 540, 530), CPR)
        fw1b, _s = _crop(_mdoc("weak_w1b.pdf", [_w1b]), "weak_w1b", "f1")
        wb = (fw1b or {}).get("weak_gfx") or {}
        chk("★W1b 선 그림: 곡선 경로 2 (벡터 < 6) + 축 · 눈금 → 구조 GFX_MIN_ITEMS–GFX_MANY_ITEMS · 잉크 INK_MIN–INK_STRONG 로 받는다",
            fw1b is not None and GFX_MIN_ITEMS <= wb.get("items", 0) < GFX_MANY_ITEMS and INK_MIN <= wb.get("ink", 0) < INK_STRONG)

        # W6 칠한 넓이 그림 (경로 하나 · 구조 1) — 잉크만으로 (INK_STRONG) 받는다 · ⛔ 옅은 칠 (회색 235) 은 잉크 0
        def _w6(fill):
            def b(p):
                _box(p, (60, 40, 540, 120), CPR)
                p.draw_polyline([(110, 330)] + [(110 + i * 8, 330 - 120 * (1 - ((i - 20) / 20.0) ** 2)) for i in range(41)]
                                + [(430, 330)], color=None, fill=fill, closePath=True)
                _box(p, (60, 360, 540, 410), "Fig. 1. A filled area plot drawn as one closed vector path." + CLC)
                _box(p, (60, 430, 540, 530), CPR)
            return b
        fw6, _s = _crop(_mdoc("weak_w6.pdf", [_w6((0.2, 0.2, 0.6))]), "weak_w6", "f1")
        fw6w, sw6w = _crop(_mdoc("weak_w6w.pdf", [_w6((0.92, 0.92, 0.92))]), "weak_w6w", "f1")
        chk("★W6 칠한 넓이 경로 하나 (구조 1 < GFX_MIN_ITEMS) → 글 밖 잉크 ≥ INK_STRONG 로 받는다 · ⛔ 옅은 칠은 '그래픽 없음'",
            fw6 is not None and (fw6.get("weak_gfx") or {}).get("items") == 1 and fw6["weak_gfx"]["ink"] >= INK_STRONG
            and fw6w is None and [s.split("(")[0] for _k, _p, s in sw6w] == [SKIP_NO_GFX])

        # W2 ⛔음성 — 밑줄 (가는 선 1) + 글머리 네모 2 개 + 캡션 꼴 줄: 구조 근거 3 개지만 글 밖 잉크가 INK_MIN 미만
        def _w2(p):
            _box(p, (60, 40, 540, 120), CPR)
            p.insert_text((80, 170), "Highlights of the synthetic test", fontsize=9)
            p.draw_line((80, 173), (230, 173), width=0.6)
            for k, y in enumerate((200, 230)):
                p.draw_rect(fitz.Rect(80, y - 6, 84, y - 2), color=(0, 0, 0), fill=(0, 0, 0), width=0)
                p.insert_text((90, y), f"Item {k + 1} of the list", fontsize=9)
            _box(p, (60, 360, 540, 410), "Fig. 1. A caption-like line without any figure above or below." + CLC)
            _box(p, (60, 430, 540, 530), CPR)
        w2 = _mdoc("weak_w2.pdf", [_w2])
        fw2, sw2 = _crop(w2, "weak_w2", "f1")
        chk("⛔음성 W2: 밑줄 · 글머리 네모뿐인 영역 (구조 3 · 글 밖 잉크 < INK_MIN) 은 약한 판정도 못 넘는다 → '그래픽 없음'",
            fw2 is None and [(k, s.split("(")[0]) for k, _p, s in sw2] == [("f1", SKIP_NO_GFX)])

        # W3 점 그림 (지름 1.3 pt 점 300 개 · 72 dpi 잉크 < INK_MIN) — 구조 근거가 많으면 INK_FLOOR 만 넘어도 받는다 · 크롭은 점에 맞춘다
        def _w3(col):
            def b(p):
                _box(p, (60, 40, 540, 120), CPR)
                a1, a2 = 0.7548776662466927, 0.5698402909980532      # R2 준난수 (결정적)
                for i in range(300):
                    p.draw_circle((120 + 330 * ((0.5 + a1 * i) % 1), 150 + 170 * ((0.5 + a2 * i) % 1)), 0.65,
                                  color=col, fill=col, width=0)
                _box(p, (60, 340, 540, 400), "Fig. 1. Particle positions of the packed bed shown as a dot cloud." + CLC)
                _box(p, (60, 420, 540, 520), CPR)
            return b
        fw3, sw3 = _crop(_mdoc("weak_w3.pdf", [_w3((0, 0, 0))]), "weak_w3", "f1")
        chk("★W3 점 그림: 점 300 개 (구조 ≥ GFX_MANY_ITEMS) · 잉크 INK_FLOOR–INK_MIN → 크롭 · 점 구름에 맞춘다 (본문 · 캡션 안 담음)",
            fw3 is not None and (fw3.get("weak_gfx") or {}).get("dots") == 300
            and INK_FLOOR <= fw3["weak_gfx"]["ink"] < INK_MIN
            and 140 <= fw3["bbox"][1] <= 152 and 318 <= fw3["bbox"][3] <= 330 and 110 <= fw3["bbox"][0] <= 122)
        fw3w, sw3w = _crop(_mdoc("weak_w3w.pdf", [_w3((1, 1, 1))]), "weak_w3w", "f1")
        chk("⛔음성 W3: 흰 점 300 개 (구조는 같고 잉크 0) → 받지 않는다 ('그래픽 없음')",
            fw3w is None and [s.split("(")[0] for _k, _p, s in sw3w] == [SKIP_NO_GFX])

        # W4 문서 다수결 — 캡션이 그림 위인 문서 (1 · 2 쪽 이미지) 의 3 쪽 막대 그림 둘
        def _cap_at(p, y, n):
            p.insert_text((60, y), f"Fig. {n}. Results of the synthetic run number {n} with the caption above the plot.", fontsize=9)
        w4 = _mdoc("weak_w4.pdf", [lambda p: (_cap_at(p, 70, 1), _img(p, (60, 90, 540, 300)), _box(p, (60, 320, 540, 420), CPR)),
                                   lambda p: (_cap_at(p, 70, 2), _img(p, (60, 90, 540, 300)), _box(p, (60, 320, 540, 420), CPR)),
                                   lambda p: (_cap_at(p, 70, 3), _bars(p, 110, 250), _cap_at(p, 300, 4), _bars(p, 340, 480),
                                              _box(p, (60, 520, 540, 620), CPR))])
        _GCACHE.clear()
        m4, s4 = extract([w4], "weak_w4", dry=True)
        f4 = {f["key"]: f for f in m4["figures"]}
        chk("★W4 다수결: 강한 판정이 '아래' 로 통과한 문서 (1 · 2 쪽) 면 약한 그림도 아래부터 → f3 · f4 둘 다 자기 캡션 아래 막대 "
            "(기록 side down · order down→up)",
            sorted(f4) == ["f1", "f2", "f3", "f4"] and all((f4[k].get("weak_gfx") or {}).get("side") == "down"
                                                         and f4[k]["weak_gfx"]["order"] == "down→up" for k in ("f3", "f4"))
            and f4["f4"]["bbox"][1] >= 300 and f4["f3"]["bbox"][3] <= 296)
        dd = fitz.open(w4)
        pg = dd[2]
        bl = page_blocks(pg)
        c4 = [b for b in bl if b[4].startswith("Fig. 4")][0]
        wi = {}
        wr = _weak_region(pg, tuple(merge_caption(bl, c4)[0]), bl, (), ("up", "down"), 6, info=wi)
        chk("⛔재현 W4: 다수결 없이 위부터 보면 (종전 순서) f4 가 위 영역의 **f3 막대**를 잡는다",
            wr is not None and wi.get("side") == "up" and wr[0].y1 <= 296)
        dd.close()

        # W5 성긴 선 그림 (선 0.5 pt · 벡터 ≥ 6 · 백지율 0.985–0.995) — 그래픽이 걸친 크롭만 '거의 백지' 문턱을 KEEP_BLANK_GFX 로
        def _w5(col):
            def b(p):
                _box(p, (60, 40, 540, 120), CPR)
                for (x, y) in ((110, 160), (520, 160), (110, 400), (520, 400), (300, 160), (300, 400)):
                    p.draw_rect(fitz.Rect(x, y, x + 3, y + 3), color=col, width=0.3)
                for c in range(4):
                    prev = None
                    for i in range(60):
                        pt = (115 + i * 6.7, 300 + 80 * ((-1) ** c) * ((i / 60.0) ** 2) - c * 30)
                        if prev:
                            p.draw_line(prev, pt, width=0.5, color=col)
                        prev = pt
                _box(p, (60, 440, 540, 500), "Fig. 1. Four sparse curves of the strain field drawn with hairlines." + CLC)
                _box(p, (60, 520, 540, 620), CPR)
            return b
        w5 = _mdoc("weak_w5.pdf", [_w5((0, 0, 0))])
        fw5, sw5 = _crop(w5, "weak_w5", "f1")
        chk("★W5 성긴 선 그림: 백지율 0.985 초과 (종전 문턱이면 '거의 백지') · KEEP_BLANK_GFX 이하 → 남긴다 (강한 판정 · weak_gfx 없음)",
            fw5 is not None and 0.985 < fw5["blank"] <= KEEP_BLANK_GFX and "weak_gfx" not in fw5)
        fw5w, sw5w = _crop(_mdoc("weak_w5w.pdf", [_w5((1, 1, 1))]), "weak_w5w", "f1")
        chk("⛔음성 W5: 같은 그림을 흰 선으로 (벡터 ≥ 6 · 백지율 1.0) → 올린 문턱도 넘어 '거의 백지'",
            fw5w is None and [s.split("(")[0] for _k, _p, s in sw5w] == [SKIP_BLANK])
        dd = fitz.open(w5)
        pg = dd[0]
        rr = fitz.Rect(100, 150, 540, 420)
        far = fitz.Rect(60, 640, 540, 760)
        chk("_keep_blank_for: 표는 그대로 · 그래픽이 걸친 그림 크롭 · 약한 크롭은 KEEP_BLANK_GFX · ⛔ 그래픽 없는 자리는 그대로 · "
            "더 큰 keep_blank 는 안 낮춘다",
            _keep_blank_for(pg, rr, "table", 0.985) == 0.985 and _keep_blank_for(pg, rr, "figure", 0.985) == KEEP_BLANK_GFX
            and _keep_blank_for(pg, far, "figure", 0.985) == 0.985
            and _keep_blank_for(pg, far, "figure", 0.985, {"ink": 0.003}) == KEEP_BLANK_GFX
            and _keep_blank_for(pg, rr, "figure", 0.999) == 0.999)
        dd.close()

        # FT1 그림 위 긴 라벨 (낱말 꼴 산문) — ③ 이미지 안 글은 경계가 아니다
        FTL = "Operando X-ray tomography of the lithium metal anode during plating and stripping at one milliampere"
        ft1 = _mdoc("ft_ft1.pdf", [lambda p: (_box(p, (60, 40, 540, 120), CPR), _img(p, (60, 136, 540, 330)),
                                              p.insert_text((80, 152), FTL, fontsize=8),
                                              _box(p, (60, 345, 540, 400), "Fig. 1. Tomography of the anode with a long label." + CLC),
                                              _box(p, (60, 420, 540, 520), CPR))])
        f1t, _s = _crop(ft1, "ft_ft1", "f1")
        dd, pg, bl, cap = _cap1(ft1)
        gk = graphics(pg)
        lab = [tuple(b[:4]) for b in bl if b[4].startswith("Operando")]
        chk("⛔재현 FT1: 낱말 · 기하만 보는 종전 판정 (gk · words 없음) 은 그림 위 긴 라벨을 경계로 둔다",
            len(lab) == 1 and lab[0] not in _figure_text(bl, [r for _k, r in gk], pg.rect, up=True))
        chk("★FT1 ③ 그림 위 글: 라벨 낱말이 이미지 안 → 그림 안 글 · 크롭이 이미지 위끝까지 (y0 ≤ 142)",
            lab[0] in _figure_text(bl, [r for _k, r in gk], pg.rect, up=True, gk=gk, words=_page_words(pg))
            and f1t is not None and f1t["bbox"][1] <= 142)
        dd.close()
        RH = "Article | Electro-chemo-mechanics of lithium in solid state batteries"
        f1b, _s = _crop(_mdoc("ft_ft1b.pdf", [lambda p: (p.insert_text((40, 48), RH, fontsize=8), _img(p, (30, 38, 565, 300)),
                                                         _box(p, (40, 320, 555, 380), "Fig. 2 | Physical properties of the electrolyte. "
                                                              "a, Ionic conductivities. b, Conductivities at low temperature.", 8),
                                                         _box(p, (40, 400, 555, 600), CPR * 2, 8))]), "ft_ft1b", "f2")
        chk("⛔음성 FT1b ③: 잘린 이미지 배치 사각형이 쪽 맨 위 러닝헤드 (띠의 맨 바깥 줄) 를 덮어도 러닝헤드는 그림 안 글이 아니다 "
            "(크롭 y0 ≥ 49 · lu_longrh 꼴)",
            f1b is not None and f1b["bbox"][1] >= 49 and f1b["bbox"][3] >= 290)

        # FT2 벡터 틀 상자 안 글머리 목록 — 다른 그래픽 (아이콘) 을 품은 틀만 바탕
        def _ft2(icon):
            def b(p):
                p.draw_rect(fitz.Rect(60, 130, 540, 330), color=(0, 0, 0), width=0.8)
                if icon:
                    p.draw_rect(fitz.Rect(80, 150, 100, 170), color=(0, 0, 0), fill=(0.2, 0.5, 0.8), width=0.5)
                _box(p, (110, 150, 520, 220), "- Particle size distribution of the cathode active material in the mixer\n"
                                              "- Contact network between the solid electrolyte and the cathode particles")
            return b
        res = []
        for nm, icon in (("ft_ft2a.pdf", True), ("ft_ft2b.pdf", False)):
            dd = fitz.open(_mdoc(nm, [_ft2(icon)]))
            pg = dd[0]
            _GCACHE.clear()
            bl = page_blocks(pg)
            gk = graphics(pg)
            lst = [tuple(b[:4]) for b in bl if b[4].lstrip().startswith("-")]
            res.append(len(lst) == 1 and lst[0] in _figure_text(bl, [r for _k, r in gk], pg.rect, up=True, gk=gk,
                                                                words=_page_words(pg)))
            dd.close()
        chk("★FT2 ③ 아이콘을 품은 벡터 틀 안 글머리 목록 → 그림 안 글 · ⛔ 아무 그래픽도 안 품은 틀 (곁글 상자) 안 글은 아니다",
            res == [True, False])

        dd = fitz.open(_mdoc("ft_ft2c.pdf", [lambda p: (_img(p, (60, 136, 540, 330)),
                                                        _box(p, (80, 277, 520, 346), CPR + "The cells were cycled at room "
                                                             "temperature for two hundred cycles with a constant current."))]))
        pg = dd[0]
        _GCACHE.clear()
        bl = page_blocks(pg)
        gk = graphics(pg)
        par = [b for b in bl if b[4].startswith("Composition")]
        inside = sum(1 for w in _page_words(pg) if (w.y0 + w.y1) / 2 < 330) / max(1, len(_page_words(pg)))
        chk("⛔음성 FT2 ③: 낱말 대부분 (≥ ON_FIG_FRAC) 이 이미지 안이어도 블록이 이미지 밖까지 걸치면 (바탕 하나에 안 담김) 그림 안 글이 아니다",
            len(par) == 1 and par[0][3] > 333 and inside >= ON_FIG_FRAC
            and tuple(par[0][:4]) not in _figure_text(bl, [r for _k, r in gk], pg.rect, up=True, gk=gk, words=_page_words(pg)))
        dd.close()

        # FT3 ④ 패널 소제목 줄 — 그래픽 바로 아래 + 바로 밑 캡션 (뒤집은 꼴: 캡션 바로 아래 + 바로 밑 그래픽)
        SUB = "(a) Bootstrap ensemble (b) Dropout ensemble (c) Deep ensemble of models"
        UCAP = "Fig. 1. Uncertainty of three ensembles for the synthetic test."
        f3a, _s = _crop(_mdoc("ft_ft3a.pdf", [lambda p: (_box(p, (60, 40, 540, 120), CPR), _img(p, (60, 140, 540, 300)),
                                                         p.insert_text((80, 310), SUB, fontsize=8),
                                                         p.insert_text((60, 326), UCAP, fontsize=9),
                                                         _box(p, (60, 350, 540, 450), CPR))]), "ft_ft3a", "f1")
        chk("★FT3 ④ 소제목 줄 (그림 바로 아래 · 캡션 바로 위) 은 경계가 아니다 → 크롭이 이미지 (y 140–300) 와 소제목 줄을 담는다",
            f3a is not None and f3a["bbox"][1] <= 140 and f3a["bbox"][3] >= 311)
        ft3b = _mdoc("ft_ft3b.pdf", [lambda p: (p.insert_text((60, 90), UCAP, fontsize=9), p.insert_text((200, 104), SUB, fontsize=8),
                                                _img(p, (60, 110, 540, 300)), _box(p, (60, 330, 540, 430), CPR))])
        f3b, _s = _crop(ft3b, "ft_ft3b", "f1")
        chk("★FT3 ④ 뒤집은 꼴 (캡션 바로 아래 · 그림 바로 위 소제목 줄 · 캡션과 가로로 덜 겹쳐 캡션 꼬리로 안 붙는 줄) → "
            "아래 크롭이 소제목 줄부터 이미지 끝까지",
            f3b is not None and f3b["bbox"][1] <= 97 and f3b["bbox"][3] >= 300)
        dd = fitz.open(_mdoc("ft_ft3c.pdf", [lambda p: (_img(p, (60, 140, 540, 300)),
                                                        p.insert_text((60, 310), "The cells were assembled in an argon glovebox.", fontsize=9),
                                                        _box(p, (60, 318, 540, 420), CPR))]))
        pg = dd[0]
        _GCACHE.clear()
        bl = page_blocks(pg)
        gk = graphics(pg)
        one = [tuple(b[:4]) for b in bl if b[4].startswith("The cells")]
        chk("⛔음성 FT3 ④: 그림 바로 아래 한 줄 문단 + 그 밑이 본문 (캡션 · 그래픽 아님) 이면 경계 그대로",
            len(one) == 1 and one[0] not in _figure_text(bl, [r for _k, r in gk], pg.rect, up=True, gk=gk, words=_page_words(pg)))
        dd.close()

        # FT4 ⑤ 스캔 쪽 OCR 눈금 줄 (낱말 꼴 < SCAN_WORDY) — 쪽만 한 이미지라 기하 근거가 없다
        TK = "0.825V 0.76V 0.70V 0.65V 0.60V 0.55V 0.50V 0.45V"
        tkb = (100.0, 250.0, 400.0, 262.0, TK, 0, 0)
        chk("_figure_text ⑤: 스캔 쪽 (scan) 이면 숫자 눈금 줄은 그림 안 글 · ⛔ scan 아니면 (기하 근거 없음) 경계 · ⛔ 스캔 쪽 산문은 경계",
            tuple(tkb[:4]) in _figure_text([tkb], [], fitz.Rect(0, 0, 595, 791), scan=True)
            and not _figure_text([tkb], [], fitz.Rect(0, 0, 595, 791), scan=False)
            and not _figure_text([(100.0, 250.0, 400.0, 262.0, CPR[:120], 0, 0)], [], fitz.Rect(0, 0, 595, 791), scan=True))
        f5s, _s = _crop(_mdoc("ft_ft4.pdf", [lambda p: (_img(p, (0, 0, 595, 791)), _box(p, (60, 40, 540, 130), CPR),
                                                        p.insert_text((100, 260), TK, fontsize=8),
                                                        _box(p, (60, 400, 540, 450), "Fig. 5. Polarization curves of the scanned cell." + CLC),
                                                        _box(p, (60, 470, 540, 570), CPR))]), "ft_ft4", "f5")
        chk("★FT4 ⑤ 스캔 쪽 (쪽만 한 이미지 + OCR 글): 그림 가운데 눈금 줄에서 멈추지 않는다 → 크롭이 위 본문 바로 밑부터 (y0 < 200)",
            f5s is not None and f5s["bbox"][1] < 200 and f5s["bbox"][3] <= 400)

        # ── 2026-12-08 lab 고침 2 (`litdb/_curation/crop_gaps_pages_2026_12_08b/` — 합성 고침 뒤에도 실제 PDF 에서 실패한 다섯 꼴 + 짧은 옆캡션) ──
        #   L1 대각 워터마크 (kurniawan2025 f5) · L2 스캔 쪽 백지 문턱 (storakers1997 f7) · L3 두 바탕에 걸친 라벨 (kim2026 SI 13) ·
        #   L4 소제목 줄 — 캡션 틈 12.4 pt (deklerk2018 SI 4 · 5) · L5 · L6 짧은 옆캡션 (roman2026 f2 · f4 · f5 · mazhnik2019 f1).
        def _lplot(p, x0=300, x1=540, y0=150, y1=330):
            """축 (가는 선) · 눈금 · 촘촘한 잡음 곡선 둘 (벡터 2) — 강한 판정을 못 넘는 선 그림 (kurniawan2025 f5 손실 곡선 꼴)."""
            p.draw_line((x0, y1), (x1, y1), width=0.6)
            p.draw_line((x0, y1), (x0, y0), width=0.6)
            for x in range(x0 + 40, x1, 40):
                p.draw_line((x, y1), (x, y1 + 4), width=0.5)
            for c, col in enumerate(((0, 0, 0), (1, 0.5, 0.05))):
                pts = []
                for i in range(301):
                    nz = ((0.5 + 0.6180339887 * (i + 97 * c)) % 1) - 0.5
                    pts.append((x0 + 4 + i * (x1 - x0 - 8) / 300.0,
                                y0 + 10 + (y1 - y0 - 25) * (1 - math.exp(-i / 70.0)) + nz * (30 * math.exp(-i / 120.0) + 6)))
                p.draw_polyline(pts, color=col, width=0.8)

        def _l1(fig):
            def b(p):
                _box(p, (60, 40, 540, 120), CPR)
                if fig:
                    _lplot(p)
                _box(p, (60, 360, 540, 410), "Fig. 1. Loss trajectory over the training and test sets." + CLC)
                _box(p, (60, 430, 540, 530), CPR)
                pt = fitz.Point(60, 690)            # 옅은 회색 (≈ 178 · 실측 워터마크와 같은 회색) 50° · 'Manuscript' 상자가 그림을 통째로 덮는다
                p.insert_text(pt, "Accepted Manuscript", fontsize=78, color=(0.7, 0.7, 0.7), morph=(pt, fitz.Matrix(50)))
            return b
        l1 = _mdoc("lab_l1.pdf", [_l1(True)])
        fl1, sl1 = _crop(l1, "lab_l1", "f1")
        dd, pg, bl, cap = _cap1(l1)
        allw = [fitz.Rect(w[:4]) for w in pg.get_text("words")]
        rr = fitz.Rect(fl1["bbox"]) if fl1 else fitz.Rect(60, 125, 540, 355)
        chk("⛔재현 L1: 대각 워터마크 낱말 상자 (둘 · 가로 · 세로 다 60 pt 넘음) 까지 가리면 (종전 `_page_words`) 그림 영역의 글 밖 잉크가 "
            "INK_MIN 미만 (종전 = '그래픽 없음')",
            sum(1 for r in allw if r.width > 60 and r.height > 60) == 2 and _ink_outside_text(pg, rr, masks=allw) < INK_MIN)
        chk("★L1 대각 워터마크: `_page_words` 가 워터마크 낱말 둘을 빼고 `_ink_masks` 가 그 글자 상자로 가린다 → 약한 그림으로 크롭 "
            "(위 · 잉크 ≥ INK_MIN) · 크롭이 그림 (곡선 y 150–316) 을 담고 위 본문 · 캡션은 안 담는다",
            len(_page_words(pg)) == len(allw) - 2 and len(_ink_masks(pg)) > len(_page_words(pg))
            and fl1 is not None and not sl1 and (fl1.get("weak_gfx") or {}).get("side") == "up"
            and fl1["weak_gfx"]["ink"] >= INK_MIN and 81 <= fl1["bbox"][1] <= 150 and 316 <= fl1["bbox"][3] <= 358)
        dd.close()
        l1n = _mdoc("lab_l1n.pdf", [_l1(False)])
        fl1n, sl1n = _crop(l1n, "lab_l1n", "f1")
        dd, pg, bl, cap = _cap1(l1n)
        gap = fitz.Rect(60, 125, 540, 355)
        chk("⛔음성 L1: 같은 워터마크만 지나는 빈 자리 — 워터마크 칠은 글자 상자로 가려져 잉크 ≈ 0 (낱말 상자만 빼고 글자 상자로 안 가리면 "
            "워터마크 칠이 INK_MIN 넘게 잉크로 든다) → '그래픽 없음'",
            _ink_outside_text(pg, gap) < 0.002 and _ink_outside_text(pg, gap, masks=_page_words(pg)) >= INK_MIN
            and fl1n is None and [s.split("(")[0] for _k, _p, s in sl1n] == [SKIP_NO_GFX])
        dd.close()

        def _scanpix(plot, s=2):
            """쪽만 한 스캔 이미지 (흰 바탕) — plot 이면 그 안에 가는 축 · 눈금 · 사선 · 표지 12 개 (storakers1997 f7 꼴 · 백지율 ≈ 0.99)."""
            pm = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 595 * s, 791 * s), False)
            pm.clear_with(255)
            if plot:
                def R(x0, y0, x1, y1):
                    pm.set_rect(fitz.IRect(int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)), (20, 20, 20))
                R(110, 150, 111, 330)
                R(110, 329, 470, 330)
                for x in range(150, 470, 40):
                    R(x, 330, x + 1, 334)
                for i in range(120):
                    R(115 + i * 3, 160 + i * 1.4, 118 + i * 3, 161.2 + i * 1.4)
                for k in range(12):
                    R(122.5 + k * 28, 162.5 + k * 13.5, 127.5 + k * 28, 167.5 + k * 13.5)
            return pm

        def _l2(plot):
            def b(p):
                p.insert_image(fitz.Rect(0, 0, 595, 791), pixmap=_scanpix(plot), keep_proportion=False)
                _box(p, (60, 40, 540, 120), CPR)
                _box(p, (60, 360, 540, 410), "Fig. 7. Reduced mean pressure as function of the hardening exponents at spherical indentation.")
                _box(p, (60, 430, 540, 530), CPR)
            return b
        l2 = _mdoc("lab_l2.pdf", [_l2(True)])
        fl2, sl2 = _crop(l2, "lab_l2", "f7")
        dd = fitz.open(l2)
        kb = _keep_blank_for(dd[0], fitz.Rect(fl2["bbox"]), "figure", 0.985) if fl2 else None
        dd.close()
        chk("★L2 스캔 쪽 (쪽만 한 이미지 · 흰 바탕 선 그림): 백지율 0.985 초과 (종전 문턱이면 '거의 백지' — 쪽만 한 그래픽은 문턱을 안 올렸다) · "
            "KEEP_BLANK_GFX 이하 → 남긴다 · 그 크롭의 문턱 = KEEP_BLANK_GFX",
            fl2 is not None and not sl2 and 0.985 < fl2["blank"] <= KEEP_BLANK_GFX and kb == KEEP_BLANK_GFX)
        fl2n, sl2n = _crop(_mdoc("lab_l2n.pdf", [_l2(False)]), "lab_l2n", "f7")
        dd = fitz.open(_mdoc("lab_l2f.pdf", [lambda p: (p.draw_rect(fitz.Rect(0, 0, 595, 791), color=(0, 0, 0), width=1),
                                                        _box(p, (60, 40, 540, 120), CPR))]))
        _GCACHE.clear()
        chk("⛔음성 L2: 흰 스캔 (그림 없음) 은 올린 문턱도 넘어 '거의 백지' · 쪽만 한 **벡터** (쪽 틀) 는 문턱을 안 올린다",
            fl2n is None and [s.split("(")[0] for _k, _p, s in sl2n] == [SKIP_BLANK]
            and _keep_blank_for(dd[0], fitz.Rect(100, 150, 500, 330), "figure", 0.985) == 0.985)
        dd.close()

        LBL = "Current collector 20 um"

        def _l3(ext):
            def b(p):
                _img(p, (60, 140, 290, 300))
                _img(p, (310, 140, 540, 300))
                n = int((448 - 66 - fitz.get_text_length(LBL, fontsize=8)) / fitz.get_text_length(" ", fontsize=8))
                p.insert_text((66, 292), LBL + " " * n + LBL + ext, fontsize=8)   # 한 줄 = 한 블록 (왼 이미지 안 라벨 + 오른 이미지 안 라벨)
                _box(p, (60, 330, 540, 380), "Fig. 13. Cross-sectional mapping images of the two electrodes. a, PVDF electrode. "
                                             "b, c-CNF electrode.")
                _box(p, (60, 400, 540, 500), CPR)
            return b
        res3 = []
        for nm, ext in (("lab_l3.pdf", ""), ("lab_l3n.pdf", " thick layer")):
            path = _mdoc(nm, [_l3(ext)])
            f3, s3 = _crop(path, nm[:-4], "f13")
            dd = fitz.open(path)
            pg = dd[0]
            bl3, gk = page_blocks(pg), graphics(pg)
            lb = [b for b in bl3 if b[4].startswith("Current")]
            one = len(lb) == 1 and not any(fitz.Rect(r.x0 - ON_FIG_PAD, r.y0 - ON_FIG_PAD, r.x1 + ON_FIG_PAD, r.y1 + ON_FIG_PAD)
                                           .contains(fitz.Rect(lb[0][:4])) for k, r in gk if k == "img")
            res3.append((one, one and tuple(lb[0][:4]) in _figure_text(bl3, [r for _k, r in gk], pg.rect, up=True, gk=gk,
                                                                        words=_page_words(pg)), f3, s3))
            dd.close()
        chk("⛔재현 L3: 라벨 한 블록이 두 이미지에 걸쳐 어느 바탕 하나에도 안 담긴다 (종전 ③ = 경계 · 산문 꼴이라 위 영역이 거기서 멈춤)",
            res3[0][0] and res3[1][0])
        chk("★L3 ③ 두 바탕: 낱말 8 개가 다 두 이미지 안 · 두 이미지의 합이 블록을 품는다 → 그림 안 글 · 크롭이 이미지 위끝까지 (y0 ≤ 140)",
            res3[0][1] and res3[0][2] is not None and res3[0][2]["bbox"][1] <= 140 and not res3[0][3])
        chk("⛔음성 L3: 같은 줄이 오른 이미지 밖까지 이어지면 (낱말 8/10 이 이미지 안이어도) 두 바탕의 합이 블록을 못 품는다 → 경계 그대로 · 크롭 없음",
            not res3[1][1] and res3[1][2] is None)

        def _l4(capy):
            def b(p):
                _box(p, (60, 40, 540, 120), CPR)
                _img(p, (60, 140, 540, 300))
                p.insert_text((80, 310), SUB, fontsize=8)
                p.insert_text((60, capy), UCAP, fontsize=9)
                _box(p, (60, 360, 540, 460), CPR)
            return b
        res4 = []
        for capy in (336, 342):          # 소제목 줄 → 캡션 틈 ≈ 13.9 pt (LABEL_ROW_GAP 초과 · SUBCAP_CAP_GAP 안) · ≈ 19.9 pt (밖)
            path = _mdoc(f"lab_l4_{capy}.pdf", [_l4(capy)])
            f4, s4 = _crop(path, f"lab_l4_{capy}", "f1")
            dd = fitz.open(path)
            pg = dd[0]
            bl4, gk = page_blocks(pg), graphics(pg)
            sb = [b for b in bl4 if b[4].startswith("(a)")][0]
            cb = [b for b in bl4 if b[4].startswith("Fig. 1")][0]
            res4.append((cb[1] - sb[3], tuple(sb[:4]) in _figure_text(bl4, [r for _k, r in gk], pg.rect, up=True, gk=gk,
                                                                       words=_page_words(pg)), f4, s4))
            dd.close()
        chk("★L4 ④ 소제목 줄 — 캡션 틈 LABEL_ROW_GAP 초과 · SUBCAP_CAP_GAP 안 (deklerk2018 SI 4 · 5 의 12.4 pt 꼴 · 종전 12 pt 문턱이면 경계) "
            "→ 그림 안 글 · 크롭이 이미지와 소제목 줄을 담는다",
            LABEL_ROW_GAP < res4[0][0] <= SUBCAP_CAP_GAP and res4[0][1] and res4[0][2] is not None
            and res4[0][2]["bbox"][1] <= 140 and res4[0][2]["bbox"][3] >= 311)
        chk("⛔음성 L4: 캡션 틈이 SUBCAP_CAP_GAP 을 넘으면 (≈ 19.9 pt) 소제목 줄도 경계 그대로 → '영역 없음'",
            res4[1][0] > SUBCAP_CAP_GAP and not res4[1][1] and res4[1][2] is None
            and [s.split("(")[0] for _k, _p, s in res4[1][3]] == [SKIP_NO_REGION])

        SCAP = ("Figure 2. Overview of visualization platform (A) Top-down optical image of a patterned cell with Li metal "
                "electrodes. (B) Schematic of visualization-cell assembly.")

        def _l5(iy0, iy1):
            def b(p):
                _img(p, (57, iy0, 382, iy1))
                _box(p, (397, 101, 552, 170), SCAP, 7)
                _box(p, (57, 230, 300, 700), CPR * 3)
                _box(p, (310, 230, 552, 700), CPR * 3)
            return b
        res5 = []
        for nm, (iy0, iy1) in (("lab_l5.pdf", (100, 206)), ("lab_l5n.pdf", (125, 170))):
            path = _mdoc(nm, [_l5(iy0, iy1)])
            f5, s5 = _crop(path, nm[:-4], "f2")
            dd, pg, bl5, cap5 = _cap1(path)
            cr5 = merge_caption(bl5, cap5)[0]
            res5.append((cr5.height < 0.6 * cr5.width, _beside_rect(pg, tuple(cr5), bl5)[0], f5, s5,
                         _why_caption(pg, bl5, cap5, "figure")["ok"]))
            dd.close()
        chk("⛔재현 L5: 짧은 옆캡션 (높이 < 폭 × 0.6 · roman2026 f2 꼴) — 종전 `_beside_rect` 는 모양 문턱에서 바로 None",
            res5[0][0] and res5[1][0])
        chk("★L5 짧은 옆캡션: 왼쪽 이미지가 캡션을 세로로 감싼다 (y 100–206 ⊃ 캡션) → 옆 크롭 (강한 판정 · 캡션 안 담음) · --why 도 ok",
            res5[0][1] is not None and res5[0][2] is not None and not res5[0][3] and "weak_gfx" not in res5[0][2]
            and res5[0][2]["bbox"][0] <= 57 and res5[0][2]["bbox"][1] <= 100 and 382 <= res5[0][2]["bbox"][2] < 397
            and res5[0][2]["bbox"][3] >= 206 and res5[0][4])
        chk("⛔음성 L5: 옆 이미지가 캡션보다 낮게 시작하면 (y 125 > 캡션 위끝 + BESIDE_ENV_TOL) 감싸지 않는다 → 옆 영역 없음 · 크롭 없음 · "
            "--why ok 거짓",
            res5[1][1] is None and res5[1][2] is None and not res5[1][4])

        SCAP6 = "FIG. 1. Correlation between experimental Vickers hardness H and shear modulus G on different scales."

        def _scat(p, x0, y0, x1, y1, col, ink, seed=0):
            """틀 (벡터 1) + 점 45 개 + 눈금 (가는 선) — 산점도 한 칸."""
            p.draw_rect(fitz.Rect(x0, y0, x1, y1), color=ink, width=0.6)
            a1, a2 = 0.7548776662466927, 0.5698402909980532
            for i in range(45):
                u, v = (0.5 + a1 * (i + seed)) % 1, (0.5 + a2 * (i + seed)) % 1
                p.draw_circle((x0 + 8 + u * (x1 - x0 - 16), y1 - 8 - (0.7 * u + 0.3 * v) * (y1 - y0 - 16)), 0.65,
                              color=col, fill=col, width=0)
            for k in range(1, 5):
                xx = x0 + k * (x1 - x0) / 5
                p.draw_line((xx, y1), (xx, y1 - 3), width=0.4, color=ink)

        def _l6(cy0, gap, white=False):
            def b(p):
                col, ink = ((1, 1, 1), (1, 1, 1)) if white else ((0.1, 0.4, 0.8), (0, 0, 0))
                fy0 = cy0 - 45 if cy0 > 100 else 30
                _scat(p, 60, fy0, 230, fy0 + 133, col, ink)
                _scat(p, 245, fy0, 414, fy0 + 133, col, ink, 7)
                _box(p, (439, cy0, 553, cy0 + 46), SCAP6, 7)
                _box(p, (439, cy0 + 46 + gap, 553, cy0 + 400), CPR, 7)
                _box(p, (54, fy0 + 160, 414, 700), CPR * 4)
            return b
        res6 = []
        for nm, args in (("lab_l6.pdf", (145, 62)), ("lab_l6b.pdf", (40, 22)), ("lab_l6n.pdf", (145, 62, True))):
            path = _mdoc(nm, [_l6(*args)])
            f6, s6 = _crop(path, nm[:-4], "f1")
            dd, pg, bl6, cap6 = _cap1(path)
            cr6 = tuple(merge_caption(bl6, cap6)[0])
            inf6 = {}
            rf6 = region_for(pg, cr6, "figure", bl6, info=inf6)
            res6.append((_side_rect(pg, cr6, bl6, up=True, tight=True)[0], _side_rect(pg, cr6, bl6, up=False, tight=True)[0],
                         _beside_rect(pg, cr6, bl6), rf6, inf6.get("side"), f6, s6, _why_caption(pg, bl6, cap6, "figure")))
            dd.close()
        l6a, l6b, l6n = res6
        chk("★L6 짧은 옆캡션 + 벡터 산점도 (벡터 2 < min_draw · mazhnik2019 f1 꼴): 위 · 아래 빈칸은 약한 판정도 못 넘고 옆 영역이 약한 판정으로 "
            "통과 → 크롭 (weak_gfx side beside · 그림 x 60–414 · 캡션 안 담음) · --why ok · weak side beside",
            l6a[2][0] is not None and l6a[2][1] == 0 and l6a[2][2] == 2 and l6a[4] is None and l6a[5] is not None and not l6a[6]
            and (l6a[5].get("weak_gfx") or {}).get("side") == "beside" and l6a[5]["bbox"][0] <= 60 and 414 <= l6a[5]["bbox"][2] < 439
            and l6a[7]["ok"] and (l6a[7]["weak"] or {}).get("side") == "beside")
        chk("★L6b 위 · 아래 영역이 다 없고 (쪽 위끝 · 바로 밑 본문) 옆 영역만 있으면 region_for 가 그것을 돌려준다 → 약한 판정까지 가서 크롭 "
            "(종전 = '영역 없음')",
            l6b[0] is None and l6b[1] is None and l6b[3][0] is not None and l6b[3][0] == l6b[2][0] and l6b[5] is not None
            and (l6b[5].get("weak_gfx") or {}).get("side") == "beside")
        chk("⛔음성 L6: 같은 옆 그림을 흰색으로 (구조는 같고 잉크 0) → 옆 영역도 약한 판정을 못 넘는다 → '그래픽 없음' · --why ok 거짓",
            l6n[2][0] is not None and l6n[5] is None and [s.split("(")[0] for _k, _p, s in l6n[6]] == [SKIP_NO_GFX]
            and not l6n[7]["ok"])

        # M1–M3 쪽 너비 꼬리글 · 좁은 캡션 머리 (merge_caption 옆 단 막이 · COL_GUTTER)
        NC2 = ("Fig. 2 | Physical properties and ion-transport mechanism of the electrolyte. a, Ionic conductivities "
               "with different concentrations. b, Conductivities from 60 °C to −70 °C. c, Solvation environment.")
        FOOT = ("Nature Energy | Volume 9 | March 2024 | 123-130 | www.nature.com/natureenergy | Article page 5 of 12 | "
                "doi.org/10.1038/s41560")

        def _foot(beside):
            def b(p):
                _img(p, (40, 100, 290, 400))
                _box(p, (40, 410, 290, 470), NC2, 7)
                _box(p, (305, 60, 555, 200), CPR, 8)
                _box(p, (305, 210, 555, 380), CPR, 8)
                if beside:
                    _box(p, (305, 390, 555, 760), CPR * 2, 8)
                p.insert_text((40, 451), FOOT, fontsize=8)
            return b
        mrs = []
        for nm, bs in (("mg_m1.pdf", False), ("mg_m2.pdf", True)):
            dd, pg, bl, cap = _cap1(_mdoc(nm, [_foot(bs)]))
            mrs.append(merge_caption(bl, cap)[0])
            dd.close()
        chk("⛔재현 M1: 옆 단 글이 없으면 캡션 바로 밑 쪽 너비 줄은 (종전대로) 캡션 꼬리로 붙는다 → 합친 캡션이 옆 단까지 (x1 > 450)",
            mrs[0].x1 > 450)
        chk("★M2 옆 단 글 (캡션과 같은 높이 · 가로로 COL_GUTTER 넘게 떨어짐) 과 겹치는 쪽 너비 줄은 캡션 꼬리가 아니다 → 왼 단에 머문다",
            mrs[1].x1 < 292)
        HD = "Figure 1 | Synthetic composite"
        hx = 40 + fitz.get_text_length(HD, fontname="hebo", fontsize=9)
        dd, pg, bl, cap = _cap1(_mdoc("mg_m3.pdf", [lambda p: (   # 쓰는 차례 = 나머지 → 본문 → 머리 (머리가 따로 한 블록이 된다)
            p.insert_text((hx + 2.5, 419.5), "cathode at three loadings and two pressures.", fontsize=9),
            _box(p, (40, 425, 290, 470), "The body of the caption continues here with more words about every panel."),
            p.insert_text((40, 420), HD, fontsize=9, fontname="hebo"))]))
        mr = merge_caption(bl, cap)[0]
        chk("★M3 좁은 머리 블록 'Figure 1 | Synthetic composite' + 같은 줄 나머지 (따로 한 블록 · 간격 2.5 pt < COL_GUTTER · 위로 0.5 pt) "
            "→ 아래 본문은 그대로 붙는다 (같은 줄 나머지는 옆 단이 아니다)",
            cap[4].startswith("Figure 1 |") and cap[2] < 175 and mr.y1 >= 445)
        dd.close()
        e2e = _mdoc("mg_m4.pdf", [_foot(True)])
        fm, _s = _crop(e2e, "mg_m4", "f2")
        old = G["COL_GUTTER"]
        try:
            G["COL_GUTTER"] = 1e9                  # 옆 단 막이를 끈 종전 길
            fm0, _s0 = _crop(e2e, "mg_m4", "f2")
        finally:
            G["COL_GUTTER"] = old
        chk("★M4 끝에서 끝: 두 단 쪽 왼 단 그림 f2 → 이미지 위끝까지 크롭 (y0 ≤ 102) · ⛔재현 막이를 끄면 합친 캡션이 두 단이 되어 못 자른다",
            fm is not None and fm["bbox"][1] <= 102 and (fm0 is None or fm0["bbox"][1] > 102))

        # R1 참조 이끔말 — '(cf. ↵ Figure S5: …' 는 본문 속 참조 (clausnitzer SI 꼴)
        RL = "The interface resistance grows with the number of cycles in all of the cells (cf."
        pb, base, lg = _mid(_mdoc("mid_r1.pdf", [lambda p: (_img(p), _txt(318, RL + "\nFigure S5: 0% Al-LCO). The same trend holds for "
                                                                         "the other cells.")(p))]))
        chk("★R1 앞 줄이 '(cf.' 로 끝나면 가운데 'Figure S5: …' 를 나누지 않는다 (기록 why=ref_lead)",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("fS5", False, "ref_lead")])
        pb, base, lg = _mid(_mdoc("mid_r1b.pdf", [lambda p: (_img(p), _txt(318, RL, fs=9)(p),
                                                             _txt(329, "Figure S5:", fs=9, font="hebo")(p),
                                                             _txt(329, " 0% Al-LCO). The same trend holds.", fs=9, x=104)(p))]))
        chk("★R1 굵은 머리 'Figure S5:' 여도 (굵기 근거와 상관없이) '(cf.' 뒤면 안 나눈다",
            pb == base and [(e["key"], e["split"], e["why"]) for e in lg] == [("fS5", False, "ref_lead")])
        chk("_mid_ref_lead: '(cf.' · 'cf.' · 'see' · 'see also' · 'e.g.,' · 'i.e.' · 'viz.' · 'compare' · '(cp.' 끝 ○ · "
            "⛔ 문장 끝 · 'shown in' · 'oversee.' · 'the sea' · 빈 줄 · None ×",
            all(_mid_ref_lead(s) for s in ("growth of the layer (cf.", "as before, cf.", "for details see", "see also",
                                           "other oxides, e.g.,", "the same, i.e.", "the phases, viz.", "compare", "the trend (cp."))
            and not any(_mid_ref_lead(s) for s in ("of the bulk phase.", "the curves shown in", "we oversee.", "near the sea", "", None)))

        # Y1 진단 길 (--why · --why_gaps) 이 약한 판정을 같은 재료로 싣는가
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            G["why"]("weak_w1", [w1])          # 이 함수 안에 같은 이름의 지역 변수 (why = 막이 사유 글) 가 있어 모듈 함수로 부른다
            G["why"]("weak_w2", [w2])
        out = buf.getvalue()
        chk("why: 약한 판정 통과 · 탈락 줄 (글 밖 잉크 · 선 · 점 · 구조) 과 최종 줄의 '약한 그림 (위 …)' 을 찍는다",
            "약한 판정 통과 (글 밖 잉크" in out and "약한 판정 탈락 (글 밖 잉크" in out and "· 약한 그림 (위 · 방향 다수결은 extract 만)" in out)
        res = []
        for path in (w1, w2):
            dd, pg, bl, cap = _cap1(path)
            _GCACHE.clear()
            res.append(_why_json(_why_caption(pg, bl, cap, "figure")))
            dd.close()
        j1, j2 = res
        chk("_why_json: 통과 = ok · weak {재료 + side} · 위 쪽 weak.ok · ⛔ 탈락 = ok 거짓 · 맨 위 weak 없음 · 위 쪽 weak.ok 거짓",
            j1["ok"] and j1.get("weak", {}).get("side") == "up" and (j1["up"].get("weak") or {}).get("ok") is True
            and not j2["ok"] and "weak" not in j2 and (j2["up"].get("weak") or {}).get("ok") is False)
        dn = _gap_detail("found_now", {"now": {"src": "a.pdf", "page": 3, "bbox": [1, 2, 3, 4],
                                               "weak_gfx": {"side": "up", "ink": 0.3, "thin": 6, "dots": 0}}})
        dn0 = _gap_detail("found_now", {"now": {"src": "a.pdf", "page": 3, "bbox": [1, 2, 3, 4]}})
        dg = _gap_detail("crop_no_graphics", {"captions": [{"src": "a.pdf", "page": 1, "graphics_on_page": 3, "graphics_above": 1,
                                                            "up": {"img": 0, "draw": 2, "weak": {"ink": 0.001, "thin": 1, "dots": 0,
                                                                                                 "ok": False}},
                                                            "down": {"img": 0, "draw": 0}}]})
        chk("_gap_detail: found_now 에 약한 그림 재료 · ⛔ 약한 그림이 아니면 그 말이 없다 · crop_no_graphics 는 쪽마다 잉크 · 선 · 점 (있는 쪽만)",
            dn.endswith("· 약한 그림 (up · 잉크 0.3 · 선 6 · 점 0)") and "약한 그림" not in dn0
            and "위 영역 img0/draw2 (잉크 0.001 · 선 1 · 점 0)" in dg and dg.endswith("아래 img0/draw0"))

    print(f"\nselftest: {ok} 통과 / {fail} 실패")
    return 1 if fail else 0


def audit_one(m, slug_dir, files=True):
    """figures.json 한 편 → `--audit` 의 한 줄 재료 + 번호 공백 키 (`--why_gaps` 가 같은 판정을 쓴다 · 2026-12-02 에 audit 에서 떼어냄).

    반환 {slug, main, si, tab, flags, gap_keys, zero} — gap_keys = 번호 구멍의 그림 키 ('f5' · 'fS8' · 1..최대 사이만 · 끝 번호 아님) ·
    zero = 색인에 그림 · 표가 하나도 없다. files=False 면 PNG 바이트를 안 읽는다 (중복 크롭 깃발만 빠진다 — `--why_gaps` 는 안 쓴다).
    ⛔ 못 하는 것: 그림 번호 구멍만 본다 (표 · 도식 · 장-항 번호 · 끝 번호는 안 센다 — 그건 추출 때 missing_labels 가 본다).
    """
    figs = m.get("figures", [])
    slug = m.get("slug", Path(slug_dir).name)
    main = [r for r in figs if r["kind"] != "table" and not r["label"].startswith("S")]
    si = [r for r in figs if r["kind"] != "table" and r["label"].startswith("S")]
    tab = [r for r in figs if r["kind"] == "table"]
    flags = []
    if not figs:
        flags.append("그림 0개 — 캡션을 못 찾음 (원고형 PDF: 캡션이 뒤쪽 "
                     "'Figure captions' 절에 몰려 있거나 / OCR 이 심하게 깨졌거나)")
    if not main and si:
        flags.append(f"본문 없이 SI {len(si)}장뿐")

    def gaps(lst, pre=""):
        # 번호 구멍은 **그림 번호** 에만 뜻이 있다.  글 · 식 크롭 (kind text · equation) 의 라벨은 쪽 번호와
        # 값이 섞인 긴 숫자열이라 (예: 'p2728-dry-0p59-expansion-0p550' → 27,280,590,550) 번호로 읽으면
        # range() 가 수백억이 되어 MemoryError 로 --audit 전체가 죽는다 (2026-11-12 정본에서 실제로 남).
        # ⇒ kind 가 figure 이고 라벨이 그림 번호 꼴 ('3' · '3a' · 'S5') 인 것만 센다.
        ns = sorted({int(mm.group(1)) for r in lst if r.get("kind") == "figure"
                     for mm in [re.fullmatch(r"S?(\d{1,3})[A-Za-z]?", str(r.get("label", "")))] if mm})
        if not ns:
            return []
        return [f"{pre}{k}" for k in range(1, max(ns)) if k not in ns]
    g = gaps(main) + gaps(si, "S")
    if g:
        flags.append("번호 구멍 " + ",".join(g[:6]) + ("…" if len(g) > 6 else ""))
    # ⚠ '거의 백지' 검사는 뺐다 (2026-08-06 실물 확인): 추출 단계가 이미 blank > 0.985 를
    #   버리므로, audit 이 0.965 로 잡던 건 **성긴 선그래프뿐**이었다 — 실제로 열어 보니
    #   liu2013 f4(3점 직선)·fujimura2013 f2(아레니우스 산점도) 전부 정상 크롭.
    #   경보가 다 거짓이면 진짜를 가린다.
    tall = [r["key"] for r in figs if r["kind"] != "table"
            and r.get("w") and r["h"] / r["w"] >= 4.5]
    if tall:
        flags.append("극단 세로비 " + ",".join(tall[:4]))
    dg = dup_groups(slug_dir) if files else []
    if dg:
        flags.append(f"중복 크롭 {sum(len(g) - 1 for g in dg)}장 "
                     + ",".join(g[0].name for g in dg[:3]) + " (--dedupe)")
    # 항목 둘이 **같은 파일**을 가리키는 경우 — 파일은 하나뿐이라 --dedupe 가 못 잡는다.
    # (webapp 은 그림을 두 번 그리고 파일명→키 사전에서는 하나가 지워진다)
    seen_f = {}
    for r in figs:
        if r.get("file"):
            seen_f.setdefault(r["file"], []).append(r.get("key"))
    shared = {f: ks for f, ks in seen_f.items() if len(ks) > 1}
    if shared:
        flags.append("한 파일을 여러 항목이 가리킴 "
                     + ",".join(f"{f}({'/'.join(map(str, ks))})"
                                for f, ks in list(shared.items())[:2]))
    return {"slug": slug, "main": len(main), "si": len(si), "tab": len(tab), "flags": flags,
            "gap_keys": [f"f{x}" for x in g], "zero": not figs}


def audit():
    """이미 잘라둔 것 전체 점검 — 53편을 눈으로 다 볼 수는 없으니 **의심스러운 것만** 띄운다.

    잡아내는 것
      · 그림 0개                     → 캡션 형식이 특이하거나 스캔 PDF
      · 번호 구멍 (Fig 1,2,4 …)      → 그 번호를 놓쳤다 (전면 그림·캡션 아래 배치 등)
      · 본문 없이 SI 만              → SI 오분류(원소기호 Si 등) 또는 본문 PDF 누락
      · 거의 백지 (그림만, blank ≥ 0.965) → 영역을 잘못 잡았다 (표는 원래 흰 바탕이라 제외)
      · 극단 세로비 (h/w ≥ 4.5)      → 두 그림을 한 장에 물었을 수 있다
      · 중복 크롭 (바이트 동일)      → 그 번호 중 하나는 안 잘렸다 (`--dedupe` 로 정리)
    """
    rows, warn = [], 0
    for j in sorted(OUT_ROOT.glob("*/figures.json")):
        try:
            m = json.loads(j.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print(f"⛔ {j.parent.name}: figures.json 을 못 읽는다")
            warn += 1
            continue
        a = audit_one(m, j.parent)
        rows.append((a["slug"], a["main"], a["si"], a["tab"], a["flags"]))
        warn += bool(a["flags"])

    print(f"=== 점검: {len(rows)}편 · 그림 "
          f"{sum(r[1] for r in rows)}(본문) + {sum(r[2] for r in rows)}(SI) + "
          f"{sum(r[3] for r in rows)}(표)\n")
    print(f"{'slug':<48} 본문  SI  표   확인할 것")
    for slug, nm, ns, nt, flags in rows:
        mark = "⚠" if flags else " "
        print(f"{mark} {slug[:46]:<46} {nm:>4} {ns:>3} {nt:>3}   {'; '.join(flags)}")
    ok = sum(1 for r in rows if not r[4])
    print(f"\n깨끗 {ok}편 / 확인 필요 {len(rows)-ok}편")
    print("※ '번호 구멍'은 대개 정상이다 — 전면 그림, 캡션이 그림 아래인 배치, PDF 에 그림이")
    print("  아예 안 들어간 쪽. 해당 논문만 --slug <slug> --clean 으로 다시 돌려 보고 판단한다.")
    return 0


def drop_blank(slug, apply_it=False):
    """사람이 **확정한** 백지 슬롯의 PNG 만 지운다 (2026-08-25 codex E 판정).

    규칙 — 이 셋이 이 함수의 존재 이유다:
      · 대상은 `content_status == "blank_confirmed"` 뿐이다. 자동 분류인
        `blank_candidate` 는 **절대 지우지 않는다** (unreviewed 삭제 금지).
      · manifest 행은 남긴다. 파일이 사라져도 슬롯이 있었다는 사실은 남아야 한다.
      · `--apply` 없이는 지우지 않는다 (이중 의도).

    ⛔ 이 함수가 못 하는 것: 백지인지 아닌지 **판단하지 않는다.** 사람이
      figures.json 에서 `blank_confirmed` + `reviewed:true` 로 바꿔 둔 것만 따른다.
    """
    if not slug:
        raise SystemExit("⛔ --drop-blank 는 slug 가 필요하다")
    d = OUT_ROOT / slug
    fj = d / "figures.json"
    if not fj.is_file():
        raise SystemExit(f"⛔ {fj} 가 없다")
    meta = json.loads(fj.read_text(encoding="utf-8"))
    figs = meta.get("figures", [])
    cand = [f for f in figs if f.get("content_status") == "blank_candidate"]
    conf = [f for f in figs if f.get("content_status") == "blank_confirmed"]
    unrev = [f for f in conf if not f.get("reviewed")]
    if unrev:
        raise SystemExit(
            f"⛔ blank_confirmed 인데 reviewed 가 아닌 슬롯 {len(unrev)}건 "
            f"({', '.join(f.get('slot_id', f.get('label', '?')) for f in unrev[:6])}) — "
            "사람이 열어본 표시 없이 확정만 바뀌었다. 삭제하지 않는다.")
    print(f"{slug}: 슬롯 {len(figs)} · 백지후보 {len(cand)}(검토대기, 대상 아님) "
          f"· 확정 {len(conf)}(삭제 대상)")
    if not conf:
        print("  삭제할 것 없음 — 확정은 사람만 한다 (figures.json 의 "
              "content_status 를 blank_confirmed 로, reviewed 를 true 로).")
        return 0
    n = 0
    for f in conf:
        p = d / f.get("file", "")
        if apply_it and p.is_file():
            p.unlink()
            n += 1
        f["artifact_retained"] = bool(not apply_it)
        f["digest_included"] = False
    if apply_it:
        fj.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"  PNG {n}건 삭제 · manifest 행 {len(conf)}건은 그대로 남겼다")
    else:
        print(f"  (dry) --apply 를 붙이면 PNG {len(conf)}건을 지운다. 행은 남는다.")
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="논문 PDF 에서 그림·표를 캡션 기준으로 잘라 litdb/figures/<slug>/ 에 넣는다.")
    # nargs="+" 와 append 를 같이 — `--pdf a.pdf b.pdf` (글로브 `01.*.pdf`) 와
    # `--pdf a.pdf --pdf b.pdf` 둘 다 되게. 글로브가 2개를 잡으면 두 번째가
    # 위치인수로 새서 usage 오류가 났다 (2026-08-06 1저자 신고).
    ap.add_argument("--pdf", action="append", nargs="+", metavar="PDF",
                    help="본문 PDF. 여러 개면 그냥 이어 쓰거나 글로브 (SI 는 파일명에 sup/SI 가 있으면 S 번호로)")
    ap.add_argument("--slug", help="litdb/papers/<slug>.md 의 slug")
    ap.add_argument("--inbox", action="store_true",
                    help="litdb/inbox/ 를 훑어 digest 와 자동 매칭 (기본은 매칭표만, --run 이면 실행)")
    ap.add_argument("--run", action="store_true", help="--inbox 에서 실제로 추출까지")
    ap.add_argument("--inbox_dir", default="", help="inbox 위치를 바꿔서 (기본 litdb/inbox)")
    ap.add_argument("--only", default="", help="--inbox · --why_gaps · --fill_gaps 에서 slug 에 이 문자열이 든 것만")
    ap.add_argument("--skip-done", action="store_true",
                    help="--inbox 에서 이미 figures.json 이 있는 논문은 건너뛴다")
    # ⚠ 기본값을 None 으로 두고 아래에서 모드별로 푼다 — 덱(--slides)은 **쪽 통째로** 렌더라
    #   같은 3000 px 를 쓰면 21장에 11 MB 가 된다(2026-08-25 실측). repo 에 커밋하는 파일이므로
    #   덱 기본은 1600 px. 사용자가 명시하면 그 값이 이긴다.
    ap.add_argument("--dpi", type=int, default=None, help="기본: 논문 300 · 덱(--slides) 150")
    ap.add_argument("--maxpx", type=int, default=None,
                    help="긴 변 픽셀 상한. 0 이면 --dpi 그대로. 기본: 논문 3000 · 덱(--slides) 1600")
    ap.add_argument("--dry", action="store_true", help="파일 안 쓰고 표만 출력")
    ap.add_argument("--clean", action="store_true", help="기존 <slug> 폴더를 지우고 새로")
    ap.add_argument("--force_clean", action="store_true",
                    help="'되살릴 수 없는 그림' 가드(원본 빠짐 + 손작업 manual_crop·recrop)를 넘긴다 — "
                         "--clean · --inbox --run · --refresh --apply 공통 (정말 버릴 때만)")
    ap.add_argument("--audit-src", dest="audit_src", action="store_true",
                    help="남의 논문 그림이 섞였는지 점검 (그림의 src ↔ 논문 제목 대조)")
    ap.add_argument("--audit", action="store_true",
                    help="이미 잘라둔 것 전체 점검 (구멍·백지·SI만 등 의심스러운 것만)")
    ap.add_argument("--dedupe", action="store_true",
                    help="바이트 동일 중복 크롭을 정리 (기본 미리보기, --apply 로 실제 삭제)")
    ap.add_argument("--selftest", action="store_true",
                    help="자체 점검 (양성 + 음성 경로)")
    ap.add_argument("--refresh", action="store_true",
                    help="추출기를 고친 뒤 **장수가 달라지는 논문만** 골라 재추출 (--apply 로 실행)")
    ap.add_argument("--refresh_timeout", type=float, default=REFRESH_TIMEOUT, metavar="SEC",
                    help=f"--refresh 에서 편 하나의 dry 비교 제한 (초 · 기본 {REFRESH_TIMEOUT:g} · 0 이하는 거부) — 편마다 자식 프로세스에서 돌고, "
                         "죽거나 넘은 편은 '비교 못 한 편' 으로 남긴다 (나머지로 표를 내고 반환 5)")
    ap.add_argument("--apply", action="store_true", help="--refresh 에서 실제로 덮어쓴다 · --fill_gaps 에서 실제로 더한다 · --dedupe · --drop-blank")
    ap.add_argument("--suggest", action="store_true",
                    help="그림 없는 digest × 미매칭 PDF 후보표 (pdf_map.tsv 채우기용)")
    ap.add_argument("--why", action="store_true",
                    help="--slug 과 함께: 각 캡션이 왜 살았는지/버려졌는지 좌표째로")
    ap.add_argument("--why_key", default="",
                    help="--why 와 함께: 그 키 (figures.json 의 key · 예 f2 · fS3 · t2-1) 캡션만 · 성공해도 앞뒤 블록 · 그래픽까지")
    ap.add_argument("--why_gaps", action="store_true",
                    help="빠진 그림 묶음 진단 (읽기만): --audit 의 번호 구멍 중 digest 가 그 번호를 다루는 논문 + 그림 0 개 논문을 "
                         "--inbox_dir 의 PDF 로 --why 처럼 본다 → litdb/_curation/crop_gaps_why_<날짜>.json (--only · --slug 로 좁힌다)")
    ap.add_argument("--why_out", default="",
                    help="--why_gaps 보고 파일 경로 (기본 litdb/_curation/crop_gaps_why_<YYYY_MM_DD>.json · 그림 · digest 폴더 안은 거부)")
    ap.add_argument("--why_pages", default="",
                    help="--why_gaps 에서 캡션 · 후보 줄이 있는 실패 키의 쪽을 표시를 그려 JPEG 로 이 폴더에 (80 dpi · 그림 · digest 폴더 안은 거부)")
    ap.add_argument("--pdf_roots", nargs="+", default=None, metavar="DIR",
                    help="--why_gaps 에서 원본과 다른 듯한 쪽 PDF 와 같은 이름 파일을 이 폴더들에서 찾아 저장 행과 대조 (relink 후보)")
    ap.add_argument("--pdf_find", action="store_true",
                    help="--why_gaps --pdf_roots 에서 이름만이 아니라 내용 (digest 머리의 DOI · 제목 · 첫 2 쪽 글) 으로도 원본 후보를 찾는다")
    ap.add_argument("--relink_apply", action="store_true",
                    help="--why_gaps --pdf_roots 에서 확인된 원본 (저장 행 대조 통과) 으로 --inbox_dir (링크만 든 폴더) 의 링크를 바꿔 건다")
    ap.add_argument("--find_timeout", type=float, default=FIND_TIMEOUT, metavar="SEC",
                    help=f"--why_gaps --pdf_roots 에서 후보 한 장의 읽기 · 대조 제한 (초 · 기본 {FIND_TIMEOUT:g} · 0 이면 제한 없음) — "
                         "넘으면 끊고 '시간 초과 · 대조 안 함' 으로 남긴다 (링크 안 건다)")
    ap.add_argument("--fill_gaps", action="store_true",
                    help="빠진 것만 채우는 다시 자르기: --why_gaps 와 같은 대상 중 지금 추출기가 자르는 빠진 키만 figures.json · PNG 에 더한다 "
                         "(기본 미리보기 · --apply 로 쓴다 · 있는 행 · 손작업은 안 건드린다 · --only · --slug 로 좁힌다)")
    ap.add_argument("--fill_out", default="",
                    help="--fill_gaps 보고 파일 경로 (기본 litdb/_curation/crop_gaps_fill_<YYYY_MM_DD>.json · 그림 · digest 폴더 안은 거부)")
    ap.add_argument("--slides", action="store_true",
                    help="발표 덱(PPT→PDF): 캡션이 없으므로 **슬라이드 1장 = 그림 1장**으로 렌더 "
                         "(litdb/talks 용. --slug --pdf 와 함께)")
    ap.add_argument("--drop-blank", dest="drop_blank", action="store_true",
                    help="사람이 blank_confirmed 로 확정한 슬롯의 PNG 만 지운다. "
                         "manifest 행은 남는다. 실제 삭제에는 --apply 도 필요.")
    ap.add_argument("--nup", type=int, default=1,
                    help="한 쪽에 슬라이드 N 장인 인쇄 자료집을 나눈다 (심포지엄 자료집은 "
                         "대개 2). 라벨이 <쪽>a/<쪽>b 가 된다. --slides 와 함께.")
    a = ap.parse_args()
    if a.pdf:                       # [[a,b],[c]] → [a,b,c]
        a.pdf = [x for grp in a.pdf for x in grp]
    if a.dpi is None:               # 모드별 기본값 (위 주석 참고)
        a.dpi = 150 if a.slides else 300
    if a.maxpx is None:
        a.maxpx = 1600 if a.slides else 3000

    if a.selftest:
        return selftest()

    if a.audit_src:
        return audit_src()

    if a.audit:
        return audit()

    if a.dedupe:
        return dedupe(apply_it=a.apply)

    if a.why_gaps:                  # --slug 보다 먼저 (아래 --slug 자동 PDF 탐색 · 추출 길로 새지 않게)
        box = Path(a.inbox_dir).expanduser() if a.inbox_dir else INBOX
        if not box.is_dir():
            raise SystemExit(f"⛔ {box} 가 없다 — --inbox_dir 로 PDF 폴더를 가리킨다 (랩 WSL: ~/litdb-api/litdb/inbox)")
        return why_gaps(box, only=a.only, slug=a.slug, out_path=a.why_out or None, dpi=a.dpi, maxpx=a.maxpx,
                        pages_dir=Path(a.why_pages).expanduser() if a.why_pages else None, roots=a.pdf_roots,
                        find=a.pdf_find, relink_apply=a.relink_apply, find_timeout=a.find_timeout)
    if a.why_pages or a.pdf_roots or a.pdf_find or a.relink_apply:
        print("⚠ --why_pages · --pdf_roots · --pdf_find · --relink_apply 는 --why_gaps 와만 쓴다 — 이번 실행에서는 무시한다")

    if a.fill_gaps:                 # --slug 보다 먼저 (why_gaps 와 같은 까닭 — 자동 PDF 탐색 · 통째 추출 길로 새지 않게)
        box = Path(a.inbox_dir).expanduser() if a.inbox_dir else INBOX
        if not box.is_dir():
            raise SystemExit(f"⛔ {box} 가 없다 — --inbox_dir 로 PDF 폴더를 가리킨다 (랩 WSL: ~/litdb_gap_inbox · ~/litdb-api/litdb/inbox)")
        return fill_gaps(box, only=a.only, slug=a.slug, out_path=a.fill_out or None, dpi=a.dpi, maxpx=a.maxpx,
                         apply_it=a.apply)

    if a.drop_blank:
        return drop_blank(a.slug, apply_it=a.apply)

    if a.refresh:
        box = Path(a.inbox_dir).expanduser() if a.inbox_dir else INBOX
        if not box.is_dir():
            raise SystemExit(f"⛔ {box} 가 없다 — --inbox_dir 로 지정")
        return refresh(box, apply_it=a.apply, dpi=a.dpi, maxpx=a.maxpx, force=a.force_clean, timeout=a.refresh_timeout)

    if a.suggest:
        box = Path(a.inbox_dir).expanduser() if a.inbox_dir else INBOX
        if not box.is_dir():
            raise SystemExit(f"⛔ {box} 가 없다 — --inbox_dir 로 지정")
        return suggest(box)

    if a.inbox:
        box = Path(a.inbox_dir).expanduser() if a.inbox_dir else INBOX
        if not box.is_dir():
            # litdb/inbox/ 는 .gitignore 대상이라 clone 한 머신에는 없다 (2026-08-06 실측).
            # PDF 가 있을 만한 곳을 뒤져 후보를 알려준다 — WSL 이면 보통 윈도 Downloads.
            cands, seen = [], set()
            for base in [Path.home(), Path("/mnt/c/Users"), Path("/mnt/d")]:
                if not base.is_dir():
                    continue
                try:
                    for f in base.glob("*/[Dd]ownload*/*.pdf"):
                        if f.parent not in seen:
                            seen.add(f.parent); cands.append(f.parent)
                    for f in base.glob("*/*.pdf"):
                        if f.parent not in seen:
                            seen.add(f.parent); cands.append(f.parent)
                except (PermissionError, OSError):
                    pass
            msg = [f"⛔ {box} 가 없다.",
                   "   litdb/inbox/ 는 .gitignore 대상이라 clone 한 머신에는 안 따라온다.",
                   "   ① PDF 를 거기에 모으거나  ② --inbox_dir 로 있는 곳을 가리킨다:",
                   "        litfig --inbox --inbox_dir '/mnt/c/Users/<계정>/Downloads'"]
            if cands:
                msg.append("\n   PDF 가 보이는 폴더 (개수순):")
                for d in sorted(cands, key=lambda p: -len(list(p.glob('*.pdf'))))[:8]:
                    msg.append(f"      {len(list(d.glob('*.pdf'))):>4}개  {d}")
            raise SystemExit("\n".join(msg))
        assign, orphan = match_inbox(box)
        if a.only:
            assign = {k: v for k, v in assign.items() if a.only.lower() in k.lower()}
        if a.skip_done:
            assign = {k: v for k, v in assign.items()
                      if not (OUT_ROOT / k / "figures.json").exists()}
        print(f"=== inbox 매칭: 논문 {len(assign)}편 / 짝 못 찾은 PDF {len(orphan)}개\n")
        for slug, v in sorted(assign.items()):
            warn = "  ⚠ 본문 후보 2개 이상 — 표를 보고 아닌 건 --pdf 로 따로 돌린다" \
                   if len(v["main"]) > 1 else ""
            print(f"  {slug}  [{v['why']}]{warn}")
            for p in v["main"]:
                print(f"      본문 {_show(p, box)}")
            for p in v["si"]:
                print(f"      SI   {_show(p, box)}")
        if orphan:
            print("\n--- 짝 못 찾음 (digest 가 없거나 제목이 많이 다른 것)")
            for p, si in orphan[:30]:
                print(f"  {'SI ' if si else '본문'} {_show(p, box)}")
            if len(orphan) > 30:
                print(f"  … 외 {len(orphan)-30}개")
        if not a.run:
            print("\n※ 매칭표만 냈다. 실제로 자르려면 뒤에 --run 을 붙인다:")
            print("     python3 tools/litdb/extract_figures.py --inbox --run")
            return 0
        print()
        guarded = []
        for i, (slug, v) in enumerate(sorted(assign.items()), 1):
            pdfs = [str(p) for p in v["main"] + v["si"]]
            print(f"[{i}/{len(assign)}] {slug}")
            # ⛔ 이 경로엔 가드가 없었다 (2026-09-27) — 손작업·빠진 원본이 있으면 이 논문만 건너뛴다.
            lost, hand = clean_blockers(slug, pdfs)
            if (lost or hand) and not a.force_clean:
                names = ", ".join(f for f, _w in (hand + lost)[:3])
                print(f"   ⛔ 건너뜀 — 지우면 되살릴 수 없는 그림: 손작업 {len(hand)} · 원본 빠짐 "
                      f"{len(lost)} ({names}{' …' if len(hand) + len(lost) > 3 else ''})\n")
                guarded.append(slug)
                continue
            shutil.rmtree(OUT_ROOT / slug, ignore_errors=True)
            try:
                meta, skipped = extract(pdfs, slug, dpi=a.dpi, maxpx=a.maxpx, relto=box)
            except Exception as e:                 # 한 편이 깨져도 나머지는 계속
                print(f"   ⛔ 실패: {type(e).__name__}: {e}\n")
                continue
            _report(slug, meta, skipped, dry=False)
            print()
        if guarded:
            print(f"⛔ 손작업·빠진 원본 때문에 건너뛴 논문 {len(guarded)}편 — 목록은 "
                  "`--slug <slug> --clean` 으로, 정말 버릴 때만 `--force_clean`.")
        return 0 if _write_sources_index() else 3

    if a.slug and not a.pdf:
        # 에이전트가 경로를 안 찾아도 되게: slug 만 주면 스스로 찾는다.
        #   litdb/inbox/ → 채팅 업로드 폴더 순으로, 먼저 걸리는 곳에서 쓴다.
        roots = pdf_roots(a.inbox_dir)
        near = []
        for box in roots:
            found, _o = match_inbox(box)
            v = found.get(a.slug)
            if v:
                a.pdf = [str(q) for q in v["main"] + v["si"]]
                print(f"※ PDF 자동 탐색 성공 [{v['why']}] — {box}")
                for q in v["main"] + v["si"]:
                    print(f"   {_show(q, box)}")
                break
            near += [k for k in found if a.slug.split("_")[0] in k]
        if not a.pdf:
            raise SystemExit(
                f"⛔ '{a.slug}' 의 PDF 를 못 찾았다. 뒤진 곳:\n"
                + "".join(f"     {d}\n" for d in roots)
                + "   --pdf 로 직접 주거나, 어디에 있는지 --inbox --inbox_dir <폴더> 로 확인한다.\n"
                + (f"   비슷한 slug: {', '.join(sorted(set(near))[:3])}\n" if near else ""))

    if not a.pdf or not a.slug:
        raise SystemExit(
            "⛔ --pdf 와 --slug 가 둘 다 필요하다 (또는 --inbox 로 자동 매칭).\n"
            "   ⚠ <slug> 는 자리표시자다 — litdb/papers/ 의 실제 파일 이름을 넣는다. 예:\n"
            "     python3 tools/litdb/extract_figures.py --inbox            # 뭐가 뭔지 먼저 보기\n"
            "     python3 tools/litdb/extract_figures.py --inbox --run      # 전부 자르기\n"
            "     python3 tools/litdb/extract_figures.py --clean \\\n"
            "         --slug kraft2017_lattice_polarizability_argyrodite_Li6PS5X \\\n"
            "         --pdf 'litdb/inbox/31. Influence of Lattice Polarizability….pdf'")
    for p in a.pdf:
        if not Path(p).exists():
            raise SystemExit(f"⛔ PDF 없음: {p}")
    if a.clean and not a.dry:
        lost, hand = clean_blockers(a.slug, a.pdf)
        if (lost or hand) and not a.force_clean:
            raise SystemExit(_clean_refusal(lost, hand))
        shutil.rmtree(OUT_ROOT / a.slug, ignore_errors=True)

    if a.why:
        return why(a.slug, a.pdf, key=a.why_key or None)

    if a.slides:
        if len(a.pdf) > 1:
            raise SystemExit("⛔ --slides 는 덱 1개만 받는다 (덱마다 슬라이드 번호가 다르다).")
        meta, skipped = extract_slides(a.pdf[0], a.slug, dpi=a.dpi,
                                       dry=a.dry, maxpx=a.maxpx, nup=a.nup)
        _report(a.slug, meta, skipped, a.dry)
        if not a.dry and not _write_sources_index():
            return 3
        return 0

    meta, skipped = extract(a.pdf, a.slug, dpi=a.dpi, dry=a.dry, maxpx=a.maxpx)
    _report(a.slug, meta, skipped, a.dry)
    if not a.dry:
        # ⚠ --inbox --run 경로만 이걸 부르고 있었다 — 논문 하나를 --slug/--pdf 로 자르면
        #   litdb/figures/_sources.json 이 그 논문만 빠진 채 낡는다 (2026-08-05 발견).
        #   웹앱 배지는 figures.json 을 직접 읽어 영향 없지만, 출처 색인은 어긋난다.
        if not _write_sources_index():
            return 3                     # 그림은 잘랐다 · 색인만 거부 (일부만 보이는 폴더 의심)
    return 0


if __name__ == "__main__":
    sys.exit(main())
