# Research: what happens when you tap to pay

Checked 30 Dec 2026. Script locked the same day (22 lines, 229 words, 77.0 s in Eric's voice). Sources are kept here, never on screen.

## The scenario

A phone wallet (the facts are Apple Pay's, from Apple's own security overview; other wallets work in a similar way) tapped on a store's card reader. The real card ends 4729 and the stand-in ends 8843; both are invented.

## Claims and sources

| Line | Claim | Source | Read how |
|---|---|---|---|
| 2, 20 | "Neither Apple nor your device sends your actual payment card number." | Apple, Apple Pay security and privacy overview: https://support.apple.com/en-us/101554 | Verbatim |
| 3, 17, 18 | At approval the funds are "'held' and deducted from the customer's credit limit ... but are not yet transferred to the merchant." | Wikipedia, Authorization hold: https://en.wikipedia.org/wiki/Authorization_hold | Verbatim |
| 5 | "you must double-click the side button"; "authenticate using Face ID, Touch ID, or your passcode." | Apple, same page | Verbatim |
| 5 | The dot projector "projects more than 30,000 infrared dots onto the user's face." | Wikipedia, Face ID: https://en.wikipedia.org/wiki/Face_ID | Verbatim |
| 6, 7 | The Device Account Number "can't be decrypted by Apple but is stored in the Secure Element" and "is never stored on Apple servers." | Apple, same page | Verbatim |
| 7 | The stand-in is specific to the device: the dynamic code is checked "to make sure that it's unique and tied to your device." | Apple, same page | Verbatim |
| 8 | "NFC operates at 13.56 MHz"; "NFC uses inductive coupling between two nearby loop antennas." 13.56 MHz is 13.56 million cycles a second. | Wikipedia, Near-field communication: https://en.wikipedia.org/wiki/Near-field_communication | Verbatim |
| 9 | Works "over a distance of 4 cm (1+1/2 in) or less." | Same Wikipedia page | Verbatim |
| 10, 11 | "the Secure Element provides your Device Account Number and a transaction-specific dynamic security code to the store's point of sale terminal"; "dynamic security codes that are unique to each transaction." | Apple, same page | Verbatim |
| 13 | The acquirer (the store's bank) "routes them through the card networks" to the issuing bank. | Stripe, Introduction to online payments: https://stripe.com/guides/introduction-to-online-payments | Verbatim |
| 14, 15 | "Before they approve the payment, your bank, card issuer, or payment network can verify your payment information by checking the dynamic security code." | Apple, same page | Verbatim |
| 19 | "it can take up to three days for funds to be deposited in the merchant's account." | Wikipedia, Authorization hold | Verbatim |

## Left vague on purpose

- **Who swaps the stand-in for the real number.** No page read names the party, so line 14 says "deep inside the banking system", not "the card network".
- **How fast approval is.** No sourced figure, so the script gives none.
- **"Checks your balance"** (line 15) is the plain-language version of the hold against the credit limit in the Authorization hold page.
- **"Steal them both, and you've got nothing"** (line 12) follows from the code being unique to each transaction and tied to the device; it is the script's wording, not a quoted claim.

## On-screen numbers

$4.50 (invented purchase), 30,000+, 13,560,000 per second, 1.5 in, $0.00, day 1 to 3, the last four digits 4729 and 8843 (invented).
