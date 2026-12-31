# Scene brief: the rules every scene builder gets

Use this when a reel has ten or more scenes and they are built in parallel (the text-message reel was built this way: one agent for the 3D globe, three for groups of four scenes, about 35 minutes).

How to split the work:

1. Lock the script and record the voice first, so `words.json` has real times.
2. Create the reel folder with `timing.ts`, a `parts.tsx` holding the one or two objects every scene shares (the thing the reel follows, the label style, `SceneProps`), a placeholder component for every scene, and `index.tsx` with the scene list and time ranges. It must type-check before anyone starts.
3. Give each builder three or four scenes that share drawings (all the phone scenes, all the undersea scenes), a filename prefix for its own helper files, the script lines, and for each scene what is on screen on which word.
4. Each builder gets the rules below word for word, and must render stills of its own scenes, look at them, and fix them at least twice before reporting.
5. Review every scene yourself from fresh renders before the full render.

## Hard rules
1. A scene is a pure function of `t` (seconds, global reel time). No `useState`, no `useEffect`, no `Math.random()` (use a seeded/deterministic formula such as `Math.sin(i * 12.9898) * 43758.5453 % 1`), no CSS transitions/animations, no `Date`. Frames render out of order.
2. Time everything from the voice: `T.line(n)` = start of script line n, `T.inLine(n, 'word')` = start of that word in line n (third arg = occurrence). Every visual change lands ON the word that names it. Never hard-code seconds. The word must exist in that line or it throws; check `script.txt`.
3. Layout: the stage is x 40..1040, y 440..1300. Captions sit above (y 280..440; nothing readable higher, Instagram's tabs cover the top 270 px) and the host character covers the bottom centre (roughly x 220..860, y 1290..1920), so keep everything inside the stage, and FILL it: the main subject should be 700-1000 px wide. Half-empty frames are the most common failure. Nothing clipped at the edges.
4. Text: on-screen labels few and big. Minimum 28 px, labels uppercase SANS bold with letter-spacing (a pill label like `Tag` in `reels/text-message/parts.tsx`; `Callout` is 20 px and too small for a phone). Numbers in MONO. No paragraphs; the voice does the explaining.
5. Colour: dark background (#0B0B0E, already drawn by the frame; do NOT draw your own full-frame background unless the brief says so). Amber `C.amber` is the thing the reel follows and its energy, in every form. Blue `C.blue` is the second signal. Red only for failure, green only for success. Everything else white / greys / deep navy.
6. Depth and polish, the thing that separates this from a slide: soft gradients on every solid (never flat fills for big shapes), glow on anything emitting (`filter: drop-shadow`, `boxShadow`, SVG `feGaussianBlur`), drop shadows under objects, a blurred darker duplicate or floor shadow, subtle highlights on edges, slow floating dust/bokeh specks where it fits, CSS 3D tilt (`perspective` + `rotateX/rotateY`) for panels and devices. Objects are drawn with real detail (a router has antennas, LEDs, vents, ports; a phone has a bezel, a notch, a status bar).
7. Motion: a hard event on every caption phrase (about every 1-1.5 s): a cut to another angle, a punch-in, a new object, a transition. Slow drift, a label or a host pose does not count. No take over 3 s; give each Blender scene two or three cameras, or cut in by scaling the clip. List the sound cue each event needs. Entrances use `pop()` (overshoot). Wrap the scene in `<Camera>` for a constant slow push-in (never a still frame). Things that flow keep flowing for the whole scene (rings keep expanding, light keeps moving) - compute with `t` modulo a period.
8. Continuity: scenes hard-cut to each other. Start each scene already populated at its first frame (do not fade the whole scene in from black; at most a 0.15 s scale/slide-in), and make the last frame hold a complete picture.
9. No brands or logos unless the reel is about that product and the beat sheet says so.
10. No footnotes, disclaimers or small print on screen, ever ("illustration", "slowed down", "not to scale", sources). Keep the picture honest by what it shows. Only use numbers given in your scene specs.
11. Component signature: `export const <Name>: React.FC<SceneProps> = ({ t, from, to }) => ...` in `src/reels/<slug>/scenes/<Name>.tsx`, replacing the placeholder that is there. Keep the export name. You may add helper files under `src/reels/<slug>/parts/` with a filename prefix unique to you (given in your task).


## What a builder may touch

Only its own scene files and its own prefixed helper files. Not `index.tsx`, `parts.tsx`, `timing.ts`, the script, other scenes, `src/components/*`, `package.json`. No installs, no git, no `.env`.

## How a builder checks its work

From `studio/`: `npx remotion still src/index.ts <slug> out/<prefix>-<n>.png --frame=<seconds x 30> --scale=0.5`, then open the image and judge it: empty areas, small or clipped text, overlaps, anything outside the stage or behind the captions or host, flat shapes, low contrast, and whether a stranger would understand it with the sound off. At least four frames per scene (start, each key word, end), at least two rounds of fixes, then `npx tsc --noEmit`.
