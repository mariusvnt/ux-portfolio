// The link preview image (public/og-image.png): the name in the title
// face on the page's off-white, with the colours and type from
// src/styles/tokens.css.
// usage: node scripts/og-image.mjs
import { readFile } from 'node:fs/promises';
import { chromium } from 'playwright';

const tokens = await readFile('src/styles/tokens.css', 'utf8');
const font = (await readFile('src/assets/fonts/syne-bold.woff2')).toString('base64');

const html = `<!doctype html>
<style>
  ${tokens}
  @font-face {
    font-family: "Syne";
    font-weight: 700;
    src: url(data:font/woff2;base64,${font}) format("woff2");
  }
  body {
    margin: 0;
    height: 100vh;
    display: grid;
    place-items: center;
    background: var(--off-white);
    color: var(--black);
    font: var(--share-title);
    letter-spacing: -0.01em;
  }
</style>
Marius Viennot`;

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: 'public/og-image.png' });
  console.log('public/og-image.png written');
} finally {
  await browser.close();
}
