# Beat sheet: ask-ai

"A.I. has never read a single word you typed." One question, followed from the phone down to the electrons in one transistor and back up to the answer. 106.2 s, 3,185 frames, 17 scenes, every one a white-studio Blender shot with a few overlays.

The example question is "Why is the sky blue?" throughout. Its six tokens and their real ids: `Why` 10445, ` is` 374, ` the` 279, ` sky` 13180, ` blue` 6437, `?` 30. The answer on the phone: "Sunlight scatters off the air, and blue scatters far more than red." Its pieces: `Sun` `light` ` sc` `atters` ` off` ` the` ` air` `,` ` and` ` blue` ` sc` `atters` ` far` ` more` ` than` ` red` `.`

Colour: white world, dark ink text, ORANGE for anything carrying charge or currently active (the question's pulse, lit tokens, voltage, electrons, working switches). Blue only as a quiet second signal. Red only for the wrong answer.

Scale ladder (the reel's spine): phone > data hall > rack > GPU module > bare chip > field of transistors > one transistor > electrons, then back up through bits > adder > multiplier > chip > answer.

| # | Scene (shot) | Start frame | Frames | Lines | Builder |
|---|---|---|---|---|---|
| 1 | Hook (`hook`) | 0 | 384 | 1-3 | nano |
| 2 | Send (`send`) | 384 | 158 | 4 | mach |
| 3 | Tokens (`tokens`) | 542 | 156 | 5 | num |
| 4 | Vector (`vector`) | 698 | 190 | 6 | num |
| 5 | Weights (`weights`) | 888 | 127 | 7 | num |
| 6 | Multiply (`multiply`) | 1015 | 245 | 8 | num |
| 7 | Chip (`chip`) | 1260 | 197 | 9-10 | mach |
| 8 | Switch (`switch`) | 1457 | 269 | 11-12 | nano |
| 9 | Bits (`bits`) | 1726 | 103 | 13 | nano |
| 10 | Adder (`adder`) | 1829 | 173 | 14 | nano |
| 11 | Parallel (`parallel`) | 2002 | 151 | 15 | mach |
| 12 | Heat (`heat`) | 2153 | 189 | 16 | mach |
| 13 | Scores (`scores`) | 2342 | 152 | 17 | num |
| 14 | Pick (`pick`) | 2494 | 129 | 18 | num |
| 15 | Stream (`stream`) | 2623 | 139 | 19 | mach |
| 16 | Wrong (`wrong`) | 2762 | 180 | 20 | mach |
| 17 | Payoff (`payoff`) | 2942 | 243 | 21-22 | mach |

## 1. Hook (lines 1-3) - no host, full frame
"A.I. has never read a single word you typed. Deep down, there are no words. Just electrons, flowing through switches smaller than a virus. Let's follow one question all the way down."

- Frame 0: already moving. Macro on the phone's screen in the white studio, the question "Why is the sky blue?" in its bubble, the last letters still typing in, camera pushing in hard.
- "word": the camera goes through the glass. By "Deep down" we are falling past the board and into the chip.
- "no words": the last letters of the question break apart and are gone. Only structure.
- "electrons": orange electrons streaming along rows of fins.
- "switches": gates across the fins open and close, the streams start and stop.
- "virus": one frosted, spiky virus particle sits on the field, several switches wide, dwarfing them. Label VIRUS, label SWITCH.
- "Let's follow": hard cut back to the phone, whole, question on screen. "question": the bubble lights orange. "down": the camera starts to sink toward it.

## 2. Send (line 4) - host enters on "send"
"You hit send. Your question lands in a data center, on a rack of GPUs."

- "send": the send button is pressed, the bubble leaves the phone as an orange pulse.
- "lands": cut to a bright white data hall, long rows of white racks, the pulse running in along an overhead cable tray. Label DATA CENTER on "data".
- "rack": push in on one rack; "GPUs": a sled slides out, eight GPU modules in a row, status lights orange. Label GPU.

## 3. Tokens (line 5)
"First, it's chopped into pieces called tokens. And every piece becomes a number."

- Start: the question as one long ceramic bar with the sentence inlaid.
- "chopped": five cuts, the bar becomes six tiles that slide apart: `Why` ` is` ` the` ` sky` ` blue` `?`
- "tokens": label TOKENS.
- "number": the tiles flip one after another to their ids: 10445, 374, 279, 13180, 6437, 30.

## 4. Vector (line 6)
"Each number unlocks a list of sixteen thousand more. That list is what the piece means."

- One tile (13180, ` sky`) comes forward.
- "list": it unrolls into a long ribbon of small number cells running away into the distance.
- "sixteen": counter 0 to 16,384, label NUMBERS.
- "means": the ribbon settles; the word ` sky` shows again on the tile at its head.

## 5. Weights (line 7)
"The model is numbers too. Over four hundred billion of them."

- Pull back: the model is a huge stack of thin slabs, each a grid of number cells, receding out of sight (126 slabs).
- "four": counter racing to 405,000,000,000, label THE MODEL.

## 6. Multiply (line 8)
"To answer, it multiplies your numbers by its numbers. Hundreds of billions of times. For one piece of one word."

- The six ribbons enter the first slab.
- "multiplies": orange sparks where ribbon cells meet slab cells; the ribbons pass slab after slab, changing as they go.
- "Hundreds of billions": counter MULTIPLICATIONS racing to 405,000,000,000.
- "one piece": out the far end comes a single blank tile. "one word": it stays blank (the answer is not chosen yet).

## 7. Chip (lines 9-10)
"So what actually does the math? This. One chip. Eighty billion transistors."

- "math": the slab stack is gone; we are back at the rack sled.
- "This": one GPU module, hero. "One chip": its lid lifts and the bare die is there.
- "Eighty": the camera dives at the die; its surface resolves into an endless field of transistors. Counter to 80,000,000,000. "transistors": label TRANSISTORS.

## 8. Switch (lines 11-12)
"A transistor is just a switch. A tiny voltage opens the gate, and electrons flow. Flowing is a one. Blocked is a zero."

- One transistor fills the stage: fin, gate over it, source and drain. "switch": label SWITCH.
- "voltage": the gate lights orange. Label GATE.
- "flow": electrons stream along the fin from source to drain.
- "one": a big 1. "Blocked": the gate goes dark, the electrons stop at it. "zero": a big 0.

## 9. Bits (line 13)
"Every number in the model is a row of ones and zeros."

- Pull back to a row of sixteen switches, some flowing, some blocked, a 1 or 0 over each.

## 10. Adder (line 14)
"Wire a few dozen switches together, and they can add. Wire up thousands, and they multiply."

- "Wire": copper wires grow between a few dozen switches (28), forming one block.
- "add": two rows of bits go in, their sum comes out. Label ADD.
- "thousands": pull out, the block is one of a great many wired into a larger one. "multiply": label MULTIPLY.

## 11. Parallel (line 15)
"A GPU runs thousands of those at once. That's why A.I. lives on them."

- Keep pulling out: the die is covered in thousands of those blocks. "at once": they all fire together in waves.
- "lives": out to the module, then the rack full of them.

## 12. Heat (line 16)
"That's all this chip does. Trillions of times a second. And it burns seven hundred watts doing it."

- The chip working flat out. "Trillions": a per-second counter spinning too fast to read, label PER SECOND.
- "seven": power meter climbs to 700 W. The cold plate and coolant lines over the chip, heat coming off it.

## 13. Scores (line 17)
"Out the other end comes one thing. A score for every piece it could say next."

- The far end of the slab stack: a wide field of token tiles, a bar rising from each.
- "score": bars settle at different heights. Counter to 128,000, label SCORES. Front tiles readable: `Sun`, `The`, `Because`, `Blue`, `It`, `Light`. No percentages.

## 14. Pick (line 18)
"It picks one. Sends it to your screen. Then runs the whole thing again."

- "one": the tallest bar's tile (`Sun`) lights orange and lifts out.
- "screen": it flies off toward the phone.
- "again": the bars drop and rise again in a new pattern; the next tile (`light`) lifts.

## 15. Stream (line 19)
"That's why the answer types out piece by piece. It's being made while you watch."

- The phone. The answer bubble grows one piece at a time, each piece flashing orange as it lands: `Sun` `light` ` sc` `atters` ` off` ` the` ` air`...

## 16. Wrong (line 20)
"And why it can sound sure and still be wrong. It's not looking anything up. It's predicting."

- The phone, a new chat: "How many R's in strawberry?" The answer lands piece by piece: "There are 2."
- "wrong": the three r's of "strawberry" light up red, counted 1, 2, 3. A red cross on the answer.
- "predicting": label PREDICTING.

## 17. Payoff (lines 21-22)
"So A.I. never read your question. Electrons flipped switches, and words came out. Follow for the next one."

- Back on the opening phone and question, the full answer now under it.
- "Electrons": the glass turns clear for a moment and the orange traffic of the chip shows beneath the words. "words came out": the answer is whole.
- "Follow": a profile card with the host's face and a Follow button; the button is pressed.

## Host
Absent through the hook, which may use the whole frame. Enters on "send" (line 4) and stays to the end, so every later shot keeps the bottom 620 px calm. New pose every 2 to 5 seconds, each on a word.
