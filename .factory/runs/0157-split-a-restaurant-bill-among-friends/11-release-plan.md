# Release: friends can split a restaurant bill on their phone

## In short
The placeholder page becomes Bill Splitter: people, dishes, tax, tip, exact shares, kept on the phone, with "Clear". The risk is low (one static page, no server, no earlier bills), but it was not yet tried in a real browser or on a phone. You can go back by releasing an earlier commit, if one has passed staging (and UAT, for production); on a very first release there is none, see Undo.

I can't see whether anything is running on staging or production today. Look under Actions, Release, for successful runs before you start, and note the commit of the last one for each.

## What people notice
- Bill keepers: the new page at the same address. No bill has to be moved.
- Friends on the bill: nothing.
- Whoever tests or approves: staging, a UAT sign-off, then production.

## Before
None of these is done yet, unless it says so.
- [ ] Repository administrator: protect `main`. Every change needs a pull request approved by another person with passing `tests`, no direct or forced push, also for administrators.
- [ ] Repository administrator: under Settings, Environments, limit the deployment branches of both `staging` and `production` to `main` (create them if missing). The release roles trust the environment name, not the branch. If your GitHub plan lacks either setting, stop here.
- [ ] Developer: in `frontend/vite.config.ts`, below the `plugins` line, add `preview: { headers: { "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'" } },` so that Playwright tests with the same policy.
- [ ] The strict policy in `infra/web.tf` (line 53): **changed in this run, not applied** to staging or production. It has to reach `main` with the line above.
- [ ] AWS administrator: keep running Terraform by hand. Give no pipeline role any right to create or change IAM roles or policies.
- [ ] AWS administrator: set `budget_email` for staging or production (leave the other `""`), unless the account already has a budget alert. Check that the alert's email arrives.
- [ ] Someone with a real Android phone and iPhone, for step 5.

## Steps
1. Merge this run's changes, `infra/web.tf` and the `vite.config.ts` line into `main` by pull request. It worked when the check `tests` passes on the merge commit. This includes the browser and accessibility check, which the build logs say was not run. Note the full 40-character commit.
2. In `infra/`, on that commit, set up or update **staging** as [`infra/README.md`](infra/README.md) says:
   - For a new environment, first make the state bucket (versioning on, no public access), get `sub_claim_prefix` with `gh api repos/OWNER/NAME/actions/oidc/customization/sub`, and copy `example.tfvars` to `staging.tfvars`. An existing one keeps its old `tfvars` values and state key.
   - `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"` (`-reconfigure` is not in the README; it stops the other environment's state being carried over).
   - `terraform apply -var-file=staging.tfvars`. Read the list before you answer yes. For an existing environment, expect a change to the response headers policy. **Answer no** if it destroys or replaces anything, or wants to create an existing environment again.
3. For a new environment, set the variables `AWS_REGION` (`ap-south-1` unless you changed `region`), `AWS_RELEASE_ROLE`, `AWS_BUCKET`, `AWS_DISTRIBUTION` and `PRODUCT_URL` in GitHub's `staging` environment, from the outputs `release_role`, `bucket`, `distribution` and `address`.
4. Actions, **Release**, Run workflow from `main`: `staging`, the commit from step 1. It worked when the run is green, including the scan, and the commit has the `staging` mark.
5. Try staging on both phones, in current Chrome and Safari:
   - Enter Asha and Ravi; "Dosa" 200 for Asha; "Paneer" 300 for both; tax 5; tip 10. Expect Asha ₹402.50, Ravi ₹172.50, total ₹575.00.
   - Reload: the bill is still there. Type a new tax, close the page while still in the field, reopen: the new tax is there.
   - At 360 px, with 20 long names and amounts in lakhs: nothing is cut off, overlaps or scrolls sideways. The dish and "Clear" sheets work.
   - In flight mode, with the page open: add, change, remove and "Clear" still work.
   - On a computer, with the browser's network view and console open: the page's response has `content-security-policy` starting `default-src 'none'`. After opening, entering and clearing a bill loads and sends nothing, and there are no policy errors.
6. Check that other branches can't get the **staging** role. On a throwaway branch that is never merged, add `.github/workflows/role-check.yml` as below, with the `release_role` output of staging and your region filled in. Push it (first run), then open a pull request from it (second run).
   ```yaml
   name: Role check
   on: [push, pull_request]
   jobs:
     ask:
       runs-on: ubuntu-24.04
       environment: staging
       permissions: { id-token: write }
       env: { AWS_REGION: ap-south-1, ROLE: "ROLE-ARN" }
       steps:
         - run: |
             token=$(curl -sSf -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
               "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=sts.amazonaws.com" | jq -r .value)
             echo "::add-mask::$token"
             aws sts assume-role-with-web-identity --role-arn "$ROLE" --role-session-name check \
               --web-identity-token "$token" --query AssumedRoleUser.Arn --output text
   ```
   It worked when **both** runs are refused: GitHub says the branch is not allowed to deploy to the environment, or AWS answers `AccessDenied`. A missing run or any other error proves nothing: correct it and run again. A green job means the role is open: stop. Then close the pull request and delete your branch.
7. Actions, **UAT sign-off**, Run workflow: the same commit, **passed**, one line on what was tried. Choose **failed** if anything in step 5 or step 6 failed.
8. Set up or update **production** as in steps 2 and 3, with `production.tfvars` and `key=NAME/production.tfstate`, again with `terraform init -reconfigure`. If both environments are in one AWS account and staging made the GitHub provider, production needs `create_github_provider = false`. Keep staging's own setting as it was.
9. Now that the production role exists, check it **before** releasing:
   - Repeat step 6 on a new throwaway branch, with `environment: production` and the real `release_role` ARN from step 8 (the value of `AWS_RELEASE_ROLE`). Both the push run and the pull request run must be refused in the same way. **If either gets the role, do not do step 10.** The repository administrator limits `production` to `main`, then run both attempts again. Delete the branch afterwards.
   - The AWS administrator checks the production role in the IAM policy simulator: `s3:PutObject` on the staging bucket's files and `cloudfront:CreateInvalidation` on the staging distribution must both be denied. If either is allowed, stop.
10. Actions, **Release**, Run workflow from `main`: `production`, the same commit. It worked when the run is green. `SKIP_STAGING` and `SKIP_UAT` should not be `true`.
11. On the production address, repeat the first item of step 5 and the network view check, then "Clear".

## Database
No change: there is no database. The page starts keeping one entry, `bill-splitter.bill`, in the phone's local storage. No earlier version wrote it.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| CloudFront response headers policy (`infra/web.tf`), staging and production | Changed to the strict policy; acts on whatever page is online once applied | REQ-15: the browser itself blocks sending |
| An environment that doesn't exist yet | Terraform creates its bucket, distribution, policy and release role | The page needs somewhere to run |

## Watch
There are no logs or alarms, so look by hand: right after the release, the next day, and after any report.

| What | Normal | Go back when |
| --- | --- | --- |
| Opening the production address | The page shows "Bill Splitter" | It is blank or an error on 2 tries in a row, on a working connection |
| Console | 0 policy errors from the page's own files | Any policy error stops the page's script, style or a function |
| Network view after opening | 0 requests carry anything from the bill | 1 or more do |
| Shares | Add up to the total, to the paisa | Any bill where they don't |
| Saved bill after reload | Same bill | It is lost in a normal (not private) window |
| AWS cost | Estimated well under US$ 1 a month | Not a reason to go back: at the US$ 5 budget mail, look at the traffic |

These are expected and are not faults: no shares while a dish has nobody ticked; "changed" or "cleared in another tab" in an older tab; a bill that Safari deleted after about 7 days without a visit (from the design, not tested).

## Undo
How long it takes is not measured. The release workflow is cut off after 40 minutes. Time one go-back on staging if an earlier commit is there.

1. **An earlier commit was released before:** Actions, **Release**, Run workflow: the environment, and that commit as `version`. It needs the `staging` mark, and for production also a passed UAT sign-off; check this before step 10. Bills stay on the phones. A version without the bill page doesn't show them until this one is back.
2. **No earlier commit qualifies:** revert the change on `main` by pull request (keep the `infra/web.tf` change), then release the new commit through staging, UAT and production. This takes as long as a normal release.
3. **To stop a harmful first release at once:** the AWS administrator disables the production distribution in the CloudFront console. Nobody can open the page until it is enabled again; saved bills stay. Do not delete it. A later `terraform apply` enables it again.
4. **Only if the strict policy itself breaks the page:** in `infra/web.tf` set line 53 back to `content_security_policy = "default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"` and run `terraform init -reconfigure ...` and `terraform apply -var-file=...` as above. The browser then no longer blocks sending to the page's own address, so REQ-15 is weaker until it is fixed.

## Afterwards
- Within a week: check that the budget alert exists and its email reaches someone.
- Later: the design's speed targets (opens under 3 seconds on 4G, new shares under 100 ms) have no test in the merged changes, and browser tests run in Chromium only, not WebKit. Add both.
- Later: the design says the delivery role can't delete files, but `infra/release-role.tf` allows `s3:DeleteObject` and the release uses it. You chose to keep the existing release; update the design to match.
