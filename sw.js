/* Service worker: tekrar ziyaretlerde anlik acilis ve cevrimdisi okuma.

   - Sayfalar (gezinme istekleri): once ag, 3 saniyede yanit yoksa ya da ag
     yoksa onbellekteki kopya. Haftalik veri guncellemesi hemen gorunuyor.
   - Damgali dosyalar (?v=...): hic degismiyorlar, dogrudan onbellekten; ayni
     dosyanin eski damgali kopyalari yenisi gelince siliniyor.
   - Geri kalan ayni-kaynak dosyalar (fontlar, ikonlar): onbellekten, arkada
     tazeleniyor.
   Kurulumda giris sayfasi okunup onun istedigi damgali dosyalar ve fontlar
   onbellege aliniyor: ilk ziyaretten sonra site cevrimdisi da aciliyor, ve
   build'e bu dosya icin bir liste yazdirmak gerekmiyor. Baska sitelere giden
   isteklere dokunulmuyor. */
"use strict";
/* Onbellek sitenin kendi dosyalariyla sinirli: sayfalar yollarina gore
   (sorgusuz), damgali dosyalar yol basina tek surum (trim), geri kalani
   fontlar ve ikonlar. Hepsini sifirlamak icin bu adi degistir (v3 -> v4; v2 raf, palet ve karsilastirma ile, v3
   cevrimdisi yedek sayfa ve paralel betik yuklemesiyle geldi):
   yeni sw.js yuklenince activate eski onbellegi siliyor. Service worker'i
   tamamen kaldirmak gerekirse sw.js'i, kendini
   self.registration.unregister() ile kaldiran ve onbellegi silen bir
   dosyayla degistirmek yeterli; tarayici sw.js'i her gezinmede yeniden
   denetliyor (en fazla 24 saatte bir). */
var CACHE = "useful-sites-v4";
var NAV_TIMEOUT = 3000;

function stamped(url){ return /[?&]v=[0-9a-f]+$/.test(url.search) }

/* Giris sayfasinin istedigi damgali dosyalar ve fontlar. */
function assetsOf(html, base){
  var out = [], re = /(?:src|href|data-tr|data-en)="([^"]+\?v=[0-9a-f]+)"|url\((['"]?)(fonts\/[^)'"]+)\2\)/g, m;
  while((m = re.exec(html))) out.push(new URL(m[1] || m[3], base).href);
  return out;
}

self.addEventListener("install", function(e){
  var home = new URL("./", self.registration.scope).href;
  e.waitUntil(caches.open(CACHE).then(function(cache){
    return fetch(home, {cache: "no-cache"}).then(function(r){
      if(!r.ok) return;
      return r.clone().text().then(function(html){
        /* Tek tek: biri alinamazsa kurulum yine tamamlaniyor. */
        return cache.put(home, r).then(function(){
          return Promise.all(assetsOf(html, home).map(function(u){ return cache.add(u).catch(function(){}) }));
        });
      });
    }).catch(function(){});
  }).then(function(){ return self.skipWaiting() }));
});

self.addEventListener("activate", function(e){
  e.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.filter(function(k){ return k !== CACHE }).map(function(k){ return caches.delete(k) }));
  }).then(function(){ return self.clients.claim() }));
});

/* Ayni yolun baska damgali surumlerini sil (app.js?v=eski ...). */
function trim(cache, url){
  return cache.keys().then(function(reqs){
    return Promise.all(reqs.filter(function(q){
      var u = new URL(q.url);
      return u.pathname === url.pathname && u.search !== url.search;
    }).map(function(q){ return cache.delete(q) }));
  });
}

/* key: onbellekte hangi adla duracagi (verilmezse istegin kendisi).
   Yonlendirilmis yanit saklanmiyor: gezinmede sunulursa tarayici reddediyor. */
function network(req, cache, key){
  return fetch(req).then(function(r){
    if(r.ok && r.status === 200 && r.type === "basic" && !r.redirected) cache.put(key || req, r.clone()).catch(function(){});
    return r;
  });
}

/* Hic acilmamis bir sayfa ve ag yok: tarayicinin hata sayfasi yerine kok
   adresse onbellekteki giris (uygulama sorgudan cizebiliyor); baska bir yol
   (k/...) icin giris sayfasi gosterilemez (goreli adresleri o klasorden
   cozulurdu), iki dilli kucuk bir cevrimdisi notu ve girise bir baglanti. */
function offline(cache, url){
  var home = new URL("./", self.registration.scope);
  var root = url.pathname === home.pathname || url.pathname === home.pathname + "index.html";
  return (root ? cache.match(home.href) : Promise.resolve(null)).then(function(r){
    if(r) return r;
    return new Response('<!doctype html><html lang="en"><meta charset="utf-8">' +
      '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Offline — Useful Sites</title>' +
      '<body style="font:16px/1.6 system-ui,sans-serif;max-width:36em;margin:3em auto;padding:0 16px">' +
      '<h1>You are offline</h1><p>This page has not been saved for offline reading yet.</p>' +
      '<p lang="tr">Çevrimdışısın; bu sayfa henüz çevrimdışı okuma için kaydedilmedi.</p>' +
      '<p><a href="' + home.href + '">Useful Sites / Kullanışlı Siteler</a></p></body></html>',
      {status: 503, headers: {"Content-Type": "text/html; charset=utf-8"}});
  });
}

/* Onbellek acilamiyorsa (disk dolu, bozuk profil) site aga dogrudan gidiyor;
   respondWith'e giden bir ret, ag calisirken bile siteyi hic acmazdi. */
function withCache(req, fn){
  return caches.open(CACHE).then(fn, function(){ return fetch(req) });
}

self.addEventListener("fetch", function(e){
  var req = e.request, url = new URL(req.url);
  if(req.method !== "GET" || url.origin !== self.location.origin) return;

  if(req.mode === "navigate"){
    /* Sorgu (?cat=, ?q=) uygulamanin kendi isi: sayfa sorgusuz adiyla
       saklaniyor, boylece hic acilmamis bir sorgu da cevrimdisi aciliyor. */
    var key = url.origin + url.pathname;
    e.respondWith(withCache(req, function(cache){
      /* Sunucu arizasinda (5xx) hata sayfasi yerine, varsa, kayitli kopya. */
      var net = network(req, cache, key).then(function(r){
        return r.status < 500 ? r : cache.match(key).then(function(c){ return c || r });
      });
      var late = new Promise(function(ok){ setTimeout(ok, NAV_TIMEOUT) }).then(function(){ return cache.match(key) });
      /* Ag hataysa onbellek; ag yavassa 3 saniye sonra onbellek (varsa). */
      return Promise.race([net.catch(function(){ return cache.match(key) }), late.then(function(r){ return r || net })])
        .then(function(r){ return r || net })
        .catch(function(){ return offline(cache, url) });
    }));
    return;
  }

  if(stamped(url)){
    e.respondWith(withCache(req, function(cache){
      return cache.match(req).then(function(hit){
        return hit || network(req, cache).then(function(r){ if(r.ok) trim(cache, url); return r })
          /* Bu damga hic alinmamis ve ag yok: ayni dosyanin elimizdeki surumu
             (yeni bir sayfa eski bir betikle calisir; hic calismamasindan iyi),
             o da yoksa temiz bir ag hatasi. */
          .catch(function(){
            return cache.match(req, {ignoreSearch: true}).then(function(old){ return old || Response.error() });
          });
      });
    }));
    return;
  }

  e.respondWith(withCache(req, function(cache){
    return cache.match(req).then(function(hit){
      var net = network(req, cache).catch(function(){ return hit });
      return hit || net;
    });
  }));
});
