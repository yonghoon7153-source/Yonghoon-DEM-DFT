import { normalizeSearch as normalize } from '../search-text';
import { currentNews, kindLabel } from '../regional-news';
import { festivals, landmarks, mascots, mountains, notes, notesFor, places, prefBySlug, prefectures, regionGroups, regions, regionsInGroup, supplementFor, transit } from '../data';
import type { LonLat, NoteItem, PlaceName, Prefecture, Station, Term } from '../types';
import conversation from '../../data/word-cards.json';
import videos from '../../data/study-videos.json';
import words from '../../data/words.json';
import { noteWords } from './note-terms';

type NoteTarget =
  | { kind: 'prefecture'; slug: string; item?: NoteItem; term?: string }
  | { kind: 'region'; regionId: string; item?: NoteItem }
  | { kind: 'ward'; ward: string; item?: NoteItem; term?: string }
  | { kind: 'memo'; item?: NoteItem };

export type SearchTarget = NoteTarget
  | { kind: 'news'; id?: string }
  | { kind: 'festival'; festivalId: string }
  | { kind: 'mascot'; slug: string; mascotId: string }
  | { kind: 'transit'; lineId?: string; station?: string; airportId?: string; at?: LonLat }
  | { kind: 'mountains'; rangeNo?: number; noteId?: string; at?: LonLat }
  | { kind: 'map'; at?: LonLat; pref?: string; zoom?: number; layer?: 'cities' | 'bridges' }
  | { kind: 'card'; deckId: 'conversation'; cardId: string }
  | { kind: 'study'; hash: string; url?: string; headingId?: string };

export type SearchHit = { title: string; subtitle: string; section: string; target: SearchTarget };

type Field = string | undefined;
type Entry = { hit: SearchHit; keys: string[]; scope: string };

const join = (...parts: Field[]) => [...new Set(parts.filter(Boolean))].join(' · ');
const names = (n: Term & { official?: string }) => [n.ja, n.kana, n.ko, n.official];
const prefName = (slug?: string) => slug && prefBySlug.get(slug)?.name.ko;

function entry(title: string, subtitle: string, section: string, target: SearchTarget, fields: Field[]): Entry {
  const keys = new Set([title, ...fields].map(f => f && normalize(f)).filter((f): f is string => !!f));
  const slug = target.kind === 'ward' ? 'tokyo' : 'slug' in target ? target.slug : undefined;
  const p = slug && prefBySlug.get(slug);
  const scope = join(section, subtitle, p && p.name.ja, p && p.name.kana, p && p.slug, target.kind === 'ward' ? target.ward : '');
  return { hit: { title, subtitle, section, target }, keys: [...keys], scope: normalize(scope) };
}

function prefecturePage(p: Prefecture) {
  const root = notes.prefectures[p.slug]?.root;
  return entry(p.name.ja, join(p.name.kana, p.name.ko, p.name.romaji), '도도부현', { kind: 'prefecture', slug: p.slug },
    [...names(p.name), p.name.en, p.name.romaji, p.name.ko.replace(/(현|도|부)$/, ''), p.slug, ...names(p.short), ...names(p.capital), root?.ja, root?.ko]);
}

// Keep only static public data here. No connected decks, personal saved words or guestbook entries.
function buildIndex(regionalNews: ReturnType<typeof currentNews>) {
  const rows: Entry[] = prefectures.map(prefecturePage);
  function add(title: string, subtitle: string, section: string, target: SearchTarget, ...fields: Field[]) {
    rows.push(entry(title, subtitle, section, target, fields));
  }
  const wards = new Map(places.wards.map(w => [w.name.ja, w]));
  // One note can name several landmarks with different readings (金閣寺・銀閣寺).
  const stickers = new Map<string, typeof landmarks>();
  for (const l of landmarks) {
    const key = `${l.pref}:${l.box ?? l.spot}`;
    const group = stickers.get(key) ?? [];
    group.push(l);
    stickers.set(key, group);
  }
  const wardItems = new Map<string, NoteItem>();
  add('東京23区', 'とうきょうにじゅうさんく · 도쿄 23구', '도쿄 23구', { kind: 'ward', ward: '' },
    '도쿄 23구', 'とうきょうにじゅうさんく', 'Tokyo 23 wards');

  // A sticker and its note are a single destination. Preserve both readings, including the one in the original box.
  function tree(items: NoteItem[], page: NoteTarget, section: string, label: string, context?: string) {
    for (const item of items) {
      const slug = page.kind === 'ward' ? 'tokyo' : page.kind === 'prefecture' ? page.slug : undefined;
      const linked = stickers.get(`${slug}:${item.t}`) ?? [];
      const term = noteWords.get(item);
      const events = festivals.filter(f => f.pref === slug && (f.box ?? f.ja) === item.t);
      const target = { ...page, item };
      const summary = item.context ?? context;
      const title = summary ?? item.t;
      const reading = term?.kana || item.sub || linked.map(l => l.name.kana).join('・');
      const detail = summary ? '수업 메모' : join(reading, term?.ko ?? item.ko ?? item.gloss ?? linked[0]?.name.ko, item.cap);
      add(title, join(label, detail), section, target, item.t, item.sub, item.ko, item.gloss, item.cap, item.context,
        term?.ko, term?.kana, ...events.flatMap(f => names(f)), ...linked.flatMap(l => [...names(l.name), l.id]));

      if (!item.children) continue;
      // The 23区 panel folds these branches. Its separate popup owns the actual nested chips.
      if (page.kind === 'prefecture' && slug === 'tokyo' && item.children.some(c => wards.has(c.t))) {
        for (const child of item.children) {
          if (wards.has(child.t)) wardItems.set(child.t, child);
          else tree([child], { kind: 'ward', ward: '' }, '도쿄 23구', '그 밖의 메모');
        }
      } else tree(item.children, page, section, label, summary);
    }
  }

  for (const p of prefectures) {
    const page = { kind: 'prefecture', slug: p.slug } as const;
    tree(notesFor(p).items, page, '마인드맵', p.name.ko);
    tree(supplementFor(p), page, '보충', p.name.ko);
    for (const [section, terms] of [['명물', p.meibutsu], ['관광', p.spots]] as const) {
      for (const t of terms) {
        const l = stickers.get(`${p.slug}:${t.ja}`)?.find(l => l.spot);
        const target: NoteTarget = l?.spot && l.ward ? { kind: 'ward', ward: l.ward, term: t.ja } : { ...page, term: t.ja };
        const ward = target.kind === 'ward' ? wards.get(target.ward)?.name.ko : undefined;
        add(t.ja, join(p.name.ko, ward, t.kana, t.ko), section, target, ...names(t), ...(l ? [...names(l.name), l.id] : []));
      }
    }
    add(p.hitokoto.ja, join(p.name.ko, p.hitokoto.ko), '한마디', { ...page, term: p.hitokoto.ja }, p.hitokoto.ko);
  }

  for (const [ward, w] of wards) {
    const item = wardItems.get(ward);
    const page = { kind: 'ward', ward } as const;
    const term = item && noteWords.get(item);
    add(ward, join(w.name.kana, w.name.ko), '도쿄 23구', page, ...names(w.name), w.id, w.note,
      item?.sub, item?.gloss, item?.ko, item?.cap, term?.kana, term?.ko);
    if (item?.children) tree(item.children, page, '도쿄 23구', w.name.ko + ' 메모');
  }

  for (const r of [...regions, ...regionGroups]) {
    // A group memo appears on each of its region pages. Route to one of them, as #region/ does.
    const page = { kind: 'region', regionId: regionsInGroup(r.id)[0]?.id ?? r.id } as const;
    const note = notes.regions[r.id];
    add(r.name.ja, join(r.name.kana, r.name.ko, r.name.en), '지방', page, ...names(r.name), r.id, r.name.en,
      r.name.ja + '地方', r.name.ko + ' 지방', note?.memo);
    if (note?.items) tree(note.items, page, '지방 메모', r.name.ko);
  }
  for (const ex of notes.extras) {
    const regionId = ex.targets?.regions?.[0], slug = ex.targets?.prefectures?.[0];
    const page: NoteTarget = regionId ? { kind: 'region', regionId } : slug ? { kind: 'prefecture', slug } : { kind: 'memo' };
    const section = page.kind === 'memo' ? '메모장' : '함께 보기';
    add(ex.title, ex.sub || section, section, { ...page, item: ex.items[0] }, ex.sub);
    tree(ex.items, page, section, ex.title);
  }

  function place(name: PlaceName, label: string, section: string, target: SearchTarget, ...fields: Field[]) {
    add(name.ja, join(label, name.kana, name.ko), section, target, ...names(name), ...fields);
  }
  add('일본 지도 노트', 'にほんちず', '지도', { kind: 'map' }, '日本地図');
  for (const c of places.cities) place(c.name, prefName(c.pref)!, '도시', { kind: 'map', layer: 'cities', at: c.at, pref: c.pref }, c.id);
  // Island labels are visible only at country scale.
  for (const i of places.islands) place(i.name, '', '섬', { kind: 'map', layer: 'cities' });
  for (const x of [...places.extraPlaces, ...(places.lakes ?? [])]) {
    place(x.name, prefName(x.pref) ?? '', '지도', { kind: 'map', layer: 'cities', at: x.at, pref: x.pref }, x.note);
  }
  for (const n of places.mapNotes) add(n.t, prefName(n.pref) ?? '지도 메모', '지도', { kind: 'map', layer: 'cities', at: n.at, pref: n.pref, zoom: 3 });
  for (const c of places.compass) for (const w of c.words) place(w, '', '방위', { kind: 'map' });
  for (const b of places.bridges) {
    place(b.name, b.route.ja, b.kind === 'tunnel' ? '터널' : '다리',
      { kind: 'map', layer: 'bridges', at: b.line[Math.floor(b.line.length / 2)] }, b.route.ja, b.route.kana, b.ko);
  }
  add('산맥', '山脈・山地・高地', '지도', { kind: 'mountains' });
  for (const r of mountains.ranges) place(r.name, r.kind, '산맥', { kind: 'mountains', rangeNo: r.no }, r.ko);
  for (const n of mountains.notes) add(n.t, join(n.sub, n.ko), '산맥', { kind: 'mountains', noteId: n.id, at: n.at }, n.sub, n.ko);

  add('가는 법', '新幹線・空港', '지도', { kind: 'transit' }, '신칸센', '공항', 'しんかんせん', 'くうこう');
  for (const a of transit.airports) place(a.name, join(a.iata, prefName(a.pref)), '공항', { kind: 'transit', airportId: a.id }, a.iata);
  const stations = new Map<string, { station: Station; lineId: string; lines: string[] }>();
  for (const line of transit.shinkansen) {
    place(line.name, '', '신칸센', { kind: 'transit', lineId: line.id }, line.id);
    for (const s of line.stations) {
      const row = stations.get(s.ja) ?? { station: s, lineId: line.id, lines: [] };
      row.lines.push(line.name.ja);
      if (!row.station.major && s.major) { row.station = s; row.lineId = line.id; }
      stations.set(s.ja, row);
    }
  }
  for (const { station: s, lineId, lines } of stations.values()) {
    add(s.ja + '駅', join(s.kana, s.ko, ...lines), '신칸센 역', { kind: 'transit', lineId, station: s.ja, at: s.at },
      ...names(s), s.ko && s.ko + '역', s.kana && s.kana + 'えき');
  }
  function dates(date: string) {
    const [m, d] = date.slice(-5).split('-').map(Number);
    const year = date.length === 10 ? date.slice(0, 4) : '';
    return [date, `${year && year + '/'}${m}/${d}`, `${year && year + '年'}${m}月${d}日`, `${year && year + '년 '}${m}월 ${d}일`];
  }
  for (const f of festivals) {
    add(f.ja, join(prefName(f.pref), f.ko, f.kana), '축제 달력', { kind: 'festival', festivalId: f.id },
      ...names(f), f.box, f.note, ...dates(f.start), ...(f.end ? dates(f.end) : []));
  }
  for (const m of mascots) {
    if (m.secret) continue;
    place(m.name, prefName(m.prefecture)!, '마스코트', { kind: 'mascot', slug: m.prefecture, mascotId: m.id },
      m.id, m.org, m.credit, m.about.ja, m.about.ko, m.line.ja, m.line.ko, m.poke?.ja, m.poke?.ko);
  }

  for (const c of conversation.cards) {
    add(c.ja, join(c.reading !== c.ja ? c.reading : '', c.ko, c.en), '생활 회화',
      { kind: 'card', deckId: 'conversation', cardId: c.id },
      c.reading, c.ko, c.en, c.category, c.jaExample, c.koExample, c.enExample, conversation.title, '생활 회화');
  }
  add('오늘의 단어', '단어 카드', '학습', { kind: 'study', hash: '#words' }, '今日のことば', '단어 카드');
  add('내 일본어 기록', 'Notion', '학습', { kind: 'study', hash: '#words/notion' }, '노션', 'Notion');
  add('오늘의 영상', '재생목록', '학습', { kind: 'study', hash: '#words/videos' });
  for (const v of videos) add(v.title, join(v.date, v.japaneseTitle), '오늘의 영상',
    { kind: 'study', hash: '#words/videos/' + v.date }, v.japaneseTitle, ...dates(v.date));
  add('함께 보는 회화 노트', '일본어 · 영어', '학습 노트', { kind: 'study', hash: '#words', headingId: 'words-related-title' });
  add('더 공부하고 싶다면', 'Codex 추천', '학습 자료', { kind: 'study', hash: '#words', headingId: 'words-resources-title' });
  for (const n of [{ ...words.today, label: '' }, ...words.notebooks]) {
    add(n.title, join('Notion', n.label), '학습 노트', { kind: 'study', hash: '#words', url: n.url });
  }
  for (const r of words.resources) add(r.title, r.provider, '학습 자료',
    { kind: 'study', hash: '#words', url: r.url }, r.provider, r.description);

  add('지역 소식', '전체 보기', '메뉴', { kind: 'news' }, '지역 소식 전체 보기');
  for (const n of regionalNews) {
    const row = entry(n.title, join(n.place, n.category, n.date), '지역 소식', { kind: 'news', id: n.id },
      [...names(n), ...dates(n.date)]);
    // A mention in a story should not outrank the place or note itself.
    const pref = prefBySlug.get(n.pref);
    const mentions = [kindLabel[n.kind], n.summary, n.title.startsWith(n.place) ? n.title : n.place + n.title,
      ...n.keywords, ...n.sources.map(s => s.title),
      ...(pref ? [pref.slug, ...names(pref.name), ...names(pref.short), pref.name.romaji] : [])];
    row.scope += '\n' + mentions.filter((s): s is string => !!s).map(normalize).join('\n');
    rows.push(row);
  }
  return rows;
}

let index: Entry[] | undefined;
let indexedNews: ReturnType<typeof currentNews> | undefined;

/** Return all public matches. The results list renders them in batches, including for keyboard navigation. */
export function searchAll(query: string): SearchHit[] {
  const q = normalize(query);
  if (!q) return [];
  const news = currentNews();
  if (!index || indexedNews !== news) {
    index = buildIndex(news);
    indexedNews = news;
  }
  const parts = query.trim().split(/\s+/).map(normalize).filter(Boolean);
  const matches: { hit: SearchHit; rank: number }[] = [];
  function match({ hit, keys, scope }: Entry) {
    const rank = keys.includes(q) ? 6
      : keys.some(k => k.startsWith(q)) ? 5
      : keys.some(k => k.includes(q)) ? 4
      : scope.includes(q) ? 2
      : parts.length > 1 && parts.every(p => scope.includes(p) || keys.some(k => k.includes(p))) ? 1 : 0;
    if (rank) matches.push({ hit, rank });
  }

  for (const row of index) match(row);

  const unique = new Map<string, SearchHit>();
  for (const { hit } of matches.sort((a, b) => b.rank - a.rank)) {
    const key = hit.target.kind === 'news' ? `news:${hit.target.id ?? ''}` : [hit.section, hit.title, hit.subtitle].join('\n');
    if (!unique.has(key)) unique.set(key, hit);
  }
  return [...unique.values()];
}
