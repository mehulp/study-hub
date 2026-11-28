// Records the captioned walkthrough in the README and on the welcome page (web/public/demo.mp4), from a real local run:
// a fresh account, nothing staged. It is not part of the test suite and needs tools that are not project dependencies.
//
// Needs: the local stack running (bash start-dev.sh, web app on :5173), InterviewPal running on :8010
// (its scripts/interviewpal.sh start), and playwright-core with a Chromium (npm install --no-save playwright-core,
// npx playwright-core install chromium), or PLAYWRIGHT_CORE pointing at an existing copy.
//
//   node scripts/record-demo.mjs /tmp/demo-out
//
// It writes a .webm into the folder given (about 12 MB). Convert it to a small MP4 that plays everywhere, including
// Safari and GitHub's README player:
//   ffmpeg -i in.webm -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart -an web/public/demo.mp4
import { pathToFileURL } from 'node:url';
const where = process.env.PLAYWRIGHT_CORE;
const { chromium } = await import(where ? pathToFileURL(`${where.replace(/\/$/, '')}/index.mjs`).href : 'playwright-core');
const OUT = process.argv[2] || '.';
const SH = 'http://localhost:5173';
const W = 1280, H = 720;
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, recordVideo: { dir: OUT, size: { width: W, height: H } } });
// InterviewPal: no speech engine in a headless browser, so the interviewer's voice is replaced by a short pause and answers
// are typed. A short session (2 questions) keeps the video brief.
await ctx.addInitScript(() => {
  if (location.port !== '8010') return;
  const s = { getVoices() { return []; }, addEventListener() {}, cancel() {}, speak(u) { setTimeout(() => u.onend?.(new Event('end')), 1200); } };
  Object.defineProperty(window, 'speechSynthesis', { value: s, configurable: true });
  // A stand-in recogniser (a headless browser has none), so the screen reads as it would in Chrome; answers are typed.
  class FakeRecognition { start() {} stop() { setTimeout(() => this.onend?.(), 50); } abort() { this.stop(); } }
  window.SpeechRecognition = window.webkitSpeechRecognition = FakeRecognition;
  try {
    const cur = JSON.parse(localStorage.getItem('interviewpal.settings') || '{}');
    if (!cur.practiceCount) localStorage.setItem('interviewpal.settings', JSON.stringify({ ...cur, practiceCount: 2, answerMethod: 'type', preset: 'guided', practiceDifficulty: 'easy', practiceEasyTimer: false, showModelAnswer: true, mode: 'practice', practiceSelfMark: true }));
  } catch {}
});
const p = await ctx.newPage();
const wait = (ms) => p.waitForTimeout(ms);
// A caption at the bottom of the screen. It stays `ms` milliseconds and then goes, so it never hides what happens next;
// keep = true leaves it up while the next actions run (hideCaption() takes it away).
async function caption(text, ms = 2600, keep = false) {
  await p.evaluate((t) => {
    let el = document.getElementById('__cap');
    if (!el) {
      el = document.createElement('div'); el.id = '__cap';
      Object.assign(el.style, { position: 'fixed', left: '50%', bottom: '20px', transform: 'translateX(-50%)', zIndex: 99999, maxWidth: '1100px',
        background: 'rgba(20,28,24,0.9)', color: '#fff', font: '600 18px/1.35 system-ui, sans-serif', padding: '9px 18px', borderRadius: '10px',
        boxShadow: '0 6px 24px rgba(0,0,0,.25)', textAlign: 'center', pointerEvents: 'none', whiteSpace: 'nowrap' });
      document.body.append(el);
    }
    el.textContent = t; el.style.display = 'block';
  }, text);
  await wait(ms);
  if (!keep) await hideCaption();
}
const hideCaption = () => p.evaluate(() => { const el = document.getElementById('__cap'); if (el) el.style.display = 'none'; }).catch(() => {});
async function card(title, sub, ms = 3200) {
  await p.setContent(`<body style="margin:0;height:100vh;display:grid;place-items:center;background:#f6f7f2;font-family:system-ui,sans-serif;color:#24332c">
    <div style="text-align:center;max-width:900px;padding:24px"><div style="font-size:52px;font-weight:800;color:#35634d">${title}</div>
    <div style="margin-top:18px;font-size:26px;line-height:1.4;color:#505c56">${sub}</div></div></body>`);
  await wait(ms);
}
const type = (sel, text, delay = 28) => p.locator(sel).pressSequentially(text, { delay });

await card('Study Hub + InterviewPal', 'Plan what to study. Practise it out loud.<br>A two-minute walkthrough, recorded on a fresh account.');

// 1. The front door
await p.goto(SH + '/'); await wait(600);
await caption('Signed out, Study Hub explains what it is and what it stores.', 3400);
await p.getByRole('link', { name: 'Create a free account' }).click(); await p.waitForURL(/signup/);
await caption('Sign up with a name, email and password.', 600, true);
await type('input[type=text]', 'Asha'); await type('input[type=email]', `asha${Date.now()}@example.com`, 12); await type('input[type=password]', 'a-long-passphrase', 12);
await wait(500); await p.locator('button[type=submit]').click(); await p.waitForURL(SH + '/'); await wait(700);

// 2. A curated track
await caption('A new account starts from a curated track: hand-picked reading plus practice.', 3400);
await p.getByRole('button', { name: 'Start this plan' }).first().click(); await p.waitForURL(/\/plans\//); await wait(800);
await caption('One click gives a plan you own: five resources in order, three practice sessions.', 3600);

// 3. Today
await p.getByRole('button', { name: 'Today' }).click(); await wait(900);
await caption('Today shows what to read next in each plan.', 2600);
await p.getByRole('button', { name: 'Mark started' }).first().click(); await wait(700);
await caption('Mark it started, read it, then practise the topic out loud.', 2800);

// 4. Practise in InterviewPal
await p.getByRole('link', { name: /Practise: Consistent hashing/ }).first().click(); await p.waitForURL(/localhost:8010/); await wait(900);
await caption('InterviewPal opens with the plan\'s question pack. One click adds it and starts.', 3200);
await p.click('#link-add-start'); await p.waitForSelector('#interview:not([hidden])');
await caption('The interviewer asks each question out loud.', 2200, true);
for (let i = 0; i < 2; i++) {
  await p.waitForSelector('#primary-btn:not([disabled])', { timeout: 30000 }); await wait(1200);
  await p.click('#primary-btn'); // Start answer
  if (i === 0) await caption('Answer by speaking or typing, with the reference answer beside you.', 400, true);
  await type('#answer', i === 0
    ? 'Keys and servers sit on one hash ring and each key belongs to the next server clockwise, so adding a server only moves the keys in its new range.'
    : 'With one point per server the arcs are uneven, so I would give each server many virtual nodes to even out the load.');
  await wait(600); await hideCaption(); await p.click('#primary-btn'); // Finish answer
  await p.waitForSelector('#review:not([hidden])'); await wait(900);
  if (i === 0) await caption('Compare with the reference answer and mark yourself.', 2400);
  await p.locator('#review button[data-mark="got"]').first().click(); await wait(900);
  await p.click('#primary-btn'); // Next question / Finish session
}
await p.waitForSelector('#finished:not([hidden])'); await wait(800);
await caption('A short summary, saved in your browser\'s History.', 2600);

// 5. Back to the plan, with the result
await p.click('#back-to-plan'); await p.waitForURL((u) => u.href.startsWith(SH + '/plans/')); await wait(1200);
await p.locator('.plan-practise').scrollIntoViewIfNeeded();
await caption('Back on the plan, the session is recorded next to its pack.', 3800);

// 6. Share
await p.getByRole('button', { name: 'Share', exact: true }).click(); await wait(800);
await caption('Share a plan with a study partner; they copy it and follow it at their own pace.', 3600);
await p.getByRole('button', { name: 'Cancel' }).click(); await wait(400);

await card('Try them', 'InterviewPal: mehulp.github.io/interview-pal — no account needed<br>Study Hub: study-hub.mehul-patankar.workers.dev', 4200);
const video = p.video(); await ctx.close(); await browser.close();
console.log(await video.path());
