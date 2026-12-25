# Threats: Unequal shares of a dish

## In short
I found no threat in this design. The new numbers stay in the browser on the phone, the design adds no call, service or release step, and it checks the numbers both when they are typed and when the saved bill is read. I reviewed the design documents and the code map only: the app's code was not among my files, so what they say about today's code is not checked.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Number fields on the dish sheet | The person holding the phone | Numbers of shares and amounts of their own bill | None: only 1 to 20 is saved, and it is their own bill |
| Saved entry `bill-splitter.bill`, now with `shares`, read when the page opens | Code of the page's own address, or someone using this browser | The whole bill on this phone | None: no new way to write it, and `shares` is checked when read |
| A save from another tab, new or old page | The same person on the same phone | The same bill | None: no other person involved; the old page's limits are written down |
| Dish list with names and numbers | Whoever sees the screen | Names and numbers of shares | None: shown only on this phone, like the names today |

The design has no calls under "## API", and adds no upload, link, event or job.

## Threats
None

## Handled well
- Saved `shares` are checked when read (a plain object with whole numbers from 1 to 20), not only when typed. The limits on people and dishes stay, so the BigInt sums stay small.
- `who` alone decides who shares a dish. A number left behind for a removed person counts for nothing, and every tick starts at 1.
- Removing a person or using "Clear" also erases their numbers (P4, P5), and nothing is sent anywhere (P9).
- The CloudFront policy stays unchanged, with no inline styles. Keep names and numbers shown as ordinary text, as the app's framework does by default.
- Tests and examples use made-up people and amounts only (P10).
