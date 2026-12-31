# Host pack

The host is an original flat cartoon of Zander, waist-up: slim build, plain gray hoodie with the hood up behind the head (one shape, no rim over the hair: the buzz cut and ears stay fully visible), drawstrings and a front pocket. Bold dark outline, flat fills, one shadow tone, and a thin light contour so it reads on the black background and on the white flip.

It is drawn in code, not painted. Every pose shares one head, torso and set of hands, so the face and proportions cannot drift between poses.

## Files

| File | What it is |
|---|---|
| `studio/src/components/Host.tsx` | The character (`Character`), the pose data (`SPECS`), the colours (`HOST_COLORS`), and the `Host` component reels use |
| `studio/src/HostSheet.tsx` | Review layouts: all poses on black, all poses on white, three poses at reel size, and one pose at 600 x 600 |
| `studio/src/host-entry.ts` | Separate Remotion entry point for the above, so the host can be rendered without the reels |
| `studio/public/host/<pose>.png` | The exported pack: 24 transparent PNGs, 600 x 600, same framing |
| `studio/public/host/_sheet.png` | The review sheet of all poses |

## Using it in a reel

In the reel's edit file, list cues as `{ t: at('word'), pose: 'shrug' }`. By default the host is drawn live from the SVG, which gives it a slow breathing bob, a blink every 3.7 seconds, a waving hand in `wave`, tapping hands in `typing`, a running stopwatch hand and rising steam on the coffee. Set `hostImages` to true to use the PNGs instead (static, but identical framing).

Rules from the style bible still apply: no host in the hook, a new pose every 2 to 5 seconds, each change on a word, cut not tweened.

## Poses and when to use them

| Pose | Use it on |
|---|---|
| `idle` | Neutral narration; the default between reactions. Hands in the hoodie pocket. |
| `point-up` | "Look at this": the stage above is the subject. The most used pose. |
| `point-up-left` | Same, when the thing being named is on the left of the stage, or to alternate with `point-up` |
| `point-left`, `point-right` | Side-by-side comparisons: point at the one being named |
| `shrug` | The question beat: "So how is that possible?", "So who did?" |
| `think` | Setting up a puzzle, "you'd expect...", before the answer |
| `mind-blown` | The reveal, the scale number, "it gets dizzying" |
| `facepalm` | The myth, the common mistake, "unfortunately, no" |
| `stop` | "That's completely wrong", "stop doing X" |
| `nope` | A refusal, a blocked request, "it doesn't" |
| `scared` | Attacks, failures, cost blowing up |
| `thumbs-up` | A step that works, the fix, a pass |
| `double-thumbs` | The final payoff, the solved callback |
| `flex` | A big win or a strong claim: "blazing fast", "4.8x" |
| `two`, `three` | Counting: "two things happen", "the third step" |
| `wave` | The ending: "follow for the next one" |
| `typing` | Anything the viewer or the agent does at a keyboard |
| `laptop` | "Your laptop", "your machine", "runs locally" |
| `phone` | "Your phone", the share-sheet ending, notifications |
| `coffee` | Waiting, long-running tasks, "eight hours later" |
| `stopwatch` | Latency, time to first token, "74 seconds" |
| `magnifier` | Zooming in, traces, "look closely", debugging |

## Review and re-export

Run from `studio/`.

```bash
npx remotion still src/host-entry.ts HostSheet out/host-sheet.png
```

```bash
npx remotion still src/host-entry.ts HostSheetLight out/host-sheet-light.png
```

```bash
npx remotion still src/host-entry.ts HostInContext out/host-context.png
```

To rebuild the PNG pack, render one frame per pose, then copy them to their pose names:

```bash
npx remotion render src/host-entry.ts HostPose out/host-seq --sequence --image-format=png
```

```bash
node -e "const fs=require('fs');const s=fs.readFileSync('src/components/Host.tsx','utf8');const b=s.slice(s.indexOf('export const POSES = ['),s.indexOf('] as const'));const p=[...b.matchAll(/'([a-z-]+)'/g)].map(m=>m[1]);const f=fs.readdirSync('out/host-seq').filter(x=>x.endsWith('.png')).sort();if(f.length!==p.length)throw new Error('frame count does not match pose count');p.forEach((n,i)=>fs.copyFileSync('out/host-seq/'+f[i],'public/host/'+n+'.png'));console.log(p.length+' exported')"
```

Frame n of `HostPose` is the nth name in `POSES`, so the order in that list is the export order.

## Changing it

- **Colours.** Edit `HOST_COLORS` at the top of `Host.tsx`: `hoodie`, `hoodieShade`, `hoodInner` for the hoodie; `skin`, `skinShade`, `hair` for the head. Set `sticker` to change the light contour, or pass `sticker={false}` to `Character` to remove it.
- **A new pose.** Add the name to `POSES`, then add an entry to `SPECS`: a face (`eyes`, `mouth`, optional `brows` and `look`) and two arms. Each arm is an elbow point `e`, a wrist point `h`, a hand shape (`fist`, `open`, `point`, `thumb`, `two`, `three`, `grip`, `paw`, `cover`, or `none` for in the pocket), and optionally `rot`, `scale` and a `prop`. Coordinates are in a 300 x 300 box; the viewer's left arm is `L`. Render the sheet and adjust until the arm bends where an arm would.
- **A new prop.** Add a case to `PropView`. Props are drawn with the wrist at the origin and up as negative y, and they turn with the hand.
- **Keep hands inside the box.** The PNG export clips at the 600 x 600 edge. Keep wrists between x 36 and x 264 for sideways-pointing hands.

## Swapping in drawn or generated art later

The reels only need `public/host/<pose>.png`, 600 x 600, transparent, waist-up, with the bottom of the torso on the bottom edge and the head top near y 130. Replace the files with art from an illustrator or an image model, keep the same names, and set `hostImages` to true. For an image model, give it `_sheet.png` as the reference and ask for one character sheet in a single image, so the face stays consistent, then cut the poses apart.

It must stay Zander's own character. Do not move it toward the source account's host (green mirrored glasses, red T-shirt, brown swept hair).

## Known weak spots

- `facepalm`: the hand hides most of the frown, so it reads from the arm, not the face.
- `think`: the forearm crosses a lot of hoodie on its way to the chin.
- `typing`: the keyboard sits on the bottom edge and is small at reel size.
- The pointing arms in `point-left` and `point-right` are short, to stay inside the export box.
- Hair is a flat cap of colour; at full size it can read as short hair more than as a buzz cut.
