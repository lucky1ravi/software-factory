# Release: a to-do list in the browser replaces the welcome placeholder

## In short
This is the first version of the to-do list: add, change, mark, delete, filter and past-due marks, with tasks kept only in the browser. The risk is low for data, as there is none yet as far as the files show, but real browsers, phones and the new security policy have not been tried. You can go back by reverting the app change on `main` (the `infra/` changes stay) and releasing that new commit through staging, UAT and production, which leaves saved tasks in the browser but out of sight.

## What people notice
- The person who uses the list: a new page named "To-do list" at a CloudFront address. Each browser and each address has its own list. There is no backup, clearing the browser's data deletes the tasks, and an internet connection is needed to open the page. Safari may delete them after 7 days of Safari use without visiting the page (from the design, not checked).
- The AWS account manager: may get a budget email if the monthly cost passes the limit (5 US$ suggested; expected cost about 0.01 US$).
- Anyone else: nothing.

## Before
The design says nothing is running on AWS yet. AWS and GitHub were not checked. If a page is already released and in use, keep its address and do not create a second distribution.

- [ ] **Not done.** Developer: in `infra/web.tf` (line 53), replace the policy line with `content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'"`
- [ ] **Not done.** Developer: in `infra/web.tf`, inside `resource "aws_cloudfront_distribution" "page"`, add this, so that Terraform can't delete the address:
      ```hcl
      lifecycle {
        prevent_destroy = true
      }
      ```
- [ ] **Not done.** Developer, unless the AWS account already has a budget alert: add to `infra/web.tf`
      ```hcl
      resource "aws_budgets_budget" "monthly" {
        name         = "${local.name}-monthly"
        budget_type  = "COST"
        limit_amount = "5"
        limit_unit   = "USD"
        time_unit    = "MONTHLY"
        notification {
          comparison_operator        = "GREATER_THAN"
          threshold                  = 100
          threshold_type             = "PERCENTAGE"
          notification_type          = "ACTUAL"
          subscriber_email_addresses = [var.budget_email]
        }
      }
      ```
      and to `infra/variables.tf`
      ```hcl
      variable "budget_email" {
        type = string
      }
      ```
      Put `budget_email = "..."` (the account manager's address) in `staging.tfvars` and `production.tfvars`.
- [ ] **Not done.** Repository owner: GitHub, Settings, Environments, `staging` and `production`: allow deployments from `main` only and set a required reviewer (if your GitHub plan offers it; if not, decide whether to release without one). AWS trusts the environment name.
- [ ] Person who will use the list: if you want your own domain name instead of the CloudFront address, say so before the first use. Moving later leaves the tasks behind.
- [ ] Releaser: write down the full commit on `main` from just before these changes (the placeholder), and see that its `tests` check passed. It is the way back.
- [ ] Releaser: have Terraform 1.9 or newer, the AWS CLI signed in to the account, `gh`, and an S3 bucket for Terraform's state (versioning on, no public access).

## Steps
1. Merge the changes above into `main`. It worked when the `tests` check on that commit is green. It also opens the built page in a browser and checks accessibility; the build logs show no run of that check for the new page, so it may fail here.
2. Read `infra/README.md`. In `infra/`, get the repository's name for AWS with `gh api repos/OWNER/NAME/actions/oidc/customization/sub`. Copy `example.tfvars` to `staging.tfvars` and fill it in (`sub_claim_prefix` goes in `github_subject`; `create_github_provider = false` if the account already trusts GitHub).
3. Set up staging: `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"`, then `terraform apply -var-file=staging.tfvars`. Read the list before answering yes: on a first setup it only adds. It worked when the outputs `address`, `release_role`, `bucket` and `distribution` are shown.
4. Set up production the same way with `production.tfvars` (`environment = "production"`, `create_github_provider = false`): `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/production.tfstate"`, then `terraform apply -var-file=production.tfvars`. Never answer a state question by migrating (copying) the staging state.
5. In each GitHub environment set the variables `AWS_REGION` (`ap-south-1` unless you changed `region`), `AWS_RELEASE_ROLE`, `AWS_BUCKET`, `AWS_DISTRIBUTION` and `PRODUCT_URL` from that environment's outputs.
6. Actions, Release, Run workflow, `staging`, version empty. It worked when the run is green, including the scan. Note the full commit.
7. Check the header with `curl -sI STAGING-ADDRESS`: `content-security-policy` contains `connect-src 'none'`.
8. Try the staging address on a computer, a real iPhone and a real Android phone. Use test tasks only.
   - Add, change, mark, filter and delete; reload; the tasks are still there.
   - The browser console shows no security policy errors, and no network request follows loading.
   - A 200-character title without spaces wraps at 360 pixels, with no sideways scrolling.
   - By keyboard only: the focus frame is visible and the message at the top does not cover it. The red "Delete task" button looks different from "Cancel".
   - With site data blocked, the page says the tasks can't be shown.
   - Last, the timings with 1,000 tasks, in Chrome on the computer, on staging only. With the staging page open, open the developer tools' Console, put the `address` output of staging in place of `STAGING-ADDRESS` (no `/` at the end), and run this (if Chrome refuses the paste, type `allow pasting` first). It adds 1,000 test tasks and reloads the page. It was not run while writing this plan.
     ```js
     (() => {
       if (location.origin !== "STAGING-ADDRESS") throw new Error("Not staging. Nothing written.");
       const open = indexedDB.open("todo-list", 1);
       open.onsuccess = () => {
         const tx = open.result.transaction("tasks", "readwrite");
         for (let i = 1; i <= 1000; i++) tx.objectStore("tasks").add({ title: `Load test ${i}`, due: "", done: false });
         tx.oncomplete = () => { open.result.close(); location.reload(); };
       };
     })();
     ```
     It worked when the page shows at least 1,000 open tasks.
   - Opening: in the developer tools, slow the processor 4 times (Performance panel), set the network to "Fast 4G" and tick "Disable cache" (Network panel), then reload. The list shows within 3 seconds.
   - Actions: set the network back to "No throttling" and keep the processor slowed. Add, change, mark, filter and delete each show within 1 second.
   - These timings are not checked on the phones.
9. Actions, **UAT sign-off**, Run workflow: the full commit, **passed** (only if everything in step 8 held, both timings included), and one line on what was tried.
10. Actions, Release, Run workflow, `production`, the same full commit. It worked when the run is green and the production address shows "To-do list". Save that address as a bookmark, and add real tasks only there. Add your first real task and reload: it is still listed.

## Database
No server database. On first opening, each browser creates its own IndexedDB database `todo-list` (version 1), which takes no noticeable setup by you. There is no earlier data to move, and the placeholder page does not touch this database.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Private S3 bucket, CloudFront distribution, release role (staging and production) | Created by `terraform apply`, if not there yet | The page needs a place and an address |
| Security policy header (`infra/web.tf`) | Made stricter by a person, not yet done | The page may send nothing anywhere |
| CloudFront distribution | `prevent_destroy` added by a person, not yet done | Saved tasks are tied to the address |
| AWS budget alert | Added by a person if the account has none | An unexpected bill gets noticed |

The release role in `infra/release-role.tf` can only list, upload and delete files in the bucket and clear the CloudFront cache. It needs no change.

## Watch
Nothing is sent from the page and there is no server log, so a person looks: right after the release, and again the next day.

| What | Normal | Go back when |
| --- | --- | --- |
| Release run | Green, within its 40-minute limit | It fails after "Put the new version online" started and the page does not open |
| Opening the production address (normal window, storage allowed) | The page opens with "To-do list", and a real task is still there after a reload | It does not open, shows "Something went wrong on this page" again after a reload, or the real task is gone after a reload |
| Saved tasks after closing and reopening the same browser (not a private window) | All there | Even 1 task is missing and nobody deleted it or cleared browser data |
| "Your saved tasks can't be read" | Never in a normal window. Expected if the browser blocks storage | It appears with storage allowed |
| Security policy errors in the console | 0 | Any error that stops the page or its look from working |
| Budget email | None | Not a reason to go back: the account manager looks at the CloudFront traffic |

## Undo
Don't release the old placeholder commit itself: it never passed staging and UAT, so the pipeline stops it. Go back with a new commit. Merge nothing else into `main` until step 5 is done. These commands were not run while writing this plan.

1. Revert the app change and keep the `infra/` changes. All the merged changes are in `frontend/`. In an up-to-date clone with nothing uncommitted, put the placeholder commit written down under "Before" in place of `BEFORE-COMMIT`: `git switch main && git pull`, `git switch -c go-back`, `git restore --source=BEFORE-COMMIT --staged --worktree -- frontend`. It worked when `git status` lists changes under `frontend/` only.
2. `git commit -m "Go back to the placeholder"`, `git push -u origin go-back`, `gh pr create --fill`, and merge it into `main`. Wait until the `tests` check on the new commit on `main` is green, and note that full commit.
3. Actions, Release, Run workflow, `staging`, version empty. It worked when the run is green and the staging address shows "Todo list" (reload the page).
4. Actions, **UAT sign-off**, Run workflow: the new full commit, **passed** (after looking at staging), with the line "going back".
5. Actions, Release, Run workflow, `production`, the same new commit. It worked when the run is green and the production address shows "Todo list" after a reload.
6. Time: the `tests` check and two release runs, each release run limited to 40 minutes, plus the try on staging. The usual time has not been measured.
7. What is lost: nothing is deleted, but the list can't be seen or used until a fixed version is released at the same address. The placeholder's own icon is blocked by the new policy, which only shows as a console error.
8. Never run `terraform destroy` to go back, and never delete the distribution: a new one has another address, and the tasks stay behind at the old one.

In later releases, go back the same way: revert that release's app change on `main`, keep the `infra/` changes, wait for the tests, release the new commit to staging, sign off UAT and release to production.

## Afterwards
- After a week: see that the budget alert exists in AWS and has the right address.
- Before the second release: save tasks with this version, open the new one and compare. No release may delete the database or change its version without a plan for the saved tasks.
- Known, for a later change: a fast double click on "Delete" might reach "Delete task" if that button opens under the pointer (noted in T-008, not tried).
- Cleanup, not urgent: `README.md` still says "Todo list" and Tailwind, and the Tailwind packages are unused.
