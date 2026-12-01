"use strict";

const assert = require("node:assert/strict");
const path = require("node:path");
const { chromium } = require("playwright");

const viewports = [[1920, 1080], [1440, 900], [1280, 800], [768, 1024], [390, 844]];
const base = process.env.DASHBOARD_URL || "http://127.0.0.1:8765/";
const output = process.env.DASHBOARD_SCREENSHOTS || "Build/DashboardScreenshots";

async function review(browser, width, height) {
  const page = await browser.newPage({viewport: {width, height}, reducedMotion: "reduce"});
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const response = page.waitForResponse(r => r.url().endsWith("/data.json"));
  await page.goto(base);
  const snapshot = await (await response).json();
  const dashboard = page.locator("#dashboard");
  await dashboard.waitFor({state: "visible"});
  const cjk = await page.evaluate(async () => {
    const faces = await document.fonts.load('16px "Dashboard CJK"', '规范分片');
    await document.fonts.ready;
    return faces.some(face => face.status === "loaded");
  });
  assert.ok(cjk, "The bundled Chinese font should load");
  await page.locator("#closed-plot .chart-line").waitFor();
  const size = await page.evaluate(() => [innerWidth, innerHeight, document.documentElement.scrollWidth]);
  assert.deepEqual(size, [width, height, width], "Viewport should have no horizontal overflow");
  if (width > 850) {
    const [left, right] = await Promise.all([
      page.locator("#closed-plot").boundingBox(), page.locator("#open-plot").boundingBox()
    ]);
    assert.equal(left.y, right.y, "Trajectory plot tops should align");
    assert.equal(left.height, right.height, "Trajectory plot baselines should align");
  }
  assert.equal(await page.locator(".atlas-root svg rect").count(), snapshot.total);
  assert.equal(await page.locator(".tile-open").count(), snapshot.open);
  assert.equal(await page.locator(".key-cells button").count(), snapshot.keys);
  assert.equal(await page.locator(".model-row").count(), snapshot.contributors.length);
  assert.match(await page.locator("#metrics").innerText(), new RegExp(snapshot.closed.toLocaleString("zh-CN")));
  await page.screenshot({path: path.join(output, width + "x" + height + ".png"), fullPage: true});
  if (process.env.DASHBOARD_REVIEW_PREVIEW === "1" && (width === 1440 || width === 390)) {
    const image = await page.screenshot({type: "jpeg", quality: 34});
    console.log("DASHBOARD_PREVIEW_" + width + " " + image.toString("base64"));
    if (width === 1440) {
      await page.locator("#trajectory").scrollIntoViewIfNeeded();
      const charts = await page.screenshot({type: "jpeg", quality: 34});
      console.log("DASHBOARD_PREVIEW_CHARTS " + charts.toString("base64"));
      await page.locator("#frontier-title").scrollIntoViewIfNeeded();
      const frontier = await page.screenshot({type: "jpeg", quality: 34});
      console.log("DASHBOARD_PREVIEW_FRONTIER " + frontier.toString("base64"));
      await page.evaluate(() => scrollTo(0, 0));
    }
  }

  const initialPath = await page.locator("#closed-plot .chart-line").getAttribute("d");
  const recent = page.getByRole("button", {name: "24 小时"});
  await recent.click();
  assert.equal(await recent.getAttribute("aria-pressed"), "true");
  if (Date.parse(snapshot.source.timestamp) - Date.parse(snapshot.history[0].timestamp) > 86_400_000) {
    assert.notEqual(await page.locator("#closed-plot .chart-line").getAttribute("d"), initialPath);
  }
  await page.getByRole("button", {name: "全周期"}).click();
  await page.locator("#closed-plot .point-target").first().focus();
  assert.equal(await page.locator("#closed-plot .chart-tip").isVisible(), true);
  await page.keyboard.press("Escape");
  assert.equal(await page.locator("#closed-plot .chart-tip").isVisible(), false);

  const openKey = snapshot.frontier.find(key => key.shards.length === 1) || snapshot.frontier[0];
  if (openKey) {
    const search = openKey.root + ":" + openKey.exponent;
    const cell = page.locator('[data-key="' + search + '"]');
    await cell.click();
    assert.equal(await cell.getAttribute("aria-pressed"), "true");
    assert.ok((await page.locator("#key-detail").innerText()).includes(openKey.shards[0]));
    await page.locator("#shard-details summary").click();
    await page.locator("#query").fill(search);
    assert.ok((await page.locator("#shard-rows").innerText()).includes(openKey.shards[0]));
  }
  assert.deepEqual(errors, []);
  console.log(width + " × " + height + ": charts, matrix, units, filters and focus passed");
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (const [width, height] of viewports) await review(browser, width, height);
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
