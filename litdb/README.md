# 📚 LITDB — 문헌 단일 시스템 (**SE·DFT 축 + DEM·MPM 축, 두 트랙**)

> **앞으로 논문은 여기서만 본다.** 여러 곳(db/literature, kb/papers, db/properties, Excel)에 흩어진 문헌을 한 곳에서 생각·참고·비교하기 위한 통합 MD 시스템.

## 왜 트랙이 둘인가
`INDEX.md` 는 argyrodite 전해질 축이라 접촉역학·MPM·건식전극 digest 가 들어갈 자리가
없다. 그래서 한때 64편이 **어느 인덱스에도 없었다**(open_items #7). 축을 나눠 그 구멍을
닫았고, 한 분모로 세면 “159편 중 98편 미언급” 같은 **가짜 미결**이 나온다
(`comparison_vs_ours.md:8`). 분리는 실측 근거가 있는 결정이다 — 합치지 말 것.

⚠ 이 표의 **편수는 적지 않는다.** 손으로 쓴 수는 반드시 낡는다(README 자신이 세 번 틀렸다).
현재값은 `python3 tools/litdb/build_index.py --check` 로 본다.

## 폴더 구조 (실물)
| 파일/폴더 | 트랙 | 역할 |
|---|---|---|
| `papers/<slug>.md` | 공통 | **논문 1편 = digest 1개.** 표준 양식 = `papers/_TEMPLATE.md` |
| `INDEX.md` | SE·DFT | 마스터 표. **손으로 쓴 분석 산문** — 자동 append 금지(`_INDEX_proposals.md` 머리말) |
| `INDEX_DEM.md` | DEM·MPM | `tools/litdb/build_index.py` **생성물** — 손편집 금지, 고칠 게 있으면 도구를 고치고 재생성 |
| `INDEX_DEM_snapshot_2026-07-16.md` | DEM·MPM | 동결본. 정본은 `INDEX_DEM.md` |
| `_INDEX_proposals.md` | 공통 | INDEX 승격 **대기열**. ⛔ 여기서 INDEX 로 옮기는 것은 **사람이 한다** |
| `our_dft_baseline.md` | SE·DFT | 우리 comp1/modelc DFT 기준값 — 이 축 모든 비교의 기준점 |
| `our_dem_baseline.md` | DEM·MPM | ⛔ **아직 값이 없다**(자리표시). 그 파일 §2–3 참조 |
| `comparison_vs_ours.md` | SE·DFT | 문헌 물성 ↔ 우리 DFT **차이 + 적용 인사이트** (축 A–L) |
| `comparison_vs_ours_DEM.md` | DEM·MPM | 같은 것의 DEM 판 (축 A–G) |
| `INDEX_ZN.md` | Zn 배터리 | `tools/litdb/build_index.py` **생성물** (2026-12-21 · topics.json 태그 `Zn-battery`) — 손편집 금지 |
| `comparison_vs_ours_Zn.md` | Zn 배터리 | 문헌 ↔ **우리 계획** (우리 계산은 아직 없다 · 계획 = Zn 트랙 허브 §2) · 보고량 ①–⑦ 표 |
| `talks/` | 공통 | 학회 **발표덱** digest + `README.md`(3단 인용 등급). ⚠ 논문 수에 합산하지 않는다 |
| `surveys/` | 공통 | 주제 서베이 2편 (Nd 치환 54편 · halogen-rich MD 셋업) |
| `concepts/` | 공통 | 논문이 아닌 개념 정리 (예: `dos_vbm_efermi_methods.md`) |
| `figures/<slug>/` | 공통 | **논문 PDF 에서 잘라낸 그림·표** + `figures.json`·`_sources.json`. 아래 §🖼 참고 |
| `inbox/` | 공통 | 아직 안 먹인 PDF 대기함 (`litfig --inbox` 가 읽는다) |
| `topics.json` | 공통 | 주제 태그 **손 큐레이션** — /literature 칩의 유일한 출처 |
| `pdf_map.tsv` | 공통 | slug ↔ PDF 파일명 예외 대응(자동 매칭이 틀리는 것만) |
| `positioning_vs_geodict.md` · `yonsei_dtbl_lab_triage_2026.md` | 공통 | 단발 조사 문서 |

⛔ `properties/*.md` 는 **없다.** 물성 교차표는 `db/properties/` 의 원장(JSON/CSV)이
맡는다 — 지위(status·citable·prohibitions)가 붙는 곳이 거기라서다.

### papers/ 에 논문이 아닌 것이 두 종류 섞여 있다 (규약)
- `<slug>__seminar_*.md` = 그 digest 의 **동반 발표대본**(2026-08-28 규약). 본체에서
  링크되고, digest 로 세지 않는다(`webapp/data.py:list_papers` 가 제외). `talks/` 와
  다른 점: 저 폴더는 **남의 학회 발표**, 이쪽은 **우리가 그 논문을 발표한 대본**이다.
- 묘비 스텁 = `# → superseded by …` 3줄. 논문이 합쳐졌을 때 옛 slug 를 살려 두는 것.

## 논문 "먹이는" 워크플로우  (= `litdb-curator` 에이전트)
**트리거: PDF 업로드 후 "논문 에이전트 실행해줘"** (또는 "이 논문 litdb에 넣어줘", "이 논문 정리해줘", "feed this paper")
→ 에이전트가 **(1) 백그라운드로 digest 저장** + **(2) 사용자에게 자세히·체계적으로 설명** + **(3) 질문 답변(토론)**. digest 깊이 기준 = `papers/zuo2022_chlorination_cathode_interface.md` (논문 정독 수준, 분량 무관).
1. PDF 업로드 → 트리거 발화
2. 에이전트가 `_TEMPLATE.md` 양식으로 `papers/<slug>.md` 생성. 특히:
   - **DFT 방법** — code·functional·pseudo·k-points·supercell·U·vdW·무질서 처리
   - **Figure set** — 각 그림이 무엇을 보여주나 + 우리가 참고할 점
   - **Post-processing** — 어떤 후처리(NEB/Bader/COHP/grand-potential…)를 어떻게 적용·기록했나
   - **우리 DFT 대비** — 같은 점 / 다른 점 / 왜
   - **적용 인사이트** — 내 연구에 어떻게 쓰나
3. **트랙을 먼저 정한다.** SE 면 `INDEX.md` status → ✅ + `comparison_vs_ours.md`,
   DEM 이면 `python3 tools/litdb/build_index.py` 재생성 + `comparison_vs_ours_DEM.md`.
   실물(PDF)을 아직 못 봤으면 어느 INDEX 도 아니고 `_INDEX_proposals.md` 대기열이다.
   (⛔ `properties/` 는 없다 — 물성 원장은 `db/properties/`)
4. 사용자와 인사이트 공유 → 합의된 결론만 deck/paper로

## 🔋 Zn 배터리 축 — 카드 더하는 법 (2026-12-21 · 논문 스레드가 이대로 따른다)

> 세 번째 축. 채정 트랙 (수계 Zn–I₂ · ZnSO₄ · MOF-808 코팅 셀룰로스 분리막 · 바인더 PVDF → PAA) 의 DFT · MD 계산 설계용.
> 허브 = `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` (계획 §2 · 요청 = §5 의 프롬프트). **SE 축 (`INDEX.md`) · DEM 축 (`INDEX_DEM.md`) 에 섞지 않는다.**
> 그 밖의 규칙 (가지 · push · 크롭 · status.tsv · 커밋 꼴) 은 `_curation/README.md` 와 같다 — 여기는 Zn 축에서 **다른 것만** 적는다.

1. **카드** — `papers/<slug>.md` (`_TEMPLATE.md` 양식 · slug = `<1저자성><년>_<주제 낱말>` · type = `DFT` · `MD` · `DFT+MD` · `exp` · `mixed` · `review` 중 하나).
   Zn 축 카드에는 **§ '계산 설계용 방법' 절**을 꼭 넣고 아래 칸을 다 채운다 — 원문에 없으면 `없음` 이라고 적는다 (지어내지 않는다):
   - code · 판 / 범함수 · 기저 · ECP (Zn · I) / 분산 보정 / 용매 모형 (implicit · explicit · 무엇 · 유전율)
   - 덩어리 모형 — 고분자 토막 길이 n · 끝 마감 · 전하 · COOH 대 COO⁻ 상태 · Zn²⁺ 첫 껍질 물 개수
   - 'binding · exchange · desolvation · adsorption energy' 의 **정확한 반응식과 기준 상태** (Zn 원자 대 Zn²⁺ · 수화 대 맨 이온 · E 대 G · BSSE · 부호 약속)
   - ESP 등치면 (au · e/bohr³) · 색 눈금 단위 (kcal/mol · eV · au) / NEB · 투과 모형 / MD (역장 · 상자 · 농도 · 시간 · RDF · 배위수 정의 · 첫 극소 자름 거리)
   - IR · Raman 띠 배정 (cm⁻¹ · 측정인지 계산인지)
   - 보고 값 — 그림에서만 읽은 값은 `figure-read ≈` (CURATOR_BRIEF 의 [판독] 표지와 같은 뜻 · 둘 다 써도 된다)
   그림은 크롭 PNG 를 Read 로 보고 쓰고, **본 그림 / 안 본 그림을 나눠 적는다**.
2. **태그 (축 소속)** — `topics.json` 맨 아래 slug 항목을 **덧붙인다** (남의 항목은 안 건드린다 · 충돌하면 두 쪽 다 살리고 `python3 -m json.tool litdb/topics.json` 로 확인):
   ```json
   "<slug>": {"topics": ["Zn-battery"], "gloss": "① 무엇을 계산했나 ② 어떤 정의 · 기준으로 ③ 우리 계획 §2 의 어느 보고량에 쓰나", "caution": "우리 문맥으로 옮길 때 걸리는 것 (없으면 뺀다)"}
   ```
   이 태그 하나가 축을 정한다 — 낱말로 추측하지 않는다. 태그가 붙으면 `INDEX_DEM.md` 생성 표 · SE/DEM 비교 분모에서 자동으로 빠진다.
3. **인덱스** — `INDEX.md` 에 적지 않는다. `python3 tools/litdb/build_index.py` 로 `INDEX_ZN.md` 를 재생성 (같이 재생성되는 `INDEX_DEM.md` 도 그대로 커밋) → `python3 tools/litdb/build_index.py --check` 가 rc 0 이고 "Zn 배터리 축 … ✅" 줄이 나와야 한다. `INDEX_ZN.md` 는 손편집 금지 · rebase 충돌이 나면 도구로 다시 만든다. `SIZE_EFFECT_SLUGS` 에는 더하지 않는다.
4. **비교** — `comparison_vs_ours_Zn.md` §1 의 해당 보고량 표 (① 결합 · 교환 ② 탈용매화 ③ ESP ④ 요오드종 ⑤ 투과 ⑥ 분광 ⑦ MD) 에 slug 를 백틱으로 단 행을 **덧붙인다** (한 논문이 여러 표에 들 수 있다 · 칸 6 개 · 칸 안 `|` 는 `\|`). '우리 계획과 비교' 칸 = 허브 §2 의 그 줄과 같은 점 / 다른 점 → 설계에 반영할 것. 방법 선택 교훈은 §2 표에 한 줄. `--check` 의 '비교문서 편입' ZN 줄이 그 slug 를 센다.
5. **status.tsv 열쇠** — `Zn-1` … `Zn-6` = 1 순위 6 편 (요청 순서: Liu 2025 NML · Choi 2026 AEM · Wei 2022 Energy Adv. · Cao 2025 EES · Wei 2026 ChemSusChem · Zhu 2025 Small) · 발견 검색에서 고른 것은 `Zn-7` 부터 (`N-` 번호와 섞지 않는다).
6. **값 규율** — 문헌 수치는 소환값 · 우리 db 값과 섞지 않는다. Zn 트랙에는 우리 계산값이 아직 없다 — '우리 값' 칸을 만들지 않는다.

## 🧂 소듐 이온전지 축 — 카드 더하는 법 (2026-12-30)

> 네 번째 축. SIB 트랙의 DFT · MLIP 계산 설계용. 허브 = `kb/projects/sib_dft_mlip_track_2026_12_30.md` (프롬프트 §3) · 받을 목록 = `_curation/to_get_sib_2026_12_30.md`.
> 규칙은 위의 Zn 배터리 축과 같다. 여기는 **다른 것만** 적는다.

1. **태그** `"topics": ["SIB"]` → `python3 tools/litdb/build_index.py` 가 `INDEX_SIB.md` 를 만든다 · `--check` 에서 "소듐 이온전지 축 … ✅" 줄이 나와야 한다.
   글자는 대문자 `SIB` 그대로 · 카드와 같은 커밋에서 · 다른 축 태그와 함께 붙이지 않는다. 카드 머리에도 `> 축 = **SIB** (topics.json 태그 SIB · INDEX_SIB.md · comparison_vs_ours_SIB.md)` 한 줄.
   읽기 사이트 (`lit-reader`) 의 SIB 항목도 이 태그로 묶는다 (사용자 2026-12-30) — 축 id `sib` · 장 넷 (`sib-reduction` · `sib-solvation` · `sib-sei` · `sib-model`) 과 번호 배정은 허브 §3 의 프롬프트에 있다.
2. **카드의 § '계산 설계용 방법'** 에 꼭 채울 칸 (원문에 없으면 `없음`):
   - code · 판 / 범함수 · 기저 · 분산 보정 / 용매 모형 (유전율 · 반지름)
   - 덩어리 — Na⁺ 하나에 용매 몇 개 · 음이온이 들었나 · 전하와 스핀 · 구조를 고른 법
   - 환원 전위 — 정확한 반응식 (전자 수 · Na⁺ 가 붙은 채인가) · 기준 전극과 그 절대값 (Na/Na⁺ · Li/Li⁺ · SHE) · E 인가 G 인가 · 온도와 표준 상태
   - 분해 반응식 · 생성물 · 기체 · 장벽 (단위 그대로) / 녹는 에너지의 반응식 · 잰 용해도 (단위 · 온도 · 용매)
   - MLIP — 학습 자료 (무엇을 몇 개 · 어떤 범함수) · 전하를 다루는 법 · 검증 오차 · 상자 · 시간 · 밀도 · 배위수 정의
   - NMR 이동 (핵 · 기준 물질 · 용매) · XPS 결합 에너지 (보정 기준) / 연속체 논문은 지배 식 · SEI 반응식 · 매개변수 표 (잰 값인가 맞춘 값인가)
3. **비교** — `comparison_vs_ours_SIB.md` 의 해당 표에 slug 를 백틱으로 단 행을 덧붙인다. 우리 계산값은 아직 없다 — '우리 값' 칸을 만들지 않는다.
4. **status.tsv 열쇠** — `SIB-1` … `SIB-47` = 받을 목록의 번호. 발견 검색에서 더한 것은 `SIB-48` 부터.
5. 공개 저장소다 — 카드에는 그 논문 이야기만 쓰고, 어느 원고에 쓰려는지는 적지 않는다.

## 통합 대상 (흩어져 있던 기존 DB → 점진 흡수)
- `db/literature/` : argyrodite_computational_littable.csv, argyrodite_dft_littable.csv, refs.json, 개별 MD 7편(damore/fadillah/lee/li/pustorino/sundar/zhao)
- `db/properties/` : **literature_tensions_audit.json**, oxidation_stability.json, electronic/elastic/eos/diffusion.json
- `kb/papers/` : verified_refs_2026_05.md, computational_methods_draft.md, narrative_with_literature_steps.md …
> 흡수 원칙: 각 항목을 해당 `papers/<slug>.md` 로 옮기고(물성 원장이 필요하면
> `db/properties/`), 출처 파일은 INDEX 에 "통합됨"으로 표기.

## status 범례
✅ digest 완료 · ⬜ PDF만(미digest) · 📄 Excel 메타만

## 🗨️ Q&A 로깅 (recurring)
슬라이드·결과를 보며 나온 질문은 **해당 주제 MD의 "🗨️ Q&A 로그" 섹션**에 누적:
- 산화/ESW 관련 → `comparison_vs_ours.md`
- 특정 논문 관련 → 그 논문 `papers/<slug>.md` 의 §Q&A
**트리거: "Q&A 작성해줘"** (또는 "이 q&A도 적어놔줘") → 직전 질문/답을 자동으로 해당 MD의 "🗨️ Q&A 로그"에 항목 추가.

## 🖼 논문 그림 크로핑 (figures/)
논문을 읽을 때 PDF 를 따로 열지 않게, **캡션을 앵커로 그림·표를 잘라** 저장한다.

처음 한 번만 — Ubuntu 24.04(WSL)는 PEP 668 로 시스템 pip 이 막혀 있어 **venv** 를 쓴다:
```bash
python3 -m venv ~/.venvs/litdb && ~/.venvs/litdb/bin/pip install -q pymupdf pillow
echo "alias litfig='~/.venvs/litdb/bin/python3 ~/Yonghoon-DEM-DFT/tools/litdb/extract_figures.py'" >> ~/.bashrc
source ~/.bashrc
```

**그다음부터는 이 두 줄이면 끝난다** — `litdb/inbox/` 를 훑어 digest 와 자동으로 짝지어 준다:
```bash
litfig --inbox          # 어느 PDF ↔ 어느 논문인지 표만
litfig --inbox --run    # 실제로 자르기 (--skip-done 로 이어서)
```
**하위 폴더까지 훑는다** — 논문을 `★ 랩실 논문/`·`DEM 논문/`·교수님별로 나눠 뒀어도 그대로 찾는다.
inbox 가 다른 데 있으면 `--inbox_dir '/mnt/c/Users/<계정>/Desktop/읽어야되는 논문'`.

매칭 앵커는 ① digest 메타의 `inbox #NN` ↔ 파일명 앞 번호 ② 제목 토큰 겹침(**IDF 가중** —
`batteries` 같은 흔한 말은 증거로 안 친다) ③ **PDF 1쪽 본문**(출판사 해시 파일명
`admi…suppmat.pdf` 대응). `Sup)`/`SI`/`ESI`/`mmc` 는 SI 로 보고 같은 논문에 묶는다.

> **원본 PDF 는 repo 에 없다.** `litdb/inbox/` 가 .gitignore 대상이라 digest 는 경로만
> 적어둘 뿐 실물은 각자 로컬에만 있다. 그래서 `--inbox --run` 이 `litdb/figures/_sources.json`
> 에 **slug → 원본 PDF(inbox 상대경로)** 를 남긴다 — 다른 머신에서도 폴더 구조만 같으면
> `--inbox_dir` 하나로 다시 찾는다.

한 편만 콕 집을 때 — ⚠ `<slug>` 는 **자리표시자**다. `litdb/papers/` 의 실제 파일 이름을 넣는다:
```bash
litfig --clean \
    --slug kraft2017_lattice_polarizability_argyrodite_Li6PS5X \
    --pdf "litdb/inbox/31. Influence of Lattice Polarizability….pdf" \
    --pdf "litdb/inbox/31. Sup) Influence of Lattice Polarizability….pdf"
```
- 출력: `litdb/figures/<slug>/fig_3.png` · `tab_S1.png` · `figures.json`
- SI PDF 로 넘긴 것과 `Supplementary Fig. 1` 형태의 캡션은 **자동으로 S 번호**가 된다.
- **임베디드 이미지 추출이 아니라 영역 렌더**다 — 벡터 그림(ACS/RSC 다수)도 똑같이 나온다.
- 오탐(본문의 "Figure 3 shows …" 문단)은 ① 구두점 규칙 ② 그래픽 존재 검증 두 겹으로 막는다.
- 기본 300 dpi (긴 변 3000 px 상한) + PNG 재압축. 그림 1장 ≈ 250 KB — 슬라이드에 바로 써도 된다.
- **자동으로 안 붙는 것**: digest 제목이 원제를 의역했으면 토큰이 안 겹친다. 문턱을 낮추면
  다른 데서 오탐이 터지므로(실측) **`litdb/pdf_map.tsv` 에 예외만 손으로 적는다**
  (`<slug><TAB><파일명 일부>`, 어떤 앵커보다 우선). 채울 후보는 도구가 뽑아 준다:
  `litfig --suggest --inbox_dir "<폴더>"` → 그대로 붙이고 틀린 줄만 지운다.
- **점검**: `litfig --audit` — 잘라둔 것 전체에서 의심스러운 것만 (그림 0개 / 번호 구멍 /
  본문 없이 SI만 / 극단 세로비). '번호 구멍'은 대개 정상이다(전면 그림·PDF 에 그림 없음).
  진단이 필요하면 `litfig --slug <slug> --why` 로 캡션별 판정을 좌표째로 본다.

**현황** — ⚠ 숫자를 여기 손으로 적지 않는다. 2026-08-06 판("112편 / 1,593장 / 432 MB")은
2026-09-09 실측에서 전부 틀렸고, 그 사이 아무도 못 따라갔다. 지금 값은 도구에게 묻는다:
`litfig --audit` (그림 쪽) · `python3 tools/litdb/build_index.py --check` (digest·편입 쪽).

> 추출기를 고친 뒤에는 **전체 재생성 대신 `--refresh`** 를 쓴다 — 장수가 달라지는 논문만
> 골라 다시 뽑아 히스토리가 필요한 만큼만 는다. (실측: 스캔본 판정 수정으로 20편에서
> +126장, 줄어든 논문은 0편.)

**아직 안 되는 것 (원리상 한계)**
- **원고형 PDF** — 투고 원고는 그림이 뒤에 몰려 있고 캡션은 `Figure captions` 절에 목록으로
  따로 있다. "캡션 위/아래를 자른다"가 성립하지 않는다 (실측: kim2026_charge_engineered_cnf,
  본문 0장 / SI 35장 — SI 는 정상 문서라 잘 나왔다). 그런 논문은 출판본 PDF 를 쓰면 된다.
- OCR 이 심하게 깨진 옛 스캔본 — 키워드 철자는 관대하게 받지만(F19→Fig) 캡션 자체가
  글자로 안 남아 있으면 방법이 없다.

> 실제로 돌려보고서야 드러난 버그 4개 — 같은 실수를 반복하지 않도록 남긴다:
> ① `\bsup` 이 "**Sup**erionic" 을 잡아 본문 11편이 통째로 SI 번호가 됐다
> ② 그림 **안**의 축 라벨이 크롭 경계로 잡혀 son2025 본문 5장이 통째로 유실됐다
> ③ `id(page.parent)` 캐시 키가 문서 간 **주소 재사용**으로 충돌 — 배치에서만 앞 논문의
>    그래픽이 뒤 논문에 새어 결과가 실행 순서에 따라 달라졌다(단독 실행으론 재현 불가)
> ④ 연도를 안 봐서 `Minnmann_2021` 이 `minnmann2024` digest 에 100% 로 붙었다
> ⑤ 옛 스캔 저널의 OCR 이 `Fig.` 를 **`F19.`** 로 읽어(i→1, g→9) 캡션을 하나도 못 찾았다
> ⑥ 스캔본은 **쪽 전체가 이미지 1장**이라, 겹침 판정의 분모를 그래픽 넓이로만 잡으면
>    그림 영역이 정확해도 "쪽의 12%" 를 못 넘어 버려졌다 — min(그래픽, 영역) 으로 고쳤다

**webapp 연동** — digest 본문에서 그림을 `Fig. 3`, `Fig. 5e`, `Table S1` 형태로 언급하면
문헌 화면에서 자동으로 링크가 걸리고, 마우스를 올리거나 **드래그**하면 오른쪽 여백에 그림이 뜬다.
문서 맨 아래에는 그림 카드가 쫙 깔린다 (클릭 → 큰 창 → 저장). "그림 3"·"Fig3" 표기는 안 잡힌다.

그림을 누르면 **두 가지를 구분해서** 보여준다:
- 📄 **논문 캡션 (원문)** — PDF 에서 그대로 가져온 caption
- 📝 **우리 digest 정리** — ① `## Figure set` 표의 그 그림 행 ② 그 그림을 다루는 본문 절 제목

digest 를 쓸 때 `## 10. Figure set` 표를 채워두면(`| Fig | 내용 | 우리 활용 |`) 그게 그대로
그림 주석이 된다. 그 주석을 누르면 digest 본문의 그 줄로 점프한다(옵시디언식).

> ⚠ 저작권: 여기 있는 건 **남의 논문 그림**이다. repo 를 공개로 돌릴 일이 생기면 `litdb/figures/`
> 를 먼저 지운다(`litdb/inbox/` 의 PDF 원본은 이미 .gitignore 대상). 규모가 커지면
> (지금 112편 432 MB · .git 은 재생성 이력 때문에 1 GB 대) PNG 만 .gitignore 하고 `figures.json` 만 추적하는 쪽으로 바꾼다
> — 그때는 `--inbox --run` 한 번이면 각자 로컬에서 그대로 복원된다.

## 📐 개념/방법 노트 (concepts/)
- `concepts/dos_vbm_efermi_methods.md` — DOS·PDOS 계산(수식), VBM 절대비교 불가+정렬, 절연체 E_F smearing artifact (코드 재현 포함). 슬라이드 21/24/25 방어용.
