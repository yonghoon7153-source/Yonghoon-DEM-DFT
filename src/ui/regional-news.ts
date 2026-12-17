import '../styles/regional-news.css';
import { prefBySlug, prefectures } from '../data';
import { currentNews, kindLabel, type RegionalNews } from '../regional-news';
import { normalizeSearch } from '../search-text';
import { el } from './dom';

const PAGE_SIZE = 8;

interface NewsOptions {
  id?: string;
  onPick: (pref: string) => void;
  onOpen: (id?: string) => void;
}

function searchFields(item: RegionalNews) {
  const name = prefBySlug.get(item.pref)?.name;
  return [item.place, name?.ko, name?.ja, name?.kana, item.pref, item.category, kindLabel[item.kind],
    item.title, item.date, ...item.sources.map(s => s.title), item.summary, item.ja, item.kana, item.ko, ...item.keywords].map(text => normalizeSearch(text ?? ''));
}

function article(item: RegionalNews, onPick: NewsOptions['onPick']) {
  const toggle = el('button', {
    type: 'button', class: 'news__toggle', id: `news-title-${item.id}`,
    'aria-controls': `news-body-${item.id}`, 'aria-expanded': 'false',
  },
    el('span', { class: 'news__meta' },
      el('span', { class: 'news__kind' }, kindLabel[item.kind]),
      el('span', { class: 'news__place' }, item.place),
      el('span', {}, item.category),
      el('time', { datetime: item.date }, item.date.replaceAll('-', '.'))),
    el('span', { class: 'news__title' }, item.title),
  );
  const body = el('div', {
    class: 'news__body', id: `news-body-${item.id}`, hidden: '', role: 'region', 'aria-labelledby': toggle.id,
  },
    el('p', { class: 'news__summary' }, item.summary),
    el('div', { class: 'news__example' },
      el('span', { class: 'news__label' }, '작성 예문'),
      el('p', { class: 'news__ja', lang: 'ja' }, item.ja),
      el('p', { class: 'news__kana', lang: 'ja' }, item.kana),
      el('p', { class: 'news__ko' }, item.ko)),
  );
  if (item.kind !== 'phrase') {
    const sources = el('ul', { class: 'news__sources' });
    for (const source of item.sources) {
      sources.append(el('li', {},
        el('a', { class: 'news__source', href: source.url, target: '_blank', rel: 'noopener noreferrer' },
          source.title, el('span', { 'aria-hidden': 'true' }, ' ↗'), el('span', { class: 'sr-only' }, ' (새 창)')),
        el('time', { datetime: source.checked }, `확인일 ${source.checked.replaceAll('-', '.')}`)));
    }
    body.append(el('h4', { class: 'news__label' }, '출처'), sources);
  }
  const map = el('button', { class: 'news__map', type: 'button' },
    `${prefBySlug.get(item.pref)?.name.ko ?? item.place} 지도에서 보기`, el('span', { 'aria-hidden': 'true' }, ' →'));
  map.addEventListener('click', () => onPick(item.pref));
  body.append(map);
  const node = el('article', { class: 'news__item', 'data-news': item.id, 'data-kind': item.kind },
    el('h3', {}, toggle), body);
  function expand(open: boolean) {
    toggle.setAttribute('aria-expanded', String(open));
    body.hidden = !open;
  }
  return { node, toggle, expand };
}

export function renderRegionalNews({ id, onPick, onOpen }: NewsOptions): HTMLElement {
  const regionalNews = currentNews();
  const available = new Set(regionalNews.map(item => item.pref));
  const areas = el('select', { class: 'news__pref', 'aria-label': '지역' },
    el('option', { value: '' }, '전체 지역'),
    ...prefectures.filter(p => available.has(p.slug)).map(p => el('option', { value: p.slug }, p.name.ko)));
  const categories = [...new Set(regionalNews.map(item => item.category))].sort((a, b) => a.localeCompare(b, 'ko'));
  const topics = el('select', { class: 'news__category', 'aria-label': '주제' },
    el('option', { value: '' }, '전체 주제'),
    ...categories.map(category => el('option', { value: category }, category)));
  const search = el('input', {
    class: 'news__search', type: 'search', autocomplete: 'off', spellcheck: 'false',
    'aria-label': '지역 소식 검색', placeholder: '한국어·일본어로 검색',
  });
  const count = el('small', { role: 'status', 'aria-atomic': 'true' });
  const heading = el('h2', { id: 'modal-title' }, el('span', {}, '지역 소식'), count);
  const list = el('div', { class: 'news__list' });
  const more = el('button', { type: 'button', class: 'news__more' });
  const reset = el('button', { type: 'button', class: 'news__reset' }, '검색 조건 초기화');
  const empty = el('div', { class: 'news__empty' },
    el('p', {}, regionalNews.length ? '조건에 맞는 글이 없어요.' : '아직 올라온 지역 소식이 없어요.'),
    regionalNews.length > 0 ? reset : null);
  const root = el('div', { class: 'regional-news' },
    heading,
    el('div', { class: 'news__filters', role: 'search', 'aria-label': '지역 소식' }, areas, topics, search),
    list, empty, more);

  const fields = regionalNews.map(searchFields);
  let matches = regionalNews;
  let current: ReturnType<typeof article> | undefined;
  function show(row?: ReturnType<typeof article>) {
    current?.expand(false);
    current = row;
    row?.expand(true);
  }
  // Use layout offsets: the modal scales from zero and rotates during its opening animation.
  function reveal(row: ReturnType<typeof article>) {
    if (root.parentElement) root.parentElement.scrollTop = row.node.offsetTop - heading.offsetHeight;
  }

  function appendPage(end: number, openId?: string) {
    for (const item of matches.slice(list.childElementCount, end)) {
      const row = article(item, onPick);
      row.toggle.addEventListener('click', () => {
        show(current === row ? undefined : row);
        onOpen(current ? item.id : undefined);
        if (current) reveal(row);
      });
      list.append(row.node);
      if (item.id === openId) show(row);
    }
    count.textContent = `${matches.length}건 · 최신순`;
    empty.hidden = matches.length > 0;
    const left = matches.length - list.childElementCount;
    more.hidden = left === 0;
    more.textContent = `${Math.min(left, PAGE_SIZE)}개 더 보기`;
  }

  function filter() {
    const terms = search.value.split(/\s+/).map(normalizeSearch).filter(Boolean);
    matches = regionalNews.filter((item, i) =>
      (!areas.value || areas.value === item.pref) && (!topics.value || topics.value === item.category) &&
      terms.every(term => fields[i]!.some(field => field.includes(term))));
    if (current) {
      show();
      onOpen();
    }
    list.replaceChildren();
    appendPage(PAGE_SIZE);
  }
  areas.addEventListener('change', filter);
  topics.addEventListener('change', filter);
  search.addEventListener('input', filter);
  reset.addEventListener('click', () => {
    areas.value = topics.value = search.value = '';
    filter();
    areas.focus();
  });
  more.addEventListener('click', () => {
    const previous = list.childElementCount;
    appendPage(previous + PAGE_SIZE);
    list.children[previous]?.querySelector<HTMLButtonElement>('.news__toggle')?.focus();
  });

  // A link can point past page one. Open before mounting, then reveal after modal.open resets scrollTop.
  const index = id ? matches.findIndex(item => item.id === id) : -1;
  appendPage((Math.floor(Math.max(0, index) / PAGE_SIZE) + 1) * PAGE_SIZE, id);
  const row = current;
  if (row) {
    queueMicrotask(() => {
      if (current !== row || !row.node.isConnected) return;
      row.toggle.focus({ preventScroll: true });
      reveal(row);
    });
  }
  return root;
}
