## 2026-12-29T03:20:28+00:00, lucky1ravi

1. [Both apps] You say Bench Tracker already has calls under /api/apps/ with a secret key for each calling app. Its description lists no such calls and says unnamed calls are refused. I haven't seen the code. What should we do? (suggested: Build it in Room Booking as the request describes it)
   - Choose one: Build it in Room Booking as the request describes it | Bench Tracker's code has it: copy how it works there
2. [Both apps] What does each booking on the list show? (suggested: Room, start, end, title and booker's name)
   - Choose one: Room, start, end, title and booker's name | Room, start, end and booker's name | Room, start and end only
3. [Both apps] Which of today's bookings (India time) are on the list? (suggested: All of today's that aren't cancelled, ended ones too, earliest first, then by room name)
   - Choose one: All of today's that aren't cancelled, ended ones too, earliest first, then by room name | Only those not yet ended, earliest first, then by room name
4. [Bench Tracker] Who may see the new page, linked as "Today's rooms"? They would see bookers' names and titles even without a Room Booking account. (suggested: Admin, recruiter and delivery manager)
   - Choose one: Admin, recruiter and delivery manager | Admin only
5. [Both apps] Who creates, stores, replaces and removes the secret keys? (suggested: Whoever runs the apps puts a random key of 32 or more characters in both apps' private settings; there is no screen for it. Changing or removing it takes a restart, which signs that app's users out. Without a key, calls are refused. Keys are never logged or sent to a browser.)
6. [Bench Tracker] When is the list on the page updated? (suggested: Each time the page is opened or reloaded)
   - Choose one: Each time the page is opened or reloaded | Also by itself every 60 seconds while the page is open
7. [Bench Tracker] What does the page do if there are no bookings, or Room Booking doesn't answer or refuses the call? (suggested: With no bookings it says "No bookings today". If there is no answer within 5 seconds, or the call is refused, it says "Today's bookings can't be loaded" and shows no old list. The rest of the app keeps working and nobody is messaged.)
8. [Room Booking] What record is kept of calls from other apps? The personal data duty P6 asks for a record of who saw what, kept at least one year. My suggestion records the calling app, not which person opened the page. (suggested: Time, calling app and result of each call, without names, titles or keys, kept for one year; which person opened the page is not recorded)
9. [Room Booking] Should people who book be told that their name and title also show in Bench Tracker (duty P2, say it first)? (suggested: Yes, one line when booking: "Your name and title also show in Bench Tracker.")
   - Choose one: Yes, one line when booking: "Your name and title also show in Bench Tracker." | No notice, as the data is made up
10. [Both apps] What is left out for now? (suggested: Booking or cancelling from Bench Tracker, other days, filters, download, and storing the bookings in Bench Tracker)

Answer: 1: Bench Tracker's code has it: copy how it works there

## 2026-12-29T04:54:59+00:00, lucky1ravi

1. You settled that Room Booking copies how Bench Tracker's calls under /api/apps/ work. I got no code, and its description doesn't list these calls. How does a calling app send its key there? Both apps are built to this, so a wrong guess means changing both. If it's none of these, please paste the lines from the code that check the key. I suggest the first one because it's the usual form, not because I saw it. (suggested: In the header Authorization: Bearer <key>)
   - Choose one: In the header Authorization: Bearer <key> | In a header X-Api-Key: <key> | The code has no such calls: use Authorization: Bearer <key>
2. How many copies of Bench Tracker run in production? Its infra/README.md says 2, but sign-ins are kept in memory, so with 2 copies people would be signed out at random. The new page works either way. (suggested: One copy; correct the README and any setting that says 2)
   - Choose one: One copy; correct the README and any setting that says 2 | Two copies; plan separate work to share sign-ins first

Answer: 1: In the header Authorization: Bearer <key>. That is what Bench Tracker's code does. 2: Two copies are fine: the load balancer sends a browser back to the copy it signed in at (infra/README.md). Keep the settings and the README as they are.

