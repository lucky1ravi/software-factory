# Design: Today's room bookings in Bench Tracker

## In short
Room Booking gets one new call that gives today's bookings to Bench Tracker, protected by a secret key, and a record of such calls.
Bench Tracker gets the page "Today's rooms", and its server fetches the list each time the page is opened.
Both changes run inside the two existing apps, for about US$0.82 a month together.
The key goes in the header `Authorization: Bearer <key>`, as Bench Tracker's code does today.
The easiest thing to get wrong is the way between the apps on AWS: if CloudFront drops that header, every call is refused, and I had no set-up files to check it in.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end of both apps | Java 21 and Spring Boot | Used today |
| Call from Bench Tracker to Room Booking | The HTTP client that is part of Java 21 | No library needed |
| Screens | React; in Bench Tracker with TanStack Query | Used today |
| Database | PostgreSQL, changes by Flyway | Used today; also holds the call record |
| Daily deletion | A timer inside Room Booking (Spring) | No outside timer needed |
| Keys | The private settings each app has; on AWS, Secrets Manager | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Room Booking: calls for other apps | None listed | `GET /api/apps/bookings/today`, with its own key check, apart from the session sign-in |
| Room Booking: call record | None | New table `app_call`, a cap for unknown callers, and a daily deletion |
| Room Booking: Book dialog | Room, day, start, end, title | Also the line "Your name and title also show in Bench Tracker." |
| Room Booking: security settings | Session sign-in | One more set of rules, only for `/api/apps/**`. The existing rules don't change |
| Bench Tracker: room bookings (server) | None | `GET /api/room-bookings/today`, which asks Room Booking |
| Bench Tracker: `SecurityConfig` | Names each call and its roles | Names one more call, for admin, recruiter and delivery manager |
| Bench Tracker: top bar and Home | "Positions", "Skills" and the admin's links | Also "Today's rooms" after "Skills", for the same three roles |
| Bench Tracker: page `#/todays-rooms` | None | The list, "No bookings today", or "Today's bookings can't be loaded" |
| Bench Tracker: its own calls under `/api/apps/` | In its code, by the answer in `00-answers.md`; the code map lists none | Stay as they are |
| `infra/` of both apps | Terraform | One more secret in each app; Bench Tracker also gets Room Booking's address |
| Everything else in both apps | As in `code-map.md` | Stays: sign-in, locks, sessions, second step, bookings, rooms, people, users, positions, skills, change log, CSV |

## Main flow
```mermaid
sequenceDiagram
  Person->>Bench Tracker: Open "Today's rooms"
  Bench Tracker->>Bench Tracker: Check the session and the role
  Bench Tracker->>Room Booking: Ask for today's bookings, with the key (HTTPS)
  Room Booking->>Room Booking: Check the key
  Room Booking->>Database: Read the list, then record the call
  Room Booking-->>Bench Tracker: The list, only if the call was recorded
  Bench Tracker-->>Person: The list, "No bookings today" or "Today's bookings can't be loaded"
```

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| Room Booking: `GET /api/apps/bookings/today` | An app with its own key. A session doesn't count | Gives today's bookings; see `05-contract.md` | 401 without a correct key; 500 if the list can't be read or the call can't be recorded | REQ-1 to REQ-6 |
| Room Booking: anything else under `/api/apps/` | Nobody | Nothing | 401 without a correct key, 404 with one; recorded as refused | REQ-1, REQ-6 |
| Bench Tracker: `GET /api/room-bookings/today` | Signed-in admin, recruiter, delivery manager | Asks Room Booking and gives `{"bookings": [...]}` with the same five fields | 401 signed out, 403 for a Member, 502 with code `ROOM_BOOKINGS_UNAVAILABLE` for every failure on the way to Room Booking | REQ-9 to REQ-13 |

## Easy to get wrong
- **On AWS, check the way between the apps.** Room Booking's CloudFront must pass the `Authorization` header on and never cache `/api/apps/*`; its firewall must let the call through; Bench Tracker's containers must reach the internet over HTTPS. I couldn't check these files.
- **The form of the key is settled:** the header `Authorization: Bearer <key>`, exactly once. Room Booking accepts the key in no other header and not in the address.
- **The key check stands alone.** The rules for `/api/apps/**` come first, make no session and ignore cookies. The key means nothing to any other call. Compare in constant time, against a hash of the set key.
- **Unusable keys.** A key counts only with 32 or more visible ASCII characters and no spaces. Anything else counts as no key in both apps: Room Booking refuses, Bench Tracker sends nothing. Both still start. An empty key never matches.
- **A secret without a value stops the start on AWS.** Terraform therefore creates each secret with the text `not-set`, which is too short to count, and never overwrites it later. Whoever runs the apps puts the random value straight into both Secrets Managers, never into code, Terraform or notes, then restarts every copy of both apps. A copy that wasn't restarted still has the old key. To remove a key, put `not-set` back and restart.
- **No key in logs or errors.** Java's HTTP client can quote a bad header value in its error, and a JSON reader can quote names and titles. Log a fixed reason only ("refused", "too slow", "unreadable"), never the error's own text or cause.
- **Where the key may go.** Only to an `https://` address, with the normal certificate check and without following redirects. `http://` works only for `localhost`, `127.0.0.1` and `host.docker.internal`, for a run on one's own computer. No setting turns this off.
- **Record first, then answer.** Read the list, write the entry, commit, and only then send. If the entry fails, answer 500 without bookings. If reading fails, write a "failed" entry and answer 500.
- **Exactly 100 entries for unknown callers.** One transaction takes a database lock for this purpose, counts today's unknown entries (India day) and adds one if there are fewer than 100. The lock also holds while an old and a new container overlap. Inside the app, only one such call at a time may take a database connection, and others wait at most 2 seconds, so strangers can't block bookings. When the day is full, the app remembers that day and refuses without touching the database. If an entry can't be written, the call is still refused.
- **The 5 seconds cover the whole answer,** not only its first byte. Bench Tracker holds no database connection or transaction meanwhile. The browser gives up after 7 seconds, in case its own connection hangs. There is no automatic retry.
- **No old list.** The page keeps nothing after it is left, and shows a loading state first. It doesn't refetch when the window gets focus or the connection returns. A bad entry makes the whole answer unreadable; there is never a partial list.
- **Today and its order.** Today runs from midnight to midnight in `Asia/Kolkata`, by the server's clock. Don't leave out removed rooms or switched-off people. Sort by start, then room name ignoring capitals, then booking id, so that the order never jumps.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Room Booking gives the list | 95% of calls in under 300 ms | 10 calls at once, with 300 bookings today |
| "Today's rooms" shows the list | 95% in under 1 second | Open it 50 times, with Room Booking running |
| Room Booking hangs | Message after 5 to 6 seconds; Positions opens in under 1 second meanwhile | A stand-in that never answers, 30 people at once |
| Strangers call without a key | All refused, 100 entries at most, booking still works | 50 calls at once, starting with 99 entries |

## What I assumed
- **Where `code-map.md` is out of date:** it lists no calls under `/api/apps/` in Bench Tracker and says that only one copy of it works. `00-answers.md` settles both, and this design follows the answers.
- No `app/` folder was there. Everything about today's apps comes from `code-map.md`. Builders trust the code where it differs.
- Setting names: `APPS_BENCHTRACKER_KEY` in Room Booking; `ROOMBOOKING_ADDRESS` and `ROOMBOOKING_KEY` in Bench Tracker. If Bench Tracker's code has a pattern for them, follow it.
- About 30 people open the page 100 times a day in all. The office has fewer than 20 rooms.
- **Copies:** Bench Tracker stays at two copies in production. Sessions are in memory, and the load balancer sends a browser back to the copy it signed in at (`infra/README.md`). Its settings and README stay as they are. Room Booking stays at one container, as today. The new parts keep nothing in memory that copies must share, so they work with any number.
- **Releases:** each app's existing release login stays as it is, and only the new secret is added to what it can reach. It should be short-lived, without stored cloud keys, usable only from the protected release branch. Test in each app that a run from another branch or a pull request is refused. I couldn't check the workflows.
- **Test and production** have different keys and addresses. No test uses a production key.
- A call that was recorded as answered may still be lost on the way. The entry then stays "answered".
- **Personal data (P1, P6, P9):** only room, times, title and booker's name leave Room Booking. No outside company beyond the AWS services already in use gets them. As the requirements accept, the record names the calling app, not the person.

## Not needed now
- A copy of the bookings in Bench Tracker: it is out of scope, and a live call is always current.
- A limit on calls per caller: checking a key costs almost nothing. The only costly step for strangers, writing an entry, is limited to 100 a day.
- Two valid keys at once while changing: the old key must stop at the restart. Until both apps are changed, the page shows its message.
- A date or page number in the answer: no requirement uses it.
- A decision record (ADR): the request already settles the live call and the key.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | `GET /api/apps/bookings/today` with its own key check. Sessions don't open it, and the key opens nothing else |
| REQ-2 | One query: not cancelled, starts today in India, removed rooms and switched-off people included, fixed order |
| REQ-3 | The answer has exactly five fields for each booking, listed one by one in the code |
| REQ-4 | One private setting for the key in each app, read at the start. A short, empty or `not-set` value counts as no key |
| REQ-5 | The key stays on the servers and goes only over HTTPS. Logs have fixed texts; errors never quote it |
| REQ-6 | Table `app_call`, written before the answer goes out, with the capped entries for unknown callers |
| REQ-7 | A timer runs one minute after each start and then every 6 hours. It calls a database function that can only delete entries older than one year |
| REQ-8 | A fixed line in the Book dialog, always shown, which wraps on a narrow screen |
| REQ-9 | Page `#/todays-rooms`: a table, or cards on a phone, as in the prototype. Times come as India time and are shown unchanged; values are plain text and wrap |
| REQ-10 | `SecurityConfig` names the call with the three roles. The page checks the role before it asks. Every company sees the same list |
| REQ-11 | One call to Room Booking at each opening or reload, nothing kept and nothing refetched in between |
| REQ-12 | "No bookings today" only after a readable answer with an empty list |
| REQ-13 | Every failure but a missing right or an ended session gives the one message and no list. 5-second limit on the server, 7 in the browser |
