# Design: Bill Splitter

## In short
We build one web page that runs completely in the browser of the phone. There is no server program and no database: the bill is saved only in the browser's own storage. The page's files are in S3 behind CloudFront in our AWS account, at about US$ 0.03 a month. What goes wrong most easily is a second tab that brings back a cleared bill, so each change first checks what is saved. One limit remains that we can't remove: a browser can delete saved data by itself, for example Safari after about 7 days of use without a visit to this page.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Page | React with TypeScript, Vite and Tailwind | Our standard |
| Saved bill | The browser's local storage | Built into every browser; the bill must stay on the phone (REQ-13, REQ-15) |
| Hosting | Amazon S3 behind CloudFront | Our standard for front ends |
| Set up and delivery | Terraform and GitHub Actions | Our standard |
| Tests | Playwright, in Chromium and WebKit | Our standard; the sums are tested through the page or as plain functions with the same tool |
| Back end, database, logins, logs | None | REQ-15 and "Out of scope" rule out a server |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Page | Doesn't exist | Shows the one page and its two sheets (dish, clear), as in the approved prototype without its "Sample data" bar. Checks what is typed and shows the messages |
| Sums | Doesn't exist | Plain functions without screen or storage: turn text into paise, work out totals and shares, write amounts in rupees |
| Bill store | Doesn't exist | The only part that touches local storage. Opens, saves and clears the bill, and notices another tab's changes (adr/1-keep-the-bill-in-local-storage.md) |
| Hosting | Doesn't exist | A private S3 bucket that only its own CloudFront distribution can read. Test and production each have their own bucket, distribution and delivery role |
| Delivery and set-up | Doesn't exist | GitHub Actions uploads the page with a delivery role, and runs Terraform with a separate Terraform role. Test and production each have their own pair of roles |

Rules for delivery and set-up. Whoever can change the published page could read the saved bills of everyone who opens it, so:

1. **No stored AWS keys.** GitHub Actions gets into AWS only with short-lived OIDC logins: GitHub vouches for the run, and AWS gives it access that ends by itself, after at most 1 hour. There is no AWS key in the repository, in GitHub's secrets or in the workflow files.
2. **Only the protected `main` branch.** All four roles accept only runs of this repository's `main` branch. The trust rule of each role compares the audience (`sts.amazonaws.com`) and the whole subject (this repository and `refs/heads/main`) exactly, without a wildcard. Other branches, tags, pull requests and other repositories are refused. Don't set a GitHub `environment` on these jobs: it replaces the branch in the subject, and AWS could no longer check it.
3. **What "protected" means.** A change reaches `main` only through a pull request that another person approved and whose tests passed. Nobody can push to it directly, force a push or skip these rules, administrators included.
4. **When they run.** The workflows with AWS access start only on a push to `main`, and never run code from an open pull request. Only the jobs that deliver or run Terraform may ask for an OIDC login; the jobs that build and test may not. Pull requests are built and tested without AWS.
5. **The delivery role does two things:** list and upload files in its own bucket, and clear the cache of its own distribution. It can't delete files, change settings or rights, or reach the other environment.
6. **The Terraform role** can change only its own environment's bucket, distribution with its browser policy, delivery role and Terraform state. The test role can't reach anything of production. Neither can change its own rights or trust rule, or the GitHub login set-up in AWS.
7. **First set-up.** The AWS administrator creates the GitHub login set-up and the two Terraform roles once, with their own login. The repository's administrator protects `main` before the production roles exist.

## Main flow
```mermaid
sequenceDiagram
  Bill keeper->>Page: Add, change or remove something
  Page->>Bill store: May I change the bill?
  Bill store->>Local storage: Read the saved text
  alt Another tab saved or cleared the bill
    Bill store-->>Page: The saved or empty bill
    Page-->>Bill keeper: That bill, and "your last change was not made"
  else Entry is refused
    Page-->>Bill keeper: Why; the bill stays as it was
  else Entry is accepted
    Bill store->>Local storage: Save the whole bill
    Page->>Sums: Work out the shares
    Page-->>Bill keeper: New bill and shares
  end
```

Rules of the bill store. A tab remembers `seen`: the exact text that it last read from or wrote to storage, or "nothing".

1. **Opening:** read the text once and remember it as `seen`. Nothing there: an empty bill. Text that isn't valid by the rules in `05-data-model.md`: an empty bill and the "could not be read" message. The bad text stays until the next accepted change or "Clear" replaces it.
2. **Every change:** in one go, without waiting for anything in between:
   1. Read the text again. If it differs from `seen`, take over what is there, remember it as `seen`, drop the attempted change and write nothing. If nothing is there now, say "cleared in another tab"; otherwise say "changed in another tab". If the text there isn't valid, handle it as when opening.
   2. Check the entry. If it's refused, say why and stop.
   3. Save the whole bill as one text and remember that as `seen`.
3. **Clear,** after the confirmation: do check 2.1, then remove the entry from storage, set `seen` to "nothing" and show the empty bill. Cancel does nothing. If the bill was behind, the clear is the dropped change; the person sees the newer bill and can clear again.
4. **Saving refused:** keep the change on the screen, leave `seen` as it was and show the "will not be kept" message. Try again with each later change, and take the message away when a save works.
5. **Reading refused:** work only in memory, show the same message, and don't write without having read.
6. **Removing refused during Clear:** empty the screen and say that the saved bill could not be erased. Never say "The bill is cleared" then.

## API
None

## Easy to get wrong
- **Don't update a tab by itself when another tab saves.** No `storage` event and no new reading when the tab comes back into view. REQ-13.d and REQ-14.c expect the older tab to notice at the next change, drop it and say so.
- **Check for another tab before checking the entry.** Otherwise an old tab says "Ravi is already on the bill" about a bill that was cleared. The refusals at 20 people and 100 dishes, also on tapping "Add dish", go through the same check first.
- **After a takeover, build the whole page anew,** for example with a new React key. Open sheets, half-typed text and a tap in progress must not act on the new bill, where the same number can belong to another person.
- **Never calculate shares with decimals.** Amounts are whole paise and percentages are whole hundredths. Turn typed text into them digit by digit, not by multiplying a decimal number.
- **Exact shares:** use BigInt. With U = 232792560, which 1 to 20 all divide, a person's food is the sum of price × (U ÷ people ticked). Their share is food × grand total ÷ (U × food total), rounded down. Keep the remainder of each division. Leftover paise go one each to the largest remainders, ties to the earlier person in the list.
- **Round tax and tip separately,** each as (food total × hundredths + 5000) ÷ 10000, rounded down. Only then add up the grand total.
- **Tax and tip while typing:** the result follows a valid entry, but the entry is accepted or refused only when the person leaves the field or presses Enter. Typing 101 passes through 10, and the tax must still stay 5. In React, `onChange` fires on every key, so use leaving the field for this. Leaving without a change saves nothing.
- **Closing the page while still in the tax or tip field:** handle `visibilitychange` to hidden and `pagehide` as leaving the field. Otherwise the shown percent is lost.
- **Two quick taps on "Remove":** the next row moves under the finger, and there is no way back. Ignore every "Remove" tap in the 300 ms after a removal. Tests that remove two things must wait that long.
- **Nothing may load after opening.** Build one script file and one style file, with the icons inside. No parts loaded on demand, web fonts, analytics or error reporting (REQ-15, REQ-16).
- **Let the browser block sending.** CloudFront sends the policy `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'`. It also sends every visitor to HTTPS. Both are on by default in test and production, and Playwright tests the built page with the same policy. Nothing from the bill goes into the web address.
- **Delivery:** upload the script and style files, which have a new name for each version, before `index.html`. Browsers ask for `index.html` anew each time. Keep the previous version's files, so that a page that is loading doesn't break.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Open the page | Usable in under 3 seconds on a normal 4G phone | Playwright in Chromium with a slowed connection |
| Any change | New shares in under 100 ms with 20 people and 100 dishes | Playwright, measured in the page |
| May be down | At most 4 hours a month for opening; an open page isn't affected | Look at the CloudFront status after a report; there is no alarm, because no requirement asks for one |
| Data that may be lost | No change that the page saved, as long as the browser keeps its data. There is no backup | Close and reopen after each kind of change |
| Shares | Add up to the total in every case | Test at least 10,000 made-up bills, including the largest one |
| Who can change production | No run from outside the protected `main` branch gets a production role: 0 of 4 test attempts succeed | Test before going live: a workflow on another branch and one from a pull request each ask for both production roles, which makes 4 attempts, and AWS must refuse every one. Then test the production delivery role from `main`: AWS must also refuse it when it writes to the test bucket or clears the test distribution's cache |

## What I assumed
- It's a test app: about 1,000 openings a month, and anyone who knows the address may open the page. It contains no data.
- The normal CloudFront address is enough, so there is no domain of our own. A bill belongs to one web address: if the address changes later, bills saved under the old one don't move along.
- An AWS account, a GitHub repository and a place for the Terraform state exist already. Our GitHub plan can protect `main`, and a second person can approve changes. Without both, production doesn't go live.
- One person uses the two tabs, one after the other. Two tabs that save in the same few milliseconds aren't handled.
- "Characters" are counted as Unicode code points. Names are compared after removing spaces at the ends and ignoring capitals.
- A price with commas, such as 1,000, is refused with the message, as in the prototype.
- "On the phone until it is cleared" ends where the browser deletes data itself: a private window that closes, website data that the person deletes, full storage, or Safari's limit of about 7 days of use without a visit to the page. The Safari limit is from my own knowledge and wasn't tested here. A copy on a server would help, but REQ-15 forbids it.

## Not needed now
- A back end or a database: every requirement works in the browser.
- Opening without internet (service worker): it's out of scope. If the page is reloaded without internet it doesn't open, but the saved bill is still there afterwards.
- A library for storage, state, forms or decimal numbers: the browser and React are enough.
- Access logs: no requirement needs them, and they would keep visitors' addresses.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | Page checks length, same name and the limit of 20; the bill store saves the person at the end of the list |
| REQ-2 | Only the name changes. Dishes refer to the person's number, so ticks and order stay; a refused name changes nothing |
| REQ-3 | One change removes the person and their ticks, and is saved as one text; a dish without ticks stays |
| REQ-4 | Dish sheet checks name, price, ticks and the limit of 100, and adds the dish only when all are right |
| REQ-5 | The same sheet and checks; the saved dish is replaced only after they pass |
| REQ-6 | The dish is removed at once; without a dish, the result asks for one instead of showing shares |
| REQ-7 | Tax field, accepted on leaving; empty counts as 0, and a refused entry leaves the earlier percent |
| REQ-8 | Tip field with the same rules as tax |
| REQ-9 | Sums: exact parts of each dish, then tax and tip in proportion to food; a person without a dish pays ₹0.00 |
| REQ-10 | Sums: round down, then give leftover paise to the largest remainders, ties by list order |
| REQ-11 | Result is worked out from the bill after each change and shown with Indian digit grouping; an empty bill shows what to add |
| REQ-12 | Before any shares, the page looks for dishes without ticks. If there are any, it names each one and shows no shares |
| REQ-13 | Bill store rules 1, 2, 4 and 5: save at once, reopen, refused or unreadable storage, and changes in another tab |
| REQ-14 | Bill store rules 2, 3 and 6: confirm, erase the entry, and never write an old bill back |
| REQ-15 | No server program, no calls in the page, and a browser policy that blocks sending. Playwright watches all requests while a bill is entered, cleared and reopened |
| REQ-16 | Everything is loaded at opening and all work is in the browser; Playwright switches the connection off and on |
| REQ-17 | The prototype's one-column layout from 360 px, with 44 px controls, 16 px text in fields and long names that wrap. Tested in Chromium and WebKit, and once by hand on a real iPhone and Android phone |
| REQ-18 | Fixed heading and page title "Bill Splitter" |
