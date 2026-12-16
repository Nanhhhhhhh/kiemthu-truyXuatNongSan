#!/usr/bin/env node
// Lái app mobile (apps/mobile, Expo) chạy native trong Android emulator qua Expo Go, gọi backend của bản kiểm chứng
// đang chạy (verify.mjs up phải chạy trước). Lái bằng adb: đọc cây giao diện (uiautomator dump), chạm theo chữ hoặc
// nhãn trợ năng (content-desc), gõ phím, chụp màn. Mọi lệnh ghi vào <evidence>/mobile/actions.log.
//
//   M() { node .claude/skills/verify-agritrace/scripts/mobile.mjs "$@"; }
//   M up                     # boot emulator (read-only), adb reverse, Metro, mở app trong Expo Go, đợi màn đầu
//   M doctor                 # kiểm chỉ đọc
//   M text [--path f.txt]    # liệt kê phần tử đang hiện: [lớp] chữ | nhãn trợ năng
//   M tap --desc "Vào bảng điều khiển"    | M tap --text "Quên mật khẩu?" [--prefix]
//   M fill --desc "Tài khoản" --value admin@htx-demo.local    # chỉ ký tự ASCII (giới hạn của adb input text)
//   M wait-text "Tổng quan" [--timeout ms]        M screenshot --path dang-nhap.png
//   M back | M scroll [--up] | M reload            # nút Back, vuốt, nạp lại app
//   M down                   # dừng Metro + emulator của bản này (bằng chứng giữ nguyên)
import { execFileSync, spawn, spawnSync } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, openSync, readFileSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import { dirname, isAbsolute, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Hai thư mục tách biệt: SUT = mã nguồn được kiểm (repo phát triển, chỉ đọc, đặt bằng SUT_DIR);
// WORK = repo kiểm thử chứa skill này, nơi ghi trạng thái run và bằng chứng (runs/).
const WORK = resolve(dirname(fileURLToPath(import.meta.url)), '../../../..');
const SUT = resolve(process.env.SUT_DIR ?? '/Users/macos/Downloads/truyXuatNongsan');
const MOBILE = join(SUT, 'apps', 'mobile');
const CURRENT = join(WORK, 'runs', 'current.json');
const SDK_CANDIDATES = [
  process.env.ANDROID_HOME,
  process.env.ANDROID_SDK_ROOT,
  '/opt/homebrew/share/android-commandlinetools',
  `${process.env.HOME}/Library/Android/sdk`,
].filter(Boolean);
const AVD = process.env.VERIFY_AVD;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const fail = (msg) => {
  console.error(`[mobile] LỖI: ${msg}`);
  try {
    record(`FAIL ${msg}`);
  } catch {
    /* chưa có state */
  }
  process.exit(1);
};

function loadState() {
  if (!existsSync(CURRENT)) fail('chưa có bản nào. Chạy verify.mjs up trước.');
  const { runDir } = JSON.parse(readFileSync(CURRENT, 'utf8'));
  const s = JSON.parse(readFileSync(join(runDir, 'state.json'), 'utf8'));
  if (s.downAt) fail(`bản ${s.runId} đã dọn. Chạy verify.mjs up.`);
  return s;
}
const S = loadState();
const save = () => writeFileSync(join(S.runDir, 'state.json'), JSON.stringify(S, null, 2));
const EVID = join(S.evidenceDir, 'mobile');
mkdirSync(EVID, { recursive: true });
function record(line) {
  appendFileSync(join(EVID, 'actions.log'), `${new Date().toISOString()} ${line}\n`);
}
const outPath = (p) => {
  const full = isAbsolute(p) ? p : join(EVID, p);
  mkdirSync(dirname(full), { recursive: true });
  return full;
};

const argv = process.argv.slice(2);
const cmd = argv[0];
const opt = (n) => {
  const i = argv.indexOf(`--${n}`);
  return i >= 0 ? argv[i + 1] : undefined;
};
const flag = (n) => argv.includes(`--${n}`);
const positional = argv.slice(1).filter((a, i, all) => !a.startsWith('--') && !(all[i - 1] ?? '').startsWith('--'));
const timeout = Number(opt('timeout') ?? 20_000);

const serial = () => S.mobile?.serial ?? fail('chưa có emulator. Chạy: mobile.mjs up');
const adb = (...args) => spawnSync('adb', ['-s', serial(), ...args], { encoding: 'utf8', maxBuffer: 64 << 20 });
const adbOut = (...args) => adb(...args).stdout ?? '';

async function freePort(start) {
  for (let p = start; p < start + 200; p += 2) {
    const ok = await new Promise((r) => {
      const srv = net.createServer();
      srv.once('error', () => r(false));
      srv.listen({ port: p, host: '127.0.0.1' }, () => srv.close(() => r(true)));
    });
    if (ok) return p;
  }
  fail(`không có cổng trống từ ${start}`);
}

// ---------- cây giao diện ----------
function decode(s) {
  return s
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&#10;/g, '\n')
    .replace(/&amp;/g, '&');
}
async function dump() {
  for (let i = 0; i < 5; i++) {
    const r = adb('exec-out', 'uiautomator', 'dump', '/dev/tty');
    const xml = r.stdout ?? '';
    if (xml.includes('<hierarchy')) {
      return [...xml.matchAll(/<node ([^>]*?)\/?>/g)].map((m) => {
        const a = Object.fromEntries([...m[1].matchAll(/([\w-]+)="([^"]*)"/g)].map((x) => [x[1], decode(x[2])]));
        const b = /\[(\d+),(\d+)\]\[(\d+),(\d+)\]/.exec(a.bounds ?? '') ?? [0, 0, 0, 0, 0];
        const [x1, y1, x2, y2] = b.slice(1).map(Number);
        return { text: a.text ?? '', desc: a['content-desc'] ?? '', cls: (a.class ?? '').split('.').pop(), x: (x1 + x2) >> 1, y: (y1 + y2) >> 1, w: x2 - x1, h: y2 - y1, focused: a.focused === 'true' };
      });
    }
    await sleep(700); // "could not get idle state" khi đang có hiệu ứng
  }
  fail('uiautomator dump không trả cây giao diện');
}
const norm = (s) => s.replace(/\s+/g, ' ').trim();
function find(nodes, { text, desc, prefix, cls }) {
  const want = norm(text ?? desc);
  const key = text !== undefined ? 'text' : 'desc';
  const vis = nodes.filter((n) => n.w > 0 && n.h > 0 && (!cls || n.cls === cls));
  // --desc cũng khớp chữ hiển thị: RN Android có lúc ghi đè content-desc của nút (vd. còn "busy" sau khi tải xong)
  const keys = key === 'desc' && !cls ? ['desc', 'text'] : [key];
  for (const k of keys) {
    const hit =
      vis.find((n) => (prefix ? norm(n[k]).startsWith(want) : norm(n[k]) === want)) ??
      (!prefix ? vis.find((n) => norm(n[k]).includes(want)) : undefined);
    if (hit) return hit;
  }
  return undefined;
}
function keyboardShown() {
  return /mInputShown=true/.test(adbOut('shell', 'dumpsys', 'input_method'));
}
/** Ẩn bàn phím ảo nếu đang hiện (Back chỉ khi có bàn phím, để không lùi màn). */
async function hideKeyboard() {
  if (keyboardShown()) {
    adb('shell', 'input', 'keyevent', 'KEYCODE_BACK');
    await sleep(500);
  }
}
let screen;
/** Vuốt theo kích thước màn thật (AVD có thể chỉ 320x640): từ 75% lên 35% chiều cao để cuộn xuống. */
function swipe(up) {
  screen ??= (/(\d+)x(\d+)/.exec(adbOut('shell', 'wm', 'size')) ?? [0, 1080, 1920]).slice(1).map(Number);
  const [w, h] = screen;
  const [a, b] = [Math.round(h * 0.75), Math.round(h * 0.35)];
  adb('shell', 'input', 'swipe', String(w >> 1), String(up ? b : a), String(w >> 1), String(up ? a : b), '300');
}
/** Tìm phần tử; chưa thấy thì ẩn bàn phím và cuộn xuống (rồi lên) dò, vì cây chỉ có phần đang trên màn. */
async function waitFind(q, what) {
  const deadline = Date.now() + timeout;
  let step = 0;
  while (Date.now() < deadline) {
    const hit = find(await dump(), q);
    if (hit) return hit;
    if (step === 0) await hideKeyboard();
    else if (step <= 3) swipe(false);
    else if (step <= 7) swipe(true);
    step++;
    await sleep(600);
  }
  fail(`hết ${timeout / 1000}s mà chưa thấy ${what}`);
}
const tapAt = (n) => adb('shell', 'input', 'tap', String(n.x), String(n.y));

// ---------- vòng đời ----------
async function up() {
  if (S.mobile?.serial && spawnSync('adb', ['-s', S.mobile.serial, 'get-state']).status === 0)
    fail(`emulator ${S.mobile.serial} của bản này đang chạy. Dùng "doctor" hoặc "down".`);
  const sdk = SDK_CANDIDATES.find((d) => existsSync(join(d, 'emulator', 'emulator')));
  if (!sdk) fail('không thấy Android SDK có emulator. Đặt ANDROID_HOME.');
  const avds = execFileSync(join(sdk, 'emulator', 'emulator'), ['-list-avds'], { encoding: 'utf8' }).split('\n').filter(Boolean);
  const avd = AVD ?? avds[0];
  if (!avd || !avds.includes(avd)) fail(`không có AVD${AVD ? ` "${AVD}"` : ''}. Có: ${avds.join(', ') || '(không)'}`);
  if (!existsSync(join(MOBILE, 'node_modules', '.bin', 'expo'))) fail('thiếu apps/mobile/node_modules. Chạy: (cd apps/mobile && npm ci)');

  const consolePort = await freePort(5584); // cổng chẵn, serial = emulator-<cổng>
  const metroPort = await freePort(58081);
  const sr = `emulator-${consolePort}`;
  const env = { ...process.env, ANDROID_HOME: sdk, ANDROID_SDK_ROOT: sdk };
  const logs = join(S.runDir, 'logs');
  S.mobile = { serial: sr, avd, consolePort, metroPort, sdk, pgids: {} };
  save();

  // -read-only: không ghi vào AVD (dùng chung được, mọi thay đổi mất khi tắt) => máy sạch mỗi run
  const emu = spawn(join(sdk, 'emulator', 'emulator'),
    // CUA_SO=1: hiện cửa sổ emulator (để trình diễn); mặc định chạy không cửa sổ cho đợt chạy tự động
    ['-avd', avd, '-port', String(consolePort), '-read-only', '-no-snapshot-save',
      ...(process.env.CUA_SO === '1' ? [] : ['-no-window']), '-no-audio', '-no-boot-anim'],
    { env, detached: true, stdio: ['ignore', openSync(join(logs, 'emulator.log'), 'a'), openSync(join(logs, 'emulator.log'), 'a')] });
  emu.unref();
  S.mobile.pgids.emulator = emu.pid;
  save();
  console.log(`[mobile] Boot ${avd} (${sr})...`);
  const t0 = Date.now();
  while ((adbOut('shell', 'getprop', 'sys.boot_completed').trim()) !== '1') {
    if (Date.now() - t0 > 240_000) fail(`emulator chưa boot sau 240s. Log: ${join(logs, 'emulator.log')}`);
    await sleep(2000);
  }

  // Máy ảo gọi localhost:<cổng> => máy chủ: API và Metro
  for (const p of [S.ports.api, metroPort]) adb('reverse', `tcp:${p}`, `tcp:${p}`);

  console.log('[mobile] Khởi động Metro, cài Expo Go nếu chưa có (lần đầu tải ~150MB)...');
  const metro = spawn(join(MOBILE, 'node_modules', '.bin', 'expo'),
    ['start', '--android', '--localhost', '--port', String(metroPort)],
    {
      cwd: MOBILE,
      detached: true,
      env: {
        ...env,
        CI: '1', // không hỏi gì, không theo dõi tệp
        ANDROID_SERIAL: sr,
        EXPO_PUBLIC_API_URL: `http://localhost:${S.ports.api}`,
        EXPO_PUBLIC_TRACE_HOSTS: 'localhost',
        EXPO_PUBLIC_DEVTOOLS: 'true',
      },
      stdio: ['ignore', openSync(join(logs, 'metro.log'), 'a'), openSync(join(logs, 'metro.log'), 'a')],
    });
  metro.unref();
  S.mobile.pgids.metro = metro.pid;
  save();

  // Sẵn sàng = app đã vẽ màn đầu (đăng nhập hoặc trang công khai), không chỉ là Metro trả lời
  const deadline = Date.now() + 8 * 60_000;
  for (;;) {
    const nodes = await dump();
    if (nodes.some((n) => ['Đăng nhập', 'Truy xuất nông sản'].includes(norm(n.text)))) break;
    const log = readFileSync(join(logs, 'metro.log'), 'utf8');
    if (/CommandError|Error:/.test(log)) fail(`Metro lỗi, xem ${join(logs, 'metro.log')}`);
    if (Date.now() > deadline) fail(`app chưa hiện màn đầu sau 8 phút. Log: ${join(logs, 'metro.log')}`);
    await sleep(3000);
  }
  S.mobile.readyAt = new Date().toISOString();
  save();
  record(`up ${avd} ${sr} metro ${metroPort} api localhost:${S.ports.api}`);
  console.log(`[mobile] SẴN SÀNG. ${sr}, Metro ${metroPort}, API http://localhost:${S.ports.api} (adb reverse). Bằng chứng: ${EVID}`);
}

function alive(pgid) {
  try {
    process.kill(-pgid, 0);
    return true;
  } catch {
    return false;
  }
}

async function doctor() {
  const m = S.mobile ?? fail('chưa có phần mobile. Chạy: mobile.mjs up');
  const rows = [];
  const add = (ok, name, detail = '') => rows.push(`${ok ? 'OK  ' : 'FAIL'} ${name}${detail ? `  (${detail})` : ''}`);
  add(alive(m.pgids.emulator), 'tiến trình emulator của bản này còn sống');
  add(alive(m.pgids.metro), 'tiến trình Metro của bản này còn sống');
  add(spawnSync('adb', ['-s', m.serial, 'get-state'], { encoding: 'utf8' }).stdout.trim() === 'device', `adb thấy ${m.serial}`);
  const rev = adbOut('reverse', '--list');
  add(rev.includes(`tcp:${S.ports.api}`) && rev.includes(`tcp:${m.metroPort}`), 'adb reverse API + Metro', rev.trim().replace(/\n/g, '; '));
  const metroOk = await fetch(`http://localhost:${m.metroPort}/status`).then((r) => r.text()).catch(() => '');
  add(metroOk.includes('packager-status:running'), `Metro trả lời ở ${m.metroPort}`);
  const api = await fetch(`http://localhost:${S.ports.api}/api/actuator/health`).then((r) => r.ok).catch(() => false);
  add(api, 'backend của bản này UP (chạy verify.mjs doctor để xem chi tiết)');
  const top = adbOut('shell', 'dumpsys', 'activity', 'activities').match(/mResumedActivity.*?(\S+\/\S+)/)?.[1] ?? '?';
  add(top.startsWith('host.exp.exponent'), 'Expo Go đang ở tiền cảnh', top);
  for (const r of rows) console.log(r);
  process.exit(rows.every((r) => r.startsWith('OK')) ? 0 : 1);
}

async function down() {
  const m = S.mobile;
  if (!m) return console.log('[mobile] không có gì để dọn.');
  if (m.pgids?.metro && alive(m.pgids.metro)) process.kill(-m.pgids.metro, 'SIGTERM');
  spawnSync('adb', ['-s', m.serial, 'emu', 'kill'], { stdio: 'ignore' }); // tắt đúng emulator theo serial
  for (let i = 0; i < 20 && alive(m.pgids.emulator); i++) await sleep(500);
  for (const g of Object.values(m.pgids ?? {})) if (g && alive(g)) process.kill(-g, 'SIGKILL');
  m.downAt = new Date().toISOString();
  save();
  console.log(`[mobile] Đã dừng Metro và ${m.serial}. Bằng chứng giữ ở ${EVID}`);
}

// ---------- lệnh lái ----------
switch (cmd) {
  case 'up':
    await up();
    break;
  case 'doctor':
    await doctor();
    break;
  case 'down':
    await down();
    break;
  case 'text': {
    const lines = (await dump())
      .filter((n) => (n.text || n.desc) && n.w > 0)
      .map((n) => `[${n.cls}] ${norm(n.text)}${n.desc && n.desc !== n.text ? ` | desc="${norm(n.desc)}"` : ''}`);
    const body = [...new Set(lines)].join('\n');
    if (opt('path')) {
      writeFileSync(outPath(opt('path')), body + '\n');
      record(`text -> ${opt('path')}`);
    }
    console.log(body);
    break;
  }
  case 'tap': {
    const q = opt('desc') !== undefined ? { desc: opt('desc') } : { text: opt('text') ?? fail('thiếu --text hoặc --desc') };
    q.prefix = flag('prefix');
    const n = await waitFind(q, `phần tử ${JSON.stringify(q)}`);
    tapAt(n);
    await sleep(800);
    record(`tap ${JSON.stringify(q)} @${n.x},${n.y}`);
    console.log(`đã chạm ${q.text ?? q.desc}`);
    break;
  }
  case 'fill': {
    const label = opt('desc') ?? opt('label') ?? fail('thiếu --desc');
    const value = opt('value') ?? '';
    if (/[^\x20-\x7e]/.test(value))
      fail('adb input text chỉ gõ được ASCII; dùng giá trị không dấu (xem Gotchas của features/mobile.md)');
    const n = await waitFind({ desc: label, cls: 'EditText' }, `ô nhập có nhãn "${label}"`);
    tapAt(n);
    await sleep(400);
    // Xóa chữ cũ: về cuối ô rồi xóa lùi đủ số ký tự đang có
    const cur = (find(await dump(), { desc: label, cls: 'EditText' })?.text ?? '').length;
    adb('shell', 'input', 'keyevent', 'KEYCODE_MOVE_END', ...Array(cur + 2).fill('KEYCODE_DEL'));
    const esc = value.replace(/[\\'"`$&|;()<>*?~!#]/g, (c) => `\\${c}`).replace(/ /g, '%s');
    if (value) adb('shell', 'input', 'text', esc);
    await sleep(400);
    await hideKeyboard();
    const secret = /mật khẩu|password|otp|mã/i.test(label);
    record(`fill "${label}" = ${secret ? '***' : JSON.stringify(value)}`);
    console.log(`đã gõ vào "${label}"`);
    break;
  }
  case 'wait-text': {
    const t = positional[0] ?? fail('thiếu chữ cần đợi');
    await waitFind({ text: t }, `chữ "${t}"`);
    record(`wait-text "${t}" OK`);
    console.log(`thấy "${t}"`);
    break;
  }
  case 'screenshot': {
    const p = outPath(opt('path') ?? `shot-${Date.now()}.png`);
    const png = spawnSync('adb', ['-s', serial(), 'exec-out', 'screencap', '-p'], { maxBuffer: 64 << 20 }).stdout;
    writeFileSync(p, png);
    record(`screenshot -> ${p}`);
    console.log(p);
    break;
  }
  case 'back':
    adb('shell', 'input', 'keyevent', 'KEYCODE_BACK');
    await sleep(800);
    record('back');
    break;
  case 'scroll': {
    const up = flag('up');
    swipe(up);
    await sleep(600);
    record(`scroll ${up ? 'up' : 'down'}`);
    break;
  }
  case 'reload': {
    // Mở lại dự án trong Expo Go (như người dùng mở lại app)
    adb('shell', 'am', 'start', '-a', 'android.intent.action.VIEW', '-d', `exp://127.0.0.1:${S.mobile.metroPort}`, 'host.exp.exponent');
    await sleep(3000);
    record('reload');
    break;
  }
  default:
    console.log('Lệnh: up | doctor | text | tap | fill | wait-text | screenshot | back | scroll | reload | down');
    process.exitCode = cmd ? 1 : 0;
}
