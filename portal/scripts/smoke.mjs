import { existsSync } from 'node:fs';
import puppeteer from 'puppeteer-core';

// Chrome location varies by OS and install. Prefer an explicit CHROME_PATH env var;
// otherwise probe the usual spots so the smoke test runs on CI/Linux/macOS, not just
// this one Windows box (the path was hardcoded before, which broke it everywhere else).
const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].filter(Boolean);
const CHROME = CHROME_CANDIDATES.find((p) => existsSync(p));
if (!CHROME) {
  console.error('smoke: no Chrome found. Set CHROME_PATH to your Chrome/Chromium binary.');
  process.exit(1);
}
const BASE = 'http://localhost:4173';
const OUT = process.env.SHOT_DIR || '.';

const errors = [];
const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--no-sandbox', '--window-size=1400,1600'],
});
const page = await browser.newPage();
await page.setViewport({ width: 1400, height: 1600, deviceScaleFactor: 1 });
page.on('console', (m) => {
  if (m.type() === 'error') errors.push(`console.error: ${m.text()}`);
});
page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));

async function step(name, fn) {
  try {
    await fn();
    console.log(`  ✓ ${name}`);
  } catch (e) {
    console.log(`  ✗ ${name}: ${e.message}`);
    errors.push(`step ${name}: ${e.message}`);
  }
}

// 1. Onboarding renders (fresh browser, no profile).
await page.goto(BASE, { waitUntil: 'networkidle2' });
await step('onboarding renders', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('future AI QA engineer'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/01-onboarding.png` });

// 2. Seed a profile + some progress, reload into the app.
await page.evaluate(() => {
  const data = {
    state: {
      profile: { name: 'Mehmet', avatar: '🧪', goalPerWeek: 10, createdAt: new Date().toISOString() },
      theme: 'dark',
      completed: {
        'p0:m1:read': { type: 'read', at: new Date().toISOString() },
        'p0:m1:lab:0': { type: 'lab', at: new Date().toISOString() },
        'p0:m1:quiz:1': { type: 'quiz', at: new Date().toISOString() },
        'p0:m2:read': { type: 'read', at: new Date().toISOString() },
      },
      notes: {},
      activeDays: [new Date().toISOString().slice(0, 10)],
      last: null,
    },
    version: 0,
  };
  localStorage.setItem('qa-harness-portal-v1', JSON.stringify(data));
});

await page.goto(BASE, { waitUntil: 'networkidle2' });
await step('dashboard renders with progress', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('journey'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Up next'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/02-dashboard.png` });

// 3. Navigate to a phase.
await page.goto(`${BASE}/#/phase/0`, { waitUntil: 'networkidle2' });
await step('phase view renders modules', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('Modules'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Capstone'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/03-phase.png` });

// 4. Open a module — check markdown + task rail render.
await page.goto(`${BASE}/#/phase/0/module/m1`, { waitUntil: 'networkidle2' });
await step('module renders content + tasks', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('Your tasks'), { timeout: 8000 });
  await page.waitForFunction(() => document.querySelectorAll('.prose-portal pre').length > 0, { timeout: 8000 });
});

// 4b. Quiz: answer hidden until "Show answer" clicked.
await step('quiz hides answer until revealed', async () => {
  await page.waitForFunction(() => [...document.querySelectorAll('button')].some((b) => /Show answer/i.test(b.innerText)), { timeout: 8000 });
  const answerText = 'One token, conditioned on all previous tokens';
  const hiddenBefore = await page.evaluate((t) => !document.body.innerText.includes(t), answerText);
  if (!hiddenBefore) throw new Error('answer was visible before revealing');
  await page.evaluate(() => {
    const btn = [...document.querySelectorAll('button')].find((b) => /Show answer/i.test(b.innerText));
    btn?.click();
  });
  await page.waitForFunction((t) => document.body.innerText.includes(t), { timeout: 4000 }, answerText);
});
await page.screenshot({ path: `${OUT}/04-module.png` });

// 4c. Notebook: lab shows its target filename and persists typed content.
await step('lab notebook shows filename + saves content', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('phase-0/lab-1.1-notes.md'), { timeout: 8000 });
  await page.evaluate(() => {
    const ta = document.querySelector('[id="p0:m1:lab:0"] textarea');
    if (!ta) throw new Error('no notebook textarea');
    const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
    setter.call(ta, 'my lab 1.1 solution');
    ta.dispatchEvent(new Event('input', { bubbles: true }));
  });
  await new Promise((r) => setTimeout(r, 300));
  const saved = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return d.state.notes['p0:m1:lab:0'];
  });
  if (saved !== 'my lab 1.1 solution') throw new Error(`note not saved (got: ${saved})`);
});

// 4d. Notebook page lists the written file.
await page.goto(`${BASE}/#/notebook`, { waitUntil: 'networkidle2' });
await step('notebook page lists written work', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('phase-0/lab-1.1-notes.md'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('My Notebook'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/06-notebook.png` });

// 5. Toggle a task and confirm XP badge updates.
await page.goto(`${BASE}/#/`, { waitUntil: 'networkidle2' });
await step('toggling a task updates completion count', async () => {
  const before = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.completed).length;
  });
  // Click the first task-row completion button in "Up next".
  await page.waitForSelector('main a[href*="#/phase"] button', { timeout: 8000 });
  await page.evaluate(() => {
    const btn = document.querySelector('main button[title="Mark complete"]');
    if (btn) btn.click();
  });
  await new Promise((r) => setTimeout(r, 400));
  const after = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.completed).length;
  });
  if (after <= before) throw new Error(`completion count did not increase (${before} -> ${after})`);
});

// 5b. Get Started page renders and a checkbox persists.
await page.goto(`${BASE}/#/start`, { waitUntil: 'networkidle2' });
await step('get-started page renders prerequisites', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('bootcamp-ready'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Python 3.11+'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('OPENAI_API_KEY'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Anaconda / Jupyter'), { timeout: 8000 });
});
await step('setup checkbox persists', async () => {
  await page.evaluate(() => {
    const btn = document.querySelector('#software button');
    if (btn) btn.click();
  });
  await new Promise((r) => setTimeout(r, 300));
  const n = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.setup || {}).length;
  });
  if (n < 1) throw new Error('setup toggle did not persist');
});
await page.screenshot({ path: `${OUT}/09-getstarted.png` });

// 5c. The Harness concept page.
await page.goto(`${BASE}/#/harness`, { waitUntil: 'networkidle2' });
await step('harness concept page renders 6 layers', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('the 6 layers'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Trace is the contract'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Selenium'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/11-harness.png` });

// 5d. Glossary: renders terms and a definition persists.
await page.goto(`${BASE}/#/glossary`, { waitUntil: 'networkidle2' });
await step('glossary renders + definition saves', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('Temperature'), { timeout: 8000 });
  await page.evaluate(() => {
    const ta = document.querySelector('main textarea');
    const s = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
    s.call(ta, 'randomness knob for sampling');
    ta.dispatchEvent(new Event('input', { bubbles: true }));
  });
  await new Promise((r) => setTimeout(r, 300));
  const saved = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.notes).some((k) => k.startsWith('gloss:'));
  });
  if (!saved) throw new Error('glossary definition not saved');
});
await page.screenshot({ path: `${OUT}/12-glossary.png` });

// 5e. Career hub: capstones + interview drills + URL persists.
await page.goto(`${BASE}/#/career`, { waitUntil: 'networkidle2' });
await step('career hub renders + portfolio URL saves', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('capstone portfolio'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Interview drills'), { timeout: 8000 });
  await page.evaluate(() => {
    const inp = document.querySelector('main input');
    const s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
    s.call(inp, 'https://github.com/me/phase-0');
    inp.dispatchEvent(new Event('input', { bubbles: true }));
  });
  await new Promise((r) => setTimeout(r, 300));
  const saved = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.notes).some((k) => k.startsWith('portfolio:') || k.startsWith('artifact:'));
  });
  if (!saved) throw new Error('portfolio URL not saved');
});
await page.screenshot({ path: `${OUT}/13-career.png` });

// 5f. Add-on projects page: renders 4 projects + built toggle persists.
await page.goto(`${BASE}/#/addons`, { waitUntil: 'networkidle2' });
await step('add-on projects render + tracker saves', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('Add-on projects'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('RAG Evaluation Harness'), { timeout: 8000 });
  await page.waitForFunction(() => document.body.innerText.includes('Red-Team'), { timeout: 8000 });
  await page.evaluate(() => {
    const btn = [...document.querySelectorAll('main button')].find((b) => /Mark as built/i.test(b.innerText));
    btn?.click();
  });
  await new Promise((r) => setTimeout(r, 300));
  const saved = await page.evaluate(() => {
    const d = JSON.parse(localStorage.getItem('qa-harness-portal-v1'));
    return Object.keys(d.state.setup || {}).some((k) => k.startsWith('addon:'));
  });
  if (!saved) throw new Error('add-on built toggle not saved');
});
await page.screenshot({ path: `${OUT}/18-addons.png` });

// 6. Light theme sanity.
await page.goto(`${BASE}/#/settings`, { waitUntil: 'networkidle2' });
await step('settings renders (export/import)', async () => {
  await page.waitForFunction(() => document.body.innerText.includes('Export progress'), { timeout: 8000 });
});
await page.screenshot({ path: `${OUT}/05-settings.png` });

await browser.close();

console.log(`\nConsole/page errors: ${errors.length}`);
for (const e of errors) console.log('  ! ' + e);
process.exit(errors.length ? 1 : 0);
