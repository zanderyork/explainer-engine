---
name: explainer-engine
description: Make a 60-120 second vertical animated explainer reel (Instagram Reels, TikTok, Shorts) in the "how it really works under the hood" format - word-by-word captions, photoreal Blender shots or interfaces drawn in code, live numbers, a reacting cartoon host, a narrated voice. Use whenever the user asks for a reel, short, explainer video, "content engine" or "explainer engine" video, a script or storyboard for one, viral video ideas in this format, or says "make a video about X" - on how everyday technology works, AI and deploying AI, forward deployed engineering, or how a platform works.
---

# Explainer Engine

Produces a finished vertical explainer, written entirely as code: research, script, voice, word-synced captions, Blender hero shots and Remotion scenes, render, post text, upload. The format was worked out by studying eighteen high-performing animated explainer reels (580K to 18.5M views each) beat by beat; what was learned is in `references/`.

The engine was built by Zander York for his own channel: how everyday technology really works, AI and deploying AI, and forward deployed engineering. Fork it, swap the host, the voice and the topic bank, and it is yours.

## The one rule

Every phrase of narration gets its own visual, and that visual shows the real thing: the real terminal, the real JSON, the real dashboard, the real rack. Never a slide, never an icon floating on a gradient, never a stock clip. If a beat has no visual that shows the thing being named, rewrite the line.

## Workflow

Do the steps in order. Stop for Zander's approval after steps 2 and 3. Nothing gets animated before the script is locked.

1. **Research.** Collect the facts with a link for each. Every number that appears on screen needs a source. Save to `studio/src/reels/<slug>/research.md`. If a number cannot be sourced, cut it. Sources live in `research.md`, never on screen: no footnotes, disclaimers or small print in the picture (Zander, 30 Dec 2026: "nobody's going to be able to actually read that").
2. **Script.** Read `references/script-formula.md`. Write five hooks, let Zander pick, then write the full script to the beat structure. 230 to 300 words for 80 to 110 seconds; up to 400 words and 150 seconds for a platform deep-dive.
3. **Beat sheet.** Read `references/scene-patterns.md`. One row per caption phrase: seconds, words, what is on stage, what moves on which word, host pose. A hard event on every caption phrase (a cut, punch-in, new object or transition, each with a sound hit), no take over 3 seconds, a new picture at every sentence: see Motion in `references/style-bible.md`. Count the shots before building; a 100 second reel needs 40 or more. Save as `beats.md`.
4. **Voice and timings.** Read `references/production-pipeline.md`. Run `scripts/voice.mjs` on the reel's `script.txt` to get the voice file and `words.json` (one start time per word). With no voice key, run it with `--say` for a draft voice from the Mac, or `--estimate` for timings only.
5. **Build.** Every reel is a folder in the one shared project: `studio/src/reels/<slug>/`. Copy `studio/src/reels/sample/` to start, and add the reel to `studio/src/reels/index.ts`. Read `references/style-bible.md` before writing any scene. Fill `index.tsx` (scenes, host poses, sound cues) and write one component per scene in `scenes/`. Pick host poses from `references/host-pack.md`. For a reel of ten or more scenes, build them in parallel as `references/scene-brief.md` describes.
5a. **Blender hero shots.** When the subject is a physical thing, or the owner wants the premium look, build the pictures as photoreal Blender shots and keep Remotion for captions, labels, numbers, the host and sound. Read the "Blender hero shots" section of `references/style-bible.md`. `tap-to-pay` and `fde-archetype` are the models.
5b. **Sound.** Read `references/sound-design.md` and `references/sound-kit.md`. Lay a bed from `shared/bed/` at 0.08 under the whole reel, then effects from `shared/sfx/` on word times. To replace a kit sound with a recorded one, find it with `scripts/sfx.mjs` (Openverse, CC0 only) and give Zander a shortlist to pick from by ear.
6. **Look at it.** Render the contact sheets (`npm run sheet -- <slug>`, run in `studio/`) and read the images. Check every frame against the checklist at the end of `references/style-bible.md`. Name the worst second, fix it, render again. Do this at least twice.
7. **Render and package.** `npm run render -- <slug> out/<slug>.mp4`. Copy the MP4 and a cover frame to `renders/`, and write the post text (one-line question, then "Follow for more") to `post.txt`.
8. **Deliver.** Read `references/delivery.md`. Upload the video, cover and caption to the owner's Google Drive, in a new numbered folder under "Explainer Engine", and give the owner the link. Then commit and push the reel's source.

## Files

- `references/script-formula.md` - hook types, beat structure, word budget, endings. Read at step 2.
- `references/scene-patterns.md` - the visual pattern library, with the agent and FDE version of each. Read at step 3.
- `references/style-bible.md` - layout zones, caption spec, colour, motion, host, review checklist. Read at step 5.
- `references/production-pipeline.md` - voice, timings, Remotion commands, cost. Read at step 4.
- `references/sound-design.md` - measured levels from the source, the music bed, effects palette, where to get CC0 sounds. Read at step 5b.
- `references/sound-kit.md` - the bed and effects that ship in `studio/public/shared/`, with levels and mix volumes.
- `references/host-pack.md` - the host character, its 24 poses and when to use each.
- `references/scene-brief.md` - the rules for building scenes, and how to split a long reel across parallel builders. Read at step 5.
- `scripts/voice.mjs` - voice file and word timings. `scripts/synth.mjs` - regenerates the sound kit. `scripts/sfx.mjs` - search and fetch CC0 sounds from Openverse.
- `references/fde-topic-bank.md` - 30 topics with hooks in the niche. Read when Zander has no topic.
- `references/visual-techniques.md` - how each kind of source shot is drawn and how to build it (2D, CSS 3D, three.js, Blender), with ten ranked upgrades. Read at step 3 when choosing shots.
- `references/delivery.md` - the Google Drive upload, and how to post at full quality. Read at step 8.
- `blender/<reel>/` - one Python script per Blender shot, all procedural. `blender/fde/fde_lib.py` is the newest shared library (figures, world, lighting, render, markers).
- `private/` - local only, git-ignored: the Drive account and folder links, and the beat-by-beat notes on the reference reels. Not in the public repo.
- `studio/` - the one Remotion project. Shared parts in `src/components/` (captions, stage, callout, counter, window, kit, host), one folder per reel in `src/reels/`, sounds and host images in `public/`. `src/reels/text-message/` is the model for a 2D reel and `src/reels/tap-to-pay/` for a Blender one.

## Boundaries

- Copy the format, not the property. The host is the owner's own character (Zander's is the gray hoodie and buzz cut in `references/host-pack.md`), never a copy of another creator's. Scripts, topics and scenes are original. If you fork this, draw your own host.
- Real logos, UIs and people appear only to explain them, as the source does. Record the source in `research.md`. No fake quotes, no invented benchmark numbers.
- Never put a client name, client data or anything from a customer engagement on screen. Rebuild the situation with invented names.
- No secrets in the repo: no keys, tokens, logins or cookies in any file or commit. The voice key lives in a git-ignored `.env` that is never opened or printed.
- No brand logos in a reel, no footnotes or small print on screen, and nothing animated that is not real.

## Owner preferences (Zander's; change them in a fork)

- Voice: ElevenLabs, stock voice Eric by default (`--voice george` and `--voice chris` are the alternates).
- Length: whatever gets the point across, never over two minutes.
- Look: premium, photoreal Blender shots over flat diagrams; it must not look like generic AI video.
- No disclaimers, footnotes or source lines on screen. Sources go in `research.md`.
- GitHub: this repo belongs to the personal account `zanderyork`. Never push it from, or to, any other account.
