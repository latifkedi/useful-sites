// Small layout promises: the toolbar stays on one row on a wide screen,
// nothing sits on top of anything else on a phone, and static pages breathe
// under the header the way the app does.
const { test, expect } = require("@playwright/test");
const { ready } = require("./helpers");

test("wide screen: count and sort share the row with the filters, whatever the heading", async ({ page, isMobile }) => {
  test.skip(isMobile, "the phone strip scrolls instead");
  for (const lang of ["en", "tr"]) {
    await page.goto("/?cat=web&lang=" + lang);
    await ready(page);
    /* through the app's own Back/Forward handling: a page load per heading takes a minute */
    const [seen, bad] = await page.evaluate(lang => {
      const mid = s => { const r = document.querySelector(s).getBoundingClientRect(); return r.top + r.height / 2 };
      const cats = [...new Set(window.LINKS.map(d => d.cat))], heads = new Set(), bad = [];
      for (const c of cats) {
        history.pushState(null, "", "?cat=" + c + "&lang=" + lang);
        dispatchEvent(new PopStateEvent("popstate"));
        heads.add(document.querySelector("#list h1").textContent);
        if (Math.abs(mid("#filtb") - mid(".tb .sp")) > 4) bad.push(c);
      }
      return [heads.size, bad];
    }, lang);
    expect(seen).toBeGreaterThan(40);
    expect(bad, lang).toEqual([]);
  }
});

test("a quick filter left out for width is still in the Filter panel, and comes back with room", async ({ page, isMobile }) => {
  test.skip(isMobile, "the phone strip scrolls instead");
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/?cat=web");
  await ready(page);
  const left = page.locator(".tb .qf[hidden]");
  const n = await left.count();
  expect(n).toBeGreaterThan(0);
  /* the ones left out are the ones with the fewest results */
  const c = await page.evaluate(() => {
    const v = s => [...document.querySelectorAll(s)].map(b => +b.dataset.c);
    return [Math.max(...v(".tb .qf[hidden]")), Math.min(...v(".tb .qf[data-c]:not([hidden])"))];
  });
  expect(c[0]).toBeLessThanOrEqual(c[1]);
  const tag = await left.first().getAttribute("data-tag");
  await page.locator("#filtb").click();
  await expect(page.locator('#filt [data-tag="' + tag + '"]').first()).toBeVisible();
  await page.keyboard.press("Escape");
  await page.setViewportSize({ width: 700, height: 900 });
  await expect(left).toHaveCount(0);
});

test("phone: Clear filters has its own place at the end of the strip", async ({ page, isMobile }) => {
  test.skip(!isMobile, "phone layout");
  await page.setViewportSize({ width: 360, height: 740 });
  for (const lang of ["en", "tr"]) {
    await page.goto("/?cat=web&tag=javascript&pick=1&lang=" + lang);
    await ready(page);
    const clear = await page.locator(".clrf").boundingBox(), strip = await page.locator(".tchips").boundingBox();
    expect(clear.x - (strip.x + strip.width)).toBeGreaterThanOrEqual(6);
    expect(clear.x + clear.width).toBeLessThanOrEqual(360);
  }
});

test("phone: an active chip shows its ✕ when Start here is on too", async ({ page, isMobile }) => {
  test.skip(!isMobile, "phone layout");
  await page.setViewportSize({ width: 360, height: 740 });
  for (const lang of ["en", "tr"]) {
    await page.goto("/?cat=web&pick=1&lang=" + lang + "&tag=" + encodeURIComponent("açık-kaynak"));
    await ready(page);
    await expect(page.locator("#pickbtn")).toHaveAttribute("aria-pressed", "true");
    const x = await page.locator(".tchips .chip.on .x").boundingBox(), strip = await page.locator(".tchips").boundingBox();
    /* the last 22 px of the strip fade out */
    expect(x.x + x.width, lang).toBeLessThanOrEqual(strip.x + strip.width - 22);
  }
});

test("static pages leave room between the header line and the breadcrumb", async ({ page, isMobile }) => {
  for (const p of ["/k/en/web.html", "/k/en/about.html", "/k/en/path/index.html"]) {
    const res = await page.goto(p);
    if (!res.ok()) throw new Error(p + " " + res.status());
    const gap = await page.evaluate(() =>
      document.querySelector("main > *").getBoundingClientRect().top - document.querySelector("header.top").getBoundingClientRect().bottom);
    expect(gap, p).toBeGreaterThanOrEqual(isMobile ? 18 : 32);
  }
});
