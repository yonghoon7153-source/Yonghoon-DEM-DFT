# GU 두 회신 재현 — 우리 스크립트 (2026-12-22)

대조표 `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md` 의 '우리 재현' 열이 쓰는 스크립트와 출력이다. 리뷰어의 스크립트는 증거로 돌리지 않았다 — 입력은 다 우리가 새로 지었다.
주소는 문서용 (192.0.2.x · 198.51.100.x · 203.0.113.x), 이름은 `alice` · `node01` 만 쓴다. ibb · kgy 에 접속하지 않는다. W · ΔW · σ̄ · V1 값은 안 읽는다.

| 파일 | 하는 일 | 출력 |
|---|---|---|
| `gu_extract.py` | 두 문서의 bash 울타리와 그 안의 python 을 커밋된 판에서 꺼내고, 지문 다섯이 요청서 GU 와 같은지 본다 (다르면 종료 1) | `out/extract.txt` |
| `gu_text.py` + `gu_render.js` | 글 25 개 (지적 20 · 대조 5) 를 두 검사기에 넣고, 화면에서 이어지는지 독립 렌더러 (commonmark.js 0.31.2 · Chromium `innerText`) 로 본다 | `out/text.txt` |
| `gu_view.sh` | 블록이 찍은 '보기' 줄을 그대로 돌려 무엇이 빠지나 · 카드 등록 쌍 (`CR`) · 이력 검사 (`gq`) · 대문자 칸 | `out/view.txt` |
| `gu_e2e_stage2.sh` | 2 단계 회수 · push 블록을 가짜 홈에서 끝까지 (14 칸 · `x02` 는 회수만으로 origin 이 안 바뀌는지) | `out/e2e_stage2.txt` |
| `gu_e2e_theta.sh` | θ §4 · §4-1 을 가짜 홈에서 끝까지 (9 칸 · 템플릿 런은 LJ · `y02` 는 §4 만으로 origin 이 안 바뀌는지) | `out/e2e_theta.txt` |
| `gu_pins.sh` | 핀 만드는 도구를 사본 폴더에서 (14 칸) | `out/pins.txt` |
| `gu_census.py` | 저장소에 있는 우리 원시 파일에 반례의 재료가 몇 곳 있나 (개수만) | `out/census.txt` |
| `gu_design.py` | 설계 질문의 재료 — 벗겨야만 보이는 주소가 실물에 있나 · 좁힌 계약에 걸리는 줄 · 자유 형식 로그 줄 수 | `out/design.txt` |
| `gu_rendered.py` | 회수 파일이 GitHub · 웹앱에서 마크다운이나 HTML 로 그려지는 길이 있나 (태그 이름 · 응답 꼴만) | `out/rendered.txt` |

다시 돌리기 (저장소 뿌리 = `$R` · 작업 폴더 = `$S`):

```bash
cd $R/kb/reviews/claude_GU_repro_2026_12_22
python3 -I gu_extract.py $R $S/x
npm --prefix $S/npm i commonmark && CM=$S/npm/node_modules/commonmark python3 gu_text.py $S/x $PWD/gu_render.js $S/w_text
bash gu_view.sh $S/x $S/w_view
bash gu_e2e_stage2.sh $R $S/w_e2e && bash gu_e2e_theta.sh $R $S/w_th
bash gu_pins.sh $R $S/w_pins
python3 gu_census.py $R $S/x && python3 gu_design.py $R $S/x $PWD/gu_text.py
python3 gu_rendered.py $R        # gh 로 GitHub 를 읽는다 (쓰지 않음)
```

읽을 때 주의
- `out/text.txt` 의 '화면' 칸은 그 글을 **마크다운이나 HTML 로 그렸을 때**다. 우리 회수 파일은 GitHub 에서도 웹앱에서도 그렇게 그려지지 않는다 (대조표 4 절).
- 끝-끝 두 스크립트는 우리 시험 도구의 차림 (가짜 홈 · 가짜 git 원격 · 템플릿 잡) 만 빌리고, 사례 고리는 잘라 냈다.
- `x2b` · `x2c` 는 `find` 가 일부만 내고 실패하도록 **고장을 넣은** 시험이다. 보통 돌림에서 생긴 일이 아니다.
- `gu_census.py` · `gu_design.py` 는 이미 회수한 파일만 본다. 아직 안 가져온 111 · V1 · 010r1 · 110 은 같은 실행기가 쓴 꼴로 미루어 볼 뿐이다. 이미 회수한 것 가운데 402147 은 옛 검사를 통과한 파일이라 0 이 나오기 쉬운 쪽이다 — 그래서 이 검사를 거치지 않은 다른 QE · UMA 로그도 같이 셌다.
- 안 돌리고 읽기만 한 것은 대조표의 '판독' 표시를 본다.
