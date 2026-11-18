// Headless Chrome check: screenshots (desktop 1440 and 1920, mobile 390, mobile dark) + console errors/exceptions/failed requests.
// Usage: node scripts/browser_check.mjs <url> <outPrefix>   e.g. node scripts/browser_check.mjs http://localhost:8765/ /tmp/shots/after
// Needs Google Chrome.app and Node 22+ (built-in WebSocket). Compare the issue list against main: only new entries matter.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, outPrefix] = process.argv.slice(2);
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const port = 9300 + Math.floor(Math.random() * 500);
const profile = mkdtempSync(join(process.env.TMPDIR || tmpdir(), 'cdp-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// Watchdog: never hang a run. Kill Chrome and fail after 120 s overall.
const watchdog = setTimeout(() => { console.error('browser_check: timed out after 120 s'); chrome.kill(); process.exit(2); }, 120000);
watchdog.unref();
let targets;
for (let i = 0; i < 50; i++) {
  try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (targets.length) break; } catch {}
  await sleep(200);
}
const page = targets.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pending = new Map(); const events = [];
ws.addEventListener('message', (m) => {
  const msg = JSON.parse(m.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  else if (msg.method) events.push(msg);
});
// Each CDP call fails after 20 s instead of waiting forever.
const send = (method, params = {}) => new Promise((resolve, reject) => {
  const i = ++id;
  const t = setTimeout(() => { pending.delete(i); reject(new Error(`CDP ${method} timed out`)); }, 20000);
  pending.set(i, (msg) => { clearTimeout(t); resolve(msg); });
  ws.send(JSON.stringify({ id: i, method, params }));
});

await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable'); await send('Page.enable');

const report = [];
async function shot(name, width, height, mobile, scheme) {
  events.length = 0;
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] });
  await send('Page.navigate', { url });
  await sleep(3500);
  const { result } = await send('Runtime.evaluate', { expression: 'JSON.stringify({h: document.documentElement.scrollHeight, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})', returnByValue: true });
  const dims = JSON.parse(result.result.value);
  const fullH = Math.min(dims.h, 12000);
  const fold = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(`${outPrefix}-${name}-fold.png`, Buffer.from(fold.result.data, 'base64'));
  // full page: scroll through to trigger lazy content, then capture beyond viewport without resizing (keeps 100vh hero honest)
  await send('Runtime.evaluate', { expression: 'window.scrollTo(0, document.body.scrollHeight)' }); await sleep(600);
  await send('Runtime.evaluate', { expression: 'window.scrollTo(0, 0)' }); await sleep(600);
  const full = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: fullH, scale: 1 } });
  writeFileSync(`${outPrefix}-${name}-full.png`, Buffer.from(full.result.data, 'base64'));
  const issues = [];
  for (const e of events) {
    if (e.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(e.params.type))
      issues.push(`console.${e.params.type}: ${e.params.args.map((a) => a.value ?? a.description).join(' ')}`);
    if (e.method === 'Runtime.exceptionThrown') issues.push(`exception: ${e.params.exceptionDetails.exception?.description || e.params.exceptionDetails.text}`);
    if (e.method === 'Log.entryAdded' && ['error', 'warning'].includes(e.params.entry.level)) issues.push(`log.${e.params.entry.level}: ${e.params.entry.text} ${e.params.entry.url || ''}`);
    if (e.method === 'Network.loadingFailed') issues.push(`netfail: ${e.params.errorText} ${e.params.blockedReason || ''}`);
    if (e.method === 'Network.responseReceived' && e.params.response.status >= 400) issues.push(`http ${e.params.response.status}: ${e.params.response.url}`);
  }
  report.push({ name, dims, issues: [...new Set(issues)] });
}

await shot('desktop', 1440, 900, false, 'light');
await shot('desktop-1920', 1920, 1080, false, 'light');
await shot('mobile', 390, 844, true, 'light');
await shot('dark', 390, 844, true, 'dark');
console.log(JSON.stringify(report, null, 2));
ws.close(); chrome.kill();
process.exit(0);
