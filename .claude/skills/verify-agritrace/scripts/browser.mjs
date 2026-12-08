#!/usr/bin/env node
// Lái Chrome headless của bản kiểm chứng đang chạy (do verify.mjs up dựng) qua DevTools Protocol. Mỗi lệnh gắn vào
// cùng một tab nên trạng thái (cookie, trang) giữ giữa các lệnh. Mọi lệnh ghi vào <evidence>/actions.log.
//
//   B="node .claude/skills/verify-agritrace/scripts/browser.mjs"
//   $B goto /dang-nhap                                  # đường dẫn tương đối tính từ WEB của bản này
//   $B click --role tab --name "Cán bộ HTX"
//   $B fill --label "Tài khoản" --value admin@htx-demo.local
//   $B click --role button --name "Vào bảng điều khiển"
//   $B wait-url /quan-ly/dashboard        $B wait-text "Bảng điều khiển"
//   $B text [--path dashboard.txt]        $B screenshot --path dashboard.png [--full]
//   $B select --label "Trạng thái" --option "Được phép sử dụng"   (ô <select> gốc)
//   $B upload --file scripts/demo-assets/gieo-trong.jpg [--index 0]   (ô <input type=file> ẩn sau nút "Tải ...")
//   $B url | eval "<js>" | press --key Enter | viewport --width 390 --height 844
//   $B dev-login --email kythuat@htx-demo.local   # CHỈ để dựng tiền điều kiện, không chứng minh đăng nhập
//   $B logout-all                                  # xóa mọi cookie của trình duyệt
//
// --role: button | link | tab | menuitem | option | checkbox | radio | textbox | combobox | dialog | ...
// Tên so khớp = aria-label, hoặc chữ hiển thị (gộp khoảng trắng). --prefix để so khớp đầu tên.
// --path tương đối thì ghi vào thư mục evidence của bản đang chạy.
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Hai thư mục tách biệt: SUT = mã nguồn được kiểm (repo phát triển, chỉ đọc, đặt bằng SUT_DIR);
// WORK = repo kiểm thử chứa skill này, nơi ghi trạng thái run và bằng chứng (runs/).
const WORK = resolve(dirname(fileURLToPath(import.meta.url)), '../../../..');
const SUT = resolve(process.env.SUT_DIR ?? '/Users/macos/Downloads/truyXuatNongsan');
const CURRENT = join(WORK, 'runs', 'current.json');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function state() {
  if (!existsSync(CURRENT)) fail('chưa có bản nào. Chạy verify.mjs up.');
  const { runDir } = JSON.parse(readFileSync(CURRENT, 'utf8'));
  const s = JSON.parse(readFileSync(join(runDir, 'state.json'), 'utf8'));
  if (s.downAt) fail(`bản ${s.runId} đã dọn. Chạy verify.mjs up.`);
  return s;
}
function fail(msg) {
  console.error(`[browser] LỖI: ${msg}`);
  try {
    record(`FAIL ${msg}`);
  } catch {
    /* chưa có state */
  }
  process.exit(1);
}

const S = state();
const WEB = `http://localhost:${S.ports.web}`;
const CDP = `http://127.0.0.1:${S.ports.cdp}`;
const argv = process.argv.slice(2);
const cmd = argv[0];
const opt = (name) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : undefined;
};
const flag = (name) => argv.includes(`--${name}`);
const positional = argv.slice(1).filter((a, i, all) => !a.startsWith('--') && !(all[i - 1] ?? '').startsWith('--'));

function record(line) {
  mkdirSync(S.evidenceDir, { recursive: true });
  appendFileSync(join(S.evidenceDir, 'actions.log'), `${new Date().toISOString()} ${line}\n`);
}
const outPath = (p) => {
  const full = isAbsolute(p) ? p : join(S.evidenceDir, p);
  mkdirSync(dirname(full), { recursive: true });
  return full;
};

/** Gắn vào tab trang đầu tiên (tạo nếu chưa có). */
async function attach() {
  let targets = await (await fetch(`${CDP}/json/list`)).json();
  let page = targets.find((t) => t.type === 'page');
  if (!page) {
    page = await (await fetch(`${CDP}/json/new?about:blank`, { method: 'PUT' })).json();
  }
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok, ko) => {
    ws.onopen = ok;
    ws.onerror = () => ko(new Error('không kết nối được CDP'));
  });
  let id = 0;
  const pending = new Map();
  const inflight = new Set();
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { ok, ko, timer } = pending.get(msg.id);
      pending.delete(msg.id);
      clearTimeout(timer);
      msg.error ? ko(new Error(msg.error.message)) : ok(msg.result);
    } else if (msg.method === 'Network.requestWillBeSent') inflight.add(msg.params.requestId);
    else if (['Network.responseReceived', 'Network.loadingFinished', 'Network.loadingFailed'].includes(msg.method))
      inflight.delete(msg.params.requestId);
  };
  const send = (method, params = {}) =>
    new Promise((ok, ko) => {
      const n = ++id;
      const timer = setTimeout(() => pending.delete(n) && ko(new Error(`CDP quá 30s: ${method}`)), 30_000);
      pending.set(n, { ok, ko, timer });
      ws.send(JSON.stringify({ id: n, method, params }));
    });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Network.enable');
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? 'lỗi trong trang');
    return r.result.value;
  };
  /** Đợi tải xong và mạng yên 500ms (tối đa 10s). */
  const settle = async () => {
    const deadline = Date.now() + 10_000;
    while (Date.now() < deadline && (await evaluate('document.readyState').catch(() => '')) !== 'complete') await sleep(100);
    let quiet = Date.now();
    while (Date.now() < deadline) {
      if (inflight.size) quiet = Date.now();
      else if (Date.now() - quiet >= 500) break;
      await sleep(100);
    }
    await sleep(200);
  };
  return { send, evaluate, settle, close: () => ws.close() };
}

// Tìm phần tử theo vai trò + tên truy cập được (đơn giản hóa), chỉ phần tử đang hiện.
const FIND = `
window.__vfind = (role, name, prefix) => {
  const sel = {
    button: 'button, [role="button"], input[type="submit"], input[type="button"]',
    link: 'a[href], [role="link"]',
    textbox: 'input:not([type]), input[type="text"], input[type="email"], input[type="tel"], input[type="password"], input[type="search"], input[type="number"], textarea, [role="textbox"]',
    checkbox: 'input[type="checkbox"], [role="checkbox"]',
    radio: 'input[type="radio"], [role="radio"]',
    heading: 'h1, h2, h3, h4, h5, h6, [role="heading"]',
  }[role] ?? '[role="' + role + '"]';
  const norm = (s) => (s || '').replace(/\\s+/g, ' ').trim();
  const label = (el) => norm(el.getAttribute('aria-label') || (el.labels && el.labels[0] && el.labels[0].innerText) || el.innerText || el.value || el.getAttribute('title') || el.getAttribute('placeholder'));
  const want = norm(name);
  const all = [...document.querySelectorAll(sel)].filter((el) => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  return all.find((el) => (prefix ? label(el).startsWith(want) : label(el) === want))
      || (!prefix && all.find((el) => label(el).includes(want)));
};
// Ô nhập theo nhãn: <label> bọc ô, label[for], aria-label, rồi placeholder.
window.__vfield = (text) => {
  const norm = (s) => (s || '').replace(/\\s+/g, ' ').replace(/\\*$/, '').trim();
  const want = norm(text);
  const CTRL = 'input:not([type="hidden"]), textarea, select, [contenteditable="true"], [role="combobox"]';
  for (const lab of document.querySelectorAll('label')) {
    const own = norm([...lab.childNodes].filter((n) => n.nodeType === 3 || (n.nodeType === 1 && !n.matches(CTRL) && !n.querySelector(CTRL))).map((n) => n.textContent).join(' '));
    if (own === want || own.startsWith(want + ' ') || own.replace(/\\s*\\*\\s*$/, '') === want) {
      const c = lab.control || lab.querySelector(CTRL) || (lab.htmlFor && document.getElementById(lab.htmlFor));
      if (c && c.getClientRects().length) return c;
    }
  }
  return [...document.querySelectorAll(CTRL)].find((el) => el.getClientRects().length && (norm(el.getAttribute('aria-label')) === want || norm(el.getAttribute('placeholder')) === want));
};`;

async function center(p, finder) {
  return p.evaluate(`(() => { ${FIND}
    const el = ${finder};
    if (!el) return null;
    el.scrollIntoView({ block: 'center', inline: 'center' });
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, tag: el.tagName.toLowerCase() };
  })()`);
}

async function mouseClick(p, x, y) {
  for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased'])
    await p.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
}

async function waitUntil(p, expr, timeoutMs, what) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (await p.evaluate(expr).catch(() => false)) return;
    await sleep(250);
  }
  fail(`hết ${timeoutMs / 1000}s mà chưa thấy ${what}. URL: ${await p.evaluate('location.href').catch(() => '?')}`);
}

const p = await attach();
const timeout = Number(opt('timeout') ?? 15_000);
try {
  switch (cmd) {
    case 'goto': {
      const target = positional[0] ?? '/';
      const url = /^https?:/.test(target) ? target : `${WEB}${target.startsWith('/') ? '' : '/'}${target}`;
      await p.send('Page.navigate', { url });
      await p.settle();
      const now = await p.evaluate('location.href');
      record(`goto ${url} -> ${now}`);
      console.log(now);
      break;
    }
    case 'click': {
      const role = opt('role') ?? 'button';
      const name = opt('name') ?? fail('thiếu --name');
      let at = null;
      const deadline = Date.now() + timeout;
      while (!at && Date.now() < deadline) {
        at = await center(p, `__vfind(${JSON.stringify(role)}, ${JSON.stringify(name)}, ${flag('prefix')})`);
        if (!at) await sleep(250);
      }
      if (!at) fail(`không thấy ${role} "${name}" đang hiện`);
      await mouseClick(p, at.x, at.y);
      await p.settle();
      record(`click ${role} "${name}" -> ${await p.evaluate('location.pathname')}`);
      console.log(`đã bấm ${role} "${name}"`);
      break;
    }
    case 'fill': {
      const label = opt('label') ?? fail('thiếu --label');
      const value = opt('value') ?? '';
      let at = null;
      const deadline = Date.now() + timeout;
      while (!at && Date.now() < deadline) {
        at = await center(p, `__vfield(${JSON.stringify(label)})`);
        if (!at) await sleep(250);
      }
      if (!at) fail(`không thấy ô nhập có nhãn "${label}"`);
      // Gõ như người dùng: bấm vào ô, chọn hết, chèn chữ (React nhận sự kiện input thật)
      await mouseClick(p, at.x, at.y);
      await p.evaluate(`(() => { const el = document.activeElement; if (el && el.select) el.select(); })()`);
      await p.send('Input.insertText', { text: value });
      await p.settle();
      const shown = /password/i.test(label) || /mật khẩu/i.test(label) ? '***' : value;
      record(`fill "${label}" = ${JSON.stringify(shown)}`);
      console.log(`đã điền "${label}"`);
      break;
    }
    case 'select': {
      // <select> gốc: chọn theo chữ hiển thị của option, phát sự kiện change như người dùng chọn
      const label = opt('label') ?? fail('thiếu --label');
      const option = opt('option') ?? fail('thiếu --option');
      const res = await p.evaluate(`(() => { ${FIND}
        const el = __vfield(${JSON.stringify(label)});
        if (!el || el.tagName !== 'SELECT') return 'không thấy <select> có nhãn';
        const o = [...el.options].find((o) => o.text.trim() === ${JSON.stringify(option)});
        if (!o) return 'không có option; có: ' + [...el.options].map((o) => o.text.trim()).join(' | ');
        el.focus();
        Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(el, o.value);
        el.dispatchEvent(new Event('change', { bubbles: true }));
        return 'ok';
      })()`);
      if (res !== 'ok') fail(`select "${label}": ${res}`);
      await p.settle();
      record(`select "${label}" = "${option}"`);
      console.log(`đã chọn "${option}" ở "${label}"`);
      break;
    }
    case 'upload': {
      // Chọn tệp cho <input type="file"> (thường ẩn sau nút "Tải ..."): --file <đường dẫn> [--index n] trong số ô tệp của trang
      const file = resolve(opt('file') ?? fail('thiếu --file'));
      if (!existsSync(file)) fail(`không có tệp ${file}`);
      const index = Number(opt('index') ?? 0);
      const { root } = await p.send('DOM.getDocument', { depth: 0 });
      const { nodeIds } = await p.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: 'input[type="file"]' });
      if (!nodeIds[index]) fail(`trang có ${nodeIds.length} ô tệp, không có ô số ${index}`);
      await p.send('DOM.setFileInputFiles', { nodeId: nodeIds[index], files: [file] });
      await p.settle();
      record(`upload ${file} -> ô tệp #${index}`);
      console.log(`đã chọn tệp ${file}`);
      break;
    }
    case 'press': {
      const key = opt('key') ?? 'Enter';
      const code = { Enter: 13, Escape: 27, Tab: 9 }[key];
      for (const type of ['keyDown', 'keyUp'])
        await p.send('Input.dispatchKeyEvent', { type, key, code: key, windowsVirtualKeyCode: code, text: key === 'Enter' && type === 'keyDown' ? '\r' : undefined });
      await p.settle();
      record(`press ${key}`);
      break;
    }
    case 'wait-text': {
      const text = positional[0] ?? fail('thiếu chữ cần đợi');
      await waitUntil(p, `document.body.innerText.includes(${JSON.stringify(text)})`, timeout, `chữ "${text}"`);
      record(`wait-text "${text}" OK`);
      console.log(`thấy "${text}"`);
      break;
    }
    case 'wait-url': {
      const part = positional[0] ?? fail('thiếu đoạn URL');
      await waitUntil(p, `location.href.includes(${JSON.stringify(part)})`, timeout, `URL chứa "${part}"`);
      await p.settle();
      const now = await p.evaluate('location.href');
      record(`wait-url "${part}" OK (${now})`);
      console.log(now);
      break;
    }
    case 'url':
      console.log(await p.evaluate('location.href'));
      break;
    case 'text': {
      const body = await p.evaluate(`'URL: ' + location.href + '\\nTITLE: ' + document.title + '\\n\\n' + document.body.innerText`);
      if (opt('path')) {
        writeFileSync(outPath(opt('path')), body);
        record(`text -> ${opt('path')}`);
      }
      console.log(body);
      break;
    }
    case 'screenshot': {
      const path = outPath(opt('path') ?? `shot-${Date.now()}.png`);
      const shot = await p.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: flag('full') });
      writeFileSync(path, Buffer.from(shot.data, 'base64'));
      record(`screenshot -> ${path}`);
      console.log(path);
      break;
    }
    case 'eval':
      console.log(JSON.stringify(await p.evaluate(positional[0] ?? 'null'), null, 2));
      break;
    case 'viewport': {
      const width = Number(opt('width') ?? 1280);
      const height = Number(opt('height') ?? 800);
      await p.send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 1024 });
      record(`viewport ${width}x${height}`);
      break;
    }
    case 'dev-login': {
      // Lối tắt dev (/api/dev/login) để dựng tiền điều kiện. KHÔNG dùng làm bằng chứng cho tính năng đăng nhập.
      const email = opt('email') ?? fail('thiếu --email');
      if (!(await p.evaluate('location.href')).startsWith(WEB)) {
        await p.send('Page.navigate', { url: `${WEB}/` });
        await p.settle();
      }
      const status = await p.evaluate(`(async () => {
        await fetch('/api/session', { credentials: 'same-origin' });
        const m = document.cookie.split('; ').find((c) => c.startsWith('XSRF-TOKEN='));
        const res = await fetch('/api/dev/login', { method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-XSRF-TOKEN': m ? decodeURIComponent(m.slice(11)) : '' },
          body: JSON.stringify({ email: ${JSON.stringify(email)} }) });
        return res.status;
      })()`);
      record(`dev-login ${email} -> ${status} (lối tắt tiền điều kiện)`);
      if (status !== 204) fail(`dev-login trả ${status}`);
      console.log(`đã đăng nhập nhanh ${email}`);
      break;
    }
    case 'logout-all':
      await p.send('Network.clearBrowserCookies');
      record('logout-all (xóa cookie)');
      break;
    default:
      console.log('Lệnh: goto | click | fill | select | upload | press | wait-text | wait-url | url | text | screenshot | eval | viewport | dev-login | logout-all');
      process.exitCode = cmd ? 1 : 0;
  }
} finally {
  p.close();
}
process.exit(process.exitCode ?? 0);
