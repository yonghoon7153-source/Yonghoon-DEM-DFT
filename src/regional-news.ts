import entries from '../data/regional-news.json';

// Only reviewed public entries belong here. Keep the raw research outside this repository.
export interface RegionalNews {
  id: string;
  date: string;
  pref: string;
  place: string;
  category: string;
  kind: 'notice' | 'report' | 'phrase';
  title: string;
  summary: string;
  ja: string;
  kana: string;
  ko: string;
  keywords: string[];
  sources: { title: string; url: string; checked: string }[];
  reviewBy: string | null;
}

export function publishedNews(items: RegionalNews[], day: string): RegionalNews[] {
  return items.filter(item => item.date <= day && (item.kind === 'phrase' ||
    ((item.kind === 'notice' || item.kind === 'report') && !!item.reviewBy && item.reviewBy >= day &&
      item.sources.length > 0 && item.sources.every(s => s.checked <= day))))
    .sort((a, b) => b.date.localeCompare(a.date));
}

// Korea and Japan both use UTC+9. Search and the archive must expose the same entries.
export const kindLabel = { phrase: '여행 회화', notice: '지역 안내', report: '매체 소식' };
const offset = 9 * 3600_000;
const dayMs = 24 * 3600_000;
let cachedDay = '';
let visible: RegionalNews[] = [];
export function currentNews() {
  const today = new Date(Date.now() + offset).toISOString().slice(0, 10);
  if (today !== cachedDay) {
    cachedDay = today;
    visible = publishedNews(entries as RegionalNews[], today);
  }
  return visible;
}

// A sleeping phone can skip the midnight timer. Check again when the tab returns.
export function watchNewsDates(onChange: () => void) {
  let previous = currentNews();
  function checkDate() {
    const next = currentNews();
    if (next === previous) return;
    const changed = next.length !== previous.length || next.some((item, i) => item !== previous[i]);
    previous = next;
    if (changed) onChange();
  }
  function schedule() {
    window.setTimeout(() => {
      checkDate();
      schedule();
    }, dayMs - ((Date.now() + offset) % dayMs));
  }
  schedule();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) checkDate(); });
}
