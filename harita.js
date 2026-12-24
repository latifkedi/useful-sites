/* Yol haritasi sayfalari (k/harita/, k/en/roadmap/) icin tek betik.

   Sayfa betiksiz de tam okunuyor; bu dosya ustune roadmap.sh'deki
   kolayliklari ekliyor:
   - her konuya "Tamamladim" dugmesi, ilerleme satiri ve cubugu;
   - hepsini ac / kapat, ilerlemeyi sifirla;
   - #konu baglantisi o konuyu acip ona kaydiriyor.
   Isaretler yalnizca bu tarayicida, localStorage'da duruyor; hicbir yere
   gonderilmiyor. localStorage kapaliysa (gizli pencere) isaretler sayfa
   acik kaldikca calisiyor. */
"use strict";
(function () {
  var main = document.querySelector("main[data-rm]");
  if (!main) return;
  var en = document.documentElement.lang === "en";
  var T = en ? {
    done: "Mark done", undone: "Done ✓", prog: "{k} of {n} topics done",
    open: "Open all", close: "Close all", reset: "Reset progress",
    sure: "Clear the ticks on this roadmap?"
  } : {
    done: "Tamamladım", undone: "Tamamlandı ✓", prog: "{n} konunun {k} tanesi tamam",
    open: "Hepsini aç", close: "Hepsini kapat", reset: "İlerlemeyi sıfırla",
    sure: "Bu haritadaki işaretler silinsin mi?"
  };
  var KEY = "us-harita:" + main.getAttribute("data-rm");
  var topics = [].slice.call(main.querySelectorAll("details.rm-t"));
  var done = {}, kept = true;
  /* Kayitli isaretler. Ayni harita baska bir sekmede ya da oteki dilde de acik
     olabilir (anahtar ortak): her yazmadan once yeniden okunuyor, yoksa bu
     sayfanin eski listesi orada konan isaretleri silerdi. Yazma basarisizsa
     (gizli pencere) sayfadaki liste gecerli kaliyor. */
  function load() {
    if (!kept) return;
    done = {};
    try { (JSON.parse(localStorage.getItem(KEY) || "[]") || []).forEach(function (id) { done[id] = 1; }); }
    catch (e) { done = {}; }
  }
  load();

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(Object.keys(done))); kept = true; }
    catch (e) { kept = false; }
  }

  var prog = main.querySelector(".rm-prog");
  var bar = document.createElement("progress");
  var line = document.createElement("span");
  var tools = document.createElement("span");
  tools.className = "rm-tools";
  function tool(label, fn) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "lnk";
    b.textContent = label;
    b.addEventListener("click", fn);
    tools.appendChild(b);
    return b;
  }
  var allOpen = false;
  var toggleAll = tool(T.open, function () {
    allOpen = !allOpen;
    topics.forEach(function (d) { d.open = allOpen; });
    toggleAll.textContent = allOpen ? T.close : T.open;
  });
  tool(T.reset, function () {
    load();
    if (!Object.keys(done).length || !window.confirm(T.sure)) return;
    done = {};
    save();
    paint();
  });
  bar.max = topics.length;
  line.id = "rm-line";
  bar.setAttribute("aria-labelledby", line.id);
  prog.appendChild(bar);
  prog.appendChild(line);
  prog.appendChild(tools);
  prog.hidden = false;

  var buttons = topics.map(function (d) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "rm-done";
    b.addEventListener("click", function () {
      var on = b.getAttribute("aria-pressed") !== "true";   /* dugmenin yazdigi, kayittaki degil */
      load();
      if (on) done[d.id] = 1; else delete done[d.id];
      save();
      paint();
    });
    d.querySelector(".rm-b").appendChild(b);
    return b;
  });

  function paint() {
    var k = 0;
    topics.forEach(function (d, i) {
      var on = !!done[d.id];
      if (on) k++;
      d.classList.toggle("done", on);
      buttons[i].textContent = on ? T.undone : T.done;
      buttons[i].setAttribute("aria-pressed", on ? "true" : "false");
    });
    bar.value = k;
    line.textContent = T.prog.replace("{k}", k).replace("{n}", topics.length);
  }

  function follow() {
    var id = "";
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) { /* bozuk #%E0%A4%A */ }
    var d = id && document.getElementById(id);
    if (d && d.tagName === "DETAILS") {
      d.open = true;
      d.scrollIntoView({ block: "start" });
    }
  }
  /* Kagitta kapali konu olmaz: baski suresince hepsi acik, sonra eski hali. */
  var closed = [];
  window.addEventListener("beforeprint", function () {
    closed = topics.filter(function (d) { return !d.open; });
    closed.forEach(function (d) { d.open = true; });
  });
  window.addEventListener("afterprint", function () {
    closed.forEach(function (d) { d.open = false; });
    closed = [];
  });
  paint();
  follow();
  window.addEventListener("hashchange", follow);
  /* Baska sekmede degisti (key null: depolama tumden temizlendi) ya da sayfa
     geri tusuyla bellekten dondu. */
  window.addEventListener("storage", function (e) {
    if (e.key === KEY || e.key === null) { load(); paint(); }
  });
  window.addEventListener("pageshow", function (e) { if (e.persisted) { load(); paint(); } });
})();
