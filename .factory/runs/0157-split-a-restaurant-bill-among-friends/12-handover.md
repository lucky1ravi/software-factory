# Handover: Bill Splitter, to split a restaurant bill among friends

## For users
Open the page on your phone and enter the bill. It shows what each friend pays, in rupees.

- **Friends:** add up to 20, each with a different name (up to 30 characters; capitals don't make a name different). You can rename or remove them.
- **Dishes:** add up to 100, each with a name, a price from ₹0.01 to ₹1,00,000 and the friends who shared it. You can change or remove them. A dish is split equally among those you tick.
- **Tax and tip:** enter each as a percent from 0 to 100. Both are worked out on the food total, and each friend pays them in proportion to their food.
- **Exact shares:** the shares always add up to the total, to the paisa.
- **A dish nobody is ticked for:** no shares are shown until you tick someone or remove the dish.
- **Your bill stays on your phone** until you tap "Clear" and confirm. "Clear" can't be undone. There is one bill at a time, and nothing you type is sent anywhere.
- **Without internet:** you need it to open the page. Once open, the page keeps working.
- Removing a friend or a dish happens at once, without a question.

## How to show it
1. Open the page. You see "Bill Splitter" and "Add people and dishes to see what each one pays."
2. Under "Friend's name" type **Asha** and tap "Add person". Do the same for **Ravi**.
3. Tap "Add dish". Enter **Dosa**, price **200**, tap Asha, then "Save dish".
4. Tap "Add dish". Enter **Paneer**, price **300**, tap Asha and Ravi, then "Save dish".
5. Set Tax to **5** and Tip to **10**. "Who pays what" shows Asha **₹402.50** and Ravi **₹172.50**, with Food ₹500.00, Tax ₹25.00, Tip ₹50.00 and Total ₹575.00.
6. Reload the page. The whole bill is still there.
7. Tap "Clear", then "Yes, clear the bill". The page is empty and says "The bill is cleared."

## How to run it
There is no server, database, scheduled job or new setting. The page keeps one entry, `bill-splitter.bill`, in the browser's local storage on each phone.

| To | Command (Node 22) | What you should see |
| --- | --- | --- |
| Run it on your computer | `cd frontend && npm ci && npm run dev` | An address to open, showing "Bill Splitter" |
| Test and build | `cd frontend && npm ci && npm test && npm run build` | All tests pass (99 of 99 in the last recorded run) and the build ends without errors |
| Browser and accessibility check (after the build) | `cd e2e && npm ci && npx playwright install chromium && npx playwright test` | All tests pass. We have no record of a run of this check on this version |

Releasing is by hand, as `infra/README.md` describes: release to `staging`, sign off (UAT), then release the same commit to `production`. The address of the page is the `address` output of Terraform.

**The browser rule that blocks sending** was made stricter in `infra/web.tf`. It takes effect only after `terraform apply` for each environment. Read the list before you answer yes, and answer no if it would destroy or replace anything. The release plan lists the other steps to take before going live: protect `main`, limit both GitHub environments to `main`, set up a budget alert, check the release roles, and try the page on real phones.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "This browser can't save the bill, so it will not be kept after you close the page." | The browser refuses to store data, or storage is full | Keep the page open until you are done, or use a normal window in another browser |
| "The saved bill could not be read. This is a new, empty bill." | The saved data is damaged | Enter the bill again. The next change replaces the damaged data |
| "The bill had changed in another tab, so your last change was not made." | The page is open in two tabs | Check the bill shown, make the change again, and close the other tab |
| "The bill was cleared in another tab, so your last change was not made." | "Clear" was used in another tab | Start a new bill |
| "The saved bill could not be erased. It may come back when you open the page again." | The browser refused to erase or to read its storage | Delete this site's data in the browser's settings |
| "Nobody is ticked for …" | A dish has no one ticked, for example after removing a friend | Tick someone for that dish, or remove it |
| A saved bill is gone | Private window, site data deleted, or the browser deleted it itself (Safari may after about 7 days without a visit; not tested) | It can't be brought back |
| The page doesn't open | No internet, or the distribution is disabled | Check the connection, then CloudFront. A saved bill stays on the phone |
| "Something went wrong on this page. Reload it to start again." | A fault in the page | Reload. If it comes back, note what was entered and report it |

## What is not done
**Left out on purpose:** discounts, service charges and other charges; more than one bill or a history; getting a cleared bill back; opening without internet; other languages; accounts and a server.

**Not checked yet:**
- The layout on real phones (360 px wide, Chrome and Safari), with 20 long names and large amounts.
- Flight mode on a real phone, and that closing the page while still in the tax or tip field keeps the value.
- In a real browser, that nothing is sent and that the strict browser rule causes no errors.
- The speed targets of the design (opens in under 3 seconds on 4G, new shares in under 100 ms) have no test.

**Known to be missing or imperfect:**
- `frontend/vite.config.ts` does not send the strict browser rule in the local preview, so the browser check does not test the page under it. The release plan gives the line to add.
- The browser check runs in Chromium only, not in Safari's engine.
- A refused tax or tip entry and its message stay on screen after other changes. The message states the percent in use.
- If the browser refuses to read its storage, "Clear" says the saved bill could not be erased, even if none was saved.
- A price typed with a comma, such as 1,000, is refused.
- Two tabs that save within the same few milliseconds are not handled.

**Old points in documents, left as they are:**
- `infra/README.md` says the parts list "doesn't list the operating system inside the image". This product has no image.
- `infra/README.md` does not mention `terraform init -reconfigure`, which is needed when you switch from one environment to the other in the same folder.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | The opening now says what the page does. The advice on when a server is needed now fits a page that keeps the bill in the browser |
| `infra/README.md` | Nothing |
