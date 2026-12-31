#!/usr/bin/env node
// Stages one finished reel for upload to Google Drive: the video, the cover and the caption, named by slug,
// plus the video cut into pieces small enough for a browser upload tool (see references/delivery.md).
//
//   node scripts/drive-stage.mjs <slug>
//
// Reads  renders/<slug>.mp4, renders/<slug>-cover.png, studio/src/reels/<slug>/post.txt
// Writes studio/out/drive/<slug>/{<slug>.mp4, <slug>-cover.png, <slug>-caption.txt, parts/<slug>.part.NN}
// Prints the size and SHA-256 of the video so the upload can be checked after it is rejoined.
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const slug = process.argv[2];
if (!slug) {
  console.error('usage: node scripts/drive-stage.mjs <slug>');
  process.exit(1);
}
const PIECE = 7 * 1024 * 1024; // browser upload tools cap one call at about 10 MB

const video = join(root, 'renders', `${slug}.mp4`);
const cover = join(root, 'renders', `${slug}-cover.png`);
const caption = join(root, 'studio', 'src', 'reels', slug, 'post.txt');
for (const f of [video, cover, caption]) {
  if (!existsSync(f)) {
    console.error(`missing: ${f}`);
    process.exit(1);
  }
}

const out = join(root, 'studio', 'out', 'drive', slug);
rmSync(out, { recursive: true, force: true });
mkdirSync(join(out, 'parts'), { recursive: true });
copyFileSync(video, join(out, `${slug}.mp4`));
copyFileSync(cover, join(out, `${slug}-cover.png`));
copyFileSync(caption, join(out, `${slug}-caption.txt`));

const bytes = readFileSync(video);
const parts = [];
for (let i = 0, n = 0; i < bytes.length; i += PIECE, n++) {
  const p = join(out, 'parts', `${slug}.part.${String(n).padStart(2, '0')}`);
  writeFileSync(p, bytes.subarray(i, i + PIECE));
  parts.push(p);
}

console.log(JSON.stringify({
  slug,
  folder: out,
  video: { file: `${slug}.mp4`, bytes: bytes.length, sha256: createHash('sha256').update(bytes).digest('hex') },
  small: [join(out, `${slug}-caption.txt`), join(out, `${slug}-cover.png`)],
  partPrefix: `${slug}.part.`,
  parts,
}, null, 2));
