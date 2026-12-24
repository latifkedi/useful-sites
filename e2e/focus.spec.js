// Where the keyboard is after a click, what a screen reader is told, and the
// smaller reach questions: touch targets, single-key shortcuts, theme, print.
const { test, expect } = require("@playwright/test");
const { ready } = require("./helpers");

/* Every draw rewrites #list and #nav; the control just used was gone and
   focus fell to BODY, the top of the page. */
const active = page => page.evaluate(() => {
  const a = document.activeElement;
  return a.id || a.dataset.tag || a.dataset.save || a.dataset.cat || a.tagName;
});

test("filtering and sorting give focus back to the same control", async ({ page }) => {
  await page.goto("/?cat=web");
  await ready(page);
  const chip = page.locator(".tb .chip[data-tag]").first();
  const tag = await chip.getAttribute("data-tag");
  await chip.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/tag=/);
  expect(await active(page)).toBe(tag);
  await page.locator("#pickbtn").focus();
  await page.keyboard.press("Enter");
  expect(await active(page)).toBe("pickbtn");
  await page.locator("#sort").focus();
  await page.locator("#sort").selectOption("az");
  expect(await active(page)).toBe("sort");
});

test("a new view takes focus into the content and is read out", async ({ page }) => {
  await page.goto("/?cat=web");
  await ready(page);
  const live = page.locator("#live");
  await page.locator("#list [data-perma]").nth(1).click();
  await expect(page).toHaveURL(/\?e=/);
  expect(await active(page)).toBe("list");
  await expect(live).toHaveText(await page.locator("#list h1").textContent());
  await page.goBack();
  await expect(page.locator("#list h1")).toHaveText("Web & Frontend");
  expect(await active(page)).toBe("list");
  await expect(live).toContainText("Web & Frontend");
  await expect(live).toContainText("links");
});

test("the side column and the command palette leave focus in the new view", async ({ page, isMobile }) => {
  test.skip(isMobile, "no side column, no hardware keyboard");
  await page.goto("/?cat=web");
  await ready(page);
  await page.locator("#nav [data-cat=css]").focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/cat=css/);
  expect(await active(page)).toBe("list");
  await page.keyboard.press("Control+k");
  await page.locator("#pal-q").fill("Security");
  await page.locator("#pal-list [role=option]").first().click();
  await expect(page.locator("#pal")).toBeHidden();
  await page.waitForTimeout(100);
  expect(await active(page)).toBe("list");
});

test("typing keeps the caret in the search box and reads the count", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.locator("#q").pressSequentially("docker");
  expect(await active(page)).toBe("q");
  await expect(page.locator("#live")).toContainText("results for “docker”");
});

/* The trimmed query was written back on every key: the space was eaten and
   "machine learning" came out as "machinelearning". */
test("a space typed in the search box stays", async ({ page }) => {
  await page.goto("/");
  await ready(page);
  await page.locator("#q").pressSequentially("machine learning");
  await expect(page.locator("#q")).toHaveValue("machine learning");
  await expect(page.locator("#live")).toContainText("results for “machine learning”");
});

test("a card's tags are links: one Tab stop, arrows between them, a new tab on Ctrl", async ({ page, context, isMobile }) => {
  await page.goto("/?cat=web");
  await ready(page);
  const tags = page.locator("#list .rec").filter({ has: page.locator(".itags a:nth-child(2)") }).first().locator(".itags a");
  const t = await tags.first().getAttribute("data-tag");
  await expect(tags.first()).toHaveAttribute("href", "?tag=" + encodeURIComponent(t));
  expect(await tags.evaluateAll(l => l.filter(a => a.tabIndex === 0).length)).toBe(1);
  await tags.first().focus();
  await page.keyboard.press("ArrowRight");
  await expect(tags.nth(1)).toBeFocused();
  if (!isMobile) {
    const [tab] = await Promise.all([context.waitForEvent("page"), tags.first().click({ modifiers: ["ControlOrMeta"] })]);
    expect(decodeURIComponent(tab.url())).toContain("?tag=" + t);
    await tab.close();
  }
  await expect(page).toHaveURL(/\?cat=web$/);
  await tags.first().focus();
  await page.keyboard.press("Enter");
  await expect.poll(() => decodeURIComponent(page.url())).toContain("cat=web&tag=" + t);
  expect(await active(page)).toBe(t);
});

test("the fourth entry for a comparison is refused where it can be seen", async ({ page }) => {
  await page.goto("/?cat=web");
  await ready(page);
  for (let i = 0; i < 4; i++) await page.locator("#list .cmpb").nth(i).click();
  await expect(page.locator("#tray")).toContainText("Up to 3 entries can be compared");
  await expect(page.locator("#list .cmpb[aria-pressed=true]")).toHaveCount(3);
  await page.locator("#list .cmpb").nth(0).click();
  await expect(page.locator("#tray")).not.toContainText("Up to 3");
});

test("single-key shortcuts can be switched off and stay off", async ({ page, isMobile }) => {
  test.skip(isMobile, "no hardware keyboard on the phone profile");
  await page.goto("/");
  await ready(page);
  await page.keyboard.press("?");
  await page.locator("#kbh-on").uncheck();
  await page.keyboard.press("Escape");
  await page.reload();
  await ready(page);
  for (const k of ["/", "r", "?", "j"]) await page.keyboard.press(k);
  expect(await active(page)).not.toBe("q");
  await expect(page.locator("#kbh")).toBeHidden();
  await expect(page).toHaveURL(/\/$/);
  await page.keyboard.press("Control+k");
  await expect(page.locator("#pal")).toBeVisible();
});

test("with storage refused, switching the single-key shortcuts off still works for the visit", async ({ page, isMobile }) => {
  test.skip(isMobile, "no hardware keyboard on the phone profile");
  await page.addInitScript(() => {
    Storage.prototype.getItem = () => { throw new Error("denied") };
    Storage.prototype.setItem = () => { throw new Error("denied") };
  });
  await page.goto("/");
  await ready(page);
  await page.keyboard.press("?");
  await page.locator("#kbh-on").uncheck();
  await page.keyboard.press("Escape");
  await page.keyboard.press("/");
  expect(await active(page)).not.toBe("q");
  await page.evaluate(() => document.activeElement.blur());
  await page.keyboard.press("?");
  await expect(page.locator("#kbh")).toBeHidden();
});

test("Escape in the search box: the next Tab goes on from there, not from the top", async ({ page, isMobile }) => {
  test.skip(isMobile, "no hardware keyboard on the phone profile");
  await page.goto("/");
  await ready(page);
  await page.locator("#q").focus();
  await page.keyboard.press("Tab");
  const next = await active(page);
  await page.goto("/?q=docker");
  await ready(page);
  await page.locator("#q").focus();
  await page.keyboard.press("Escape");
  await page.keyboard.press("Tab");
  expect(await active(page)).toBe(next);
});

test("the theme chosen in the app holds on the static pages", async ({ page, browser }) => {
  await page.goto("/");
  await ready(page);
  await page.evaluate(() => document.querySelector("#theme").click());
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#121315");
  for (const u of ["/k/en/web.html", "/k/harita/on-yuz.html", "/k/en/about.html"]) {
    await page.goto(u);
    expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor), u).toBe("rgb(18, 19, 21)");
  }
  const ctx = await browser.newContext({ colorScheme: "dark" });
  const p = await ctx.newPage();
  await p.addInitScript(() => localStorage.setItem("theme", "light"));
  await p.goto(new URL("/k/en/web.html", page.url()).href);
  expect(await p.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe("rgb(243, 242, 238)");
  await ctx.close();
});

test("touch targets: page numbers and static heading links are at least 24 px", async ({ page, isMobile }) => {
  test.skip(!isMobile, "a touch question");
  const small = sel => page.locator(sel).evaluateAll(l => l.filter(e => {
    const r = e.getBoundingClientRect();
    return r.width && (r.height < 24 || r.width < 24);
  }).map(e => e.textContent.trim() + " " + e.getBoundingClientRect().height));
  await page.goto("/?cat=web");
  await ready(page);
  expect(await small(".pager button")).toEqual([]);
  expect(await small("#list .itags a")).toEqual([]);
  await page.goto("/k/en/web.html");
  expect(await small(".other a")).toEqual([]);
});

test("a printed roadmap carries every topic's links and no buttons", async ({ page }) => {
  await page.goto("/k/en/roadmap/frontend.html");
  await expect(page.locator(".rm-prog progress")).toBeVisible();
  await page.emulateMedia({ media: "print" });
  await page.evaluate(() => window.dispatchEvent(new Event("beforeprint")));
  const total = await page.locator(".rm-r a.name").count();
  expect(total).toBeGreaterThan(100);
  expect(await page.locator(".rm-r a.name").evaluateAll(l => l.filter(a => a.checkVisibility()).length)).toBe(total);
  expect(await page.locator(".rm-r a.name").first().evaluate(a => getComputedStyle(a, "::after").content)).toContain("http");
  for (const s of [".rm-tools", ".rm-done"]) await expect(page.locator(s).first()).toBeHidden();
  await page.evaluate(() => window.dispatchEvent(new Event("afterprint")));
  await expect(page.locator("details.rm-t[open]")).toHaveCount(0);
});
