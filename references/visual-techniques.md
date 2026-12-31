# Visual techniques: how each kind of shot is drawn, and how to build it

Studied on 30 Dec 2026 from a set of high-performing animated explainer reels. Method: for each shot, one video frame was drawn at full viewport height, a second frame 0.3 to 0.5 s later beside it, and a native-resolution crop (1080 px source, 1:1) of the key region. 36 shots across 13 reels. Comparing the two frames shows what moves; the crop shows edges, shading and type.

**Coverage.** Close-ups exist for: touchscreen, keyboard, Terafab, open server, coding-language (Blood), PC build, GPU driver, jailbreak, quantum, Mac vs PC, Supabase, red-team agent. No close-ups (contact sheets only): processor names, battery, noise cancelling, PS5, trackpad, promo. The beat-by-beat notes on those reels are kept locally in `private/reference-reels/`.

**How sure.** "High" means the evidence is direct (true perspective change between frames, reflections, or visibly flat vector edges). "Medium" means the look is consistent with the stated method but a second method would produce the same frame. Colour values are estimates from JPEG screenshots, good to about plus or minus 8 per channel.

## The short version

About 70% of what looks expensive is 2D: SVG shapes with gradients, glows and blur, plus CSS 3D transforms on flat panels. Real 3D appears as one or two hero shots per software reel and as most of the footage in hardware reels from mid-November on. Nothing studied needs Blender for a software or agent topic. Blender is only the right tool for photoreal hardware (PC parts, a graphics card, a factory).

Build options and what "effort" means below:

| Option | Use it for | Effort scale |
|---|---|---|
| **CSS/SVG** in Remotion | Windows, cards, tables, charts, labels, illustrations, glows | Low: under an hour per component. Medium: half a day, mostly drawing |
| **CSS 3D** in Remotion (`perspective`, `rotateX/Y`, `preserve-3d`) | Tilted panels, exploded stacks, perspective floors, screen content on a laptop image | Low to medium |
| **@remotion/three** | Objects that must turn, a camera that flies through, depth of field, many instanced pieces | Medium to high: a day per scene the first time, hours after |
| **Blender**, rendered from the command line to a PNG sequence or transparent video | Photoreal hardware, reflective floors, low-poly environments | High: a day or more per shot, plus models |
| **Image-model still** with parallax layers | Environments and textures nobody will inspect: a library, an aerial site, a sunset sky | Low, but check every still for errors |

## Catalogue

### A. Flat 2D (CSS/SVG is enough)

**A1. Rebuilt terminal window.** Red-team agent 0.3 s; Blood 8.3 s; open server 72.7 s.
- Looks: dark panel about #1E1F22, 12 to 16 px corner radius, title bar with three traffic lights and a centred grey title. Monospace throughout (JetBrains Mono or Geist Mono class). Bold white heading, dim grey path, a prompt row on a slightly lighter band, green dot bullets for tool calls, an orange (about #E0784F) pixel mascot and an orange "Thinking… (7s)" line. Body text is 2.6 to 3.2% of frame width (28 to 35 px at 1080). At 0.3 s the window is nearly full-bleed: about 92% of frame width.
- Moves: the timer counts (7s to 8s inside 0.4 s of video, so it is driven by frame, not real seconds). The whole window scales down slowly (push-out). Lines type on.
- Build: CSS. Effort low. This is the single most reusable shot for an agent niche. Confidence high.

**A2. Next-token probability card.** Jailbreak 49.2 s.
- Looks: card about #17181C with a 1 px border at 8% white. Header "next token" bold sans left, mono grey note right ("illustration" or "measured", an honesty tag). Four rows, each a dark track with a filled bar; the top bar is a red gradient (about #FF5A4A to #E8392D) with a soft red glow; others are grey (#4A4B52). Token in bold mono left, percentage in mono right. Above it a prompt in a dark pill (#2A2B30, full radius).
- Moves: the top bar grows from 59.92% to 96.51% while the others shrink; a 2 px white outline flashes on the row as it lands. Numbers tick with the bar.
- Build: CSS. Effort low. Confidence high.

**A3. Rules table with a hatched deny row.** Open server 72.7 s.
- Looks: mono table in a card with a dashed 1 px border. Green (#3ECF6E) "ALLOW IN" cells. The default-deny row sits on diagonal hatching (repeating-linear-gradient, about 6 px pitch, 6% white). A grey status dot beside "Status: inactive".
- Moves: rows brighten one at a time from 35% to 100% opacity as the voice names them. A command types in the terminal above with a block cursor.
- Build: CSS. Effort low. Confidence high.

**A4. Star counter and repo page.** GPU driver 9.2 s.
- Looks: white chip, 14 px radius, a yellow star (#F2C744) in a left cell split off by a 1 px rule, the number in heavy black sans (Inter class, weight 800) at about 9% of frame width. Below it a rebuilt GitHub repo page on a white card with real chrome (tabs, branch button, file path, README banner). A thin gold ring pulses behind the chip.
- Moves: number counts 5,821 to 6,433 in 0.4 s. Card holds.
- Build: CSS. Effort low for the chip, medium for a faithful repo page. Confidence high. Rebuild the page in HTML instead of pasting a screenshot so it stays sharp at any zoom.

**A5. Funnel of strands.** Supabase 125.5 s.
- Looks: a 5 by 12 grid of small client tiles on the left; several hundred thin green (#3ECF8E at 40 to 60% opacity) bezier strands converge into a dark ring with a 4 px green rim and outer glow; a right-hand card lists eight numbered slots. A header counter in mono ("128 connections").
- Moves: avatars appear inside the ring; strands shimmer (opacity travels along them).
- Build: SVG paths generated in a loop, `stroke-dashoffset` for the shimmer. Effort low to medium. Confidence high.

**A6. Chapter rail.** Supabase 125.5 s (top of frame).
- Looks: a thin green line with eight nodes, each with a tiny uppercase mono label beneath (about 1.1% of frame width), the product logo at the left end. The current node is larger and glows.
- Build: SVG. Effort low. Worth copying for any reel over 90 s: it tells the viewer how far through they are.

**A7. Touch-zone overlay.** Keyboard 32.8 s.
- Looks: top-down phone keys (dark rounded tiles, white glyphs). Over them, translucent amber polygons with a 2 px bright edge mark each key's invisible target; the favoured key's zone bulges with a radial amber glow (about #FFA51E at centre fading to transparent). Percentages in bold white under the letters (0%, 96%).
- Moves: zone edges ease to new shapes; the glow breathes.
- Build: SVG polygons with interpolated points. Effort low. Confidence high.

**A8. Mechanical counter.** Quantum 13 s.
- Looks: three digit wheels in a dark housing. Each wheel is a vertical gradient (dark at top and bottom, lighter in the middle) to read as a cylinder, with tick marks on the right edge; the next digit peeks in below, squashed vertically.
- Moves: wheels roll with a slight overshoot.
- Build: CSS. Effort low to medium. Reusable as any "odometer" stat.

### B. 2D made to look deep (gradients, glow, blur; still CSS/SVG)

**B1. Macro cross-section with glowing field lines.** Touchscreen 3.0 s and 32.6 s.
- Looks: a fingertip filling the upper left, shaded with a soft skin gradient and hair-thin ridge lines; a pen with a gold-gradient tip; a glass layer drawn as a pale 2 px line with a faint fill; under it small grey pads and an RGB sub-pixel strip. Amber arcs (about #F5B437, 2 px core, 6 to 10 px blur glow) loop from pad to pad and bend up into the finger. 20 to 30 out-of-focus dust dots float at 10 to 25% opacity. Labels are bold uppercase with a dark outline, joined to their target by a 1 px line ending in a dot. A grey footnote: "Magnified illustration".
- Moves: the finger eases down a few pixels, arcs redraw toward it, labels drift 1 to 2 px (very slight parallax). In the ion shot, spheres with radial gradients switch amber rims on and off.
- Build: SVG plus CSS `filter: blur()` for glow and dust. Effort medium; the time goes on drawing the finger well. Confidence high that it is 2D.

**B2. Glowing labelled stack.** Supabase 1.4 s.
- Looks: six stacked discs drawn as ellipses with dark side walls, green rim lights and small green LEDs; a blue translucent cylinder at the core holding a database logo; the product bolt above with a green glow; pale conic rays on the floor. Labels left and right in bold mono with the real service icon, each tied to its disc by a short line and a white dot. Behind everything, the same labels again, enlarged and heavily blurred: a cheap, convincing depth-of-field layer.
- Moves: almost nothing in 0.4 s; the caption carries it. Earlier frames show discs dropping in one by one.
- Build: SVG ellipses and gradients; blur a scaled duplicate for the background. Effort low to medium. Confidence high (no perspective change, ellipse geometry).

**B3. Front-view hardware illustration with floating cards.** Supabase 7.4 s (white background).
- Looks: a flat front elevation of a rack server: navy (#1F2A3C) body, drive bays with tiny coloured LEDs, fan grilles, the vendor logo, a soft elliptical shadow on the ground. Three white UI cards above it, 1 px border at 10% black, 10 px radius, shadow about 0 8px 24px at 12% black.
- Moves: cards rise about 25 px and settle; LEDs blink.
- Build: SVG and CSS. Effort medium (drawing). Confidence high.

**B4. Detailed elevation of a machine.** Quantum 1.8 s.
- Looks: a gold cryostat drawn head-on with no perspective at all: plates, hundreds of rods, coils drawn as stacked ellipses, all in three gold tones plus grey. A magenta core with bloom and a beam downward. Only the floor beneath is in perspective, with ripple rings.
- Moves: camera travels down and pushes in; the floor grows.
- Build: procedural SVG (loops for rods and coils), one CSS 3D plane for the floor. Effort medium. Confidence high that the machine is 2D.

**B5. Phone UI with weather on the glass.** Touchscreen 15.7 s and 82.3 s.
- Looks: an accurate phone frame and screen (call slider, share sheet with avatar photos, a blue Send button about #1E9BFF). A gloved hand drawn with a knit dot pattern. Water drops as small radial gradients with a white highlight; dotted rings mark ghost touches; faint rain streaks.
- Moves: the hand slides with a ghosted trail (two or three faded copies), which reads as motion blur.
- Build: CSS phone mock; SVG or an image-model cut-out for the hand. Effort medium. Confidence high for the UI, medium for how the hand was drawn.

### C. Flat panels placed in 3D space (CSS 3D is enough)

**C1. Exploded stack of glass panes.** Open server 1.2 s.
- Looks: five or six panes in an isometric tilt (roughly rotateX 60°, rotateZ −10°), each a dark translucent sheet with a 1 px light edge, each carrying real content: a web server's welcome page, a key icon with a port badge, a terminal, a motherboard. Mono labels in dark pills with brand icons sit left and right with short leader lines. A large mono IP address underneath (about 7% of frame width).
- Moves: panes separate vertically on entry; on exit they compress together and dim to 30% in about 0.3 s.
- Build: CSS 3D with `transform-style: preserve-3d`. Effort low to medium. Confidence high. **This is the best single pattern for "how a platform is layered".**

**C2. Perspective floor to the horizon.** Jailbreak 40.1 s; quantum lock field.
- Looks: a plane tiled with document thumbnails (or locks) receding to a horizon at about 30% of frame height, fading to black with distance. Loose pages float above at different depths, the far ones blurred. A frosted-glass card (`backdrop-filter: blur`, 60% dark fill) overlays the foreground. Below the floor, a flat grid of signed decimals in mono, fading out.
- Moves: steady push-in; floating pages drift up and rotate a few degrees.
- Build: one div with `rotateX(75deg)` and a repeating background, a gradient mask for the fade. Effort low to medium. Confidence medium to high (true perspective, no lighting).

**C3. Tilted instrument panel.** Open server 27.9 s.
- Looks: a row of network jacks drawn flat (dark sockets, green contact bars, mono port numbers, small "open" tags), mounted on a panel that is rotated in perspective. One closed port is ringed in amber. A packet-detail tooltip hangs below.
- Moves: the panel swings a few degrees between frames; the amber ring pulses.
- Build: CSS 3D on a flat drawing. Effort medium. Confidence high.

**C4. Laptops with live screens.** Mac vs PC 2.5 s.
- Looks: two laptops in three-quarter view on black, a glass chip badge above one (gradient border, logo), big percentage counters on the screens (green 100% with a tick, red 38%), "16 GB" below in heavy sans with a smaller unit.
- Moves: counters race; badge drops in.
- Build: a laptop render or photo cut-out as an image; the screen content is a live Remotion layer warped onto the screen with `matrix3d`. Effort medium. Confidence medium (the bodies could be real 3D).

**C5. Tilting chart.** Red-team agent, white section; Terafab 37 s.
- Looks: a bar chart whose plane tilts back in perspective; one bar in the accent colour. In Terafab, the tall bar is a tower of orange tiles in isometric view beside a flat white slab, with a photo of the Earth for scale and axis labels in small sans.
- Build: CSS 3D for the tilt; an isometric sprite for the tower. Effort medium. Confidence medium.

### D. Real 3D

**D1. Node graph with depth of field.** Red-team agent 34.4 s.
- Looks: coin-shaped nodes with bevelled rims and a specular edge, in coral (#F07A6A), green (#2FD24B), blue (#5BC0EB), lilac (#8E96E8) and yellow (#E8D02A). Thin grey edges. White bold labels that foreshorten with the camera. Near and far nodes are strongly blurred.
- Moves: the camera pulls back a long way in 0.4 s; nodes at different depths shift against each other (true parallax); edges streak with motion blur.
- Build: @remotion/three with instanced cylinders, `Text` from drei, and a depth-of-field pass. Effort medium to high. Confidence high. For a first version, CSS 3D discs at different `translateZ` with per-layer blur gets about 80% of the look.

**D2. Keycap tile board.** Red-team agent 91.3 s.
- Looks: rounded tiles with white tops and red sides on a dark tray, tilted in perspective, soft studio light, contact shadows. Bold sans printed on each tile; red tiles carry mono numbers.
- Moves: tiles flip from red to white in a wave.
- Build: @remotion/three, instanced rounded boxes with a texture per tile. Effort medium. Confidence high.

**D3. Voxel break-up of a logo or window.** Blood 8.3 s.
- Looks: a wordmark built from extruded blocks with shaded sides; the blocks scatter. A second terminal window tilts in 3D while small coloured cubes spray from its top edge.
- Build: @remotion/three instanced cubes sampled from a bitmap of the logo; the window itself is CSS 3D. Effort medium. Confidence high for the cubes.

**D4. Low-camera keys.** Keyboard 1.6 s.
- Looks: phone keys as thick rounded slabs seen from near the surface, amber light in the gaps, shallow depth of field, a huge fingertip overhead.
- Build: @remotion/three rounded boxes with glyph decals; the finger can stay a 2D layer. Effort medium. Confidence medium to high.

**D5. Diamond sensor grid.** Touchscreen 25.8 s.
- Looks: a tilted field of rounded diamond pads with a fine dot texture, white bridge pieces with thickness, amber arcs leaping between pads with small landing rings, blur toward the top.
- Moves: camera still; arcs animate.
- Build: one still plate (Blender, or @remotion/three rendered once) with SVG arcs animated on top in Remotion. Effort medium. Confidence medium that the plate is real 3D.

**D6. Photoreal hardware.** PC build 3.7 s and 10.2 s; GPU driver 2.6 s; open server 13 s.
- Looks: branded parts with real textures, a wood desk, a reflective dark floor with mirror reflections and soft shadows, shallow depth of field. In the CPU shot the camera orbits about 40° in 0.4 s.
- Build: Blender with bought or CC0 models, rendered to an image sequence. Effort high. Confidence high. **Skip for a software niche.** The one idea to keep: a piece of software shown as a physical slab with a logo and a filename on its edge (the green "driver" block). That is a rounded box and a decal, easy in @remotion/three.

**D7. Low-poly environment.** Terafab 6.6 s.
- Looks: a flat-shaded building, a sign with extruded letters, trees, rocks, tiny workers in hi-vis, warm lamps, a night sky; foreground and far background blurred.
- Build: Blender, Eevee. Effort high. Confidence high.

**D8. Globe with attack arcs.** Open server 5.2 s.
- Looks: a night-side Earth with city lights and a blue atmosphere rim; a red arc with a bright head; a pulsing target ring; a mono log tooltip. Beneath, a chrome stopwatch with a conic-gradient bezel and a mono readout.
- Build: @remotion/three sphere with a public-domain night-lights texture, or a still image if it does not need to turn. Stopwatch in SVG. Effort medium. Confidence medium (it did not rotate in 0.3 s, so a still is possible).

### E. Stills moved by a camera

**E1. Environment still.** Jailbreak 130.6 s (library corridor); Terafab 1.4 s (sunset desert behind the stack); Terafab 37 s (aerial site).
- Looks: one-point perspective, painterly or generated, edges masked into the background with a soft gradient. No change at all between frames 0.5 s apart.
- Build: image-model still; scale 1.00 to 1.06 over the shot; mask the edges. Effort low. Confidence medium.

**E2. Isometric detail plate.** Mac vs PC 14 s (motherboard city); Terafab 1.4 s (the six floor plates).
- Looks: dense isometric art with believable texture (window grids on a chip "building", traces on a blue board). Static between frames; only labels and the host change.
- Build: image-model or Blender plates with alpha, stacked and staggered in Remotion. Effort medium. Confidence medium.

### F. Particles

**F1. Disintegrate and reform.** Red-team agent 0.3 to 2 s; Blood 0.6 to 1.5 s; jailbreak 0 to 4 s.
- Looks: an element breaks into thousands of small streaks in its own colours plus an accent (red and white), with motion blur, then the streaks gather into the next element. In Blood, six language logos smear into pixel noise within 0.4 s.
- Build: sample the element to a bitmap, spawn one particle per 3 to 4 px, animate in a canvas or three.js `Points`, seeded so every render is identical. Effort medium. Confidence high.

**F2. Sprite pile.** Open server 13 s.
- Looks: hundreds of tiny red-and-white paper slips heaped around a server, with a large white card ("9,253 failed logins in 24 h") and a red stamp.
- Build: instanced 2D sprites with seeded positions and rotations; CSS card. Effort low to medium.

## What the studio's first draft got wrong (30 Dec 2026)

Compared against the first draft's review sheets of `agent-never-runs`. Sizes were read from small contact sheets, so the pixel figures here are rough. Items 1 to 3 were acted on the same day (larger panels and type, larger host); the rest are open.

1. **The picture is too small and the frame is half empty.** The terminal and cards occupy roughly 18 to 45% of frame height. From 45 to 85% there is nothing. The source fills 22 to 72% of the height at 88 to 100% of the width, and for hooks goes nearly full-bleed.
2. **Text inside graphics is too small.** Terminal text in the template is about 1.4% of frame width (15 px). The source never goes below about 2.6% (28 px) for anything meant to be read.
3. **The host is too small and too dim.** The template's host is a whole small figure about 28% of frame width, grey on near-black. The source's host is a bust cropped by the bottom edge, shoulders about 40% of frame width, head top at 73 to 77% of frame height, in a saturated colour that separates from the background.
4. **Nothing moves the camera.** Every source shot pushes in, pulls out or drifts. The template holds still and only changes content.
5. **Everything is flat.** No panel is tilted, nothing casts a shadow, nothing is blurred behind the subject, nothing glows except a thin amber border.
6. **Nothing is real.** The template says "agent" and "MODEL" in generic boxes. The source rebuilds the actual terminal, the actual repo page, the actual dashboard, with the real logo.
7. **One accent colour.** The source takes its colours from the subject (a product's green, a vendor's orange, red for the adversary) and keeps amber for energy only.
8. **No physical metaphor.** The source always has an object: a slab, a stack of discs, a tile board, a rack. The template has only windows.
9. **Dark only.** No white section for product UI.

What the template already gets right: caption position and two-tone treatment, the blue key-word box, word-by-word blur-in, the honesty footnote, the vignette.

## Transitions inventory

Seen in the frame pairs. Durations were not timed frame by frame; where a number is given it comes from two frames a known interval apart.

| Transition | Where | Notes |
|---|---|---|
| Hard cut between dark and white | Supabase (6+), jailbreak (5), PS5 (3) | No fade. The caption colour inverts on the same frame |
| Disintegrate to particles, reform as the next thing | Red-team agent hook, Blood hook, jailbreak hook | Used at most once or twice per reel, always in the first 5 s |
| Exploded view opening or closing | Open server, GPU, PC build, Terafab, Supabase | Parts separate along one axis; labels arrive after the parts stop |
| Layers compress and dim | Open server 1.2 to 1.5 s | About 0.3 s; next subject rises through it |
| Camera pull-back through a 3D scene | Red-team agent 34.4 s | Large move in 0.4 s with motion blur |
| Camera orbit to a macro | PC build 10.2 s | About 40° in 0.4 s |
| Push-in on a still | Library, aerial site | Slow, constant |
| Cards float up and settle | Supabase 7.4 s | About 25 px, with shadow |
| Ghosted slide | Touchscreen 15.7 s | Two or three faded copies trail the moving object |
| Count-up | Star counter, percent counters, stopwatch | Always paired with the spoken number |
| Row or bar highlight flash | Probability card, rules table | White outline for a few frames |
| Voxel scatter | Blood 8.3 s | Small cubes spray from an edge as the object changes |
| Host pose swap | Every hosted reel | Cross-fade of about 2 frames; a faint double image of the arm is visible mid-swap |

Not seen anywhere: wipes, spins, zoom-blur whip pans, glitch effects, light leaks.

## Typography details

**Captions.** A geometric sans with a single-storey g and round dots (Poppins matches). Size about 5.4 to 5.6% of frame width (58 to 60 px at 1080), which agrees with the style bible. Words already spoken: light weight (300), grey about #8A8A8A. Current word: bold (600 to 700), white on dark or near-black on white. Centred, one or two lines, first line at about 18.5% of frame height, second at about 24.5%. Upcoming words blur in from about 6 px blur.

**Key-word box.** A 2 px blue border (about #3D7BEA) with a dark navy fill (about #16233F at 85%), padded about 0.25 em. Two round blue handles about 11 px across with a white centre, one at the top-left corner and one at the bottom-right. It draws on: the top and bottom edges appear first (seen mid-draw on "conducts" and "keyboard"), then the sides close. On white backgrounds the same box is used with a pale blue fill.

**Labels on graphics.** Five styles, each used consistently within a reel:
- Bold uppercase, letter-spacing about 0.08 em, white with a dark outline, about 2.6% of frame width (touchscreen, trackpad).
- Bold lower-case sans with a leader line (Terafab floors, GPU layers).
- Bold mono in a dark pill with a brand icon and a 1 px border (open server, Supabase).
- Small uppercase spaced title over two lighter spec lines, about 1.5% of frame width (Mac vs PC).
- Sans name in a dark translucent pill with a small mono index number in front (PC build).

All leader lines are 1 px, straight or with one elbow, and end in a 4 to 6 px dot on the target.

**Numbers.** Statistics in heavy sans (Inter class, weight 800): "9,253", "5,821". Technical values in mono: IP addresses, percentages, ports, gauge readouts. Units are set smaller than the figure ("16 GB", "0 N").

**Honesty footnotes.** Small grey sans, about 1.5% of frame width, bottom-left or bottom-right of the graphic: "Magnified illustration", "Illustration", "Charge shown in gold, invisible to the eye", "Zone sizes from English word counts, not Apple's own model". Present in most hardware reels. Cards carry the same idea as a tag: "measured" or "illustration".

**Backgrounds.** Dark is about #0F0F11 with a grid so faint it only shows in crops (about 2% white, roughly 60 px pitch). White is about #F6F6F6 with the same grid in 3% black. The trackpad reel uses a warm dark brown instead.

## Ranked upgrades

The ten changes that close the most distance, in order. None needs Blender.

| # | Upgrade | Built with | Effort |
|---|---|---|---|
| 1 | **Fill the frame.** Graphic stage spans 22 to 72% of height at 88%+ of width; nothing readable under 28 px; host as a bust about 40% wide, cropped by the bottom edge | CSS | Low |
| 2 | **A camera on every scene.** Wrap the stage in a component that pushes 1.00 to 1.06 by default and can cut to a macro (2 to 3x) on a named element | CSS | Low |
| 3 | **Rebuild real artefacts.** A faithful agent terminal (mascot, tool lines, running timer), a repo page, a star counter, a dashboard table, a tweet card, with real logos where their use is fair | CSS | Medium |
| 4 | **Exploded glass-pane stack (C1)** as the standard "how this platform is layered" shot, with pill labels and leader lines | CSS 3D | Low to medium |
| 5 | **Depth kit.** Soft shadows under every card, a blurred enlarged duplicate behind the subject, 20 to 30 dust dots, rim glow in the subject's colour, frosted-glass overlay cards | CSS | Low |
| 6 | **Label system and footnotes.** The five label styles, 1 px leader lines with dot ends, the "illustration / measured" tag | SVG | Low |
| 7 | **White sections.** A light theme; cut to it whenever real product UI is on screen, back to dark for mechanisms | CSS | Low |
| 8 | **Particle disintegrate-and-reform (F1)** for the hook and one mid-reel change | Canvas or three.js points | Medium |
| 9 | **One real-3D hero shot per reel:** node graph with depth of field, tile board, or a labelled slab on a reflective floor | @remotion/three | Medium to high |
| 10 | **Host upgrade.** Brighter separation from the background, 12+ poses including props, a pose change on every phrase | Illustration | Medium |

Then, only if a reel is about physical hardware: a Blender plate (D6, D7). Render with `blender -b scene.blend -o //frames/f_#### -F PNG -a` with a transparent film, and bring the sequence into Remotion as images keyed to the frame number. Environments nobody inspects (E1) can be image-model stills with a slow push-in.

## Audio findings

First 30 s of each reel, measured in the browser with a Web Audio analyser on the video element (no download). Levels are dB relative to full scale; "floor" is the quietest level reached between words.

| Reel | Posted | Voice median | Floor between words | Bed | Tonal content in quiet frames | Sound effects |
|---|---|---|---|---|---|---|
| Touchscreen (earlier study) | 11 Oct | not recorded | digital silence | none | none | not measured |
| Supabase | 11 Oct | −20.3 | −113 in three of six 5 s windows, about −60 in the rest | **none** | 100 and 158 Hz only: the voice's own pitch | none detected |
| Terafab (earlier study) | 28 Nov | −18 | bed about 24 dB under the voice | **continuous** | D# minor (F#, A#, D#) | not measured |
| Open server | 29 Nov | −19.0 | −62 to −66 in every window | **none audible** (43+ dB under the voice) | 123 and 240 Hz at −77: a voice tail | none detected |
| PC build | 5 Dec | −17.0 | −100 to −105 in four of six windows | **none** | 100 and 146 Hz: voice pitch | none detected |
| Coding language (Blood) | 29 Dec | −18.9 | −39 to −45 in most windows, −56 in the one real pause | **not confirmed**; if present it is 37+ dB under the voice | a faint A# with harmonics (117, 234, 352 Hz) at −76 | none detected |

What this says:

- **The music bed is the exception, not the rule.** Of six reels measured, one has a bed. Two December reels and the closest platform reel (Supabase) have none in the first 30 s.
- **The voice is consistent:** median −17 to −20 across all five, peaks around −12.
- **Pacing differs.** Three reels pause for 0.15 to 0.45 s about every 2.5 s (11 to 14 pauses in 30 s). The Blood reel has one pause of that length in 30 s; the voice barely stops.
- **Sound effects: none found, with a real limit on the method.** Two tests were run. First, short loud bursts standing alone in a pause: the only two found (open server, 10.5 s and 25.2 s) had their energy at the voice's pitch (about 130 Hz) and were short words. Second, bursts of sub-bass (23 to 70 Hz) and of energy above 8 kHz were matched against moments of large visual change: 2 to 4 of about 20 sub-bass bursts fell within 0.15 s of a visual change in each reel, which is what chance gives (10 to 20%). So nothing audible is locked to the cuts. A quiet effect mixed under continuous speech would not show up in either test, and the visual-match test was not run on the Blood reel.
