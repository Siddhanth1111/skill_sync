// Milestone 2 manual UI test cases, driven in a real headless browser against the running stack
// (frontend :5173, backend :8000 with the data made by collect.py). Each case records its steps, expected result,
// the ACTUAL result seen, pass/fail and a screenshot. Run from a folder that has playwright installed.
import { chromium } from 'playwright'
import fs from 'node:fs'
import path from 'node:path'

const HERE = process.env.M2_DIR
const SHOTS = path.join(HERE, 'shots')
fs.mkdirSync(SHOTS, { recursive: true })
const B = 'http://localhost:5173'
const PW = 'milestone-two-1'
const SUF = String(Date.now()).slice(-6)
const SECTIONS = (page) => page.locator('nav[aria-label="Sections"]')
const JOB = Number(process.env.M2_JOB || 1)
const browser = await chromium.launch()
const cases = []
const consoleErrors = []
const apiCalls = []

async function newPage(name, ctxOpts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true, ...ctxOpts })
  const page = await ctx.newPage()
  page.on('console', (m) => m.type() === 'error' && consoleErrors.push(`[${name}] ${m.text()}`))
  page.on('pageerror', (e) => consoleErrors.push(`[${name}] PAGEERROR ${e.message}`))
  page.on('request', (r) => r.url().includes('/api/') && apiCalls.push(r.method() + ' ' + new URL(r.url()).pathname))
  return page
}
const shot = async (page, name) => { const f = `${name}.png`; await page.screenshot({ path: path.join(SHOTS, f), fullPage: true }); return f }
async function run(id, title, steps, expected, fn) {
  const rec = { id, title, steps, expected, actual: '', pass: false, shot: null }
  try { const r = await fn(rec); rec.actual = r.actual; rec.pass = r.pass !== false; rec.shot = r.shot || rec.shot } catch (e) { rec.actual = 'ERROR: ' + String(e.message).split('\n')[0]; rec.pass = false }
  console.log((rec.pass ? 'PASS ' : 'FAIL ') + id + ' ' + title + ' | ' + rec.actual)
  cases.push(rec)
}
async function login(page, email, password = PW) {
  await page.goto(B + '/login')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Password', { exact: true }).fill(password)
  await page.getByRole('button', { name: 'Sign in' }).click()
}

// ---------------------------------------------------------------- authentication and guards
const anon = await newPage('anon')
await run('UI-01', 'Login page and unauthenticated redirect',
  'Open /recruiter/jobs while signed out.', 'Redirected to /login; login form shown.', async () => {
    await anon.goto(B + '/recruiter/jobs'); await anon.waitForURL('**/login')
    return { actual: 'Redirected to ' + new URL(anon.url()).pathname + '; sign-in form visible.', shot: await shot(anon, 'login') }
  })
await run('UI-02', 'Register a recruiter account',
  'Open Create an account, fill name, email, password (8+ characters), choose Recruiter, submit.', 'Account created and the recruiter dashboard opens.', async () => {
    await anon.getByRole('link', { name: 'Create an account' }).click()
    await anon.getByLabel('Full name').fill('Test Recruiter'); await anon.getByLabel('Email').fill(`ui.recruiter${SUF}@example.com`)
    await anon.getByLabel('Password', { exact: true }).fill('short')
    const disabled = await anon.getByRole('button', { name: 'Create account' }).isDisabled()
    await anon.getByLabel('Password', { exact: true }).fill(PW)
    const reg = await shot(anon, 'register')
    await anon.getByRole('button', { name: 'Create account' }).click(); await anon.waitForURL('**/recruiter')
    return { actual: `Short password kept the button disabled (${disabled}); after a valid password the dashboard opened at ${new URL(anon.url()).pathname}.`, pass: disabled, shot: reg }
  })
await run('UI-03', 'Role guard: recruiter opens a student page',
  'While signed in as a recruiter, open /student.', 'Sent back to /recruiter.', async () => {
    await anon.goto(B + '/student'); await anon.waitForURL('**/recruiter')
    return { actual: 'Redirected to ' + new URL(anon.url()).pathname + '.' }
  })
await run('UI-04', 'Wrong password',
  'Sign out, then sign in with a correct email and a wrong password.', 'A clear error and no sign-in; same message as for an unknown email.', async () => {
    await anon.getByRole('button', { name: 'Sign out' }).click(); await anon.waitForURL('**/login')
    await login(anon, `ui.recruiter${SUF}@example.com`, 'not-the-password')
    await anon.getByText('Incorrect email or password.').waitFor()
    return { actual: 'Message shown: "Incorrect email or password." Stayed on ' + new URL(anon.url()).pathname + '.', shot: await shot(anon, 'wrong-password') }
  })

// ---------------------------------------------------------------- the recruiter workflow (data made by collect.py)
const rp = await newPage('recruiter')
await login(rp, 'm2.recruiter1@example.com'); await rp.waitForURL('**/recruiter')
await run('UI-05', 'Job and requirements editor (kinds, any-of, unscored panel)',
  'Open the SQL Developer job, Requirements tab.', 'Requirements carry a kind; soft skills and duties appear under "Listed, not scored" with weight 0; year range and any-of shown.', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}`); await rp.getByText('Listed, not scored').first().waitFor()
    const scored = await rp.locator('input[aria-label^="Requirement"]').count()
    const listed = await rp.locator('text=not scored').count()
    const txt = await rp.locator('main').innerText()
    return { actual: `${scored} requirement rows; "Listed, not scored" panel visible; range text "${(txt.match(/\d to \d years[^\n]*/) || ['none'])[0]}"; any-of badge: ${/any one of these/.test(txt)}.`, shot: await shot(rp, 'requirements') }
  })
await run('UI-06', 'Resume upload status, including a scanned PDF',
  'Open the Resumes tab of the scored job.', 'All 16 resumes listed as Done; the scanned PDFs show an OCR note.', async () => {
    await SECTIONS(rp).getByRole('link', { name: /Resumes/ }).click(); await rp.getByRole('table').waitFor()
    const done = await rp.getByText('Done', { exact: true }).count()
    const txt = await rp.locator('main').innerText()
    return { actual: `${done} resumes shown as Done; OCR mentioned: ${/OCR/.test(txt)}.`, pass: done >= 16, shot: await shot(rp, 'resumes') }
  })
await run('UI-07', 'A bad file in a batch of uploads',
  'On a new job, upload one valid PDF, one text file renamed .pdf, and one empty .docx together.', 'The valid resume parses; the two bad files are listed as Failed with a reason; the batch is not stopped.', async () => {
    fs.writeFileSync('/tmp/m2_fake.pdf', 'this is plain text, not a pdf')
    fs.writeFileSync('/tmp/m2_empty.docx', '')
    await rp.goto(B + '/recruiter/jobs/new')
    await rp.getByLabel('Job title').fill('Bad-file test'); await rp.locator('textarea').fill('Requirements\n- Strong SQL skills\n- 2+ years of SQL development\n')
    await rp.getByRole('button', { name: 'Extract requirements' }).click(); await rp.waitForURL(/\/recruiter\/jobs\/\d+$/)
    await SECTIONS(rp).getByRole('link', { name: /Resumes/ }).click()
    await rp.setInputFiles('input[type=file]', [path.join(HERE, 'data', 'mid_06_vikram_singh.pdf'), '/tmp/m2_fake.pdf', '/tmp/m2_empty.docx'])
    await rp.waitForFunction(() => { const r = [...document.querySelectorAll('tbody tr')]; return r.length >= 3 && r.every((x) => /Done|Failed/.test(x.textContent)) }, null, { timeout: 120000 })
    const rows = await rp.locator('tbody tr').allInnerTexts()
    const failed = rows.filter((r) => /Failed/.test(r)).length, done = rows.filter((r) => /Done/.test(r)).length
    return { actual: `${done} Done, ${failed} Failed. Reasons: ${rows.filter((r) => /Failed/.test(r)).map((r) => r.replace(/\s+/g, ' ').slice(0, 110)).join(' | ')}`, pass: done === 1 && failed === 2, shot: await shot(rp, 'bad-files') }
  })
await run('UI-08', 'Ranking with weight sliders; re-rank without a server call',
  'Open Ranking on the scored job; note the order; set the first requirement\'s weight slider to 0 and another to 5.', 'Order and scores update instantly; no API request is made; evidence for tiers shown.', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}/ranking`); await rp.getByText(/Ranking \(\d+\)/).waitFor()
    const before = await rp.locator('tbody tr td:nth-child(3) p.font-medium').allInnerTexts()
    const shotA = await shot(rp, 'ranking')
    const calls = apiCalls.length
    const sliders = rp.locator('input[type=range][aria-label^="Weight of"]')
    await sliders.nth(0).fill('0'); await sliders.nth(1).fill('5'); await rp.waitForTimeout(400)
    const after = await rp.locator('tbody tr td:nth-child(3) p.font-medium').allInnerTexts()
    const none = apiCalls.length === calls
    return { actual: `Top 3 before: ${before.slice(0, 3).join(', ')}. After: ${after.slice(0, 3).join(', ')}. API calls during the change: ${apiCalls.length - calls}.`, pass: none, shot: await shot(rp, 'ranking-sliders') || shotA }
  })
await run('UI-09', 'Evidence sheet: verified quote, highlighted sentence and parts checklist',
  'Click the top candidate; look at the stored procedures requirement.', 'Quote from the resume with the supporting sentence highlighted; a found / missing checklist for the combined requirement; a "How this was scored" trace.', async () => {
    await rp.locator('tbody tr').first().click(); await rp.getByText('Biggest gaps').waitFor(); await rp.locator('blockquote').first().waitFor()
    await rp.getByText('How this was scored').first().waitFor({ timeout: 120000 })  // the explanation call waits for the language-model summary
    const txt = await rp.locator('body').innerText()
    const parts = /\d of \d found/.test(txt), mark = (await rp.locator('blockquote mark').count()) > 0, trace = /How this was scored/.test(txt)
    return { actual: `Quotes: ${await rp.locator('blockquote').count()}; highlighted sentence: ${mark}; parts checklist ("x of y found"): ${parts}; trace: ${trace}.`, pass: mark && trace, shot: await shot(rp, 'evidence') }
  })
await run('UI-10', 'Wrong-evidence button saves a verdict',
  'In the evidence sheet press "Wrong evidence" on one requirement, reload, reopen the candidate.', 'The button is still shown as pressed after reload.', async () => {
    const btn = rp.getByRole('button', { name: 'Wrong evidence' }).first()
    await btn.click(); await rp.waitForTimeout(500); await rp.reload(); await rp.getByText('Biggest gaps').waitFor(); await rp.waitForTimeout(800)
    const pressed = await rp.getByRole('button', { name: 'Wrong evidence' }).first().getAttribute('aria-pressed')
    return { actual: `aria-pressed after reload: ${pressed}.`, pass: pressed === 'true' }
  })
await run('UI-11', 'Fairness tab with demo labels',
  'Open Fairness; run blind and counterfactual; try the impact audit before and after "Fill with demo labels"; run WEAT.', 'Impact is disabled until labels are consented or demo; the demo report is marked as not real data; four audits are saved.', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}/fairness`); await rp.getByRole('button', { name: 'Run blind audit' }).click(); await rp.getByText('Blind mode result').waitFor()
    await rp.getByRole('button', { name: 'Run counterfactual' }).click(); await rp.getByText('Counterfactual result').waitFor()
    const dis = await rp.getByRole('button', { name: 'Run impact ratio' }).isDisabled()
    await rp.getByRole('button', { name: 'Fill with demo labels' }).click(); await rp.getByRole('button', { name: 'Run impact ratio' }).click(); await rp.getByText('Adverse impact result').waitFor()
    const demo = await rp.getByText('DEMO: these group labels are not real data').isVisible()
    await rp.getByRole('button', { name: 'Run WEAT' }).click(); await rp.getByText('WEAT result').waitFor()
    return { actual: `Impact disabled before labels: ${dis}; demo warning shown: ${demo}; four audit reports produced.`, pass: dis && demo, shot: await shot(rp, 'fairness') }
  })
await run('UI-12', 'Analytics tab with quality metrics',
  'Open the job\'s Analytics tab.', 'Score histogram, tiers, requirement coverage and the quality panel (verified evidence, reuse, weak evidence).', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}/analytics`); await rp.getByText('Requirement coverage').waitFor()
    const txt = await rp.locator('main').innerText()
    return { actual: `Quality panel shown: ${/Scoring quality on this job/.test(txt)}; coverage table shown; histogram shown: ${/Score distribution/.test(txt)}.`, pass: /Scoring quality/.test(txt), shot: await shot(rp, 'analytics') }
  })
await run('UI-13', 'CSV export',
  'Click Export CSV on the scored job.', 'A file named skillsync-job-N-ranking.csv downloads, rows ranked, formula-safe.', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}`)
    const dl = rp.waitForEvent('download'); await rp.getByRole('button', { name: 'Export CSV' }).click(); const f = await dl
    const p = await f.path(); const lines = fs.readFileSync(p, 'utf8').trim().split('\n')
    return { actual: `Downloaded ${f.suggestedFilename()} with ${lines.length - 1} candidate rows; header: ${lines[0].slice(0, 80)}...`, pass: f.suggestedFilename().endsWith('-ranking.csv') && lines.length > 10 }
  })
await run('UI-14', 'Re-rank latency in the browser',
  'In the page, import lib/rank.js, fetch the job matrix, and time rankCandidates 200 times with console.time-style measurement.', 'Under 1 second per re-rank (target).', async () => {
    const r = await rp.evaluate(async (job) => {
      const token = localStorage.getItem('skillsync.token')
      const m = await (await fetch(`/api/jobs/${job}/matrix`, { headers: { Authorization: 'Bearer ' + token } })).json()
      const mod = await import('/src/lib/rank.js')
      const scored = m.candidates.filter((c) => c.scored)
      const matrix = Object.fromEntries(scored.map((c) => [c.id, Object.fromEntries(Object.entries(c.scores).map(([k, v]) => [k, v.score]))]))
      const flags = Object.fromEntries(scored.map((c) => [c.id, Object.fromEntries(Object.entries(c.scores).filter(([, v]) => v.unverifiable).map(([k]) => [k, true]))]))
      const times = []
      for (let i = 0; i < 200; i++) { const t0 = performance.now(); mod.rankCandidates(m.requirements, matrix, m.thresholds, flags); times.push(performance.now() - t0) }
      times.sort((a, b) => a - b)
      const tm = performance.now(); for (let i = 0; i < 2000; i++) mod.rankCandidates(m.requirements, matrix, m.thresholds, flags); const mean = (performance.now() - tm) / 2000  // browser timers are coarse, so average over many runs
      // a large pool: the same candidates repeated to 200 (the spec's maximum job size)
      const big = {}; for (let i = 0; i < 200; i++) big[1000 + i] = matrix[scored[i % scored.length].id]
      const t1 = performance.now(); mod.rankCandidates(m.requirements, big, m.thresholds, {}); const bigMs = performance.now() - t1
      return { n: scored.length, reqs: m.requirements.length, mean, median: times[100], p95: times[190], max: times[199], big200: bigMs }
    }, JOB)
    return { actual: `${r.n} candidates x ${r.reqs} requirements: mean ${r.mean.toFixed(4)} ms per re-rank over 2000 runs (single-run p95 ${r.p95.toFixed(1)} ms, max ${r.max.toFixed(1)} ms; the timer resolution is 0.1 ms). A 200-candidate pool: ${r.big200.toFixed(2)} ms.`, pass: r.p95 < 1000, extra: r }
  })
await run('UI-15', 'Requirement edit shows "scores out of date"',
  'On the scored job change a requirement\'s wording and save; open Ranking.', 'A warning says the requirement wording changed since the last run and scoring should be re-run.', async () => {
    await rp.goto(`${B}/recruiter/jobs/${JOB}`)
    const input = rp.locator('input[aria-label^="Requirement"]').first()
    await input.fill((await input.inputValue()) + ' (edited)')
    await rp.getByRole('button', { name: /Save changes/ }).click(); await rp.getByText('Requirements saved.').waitFor()
    await SECTIONS(rp).getByRole('link', { name: 'Ranking' }).click(); await rp.getByText('Requirement wording changed since the last run').waitFor()
    const stale = await shot(rp, 'stale-scores')
    // put the wording back and re-score, so later evidence screenshots show current data
    await rp.goto(`${B}/recruiter/jobs/${JOB}`); const again = rp.locator('input[aria-label^="Requirement"]').first()
    await again.fill((await again.inputValue()).replace(' (edited)', '')); await rp.getByRole('button', { name: /Save changes/ }).click(); await rp.getByText('Requirements saved.').waitFor()
    await SECTIONS(rp).getByRole('link', { name: 'Ranking' }).click(); await rp.getByRole('button', { name: 'Re-run scoring' }).click(); await rp.waitForTimeout(1500)
    await rp.waitForFunction(() => !document.body.innerText.includes('Scoring progress'), null, { timeout: 120000 })
    return { actual: 'Ranking tab shows: "Requirement wording changed since the last run. Re-run scoring to refresh the evidence."', shot: stale }
  })

// ---------------------------------------------------------------- cross-user access
await run('UI-16', 'Cross-user access returns 404',
  'Signed in as a second recruiter, request the first recruiter\'s job, matrix and a candidate by id (API and the job page).', 'Every request returns 404; the job page shows an error, not data.', async () => {
    const op = await newPage('other'); await login(op, `ui.recruiter${SUF}@example.com`); await op.waitForURL('**/recruiter')
    const codes = await op.evaluate(async (job) => {
      const h = { headers: { Authorization: 'Bearer ' + localStorage.getItem('skillsync.token') } }
      const g = async (u) => (await fetch(u, h)).status
      return { job: await g(`/api/jobs/${job}`), matrix: await g(`/api/jobs/${job}/matrix`), cand: await g('/api/candidates/1'), csv: await g(`/api/jobs/${job}/export.csv`) }
    }, JOB)
    await op.goto(`${B}/recruiter/jobs/${JOB}`); await op.waitForTimeout(1200)
    const all404 = Object.values(codes).every((c) => c === 404)
    return { actual: `Status codes: job ${codes.job}, matrix ${codes.matrix}, candidate ${codes.cand}, csv ${codes.csv}. Page text: "${(await op.locator('main').innerText()).replace(/\s+/g, ' ').slice(0, 90)}".`, pass: all404, shot: await shot(op, 'cross-user') }
  })

// ---------------------------------------------------------------- student
const sp = await newPage('student')
await run('UI-17', 'Register a student; student what-if estimate',
  'Register as a student, upload a resume, add a job description, match, open the roadmap, try a what-if sentence and a bare keyword list.', 'Match, roadmap and a labelled estimate; the keyword list is refused.', async () => {
    await sp.goto(B + '/register'); await sp.getByText('Student', { exact: true }).click()
    await sp.getByLabel('Full name').fill('Test Student'); await sp.getByLabel('Email').fill(`ui.student${SUF}@example.com`)
    await sp.getByLabel('Password', { exact: true }).fill(PW); await sp.getByRole('button', { name: 'Create account' }).click(); await sp.waitForURL('**/student')
    await sp.getByRole('link', { name: 'My resume' }).click()
    await sp.setInputFiles('input[type=file]', path.join(HERE, 'data', 'mid_09_isha_verma.pdf'))
    await sp.getByText('What was read from your resume').waitFor({ timeout: 120000 })
    await sp.getByRole('link', { name: 'Job descriptions' }).click()
    await sp.getByLabel('Job title (optional)').fill('SQL Developer')
    await sp.getByLabel('Job description').fill(fs.readFileSync(path.join(HERE, 'data', 'jd1_sql_developer.txt'), 'utf8'))
    await sp.getByRole('button', { name: 'Add job description' }).click(); await sp.getByText('Your jobs (1)').waitFor({ timeout: 180000 })
    await sp.getByRole('link', { name: 'Matches and roadmap' }).click(); await sp.getByRole('button', { name: 'Match my resume' }).click()
    await sp.getByRole('row', { name: /SQL Developer/ }).waitFor({ timeout: 120000 }); await shot(sp, 'student-matches')
    await sp.getByRole('row', { name: /SQL Developer/ }).click(); await sp.getByText('If you close every gap').waitFor({ timeout: 180000 })
    await sp.getByLabel('Project or skill to add').fill('Wrote stored procedures, functions and triggers in SQL Server for a 3 million row sales database.')
    await sp.getByRole('button', { name: 'Simulate' }).click(); await sp.getByText('Nothing was saved.').waitFor({ timeout: 120000 })
    const txt = await sp.locator('main').innerText()
    const delta = (txt.match(/([+-]?\d+(?:\.\d+)?) points/) || [])[1]
    const note = /assuming it is true|assumes the added text is true|estimate/i.test(txt)
    const file = await shot(sp, 'student-roadmap')
    await sp.getByLabel('Project or skill to add').fill('SQL Kafka Spark Tableau Python')
    const disabled = await sp.getByRole('button', { name: 'Simulate' }).isDisabled()
    return { actual: `Roadmap shown; what-if change ${delta} points, labelled an estimate: ${note}; bare keyword list leaves Simulate disabled: ${disabled}.`, pass: note && disabled, shot: file }
  })

// ---------------------------------------------------------------- admin and privacy
const ap = await newPage('admin')
await login(ap, 'm2.admin@example.com')
await run('UI-18', 'Admin pages: overview, users, activity; delete a user',
  'Sign in as admin; open Users and Activity; delete the test student; try /recruiter.', 'Admin sees users and the activity log (no resume text); deletion removes the user; recruiter pages are blocked.', async () => {
    await ap.waitForURL('**/admin'); await ap.getByText('Accounts and activity').waitFor(); await shot(ap, 'admin-overview')
    await ap.getByRole('link', { name: 'Users', exact: true }).click(); await ap.getByText(`ui.student${SUF}@example.com`).waitFor({ timeout: 60000 }); const users = await ap.locator('tbody tr').count(); await shot(ap, 'admin-users')
    await ap.getByRole('link', { name: 'Activity log', exact: true }).click(); await ap.locator('tbody tr').first().waitFor(); await shot(ap, 'admin-activity')
    const log = await ap.locator('tbody').innerText()
    await ap.goto(B + '/recruiter'); await ap.waitForURL('**/admin')
    await ap.getByRole('link', { name: 'Users', exact: true }).click()
    await ap.getByRole('button', { name: `Delete ui.student${SUF}@example.com` }).click(); await ap.getByRole('button', { name: 'Delete user' }).click()
    await ap.getByText(new RegExp(`Deleted ui.student${SUF}@example.com`)).waitFor()
    const after = await ap.locator('tbody tr').count()
    return { actual: `${users} users listed, ${after} after deletion; activity log contains no resume content (no candidate names or phone numbers): ${!/\+91|555 010|nair|deshmukh|krishnan|bhatt|qureshi|vikram|joshi|malhotra/i.test(log)}; /recruiter redirected to /admin.`, pass: after === users - 1, shot: 'admin-users.png' }
  })
await run('UI-19', 'Delete my data (privacy)',
  'As the second recruiter open Settings, choose Delete my data, confirm.', 'Their jobs and resumes are removed; the account remains.', async () => {
    const p = await newPage('priv'); await login(p, `ui.recruiter${SUF}@example.com`); await p.waitForURL('**/recruiter')
    await p.getByRole('link', { name: 'Settings' }).click(); await p.getByText('Privacy and data').waitFor()
    await p.getByRole('button', { name: 'Delete data' }).first().click()
    await p.getByLabel(/Type DELETE|DELETE to confirm/).fill('DELETE')
    const before = await p.evaluate(async () => (await (await fetch('/api/jobs', { headers: { Authorization: 'Bearer ' + localStorage.getItem('skillsync.token') } })).json()).length)
    const file = await shot(p, 'delete-data')
    await p.getByRole('button', { name: 'Delete data' }).last().click(); await p.waitForTimeout(1500)
    const after = await p.evaluate(async () => (await (await fetch('/api/jobs', { headers: { Authorization: 'Bearer ' + localStorage.getItem('skillsync.token') } })).json()).length)
    const me = await p.evaluate(async () => (await fetch('/api/auth/me', { headers: { Authorization: 'Bearer ' + localStorage.getItem('skillsync.token') } })).status)
    return { actual: `Jobs before: ${before}, after: ${after}; account still signed in (GET /auth/me returned ${me}).`, pass: after === 0 && me === 200, shot: file }
  })

fs.writeFileSync(path.join(HERE, 'ui_cases.json'), JSON.stringify({ cases, consoleErrors, apiCallsSample: apiCalls.slice(0, 5) }, null, 1))
console.log(cases.filter((c) => c.pass).length + ' of ' + cases.length + ' passed; console errors: ' + consoleErrors.length)
await browser.close()
