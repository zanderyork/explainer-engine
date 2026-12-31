# Research: "Your AI agent has never run a single command"

Checked 30 Dec 2026.

## Claims and sources

| Claim in the script | Source |
|---|---|
| The model never runs anything itself. It emits a structured request, the application's code runs the operation, and the result goes back into the conversation. | Claude API docs, "How tool use works": https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works |
| The request is a `tool_use` block; the answer is a `tool_result` block. | Same page |
| The model's turn ends with `stop_reason: "tool_use"` and the loop continues when the result is sent back. | Same page |
| The application sends the list of tools the model may ask for. | Same page |
| The application decides whether a request runs (permission prompts). | Follows from the loop above: only the application executes. Shown as a generic dialog, not any product's real one. |

The docs also describe tools that run on the provider's servers instead of in your code. The script covers the common case, tools the harness runs on your machine, and the footnote says the run is illustrative.

## On-screen numbers

All invented for the example and labelled by the footnote "Illustrative run": 41 and 42 tests passed, 1 failed, 37 round trips, the 12% and 100% bars. None is a benchmark.

## Words used

"Harness" is the common name for the application around the model. It is introduced on screen with a label the first time it is said.
