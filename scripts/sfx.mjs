#!/usr/bin/env node
// Search Openverse (WordPress's open media index) for openly licensed sounds, and fetch the one you pick.
//
//   node sfx.mjs "whoosh soft" --max 600                 list CC0 matches no longer than 600 ms
//   node sfx.mjs "whoosh soft" --max 600 --get 2 --as whoosh   save result 2 as public/sfx/whoosh.mp3
//   node sfx.mjs "ambient harp" --bed --min 60000        long tracks for a music bed (saved to public/bed/)
//   --license cc0|by     default cc0 (no credit needed). "by" requires credit in the post text.
//   --out <dir>          project folder (default: current folder)
//
// Nothing is downloaded unless --get is given. Every download is logged in public/CREDITS.md.
import { writeFileSync, mkdirSync, appendFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : undefined;
};
const query = args.find((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--') && !['--bed'].includes(args[i - 1])));
if (!query) {
  console.error('usage: node sfx.mjs "search words" [--max ms] [--min ms] [--bed] [--get n --as name] [--license cc0|by]');
  process.exit(1);
}
const bed = args.includes('--bed');
const max = Number(flag('max') ?? (bed ? Infinity : 4000));
const min = Number(flag('min') ?? 0);
const license = flag('license') ?? 'cc0';
if (!['cc0', 'by', 'pdm'].includes(license)) {
  console.error('Only cc0, pdm or by are allowed here. Non-commercial and no-derivatives licences cannot be used in reels.');
  process.exit(1);
}
const out = flag('out') ?? process.cwd();
const source = bed ? 'freesound,jamendo' : 'freesound';

const url = new URL('https://api.openverse.org/v1/audio/');
url.searchParams.set('q', query);
url.searchParams.set('license', license);
url.searchParams.set('source', source);
url.searchParams.set('page_size', '20');

const res = await fetch(url, { headers: { 'user-agent': 'explainer-reels-sfx/1.0' } });
if (!res.ok) {
  console.error(`Openverse returned ${res.status}. Anonymous use is rate limited; wait a minute and retry.`);
  process.exit(1);
}
const data = await res.json();
const hits = (data.results ?? []).filter((r) => r.duration == null || (r.duration <= max && r.duration >= min));

if (!hits.length) {
  console.log(`no ${license} results for "${query}" in that length range (${data.result_count ?? 0} before the length filter)`);
  process.exit(0);
}

const pick = flag('get');
if (!pick) {
  hits.forEach((r, i) => {
    const secs = r.duration == null ? '?' : (r.duration / 1000).toFixed(2) + ' s';
    console.log(`${String(i + 1).padStart(2)}. ${r.title}  [${secs}, ${r.license}, ${r.source}]\n    by ${r.creator ?? 'unknown'}  ${r.foreign_landing_url}\n    listen: ${r.url}`);
  });
  console.log(`\n${hits.length} shown. Listen first, then add: --get <n> --as <name>`);
  process.exit(0);
}

const r = hits[Number(pick) - 1];
const name = flag('as');
if (!r || !name) {
  console.error('--get needs a result number from the list and --as <name>');
  process.exit(1);
}
const dir = join(out, 'public', bed ? 'bed' : 'sfx');
mkdirSync(dir, { recursive: true });
const ext = (r.filetype || 'mp3').replace(/[^a-z0-9]/gi, '') || 'mp3';
const audio = await fetch(r.url);
if (!audio.ok) {
  console.error(`download failed: ${audio.status}`);
  process.exit(1);
}
const path = join(dir, `${name.replace(/[^a-z0-9_-]/gi, '')}.${ext}`);
writeFileSync(path, Buffer.from(await audio.arrayBuffer()));

const credits = join(out, 'public', 'CREDITS.md');
if (!existsSync(credits)) writeFileSync(credits, '# Sound credits\n\nCC0 needs no credit. Anything marked `by` must be credited in the post text.\n\n');
appendFileSync(credits, `- ${bed ? 'bed' : 'sfx'}/${name}.${ext}: "${r.title}" by ${r.creator ?? 'unknown'}, ${r.license.toUpperCase()}, ${r.foreign_landing_url}\n`);
console.log(`saved ${path}\nlogged in public/CREDITS.md`);
if (bed && r.source === 'freesound') console.log('Note: this is a preview-quality MP3. For a bed, get the full file from the Freesound page above.');
