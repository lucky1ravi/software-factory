## 2026-12-24T00:01:28+00:00, trial-approver

1. Must the customer choose a reason to cancel? (suggested: No. They can cancel without one, counted as "No reason given". They can also close the question and keep the token. A note, at most 200 characters, is allowed with any reason or none.)
2. Which cancellations are counted? (suggested: Only tokens the customer cancels themselves, on a phone or computer, including tokens from an appointment check-in. Not staff cancellations, midnight cancellations or appointments cancelled before check-in. Customers can cancel at the same moments as today.)
3. Who reads the note? A count alone never shows it. (suggested: In addition to the counts, the organization's admins see a list of today's notes with reason, branch and token number, but no customer name. Staff don't see them.)
4. Is "branch manager" the organization admin, and how are branches shown? (suggested: Yes, no new role. The admin dashboard shows the counts for each branch separately, for all branches of their organization.)
5. What exactly do the daily figures show? (suggested: A number for each of the four reasons and for "No reason given", for cancellations made today in the branch's local time, with 0 where there are none. No past days, percentages, waiting times or export.)
6. Can a reason or note be changed after cancelling? (suggested: No, by nobody.)
7. How long are the reason and note kept? (suggested: As long as the token record they belong to.)
8. Which countries are the customers in, and who answers their requests to see, correct or erase this data? (suggested: India. The organization's admin answers, outside the app, within 30 days.)
9. What is the customer told when asked? (suggested: "Optional. Your reason and note are saved with this token to help improve waiting times, and kept as long as the token record. The organization's admins can see them. To withdraw consent, see, correct or erase them, or complain, contact the organization. Don't write health or other private details.")

Answer: Use your suggestions, but one change to 3: the admin sees only the counts, no list of notes. Keep the note with the token.

## 2026-12-24T03:05:33+00:00, trial-approver

1. Who adds the two lines to app/run-local.sh and app/docker-compose.yml (listed under `first` in 08-tasks.yaml)? I may not change these files. (suggested: A person adds them before the merge. In run-local.sh, after the cd line: export APP_REQUIRE_HTTPS_FOR_REASONS="${APP_REQUIRE_HTTPS_FOR_REASONS:-false}". In docker-compose.yml, under backend > environment: APP_REQUIRE_HTTPS_FOR_REASONS: ${APP_REQUIRE_HTTPS_FOR_REASONS:-true}. Then check both starts as the two points describe.)

Answer: 1. Yes. I have added the two lines to run-local.sh and docker-compose.yml on the app branch, as you suggested. Go on.

