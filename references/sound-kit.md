# Sound kit

An original music bed and effects set, made entirely in code by `scripts/synth.mjs`. Nothing was downloaded, so there is no licence to track and no credit to give. It exists so a reel can have sound on day one. Swap any file for a better one once Zander has picked by ear (see `sound-design.md` for sourcing).

Files live in `studio/public/shared/`. In a reel's edit file, refer to them as `shared/bed/<name>.mp3` and `shared/sfx/<name>.wav`.

## Status

- **Measured, not heard.** Every file was checked for length, peak, RMS level, DC offset, clipping and where its energy sits, and spectrograms of the three beds and four effects were read. Nobody has listened to any of it. Whether it sounds pleasant, harp-like, or cheap is unverified. Listen before posting.
- Levels below are from the generator's own analysis and were confirmed with ffmpeg `astats` on the written files, 30 Dec 2026, seed 7.
- No file clips. Largest DC offset is 0.0016 of full scale (`pop`), which is inaudible.

## Beds

All three are 120.00 s, stereo, 192 kbps MP3, set to -20 dBFS RMS, and composed to loop (notes and reverb tails wrap around the end).

| File | What it is | Peak | Energy 230-930 Hz | Above 1.5 kHz |
|---|---|---|---|---|
| `bed/harp-dsharp-minor.mp3` | Plucked strings (Karplus-Strong) playing slow broken chords in D# minor at 64 bpm over a quiet pad. Frame notes D#, F#, A#; colour notes G# and F; bass F#2 to A#2. Built to match what was measured in the source's bed. | -1.9 dBFS | 83% | 0.5% |
| `bed/felt-keys-a-minor.mp3` | Duller, rounder notes with a longer ring, A minor at 48 bpm, about half as many notes. | -2.9 dBFS | 97% | 0.0% |
| `bed/pad-only.mp3` | No plucks. Eight sustained D# minor chords, 15 s each, cross-fading. Use when plucks fight the voice or the effects. | -5.9 dBFS | 93% | 0.0% |

**Mix volume:** 0.08, in the range 0.06 to 0.1. With the voice at about -18 dBFS RMS, 0.08 puts the bed 24 dB under it, which is the gap measured in the source. Start at 0.06 if the voice is quiet.

The harp spectrogram shows sharp note onsets with harmonics that die away smoothly, and a continuous band between about 150 and 470 Hz from the pad. The first notes land at 0.0, 0.9, 1.4, 2.3 and 3.8 s.

Looping: reels up to 120 s never reach the loop point. Past that, MP3 padding can leave a gap of a few milliseconds at the join. If a reel runs longer, regenerate with `--no-mp3` and use the WAV for that reel.

## Effects

Stereo, 48 kHz. Each exists as WAV and 128 kbps MP3. **Use the WAV in Remotion**: it starts on the exact sample, and the files are tiny. All peaks are -3.0 dBFS.

| File | Length | RMS | Use for (event in `sound-design.md`) | Mix volume |
|---|---|---|---|---|
| `whoosh-soft` | 0.55 s | -18.4 | Scene change, slow camera push | 0.25 |
| `whoosh-fast` | 0.30 s | -19.4 | Hard cut, fast zoom | 0.25 |
| `tick` | 0.07 s | -21.2 | Label or callout appears | 0.30 |
| `pop` | 0.14 s | -14.8 | Card, host or element pops in | 0.20 |
| `click` | 0.06 s | -19.6 | Key word gets its box, button pressed | 0.30 |
| `counter-tick` | 0.05 s | -18.0 | One step of a number changing | 0.25 |
| `counter-roll` | 0.50 s | -19.6 | Number counting to its value | 0.25 |
| `thud` | 0.40 s | -22.9 | Number lands, card docks | 0.40 |
| `impact` | 0.90 s | -24.7 | The hook hit, once per reel | 0.50 |
| `key-1`, `key-2`, `key-3` | 0.11 s | -22.4, -22.3, -21.0 | Single keystrokes, alternate them | 0.35 |
| `typing` | 1.20 s | -25.0 | A command being typed in a terminal | 0.40 |
| `zap` | 0.30 s | -14.9 | Electricity, a fast data hop | 0.18 |
| `shimmer` | 0.58 s | -18.2 | Something lights up or flows | 0.20 |
| `error-buzz` | 0.34 s | -8.7 | Failure, refusal | 0.12 |
| `success-chime` | 0.58 s | -15.5 | Success, allowed, test passes | 0.20 |
| `riser` | 1.00 s | -21.0 | Lead-in to the background flip | 0.30 |
| `send` | 0.35 s | -13.8 | Message sent, the ending share sheet | 0.18 |
| `paper` | 0.30 s | -19.3 | A card or sheet sliding | 0.30 |

Notes on use:

- `riser` ends abruptly by design. Start it 1.0 s before the cut so it stops on the cut, then put `thud` or `impact` on the cut itself.
- `thud` and `impact` carry about a third of their energy between 230 and 930 Hz so they are still heard on a phone speaker, which reproduces almost nothing below 200 Hz.
- `success-chime` and `shimmer` use notes from D# minor, so they sit in key with the harp and pad beds. Over the A minor bed they will clash slightly; prefer `pop` and `tick` there.
- Volumes are starting points that put effect peaks roughly 10 to 14 dB under voice peaks. `error-buzz` is dense, so it is set lowest.
- Keep to 8 to 15 effects per reel and never put one over the first syllable of a key word (`sound-design.md`).

## Example

```ts
export const audio = {
  voice: 'agent-never-runs/voice.mp3',
  bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.08 },
  sfx: [
    { t: at('run') - 0.35, file: 'shared/sfx/typing.wav', volume: 0.4 },
    { t: at('single'), file: 'shared/sfx/counter-roll.wav', volume: 0.25 },
    { t: at('So'), file: 'shared/sfx/whoosh-soft.wav', volume: 0.25 },
    { t: at('request'), file: 'shared/sfx/pop.wav', volume: 0.2 },
    { t: at('result'), file: 'shared/sfx/success-chime.wav', volume: 0.2 },
  ],
};
```

## Regenerate or tweak

Run from the `explainer-reels` folder. Needs Node; ffmpeg only for the MP3 step. The whole kit takes about 20 s.

```bash
node scripts/synth.mjs --out studio/public/shared
```

```bash
node scripts/synth.mjs --out studio/public/shared --only bed/harp-dsharp-minor --transpose -2 --bpm 60 --bright 0.8
```

| Flag | Effect |
|---|---|
| `--only bed`, `--only sfx`, `--only sfx/tick` | One group or one file |
| `--seed 7` | Different notes and noise in the same style. Same seed gives byte-identical WAVs (checked). |
| `--transpose n` | Beds: shift key by n semitones. -2 gives C# minor. The file name does not change. |
| `--bpm n` | Harp bed tempo. Length is whole 8-bar cycles nearest 120 s: 64 bpm is exactly 120 s, 66 bpm is 116.4 s, 60 bpm is 128 s. |
| `--bright x` | Beds: multiplies the low-pass cutoff. 0.7 is darker, 1.4 brighter. Default cutoffs are 1250 Hz (harp), 900 Hz (felt), 1000 Hz (pad). |
| `--no-mp3` | Keep WAV only (bed WAVs are 23 MB each, so by default they are deleted after the MP3 is made) |

To change the music itself, edit the `BEDS` table in the script: each chord lists its bass, chord tones, colour notes and pad notes as MIDI numbers, with `grid` giving which eighth-notes may sound and `restChance` how often one is skipped. Each effect is one short function in the `SFX` table.

The script prints a measurement row for every file it writes. Check after any change that the bed's 230-930 Hz share stays high, that "clip" is 0, and that "seam" stays near or below 1.
