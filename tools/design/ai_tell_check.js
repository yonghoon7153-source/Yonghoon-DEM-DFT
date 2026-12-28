#!/usr/bin/env node
/*
 * ai_tell_check.js — 화면 결과물의 '기계 티' 와 손으로 짚을 수 있는 실수를 렌더된 DOM 에서 센다.
 *
 *   node tools/design/ai_tell_check.js space/index.html          # 파일 (폴더를 잠깐 서버로 띄운다)
 *   node tools/design/ai_tell_check.js http://127.0.0.1:5300/     # 떠 있는 주소
 *   node tools/design/ai_tell_check.js <대상> --phone | --desktop  # 한 폭만 (기본 = 둘 다)
 *   node tools/design/ai_tell_check.js <대상> --dark             # 어두운 모드로 (밝은 모드만 재면 안 읽히는 경고 상자를 놓친다 — 12-29)
 *   node tools/design/ai_tell_check.js <대상> --json out.json     # 결과를 JSON 으로도
 *   node tools/design/ai_tell_check.js --selftest                 # 나쁜 페이지는 다 잡고 깨끗한 페이지는 0 인지
 *
 * 판단 틀 = kb/methodology/design_judgment_2026_11_29.md (사용자 2026-11-29 · 디자인 벤치마크 영상).
 *
 * 기계 티 (T) — 모델 작업에 흔하고 사람 작업엔 드문 버릇
 *   T1 eyebrow      제목 바로 위의 작은 라벨 (대문자 변환 · 자간 벌림 · 고정폭 작은 글씨)
 *   T2 italic-word  제목 안의 이탤릭 조각 (제목 글자의 절반 미만)
 *   T3 numbered     같은 단계 제목 둘 이상이 번호로 시작 (01 · 1. · § 2 · Section 3)
 *   T4 boxed        글 덩어리 중 테두리 · 카드 상자 안에 든 몫 (60 % 넘으면 걸림)
 *   T5 link-arrow   링크 · 버튼 글자나 ::after 의 화살표 (→ ↗ › » …)
 * 실수 (M) — 디자이너가 손으로 가리킬 수 있는 것
 *   M1 contrast     글자 대비 < 4.5 (큰 글자 < 3) — WCAG AA
 *   M2 cta-blend    배경이 있는 버튼이 바깥 배경과 거의 같은 색 (대비 < 1.3 · 테두리 없음)
 *   M3 placeholder  자리표시 글 · 렌더 사고 (확인 예정 · TBD · undefined · NaN · [object Object] …)
 *   M4 overflow     가로 넘침 (페이지 폭 > 창 폭)
 *   M5 misalign     한 줄에 나란한 카드들의 그림 높이가 2 px 넘게 다름
 *   M6 tap-small    폰 폭에서 24 px 보다 작은 터치 목표 (문장 속 링크 제외)
 *   M7 clipped      overflow:hidden 에 잘린 글
 *   M8 js-error     페이지 스크립트 오류 · 실패한 요청
 *
 * ⛔ 이 도구가 못 하는 것
 *   · 취향 · 아름다움은 못 잰다 — 0 이어도 보기 좋다는 뜻이 아니다 (짝 비교는 사람이 한다).
 *   · 캔버스 · 그림 · SVG 속 글자는 못 본다 (DOM 글자와 계산된 스타일만 본다).
 *   · 배경이 그라데이션 · 그림이면 대비를 '모름' 으로 건너뛴다 (그 수를 따로 찍는다).
 *   · 휴리스틱이다 — 걸린 것은 사람이 보고 고치거나, 남기면 이유를 적는다.
 *   · 바깥 글꼴 (Google Fonts) 이 막힌 망에서는 대체 글꼴로 잰다.
 */
'use strict';
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');

function loadPlaywright() {
  const tries = ['playwright', '/opt/node-tools/node_modules/playwright', '/opt/node-tools/node_modules/playwright-core'];
  for (const t of tries) { try { return require(t); } catch (e) { /* next */ } }
  return null;
}

const MIME = { '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.gif': 'image/gif', '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8', '.csv': 'text/csv; charset=utf-8' };
const SHELL_HEAD = '<!doctype html><html lang="ko"><head><meta charset="utf-8">' +
  '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' +
  '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n';

// 파일 대상: 그 폴더를 127.0.0.1 임의 포트로 내준다. 조각 HTML (doctype 없음) 은 공유 페이지처럼 껍데기를 씌운다.
function serveDir(root, entry) {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      let p = decodeURIComponent((req.url || '/').split('?')[0].split('#')[0]);
      if (p === '/' || p === '') p = '/' + entry;
      const f = path.resolve(root, '.' + p);
      if (!(f === root || f.startsWith(root + path.sep)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) {
        res.writeHead(404); res.end('not found'); return;
      }
      const ext = path.extname(f).toLowerCase();
      let body = fs.readFileSync(f);
      if (ext === '.html' || ext === '.htm') {
        const s = body.toString('utf8');
        if (!/^\s*<!doctype/i.test(s)) body = Buffer.from(SHELL_HEAD + s + '\n</body></html>\n', 'utf8');
      }
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
      res.end(body);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

// ---- 페이지 안에서 도는 검사 (직렬화돼서 들어간다 · 바깥 변수 못 씀) ----
function pageAudit(opts) {
  // 폰 문맥 (isMobile) 은 넘친 내용을 보이려고 화면을 축소해 innerWidth 가 커진다 — 레이아웃 폭 (clientWidth) 으로 잰다
  const vw = document.documentElement.clientWidth || window.innerWidth;
  const out = { T1: [], T2: [], T3: [], T4: { boxed: 0, blocks: 0, examples: [] }, T5: [],
                M1: [], M1_unknown: 0, M2: [], M3: [], M4: { docWidth: 0, viewport: vw, offenders: [] },
                M5: [], M6: [], M6_advisory44: 0, M7: [] };
  const LIMIT = opts.limit;
  const push = (arr, x) => { if (arr.length < LIMIT) arr.push(x); };
  const sel = (el) => {
    const parts = [];
    for (let e = el, i = 0; e && e.nodeType === 1 && i < 3; e = e.parentElement, i++) {
      let s = e.tagName.toLowerCase();
      if (e.id) { s += '#' + e.id; parts.unshift(s); break; }
      const cls = (typeof e.className === 'string' ? e.className : '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const txt = (el, n) => (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, n || 60);
  const visible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false;
    const r = el.getBoundingClientRect();
    if (r.width <= 1 || r.height <= 1) return false;
    for (let e = el; e; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (parseFloat(c.opacity) < 0.05) return false;
      if (c.clip && c.clip !== 'auto' && /rect\(\s*0/.test(c.clip)) return false;
    }
    return true;
  };
  const parseColor = (s) => {
    if (!s) return null;
    let m = s.match(/^rgba?\(([^)]+)\)/);
    if (m) {
      const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat);
      return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
    }
    m = s.match(/^color\(srgb\s+([^)]+)\)/);
    if (m) {
      const p = m[1].split(/[\s\/]+/).filter(Boolean).map(parseFloat);
      return { r: p[0] * 255, g: p[1] * 255, b: p[2] * 255, a: p.length > 3 ? p[3] : 1 };
    }
    return null;  // oklch · lab 등은 모름
  };
  const blend = (top, under) => ({ r: top.r * top.a + under.r * (1 - top.a), g: top.g * top.a + under.g * (1 - top.a),
                                   b: top.b * top.a + under.b * (1 - top.a), a: 1 });
  // 효과 배경: 위로 올라가며 배경층을 모으고 바닥부터 합친다. 그라데이션 · 그림을 만나면 모름 (null).
  const bgOf = (el) => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return null;
      const c = parseColor(cs.backgroundColor);
      if (c === null && cs.backgroundColor && !/transparent|rgba\(0, 0, 0, 0\)/.test(cs.backgroundColor)) return null;
      if (c && c.a > 0) { layers.push(c); if (c.a >= 0.999) break; }
    }
    let acc = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = layers.length - 1; i >= 0; i--) acc = blend(layers[i], acc);
    return acc;
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const directText = (el) => Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);
  const SKIP = 'script,style,noscript,template,svg,canvas,math';
  const all = Array.from(document.body.querySelectorAll('*')).filter((e) => !e.closest(SKIP));

  // T1 · T2 · T3 — 제목
  const heads = all.filter((e) => /^H[1-4]$/.test(e.tagName) && visible(e));
  const isEyebrow = (c, h) => {
    if (!c || !visible(c) || c.querySelector('h1,h2,h3,h4,p p')) return false;
    const t = txt(c, 200);
    if (t.length < 1 || t.length > 80) return false;
    const cs = getComputedStyle(c), hs = getComputedStyle(h);
    const fs = parseFloat(cs.fontSize), hfs = parseFloat(hs.fontSize);
    if (!(fs <= 0.75 * hfs)) return false;
    const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing);
    const mono = /mono|courier|consolas|menlo/i.test(cs.fontFamily);
    return cs.textTransform === 'uppercase' || ls >= 0.05 * fs || (mono && fs <= 14);
  };
  const numRe = /^\s*(0\d|\d{1,2}[.)]\s|\d{1,2}\s*[\/·—–-]\s|§\s?\d|(section|part|chapter|step)\s+\d+|[ivx]{1,4}\.\s)/i;
  const numByLevel = {};
  for (const h of heads) {
    let cand = h.previousElementSibling;
    if (!cand && h.parentElement && h.parentElement.firstElementChild === h) cand = h.parentElement.previousElementSibling;
    if (isEyebrow(cand, h)) push(out.T1, { label: txt(cand, 40), heading: txt(h, 50), at: sel(cand) });
    const ht = txt(h, 400);
    for (const k of h.querySelectorAll('*')) {
      const ks = getComputedStyle(k);
      const kt = txt(k, 400);
      if (ks.fontStyle === 'italic' && kt.length > 0 && kt.length < 0.5 * ht.length) {
        push(out.T2, { italic: kt.slice(0, 30), heading: ht.slice(0, 50), at: sel(h) }); break;
      }
    }
    const lead = (cand && isEyebrow(cand, h) ? txt(cand, 40) + ' ' : '') + ht;
    if (numRe.test(ht) || (cand && isEyebrow(cand, h) && numRe.test(txt(cand, 40)))) {
      (numByLevel[h.tagName] = numByLevel[h.tagName] || []).push({ heading: lead.slice(0, 50), at: sel(h) });
    }
  }
  for (const lv of Object.keys(numByLevel)) if (numByLevel[lv].length >= 2) for (const x of numByLevel[lv]) push(out.T3, x);

  // T4 — 상자 몫
  const isBox = (e) => {
    if (e === document.body || e === document.documentElement) return false;
    const r = e.getBoundingClientRect();
    if (r.width >= 0.92 * vw) return false;  // 폭 전체 띠는 상자가 아니다
    const cs = getComputedStyle(e);
    const sides = ['Top', 'Right', 'Bottom', 'Left'];
    const bordered = sides.every((s) => {
      const w = parseFloat(cs['border' + s + 'Width']); const st = cs['border' + s + 'Style']; const c = parseColor(cs['border' + s + 'Color']);
      return w >= 1 && st !== 'none' && st !== 'hidden' && c && c.a >= 0.1;
    });
    if (bordered) return true;
    const own = parseColor(cs.backgroundColor);
    if (own && own.a > 0.04 && parseFloat(cs.borderTopLeftRadius) >= 4 && parseFloat(cs.paddingTop) >= 6) {
      const pb = e.parentElement ? bgOf(e.parentElement) : null;
      const me = bgOf(e);
      if (pb && me && ratio(pb, me) >= 1.04) return true;
    }
    return false;
  };
  const boxCache = new Map();
  const inBox = (el) => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      if (!boxCache.has(e)) boxCache.set(e, isBox(e));
      if (boxCache.get(e)) return e;
    }
    return null;
  };
  for (const el of all) {
    if (!directText(el) || !visible(el)) continue;
    if (el.closest('table,button,input,select,textarea,pre,code,label,nav,header,footer')) continue;
    const t = Array.from(el.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent).join('').trim();
    if (t.length < 15) continue;
    out.T4.blocks++;
    const b = inBox(el);
    if (b) { out.T4.boxed++; if (out.T4.examples.length < 3) out.T4.examples.push(sel(b)); }
  }

  // T5 — 링크 · 버튼 화살표
  const ARROW = /[→↗↘⟶➔➜➝⇢›»]|->/;
  for (const el of all.filter((e) => e.matches('a[href],button,[role=button],summary') && visible(e))) {
    const after = getComputedStyle(el, '::after').content || '', before = getComputedStyle(el, '::before').content || '';
    const t = txt(el, 80);
    if (ARROW.test(t) || ARROW.test(after) || ARROW.test(before)) push(out.T5, { text: t.slice(0, 40), at: sel(el) });
  }

  // M1 — 글자 대비
  for (const el of all) {
    if (!directText(el) || !visible(el)) continue;
    const cs = getComputedStyle(el);
    const fg0 = parseColor(cs.color); const bg = bgOf(el);
    if (!fg0 || !bg) { out.M1_unknown++; continue; }
    const fg = fg0.a < 1 ? blend(fg0, bg) : fg0;
    const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight, 10) || 400;
    const large = fs >= 24 || (fs >= 18.66 && fw >= 700);
    const r = ratio(fg, bg);
    if (r < (large ? 3 : 4.5)) push(out.M1, { ratio: Math.round(r * 100) / 100, need: large ? 3 : 4.5, text: txt(el, 36), at: sel(el) });
  }
  // M2 — 버튼이 배경에 묻힘
  for (const el of all.filter((e) => e.matches('button,a[href],[role=button],input[type=submit]') && visible(e))) {
    const cs = getComputedStyle(el); const own = parseColor(cs.backgroundColor);
    if (!own || own.a < 0.5) continue;
    const bw = parseFloat(cs.borderTopWidth) || 0; const bc = parseColor(cs.borderTopColor);
    const pbg = el.parentElement ? bgOf(el.parentElement) : null; const me = bgOf(el);
    if (!pbg || !me) continue;
    const borderVisible = bw >= 1 && bc && bc.a >= 0.3 && ratio(blend(bc, pbg), pbg) >= 1.5;
    // 테두리 대신 box-shadow 고리 (spread ≥ 1px) 로 윤곽을 그린 버튼도 보이는 가장자리로 친다
    const ringVisible = (cs.boxShadow || '').split(/,(?![^(]*\))/).some((sh) => {
      const col = parseColor((sh.match(/(rgba?\([^)]*\)|color\([^)]*\))/) || [])[0]);
      const nums = sh.replace(/(rgba?\([^)]*\)|color\([^)]*\))/, '').match(/-?[\d.]+px/g) || [];
      const spread = nums.length >= 4 ? parseFloat(nums[3]) : 0;
      return col && spread >= 1 && col.a >= 0.3 && ratio(blend(col, pbg), pbg) >= 1.5;
    });
    if (!borderVisible && !ringVisible && ratio(me, pbg) < 1.3) push(out.M2, { text: txt(el, 30), ratio: Math.round(ratio(me, pbg) * 100) / 100, at: sel(el) });
  }
  // M3 — 자리표시 글 · 렌더 사고
  const PH = /(확인 예정|추후 (기재|공개|추가)|준비 ?중입니다|\bTBD\b|\bTODO\b|\bFIXME\b|lorem ipsum|\bplaceholder\b|coming soon|\?\?\?|\bundefined\b|\bNaN\b|\[object Object\]|\bnull\b(?![-_]))/i;
  for (const el of all) {
    if (!directText(el) || !visible(el)) continue;
    const t = Array.from(el.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ');
    const m = t.match(PH);
    if (m) push(out.M3, { hit: m[0], text: t.replace(/\s+/g, ' ').trim().slice(0, 50), at: sel(el) });
  }
  // M4 — 가로 넘침
  out.M4.docWidth = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
  if (out.M4.docWidth > vw + 1) {
    const scrollerAbove = (e) => { for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') return true; } return false; };
    const offs = all.filter((e) => visible(e) && e.getBoundingClientRect().right > vw + 1 && !scrollerAbove(e));
    const leaves = offs.filter((e) => !offs.some((o) => o !== e && e.contains(o)));
    leaves.sort((a, b) => b.getBoundingClientRect().right - a.getBoundingClientRect().right);
    for (const e of leaves.slice(0, LIMIT)) out.M4.offenders.push({ right: Math.round(e.getBoundingClientRect().right), at: sel(e), text: txt(e, 30) });
  }
  // M5 — 나란한 카드의 그림 높이
  for (const c of all.filter((e) => { const d = getComputedStyle(e).display; return /grid|flex/.test(d) && visible(e); })) {
    const kids = Array.from(c.children).filter(visible);
    if (kids.length < 2) continue;
    const rows = {};
    for (const k of kids) { const top = Math.round(k.getBoundingClientRect().top / 4); (rows[top] = rows[top] || []).push(k); }
    for (const row of Object.values(rows)) {
      if (row.length < 2) continue;
      const media = row.map((k) => Array.from(k.querySelectorAll('img,svg,canvas,video,picture')).find(visible)).filter(Boolean);
      if (media.length < 2 || media.length !== row.length) continue;
      const hs = media.map((m) => m.getBoundingClientRect().height);
      const d = Math.max(...hs) - Math.min(...hs);
      if (d > 2) push(out.M5, { diff_px: Math.round(d), at: sel(c) });
    }
  }
  // M6 — 터치 목표 (폰 폭에서만 의미)
  if (opts.phone) {
    for (const el of all.filter((e) => e.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[tabindex]:not([tabindex="-1"])') && visible(e))) {
      const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
      if (cs.display === 'inline' && el.parentElement) {
        const pt = txt(el.parentElement, 2000).length, et = txt(el, 400).length;
        if (pt - et > 10) continue;  // 문장 속 링크 (WCAG 2.5.8 예외)
      }
      if (r.width < 24 || r.height < 24) push(out.M6, { w: Math.round(r.width), h: Math.round(r.height), text: txt(el, 24), at: sel(el) });
      else if (r.width < 44 || r.height < 44) out.M6_advisory44++;
    }
  }
  // M7 — 잘린 글
  for (const el of all) {
    if (!visible(el)) continue;
    const cs = getComputedStyle(el);
    if (!/(hidden|clip)/.test(cs.overflowX + ' ' + cs.overflowY)) continue;
    if (!(el.innerText || '').trim()) continue;
    if (el.clientWidth === 0 || el.clientHeight === 0) continue;
    if (cs.textOverflow === 'ellipsis') continue;
    const cut = el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2;
    if (cut && !el.querySelector('canvas,svg,img,video')) push(out.M7, { text: txt(el, 36), at: sel(el) });
  }
  return out;
}

async function auditUrl(pw, url, vp, limit, waitMs) {
  let browser;
  try { browser = await pw.chromium.launch(); }
  catch (e) { browser = await pw.chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); }
  try {
    const ctx = await browser.newContext({ viewport: { width: vp.w, height: vp.h }, deviceScaleFactor: 1, isMobile: !!vp.phone, hasTouch: !!vp.phone,
      colorScheme: vp.dark ? 'dark' : 'light' });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push('pageerror: ' + String(e.message || e).slice(0, 160)));
    page.on('requestfailed', (r) => { const u = r.url(); if (!/fonts\.(googleapis|gstatic)\.com/.test(u)) errors.push('requestfailed: ' + u.slice(0, 120)); });
    page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text().slice(0, 160)); });
    await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    try { await page.waitForLoadState('networkidle', { timeout: 8000 }); } catch (e) { /* 바깥 글꼴이 막히면 안 끝날 수 있다 */ }
    await page.waitForTimeout(waitMs);
    const r = await page.evaluate(pageAudit, { limit, phone: vp.phone });
    r.M8 = errors.filter((e) => !/favicon/.test(e)).slice(0, limit);
    return r;
  } finally { await browser.close(); }
}

function summarize(name, vp, r) {
  const pct = r.T4.blocks ? Math.round((100 * r.T4.boxed) / r.T4.blocks) : 0;
  const tells = { eyebrow: r.T1.length, 'italic-word': r.T2.length, numbered: r.T3.length, 'boxed%': pct, 'link-arrow': r.T5.length };
  const mistakes = { contrast: r.M1.length, 'cta-blend': r.M2.length, placeholder: r.M3.length,
    overflow: r.M4.docWidth > vp.w + 1 ? 1 : 0, misalign: r.M5.length, 'tap<24': vp.phone ? r.M6.length : '—',
    clipped: r.M7.length, 'js-error': r.M8.length };
  const tellHits = r.T1.length + r.T2.length + r.T3.length + (pct > 60 ? 1 : 0) + r.T5.length;
  const mistakeHits = r.M1.length + r.M2.length + r.M3.length + mistakes.overflow + r.M5.length + (vp.phone ? r.M6.length : 0) + r.M7.length + r.M8.length;
  const fmt = (o) => Object.entries(o).map(([k, v]) => k + ' ' + v).join(' · ');
  const lines = [`[${name} ${vp.w}×${vp.h}] 기계 티: ${fmt(tells)} (상자 ${r.T4.boxed}/${r.T4.blocks})`,
                 `    실수: ${fmt(mistakes)}${r.M1_unknown ? ' (대비 모름 ' + r.M1_unknown + ')' : ''}${vp.phone ? ' (44 px 미만 권고 ' + r.M6_advisory44 + ')' : ''}`];
  const ex = (tag, arr, f) => { for (const x of arr.slice(0, 4)) lines.push(`    - ${tag}: ${f(x)}`); };
  ex('eyebrow', r.T1, (x) => `"${x.label}" 위 → "${x.heading}"`);
  ex('italic', r.T2, (x) => `"${x.italic}" in "${x.heading}"`);
  ex('numbered', r.T3, (x) => `"${x.heading}"`);
  if (pct > 60) lines.push(`    - boxed: ${pct}% e.g. ${r.T4.examples.join(' | ')}`);
  ex('arrow', r.T5, (x) => `"${x.text}" (${x.at})`);
  ex('contrast', r.M1, (x) => `${x.ratio} < ${x.need} "${x.text}" (${x.at})`);
  ex('cta-blend', r.M2, (x) => `${x.ratio} "${x.text}" (${x.at})`);
  ex('placeholder', r.M3, (x) => `'${x.hit}' "${x.text}" (${x.at})`);
  if (mistakes.overflow) ex('overflow', r.M4.offenders, (x) => `right ${x.right} > ${vp.w} ${x.at} "${x.text}"`);
  ex('misalign', r.M5, (x) => `${x.diff_px}px (${x.at})`);
  ex('tap', r.M6, (x) => `${x.w}×${x.h} "${x.text}" (${x.at})`);
  ex('clipped', r.M7, (x) => `"${x.text}" (${x.at})`);
  ex('js', r.M8, (x) => x);
  return { lines, tellHits, mistakeHits, tells, mistakes };
}

async function run(target, args) {
  const pw = loadPlaywright();
  if (!pw) { console.error('playwright 를 못 찾았다 (require("playwright") · /opt/node-tools)'); return 2; }
  let url = target, srv = null;
  if (!/^https?:\/\//.test(target)) {
    const f = path.resolve(target);
    if (!fs.existsSync(f)) { console.error('없는 파일: ' + f); return 2; }
    srv = await serveDir(path.dirname(f), path.basename(f));
    url = `http://127.0.0.1:${srv.address().port}/${encodeURIComponent(path.basename(f))}`;
  }
  const vps = [];
  if (!args.includes('--phone')) vps.push({ name: 'desktop', w: 1440, h: 900, phone: false });
  if (!args.includes('--desktop')) vps.push({ name: 'phone', w: 390, h: 844, phone: true });
  if (args.includes('--dark')) for (const v of vps) { v.dark = true; v.name += ' · 어두운 모드'; }
  const li = args.indexOf('--limit'); const limit = li >= 0 ? parseInt(args[li + 1], 10) || 12 : 12;
  const wi = args.indexOf('--wait'); const waitMs = wi >= 0 ? parseInt(args[wi + 1], 10) || 1500 : 1500;
  const result = { target, viewports: {} };
  let worst = 0;
  try {
    for (const vp of vps) {
      const r = await auditUrl(pw, url, vp, limit, waitMs);
      const s = summarize(vp.name, vp, r);
      console.log(s.lines.join('\n'));
      result.viewports[vp.name] = { tells: s.tells, mistakes: s.mistakes, raw: r };
      worst = Math.max(worst, s.tellHits + s.mistakeHits);
    }
  } finally { if (srv) srv.close(); }
  const ji = args.indexOf('--json');
  if (ji >= 0 && args[ji + 1]) fs.writeFileSync(args[ji + 1], JSON.stringify(result, null, 1));
  console.log(worst ? `걸림 ${worst} — 고치거나, 남기면 이유를 보고에 적는다` : '걸린 것 없음 (취향은 이 도구가 못 잰다)');
  return worst ? 1 : 0;
}

// ---- selftest: 나쁜 페이지는 검사마다 잡혀야 하고 (음성 경로), 깨끗한 페이지는 0 이어야 한다 ----
const BAD = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:0;background:#fff;color:#111;font:16px/1.5 sans-serif} .eb{font-size:11px;text-transform:uppercase;letter-spacing:.2em}
.card{border:1px solid #ccc;border-radius:8px;padding:12px;margin:8px;width:300px} .row{display:flex;gap:8px}
.low{color:#bbb} .cta{background:#1f6b3a;color:#fff;border:0;padding:12px 20px} .band{background:#1f6b3a;padding:20px}
.wide{width:900px;height:20px;background:#eee} .clip{overflow:hidden;height:16px;width:120px;white-space:nowrap} .tiny{font-size:10px;padding:0}</style></head><body>
<p class="eb">Overview</p><h2>01 Mission <em>profile</em></h2>
<p class="eb">Next</p><h2>02 Station overview</h2>
<div class="card"><p>This paragraph sits inside a bordered card box for sure.</p></div>
<div class="card"><p>Another paragraph that also sits inside a bordered card.</p></div>
<div class="card"><p>Third paragraph inside a bordered card, again and again.</p></div>
<p class="low">Low contrast grey text that nobody can read on white.</p>
<div class="band"><button class="cta">Book now</button></div>
<p><a href="#f" style="display:inline-block;background:#fff;color:#111;padding:12px;box-shadow:inset 0 0 0 1px rgba(0,0,0,.05)">Faint ring</a></p>
<p><a href="#x">Read the report →</a></p>
<p>응답 시간은 확인 예정</p>
<div class="wide"></div>
<div class="row"><div><img width="100" height="80" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="><p>a</p></div><div><img width="100" height="65" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="><p>b</p></div></div>
<div class="clip">This text is far too long to fit in the clipped box at all</div>
<button class="tiny">x</button>
<script>throw new Error("boom")</script>
</body></html>`;
const GOOD = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:0;background:#fff;color:#111;font:16px/1.6 sans-serif;padding:0 16px} h2{font-size:28px}
.row{display:flex;gap:16px;flex-wrap:wrap} .btn{display:inline-block;background:#1f4fd1;color:#fff;padding:12px 20px;text-decoration:none}
a{color:#1a44b8} .ring{display:inline-block;background:#fff;color:#111;padding:12px 20px;box-shadow:inset 0 0 0 1px #555;text-decoration:none}</style></head><body>
<h2>Mission profile</h2>
<p>A plain paragraph of body text with enough length to count as a block of prose here.</p>
<p>Another paragraph, set on the page without any surrounding box or card at all.</p>
<div class="row"><div><img width="100" height="80" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="><p>a</p></div><div><img width="100" height="80" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="><p>b</p></div></div>
<p>Read <a href="#r">the full report</a> for the method and the limits of the model used.</p>
<p><a class="btn" href="#go">Open the station view</a></p>
<p><a class="ring" href="#ring">Ring outlined button</a></p>
</body></html>`;

async function selftest() {
  const pw = loadPlaywright();
  if (!pw) { console.log('SKIP — playwright 없음'); return 0; }
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'aitell-'));
  fs.writeFileSync(path.join(dir, 'bad.html'), BAD);
  fs.writeFileSync(path.join(dir, 'good.html'), GOOD);
  const srv = await serveDir(dir, 'bad.html');
  const base = `http://127.0.0.1:${srv.address().port}/`;
  let fails = 0, n = 0;
  const ok = (c, m) => { n++; if (c) console.log('  ok  ' + m); else { fails++; console.log('  FAIL ' + m); } };
  try {
    const ph = { w: 390, h: 844, phone: true }, dk = { w: 1440, h: 900, phone: false };
    const b = await auditUrl(pw, base + 'bad.html', ph, 12, 300);
    ok(b.T1.length >= 2, `T1 eyebrow 잡음 (${b.T1.length})`);
    ok(b.T2.length >= 1, `T2 italic-word 잡음 (${b.T2.length})`);
    ok(b.T3.length >= 2, `T3 numbered 잡음 (${b.T3.length})`);
    ok(b.T4.blocks > 0 && b.T4.boxed / b.T4.blocks > 0.4, `T4 상자 몫 큼 (${b.T4.boxed}/${b.T4.blocks})`);
    ok(b.T5.length >= 1, `T5 link-arrow 잡음 (${b.T5.length})`);
    ok(b.M1.some((x) => /Low contrast/.test(x.text)), `M1 contrast 잡음 (${b.M1.length})`);
    ok(b.M2.some((x) => /Book now/.test(x.text)), `M2 cta-blend 잡음 (${b.M2.length})`);
    ok(b.M2.some((x) => /Faint ring/.test(x.text)), 'M2 흐린 고리는 윤곽으로 안 친다');
    ok(b.M3.some((x) => /확인 예정/.test(x.hit)), `M3 placeholder 잡음 (${b.M3.length})`);
    ok(b.M4.docWidth > 391 && b.M4.offenders.length >= 1, `M4 overflow 잡음 (doc ${b.M4.docWidth})`);
    ok(b.M5.length >= 1, `M5 misalign 잡음 (${b.M5.length})`);
    ok(b.M6.some((x) => x.text === 'x'), `M6 tap-small 잡음 (${b.M6.length})`);
    ok(b.M7.length >= 1, `M7 clipped 잡음 (${b.M7.length})`);
    ok(b.M8.some((x) => /boom/.test(x)), `M8 js-error 잡음 (${b.M8.length})`);
    for (const vp of [ph, dk]) {
      const g = await auditUrl(pw, base + 'good.html', vp, 12, 300);
      const s = summarize('good', vp, g);
      ok(s.tellHits === 0 && s.mistakeHits === 0, `깨끗한 페이지 ${vp.w}px = 0 (${s.lines.join(' / ').replace(/\s+/g, ' ')})`);
      ok(g.T4.blocks >= 3 && g.T4.boxed === 0, `깨끗한 페이지 상자 0 (${g.T4.boxed}/${g.T4.blocks})`);
    }
    // 어두운 모드에서만 안 읽히는 상자 — 바탕은 밝게 박혀 있고 글자색은 모드를 따라간다
    fs.writeFileSync(path.join(dir, 'dark.html'), `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>t</title><style>
      body{margin:24px;font:16px/1.6 sans-serif;color:#1a2230;background:#fff}@media(prefers-color-scheme:dark){body{color:#e8ebf2;background:#0e1320}}</style></head><body>
      <p>본문은 두 모드에서 다 읽힌다.</p><p style="background:#fffbeb;padding:12px">이 경고는 어두운 모드에서 안 읽힌다.</p></body></html>`);
    const li = await auditUrl(pw, base + 'dark.html', dk, 12, 100), da = await auditUrl(pw, base + 'dark.html', { ...dk, dark: true }, 12, 100);
    ok(li.M1.length === 0 && da.M1.length === 1 && /안 읽힌다/.test(da.M1[0].text), `어두운 모드에서만 걸리는 대비 (밝은 ${li.M1.length} · 어두운 ${da.M1.length})`);
    // 조각 HTML 에 껍데기를 씌우는지 (공유 페이지 규약)
    fs.writeFileSync(path.join(dir, 'frag.html'), '<title>t</title><p>조각 한글 문장입니다 — 글자가 깨지면 안 된다.</p>');
    // 폰 문맥은 isMobile 이라 meta viewport 가 없으면 레이아웃 폭이 980 이 된다 — 껍데기가 viewport 를 넣는지 본다
    const fr = await auditUrl(pw, base + 'frag.html', ph, 12, 100);
    ok(fr.M3.length === 0 && fr.M8.length === 0 && fr.M4.viewport === 390, `조각 HTML 을 껍데기로 내준다 (오류 0 · 폰 폭 ${fr.M4.viewport})`);
  } finally { srv.close(); }
  console.log(fails ? `selftest FAIL ${fails}/${n}` : `selftest ${n}/${n} ok`);
  return fails ? 1 : 0;
}

(async () => {
  const args = process.argv.slice(2);
  let rc;
  if (args.includes('--selftest')) rc = await selftest();
  else if (!args.length || args[0].startsWith('--')) { console.error('쓰는 법: node tools/design/ai_tell_check.js <파일|주소> [--phone|--desktop] [--dark] [--json out.json] | --selftest'); rc = 2; }
  else rc = await run(args[0], args.slice(1));
  process.exit(rc);
})().catch((e) => { console.error(e); process.exit(2); });
