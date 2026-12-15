// SF 화면 (/sf · HUD 관제) — 제목 해독(decipher) 효과 + 구석 HUD 표시 + 기본 화면 링크. 원본 스크립트는 그대로 둔다.
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const GLYPHS = "▓▒░█01<>/\\|+=*#ABCDEFXZ";

  function decipher(el) {
    if (el.dataset.dec) return;
    el.dataset.dec = "1";
    const final = el.textContent;
    if (reduce || !final.trim()) return;
    const start = performance.now(), dur = Math.min(1400, 300 + final.length * 35);
    (function frame(now) {
      const p = Math.min(1, (now - start) / dur), n = Math.floor(final.length * p);
      let s = final.slice(0, n);
      for (let i = n; i < final.length; i++) s += final[i] === " " ? " " : GLYPHS[(Math.random() * GLYPHS.length) | 0];
      el.textContent = s;
      if (p < 1) requestAnimationFrame(frame); else el.textContent = final;
    })(start);
  }
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { decipher(e.target); io.unobserve(e.target); } }), { threshold: .6 });
  document.querySelectorAll("h2, .hero h1").forEach((h) => io.observe(h));

  // 기본 화면으로 돌아가는 링크 (같은 구역 주소를 들고 간다)
  const links = document.getElementById("links");
  if (links) {
    const back = document.createElement("a");
    back.textContent = "기본 화면";
    back.href = "/";
    back.addEventListener("click", (e) => { e.preventDefault(); location.href = "/" + location.hash; });
    back.style.opacity = ".7";
    links.appendChild(back);
  }

  const box = document.createElement("div");
  box.className = "hud-corner";
  box.setAttribute("aria-hidden", "true");
  document.body.appendChild(box);
  const t0 = Date.now();
  function tick() {
    const d = new Date(), pad = (x) => String(x).padStart(2, "0");
    const met = Math.floor((Date.now() - t0) / 1000);
    const sec = [...document.querySelectorAll("section.band")].filter((s) => !s.hidden && s.offsetParent && s.getBoundingClientRect().top < innerHeight * .4).pop();
    box.innerHTML = `UTC ${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())}<br>` +
      `T+ ${pad(Math.floor(met / 60))}:${pad(met % 60)} · ${(sec && sec.id ? sec.id : "top").toUpperCase()}<br><i>■</i> LINK NOMINAL`;
  }
  tick(); setInterval(tick, 1000);
})();
