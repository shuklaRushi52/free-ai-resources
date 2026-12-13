// Crisp screenshots of public web pages for B-roll, with Playwright driving your installed Chrome.
//
//   node capture.mjs URL OUT.png [--mode shot|full|readme] [--width 1920] [--height 1080] [--scale 2] [--dark]
//
//   shot    the first screen (viewport)
//   full    the whole page (capped at 12000 px tall)
//   readme  a GitHub README only: element capture of article.markdown-body (a full-page shot of GitHub
//           stops at the viewport height; see gotchas.md). Pan it with the FFmpeg recipe in recipes.md.
//
// Run from FVS_HOME/node (where playwright is installed) or set NODE_PATH to its node_modules.
// CHROME_PATH overrides the Chrome location. Cookie banners and chat widgets are hidden.
import { createRequire } from 'module';
import os from 'os';
import path from 'path';
import fs from 'fs';

const require = createRequire(path.join(process.env.FVS_HOME || path.join(os.homedir(), 'free-video-stack'), 'node', 'x.js'));
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const [url, out] = args;
if (!url || !out) { console.error('usage: node capture.mjs URL OUT.png [--mode shot|full|readme] [--dark]'); process.exit(1); }
const mode = opt('mode', 'shot');
const width = +opt('width', 1920), height = +opt('height', 1080), scale = +opt('scale', 2);
const dark = args.includes('--dark');

const defaultChrome = process.platform === 'win32'
  ? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  : '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
// Always pass Chrome explicitly: Playwright's bundled browser may be a different version or not downloaded.
const executablePath = process.env.CHROME_PATH || defaultChrome;
if (!fs.existsSync(executablePath)) { console.error(`Chrome not found at ${executablePath}; set CHROME_PATH`); process.exit(1); }

const browser = await chromium.launch({ executablePath, headless: true });
const ctx = await browser.newContext({
  viewport: { width, height }, deviceScaleFactor: scale, colorScheme: dark ? 'dark' : 'light',
});
const page = await ctx.newPage();
await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
try { await page.waitForLoadState('networkidle', { timeout: 15000 }); } catch {}
await page.addStyleTag({ content: `
  [id*="cookie" i], [class*="cookie" i], [id*="consent" i], [class*="consent" i], #onetrust-banner-sdk,
  .intercom-lightweight-app, #intercom-container, [class*="chat-widget" i] { display: none !important; }
  ::-webkit-scrollbar { display: none !important; } html { scrollbar-width: none !important; }` });
await page.waitForTimeout(1200);

if (mode === 'readme') {
  const el = page.locator('article.markdown-body').first();
  await el.screenshot({ path: out });
} else if (mode === 'full') {
  const h = Math.min(await page.evaluate(() => document.documentElement.scrollHeight), 12000);
  await page.setViewportSize({ width, height: h });
  await page.waitForTimeout(800);
  await page.screenshot({ path: out });
} else {
  await page.screenshot({ path: out });
}
console.log(JSON.stringify({ ok: true, out, title: await page.title(), url: page.url(), capturedAt: new Date().toISOString() }));
await browser.close();
