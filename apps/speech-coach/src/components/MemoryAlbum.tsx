import "./memory.css";
import { useEffect, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import { attachFilm } from "../lib/memoryMedia.ts";
import { collected } from "../lib/collection.ts";
import type { MemoryFilm } from "../lib/events.ts";
import { BANMAL_EVENT } from "../lib/relationship.ts";

function AlbumMark() {
  return <svg width="38" height="38" viewBox="0 0 40 40" fill="none" aria-hidden="true"
      stroke="currentColor" strokeWidth="1.85" strokeLinejoin="round">
    <g transform="rotate(-11 20 20)">
      <rect x="5" y="7" width="27" height="28" rx="5" fill="#ffdf82" />
      <rect x="9" y="10" width="26" height="28" rx="5" fill="#fffdf5"/>
      <rect x="13" y="14" width="18" height="15" rx="2.4" fill="#9febe0" strokeWidth="1.4" />
      <path d="M14 25l5-5 5 5 3-2 3 3" stroke="#48887f" strokeWidth="1.6"/>
      <path d="M17 33h10" strokeLinecap="round"/>
    </g>
    <path d="M31 2q1 7 7 8-6 1-7 8-1-7-7-8 6-1 7-8Z" fill="#ffdd64" />
  </svg>;
}

export function MemoryNotice({ app, onOpen }: {app:AppApi; onOpen:()=>void}) {
  const next = collected(app.data, app.events).find(item => item.sealed);
  if (!next || app.data.settings.collectMoments === false) return null;
  return <button type="button" className="memory-notice"
      onClick={() => { onOpen(); app.openMemory(next.ev); }}>
    <AlbumMark />
    <span><b>새 추억 열기</b><small>기록에서 나중에 봐도 좋아요.</small></span>
    <svg width="18" height="20" viewBox="0 0 18 20" aria-hidden="true">
      <path d="m6 4 6 6-6 6" stroke="currentColor" fill="none" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  </button>;
}

function Cover({src, title}: {src:string; title:string}) {
  const [error,setError] = useState(false);
  return error
    ? <span className="memory-placeholder"><AlbumMark/>장면을 불러오지 못했어요.</span>
    : <img loading="lazy" decoding="async" src={src} alt={title} onError={()=>setError(true)} />;
}

/** Reveal the clip only inside an opened story or after pressing replay.
 * The navigation button remains available if media or autoplay fails. */
export function MemoryClip({film,title,auto}: {film:MemoryFilm;title:string;auto:boolean}) {
  const ref = useRef<HTMLVideoElement>(null);
  const [playing,setPlaying] = useState(false);
  const [ended,setEnded] = useState(false);
  const [error,setError] = useState(false);
  const [loading,setLoading] = useState(false);
  const [requested,setRequested] = useState(false);
  const cover = "scenes/" + film.cover;

  const player = useRef<ReturnType<typeof attachFilm> | null>(null);
  useEffect(() => {
    const clip = ref.current;
    if (!clip || error) return;
    setPlaying(false); setEnded(false);
    if (!auto && !requested) { setLoading(false); return; }

    let cancelled = false;
    const abort = typeof AbortController === "undefined" ? null : new AbortController();
    const fail = () => {
      if (cancelled) return;
      setLoading(false); setPlaying(false); setError(true);
    };
    const timeout = window.setTimeout(() => { abort?.abort(); fail(); }, 18000);
    setLoading(true);
    void (async () => {
      const r = await fetch("scenes/" + film.clip, {mode:"same-origin", signal:abort?.signal});
      if (!r.ok || !/^video\/mp4(?:;|$)/i.test(r.headers.get("content-type") ?? "")) throw new Error();
      const bytes = await r.arrayBuffer();
      if (cancelled) return;
      if (!bytes.byteLength) throw new Error();
      window.clearTimeout(timeout);
      player.current = attachFilm(clip, bytes, fail);
      setLoading(false);
    })().catch(fail);
    return () => {
      cancelled = true;
      window.clearTimeout(timeout);
      abort?.abort();
      player.current?.dispose();
      player.current = null;
    };
  }, [auto,requested,film.clip,error]);

  function toggle() {
    if (error || (!auto && !requested)) {
      setError(false); setRequested(true); return;
    }
    if (!loading) player.current?.toggle();
  }

  return <div className="memory-film">
    {error ? <Cover src={cover} title={title}/> :
      <video ref={ref} muted playsInline preload="none"
        aria-label={title + " · 무음 영상"} poster={cover}
        onPlaying={()=>{setPlaying(true);setEnded(false);}} onPause={()=>setPlaying(false)}
        onEnded={()=>{setEnded(true);setPlaying(false);}} />}
    <button type="button" className="memory-play" onClick={toggle} disabled={loading}>
      <span aria-hidden="true">{playing ? "Ⅱ" : "▶"}</span>
      {loading ? "불러오는 중" : error ? "영상 다시 시도" : playing ? "일시 정지" : ended ? "영상 다시 보기" : "영상 재생"}
    </button>
    {error && <p role="status">영상을 열지 못해 그림으로 보여드려요.</p>}
  </div>;
}

export function MemoryAlbum({app}:{app:AppApi}) {
  const entries = collected(app.data,app.events);
  const [active,setActive] = useState("");
  return <section className="plain album" aria-labelledby="album-label">
    <h2 id="album-label"><AlbumMark/>추억 앨범 <span>{entries.length}</span></h2>
    {!entries.length && <p className="muted small">모은 추억은 이 기기에 저장돼요. 여기서 다시 볼 수 있어요.</p>}
    <ul className="album-grid">
      {entries.map(({ev,date,sealed})=>{
        const watching = active===ev.id;
        const replay = () => {setActive("");app.playEvent(ev,true);};
        return <li className={"memory-card"+(sealed?" sealed":"")+(watching?" watching":"")} key={ev.id}>
          {sealed ? <button className="memory-seal" aria-label={date+" 새 추억 열기"} onClick={()=>app.openMemory(ev)}>
              <AlbumMark/><time dateTime={date}>{date}</time><b>새 추억 열기</b>
            </button> : <>
              {ev.film && (watching ?
                <MemoryClip film={ev.film} title={ev.title} auto={!app.reduced}/> :
                <Cover src={"scenes/"+ev.film.cover} title=""/>)}
              <div className="memory-info">
                <time dateTime={date}>{date}</time>
                <h3>{ev.title}</h3>
                <div className="memory-actions">
                  {ev.id !== BANMAL_EVENT && <button className="btn" aria-label={ev.title+" 다시 읽기"} onClick={replay}>다시 읽기</button>}
                  {ev.film && <button className="btn" aria-label={ev.title+(watching?" 영상 닫기":" 영상 보기")} aria-expanded={watching}
                    onClick={()=>setActive(watching ? "" : ev.id)}>{watching ? "영상 닫기" : "영상 보기"}</button>}
                </div>
              </div>
            </>}
        </li>;
      })}
    </ul>
    {!!app.data.eventErrors.length && <p className="warn-box small">{app.data.eventErrors.join(" / ")}</p>}
  </section>;
}
