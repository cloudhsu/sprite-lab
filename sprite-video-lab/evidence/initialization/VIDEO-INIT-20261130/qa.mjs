// Scoped initialization QA, using the existing project's owned-tab CDP helper.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';

const run = process.argv[2];
if (run && !/^A\d{2}$/.test(run)) throw Error('Use an append-only run ID such as A02.');
const folder = new URL(run ? './' + run + '/' : './', import.meta.url);
const output = new URL('browser-check.json', folder);
if (fs.existsSync(output)) throw Error('Receipt exists; preserve it and use an appended review for a rerun.');
fs.mkdirSync(folder, {recursive: true});
const results = [];
for (const [name, url] of [
  ['workflow', 'http://127.0.0.1:8766/viewer/'],
  ['devlogs', 'http://127.0.0.1:8766/devlogs/']
]) {
  const response = await fetch(url);
  if (!response.ok) throw Error('HTTP ' + response.status + ': ' + url);
  const {call, close} = await openPage(url);
  try {
    const result = await call('Runtime.evaluate', {
      expression: `(async()=>{await document.fonts.ready;return {heading:document.querySelector('h1')?.textContent,title:document.title,steps:document.querySelectorAll('.step').length,topics:document.querySelectorAll('.topic').length,body:document.body.innerText,links:[...document.querySelectorAll('a[href]')].map(a=>a.href)}})()`,
      awaitPromise: true, returnByValue: true
    });
    if (result.exceptionDetails) throw Error(JSON.stringify(result.exceptionDetails));
    const value = result.result.value;
    if (value.heading !== '2D 精靈圖研究｜關鍵幀影片轉精靈圖') throw Error('Series heading drift');
    if (name === 'workflow' && (value.steps !== 6 || !value.body.includes('作者尚未驗收') || !value.body.includes('目前執行預算 0'))) throw Error('Workflow status or stages missing');
    if (name === 'devlogs' && (value.topics !== 0 || !value.body.includes('0個主題'))) throw Error('Empty diary status drift');
    const links = [];
    for (const href of [...new Set(value.links)]) {
      const linked = await fetch(href);
      if (!linked.ok) throw Error('Broken link ' + href + ': ' + linked.status);
      links.push({url: href, status: linked.status});
    }
    const widths = [];
    for (const width of [1280, 390]) {
      await call('Emulation.setDeviceMetricsOverride', {width, height: 900, deviceScaleFactor: 1, mobile: false});
      const measured = await call('Runtime.evaluate', {expression: '({viewport:innerWidth,document:document.documentElement.scrollWidth})', returnByValue: true});
      if (measured.result.value.document > width) throw Error('Horizontal overflow at ' + width);
      widths.push(measured.result.value);
      if (name === 'workflow') {
        const shot = await call('Page.captureScreenshot', {format: 'png', captureBeyondViewport: true});
        fs.writeFileSync(new URL('flow-' + width + '.png', folder), Buffer.from(shot.data, 'base64'));
      }
    }
    results.push({name, url, http: response.status, heading: value.heading, steps: value.steps, topics: value.topics, widths, links});
  } finally {
    await close();
  }
}
const outside = await fetch('http://127.0.0.1:8766/lab-registry.json');
if (outside.status !== 404) throw Error('Unexpected parent registry exposure');
const record = {status: 'PASS', scope: 'Initialization pages only; no video or sprite art validated', recorded_at_utc: new Date().toISOString(), results, parent_registry_http: outside.status};
fs.writeFileSync(output, JSON.stringify(record, null, 2) + '\n');
console.log(JSON.stringify({status: record.status, pages: results.length, receipt: output.pathname}));
