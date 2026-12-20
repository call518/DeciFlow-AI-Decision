// Run the shipped UI against synthetic records on loopback. No user configuration.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { setTimeout as delay } from 'node:timers/promises';

const source = { id: '1'.repeat(32), name: 'Test logs', type: 'local', path: '/' + 'long-path-'.repeat(24) + '.log' };
const profile = JSON.parse(await readFile('deciflow/profiles/general.json'));
const task = {
  id: '2'.repeat(32), name: 'Long task name '.repeat(6), enabled: true, mode: 'batch', timezone: 'UTC',
  sources: [{ sourceId: source.id, profile: profile.id, chunkEvents: 1 }],
};
const run = {
  jobId: '3'.repeat(32), state: 'completed', pagedResults: true, startedAt: '2026-01-01T00:00:00Z',
  settings: { engine: 'laya', model: 'english', taskId: task.id, trigger: 'manual', mode: 'batch' },
};
const result = {
  input: 'long-input'.repeat(50), source: source.path, elapsedMs: 10,
  decisionDefinitions: { category: profile.questions.category },
  decisions: { category: { type: 'choice', choice: 'normal', probabilities: { normal: 1 } } },
};
const failed = { ...result, actionExecution: { name: 'Mock', status: 'failed', elapsedMs: 1, error: 'Test failure' } };
let polls = 0;
const api = {
  status: { host: { hostname: 'Test', os: 'Linux', addresses: ['127.0.0.1'] }, engine: 'laya', model: 'english', configured: true, profiles: { [profile.id]: profile.label } },
  'engine-health': { engine: 'laya', connection: 'connected' },
  actions: { actions: [] }, sources: { sources: [source] }, criteria: { profiles: { [profile.id]: profile } },
  'ssh-hosts': { hosts: [] }, 'ssh-keys': { keys: [] }, settings: { resultsPerPage: 30 },
};
function respond(path, query, body) {
  if (path === 'tasks') {
    polls++;
    return { tasks: [task] };
  }
  if (path === 'tasks/' + task.id + '/runs') {
    if (query.get('search') === 'older' || query.get('before') === run.jobId) {
      return { runs: [{ ...run, jobId: '4'.repeat(32), state: 'failed' }] };
    }
    return { runs: [run], next: run.jobId };
  }
  if (path === 'jobs/' + run.jobId + '/review' && body.agree && body.sequence === 2) {
    failed.reviewerDecisions = { category: 'normal' };
    failed.reviewedAt = '2026-01-02T12:00:00.000000+00:00';
    return { saved: true, reviewerDecisions: failed.reviewerDecisions, reviewedAt: failed.reviewedAt };
  }
  if (path === 'jobs/' + run.jobId + '/results') {
    const items = [{ sequence: 2, result: failed }, { sequence: 1, result }];
    const summary = { total: 2, failed: 0, review: 0, truncated: 0, actionSuccess: 0, actionFailed: 1,
      hosts: {}, sources: {}, decisionGroups: {}, processingMs: 20, processingPercentiles: { medianMs: 10, p95Ms: 10, p99Ms: 10 } };
    return { snapshot: run, sequence: 2, summary, limit: 30, hasNext: false,
      items: body.action === 'failed' ? items.slice(0, 1) : items };
  }
  return Object.hasOwn(api, path) ? api[path] : undefined;
}

async function serve(req, res) {
  const { pathname, searchParams } = new URL(req.url, 'http://localhost');
  if (pathname.startsWith('/api/')) {
    let data = '';
    for await (const chunk of req) data += chunk;
    const response = respond(pathname.slice(5), searchParams, JSON.parse(data || '{}'));
    res.writeHead(response ? 200 : 404, { 'Content-Type': 'application/json' });
    return res.end(JSON.stringify(response ?? { error: 'Unexpected API ' + pathname }));
  }
  const path = pathname === '/' ? '/index.html' : pathname;
  if (path === '/logo.png' || path === '/images/GitHub-Logo.png') {
    res.setHeader('Content-Type', 'image/png');
    return res.end(await readFile(path === '/logo.png' ? 'images/DeciFlow-Logo.png' : path.slice(1)));
  }
  if (!/^\/(vendor\/prism\/)?[\w.-]+\.(html|css|js)$/.test(path)) {
    res.writeHead(404);
    return res.end();
  }
  const content = await readFile('public' + path);
  res.setHeader('Content-Type', path.endsWith('.js') ? 'text/javascript' : path.endsWith('.css') ? 'text/css' : 'text/html');
  res.end(content);
}

// Chrome DevTools Protocol over private pipes, without opening a debugging port.
function connect(chrome) {
  let id = 0, buffer = '';
  const pending = new Map();
  const errors = [];
  chrome.stdio[4].setEncoding('utf8').on('data', chunk => {
    const packets = (buffer + chunk).split('\0');
    buffer = packets.pop();
    for (const packet of packets) {
      const message = JSON.parse(packet);
      if (message.method === 'Runtime.exceptionThrown') {
        const details = message.params.exceptionDetails;
        errors.push(details.exception?.description ?? details.text);
      }
      pending.get(message.id)?.(message);
    }
  });
  function abort(error) {
    for (const finish of pending.values()) finish({ error });
  }
  chrome.once('exit', code => abort(new Error('Chrome exited: ' + code)));
  chrome.on('error', abort);
  chrome.stdio[3].on('error', abort);
  function send(method, params = {}, sessionId) {
    return new Promise((resolve, reject) => {
      const key = ++id;
      const timer = setTimeout(() => {
        pending.delete(key);
        reject(new Error('Chrome timed out: ' + method));
      }, 60000);
      pending.set(key, ({ result, error }) => {
        clearTimeout(timer);
        pending.delete(key);
        if (error) reject(new Error(method + ': ' + error.message));
        else resolve(result);
      });
      chrome.stdio[3].write(JSON.stringify({ id: key, method, params, sessionId }) + '\0');
    });
  }
  return { send, errors };
}

async function exercise(command, origin) {
  const evaluate = async expression => {
    const { result, exceptionDetails } = await command('Runtime.evaluate', { expression, returnByValue: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? expression);
    return result.value;
  };
  const until = async (condition, label) => {
    const end = Date.now() + 15000;
    while (!(await condition())) {
      if (Date.now() > end) throw new Error('Timed out waiting for ' + label);
      await delay(100);
    }
  };
  const check = expression => until(() => evaluate('Boolean(' + expression + ')'), expression);
  const click = async (selector, label) => {
    const match = '[...document.querySelectorAll(' + JSON.stringify(selector) + ')]'
      + '.find(el => el.offsetWidth && !el.disabled' + (label ? ' && el.textContent === ' + JSON.stringify(label) : '') + ')';
    await check(match);
    const { x, y } = await evaluate(`(() => {
      const control = ${match};
      control.scrollIntoView({block: 'center', behavior: 'instant'});
      const rect = control.getBoundingClientRect();
      return {x: rect.left + rect.width / 2, y: rect.top + rect.height / 2};
    })()`);
    for (const type of ['mousePressed', 'mouseReleased']) {
      await command('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
    }
  };
  const resize = width => command('Emulation.setDeviceMetricsOverride',
    { width, height: 900, deviceScaleFactor: 1, mobile: false });
  await command('Runtime.enable');
  await command('Page.navigate', { url: origin });
  await check('document.querySelector(".monitor-task-control")?.offsetWidth && document.querySelector(".selected-model")');
  await evaluate('document.querySelector(".monitor-task-control").focus()');
  const start = polls;
  await until(() => polls >= start + 2, 'two Task refreshes');
  await check('document.activeElement.matches(".monitor-task-control")');

  for (const width of [360, 390, 600, 601, 1440]) {
    await resize(width);
    assert.equal(await evaluate('!!document.querySelector("#workspace-menu").offsetWidth'), width <= 600);
    if (width <= 600) {
      await click('#workspace-menu');
      await evaluate('document.querySelector("#nav-tasks").focus()');
      await command('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape' });
      await check('document.activeElement.id === "workspace-menu" && !document.querySelector("#nav-tasks").offsetWidth');
      await click('#workspace-menu');
    }
    await click('#nav-tasks');
    await check('document.querySelector("#task-list button")?.offsetWidth');
    assert.ok(await evaluate(`document.documentElement.scrollWidth <= innerWidth &&
      [...document.querySelectorAll('#task-list button')].every(b => b.offsetWidth && b.getBoundingClientRect().right <= innerWidth)`),
      'Task controls overflow at ' + width);
  }

  await click('#add-task');
  await click('#task-name');
  await command('Input.insertText', { text: 'Keep this draft' });
  await check('document.querySelector("#task-name").value === "Keep this draft"');
  await click('#nav-main');
  await click('#maintenance-dialog footer [value=cancel]');
  await check('!document.querySelector("#maintenance-dialog").open && document.querySelector("#task-name").value === "Keep this draft"');
  await click('#nav-main');
  await click('#maintenance-approve');
  await check('document.querySelector(".monitor-task-control")?.offsetWidth');
  await click('#nav-tasks');
  await click('#task-list a', 'History');
  await click('.history-search button', 'Next');
  await check('document.querySelector(".run-history .failed")');
  await click('.history-search button', 'Previous');
  await check('document.querySelector(".run-history .completed")');
  await evaluate('document.querySelector(".history-search input").focus()');
  await command('Input.insertText', { text: 'older' });
  await click('.history-search button', 'Search');
  await check('document.querySelector(".run-history .failed")');
  await evaluate('document.querySelector(".history-search input").value=""');
  await click('.history-search button', 'Search');
  await check('document.querySelector(".run-history .completed")');
  await click('.run-history a', 'View Results');
  await check('document.querySelectorAll("article.result").length === 2');
  await click('.metric button.count-failed');
  await check('document.querySelectorAll("article.result").length === 1 && document.querySelector(".action-error-details")');
  await click('.original-input summary');
  await click('.review-decisions summary');
  for (const width of [1440, 390, 320]) {
    await resize(width);
    assert.ok(await evaluate(`['.result-source', '.original-input .log', '.review-actions'].every(selector => {
      const el = document.querySelector(selector);
      return el.offsetWidth && el.scrollWidth <= el.clientWidth + 1 && el.getBoundingClientRect().right <= innerWidth;
    })`), 'Result overflow at ' + width);
    assert.ok(await evaluate(`(() => {
      const button = document.querySelector('.review-agree').getBoundingClientRect();
      const status = document.querySelector('.review-actions .caption').getBoundingClientRect();
      return button.height > 0 && button.height === document.querySelector('.result-json summary').getBoundingClientRect().height &&
        button.left - status.right >= 8;
    })()`), 'Review control alignment at ' + width);
  }
  await click('.review-agree');
  await check('document.querySelector(".review-actions .caption")?.textContent.includes("Agreed") && document.querySelector(".review-agree").disabled');
}

test('Chrome navigation, refresh, drafts, history, action filters and review', { timeout: 150000 }, async t => {
  const server = createServer((req, res) => serve(req, res).catch(error => res.destroy(error)));
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());
  const dir = await mkdtemp(join(tmpdir(), 'deciflow-chrome-'));
  const chrome = spawn('google-chrome', ['--headless', '--no-first-run', '--disable-background-networking',
    '--remote-debugging-pipe', '--user-data-dir=' + dir, ...(process.getuid() === 0 ? ['--no-sandbox'] : []), 'about:blank'],
    { stdio: ['ignore', 'ignore', 'inherit', 'pipe', 'pipe'] });
  const { send, errors } = connect(chrome);
  t.after(async () => {
    if (chrome.exitCode === null && !chrome.signalCode && chrome.pid) {
      const exited = once(chrome, 'exit');
      chrome.kill();
      await exited;
    }
    await rm(dir, { recursive: true, force: true, maxRetries: 3 });
  });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const command = (method, params) => send(method, params, sessionId);
  try {
    await exercise(command, 'http://127.0.0.1:' + server.address().port);
    assert.deepEqual(errors, []);
  } catch (error) {
    t.diagnostic(errors.join('\n'));
    try {
      const { data } = await command('Page.captureScreenshot');
      await writeFile(join(process.env.RUNNER_TEMP || tmpdir(), 'deciflow-browser.png'), Buffer.from(data, 'base64'));
    } catch (captureError) {
      t.diagnostic(captureError.message);
    }
    throw error;
  }
});
