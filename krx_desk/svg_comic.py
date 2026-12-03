"""svg_comic.py — 어설픈 도형 캐릭터를 완전히 배제한 한국 경제매거진·신문 만평 스타일 6컷 그래픽 렌더러.

제미나이 이미지 생성 서버(gemini-3.1-flash-image)가 일시적 503 용량 부족일 때도
뉴닉·토스피드·신문 시사만평처럼 세련된 타이포그래피·하프톤·데이터 연출 컷을 제공합니다.
"""
from __future__ import annotations

import html
from pathlib import Path
from typing import Any


def _esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def _kpis(panel: dict[str, Any]) -> tuple[str, str, str]:
    ks = list(panel.get("kpis") or [])
    while len(ks) < 3:
        ks.append("")
    return _esc(ks[0]), _esc(ks[1]), _esc(ks[2])


def _defs_common() -> str:
    return """
  <defs>
    <pattern id="halftone" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.95" fill="#14161a" opacity="0.065"/>
    </pattern>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#dfddd5" stroke-width="0.9"/>
    </pattern>
    <linearGradient id="upGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#c8372d" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#c8372d" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="okGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1c7a4d" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1c7a4d" stop-opacity="0.0"/>
    </linearGradient>
  </defs>"""


def _scene_opening_phone(k1: str, k2: str, k3: str) -> str:
    """1컷: 아침 9시 스마트폰 속보 + 상승 차트 + 코믹 집중선(스피드라인)."""
    return f"""
  <rect width="480" height="360" fill="#f6f4ee"/>
  <rect width="480" height="360" fill="url(#halftone)"/>
  <!-- Comic radial focus lines -->
  <g stroke="#d29589" stroke-width="1.3" opacity="0.45">
    <line x1="240" y1="180" x2="0" y2="10"/><line x1="240" y1="180" x2="90" y2="0"/>
    <line x1="240" y1="180" x2="390" y2="0"/><line x1="240" y1="180" x2="480" y2="20"/>
    <line x1="240" y1="180" x2="0" y2="330"/><line x1="240" y1="180" x2="480" y2="340"/>
    <line x1="240" y1="180" x2="0" y2="170"/><line x1="240" y1="180" x2="480" y2="185"/>
  </g>
  <!-- Tilted crisp smartphone frame -->
  <g transform="translate(136, 36) rotate(-2)">
    <rect x="0" y="0" width="212" height="296" rx="26" fill="#14161a"/>
    <rect x="9" y="10" width="194" height="276" rx="19" fill="#ffffff"/>
    <rect x="76" y="17" width="60" height="7" rx="3.5" fill="#14161a"/>
    <!-- Breaking news red pill -->
    <rect x="22" y="38" width="84" height="22" rx="11" fill="#fbeae7"/>
    <text x="64" y="53" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="11" font-weight="700" fill="#c8372d">09:00 속보</text>
    <text x="24" y="92" font-family="JetBrains Mono, monospace" font-size="21" font-weight="700" fill="#14161a">{k1}</text>
    <text x="24" y="118" font-family="JetBrains Mono, monospace" font-size="17" font-weight="700" fill="#c8372d">{k2}</text>
    <!-- Crisp rising area chart -->
    <polygon points="24,218 52,202 82,208 112,178 144,162 186,130 186,232 24,232" fill="url(#upGrad)"/>
    <polyline points="24,218 52,202 82,208 112,178 144,162 186,130" fill="none" stroke="#c8372d" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="186" cy="130" r="5.5" fill="#c8372d"/>
    <rect x="22" y="246" width="168" height="26" rx="7" fill="#f3f2ee"/>
    <text x="106" y="263" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="700" fill="#14161a">{k3}</text>
  </g>
  <!-- Comic exclamation starburst -->
  <g transform="translate(368, 56)">
    <polygon points="36,0 44,18 64,12 52,28 70,40 50,42 54,62 36,48 20,62 24,42 4,38 22,28 10,12 28,18" fill="#fbeae7" stroke="#c8372d" stroke-width="2.2"/>
    <text x="36" y="38" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="20" font-weight="800" fill="#c8372d">!!</text>
  </g>"""


def _scene_flow_pillars(k1: str, k2: str, k3: str) -> str:
    """2컷: 외국인·기관 쌍끌이 수급 기둥 + 반도체/주도주 보드."""
    return f"""
  <rect width="480" height="360" fill="#f6f4ee"/>
  <rect width="480" height="360" fill="url(#grid)"/>
  <!-- Newspaper editorial headline masthead -->
  <rect x="26" y="26" width="428" height="44" rx="6" fill="#14161a"/>
  <text x="240" y="54" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="15.5" font-weight="700" fill="#ffffff">오늘의 큰손 수급 보드 · {k3}</text>
  <!-- Twin rising institutional & foreign pillars -->
  <rect x="52" y="106" width="168" height="206" rx="10" fill="#ffffff" stroke="#14161a" stroke-width="2.2"/>
  <rect x="74" y="138" width="124" height="106" rx="6" fill="#fbeae7"/>
  <rect x="96" y="162" width="32" height="82" rx="4" fill="#c8372d"/>
  <rect x="142" y="146" width="32" height="98" rx="4" fill="#ab392f"/>
  <text x="136" y="272" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="700" fill="#545b66">외국인 순매수</text>
  <text x="136" y="295" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="15" font-weight="700" fill="#c8372d">{k1.replace('외국인 ', '')}</text>

  <rect x="260" y="106" width="168" height="206" rx="10" fill="#ffffff" stroke="#14161a" stroke-width="2.2"/>
  <rect x="282" y="138" width="124" height="106" rx="6" fill="#fbeae7"/>
  <rect x="304" y="156" width="32" height="88" rx="4" fill="#c8372d"/>
  <rect x="350" y="142" width="32" height="102" rx="4" fill="#ab392f"/>
  <text x="344" y="272" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="700" fill="#545b66">기관 순매수</text>
  <text x="344" y="295" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="15" font-weight="700" fill="#c8372d">{k2.replace('기관 ', '')}</text>

  <!-- Plus connector badge -->
  <circle cx="240" cy="208" r="19" fill="#14161a"/>
  <text x="240" y="215" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#ffffff">+</text>"""


def _scene_shock_reverse(k1: str, k2: str, k3: str) -> str:
    """3컷: 반전 충격 — 개인 대규모 순매도 & 곱버스(인버스) 역배팅 티켓."""
    return f"""
  <rect width="480" height="360" fill="#1b1f26"/>
  <!-- High-impact comic shock diagonal rays -->
  <g stroke="#2d3440" stroke-width="18">
    <line x1="0" y1="60" x2="480" y2="320"/>
    <line x1="0" y1="300" x2="480" y2="40"/>
  </g>
  <!-- Top alert ribbon -->
  <rect x="32" y="28" width="416" height="44" rx="6" fill="#c8372d"/>
  <text x="240" y="56" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="16.5" font-weight="800" fill="#ffffff">반전! 같은 날 개인 수급은 정반대</text>
  <!-- Big contrasting sell card -->
  <rect x="36" y="96" width="194" height="218" rx="10" fill="#16191e" stroke="#6cb2e2" stroke-width="2.4"/>
  <text x="133" y="132" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="13" font-weight="700" fill="#9ba2ad">개인 투자자</text>
  <text x="133" y="172" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="19" font-weight="700" fill="#6cb2e2">{k1.replace('개인 ', '')}</text>
  <!-- Downward jagged arrow -->
  <polyline points="72,208 110,232 136,220 184,268" fill="none" stroke="#6cb2e2" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <polygon points="190,274 174,271 186,257" fill="#6cb2e2"/>
  <text x="133" y="298" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="600" fill="#9ba2ad">차익 실현 · 매도 우위</text>

  <!-- Tilted bold comic ticket: 곱버스 / 핵심 쟁점 -->
  <g transform="translate(250, 102) rotate(2.5)">
    <rect x="0" y="0" width="192" height="206" rx="10" fill="#f7efdb" stroke="#dcaa61" stroke-width="2.6"/>
    <rect x="16" y="18" width="160" height="28" rx="4" fill="#14161a"/>
    <text x="96" y="37" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12.5" font-weight="700" fill="#f7efdb">{k3}</text>
    <text x="96" y="106" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="22" font-weight="800" fill="#14161a">{k2}</text>
    <line x1="20" y1="132" x2="172" y2="132" stroke="#b0631a" stroke-width="1.6" stroke-dasharray="5 4"/>
    <text x="96" y="164" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="13" font-weight="700" fill="#ab392f">“이제 곧 꺾이겠지?”</text>
    <text x="96" y="186" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="11.5" font-weight="600" fill="#545b66">하락 방향 역배팅 집중</text>
  </g>"""


def _scene_psychology_chart(k1: str, k2: str, k3: str) -> str:
    """4컷: 계단식 상승 추세 vs 거꾸로 노 젓는 역추세 심리 다이어그램."""
    return f"""
  <rect width="480" height="360" fill="#f6f4ee"/>
  <rect x="24" y="24" width="432" height="312" rx="10" fill="#ffffff" stroke="#14161a" stroke-width="2.2"/>
  <rect x="24" y="24" width="432" height="312" rx="10" fill="url(#grid)" opacity="0.65"/>
  <text x="44" y="58" font-family="Pretendard, sans-serif" font-size="15.5" font-weight="800" fill="#14161a">초보자가 가장 자주 빠지는 ‘{k2}’</text>
  <!-- Rising trend channel -->
  <path d="M56 266 L124 236 L156 248 L228 194 L264 206 L342 138 L412 104" fill="none" stroke="#c8372d" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  <polygon points="420,100 403,99 412,114" fill="#c8372d"/>
  <!-- Trend label pill -->
  <rect x="304" y="76" width="118" height="24" rx="12" fill="#fbeae7"/>
  <text x="363" y="92" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="11.5" font-weight="700" fill="#c8372d">실제 추세 ({k1})</text>
  <!-- Contrarian curved counter-arrow -->
  <path d="M276 218 C292 268 340 282 396 278" fill="none" stroke="#175d8d" stroke-width="3.2" stroke-dasharray="6 4"/>
  <polygon points="404,278 390,271 391,285" fill="#175d8d"/>
  <rect x="228" y="286" width="198" height="30" rx="6" fill="#e5eff7" stroke="#175d8d" stroke-width="1.5"/>
  <text x="327" y="305" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="700" fill="#175d8d">감으로 꼭대기 예측 ({k3})</text>
  <!-- Annotation dots -->
  <circle cx="156" cy="248" r="5" fill="#ffffff" stroke="#14161a" stroke-width="2.2"/>
  <circle cx="264" cy="206" r="5" fill="#ffffff" stroke="#14161a" stroke-width="2.2"/>
  <text x="92" y="294" font-family="Pretendard, sans-serif" font-size="11.5" font-weight="600" fill="#545b66">“너무 올랐나?” 불안</text>"""


def _scene_screener_compare(k1: str, k2: str, k3: str) -> str:
    """5컷: 좌측 재무 4/4·반등 5/5 차분한 바닥 반등 vs 우측 급등 추격·역배팅 금지 스탬프."""
    return f"""
  <rect width="480" height="360" fill="#f6f4ee"/>
  <!-- Left card: Healthy Rebound -->
  <rect x="24" y="26" width="212" height="308" rx="10" fill="#ffffff" stroke="#1c7a4d" stroke-width="2.4"/>
  <rect x="40" y="42" width="180" height="28" rx="6" fill="#e4f2eb"/>
  <text x="130" y="61" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="13" font-weight="800" fill="#1c7a4d">✓ 기준 확인 종목</text>
  <!-- Gentle trough-to-rebound curve -->
  <polygon points="42,158 76,184 114,192 152,172 192,144 218,124 218,210 42,210" fill="url(#okGrad)"/>
  <polyline points="42,158 76,184 114,192 152,172 192,144 218,124" fill="none" stroke="#1c7a4d" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="218" cy="124" r="5" fill="#1c7a4d"/>
  <text x="130" y="242" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="13.5" font-weight="800" fill="#14161a">{k1[:18]}</text>
  <text x="130" y="266" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="700" fill="#175d8d">{k2}</text>
  <rect x="44" y="284" width="172" height="30" rx="6" fill="#f8ecdf"/>
  <text x="130" y="303" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12" font-weight="700" fill="#b0631a">{k3}</text>

  <!-- Right card: Avoid Chasing & Contrarian Gambling -->
  <rect x="248" y="26" width="208" height="308" rx="10" fill="#fff9f8" stroke="#c8372d" stroke-width="2.4"/>
  <rect x="264" y="42" width="176" height="28" rx="6" fill="#fbeae7"/>
  <text x="352" y="61" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="13" font-weight="800" fill="#c8372d">✕ 피해야 할 자리</text>
  <!-- Spiking overheat curve -->
  <polyline points="266,196 300,192 326,186 346,104 374,170 426,184" fill="none" stroke="#c8372d" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Bold editorial stamp -->
  <g transform="translate(352, 164) rotate(-10)">
    <rect x="-74" y="-22" width="148" height="44" rx="6" fill="#ffffff" fill-opacity="0.92" stroke="#ab392f" stroke-width="2.6"/>
    <text x="0" y="6" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="16" font-weight="800" fill="#ab392f">추격 · 역배팅 금지</text>
  </g>
  <text x="352" y="252" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12.5" font-weight="700" fill="#33383f">1주 +15% 이상 단기 급등</text>
  <text x="352" y="274" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="12.5" font-weight="700" fill="#33383f">감으로 거는 인버스 2배</text>
  <text x="352" y="302" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="11.5" font-weight="600" fill="#545b66">눌림목 변동성 주의</text>"""


def _scene_calm_ending(k1: str, k2: str, k3: str) -> str:
    """6컷: 검색창 정리 + 체크리스트 노트 엔딩."""
    return f"""
  <rect width="480" height="360" fill="#f3f2ee"/>
  <rect width="480" height="360" fill="url(#halftone)"/>
  <!-- Clean search bar clearing impulsive query -->
  <rect x="44" y="42" width="392" height="54" rx="27" fill="#ffffff" stroke="#14161a" stroke-width="2.4"/>
  <circle cx="76" cy="69" r="9" fill="none" stroke="#545b66" stroke-width="2.2"/>
  <line x1="83" y1="76" x2="90" y2="83" stroke="#545b66" stroke-width="2.2" stroke-linecap="round"/>
  <text x="108" y="75" font-family="Pretendard, sans-serif" font-size="16" font-weight="600" fill="#9ba2ad" text-decoration="line-through">곱버스 · 급등주 풀매수</text>
  <circle cx="408" cy="69" r="14" fill="#fbeae7"/>
  <text x="408" y="74" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="14" font-weight="800" fill="#c8372d">✕</text>

  <!-- Crisp morning checklist notebook -->
  <rect x="54" y="122" width="372" height="196" rx="12" fill="#ffffff" stroke="#14161a" stroke-width="2.4"/>
  <rect x="54" y="122" width="372" height="40" rx="10" fill="#175d8d"/>
  <text x="240" y="148" text-anchor="middle" font-family="Pretendard, sans-serif" font-size="14.5" font-weight="700" fill="#ffffff">매일 아침 09:00 나만의 3원칙</text>
  <text x="84" y="196" font-family="Pretendard, sans-serif" font-size="14.5" font-weight="700" fill="#14161a">1.  {k1}</text>
  <line x1="82" y1="210" x2="398" y2="210" stroke="#eceae4" stroke-width="1.4"/>
  <text x="84" y="238" font-family="Pretendard, sans-serif" font-size="14.5" font-weight="700" fill="#14161a">2.  {k2}</text>
  <line x1="82" y1="252" x2="398" y2="252" stroke="#eceae4" stroke-width="1.4"/>
  <text x="84" y="280" font-family="Pretendard, sans-serif" font-size="14.5" font-weight="700" fill="#1c7a4d">3.  숲부터 보고, 천천히 내 기준대로 ({k3})</text>"""


def render_panel_svg(panel: dict[str, Any], total_cuts: int) -> str:
    kind = str(panel.get("scene_kind", ""))
    cut = int(panel.get("cut", 1))
    k1, k2, k3 = _kpis(panel)

    if kind == "opening_phone" or cut == 1:
        body = _scene_opening_phone(k1, k2, k3)
    elif kind == "flow_pillars" or cut == 2:
        body = _scene_flow_pillars(k1, k2, k3)
    elif kind == "shock_reverse" or cut == 3:
        body = _scene_shock_reverse(k1, k2, k3)
    elif kind == "psychology_chart" or cut == 4:
        body = _scene_psychology_chart(k1, k2, k3)
    elif kind == "screener_compare" or cut == 5:
        body = _scene_screener_compare(k1, k2, k3)
    else:
        body = _scene_calm_ending(k1, k2, k3)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 360" width="480" height="360">
{_defs_common()}
{body}
</svg>
"""


def render_storyboard_svgs(day_dir: Path, storyboard: dict[str, Any]) -> list[Path]:
    day_dir.mkdir(parents=True, exist_ok=True)
    panels = storyboard.get("panels", [])
    total = len(panels)
    paths: list[Path] = []
    for p in panels:
        cut = int(p["cut"])
        out_p = day_dir / f"panel_{cut:02d}.svg"
        out_p.write_text(render_panel_svg(p, total), encoding="utf-8")
        paths.append(out_p)
    return paths
