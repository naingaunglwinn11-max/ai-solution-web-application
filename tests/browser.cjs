/* Run only with a disposable, local demo database and a test administrator. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { chromium, firefox, webkit } = require(process.env.PLAYWRIGHT_MODULE || "playwright");

const base = process.env.AI_TEST_BASE_URL || "http://127.0.0.1:5383";
const browserName = process.env.AI_TEST_BROWSER || "chromium";
const runLabel = process.env.AI_TEST_RUN || browserName;
const captures = process.env.AI_SCREENSHOT_DIR;
const axe = process.env.AI_AXE_PATH;
const widths = [320, 375, 390, 768, 820, 1024, 1440, 1920];
const pages = [
  "/", "/about", "/services", "/services/virtual-assistants", "/portfolio",
  "/portfolio/approval-workspace", "/blog", "/blog/choose-your-first-automation",
  "/gallery", "/events/automation-workshop", "/contact", "/reviews", "/search",
  "/privacy", "/admin/login",
];

async function go(page, route) {
  const response = await page.goto(base + route);
  assert.equal(response.status(), 200, route);
  await page.evaluate(() => document.fonts.ready);
}
async function checkWidth(page, width, route) {
  const layout = await page.evaluate(() => document.documentElement.scrollWidth);
  assert(layout <= width, `${route} overflow: ${layout} at ${width}`);
}
async function link(page, text) {
  await page.getByRole("link", { name: text, exact: true }).first().click();
}
async function contact(page, suffix) {
  await page.getByLabel("Full name").fill("Browser enquiry " + suffix);
  await page.getByLabel("Email", { exact: false }).fill(`browser-${suffix}@example.com`);
  await page.getByLabel("Country", { exact: false }).selectOption("United Kingdom");
  assert.equal(await page.getByLabel("Dial code", { exact: false }).inputValue(), "+44");
  await page.getByLabel("Phone number").fill("07700 900123");
  await page.getByLabel("Enquiry", { exact: false }).fill("Synthetic workplace workflow enquiry.");
  await page.getByRole("button", { name: "Save enquiry" }).click();
  assert.match(await page.getByRole("status").textContent(), /enquiry was saved/i);
}
async function signIn(page) {
  await go(page, "/admin/login");
  await page.getByLabel("Username").fill(process.env.AI_TEST_ADMIN_NAME || "portfolio-demo");
  await page.getByLabel("Password", { exact: false }).first().fill(process.env.AI_TEST_ADMIN_PASSWORD);
  await page.getByRole("button", { name: "Sign in" }).click();
  assert.equal(new URL(page.url()).pathname, "/admin/dashboard");
}
const serviceSlugs = [
  "workflow-automation", "virtual-assistants", "rapid-prototyping", "secure-systems",
  "analytics-insights", "integration-deployment",
];

async function checkServiceIndex(page, viewport) {
  const index = page.locator("[data-services]");
  const options = index.locator(".service-option");
  const switches = index.locator(".service-chooser button");
  const mobile = viewport <= 880;
  assert.equal(await options.count(), 6);
  const frame = options.first().locator(".service-frame");
  const initial = await frame.boundingBox();
  if (!mobile) {
    await switches.first().focus();
    await page.keyboard.press("ArrowDown");
    assert.equal(await switches.nth(1).getAttribute("aria-expanded"), "true");
    assert(await switches.nth(1).evaluate(el => el === document.activeElement));
  }
  for (const [i, slug] of serviceSlugs.entries()) {
    const option = options.nth(i);
    if (mobile) {
      if ((await option.getAttribute("open")) === null) await option.locator("summary").click();
    } else {
      await switches.nth(i).click();
      assert.equal(await switches.nth(i).getAttribute("aria-expanded"), "true");
    }
    const active = index.locator(".service-option[open]");
    assert.equal(await active.count(), 1);
    assert.equal(await active.locator("a").getAttribute("href"), `/services/${slug}`);
    const photo = active.locator("img");
    await photo.evaluate(img => img.decode());
    assert.match(await photo.evaluate(img => img.currentSrc), new RegExp(`/s0${i+1}-`));
    const dimensions = await active.locator(".service-frame").boundingBox();
    assert(Math.abs(initial.height - dimensions.height) < 2, slug);
    await checkWidth(page, viewport, slug);
  }
}

async function checkToolbar(page, selector, expectedHeight) {
  const controls = await page.locator(selector).evaluate(form => {
    const measures = el => {
      const rect = el.getBoundingClientRect();
      return { height: rect.height, top: rect.top, bottom: rect.bottom };
    };
    return {
      labels: [...form.querySelectorAll("label:not(.sr-only)")].map(measures),
      controls: [...form.querySelectorAll("input:not([type=hidden]), select, button")].map(el => ({
        ...measures(el), native: el.tagName === "SELECT", appearance: getComputedStyle(el).appearance,
      })),
    };
  });
  assert(controls.controls.length >= 2);
  for (const control of controls.controls) {
    assert.equal(Math.round(control.height), expectedHeight, selector);
    if (control.native) assert.equal(control.appearance, "none");
  }
  const fieldRows = new Map();
  for (const field of controls.controls) {
    const row = Math.round(field.bottom);
    fieldRows.set(row, (fieldRows.get(row) || 0) + 1);
  }
  assert([...fieldRows.values()].some(count => count >= 2), `No controls share a baseline in ${selector}`);
  if (fieldRows.size === 1 && controls.labels.length > 1) {
    assert(Math.abs(controls.labels[0].top - controls.labels[1].top) < 1, selector);
  }
}

async function screenshot(page, name) {
  if (!captures) return;
  await page.evaluate(() => Promise.all([...document.images].filter(img => img.hasAttribute("src")).map(img => { img.loading = "eager"; return img.decode(); })));
  await page.screenshot({ path: `${captures}/${name}.png`, fullPage: !["home", "navigation", "search", "mobile-home"].includes(name), animations: "disabled" });
}

(async () => {
  assert.equal(new URL(base).hostname, "127.0.0.1", "Use an isolated local demo application.");
  assert(process.env.AI_TEST_ADMIN_PASSWORD, "An isolated test administrator password is required.");
  if (captures) fs.mkdirSync(captures, { recursive: true });
  const browser = await { chromium, firefox, webkit }[browserName].launch(
    process.env.AI_CHROME_PATH && browserName === "chromium" ? { executablePath: process.env.AI_CHROME_PATH } : {}
  );
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();
    page.setDefaultTimeout(8500);
    const errors = [];
    const broken = new Set();
    page.on("pageerror", err => errors.push(err.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    page.on("response", response => {
      if (response.status() >= 400) broken.add(`${response.status()} ${new URL(response.url()).pathname}`);
    });
    const sizeChecks = browserName === "chromium" ? widths : [390, 1440];
    const visitedLinks = new Set();
    for (const width of sizeChecks) {
      await page.setViewportSize({ width, height: 900 });
      for (const route of pages) {
        await go(page, route);
        await checkWidth(page, width, route);
        if (width === 1440) {
          for (const href of await page.locator("a[href^='/']").evaluateAll(links => links.map(a => a.getAttribute("href")))) {
            visitedLinks.add(href);
          }
        }
      }
    }
    for (const listPage of ["/portfolio?page=2", "/blog?page=2", "/blog?page=3"]) {
      await go(page, listPage);
      for (const href of await page.locator("main a[href^='/']").evaluateAll(links => links.map(a => a.getAttribute("href")))) {
        visitedLinks.add(href);
      }
    }
    const details = [...visitedLinks].filter(href => /^\/(services|portfolio|blog|events)\/[^/?]+$/.test(href));
    for (const width of [390, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      for (const href of details) {
        await go(page, href);
        await checkWidth(page, width, href);
        assert.equal(await page.locator("main h1").count(), 1, href);
      }
    }
    for (const href of visitedLinks) {
      assert((await context.request.get(base + href)).ok(), href);
    }
    await go(page, "/");
    await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
    assert(await page.getByRole("link", { name: "Skip to content" }).evaluate(el => el === document.activeElement));
    await page.keyboard.press("Enter");
    assert(await page.locator("main").evaluate(el => el === document.activeElement));

    await go(page, "/");
    await checkServiceIndex(page, 1440);
    await page.setViewportSize({ width: 390, height: 844 });
    await go(page, "/services");
    await checkServiceIndex(page, 390);
    await page.setViewportSize({ width: 1440, height: 900 });
    await go(page, "/services?category=Governance");
    assert.equal(await page.locator("#catalog-services .service-option").count(), 1);
    assert.equal(await page.locator("#catalog-services .service-option a").getAttribute("href"), "/services/secure-systems");
    await go(page, "/services?q=no-matching-service");
    assert(await page.getByText("No matching results.", { exact: false }).isVisible());
    await go(page, "/");
    const solutionsMenu = page.locator(".nav-drop").first();
    const solutionsToggle = solutionsMenu.locator("summary");
    await solutionsToggle.focus();
    await page.keyboard.press("Enter");
    await solutionsMenu.getByRole("link", { name: "All solutions" }).waitFor();
    const panel = solutionsMenu.locator(".nav-panel");
    assert(await panel.evaluate(el => [...el.querySelectorAll("a")].every(a => getComputedStyle(a).textDecorationLine === "none")));
    const bounds = await panel.boundingBox();
    assert(bounds.x >= 0 && bounds.x + bounds.width <= 1440);

    await solutionsMenu.getByRole("link", { name: "All solutions" }).focus();
    await page.keyboard.press("Escape");
    assert(await solutionsToggle.evaluate(el => el === document.activeElement));
    assert.equal(await solutionsMenu.getAttribute("open"), null);
    await solutionsToggle.click();
    await page.mouse.click(20, 420);
    assert.equal(await solutionsMenu.getAttribute("open"), null);

    const searchLink = page.getByRole("link", { name: "Search", exact: true });
    await searchLink.click();
    const searchDialog = page.getByRole("dialog", { name: "Search AI Solutions" });
    await searchDialog.getByLabel("Search the site").fill("automation");
    await searchDialog.getByRole("button", { name: "Search", exact: true }).click();
    await searchDialog.getByRole("heading", { name: "Solutions", exact: true }).waitFor();
    await searchDialog.getByRole("link", { name: "Open full results" }).waitFor();
    await checkToolbar(page, "#site-search .filters", 48);
    await page.keyboard.press("Escape");
    await searchDialog.waitFor({ state: "hidden" });
    assert(await searchLink.evaluate(el => el === document.activeElement));

    await page.emulateMedia({ reducedMotion: "reduce" });
    const assistant = page.locator("#assistant-demo");
    for (const [scenario, reply] of [["Knowledge", /approved policies/], ["Approvals", /routing rules/],
                                    ["Prototyping", /core user journey/], ["Business insights", /meaningful KPIs/]]) {
      const trigger = assistant.getByRole("button", { name: scenario });
      await trigger.click();
      await assistant.getByText(reply).waitFor();
      assert.equal(await trigger.getAttribute("aria-pressed"), "true");
    }
    await assistant.getByRole("button", { name: "Reset" }).click();
    assert.equal(await assistant.locator("[data-assistant-output]").textContent(), "");
    await page.emulateMedia({ reducedMotion: "no-preference" });

    await go(page, "/gallery");
    const galleryFirst = page.getByRole("link", { name: /Enlarge image/ }).first();
    await galleryFirst.click();
    const gallery = page.getByRole("dialog", { name: "Image viewer" });
    await gallery.locator("figcaption").getByText(/1 of/).waitFor();
    await page.keyboard.press("ArrowRight");
    await gallery.locator("figcaption").getByText(/2 of/).waitFor();
    await gallery.getByRole("button", { name: "Previous image" }).click();
    await gallery.locator("figcaption").getByText(/1 of/).waitFor();
    await page.keyboard.press("Escape");
    await gallery.waitFor({ state: "hidden" });
    assert(await galleryFirst.evaluate(el => el === document.activeElement));

    await go(page, "/");
    await page.getByRole("link", { name: /Explore solutions/ }).click();
    await page.locator("main").getByRole("link", { name: "Explore AI Workflow Automation", exact: true }).click();
    await link(page, "Discuss this with us");
    await contact(page, runLabel);
    await go(page, "/portfolio");
    await page.getByLabel("Category").selectOption("Analytics");
    await page.getByRole("button", { name: "Apply filters" }).click();
    assert.equal(new URL(page.url()).searchParams.get("category"), "Analytics");
    await link(page, "Predictive Analytics Dashboard");
    await link(page, "Data Analytics & Insights");
    await go(page, "/blog");
    assert.equal(await page.locator(".editorial-feature h2 a").evaluate(el => getComputedStyle(el).textDecorationLine), "none");
    await checkToolbar(page, ".filters-catalog", 48);
    await page.getByLabel("Search insights").fill("trustworthy");
    await page.getByRole("button", { name: "Apply filters" }).click();
    await link(page, "Design a trustworthy employee assistant");
    assert(await page.getByRole("heading", { name: "Related articles" }).isVisible());

    await go(page, "/reviews");
    await page.getByLabel("Name", { exact: false }).first().fill("Browser Reviewer " + runLabel);
    await page.getByLabel("Email (private)").fill(`review-${runLabel}@example.com`);
    await page.getByRole("radio", { name: "5 of 5 stars", exact: true }).check();
    await page.getByLabel("Review", { exact: false }).last().fill("Synthetic browser feedback " + runLabel);
    await page.getByRole("button", { name: "Submit for moderation" }).click();
    assert.match(await page.getByRole("status").textContent(), /pending moderation/i);
    assert.equal(await page.getByText("Synthetic browser feedback " + runLabel).count(), 0);
    await signIn(page);
    await link(page, "Open review queue");
    await link(page, "Browser Reviewer " + runLabel);
    const reviewRoute = new URL(page.url()).pathname;
    await page.getByRole("button", { name: "Approve", exact: true }).click();
    await go(page, "/reviews");
    assert(await page.getByText("Synthetic browser feedback " + runLabel).isVisible());
    assert.equal(await page.getByText(`review-${runLabel}@example.com`).count(), 0);
    await go(page, reviewRoute);
    await page.getByRole("button", { name: "Unpublish", exact: true }).click();
    await go(page, "/reviews");
    assert.equal(await page.getByText("Synthetic browser feedback " + runLabel).count(), 0);

    await go(page, "/admin/dashboard");
    await checkToolbar(page, ".filters-enquiries", 44);
    assert(await page.getByRole("table", { name: "Enquiries", exact: true }).isVisible());
    await page.getByLabel("Search enquiries").fill("Browser enquiry " + runLabel);
    await page.getByRole("button", { name: "Filter", exact: true }).click();
    await link(page, "Browser enquiry " + runLabel);
    const enquiryRoute = new URL(page.url()).pathname;
    assert(await page.getByText("+447700900123", { exact: true }).isVisible());
    await page.getByLabel("Update status").selectOption("resolved");
    await page.getByRole("button", { name: "Save status" }).click();
    await page.reload();
    assert.equal(await page.getByLabel("Update status").inputValue(), "resolved");

    await page.setViewportSize({ width: 390, height: 844 });
    await go(page, "/");
    const nav = page.getByRole("navigation", { name: "Main navigation" });
    const menu = nav.getByRole("button", { name: "Menu" });
    await menu.click();
    await nav.locator(".nav-drop summary").first().click();
    await nav.getByRole("link", { name: "Search", exact: true }).click();
    const mobileSearch = page.getByRole("dialog", { name: "Search AI Solutions" });
    await mobileSearch.waitFor();
    await mobileSearch.getByRole("button", { name: "Close search" }).click();
    await mobileSearch.waitFor({ state: "hidden" });
    await nav.getByRole("link", { name: "Contact" }).focus();
    await page.keyboard.press("Escape");
    assert.equal(await menu.getAttribute("aria-expanded"), "false");
    assert(await menu.evaluate(el => el === document.activeElement));
    await menu.click();
    await nav.getByRole("link", { name: "Contact" }).click();
    await contact(page, runLabel + "-mobile");
    for (const width of sizeChecks) {
      await page.setViewportSize({ width, height: 900 });
      for (const route of ["/admin/dashboard", "/admin/reviews", enquiryRoute]) {
        await go(page, route);
        await checkWidth(page, width, route);
      }
    }

    if (axe) {
      const reports = [];
      await page.setViewportSize({ width: 1440, height: 900 });
      for (const route of ["/", "/services", "/services/virtual-assistants", "/portfolio", "/blog",
                            "/gallery", "/contact", "/reviews", "/admin/login", "/admin/dashboard", enquiryRoute]) {
        await go(page, route);
        await page.evaluate(fs.readFileSync(axe, "utf8"));
        const audit = await page.evaluate(() => window.axe.run({ runOnly: {
          type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"],
        }}));
        reports.push({ route, violations: audit.violations.map(issue => ({ rule: issue.id, nodes: issue.nodes.map(node => node.target) })) });
      }
      console.log("axe results:", JSON.stringify(reports));
      assert(reports.every(report => !report.violations.length), "axe reported violations");
    }

    if (captures) {
      await page.setViewportSize({ width: 1440, height: 900 });
      for (const [name, route] of [
        ["home", "/"], ["about", "/about"], ["solutions", "/services"], ["assistant-service", "/services/virtual-assistants"],
        ["case-studies", "/portfolio"], ["case-study", "/portfolio/approval-workspace"], ["insights", "/blog"],
        ["article", "/blog/choose-your-first-automation"], ["gallery", "/gallery"],
        ["contact", "/contact"], ["review-form", "/reviews"], ["admin-login", "/admin/login"],
        ["dashboard", "/admin/dashboard"], ["enquiry", enquiryRoute], ["moderation", "/admin/reviews"],
      ]) {
        await go(page, route);
        await screenshot(page, name);
      }
      await go(page, "/services");
      await page.locator(".service-chooser button").nth(1).click();
      await page.locator("#catalog-services").screenshot({ path: `${captures}/selected-service.png`, animations: "disabled" });
      await go(page, "/");
      await page.getByRole("link", { name: "Search", exact: true }).click();
      const shotSearch = page.getByRole("dialog", { name: "Search AI Solutions" });
      await shotSearch.getByLabel("Search the site").fill("automation");
      await shotSearch.getByRole("button", { name: "Search", exact: true }).click();
      await shotSearch.getByRole("link", { name: "Open full results" }).waitFor();
      await screenshot(page, "search");
      await go(page, "/");
      await page.locator(".nav-drop summary").first().click();
      await screenshot(page, "navigation");
      await page.keyboard.press("Escape");
      await page.locator("#assistant-demo").getByRole("button", { name: "Knowledge" }).click();
      await page.getByText(/approved policies/).waitFor();
      if (captures) await page.locator("#assistant-demo").screenshot({ path: `${captures}/assistant.png`, animations: "disabled" });
      await page.setViewportSize({ width: 390, height: 844 });
      await go(page, "/");
      await screenshot(page, "mobile-home");
      await go(page, "/blog");
      await checkToolbar(page, ".filters-catalog", 48);
      await page.locator(".filters-catalog").screenshot({ path: `${captures}/mobile-filters.png`, animations: "disabled" });
      await page.setViewportSize({ width: 1440, height: 900 });
      await go(page, "/admin/dashboard?status=resolved");
      await page.locator(".filters-enquiries").screenshot({ path: `${captures}/admin-filters.png`, animations: "disabled" });

    }
    assert.deepEqual(errors, []);
    assert.deepEqual([...broken], []);
    console.log(`${browserName}: six workflows plus navigation, search, six service selections, assistant and gallery checks passed, ${pages.length + 3} routes at ${sizeChecks.join(", ")} px, ${details.length} individual pages at mobile and desktop, ${visitedLinks.size} internal links, no page errors or failed requests.`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
