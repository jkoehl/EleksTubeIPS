// Puts a whole theme on the clock: scenes, clock faces, weather icons, slides and settings. Needs Node 22.
//   node theme.mjs FOLDER --plan           says what would change, and changes nothing
//   node theme.mjs FOLDER [--host NAME]    does it. Scenes that aren't in the theme are removed to make room.
// FOLDER has a theme.json: { settings: {key: value}, sets: {faces: [...], weather: [...], slides: [...]}, scenes: [...] }
// with paths from FOLDER. A scene is a folder already packed for the clock, or one with stills as .png, packed here.
import { readFileSync, readdirSync, statSync, mkdtempSync, rmSync } from 'fs';
import { execFile, execFileSync } from 'child_process';
import { promisify } from 'util';
import { basename, dirname, join, resolve } from 'path';
import { fileURLToPath } from 'url';
import { tmpdir } from 'os';
const args = process.argv.slice(2), dir = resolve(args[0] ?? '.'), plan = args.includes('--plan');
const host = args.includes('--host') ? args[args.indexOf('--host') + 1] : 'ipstubegen3.local';
const theme = JSON.parse(readFileSync(join(dir, 'theme.json'), 'utf8')), pause = ms => new Promise(r => setTimeout(r, ms));
const SCREENS = { 1: 'clock', 2: 'leds', 3: 'faces', 7: 'weather', 8: 'matrix' }, SPARE = 150000;
const packer = join(dirname(fileURLToPath(import.meta.url)), '../tiki_clock/scene-previewer/send_scene.py');
const blocks = n => Math.ceil(n / 4096) * 4096, size = d => readdirSync(d).reduce((n, f) => n + blocks(statSync(join(d, f)).size), 8192);

async function ask(path, body, tries = 6, method = body === undefined ? 'GET' : 'POST') {
  for (;;) {
    let why;
    try {
      const r = await fetch(`http://${host}${path}`, { method, body, signal: AbortSignal.timeout(60000) });
      const data = Buffer.from(await r.arrayBuffer());
      if (r.ok) return data;
      why = `${r.status} ${data}`;
      if (r.status !== 409 && r.status !== 503) tries = 0;
    } catch (e) { why = e.message; }
    if (--tries <= 0) throw Error(`${path.split('?')[0]}: ${why}`);
    await pause(1500);
  }
}
// With curl, as the clock drops uploads from Node's own fetch()
async function upload(path, file) {
  for (let left = 4; ; left--) {
    try { return await promisify(execFile)('curl', ['-sS', '--fail-with-body', '-m', '240', '-F', `file=@"${file}"`, `http://${host}${path}`]); }
    catch (e) { if (left === 1) throw Error(`${basename(file)}: ${e.stdout || ''} ${e.stderr || e.message}`); }
    await pause(2000);
  }
}
const state = {}, where = {};
const ws = new WebSocket(`ws://${host}/ws`);
ws.onmessage = m => { try {
  const j = JSON.parse(m.data), screen = Object.entries(SCREENS).find(([, n]) => j.type === `sv.init.${n}`)?.[0];
  if (screen) for (const k in j.value) where[k] ??= screen;
  if (/^sv\./.test(j.type)) Object.assign(state, j.value);
} catch {} };
await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(Error(`Can't reach the clock at ${host}`)); });
const until = async (what, test, ms = 60000) => { for (const end = Date.now() + ms; !test();) { if (Date.now() > end) throw Error(`The clock didn't ${what}`); await pause(200); } };
for (const s in SCREENS) { ws.send(`${s}:`); await until('send its settings', () => Object.values(where).includes(s), 10000); }
async function set(key, value) {
  if (!(key in where)) throw Error(`The clock has no setting called ${key}`);
  if (state[key] === value) return;
  ws.send(`9:${where[key]}:${key}:${value}`);
  await until(`accept ${key}`, () => state[key] === value, 15000);
}

const temp = mkdtempSync(join(tmpdir(), 'theme-'));
try {
  const scenes = theme.scenes.map(s => {
    const from = resolve(dir, s), name = basename(from);
    if (!readdirSync(from).some(f => f.endsWith('.png'))) return { name, from };
    execFileSync('python3', [packer, '--pack-only', temp, name], { stdio: ['ignore', 'ignore', 'inherit'] });
    return { name, from: join(temp, name) };
  });
  const info = JSON.parse(await ask('/scene_list')), extra = info.scenes.filter(n => !scenes.some(s => s.name === n));
  const freed = info.sizes.reduce((a, b) => a + b, 0), files = Object.values(theme.sets).flat().map(f => resolve(dir, f));
  const need = scenes.reduce((n, s) => n + size(s.from), 0) + files.reduce((n, f) => n + blocks(statSync(f).size), 0);
  // An estimate, checked again before any scene is sent. unpacked is how much more this theme's sets take once unpacked. reclaims is what goes with the sets it removes
  const gone = Object.entries(theme.remove ?? {}), leaving = gone.some(([, l]) => l.includes(state.clock_face));
  const unpacked = theme.unpacked ?? 0, room = info.free + freed - SPARE + (leaving ? theme.reclaims ?? 0 : gone.length ? 220000 : 0);
  const changes = Object.entries(theme.settings).filter(([k, v]) => state[k] !== v);
  console.log(`Remove scenes: ${extra.join(', ') || 'none'}\nSend scenes: ${scenes.map(s => s.name).join(', ')}\nSend sets: ${files.map(f => basename(f)).join(', ')}\nRemove sets, if there: ${gone.flatMap(([, l]) => l).join(', ') || 'none'}`);
  console.log(`Change settings: ${changes.map(([k, v]) => `${k} ${state[k]} -> ${v}`).join(', ') || 'none'}\nNeeds ${(need / 1e6).toFixed(2)} MB, and ${(unpacked / 1e6).toFixed(2)} MB more unpacked. Room for ${(room / 1e6).toFixed(2)} MB.`);
  if (need + unpacked > room) throw Error('There isn\'t room. Nothing was changed.');
  if (!plan) {
    const late = ['clock_face', 'weather_icons', 'slide_show', 'scene', 'scene_hour', 'scene_between', 'scene_every', 'file_set'], was = state.file_set;
    await set('scene_every', 0);                       // No show starts while its files are changing
    for (const n of [...extra, ...scenes.map(s => s.name)]) while ((await ask('/scene_delete', new URLSearchParams({ scene: n }))).includes('more'));
    for (const [kind, list] of Object.entries(theme.sets)) {
      await set('file_set', kind);
      for (const f of list) { console.log(`Sending ${basename(f)}`); await upload('/upload_face', resolve(dir, f)); }
    }
    const SETS = ['clock_face', 'weather_icons', 'slide_show'];
    for (const k of SETS) if (k in theme.settings) await set(k, theme.settings[k]);
    console.log('Unpacking the sets');
    await pause(20000);                                // One that can't be unpacked is swapped back for the old one
    for (const k of SETS) if (k in theme.settings && state[k] !== theme.settings[k]) throw Error(`${k} went back to ${state[k]}. See the clock's Files page.`);
    for (const [kind, list] of gone) {
      await set('file_set', kind);
      await pause(1000);
      for (const n of list) if (n in (state.face_files ?? {})) await ask(`/delete_face/${n}.tar.gz`, undefined, 6, 'DELETE');
    }
    await set('file_set', was);
    const free = JSON.parse(await ask('/scene_list')).free, wanted = scenes.reduce((n, s) => n + size(s.from), 0);
    if (wanted > free - SPARE) throw Error(`The scenes need ${wanted} bytes and only ${free} are free. No scenes were sent.`);
    for (const s of scenes) {                          // The script goes last, as a scene without one is ignored
      const names = readdirSync(s.from).filter(f => f.endsWith('.gif')).concat('scene.txt');
      for (const [i, f] of names.entries()) {
        const want = readFileSync(join(s.from, f));
        for (let left = 3; ; left--) {
          await upload(`/scene_file?scene=${s.name}`, join(s.from, f));
          if (want.equals(await ask(`/scenes/${s.name}/${f}`))) break;
          if (left === 1) throw Error(`${s.name}/${f} didn't arrive intact`);
        }
        console.log(`${s.name}: ${i + 1} of ${names.length}`);
      }
    }
    await ask('/scene_release', new URLSearchParams());
    for (const [k, v] of Object.entries(theme.settings)) if (!late.includes(k)) await set(k, v);
    for (const k of late) if (k in theme.settings) await set(k, theme.settings[k]);
    for (const [k, v] of Object.entries(theme.settings)) if (state[k] !== v) throw Error(`${k} went back to ${state[k]}. See the clock's Files page.`);
    console.log('Done. Every scene file was read back and matches.');
  }
} finally { rmSync(temp, { recursive: true }); ws.close(); }
