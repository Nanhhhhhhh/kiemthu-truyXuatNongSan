#!/usr/bin/env node
// Dựng / kiểm / dọn một bản AgriTrace cô lập để kiểm chứng (Postgres + S3 riêng, backend jar, Vite, Chrome headless).
//
//   node .claude/skills/verify-agritrace/scripts/verify.mjs up        # dựng bản mới, in trạng thái
//   node .claude/skills/verify-agritrace/scripts/verify.mjs doctor    # kiểm chỉ đọc: có đáng lái không
//   node .claude/skills/verify-agritrace/scripts/verify.mjs env       # in biến WEB/API/CDP/EVIDENCE cho shell
//   node .claude/skills/verify-agritrace/scripts/verify.mjs psql "<sql>"  # truy vấn CSDL của bản này (tài khoản chủ, bỏ qua RLS)
//   node .claude/skills/verify-agritrace/scripts/verify.mjs down      # dừng mọi thứ bản này đã dựng, GIỮ bằng chứng
//
// Trạng thái và bằng chứng ở .superpowers/verify/<runId>/ (gitignored). current.json trỏ tới bản đang chạy.
import { execFileSync, spawn, spawnSync } from 'node:child_process';
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  openSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from 'node:fs';
import net from 'node:net';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseEnv } from 'node:util';

// Hai thư mục tách biệt: SUT = mã nguồn được kiểm (repo phát triển, chỉ đọc, đặt bằng SUT_DIR);
// WORK = repo kiểm thử chứa skill này, nơi ghi trạng thái run và bằng chứng (runs/).
const WORK = resolve(dirname(fileURLToPath(import.meta.url)), '../../../..');
const SUT = resolve(process.env.SUT_DIR ?? '/Users/macos/Downloads/truyXuatNongsan');
const VERIFY_DIR = join(WORK, 'runs');
const CURRENT = join(VERIFY_DIR, 'current.json');
const COMPOSE_FILE = join(SUT, 'infra', 'docker-compose.yml');
const CHROMES = [
  process.env.BROWSER_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
].filter(Boolean);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (msg) => console.log(`[verify] ${msg}`);
const die = (msg) => {
  console.error(`[verify] LỖI: ${msg}`);
  process.exit(1);
};

function readState() {
  if (!existsSync(CURRENT)) return null;
  const { runDir } = JSON.parse(readFileSync(CURRENT, 'utf8'));
  const file = join(runDir, 'state.json');
  return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : null;
}
const writeState = (s) => writeFileSync(join(s.runDir, 'state.json'), JSON.stringify(s, null, 2));

async function portFree(port) {
  return new Promise((ok) => {
    const srv = net.createServer();
    srv.once('error', () => ok(false));
    srv.listen({ port, host: '127.0.0.1' }, () => srv.close(() => ok(true)));
  });
}
async function freePort(start) {
  for (let p = start; p < start + 200; p++) if (await portFree(p)) return p;
  die(`không tìm được cổng trống từ ${start}`);
}

/** JDK >= 21: JAVA_HOME, java trên PATH, rồi các bản Homebrew. Trả về thư mục home hoặc null. */
function findJdk() {
  const major = (javaBin) => {
    const r = spawnSync(javaBin, ['-version'], { encoding: 'utf8' });
    const m = /version "(\d+)/.exec(`${r.stderr}${r.stdout}`);
    return m ? Number(m[1]) : 0;
  };
  const candidates = [
    process.env.JAVA_HOME,
    ...['25', '21', '24', '23', '22', ''].map((v) => `/opt/homebrew/opt/openjdk${v ? `@${v}` : ''}`),
    ...['/Library/Java/JavaVirtualMachines', `${process.env.HOME}/Library/Java/JavaVirtualMachines`]
      .filter(existsSync)
      .flatMap((d) => readdirSync(d).map((n) => join(d, n, 'Contents', 'Home'))),
  ].filter(Boolean);
  for (const home of candidates) {
    const bin = join(home, 'bin', 'java');
    if (existsSync(bin) && major(bin) >= 21) return home;
  }
  return null;
}

/** Tiến trình nền riêng nhóm (detached) để `down` giết đúng cả cây đã dựng, không giết theo tên. */
function startBg(name, cmd, args, { cwd, env, runDir }) {
  const out = openSync(join(runDir, 'logs', `${name}.log`), 'a');
  const child = spawn(cmd, args, { cwd, env, detached: true, stdio: ['ignore', out, out] });
  child.unref();
  return child.pid;
}

async function waitFor(label, fn, timeoutMs, logFile) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      if (await fn()) return;
    } catch {
      /* chưa sẵn sàng */
    }
    await sleep(2000);
  }
  die(`${label} chưa sẵn sàng sau ${timeoutMs / 1000}s. Xem log: ${logFile ?? '(không có)'}`);
}

const http = async (url, init) => fetch(url, { signal: AbortSignal.timeout(3000), ...init });

const compose = (s, ...args) => [
  'compose',
  '-p',
  s.composeProject,
  '-f',
  COMPOSE_FILE,
  '--env-file',
  join(SUT, '.env'),
  ...args,
];

function composeEnv(s) {
  return { ...process.env, POSTGRES_HOST_PORT: String(s.ports.pg), S3_HOST_PORT: String(s.ports.s3) };
}

async function up() {
  const prev = readState();
  if (prev && !prev.downAt) die(`đang có bản ${prev.runId} chưa dọn. Chạy "down" trước (hoặc "doctor" để dùng lại).`);

  if (spawnSync('docker', ['info'], { stdio: 'ignore' }).status !== 0)
    die('Docker chưa chạy. macOS: open -a Docker, đợi engine chạy rồi thử lại.');
  const javaHome = findJdk();
  if (!javaHome) die('không thấy JDK >= 21 (máy này có thể chỉ có JDK 11 trên PATH). Cài openjdk@21 hoặc đặt JAVA_HOME.');
  if (!existsSync(join(SUT, 'node_modules', '.bin', 'vite'))) die('thiếu node_modules. Chạy: npm install');
  if (!existsSync(join(SUT, '.env'))) {
    copyFileSync(join(SUT, '.env.example'), join(SUT, '.env'));
    log('Đã tạo .env từ .env.example (bước lần đầu của repo)');
  }
  spawnSync('node', ['scripts/gen-jwt-keys.mjs'], { cwd: SUT, stdio: 'ignore' });
  const dotenv = parseEnv(readFileSync(join(SUT, '.env'), 'utf8'));

  const runId = new Date().toISOString().replace(/[-:]/g, '').replace(/\..*/, '').replace('T', '-');
  const runDir = join(VERIFY_DIR, runId);
  for (const d of ['logs', 'evidence', 'chrome-profile']) mkdirSync(join(runDir, d), { recursive: true });
  writeFileSync(CURRENT, JSON.stringify({ runDir }));

  const ports = {
    pg: await freePort(55432),
    s3: await freePort(58333),
    api: await freePort(54000),
    web: await freePort(53000),
    cdp: await freePort(59222),
  };
  const gitRev = execFileSync('git', ['rev-parse', '--short', 'HEAD'], { cwd: SUT, encoding: 'utf8' }).trim();
  const s = {
    runId,
    runDir,
    evidenceDir: join(runDir, 'evidence'),
    composeProject: `agri-verify-${runId.toLowerCase()}`,
    ports,
    pgids: {},
    gitRev,
    javaHome,
    startedAt: new Date().toISOString(),
  };
  writeState(s);
  log(`run ${runId}: pg ${ports.pg}, s3 ${ports.s3}, api ${ports.api}, web ${ports.web}, cdp ${ports.cdp}`);

  // 1. Hạ tầng: project compose riêng => volume riêng, CSDL trống, Flyway + seed chạy lại từ đầu
  log('Dựng Postgres + S3 (project compose riêng)...');
  const upRes = spawnSync('docker', compose(s, 'up', '-d', '--wait', 'postgres', 's3'), {
    cwd: SUT,
    env: composeEnv(s),
    encoding: 'utf8',
  });
  if (upRes.status !== 0) die(`docker compose up lỗi:\n${upRes.stderr}`);
  spawnSync('docker', compose(s, 'up', 's3-init'), { cwd: SUT, env: composeEnv(s), stdio: 'ignore' });

  // 2. Backend: scripts/dev-api.mjs (build jar nếu cũ, java -jar profile dev,api,worker); biến shell đè .env
  const db = (user) => `postgresql://${user}:${user}@localhost:${ports.pg}/agri`;
  const web = `http://localhost:${ports.web}`;
  const apiEnv = {
    ...process.env,
    JAVA_HOME: javaHome,
    PATH: `${join(javaHome, 'bin')}:${process.env.PATH}`,
    API_PORT: String(ports.api),
    DATABASE_URL_MIGRATE: db('agri'),
    DATABASE_URL: db('agri_app'),
    S3_ENDPOINT: `http://localhost:${ports.s3}`,
    QR_BASE_URL: web,
    APP_BASE_URL: web,
    IAM_ACTIVATION_URL: `${web}/kich-hoat`,
    DEVTOOLS_ENABLED: 'true',
  };
  log('Khởi động backend (lần đầu build jar có thể mất 1-2 phút)...');
  s.pgids.api = startBg('api', 'node', ['scripts/dev-api.mjs'], { cwd: SUT, env: apiEnv, runDir });
  writeState(s);

  // 3. Frontend: Vite với cổng riêng; proxy /api lấy API_PORT từ môi trường
  s.pgids.web = startBg(
    'web',
    join(SUT, 'node_modules', '.bin', 'vite'),
    ['--port', String(ports.web), '--strictPort'],
    { cwd: join(SUT, 'apps', 'frontend'), env: { ...process.env, API_PORT: String(ports.api) }, runDir },
  );
  writeState(s);

  // 4. Chrome headless, hồ sơ riêng trong runDir
  const chrome = CHROMES.find(existsSync);
  if (!chrome) die('không thấy Chrome/Edge. Đặt BROWSER_PATH.');
  s.pgids.chrome = startBg(
    'chrome',
    chrome,
    [
      '--headless=new',
      `--remote-debugging-port=${ports.cdp}`,
      `--user-data-dir=${join(runDir, 'chrome-profile')}`,
      '--no-first-run',
      '--no-default-browser-check',
      '--hide-scrollbars',
      '--window-size=1280,800',
      'about:blank',
    ],
    { cwd: runDir, env: process.env, runDir },
  );
  writeState(s);

  const api = `http://localhost:${ports.api}/api`;
  await waitFor('Backend', async () => (await http(`${api}/actuator/health`)).ok, 6 * 60_000, join(runDir, 'logs', 'api.log'));
  // "Sẵn sàng" = seed đã nạp: danh sách tài khoản dev có quản trị HTX mẫu
  await waitFor(
    'Seed',
    async () => {
      const r = await http(`${api}/dev/accounts`);
      return r.ok && JSON.stringify(await r.json()).includes(dotenv.SEED_ADMIN_EMAIL || 'admin@htx-demo.local');
    },
    60_000,
    join(runDir, 'logs', 'api.log'),
  );
  await waitFor('Frontend', async () => (await http(`${web}/dang-nhap`)).ok, 60_000, join(runDir, 'logs', 'web.log'));
  await waitFor('Proxy /api của Vite', async () => (await http(`${web}/api/actuator/health`)).ok, 30_000, join(runDir, 'logs', 'web.log'));
  await waitFor('Chrome CDP', async () => (await http(`http://127.0.0.1:${ports.cdp}/json/version`)).ok, 30_000, join(runDir, 'logs', 'chrome.log'));

  s.readyAt = new Date().toISOString();
  writeState(s);
  log(`SẴN SÀNG. Web ${web}  API ${api}  Bằng chứng: ${s.evidenceDir}`);
}

function alive(pgid) {
  try {
    process.kill(-pgid, 0);
    return true;
  } catch {
    return false;
  }
}

/** PID đang nghe cổng có thuộc nhóm tiến trình ta đã dựng không. */
function portOwnedBy(port, pgid) {
  const r = spawnSync('lsof', ['-nP', `-iTCP:${port}`, '-sTCP:LISTEN', '-t'], { encoding: 'utf8' });
  const pids = r.stdout.split('\n').filter(Boolean);
  return pids.some((pid) => {
    const g = spawnSync('ps', ['-o', 'pgid=', '-p', pid], { encoding: 'utf8' }).stdout.trim();
    return Number(g) === pgid;
  });
}

async function doctor() {
  const s = readState();
  if (!s) die('chưa có bản nào (current.json trống). Chạy "up".');
  if (s.downAt) die(`bản ${s.runId} đã dọn lúc ${s.downAt}. Chạy "up".`);
  const web = `http://localhost:${s.ports.web}`;
  const api = `http://localhost:${s.ports.api}/api`;
  const checks = [];
  const check = async (name, fn) => {
    let ok = false;
    let detail = '';
    try {
      const r = await fn();
      ok = r === true || (typeof r === 'object' && r.ok);
      detail = typeof r === 'object' ? r.detail : '';
    } catch (e) {
      detail = e.message;
    }
    checks.push({ name, ok, detail });
  };
  await check('tiến trình api/web/chrome còn sống', () => ({
    ok: ['api', 'web', 'chrome'].every((k) => alive(s.pgids[k])),
    detail: JSON.stringify(Object.fromEntries(['api', 'web', 'chrome'].map((k) => [k, alive(s.pgids[k])]))),
  }));
  await check(`cổng api ${s.ports.api} thuộc tiến trình của bản này`, () => portOwnedBy(s.ports.api, s.pgids.api));
  await check(`cổng web ${s.ports.web} thuộc tiến trình của bản này`, () => portOwnedBy(s.ports.web, s.pgids.web));
  await check(`cổng cdp ${s.ports.cdp} thuộc tiến trình của bản này`, () => portOwnedBy(s.ports.cdp, s.pgids.chrome));
  await check('container postgres/s3 của project đang chạy', () => {
    const r = spawnSync('docker', compose(s, 'ps', '--status', 'running', '--services'), {
      cwd: SUT,
      env: composeEnv(s),
      encoding: 'utf8',
    });
    const svc = r.stdout.split('\n');
    return { ok: svc.includes('postgres') && svc.includes('s3'), detail: svc.filter(Boolean).join(',') };
  });
  await check('backend health UP', async () => {
    const r = await http(`${api}/actuator/health`);
    return { ok: r.ok, detail: await r.text() };
  });
  await check('seed đã nạp (tài khoản dev)', async () => {
    const r = await http(`${api}/dev/accounts`);
    const body = await r.text();
    return { ok: r.ok && body.includes('@htx-demo.local'), detail: `${r.status}` };
  });
  await check('Vite phục vụ trang và proxy /api', async () => {
    const a = await http(`${web}/dang-nhap`);
    const b = await http(`${web}/api/actuator/health`);
    return { ok: a.ok && b.ok, detail: `${a.status}/${b.status}` };
  });
  await check('Chrome CDP trả lời', async () => (await http(`http://127.0.0.1:${s.ports.cdp}/json/version`)).ok);
  const head = execFileSync('git', ['rev-parse', '--short', 'HEAD'], { cwd: SUT, encoding: 'utf8' }).trim();
  checks.push({
    name: 'commit khớp lúc dựng',
    ok: head === s.gitRev,
    detail: head === s.gitRev ? head : `dựng ở ${s.gitRev}, HEAD giờ ${head}: down rồi up lại`,
  });
  const dirty = spawnSync('git', ['status', '--porcelain', '--', 'apps', 'packages'], { cwd: SUT, encoding: 'utf8' }).stdout.trim();
  for (const c of checks) console.log(`${c.ok ? 'OK  ' : 'FAIL'} ${c.name}${c.detail ? `  (${c.detail})` : ''}`);
  if (dirty) console.log('NOTE có thay đổi chưa commit trong apps/ hoặc packages/: Vite tự nạp lại, backend thì cần down + up.');
  console.log(`run ${s.runId}  web ${web}  api ${api}  evidence ${s.evidenceDir}`);
  process.exit(checks.every((c) => c.ok) ? 0 : 1);
}

function env() {
  const s = readState();
  if (!s) die('chưa có bản nào. Chạy "up".');
  console.log(`export VERIFY_RUN=${s.runId}`);
  console.log(`export SUT=${SUT}`);
  console.log(`export WEB=http://localhost:${s.ports.web}`);
  console.log(`export API=http://localhost:${s.ports.api}/api`);
  console.log(`export CDP=http://127.0.0.1:${s.ports.cdp}`);
  console.log(`export EVIDENCE=${s.evidenceDir}`);
}

function psql(sql) {
  const s = readState();
  if (!s || s.downAt) die('không có bản đang chạy.');
  const r = spawnSync('docker', compose(s, 'exec', '-T', 'postgres', 'psql', '-U', 'agri', '-d', 'agri', '-c', sql), {
    cwd: SUT,
    env: composeEnv(s),
    encoding: 'utf8',
  });
  process.stdout.write(r.stdout);
  process.stderr.write(r.stderr);
  process.exit(r.status ?? 1);
}

async function down() {
  const s = readState();
  if (!s) die('không có bản nào để dọn.');
  for (const [name, pgid] of Object.entries(s.pgids ?? {})) {
    if (!pgid || !alive(pgid)) continue;
    log(`Dừng ${name} (nhóm tiến trình ${pgid})`);
    process.kill(-pgid, 'SIGTERM');
  }
  for (let i = 0; i < 20 && Object.values(s.pgids ?? {}).some((g) => g && alive(g)); i++) await sleep(500);
  for (const pgid of Object.values(s.pgids ?? {})) if (pgid && alive(pgid)) process.kill(-pgid, 'SIGKILL');
  log(`docker compose down -v (project ${s.composeProject})`);
  spawnSync('docker', compose(s, 'down', '-v', '--remove-orphans'), { cwd: SUT, env: composeEnv(s), stdio: 'ignore' });
  rmSync(join(s.runDir, 'chrome-profile'), { recursive: true, force: true });
  s.downAt = new Date().toISOString();
  writeState(s);
  log(`Đã dọn. Bằng chứng giữ lại ở ${s.evidenceDir}`);
}

const [cmd, ...rest] = process.argv.slice(2);
const commands = { up, doctor, env, down, psql: () => psql(rest.join(' ')) };
if (!commands[cmd]) {
  console.log('Dùng: verify.mjs up | doctor | env | psql "<sql>" | down');
  process.exit(cmd ? 1 : 0);
}
await commands[cmd]();
