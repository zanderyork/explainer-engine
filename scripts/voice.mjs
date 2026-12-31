#!/usr/bin/env node
// Turns a reel's script.txt into words.json (one start time per word) and a voice file.
//
//   node scripts/voice.mjs studio/src/reels/<slug>/script.txt              ElevenLabs voice, exact word times
//   node scripts/voice.mjs studio/src/reels/<slug>/script.txt --say        free draft voice built into macOS
//   node scripts/voice.mjs studio/src/reels/<slug>/script.txt --estimate   no voice, estimated times
//   node scripts/voice.mjs --voices                                        list the ElevenLabs voices this account can use
//   --voice <name>   macOS voice for --say (default Samantha; list with: say -v '?'), or an ElevenLabs voice id,
//                    or one of the shortlist names: eric, george, chris
//   --rate <wpm>     macOS speaking rate for --say (default 185)
//
// Writes words.json beside the script and <studio>/public/<slug>/voice.mp3.
//
// ElevenLabs reads ELEVENLABS_API_KEY from the shell, or from the .env file in the repo root
// (git-ignored; never commit it, never paste a key into any other file).
// Optional: ELEVENLABS_VOICE_ID (default Eric, a stock voice) and ELEVENLABS_MODEL_ID (default eleven_v4).
//
// Script marks: *word* = key word (gets the box), / = end of caption phrase, new line = end of sentence.
import { readFileSync, writeFileSync, mkdirSync, rmSync, mkdtempSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { dirname, join, basename, resolve } from 'node:path';
import { tmpdir } from 'node:os';

const args = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : fallback;
};
const valued = new Set(['--voice', '--rate']);
const file = args.find((a, i) => !a.startsWith('--') && !valued.has(args[i - 1]));

// The key file sits in the repo root. Values already set in the shell win.
const envFile = join(dirname(fileURLToPath(import.meta.url)), '..', '.env');
if (existsSync(envFile)) process.loadEnvFile(envFile);
// Zander's shortlist of stock voices (picked by ear, 30 Dec 2026). Eric is the channel voice.
const VOICES = { eric: 'cjVigY5qzO86Huf0OWal', george: 'JBFqnCBsd6RMkjVDRZzb', chris: 'iP95p4xoKVk53GoZ742B' };
const pick = (v) => VOICES[String(v).toLowerCase()] ?? v;

if (args.includes('--voices')) {
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) {
    console.error('No ELEVENLABS_API_KEY in the shell or in .env.');
    process.exit(1);
  }
  const res = await fetch('https://api.elevenlabs.io/v2/voices?page_size=100', { headers: { 'xi-api-key': key } });
  if (!res.ok) {
    console.error(`voice list failed: ${res.status} ${(await res.text()).slice(0, 300)}`);
    process.exit(1);
  }
  for (const v of (await res.json()).voices) {
    const l = v.labels ?? {};
    console.log([v.voice_id, v.name, v.category, l.gender, l.age, l.accent, l.descriptive ?? l.description, l.use_case].filter(Boolean).join(' | '));
  }
  process.exit(0);
}
if (!file) {
  console.error('usage: node scripts/voice.mjs <path to script.txt> [--say | --estimate] [--voice name-or-id] [--rate wpm]   |   node scripts/voice.mjs --voices');
  process.exit(1);
}
const mode = args.includes('--estimate') ? 'estimate' : args.includes('--say') ? 'say' : 'elevenlabs';
const reelDir = dirname(resolve(file));
const slug = basename(reelDir);
const publicDir = resolve(reelDir, '..', '..', '..', 'public', slug);

// Parse the marked-up script into word tokens, remembering which line (sentence) each belongs to.
const tokens = [];
let lineNo = 0;
for (const raw of readFileSync(file, 'utf8').split('\n')) {
  const parts = raw.trim().split(/\s+/).filter(Boolean);
  if (!parts.length) continue;
  lineNo++;
  for (const p of parts) {
    if (p === '/') {
      if (tokens.length) tokens[tokens.length - 1].brk = true;
      continue;
    }
    const key = p.startsWith('*');
    const w = p.replace(/\*/g, '');
    if (w) tokens.push({ w, line: lineNo, ...(key ? { key: true } : {}) });
  }
  tokens[tokens.length - 1].brk = true;
}
const lines = [];
for (const t of tokens) (lines[t.line - 1] ??= []).push(t);
const round = (n) => Math.round(n * 1000) / 1000;

// Relative length of a word when spoken: used to spread a sentence's measured length over its words.
const weight = (w) => 0.115 + 0.045 * w.replace(/[^A-Za-z0-9]/g, '').length + (/[,;:]$/.test(w) ? 0.12 : 0);

const spread = (toks, start, dur) => {
  const sum = toks.reduce((s, t) => s + weight(t.w), 0);
  let t = start;
  for (const tok of toks) {
    const d = (weight(tok.w) / sum) * dur;
    tok.t = round(t);
    tok.end = round(t + d * (/[,;:]$/.test(tok.w) ? 0.75 : 0.96));
    t += d;
  }
};

if (mode === 'estimate') {
  let t = 0.15;
  for (const toks of lines) {
    const dur = toks.reduce((s, x) => s + weight(x.w) + 0.03, 0);
    spread(toks, t, dur);
    t += dur + 0.2;
  }
  console.log(`estimated ${tokens.length} words, ${t.toFixed(1)} s (no voice file written)`);
} else if (mode === 'say') {
  const voice = opt('voice', 'Samantha');
  const rate = opt('rate', '185');
  const tmp = mkdtempSync(join(tmpdir(), 'voice-'));
  const gap = 0.17;
  const parts = [];
  let t = 0.12;
  const ff = (a) => execFileSync('ffmpeg', ['-y', '-v', 'error', ...a]);
  ff(['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', String(gap), join(tmp, 'gap.wav')]);
  ff(['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '0.12', join(tmp, 'lead.wav')]);
  parts.push('lead.wav');
  lines.forEach((toks, i) => {
    const text = toks.map((x) => x.w).join(' ');
    const rawFile = join(tmp, `raw${i}.wav`);
    const cut = `s${i}.wav`;
    execFileSync('say', ['-v', voice, '-r', rate, '-o', rawFile, '--data-format=LEI16@48000', text]);
    // Trim the silence macOS leaves at both ends so the measured length is speech only.
    const trim = 'silenceremove=start_periods=1:start_threshold=-50dB';
    ff(['-i', rawFile, '-af', `${trim},areverse,${trim},areverse`, '-ar', '48000', '-ac', '1', join(tmp, cut)]);
    const dur = Number(
      execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', join(tmp, cut)]).toString().trim(),
    );
    spread(toks, t, dur);
    parts.push(cut, 'gap.wav');
    t += dur + gap;
  });
  writeFileSync(join(tmp, 'list.txt'), parts.map((p) => `file '${p}'`).join('\n'));
  mkdirSync(publicDir, { recursive: true });
  ff(['-f', 'concat', '-safe', '0', '-i', join(tmp, 'list.txt'), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-b:a', '160k', join(publicDir, 'voice.mp3')]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`wrote public/${slug}/voice.mp3 with the macOS voice "${voice}": ${tokens.length} words, ${t.toFixed(1)} s`);
  console.log('Sentence starts are exact. Word times inside a sentence are spread by word length, so they are close, not exact.');
} else {
  const key = process.env.ELEVENLABS_API_KEY;
  const voice = pick(opt('voice', process.env.ELEVENLABS_VOICE_ID || 'eric'));
  const model = process.env.ELEVENLABS_MODEL_ID || 'eleven_v4';
  if (!key) {
    console.error('No ELEVENLABS_API_KEY in the shell or in .env. Run with --say (free draft voice) or --estimate instead.');
    process.exit(1);
  }
  const plain = lines.map((toks) => toks.map((x) => x.w).join(' ')).join(' ');
  const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voice}/with-timestamps`, {
    method: 'POST',
    headers: { 'xi-api-key': key, 'content-type': 'application/json' },
    body: JSON.stringify({ text: plain, model_id: model }),
  });
  if (!res.ok) {
    console.error(`voice request failed (voice ${voice}, model ${model}): ${res.status} ${(await res.text()).slice(0, 400)}`);
    process.exit(1);
  }
  const data = await res.json();
  const al = data.alignment;
  // Walk the characters; each run of non-space characters is one word, in the same order as tokens.
  let i = 0;
  for (const tok of tokens) {
    while (i < al.characters.length && /\s/.test(al.characters[i])) i++;
    const start = i;
    while (i < al.characters.length && !/\s/.test(al.characters[i])) i++;
    if (start >= al.characters.length) throw new Error(`ran out of timing data at word "${tok.w}"`);
    tok.t = round(al.character_start_times_seconds[start]);
    tok.end = round(al.character_end_times_seconds[i - 1]);
  }
  mkdirSync(publicDir, { recursive: true });
  // Level it to the same loudness as every other voice track (about -18 dB mean, peaks under -1.5 dB).
  // loudnorm changes level only, not length, so word times do not move.
  const tmp = mkdtempSync(join(tmpdir(), 'voice-'));
  writeFileSync(join(tmp, 'raw.mp3'), Buffer.from(data.audio_base64, 'base64'));
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', join(tmp, 'raw.mp3'), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-b:a', '160k', join(publicDir, 'voice.mp3')]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`wrote public/${slug}/voice.mp3 (voice ${voice}, model ${model}): ${tokens.length} words, ${tokens[tokens.length - 1].end.toFixed(1)} s, ${plain.length} characters`);
}

writeFileSync(join(reelDir, 'words.json'), JSON.stringify(tokens, null, 1));
console.log(`wrote ${join('src', 'reels', slug, 'words.json')}`);
