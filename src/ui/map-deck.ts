import { festivals, landmarks, mascots, notesFor, places, prefectures, supplementFor, transit } from '../data';
import type { NoteItem, Prefecture, Term } from '../types';
import noteTerms from '../../data/note-terms.json';
import { parseDeck } from './word-deck';

// Keep saved entries stable when the order or a translation changes.
export const mapWordId = (p: Prefecture, term: Term) => `${p.slug}:${term.ja}`;

// Use exact names within one prefecture. A note's original subheading can be a comment or a partial reading.
export const noteWords = new WeakMap<NoteItem, { pref: Prefecture; term: Term }>();

export const mapDeck = parseDeck({
  schemaVersion: 1,
  deckId: 'map-words',
  title: '지도 단어',
  cards: prefectures.flatMap(p => {
    const word = (term: Term, category: string) => ({
      id: mapWordId(p, term), ja: term.ja, reading: term.kana ?? term.ja,
      ko: term === p.name ? term.ko : `${term.ko} · ${p.name.ko}`, category,
    });
    const entries = [
      word(p.name, '도도부현'), word(p.capital, '행정 중심지'),
      ...p.meibutsu.map(t => word(t, '명물')),
      ...p.spots.map(t => word(t, '관광지')),
    ];
    const wards = p.slug === 'tokyo' ? places.wards.map(w => w.name) : [];
    for (const ward of wards) {
      if (!entries.some(c => c.ja === ward.ja)) entries.push(word(ward, '도쿄 23구'));
    }
    const terms = new Map<string, Term>(noteTerms.map(t => [t.ja, t]));
    for (const term of [
      ...wards,
      ...places.cities.filter(c => c.pref === p.slug).map(c => c.name),
      ...transit.airports.filter(a => a.pref === p.slug).map(a => a.name),
      ...festivals.filter(f => f.pref === p.slug),
      ...mascots.filter(m => !m.secret && m.prefecture === p.slug).map(m => m.name),
      ...landmarks.filter(l => l.pref === p.slug).map(l => l.name),
      p.name, p.capital, ...p.meibutsu, ...p.spots,
    ]) {
      if (term.ko && term.kana) terms.set(term.ja, term);
    }
    const collect = (item: NoteItem) => {
      const term = terms.get(item.t);
      if (term?.kana && term.ko) {
        noteWords.set(item, { pref: p, term });
        if (!entries.some(c => c.ja === term.ja)) entries.push(word(term, '마인드맵'));
      }
      item.children?.forEach(collect);
    };
    notesFor(p).items.forEach(collect);
    supplementFor(p).forEach(collect);
    return entries;
  }),
});
