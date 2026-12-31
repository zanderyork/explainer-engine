# Research: what actually happens when you ask AI a question

Checked 31 Dec 2026. Script locked the same day (22 lines, 282 words, 104.9 s in Eric's voice). Sources are kept here, never on screen.

One model and one chip carry every number, so the reel is consistent: Meta's open model Llama 3.1 405B (its paper states its size and how it was trained) and the NVIDIA H100, the chip that paper says it was trained on. Neither is named in the voice or on screen.

## Claims and sources

| Line | Claim | Source | Read how |
|---|---|---|---|
| 1, 21 | A model never sees words: text is split into tokens and each token is a number | OpenAI, "What are tokens and how to count them?": https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them ; OpenAI tokenizer: https://platform.openai.com/tokenizer | Search summary; tool used directly |
| 5 | "Why is the sky blue?" is 6 tokens with ids 10445, 374, 279, 13180, 6437, 30 ("Why", " is", " the", " sky", " blue", "?") | OpenAI tokenizer, "GPT-4 & GPT-3.5" tab (the tiktoken vocabulary Llama 3 builds on) | Typed in and read off the page, 31 Dec 2026 |
| 19 | "Sunlight scatters off the air" is 7 tokens: "Sun", "light", " sc", "atters", " off", " the", " air" (31192, 4238, 1156, 10385, 1022, 279, 3805) | Same tool | Typed in and read off the page |
| 5 | Llama 3: "We use a vocabulary with 128K tokens", combining "100K tokens from the tiktoken tokenizer with 28K additional tokens" | The Llama 3 Herd of Models, section 3.2: https://arxiv.org/abs/2407.21783 | Verbatim |
| 6 | Each token becomes a list of 16,384 numbers: "a token representation dimension of 16,384" | Same paper, section 3.2 and table 3 | Verbatim |
| 7 | "Our largest model is a dense Transformer with 405B parameters"; 126 layers | Same paper, abstract and table 3 | Verbatim |
| 8 | Producing one token costs about 2 operations per parameter (one multiply, one add): forward pass about 2N | Kaplan et al., Scaling Laws for Neural Language Models, eq. 2.2: https://arxiv.org/abs/2001.08361 | Search summary of the paper |
| 4, 16 | Llama 3 405B "is trained on up to 16K H100 GPUs, each running at 700W TDP with 80GB HBM3" | Llama 3 paper, section 3.3.1 | Verbatim |
| 10 | The H100 has 80 billion transistors, on TSMC's 4N process | Tom's Hardware, 22 Mar 2022: https://www.tomshardware.com/news/nvidia-hopper-h100-gpu-revealed-gtc-2022 | Search summary |
| 2 | Transistors on that class of process: gate length 8 to 10 nm, fins 5 to 15 nm wide; viruses are roughly 20 to 300 nm | WikiChip, N5: https://en.wikichip.org/wiki/N5 ; IEEE Technology Navigator, FinFETs: https://technav.ieee.org/topic/finfets/ | Search summary |
| 11, 12 | A FinFET is a switch: a voltage on the gate lets current flow along the fin from source to drain | Wikipedia, Fin field-effect transistor: https://en.wikipedia.org/wiki/FinFET | Standard device physics |
| 14 | A standard static CMOS full adder uses 28 transistors. A 16 by 16 array multiplier needs 256 AND gates and about 240 full adders, so several thousand transistors (own arithmetic) | "Standard CMOS adders utilize 28 transistors": https://www.academia.edu/42881152/Performance_Analysis_of_Various_Full_Adders | Search summary, plus arithmetic |
| 16 | H100 SXM: 1,979 teraFLOPS (FP16 tensor core, with sparsity; half without). So "trillions of times a second" is an understatement | NVIDIA H100 product page: https://www.nvidia.com/en-us/data-center/h100/ | Search summary |
| 17 | The model outputs a score for every token in its vocabulary (128,000), and one is sampled | Llama 3 paper (vocabulary); Mistral, sampling and temperature: https://docs.mistral.ai/cookbooks/concept-deep-dive-sampling-temperature | Search summary |
| 17, 20 | "Llama 3 is a Transformer language model trained to predict the next token of a textual sequence." | Llama 3 paper, figure 1 caption | Verbatim |
| 20 | Asked how many times "r" appears in "strawberry", GPT-4o and Claude answered twice (it is three) | TechCrunch, 27 Aug 2024: https://techcrunch.com/2024/08/27/why-ai-cant-spell-strawberry/ | Search summary |

## Simplified on purpose

- **"Never read a word"** (lines 1, 21): the model receives token numbers, not letters. That is the literal claim.
- **"That list is what the piece means"** (line 6): the embedding is the model's learned representation of the token. "Means" is the plain-language version.
- **"Flowing is a one, blocked is a zero"** (line 12): logic levels are voltages on wires set by which switches conduct. One switch on or off is the honest small picture.
- **"It picks one"** (line 18): sampling by score, with some randomness. Bar heights on screen are illustrative and carry no numbers.
- **"It's not looking anything up"** (line 20): true of the model itself. Products can add search on top; the reel is about the model.
- **Planning ahead**: Anthropic found a model choosing a rhyme word before writing the line ("Tracing the thoughts of a large language model", https://www.anthropic.com/research/tracing-thoughts-language-model). So the script never says the model "doesn't know how its sentence ends". It only says the output is produced one piece at a time, which is how the paper above describes it too.
- A 405-billion-parameter model does not fit on one H100 (80 GB); it runs across several. Line 4 says "a rack of GPUs" for that reason; line 10 then looks at one chip.
- The example answer on the phone ("Sunlight scatters off the air, and blue scatters far more than red.") is ours, written to be correct (Rayleigh scattering), not a recorded model output.

## On-screen numbers

Token ids 10445, 374, 279, 13180, 6437, 30. 16,384 (list length). 405,000,000,000 (model numbers, and multiplications per piece as "hundreds of billions"). 126 layers is not shown. 80,000,000,000 transistors. 1 and 0. 28 (switches in an adder) is not shown; "a few dozen" is spoken. 700 W. 128,000 scores. Nothing else.
