// Renders a small preview of one reel and tiles evenly spaced frames into out/<id>-sheet-N.png for review.
//   node sheet.mjs <reel id> [frames per sheet, default 14]
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const id = process.argv[2];
if (!id) {
  console.error('usage: npm run sheet -- <reel id>');
  process.exit(1);
}
mkdirSync('out', { recursive: true });
const preview = `out/${id}-preview.mp4`;
execFileSync('npx', ['remotion', 'render', 'src/index.ts', id, preview, '--scale=0.35', '--log=error'], { stdio: 'inherit' });

const frames = Number(
  execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', preview])
    .toString()
    .trim(),
);
// One frame about every 1.5 s, 14 to a sheet, so every beat is visible at a readable size.
const cols = 7;
const rows = 2;
const perSheet = cols * rows;
const sheets = Math.max(1, Math.ceil(frames / 30 / 1.5 / perSheet));
const every = Math.max(1, Math.floor(frames / (sheets * perSheet)));
for (let s = 0; s < sheets; s++) {
  const first = s * perSheet * every;
  execFileSync(
    'ffmpeg',
    ['-y', '-v', 'error', '-i', preview, '-vf', `select='gte(n\\,${first})*not(mod(n-${first}\\,${every}))',scale=270:-1,tile=${cols}x${rows}:padding=6:color=0x222222`, '-frames:v', '1', `out/${id}-sheet-${s + 1}.png`],
    { stdio: 'inherit' },
  );
}
console.log(`${sheets} sheet(s) in out/: ${id}-sheet-N.png, one frame every ${(every / 30).toFixed(1)} s`);
