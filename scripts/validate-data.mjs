// Cross-checks the JSON database in data/ (runs before every build: npm run data:check).
// Deliberately dependency-free; the *.schema.json files document the shapes for editors.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { validateJapaneseFeed } from './validate-japanese-feed.mjs';

const read = (f) => JSON.parse(readFileSync(new URL(`../data/${f}`, import.meta.url), 'utf8'));
const { regions, groups = [] } = read('regions.json');
const { prefectures } = read('prefectures.json');
const { mascots } = read('mascots.json');
const notesDb = read('notes.json');
const geo = JSON.parse(readFileSync(new URL('../src/generated/prefecture-geo.json', import.meta.url), 'utf8'));

const errors = [];
const err = (m) => errors.push(m);
const regionIds = new Set(regions.map((r) => r.id));
// groups (中部): a big region that only names its members — never a prefecture's region
const groupIds = new Set(groups.map((g) => g.id));
for (const g of groups) {
  if (!/^[a-z]+$/.test(g.id ?? '')) err(`regions.groups: bad id "${g.id}"`);
  if (regionIds.has(g.id)) err(`regions.groups "${g.id}": same id as a region`);
  for (const k of ['ja', 'kana', 'ko', 'en']) if (!g.name?.[k]) err(`regions.groups "${g.id}": name.${k} missing`);
}
for (const r of regions) if (r.group !== undefined && !groupIds.has(r.group)) err(`regions "${r.id}": unknown group "${r.group}"`);
const slugs = new Set();
const ids = new Set();
const mascotIds = new Set(mascots.map((m) => m.id));

if (prefectures.length !== 47) err(`prefectures: expected 47, got ${prefectures.length}`);
for (const p of prefectures) {
  const where = `prefecture ${p.id ?? '?'} (${p.slug ?? '?'})`;
  if (!Number.isInteger(p.id) || p.id < 1 || p.id > 47) err(`${where}: bad id`);
  if (ids.has(p.id)) err(`${where}: duplicate id`); ids.add(p.id);
  if (!/^[a-z]+$/.test(p.slug ?? '')) err(`${where}: bad slug`);
  if (slugs.has(p.slug)) err(`${where}: duplicate slug`); slugs.add(p.slug);
  if (!regionIds.has(p.region)) err(`${where}: unknown region "${p.region}"`);
  for (const k of ['ja', 'kana', 'romaji', 'ko', 'en']) if (!p.name?.[k]) err(`${where}: name.${k} missing`);
  if (!p.short?.ja || !p.short?.kana) err(`${where}: short.ja/kana missing`);
  if (!p.capital?.ja) err(`${where}: capital missing`);
  if (!p.hitokoto?.ja || !p.hitokoto?.ko) err(`${where}: hitokoto.ja/ko missing`);
  for (const list of ['meibutsu', 'spots']) {
    if (!Array.isArray(p[list]) || p[list].length === 0) err(`${where}: ${list} empty`);
    for (const t of p[list] ?? []) {
      if (!t.ja) err(`${where}: ${list} item without ja`);
      if (/[一-龯]/.test(t.ja) && !t.kana) err(`${where}: "${t.ja}" has kanji but no kana reading`);
    }
  }
  if (!geo[p.id]) err(`${where}: no geometry in prefecture-geo.json (run npm run geo:build)`);
  else if (geo[p.id].nameJa !== p.name.ja) err(`${where}: name.ja "${p.name.ja}" != geometry "${geo[p.id].nameJa}"`);
}
for (const m of mascots) {
  const where = `mascot ${m.id}`;
  if (!slugs.has(m.prefecture)) err(`${where}: unknown prefecture "${m.prefecture}"`);
  if (!['official', 'extra'].includes(m.kind)) err(`${where}: kind must be official|extra`);
  for (const k of ['ja', 'kana', 'ko']) if (!m.name?.[k]) err(`${where}: name.${k} missing`);
  if (!m.org) err(`${where}: org missing`);
  if (!m.about?.ja || !m.about?.ko) err(`${where}: about.ja/ko missing`);
  if (!m.line?.ja || !m.line?.ko) err(`${where}: line.ja/ko missing`);
  if (m.poke !== undefined && (!m.poke?.ja || !m.poke?.ko)) err(`${where}: poke needs ja and ko`);
  if (!['likeness', 'official', 'standin'].includes(m.art)) err(`${where}: art must be likeness|official|standin`);
  if ((m.art === 'official' || m.art === 'standin') && !m.credit) err(`${where}: ${m.art} art needs a credit`);
  if (m.art === 'standin' && !m.image) err(`${where}: standin art needs an image`);
  if (m.image) {
    if (m.art === 'likeness') err(`${where}: has an image but art is "likeness" (set "official" or "standin")`);
    if (!/^mascots\/[a-z]+\.(png|jpg|jpeg|webp|svg|gif)$/.test(m.image)) err(`${where}: image must look like mascots/<id>.png`);
    else if (!existsSync(new URL(`../public/${m.image}`, import.meta.url))) err(`${where}: image file public/${m.image} not found`);
  }
  if (m.url && !/^https?:\/\//.test(m.url)) err(`${where}: bad url`);
  if (m.secret) {
    const host = mascots.find((x) => x.id === m.secret);
    if (!host) err(`${where}: secret host "${m.secret}" not found`);
    else if (host.prefecture !== m.prefecture) err(`${where}: secret host must live in the same prefecture`);
    if (m.kind !== 'extra') err(`${where}: a secret mascot must be kind "extra"`);
  }
}
for (const p of prefectures) {
  const m = mascots.find((x) => x.id === p.mascot);
  if (!m) err(`prefecture ${p.slug}: mascot "${p.mascot}" not found`);
  else if (m.prefecture !== p.slug || m.kind !== 'official') err(`prefecture ${p.slug}: mascot "${p.mascot}" is not its official mascot`);
  const officials = mascots.filter((x) => x.prefecture === p.slug && x.kind === 'official');
  if (officials.length !== 1) err(`prefecture ${p.slug}: expected exactly 1 official mascot, got ${officials.length}`);
}
const mascotIdSet = new Set();
for (const m of mascots) { if (mascotIdSet.has(m.id)) err(`mascot ${m.id}: duplicate id`); mascotIdSet.add(m.id); }

// notes.json (mind-map layer)
// The map and study navigation share a public bundle. Neither should link back to a source DB.
const studyLinks = read('words.json');
if (Object.keys(studyLinks).join(',') !== 'resources' ||
    /https?:\/\/(?:[\w-]+\.)*notion\.(?:so|com|site)(?:[/?#:]|$)/i.test(JSON.stringify([notesDb, studyLinks]))) {
  err('Public map and study content must not link to Notion');
}
const prefNotes = notesDb.prefectures ?? {};
for (const slug of slugs) if (!prefNotes[slug]) err(`notes: prefectures.${slug} missing (use "items": [])`);
for (const [slug, v] of Object.entries(prefNotes)) if (!slugs.has(slug)) err(`notes: unknown prefecture "${slug}"`);
for (const [slug, v] of Object.entries(prefNotes)) {
  if (v.root === undefined) continue;
  if (typeof v.root !== 'object' || !Object.keys(v.root).length) err(`notes.${slug}: root must be { ja?, ko? }`);
  for (const [k, x] of Object.entries(v.root ?? {})) if (!['ja', 'ko'].includes(k) || typeof x !== 'string' || !x.trim()) err(`notes.${slug}: root.${k} must be text (ja/ko)`);
}
for (const [rid] of Object.entries(notesDb.regions ?? {})) if (!regionIds.has(rid) && !groupIds.has(rid)) err(`notes: unknown region "${rid}"`);
let boxes = 0;
function walk(items, where, depth = 0) {
  if (!Array.isArray(items)) { err(`${where}: items must be an array`); return; }
  for (const it of items) {
    boxes++;
    if (!it || typeof it.t !== 'string' || !it.t.trim()) err(`${where}: item without "t"`);
    if (it.url && !/^https?:\/\//.test(it.url)) err(`${where}: "${it.t}" has non-http url`);
    if (it.kind && it.kind !== 'photo') err(`${where}: "${it.t}" unknown kind "${it.kind}"`);
    if (it.photo !== undefined && typeof it.photo !== 'boolean' && !(typeof it.photo === 'string' && it.photo.trim())) err(`${where}: "${it.t}" photo must be true or search words`);
    if (it.gloss !== undefined && !(typeof it.gloss === 'string' && /[가-힯]/.test(it.gloss))) err(`${where}: "${it.t}" gloss must be Korean text`);
    if (it.context !== undefined && !(typeof it.context === 'string' && /[가-힣]/.test(it.context))) err(`${where}: "${it.t}" context must be Korean text`);
    if (depth > 8) err(`${where}: nesting too deep at "${it.t}"`);
    if (it.children) walk(it.children, `${where} > ${it.t}`, depth + 1);
  }
}
for (const [slug, v] of Object.entries(prefNotes)) walk(v.items, `notes.${slug}`);
for (const [rid, v] of Object.entries(notesDb.regions ?? {})) if (v.items) walk(v.items, `notes.regions.${rid}`);
const extraIds = new Set();
for (const ex of notesDb.extras ?? []) {
  const where = `extra "${ex.id ?? '?'}"`;
  if (!ex.id || extraIds.has(ex.id)) err(`${where}: missing/duplicate id`); extraIds.add(ex.id);
  if (!ex.title) err(`${where}: title missing`);
  for (const r of ex.targets?.regions ?? []) if (!regionIds.has(r) && !groupIds.has(r)) err(`${where}: unknown region target "${r}"`);
  for (const p of ex.targets?.prefectures ?? []) if (!slugs.has(p)) err(`${where}: unknown prefecture target "${p}"`);
  walk(ex.items, where);
}

// supplement.json (Claude's boxes for prefectures without notes — never mixed into notes.json)
const supDb = read('supplement.json');
let supBoxes = 0;
function walkSup(items, where, depth = 0) {
  if (!Array.isArray(items)) { err(`${where}: items must be an array`); return; }
  for (const it of items) {
    supBoxes++;
    if (!it || typeof it.t !== 'string' || !it.t.trim()) err(`${where}: item without "t"`);
    for (const k of Object.keys(it ?? {})) if (!['t', 'sub', 'cap', 'ko', 'photo', 'children'].includes(k)) err(`${where}: "${it.t}" unexpected key "${k}"`);
    if (it.photo !== undefined && typeof it.photo !== 'boolean' && !(typeof it.photo === 'string' && it.photo.trim())) err(`${where}: "${it.t}" photo must be true or search words`);
    if (depth > 4) err(`${where}: nesting too deep at "${it.t}"`);
    if (it.children) walkSup(it.children, `${where} > ${it.t}`, depth + 1);
  }
}
for (const [slug, v] of Object.entries(supDb.prefectures ?? {})) {
  if (!slugs.has(slug)) err(`supplement: unknown prefecture "${slug}"`);
  walkSup(v.items, `supplement.${slug}`);
}

// places.json / mountains.json (map layers). Coordinates are [lon, lat] inside Japan's box.
const inJapan = (at) => Array.isArray(at) && at.length === 2 && at[0] >= 122 && at[0] <= 154 && at[1] >= 20 && at[1] <= 46;
const names = (n, where) => {
  for (const k of ['ja', 'kana', 'ko']) if (!n?.[k]) err(`${where}: name.${k} missing`);
  if (n?.official !== undefined && !(typeof n.official === 'string' && n.official.trim())) err(`${where}: name.official must be text`);
};
const placesDb = read('places.json');
const placeIds = new Set();
const place = (x, kind) => {
  const where = `places.${kind} "${x.id ?? '?'}"`;
  if (!x.id || placeIds.has(`${kind}:${x.id}`)) err(`${where}: missing/duplicate id`); placeIds.add(`${kind}:${x.id}`);
  names(x.name, where);
  if (!inJapan(x.at)) err(`${where}: "at" must be [lon, lat] in Japan`);
  if (x.pref !== undefined && !slugs.has(x.pref)) err(`${where}: unknown prefecture "${x.pref}"`);
};
for (const c of placesDb.cities ?? []) { place(c, 'cities'); if (typeof c.capital !== 'boolean' || typeof c.fromUser !== 'boolean') err(`places.cities "${c.id}": capital/fromUser must be booleans`); if (!c.pref) err(`places.cities "${c.id}": pref missing`); }
for (const kind of ['wards', 'islands', 'extraPlaces', 'lakes']) for (const x of placesDb[kind] ?? []) place(x, kind);
for (const l of placesDb.lakes ?? []) if (!l.pref) err(`places.lakes "${l.id}": pref missing`);
for (const i of placesDb.islands ?? []) if (!inJapan(i.label)) err(`places.islands "${i.id}": "label" must be [lon, lat] (the name's spot in the sea)`);
for (const e of placesDb.extraPlaces ?? []) if (e.mark && !(e.note ?? '').includes(e.mark)) err(`places.extraPlaces "${e.id}": mark "${e.mark}" is not part of the note`);
for (const e of placesDb.extraPlaces ?? []) if (e.radiusKm !== undefined && !(typeof e.radiusKm === 'number' && e.radiusKm > 0 && e.radiusKm <= 200)) err(`places.extraPlaces "${e.id}": radiusKm must be 0–200`);
for (const w of placesDb.wards ?? []) {
  if (w.note !== undefined && !(typeof w.note === 'string' && w.note.trim())) err(`places.wards "${w.id}": note must be text`);
  if (w.mark !== undefined && typeof w.mark !== 'boolean') err(`places.wards "${w.id}": mark must be true/false`);
}
// transit.json (🚄 가는 법: airports + shinkansen lines)
const transitDb = read('transit.json');
const airportIds = new Set();
for (const a of transitDb.airports ?? []) {
  const where = `transit.airports "${a.id ?? '?'}"`;
  if (!/^[a-z]{3}$/.test(a.id ?? '') || airportIds.has(a.id)) err(`${where}: bad/duplicate id`); airportIds.add(a.id);
  if (!/^[A-Z]{3}$/.test(a.iata ?? '') || a.iata.toLowerCase() !== a.id) err(`${where}: iata must be 3 capitals matching id`);
  names(a.name, where);
  if (!slugs.has(a.pref)) err(`${where}: unknown prefecture "${a.pref}"`);
  if (!inJapan(a.at)) err(`${where}: "at" must be [lon, lat] in Japan`);
  if (a.hub !== undefined && a.hub !== true) err(`${where}: hub must be true when present`);
}
const lineIds = new Set();
for (const l of transitDb.shinkansen ?? []) {
  const where = `transit.shinkansen "${l.id ?? '?'}"`;
  if (!/^[a-z-]+$/.test(l.id ?? '') || lineIds.has(l.id)) err(`${where}: bad/duplicate id`); lineIds.add(l.id);
  names(l.name, where);
  if (!/^#[0-9A-Fa-f]{6}$/.test(l.color ?? '')) err(`${where}: color must be #rrggbb`);
  if (l.kind !== undefined && !['mini', 'plan'].includes(l.kind)) err(`${where}: kind must be mini or plan`);
  if (!Array.isArray(l.stations) || l.stations.length < 2) err(`${where}: needs at least two stations`);
  for (const s of l.stations ?? []) {
    const w = `${where} station "${s.ja ?? '?'}"`;
    if (!s.ja || !inJapan(s.at)) err(`${w}: ja and [lon, lat] "at" required`);
    if (!(s.kana && s.ko)) err(`${w}: missing station reading or Korean name`);
    if (s.major && !slugs.has(s.pref)) err(`${w}: a major station needs a known pref`);
    if (s.pref !== undefined && !slugs.has(s.pref)) err(`${w}: unknown prefecture "${s.pref}"`);
  }
}
// festivals.json (🎆 축제 달력)
const festivalsDb = read('festivals.json');
const festivalIds = new Set();
const MMDD = /^(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$/;
for (const f of festivalsDb.festivals ?? []) {
  const where = `festivals "${f.id ?? '?'}"`;
  if (!/^[a-z0-9-]+$/.test(f.id ?? '') || festivalIds.has(f.id)) err(`${where}: bad/duplicate id`); festivalIds.add(f.id);
  for (const k of ['ja', 'kana', 'ko']) if (!f[k]) err(`${where}: ${k} missing`);
  if (!slugs.has(f.pref)) err(`${where}: unknown prefecture "${f.pref}"`);
  if (!MMDD.test(f.start ?? '')) err(`${where}: start must be MM-DD`);
  if (f.end !== undefined && !MMDD.test(f.end)) err(`${where}: end must be MM-DD`);
  if (f.kind !== undefined && f.kind !== 'season') err(`${where}: kind must be season`);
  if (!['fireworks', 'snow', 'sakura', 'momiji', 'lanterns', 'drums', 'streamers'].includes(f.fx)) err(`${where}: fx must name an effect`);
  if (f.approx !== undefined && typeof f.approx !== 'boolean') err(`${where}: approx must be true/false`);
}
// landmarks.json (확대하면 붙는 랜드마크 스티커, ADR 0011): the box must be one of that prefecture's boxes — or, instead, the
// spot one of its 기본 정보 観光 (#93) — the point inside its box (bbox, dependency-free — the full check against the shapes
// was done once when the points were written), the icon drawn
const landmarksDb = read('landmarks.json');
const okinawaShift = JSON.parse(readFileSync(new URL('../public/geo/japan.topo.json', import.meta.url), 'utf8')).meta?.okinawaShift ?? [0, 0];
const artSrc = ['art-a.ts', 'art-b.ts', 'art-c.ts', 'art-d.ts', 'art-e.ts', 'art-f.ts'].map((f) => readFileSync(new URL(`../src/landmarks/${f}`, import.meta.url), 'utf8')).join('\n');
const artIds = new Set([...artSrc.matchAll(/^ {2}([a-z]+): /gm)].map((m) => m[1]));
const boxesOf = (slug) => {
  const out = new Set();
  const walkT = (items) => { for (const it of items ?? []) { out.add(it.t); walkT(it.children); } };
  walkT(notesDb.prefectures?.[slug]?.items);
  walkT(supDb.prefectures?.[slug]?.items);
  return out;
};
// Extra readings are keyed by exact, existing note text. They never replace the source notes.
const noteTerms = read('note-terms.json');
const noteKeys = new Set([...slugs].flatMap(slug => [...boxesOf(slug)]));
const termKeys = new Set();
for (const term of noteTerms) {
  names(term, 'note-terms');
  if (termKeys.has(term.ja) || !noteKeys.has(term.ja)) err(`note-terms: duplicate or missing note "${term.ja}"`);
  termKeys.add(term.ja);
}
const wardNames = new Set((placesDb.wards ?? []).map((w) => w.name.ja));
const prefIdBySlug = new Map(prefectures.map((p) => [p.slug, p.id]));
const landmarkIds = new Set();
const landmarkSpots = new Set();
for (const l of landmarksDb.landmarks ?? []) {
  const where = `landmarks "${l.id ?? '?'}"`;
  if (!/^[a-z0-9-]+$/.test(l.id ?? '') || landmarkIds.has(l.id)) err(`${where}: bad/duplicate id`); landmarkIds.add(l.id);
  names(l.name, where);
  if (!slugs.has(l.pref)) { err(`${where}: unknown prefecture "${l.pref}"`); continue; }
  if ((l.box === undefined) === (l.spot === undefined)) err(`${where}: exactly one of box / spot`);
  else if (l.box !== undefined && !boxesOf(l.pref).has(l.box)) err(`${where}: no box "${l.box}" in ${l.pref} (내 마인드맵 · 보충)`);
  else if (l.spot !== undefined && !prefectures.find((p) => p.slug === l.pref)?.spots?.some((t) => t.ja === l.spot)) err(`${where}: no 観光 spot "${l.spot}" in ${l.pref} (prefectures.json)`);
  if (l.spot !== undefined) { if (landmarkSpots.has(`${l.pref}|${l.spot}`)) err(`${where}: spot "${l.spot}" has a sticker already`); landmarkSpots.add(`${l.pref}|${l.spot}`); }
  if (!artIds.has(l.icon)) err(`${where}: no drawing "${l.icon}" in src/landmarks`);
  if (l.ward !== undefined && (l.pref !== 'tokyo' || !wardNames.has(l.ward))) err(`${where}: ward only for 東京, one of places.json wards`);
  const b = geo[prefIdBySlug.get(l.pref)]?.bbox;
  // 沖縄 is drawn in the inset (its bbox too), moved by the map's okinawaShift — and without 宮古 · 八重山
  const [x, y] = l.pref === 'okinawa' && inJapan(l.at) ? [l.at[0] + okinawaShift[0], l.at[1] + okinawaShift[1]] : l.at ?? [];
  if (!inJapan(l.at) || !b || x < b[0] - 0.05 || x > b[2] + 0.05 || y < b[1] - 0.05 || y > b[3] + 0.05) err(`${where}: at [lon, lat] is not in ${l.pref}`);
}
const noteIds = new Set();
for (const m of placesDb.mapNotes ?? []) {
  const where = `places.mapNotes "${m.id ?? '?'}"`;
  if (!m.id || noteIds.has(m.id)) err(`${where}: missing/duplicate id`); noteIds.add(m.id);
  if (!m.t || !inJapan(m.at)) err(`${where}: t and [lon, lat] "at" required`);
  if (m.pref !== undefined && !slugs.has(m.pref)) err(`${where}: unknown prefecture "${m.pref}"`);
}
const sides = new Set();
for (const c of placesDb.compass ?? []) {
  const where = `places.compass "${c.id ?? '?'}"`;
  if (!['top', 'right', 'bottom', 'left'].includes(c.side)) err(`${where}: side must be top/right/bottom/left`);
  if (sides.has(c.side)) err(`${where}: side "${c.side}" used twice`); sides.add(c.side);
  if (!Array.isArray(c.words) || !c.words.length) err(`${where}: words missing`);
  for (const w of c.words ?? []) for (const k of ['ja', 'kana', 'ko']) if (!w?.[k]) err(`${where}: word.${k} missing`);
}
for (const b of placesDb.bridges ?? []) {
  const where = `places.bridges "${b.id ?? '?'}"`;
  names(b.name, where);
  if (!Array.isArray(b.line) || b.line.length < 2 || !b.line.every(inJapan)) err(`${where}: line must be ≥2 [lon, lat] points`);
  if (!/^#[0-9a-f]{6}$/i.test(b.color ?? '')) err(`${where}: color must be #rrggbb`);
  if (b.kind !== undefined && !['tunnel', 'plan'].includes(b.kind)) err(`${where}: kind must be tunnel or plan (or left out for a bridge)`);
}
const capitals = (placesDb.cities ?? []).filter((c) => c.capital).length;
if ((placesDb.cities ?? []).length && capitals !== 47) err(`places.cities: expected 47 capitals, got ${capitals}`);
const mountainsDb = read('mountains.json');
const nos = new Set();
for (const r of mountainsDb.ranges ?? []) {
  const where = `mountains.ranges ${r.no ?? '?'} (${r.id ?? '?'})`;
  if (!Number.isInteger(r.no) || nos.has(r.no)) err(`${where}: missing/duplicate no`); nos.add(r.no);
  names(r.name, where);
  if (!['山脈', '山地', '高地'].includes(r.kind)) err(`${where}: kind must be 山脈/山地/高地`);
  if (!Array.isArray(r.line) || r.line.length < 2 || !r.line.every(inJapan)) err(`${where}: line must be ≥2 [lon, lat] points`);
}
for (const n of mountainsDb.notes ?? []) {
  if (!n.t || !inJapan(n.at)) err(`mountains.notes "${n.id ?? '?'}": t and [lon, lat] "at" required`);
  if (n.arrow && !(n.arrow.length >= 2 && n.arrow.every(inJapan))) err(`mountains.notes "${n.id}": arrow must be ≥2 points`);
}

// Keep official notices, attributed reporting and authored examples separate.
const regionalNews = read('regional-news.json');
const newsIds = new Set();
const newsKeys = ['id', 'date', 'pref', 'place', 'category', 'kind', 'title', 'summary', 'ja', 'kana', 'ko', 'keywords', 'sources', 'reviewBy'];
const onlyKeys = (row, keys) => row && typeof row === 'object' && !Array.isArray(row)
  && Object.keys(row).every(key => keys.includes(key));
const shortText = (v, limit) => typeof v === 'string' && v.trim().length > 0 && v.length <= limit;
const isoDay = d => typeof d === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(d)
  && Number.isFinite(Date.parse(d)) && new Date(d).toISOString().slice(0, 10) === d;
// Check the publisher before adding an official site outside Japan's government domains.
const officialSites = new Set(['www.city.sapporo.jp', 'oki-park.jp', 'www.town.shirahama.wakayama.jp']);
// Hosted releases are approved per article, never by the distribution platform's domain.
const releases = new Map([
  ['higashiyama-winter-2026', 'https://www.city.nagoya.jp/houdou/3003942/3003951/3006562.html'],
  ['jinbocho-chameleon-battle', 'https://prtimes.jp/main/html/rd/p/000009377.000016756.html'],
  ['hirosaki-xmas-market-2026', 'https://prtimes.jp/main/html/rd/p/000000022.000183298.html'],
]);
const reports = new Map([
  ['asakusa-hagoita-2026', 'https://taito-media.tokyo.jp/archives/4533'],
  ['osaka-atc-bazaar-53', 'https://www.keihan.co.jp/visiting/event/detail/eventinformation-202612-makingbazaar.html'],
  ['ropponmatsu-pingu-2026', 'https://www.47news.jp/15393017.html'],
  ['kanazawa-pooh-100', 'https://news.yahoo.co.jp/articles/9818691a455883991016c94e93ae6f0f7ebdf56f'],
  ['asamushi-dolphins-2026', 'https://topics.smt.docomo.ne.jp/article/eventbank/region/eventbank-10657547'],
  ['utazu-otter-homecoming', 'https://news.ksb.co.jp/article/17140583'],
  ['tokyo-yaesu-play-2026', 'https://tetsudo-ch.com/13047729.html'],
]);
function reviewedSource(item, value) {
  if (typeof value !== 'string' || !/^https:\/\/[^\s\\]+$/.test(value)) return false;
  if (item.kind === 'report') return reports.get(item.id) === value;
  if (releases.get(item.id) === value) return true;
  try {
    const url = new URL(value);
    return !url.username && !url.password && (/\.(go|lg)\.jp$/.test(url.hostname) || officialSites.has(url.hostname));
  } catch { return false; }
}
if (!Array.isArray(regionalNews)) err('regional-news: expected an array');
for (const n of Array.isArray(regionalNews) ? regionalNews : []) {
  if (!onlyKeys(n, newsKeys)) { err('regional-news: invalid entry or unexpected key'); continue; }
  const where = `regional-news "${n.id ?? '?'}"`;
  if (!shortText(n.id, 80) || !/^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(n.id) || newsIds.has(n.id)) err(`${where}: bad/duplicate id`);
  newsIds.add(n.id);
  if (!isoDay(n.date)) err(`${where}: invalid date`);
  if (!slugs.has(n.pref)) err(`${where}: unknown prefecture`);
  if (!['교통', '숙박', '관광', '생활', '문화', '음식'].includes(n.category)) err(`${where}: invalid category`);
  for (const [key, limit] of Object.entries({ place: 40, title: 60, summary: 240, ja: 180, kana: 180, ko: 180 })) {
    if (!shortText(n[key], limit)) err(`${where}: invalid ${key}`);
  }
  if (!Array.isArray(n.keywords) || !n.keywords.every(k => shortText(k, 60))) err(`${where}: invalid keywords`);
  if (!Array.isArray(n.sources)) { err(`${where}: sources must be an array`); continue; }
  if (n.kind === 'phrase') {
    if (n.sources.length || n.reviewBy !== null) err(`${where}: phrases require empty sources and null reviewBy`);
  } else if (n.kind === 'notice' || n.kind === 'report') {
    if (!n.sources.length || !isoDay(n.reviewBy) || n.reviewBy < n.date) err(`${where}: dated entries require sources and reviewBy`);
    for (const s of n.sources) {
      if (!onlyKeys(s, ['title', 'url', 'checked']) || !shortText(s.title, 180) || !reviewedSource(n, s.url)
          || !isoDay(s.checked) || s.checked > n.date) err(`${where}: invalid source or check date`);
    }
  } else err(`${where}: kind must be phrase, notice or report`);
}

// Only the curated, public learning decks belong in the shipped JSON database.
const wordDeck = read('word-cards.json');
const wordIds = new Set();
if (wordDeck.schemaVersion !== 1 || !wordDeck.deckId || !wordDeck.title || !Array.isArray(wordDeck.cards) || !wordDeck.cards.length) err('word-cards: invalid deck');
for (const c of wordDeck.cards ?? []) {
  if (!c.id || wordIds.has(c.id)) err(`word-cards: missing/duplicate id ${c.id}`);
  wordIds.add(c.id);
  for (const k of ['ja', 'reading', 'ko', 'en', 'category', 'jaExample', 'enExample', 'koExample']) {
    if (typeof c[k] !== 'string' || !c[k].trim() || c[k].length > 8000) err(`word-cards ${c.id}: invalid ${k}`);
  }
  if (c.exampleOrigin !== 'authored') err(`word-cards ${c.id}: label authored examples`);
  if (c.notionUrl || c.sourcePageId || c.raw_json) err(`word-cards ${c.id}: private source data must not be published`);
}

// The public Japanese feed must contain only the approved text and day lists.
try {
  const file = new URL('../public/study-feed/japanese.v1.json', import.meta.url);
  const text = readFileSync(file, 'utf8');
  validateJapaneseFeed(text);
  const cards = new Map(JSON.parse(text).cards.map(c => [c.id, c]));
  for (const [id, v] of Object.entries(read('japanese-public-edits.json'))) {
    if (!cards.has(id) || !onlyKeys(v, ['ja','reading','ko']) ||
        !['ja','reading','ko'].every(k => v[k] === cards.get(id)[k])) err('Japanese card edits do not match the public feed');
  }
} catch (error) {
  err(`japanese.v1.json: ${error.code ? 'missing or unreadable file' : error.message}`);
}

// Public transport contains ciphertext only; connection profiles and keys stay private.
const feedPath = new URL('../public/study-feed/my-deck.v1.enc.json', import.meta.url);
if (existsSync(feedPath)) {
  try {
    const bytes = readFileSync(feedPath), feed = JSON.parse(bytes.toString('utf8'));
    const fields = ['schemaVersion', 'kind', 'feedId', 'revision', 'updatedAt', 'iv', 'ciphertext'];
    if (bytes.length > 16 * 1024 * 1024 || Object.keys(feed).sort().join() !== fields.sort().join()
      || feed.schemaVersion !== 1 || feed.kind !== 'nihonchizu-encrypted-deck'
      || !/^[a-f0-9-]{36}$/i.test(feed.feedId) || !/^[a-f0-9]{64}$/.test(feed.revision)
      || !Number.isFinite(Date.parse(feed.updatedAt)) || !/^[A-Za-z0-9_-]{16}$/.test(feed.iv)
      || typeof feed.ciphertext !== 'string' || !/^[A-Za-z0-9_-]+$/.test(feed.ciphertext)
      || Buffer.from(feed.ciphertext, 'base64url').length < 16) err('study-feed: invalid encrypted envelope');
  } catch { err('study-feed: unreadable encrypted envelope'); }
}

// Every published video file must belong to a dated catalog entry, including after an interrupted append.
const videosDir = new URL('../public/study-videos/', import.meta.url);
const videoDates = new Set();
for (const episode of read('study-videos.json')) {
  const { date, title, japaneseTitle, durationSeconds, sha256, posterSha256 } = episode;
  if (!isoDay(date) || videoDates.has(date)) {
    err('study-videos: invalid or duplicate date');
    continue;
  }
  videoDates.add(date);
  if ([title, japaneseTitle].some(t => typeof t !== 'string' || !t.trim() || t.length > 180)
      || !Number.isFinite(durationSeconds) || durationSeconds <= 0
      || Object.keys(episode).sort().join() !== 'date,durationSeconds,japaneseTitle,posterSha256,sha256,title') {
    err(`study-videos ${date}: invalid public metadata`);
  }
  try {
    const dir = new URL(date + '/', videosDir);
    const assets = readdirSync(dir, { withFileTypes: true });
    if (assets.some(f => !f.isFile()) || assets.map(f => f.name).sort().join() !== 'lesson.mp4,poster.webp') {
      err(`study-videos ${date}: unexpected public files`);
    }
    for (const [name, hash] of [['lesson.mp4', sha256], ['poster.webp', posterSha256]]) {
      const bytes = readFileSync(new URL(name, dir));
      if (!bytes.length || bytes.length > 25 * 1024**2 || createHash('sha256').update(bytes).digest('hex') !== hash) {
        err(`study-videos ${date}/${name}: unexpected file size or SHA-256`);
      }
    }
  } catch { err(`study-videos ${date}: media missing or unreadable`); }
}
if (existsSync(videosDir) && readdirSync(videosDir, { withFileTypes: true }).some(f => !f.isDirectory() || !videoDates.has(f.name))) {
  err('study-videos: unregistered files in the public video archive');
}

if (errors.length) {
  console.error(`✗ data check failed (${errors.length}):\n  - ` + errors.join('\n  - '));
  process.exit(1);
}
console.log(`✓ data ok: ${prefectures.length} prefectures, ${regions.length} regions (+${groups.length} group), ${mascots.length} mascots, ${boxes} note boxes, ${(notesDb.extras ?? []).length} extras, ${supBoxes} supplement boxes, ${(placesDb.cities ?? []).length} cities, ${(mountainsDb.ranges ?? []).length} ranges, ${(transitDb.airports ?? []).length} airports, ${(transitDb.shinkansen ?? []).length} shinkansen lines, ${(festivalsDb.festivals ?? []).length} festivals, ${(landmarksDb.landmarks ?? []).length} landmarks`);
