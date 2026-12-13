import { festivals, landmarks, mascots, notesFor, places, prefectures, supplementFor, transit } from '../data';
import type { NoteItem, Term } from '../types';
import noteTerms from '../../data/note-terms.json';

// Enrich exact note labels with local readings for search and display.
export const noteWords = new WeakMap<NoteItem, Term>();

for (const p of prefectures) {
  const wards = p.slug === 'tokyo' ? places.wards.map(w => w.name) : [];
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
    if (term?.kana && term.ko) noteWords.set(item, term);
    item.children?.forEach(collect);
  };
  notesFor(p).items.forEach(collect);
  supplementFor(p).forEach(collect);
}
