# Explainer Engine

An agent skill that makes 60 to 120 second vertical animated explainers ("how it really works under the hood") from one sentence: "make a reel about what happens when you tap to pay". Everything is written as code: the script, the voice, word-timed captions, photoreal Blender shots, Remotion scenes, sound and the final render. There is no timeline editor and no stock footage.

Built by Zander York for his own channel (everyday technology, AI and deploying AI, forward deployed engineering). It is open so you can fork it and make it yours.

| What happens when you ask AI | Forward deployed engineer | Tap to pay | How a text message travels |
|---|---|---|---|
| ![Ask AI cover](renders/ask-ai-cover.png) | ![FDE cover](renders/fde-archetype-cover.png) | ![Tap to pay cover](renders/tap-to-pay-cover.png) | ![Text message cover](renders/text-message-cover.png) |

## How it works

`SKILL.md` is the workflow an AI coding agent follows (it is written as a Claude Code skill, and reads fine for any agent):

1. **Research** the facts, with a link for each, into `research.md`.
2. **Script** to a tested hook and beat structure, then record the voice and get one start time per word.
3. **Build** the pictures: Blender shots for physical things, coded Remotion scenes for interfaces and diagrams. Labels, counters, captions and the host are laid over, pinned to the 3D by marker files.
4. **Review** rendered frames at least twice, then render.
5. **Deliver** the video, cover and caption to Google Drive, and commit the source.

Long reels are built by several agents in parallel from one shared brief (`references/scene-brief.md`).

## What is here

| Path | What it is |
|---|---|
| `SKILL.md` | The workflow, start to finish. Start here. |
| `references/` | The format: script formula, scene patterns, style bible, visual techniques, sound design, host pack, sound kit, topic bank, delivery. |
| `scripts/voice.mjs` | Turns a script into a voice file and one start time per word (ElevenLabs, or the free Mac voice for drafts). |
| `scripts/synth.mjs` | Generates the music beds and sound effects in code. Nothing is downloaded. |
| `scripts/drive-stage.mjs` | Stages a finished reel for upload to Google Drive. |
| `studio/` | The one Remotion project. Shared parts in `src/components/`, one folder per reel in `src/reels/`. |
| `blender/` | One Python script per Blender shot, fully procedural (no downloaded models, textures or HDRIs). |
| `studio/public/host/` | The host: 24 poses as transparent PNGs. |
| `studio/public/shared/` | Three music beds and 20 effects. |
| `renders/` | Cover frames. Finished videos are kept in Drive, not in git. |

## Reels made with it

| Reel | Notes |
|---|---|
| `text-message` | What happens when you send a text: Wi-Fi, fibre, undersea cables. 88 s, 2D scenes and a 3D globe. |
| `tap-to-pay` | What happens when you tap your phone to pay. 78 s, ten photoreal Blender shots. |
| `fde-archetype` | The forward deployed engineer as an archetype, not a title. 87 s, twelve Blender shots in one miniature game-board world. |
| `ask-ai` | What happens when you ask AI a question, down to transistors and electrons. 106 s, seventeen Blender shots, the light look (`light: true`). |
| `agent-never-runs` | "Your AI agent has never run a single command." Draft. |
| `sample` | 10 s test of the shared parts. |

## Set up

Needs Node 20 or later, ffmpeg, and Blender 4 or later for the 3D reels (built on Blender 5.3, Apple silicon). The draft voice needs a Mac.

```bash
cd studio
npm install
npm run dev
```

The rendered Blender clips are not in git. Rebuild a reel's shots before rendering it, one at a time:

```bash
blender -b -P blender/tap-to-pay/hook.py -- --encode
```

## Make a reel

Ask your agent: "make a reel about X". By hand:

```bash
# from the repo root: voice and word timings
node scripts/voice.mjs studio/src/reels/<slug>/script.txt --say

# from studio/: review frames, then the video
npm run sheet -- <slug>
npm run render -- <slug> out/<slug>.mp4
```

## Voice

1. **ElevenLabs.** `node scripts/voice.mjs <script>` with no flag. Reads `ELEVENLABS_API_KEY` from the shell or from a `.env` file in the repo root, which git ignores. On a new machine run `npx -y @elevenlabs/cli@latest onboard init` in the repo root to sign in and create that file. `node scripts/voice.mjs --voices` lists the voices; pass one with `--voice <id>`. To hear one line in several voices: `node scripts/voice-samples.mjs "The line." <voice id> <voice id>`.
2. **Mac draft voice.** `--say`. Free, robotic, for timing and review only.

## Make it yours

- Draw your own host (`references/host-pack.md`). The one here is Zander's character; please do not post with it.
- Replace `references/fde-topic-bank.md` with topics from your niche.
- Edit "Owner preferences" at the end of `SKILL.md`.
- Put your own Drive account and folder in `private/drive.md` (git-ignored).

## Rules the engine follows

- No secrets in the repo: no keys, tokens, logins or cookies, in any file or commit.
- Every number on screen has a source in the reel's `research.md`. No footnotes or small print on screen.
- No client names or client data, no brand logos, nothing animated that is not real.
- Scripts, scenes, host and sounds are original. Study formats; do not copy another creator's character or assets.

## Licence

MIT for the code and documents (see `LICENSE`). The host character, the narrated voice files and the example reels' scripts are Zander York's and are here as examples. Remotion has its own licence: free for individuals and companies of up to three people; larger companies need a company licence.
