/* boot.js — 테마 · 큰글자 모드 FOUC 방지 (CSP script-src 'self' 준수, lottery-site 동일 패턴). */
(function () {
  "use strict";
  try {
    var t = localStorage.getItem("krx_theme");
    if (t === "dark" || t === "light") {
      document.documentElement.setAttribute("data-theme", t);
    }
    var f = localStorage.getItem("krx_font_scale");
    if (f === "large") {
      document.documentElement.setAttribute("data-font", "large");
    }
  } catch (e) {}

  function eff() {
    var attr = document.documentElement.getAttribute("data-theme");
    if (attr) return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function isLargeFont() {
    return document.documentElement.getAttribute("data-font") === "large";
  }

  function syncThemeBtn() {
    var dark = eff() === "dark";
    var btn = document.getElementById("themebtn");
    var use = document.getElementById("tt-use");
    var lab = document.querySelector(".tt-label");
    if (use) use.setAttribute("href", dark ? "#i-sun" : "#i-moon");
    if (lab) lab.textContent = dark ? "라이트" : "다크";
    if (btn) {
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
      btn.setAttribute("title", dark ? "라이트 모드로 전환" : "다크 모드로 전환");
    }
  }

  function syncFontBtn() {
    var large = isLargeFont();
    var btn = document.getElementById("fontbtn");
    if (!btn) return;
    btn.setAttribute("aria-pressed", large ? "true" : "false");
    btn.classList.toggle("is-active", large);
    btn.setAttribute("title", large ? "기본 글자 크기로 돌아가기" : "큰글자 모드로 보기");
    var glyph = btn.querySelector(".font-glyph");
    var lab = btn.querySelector(".ft-label");
    if (glyph) glyph.textContent = large ? "가−" : "가+";
    if (lab) lab.textContent = large ? "큰글자 ON" : "큰글자";
  }

  document.addEventListener("DOMContentLoaded", function () {
    syncThemeBtn();
    syncFontBtn();
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq && typeof mq.addEventListener === "function") {
        mq.addEventListener("change", function () {
          if (!document.documentElement.getAttribute("data-theme")) {
            syncThemeBtn();
            try { window.dispatchEvent(new CustomEvent("krx:themechange", { detail: { theme: eff() } })); } catch (e) {}
          }
        });
      }
    }
    var btn = document.getElementById("themebtn");
    if (btn) {
      btn.addEventListener("click", function () {
        var next = eff() === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        try { localStorage.setItem("krx_theme", next); } catch (e) {}
        syncThemeBtn();
        try { window.dispatchEvent(new CustomEvent("krx:themechange", { detail: { theme: next } })); } catch (e) {}
      });
    }
    var fbtn = document.getElementById("fontbtn");
    if (fbtn) {
      fbtn.addEventListener("click", function () {
        var nextLarge = !isLargeFont();
        if (nextLarge) {
          document.documentElement.setAttribute("data-font", "large");
          try { localStorage.setItem("krx_font_scale", "large"); } catch (e) {}
        } else {
          document.documentElement.removeAttribute("data-font");
          try { localStorage.setItem("krx_font_scale", "normal"); } catch (e) {}
        }
        syncFontBtn();
        try {
          window.dispatchEvent(new CustomEvent("krx:fontchange", { detail: { large: nextLarge } }));
        } catch (e) {}
      });
    }
  });
})();
