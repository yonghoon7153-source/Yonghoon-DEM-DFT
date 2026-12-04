"""comic_pipeline.py — 오늘의 '단 하나의 핵심 주제'로 기승전결 6컷(컷 수 유동) 시황 만화를 생성하는 파이프라인.

특징:
1. 여러 주제를 백화점식으로 나열하지 않고, 오늘 뉴스·유튜브에서 가장 뜨거운 **단 1개의 핵심 주제**를 선정해
   기(상황) → 승(데이터) → 전1(반전/핵심 갈등) → 전2(원인·심리 해설) → 적용(초보자 대응 기준) → 결(공감 펀치라인)
   흐름의 연속 6컷 만화(말풍선 대화 + 나레이션)를 구성합니다.
2. 토큰 기반 `image-generator`(제미나이 웹툰 PNG)를 1순위로 지원하며, 이미지 서버 일시 장애(503) 시에는
   어설픈 캐릭터 도형 대신 뉴닉/토스피드/신문 만평풍 에디토리얼 컷 SVG로 즉시 렌더링합니다.
"""
from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from .config import COMICS_DIR, DATA_DIR, GEMINI_API_KEY, GEMINI_IMAGE_MODEL, LATEST_DIR
from . import db, svg_comic

logger = logging.getLogger(__name__)


def _fmt_eok_short(v: int | float | None) -> str:
    if v is None:
        return "0억"
    iv = int(round(float(v)))
    sign = "+" if iv > 0 else ("-" if iv < 0 else "")
    av = abs(iv)
    if av >= 10_000:
        return f"{sign}{av // 10_000}조 {av % 10_000:,}억"
    return f"{sign}{av:,}억"


def build_storyboard(briefing: dict[str, Any], snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
    """오늘 가장 뜨거운 단 하나의 이슈로 기승전결 6컷 만화 대본(말풍선 + 프롬프트) 자동 구성."""
    date_str = briefing.get("date") or datetime.now().strftime("%Y-%m-%d")
    topics = briefing.get("hot_topics") or []
    all_news = briefing.get("news") or []
    all_yt = briefing.get("youtube") or []

    # Extract real market numbers from today's snapshot
    idxs = {i["id"]: i for i in (snapshot or {}).get("macro", {}).get("indices", [])}
    kp = idxs.get("KOSPI") or {}
    kp_close = f"{kp['close']:,.2f}" if kp.get("close") else "코스피"
    kp_pct = f"{kp.get('change_pct', 0):+.2f}%" if kp.get("close") else ""
    breadth_kp = (snapshot or {}).get("macro", {}).get("breadth", {}).get("KOSPI", {})
    for_str = _fmt_eok_short(breadth_kp.get("foreign_eok"))
    inst_str = _fmt_eok_short(breadth_kp.get("institution_eok"))
    pers_str = _fmt_eok_short(breadth_kp.get("personal_eok"))
    pers_raw = int(breadth_kp.get("personal_eok") or 0)

    top30 = (snapshot or {}).get("tabs", {}).get("top30", [])
    top_pick_names = " · ".join(x["name"] for x in top30[:2]) if top30 else "재무·반등 상위 종목"
    top1_dd = f"{top30[0]['dd_1y']:.0f}%" if top30 else "-40%"
    confirmed_cnt = (snapshot or {}).get("meta", {}).get("confirmed_5_5_count", 0)
    surge_cnt = (snapshot or {}).get("meta", {}).get("surge_warn_count", 0)

    # Pick THE SINGLE #1 hottest topic of the day
    main_topic = topics[0] if topics else {
        "topic": "국내 증시 시황",
        "headline": "오늘 국내 증시 핵심 흐름",
        "news_count": len(all_news),
        "video_count": len(all_yt),
    }
    topic_name = main_topic["topic"]
    main_hl = main_topic["headline"]

    # Public-figure cameo visual cues when a well-known figure is central to today's #1 topic
    cameo_catalog = (
        (("젠슨 황", "젠슨황", "엔비디아", "nvidia", "jensen"), "stylized friendly webtoon cameo reminiscent of Jensen Huang (black leather jacket, glasses, silver-gray hair, keynote stage with GPU chip)"),
        (("파월", "연준", "fomc", "powell", "금리"), "stylized friendly webtoon cameo reminiscent of Fed Chair Jerome Powell (silver hair, glasses, navy suit & blue tie at a press podium with microphones)"),
        (("머스크", "테슬라", "musk", "tesla"), "stylized friendly webtoon cameo reminiscent of Elon Musk (dark blazer or tee on a futuristic EV/rocket stage)"),
        (("버핏", "버크셔", "buffett"), "stylized friendly webtoon cameo reminiscent of Warren Buffett (warm smiling elderly investor with round glasses holding a classic soda can)"),
        (("트럼프", "관세", "trump"), "stylized friendly webtoon cameo reminiscent of Donald Trump (distinctive swept blonde hair, navy suit, red tie at a podium)"),
        (("이재용", "삼성전자"), "stylized friendly webtoon cameo reminiscent of a refined Korean tech chairman in a crisp dark suit presenting a semiconductor wafer"),
    )
    topic_blob = f"{topic_name} {main_hl}".lower()
    cameo_hint = ""
    for keys, cue in cameo_catalog:
        if any(k in topic_blob for k in keys):
            cameo_hint = f" Editorial cameo allowed: include a tasteful, humorous {cue} (on TV/stage/phone or beside the characters, respectful editorial caricature)."
            break

    # Art direction for Gemini token image-generator (real Korean 6-cut webtoon)
    # Follows data/comics/COMIC_QUALITY_RULES.md — STORY, EMOTION & HUMOR FIRST (never an info-stuffed infographic!)
    webtoon_style = (
        "Authentic, genuinely funny Korean slice-of-life financial 6-cut webtoon / instatoon following "
        "data/comics/COMIC_QUALITY_RULES.md. THIS IS A REAL COMIC, NOT AN INFOGRAPHIC OR NEWS REPORT! "
        "Do NOT stuff 6-10 market stats, flow tables, or textbook lectures into panels (detailed stats live in the cards below). "
        "Build ONE relatable human comedy story sparked by today's most interesting market mood OR hot news topic "
        "(do NOT limit episodes to KOSPI/KOSDAQ index moves — freely pick any hot news/theme like AI security, "
        "semiconductors, FX/travel, FOMC, earnings, or retail trends that yields the funniest everyday episode!) "
        "using emotion, hubris, foreshadowing, "
        "comic timing, visual gags (vibrating phone, soul leaving body, lunch receipt, kimbap, raincloud), and a laugh-out-loud "
        "punchline. Use only 1-2 accurate trigger numbers total (with index name, observation time, and '전일 대비' when showing %). "
        "Keep ONE cohesive, signature brand color & illustration tone across all 6 panels matching the warm, calm, matte "
        "editorial Korean webtoon palette of 2026-12-03 (soft cream/beige sunlit backgrounds, muted slate/navy/olive accents, "
        "crisp clean black ink lineart, flat matte gouache coloring — NEVER jump randomly between neon pink, dark storm "
        "clouds, and harsh orange anime speedlines across panels; reserve ONE restrained burst accent for the single shock "
        "panel at most). While keeping this consistent calm brand tone, make EVERY episode's story, cast, location, camera "
        "angles, and topic completely fresh (do NOT clone yesterday's poses/layout; characters may change freely every day; "
        "NO '1컷/2컷' caption boxes). Keep time-of-day actions 100% realistic for Korean daily life! "
        "PRODUCTION WORKFLOW (ZERO GARBLED HANGUL + NATURAL AESTHETIC FINISH): "
        "1) SPEECH BUBBLES: Draw clean EMPTY BLANK WHITE speech bubbles (crisp black outline + accurate speaker tails + "
        "generous white interior space, NO Korean text inside speech bubbles or out-of-frame bottom footer) so "
        "scripts/letter_comic.py typesets all dialogue in unified MaplestoryOTFBold (메이플스토리 Bold) and the exact "
        "out-of-frame footer ('YYYY-MM-DD HH:MM 기준 · 투자 권유가 아닙니다.') with zero broken Hangul. "
        "2) ON-SCREEN & PROP TEXT (SMARTPHONES, BUTTONS, POPUPS, TITLES, SFX): Render key smartphone screen numbers/text, "
        "buttons, top banner title, and hand-drawn SFX DIRECTLY and NATURALLY into the illustration with crisp, bold, "
        "high-contrast, ultra-legible Korean Hangul that matches the gouache art texture (give phone screens generous size, "
        "keep text short at 1-3 lines of 2-3 words max, avoid complex stacked consonants on tiny props, NO harsh perspective "
        "skew, NO cluttered tiny subtext). For background monitors or tiny distant phones, draw ONLY minimal chart lines, "
        "bars, and simple icons (NEVER unreadable gibberish Korean). "
        "3) SURGICAL TOUCH-UP ONLY: Preserve organically well-rendered screen text untouched for maximum visual harmony — "
        "never slap visible rectangular sticker patches over textured screens; only apply seamless feathered touch-ups "
        "via scripts/letter_comic.py if an actual Hangul typo or broken glyph appears on a prop." + cameo_hint
    )

    # Generic single-topic 6-cut metadata storyboard (never hardcode past-day claims like '6거래일' or '3,000억')
    if True:
        # Generic single-topic 6-cut story generator for any future morning's #1 hot topic
        comic_title = f"[{topic_name}] {main_hl[:34]}" + ("…" if len(main_hl) > 34 else "")
        theme_label = f"오늘의 단일 주제 · {topic_name}"
        sub_news = [n["title"] for n in all_news if n.get("topic") == topic_name][:3]
        sub_yt = [v["title"] for v in all_yt if v.get("topic") == topic_name][:2]
        detail_a = sub_news[1] if len(sub_news) > 1 else main_hl
        detail_b = sub_yt[0] if sub_yt else (sub_news[2] if len(sub_news) > 2 else main_hl)
        panels = [
            {
                "cut": 1,
                "scene_kind": "opening_phone",
                "tag": "기 · 아침 9시 이슈 포착",
                "narration": f"{date_str} 모닝 브리핑 — 코스피 {kp_close} ({kp_pct})",
                "title": f"오늘 가장 뜨거운 키워드: {topic_name}",
                "kpis": [f"KOSPI {kp_close}", kp_pct, topic_name],
                "bubbles": [
                    {"who": "민수", "side": "left", "text": f"선배! 오늘 아침 뉴스랑 유튜브가 온통 ‘{topic_name}’ 얘기뿐이에요!"},
                    {"who": "선배", "side": "right", "text": f"맞아. 핵심 헤드라인부터 보자 — “{main_hl[:42]}”"},
                ],
                "visual_prompt": f"{webtoon_style} Cut 1: Minsu checks breaking financial news on his smartphone at 9:00 AM with surprised eyes while Seonbae holds coffee.",
                "image": None,
            },
            {
                "cut": 2,
                "scene_kind": "flow_pillars",
                "tag": "승 · 수급과 시장 반응",
                "narration": f"외국인 {for_str} · 기관 {inst_str} · 개인 {pers_str}",
                "title": "돈이 움직인 방향",
                "kpis": [f"외국인 {for_str}", f"기관 {inst_str}", f"개인 {pers_str}"],
                "bubbles": [
                    {"who": "민수", "side": "left", "text": "뉴스는 많이 나오는데 실제로 시장 자금도 그쪽으로 움직였나요?"},
                    {"who": "선배", "side": "right", "text": f"수급을 같이 봐야 해. 오늘 외국인 {for_str}, 기관 {inst_str} 흐름과 관련 기사({detail_a[:34]})가 맞물렸어."},
                ],
                "visual_prompt": f"{webtoon_style} Cut 2: Seonbae points at market investor flow bars on a clean tablet while explaining to Minsu.",
                "image": None,
            },
            {
                "cut": 3,
                "scene_kind": "shock_reverse",
                "tag": "전1 · 유튜브·시장의 핵심 쟁점",
                "narration": f"뉴스 {main_topic.get('news_count', 0)}건 · 유튜브 {main_topic.get('video_count', 0)}편 교차 분석",
                "title": "사람들이 주목한 진짜 포인트",
                "kpis": [f"뉴스 {main_topic.get('news_count', 0)}건", f"유튜브 {main_topic.get('video_count', 0)}편", topic_name],
                "bubbles": [
                    {"who": "민수", "side": "left", "text": f"유튜브에서도 ‘{detail_b[:34]}’라고 떠들썩하던데, 그럼 바로 사야 하는 거 아니에요?!"},
                    {"who": "선배", "side": "right", "text": "잠깐! 헤드라인이 가장 뜨거울 때가 오히려 변동성이 제일 큰 자리일 수 있어."},
                ],
                "visual_prompt": f"{webtoon_style} Cut 3: Dramatic reaction panel — Minsu gets excited seeing viral headlines while Seonbae holds up a calm warning finger.",
                "image": None,
            },
            {
                "cut": 4,
                "scene_kind": "psychology_chart",
                "tag": "전2 · 초보자가 놓치기 쉬운 점",
                "narration": "뉴스의 온도와 주가 위치(고점 대비 낙폭)를 따로 확인하기",
                "title": "이미 오른 자리 vs 바닥 자리",
                "kpis": ["고점 대비 낙폭", "거래량 확인", "이평선 추세"],
                "bubbles": [
                    {"who": "선배", "side": "right", "text": "좋은 뉴스가 나와도 이미 1주일 새 단기 급등(🔥 +15%↑)한 자리면 변동성이 크게 흔들려."},
                    {"who": "민수", "side": "left", "text": "아… 그래서 5Y·1Y 고점 대비 얼마나 눌려 있었는지 먼저 보는 거군요!"},
                ],
                "visual_prompt": f"{webtoon_style} Cut 4: Seonbae sketches a bottom-reversal curve vs an overheated spike on a whiteboard; Minsu takes notes with an aha face.",
                "image": None,
            },
            {
                "cut": 5,
                "scene_kind": "screener_compare",
                "tag": "적용 · 오늘 스크리너 체크",
                "narration": f"오늘 재무·기술 상위 후보: {top_pick_names}",
                "title": "숫자로 확인된 후보부터",
                "kpis": [top_pick_names, f"기술 5/5 충족 {confirmed_cnt}개", f"🔥 급등주의 {surge_cnt}개"],
                "bubbles": [
                    {"who": "민수", "side": "left", "text": f"오늘 스크리너엔 기술 5/5 충족이 {confirmed_cnt}개, 🔥 급등 주의가 {surge_cnt}개 떴네요!"},
                    {"who": "선배", "side": "right", "text": f"급등(🔥)은 거르고, {top_pick_names}처럼 재무와 기술 조건이 같이 확인된 종목부터 공시·유동성을 비교해 봐."},
                ],
                "visual_prompt": f"{webtoon_style} Cut 5: Split panel — green-checked fundamental/rebound list on left, comical flame stop sign on right.",
                "image": None,
            },
            {
                "cut": 6,
                "scene_kind": "calm_ending",
                "tag": "결 · 오늘의 한 줄",
                "narration": "조급함은 내려놓고, 내 체크리스트대로",
                "title": "오늘도 숲부터 보고 시작",
                "kpis": ["급등 추격 금지", "재무·반등 검증", "투자 권유 아님"],
                "bubbles": [
                    {"who": "민수", "side": "left", "text": "휴, 오늘도 흥분해서 뇌동매매할 뻔한 거 6컷 보고 정신 차렸네요."},
                    {"who": "선배", "side": "right", "text": "매일 아침 9시, 루틴대로 차분하게 보자. (※ 정보 제공용이며 투자 권유가 아닙니다!)"},
                ],
                "visual_prompt": f"{webtoon_style} Cut 6: Cozy ending — Minsu closes his notebook smiling calmly beside Seonbae over morning coffee.",
                "image": None,
            },
        ]

    return {
        "date": date_str,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "title": comic_title,
        "subtitle": f"{theme_label} · {briefing.get('market_line', '')}",
        "topic": topic_name,
        "panel_count": len(panels),
        "generator": "editorial_6cut_story",
        "panels": panels,
    }


def save_storyboard(storyboard: dict[str, Any], force_svg: bool = False) -> Path:
    """메타 브리핑만 기록하며, 기존 바나나 통만화(sheet_image)를 절대 덮어쓰지 않습니다.
    실제 만화 대본은 매일 09:00 자동화에서 내부 리뷰 검수 후 바나나로 직접 생성합니다."""
    date_str = storyboard["date"]
    day_dir = COMICS_DIR / date_str
    day_dir.mkdir(parents=True, exist_ok=True)
    sb_path = day_dir / "storyboard.json"
    sb_path.write_text(json.dumps(storyboard, ensure_ascii=False, indent=2), encoding="utf-8")

    manifest_path = day_dir / "manifest.json"
    if manifest_path.exists():
        try:
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            if existing.get("sheet_image"):
                logger.info("%s 기존 렌더링된 바나나 6컷 통만화 보존", date_str)
                return manifest_path
        except Exception:
            pass

    minimal = {
        "date": date_str,
        "generated_at": storyboard.get("generated_at", datetime.now().strftime("%Y-%m-%d %H:%M")),
        "title": storyboard.get("title", f"{date_str} 6컷 시황 만화"),
        "subtitle": storyboard.get("subtitle", ""),
        "topic": storyboard.get("topic", ""),
        "panel_count": 6,
        "sheet_image": None,
        "generator": "awaiting_internal_review_and_banana",
        "panels": [],
    }
    manifest_path.write_text(json.dumps(minimal, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def register_comic_images(
    date_str: str,
    image_paths: list[str | Path],
    generator: str = "antigravity_token_gemini",
    custom_panels: list[dict[str, Any]] | None = None,
    sheet_image: str | Path | None = None,
) -> dict[str, Any]:
    """토큰(Antigravity image-generator)으로 생성된 제미나이 웹툰 PNG(컷별 또는 1장 통만화)를 등록."""
    day_dir = COMICS_DIR / date_str
    day_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = day_dir / "manifest.json"
    sb_path = day_dir / "storyboard.json"

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif sb_path.exists():
        manifest = json.loads(sb_path.read_text(encoding="utf-8"))
    else:
        manifest = {"date": date_str, "title": f"{date_str} 6컷 시황 만화", "subtitle": "", "panels": []}

    if custom_panels:
        manifest["panels"] = custom_panels

    if sheet_image:
        src_s = Path(sheet_image)
        if src_s.exists():
            dst_s = day_dir / f"sheet{src_s.suffix.lower() or '.png'}"
            if src_s.resolve() != dst_s.resolve():
                shutil.copy2(src_s, dst_s)
            manifest["sheet_image"] = f"/comics/{date_str}/{dst_s.name}"

    panels = manifest.get("panels", [])
    for idx, src in enumerate(image_paths, start=1):
        src_p = Path(src)
        if not src_p.exists():
            continue
        ext = src_p.suffix.lower() or ".png"
        dst_name = f"panel_{idx:02d}{ext}"
        dst_p = day_dir / dst_name
        if src_p.resolve() != dst_p.resolve():
            shutil.copy2(src_p, dst_p)
        rel_url = f"/comics/{date_str}/{dst_name}"
        if idx <= len(panels):
            panels[idx - 1]["image"] = rel_url
        else:
            panels.append({"cut": idx, "tag": f"{idx}컷", "title": f"{idx}컷", "image": rel_url})

    manifest["panels"] = panels
    manifest["panel_count"] = len(panels) if panels else (manifest.get("panel_count") or 6)
    manifest["generator"] = generator
    manifest["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Preserve immutability of already-published releases!
    # NEVER mutate data/releases/<run>/briefing.json or data/latest/briefing.json in-place
    # (which would break release.json SHA-256 checksums). webapp/content.py binds comic manifests
    # dynamically from COMICS_DIR/<date>/manifest.json on render. Only seed the date archive
    # copy inside COMICS_DIR/<date>/briefing_<date>.json if absent.
    day_brief_path = day_dir / f"briefing_{date_str}.json"
    if not day_brief_path.exists():
        active_brief = load_active_briefing(DATA_DIR, LATEST_DIR)
        if active_brief and active_brief.get("date") == date_str:
            day_copy = dict(active_brief)
            day_copy["comic"] = manifest
            try:
                day_brief_path.write_text(json.dumps(day_copy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            except Exception:
                pass
    return manifest


def load_active_briefing(data_dir: Path = DATA_DIR, latest_dir: Path | None = None) -> dict[str, Any] | None:
    """만화 생성·보조 배치가 웹·DB와 동일한 활성 포인터(current_release.json)의 브리핑을 읽도록 보장합니다."""
    active_dir = db.resolve_active_release_dir(data_dir, latest_dir or LATEST_DIR)
    bp = active_dir / "briefing.json"
    if not bp.exists():
        return None
    try:
        obj = json.loads(bp.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def try_generate_with_gemini_api(date_str: str) -> dict[str, Any] | None:
    if not GEMINI_API_KEY:
        return None
    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore
    except Exception:
        return None

    day_dir = COMICS_DIR / date_str
    sb_path = day_dir / "storyboard.json"
    if not sb_path.exists():
        return None
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    client = genai.Client(api_key=GEMINI_API_KEY)
    rendered_paths: list[Path] = []
    for panel in sb.get("panels", []):
        cut_no = int(panel["cut"])
        prompt = panel.get("visual_prompt", "")
        if not prompt:
            continue
        try:
            resp = client.models.generate_content(
                model=GEMINI_IMAGE_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            for cand in getattr(resp, "candidates", []) or []:
                for part in getattr(cand.content, "parts", []) or []:
                    inline = getattr(part, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        out_p = day_dir / f"panel_{cut_no:02d}.png"
                        out_p.write_bytes(inline.data)
                        rendered_paths.append(out_p)
                        break
        except Exception as exc:
            logger.warning("Gemini API 컷 %d 생성 실패: %s", cut_no, exc)
    if rendered_paths:
        return register_comic_images(date_str, rendered_paths, generator=f"gemini_api:{GEMINI_IMAGE_MODEL}")
    return None


def list_comic_archive() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not COMICS_DIR.exists():
        return items
    for p in sorted(COMICS_DIR.glob("*/manifest.json"), reverse=True):
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return items
