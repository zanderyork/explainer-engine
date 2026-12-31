# Beat sheet: what happens when you send a text

As built, 30 Dec 2026. 24 lines, 256 words, 86.6 s of voice (Eric, ElevenLabs), 87.9 s with the tail. Hook A from the draft was used; hook B ("The internet is not in the cloud...") is kept for a follow-up reel on undersea cables.

Every event is timed on a spoken word through `T.inLine(line, word)`. One scene file per row, in `scenes/`.

| Lines | Scene file | On stage | Built with |
|---|---|---|---|
| 1-3 | `Hook` | Phone in 3D, the blue bubble is sent and "Delivered" appears. The bubble lifts off, turns amber, bursts into radio rings, collapses into a streak of light, and races along a cable on the sea floor. Then the five-stop route draws: phone, Wi-Fi, light, ocean, London. No host until "whole". | 2D, CSS 3D phone |
| 4 | `GlobeIntro` | The Earth turns from North America to the Atlantic. Pins for you (New York) and Sam (London); an arc on "send"; "3,500 miles apart". | three.js globe |
| 5 | `Lock` | Macro of the bubble. The text scrambles, the bubble becomes the amber locked packet, and a key appears on Sam's phone: "only this key opens it". | 2D |
| 6-7 | `Room` | The address tag stamps on. Pull back to a living room at night; rings leave the phone for the router. Push into one wave; counter to 5,000,000,000 wiggles per second, "5 GHz". | 2D cutaway |
| 8-9 | `WallBox` | Router catches the packet, a cable hands it to the white box on the wall. Cutaway of the box: square electrical pulses in, laser light out into a fibre. | 2D elevation and cutaway |
| 10-11 | `Laser` | Extreme macro of a laser firing into a fibre in a fixed on/off pattern. Counter to 1,000,000,000+. Ones and zeros write themselves under the pulses. | 2D |
| 12-13 | `Fibre` | To-scale cross-sections: 125 µm fibre with its 9 µm core lit, beside a 75 µm hair; "8×". Then a side view with the beam zig-zagging and flashing at each bounce. | 2D macro |
| 14 | `Server` | White section. A rack scans the packet: address read (green), padlock "can't open" (red). | 2D on white |
| 15 | `Dive`, `Cable` | The globe again; the line now hugs the sea floor to London. Cut to a telescoped cable cutaway beside a garden hose: "same width". | three.js globe; 2D |
| 16-18 | `SeaFloor` | World map with about 22 simplified cable routes drawing themselves; counter to 930,000 miles. A satellite and a bar comparison: "less than 1%". Then the sea floor: light dims along the cable, a booster makes it bright; "60 miles". | 2D, world-atlas map |
| 19-20 | `Arrive` | Stopwatch locks at 0.030 s over a New York to London strip. Then the trip in reverse at Sam's end: wall box, router, rings, phone; the padlock opens and the phone buzzes. | 2D |
| 21-22 | `Payoff` | A house in cutaway: signal strong, weak, almost none across two walls; the phone drops to one red bar. Wipe to a glass fibre, then pull back to the whole ocean crossing. | 2D |
| 23-24 | `Delivered` | Back to the first phone. "Delivered" gets the box; the route glows around the phone. A share sheet opens, Sam is picked, Send is pressed, and the route runs again. | 2D |

## Shared pieces this reel added

- `src/components/Globe.tsx`: the 3D Earth with pins and arcs (also for Starlink, the cloud, and any route story).
- `parts.tsx`: `Packet` (the locked message, same in every scene), `Padlock`, `Tag`.
- `parts/chatPhone.tsx`, `parts/chatRoute.tsx`, `parts/homeRouter.tsx`, `parts/seaMap.tsx`, `parts/seaBackdrop.tsx`: phone and chat UI, route stops, router and radio rings, world map, deep-sea backdrop.
