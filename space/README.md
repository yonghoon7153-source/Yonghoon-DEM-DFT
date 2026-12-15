# 우주배터리 — 독립 웹앱

우주배터리 트랙 (1저자 = 사용자) 의 사이트다. DFT 웹앱 (`webapp/`) 과 **따로** 돈다 — 그 웹앱에 끼우지 않는다 (사용자 2026-11-29 *"독립적인 웹앱으로 구성해서 독립 host로"*).

| 파일 | 무엇 |
|---|---|
| `index.html` | 화면 한 장 (임무 · 셀 · 모듈 · 로드맵 · 근거). claude.ai 공유 페이지 규약대로 `<head>` 없는 조각이다 |
| `data/atlas.json` | 데이터 — **손으로 고치지 않는다**. `python3 tools/space/build_atlas.py` 가 기획 원문 · 읽기 목록 · 허브 문서에서 만든다 |
| `themes/hud.css` · `themes/hud.js` | SF 화면 (HUD 관제) — `serve.py` 가 `/sf` 주소에서 `index.html` 위에 덧씌운다. 원본 화면 (`/`) 과 claude.ai 공유 페이지는 그대로 (사용자 2026-12-15 'A 맘에 든다 · 5300 에도') |
| `serve.py` | 연구실 PC 등에서 자기 포트로 띄우는 작은 서버 (표준 라이브러리) |

## 띄우기

```bash
python3 tools/space/build_atlas.py        # 데이터 다시 만들기 (원문 해시가 다르면 멈춘다)
python3 space/serve.py                    # http://127.0.0.1:5300 · SF 화면은 /sf (예 /sf#mission) · 다른 포트는 --port
python3 space/serve.py --selftest         # 서버 시험 (폴더 밖 경로 거부 포함)
python3 tools/space/build_atlas.py --check   # 지금 데이터가 원문과 맞나
```

- **사용자 PC (WSL) 는 `space` 한 단어** — 정본 `tools/claude/dev_aliases.sh` (`dft` 와 같은 꼴): 브랜치 `SPACE_BRANCH` (없으면 `DFT_BRANCH`) 를 받아 `space/` 만 `~/.space-site` 로 꺼내고 127.0.0.1:5300 에 띄운 뒤 브라우저를 연다 · 작업 트리는 안 건드린다 (`FETCH_HEAD` 도 안 쓴다 — `dftpull` 과 안 엉킨다) · 끄기 `spacestop`.
  대피 기간 (사이트가 대피 브랜치에만 있을 때) 은 `export SPACE_BRANCH=<대피 브랜치>` · 2026-11-29 대피 동안은 `.bashrc` 의 '대피 다리' 블록이 대신한다 (복귀 카드 `kb/projects/handoff_2026_11_25_evacuation.md` §7).
- 'A 와 B — 무엇을 얻고 무엇을 잃나' 는 첫 화면이 아니라 A · B 의 '자세히 보기' 로 여는 페이지다 (주소 끝 `#ab` 로 바로 열린다 · 사용자 11-29).
- 공유 페이지 (claude.ai · 비공개로 시작 · 공유는 페이지의 Share 메뉴): https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR
- 같은 망에 열 때만 `--host 0.0.0.0` — 바깥에 공개할지는 사용자가 정한다 (인증 · HTTPS 없음).

## 못 하는 것

- 우리 계산 결과값은 싣지 않는다 — 기획 · 문헌 · 가지 지도까지다. 기획 수치는 기획의 1차 모델 계산이다 (계산기는 방열판 식 하나만 다시 계산해 기획 숫자와 대조한다).
- 근거 주장의 상태 (VERIFIED 등) 는 기획이 매긴 것이다 — 우리 확인이 아니다.
- 우리가 원문을 직접 읽고 낸 판정은 따로 붙는다 ('우리 원문 대조' · 출처 = 읽기 목록 항목의 `our_check` · 그 digest 의 `## 우주 임무 관점`). 두 판정을 섞지 않는다 — 판정 어휘 · V 번호 · claim 목록 · digest 유무가 안 맞으면 `build_atlas.py` 가 만들지 않는다.
- 다른 가지 (dem · bms · 전기화학) 는 그 가지를 받아 둔 repo 에서만 내용을 읽는다. 없으면 커밋 해시만 보인다.
