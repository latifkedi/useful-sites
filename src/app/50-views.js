/* Etiketler fasetli: fiyat ve lisans, tur, arayuz ve dil, konu. Tek duz
   satirda "ucretsiz" (kayitlarin %45'i) "kuantum"un yaninda ayni soruya
   cevapmis gibi duruyordu. Hepsi artik Suz panelinde. */
var FACETS = window.TAGFACETS || [];
var srcOpen = false;

/* "Ekleyen" secimi (18 kaynak) okurdan cok bakimciya hitap ediyor: panelde
   kapali basliyor; secili kaynak varsa o hep gorunuyor. */
function srcbarHTML(L){
  var keys = Object.keys(SRCMAP).filter(function(k){ return SRCCOUNT[k] });
  keys.sort(function(a, b){ return SRCCOUNT[b] - SRCCOUNT[a] });
  function chip(k){
    var sm = SRCMAP[k];
    return '<button class="chip" type="button" data-src="'+esc(k)+'" aria-pressed="'+(activeSrc===k)+'" '+
           'title="'+esc(sm[lang==="tr"?"note_tr":"note_en"])+'">'+esc(sm[lang==="tr"?"label_tr":"label_en"])+
           ' <span class="c">'+SRCCOUNT[k]+'</span></button>';
  }
  if(!srcOpen){
    return '<button class="chip more" type="button" id="srcmore" aria-expanded="false">'+
           esc(L.srcShow(keys.length))+'</button>' + (activeSrc && SRCMAP[activeSrc] ? chip(activeSrc) : "");
  }
  return keys.map(chip).join("") +
    '<button class="chip more" type="button" id="srcmore" aria-expanded="true">'+esc(L.srcLess)+'</button>';
}

/* Dar ekranda Suz paneli alttan gelen bir cekmece (modal) oluyor. */
var NARROW = window.matchMedia ? window.matchMedia("(max-width:720px)") : { matches: false };

/* Suz paneli: Buradan Basla, dort faset ve kaynaklar. Fasetlerde yalnizca
   su anki sonuclarda gecen etiketler, bu sonuclardaki sayilariyla; secili
   bir etiket sayisi sifira dusse de gorunur kaliyor. */
function filtHTML(L){
  var cnt = {};
  data.filter(keep).forEach(function(d){
    (d.tags||[]).forEach(function(t){ cnt[t] = (cnt[t]||0) + 1 }) });
  var groups = FACETS.map(function(f){
    var ts = f[3].filter(function(t){ return t !== "ücretsiz" && (cnt[t] || activeTags.indexOf(t) >= 0) })
                 .sort(function(a, b){ return (cnt[b]||0) - (cnt[a]||0) || Search.cmp(a, b) });
    if(!ts.length) return "";
    return '<div class="fg"><p class="fk">'+esc(f[lang === "tr" ? 1 : 2])+'</p><div class="cs">'+
      ts.map(function(t){
        return '<button class="chip" type="button" data-tag="'+esc(t)+'" aria-pressed="'+
               (activeTags.indexOf(t) >= 0)+'">'+esc(tagLabel(t))+' <span class="c">'+(cnt[t]||0)+'</span></button>';
      }).join("")+'</div></div>';
  }).join("");
  /* Baslangic noktasi sayisi da bu sonuclarin icinden (secimin kendisi haric). */
  var acik = onlyPicks; onlyPicks = false;
  var pc = data.filter(function(d){ return d.pick && keep(d) }).length;
  onlyPicks = acik;
  return '<div class="fg"><div class="cs"><button class="chip pickbtn" type="button" data-pick="1" aria-pressed="'+
      onlyPicks+'"><span class="dot" aria-hidden="true">◆</span> '+esc(L.hStart)+' <span class="c">'+pc+
      '</span></button>'+freeChip(L)+'</div></div>'+
    groups+
    '<div class="fg"><p class="fk">'+esc(L.by)+'</p><div class="cs">'+srcbarHTML(L)+'</div></div>';
}

/* "Ucretsiz" kayitlarin dortte ucunde: secilecek bir etiket gibi durmasi
   yaniltiyordu. Asil soru "parasi olanlari gizle", o yuzden bir anahtar. */
function freeChip(L){
  return '<button class="chip" type="button" data-free="1" aria-pressed="'+hidePaid+'">'+esc(L.noPaid)+'</button>';
}

/* Son eklenenler. Ayri bir gorunum olmasinin sebebi arastirma: bir dizine
   geri donmenin en yaygin sebebi "yeni ne var" sorusu, ve siralama secenegi
   bunu karsilamiyor -- kullanicinin once siralamayi degistirmesi gerekiyor. */
/* Akisla ayni sayi. Doksan kayitlik bir alim tek gune dustugunde ay
   gruplamasi tek bloga dusuyor; kirk hem o durumda okunabilir kaliyor
   hem de ciziim maliyetini giris sayfasiyla ayni mertebede tutuyor. */
var RECENT_N = 40;

function recentHTML(L){
  var rows = data.slice().sort(function(a, b){
    return b.added - a.added || Search.cmp(a.name, b.name);
  }).slice(0, RECENT_N);

  var gruplar = [], sonAy = null;
  rows.forEach(function(d){
    var ay = whenOf(d);
    if(ay !== sonAy){ gruplar.push({ay:ay, kayit:[]}); sonAy = ay; }
    gruplar[gruplar.length - 1].kayit.push(d);
  });

  return '<div class="recentpage">'+crumbHTML(L)+'<h1 class="ph">'+esc(L.recent)+'</h1>'+
    '<p class="lede">'+esc(L.recentLead(rows.length))+'</p>'+
    gruplar.map(function(g){
      return '<section><h2 class="sh">'+esc(g.ay)+'<span class="n">'+g.kayit.length+'</span></h2>'+
             '<div class="recs">'+g.kayit.map(function(d, i){ return itemHTML(d, i + 1, {path: true}) }).join("")+
             '</div></section>';
    }).join("")+'</div>';
}

/* Yol izi: Fihrist / alan / baslik. "Fihrist" her zaman girise doner. */
function crumbHTML(L, fk, ck){
  var g = fk && FIELDBYKEY[fk];
  return '<p class="crumb"><a href="./" data-home="1">'+esc(L.fxHead)+'</a>'+
    (g ? '<b>/</b><a '+fieldLink(g)+'>'+esc(g[lang])+'</a>' : '')+
    (ck ? '<b>/</b><a href="?cat='+esc(ck)+'" data-cat="'+esc(ck)+'">'+esc(shortCat(ck))+'</a>' : '')+
  '</p>';
}

/* Alan sayfasinda bir baslik: ad, noktali cizgi, sayi; altinda girisin ilk
   cumlesi ve uc ornek kayit (once baslangic noktalari). */
function tocItem(key){
  var c = CATBYKEY[key], rows = BYCAT[key] || [];
  if(!c || !rows.length) return "";
  var intro = (INTROS[key] || ["",""])[lang === "tr" ? 0 : 1];
  var sec = rows.filter(function(d){ return d.pick }).slice(0, 3);
  if(sec.length < 3){
    var step = Math.max(1, Math.floor(rows.length / 4));
    for(var i = 0; i < rows.length && sec.length < 3; i += step){
      if(sec.indexOf(rows[i]) < 0) sec.push(rows[i]);
    }
  }
  return '<li><a class="tt" href="?cat='+esc(key)+'" data-cat="'+esc(key)+'">'+
           '<span class="tn">'+esc(shortCat(key))+'</span><span class="ld"></span><span class="n">'+rows.length+'</span></a>'+
         (intro ? '<p class="td">'+ticks(esc(firstSentence(intro)))+'</p>' : '')+
         '<p class="ts">'+esc(sec.map(function(d){ return d.name }).join(", "))+'</p></li>';
}

/* Niyet girisi: ziyaretci ne icin geldi? Ogreniyor (yol haritalari ve
   ogrenme yollari, betiksiz de calisan statik sayfalar), arac ariyor (en sik
   sorulan suzgecler, sayilariyla) ya da iki secenek arasinda karar veriyor
   (hazir alternatif sayfalari). ROUTES links.js'te; emit.home_html ayni
   markup'i yaziyor. */
/* Eski ya da yarim links.js ({}, eksik alan) giris sayfasini cokertmesin. */
var ROUTES = (function(R){
  R = R && typeof R === "object" ? R : {};
  function rows(a, n){ return Array.isArray(a) ? a.filter(function(r){ return Array.isArray(r) && r.length >= n }) : [] }
  return {maps: rows(R.maps, 4), paths: typeof R.paths === "number" && R.paths > 0 ? R.paths : 0, alts: rows(R.alts, 2)};
})(window.ROUTES);
var QF_HOME = ["ücretsiz", "açık-kaynak", "tarayıcı-içi", "self-hosted", "hesap-gerekmez"];
function qfHref(t){ return t === "ücretsiz" ? "?free=1" : "?tag=" + encodeURIComponent(t) }
function waysHTML(L){
  var tr = lang === "tr", kd = tr ? "k/" : "k/en/";
  function way(head, lead, items, more){
    return '<section class="way"><h2 class="wt">'+esc(head)+'</h2><p class="wd">'+esc(lead)+'</p>'+
      '<ul class="wl">'+items+'</ul>'+(more ? '<p class="wx">'+more+'</p>' : '')+'</section>';
  }
  var maps = ROUTES.maps.map(function(m){
    return '<li><a href="'+kd+(tr ? 'harita/'+esc(m[1]) : 'roadmap/'+esc(m[0]))+'.html">'+esc(tr ? m[3] : m[2])+'</a></li>';
  }).join("");
  var tools = QF_HOME.filter(function(t){ return TAGCOUNT[t] }).map(function(t){
    return '<li><a href="'+qfHref(t)+'" data-qf="'+esc(t)+'">'+esc(tagLabel(t))+'</a><span class="n">'+fmtN(TAGCOUNT[t])+'</span></li>';
  }).join("");
  var alts = ROUTES.alts.map(function(a){
    return '<li><a href="'+kd+'alt/'+esc(a[0])+'.html">'+esc(L.altOf(a[1]))+'</a></li>';
  }).join("");
  return '<div class="ways">'+
    way(L.wLearn, L.wLearnD, maps,
        '<a href="'+kd+(tr ? 'harita' : 'roadmap')+'/index.html">'+esc(L.wMaps)+'</a>'+
        '<a href="'+kd+(tr ? 'yol' : 'path')+'/index.html">'+esc(L.wPaths(ROUTES.paths))+'</a>')+
    way(L.wTool, L.wToolD, tools, '')+
    way(L.wDecide, L.wDecideD, alts, '<a href="'+kd+'about.html#alts">'+esc(L.wAlts)+'</a>')+
  '</div>';
}

/* Giris: once baslangic noktalari, sonra fihrist. On alan roma rakamiyla,
   noktali cizgiyle sayisina baglaniyor; alt basliklar dogrudan tiklanabilir.
   emit.home_html ayni markup'i Turkce icin index.html'e onceden ciziyor. */
function homeHTML(L){
  var picks = data.filter(function(d){ return d.pick });
  var seen = {}, strip = [];
  picks.forEach(function(d){
    if(seen[d.cat] || strip.length >= 6) return;
    seen[d.cat] = 1; strip.push(d);
  });
  var nf = 0;
  /* Fihrist: alan basligi, altinda her baslik kendi satirinda, noktali
     cizgiyle sayisina bagli (kitap fihristi gibi). Virgulle dizilen tek
     paragraf 48 basligi tek bir kutle gibi okutuyordu. */
  var fx = GROUPS.map(function(g, gi){
    var full = g.cats.filter(function(k){ return BYCAT[k] && BYCAT[k].length });
    var n = full.reduce(function(s, k){ return s + BYCAT[k].length }, 0);
    if(!n) return "";
    nf++;
    return '<li class="fe"><a class="ft" '+fieldLink(g, true)+'><span class="rn">'+ROMAN[gi]+'</span>'+
             '<span class="fn">'+esc(g[lang])+'</span><span class="ld"></span><span class="n">'+fmtN(n)+'</span></a>'+
           '<ul class="fc">'+full.map(function(k){
             return '<li><a href="'+staticCat(k)+'" data-cat="'+esc(k)+'">'+esc(shortCat(k))+'</a>'+
                    '<span class="ld"></span><span class="n">'+BYCAT[k].length+'</span></li>';
           }).join("")+'</ul></li>';
  }).join("");
  /* Kanit satiri ve ornek sorgular: ilk bakista dizinin ne oldugu ve
     nasil kullanildigi. Sayilar veriden; emit.home_html ayni satiri yaziyor.
     Buradan Basla fihristten once: masaustunde ilk ekranda gorunsun. */
  var flagged = data.filter(function(d){ return d.hs }).length;
  return '<div class="home">'+
    '<p class="proof">'+esc(L.proof(fmtN(data.length), fmtDay(CHECKED_ISO), fmtN(flagged)))+'</p>'+
    '<p class="tryq"><span>'+esc(L.tryLbl)+'</span>'+L.tryQs.map(function(x){
      return '<a class="chip" href="?q='+encodeURIComponent(x)+'" data-q="'+esc(x)+'">'+esc(x)+'</a>';
    }).join("")+'</p>'+
    waysHTML(L)+
    (strip.length
      ? '<section class="hsec hp"><h2 class="k">'+esc(L.hStart)+'</h2><ol class="hpicks">'+
        strip.map(function(d){
          return '<li><a href="'+esc(d.url)+'" target="_blank" rel="noopener noreferrer">'+esc(d.name)+'</a>'+
                 '<p>'+ticks(esc(firstSentence(descOf(d))))+'</p></li>';
        }).join("")+'</ol></section>'
      : "")+
    '<section class="hsec"><h2 class="k">'+esc(L.fxHead)+'<span>'+esc(L.fxNote(nf, CATS.length))+'</span></h2>'+
    '<ol class="fx">'+fx+'</ol></section>'+
    '<p class="hlinks"><a href="?new=1" data-recent="1">'+esc(L.recent)+'</a>'+
      '<a href="?sort=az" data-all="1">'+esc(L.hAll)+'</a></p>'+
  '</div>';
}

/* "2026-10-12" -> "12 Oct 2026" (emit._day_label ile ayni). */
function fmtDay(iso){
  return iso ? +iso.slice(8, 10) + " " + AYLAR[lang][+iso.slice(5, 7) - 1] + " " + iso.slice(0, 4) : "";
}

/* Tek bir dolu kategorisi olan bir alan icin ara sayfa, tek karti olan bir
   ekran ve ikinci bir tik demek; o alan dogrudan kategorisine acilir. */
/* Giriste basliklar statik sayfalarina bagli (emit.home_html ile ayni): betiksiz
   okur ve arama motoru oraya iniyor, tiklamayi data-cat ile uygulama karsiliyor. */
function staticCat(k){ return (lang === "tr" ? "k/" : "k/en/") + esc(k) + ".html" }
function fieldLink(g, home){
  var dolu = g.cats.filter(function(k){ return BYCAT[k] && BYCAT[k].length });
  return dolu.length === 1
    ? 'href="'+(home ? staticCat(dolu[0]) : '?cat='+esc(dolu[0]))+'" data-cat="'+esc(dolu[0])+'"'
    : 'href="?f='+esc(g.key)+'" data-field="'+esc(g.key)+'"';
}

/* Alan sayfasi: yol izi, roma rakamli baslik, alanin notu ve alt basliklarin
   icindekiler listesi. */
function fieldHTML(fk, L){
  var g = FIELDBYKEY[fk];
  if(!g) return homeHTML(L);
  var n = g.cats.reduce(function(s, k){ return s + (BYCAT[k] ? BYCAT[k].length : 0) }, 0);
  return '<div class="fieldpage">'+crumbHTML(L)+
    '<h1 class="ph"><span class="rn">'+ROMAN[GROUPS.indexOf(g)]+'</span>'+esc(g[lang])+
      '<span class="n">'+n+'</span></h1>'+
    '<p class="lede">'+esc(g["note_" + lang] || "")+'</p>'+
    '<ol class="toc">'+g.cats.map(tocItem).join("")+'</ol>'+
  '</div>';
}



/* Bu cizimde ekrana gelen listeler: adreste kalan baska bir sayfa numarasi
   (?tag=rust&p=web.9, o bolum yokken) cizimden sonra dusuyor. */
var drawnPages = {};
/* Numarali liste. Sira numarasi sayfalar boyunca surer: ikinci sayfanin ilk
   kaydi 21. Baslik yalnizca verildiyse (listeler bolumu, ay, kategori). */
function listBlock(key, heading, items, L, o){
  var total = Math.max(1, Math.ceil(items.length / PER_PAGE));
  var page  = Math.min(Math.max(pages[key]||1, 1), total);
  pages[key] = page;
  drawnPages[key] = 1;
  var off = (page-1)*PER_PAGE;
  return '<section id="c-'+key+'">'+
    (heading ? '<h2 class="sh">'+esc(heading)+'<span class="n">'+items.length+'</span></h2>' : '')+
    '<div class="recs">'+items.slice(off, off+PER_PAGE).map(function(d, i){
      return itemHTML(d, off+i+1, o) }).join("")+'</div>'+
    pagerHTML(key, page, total, L)+'</section>';
}

/* Bos sonuc bir cikmaz olmasin: sorgunun suzgecsiz en cok eslestigi baslik,
   diger dilin aciklamalari (yuklu degilse) ve sorguyla doldurulmus oneri formu. */
function emptyHTML(L){
  var out = '<p class="none">'+esc(L.empty)+' <a href="#" id="clr">'+esc(L.clear)+'</a></p>';
  if(!q || savedView || listKeys) return out;
  var by = {}, best = null, p = qParsed();
  data.forEach(function(d){ if(Search.match(d, p)) by[d.cat] = (by[d.cat] || 0) + 1 });
  Object.keys(by).forEach(function(k){ if(k !== activeCat && (!best || by[k] > by[best])) best = k });
  var more = [];
  if(best) more.push('<a href="?cat='+esc(best)+'&amp;q='+encodeURIComponent(q)+'" data-cat="'+esc(best)+'" data-near="1">'+esc(L.nearCat(catName(best), by[best]))+'</a>');
  if(!descList(lang === "en" ? "tr" : "en")) more.push('<button class="lnk" type="button" data-olang="1">'+esc(L.otherLang)+'</button>');
  more.push('<button class="lnk" type="button" data-suggest="1">'+esc(L.suggest(q))+'</button>');
  return out + '<p class="none-x">'+more.join("")+'</p>';
}

/* Arama yardimi: sorgu bir alan ya da baslik adiysa oraya kisayol; az sonuc
   varsa "Bunu mu demek istedin?". Oneri sayimi gecerli suzgeclerle yapiliyor. */
function qHelpHTML(L, n){
  if(!q) return "";
  var out = "", sc = activeCat ? [] : Search.shortcuts(q);
  var links = sc.map(function(s){
    if(s.kind === "f"){
      var g = FIELDBYKEY[s.key];
      return g ? '<a href="?f='+esc(s.key)+'" data-field="'+esc(s.key)+'">'+esc(L.scArea)+': '+
                 ROMAN[GROUPS.indexOf(g)]+' '+esc(g[lang])+'</a>' : "";
    }
    return CATBYKEY[s.key] ? '<a href="?cat='+esc(s.key)+'" data-cat="'+esc(s.key)+'" data-noq="1">'+
                             esc(L.scCat)+': '+esc(catName(s.key))+'</a>' : "";
  }).filter(Boolean);
  links.unshift(wideHTML(L, n));
  links = links.filter(Boolean);
  if(links.length) out += '<p class="qhelp">'+links.join("")+'</p>';
  if(n < 3){ out += '<p class="qhelp" id="qsug"></p>'; askSuggest(q, n) }
  return out;
}
/* Alan ya da baslik icindeki aramadan butun dizine: sorgu ve suzgecler kaliyor.
   Orada daha cok sonuc yoksa baglanti da yok. */
function wideHTML(L, n){
  if(!activeCat && !activeField) return "";
  var c = activeCat, f = activeField, p = qParsed();
  activeCat = activeField = null;
  var all = data.filter(function(d){ return passes(d, false) && Search.match(d, p) }).length;
  var href = "?" + urlQuery();
  activeCat = c; activeField = f;
  return all > n ? '<a href="'+esc(href)+'" data-wide="1">'+esc(L.wide(all))+'</a>' : "";
}
/* Oneri pahali (sozlukte en yakin kelime + bir tarama daha); her tus
   vurusunda degil, yazmaya 200 ms ara verilince hesaplaniyor ve cizimin
   biraktigi #qsug yerine yaziliyor. O arada sorgu degistiyse bosa gidiyor. */
var sugTimer;
function askSuggest(forQ, n){
  clearTimeout(sugTimer);
  sugTimer = setTimeout(function(){
    var el = document.getElementById("qsug");
    if(!el || q !== forQ) return;
    var s = Search.suggest(q, function(x){
      var p = Search.parse(x);
      return data.filter(function(d){ return passes(d, false) && Search.match(d, p) }).length;
    }, n);
    if(s) el.innerHTML = esc(T[lang].didYouMean)+' <a href="?q='+encodeURIComponent(s)+
                         '" data-q="'+esc(s)+'">'+esc(s)+'</a>?';
  }, 200);
}

/* Arac cubugu: Suz dugmesi (etkin suzgec sayisiyla), secili suzgecler
   cikarilabilir cip olarak, Buradan Basla, sayi ve siralama. */
/* Hizli suzgecler: en sik sorulan alti soru (ucretsiz mi, acik kaynak mi,
   baslangica uygun mu, tarayicida mi, kendi sunucunda mi, hesap ister mi)
   panele girmeden liste ustunde. Secili olan ayni cip ("on" + ✕), ayrica bir
   kopya cizilmiyor; sayi, eklenirse kac sonuc kalacagi. */
var QF_BAR = ["ücretsiz", "açık-kaynak", "başlangıç", "tarayıcı-içi", "self-hosted", "hesap-gerekmez"];
/* Hizli suzgecler: etkin olanlar (on) en basta, sonra sayisiyla oneriler.
   Telefonda serit yana kaydigi icin etkin cip ilk bakista gorunur kaliyor. */
function quickHTML(L, on){
  var shown = on ? null : data.filter(keep);
  return QF_BAR.map(function(t){
    var free = t === "ücretsiz", act = free ? hidePaid : activeTags.indexOf(t) >= 0;
    var lbl = free ? L.noPaidShort : tagLabel(t), at = free ? 'data-free="1"' : 'data-tag="'+esc(t)+'"';
    if(act !== !!on) return "";
    if(on) return '<button class="chip on qf" type="button" '+at+' aria-label="'+esc(L.remove(lbl))+'">'+
                  esc(lbl)+'<span class="x" aria-hidden="true">✕</span></button>';
    var c = shown.filter(function(d){ return (d.tags||[]).indexOf(t) >= 0 }).length;
    return c ? '<button class="chip qf" type="button" '+at+' data-c="'+c+'" aria-pressed="false">'+esc(lbl)+
               ' <span class="c">'+fmtN(c)+'</span></button>' : "";
  }).join("");
}

/* Genis ekranda sayi ve siralama ciplerle ayni satirda kalsin: sigmayinca en
   az sonuclu oneri gizleniyor (Suz panelinde hepsi var). Telefonda serit zaten
   yana kayiyor, orada hicbiri gizlenmez. */
function fitRow(){
  var sp = document.querySelector(".tb .sp"); if(!sp) return;
  var chips = [].slice.call(document.querySelectorAll(".tb .qf[data-c]"));
  chips.forEach(function(b){ b.hidden = false });
  if(matchMedia("(max-width:720px)").matches) return;
  chips.sort(function(a, b){ return a.dataset.c - b.dataset.c });
  function mid(n){ var r = n.getBoundingClientRect(); return r.top + r.height / 2 }
  while(chips.length && mid(sp) - mid($("#filtb")) > 4) chips.shift().hidden = true;
}

function tbHTML(L, n, total){
  var act = activeTags.length + (activeSrc ? 1 : 0) + (hidePaid ? 1 : 0);
  var chips = quickHTML(L, true) + activeTags.filter(function(t){ return QF_BAR.indexOf(t) < 0 }).map(function(t){
      return '<button class="chip on" type="button" data-tag="'+esc(t)+'" aria-label="'+
             esc(L.remove(tagLabel(t)))+'">'+esc(tagLabel(t))+'<span class="x" aria-hidden="true">✕</span></button>';
    }).join("") +
    (activeSrc && SRCMAP[activeSrc]
      ? '<button class="chip on" type="button" data-src="'+esc(activeSrc)+'" aria-label="'+
        esc(L.remove(SRCMAP[activeSrc][lang==="tr"?"label_tr":"label_en"]))+'">'+
        esc(SRCMAP[activeSrc][lang==="tr"?"label_tr":"label_en"])+'<span class="x" aria-hidden="true">✕</span></button>'
      : "");
  /* "Buradan basla" seridin ilk ogesi; baska suzgec etkinse onlarin hemen
     ardinda: secili oldugunda da, yoksa 360 px'te onun ardindaki etkin cipin ✕'i
     seridin solan kenarinda kaliyor. */
  var pick = '<button class="chip pickbtn" type="button" id="pickbtn" aria-pressed="'+onlyPicks+'">'+
      '<span class="dot" aria-hidden="true">◆</span><span class="lbl">'+esc(L.hStart)+'</span></button>';
  chips += pick + quickHTML(L, false);
  return '<div class="tb">'+
    '<button class="chip" type="button" id="filtb" aria-haspopup="dialog" aria-controls="filt" aria-expanded="false">'+
      esc(L.filtN(act))+' <span aria-hidden="true">▾</span></button>'+
    /* Temizle kayan seridin disinda: telefonda satirin sonunda hep gorunur. */
    ('<span class="trow"><span class="tchips" role="group" aria-label="'+esc(L.quick)+'">'+chips+'</span>'+
      (act ? '<button class="lnk clrf" type="button" data-clrf="1">'+esc(L.clear)+'</button>' : '')+'</span>')+
    /* Telefonda yer dar: "12 / 538 baglanti" yerine "12 sonuc". */
    '<span class="sp"><span class="count"><span class="cw">'+esc(L.count(n, total))+'</span>'+
      '<span class="cn">'+esc(L.nRes(n))+'</span></span>'+
      '<label class="sortl"><span>'+esc(L.sortLbl)+'</span><select id="sort" aria-label="'+esc(L.sortAria)+'">'+
      Object.keys(L.sorts).map(function(k){
        return '<option value="'+k+'"'+(k===sortBy?' selected':'')+'>'+
          esc(k === "cat" && q ? L.relevance : L.sorts[k])+'</option>' }).join("")+
      '</select></label></span>'+
  '</div>';
}

/* Yan sutun: bir alanin icindeysen yalnizca o alanin fihristi (bulundugun
   baslik isaretli); degilsen on alanin listesi. Sayilar gecerli suzgece gore;
   eslesmesi olmayan soluklasiyor ama yerinden oynamiyor. */
function sideHTML(L){
  var counts = {};
  data.filter(function(d){ return matches(d, true) }).forEach(function(d){
    counts[d.cat] = (counts[d.cat]||0) + 1 });
  function item(k){
    var c = CATBYKEY[k]; if(!c) return "";
    var n = counts[k] || 0, on = activeCat === k;
    /* Sonucu olmayan baslik tiklanabilir kaliyor ama Tab sirasinda degil. */
    return '<li><a href="?cat='+esc(k)+'" data-cat="'+esc(k)+'" class="'+(on ? "on" : (n ? "" : "empty"))+'"'+
           (on ? ' aria-current="page"' : '')+(n || on ? '' : ' tabindex="-1"')+'><span class="t">'+esc(shortCat(k))+'</span><span class="n">'+n+'</span></a></li>';
  }
  var g = activeField && FIELDBYKEY[activeField];
  if(g){
    return '<p class="side-k"><span class="rn">'+ROMAN[GROUPS.indexOf(g)]+'</span> '+esc(g[lang])+'</p>'+
      '<ol>'+g.cats.map(item).join("")+'</ol>'+
      '<a class="all" href="./" data-home="1">'+esc(L.allAreas)+'</a>';
  }
  return '<p class="side-k">'+esc(L.fxHead)+'</p><ol>'+GROUPS.map(function(gg, gi){
    var n = gg.cats.reduce(function(s, k){ return s + (counts[k] || 0) }, 0);
    return '<li><a '+fieldLink(gg)+' class="'+(n ? "" : "empty")+'"'+(n ? '' : ' tabindex="-1"')+'><span class="t"><span class="rn">'+
           ROMAN[gi]+'</span> '+esc(gg[lang])+'</span><span class="n">'+n+'</span></a></li>';
  }).join("")+'</ol>';
}

/* Giris metninde adi gecen kayitlar tek kayit gorunumune bagli. Uzun adlar
   once ("Rust Cookbook" "Rust"tan once), her ad bir kez ve kelime sinirinda;
   4 harften kisa adlar ("Go", "R") yanlis eslesmesin diye disarida. Eklenen
   baglantilar yer tutucuyla bekliyor ki sonraki bir ad onlarin icinde
   eslesmesin. */
var INTRO_NAMES = null;
function introHTML(t){
  if(!INTRO_NAMES){
    INTRO_NAMES = data.filter(function(d){ return d.name.length >= 4 })
      .map(function(d){ return {s: esc(d.name), k: d._k} })
      .sort(function(a, b){ return b.s.length - a.s.length });
  }
  var s = esc(t), links = [];
  for(var i=0;i<INTRO_NAMES.length;i++){
    var n = INTRO_NAMES[i], at = s.indexOf(n.s);
    while(at >= 0 && ((at > 0 && wordCh(s[at-1])) || wordCh(s[at + n.s.length]))) at = s.indexOf(n.s, at + 1);
    if(at < 0) continue;
    links.push('<a href="?e='+encodeURIComponent(n.k)+'" data-perma="'+esc(n.k)+'">'+n.s+'</a>');
    s = s.slice(0, at) + "\u0000" + (links.length - 1) + "\u0001" + s.slice(at + n.s.length);
  }
  return s.replace(/\u0000(\d+)\u0001/g, function(_, j){ return links[+j] });
}

/* Kategori sayfasi: yol izi, baslik (telefonda kardes basliklara acilan ▾),
   giris metni, arac cubugu, once birincil kaynaklar sonra listeler. */
function catPageHTML(L, shown){
  var g = FIELDBYKEY[activeField];
  var sibs = g ? g.cats.filter(function(k){ return BYCAT[k] && BYCAT[k].length }) : [];
  var intro = (INTROS[activeCat] || ["",""])[lang === "tr" ? 0 : 1];
  var mine = shown.filter(function(d){ return d.cat === activeCat });
  var total = (BYCAT[activeCat] || []).length;
  var body;
  if(!mine.length) body = emptyHTML(L);
  else if(sortBy === "cat" && !q){
    /* Awesome listeleri birincil kaynaklarin arasina karismasin. */
    var liste = function(d){ return (d.tags || []).indexOf("awesome-liste") >= 0 };
    var bir = mine.filter(function(d){ return !liste(d) }), lst = mine.filter(liste);
    body = (bir.length ? listBlock(activeCat, null, bir, L, {}) : "") +
           (lst.length ? listBlock(activeCat + "_l", bir.length ? L.listsHead : null, lst, L, {}) : "");
  } else {
    body = listBlock("_", q ? L.results(q, mine.length) : null, sorted(mine), L, {year: sortBy === "new"});
  }
  var sib = sibs.length > 1
    ? '<button class="sib-b lnk" type="button" popovertarget="sib" aria-label="'+esc(L.sib)+'">▾</button>'
    : '';
  var sibList = sibs.length > 1
    ? '<div id="sib" class="sib" popover><p class="side-k"><span class="rn">'+ROMAN[GROUPS.indexOf(g)]+
      '</span> '+esc(g[lang])+'</p>'+sibs.map(function(k){
        return '<a href="?cat='+esc(k)+'" data-cat="'+esc(k)+'" class="'+(k === activeCat ? "on" : "")+'">'+
               '<span class="t">'+esc(shortCat(k))+'</span><span class="n">'+BYCAT[k].length+'</span></a>';
      }).join("")+'</div>'
    : '';
  return '<div class="catpage">'+crumbHTML(L, activeField)+
    '<div class="ch1"><h1 class="ph">'+esc(shortCat(activeCat))+'</h1>'+sib+'</div>'+sibList+
    (intro ? '<p class="lede clamp">'+introHTML(intro)+'</p>'+
             '<button class="more-b" type="button" data-more="1">'+esc(L.more)+'</button>' : '')+
    tbHTML(L, mine.length, total)+qHelpHTML(L, mine.length)+body+
  '</div>';
}

function paintChrome(L){
  document.documentElement.lang = lang;
  $("#t-title").textContent = L.title;
  $("#logo").setAttribute("aria-label", L.homeLabel);
  $("#hero").innerHTML      = L.hero(fmtN(data.length));
  $("#q").placeholder       = L.ph;
  $("#q").setAttribute("aria-label", L.qLabel);
  $("#rand").textContent    = L.rand;
  /* Komut paleti gorunur bir dugme: kisayolu bilmeyen de bulsun. */
  $("#palb").innerHTML      = esc(L.palBtn)+' <kbd aria-hidden="true">'+(/Mac|iP(hone|ad|od)/.test(navigator.platform || "") ? "⌘ K" : "Ctrl K")+'</kbd>';
  $("#palb").setAttribute("aria-keyshortcuts", "Control+K Meta+K");
  /* Masaustunde yalnizca "EN" ve tema simgesi; telefondaki menude yanlarinda adlari da
     gorunuyor (.ml), yoksa iki harf ve bir simge ne ise yaradiklarini soylemiyor. */
  $("#langbtn").innerHTML   = esc(L.lang)+'<span class="ml">'+esc(L.langName)+'</span>';
  $("#theme").innerHTML     = '<svg class="ico" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.75a6.25 6.25 0 0 1 0 12.5z" fill="currentColor"/></svg><span class="ml">'+esc(L.themeName)+'</span>';
  $("#langbtn").setAttribute("aria-label", L.langLabel);
  $("#theme").setAttribute("aria-label", L.themeLabel); $("#theme").title = L.themeLabel;
  $("#menub").setAttribute("aria-label", L.menu);
  $("#acts").setAttribute("aria-label", L.tools);
  $("#side").setAttribute("aria-label", L.fxHead);
  $("#top").setAttribute("aria-label", L.topLabel); $("#top").title = L.topLabel;
  $("#skip").textContent    = L.skip;
  $("#skipr").textContent   = L.skipRes;
  $("#foot-t").innerHTML    = L.foot;
  $("#foot-kb").innerHTML   = L.kb;
  $("#l-exp").textContent   = L.exp;
  $("#x-bm").textContent    = L.bookmarks;
  $("#f-title").textContent = L.filter;
  $("#f-clear").textContent = L.fClear;
  $("#f-close").setAttribute("aria-label", L.close);
  paintSub();
}

/* Dile bagli sabit metinler ve secim kutulari yalnizca dil degisince kuruluyor;
   ilk surumde her tus vurusunda gonderim formu dahil hepsi yeniden yaziliyordu. */
var chromeLang = null;

/* Kategorisiz liste (arama, etiket, tumu): yol izi, sonuc basligi, arac
   cubugu. Sonuclar kategorileri karistirdigi icin her kaydin ustunde yolu. */
function listPageHTML(L, shown){
  var h = q ? L.results(q, shown.length)
            : listKeys ? L.shared : savedView ? L.saved
            : activeField ? FIELDBYKEY[activeField][lang]
            : (onlyPicks && !activeTags.length && !activeSrc ? L.hStart : L.all);
  var total = !activeField ? data.length
    : FIELDBYKEY[activeField].cats.reduce(function(s, k){ return s + (BYCAT[k] ? BYCAT[k].length : 0) }, 0);
  var body, lead = "";
  if(listKeys){
    lead = '<p class="lede">'+esc(listKeys.length ? L.sharedLead : L.sharedBad)+'</p>'+
      (listKeys.length ? '<p class="shelfx"><button class="btn primary" type="button" data-saveall="1">'+
                         esc(L.saveAll)+'</button></p>' : '');
  } else if(savedView){
    lead = savedCount()
      ? '<p class="shelfx"><button class="btn" type="button" data-share="1">'+esc(savedCount() > LIST_MAX ? L.shareCut(LIST_MAX) : L.share)+'</button></p>'
      : savedGone().length ? "" : '<p class="lede">'+esc(L.savedEmpty)+'</p>';
    if(savedGone().length) lead += '<p class="lede gone">'+esc(L.savedGone+savedGone().join(", "))+
      ' <button class="btn" type="button" data-dropgone="1">'+esc(L.savedDrop)+'</button></p>';
  }
  var bare = !q && !activeTags.length && !activeSrc && !hidePaid && !onlyPicks;
  /* Bos raf ya da okunamayan liste bunu yukarida zaten soyluyor: "eslesen yok" eklenmez. */
  var said = (listKeys && !listKeys.length) || (savedView && !savedCount());
  if(!shown.length) body = said || ((savedView || listKeys) && bare) ? "" : emptyHTML(L);
  else if(sortBy === "cat" && !q){
    body = CATS.map(function(c){
      var items = shown.filter(function(d){ return d.cat === c.key });
      return items.length ? listBlock(c.key, c[lang], items, L, {}) : "";
    }).join("");
  } else {
    body = listBlock("_", null, sorted(shown), L, {year: sortBy === "new", path: true});
  }
  return '<div class="catpage">'+crumbHTML(L, activeField)+'<h1 class="ph">'+esc(h)+'</h1>'+lead+
    tbHTML(L, shown.length, total)+qHelpHTML(L, shown.length)+body+'</div>';
}

/* Tek kayit: yol izi, kaydin kendisi buyuk (ad h1), benzerleri, geri donus. */
function vsHTML(L, d){
  var list = VSIDX[d._i] || [], seen = {};
  list = list.filter(function(e){ var k = e[0] + ":" + e[1]; if(seen[k]) return false; seen[k] = 1; return true });
  if(!list.length) return "";
  return '<h2 class="sh">'+esc(L.vsHead)+'<span class="n">'+list.length+'</span></h2><ul class="vs">'+
    list.map(function(e){
      var x = data[e[0]], ax = AXES[e[1]];
      return '<li><a data-vs="'+e[0]+'" href="?e='+encodeURIComponent(x._k)+'">'+esc(x.name)+'</a><span class="ax">'+esc(L.vsAxisLabel)+esc(ax[lang === "tr" ? 1 : 2])+'</span></li>';
    }).join("")+'</ul>';
}

function singleHTML(L, d){
  var rel = (d.rel||[]).map(function(i){ return data[i] }).filter(Boolean);
  /* Rastgele kayit once burada, dizinin icinde aciliyor; siteye gitmek ikinci adim. */
  return '<div class="one">'+crumbHTML(L, CATFIELD[d.cat], d.cat)+
    '<div class="recs">'+itemHTML(d, 0, {year: true, big: true})+'</div>'+
    '<p class="visit"><a class="btn primary" href="'+esc(d.url)+'" target="_blank" rel="noopener noreferrer" data-go="'+
      esc(d._k)+'">'+esc(L.visit)+'</a><button class="btn" type="button" data-rand="1">'+esc(L.another)+'</button></p>'+
    vsHTML(L, d)+
    (rel.length
      ? '<h2 class="sh">'+esc(L.rel)+'<span class="n">'+rel.length+'</span></h2><div class="recs">'+
        rel.map(function(x, i){ return itemHTML(x, i + 1, {}) }).join("")+'</div>'
      : '')+
    '<p class="onemore"><a href="?cat='+esc(d.cat)+'" data-cat="'+esc(d.cat)+'">'+esc(L.backCat)+'</a>'+
      ' · <a class="fix" href="'+esc(fixURL(d))+'" target="_blank" rel="noopener noreferrer" title="'+esc(L.fixTip)+'">'+
      esc(L.fix)+'</a></p>'+
  '</div>';
}

/* Karsilastirma (?cmp=a,b,c): dizinin kendi alanlari yan yana. Telefonda satir
   adi kendi satirinda, hucrelerin ustunde ve yapisik; iki kayit yan yana sigiyor,
   ucuncusu yana kaydirinca yerine oturuyor. CSS orada tr'yi grid yaptigi icin
   tablo rolleri acikca yazili. */
var PRICE = ["ücretsiz", "freemium", "ücretli"];
function cmpHTML(L){
  var rows = cmpKeys.map(function(k){ return KEYIDX[k] });
  var R = L.cmpRows, none = esc(L.cmpNone);
  function vsCell(d){
    var out = (VSIDX[d._i] || []).filter(function(e){ return rows.indexOf(data[e[0]]) >= 0 }).map(function(e){
      return esc(data[e[0]].name)+': '+esc(AXES[e[1]][lang === "tr" ? 1 : 2]) });
    return out.filter(function(x, i){ return out.indexOf(x) === i }).join("<br>") || none;
  }
  var line = [
    [R.what, function(d){ return ticks(esc(firstSentence(descOf(d)))) }],
    [R.price, function(d){
      var p = (d.tags||[]).filter(function(t){ return PRICE.indexOf(t) >= 0 });
      return p.length ? esc(tagLabel(p[0])) : none }],
    [R.src, function(d){ return esc(srcLabel(d)) }],
    [R.ver, function(d){ return esc(checkText(d)) }],
    [R.repo, function(d){ return d.hs ? esc(L.repo[d.hs]) : none }],
    [R.tags, function(d){
      return esc((d.tags||[]).filter(function(t){ return PRICE.indexOf(t) < 0 }).map(tagLabel).join(", ")) || none }],
    [R.vs, vsCell]
  ];
  /* Hicbir kayitta bilgisi olmayan satir cizilmiyor. */
  line = line.map(function(r){ return [r[0], rows.map(r[1])] }).filter(function(r){
    return r[1].some(function(c){ return c !== none }) });
  return '<div class="cmppage">'+crumbHTML(L)+'<h1 class="ph">'+esc(L.cmpHead)+'</h1>'+
    (rows.length < 2 ? '<p class="lede">'+esc(L.cmpOne)+'</p>' : '')+
    '<div class="cmpwrap" role="region" aria-labelledby="cmpcap" tabindex="0"><table class="cmp n'+rows.length+'" role="table">'+
    '<caption id="cmpcap" class="vh">'+esc(L.cmpHead)+'</caption>'+
    '<thead role="rowgroup"><tr role="row"><td></td>'+rows.map(function(d){
      return '<th scope="col" role="columnheader"><a href="?e='+encodeURIComponent(d._k)+'" data-perma="'+esc(d._k)+'">'+esc(d.name)+'</a>'+
             '<span class="host">'+esc(d._h)+'</span>'+
             '<button class="lnk" type="button" data-cmpoff="'+esc(d._k)+'" aria-label="'+esc(L.cmpOff(d.name))+'">✕</button></th>';
    }).join("")+'</tr></thead><tbody role="rowgroup">'+
    line.map(function(r){
      return '<tr role="row"><th scope="row" role="rowheader">'+esc(r[0])+'</th>'+r[1].map(function(c){ return '<td role="cell">'+c+'</td>' }).join("")+'</tr>';
    }).join("")+'</tbody></table></div></div>';
}

function renderView(){
  var L = T[lang];
  if(chromeLang !== lang){ paintChrome(L); chromeLang = lang; }
  /* q kirpilmis hali: kutuya geri yazilirsa sondaki bosluk siliniyor, "machine learning"
     yazarken kelimeler bitisiyordu. */
  if($("#q").value.trim() !== q) $("#q").value = q;

  /* Sakin gorunum (giris, alan, tek kayit, son eklenenler): yalnizca gezinme,
     yan sutun yok. Giris ayrica iri baslik duzenini aciyor. */
  var browsing = calmView();
  /* boot.js iskeleti: gorunum ciziliyor, hazir giris artik saklanmiyor. */
  document.documentElement.classList.remove("pending");
  paintSavedBtn(); paintTray();
  document.body.classList.toggle("calm", !!(single || recent || cmpKeys.length || (browsing && !activeCat)));
  document.body.classList.toggle("at-home", !!(browsing && !activeCat && !activeField && !single && !recent && !cmpKeys.length));
  $("#nav").innerHTML = sideHTML(L);
  /* "Sonuclara atla" yalnizca bir sonuc listesi varken (bkz. 60-events). */
  $("#skipr").hidden = true;

  /* Tek kayit gorunumu: adres kaydin URL anahtarina bagli. */
  if(single){
    var tek = byPerma(single);
    if(tek){ $("#list").innerHTML = singleHTML(L, tek); setTitle(L, tek.name); return; }
    single = null;
  }
  if(recent){ $("#list").innerHTML = recentHTML(L); setTitle(L, L.recent); return; }
  if(cmpKeys.length){
    /* Tek kayitli gorunum "bir kayit daha ekle" diyor: o kayit secili kalsin ki
       baska bir kayittaki "Karsilastir" ona eklensin. */
    if(cmpKeys.length === 1 && !cmpPick.length) cmpPick = cmpKeys.slice();
    $("#list").innerHTML = cmpHTML(L);
    setTitle(L, L.cmpHead + ": " + cmpKeys.map(function(k){ return KEYIDX[k].name }).join(", "));
    return;
  }

  if(browsing && !activeCat && !activeField){
    setTitle(L, "");
    /* build.py girisi index.html'e onceden ciziyor (data-pre). Ilk acilista
       Ingilizce ise (varsayilan dil) oldugu gibi birakiliyor; ayni markup'i
       yeniden yazmak belirme animasyonunu ikinci kez oynatirdi. */
    var pre = document.querySelector("#list [data-pre]");
    if(pre && lang === "en"){ pre.removeAttribute("data-pre"); return; }
    $("#list").innerHTML = homeHTML(L);
    /* Turkcede hazir giris yerine yenisi geliyor: icerik zaten ekranda, bir daha belirmesin. */
    if(pre) $("#list").firstChild.classList.add("still");
    return;
  }
  if(browsing && !activeCat){
    $("#list").innerHTML = fieldHTML(activeField, L);
    setTitle(L, FIELDBYKEY[activeField] ? FIELDBYKEY[activeField][lang] : "");
    return;
  }

  var shown = data.filter(keep);
  drawnPages = {};
  $("#list").innerHTML = activeCat ? catPageHTML(L, shown) : listPageHTML(L, shown);
  Object.keys(pages).forEach(function(k){ if(!drawnPages[k]) delete pages[k] });
  var here = activeCat ? shortCat(activeCat) : activeField ? FIELDBYKEY[activeField][lang] : "";
  setTitle(L, q ? "“" + q + "”" + (here ? " · " + here : "")
            : here ? here
            : listKeys ? L.shared : savedView ? L.saved
            : onlyPicks && !activeTags.length && !activeSrc ? L.hStart : L.all);
  $("#skipr").hidden = !$("#list .rec");
  resultText = q ? L.results(q, shown.length) : L.count(shown.length, data.length);
}
/* Arama ve suzgec sonucu ekranda gorunuyor; ekran okuyucuya ise kimse
   soylemiyordu. Canli bolge yalnizca ilk cizimden sonra, sonuc sayisi
   degisince konusuyor (ilk acilista sayfa zaten okunuyor). */
var liveReady = false, liveLast = "";
function announce(text){
  if(!liveReady || text === liveLast) return;
  liveLast = text;
  $("#live").textContent = text;
}
/* Sekme basligi gorunumu soyluyor: "Squoosh — Useful Sites", "“regex” — Useful Sites". */
function setTitle(L, s){ document.title = s ? s + " — " + L.title : L.title }

/* ------------------------------------------------------------ odak ve duyuru
   Her cizim #list ve #nav'i bastan yaziyor; tiklanan denetim yok olunca odak
   BODY'ye dusuyor, klavye ve ekran okuyucu sayfanin basina donuyordu. Tek
   kural: ayni gorunumde odak ayni denetime geri verilir; gorunum degistiyse
   odak icerige gecer ve yeni baslik okunur. Yazarken (#q) odaga dokunulmaz. */
var resultText = "", viewWas = null;
function viewKey(){
  return single ? "e:" + single : recent ? "new" : cmpKeys.length ? "cmp"
    : activeCat ? "cat:" + activeCat : calmView() ? (activeField ? "f:" + activeField : "home")
    : savedView ? "saved" : listKeys ? "shared" : "list";
}
var FOCUS_AT = ["pg","save","cmp","cmpoff","tag","src","free","pick","clrf","q","qf","cat","field","perma","rel","vs","wide",
                "home","all","recent","go","share","saveall","near","olang","suggest","rand"];
/* Cizimden once: odaktaki ogenin yeniden bulunabilecegi seciciler, dardan
   genise (ayni kaydin ayni dugmesi, yoksa sayfadaki ilk benzeri). */
function focusSel(el){
  var box = el && el.closest && el.closest("#list,#nav,#tray");
  if(!box || el === box) return null;
  if(el.id) return ["#" + el.id];
  var at = FOCUS_AT.filter(function(a){ return el.hasAttribute("data-" + a) })[0];
  if(!at) return [];
  var quote = function(v){ return '"' + String(v).replace(/["\\]/g, "\\$&") + '"' };
  var own = "[data-" + at + "=" + quote(el.getAttribute("data-" + at)) + "]", rec = el.closest(".rec");
  return (rec ? ["#list .rec[data-k=" + quote(rec.dataset.k) + "] " + own] : []).concat("#" + box.id + " " + own);
}
function focusTo(sels, show){
  for(var i=0;i<sels.length;i++){
    var n = document.querySelector(sels[i]);
    if(n && n.getClientRects().length){ n.focus({preventScroll: !show}); if(document.activeElement === n) return }
  }
}
function render(){
  var el = document.activeElement, back = focusSel(el), key = false;
  try{ key = !!back && el.matches(":focus-visible") }catch(e){}
  resultText = "";
  renderView(); fitRow(); syncFilt();
  var was = viewWas;
  viewWas = viewKey();
  if(!liveReady) return;
  if(was !== viewWas && el !== $("#q")){
    focusTo(["#list"]);
    var h = document.querySelector("#list h1") || $("#hero");
    say([h ? h.textContent.trim() : "", q ? "" : resultText].filter(Boolean).join(". "));
    return;
  }
  if(back) focusTo(back.concat("#filtb", "#list"), key);
  if(resultText) announce(resultText);
}

function update(push){ writeURL(push); render(); }
function resetView(){
  q = ""; activeTags = []; activeCat = null; activeField = null; onlyPicks = false; activeSrc = null;
  single = null; recent = false; hidePaid = false; savedView = false; listKeys = null; cmpKeys = []; pages = {};
}
/* Bir alanin sayfasi her zaman icindekiler gorunumu: "Tum baglantilar"dan
   kalan A-Z siralamasi onu butun dizinin listesine ceviriyordu. */
function openField(k){ resetView(); sortBy = "cat"; activeField = k; update(true); scrollTop() }
function clearAll(){ resetView(); update(true) }
/* Logo ve yol izinin "Fihrist" halkasi: her seyi birakip girise don. */
function goHome(){
  resetView(); sortBy = "cat"; update(true); scrollTop();
}

