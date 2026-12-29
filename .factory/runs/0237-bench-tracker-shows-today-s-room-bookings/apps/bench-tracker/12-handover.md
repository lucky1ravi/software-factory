# Handover: Today's room bookings in Bench Tracker

## For users
- **Admins, recruiters and delivery managers** have a new page, **Today's rooms**, in the top bar and on Home. It shows today's bookings from Room Booking: room, start, end, title and who booked. You don't need a Room Booking account.
- The list holds all of today's bookings that weren't cancelled, ended ones too, earliest first. Times are India time.
- The list is fetched when you open or reload the page. It doesn't change while you look at it.
- With nothing booked the page says "No bookings today". If the list can't be fetched it says "Today's bookings can't be loaded" and shows no list. The rest of Bench Tracker keeps working.
- Members don't see the page.
- **People who book in Room Booking** are told when booking: "Your name and title also show in Bench Tracker."

## How to show it
Use staging, after both apps are released and the key is set. Don't make test bookings in production.
1. In Room Booking, open the booking window. Point out the line "Your name and title also show in Bench Tracker."
2. Book a free room for a time later today (India time), with the title "Demo".
3. In Bench Tracker, sign in as an admin, recruiter or delivery manager.
4. Click **Today's rooms**. The booking shows with its room, start, end, title and your name.
5. Cancel it in Room Booking. The open page in Bench Tracker still shows it.
6. Reload the page. It is gone.

## How to run it
**Order.** Release Room Booking first, then Bench Tracker. Follow each release plan. The changes to the AWS setup (`infra/`) come with the approval of the release.

**New settings in Bench Tracker**

| Setting | Value |
| --- | --- |
| `PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL` | Room Booking's address, starting `https://`. Unencrypted `http://` works only for `localhost`, `127.0.0.1` and `host.docker.internal` |
| `PRODUCT_APPS_PARTNERS_ROOMBOOKING_KEY` | The shared key: 32 or more visible characters, no spaces |

- **Set the address before the real key.** With a usable key and no address, Bench Tracker doesn't start.
- Make a key with `openssl rand -base64 32`, a different one for each environment. Put the same value into both apps' Secrets Managers (here `bench-tracker-ENV-roombooking-key`). Never put it in a file, in Terraform or in notes.
- Then restart every copy of both apps. This signs their users out. For Bench Tracker:
  - `aws ecs update-service --cluster bench-tracker-ENV --service app --force-new-deployment`
  - `aws ecs wait services-stable --cluster bench-tracker-ENV --services app` (ends without an error)
- Before the key is set, the app starts and its log says `The partner app roombooking isn't called: it has no usable key`.
- To switch the link off, put `not-set` into Bench Tracker's secret and restart.
- On your own computer, put both settings into `.env` (see "Calls between apps" in `README.md`).
- **No new data, database change or scheduled job** in Bench Tracker. Room Booking now keeps a record of calls from other apps for one year.

## When something goes wrong
The log lines read `Today's room bookings can't be loaded: <reason>`.

| What you see | Likely cause | What to do |
| --- | --- | --- |
| Page says "Today's bookings can't be loaded", log says `not set up` | Key or address missing or unusable | Check both settings, restart |
| Same, log says `refused` | Keys differ, a copy wasn't restarted, or Room Booking is old or failing | Put the same key in both, restart every copy, check Room Booking |
| Same, log says `no connection` or `too slow` | Wrong address, Room Booking down, or no answer within 5 seconds | Check the address and Room Booking |
| Same, log says `unusable address` | The address isn't `https://` (or this computer) | Correct the address, restart |
| Same, log says `unreadable` | Room Booking's answer doesn't match what both apps agreed | Check which Room Booking version runs |
| Bench Tracker doesn't start after the key was set | A usable key without an address | Set the address, or put `not-set` back |
| The old version doesn't start after going back | It refuses a key shorter than 32 characters, such as `not-set` | Before going back, put a throwaway value from `openssl rand -base64 32` into the secret. The address must be set |
| Server-errors alarm mails | Each failed fetch of the list counts as a server error | Read the log. If only the line above shows, check the key and Room Booking |

## What is not done
**Left out on purpose**
- Booking or cancelling from Bench Tracker, other days, filters, download, and storing bookings in Bench Tracker.
- A screen for keys. A record of which person opened the page (only the calling app is recorded). A fuller notice, consent records and requests to see, correct or erase data.
- Later idea: show on the page which date the list is for and when it was loaded.

**Checked in Bench Tracker and not a problem**
- A deactivated person, or one whose role changed, loses access on both copies at their next request, also after being reactivated. The account is checked at every request.
- The text under "You can't open this page" reads "Your role doesn't include this page. No data was loaded." It fits a Member.

**Known gaps in Bench Tracker**
- No test clicked through the new screens in a real browser, and the layout on a 360 px phone wasn't measured. Try both before releasing. The connection to a real Room Booking is untested.
- With a usable key and no address the whole app doesn't start, although the requirement suggested only the message on the page.
- Another, older way of calling partner apps in the code, not used by this page, would send a key to any address, also an unencrypted one.
- A Room Booking outage counts toward Bench Tracker's server-errors alarm (more than 10 in 5 minutes).
- The release login can't read the key directly, but it can start a program that receives it. Keep releases limited to `main`.
- AWS trusts the GitHub environment, not the branch. Only the branch rule set by hand in GitHub keeps other branches out (step 7 of the release plan). `infra/README.md` doesn't ask for it.
- Release plan, step 3: if the setup-passwords secret was deleted after first setup, Terraform will probably also add it again, change a third permission and replace the setup task. Nothing existing should be destroyed.
- Release plan, step 8: after releasing the new version again, the "no usable key" log line won't appear, and the throwaway key stays in use until the restart in step 10.
- Release plan, "Watch": the log reason `unusable address` is missing there. It is in the table above.
- On your own computer with Docker on Linux, `host.docker.internal` may not be found, as `compose.yaml` doesn't define it. Not tried.
- `infra/README.md` doesn't describe the Room Booking address or the hand-set key.

**Room Booking: known gaps (from its build and release notes)**
- Until the part that records calls is in place, a real key would give out names and titles with no record. Don't release one part without the other.
- The key's secret, keeping the key out of the firewall's logs, and switching off request samples are release steps that come with the approval. Check they are on `main` before releasing, and before a real key is set. Without the secret, every call from Bench Tracker is refused. With samples on, people with AWS console access could read the key.
- `.env.example` has no `APPS_BENCHTRACKER_KEY=` line, so someone setting up a local run isn't told about the key, and every call is refused.
- The notice in the booking window is small grey text, not the highlighted box of the approved design, so people may overlook it.
- On AWS, whoever runs the apps can't read the call record, because only the app reaches the database. The requirements expect it to be readable when someone asks who called.
- **Decide before the first production install:** the release plan sets 2 copies, the design says 1. With 2, the limit of 30 sign-in tries a minute counts in each copy separately, and it costs more.
- Release plan: the two test bookings on staging are never cancelled and use up two of that account's 3 bookings to come during UAT.
- Release plan, step 12: `$URL` still points to staging. Set it again from production's `address` output, or the call goes to staging and is refused.
- Release plan, step 8: the firewall is in the Global (us-east-1) region, not Mumbai, so look there for request samples. With no firewall there is nothing to look at.
- Release plan, upgrade: it backs up the database but not the Terraform state or `.tfvars` files. Check the state bucket keeps versions, and copy `.tfvars` before step 3.
- Release plan, "Before": it doesn't say how to get a missing staging or UAT mark (release to staging, then UAT sign-off). Step 5 says to stop if Terraform would overwrite the key, but not what to do next.
- `infra/README.md` will be out of date after the release changes (a person sets the key; request samples are off).

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Nothing: what it says about calls between apps is still true |
| `.env.example` | Nothing |
| `infra/README.md` | Not edited here. Its Terraform version (1.11) is corrected with the release approval |
