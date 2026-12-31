# Topic bank

Thirty-seven starting points. Each hook is a draft: every claim and number goes through the research step before it is used, and any that does not hold is rewritten. `[n]` marks a number to be found or measured.

Rank by the test from the breakdowns: does the viewer own or touch the thing? Topics marked ★ start from something on the viewer's own screen.

## How agents work

1. ★ **The agent never runs anything.** "Your AI agent has never run a single command." The model writes a request; the harness runs it. (Hook type 7. Built: `studio/src/reels/agent-never-runs/`.)
2. ★ **The chat is one document.** "The chat you see is not what the model sees." Every turn, the whole conversation is sent again. (Type 2)
3. ★ **Why it forgets.** "Your agent read 40 files in ten seconds and forgot what you said a minute ago." Context window as a shelf, compaction as cards sliding off. (Type 1)
4. **More tools, worse agent.** "This agent has 60 tools. This one has 4. The one with 4 wins." Tool definitions eat context and split attention. (Type 3)
5. ★ **What a token is.** "The model has never seen a word." Text cut into pieces, pieces into numbers. (Type 7)
6. **How a tool call looks on the wire.** One request, colour-coded part by part. (Pattern 9)
7. ★ **Why the same prompt gives a different answer.** Sampling, drawn as a weighted wheel. (Type 1)
8. **What "thinking" is.** The model writes to itself before it writes to you. (Type 2)
9. **Sub-agents.** "The agent hired three more agents, and none of them know what the others did." (Type 5)
10. ★ **Prompt caching.** "The second time you send this prompt it costs [n] times less." A meter, two runs side by side. (Type 3)

## How platforms work

11. **MCP in 90 seconds.** "Every AI tool used to need its own plug." One socket, many plugs. (Type 6)
12. ★ **What happens when you press Enter.** One message followed from keyboard to data centre and back, with a stopwatch. (Type 5)
13. **Why streaming looks like typing.** The answer arrives a few tokens at a time. (Type 2)
14. ★ **Rate limits.** "You didn't hit a wall. You emptied a bucket." Token bucket drawn literally. (Type 7)
15. **Sandboxes.** "The agent deleted everything, and nothing happened." A box inside the machine. (Type 1)
16. **Permissions.** What "allow" really grants, as a gate with stamps. (Pattern: gate)
17. **Retrieval.** "It didn't remember your document. It looked it up [n] milliseconds ago." (Type 7)
18. **Evals.** "This prompt change made the demo better and the product worse." Grid of test cases flipping colour. (Type 3)
19. ★ **Where the money goes.** One agent task itemised like a receipt: input, output, cached. (Pattern 7)
20. **Webhooks and polling.** "Are we there yet?" against a doorbell. (Analogy, pattern 10)

## Forward deployed engineering

21. **What an FDE is.** "This engineer doesn't work at the company whose office they sit in." (Type 1)
22. **Demo and production.** "It worked in the demo. Then it met a real spreadsheet." A clean file beside a real one. (Type 3)
23. **The first week on site.** What gets mapped before any code: systems, owners, where the data really lives. (Pattern 2, exploded org and systems)
24. **The last mile.** "The model was done in a day. The login took three weeks." Timeline with the bars out of proportion. (Type 6)
25. **Why pilots stall.** The agent works; nobody owns the thing it writes to. (Type 4)
26. **Legacy systems.** "The most important system here has no API. It has a green screen." Agent driving an old terminal. (Type 1)
27. **Human in the loop.** Where the approval step goes and what it costs in seconds. (Pattern 7)
28. **Observability.** "The agent failed at step 14 of 31, and the trace shows you the exact sentence." (Pattern 4, trace view)
29. **One workflow, end to end.** A real kind of task (invoice, ticket, claim) followed through five systems on a map. (Pattern 11)
30. **Build or buy an agent.** A scale with two weights, comment prompt ending. (Ending: take a side)

## Everyday tech, for engineers (added 30 Dec 2026)

Zander's picks. These are the "the viewer owns or touches it" topics, which is where the source's biggest reels sit (1M to 18M views, against 580K to 1.4M for its software reels). Use them to pull in engineers; use the AI sections above to show what he does.

Each needs research before a hook is written. The "shot" column is the hero visual and how it is built, from `visual-techniques.md`. None needs Blender.

| # | Topic | Hero shot | Built with |
|---|---|---|---|
| 31 | ★ What happens when you send a text message (in progress: `studio/src/reels/text-message/`) | Phone, tower, switching centre, second phone as stations on one line; the message as a packet that changes form at each | 2D macro shots, plus a globe with an arc for long distance (three.js) |
| 32 | ★ What "the cloud" actually is | A phone's photo travelling down into an exploded rack: disks, replicas in three buildings | CSS 3D exploded stack; data centre exterior as a still with a slow push-in |
| 33 | ★ How electricity reaches your house | One continuous line from plant to socket with the voltage counter stepping down at each transformer | 2D elevation drawings on a perspective floor; counter |
| 34 | ★ How Bluetooth headphones work | Cutaway earbud; the 2.4 GHz band as 79 lanes with the signal hopping between them | 2D cutaway and lane chart. A turning 3D earbud is optional |
| 35 | How Starlink works | Globe with a shell of moving satellites, a dish tracking one, the hand-off to the next | three.js globe and instanced dots: the one topic here that needs real 3D |
| 36 | ★ What happens when you ask AI a question | The prompt cut into tokens, the next-token probability card, the answer appearing one token at a time | 2D. Shares scenes with reel 1 |
| 37 | How fibre optic cables carry the internet | Macro cross-section of one strand: core, cladding, light bouncing along it; then a sea-floor cable cutaway | 2D macro cross-section with glow, the same technique as the source's touchscreen reel |

## Service demos (added 30 Dec 2026)

Reels that show a deployed solution for a kind of business, for example an AI system that analyses a landscaping job site from photos and produces a plan or a 3D view.

- Show the real thing running. Record the actual tool's screen, or rebuild its real interface, on a white section. If the tool does not exist yet, build a working demo first; do not animate a capability that is not real.
- Real-world footage (a yard, a site) must be Zander's own, a client's with written permission and no identifying detail, or licensed stock. A generated still is fine for scenery, labelled "illustration".
- A 3D site model is a three.js shot: a ground plane from the photo, extruded beds, paths and trees, measured labels. Build it from the demo's real output, not by hand.
- Same rule as everywhere: no client names, data or screens without permission.

## Rules for this niche

- Never use a client's name, data, screens or numbers. Rebuild the situation with invented companies and plausible data.
- Prefer numbers Zander can measure himself on his own machine ("I ran it" hooks). They are checkable and nobody else has them.
- Claims about a named product get a link to that product's own documentation in `research.md`, read the same day.
- One reel, one mechanism. "How agents work" is five reels, not one.
