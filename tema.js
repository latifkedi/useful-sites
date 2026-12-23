/* Statik sayfalar (k/) icin tek is: uygulamada secilen tema burada da gecerli
   olsun. Secim yoksa sayfa isletim sisteminin tercihini izliyor (style.css).
   Stil dosyasindan once, beklemeden calisiyor ki sayfa once oteki renkte
   boyanmasin. Betik kapaliysa eksilen bir sey yok. */
"use strict";
try {
  var t = localStorage.getItem("theme");
  if (t === "dark" || t === "light") document.documentElement.setAttribute("data-theme", t);
} catch (e) { /* depolama kapali */ }
