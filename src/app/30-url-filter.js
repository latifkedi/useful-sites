/* ------------------------------------------------------------ URL state */
/* Sayfa numarasinin hangi listeye ait oldugu: yalnizca bir kategorinin kendi
   (aramasiz, kategori sirali) listesi kendi anahtarini tasiyor. Once URL ile
   liste farkli anahtar kullaniyordu; kategori icinde aramada sayfa kayboluyordu. */
/* hidePaid: fiyat fasetinde "ucretsiz" cipinin yerine gecen anahtar. Her kaydin tam
   bir fiyat etiketi var, yani "ucretli ve freemium gizle" eski ?tag=ucretsiz ile
   ayni kumeyi veriyor; eski baglantilar bu anahtara cevriliyor.
   savedView (?saved=1) ve listKeys (?list=) da birer suzgec: sayim, Suz paneli ve
   disa aktarma (exportRows) ayni yoldan geciyor. cmpKeys (?cmp=) ayri bir gorunum. */
var hidePaid = false, savedView = false, listKeys = null, cmpKeys = [];
/* Paylasilan liste adresi elle yazilabilir: uzunluk ve sayi sinirli, dizinde
   olmayan anahtar sessizce dusuyor. */
var LIST_MAX = 50, LIST_CHARS = 6000;
function keyList(v, max){
  if(!v || v.length > LIST_CHARS) return [];
  var out = [];
  v.split(",").forEach(function(k){
    var d = KEYIDX[liveKey(k)];
    if(d && out.indexOf(d._k) < 0 && out.length < max) out.push(d._k);
  });
  return out;
}

/* Kaldirilan alan anahtarlari: eski ?f= baglantilari bugunku alana iner ve adres
   duzeltilir. Ekim 2026: 'verialan' (Veri) Veri & Yapay Zeka'ya katildi. */
var OLD_FIELDS = {verialan: "yapayzeka"};

/* p=2 listenin kendisi. Cok bolumlu listede (?tag=python basliklara ayriliyor)
   her bolumun sayfasi ayri: p=web.2, birden coksa p=web.2-diller.3. Yalnizca
   ilki adrese yaziliyordu; bir kayda gidip donunce hepsi birinci sayfadaydi. */
function readPages(v){
  pages = {};
  v.split("-").forEach(function(s){
    var m = /^(?:([a-z0-9_]+)\.)?(\d{1,6})$/.exec(s);
    if(!m || +m[2] < 2) return;
    if(m[1] && !CATBYKEY[m[1].replace(/_l$/, "")]) return;
    pages[m[1] || pageKey()] = +m[2];
  });
}
function pageParam(){
  var main = pageKey(), out = pages[main] > 1 ? [String(pages[main])] : [];
  Object.keys(pages).forEach(function(k){ if(k !== main && pages[k] > 1) out.push(k + "." + pages[k]) });
  return out.join("-");
}
function pageKey(){ return (activeCat && sortBy === "cat" && !q) ? activeCat : "_" }
/* Sakin gezinme: arama/suzgec yok. Giris ve alan gorunumu sayfalanmiyor. */
function calmView(){
  return !q && !activeTags.length && !onlyPicks && !activeSrc && sortBy === "cat" &&
         !hidePaid && !savedView && !listKeys;
}
function pagedView(){ return !single && !recent && !cmpKeys.length && !(calmView() && !activeCat) }

function readURL(){
  var p = new URLSearchParams(location.search);
  /* Bozuk yuzde kodlamasi (%E0%A4%A) cozulunce yerine U+FFFD geliyor: kutuda
     "?" gibi gorunmesin, adres de checkURL ile temizleniyor. */
  q          = Search.clip((p.get("q") || "").replace(/�/g, "").trim());
  activeCat  = p.get("cat") || null;
  sortBy     = p.get("sort") || "cat";
  activeTags = (p.get("tag") || "").split(",").filter(Boolean);
  onlyPicks  = p.get("pick") === "1";
  activeSrc  = p.get("src") || null;
  single     = p.get("e") || null;
  recent     = p.get("new") === "1";
  activeField = p.get("f") || null;
  var oldField = Object.prototype.hasOwnProperty.call(OLD_FIELDS, activeField);
  if(oldField) activeField = OLD_FIELDS[activeField];
  hidePaid   = p.get("free") === "1";
  /* Eski ?tag=ucretsiz baglantilari: ayni sonucu veren anahtara. */
  var ti = activeTags.indexOf("ücretsiz");
  if(ti >= 0){ activeTags.splice(ti, 1); hidePaid = true; oldField = true; }
  savedView  = p.get("saved") === "1";
  listKeys   = p.has("list") ? keyList(p.get("list"), LIST_MAX) : null;
  cmpKeys    = keyList(p.get("cmp"), 3);
  if(activeField && !FIELDBYKEY[activeField]) activeField = null;
  if(activeSrc && !SRCMAP[activeSrc]) activeSrc = null;
  lang       = p.get("lang") || store.get("lang") || "en";
  if(lang !== "tr") lang = "en";
  if(Object.keys(T.tr.sorts).indexOf(sortBy) < 0) sortBy = "cat";
  /* Eski adres ya da ada dayali baglanti: bundan sonrasi bugunku anahtarla. */
  single = single && byPerma(single) ? byPerma(single)._k : null;
  if(activeCat && !CATS.some(function(c){return c.key === activeCat})) activeCat = null;
  if(activeCat) activeField = CATFIELD[activeCat] || activeField;
  activeTags = activeTags.filter(function(t){ return TAGCOUNT[t] });
  readPages(p.get("p") || "");
  if(oldField) writeURL(false);
}

function writeURL(push){
  var s = urlQuery();
  history[push ? "pushState" : "replaceState"]({}, "", location.pathname + (s ? "?"+s : ""));
}
function urlQuery(){
  var p = new URLSearchParams();
  if(q) p.set("q", q);
  if(activeCat) p.set("cat", activeCat);
  else if(activeField) p.set("f", activeField);
  if(activeTags.length) p.set("tag", activeTags.join(","));
  if(onlyPicks) p.set("pick", "1");
  if(hidePaid) p.set("free", "1");
  if(savedView) p.set("saved", "1");
  if(listKeys) p.set("list", listKeys.join(","));
  if(cmpKeys.length) p.set("cmp", cmpKeys.join(","));
  if(activeSrc) p.set("src", activeSrc);
  if(single) p.set("e", single);
  if(recent) p.set("new", "1");
  if(sortBy !== "cat") p.set("sort", sortBy);
  if(lang !== "en") p.set("lang", lang);
  if(pagedView() && pageParam()) p.set("p", pageParam());
  return p.toString();
}

/* Ilk cizimden sonra: adreste uygulamanin kullanmadigi bir sey kaldiysa
   (?e=yok, ?cat=zzz, ?p=999, ?cmp=,,,a, ?tag=<script>, bilinmeyen anahtar)
   sessizce giris sayfasi gosterilip adres oldugu gibi birakiliyordu. Simdi
   kisa bir not ve adres, ekranda gorunenin adresine cevriliyor. Varsayilan
   degerler (p=1, sort=cat, lang=en) ve izleme anahtarlari not gerektirmiyor. */
var URL_DEFAULT = {p: "1", sort: "cat", lang: "en"};
/* Kayit anahtari tasiyan parametrelerde eski anahtarin bugunku hali: adresi
   degismis bir kaydin baglantisi anlasildi, yalnizca duzeltiliyor. */
function liveParam(k, v){
  if(k === "e") return (byPerma(v) || {})._k;
  if(k !== "cmp" && k !== "list") return v;
  return v.split(",").map(liveKey).filter(function(x, i, all){ return all.indexOf(x) === i }).join(",");
}
function checkURL(){
  var have = new URLSearchParams(location.search), want = new URLSearchParams(urlQuery());
  var bad = false, dirty = false;
  have.forEach(function(v, k){
    var w = want.get(k);
    if(/^(utm_[a-z]+|fbclid|gclid)$/.test(k)){ dirty = true; return }
    if(w === null){
      /* Bos deger (?q=, ?tag=, ?sort=) ve sayfasiz gorunumdeki p not gerektirmiyor. */
      if(URL_DEFAULT[k] === v || !v.trim() || (k === "p" && !pagedView()) ||
         (k === "f" && activeCat && CATFIELD[activeCat] === v)) dirty = true;
      else bad = true;
    } else if(w !== v){
      /* Bos ?lang= kayitli dile iniyor: o da not gerektirmiyor. */
      if(!v.trim() || w === v.trim() || w === liveParam(k, v)) dirty = true; else bad = true;
    }
  });
  if(!bad && !dirty) return;
  writeURL(false);
  if(!bad) return;
  var L = T[lang], n = document.createElement("p");
  n.className = "urlnote"; n.setAttribute("role", "status");
  n.textContent = L.badURL;
  $("#list").insertBefore(n, $("#list").firstChild);
  say(L.badURL);
}

/* ------------------------------------------------------------ filter & sort */
function keep(d){ return matches(d, false) }

/* Sorgu her cizimde bir kez ayristiriliyor, kayit basina degil. */
var parsedFor = null, parsedQ = [];
function qParsed(){
  if(parsedFor !== q){ parsedFor = q; parsedQ = Search.parse(q) }
  return parsedQ;
}
/* Sorgu disindaki suzgecler; "Bunu mu demek istedin?" sayimi da bunu kullaniyor. */
function passes(d, ignoreCat){
  if(onlyPicks && !d.pick) return false;
  if(hidePaid && (d.tags||[]).some(function(t){ return t === "ücretli" || t === "freemium" })) return false;
  if(savedView && !isSaved(d._k)) return false;
  if(listKeys && listKeys.indexOf(d._k) < 0) return false;
  if(activeSrc && d.src !== activeSrc) return false;
  /* Bir alanin icindeki arama ve suzgec o alanda kaliyor (?cat= gibi); yan sutun
     da o alani gosteriyor. Butun dizine cikis: wideHTML. */
  if(!ignoreCat && (activeCat ? d.cat !== activeCat : activeField && CATFIELD[d.cat] !== activeField)) return false;
  for(var i=0;i<activeTags.length;i++){
    if((d.tags||[]).indexOf(activeTags[i]) < 0) return false;
  }
  return true;
}
function matches(d, ignoreCat){
  return passes(d, ignoreCat) && (!q || Search.match(d, qParsed()));
}

/* Alakaya gore siralama search.js'te (Search.rank): ad en agir, sonra etiket,
   sonra alan adi, en hafifi aciklama; esanlamlidan gelen eslesme 3/4. */
function sorted(rows){
  var r = rows.slice();
  if(sortBy === "az")  r.sort(function(a,b){ return Search.cmp(a.name, b.name) });
  else if(sortBy === "new") r.sort(function(a,b){ return b.added - a.added || Search.cmp(a.name, b.name) });
  else if(q) r = Search.rank(r, qParsed());
  return r;
}

