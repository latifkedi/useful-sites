// The roadmap pages (k/harita/, k/en/roadmap/): the same static-page rules as
// the others, plus harita.js -- the one script a static page loads -- which
// adds the done ticks, the progress line, open-all and #topic links.
const { test, expect } = require("@playwright/test");
const { watchErrors, overflow } = require("./helpers");

for (const url of ["/k/harita/index.html", "/k/harita/on-yuz.html", "/k/en/roadmap/index.html",
                   "/k/en/roadmap/cyber-security.html"]) {
  test(url + ": shared stylesheet, one h1, no sideways scroll, clean console", async ({ page, request }) => {
    const errors = watchErrors(page);
    const html = await (await request.get(url)).text();
    expect(html).not.toContain("<style");
    expect(html).toMatch(/<link rel="stylesheet" href="(\.\.\/)+style\.css\?v=[0-9a-f]{8}">/);
    await page.goto(url);
    await expect(page.locator("h1:visible")).toHaveCount(1);
    expect(await overflow(page)).toBeLessThanOrEqual(0);
    expect(errors).toEqual([]);
  });
}

test("a topic ticked done is counted and survives a reload", async ({ page }) => {
  const errors = watchErrors(page);
  await page.goto("/k/en/roadmap/frontend.html");
  const prog = page.locator(".rm-prog");
  await expect(prog).toBeVisible();
  await expect(prog).toContainText(/^0 of \d+ topics done/);
  const topic = page.locator("details.rm-t").first();
  await topic.locator("summary").click();
  await topic.locator(".rm-done").click();
  await expect(topic).toHaveClass(/done/);
  await expect(prog).toContainText(/^1 of \d+ topics done/);
  await page.reload();
  await expect(page.locator("details.rm-t").first()).toHaveClass(/done/);
  await expect(page.locator(".rm-prog")).toContainText(/^1 of/);
  expect(errors).toEqual([]);
});

/* Both languages of a roadmap share their ticks, and either may be open twice.
   A page used to write back the list it had loaded, erasing the other's. */
test("ticks made in two open pages of the same roadmap are all kept", async ({ page, context }) => {
  await page.goto("/k/en/roadmap/frontend.html");
  const other = await context.newPage();
  await other.goto("/k/harita/on-yuz.html");
  const tick = async (p, n) => {
    await p.locator("details.rm-t").nth(n).locator("summary").click();
    await p.locator("details.rm-t").nth(n).locator(".rm-done").click();
  };
  await tick(page, 0);
  await expect(other.locator("details.rm-t").first()).toHaveClass(/done/);
  await tick(other, 1);
  await expect(page.locator(".rm-prog")).toContainText(/^2 of/);
  await page.reload();
  await expect(page.locator(".rm-prog")).toContainText(/^2 of/);
  await expect(page.getByRole("progressbar", { name: /^2 of/ })).toBeVisible();
});

test("a #topic link opens that topic", async ({ page }) => {
  await page.goto("/k/harita/devops.html#k8s");
  await expect(page.locator("details#k8s")).toHaveAttribute("open", "");
  await expect(page.locator("details#k8s .rm-done")).toBeVisible();
});

test("open all opens every topic", async ({ page }) => {
  await page.goto("/k/en/roadmap/backend.html");
  await page.getByRole("button", { name: "Open all" }).click();
  const n = await page.locator("details.rm-t").count();
  await expect(page.locator("details.rm-t[open]")).toHaveCount(n);
});

test("a directory resource links to its entry on the heading page", async ({ page }) => {
  await page.goto("/k/en/roadmap/ai-engineer.html#rag");
  await page.locator("details#rag .rm-r .desc a").first().click();
  await expect(page).toHaveURL(/\/k\/en\/[a-z_]+\.html#[a-z0-9-]+$/);
  const id = new URL(page.url()).hash.slice(1);
  await expect(page.locator("#" + id)).toBeInViewport();
});

test("the app footer links to the roadmaps", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator('#foot-t a[href="k/en/roadmap/index.html"]')).toHaveCount(1);
});
