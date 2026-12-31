# Beats: tap to pay (as built)

78.3 s, 22 lines, Eric. Every picture is a photoreal Blender shot (`blender/tap-to-pay/<shot>.py`, clip in `studio/public/tap-to-pay/shots/`), with captions, tags and counters laid over it in Remotion and pinned to the 3D with each shot's `shots/<shot>.markers.json`. Film grain and vignette over the whole frame (`finish: true`). No small print on screen; sources are in `research.md`.

| Scene | Lines | Time | Shot | What you see |
|---|---|---|---|---|
| Hook | 1-4 | 0.00-8.64 | `hook` | Cafe counter at night. Phone sweeps onto the reader: amber ring, `$4.50` flips to a green tick. Card digits glow on the phone, sealed in a ring ("NEVER LEFT THE PHONE"). `$0.00 MONEY MOVED`. Then time rewinds. |
| FaceId | 5 | 8.64-14.20 | `faceid` | Side button pressed twice. Camera swings behind the phone to a sculpted bust; thousands of dots bloom across the face. Counter to 30,000+. |
| Vault | 6-7 | 14.20-24.32 | `vault` | Phone explodes into layers. One chip lights and opens like a vault ("SECURE ELEMENT"). Real card 4729 struck out; glass stand-in 8843 rises, tied to the phone by threads. |
| Field | 8-9 | 24.32-33.40 | `field` | X-ray macro of the gap. Reader coil glows, dipole field lines grow and flip. Counter to 13,560,000. Phone coil lights; phone lifts past 1.5 in and goes dark. |
| TwoThings | 10-12 | 33.40-42.24 | `two` | Stand-in card and one-time code drift down the field. Code burns to embers on use. Red stolen copies crumble: "ALREADY USED". |
| Chain | 13-14 | 42.24-52.32 | `chain` | Miniature night city: cafe, store's bank, card network, your bank, linked by an amber line. Into the vault: stand-in meets the real card. |
| Check | 15-16 | 52.32-59.52 | `check` | Code ✓, balance ✓, green floods the vault. The answer tears back down the line; the reader beeps. |
| Hold | 17-19 | 59.52-68.52 | `hold` | Empty cash drawer, `$0.00 PAID TO THE STORE`. Glass dome locks over the money: "ON HOLD". Three days pass over the model; the money finally moves. |
| Payoff | 20-21 | 68.52-74.88 | `payoff` | Counter from the cashier's side: "NEVER SAW IT", "NEVER HAD IT". Push into the tick: "JUST A PROMISE". |
| Swipe | 22 | 74.88-78.26 | `swipe` | Plastic card through an old swipe terminal; its number lifts off the stripe in red. |

## Re-rendering a shot

`blender -b -P blender/tap-to-pay/<shot>.py -- --encode` (each script's header lists its flags). Frames go to `studio/out/blender/<shot>/`; the encode step writes the mp4 and the markers file. Render one shot at a time: several Blender processes on the GPU at once ran out of memory during the first build.
