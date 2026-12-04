# 국장 반등 데스크 (`todaykospi.bmlwork.kr`)

매일 아침 **09:00 KST**에 한국 증시 전종목(**KOSPI · KOSDAQ · KONEX · 국내 ETF 약 4,400종목**)의 고점 대비 낙폭, 재무 건전성(4/4 · 미수집 구분), 기술 조건(5/5 충족), 단기 급등 주의(🔥), 유동성 위험 체크를 자동 분석하고, 교차 검수된 핫이슈·경제 유튜브 요약과 6컷 시황 만화를 한곳에서 보는 호스트 서버 & Cloudflare Pages 정적 배포 프로젝트입니다.

> **투자 권유가 아닙니다.** 본 시스템의 모든 지표·요약·만화는 네이버 금융 경유 KRX 공개 지연 시장 데이터 기반 교육·참고 자료이며, ‘기술 조건 5/5 충족’은 수익률이나 바닥 반등을 보장하지 않습니다. 거래정지·관리·증자·권리락 등 공시 및 모든 투자 판단과 책임은 본인에게 있습니다.

---

## 주요 화면

| 화면 | 경로 | 내용 |
|---|---|---|
| **모닝 브리핑 (홈)** | `/` | 시장 체온·수급(시리즈별 관측 시각·세션 명시) → 9단계 OKLab 업종 히트맵(수치 범례 · AA 4.5:1+ 대비) → 재무·기술 상위 TOP 10 → `💬 오늘의 국장 · 핫이슈 · 유튜브` 프리뷰 |
| **반등 신호 스크리너** | `/screener` | `TOP 30` · `⭐ 최근 1주 변동(실제 동일 탭 확정 이력 비교)` · `기술 상위 TOP 100` · `관찰 후보` · `ETF 반등` · `전체 종목(4,392)` · `★ 관심종목`. 종목 클릭 시 60일 캔들 차트(터치/키보드 탐색, 레이스 방지 주기 전환), 유동성·위험 체크, 재무 4/4·기술 5/5 근거, 토스 종목정보/네이버/DART 링크 제공 |
| **💬 오늘의 국장** | `/comic` | 6컷 시황 만화(날짜별 아카이브 `/comic/YYYY-MM-DD/`), 핫이슈 5개 팩트체크 요약 드로어(미검수 시 `미검수` 정직 표시), 주요 뉴스 + 경제 유튜브 |
| **초보자 가이드** | `/guide` | 지표 정의·한계·데이터 출처 및 주의사항 |

---

## 빠른 실행 (로컬 호스트 서버 · Windows)

```powershell
# 1) 전종목(4,400+) 수집 + 원자적 릴리스 발행 + 정적 빌드
.\scripts\run_daily.ps1 -Freeze

# 2) 로컬 호스트 서버 실행 (보안 기본값: 127.0.0.1:5380 전용)
.\scripts\start_server.ps1

# (선택) 같은 Wi-Fi 핸드폰 테스트가 필요할 때만 LAN 바인딩
.\scripts\start_server.ps1 -BindHost 0.0.0.0
```

- 보안 기본값으로 서버는 `127.0.0.1:5380`에만 바인딩되며, `POST /api/refresh`는 로컬 루프백 + Same-Origin 요청(또는 `.env`의 `ADMIN_TOKEN` 헤더)만 허용합니다.
- 중복 배치 실행은 `data/run_daily.lock` 프로세스 간 락으로 차단됩니다.

---

## 공개 배포 — `https://todaykospi.bmlwork.kr` (Cloudflare Pages)

`nihonchizu` (`nihoncheese.bmlwork.kr`)와 동일한 **무료 정적 Cloudflare Pages + `*.bmlwork.kr` 서브도메인** 방식입니다. 별도 비밀번호·터널·VPS 없이 HTTPS + 강화된 보안 헤더(`webapp/dist/_headers`)로 전 세계 CDN 서빙됩니다.

### 1) 클린 정적 빌드 (Flask 단일 의존성)
```powershell
pip install -r webapp/requirements.txt
python webapp/freeze.py
```
- `webapp/dist/`에 홈·스크리너·오늘의 국장(날짜별 `/comic/YYYY-MM-DD/`)·가이드·전종목 4,392개 64-샤드 상세 JSON(`/api/details/00..63.json`)·`_headers`·`robots.txt`가 원자적으로 생성됩니다.
- 내부 검수 파일(`codex_review_*`, `storyboard.json`, `ready_for_codex.json`)과 로컬 경로는 `.gitignore` 및 `freeze.py` 화이트리스트·검증 게이트로 완전 차단됩니다.

### 2) Cloudflare Pages 연결 (1회 설정)
1. 브랜치 push: `.\scripts\publish_todaykospi.ps1` (`Yonghoon-DEM-DFT` 저장소의 독립 브랜치 **`todaykospi`**로 push — `main`에 머지하지 않음)
2. Cloudflare 대시보드 → **Compute → Workers & Pages → Create application → Continue to Pages → Import an existing Git repository** → `yonghoon7153-source/Yonghoon-DEM-DFT`
3. 빌드 설정:
   - **Production branch**: `todaykospi`
   - **Framework preset**: `None`
   - **Build command**: `pip install -r webapp/requirements.txt && python3 webapp/freeze.py`
   - **Build output directory**: `webapp/dist`
   - **Settings → Build → Branch control → Preview branch**: **`None`** (다른 프로젝트 브랜치 빌드 방지)
4. **Custom domains → Set up a custom domain → `todaykospi.bmlwork.kr` → Activate domain** (`bmlwork.kr` DNS CNAME 자동 추가, 무료 HTTPS 인증서 자동 발급).

### 3) 적용된 공개 보안 설정 (`webapp/dist/_headers`)
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `Content-Security-Policy`: `script-src 'self'` (인라인 스크립트 0건), `object-src 'none'`, `frame-ancestors 'none'`, `base-uri 'none'`, `upgrade-insecure-requests`
- `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`
- `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`
- 공개 정적 배포본에는 관리 API(`/api/refresh`, `/api/status`), SQLite DB, `.env`, 내부 검수 보고서·리비전 메타가 전혀 포함되지 않습니다.

---

## 매일 09:00 자동 발행 운영 가이드

- 전체 자동 발행 표준 절차(수집 → 빈 말풍선 2단계 웹툰 제작 · 메이플스토리 Bold 식자 → 교차검수 → 불변 릴리스 배포): [`DAILY_AUTOMATION_SOP.md`](DAILY_AUTOMATION_SOP.md)
- 6컷 웹툰·AI 카드 누적 품질 기준서: [`data/comics/COMIC_QUALITY_RULES.md`](data/comics/COMIC_QUALITY_RULES.md)

---

## 테스트

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```
