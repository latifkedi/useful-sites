/* Ilk boyamadan once calisan kucuk betik; iki is yapiyor.

   Tema: aydinlik varsayilan; yalnizca kullanici karanligi secmisse uygulaniyor
   (app.js sonunda gelseydi karanlik secenler her acilista bir an beyaz
   gorurdu). index.html data-theme="light" ile basliyor, yani isletim
   sisteminin karanlik tercihi burada dikkate alinmiyor.

   Aciklamalar: bir ziyaretci tek dil okuyor, o yuzden aciklamalar dil basina ayri
   dosyada (desc.tr.js, links.en.js). Hangisinin gerektigi adresten ya da
   kayitli tercihten biliniyor; dosya burada, links.js ve app.js inerken
   paralel istenmeye baslaniyor. Adresler (damgali) bu betigin etiketinde,
   data-tr ve data-en oznitelikleri olarak duruyor; app.js de oradan okuyor. */
(function(){
  var d = document, s = d.currentScript, B = window.__boot = { done: false };
  function pref(k){ try{ return localStorage.getItem(k) }catch(e){ return null } }
  try{ if(pref("theme") === "dark") d.documentElement.setAttribute("data-theme", "dark") }catch(e){}
  /* "js": betik calisiyor; yalnizca betikle calisan araclar (arama, Kaydedilenler,
     Gonder, Rastgele, dil, tema, disa aktarma) bundan sonra gorunuyor. */
  d.documentElement.classList.add("js");
  /* Giris disi bir adres (?cat=, ?q=, ?e= ...): veri gelene kadar hazir giris
     sayfasi yerine bir iskelet. app.js ilk cizimde "pending"i kaldiriyor. */
  try{
    var u = location.search;
    if(/[?&](?!lang=)[a-z]+=/.test(u)) d.documentElement.classList.add("pending");
    /* Yan sutunlu bir gorunum geliyorsa yeri simdiden ayriliyor: iskelet tam
       genislikte cizilip veri gelince saga kaymasin. */
    if(/[?&](cat|q|tag|src|pick|free|saved|list|sort)=[^&]/.test(u) && !/[?&](e|new|cmp)=[^&]/.test(u))
      d.documentElement.classList.add("wside");
  }catch(e){}
  var lang = null;
  try{ lang = new URLSearchParams(location.search).get("lang") }catch(e){}
  lang = lang || pref("lang") || "en";
  if(lang !== "tr") lang = "en";
  B.lang = lang;
  /* Ust satirin metinleri index.html'de hazir (Ingilizce); Turkcesi ogenin
     data-trh ozniteliginde. Ayristirici ogeyi bitirir bitirmez, boyanmadan once
     degisiyor: app.js'i bekleyince dugmeler buyuyup basligi itiyordu (CLS).
     Icerik bu dosyanin kardesi index.html'den, kullanicidan degil. */
  if(lang === "tr" && window.MutationObserver){
    var swap = function(all){
      [].forEach.call(d.querySelectorAll("[data-trh]"), function(e){
        if(all !== true && !e.nextSibling && !(e.parentNode && e.parentNode.nextSibling)) return;
        e.innerHTML = e.getAttribute("data-trh"); e.removeAttribute("data-trh");
      });
    };
    var mo = new MutationObserver(swap);
    mo.observe(d.documentElement, {childList: true, subtree: true});
    d.addEventListener("DOMContentLoaded", function(){ mo.disconnect(); swap(true) });
  }
  var src = s && s.getAttribute("data-" + lang);
  if(!src){ B.done = true; return }
  var el = d.createElement("script");
  el.src = src; el.async = true;
  el.onload = el.onerror = function(){ B.done = true };
  B.el = el;
  d.head.appendChild(el);
})();
