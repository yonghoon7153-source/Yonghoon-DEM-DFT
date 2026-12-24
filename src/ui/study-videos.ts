import catalog from '../../data/study-videos.json';
import { el } from './dom';

type Episode = typeof catalog[number];
const newestFirst = (a: Episode, b: Episode) => b.date.localeCompare(a.date);
function validCatalog(rows: unknown): rows is Episode[] {
  return Array.isArray(rows) && rows.every(ep =>
    ep && typeof ep.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(ep.date)
    && Number.isFinite(Date.parse(ep.date)) && new Date(ep.date).toISOString().startsWith(ep.date)
    && [ep.title, ep.japaneseTitle].every(t => typeof t === 'string' && t.trim() && t.length <= 180)
    && Number.isFinite(ep.durationSeconds) && ep.durationSeconds > 0
    && [ep.sha256, ep.posterSha256].every(h => typeof h === 'string' && /^[a-f0-9]{64}$/.test(h)))
    && new Set(rows.map(ep => ep.date)).size === rows.length;
}
const archiveHash = '#words/videos';
const dateFormat = new Intl.DateTimeFormat('ko-KR', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });

function dateLabel(date: string) {
  return dateFormat.format(new Date(date + 'T00:00:00Z'));
}

function durationLabel(seconds: number) {
  const whole = Math.floor(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`;
}

function media(date: string, file: string) {
  return `${import.meta.env.BASE_URL}study-videos/${date}/${file}`;
}

export function createStudyVideos() {
  const episodes = [...catalog].sort(newestFirst);
  const root = el('section', { class: 'video-archive', 'aria-label': '오늘의 영상' });
  const stage = el('div', { class: 'video-archive__stage' });
  const queue = el('ol', { class: 'video-archive__queue', 'aria-label': '날짜별 영상' });
  const count = el('span', {}, `${episodes.length}편`);
  const playlist = el('nav', { class: 'video-archive__list', 'aria-label': '영상 목록' },
    el('div', { class: 'video-archive__list-heading' },
      el('h2', {}, '재생목록'), count), queue);
  root.append(stage, playlist);
  const links = new Map<string, HTMLAnchorElement>();
  function queueItem(ep: Episode) {
    const link = el('a', { class: 'video-archive__episode', href: `${archiveHash}/${ep.date}` },
      el('span', { class: 'video-archive__thumb' },
        el('img', { src: media(ep.date, 'poster.webp'), alt: '', loading: 'lazy', decoding: 'async' }),
        el('span', { class: 'video-archive__length' }, durationLabel(ep.durationSeconds))),
      el('span', { class: 'video-archive__episode-info' },
        el('time', { datetime: ep.date }, dateLabel(ep.date)), el('strong', {}, ep.title)));
    links.set(ep.date, link);
    return el('li', {}, link);
  }
  queue.append(...episodes.map(queueItem));
  // In the stacked layout, the player is off screen even when reselecting the same hash.
  queue.addEventListener('click', (event) => {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (event.target instanceof Element && event.target.closest('a') && stage.offsetLeft === playlist.offsetLeft) {
      stage.scrollIntoView({ block: 'start' });
    }
  });
  let active: string | undefined;
  let player: HTMLVideoElement | undefined;

  function render(date?: string) {
    const ep = date ? episodes.find((entry) => entry.date === date) : episodes[0];
    if (ep && ep.date === active) return;
    player?.pause();
    player = undefined;
    active = ep?.date;
    for (const [key, link] of links) {
      if (key === active) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    if (!ep) {
      stage.replaceChildren(el('div', { class: 'video-archive__empty' },
        el('p', {}, date ? '이 날짜에 등록된 영상이 없어요.' : '아직 등록된 영상이 없어요.'),
        episodes.length && date ? el('a', { href: archiveHash }, '최근 영상 보기') : null));
      return;
    }
    const movie = media(ep.date, 'lesson.mp4');
    player = el('video', { class: 'video-archive__player', controls: '', playsinline: '', preload: 'metadata',
      poster: media(ep.date, 'poster.webp'), 'aria-label': ep.title },
      el('source', { src: movie, type: 'video/mp4' }));
    const fallback = el('p', { class: 'video-archive__error', role: 'status', hidden: '' },
      '영상을 재생하기 어려워요. ', el('a', { href: movie }, 'MP4 직접 열기'));
    const markError = () => { fallback.hidden = false; };
    player.addEventListener('error', markError);
    player.querySelector('source')!.addEventListener('error', markError);
    stage.replaceChildren(el('div', { class: 'video-archive__screen' }, player), fallback,
      el('time', { class: 'video-archive__date', datetime: ep.date }, dateLabel(ep.date)),
      el('h2', { class: 'video-archive__title' }, ep.title),
      el('p', { class: 'video-archive__ja', lang: 'ja' }, ep.japaneseTitle));
  }
  let requested: string | undefined;
  let timer: number | undefined;
  let refreshing = false;
  async function refresh() {
    if (timer === undefined || document.hidden || refreshing) return;
    refreshing = true;
    try {
      const res = await fetch(`${import.meta.env.BASE_URL}data/study-videos.json`, {
        cache: 'no-store', mode: 'same-origin', credentials: 'omit', redirect: 'error',
        signal: AbortSignal.timeout(10000),
      });
      if (!res.ok) return;
      const rows: unknown = await res.json();
      if (!validCatalog(rows)) return;
      // Releases are cumulative. An older or incomplete response must never
      // remove a known episode, replace approved media, or move the player back.
      const additions = rows.filter(ep => !links.has(ep.date)).sort(newestFirst);
      if (!additions.length) return;
      for (const ep of additions) {
        const next = episodes.findIndex(other => other.date < ep.date);
        const index = next < 0 ? episodes.length : next;
        episodes.splice(index, 0, ep);
        queue.insertBefore(queueItem(ep), queue.children.item(index));
      }
      count.textContent = `${episodes.length}편`;
      if (timer === undefined) return;
      // Respect explicit dates and a viewer's position, including paused video.
      if (requested || !player || (player.paused && player.currentTime === 0)) render(requested);
    } catch {
      // The bundled playlist and any releases already loaded remain usable offline.
    } finally {
      refreshing = false;
    }
  }
  function show(date?: string) {
    requested = date;
    render(date);
    timer ??= window.setInterval(refresh, 5 * 60 * 1000);
    void refresh();
  }
  function pause() {
    window.clearInterval(timer);
    timer = undefined;
    player?.pause();
  }
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('focus', refresh);
  window.addEventListener('pageshow', refresh);
  return { root, show, pause };
}
