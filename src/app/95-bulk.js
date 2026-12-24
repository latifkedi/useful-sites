/* ------------------------------------------------------------ toplu dosya */
function showBulk(items){
  var L = T[lang], seen = {}, fresh = [], dup = 0;
  items.forEach(function(x){
    var k = clean(nkey(x.url));
    if(!k || seen[k]) return;
    seen[k] = 1;
    if(known(x.url)) dup++; else fresh.push(x);
  });
  bulkNew  = fresh;
  bulkStat = { read: items.length, dup: dup };

  $("#s-res").hidden = false;
  $("#s-stat").innerHTML = L.stat("<b>"+items.length+"</b>",
                                  "<b>"+dup+"</b>", "<b>"+fresh.length+"</b>");
  $("#s-plist").innerHTML = fresh.length
    ? fresh.slice(0, 300).map(function(x){
        return "<div>" + esc(x.name || host(x.url) || x.url) +
               "<span>" + esc(x.url) + "</span></div>";
      }).join("")
    : '<div style="color:var(--dim);padding:12px 0">' + esc(L.noneNew) + "</div>";
  paintFoot();
}

function takeFile(file){
  if(!file) return;
  var r = new FileReader(), ansi = false;
  var bad = function(){
    $("#s-res").hidden = false;
    $("#s-stat").textContent = T[lang].badFile;
    $("#s-plist").innerHTML = "";
    bulkNew = []; bulkStat = null; paintFoot();
  };
  r.onerror = bad;   /* a dropped folder, a file that has gone */
  r.onload = function(){
    var txt = String(r.result || ""), items = [];
    /* Turkish Excel saves a plain "CSV" in Windows-1254, not UTF-8. */
    if(!ansi && /\.csv$/i.test(file.name) && txt.indexOf("\ufffd") >= 0){
      ansi = true; r.readAsText(file, "windows-1254"); return;
    }
    try{
      if(/\.json$/i.test(file.name))     items = parseJS(txt);
      else if(/\.csv$/i.test(file.name)) items = parseCSV(txt);
      else                               items = parseBM(txt);
    }catch(e){ items = [] }
    /* The extension can lie. If nothing came out, try the other parsers. */
    if(!items.length){
      try{ items = parseBM(txt) }catch(e){}
      if(!items.length){ try{ items = parseJS(txt) }catch(e){} }
      if(!items.length){ try{ items = parseCSV(txt) }catch(e){} }
    }
    if(!items.length){ bad(); return }
    showBulk(items);
  };
  r.readAsText(file, "utf-8");
}

