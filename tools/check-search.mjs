// Exercise the same generated public index the browser uses, without a server or a personal deck.
import assert from 'node:assert/strict';
import { build } from 'esbuild';

const { outputFiles } = await build({
  stdin: { contents: `
    export * from './src/ui/search-index.ts';
    export * from './src/ui/map-deck.ts';
    export * from './src/data.ts';
    export * from './src/search-text.ts';
  `, resolveDir: process.cwd() },
  bundle: true, format: 'esm', write: false, platform: 'node',
});
const { searchAll, mapDeck, noteWords, notes, notesFor, supplementFor, prefectures,
  normalizeSearch, transit, places, festivals, mountains, mascots } =
  await import('data:text/javascript;base64,' + Buffer.from(outputFiles[0].text).toString('base64'));

let count = 0;
const failures = [];
function check(queries, test, description) {
  for (const q of new Set(queries.filter(Boolean))) {
    if (!normalizeSearch(q)) continue;
    if (!searchAll(q).some(({target}) => test(target))) failures.push(`${q} → ${description}`);
    count++;
  }
}
const names = t => [t.ja, t.kana, t.ko];
function visit(items) {
  for (const item of items ?? []) {
    const term = noteWords.get(item)?.term;
    check([item.t, item.ko, item.sub, item.gloss, item.cap, ...(term ? names(term) : [])],
      t => t.item === item || t.ward === item.t || t.item?.t === item.t, item.t);
    visit(item.children);
  }
}
for (const p of prefectures) {
  check(names(p.name), t => t.kind === 'prefecture' && t.slug === p.slug, p.slug);
  visit(notesFor(p).items);
  visit(supplementFor(p));
  for (const v of [...p.meibutsu, ...p.spots, p.hitokoto]) check(names(v), t => t.term === v.ja, v.ja);
}
for (const r of Object.values(notes.regions)) visit(r.items);
for (const e of notes.extras) visit(e.items);
for (const a of transit.airports) check([...names(a.name), a.iata], t => t.airportId === a.id, a.id);
for (const line of transit.shinkansen) {
  check(names(line.name), t => t.lineId === line.id, line.id);
  for (const s of line.stations) check([s.ja + '駅', s.kana + 'えき', s.ko + '역'], t => t.station === s.ja, s.ja);
}
for (const w of places.wards) check(names(w.name), t => t.ward === w.name.ja, w.id);
for (const f of festivals) check(names(f), t => t.festivalId === f.id, f.id);
for (const m of mascots.filter(m => !m.secret)) check(names(m.name), t => t.mascotId === m.id, m.id);
for (const r of mountains.ranges) check(names(r.name), t => t.rangeNo === r.no, r.name.ja);
for (const c of mapDeck.cards) check([c.ja, c.reading, c.ko], t => t.cardId === c.id, c.id);
assert.equal(searchAll('　').length, 0);
check(['おもてさんど', 'オモテサンドウ', '오모테 산도', '表参道'], t => t.item?.t === '表参道', 'ward note');
check(['ぎゅうたん', 'ｷﾞｭｳﾀﾝ'], t => t.item?.t === '牛タン', 'Miyagi note');
check(['8/2', '8月2日', '8월 2일'], t => t.festivalId === 'nebuta', 'festival date');
check(['노션', 'Notion 연결'], t => t.hash === '#words/notion', 'Notion connection');
assert.deepEqual(failures, []);
console.log(`✓ ${count} public search checks, ${mapDeck.cards.length} map cards`);
