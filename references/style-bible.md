# Style bible

Canvas 1080 x 1920, 30 fps. All values are in `studio/src/theme.ts`.

## Layout zones

```
   0 ┌──────────────────────┐
     │  (app chrome: the    │   Instagram's Reels tabs and buttons cover
     │   Reels tabs)        │   about the top 270 px. Keep it empty.
 280 ├──────────────────────┤
     │  CAPTION  1-2 lines  │   centred, baseline about y 360
 440 ├──────────────────────┤
     │                      │
     │        STAGE         │   the visual. May bleed to all edges
     │                      │   in the hook and in hero shots.
1300 ├──────────────────────┤
     │        HOST          │   a bust about 640 px, head top near y 1430,
     │                      │   cropped by the bottom edge
1920 └──────────────────────┘
```

- Captions start at y 280, not higher. Zander posted a reel on 31 Dec 2026 with captions at y 170 to 330 and they clashed with the Reels and Friends tabs at the top of the feed. New reels set `captionDrop: 110` in their `index.tsx`; the first three reels were built with the caption at y 170 and the stage from y 330.
- Nothing that must be read sits below y 1750 or in the right 130 px (the app's buttons). The host's lower body may run under the app's caption, as the source's does.
- **Fill the frame.** The graphic spans roughly y 470 to 1380 at 88% or more of the width. Nothing meant to be read is under 28 px. A stage that is half empty is the most common fault (see `visual-techniques.md`).
- In the hook there is no host. He enters between second 3 and 9 (as early as 3 to 5 s in the source's software reels). The stage runs from y 440 to the bottom until then.
- When the host is present the stage is a contained block in the middle, often with a soft fade at its top and bottom edge.

## Captions

The caption is the only text that is always on screen.

- Font: a geometric sans (Poppins). Size 58 px.
- The phrase builds word by word as it is spoken. 1 to 4 words, then it clears and the next phrase starts.
- The word being spoken: weight 700, pure white.
- Earlier words in the phrase: weight 400, 45% white.
- A new word arrives with 3 frames of blur and 12 px of rise.
- Key word: a selection box as in a design tool. Blue 2 px outline (#4C8DFF), 16% blue fill, 8 px radius, small round handles on the top-left and bottom-right corners. The box draws in over 4 frames.
- A long phrase breaks to two lines. The key word often takes the second line alone.
- An emoji may sit before a key word, at most twice per reel (source: a lightning bolt before "electricity", a drop before "wet").
- No background bar, no stroke, no drop shadow, no colour change per word.

## Colour

- Background: #0B0B0E with a 60 px grid at 4% white and a soft vignette.
- One energy colour per reel, used for whatever is active or flowing: amber #F5B437 by default. It marks field lines, highlighted keys, moving packets, the live part of a diagram.
- A reel can be light instead of dark: set `light: true` on the reel. The backdrop is off-white paper #F4F3F0, text is ink #0B0B0E, and the energy colour needs to be strong enough to carry on white (the `ask-ai` reel uses orange #FF6A1A). Blender shots for a light reel fade to the paper colour at the top and bottom; `blender/ask-ai/ai_lib.py` has the studio, materials and compositor for it.
- Blue #4C8DFF is the second colour, for the "other" signal and for the caption box.
- Red #FF5A4F only for failure, refusal, attack.
- Green #3DDC84 only for success or allowed.
- Everything else is greyscale. Real interfaces keep their real colours.
- **Background flip:** a hard cut to white, text inverted on the same frame. The rule in the source's software reels: real product UI (dashboards, docs, posts, papers, browsers) sits on white; mechanisms and metaphors sit on black. Those reels flip five or six times; hardware reels flip once or not at all.
- A token can be colour-coded when the reel teaches how to read it (source: "Core i7-13700H" with each part a different colour and underline, then each part explained in its colour).

## What goes on the stage

In order of preference:

1. The real interface, rebuilt in code, doing the real thing: a terminal typing the command, a chat composing, a settings pane toggling, a search result loading, an API response printing.
2. The real object, semi-realistic, in macro: a finger, a chip, a rack server, a cable. Soft gradients and one rim light, not flat icons.
3. A cross-section or exploded stack of that object with thin labels.
4. A grid or map showing the thing at scale (every crossing on the panel, every bot on the globe).
5. A real artefact as evidence: a patent figure, a headline, a documentation page, a person's photo with name and role beneath it.

Never: stock footage, generic icons, clip art, bullet lists, a title slide, a progress bar for the video.

## Labels and numbers

- Callout: 20 px uppercase, letter-spacing 0.12 em, white, with a 1.5 px leader line ending in a 5 px dot. A label appears on the word that names its part.
- No footnotes, disclaimers or source lines on screen ("illustration", "not to scale", "simplified", a source name): none. Zander cut them on 30 Dec 2026; nobody can read them on a phone. Keep the picture honest by what it shows, and keep the sources in `research.md`.
- Numbers are monospace (JetBrains Mono), and they move: count up, tick down, fill a bar. A static number is a missed beat.
- Show the real figure with its unit: "74.0 seconds", "9,253 attempts", "$16.8 billion", "x 2.7".
- A crown marks the winner in a comparison. A red stamp marks a refusal.

## Motion

- Snappy is the rule (Zander, 31 Dec 2026, after the `ask-ai` reel averaged one shot every 6 seconds: "much more snappy... some sort of new visual or change or like intense sound effect or transition... every other couple of words or like every sentence. It's just a little too slow"). A hard event lands on every caption phrase, so about every 1 to 1.5 seconds: a cut to a new shot or angle, a punch-in, a new object arriving, a flash or whip between shots, a number slamming in.
- What does not count as an event: slow camera drift, a label fading in, a host pose, something continuing to flow. Those are the floor under the events, not the events.
- No take runs longer than 3 seconds without a cut or a punch-in, and every sentence opens on a new picture. For a 100 second reel that is 40 or more shots or angles, not 15 to 20. One Blender scene can give several: render it from two or three cameras, or cut in by scaling the clip, instead of one long move.
- More cuts, never cheaper shots. Each one still has to be premium.
- The camera never rests. Slow push (scale 1.00 to 1.06 across a scene) at minimum.
- Scale shift is the signature move: macro object, zoom through its surface to the cross-section, pull out to the grid, pull out to the device in a hand. Use at least three scale levels per reel.
- Entrances: spring, about 8 frames, slight overshoot. Exits: 4 frame fade or a hard cut. No wipes, no spins, no bounces that last.
- The thing being named moves on the frame its word is spoken. Build every scene from `words.json` times, never from guessed frames.
- Return to the opening shot at the end, changed (source: the gloved hand that failed at second 15 succeeds at second 67).

## Depth and 3D

From the second study (`visual-techniques.md`, 36 shots on 12 reels):

- About 70% of what looks expensive in the source is 2D: SVG with gradients, glow and blur, and flat panels tilted with CSS 3D. Default to that.
- Give every scene depth cheaply: a soft shadow under each card, a blurred enlarged copy of the subject behind it, 20 to 30 faint dust dots, a rim glow in the subject's colour.
- For "how a platform is layered", use the exploded stack of glass panes (CSS 3D), each pane carrying real content.
- One or two real-3D hero shots per reel at most, built with `@remotion/three` (installed; `studio/remotion.config.ts` sets the GL renderer). `src/components/Globe.tsx` is the first: an Earth with pins and arcs, driven by a `view` (lat, lon, zoom) the scene animates. Preview it alone with `npx remotion still src/globe-entry.ts GlobeTest out/globe.png --frame=165`. The canvas must be larger than the frame (1800 px, offset left) so the glow is not cut, and a shade under the captions keeps them readable (see `reels/text-message/scenes/GlobeIntro.tsx`).
- Blender is only for photoreal hardware. A software or agent topic does not need it.
- Take the accent colour from the subject (a product's green, a vendor's orange, red for the adversary). Amber stays the colour of energy and flow.

## Host

A flat cartoon of Zander, waist-up, bold outline: slim build, gray hoodie with the hood up behind the head and the buzz cut visible (his own look, not green glasses and a red shirt).

- Enters with a pop between second 3 and 9. Stays to the end. Absent during full-bleed hero shots. (Two source reels have no host at all; it is not what carries the format.)
- New pose every 2 to 5 seconds, cut not tweened, with a 4 frame squash on each change.
- The pose reacts to the line. The 24 poses and when to use each are in `host-pack.md`.
- The host is drawn live from `studio/src/components/Host.tsx`; the same poses are exported to `studio/public/host/<pose>.png`. See `host-pack.md`.

## Sound

- Voice: one clear, slightly fast voice, the same in every reel. No music bed under the mechanism section, or very low.
- Every event has its own sound, and it is meant to be felt: a hit or thud on a cut, a whoosh on a whip or punch-in, a riser into a reveal, a tick run under a counter. Sentence-opening cuts get the strongest hits. Keep them under the voice, but no silent cuts.

## Review checklist

Read the contact sheet and answer each. Any "no" is a fix.

1. Is frame 0 already a striking image with something mid-motion?
2. Is the first caption word on screen before 1.0 s?
3. Does every frame on the sheet differ visibly from the one before it?
4. Does each frame show the thing its caption names?
5. Is there a real interface or real object in at least 70% of frames?
6. Are there at least three scale levels (macro, cross-section, whole device or system)?
7. Is there at least one moving number, and no small print anywhere?
8. Is only one energy colour in use besides blue?
9. Is the caption 4 words or fewer, with one boxed key word in most phrases?
10. Is the host absent in the hook and in a new pose on each row of the sheet?
11. Is everything readable clear of the bottom 170 px and the right 130 px?
12. Does the last scene return to the first, and is the ask drawn as an app screen?

## Blender hero shots (the premium look)

Zander asked on 30 Dec 2026 for visuals that "trump other AI slop": when a reel's subject is a physical thing, build the pictures as photoreal Blender shots and keep Remotion for captions, tags, counters, the host and sound. `tap-to-pay` is the reference.

- One script per shot in `blender/<reel>/<shot>.py`, all procedural: no downloaded models, textures, HDRIs or fonts, and no brand logos.
- Look: dark studio falling to `#0B0B0E` at the top and bottom so captions and the host sit on clean dark; warm key, blue rim; amber for the energy or the message; shallow depth of field; bevelled edges; motion blur.
- Each shot renders full frame (1080x1920, 30 fps) to `studio/public/<reel>/shots/<shot>.mp4` and writes `shots/<shot>.markers.json` (screen positions of named 3D points per frame) so overlays stay pinned to the 3D.
- The scene file plays the clip with `Shot` and places overlays with `marker()` (see `studio/src/reels/tap-to-pay/parts.tsx`). Set `finish: true` on the reel for grain and vignette.
- Render one shot at a time. Four builders rendering at once ran the GPU out of memory and tripled frame times.

