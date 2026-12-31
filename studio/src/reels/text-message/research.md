# Research: what happens when you send a text

Checked 30 Dec 2026 against the pages below. Script locked the same day (24 lines, 256 words, 86.6 s in Eric's voice).

## The scenario, and what it leaves out

A blue-bubble message (iMessage; the same holds for WhatsApp and similar apps) sent over home Wi-Fi on a fibre connection, from New York to a friend in London. Not SMS, which takes the cell network.

Simplifications, each shown as a footnote in its scene:

- Not every home has fibre to the wall. Cable and DSL lines join fibre down the street.
- The message goes through the messaging service's servers. Where they sit on the route is not public, so the script says "along the way".
- "Thirty milliseconds" is the light's travel time in glass over the straight-line distance. Real cable routes are longer and equipment adds delay.
- A short message fits in one packet, so the script says "stamps on an address", not "chops it into packets".

## Claims and sources

| Line | Claim | Source | Read how |
|---|---|---|---|
| 5 | "The user's outgoing message is individually encrypted for each of the receiver's devices." | Apple Platform Security, How iMessage sends and receives messages securely: https://support.apple.com/guide/security/sec70e68c949/web | Verbatim |
| 14 | A server routes it but the contents stay encrypted: messages "are then dispatched to the APNs for delivery"; "Metadata, such as the timestamp and APNs routing information, isn't encrypted." | Same Apple page | Verbatim. The page does not itself say "Apple cannot read it"; that follows from the per-device encryption in line 5. |
| 7 | Wi-Fi is radio at 2.4, 5 and 6 GHz. 5 GHz is five billion cycles a second by definition. | Netgear: https://www.netgear.com/hub/wifi/routers/difference-2-4-ghz-5-ghz-and-6-ghz/ ; Intel: https://www.intel.com/content/www/us/en/products/docs/wireless/2-4-vs-5ghz.html | Search summary |
| 8, 9 | A box at the home (the optical network terminal) converts between light on the fibre and electrical signals for the router. | T-Mobile: https://www.t-mobile.com/home-internet/the-signal/internet-devices/what-is-an-ont ; Google Fiber: https://support.google.com/fiber/answer/2480940 | Search summary |
| 10 | Home fibre (GPON) runs at "2.4 Gbit/s down, 1.2 Gbit/s up" with "Non-return-to-zero line coding", that is, light on for a 1 and off for a 0. From the home, 1.2 billion bits a second: "over a billion". | Wikipedia, G.984: https://en.wikipedia.org/wiki/G.984 | Verbatim |
| 12 | "A typical single-mode optical fiber has a core diameter between 8 and 10.5 μm and a cladding diameter of 125 μm." | Wikipedia, Single-mode optical fiber: https://en.wikipedia.org/wiki/Single-mode_optical_fiber | Verbatim |
| 12 | Human hair: "ranging anywhere from 17 μm to 181 μm", nominal 75. 75 / 9 = 8.3: "eight times thinner". | Wikipedia, Hair's breadth: https://en.wikipedia.org/wiki/Hair%27s_breadth | Verbatim |
| 13 | "Light is kept in the core by the phenomenon of total internal reflection." | Wikipedia, Optical fiber: https://en.wikipedia.org/wiki/Optical_fiber | Verbatim |
| 15 | "For most of its journey across the ocean, a cable is typically as wide as a garden hose." | TeleGeography submarine cable FAQ: https://www2.telegeography.com/submarine-cable-faqs-frequently-asked-questions | Verbatim |
| 16 | "As of early 2026 ... over 1.5 million kilometers of submarine cables in service globally." 1.5 million km is 932,000 miles: "almost a million miles". | TeleGeography FAQ | Verbatim |
| 17 | Satellites account for "just 0.37% of all U.S. international capacity" (FCC figure). On screen the footnote says exactly that; the voice says "less than one percent". | TeleGeography FAQ | Verbatim |
| 18 | "long-haul fiber connections with repeater distances of 70–150 kilometers (43–93 mi)". "Every sixty miles or so" is inside the range. | Wikipedia, Optical fiber | Verbatim |
| 19 | Great-circle London to New York "is only 5,600 km (3,500 mi)". Light in fibre travels at about 200,000 km/s (refractive index about 1.45). 5,600 / 200,000 = 28 ms. | Distance: Wikipedia, Submarine communications cable: https://en.wikipedia.org/wiki/Submarine_communications_cable (verbatim). Speed: Wikipedia, Optical fiber | Speed read through a summary of the page, twice; it also follows from the refractive index. |
| 21 | Higher-frequency Wi-Fi is weakened by walls and floors. | Netgear and D-Link pages on Wi-Fi bands (see line 7) | Search summary |

## Dropped

The earlier draft said one ship's anchor can slow down a whole country. The best-known case (Egypt, January 2008, 70% disruption) has a disputed cause on its own Wikipedia page, so the line was cut and replaced by the satellite fact.

## On-screen numbers

5,000,000,000 per second and "5 GHz" (Wi-Fi); 1,000,000,000+ per second (laser); 9 and 75 micrometres, "8×"; 930,000 miles and 1.5 million km; "less than 1%" with the 0.37% footnote; 60 miles; 0.030 s. Animations that are slowed down or simplified say so on screen.
