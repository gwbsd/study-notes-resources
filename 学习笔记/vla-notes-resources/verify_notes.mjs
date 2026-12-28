import path from 'node:path';
import fs from 'node:fs/promises';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const modules = path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const require = createRequire(path.join(modules, '_entry.cjs'));
const { chromium } = require('playwright');
const browser = await chromium.launch({channel:'msedge', headless:true});
const results = [];
try {
  for (const viewport of [{width:1440,height:1000}, {width:390,height:844}]) {
    const page = await browser.newPage({viewport, deviceScaleFactor:1});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(pathToFileURL(path.join(path.dirname(here), 'VLA入门学习笔记.html')).href);
    await page.evaluate(async () => {
      document.querySelectorAll('img').forEach(img => img.loading = 'eager');
      await Promise.all([...document.images].map(img => img.decode()));
      await document.fonts.ready;
    });
    const report = await page.evaluate(() => ({
      title:document.title,
      width:innerWidth,
      documentWidth:document.documentElement.scrollWidth,
      images:[...document.images].map(img => ({alt:img.alt,loaded:img.complete && img.naturalWidth > 0})),
      brokenAnchors:[...document.querySelectorAll('a[href^="#"]')].filter(a => !document.querySelector(a.hash)).length,
      questions:document.querySelectorAll('main details').length
    }));
    if (report.documentWidth > viewport.width || report.images.some(img => !img.loaded) || report.brokenAnchors || errors.length) {
      throw new Error(JSON.stringify({report,errors}));
    }
    await page.screenshot({path:path.join(here, `preview-${viewport.width}-top.png`)});
    if (viewport.width <= 1080) await page.locator('.toc summary').click();
    await page.locator('a[href="#section-7"]').click();
    await page.locator('#section-7').scrollIntoViewIfNeeded();
    await page.screenshot({path:path.join(here, `preview-${viewport.width}-recall.png`)});
    await page.locator('main details summary').first().click();
    if (!await page.locator('main details').first().evaluate(el => el.open)) throw new Error('Review answer did not open');
    await page.screenshot({path:path.join(here, `preview-${viewport.width}-questions.png`)});
    results.push({...report, errors, disclosure:'passed'});
    await page.close();
  }
  await fs.writeFile(path.join(here,'verification.json'),JSON.stringify(results,null,2));
  console.log(JSON.stringify(results,null,2));
} finally {
  await browser.close();
}
