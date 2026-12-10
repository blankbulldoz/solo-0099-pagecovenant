import {$, racks, read, request} from './inputs.js';
import {details, message, renderDecision, save} from './results.js';

const downloads = {extract:'recovered-pages.bin', reseal:'resealed.pcv', author:'witness.pcv'};
const groupJobs = new Set(['adjudicate','extract','compare','issue','verify','receive']);
const buttons = Array.from(document.querySelectorAll('button'));

function json(id) {
  try { return JSON.parse($(id).value); }
  catch { throw new Error('请输入有效的 JSON。'); }
}

function range() {
  return {start: $('start').valueAsNumber, stop: $('stop').valueAsNumber};
}

async function main() {
  const labels = await (await request('examples')).json();
  const sources = racks($('sources'), labels);
  const against = racks($('against'), labels);
  function group(collection) {
    return Promise.all(collection.map(slot => slot.current()).filter(Boolean).map(read));
  }
  async function body(job) {
    if (job === 'author') return json('draft');
    if (groupJobs.has(job)) {
      const document = {...range(), state: $('state').value || null};
      if (job === 'verify') document.certificate = json('certificate');
      const inputs = await group(sources);
      const second = job === 'compare' ? await group(against) : undefined;
      return {...document, inputs, against:second};
    }
    const source = sources[Number($('single').value)].current();
    const [version, storage] = $('storage').value.split(':');
    const page = $('page').valueAsNumber;
    return {wire:await read(source), page, version:Number(version), storage};
  }
  async function run(job) {
    for (const button of buttons) button.disabled = true;
    message('正在等待服务结果…');
    try {
      const document = await body(job);
      const response = await request(job, {method:'POST', headers:{'Content-Type':'application/json'},
                                           body:JSON.stringify(document)});
      if (downloads[job]) {
        save(await response.blob(), downloads[job]);
        message('字节已交给浏览器下载。');
        return;
      }
      const result = await response.json();
      if (job === 'adjudicate') renderDecision(result);
      else if (job === 'issue') {
        $('certificate').value = JSON.stringify(result, null, 2);
        $('certificate-box').open = true;
      } else details(result);
      message(job === 'verify' ? '凭证已复核。' : '操作已完成。');
    } catch (error) { message(error.message, true); }
    finally { for (const button of buttons) button.disabled = false; }
  }
  $('demo').addEventListener('click', () => {
    ['north','east','west'].forEach((key, index) => sources[index].choose(key));
    ['north','east-next','west-aligned'].forEach((key, index) => against[index].choose(key));
    $('start').value = '0';
    $('stop').value = '8';
    void run('adjudicate');
  });
  for (const job of ['adjudicate','receive']) $(job).addEventListener('click', () => void run(job));
  for (const button of document.querySelectorAll('[data-job]')) {
    button.addEventListener('click', () => void run(button.dataset.job));
  }
  $('load-draft').addEventListener('click', async () => {
    try {
      $('draft').value = JSON.stringify(await (await request('example-draft')).json(), null, 2);
    } catch (error) { message(error.message, true); }
  });
  $('save-certificate').addEventListener('click', () => {
    try {
      save(new Blob([JSON.stringify(json('certificate'), null, 2)], {type:'application/json'}), 'release.json');
    } catch (error) { message(error.message, true); }
  });
}

main().catch(error => message(error.message, true));
