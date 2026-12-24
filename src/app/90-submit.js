/* ------------------------------------------------------------ submissions
   There is no backend and there will not be one. What gets submitted goes
   straight into a GitHub issue; the directory's data only changes when
   build.py runs and someone pushes. Nothing here can reach the site on its
   own -- a person reads it first.

   Files are parsed in the browser too. A bookmark export can hold personal
   things; none of it is uploaded anywhere, and there is nowhere to upload
   it to. */

var dlg = $("#sub"), subTab = "one", bulkNew = [], bulkStat = null;

var nkey = ukey;   /* ayni kimlik: sema, www ve sondaki / atilmis adres */
/* "Duzelt": broken-entry.yml formunu kaydin adresiyle onceden doldurur (alan kimlikleri
   sablondaki id'ler: url, kind, detail). Sablon dosya adiyla seciliyor. */
function fixURL(d){
  var u = new URLSearchParams();
  u.set("template", "broken-entry.yml");
  u.set("title", "[fix] " + d.name);
  u.set("url", d.url);
  return REPO + "/issues/new?" + u.toString();
}
function bare(k){ return k.replace(/[?#].*$/, "").replace(/\/+$/, "") }
/* The address without what only says how the visitor arrived (the list is
   data/linkstate.py's TRACKING). The rest of the query is the page:
   youtube.com/watch?v=a and ?v=b are two links, not one. */
var TRACK = /^(utm_.*|fbclid|gclid|gclsrc|dclid|msclkid|yclid|igshid|mc_cid|mc_eid|srsltid|_ga|_gl|ref_src|ref_url)(=|$)/;
function clean(k){
  var m = /^([^?#]*)\??([^#]*)(#[\/!].+)?/.exec(k);
  var p = m[2].split("&").filter(function(x){ return x && !TRACK.test(x) }).join("&");
  return m[1].replace(/\/+$/, "") + (p ? "?" + p : "") + (m[3] || "");
}

/* Index of what is already here. Both the full and the query-stripped
   form, so the same page arriving with "?utm_source=..." is not counted
   as something new. BARE holds the stripped form of the entries whose own
   address has a query: it answers only an address that has none. */
var HAVE = dict(), BARE = dict();
Object.keys(MOVED).forEach(function(k){ HAVE[k] = KEYIDX[MOVED[k]].name });
data.forEach(function(d){
  var k = nkey(d.url);
  HAVE[clean(k)] = d.name;
  if(!BARE[bare(k)]) BARE[bare(k)] = d.name;
});
function known(u){
  var k = clean(nkey(u)), b = bare(k);
  return HAVE[k] || HAVE[b] || (k === b && BARE[b]) || null;
}

function unent(t){ var e = document.createElement("textarea"); e.innerHTML = t; return e.value }

/* Netscape bookmark export: Chrome, Firefox, Edge and Safari all emit this. */
function parseBM(txt){
  var out = [], re = /<a\s[^>]*href="([^"]*)"[^>]*>([\s\S]*?)<\/a>/gi, m;
  while((m = re.exec(txt))){
    if(!/^https?:/i.test(m[1])) continue;
    out.push({ url: unent(m[1]), name: unent(m[2].replace(/<[^>]*>/g, "")).trim() });
  }
  return out;
}

function parseJS(txt){
  var j = JSON.parse(txt);
  var arr = Array.isArray(j) ? j : (j.links || j.items || j.data || j.bookmarks || []);
  if(!Array.isArray(arr)) return [];
  return arr.map(function(x){
    if(typeof x === "string") return { url: x, name: "" };
    if(!x || typeof x !== "object") return { url: "", name: "" };
    return { url: x.url || x.href || x.link || x.uri || "",
             name: x.name || x.title || x.label || "" };
  }).filter(function(x){ return /^https?:/i.test(x.url) });
}

/* The separator comes from the header row: Turkish Excel writes ';'. */
function parseCSV(txt){
  txt = txt.replace(/^﻿/, "");
  var head = txt.split(/\r?\n/)[0] || "";
  var sep = (head.split(";").length > head.split(",").length) ? ";" : ",";
  var rows = [], row = [], cur = "", inq = false, i, c;
  for(i = 0; i < txt.length; i++){
    c = txt.charAt(i);
    if(inq){
      if(c === '"'){ if(txt.charAt(i+1) === '"'){ cur += '"'; i++ } else inq = false }
      else cur += c;
    }
    else if(c === '"' && !cur.trim()) inq = true;   /* 5" screen: a quote inside a bare cell is text */
    else if(c === sep){ row.push(cur); cur = "" }
    else if(c === "\n"){ row.push(cur); rows.push(row); row = []; cur = "" }
    else if(c !== "\r") cur += c;
  }
  row.push(cur); rows.push(row);
  rows = rows.filter(function(r){ return r.join("").trim() !== "" });
  if(!rows.length) return [];

  /* fold, not toLowerCase: "LİNK" and "BAŞLIK" have to match too. */
  var hdr = rows[0].map(function(x){ return fold(x.trim()) });
  var ui = -1, ni = -1, k;
  for(k = 0; k < hdr.length; k++){
    if(ui < 0 && /url|link|adres|address|href|baglanti/.test(hdr[k])) ui = k;
    if(ni < 0 && /name|title|isim|baslik|^adi?$/.test(hdr[k])) ni = k;
  }
  var body = rows.slice(1);
  if(ui < 0){                       /* no header row: find the URL column by looking at the values */
    body = rows;
    for(k = 0; k < rows[0].length; k++){
      if(/^\s*https?:/i.test(rows[0][k] || "")){ ui = k; break }
    }
    if(ui < 0) return [];
    ni = ui === 0 ? 1 : 0;
  }
  return body.map(function(r){
    return { url: (r[ui] || "").trim(), name: ni >= 0 ? (r[ni] || "").trim().replace(/^'(?=[=+\-@])/, "") : "" };
  }).filter(function(x){ return /^https?:/i.test(x.url) });
}

function issueURL(f){
  var u = new URLSearchParams();
  u.set("template", "new-link.yml");
  u.set("title", "[link] " + (f.name || host(f.url) || ""));
  u.set("url", f.url);
  u.set("name", f.name || "");
  u.set("cat", f.cat || "Not sure");
  u.set("what", f.what || "");
  u.set("diff", f.diff || "");
  return REPO + "/issues/new?" + u.toString();
}

function bulkURL(list){
  var body = list.map(function(x){
    return "- [ ] " + (x.name ? x.name + " — " : "") + x.url;
  }).join("\n");
  var u = new URLSearchParams();
  u.set("title", T[lang].bulkT(list.length));
  u.set("labels", "new-link");
  u.set("body", T[lang].bulkB + "\n\n" + body);
  return REPO + "/issues/new?" + u.toString();
}

function readForm(){
  return { url:  $("#f-url").value.trim(),
           name: $("#f-name").value.trim(),
           cat:  $("#f-cat").value,
           what: $("#f-what").value.trim(),
           diff: $("#f-diff").value.trim() };
}
function asText(f){
  var L = T[lang];
  return "- " + (f.name || "") + " — " + f.url + "\n" +
         "  " + L.lCat  + ": " + f.cat + "\n" +
         "  " + L.lWhat + " " + f.what + "\n" +
         "  " + L.lDiff + " " + f.diff;
}

function copy(text, btn){
  /* Asil metin dugmenin kendisinde: 1,4 sn icinde ikinci basista "Kopyalandi"
     eski metin saniliyor ve kalici oluyordu. */
  var done = function(failed){
    if(!btn.dataset.old) btn.dataset.old = btn.textContent;
    btn.textContent = failed === true ? T[lang].copyBad : T[lang].copied;
    clearTimeout(btn._t);
    btn._t = setTimeout(function(){ btn.textContent = btn.dataset.old; delete btn.dataset.old }, 1400);
  };
  var manual = function(){
    var t = document.createElement("textarea"), ok = false;
    t.value = text; t.setAttribute("readonly", "");
    t.style.cssText = "position:fixed;top:-1000px";
    /* Acik pencerenin disi "inert": secim ancak pencerenin icinde tutuyor. */
    (btn.closest("dialog") || document.body).appendChild(t); t.select();
    try{ ok = document.execCommand("copy") }catch(e){}
    t.remove(); btn.focus({preventScroll: true});
    done(!ok);
  };
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(text).then(function(){ done() }, manual);
  } else manual();
}

