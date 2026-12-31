# Sound design

Three layers: voice, a faint music bed, and small sound effects on visual events. Voice is the only one that must be perfect.

**Read this first.** A second round of measurement (six reels in all, see "Audio findings" in `visual-techniques.md`) found that the source usually has voice only. One reel of six has a music bed, and no sound effects were detected in any of the four checked. So the bed and the effects here are this channel's own choice, made because Zander wants them, not a copy of the source. Keep both quiet, and keep the effects few.

## What the source does (measured)

Measured on 30 Dec 2026 by routing two reels' audio through an analyser in the browser. Levels are RMS in dB relative to full scale, sampled every 100 ms.

| | Touchscreen, 11 Oct, 18.5M views | Terafab, 28 Nov, 9.4M views |
|---|---|---|
| Voice, median | -18 dB | -18 dB |
| Voice, loud peaks | -10 dB | -13 dB |
| Quietest moment between sentences | -100 dB or lower (digital silence), ten times in 84 s | never below -43 dB in the 45 s measured |
| Music bed | none | continuous, about 24 dB under the voice |
| Tonal content of the bed | - | notes D#, F#, A# with G# and F: D# minor, mostly 230 to 930 Hz |

What this says:

- The biggest reel on the account has no music at all. Voice only, with hard silence between sentences. Music is not what made it travel.
- By late November there is a constant, very quiet tonal bed in a minor key, sitting in the middle register. That matches what Zander heard as faint harp-like or classical ambient music. The instrument cannot be identified from a spectrum, so "soft plucked or sustained instrument" is as far as the evidence goes.
- Both are posted as original audio: the sound is baked into the video file, not picked from Instagram's music library.
- These two reels were measured first. Four more were measured later (first 30 s each): Supabase, open server and PC build have no bed; the coding-language reel has none confirmed (anything present is 37 dB or more under the voice). Voice median is -17 to -20 dB in all of them.
- Sound effects: none detected in the four later reels. The test would miss a quiet effect under continuous speech, so "none or very quiet" is as far as the evidence goes.

## Why a faint bed helps (reasoning, with what evidence exists)

Direct research on short-form retention and music is thin. Treat this as a working model and test it.

- **It removes dead air.** A synthetic voice leaves pure silence between sentences. On a phone that reads as "the video stopped". A bed at -24 dB fills those gaps without being noticed. This is the strongest reason and it follows from the measurement above.
- **It holds scenes together.** One unbroken sound under twenty cuts makes them feel like one thought.
- **Music present beats no music for attention, and tempo matters less than tone.** A film-viewing EEG study found higher attention with background music than without, with no difference by tempo, and suggested pitch range and tonality matter more ([Frontiers / PMC9713244](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9713244/)).
- **Words in the music hurt.** Reviews find lyrical background music impairs memory and language tasks, while instrumental music is neutral or sometimes helpful ([Frontiers in Psychology, 2022](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.933497/full)). Fast and loud is the worst combination for comprehension.
- **A new sound pulls attention.** People orient to a sudden change in sound without choosing to. A short effect on the frame a visual changes re-captures a drifting viewer. The effect wears off with repetition, so vary the sounds and leave most cuts silent.
- **Minor key, slow, sustained reads as "serious and curious".** That fits "how it really works". This is convention, not a measured result.

## The bed: rules

- Instrumental only. No vocals, no vocal chops.
- Slow and sparse: 60 to 90 bpm or no clear beat. No drums, no bass drops, no build-ups.
- Soft attack instruments: harp, felt piano, kalimba, soft pads, bowed strings.
- Minor or modal. One mood for the whole reel.
- Keep it out of the voice's way: most energy below 1 kHz. Cut the bed 3 to 6 dB between 1 and 4 kHz, where speech is understood.
- Level: 22 to 26 dB under the voice. In the studio that is volume 0.06 to 0.08. If a first-time listener notices the music, it is too loud.
- Starts on frame 0 with no fade-in. Fades out over the last 0.5 s.
- Use the same bed, or the same two or three, on every reel. It becomes part of the channel's signature.

## Voice: rules

- Same voice every reel. Slightly fast, about 2.7 words per second.
- Target about -16 LUFS for the finished mix, voice peaks no higher than -1 dB.
- Keep sentence gaps short: 100 to 250 ms. Trim any gap over 350 ms.
- The first word starts before 1.0 s.

## Sound effects: rules

- An effect marks a visual event, on the exact frame. Never decorative.
- 8 to 15 per reel. Not on every cut.
- Short: under 600 ms, except one or two longer swells.
- 10 to 14 dB under the voice (studio volume 0.2 to 0.3). The hook hit can be louder.
- Never over the first syllable of a key word.
- Palette to collect once and reuse:

| Event | Sound | Search words |
|---|---|---|
| Scene change, camera push | soft whoosh | `whoosh soft`, `swipe air` |
| Label or callout appears | tiny tick or pop | `ui tick`, `pop small`, `bubble pop` |
| Number counting | fast ticker | `counter tick`, `ratchet short` |
| Number lands | low thud or bell | `impact soft`, `bell ding short` |
| Key word boxed | light click | `click soft`, `mouse click` |
| Typing in a terminal | keyboard | `keyboard typing single` |
| Electricity, data moving | shimmer, zap | `electric hum short`, `sparkle` |
| Failure, refusal | low buzz | `error buzz`, `denied` |
| Success | rising chime | `success chime`, `notification soft` |
| Background flip (myth-bust) | reverse swell into hit | `reverse cymbal short`, `riser short` |
| Message sent (ending) | app send sound | `message sent swoosh` |

## Where to get sounds

**Openverse** is the library Zander meant. It is a WordPress.org project that indexes openly licensed media. Its audio index, read from its stats endpoint on 30 Dec 2026: Freesound 591,899 files, Jamendo 644,711, Wikimedia Commons 4,044,727.

- For effects, search the Freesound source. For beds, search Freesound or Jamendo.
- Always filter to `license=cc0` (public domain, no credit needed, commercial use fine). If nothing fits, `by` is usable but then the creator must be credited in the post text. Never use `nc` (non-commercial) or `nd`.
- `scripts/sfx.mjs` does the search and the download and keeps a credits file:

```bash
node scripts/sfx.mjs "whoosh soft" --max 600        # list CC0 matches under 600 ms
node scripts/sfx.mjs "whoosh soft" --max 600 --get 2 --as whoosh   # save result 2 as public/sfx/whoosh.mp3
node scripts/sfx.mjs "ambient harp" --bed --min 60000              # long CC0 tracks for a bed
```

- Anonymous use of the Openverse API is rate limited and returns at most 240 results per search. That is enough. Space requests a second apart.
- The files Openverse links for Freesound are MP3 previews. They are fine for effects. For a bed, open the Freesound page from the result and take the full-quality file.
- Listen before using. The script cannot judge quality; Zander picks, or picks from a shortlist of three.

Other good sources: Freesound directly (same sounds, better filters), Pixabay sound effects (free licence, no API needed), and a generated bed from a music model if a unique signature sound is wanted. Do not use Instagram's music library for a business account: most of it is not licensed for commercial posts, and it cannot be mixed at -24 dB.

## Build order

1. Voice first. Everything is timed to it.
2. Lay the bed under the whole reel at 0.06.
3. Add effects from the beat sheet, each on a word time from `words.json`.
4. Listen once on phone speakers at low volume. The voice must be fully clear. Then once with the screen off: the effects alone should tell you something is happening every few seconds.
