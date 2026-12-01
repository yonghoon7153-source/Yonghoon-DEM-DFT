#!/usr/bin/env node
// build_usage_docx.js — 월별 '서버 용도 설명서' (3 번 서류) 를 HWP 양식 모양 그대로 docx 로 만든다.
//
// 왜: 양식은 HWP (서 버 용 도 설 명 서 · 1. 품명 표 · 2. 용도 설명 칸) 인데 본문 원본은
//     kb/reports/gabia_server_usage_YYYY_MM.txt 다 (7–10 월 관례). 2026-12-01 사용자가 docx 로 달라고 했고
//     DEM 쪽 글과 합칠 것이라 Word 에서 바로 고칠 수 있는 꼴이 필요했다.
//
//   node tools/reports/build_usage_docx.js kb/reports/gabia_server_usage_2026_11.txt out.docx
//   node tools/reports/build_usage_docx.js --selftest
//
// 입력 꼴: 첫 줄 = 제목 · '영문법' · '국문법' 다음 줄 = 품명 · '2. 용도 설명' 뒤 = 본문 (빈 줄로 문단을 가른다).
// 유니코드 아래첨자 숫자 (Li₆PS₅Cl) 는 진짜 아래첨자 서식으로 바꾼다 — 글꼴에 아래첨자 글리프가 없어도 바르게 나온다.
//
// ⛔ 못 하는 것
//   · HWP 파일을 만들지 않는다 (docx 만) · HWP 를 읽지 않는다 (양식 모양은 2026-10 HWP 미리보기에서 잰 값을 박아 뒀다).
//   · 글꼴은 '바탕' 이름만 적는다 — 없는 PC 에서는 Word 가 다른 글꼴로 그린다 (줄 바꿈 위치가 달라질 수 있다).
//   · 본문 내용을 고치거나 검사하지 않는다 — 값 규율 (판독 전 값 · 점착 W 값 · 인용위험 값) 은 txt 를 쓸 때 사람이 지킨다.
//   · 쪽 수를 맞추려고 글자 크기 · 여백을 줄이지 않는다 (본문 10 pt = 양식 크기).
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  AlignmentType, VerticalAlign, BorderStyle, VerticalMergeType, LineRuleType,
} = require('docx');

const FONT = { ascii: '바탕', eastAsia: '바탕', hAnsi: '바탕', cs: '바탕' };
const SUB = { '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9' };

function parse(txt) {
  const lines = txt.replace(/\r\n/g, '\n').split('\n');
  const title = (lines[0] || '').trim();
  const field = (label) => { const i = lines.findIndex((l) => l.trim() === label); return i >= 0 && i + 1 < lines.length ? lines[i + 1].trim() : ''; };
  const enName = field('영문법'), koName = field('국문법');
  const cut = txt.indexOf('2. 용도 설명');
  const bodyRaw = cut >= 0 ? txt.slice(cut + '2. 용도 설명'.length) : '';
  const paras = bodyRaw.replace(/\r\n/g, '\n').split(/\n\s*\n/).map((p) => p.replace(/\s*\n\s*/g, ' ').trim()).filter(Boolean);
  const missing = [];
  if (!title) missing.push('제목 (첫 줄)');
  if (!enName) missing.push("'영문법' 다음 줄");
  if (!koName) missing.push("'국문법' 다음 줄");
  if (cut < 0) missing.push("'2. 용도 설명' 줄");
  else if (!paras.length) missing.push('본문 문단');
  return { title, enName, koName, paras, missing };
}

function runs(text, opts = {}) {
  const out = []; let buf = '', sub = '';
  const push = (t, s) => { if (t) out.push(new TextRun({ text: t, font: FONT, ...(s ? { subScript: true } : {}), ...opts })); };
  for (const ch of text) {
    if (SUB[ch]) { push(buf, false); buf = ''; sub += SUB[ch]; } else { push(sub, true); sub = ''; buf += ch; }
  }
  push(buf, false); push(sub, true);
  return out;
}

function build({ title, enName, koName, paras }) {
  const MM = 56.7; // DXA per mm
  const W = Math.round(210 * MM), MARGIN_LR = Math.round(20 * MM);
  const TABLE_W = W - 2 * MARGIN_LR; // 170 mm — HWP 미리보기 표 폭
  const COL = [Math.round(38.5 * MM), Math.round(32.8 * MM)];
  COL.push(TABLE_W - COL[0] - COL[1]);
  const B = { style: BorderStyle.SINGLE, size: 6, color: '000000' };
  const borders = { top: B, bottom: B, left: B, right: B };
  const SZ = 20; // 10 pt
  const line = { line: 336, lineRule: LineRuleType.AUTO }; // 1.4 줄 (HWP 160 % 근처)
  const center = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 }, children: runs(t, { size: 22 }) });
  const cell = (children, width, more = {}) => new TableCell({ borders, margins: { top: 80, bottom: 80, left: 120, right: 120 }, width: { size: width, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, children, ...more });
  const rows = [
    new TableRow({ height: { value: 620, rule: 'atLeast' }, children: [
      cell([center('1. 품명')], COL[0], { verticalMerge: VerticalMergeType.RESTART }),
      cell([center('영문법')], COL[1]), cell([center(enName)], COL[2])] }),
    new TableRow({ height: { value: 620, rule: 'atLeast' }, children: [
      cell([new Paragraph({ children: [] })], COL[0], { verticalMerge: VerticalMergeType.CONTINUE }),
      cell([center('국문법')], COL[1]), cell([center(koName)], COL[2])] }),
    new TableRow({ children: [new TableCell({
      borders, margins: { top: 100, bottom: 140, left: 140, right: 140 }, columnSpan: 3,
      width: { size: TABLE_W, type: WidthType.DXA }, verticalAlign: VerticalAlign.TOP,
      children: [
        new Paragraph({ spacing: { before: 0, after: 60, ...line }, children: runs(' 2. 용도 설명', { size: SZ }) }),
        ...paras.map((p) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 0, after: 80, ...line }, children: runs(p, { size: SZ }) })),
      ] })] }),
  ];
  return new Document({
    creator: 'usage-statement', title: title.replace(/\s+/g, ''),
    styles: { default: { document: { run: { font: FONT, size: SZ } } } },
    sections: [{
      properties: { page: { size: { width: W, height: Math.round(297 * MM) }, margin: { top: Math.round(20 * MM), bottom: Math.round(15 * MM), left: MARGIN_LR, right: MARGIN_LR } } },
      children: [
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 280 }, children: runs(title, { size: 40, bold: true, underline: {} }) }),
        new Table({ width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: COL, rows }),
      ],
    }],
  });
}

async function makeFile(src, out) {
  const p = parse(fs.readFileSync(src, 'utf8'));
  if (p.missing.length) { console.error('입력 꼴이 다르다 — 못 찾음: ' + p.missing.join(' · ')); return 2; }
  fs.writeFileSync(out, await Packer.toBuffer(build(p)));
  console.log(`wrote ${out} · 문단 ${p.paras.length} · 본문 ${p.paras.join('').length} 자`);
  return 0;
}

async function selftest() {
  const JSZip = require(require.resolve('jszip', { paths: [path.dirname(require.resolve('docx'))] }));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'usage_docx_'));
  let ok = 0, bad = 0;
  const ck = (name, cond) => { console.log((cond ? '  ✓ ' : '  ✗ ') + name); cond ? ok++ : bad++; };
  const good = '서 버 용 도 설 명 서\n\n1. 품명\n영문법\nGABIA GPU SERVER (RTX A6000)\n국문법\n가비아 GPU 서버호스팅 (RTX A6000)\n\n 2. 용도 설명\n\n첫 문단 Li₆PS₅Cl 과 B₂O₃ & <표>.\n\n② 둘째 문단\n줄이 바뀐 이어짐.\n';
  fs.writeFileSync(path.join(dir, 'good.txt'), good);
  const rc = await makeFile(path.join(dir, 'good.txt'), path.join(dir, 'good.docx'));
  ck('양성: 바른 입력 → rc 0', rc === 0);
  const xml = await (await JSZip.loadAsync(fs.readFileSync(path.join(dir, 'good.docx')))).file('word/document.xml').async('string');
  const text = xml.replace(/<w:tab\/>/g, '\t').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
  ck('제목 · 영문 · 국문 품명이 들어갔다', text.includes('서 버 용 도 설 명 서') && text.includes('GABIA GPU SERVER (RTX A6000)') && text.includes('가비아 GPU 서버호스팅 (RTX A6000)'));
  ck('아래첨자 숫자가 보통 숫자 + 아래첨자 서식으로 (Li6PS5Cl · subscript 서식 4 곳)', text.includes('Li6PS5Cl') && (xml.match(/w:vertAlign w:val="subscript"/g) || []).length === 4);
  ck('특수문자 (& · <>) 가 깨지지 않았다', text.includes('& <표>'));
  ck('문단 안 줄바꿈은 한 문단으로 이어진다', text.includes('② 둘째 문단 줄이 바뀐 이어짐.'));
  ck('세로 병합 (1. 품명) 이 있다', xml.includes('w:vMerge w:val="restart"') && /<w:vMerge\/>|w:vMerge w:val="continue"/.test(xml));
  const neg = [
    ['[음성] 2. 용도 설명 줄이 없으면 rc 2', good.replace(' 2. 용도 설명', ' 2. 용도')],
    ['[음성] 국문법 줄이 없으면 rc 2', good.replace('국문법', '국문')],
    ['[음성] 본문이 비면 rc 2', good.split(' 2. 용도 설명')[0] + ' 2. 용도 설명\n\n'],
  ];
  for (const [name, t] of neg) {
    fs.writeFileSync(path.join(dir, 'bad.txt'), t);
    const r = await makeFile(path.join(dir, 'bad.txt'), path.join(dir, 'bad.docx'));
    ck(name, r === 2 && !fs.existsSync(path.join(dir, 'bad.docx')));
  }
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(`selftest ${ok}/${ok + bad}`);
  return bad ? 1 : 0;
}

(async () => {
  const a = process.argv.slice(2);
  if (a[0] === '--selftest') process.exit(await selftest());
  if (a.length !== 2) { console.error('사용: build_usage_docx.js <txt> <out.docx> | --selftest'); process.exit(64); }
  process.exit(await makeFile(a[0], a[1]));
})();
