/* Arama motoru: katlama, kelime dizini, Turkce ek budama, esanlamlilar,
   "Bunu mu demek istedin?" onerisi ve alan/baslik kisayollari. Saf
   fonksiyonlar; DOM'a da window'a da dokunmuyor. app.js Search.* uzerinden
   kullaniyor, test_search.js dosyayi dogrudan yukleyip gercek veriyle
   olcuyor. Tasarim: docs/superpowers/specs/2026-09-27-search-quality-design.md */
"use strict";
var Search = (function(){

  /* toLowerCase() turns "İ" (Turkish dotted capital I) into "i" plus a
     combining dot (U+0307), not plain "i" -- so it has to be flattened
     before toLowerCase runs, or that invisible mark survives and breaks
     every substring match against it (e.g. "istanbul" no longer finds
     a record titled "İstanbul"). Every replacement is one character for one
     character: hl() in app.js lines folded and original text up by index.
     One pass over a lookup table rather than nine replace() calls. */
  var FOLD = {"ı":"i", "ş":"s", "ğ":"g", "ü":"u", "ö":"o", "ç":"c", "â":"a", "î":"i", "û":"u",
              "á":"a", "à":"a", "ä":"a", "ã":"a", "å":"a", "é":"e", "è":"e", "ê":"e", "ë":"e",
              "í":"i", "ì":"i", "ï":"i", "ó":"o", "ò":"o", "ô":"o", "õ":"o", "ú":"u", "ù":"u",
              "ñ":"n", "ý":"y", "ÿ":"y"};
  function fold(s){
    return String(s).replace(/İ/g,"i").toLowerCase().replace(/[ışğüöçâîûáàäãåéèêëíìïóòôõúùñýÿ]/g, function(c){ return FOLD[c] });
  }
  /* new URL() 1888 kez sayfa acilisinin en pahali parcasiydi; butun
     kayitlarda ayni sonucu veren bir duzenli ifade. */
  var HOST = /^[a-z][a-z0-9+.-]*:\/\/(?:[^\/?#@]*@)?(\[[^\]\/?#]*\]|[^\/?#:\[\]]+)/i;
  function host(u){ var m = HOST.exec(String(u)); return m ? m[1].toLowerCase().replace(/^www\./, "") : "" }

  /* Kelime ayiricilari: bosluk, ASCII noktalama, Latin-1 noktalama/simgeler,
     genel noktalama, oklar, cizgi/sekil/dingbat bloklari, CJK ve tam
     genislik noktalama. Harf mi diye sormak yerine ayirici mi diye soruyor:
     \p{L} sinifli bolme 1888 kayitta 8 kat yavasti. Dizin, sorgu ve hl()
     ayni tanimi kullaniyor; tutarlilik tanimin kendisinden daha onemli. */
  /* Bloklarin icindeki harf ve rakamlar (ª µ º, ² ³ ¹ ¼ ½ ¾, daire ici
     rakamlar, 々 〆 〇 ...) araliklardan disarida; test_search.js bu bloklarda
     \p{L}\p{N} olan hicbir karakterin ayirici sayilmadigini denetliyor. */
  var SEPS = "\\s!-\\/:-@\\[-`{-~" +
             "\\u00a0-\\u00a9\\u00ab-\\u00b1\\u00b4\\u00b6-\\u00b8\\u00bb\\u00bf\\u00d7\\u00f7" +
             "\\u2000-\\u206f\\u2190-\\u21ff\\u2500-\\u2775\\u2794-\\u27bf" +
             "\\u3000-\\u3004\\u3008-\\u3020\\u302a-\\u3030\\u3036-\\u3037\\u303d-\\u303f" +
             "\\ufe30-\\ufe4f\\uff00-\\uff0f";
  var SPLIT = new RegExp("[" + SEPS + "]+"), SEP = new RegExp("^[" + SEPS + "]$");
  function words(s){ return String(s).split(SPLIT).filter(Boolean) }
  function isSep(c){ return SEP.test(c) }
  /* C#, C++, F#, .NET: noktalama ayirici oldugu icin "C#" ile "C++" ayni "c"
     aramasina dusuyordu. Bu kisa liste bolmeden once tek bir kelimeye
     cevriliyor: sorguda ve kaydin adinda yerine, kaydin metninde ek olarak
     (alan adina ve baslik adina degil: "example.net" .NET demek degil). */
  var TECH = {"c++": "cplusplus", "c#": "csharp", "f#": "fsharp", ".net": "dotnet"};
  var TECHRE = /(^|[^a-z0-9])(asp|vb)?(c\+\+|[cf]#|\.net)(?![a-z+#])/g;
  var RAW = Object.create(null);   /* duz {}: "constructor" sorgusu Object'i buluyordu */
  Object.keys(TECH).forEach(function(k){ RAW[TECH[k]] = k });
  function tech(f){
    return f.replace(TECHRE, function(m, pre, lead, t){
      if(lead && t !== ".net") return m;
      return pre + (lead ? lead + " " : "") + TECH[t];
    }).replace(/(cplusplus|csharp|fsharp|dotnet)(?=\d)/g, "$1 ");   /* C++11 */
  }
  /* Unlu dusmesi: kayit -> kaydi, metin -> metni, resim -> resmini. Ek almis
     bicimler kokun kendisi olarak da dizine giriyor; "kaydirma" ve "resmi"
     (resmi belgeler) ayri kelimeler, disarida. */
  var DROP = [[/^kayd(?:a|i(?:[mn][a-z]*)?)$/, "kayit"], [/^metn(?:e|i(?:[mn][a-z]*)?)$/, "metin"],
              [/^resm(?:e|i[mn][a-z]*)$/, "resim"],
              [/^kitab(?:a|i(?:[mn][a-z]*)?)$/, "kitap"], [/^hesab(?:a|i(?:[mn][a-z]*)?)$/, "hesap"],
              [/^cevab(?:a|i(?:[mn][a-z]*)?)$/, "cevap"]];
  /* Unsuz yumusamasi: grafik -> grafigi, sozluk -> sozlugunu. Kayitta "ğ"ye
     bakiyor (soften); sorguda harfler katlanmis oldugu icin k'li bicim
     dizinde varsa sayiliyor ("image" ile "imak" karismasin). */
  var SOFT = /^([a-z]{2,}[aeiou])g(?:[ae]|[iu](?:[mn][a-z]*|yl[ae])?)$/;
  function root(w){
    for(var i=0;i<DROP.length;i++) if(DROP[i][0].test(w)) return DROP[i][1];
    var m = SOFT.exec(w);
    return m && joined(m[1] + "k") ? m[1] + "k" : "";
  }
  function roots(f){ return (f.match(/(?:kayd|metn|resm|kitab|hesab|cevab)[a-z]+/g) || []).map(root).join(" ") }
  /* Eki bulup basa dogru yuruyor: butun kelimeleri tarayan bir ifade
     dizin kurulumunu ucte bir uzatiyordu. */
  var SOFTG = /ğ(?:[ae]|[ıiuü](?:[mn][a-zçğıöşü]*|yl[ae])?)(?![a-zçğıöşü])/gi, LETTER = /[a-z]/;
  function soften(raw, f){
    var out = [], m;
    SOFTG.lastIndex = 0;
    while((m = SOFTG.exec(raw))){
      var i = m.index;
      while(i > 0 && LETTER.test(f[i-1])) i--;
      if(m.index - i > 2 && /[aeiou]/.test(f[m.index-1])) out.push(f.slice(i, m.index) + "k");
    }
    return out.join(" ");
  }
  /* Dizine giren ek kelimeler; f katlanmis ad, etiket ve aciklama. */
  function extras(f){
    var out = [], m;
    if(/[#+]|\.net/.test(f)) while((m = TECHRE.exec(f))){
      if(m[2] && m[3] !== ".net") continue;
      /* ".NET8" metinde tek kelime ("net8"); sorgu "dotnet 8" ariyor. */
      out.push(TECH[m[3]], (/^\d+/.exec(f.slice(TECHRE.lastIndex)) || [""])[0]);
    }
    if(f.indexOf("node.js") >= 0) out.push("nodejs");
    return out.concat(roots(f)).filter(Boolean).join(" ");
  }
  /* Kesme isaretinden sonraki Turkce hal eki: "python'da" -> "python". */
  var CASE = /([a-z0-9])['\u2019](?:[yn]?[iuae]n?|n[iu]n|[dt][ae]n?|[dt][ae]ki|y?l[ae])(?![a-z0-9])/g;
  /* macOS'tan yapistirilan metin "ş"yi s + isaret (NFD) olarak getiriyor;
     U+0307, "İ".toLowerCase()'in biraktigi nokta. Kayitlar hep NFC. */
  function nfc(q){ return String(q || "").normalize("NFC").replace(/\u0307/g, "") }
  function qwords(q){ return words(tech(fold(nfc(q))).replace(CASE, "$1")) }
  /* Yapistirilan adres: alan adi araniyor, tam o adresteki kayit one cikiyor. */
  var URLQ = /^(?:https?:\/\/|www\.|(?:[a-z0-9-]+\.)+[a-z]{2,}\/)\S*$/i;
  function urlKey(u){ return String(u).toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").replace(/[?#].*$/, "").replace(/\/+$/, "") }
  function urlArgs(u){ return (/\?[^#]*/.exec(u) || [""])[0] }

  /* " a b c ": tekil kelimeler, iki yaninda bosluk. " "+w+" " tam kelime,
     " "+w kelime basi sinamasi oluyor; ikisi de duz indexOf. */
  /* Set: kayit basina bir Object.create(null) sozlugu kurmaktan 3 kat hizli. */
  function wordStr(list){ return " " + Array.from(new Set(list)).join(" ") + " " }

  /* Sorgudaki cekim ekini kirpiyor: "haritalar" -> "harita". En fazla bir ek,
     en az 5 harflik terimde ve geriye en az 3 harf kalacaksa. Kok yalnizca
     kelime basi aramasinda kullaniliyor; terimin kendisi yine alt dizge
     olarak araniyor, yani kirpmak bugun bulunan hicbir sonucu kaybettirmiyor. */
  var SUFFIXES = ["lerinden","larindan","lerinde","larinda","lerini","larini","lerine","larina",
                  "lerin","larin","leri","lari","lere","lara","ler","lar","sini","si","su","yi","yu"];
  /* Bulunma ve ayrilma eki ("veritabaninda"): Ingilizce kelimeleri
     ("linda") kirpmasin diye geriye en az 5 harf kalmali. */
  var LOCATIVE = /^(.{5,}?)(?:s?[iu]n[dt][ae]n?|l[ae]r[dt][ae]n?)$/;
  function stem(t){
    if(t.length < 5) return t;
    for(var i=0;i<SUFFIXES.length;i++){
      var x = SUFFIXES[i];
      if(t.length - x.length < 3 || t.slice(-x.length) !== x) continue;
      /* -si unluden sonra gelir; "dersi", "kursu"nun s'si koke ait. */
      return t.slice(0, x[0] === "s" && !/[aeiou]/.test(t[t.length - x.length - 1]) ? 1 - x.length : -x.length);
    }
    /* Dongudeki cogul bicimlerden ("haritalarinda") sonra: once bakilinca
       "-inda"yi kesip "-lar"i kokte birakiyordu. */
    var loc = LOCATIVE.exec(t);
    if(loc) return loc[1];
    if(/s$/.test(t) && !/(ss|us|is)$/.test(t)) return t.slice(0, -1);
    return t;
  }

  /* Optimal string alignment: Levenshtein, yan yana iki harfin yer
     degistirmesi de 1 ("pyhton" -> "python"). max verilirse bir satirin en
     kucugu max'i astiginda max+1 ile erken cikiyor: sonraki satirlar ondan
     asagi inemez. Uc satir dizisi cagrilar arasinda yeniden kullaniliyor;
     oneri binlerce sozluk kelimesiyle karsilastirdigi icin bu fark ediyor. */
  var ROW_A = [], ROW_B = [], ROW_C = [];
  function osa(a, b, max){
    var la = a.length, lb = b.length, i, j;
    if(max === undefined) max = Infinity;
    if(Math.abs(la - lb) > max) return max + 1;
    var p2 = ROW_C, p1 = ROW_B, cur = ROW_A, t;
    for(j=0;j<=lb;j++) p1[j] = j;
    for(i=1;i<=la;i++){
      var low = cur[0] = i;
      for(j=1;j<=lb;j++){
        var v = Math.min(p1[j] + 1, cur[j-1] + 1, p1[j-1] + (a[i-1] === b[j-1] ? 0 : 1));
        if(i > 1 && j > 1 && a[i-1] === b[j-2] && a[i-2] === b[j-1]) v = Math.min(v, p2[j-2] + 1);
        cur[j] = v;
        if(v < low) low = v;
      }
      if(low > max) return max + 1;
      t = p2; p2 = p1; p1 = cur; cur = t;
    }
    return p1[lb];
  }

  var CATL, AREA, TAGL, SHORT, SYN, SYNG, VOC, RECS, VW, VTXT, VOFF, POST, SETS, SETN;
  /* Parca parca kurulum: WP/WI yarim kelime dizini ve imleci, WJ ad/etiket
     kelimeleri imleci, VN/VD/VI yarim oneri sozlugu ve imleci. */
  var WP = null, WI = 0, WJ = 0, VN = null, VD = null, VI = 0;

  function label(s){ return words(tech(fold(nfc(s)))).join(" ") }
  function shortLbl(s){ return String(s || "").replace(/^\S{1,3} · /, "") }
  function tagText(d){
    return (d.tags || []).map(function(t){ var l = TAGL[t]; return l ? t+" "+l[0]+" "+l[1] : t }).join(" ");
  }

  /* Bir kaydin arama alanlari. extra: yuklenmis dil dosyalarindaki aciklamalar.
     Sayfa acilisinda yalnizca alan adi (ekranda gosteriliyor); katlanmis
     metin (prep), kelime dizini, ad/etiket kelimeleri ve oneri sozlugu
     warm() ile bos zamanda parca parca, ya da ilk aramada bir kerede. */
  function index(d, extra){
    d._h = host(d.url);
    if(extra !== undefined) d._xt = extra;
    d._s = d._n = d._wn = d._wt = null;
    VW = null; WP = null; WI = 0; WJ = 0; VOC = null; VN = null; VI = 0;
  }
  function prep(d){
    if(d._s !== null && d._s !== undefined) return;
    var c = CATL[d.cat] || {}, a = AREA[d.cat] || {};
    var raw = [d.name, tagText(d), d._xt].filter(Boolean).join(" ");
    var own = fold(raw), ex = (extras(own) + " " + soften(raw, own)).trim();
    d._n = tech(fold(d.name));
    d._s = own + " " + fold([d._h, c.tr, c.en, a.tr, a.en].filter(Boolean).join(" ")) + (ex ? " " + ex : "");
  }
  function wn(d){ prep(d); return d._wn || (d._wn = wordStr(words(d._n + " " + soften(d.name, fold(d.name)) + " " + roots(d._n)))) }
  function wt(d){
    if(d._wt === null || d._wt === undefined){ d._t = fold(tagText(d)); d._wt = wordStr(words(d._t)) }
    return d._wt;
  }

  function init(o){
    CATL = Object.create(null); AREA = Object.create(null); TAGL = o.tagLabels || {};
    SHORT = []; SYN = []; VOC = null; VW = null;
    (o.cats || []).forEach(function(c){ CATL[c[0]] = {tr: c[1], en: c[2]} });
    (o.groups || []).forEach(function(g){
      (g.cats || []).forEach(function(k){ AREA[k] = {tr: g.tr, en: g.en} });
      SHORT.push({kind: "f", key: g.key, labels: [label(g.tr), label(g.en)]});
    });
    (o.cats || []).forEach(function(c){
      SHORT.push({kind: "c", key: c[0],
                  labels: [label(c[1]), label(c[2]), label(shortLbl(c[1])), label(shortLbl(c[2]))]});
    });
    SYNG = (o.synonyms || []).map(function(g){
      return g.map(function(p){ return words(tech(fold(p))) }).filter(function(w){ return w.length });
    });
    SYNG.forEach(function(g, gi){ g.forEach(function(w){ SYN.push({w: w, g: gi}) }) });
    SYN.sort(function(a, b){ return b.w.length - a.w.length });
    RECS = o.records || [];
    RECS.forEach(function(d, i){ d._x = i; index(d) });
  }

  /* Kelime dizini: her kelimeden onu tasiyan kayitlara (POST) ve sirali
     kelime listesi (VW). Bir terimin eslestigi kayit kumesi sozluk uzerinden
     bir kez hesaplanip saklaniyor (SETS); kayit basina eslesme bir dizi
     okumasina iniyor. Terim yalnizca harf ve rakamdan olustugu icin bir
     kaydin metninde gecmesi, o kaydin bir kelimesinin icinde gecmesiyle ayni
     sey -- yani sonuc, metinde teker teker aramakla birebir ayni. index()
     dizini bozuyor; warm() ya da ilk arama yeniden kuruyor. */
  function stepIdx(more){
    if(VW) return true;
    if(!WP){ WP = Object.create(null); WI = 0 }
    while(WI < RECS.length){
      var i = WI++, d = RECS[i];
      prep(d);
      new Set(words(d._s)).forEach(function(w){ (WP[w] || (WP[w] = [])).push(i) });
      if(!more()) return false;
    }
    POST = WP; WP = null; SETS = Object.create(null); SETN = 0;
    VW = Object.keys(POST).sort();
    /* Kelime ici arama icin butun kelimeler tek metinde; VOFF her kelimenin
       baslangici. 20 bin kelimeyi tek tek dolasmak yerine yerel indexOf. */
    VOFF = new Array(VW.length);
    for(var k=0, at=0;k<VW.length;k++){ VOFF[k] = at; at += VW[k].length + 1 }
    VTXT = VW.join(" ");
    return true;
  }
  function always(){ return true }
  function ensure(){ if(!VW) stepIdx(always) }
  function wordAt(pos){
    var lo = 0, hi = VOFF.length - 1;
    while(lo < hi){ var m = (lo + hi + 1) >> 1; if(VOFF[m] <= pos) lo = m; else hi = m - 1 }
    return lo;
  }
  /* t'yi kelimenin basinda degil icinde tasiyan kelimeler. */
  function midWords(t, cb){
    for(var pos = VTXT.indexOf(t); pos >= 0; pos = VTXT.indexOf(t, pos + 1)){
      var wi = wordAt(pos);
      if(pos > VOFF[wi]) cb(VW[wi]);
    }
  }
  function lower(s){
    var lo = 0, hi = VW.length;
    while(lo < hi){ var m = (lo + hi) >> 1; if(VW[m] < s) lo = m + 1; else hi = m }
    return lo;
  }
  /* Terimin eslestigi kayitlar: kisa terimde tam kelime, kelime basi
     modunda kokle baslayan kelimeler, yoksa bunlara ek olarak terimi
     icinde tasiyan kelimeler. mode "s" yalnizca kelime basini istiyor, "t"
     kirpilmamis terimle baslayan kelimeleri. */
  function setFor(w, mode){
    ensure();
    var start = mode || w.start, from = mode === "t" ? w.t : w.st, key = (w.t.length <= 2 ? "w" : mode === "t" ? "t" : start ? "s" : "a") + w.t;
    var f = SETS[key];
    if(f) return f;
    f = new Uint8Array(RECS.length);
    var add = function(word){ var p = POST[word]; for(var k=0;k<p.length;k++) f[p[k]] = 1 };
    if(w.t.length <= 2){ if(POST[w.t]) add(w.t) }
    else {
      for(var i = lower(from); i < VW.length && VW[i].indexOf(from) === 0; i++) add(VW[i]);
      if(!start) midWords(w.t, add);
    }
    if(++SETN > 400){ SETS = Object.create(null); SETN = 0 }
    return (SETS[key] = f);
  }
  /* Terim hic bir kayitta geciyor mu (kume kurmadan). */
  function exists(w){
    ensure();
    if(w.t.length <= 2) return !!POST[w.t];
    var i = lower(w.st);
    if(i < VW.length && VW[i].indexOf(w.st) === 0) return true;
    return !w.start && VTXT.indexOf(w.t) >= 0;
  }

  /* stem() yalniz harflere bakiyor; kirpilan bicim dizinde yoksa duzeltiliyor:
     "servisi"nin koku "servis"; "scholar" ile "atlas" ise ek almamis, kisa
     kokleri ("scho", "atla") ilgisiz kelimeleri getiriyordu. */
  function stemIn(t){
    var st = stem(t), cut = t.slice(0, -1);
    if(st === t || joined(st)) return st;
    if(/s[iu]$/.test(t) && joined(cut)) return cut;
    return /(?:l[ae]r|s)$/.test(t) && (st.length < 5 || joined(t)) ? t : st;
  }
  /* Terim: kendisi, koku ve taramada tekrar tekrar kurulmasin diye hazir
     " kok" ve " terim " dizgileri (kayit basina bir birlestirme 1888 kez). */
  function term(t, start){
    var st = stemIn(t), w = {t: t, st: st, sp: " " + st, tp: " " + t, wh: " " + t + " "};
    if(start) w.start = true;
    if(RAW[t]) w.mk = [RAW[t], "start"];   /* hl(): ekranda "C#" yaziyor */
    return w;
  }

  /* Sorgu kelimesi qw, esanlamli ifadenin kelimesi pw ile ayni mi: birebir,
     ya da qw'nun eki kirpilmissa kok pw'nin basi ("tipleri" ~ "tipi"). */
  function sameWord(qw, pw){
    if(qw === pw || root(qw) === pw) return true;
    var st = stem(qw);
    return st !== qw && pw.indexOf(st) === 0;
  }
  function synAt(qws, i){
    for(var k=0;k<SYN.length;k++){
      var e = SYN[k], n = e.w.length, ok = i + n <= qws.length;
      for(var j=0;j<n && ok;j++) ok = sameWord(qws[i+j], e.w[j]);
      if(ok) return e;
    }
    return null;
  }

  /* Sonuc yoksa ya da bir taneyse soru kaliplari ("how to", "the best",
     "en iyi", "nasil") atilip yeniden deneniyor. Tek sonuc tam o adi tasiyan
     kayitsa ("The Async Book") sorgu zaten buldugunu buldu. */
  var STOP = {};
  ("how to the best a an for of in on with what which is are do i my and or good top " +
   "en iyi nasil icin ile ve bir nedir hangi hangisi ne " +
   "ogrenmek ogrenirim ogrenilir istiyorum yapilir kurulur").split(" ").forEach(function(w){ STOP[w] = 1 });
  function parse(q){
    var t = nfc(q).trim(), url = URLQ.test(t);
    var qws = url ? words(host(/^https?:/i.test(t) ? t : "http://" + t)) : qwords(q), p = parseWords(qws);
    if(url) p.url = [urlKey(t), urlArgs(t)];
    if(url || qws.length < 2) return p;
    var key = qws.filter(function(w){ return STOP[w] !== 1 });
    if(!key.length || key.length === qws.length) return p;
    for(var i=0, n=0, only=null;i<RECS.length;i++) if(match(RECS[i], p)){ only = RECS[i]; if(++n > 1) return p }
    if(only && words(only._n).join(" ") === qws.join(" ")) return p;
    var r = parseWords(key);
    return countAll(r) > n ? r : p;
  }
  /* Sorgu -> kavramlar. Her kavramin en az bir secenegi eslesmeli (VE);
     secenekler yazildigi hali, esanlamlilar ve bitisik okuma. */
  function parseWords(qws){
    var out = [], i = 0;
    out.q = qws.join(" ");
    while(i < qws.length){
      var e = synAt(qws, i);
      if(e){
        var n = e.w.length, typed = qws.slice(i, i + n), key = typed.join(" ");
        var alts = [{ws: typed.map(function(w){ return term(w) }), syn: false}];
        SYNG[e.g].forEach(function(m){
          if(m.join(" ") !== key) alts.push({ws: m.map(function(w){ return term(w, true) }), syn: true});
        });
        out.push({n: n, alts: alts}); i += n; continue;
      }
      if(i + 1 < qws.length && !synAt(qws, i + 1) && joined(qws[i] + qws[i+1])){
        out.push({n: 2, alts: [{ws: [term(qws[i]), term(qws[i+1])], syn: false},
                               {ws: [term(qws[i] + qws[i+1])], syn: false}]});
        i += 2; continue;
      }
      var rt = root(qws[i]), one = term(rt || qws[i]);
      if(rt) one.mk = [qws[i], "word"];
      out.push({n: 1, alts: [{ws: [one], syn: false}]});
      i++;
    }
    return out;
  }

  function joined(w){ ensure(); return !!POST[w] }
  function hit(d, w){ return setFor(w)[d._x] === 1 }
  function altHit(d, a){
    for(var i=0;i<a.ws.length;i++) if(!hit(d, a.ws[i])) return false;
    return true;
  }
  function match(d, p){
    if(!p.length) return false;          /* "???": harf/rakam yok, hicbir sey eslesmiyor */
    for(var i=0;i<p.length;i++){
      var ok = false;
      for(var j=0;j<p[i].alts.length && !ok;j++) ok = altHit(d, p[i].alts[j]);
      if(!ok) return false;
    }
    return true;
  }

  /* Tek kelimenin puani: ad, etiket, alan adi, gerisi (spec, bolum 3). */
  function wscore(d, w){
    var t = w.t, sp = w.sp, v = 0, nw = wn(d), tw = wt(d), tt = d._t;   /* wn() prep ediyor */
    if(t.length <= 2){
      var whole = w.wh;
      if(d._n === t) v = 60;
      else if(nw.indexOf(whole) === 0) v = 34;
      else if(nw.indexOf(whole) > 0) v = 24;
      if(tw.indexOf(whole) >= 0) v += 9;
      if(!v && setFor(w)[d._x]) v = 4;
      return v;
    }
    /* Tam kelime ya da Ingilizce cogulu, kelime basindan once: "java"
       JavaScript'ten once Java. Esanlamlida degil: "kitap" icin "Book" ile
       "Books" bir. */
    var at = w.start ? -1 : nw.indexOf(w.wh);
    if(at < 0 && !w.start) at = nw.indexOf(w.tp + "s ");
    if(d._n === t) v = 60;
    else if(at >= 0) v = at ? 35 : 40;
    else if(d._n.indexOf(t) === 0) v = 34;
    else if(nw.indexOf(w.tp) >= 0) v = 24;
    else if(nw.indexOf(sp) >= 0) v = 22;
    else if(!w.start && d._n.indexOf(t) > 0) v = 12;
    if((!w.start && tt.indexOf(t) >= 0) || tw.indexOf(sp) >= 0) v += 9;
    if(!w.start && d._h.indexOf(t) >= 0) v += 6;
    if(!v) v = setFor(w, "t")[d._x] ? 5 : setFor(w, "s")[d._x] ? 4 : (setFor(w)[d._x] ? 2 : 0);
    return v;
  }
  /* Kavram basina en iyi eslesen secenek. Esanlamlidan gelen eslesme 3/4;
     birden cok kelimeli secenek, kavramin kapladigi sorgu kelimesi sayisina
     olcekleniyor ki iki kelimelik bir esanlamli tek kelimeyi ezmesin. */
  function score(d, p){
    var s = 0;
    for(var i=0;i<p.length;i++){
      var c = p[i], best = 0;
      for(var j=0;j<c.alts.length;j++){
        var a = c.alts[j], v = 0;
        if(!altHit(d, a)) continue;
        for(var k=0;k<a.ws.length;k++) v += wscore(d, a.ws[k]);
        v = v * c.n / a.ws.length;
        if(a.syn) v = v * 3 / 4;
        if(v > best) best = v;
      }
      s += best;
    }
    /* Birden cok kelime: tam o ad ("Public APIs"), sonra metinde yan yana
       gecmesi. "veri yapıları", "veri" ile "yapıyor"un ayri ayri gectigi
       kayitlarin altinda kaliyordu. */
    if(p.q && p.q.indexOf(" ") > 0){
      if(words(d._n).join(" ") === p.q) s += 40;
      else if((" " + d._s).indexOf(" " + p.q) >= 0) s += 20;
    }
    if(p.url && urlKey(d.url) === p.url[0]) s += urlArgs(d.url) === p.url[1] ? 150 : 100;
    /* Baslangic noktalari esit puanda one geciyor: ayni isi goren iki kayittan
       hangisine once bakilacagi zaten isaretlenmis durumda. */
    if(d.pick) s += 3;
    return s;
  }
  /* localeCompare(b, "tr") her cagrida yeni bir Collator kuruyor: 274
     kayitlik bir siralamada 31 ms'ye karsi 1 ms. Tek Collator, ayni sira. */
  var TRC = typeof Intl !== "undefined" ? new Intl.Collator("tr") : null;
  function cmp(a, b){ return TRC ? TRC.compare(a, b) : String(a).localeCompare(b, "tr") }
  function rank(rows, p){
    rows.forEach(function(d){ d._p = score(d, p) });
    return rows.slice().sort(function(a, b){ return b._p - a._p || cmp(a.name, b.name) });
  }

  /* hl() icin vurgulanacak parcalar, uzundan kisaya. Esanlamlilar yok. */
  function marks(p){
    var out = [], seen = Object.create(null);
    function add(s, how){ if(!seen[how + s]){ seen[how + s] = 1; out.push({s: s, how: how}) } }
    p.forEach(function(c){ c.alts.forEach(function(a){
      if(a.syn) return;
      a.ws.forEach(function(w){
        if(w.mk) add(w.mk[0], w.mk[1]);
        if(w.t === "dotnet"){ add("asp.net", "start"); add("vb.net", "start") }
        if(w.t.length <= 2){ add(w.t, "word"); return }
        add(w.t, "any");
        if(w.st !== w.t) add(w.st, "start");
      });
    }) });
    return out.sort(function(a, b){ return b.s.length - a.s.length });
  }

  /* Oneri sozlugu: adlar, etiketler, alan ve baslik adlari; kelime basina
     gectigi kayit sayisi ve ekranda gosterilecek hali (Turkce harfleriyle).
     Uzunluga gore kovalarda: bir yazim hatasi yalnizca +-2 harflik kovalara
     bakiyor. */
  function stepVoc(more){
    if(VOC) return true;
    if(!VN){ VN = Object.create(null); VD = Object.create(null); VI = 0 }
    while(VI < RECS.length){
      var d = RECS[VI++], c = CATL[d.cat] || {}, a = AREA[d.cat] || {}, seen = new Set();
      var raw = [d.name, tagText(d), c.tr, c.en, a.tr, a.en].filter(Boolean).join(" ");
      /* fold uzunlugu ve ayiricilari korudugu icin iki bolme ayni hizada. */
      var ows = words(raw), fws = words(fold(raw));
      if(ows.length !== fws.length) fws = ows.map(fold);
      for(var k=0;k<ows.length;k++){
        var w = fws[k];
        if(w.length < 3 || seen.has(w)) continue;
        seen.add(w);
        VN[w] = (VN[w] || 0) + 1;
        if(!VD[w]) VD[w] = ows[k].replace(/İ/g, "i").toLowerCase();
      }
      if(!more()) return false;
    }
    VOC = [];
    Object.keys(VN).forEach(function(w){
      (VOC[w.length] = VOC[w.length] || []).push({w: w, n: VN[w], d: VD[w], m: mask(w)});
    });
    VN = VD = null;
    return true;
  }
  function buildVoc(){ stepVoc(always) }
  /* Kelimede gecen harflerin kumesi, 32 bitte. Tek bir duzenleme kumede en
     fazla iki harfi degistirebiliyor, yani iki kelimenin kume farki 2*max'i
     asiyorsa aralarindaki uzaklik max'i asiyor: osa'ya gerek kalmadan eleniyor.
     Carpisan harfler (ayni bit) yalnizca eleyiciyi gevsetiyor, yanlis
     sonuc uretmiyor. */
  function mask(w){
    var m = 0;
    for(var i=0;i<w.length;i++) m |= 1 << (w.charCodeAt(i) % 32);
    return m;
  }
  function bits(x){
    var c = 0;
    while(x){ x &= x - 1; c++ }
    return c;
  }
  function nearest(t){
    if(t.length < 4) return null;
    var max = t.length <= 7 ? 1 : 2, best = null, mt = mask(t);
    if(!VOC) buildVoc();
    for(var len = t.length - max; len <= t.length + max; len++){
      var bucket = VOC[len] || [];
      for(var i=0;i<bucket.length;i++){
        var v = bucket[i];
        if(v.w === t || bits(mt ^ v.m) > 2 * max) continue;
        var dd = osa(t, v.w, max);
        if(dd > max) continue;
        if(!best || dd < best.dd || (dd === best.dd && (v.n > best.n || (v.n === best.n && v.w < best.w))))
          best = {dd: dd, n: v.n, w: v.w, d: v.d};
      }
    }
    return best ? best.d : null;
  }
  /* Bitisik yazilmis iki kelime: "yapayzeka" -> "yapay zeka". Ikisi de
     sozlukte olmali; birden cok bolme varsa en sik gecen cift. */
  function voc(w){
    if(!VOC) buildVoc();
    return (VOC[w.length] || []).find(function(v){ return v.w === w });
  }
  function split(t){
    var best = null;
    for(var i=3;i<=t.length-3;i++){
      if(!joined(t.slice(0, i)) || !joined(t.slice(i))) continue;
      var a = voc(t.slice(0, i)), b = voc(t.slice(i));
      if(a && b && (!best || Math.min(a.n, b.n) > best.n)) best = {n: Math.min(a.n, b.n), d: a.d + " " + b.d};
    }
    return best && best.d;
  }
  function countAll(s){
    var p = typeof s === "string" ? parse(s) : s, n = 0;
    for(var i=0;i<RECS.length;i++) if(match(RECS[i], p)) n++;
    return n;
  }
  /* Tek bir sorgu kelimesi tek basina bir sey buluyor mu -- kayit kayit
     taramadan: esanlamli grubun uyesi mi, yoksa dizinde geciyor mu. */
  function known(w){ return !!synAt([w], 0) || exists(term(w)) }
  /* "Bunu mu demek istedin?": sonuc 3'ten azsa, tek basina hicbir sey
     bulmayan her kelimeyi en yakin sozluk kelimesiyle degistir; duzeltilmis
     sorgu daha cok sonuc veriyorsa onu dondur. count: app.js'in suzgecleriyle
     sayan fonksiyon (verilmezse butun kayitlar); base: sorgunun zaten bilinen
     sonuc sayisi (verilmezse sayiliyor). */
  function suggest(q, count, base){
    count = count || countAll;
    var typed = nfc(q).trim().split(/\s+/).filter(Boolean);
    if(!typed.length) return null;
    if(base === undefined) base = count(q);
    if(base >= 3) return null;
    var changed = false;
    var out = typed.map(function(ow){
      var fw = words(fold(ow));
      var kn = fw.length === 1 && known(fw[0]);
      /* Yalniz bir alan adinda gecen bitisik kelime ("stackoverflow") de
         bolunebilir; ad ve etiketlerdekiler oldugu gibi kaliyor. */
      if(fw.length !== 1 || (kn && voc(fw[0]))) return ow;
      var fix = split(fw[0]) || (kn ? null : nearest(fw[0]));
      if(fix === null) return ow;
      changed = true;
      return fix;
    });
    if(!changed) return null;
    var s = out.join(" ");
    return count(s) > base ? s : null;
  }

  /* Sorgu bir alanin ya da basligin adiysa (ya da en az 4 harfle basiysa)
     oraya giden en fazla uc kisayol; once alanlar. */
  function shortcuts(q){
    var f = label(q), out = [];
    if(!f) return out;
    for(var i=0;i<SHORT.length && out.length < 3;i++){
      var s = SHORT[i];
      for(var j=0;j<s.labels.length;j++){
        var l = s.labels[j];
        if(l && (l === f || (f.length >= 4 && l.indexOf(f) === 0) || (RAW[f] && (" "+l+" ").indexOf(" "+f+" ") >= 0))){ out.push({kind: s.kind, key: s.key}); break }
      }
    }
    return out;
  }

  /* Bos zamanda cagrilsin diye: kelime dizini ve oneri sozlugu simdiden
     kurulsun, ilk tus vurusu ya da ilk oneri beklemesin. */
  /* Bos zamanda parca parca: deadline, requestIdleCallback'in verdigi
     nesne (timeRemaining, didTimeout). Is bitince true, kalirsa false; app.js
     false donunce bir sonraki bos ani istiyor. Zaman asimiyla cagrildiysa
     (sayfa hic bosa cikmadiysa) 8 ms'lik bir dilim. deadline yoksa hepsi. */
  function warm(deadline){
    var end = deadline && deadline.didTimeout ? Date.now() + 8 : 0;
    var more = !deadline ? always : end ? function(){ return Date.now() < end }
                                        : function(){ return deadline.timeRemaining() > 1 };
    if(!stepIdx(more)) return false;
    while(WJ < RECS.length){ wn(RECS[WJ]); wt(RECS[WJ]); WJ++; if(!more()) return false }
    return stepVoc(more);
  }

  init({});
  /* Kutuya yapistirilan 7000 karakter her cizimde yeniden taraniyordu
     (824 ms). Yarim kalan bir vekil cift (emoji) atiliyor. */
  var Q_MAX = 200;
  function clip(q){ q = String(q); return q.length > Q_MAX ? q.slice(0, Q_MAX).replace(/[\ud800-\udbff]$/, "") : q }

  return {clip: clip, fold: fold, host: host, words: words, isSep: isSep, stem: stem, osa: osa, cmp: cmp, term: term, init: init, index: index,
          parse: parse, match: match, score: score, rank: rank, marks: marks,
          suggest: suggest, shortcuts: shortcuts, warm: warm};
})();
