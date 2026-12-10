export const API = '/pagecovenant/api/';
export const $ = id => document.getElementById(id);
const MAX_WIRE = 1500000;

export function b64(buffer) {
  const bytes = new Uint8Array(buffer);
  if (bytes.length > MAX_WIRE) throw new Error('原件超过字节上限。');
  let text = '';
  for (let at = 0; at < bytes.length; at += 8192) {
    text += String.fromCharCode(...bytes.subarray(at, at + 8192));
  }
  return btoa(text);
}

export async function request(path, options) {
  const response = await fetch(API + path, options);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const fault = data.fault;
    const position = Number.isInteger(fault?.offset) ? `（字节 ${fault.offset}）` : '';
    throw new Error(fault ? fault.detail + position : '接件繁忙或连接已关闭，请重试。');
  }
  return response;
}

export function racks(parent, labels) {
  return ['甲', '乙', '丙'].map(slot => {
    const holder = document.createElement('div');
    const title = document.createElement('strong');
    const info = document.createElement('span');
    const file = document.createElement('input');
    const select = document.createElement('select');
    const clear = document.createElement('button');
    title.textContent = '来源 · ' + slot;
    info.textContent = '未选原件';
    file.type = 'file';
    file.setAttribute('aria-label', `${parent.id === 'sources' ? '当前组' : '第二组'}来源 ${slot} 的文件`);
    select.setAttribute('aria-label', `来源 ${slot} 的示范原件`);
    select.add(new Option('选择示范', ''));
    for (const [key, label] of Object.entries(labels)) select.add(new Option(label, key));
    clear.className = 'secondary';
    clear.textContent = '清空';
    let source = null;
    function choose(key) {
      file.value = '';
      select.value = key;
      source = key ? {key} : null;
      info.textContent = key ? labels[key] : '未选原件';
    }
    file.addEventListener('change', () => {
      if (!file.files[0]) return;
      select.value = '';
      source = {file: file.files[0]};
      info.textContent = source.file.name;
    });
    select.addEventListener('change', () => choose(select.value));
    clear.addEventListener('click', () => choose(''));
    holder.className = 'source';
    holder.append(title, info, file, select, clear);
    parent.append(holder);
    return {choose, current: () => source};
  });
}

export async function read(source) {
  if (!source) throw new Error('请先选择原件。');
  if (source.file) {
    if (source.file.size > MAX_WIRE) throw new Error('原件超过字节上限。');
    return b64(await source.file.arrayBuffer());
  }
  const response = await request(`examples/${encodeURIComponent(source.key)}`);
  return b64(await response.arrayBuffer());
}
