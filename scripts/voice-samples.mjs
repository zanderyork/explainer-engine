#!/usr/bin/env node
// Speaks one line in several ElevenLabs voices so Zander can pick by ear.
//
//   node scripts/voice-samples.mjs "The line to speak." <voice id> [<voice id> ...] [--out dir] [--model id]
//
// Writes <out>/<name>.mp3 for each voice (default out: studio/out/voice-samples, which git ignores).
// Costs one credit per character per voice. Reads the key the same way voice.mjs does.
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
if (existsSync(join(root, '.env'))) process.loadEnvFile(join(root, '.env'));
const key = process.env.ELEVENLABS_API_KEY;
if (!key) {
  console.error('No ELEVENLABS_API_KEY in the shell or in .env.');
  process.exit(1);
}

const args = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : fallback;
};
const plain = args.filter((a, i) => !a.startsWith('--') && !['--out', '--model'].includes(args[i - 1]));
const [text, ...ids] = plain;
if (!text || !ids.length) {
  console.error('usage: node scripts/voice-samples.mjs "line to speak" <voice id> [...] [--out dir] [--model id]');
  process.exit(1);
}
const out = resolve(opt('out', join(root, 'studio', 'out', 'voice-samples')));
const model = opt('model', process.env.ELEVENLABS_MODEL_ID || 'eleven_v4');
mkdirSync(out, { recursive: true });
const api = (path, init = {}) => fetch(`https://api.elevenlabs.io${path}`, { ...init, headers: { 'xi-api-key': key, 'content-type': 'application/json', ...(init.headers ?? {}) } });

const names = new Map();
const list = await api('/v2/voices?page_size=100');
if (list.ok) for (const v of (await list.json()).voices) names.set(v.voice_id, v.name.split(' - ')[0].trim().toLowerCase());

for (const id of ids) {
  const name = names.get(id) ?? id;
  // The timestamps endpoint is the one reels use, so a sample also proves that path works for this voice.
  const res = await api(`/v1/text-to-speech/${id}/with-timestamps`, { method: 'POST', body: JSON.stringify({ text, model_id: model }) });
  if (!res.ok) {
    console.log(`${name}: FAILED ${res.status} ${(await res.text()).slice(0, 200)}`);
    continue;
  }
  const data = await res.json();
  writeFileSync(join(out, `${name}.mp3`), Buffer.from(data.audio_base64, 'base64'));
  const al = data.alignment;
  const end = al?.character_end_times_seconds?.at(-1);
  console.log(`${name}: ${end ? end.toFixed(1) + ' s' : 'no timing data'}, ${al?.characters?.length ?? 0} timed characters`);
}

const sub = await api('/v1/user/subscription');
if (sub.ok) {
  const s = await sub.json();
  console.log(`credits used this period: ${s.character_count} of ${s.character_limit}`);
}
console.log(`samples in ${out}`);
