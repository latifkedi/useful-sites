// The comparison view: ?cmp=a,b (at most three) as a table of the
// directory's own fields, reached from the Compare toggle on records. On
// phones the row names stay put while the columns scroll and snap.
const { test, expect } = require("@playwright/test");
const { ready, overflow, watchErrors } = require("./helpers");

test("?cmp= draws a table with the curated 'differs in' axis", async ({ page }) => {
  const errors = watchErrors(page);
  await page.goto("/?cmp=squoosh.app,tinypng.com");
  await ready(page);
  await expect(page.locator("h1:visible")).toHaveText("Comparison");
  await expect(page.locator(".cmp thead th")).toHaveText([/Squoosh/, /TinyPNG/]);
  const rows = await page.locator(".cmp tbody th").allTextContents();
  /* Neither project has a repository verdict, so that row is not drawn. */
  expect(rows).toEqual(["What it does", "Price", "Source", "Last verified", "Tags", "Differs in"]);
  await expect(page.locator(".cmp tbody tr").last()).toContainText("Where it runs, where the data lives");
  expect(await overflow(page)).toBeLessThanOrEqual(0);
  expect(errors).toEqual([]);
});

test("more than three, or unknown keys, are dropped", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const k = await page.evaluate(() => window.LINKS.slice(0, 5).map(d => d._k));
  await page.goto("/?cmp=" + ["nope.example"].concat(k).join(","));
  await ready(page);
  await expect(page.locator(".cmp thead th")).toHaveCount(3);
});

test("Compare on two records, then the tray, opens the comparison", async ({ page }) => {
  await page.goto("/?cat=diller");
  await ready(page);
  const recs = page.locator("#list .rec");
  const keys = [await recs.nth(0).getAttribute("data-k"), await recs.nth(1).getAttribute("data-k")];
  for (const i of [0, 1]) {
    await recs.nth(i).hover();
    await recs.nth(i).locator("[data-cmp]").click();
    await expect(recs.nth(i).locator("[data-cmp]")).toHaveAttribute("aria-pressed", "true");
  }
  await expect(page.locator("#tray")).toBeVisible();
  await page.locator("#tray [data-cmpgo]").click();
  await expect(page.locator(".cmp thead th")).toHaveCount(2);
  expect(new URL(page.url()).searchParams.get("cmp")).toBe(keys.join(","));
  await expect(page.locator("#tray")).toBeHidden();
  /* ✕ takes one out */
  await page.locator(".cmp [data-cmpoff]").first().click();
  await expect(page.locator(".cmp thead th")).toHaveCount(1);
});

/* The page says "add one more"; the entry already there used to be dropped. */
test("a comparison left with one entry takes the next one picked", async ({ page }) => {
  await page.goto("/?cmp=junit.org");
  await ready(page);
  await expect(page.locator(".cmppage .lede")).toContainText("Add one more");
  await expect(page.locator("#tray")).toBeHidden();
  await page.locator(".crumb [data-home]").click();
  await expect(page.locator("#tray")).toContainText("Compare (1)");
  await page.locator("#q").fill("squoosh");
  const rec = page.locator('#list .rec[data-k="squoosh.app"]');
  await rec.hover();
  await rec.locator("[data-cmp]").click();
  await page.locator("#tray [data-cmpgo]").click();
  await expect(page.locator(".cmp thead th")).toHaveText([/JUnit/, /Squoosh/]);
  /* taking out the last one leaves nothing picked */
  await page.locator(".cmp [data-cmpoff]").first().click();
  await page.locator(".cmp [data-cmpoff]").first().click();
  await expect(page.locator("#tray")).toBeHidden();
});

test("a picked Compare button says that the next press removes the entry", async ({ page }) => {
  await page.goto("/?q=squoosh");
  await ready(page);
  const rec = page.locator('#list .rec[data-k="squoosh.app"]'), b = rec.locator("[data-cmp]");
  await rec.hover();
  await b.click();
  /* the name stays put, aria-pressed carries the state (as on the save star) */
  await expect(b).toHaveAttribute("aria-label", "Compare Squoosh");
  await expect(b).toHaveAttribute("title", "Remove Squoosh from the comparison");
  await page.locator("[data-cmpclear]").click();
  await expect(b).toHaveAttribute("title", "Compare Squoosh");
});

test("Ctrl-click on Compare opens the comparison in a new tab", async ({ page, context, isMobile }) => {
  test.skip(isMobile, "no modifier keys on a phone");
  await page.goto("/?q=squoosh");
  await ready(page);
  const rec = page.locator('#list .rec[data-k="squoosh.app"]');
  await rec.hover();
  await rec.locator("[data-cmp]").click();
  const [tab] = await Promise.all([context.waitForEvent("page"), page.locator("#tray [data-cmpgo]").click({ modifiers: ["ControlOrMeta"] })]);
  await expect(tab).toHaveURL(/\?cmp=squoosh\.app$/);
  await expect(page).toHaveURL(/\?q=squoosh$/);
});

test("a row no entry has a value for is not drawn; one value is enough to draw it", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  const [without, withRepo] = await page.evaluate(() => {
    const k = f => window.LINKS.filter(f).map(d => d._k);
    return [k(d => !d.hs).slice(0, 2), k(d => d.hs).slice(0, 1)];
  });
  const names = async keys => {
    await page.goto("/?cmp=" + keys.map(encodeURIComponent).join(","));
    await ready(page);
    for (const r of await page.locator(".cmp tbody tr").all())
      expect((await r.locator("td").allTextContents()).some(t => t !== "—")).toBe(true);
    return page.locator(".cmp tbody th").allTextContents();
  };
  expect(await names(without)).not.toContain("Repository");
  expect(await names(without.concat(withRepo))).toContain("Repository");
});

test("phone: two entries fit side by side with the row name above them", async ({ page, isMobile }) => {
  test.skip(!isMobile, "phone layout");
  await page.goto("/?cmp=squoosh.app,tinypng.com");
  await ready(page);
  const m = await page.evaluate(() => {
    const box = s => document.querySelector(s).getBoundingClientRect(), w = document.querySelector(".cmpwrap");
    return { fits: w.scrollWidth <= w.clientWidth, th: box(".cmp tbody th").bottom, td: box(".cmp tbody td").top,
      right: box(".cmp tbody td:last-child").right, wrap: w.getBoundingClientRect().right };
  });
  expect(m.fits).toBe(true);
  expect(m.right).toBeLessThanOrEqual(m.wrap + 0.5);
  expect(m.td).toBeGreaterThanOrEqual(m.th - 0.5);
  /* the table keeps its roles although its rows are laid out as grids */
  await expect(page.getByRole("rowheader", { name: "Price" })).toBeVisible();
  await expect(page.getByRole("columnheader")).toHaveCount(2);
});

test("phone: with three entries the row names are sticky, the columns snap, the last one scrolls clear of the fade", async ({ page, isMobile }) => {
  test.skip(!isMobile, "phone layout");
  await page.goto("/");
  await ready(page);
  const third = await page.evaluate(() => window.LINKS[0]._k);
  await page.goto("/?cmp=squoosh.app,tinypng.com," + encodeURIComponent(third));
  await ready(page);
  const st = await page.evaluate(() => ({
    pos: getComputedStyle(document.querySelector(".cmp tbody th")).position,
    snap: getComputedStyle(document.querySelector(".cmpwrap")).scrollSnapType,
    scrolls: document.querySelector(".cmpwrap").scrollWidth > document.querySelector(".cmpwrap").clientWidth,
  }));
  expect(st.pos).toBe("sticky");
  expect(st.snap).toContain("x");
  expect(st.scrolls).toBe(true);
  const end = await page.evaluate(() => {
    const w = document.querySelector(".cmpwrap");
    w.scrollLeft = w.scrollWidth;
    const r = s => document.querySelector(s).getBoundingClientRect();
    return { gap: r(".cmpwrap").right - r(".cmp tbody td:last-child").right, name: r(".cmp tbody th").left - r(".cmpwrap").left };
  });
  expect(end.gap).toBeGreaterThanOrEqual(23);
  expect(end.name).toBeGreaterThanOrEqual(-0.5);
  expect(await overflow(page)).toBeLessThanOrEqual(0);
});

test("keys named like Object properties are unknown keys, not a crash", async ({ page }) => {
  const errors = watchErrors(page);
  for (const bad of ["constructor", "__proto__", "toString"]) {
    await page.goto("/?cmp=" + bad + "&list=" + bad);
    await ready(page);
    await expect(page.locator("#list")).toBeVisible();
  }
  expect(errors).toEqual([]);
});
