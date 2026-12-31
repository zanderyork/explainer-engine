# Production pipeline

How the source is made, by its maker's own account: an agent (Claude Code or Codex) writes the video as code, Remotion renders it, a voice service speaks the script, and the captions are timed to the voice. No timeline editor is involved. This pack does the same.

## Tools

| Job | Tool | Notes |
|---|---|---|
| Scenes and render | Remotion 4 (React) | In `studio/`. Free for individuals and companies of up to 3 people; larger companies need a paid Remotion licence. |
| Voice and word times | ElevenLabs "with timestamps" endpoint | Reads `ELEVENLABS_API_KEY` from the shell or from `.env` in the repo root (git-ignored, created by `npx -y @elevenlabs/cli@latest onboard init`). Never open, print or commit that file, and never paste a key into chat. Voice: `--voice <id>` or `ELEVENLABS_VOICE_ID`, default George; list with `--voices`. Model: `eleven_v4` unless `ELEVENLABS_MODEL_ID` is set. |
| Draft voice with no key | `scripts/voice.mjs --say` | The Mac's built-in voice. Robotic, for timing and review only, never for posting |
| Draft timings with no voice | `scripts/voice.mjs --estimate` | 2.7 words per second, longer after punctuation |
| Sound effects and beds | Kit in `studio/public/shared/`, made by `scripts/synth.mjs` | See `sound-kit.md`. For recorded replacements: `scripts/sfx.mjs` (Openverse, CC0), see `sound-design.md` |
| Review frames | `npm run sheet -- <slug>` | Contact sheet of stills, read it as an image |

## Commands

Voice commands run from the repo root; everything else from `studio/`. `<slug>` is the reel's folder name and its composition id.

```bash
# repo root
node scripts/voice.mjs studio/src/reels/<slug>/script.txt             # ElevenLabs voice + words.json
node scripts/voice.mjs studio/src/reels/<slug>/script.txt --say       # draft voice from the Mac + words.json
node scripts/voice.mjs studio/src/reels/<slug>/script.txt --estimate  # words.json only, no voice
node scripts/synth.mjs                                                # rebuild the sound kit

# studio/
npm install                                        # once
npm run dev                                        # live preview in the browser
npm run sheet -- <slug>                            # out/<slug>-sheet-N.png, a frame about every 1.1 s
npm run still -- <slug> out/still.png --frame=0    # one frame
npm run render -- <slug> out/<slug>.mp4            # 1080x1920, 30 fps, H.264
```

The voice file is written to `studio/public/<slug>/voice.mp3` and `words.json` beside the script.

## Script file format

`script.txt` is the narration only. Mark key words with asterisks and phrase breaks with a slash. Line breaks are sentence breaks.

```
Your AI agent / has never *run* / a single *command.*
So who *did?*
```

`voice.mjs` strips the marks before sending text to the voice, then writes `words.json`:

```json
[{ "w": "Your", "t": 0.0, "end": 0.21, "line": 1 }, { "w": "run", "t": 0.95, "end": 1.2, "line": 1, "key": true, "brk": true }]
```

`t` is the start in seconds. `key` puts the selection box on the word. `brk` ends the caption phrase after the word. `line` is the script line the word came from.

## Building scenes

- `src/reels/<slug>/index.tsx` is the whole edit: the list of scenes with start and end in seconds, the host poses with times, the sound cues. Register the reel in `src/reels/index.ts`.
- Take every time from `words.json` through `timing.ts`. `T.line(n)` is the start of script line n; `T.inLine(n, "word")` is the start of that word inside line n, so an event lands on the word that names it.
- One file per scene in `scenes/`. A scene gets its local time in seconds and returns the stage content. Use the shared parts: `Camera`, `Callout`, `Counter`, `Window` (Stage) and `Panel`, `Note`, `Chip`, `Stamp`, `Bar`, `fly` (Kit).
- Draw interfaces as real HTML and CSS at real proportions. Draw objects as SVG with gradients. Use real logos only from the owner's press kit, placed in `public/logos/`.
- Keep numbers in data and animate them with `Counter`. Never type a number into a picture.

## Review loop

1. `npm run sheet -- <slug>`, then read every `out/<slug>-sheet-N.png`.
2. Go through the 12-point checklist in `style-bible.md`.
3. Name the worst second. Fix that one. Render the sheet again.
4. After two clean passes, render the MP4 and watch it once at full speed with sound.

## Cost and time per reel (expect, then measure)

- Agent work: the source's maker reports about 8% of a weekly limit on a top-tier plan per reel. The first reels here will cost more, because scenes are being written from scratch. Reuse scenes across reels.
- Voice: about 1,500 characters per reel.
- Render: a few minutes on a laptop.
- Human time: picking the hook, approving the script and beat sheet, choosing sounds, one watch-through. Budget 30 to 45 minutes until the library of scenes is built up.

## Posting package

- `out/<slug>.mp4`
- `out/cover.png`: the hook frame with the hook's key phrase, no host
- `post.txt`: the one-line question, blank line, "Follow for more."
- Post with original audio. Do not add a track in the app.

## Delivery

After the render: copy the video and cover to `renders/`, then upload them with the caption to Google Drive as `references/delivery.md` describes (`node scripts/drive-stage.mjs <slug>` stages the files). Finished videos are not kept in git; Drive is their home.
