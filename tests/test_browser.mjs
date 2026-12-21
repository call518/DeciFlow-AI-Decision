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
  settings: { engine: 'laya', model: 'english', taskId: task.id, trigger: 'manual', mode: 'realtime', processingPolicy: 'latest' },
  counts: { skippedBytes: 37971, advancedBytes: 100000 },
};
const result = {
  input: 'long-input'.repeat(50), source: source.path, elapsedMs: 10,
  decisionDefinitions: { category: profile.questions.category },
  decisions: { category: { type: 'choice', choice: 'normal', probabilities: { normal: 1 } } },
};
const failed = { ...result, input:result.input+'\nframe\nnext', eventCount:2, eventLineCounts:[2,1], actionExecution: { name: 'Mock', status: 'failed', elapsedMs: 1, error: 'Test failure' } };
let polls = 0;
let backlogChecks = 0;
let showActiveProcessAll = false;
const analysisRequests = [];
let settingsWrites = 0;
const probes=[];
let pendingStatus;
const generationRequests=[];
const defaults=Object.fromEntries(['CRITERIA','ANALYSIS'].flatMap(feature=>Object.entries({
  PROVIDER:'OpenAI',OPENAI_MODEL:'test-model',OPENAI_ALIAS:'OpenAI',COMPATIBLE_MODEL:'',COMPATIBLE_ALIAS:'',COMPATIBLE_ENDPOINT:'http://host.docker.internal:11434/v1',TIMEOUT:'600'
}).map(([key,value])=>[feature+'_'+key,value])));
const api = {
  status: { host: { hostname: 'Test', os: 'Linux', addresses: ['127.0.0.1'] }, engine: 'laya', model: 'english', configured: true, profiles: { [profile.id]: profile.label } },
  'reset/status': {dataDirectory: '/test'},
  configuration: { ai:{...defaults},openaiEndpoint:'https://api.openai.com/v1',
    compatibleDefault:'http://host.docker.internal:11434/v1',compatibleKeys:{},
    fields: [{key:'DECISION_ENGINE', group:'Engine', label:'Decision Engine', value:'laya', fallback:'laya', options:['laya','jev'], source:'Default'},
    {key:'LAYA_CONCURRENCY', group:'Laya', label:'Concurrent Requests', value:'4', fallback:'4', source:'Default'}], overrides:{}, credentials:{}, environment:[] },
  'engine-health': { engine: 'laya', connection: 'connected' },
  actions: { actions: [] }, sources: { sources: [source] }, criteria: { profiles: { [profile.id]: profile } },
  'ssh-hosts': { hosts: [] }, 'ssh-keys': { keys: [] }, settings: { resultsPerPage: 30 },
};
function respond(path, query, body) {
  if (path === 'jobs/' + run.jobId + '/backlog') {
    backlogChecks++;
    return { checkedAt: '2026-01-01T00:00:00Z', files: [
      { source: source.path, bytes: 2048 },
      { source: '/rotated.log', bytes: null, reason: 'changed' },
    ] };
  }
  if(path==='criteria/samples')return {files:[source.path,'/second.log'],sampleFiles:Array.from({length:100},(_,i)=>i%2),samples:Array.from({length:100},(_,i)=>'sample-'+i)};
  if(path==='criteria/generate'){
    generationRequests.push(body);
    return {profile:{...profile,label:'Generated profile'},analysisPurpose:'Review inputs'};
  }
  if(path==='ai/probe'){
    probes.push(body);
    if(body.provider==='OpenAI')return {models:Array.from({length:95},(_,i)=>'official-model-'+i)};
    return {models:['local-test:4b','long-name-'.repeat(20)]};
  }
  if (path === 'configuration' && body.runtimeOverrides) {
    for(const key of Object.keys(defaults))api.configuration.ai[key]=body.runtimeOverrides[key];
    api.configuration.overrides = body.runtimeOverrides;
    for (const field of api.configuration.fields) {
      field.value = body.runtimeOverrides[field.key] ?? field.fallback;
      field.source = field.key in body.runtimeOverrides ? 'UI Override' : 'Default';
    }
    return api.settings;
  }
  if (path === 'jobs/' + run.jobId + '/analysis') {
    analysisRequests.push(body);
    return body.generate ? { analysis: 'Test analysis', metadata: { model: 'fixture' } }
      : { configuration: {available:true}, resultNumber:2, context:{input:result.input} };
  }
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
    const snapshot = showActiveProcessAll
      ? { ...run, state: 'paused', settings: { ...run.settings, processingPolicy: 'all' } }
      : run;
    return { snapshot, sequence: 2, summary, limit: 30, hasNext: false,
      items: body.action === 'failed' ? items.slice(0, 1) : items };
  }
  return Object.hasOwn(api, path) ? api[path] : undefined;
}

async function serve(req, res) {
  const { pathname, searchParams } = new URL(req.url, 'http://localhost');
  if (pathname.startsWith('/api/')) {
    if (req.method === 'PUT') settingsWrites++;
    let data = '';
    for await (const chunk of req) data += chunk;
    if(pathname==='/api/status' && pendingStatus)await pendingStatus;
    const response = respond(pathname.slice(5), searchParams, JSON.parse(data || '{}'));
    res.writeHead(response ? 200 : 404, { 'Content-Type': 'application/json' });
    return res.end(JSON.stringify(response ?? { error: 'Unexpected API ' + pathname }));
  }
  const path = ['/', '/settings/configuration','/criteria/new'].includes(pathname) ? '/index.html' : pathname;
  if (path === '/logo.png' || path === '/images/GitHub-Logo.png') {
    res.setHeader('Content-Type', 'image/png');
    return res.end(await readFile(path === '/logo.png' ? 'images/DeciFlow-Logo.png' : path.slice(1)));
  }
  if (!/^\/(vendor\/(?:prism|i18next)\/|locales\/)?[\w.-]+\.(html|css|js|json)$/.test(path)) {
    res.writeHead(404);
    return res.end();
  }
  const content = await readFile('public' + path);
  res.setHeader('Content-Type', path.endsWith('.json') ? 'application/json' : path.endsWith('.js') ? 'text/javascript' : path.endsWith('.css') ? 'text/css' : 'text/html');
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

async function exercise(command, origin, language) {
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
  const korean = language === 'ko';
  const chooseLanguage = code => evaluate(`(() => {
    const select = document.querySelector('#ui-language');
    select.value = "${code}";
    select.dispatchEvent(new Event('input', {bubbles:true}));
    select.dispatchEvent(new Event('change', {bubbles:true}));
  })()`);
  if (korean) {
    await resize(1440);
    await check('document.querySelector(".monitor-task-control")?.offsetWidth');
    await click('#nav-configuration');
    await check('document.querySelector("#runtime-configuration legend")');
    const checkSettingsLayout = async width => {
      await resize(width);
      const [language, pageSize, engine] = await evaluate(`[
        '#ui-language', '#results-per-page', '#runtime-configuration select'
      ].map(selector => document.querySelector(selector).getBoundingClientRect().toJSON())`);
      for (const field of [language, pageSize]) {
        assert.ok(field.width > 0 && field.width <= 240);
        assert.equal(field.height, engine.height);
      }
      assert.equal(language.left, engine.left);
      if (width > 700) {
        assert.equal(pageSize.top, language.top);
        assert.ok(pageSize.left > language.right);
      } else {
        assert.equal(pageSize.left, language.left);
        assert.ok(pageSize.top > language.bottom);
      }
    };
    await checkSettingsLayout(1440);
    await checkSettingsLayout(360);
    await resize(1440);
    await click('#disclosure-options input[value=metadata]');
    await chooseLanguage('ko');
    await check('document.documentElement.lang === "ko" && document.querySelector("#runtime-configuration legend")?.textContent === "엔진"');
    await check('document.querySelector("#ui-language").value === "ko" && document.querySelector("#nav-tasks").textContent === "작업"');
    assert.equal(settingsWrites, 0);
    assert.ok(await evaluate('document.querySelector("#runtime-configuration label").textContent.startsWith("판정 엔진")'));
    assert.equal(await evaluate('document.querySelector("#runtime-configuration select").value'), 'laya');
    await checkSettingsLayout(1440);
    await checkSettingsLayout(360);
    assert.ok(await evaluate('document.querySelector("#disclosure-options input[value=metadata]").checked'));
    assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Configuration overflow');
    await resize(1440);
    for (const [page, control, label] of [
      ['sources','add-registered-source','소스 추가'], ['criteria','add-criteria','프로필 추가'],
      ['actions','add-action','액션 추가'], ['ssh-keys','open-add-ssh-key','키 추가'],
    ]) {
      await click('#nav-' + page);
      await check(`document.getElementById("${control}").offsetWidth && document.getElementById("${control}").textContent === "${label}"`);
    }
    await click('#nav-main');
  }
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

  await check(`document.querySelector("#task-list a")?.textContent === "${korean?'보기':'View'}"`);
  await click('#add-task');
  await check('document.querySelector("#task-name").offsetWidth && document.querySelector("#task-policy-field").hidden');
  await evaluate(`(() => {
    for(const [id,value] of [['source-mode','realtime'],['task-policy','latest']]){
      const field=document.getElementById(id);
      field.value=value;
      field.dispatchEvent(new Event('change',{bubbles:true}));
    }
  })()`);
  await check('document.querySelector("#task-policy").offsetWidth && document.querySelector("#task-mode-note").classList.contains("connection-warning")');
  assert.equal(await evaluate('document.querySelector("#task-policy option:checked").textContent'),korean?'최신 데이터만 처리':'Latest Only');
  for(const width of [360,1440]){
    await resize(width);
    assert.ok(await evaluate('document.querySelector("#task-policy").getBoundingClientRect().right<=innerWidth && document.documentElement.scrollWidth<=innerWidth'));
  }
  await click('#task-name');
  await command('Input.insertText', { text: 'Keep this draft' });
  await check('document.querySelector("#task-name").value === "Keep this draft"');
  await click('#nav-main');
  await evaluate("void (globalThis.closedDialog = new Promise(resolve => document.querySelector('#maintenance-dialog').addEventListener('close', () => resolve(true), {once:true})))");
  await click('#maintenance-dialog footer [value=cancel]');
  await command('Runtime.evaluate', {expression: 'closedDialog', awaitPromise:true});
  await check('!document.querySelector("#maintenance-dialog").open && document.querySelector("#task-name").value === "Keep this draft"');
  await click('#nav-main');
  await click('#maintenance-approve');
  await check('document.querySelector(".monitor-task-control")?.offsetWidth');
  await click('#nav-tasks');
  await click('#task-list a', korean?'실행 이력':'History');
  await click('.history-search button', korean?'다음':'Next');
  await check('document.querySelector(".run-history .failed")');
  await click('.history-search button', korean?'이전':'Previous');
  await check('document.querySelector(".run-history .completed")');
  await evaluate('document.querySelector(".history-search input").focus()');
  await command('Input.insertText', { text: 'older' });
  await click('.history-search button', korean?'검색':'Search');
  await check('document.querySelector(".run-history .failed")');
  await evaluate('document.querySelector(".history-search input").value=""');
  await click('.history-search button', korean?'검색':'Search');
  await check('document.querySelector(".run-history .completed")');
  await click('.run-history a', korean?'결과 보기':'View Results');
  await check('document.querySelectorAll("article.result").length === 2');
  await check(`document.querySelector('#result-context').textContent.includes('${korean?'건너뛴 데이터':'Skipped Data'} · 37,971 B (38.0%)')`);
  await click('.metric button.count-failed');
  await check('document.querySelectorAll("article.result").length === 1 && document.querySelector(".action-error-details")');
  assert.equal(await evaluate('document.querySelector(".result-details").open'),korean);
  assert.equal(await evaluate('document.querySelector(".original-input").open'),false);
  assert.equal(await evaluate('document.querySelector(".original-input summary").textContent'),korean?'입력 (2건)':'Input (2)');
  await click('.original-input summary');
  assert.equal(await evaluate('document.querySelectorAll(".original-input .log").length'),2);
  await click('.review-decisions summary');
  for (const width of [1440, 390, 320]) {
    await resize(width);
    assert.ok(await evaluate(`(() => {
      const metric = document.querySelector('#result-context .connection-warning');
      return metric.offsetWidth && metric.getBoundingClientRect().right <= innerWidth;
    })()`), 'Skipped Data overflow at ' + width);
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
  await check(`document.querySelector(".review-actions .caption")?.textContent.includes("${korean?'동의':'Agreed'}") && document.querySelector(".review-agree").disabled`);
  assert.deepEqual(await evaluate('[...document.querySelectorAll(".original-input .log")].map(el=>el.textContent)'), [result.input+'\nframe','next']);
  const checkCount = backlogChecks;
  showActiveProcessAll = true;
  await click('.metric button.count-failed');
  await check('document.querySelector("#result-context .result-compact-button")?.offsetHeight');
  for (const width of [1440, 320]) {
    await resize(width);
    assert.ok(await evaluate(`(() => {
      const backlog = document.querySelector('#result-context .result-compact-button');
      const analysis = document.querySelector('article.result .result-analysis');
      return backlog.offsetHeight === analysis.offsetHeight &&
        backlog.getBoundingClientRect().right <= innerWidth;
    })()`), 'Compact result button size at ' + width);
  }
  assert.equal(backlogChecks, checkCount);
  showActiveProcessAll = false;
  await command('Page.navigate', {url: origin + '/backlog.html?run=' + run.jobId});
  await check(`document.querySelector('#backlog-files dd')?.textContent === "${korean?'2 KiB 대기':'2 KiB pending'}"`);
  assert.equal(backlogChecks, checkCount + 1);
  await resize(320);
  assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll("#backlog-files dt")].every(el=>el.scrollWidth<=el.clientWidth)'));
  await click('#backlog-refresh');
  await until(() => backlogChecks === checkCount + 2, 'explicit backlog refresh');
  await command('Page.navigate', {url: origin + '/analysis.html?run=' + run.jobId + '&result=2'});
  await check('document.querySelector("#analysis-content")?.textContent === "Test analysis"');
  assert.equal(await evaluate('document.querySelector("h2").textContent'), korean?'AI 분석':'AI Analysis');
  assert.deepEqual(analysisRequests.splice(0).map(({generate,language})=>[generate,language]), [[false,language],[true,language]]);
  if (korean) {
    await resize(1440);
    await command('Page.navigate', {url:origin + '/settings/configuration'});
    await check('document.querySelector("#runtime-configuration legend")?.textContent === "엔진"');
    await evaluate(`(() => {
      const select = document.querySelector('#results-per-page');
      select.value = '50';
      select.dispatchEvent(new Event('input', {bubbles:true}));
    })()`);
    await chooseLanguage('en');
    await check('document.querySelector("#language-message")?.textContent.includes("저장")');
    assert.equal(await evaluate('document.querySelector("#ui-language").value'), 'ko');
    assert.equal(await evaluate('document.querySelector("#results-per-page").value'), '50');
    await click('#nav-main');
    await click('#maintenance-approve');
    await check('document.querySelector(".monitor-task-control")?.offsetWidth');
    await click('#nav-configuration');
    await check('document.querySelector("#runtime-configuration legend")');
    await chooseLanguage('en');
    await check('document.documentElement.lang === "en" && document.querySelector("#ui-language")?.value === "en"');
    assert.equal(settingsWrites, 0);
    assert.equal(analysisRequests.length, 0);
    await check('document.querySelector("#runtime-configuration select")?.value === "laya"');
    const number = '#runtime-configuration input[type=text]';
    const toggle = '#runtime-configuration input[type=checkbox]';
    await evaluate('document.querySelector("#runtime-configuration select").focus()');
    for (const type of ['keyDown', 'keyUp']) {
      await command('Input.dispatchKeyEvent', {type, key:'End', windowsVirtualKeyCode:35});
    }
    await check('document.querySelector("#runtime-configuration select").value === "jev"');
    await click('#save-results-settings');
    await click('#maintenance-dialog footer [value=cancel]');
    assert.equal(settingsWrites, 0);
    await click(toggle);
    assert.equal(await evaluate('document.querySelector("#runtime-configuration select").value'), 'laya');
    assert.equal(probes.length,0);
    const choose=async(id,value)=>evaluate(`(() => {
      const field=document.getElementById('${id}');
      field.value='${value}';
      field.dispatchEvent(new Event('input',{bubbles:true}));
      field.dispatchEvent(new Event('change',{bubbles:true}));
    })()`);
    assert.equal(await evaluate('document.querySelector("#ai-ANALYSIS-alias").value'), 'OpenAI');
    assert.equal(await evaluate('document.querySelector("#ai-ANALYSIS-endpoint").readOnly'), true);
    await check('!document.querySelector("#ai-ANALYSIS-key").offsetWidth && document.querySelector("#ai-ANALYSIS-key").closest(".runtime-field").textContent.includes("OPENAI_API_KEY")');
    await choose('ai-CRITERIA-provider','OpenAI Compatible');
    assert.deepEqual(await evaluate(`[...document.querySelectorAll('.ai-settings')].map(section =>
      [...section.querySelectorAll('select:not([hidden]), input:not([type=search]), .ai-probe button')].map(control =>
        control.id ? control.id.split('-').at(-1) : 'probe'))`),
      Array.from({length:2},()=>['provider','alias','endpoint','key','probe','model','timeout']));
    assert.equal(await evaluate('document.querySelector("#ai-CRITERIA-key").value'), 'dummy');
    assert.equal(await evaluate('document.querySelector("#ai-CRITERIA-alias").required'), true);
    assert.deepEqual(await evaluate('[...document.querySelectorAll(".ai-address input")].map(input=>[input.type,input.list])'), [['url',null],['url',null]]);
    await choose('ai-CRITERIA-key','synthetic-key');
    const keyToggle='.ai-settings:has(#ai-CRITERIA-key) .ai-key-controls button';
    assert.ok(await evaluate(`document.querySelector('${keyToggle}').getBoundingClientRect().top >=
      document.querySelector('#ai-CRITERIA-key').getBoundingClientRect().bottom`));
    await click(keyToggle,'Show Key');
    await check('document.querySelector("#ai-CRITERIA-key").type==="text" && document.querySelector("#ai-CRITERIA-key").value==="synthetic-key"');
    await click(keyToggle,'Hide Key');
    await check('document.querySelector("#ai-CRITERIA-key").type==="password"');
    await click(keyToggle,'Show Key');
    await choose('ai-CRITERIA-endpoint','http://ollama.test:22434/v1');
    await check('document.querySelector("#ai-CRITERIA-key").type==="password"');
    assert.equal(await evaluate('document.querySelector("#ai-CRITERIA-key").value'), 'dummy');
    await click('.ai-settings:has(#ai-CRITERIA-endpoint) .ai-address button', 'Restore Default');
    await check('document.querySelector("#ai-CRITERIA-endpoint").value==="http://host.docker.internal:11434/v1"');
    await choose('ai-CRITERIA-alias','Lab Ollama');
    await click('.ai-probe button');
    await click('#ai-CRITERIA-model-models > summary');
    await check('document.querySelectorAll("#ai-CRITERIA-model-models .ai-model-options button").length===2');
    await click('#ai-CRITERIA-model-models button','local-test:4b');
    await check('document.querySelector("#ai-CRITERIA-model").hidden');
    assert.deepEqual(probes,[{feature:'CRITERIA',provider:'OpenAI Compatible',endpoint:'http://host.docker.internal:11434/v1',apiKey:'dummy'}]);
    await click('.ai-settings:has(#ai-ANALYSIS-provider) .ai-probe button');
    await click('#ai-ANALYSIS-model-models > summary');
    await check('document.querySelectorAll("#ai-ANALYSIS-model-models .ai-model-options button").length===95 && document.querySelector("#ai-ANALYSIS-model").value==="test-model"');
    await check('document.activeElement.matches("#ai-ANALYSIS-model-models input[type=search]")');
    const placement=async block=>{
      await evaluate(`(()=>{
        const picker=document.querySelector('#ai-ANALYSIS-model-models');
        picker.open=false;
        document.body.style.paddingBottom='${block==='start'?'100vh':''}';
        picker.querySelector('summary').scrollIntoView({block:'${block}',behavior:'instant'});
        globalThis.modelPlacement=null;
        picker.addEventListener('toggle',()=>{
          const popover=picker.querySelector('.ai-model-popover').getBoundingClientRect();
          const list=picker.querySelector('.ai-model-options').getBoundingClientRect();
          globalThis.modelPlacement={up:picker.classList.contains('opens-up'),inside:popover.top>=0 && popover.bottom<=innerHeight,list:list.height,half:innerHeight/2};
        },{once:true});
        picker.open=true;
      })()`);
      await check('globalThis.modelPlacement');
      return evaluate('globalThis.modelPlacement');
    };
    const below=await placement('end');
    assert.ok(below.up && below.inside && below.list>=120, JSON.stringify(below));
    const above=await placement('start');
    assert.ok(!above.up && above.inside && Math.abs(above.list-above.half)<2, JSON.stringify(above));
    await evaluate('document.body.style.paddingBottom=""');
    await check('document.activeElement.matches("#ai-ANALYSIS-model-models input[type=search]")');
    await command('Input.insertText', {text:'MODEL-94'});
    await check('document.querySelectorAll("#ai-ANALYSIS-model-models .ai-model-options button:not([hidden])").length===1');
    assert.equal(probes.length,2);
    await click('#ai-ANALYSIS-model-models button','official-model-94');
    await check('document.querySelector("#ai-ANALYSIS-model").hidden && document.querySelector("#ai-ANALYSIS-model").value==="official-model-94"');
    await click('#ai-ANALYSIS-model-models > summary');
    await check('document.activeElement.matches("#ai-ANALYSIS-model-models input[type=search]")');
    await check('[...document.querySelectorAll("#ai-ANALYSIS-model-models [aria-pressed=true]")].map(option=>option.textContent).join()==="official-model-94"');
    await click('#ai-ANALYSIS-timeout');
    await check('!document.querySelector("#ai-ANALYSIS-model-models").open');
    await click('#ai-ANALYSIS-model-models > summary');
    await check('document.activeElement.matches("#ai-ANALYSIS-model-models input[type=search]")');
    await command('Input.insertText', {text:'no such model'});
    await check('document.querySelector("#ai-ANALYSIS-model-models [role=status]").textContent==="No matching models." && !document.querySelector("#ai-ANALYSIS-model-models [role=status]").hidden');
    await click('#ai-ANALYSIS-model-models button','Enter Model Manually');
    await check('!document.querySelector("#ai-ANALYSIS-model").hidden');
    assert.ok(await evaluate(`['CRITERIA','ANALYSIS'].every(feature=>{
      const style=field=>getComputedStyle(document.querySelector('#ai-'+feature+'-'+field));
      return ['model','model-models'].every(field=>
        style(field).fontSize===style('alias').fontSize && style(field).fontWeight===style('alias').fontWeight);
    })`));
    await choose('ai-ANALYSIS-model','test-model');
    for(const width of [1440, 720, 360]){
      await resize(width);
      assert.ok(await evaluate(`document.documentElement.scrollWidth<=innerWidth &&
        [...document.querySelectorAll('.ai-settings')].every(section=>{
          const feature=section.querySelector('select').id.split('-')[1];
          const rect=field=>document.querySelector('#ai-'+feature+'-'+field).getBoundingClientRect();
          const provider=rect('provider'),alias=rect('alias');
          const bounds=section.getBoundingClientRect();
          const stacked=innerWidth<=700;
          const endpoint=rect('endpoint'),model=rect('model-models');
          return endpoint.right===model.right &&
            Math.abs(provider.width*2-endpoint.width)<1 &&
            Math.abs(alias.width*2-endpoint.width)<1 &&
            (feature==='ANALYSIS' || (rect('key').left===alias.left && Math.abs(alias.width*2-rect('key').width)<1)) &&
            (stacked ? alias.left===provider.left : alias.left>=bounds.left+bounds.width/2) &&
            provider.width<=544 && alias.width<=544 && alias.right<=innerWidth;
        })`), 'AI settings alignment at ' + width);
    }
    await resize(1440);
    await evaluate('window.beforeSettingsSave = true');
    await click(number);
    await evaluate('document.querySelector("#runtime-configuration input[type=text]").select()');
    await command('Input.insertText', {text:'8'});
    await click('#save-results-settings');
    await until(() => settingsWrites === 1, 'configuration write');
    assert.deepEqual(api.configuration.overrides, {...defaults,CRITERIA_PROVIDER:'OpenAI Compatible',
      CRITERIA_COMPATIBLE_ALIAS:'Lab Ollama',CRITERIA_COMPATIBLE_MODEL:'local-test:4b',LAYA_CONCURRENCY:'8'});
    await check('!window.beforeSettingsSave && document.querySelector("#ai-CRITERIA-model")?.value==="local-test:4b"');
    await check('!window.beforeSettingsSave && document.querySelector("#runtime-configuration input[type=text]")?.value === "8"');
    api.status.authoring={provider:'OpenAI Compatible',alias:'Lab Ollama',available:true,model:'local-test:4b',endpoint:'http://host.docker.internal:11434/v1',timeout:600};
    let releaseStatus;
    pendingStatus=new Promise(resolve=>{releaseStatus=resolve;});
    await command('Page.navigate',{url:origin+'/criteria/new'});
    await click('.criteria-generator summary');
    await check('document.querySelector(".criteria-generator select")?.options.length===2');
    await evaluate('document.querySelector(".criteria-generator select").selectedIndex=1');
    await evaluate(`document.querySelector('.criteria-generator input[aria-label="Sample Count"]').value="100"`);
    await click('.criteria-generator button','Preview Source Samples');
    await check('document.querySelectorAll(".criteria-sample-list .result-source-path").length===10');
    for(const width of [1440,360]){
      await resize(width);
      assert.ok(await evaluate('Array.from(document.querySelectorAll(".criteria-file-counts,.criteria-sample-list,.criteria-samples .result-source")).every(el=>el.offsetWidth && el.scrollWidth<=el.clientWidth && el.getBoundingClientRect().right<=innerWidth)'));
    }
    await check('document.querySelector(".criteria-generator button.primary").disabled');
    releaseStatus();
    await check('!document.querySelector(".criteria-generator button.primary").disabled');
    await click('.criteria-sample-list button');
    await check('document.querySelector(".criteria-file-counts strong").textContent==="Samples: 49"');
    await click('.criteria-generator button.primary');
    await check('document.querySelector(".profile-settings input")?.value==="Generated profile"');
    assert.equal(generationRequests.length,1);
    assert.equal(generationRequests[0].samples.length,99);
    assert.deepEqual(generationRequests[0].destination,api.status.authoring);
  }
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
    for (const language of ['en', 'ko']) {
      delete failed.reviewerDecisions;
      delete failed.reviewedAt;
      await exercise(command, 'http://127.0.0.1:' + server.address().port, language);
    }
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
