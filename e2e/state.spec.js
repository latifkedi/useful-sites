// What the address and the browser's storage carry: areas, sections, odd or
// empty values, the saved list. And what a record says about its last check.
const { test, expect } = require("@playwright/test");
const { ready, watchErrors } = require("./helpers");

const PROTO = ["lang=constructor", "f=constructor", "f=toString", "cat=__proto__", "tag=constructor",
  "src=constructor", "sort=constructor", "e=toString", "cmp=constructor"];

test("an area opened from the A to Z list shows that area, not everything", async ({ page, isMobile }) => {
  test.skip(isMobile, "the side column is a desktop thing");
  await page.goto("/?sort=az");
  await ready(page);
  await page.locator("#nav a[data-field=guvenlikalan]").click();
  await expect(page).toHaveURL(/\?f=guvenlikalan$/);
  await expect(page.locator("#list h1")).toContainText("Security");
  await expect(page.locator(".toc li")).not.toHaveCount(0);
});

test("?f= with a sort order or a tag filters by the area", async ({ page }) => {
  for (const extra of ["sort=az", "tag=self-hosted"]) {
    await page.goto("/?f=guvenlikalan&" + extra);
    await ready(page);
    const [inArea, total] = await page.evaluate(() => {
      const cats = window.GROUPS.find(g => g.key === "guvenlikalan").cats;
      const got = [...document.querySelectorAll("#list .rec")].map(r => window.LINKS.find(d => d._k === r.dataset.k));
      return [got.length > 0 && got.every(d => cats.includes(d.cat)), window.LINKS.filter(d => cats.includes(d.cat)).length];
    });
    expect(inArea, extra).toBe(true);
    await expect(page.locator("#list h1")).toHaveText("Security");
    await expect(page.locator(".tb .cw")).toContainText(" / " + total + " links");
  }
});

/* ?cat= always searched inside the heading; ?f= searched everything while the
   side column still named the area. Both narrow now, and both offer the way out. */
test("a search inside an area or a heading stays there and offers the whole index", async ({ page }) => {
  for (const at of ["f=guvenlikalan", "cat=diller"]) {
    await page.goto("/?" + at + "&q=python");
    await ready(page);
    const n = await page.locator("#list h1, #list h2.sh").filter({ hasText: "results for" }).first().textContent();
    const wide = page.locator("[data-wide]");
    await expect(wide).toHaveText(/^Search the whole index \([\d,]+\)$/);
    const all = Number((await wide.textContent()).replace(/\D/g, ""));
    expect(all).toBeGreaterThan(parseInt(n, 10));
    await expect(wide).toHaveAttribute("href", "?q=python");
    await wide.click();
    await expect(page).toHaveURL(/\/\?q=python$/);
    await expect(page.locator("#list h1")).toHaveText(all + " results for “python”");
    await expect(page.locator("[data-wide]")).toHaveCount(0);
  }
});

test("addresses naming Object.prototype members show a page, not an error", async ({ page }) => {
  const errors = watchErrors(page);
  for (const p of PROTO) {
    await page.goto("/?" + p);
    await ready(page);
    await expect(page.locator("h1:visible"), p).toHaveCount(1);
    await expect(page.locator("#list"), p).not.toContainText("undefined");
    await expect(page.locator(".urlnote"), p).toHaveCount(1);
  }
  expect(errors).toEqual([]);
});

test("an unknown entry lands on the full home, the note clear of what follows", async ({ page }) => {
  await page.goto("/?e=no.such.entry");
  await ready(page);
  await expect(page.locator("#hero")).toBeVisible();
  await expect(page.locator("body")).toHaveClass(/at-home/);
  const gap = await page.evaluate(() => {
    const n = document.querySelector(".urlnote"), b = n.getBoundingClientRect().bottom;
    return Math.min(...[...document.querySelectorAll(".proof")].map(e => e.getBoundingClientRect().top)) - b;
  });
  expect(gap).toBeGreaterThanOrEqual(12);
});

test("empty parameters are dropped without a note", async ({ page }) => {
  await page.goto("/?tag=&cat=&sort=&lang=&src=&q=&f=&e=&p=");
  await ready(page);
  await expect(page).toHaveURL(/\/$/);
  await expect(page.locator(".urlnote")).toHaveCount(0);
});

test("an empty ?lang= takes the saved language without a note", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("lang", "tr"));
  await page.goto("/?cat=web&lang=");
  await ready(page);
  await expect(page.locator("html")).toHaveAttribute("lang", "tr");
  await expect(page.locator(".urlnote")).toHaveCount(0);
});

/* The older entry's address still said ?lang=tr, and Back undid the switch. */
test("Back keeps the language chosen last", async ({ page, isMobile }) => {
  await page.goto("/?cat=web&lang=tr");
  await ready(page);
  await page.locator("#sort").selectOption("az");
  await expect(page).toHaveURL(/sort=az/);
  if (isMobile) await page.locator("#menub").click();
  await page.locator("#langbtn").click();
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await page.goBack();
  await expect(page.locator("#list .tb")).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await expect(page).toHaveURL(/\?cat=web$/);
});

test("a section's page survives a visit to an entry", async ({ page }) => {
  await page.goto("/?tag=python");
  await ready(page);
  const sec = page.locator("#list section").filter({ has: page.locator(".pager") }).first();
  const id = await sec.getAttribute("id");
  await sec.locator(".pg", { hasText: /^2$/ }).click();
  const key = id.slice(2);
  await expect(page).toHaveURL(new RegExp("[?&]p=" + key + "\\.2$"));
  const first = await page.locator("#" + id + " a.name").first().textContent();
  await page.locator("#" + id + " [data-perma]").first().click();
  await expect(page).toHaveURL(/\?e=/);
  await page.goBack();
  await expect(page.locator("#" + id + " a.name").first()).toHaveText(first);
  await page.reload();
  await ready(page);
  await expect(page.locator("#" + id + " a.name").first()).toHaveText(first);
  await expect(page.locator(".urlnote")).toHaveCount(0);
});

test("a query is cut at 200 characters", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.locator("#q").fill("x".repeat(3000));
  await expect(page.locator("#q")).toHaveValue("x".repeat(200));
});

test("the share button says Copied and then its own name again, however often it is pressed", async ({ page }) => {
  await page.goto("/?cat=web");
  await ready(page);
  await page.locator(".save").first().click();
  await page.goto("/?saved=1");
  await ready(page);
  await page.evaluate(() => { Object.defineProperty(navigator, "clipboard", { value: { writeText: () => Promise.resolve() } }) });
  const b = page.locator("[data-share]");
  await b.click();
  await expect(b).toHaveText("Copied");
  await b.click();
  await expect(b).toHaveText("Copy share link", { timeout: 4000 });
});

test("with storage blocked, the second save keeps the first", async ({ page }) => {
  await page.addInitScript(() => {
    Storage.prototype.setItem = () => { throw new Error("blocked") };
    Storage.prototype.getItem = () => { throw new Error("blocked") };
  });
  await page.goto("/?cat=web");
  await ready(page);
  await page.locator(".save").nth(0).click();
  await page.locator(".save").nth(1).click();
  await expect(page.locator(".save[aria-pressed=true]")).toHaveCount(2);
  await expect(page.locator("#savedb .c")).toHaveText("2");
});

/* 93 entries answer the scan with a bot wall. Their date is a try, not a check. */
test("an entry the scan could not read says so on its card and in a comparison", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const [a, b] = await page.evaluate(() => {
    const w = window.LINKS.find(d => d.verw && !d.dead);
    return [w, window.LINKS.find(d => d.ver && !d.verw && !d.dead)].map(d => d._k);
  });
  await page.goto("/?cmp=" + encodeURIComponent(a) + "," + encodeURIComponent(b));
  await ready(page);
  const cells = page.locator(".cmp tr").filter({ hasText: "Last verified" }).locator("td");
  await expect(cells.nth(0)).toHaveText(/^Bot-blocked, last try \d+ \w+ \d{4}$/);
  await expect(cells.nth(1)).toHaveText(/^\d+ \w+ \d{4}$/);
  await page.goto("/?e=" + encodeURIComponent(a) + "&lang=tr");
  await ready(page);
  await expect(page.locator(".rec.big .badge.chk")).toHaveText(/^Bot engeli, son deneme \d+ \S+ \d{4}$/);
});

test("code in a description is code everywhere, never backticks", async ({ page }) => {
  for (const u of ["/", "/?lang=tr"]) {
    await page.goto(u);
    await ready(page);
    expect(await page.locator("#list").textContent()).not.toContain("`");
  }
  const k = await page.evaluate(() => window.LINKS[window.DESC_TR.findIndex(t => /^[^.]{20,100}`[^`]+`[^.]{0,30}\./.test(t))]._k);
  await page.goto("/?cmp=" + encodeURIComponent(k));
  await ready(page);
  await expect(page.locator(".cmp code").first()).toBeVisible();
  expect(await page.locator(".cmp").textContent()).not.toContain("`");
  /* a search that hits inside the code marks it and leaves it code */
  await page.goto("/?q=fastapi%20docs&lang=tr");
  await ready(page);
  await expect(page.locator("#list .desc code mark").first()).toHaveText("docs");
  expect(await page.locator("#list").textContent()).not.toContain("`");
});

/* The header's words are in index.html now; before, empty buttons filled in
   when app.js ran and pushed the page (CLS 0.15 to 0.19 on a desktop). */
test("nothing jumps while the scripts load", async ({ page }) => {
  await page.addInitScript(() => {
    window.__cls = 0;
    new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__cls += e.value }))
      .observe({ type: "layout-shift", buffered: true });
  });
  await page.route(/\/(links|search|app|desc\.tr|links\.en)\.js/, async r => {
    await new Promise(z => setTimeout(z, 300));
    await r.continue();
  });
  for (const u of ["/", "/?lang=tr", "/?cat=web", "/?cat=web&lang=tr", "/?q=docker", "/?f=guvenlikalan", "/?e=python.swaroopch.com"]) {
    await page.goto(u);
    await ready(page);
    await page.waitForTimeout(250);
    expect(await page.evaluate(() => window.__cls), u).toBeLessThan(0.05);
  }
  await page.unrouteAll({ behavior: "ignoreErrors" });
});

test("Turkish: the header speaks Turkish before app.js runs, and the home fades in once", async ({ page }) => {
  await page.route("**/app.js*", r => r.abort());
  await page.goto("/?lang=tr");
  await expect(page.locator("#addbtn")).toHaveText("Bağlantı gönder");
  await expect(page.locator("#hero")).toContainText("bağlantı. Her biri benzerlerinden");
  await expect(page.locator("[data-trh]")).toHaveCount(0);
  await page.unroute("**/app.js*");
  const before = await page.locator("#hero").innerHTML();
  await page.goto("/?lang=tr");
  await ready(page);
  expect(await page.locator("#hero").innerHTML()).toBe(before);
  expect(await page.locator(".home").evaluate(e => getComputedStyle(e).animationName)).toBe("none");
});

test("a broken #hash does not stop a roadmap", async ({ page }) => {
  const errors = watchErrors(page);
  await page.goto("/k/en/roadmap/frontend.html#%E0%A4%A");
  await expect(page.locator(".rm-prog progress")).toBeVisible();
  expect(errors).toEqual([]);
});
