# Scene patterns

Fourteen visual patterns seen in the source reels, each with the version for agents, platforms and forward deployed work. Build a beat sheet by assigning one pattern to each phrase.

The hard part of this niche: software has no finger and no battery. The answer the source uses in its own software reels (open server, coding language) is to make software physical: a rack you can see into, a terminal that types, a number that climbs, a pile of refused requests growing on the floor.

| # | Pattern | Source example | Niche version |
|---|---|---|---|
| 1 | **Macro hero object** | Fingertip and pen tip over glass; charger plug; AirPod in an ear | A rack server with its lid lifting; a laptop running an agent in a terminal; a single API key card |
| 2 | **Exploded stack with labels** | Chip fab steps as floating layers; server split into NIC, CPU, RAM, disk | The agent stack pulled apart: model, harness, tools, sandbox, your files. An MCP server split into transport, tools, resources. |
| 3 | **Cross-section** | Battery anode, separator, cathode; touchscreen glass, wires, charge | A context window sliced open: system prompt, tool definitions, history, the new message, each a coloured band with its token count |
| 4 | **Real interface, live** | iOS keyboard typing; iMessage; nginx welcome page; `ufw status`; macOS battery settings; Claude Code and opencode terminals | A coding agent's terminal running a tool call; a JSON tool request printing; a trace view; a permissions prompt; a dashboard with a latency graph; a pull request diff |
| 5 | **What you see / what is there** | Keyboard drawn on top, enlarged touch zones in amber underneath | The chat bubbles on top, the full prompt document underneath, ten times longer |
| 6 | **Grid at scale** | Rows and columns of the touch panel with a value at every crossing | Every token as a cell; every tool call in a run as a tile, the eleven that mattered lit amber |
| 7 | **Live number** | Capacitance 100 dropping to 62; stopwatch to 74.0 s; 9,253 login attempts; $16.8 billion | Tokens used climbing; cost ticking in dollars; latency p95; tool calls made; percent of context full |
| 8 | **Side by side race** | Two laptops with progress bars, a crown on the winner | Two agents on the same task: one with 60 tools, one with 4. Two prompts. Cached and uncached. |
| 9 | **Colour-coded token** | "Core i7-13700H" with each part in its own colour, then explained | A model ID, an API request line, a cron string, a JWT, an MCP tool name: colour each part, then explain each |
| 10 | **Literal analogy** | Processor as a kitchen, cores as cooks, cache as the fridge | The harness as a kitchen pass: the model writes the ticket, the harness cooks, the plate comes back. Draw it once, then return to the real thing. |
| 11 | **Globe or map** | Server in Paris, attack arcs arriving from everywhere | Requests fanning out to regions; an agent calling five SaaS systems in one task |
| 12 | **Evidence card** | Patent figure; newspaper headline; engineer's photo with name and role; Intel spec page | The line in the docs; the spec section; a real changelog entry; a real error message from a log |
| 13 | **Pile-up** | Refused login slips heaping on the floor under the server | Rejected tool calls stacking up; retry attempts; tokens spilling over the edge of the context window |
| 14 | **App-native ending** | Share sheet sending the reel; profile card with Follow pressed; comment box with a scale | Same, with Zander's handle and avatar |

## Scale ladder for software

Use at least three rungs per reel, and move between them with a zoom, not a cut.

1. **Hand level:** a laptop or phone, a person's screen.
2. **Interface level:** the terminal, chat or dashboard, readable.
3. **Message level:** one request or response, as a card of JSON or text.
4. **Token level:** the cells, bytes, fields inside it.
5. **System level:** the boxes that message travels between, on a rack or a map.

## Making an abstract thing physical

- A **message** is a card that travels along a visible line and lands with a small bounce.
- A **limit** is a container that fills and overflows.
- **Time** is a stopwatch or a calendar strip.
- **Cost** is a meter that spins.
- A **permission** is a gate with a stamp: allowed in green, refused in red.
- **Memory** is a shelf, and forgetting is a card sliding off the end.
- **Many** is a grid that keeps zooming out.

## Beat sheet format

```
| t (s)     | words                         | stage                                              | moves on            | host   | sfx    |
| 0.0-2.6   | Your AI agent has never run   | Terminal, agent mid-task, command line appearing   | "run": cursor blinks| -      | typing |
| 2.6-3.6   | a single command.             | Counter "commands run by the model: 0" drops in    | "single": counter   | -      | thud   |
| 3.6-5.0   | So who did?                   | Push in on the line, it turns amber                | "who": push-in      | shrug  | whoosh |
```

Every row needs something in "moves on". A row with nothing moving is cut or merged.
