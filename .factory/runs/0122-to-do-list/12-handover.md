# Handover: a to-do list on one web page

The app is finished in the code and replaces the earlier welcome page. **Nothing we have shows that it is on a web address yet.** Four set-up steps must be done before the first release (see "How to run it").

## For users
- Add a task with a title of up to 200 characters and, if you want, a due date.
- Mark it done, or not done again.
- Change its title or date, or cancel the change.
- Delete it. The page asks first, and a deleted task can't be brought back.
- Show All, Open or Done tasks, and see how many are open.
- A task that is not done is marked "⚠ Past due" from the day after its due date.
- Tasks are listed by due date, earliest first, then tasks without a date. Newer tasks come first among equals.
- It is made for a phone and a computer, and for use by keyboard only (not yet tried on real devices).
- Your tasks stay in the browser you use. Nothing is sent anywhere, and there is no sign-in.
- **There is no backup.** Clearing the browser's data or losing the device loses the tasks. Another browser or device has its own, separate list.
- You need an internet connection to open the page.

## How to show it
Start with an empty list, at the released address or on your computer (see below).

1. Open the page. You see "To-do list", "0 open" and "There are no tasks to show."
2. Under "New task", type `Pay rent` in "Title", pick yesterday in "Due date (optional)" and click "Add task". The task shows "⚠ Past due" and the count says "1 open".
3. Add `Buy stamps` without a date. It appears below, with "No due date".
4. Click the round button beside "Pay rent". It is crossed out, shows "Done" and loses the past-due mark.
5. Click "Done", then "Open", then "All". Each view shows its own tasks.
6. Click "Change" on "Buy stamps", type `Buy ten stamps` in "New title" and click "Save".
7. Click "Delete" on it, then "Delete task". Reload the page: "Pay rent" is still there, and the deleted task is not.

## How to run it
**On your computer** (Node 22):

```
cd frontend && npm ci && npm run dev
```

It prints a local address to open.

```
cd frontend && npm ci && npm test && npm run build
cd ../e2e && npm ci && npx playwright install chromium && npx playwright test
```

Each should end without errors. The last recorded test run of the app passed 89 of 89. We have no record of the second line (the check in a real browser, with accessibility) being run on the new page. We did not run any of these commands while writing this.

**New for whoever runs it:** no settings, jobs or server database. Each browser creates its own store, `todo-list` (version 1), the first time the page is opened. No release may delete it or change its version without a plan for the saved tasks.

**Before the first release** (not done; `infra/web.tf` still has the old settings):
1. In `infra/web.tf`, set `content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'"`.
2. In the same file, inside `aws_cloudfront_distribution.page`, add on separate lines `lifecycle {`, `prevent_destroy = true`, `}`.
3. Unless the AWS account already has a budget alert, add `aws_budgets_budget` "monthly" to `web.tf` (monthly cost budget, suggested limit 5 USD, email at 100 % of actual cost) and a `budget_email` variable to `variables.tf`. The full text is in the release plan.
4. In GitHub, Settings, Environments, for `staging` and `production`: deploy from `main` only, with a required reviewer (if your plan offers it).

If you want your own domain name, decide **before anyone uses the page**. Tasks do not move to a new address.

**Release**, following [`infra/README.md`](app/infra/README.md), with these additions:
- Keep the Terraform state bucket in `ap-south-1`.
- Add `budget_email = "..."` to `staging.tfvars` and `production.tfvars` **after** copying `example.tfvars`.
- For production, in the same folder: `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/production.tfstate"`, then `terraform apply -var-file=production.tfvars`. Never agree to copy the staging state. `apply` should show the outputs `address`, `release_role`, `bucket` and `distribution`.
- A first set-up that stops half-way has not been tried. Read what `apply` lists before answering yes again.
- After the staging release, `curl -sI STAGING-ADDRESS` should show `content-security-policy` with `connect-src 'none'`.
- Try staging on a computer, an iPhone and an Android phone before signing off UAT.

**Going back:** releasing the old welcome page's commit does not work, because it never passed staging and UAT. Revert the app change (`frontend/`) on `main`, keep the `infra/` changes, wait for the tests, then release that new commit to staging, sign off UAT and release to production. Never run `terraform destroy` to go back.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "Your saved tasks can't be read…" or "Your saved tasks can't be shown." | The browser blocks storage, or a saved task is damaged | Allow site data for the page and reload. Do not clear the data: that deletes the tasks |
| "Change refused: …" | The saved tasks can't be read | Reload. If it stays, have a developer look at the browser's data before anything is cleared |
| "The change was not saved: … storage is full or blocked." | No space, or storage not allowed | Free space or allow storage, then try again. What you typed stays in the form |
| "…this task was deleted in another tab." | Just that | Nothing to do |
| A form you were filling in to change a task disappears | The task was deleted in another tab | Nothing to do. The typed change is lost |
| "A title is needed." or "…The limit is 200." | Empty or too long title | Correct the title |
| "The due date is not complete. Fill it in or clear it." | A half-typed date | Finish or clear it |
| "Something went wrong on this page. Reload it to start again." | An unexpected fault | Reload. If it comes back after a release, go back |
| Tasks are missing | Another browser, device or address, a private window, or cleared data. Safari may also delete data after 7 days of Safari use without a visit (not checked) | Open the same browser and address. Deleted data can't be restored |
| Production release is refused | No UAT sign-off for that commit, or staging failed | Release to staging, sign off UAT, then release |
| Terraform asks for `budget_email` | The line is missing in the `.tfvars` file | Add it |

## What is not done
**Left out on purpose:** server, accounts, sharing, sync between devices, backup or export, use without internet, other languages, undo after deleting. Screen reader support is listed for later.

**Not yet checked, needs a person:**
- Real browsers and phones, including use by touch at 360 pixels and a 200-character title without spaces.
- That the keyboard's focus frame is visible and not covered by a message.
- Really full or blocked storage (the tests use a stand-in).
- With 1,000 tasks: each action within 1 second, and the list shown within 3 seconds.
- The new security policy against the built page, and no network request after loading.
- AWS and GitHub settings, and the release and go-back steps.

**Known:**
- A fast double click on "Delete" might reach "Delete task" if that button appears under the pointer (not tried).
- The Tailwind packages are still installed but unused.

**Found in documents and left as it was:**
- `infra/README.md` gives one `terraform init` line, for staging, though set-up is done twice. It does not mention `-reconfigure` or the production key.
- `infra/README.md` says the list of parts leaves out the operating system "inside the image". This app is a set of files, not an image.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Name is now "To-do list"; describes the app instead of a starting template; Tailwind no longer named; the note on when a server is needed now allows for tasks kept in the browser |
