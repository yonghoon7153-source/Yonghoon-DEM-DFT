// Exercise the same generated public index the browser uses, without a server or a personal deck.
import assert from 'node:assert/strict';
import { build } from 'esbuild';

const { outputFiles } = await build({
  stdin: { contents: `
    export * from './src/ui/search-index.ts';
    export * from './src/ui/note-terms.ts';
    export { currentNews, publishedNews, kindLabel } from './src/regional-news.ts';
    export { default as conversation } from './data/word-cards.json';
    export { default as words } from './data/words.json';
    export * from './src/data.ts';
    export * from './src/search-text.ts';
  `, resolveDir: process.cwd() },
  bundle: true, format: 'esm', write: false, platform: 'node',
});
const { searchAll, currentNews, publishedNews, kindLabel, conversation, words, noteWords, notes, notesFor, supplementFor, prefectures, regions,
  normalizeSearch, transit, places, festivals, mountains, mascots } =
  await import('data:text/javascript;base64,' + Buffer.from(outputFiles[0].text).toString('base64'));

let count = 0;
const failures = [];
function check(queries, test, description) {
  for (const q of new Set(queries.filter(Boolean))) {
    if (!normalizeSearch(q)) continue;
    const hits = searchAll(q);
    if (!hits.some(({target}) => test(target))) failures.push(`${q} → ${description}`);
    assert(!hits.some(({target}) => target.kind === 'card' && target.deckId !== 'conversation'), q);
    count++;
  }
}
const names = t => [t.ja, t.kana, t.ko];
function visit(items) {
  for (const item of items ?? []) {
    const term = noteWords.get(item);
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
for (const r of regions) check(names(r.name), t => t.regionId === r.id, r.id);
for (const c of places.cities) check(names(c.name), t => t.kind === 'map' && t.at === c.at, c.id);
for (const a of transit.airports) check([...names(a.name), a.iata], t => t.airportId === a.id, a.id);
for (const line of transit.shinkansen) {
  check(names(line.name), t => t.lineId === line.id, line.id);
  for (const s of line.stations) check([s.ja + '駅', s.kana + 'えき', s.ko + '역'], t => t.station === s.ja, s.ja);
}
for (const w of places.wards) check(names(w.name), t => t.ward === w.name.ja, w.id);
for (const f of festivals) check(names(f), t => t.festivalId === f.id, f.id);
for (const m of mascots.filter(m => !m.secret)) check(names(m.name), t => t.mascotId === m.id, m.id);
for (const r of mountains.ranges) check(names(r.name), t => t.rangeNo === r.no, r.name.ja);
for (const c of conversation.cards) check([c.ja, c.reading, c.ko, c.en, c.jaExample, c.koExample, c.enExample],
  t => t.kind === 'card' && t.deckId === 'conversation' && t.cardId === c.id, c.id);
assert.deepEqual(Object.keys(words), ['resources']);
for (const n of words.resources) {
  assert(!/notion\.(com|so)/i.test(n.url));
  check([n.title, n.label, n.provider], t => t.kind === 'study' && t.url === n.url, n.title);
}
const regionalNews = currentNews();
const alert = { kind: 'notice', date: '2026-12-12', reviewBy: '2026-12-13', sources: [{ checked: '2026-12-12' }] };
assert.deepEqual(publishedNews([alert], '2026-12-11'), []);
assert.deepEqual(publishedNews([alert], '2026-12-13'), [alert]);
assert.deepEqual(publishedNews([alert], '2026-12-14'), []);
assert.deepEqual(publishedNews([{ ...alert, sources: [] }], '2026-12-13'), []);
assert.deepEqual(publishedNews([{ ...alert, sources: [{ checked: '2026-12-13' }] }], '2026-12-12'), []);
const report = { ...alert, kind: 'report' };
assert.deepEqual(publishedNews([report], '2026-12-13'), [report]);
assert.deepEqual(publishedNews([report], '2026-12-14'), []);
assert.deepEqual(publishedNews([{ ...report, sources: [] }], '2026-12-13'), []);
assert.deepEqual(publishedNews([{ ...report, reviewBy: null }], '2026-12-13'), []);
const newsHits = searchAll('지역 소식');
assert.deepEqual(newsHits[0]?.target, { kind: 'news' });
assert.deepEqual(newsHits.filter(h => h.target.kind === 'news' && h.target.id).map(h => h.target.id),
  regionalNews.map(n => n.id));
for (const n of regionalNews) {
  const localTitle = n.title.startsWith(n.place) ? n.title : n.place + n.title;
  check([n.title, kindLabel[n.kind], localTitle, n.place, n.category, n.summary, ...names(n), n.date, ...n.keywords, ...n.sources.map(s => s.title)],
    t => t.kind === 'news' && t.id === n.id, n.id);
}
for (const [q, title] of [['교토', '京都府'], ['삿포로', '札幌駅'], ['슈리성', '首里城'], ['시라하마', '白浜']]) {
  assert.equal(searchAll(q)[0]?.title, title, q);
}
assert.equal(searchAll('　').length, 0);
check(['おもてさんど', 'オモテサンドウ', '오모테 산도', '表参道'], t => t.item?.t === '表参道', 'ward note');
check(['ぎゅうたん', 'ｷﾞｭｳﾀﾝ'], t => t.item?.t === '牛タン', 'Miyagi note');
check(['8/2', '8月2日', '8월 2일'], t => t.festivalId === 'nebuta', 'festival date');
for (const q of ['노션', 'Notion', '내 일본어 기록']) {
  const first = searchAll(q)[0];
  assert.equal(first?.title, '내 일본어 기록', q);
  assert.equal(first.target.hash, '#words/notion', q);
}
assert(!searchAll('Notion 연결').some(h => h.title === 'Notion 연결'));
for (const q of ['지도 단어', '한자', '表参道', '山']) {
  assert(!searchAll(q).some(h => h.section === '지도 단어' || h.section === '한자'), q);
}
assert.deepEqual(failures, []);
console.log(`✓ ${count} public search checks, ${conversation.cards.length} conversation cards, ${regionalNews.length} regional news items`);
