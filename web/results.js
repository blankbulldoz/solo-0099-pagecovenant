import {$} from './inputs.js';

const STATES = {readable:'可交接', released:'撤页', pending:'待补证', conflict:'冲突', unseen:'未见'};

export function message(text, fault = false) {
  $('status').textContent = text;
  $('status').dataset.fault = String(fault);
}

export function renderDecision(data) {
  $('medium').textContent = `${data.medium} · ${data.pages} 页 · ${data.sources.join(' / ')}`;
  $('counts').replaceChildren();
  for (const [state, label] of Object.entries(STATES)) {
    const counter = document.createElement('span');
    counter.textContent = `${label} ${data.counts[state] ?? 0}`;
    $('counts').append(counter);
  }
  $('rows').replaceChildren();
  for (const row of data.verdicts) {
    const line = $('rows').insertRow();
    line.insertCell().textContent = row.page;
    line.insertCell().textContent = row.generation || '—';
    const pill = document.createElement('span');
    pill.className = 'pill';
    pill.dataset.state = row.state;
    pill.textContent = STATES[row.state];
    line.insertCell().append(pill);
    line.insertCell().textContent = row.choices.map(item => {
      const value = item.kind === 'withdraw' ? '撤页' : item.digest.slice(0, 10);
      return `${item.lanes.join(' + ')} · ${value}`;
    }).join(' / ') || '—';
  }
  if (!data.verdicts.length) {
    const cell = $('rows').insertRow().insertCell();
    cell.colSpan = 4;
    cell.textContent = '该范围没有匹配的裁决。';
  }
}

export function details(data) {
  $('details').hidden = false;
  $('details').textContent = JSON.stringify(data, null, 2);
}

export function save(blob, name) {
  const href = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = href;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
}
