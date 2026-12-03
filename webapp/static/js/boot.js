/* boot.js — 테마 FOUC 방지 (CSP script-src 'self' 준수, lottery-site 동일 패턴). */
(function () {
  "use strict";
  try {
    var t = localStorage.getItem("krx_theme");
    if (t === "dark" || t === "light") {
      document.documentElement.setAttribute("data-theme", t);
    }
  } catch (e) {}

  function eff() {
    var attr = document.documentElement.getAttribute("data-theme");
    if (attr) return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function syncThemeBtn() {
    var dark = eff() === "dark";
    var use = document.getElementById("tt-use");
    var lab = document.querySelector(".tt-label");
    if (use) use.setAttribute("href", dark ? "#i-sun" : "#i-moon");
    if (lab) lab.textContent = dark ? "라이트" : "다크";
  }

  document.addEventListener("DOMContentLoaded", function () {
    syncThemeBtn();
    var btn = document.getElementById("themebtn");
    if (btn) {
      btn.addEventListener("click", function () {
        var next = eff() === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        try { localStorage.setItem("krx_theme", next); } catch (e) {}
        syncThemeBtn();
      });
    }
  });
})();
