// The local shelf: saving is per browser, one localStorage key of stable
// record keys, no account. The saved view, the "seen" state, the share link
// and its read-only shared list, and export of what is saved.
const { test, expect } = require("@playwright/test");
const { ready, watchErrors, overflow } = require("./helpers");

const shelf = page => page.evaluate(() => JSON.parse(localStorage.getItem("shelf") || "null"));

test("the pre-rendered home carries no save controls; app-drawn records do", async ({ page, request }) => {
  const src = await (await request.get("/index.html")).text();
  expect(src).not.toContain("data-save");
  await page.goto("/?cat=diller");
  await ready(page);
  await expect(page.locator("#list .rec").first().locator("[data-save]")).toHaveCount(1);
});

test("saving an entry stores its key, counts it in the header and lists it at ?saved=1", async ({ page, isMobile }) => {
  await page.goto("/?cat=diller");
  await ready(page);
  const first = page.locator("#list .rec").first();
  const key = await first.getAttribute("data-k");
  const name = (await first.locator("a.name").textContent()).trim();
  const save = first.locator("[data-save]");
  await save.click();
  await expect(save).toHaveAttribute("aria-pressed", "true");
  expect((await shelf(page)).s).toEqual([key]);
  await expect(page.locator("#savedb .c")).toHaveText("1");
  if (isMobile) await page.locator("#menub").click();
  await page.locator("#savedb").click();
  await expect(page).toHaveURL(/\?saved=1$/);
  await expect(page.locator("h1:visible")).toHaveText("Saved");
  await expect(page.locator("#list .rec a.name")).toHaveText([name]);
  /* removing it in the saved view drops it from the list */
  await page.locator("#list .rec [data-save]").click();
  await expect(page.locator("#list .rec")).toHaveCount(0);
  await expect(page.locator("#list .lede")).toContainText("Nothing saved yet");
  expect((await shelf(page)).s).toEqual([]);
});

test("following an entry's link marks it seen, and it stays dimmed after a reload", async ({ page }) => {
  await page.goto("/?cat=diller");
  await ready(page);
  /* keep the browser from leaving for the external site */
  await page.evaluate(() => addEventListener("click", e => e.preventDefault()));
  const first = page.locator("#list .rec").first();
  const key = await first.getAttribute("data-k");
  await first.locator("a.name").click();
  await expect(first).toHaveClass(/\bseen\b/);
  expect((await shelf(page)).v).toEqual([key]);
  await page.reload();
  await ready(page);
  await expect(page.locator("#list .rec").first()).toHaveClass(/\bseen\b/);
  await expect(page.locator("#list .rec").nth(1)).not.toHaveClass(/\bseen\b/);
});

test("a shared list is read-only until 'Save all'; unknown keys are dropped", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const keys = await page.evaluate(() => [window.LINKS[3]._k, window.LINKS[40]._k]);
  await page.goto("/?list=" + encodeURIComponent(keys.join(",") + ",not-a-record.example,<script>"));
  await ready(page);
  await expect(page.locator("h1:visible")).toHaveText("Shared list");
  await expect(page.locator("#list .rec")).toHaveCount(2);
  expect(await shelf(page)).toBeNull();
  await page.locator("[data-saveall]").click();
  expect((await shelf(page)).s.sort()).toEqual(keys.slice().sort());
  await expect(page.locator("#savedb .c")).toHaveText("2");
});

test("a shared list with no known entry, or one past the length cap, says so", async ({ page }) => {
  const errors = watchErrors(page);
  await page.goto("/?list=nothing-here,%22%3E%3Cimg%3E");
  await ready(page);
  await expect(page.locator("#list .lede")).toContainText("names no entry");
  await expect(page.locator("#list .rec")).toHaveCount(0);
  await page.goto("/?list=" + "a".repeat(7000));
  await ready(page);
  await expect(page.locator("#list .rec")).toHaveCount(0);
  expect(errors).toEqual([]);
});

test("the share link carries the saved keys and opens the same list", async ({ page, context }) => {
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.goto("/");
  await ready(page);
  const keys = await page.evaluate(() => [window.LINKS[5]._k, window.LINKS[9]._k]);
  await page.evaluate(k => localStorage.setItem("shelf", JSON.stringify({ s: k, v: [] })), keys);
  await page.goto("/?saved=1");
  await ready(page);
  await page.locator("[data-share]").click();
  const link = await page.evaluate(() => navigator.clipboard.readText());
  expect(new URL(link).searchParams.get("list")).toBe(keys.join(","));
  await page.goto(link);
  await ready(page);
  await expect(page.locator("#list .rec")).toHaveCount(2);
});

test("more saved than a share link holds: the button says how many go in", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.evaluate(() => localStorage.setItem("shelf", JSON.stringify({ s: window.LINKS.slice(0, 60).map(d => d._k), v: [] })));
  await page.goto("/?saved=1");
  await ready(page);
  await expect(page.locator("[data-share]")).toHaveText("Copy share link (first 50 entries)");
});

test("taking an entry off the saved list leaves the reader where they were", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.evaluate(() => localStorage.setItem("shelf", JSON.stringify({ s: window.LINKS.slice(0, 15).map(d => d._k), v: [] })));
  await page.goto("/?saved=1");
  await ready(page);
  const recs = page.locator("#list .rec");
  const next = await recs.nth(10).getAttribute("data-k");
  await recs.nth(9).locator("[data-save]").click();
  await expect(recs).toHaveCount(14);
  expect(await page.evaluate(() => document.activeElement.closest(".rec").dataset.k)).toBe(next);
  await expect(recs.nth(9).locator("a.name")).toBeInViewport();
});

test("a save made in another tab shows on this tab's stars", async ({ page, context }) => {
  await page.goto("/?cat=web");
  await ready(page);
  const other = await context.newPage();
  await other.goto("/?cat=web");
  await ready(other);
  await other.locator("#list .rec [data-save]").first().click();
  await expect(page.locator("#list .rec [data-save]").first()).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("#savedb .c")).toHaveText("1");
});

test("export from the saved view writes only what is saved", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const keys = await page.evaluate(() => [window.LINKS[1]._k, window.LINKS[50]._k, window.LINKS[700]._k]);
  await page.evaluate(k => localStorage.setItem("shelf", JSON.stringify({ s: k, v: [] })), keys);
  await page.goto("/?saved=1");
  await ready(page);
  const [dl] = await Promise.all([page.waitForEvent("download"), page.locator('[data-exp="json"]').click()]);
  expect(dl.suggestedFilename()).toBe("links-saved.json");
  const j = JSON.parse(require("fs").readFileSync(await dl.path(), "utf8"));
  expect(j.count).toBe(3);
});

test("a browser that refuses storage still draws the page and saves for the visit", async ({ page }) => {
  await page.addInitScript(() => {
    Storage.prototype.getItem = () => { throw new Error("denied") };
    Storage.prototype.setItem = () => { throw new Error("denied") };
  });
  const errors = watchErrors(page);
  await page.goto("/?cat=diller");
  await ready(page);
  await page.locator("#list .rec [data-save]").first().click();
  await expect(page.locator("#savedb .c")).toHaveText("1");
  expect(errors).toEqual([]);
});

test("broken JSON in the shelf key is treated as an empty shelf", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("shelf", "{nope"));
  const errors = watchErrors(page);
  await page.goto("/?saved=1");
  await ready(page);
  await expect(page.locator("#list .lede")).toContainText("Nothing saved yet");
  expect(errors).toEqual([]);
});

test("an entry that changed its address keeps its old links and its place in saved lists", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const [old, now, name] = await page.evaluate(() => {
    const [o, n] = Object.entries(window.MOVED)[0];
    return [o, n, window.LINKS.find(d => d._k === n).name];
  });
  await page.evaluate(([o, n]) => localStorage.setItem("shelf", JSON.stringify({ s: [o, "python.swaroopch.com", n], v: [o] })), [old, now]);
  /* the old ?e= opens the entry */
  await page.goto("/?e=" + encodeURIComponent(old));
  await ready(page);
  await expect(page.locator(".one .rec").first()).toHaveAttribute("data-k", now);
  await expect(page.locator(".one .rec").first()).toContainText(name);
  /* saved once under either address: counted once, shown once, still saved and seen */
  await expect(page.locator("#savedb .c")).toHaveText("2");
  await page.goto("/?saved=1");
  await ready(page);
  await expect(page.locator("#list .rec")).toHaveCount(2);
  await expect(page.locator('#list .rec.seen[data-k="' + now + '"] .save')).toHaveAttribute("aria-pressed", "true");
  /* removing it removes it for good, not only the new spelling */
  await page.locator('#list .rec[data-k="' + now + '"] .save').click();
  expect(await page.evaluate(() => JSON.parse(localStorage.getItem("shelf")).s)).toEqual(["python.swaroopch.com"]);
  /* shared lists and comparisons too */
  await page.goto("/?cmp=" + encodeURIComponent(old) + ",python.swaroopch.com");
  await ready(page);
  await expect(page.locator(".cmp thead th")).toHaveCount(2);
  /* understood in full: the address is brought up to date without a warning */
  await expect(page.locator(".urlnote")).toHaveCount(0);
  expect(new URL(page.url()).searchParams.get("cmp")).toBe(now + ",python.swaroopch.com");
  await page.goto("/?list=" + encodeURIComponent([old, now, "python.swaroopch.com"].join(",")));
  await ready(page);
  await expect(page.locator("#list .rec")).toHaveCount(2);
  await expect(page.locator(".urlnote")).toHaveCount(0);
  await page.goto("/?e=" + encodeURIComponent(old));
  await ready(page);
  await expect(page.locator(".urlnote")).toHaveCount(0);
  expect(new URL(page.url()).searchParams.get("e")).toBe(now);
  /* an unknown key beside an old one is still said */
  await page.goto("/?list=" + encodeURIComponent(old) + ",not-a-record.example");
  await ready(page);
  await expect(page.locator(".urlnote")).toHaveCount(1);
});

test("a link by an entry's former name, or its present one, opens it under its key", async ({ page }) => {
  for (const [name, key] of [["Windsurf", "devin.ai/desktop"], ["JUnit 5", "junit.org"], ["Rocket.Chat", "rocketchat.com"]]) {
    await page.goto("/?e=" + encodeURIComponent(name));
    await ready(page);
    await expect(page.locator(".one .rec").first(), name).toHaveAttribute("data-k", key);
    await expect(page.locator(".urlnote"), name).toHaveCount(0);
    expect(new URL(page.url()).searchParams.get("e")).toBe(key);
  }
});

test("a saved entry that left the directory is named, and can be forgotten", async ({ page }) => {
  await page.addInitScript(() => {
    if (!localStorage.getItem("shelf")) localStorage.setItem("shelf", JSON.stringify({ s: ["libraries.io", "python.swaroopch.com"], v: [] }));
  });
  await page.goto("/?saved=1");
  await ready(page);
  await expect(page.locator("#list .rec")).toHaveCount(1);
  await expect(page.locator("#list .gone")).toContainText("have left the directory: libraries.io");
  expect(await overflow(page)).toBe(0);
  await page.locator("[data-dropgone]").click();
  await expect(page.locator("#list .gone")).toHaveCount(0);
  expect((await shelf(page)).s).toEqual(["python.swaroopch.com"]);
});

test("an empty shelf under a filter says one thing, not two", async ({ page }) => {
  await page.goto("/?saved=1&q=zzqqxx");
  await ready(page);
  await expect(page.locator("#list .lede")).toContainText("Nothing saved yet");
  await expect(page.locator("#list .none")).toHaveCount(0);
});

test("a shelf whose entries all left the directory names them and nothing else", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("shelf", JSON.stringify({ s: ["gone.example"], v: [] })));
  await page.goto("/?saved=1");
  await ready(page);
  await expect(page.locator("#list .lede")).toHaveCount(1);
  await expect(page.locator("#list .lede")).toContainText("gone.example");
});

test("on a phone the save star stays beside the name, however long the address", async ({ page, isMobile }) => {
  test.skip(!isMobile, "phone layout");
  await page.goto("/?cat=diller");
  await ready(page);
  const apart = await page.locator("#list .rec .nm").evaluateAll(rows => rows.filter(r => {
    const a = r.querySelector("a.name").getBoundingClientRect(), s = r.querySelector(".save").getBoundingClientRect();
    return s.top > a.top + 20 || s.left < a.right - 1 && s.top < a.bottom && s.bottom > a.top && a.right > s.left + 12;
  }).length);
  expect(apart).toBe(0);
});
