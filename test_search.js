// Unit tests for search.js, plus esc()/firstSentence() from app.js.
//
//     node test_search.js
//
// search.js touches neither window nor the DOM, so it is loaded as-is. esc()
// and firstSentence() still come from the slice of app.js between the two
// markers below -- if the script's shape changes enough that they no longer
// match, this throws loudly, which is the point.
"use strict";
const fs = require("fs");
const path = require("path");

const Search = new Function(fs.readFileSync(path.join(__dirname, "search.js"), "utf8") +
  "\nreturn Search;")();

const app = fs.readFileSync(path.join(__dirname, "app.js"), "utf8");
const START = '"use strict";';
const END = "/* ------------------------------------------------------------ olaylar */";
const from = app.indexOf(START), to = app.indexOf(END);
if (from < 0 || to < 0 || to <= from) {
  throw new Error("could not locate the app script slice in app.js -- markers moved");
}
const body = app.slice(from + START.length, to);
const { esc, firstSentence } = new Function("return (function(window, localStorage, URL, Search){\n" +
  body + "\nreturn {esc, firstSentence};\n})")()({}, { getItem: () => null }, URL, Search);

let fails = 0;
function check(ok, msg) {
  console.log((ok ? "  ok   " : "  FAIL ") + msg);
  if (!ok) fails++;
}

console.log("fold");
check(Search.fold("İstanbul Şöför Çığlık Üşüdüm Ördek") === "istanbul sofor ciglik usudum ordek",
  "folds all six Turkish letters to their ASCII equivalent, lowercased");
check(Search.fold("Docker") === "docker", "plain ASCII text is just lowercased");
check(Search.fold("Yapay Zekâ, Hâlâ, Îman, Ûmit") === "yapay zeka, hala, iman, umit",
  "flattens the circumflex vowels too");
check(Search.fold("İÂşı").length === 4, "keeps the length hl() relies on");

console.log("host");
check(Search.host("https://www.Example.com/path?q=1") === "example.com", "strips scheme, www and path/query");
check(Search.host("not a url") === "", "an invalid URL returns empty string rather than throwing");
/* The regex replaced new URL() at start-up; it must agree with it. */
["HTTPS://WWW.Example.COM/x", "https://user:pw@example.com:8080/a?b#c", "http://example.com.", "https://[::1]:8080/p",
 "https://[2001:db8::1]/", "https://sub.example.co.uk"].forEach(function (u) {
  check(Search.host(u) === new URL(u).hostname.replace(/^www\./, ""), "host(" + u + ") agrees with new URL()");
});
check(Search.host("mailto:a@b.c") === "", "a URL without // has no host");

console.log("esc");
check(esc('<a href="x">&</a>') === "&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;",
  "escapes the five HTML-sensitive characters");

console.log("words");
check(Search.words(Search.fold("10µF ve 2ª, 3º — node.js")).join() === "10µf,ve,2ª,3º,node,js",
  "splits on separators only: µ ª º stay letters, punctuation and dashes split");
const miscut = [];
for (let c = 0; c < 0x10000; c++) {
  const ch = String.fromCharCode(c);
  if (/[\p{L}\p{N}]/u.test(ch) && Search.isSep(ch)) miscut.push("U+" + c.toString(16).padStart(4, "0"));
}
check(!miscut.length, "no letter or digit in the BMP is treated as a separator" + (miscut.length ? ": " + miscut.slice(0, 8).join(" ") : ""));

console.log("stem");
[["haritalar", "harita"], ["setleri", "set"], ["yoneticisi", "yonetici"],
 ["veritabanlari", "veritaban"], ["podcastler", "podcast"], ["icons", "icon"],
 ["veri", "veri"], ["class", "class"], ["analysis", "analysis"],
 ["haritalarinda", "harita"], ["orneklerinden", "ornek"], ["veritabanlarinda", "veritaban"], ["haritasinda", "harita"],
 ["haritalarda", "harita"], ["haritayi", "harita"], ["oyunlarin", "oyun"], ["dillerine", "dil"],
 ["dersi", "ders"], ["kursu", "kurs"], ["dersini", "ders"], ["listesi", "liste"]].forEach(function (p) {
  check(Search.stem(p[0]) === p[1], 'stem("' + p[0] + '") is "' + p[1] + '"');
});

// A small fixture for the matching, scoring, suggestion and shortcut rules.
const R = [
  { name: "Docker", url: "https://docker.com", _xt: "Konteyner aracı.", tags: ["devops"], cat: "c1" },
  { name: "Docker Compose", url: "https://docs.docker.com/compose", _xt: "Birden çok konteyner.", tags: ["devops"], cat: "c1" },
  { name: "Something Else", url: "https://docker.com/x", _xt: "Başka bir şey.", tags: ["devops"], cat: "c1" },
  { name: "A Tour of Go", url: "https://go.dev/tour", _xt: "Go dilinin turu.", tags: [], cat: "c2" },
  { name: "Google", url: "https://google.com", _xt: "Arama motoru; bu ait olduğu yer.", tags: [], cat: "c1" },
  { name: "Harita Atlası", url: "https://a.example", _xt: "Eski haritası ve atlas.", tags: [], cat: "c2" },
  { name: "PostgreSQL", url: "https://postgresql.org", _xt: "Veritabanı.", tags: [], cat: "c3" },
  { name: "Bitwarden", url: "https://bitwarden.com", _xt: "Açık kaynak parola yöneticisi.", tags: [], cat: "c3", pick: 1 },
  { name: "Docket", url: "https://docket.example", _xt: "Takvim.", tags: [], cat: "c3" },
];
Search.init({
  records: R,
  synonyms: [["şifre yöneticisi", "parola yöneticisi", "password manager"], ["k8s", "kubernetes"]],
  groups: [{ key: "g1", tr: "Yazılım", en: "Software", cats: ["c1", "c2"] },
           { key: "g2", tr: "Güvenlik", en: "Security", cats: ["c3"] }],
  cats: [["c1", "Araçlar", "Tools"], ["c2", "YZ · Modeller", "AI · Models"], ["c3", "Veritabanı", "Databases"]],
  tagLabels: { devops: ["DevOps", "DevOps"] },
});
const by = n => R.find(d => d.name === n);
const hits = q => { const p = Search.parse(q); return Search.rank(R.filter(d => Search.match(d, p)), p).map(d => d.name) };
const ids = q => Search.shortcuts(q).map(s => s.kind + ":" + s.key);

console.log("matching");
check(hits("go").indexOf("A Tour of Go") >= 0 && hits("go").indexOf("Google") < 0,
  "a two-letter term matches whole words only: go finds Go, not Google");
check(hits("ai").indexOf("Google") < 0, "ai no longer matches inside the Turkish word ait");
check(hits("haritalar").indexOf("Harita Atlası") >= 0, "an inflected term finds its stem at a word start");
check(hits("gres").indexOf("PostgreSQL") >= 0, "a 3+ letter term still matches mid-word, as before");
check(hits("yazılım").length === 6, "area labels are in the index");
check(hits("docker konteyner").join() === "Docker,Docker Compose", "every term must match (AND), best first");
check(hits("???").length === 0, "a query with no letters or digits matches nothing, not everything");
check(Search.parse("veri tabanı")[0].alts.some(a => a.ws.length === 1 && a.ws[0].t === "veritabani"),
  "spaced words are also read joined when the joined word exists");
check(hits("password manager").indexOf("Bitwarden") >= 0, "a synonym group member finds records using another member");
check(hits("şifre yöneticileri").indexOf("Bitwarden") >= 0, "a synonym phrase still matches when inflected");

/* C#, C++ and .NET: punctuation separates words, so all three used to be a
   search for the letter "c" (or for "net"). */
console.log("technical names, vowel drop, question words");
const T = [
  { name: "C#", url: "https://a.example", _xt: "Microsoft'un dili.", tags: [], cat: "x" },
  { name: "Uslup Rehberi", url: "https://b.example.net", _xt: "C/C++ için, C++11 dahil.", tags: [], cat: "x" },
  { name: "Fiddle", url: "https://c.example", _xt: "ASP.NET ve .NET denemeleri.", tags: [], cat: "x" },
  { name: "C Dersi", url: "https://d.example", _xt: "C öğretir. Node.js yok.", tags: [], cat: "x" },
  { name: "Şarj", url: "https://e.example", _xt: "Ekran görüntüsü ve ses kaydı; metni ve resmini saklar.", tags: [], cat: "x" },
  { name: "Kaydırma", url: "https://f.example", _xt: "Sayfayı kaydırarak ekranı alır. Resmi site.", tags: [], cat: "x" },
  { name: "Veritabanı Notları", url: "https://g.example", _xt: "Belinda yazdı.", tags: [], cat: "x" },
  { name: "The How To Book", url: "https://h.example", _xt: "", tags: [], cat: "x" },
  { name: "Another Book", url: "https://i.example", _xt: "", tags: [], cat: "x" },
];
Search.init({ records: T, synonyms: [], groups: [], cats: [["x", "C, C++ ve Rust", "C, C++ & Rust"]], tagLabels: {} });
const th = q => { const p = Search.parse(q); return Search.rank(T.filter(d => Search.match(d, p)), p).map(d => d.name).join() };
check(th("C#") === "C#", "C# finds C#, not every C: " + th("C#"));
check(th("C++") === "Uslup Rehberi" && th("c++11") === "Uslup Rehberi", "C++ finds what mentions it, C++11 included, not its whole heading");
check(th(".net") === "Fiddle" && th("asp.net") === "Fiddle", ".NET is not a .net address");
check(th("nodejs") === "C Dersi" && th("node.js") === "C Dersi", "nodejs and Node.js are the same word");
check(ids("c++").join() === "c:x", "C++ offers the heading named after it");
check(Search.marks(Search.parse("c#")).some(x => x.s === "c#"), "the highlighter still marks C# as it is written");
check(th("ekran kaydı") === "Şarj" && th("kayıt") === "Şarj", "kaydı and kayıt are one word, kaydırma another");
check(th("metin") === "Şarj" && th("resim") === "Şarj" && th("resmi").indexOf("Kaydırma") >= 0,
  "metni and resmini count as metin and resim; resmi (official) keeps its own meaning");
check(th("veritabanında") === "Veritabanı Notları" && Search.stem("linda") === "linda",
  "a locative ending is dropped from a long word, not from a short one");
check(th("fiddle'da") === "Fiddle" && th("Fiddle’dan denemeler") === th("fiddle denemeler") && th("fiddle denemeler") === "Fiddle" &&
  th("C++'ta") === "Uslup Rehberi", "a case suffix after an apostrophe is dropped: fiddle'da finds Fiddle");
check(th("the how to book") === "The How To Book", "question words count when they spell the exact name of an entry");
check(th("the best book") === "Another Book,The How To Book", "with nothing found they are dropped");
check(th("the best") === "", "a query of nothing but question words is left as typed");
const U = [
  { name: "Eski", url: "https://a.example", _xt: "Yalnız C++17+ ile derlenir; haritayı çizer.", tags: [], cat: "x" },
  { name: "Yeni", url: "https://b.example", _xt: ".NET8 gerektirir.", tags: [], cat: "x" },
  { name: "Web", url: "https://c.example", _xt: "ASP.NET dersi, 8 bölüm değil 9.", tags: [], cat: "x" },
];
Search.init({ records: U, synonyms: [], groups: [], cats: [], tagLabels: {} });
const uh = q => { const p = Search.parse(q); return U.filter(d => Search.match(d, p)).map(d => d.name).join() };
check(uh("c++") === "Eski" && uh("c++17") === "Eski" && uh("c++17+") === "Eski", "C++17+ is C++ too");
check(uh(".net") === "Yeni,Web" && uh(".net8") === uh(".net 8") && uh(".net8").indexOf("Yeni") === 0, ".NET8 is .NET and an 8");
check(Search.marks(Search.parse(".net")).some(x => x.s === "asp.net"), "the highlighter marks ASP.NET for .net");
check(uh("haritalarında") === "Eski" && uh("haritalarından") === "Eski", "a plural with a locative or ablative ending finds the stem");
check(Search.clip("x".repeat(7000)).length === 200 && Search.clip("a".repeat(199) + "\ud83d\ude00").length === 199,
  "a query is cut at 200 characters, never inside an emoji");

console.log("inflection, ranking and pasted addresses");
const V = [
  { name: "JavaScript Kılavuzu", url: "https://a.example/js", _xt: "Kapsamlı.", tags: [], cat: "x" },
  { name: "Etkili Java", url: "https://b.example", _xt: "Kapsamlı.", tags: [], cat: "x" },
  { name: "Free Public APIs", url: "https://github.com/x/free", _xt: "Liste.", tags: [], cat: "x", pick: 1 },
  { name: "Public APIs", url: "https://github.com/x/apis?tab=readme", _xt: "Liste.", tags: [], cat: "x" },
  { name: "Aksan", url: "https://d.example", _xt: "Veri analizi; yapıyor.", tags: [], cat: "x" },
  { name: "Zil", url: "https://e.example", _xt: "Şifreli veri yapıları anlatır.", tags: [], cat: "x" },
  { name: "Terimler Sözlüğü", url: "https://f.example", _xt: "Grafiği ve kitabı var; scholar.", tags: [], cat: "x" },
  { name: "Sözlük Grafik", url: "https://g.example", _xt: "Kitap. Bir image.", tags: [], cat: "x" },
  { name: "Okul", url: "https://h.example", _xt: "School, derleyici, serviyet. Atlamadan.", tags: [], cat: "x" },
  { name: "Atlas", url: "https://i.example", _xt: "Bir ders ve bir servis.", tags: [], cat: "x" },
];
Search.init({ records: V, synonyms: [], groups: [], cats: [], tagLabels: {} });
const vh = q => { const p = Search.parse(q); return Search.rank(V.filter(d => Search.match(d, p)), p).map(d => d.name).join() };
const both = q => vh(q).split(",").sort().join() === "Sözlük Grafik,Terimler Sözlüğü";
check(vh("java") === "Etkili Java,JavaScript Kılavuzu", "a whole word in the name outranks a longer word starting with it");
check(vh("public apis") === "Public APIs,Free Public APIs", "a record named exactly as typed comes first");
check(vh("veri yapıları") === "Zil,Aksan", "words found side by side outrank the same stems apart");
check(["sözlük", "sozlugu", "grafik", "grafiğini", "kitap", "kitabı"].every(both),
  "k/ğ and p/b softening: sözlük and sözlüğü, kitap and kitabı are one word");
check(vh("image") === "Sözlük Grafik", "an English -ge is left alone");
check(vh("scholar") === "Terimler Sözlüğü" && vh("atlas") === "Atlas",
  "a word that only looks inflected is not cut: scholar does not find school");
check(vh("dersi") === "Atlas" && vh("servisi") === "Atlas", "the s of ders and servis is kept: dersi does not find derleyici");
["https://github.com/x/apis?tab=readme", "http://www.github.com/x/apis/", "github.com/x/apis#top", " https://github.com/x/apis "].forEach(function (u) {
  check(vh(u) === "Public APIs,Free Public APIs", "a pasted address finds its site, that page first: " + JSON.stringify(u));
});
check(vh("www.b.example") === "Etkili Java", "www. is not a search word");
check(vh("şifreli".normalize("NFD")) === "Zil" && vh("i\u0307mage") === "Sözlük Grafik", "decomposed letters (NFD) are read as typed");
check(Search.marks(Search.parse("constructor")).every(x => typeof x.s === "string"), "a query named like an Object property is only a word");
Search.init({ records: R, synonyms: [["şifre yöneticisi", "parola yöneticisi", "password manager"], ["k8s", "kubernetes"]],
  groups: [{ key: "g1", tr: "Yazılım", en: "Software", cats: ["c1", "c2"] }, { key: "g2", tr: "Güvenlik", en: "Security", cats: ["c3"] }],
  cats: [["c1", "Araçlar", "Tools"], ["c2", "YZ · Modeller", "AI · Models"], ["c3", "Veritabanı", "Databases"]],
  tagLabels: { devops: ["DevOps", "DevOps"] } });

console.log("score");
const sc = (n, q) => Search.score(by(n), Search.parse(q));
check(sc("Docker", "docker") > sc("Docker Compose", "docker"), "an exact name match outranks a prefix match");
check(sc("Something Else", "docker") > 0, "a term only in tags/host/description still scores above zero");
check(sc("Docker", "zzznomatch") === 0, "a term matching nothing scores zero");
check(sc("Bitwarden", "parola") === Search.score(Object.assign({}, by("Bitwarden"), { pick: 0 }), Search.parse("parola")) + 3,
  "a start-here pick gets a flat +3 at equal relevance");
check(sc("Bitwarden", "parola yöneticisi") > sc("Bitwarden", "password manager"),
  "a match found only through a synonym scores less than the same match found directly");

console.log("marks");
const m = Search.marks(Search.parse("go haritalar"));
check(m.some(x => x.s === "go" && x.how === "word") && m.some(x => x.s === "harita" && x.how === "start") &&
  m.some(x => x.s === "haritalar" && x.how === "any"),
  "short terms mark whole words, stems mark word starts, long terms mark anywhere");

console.log("suggest");
check(Search.osa("pyhton", "python") === 1, "a transposition costs 1");
check(Search.osa("kubernets", "kubernetes") === 1, "one missing letter costs 1");
check(Search.suggest("dokcer") === "docker", "a typo gets the nearest word from names, tags and labels");
check(Search.suggest("dockeq") === "docker", "on a distance tie the word in more records wins (docker 2, docket 1)");
check(Search.suggest("docker") === null, "a query with results gets no suggestion");
check(Search.suggest("xqz") === null, "words under 4 letters get no suggestion");
check(Search.suggest("dokcer konteyner") === "docker konteyner", "only the word that finds nothing is replaced");
check(Search.suggest("dockercompose") === "docker compose", "two words typed as one are split");

console.log("shortcuts");
check(ids("güvenlik").indexOf("f:g2") >= 0, "an area name offers the area");
check(ids("veritabanı").indexOf("c:c3") >= 0, "a heading name offers the heading");
check(ids("model").indexOf("c:c2") >= 0, "a 4+ letter prefix of a short heading label is enough");
check(ids("ve").length === 0, "a prefix under 4 letters offers nothing");

/* introHTML() needs records; a second slice gets a few. */
const withRecs = new Function("return (function(window, localStorage, URL, Search){\n" + body +
  "\nreturn {introHTML};\n})")()({ LINKS: [
    { name: "Rustlings", url: "https://rustlings.rust-lang.org/", tags: [], _xt: "x", cat: "c" },
    { name: "Rust Cookbook", url: "https://rust-lang-nursery.github.io/rust-cookbook/", tags: [], _xt: "x", cat: "c" },
    { name: "Rust", url: "https://www.rust-lang.org/", tags: [], _xt: "x", cat: "c" },
    { name: "Go", url: "https://go.dev/", tags: [], _xt: "x", cat: "c" },
  ] }, { getItem: () => null }, URL, Search);
console.log("introHTML");
const ih = withRecs.introHTML("Rustlings’i ve Rust Cookbook’u dene; Go ile Rust. Rustlingsler & <b>");
check(ih.indexOf('data-perma="rustlings.rust-lang.org">Rustlings</a>’i') >= 0,
  "a record named in an intro links to it, Turkish suffix after the apostrophe kept outside");
check(ih.indexOf('>Rust Cookbook</a>') >= 0 && ih.indexOf('>Rust</a>.') >= 0,
  "the longer name wins its own words; the shorter one links where it stands alone");
check(ih.indexOf('>Go<') < 0, "names under 4 letters are not linked");
check(ih.split("data-perma=").length - 1 === 3, "each name is linked once");
check(ih.indexOf("&amp; &lt;b&gt;") >= 0, "the rest of the text stays escaped");
Search.init({ records: R, synonyms: [], groups: [], cats: [], tagLabels: {} });   /* the slice re-inited Search */

/* The same cases as data/test_helpers.py checks against emit._first(); the
   pre-rendered home depends on the two agreeing. */
console.log("firstSentence");
check(firstSentence("Bu bir kayıt açıklamasıdır ve kırk karakteri rahatça geçer. İkinci cümle.") ===
  "Bu bir kayıt açıklamasıdır ve kırk karakteri rahatça geçer.",
  "returns the first sentence of 40-150 characters");
check(firstSentence("Kısa, noktasız bir not") === "Kısa, noktasız bir not",
  "a short text without a full stop comes back whole");
check(firstSentence("kelime ".repeat(30)) === Array(17).fill("kelime").join(" ") + "…",
  "a long text without one is cut at a word, with an ellipsis");
check(firstSentence("abcdefghi, ".repeat(20)) === Array(10).fill("abcdefghi").join(", ") + "…",
  "the cut drops a dangling comma before the ellipsis");

/* Real data: links.js as the build writes it. */
const win = {};
new Function("window", fs.readFileSync(path.join(__dirname, "links.js"), "utf8"))(win);
const LINKS = win.LINKS;
/* The descriptions are in their own file, parallel to LINKS; the app feeds
   them to the index as extra text once the file has loaded (indexDescs). */
new Function("window", fs.readFileSync(path.join(__dirname, "desc.tr.js"), "utf8"))(win);
check(win.DESC_TR.length === LINKS.length, "desc.tr.js has one description per record");
LINKS.forEach((d, i) => { d._xt = win.DESC_TR[i] });
Search.init({ records: LINKS, synonyms: win.SYNONYMS || [], groups: win.GROUPS || [],
              cats: win.CATS || [], tagLabels: win.TAGLABELS || {} });

console.log("synonyms");
const groups = win.SYNONYMS || [];
check(groups.length >= 40, "links.js carries at least 40 synonym groups (" + groups.length + ")");
check(groups.every(g => g.length >= 2), "every group has at least two members");
const owner = Object.create(null), dup = [];
groups.forEach((g, gi) => g.forEach(t => {
  const k = Search.words(Search.fold(t)).join(" ");
  if (owner[k] !== undefined && owner[k] !== gi) dup.push(t);
  owner[k] = gi;
}));
check(!dup.length, "no term appears in two groups" + (dup.length ? ": " + dup.join(", ") : ""));
/* A member counts the way search.js uses it: at word starts only. */
const alone = t => {
  const alt = { ws: Search.words(Search.fold(t)).map(w => Search.term(w, true)), syn: true };
  return LINKS.some(d => Search.match(d, [{ n: 1, alts: [alt] }]));
};
const dead = groups.filter(g => !g.some(alone)).map(g => g.join(" / "));
check(!dead.length, "every group has a member that finds a record on its own" + (dead.length ? ": " + dead.join("; ") : ""));

/* The app builds the index in idle slices (warm with a deadline). Check it
   really stops and resumes, and that a search arriving mid-way finishes the
   work itself and gets the same answer. The benchmark below then runs on
   the index built in slices. */
console.log("warm");
const count = q => { const p = Search.parse(q); return LINKS.filter(d => Search.match(d, p)).length };
const full = count("veri tabanı");
Search.init({ records: LINKS, synonyms: win.SYNONYMS || [], groups: win.GROUPS || [],
              cats: win.CATS || [], tagLabels: win.TAGLABELS || {} });
let calls = 0, budget = 0;
const slice = { didTimeout: false, timeRemaining: () => (budget-- > 0 ? 10 : 0) };
budget = 100; calls++;
check(Search.warm(slice) === false, "a short idle slice leaves work for later");
check(count("veri tabanı") === full, "a search in the middle of warming finishes the index and matches");
Search.init({ records: LINKS, synonyms: win.SYNONYMS || [], groups: win.GROUPS || [],
              cats: win.CATS || [], tagLabels: win.TAGLABELS || {} });
do { budget = 100; calls++ } while (!Search.warm(slice));
check(calls > 20, "warming in 100-record slices takes many idle callbacks (" + calls + ")");
check(Search.warm(slice) === true, "once warm, warm() is a no-op that reports done");

const own = LINKS.filter(d => { const p = Search.parse(d.name); return !Search.match(d, p) }).map(d => d.name);
check(!own.length, "every record is found by its own name" + (own.length ? ": " + own.slice(0, 5).join(", ") : ""));

console.log("benchmark");
const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "data", "search_cases.json"), "utf8"));
const run = q => { const p = Search.parse(q); return Search.rank(LINKS.filter(d => Search.match(d, p)), p).map(d => d.name) };
cases.forEach(c => {
  const found = run(c.q);
  const why = [];
  (c.must || []).forEach(n => { if (found.indexOf(n) < 0) why.push("missing " + n) });
  (c.top || []).forEach(n => { const i = found.indexOf(n); if (i < 0 || i >= 10) why.push(n + " not in top 10") });
  if (c.first && found[0] !== c.first) why.push("first is " + found[0]);
  (c.not || []).forEach(n => { if (found.indexOf(n) >= 0) why.push("unwanted " + n) });
  if (c.max && found.length > c.max) why.push(found.length + " results, max " + c.max);
  if (c.suggest !== undefined) { const s = Search.suggest(c.q); if (s !== c.suggest) why.push("suggested " + JSON.stringify(s)) }
  if (c.shortcut) { const s = Search.shortcuts(c.q).map(x => x.kind + ":" + x.key); if (s.indexOf(c.shortcut) < 0) why.push("no shortcut " + c.shortcut) }
  check(!why.length, JSON.stringify(c.q) + " (" + found.length + ")" + (why.length ? " -- " + why.join("; ") : ""));
});

/* Speed, in two budgets matching what app.js does:
   - every keystroke: parse, match, rank and shortcuts -- under 16 ms;
   - once typing pauses, only when fewer than three results came back: the
     suggestion -- under 32 ms.
   Every case plus a few multi-typo queries (the suggestion's worst case).
   The vocabulary is built once up front, as the app does on its first
   suggestion. Best of three runs, so a busy CI runner does not fail it. */
const probes = cases.map(c => c.q).concat(["pyhton kubernets", "javascirpt postgress",
  "docker konteyner postgress kubernets", "dokümantasyn yazı tiplri"]);
const best3 = f => {
  let best = Infinity;
  for (let k = 0; k < 3; k++) {
    const t0 = process.hrtime.bigint();
    f();
    best = Math.min(best, Number(process.hrtime.bigint() - t0) / 1e6);
  }
  return best;
};
const counts = {};
probes.forEach(q => { counts[q] = run(q).length; Search.shortcuts(q); if (counts[q] < 3) Search.suggest(q, undefined, counts[q]) });
let slowKey = { q: "", ms: 0 }, slowSug = { q: "", ms: 0 };
probes.forEach(q => {
  const k = best3(() => { run(q); Search.shortcuts(q) });
  if (k > slowKey.ms) slowKey = { q: q, ms: k };
  if (counts[q] < 3) {
    const s = best3(() => Search.suggest(q, undefined, counts[q]));
    if (s > slowSug.ms) slowSug = { q: q, ms: s };
  }
});
const at = s => " (slowest " + JSON.stringify(s.q) + " " + s.ms.toFixed(1) + " ms)";
check(slowKey.ms < 16, "a keystroke's search work stays under 16 ms" + at(slowKey));
check(slowSug.ms < 32, "the suggestion, computed once typing pauses, stays under 32 ms" + at(slowSug));

console.log();
if (fails) {
  console.log(fails + " check(s) failed");
  process.exit(1);
}
console.log("all checks passed");
