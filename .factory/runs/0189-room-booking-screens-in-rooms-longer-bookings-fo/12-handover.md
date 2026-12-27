# Handover: video screens in rooms, and 3-hour bookings for the office manager

## For users
**Everyone**
- A room with a video screen says "Video screen". A room without one says nothing about it.
- On Rooms you can tick "Only rooms with a screen". The tick stays while you change days. It is off again after you reload the page or go to another screen.
- If you already have 3 bookings to come, the booking box says so as soon as you open it, and "Book room" can't be pressed. Cancel one in My bookings to book another.
- After the update you sign in again.

**Office manager**
- When you add a room, you can tick "Has a video screen".
- For a room you already have, press "Add screen" or "Take screen off" on Manage rooms. The room's bookings stay, and nobody is told.
- All rooms that existed before the update start without a screen. Please mark the ones that have one.
- You can book up to 3 hours at once. Staff can still book up to 2 hours.

## How to show it
Use made-up data. Sign in as the office manager, with no bookings to come.

1. Open **Manage rooms** and press **Add screen** on Tulsi. You see "Saved. Tulsi now has a video screen." and "Video screen" on the room.
2. Under **Add a room**, enter a new name and 6 people, tick **Has a video screen**, and press **Add room**. The new room appears with "Video screen".
3. Open **Rooms** and tick **Only rooms with a screen**. Only rooms with a screen are left.
4. Pick another day. The tick stays.
5. Press **Book Tulsi**, choose 10:00 to 13:00, enter a title and press **Book room**. The 3-hour booking is made.
6. Make two more bookings, then open the booking box again. It says "You already have 3 bookings to come. Cancel one in My bookings to book another.", and **Book room** is greyed out.
7. Open **My bookings**, cancel one, go back to **Rooms** and open the box again. The message is gone.

## How to run it
- **Settings:** `APP_SECRET_KEY` and `FIRST_COMPANY` are no longer needed on your own computer. Lines left in your `.env` do no harm. Keep the `APP_SECRET_KEY` line while you may still go back to the older version, which does not start without it.
- **Data:** one database change runs by itself when the new version starts. It adds the screen mark to rooms (off for all) and lets the database hold bookings of up to 3 hours. It changes no existing row.
- **Start or update on a computer:** `docker compose up -d --build`, then `docker compose logs app`. The log should show the database moving to version v6, with no errors. The app answers at http://localhost:8080.
- **AWS:** release with the **Release** workflow as before. No server settings changed.
- **Back up first:** `docker compose exec -T database pg_dump -U owner -d product -Fc > ../before-screens.dump`. It should end without an error and leave a file that is not empty.
- **Go back:** on a computer, `git checkout --detach OLD` (OLD is the version you ran before), then `docker compose up -d --build`. On AWS, run **Release** with `version` = OLD. Leave the database as it is. Screen marks are hidden but kept. 3-hour bookings stay and can be cancelled. Going back has not been confirmed by a trial; try it on a copy first (release plan, step A2 or steps T).

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "The limit is 2 hours for one booking." | A staff account asked for more than 2 hours | Book a shorter time. Only the office manager can book 3 hours |
| "Book room" is greyed out, with the 3-bookings message | 3 bookings are still to come | Cancel one in My bookings, then open the box again |
| A room is missing on Rooms, or "No rooms with a screen" | "Only rooms with a screen" is ticked | Untick it, or have the manager add the screen mark |
| A booking was made, but its room is not on the page | The tick is on and the room picked in the box has no screen (the box lists all rooms) | Untick the box, or look in My bookings |
| "Not saved." followed by "… has been removed." | The room was removed in another window | Nothing to save; the list reloads |
| "Not saved. … has not been changed. Check your connection and try again." | The connection was lost while changing a screen mark | Check the connection and press the button again |
| The old screens still show after the update | The page was open during the update | Reload the page |
| Compose stops with "set it in .env" | A database password is missing from `.env` | Fill in `DB_OWNER_PASSWORD` and `DB_APP_PASSWORD` |
| The older version does not start after going back | `APP_SECRET_KEY` was removed from `.env` | Add it again, with a value from `openssl rand -base64 32` |

## What is not done
**Left out on purpose**
- Nobody is told, and the manager is not warned, when a screen is taken off a room with bookings.
- The tick is not remembered and is not part of the page link.
- Room names and sizes still can't be changed, and there is no other equipment than a video screen.
- Other unused settings and notes in `.env.example` (email, company sign-in) are still there.
- The AWS settings still pass `FIRST_COMPANY` and a secret key that the app ignores.
- No new duties for personal data were added, such as a privacy notice, deletion dates or a record of changes.

**Not confirmed: please check** (we have no record that these were done)
- A room given a screen still has it after the app restarts.
- On a 360 px wide phone, the tick can be used and "Video screen" read without scrolling sideways.
- After cancelling one of 3 bookings, the booking box lets you book again (step 7 of the demo).
- The database change takes under 1 second with 10,000 bookings.
- 95% of calls answer in under 500 ms with 25 signed-in people. The automatic load test does not sign in, so it does not show this.
- The older version works on the changed database.
- No automatic browser test goes through the booking screens.

**Old mistakes in documents, left as they are**
- `.env.example` says the manager's password needs at least 12 characters. The app and `README.md` say 8.
- `.env.example` and `infra/README.md` say the manager changes the password at first sign-in. The app does not ask for that.
- `.env.example` and `infra/README.md` describe password by email and company sign-in, which Room Booking does not offer.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | "The office's rules": new line about video screens and the filter; the longest booking is now 2 hours, or 3 for the office manager. Its set-up step no longer mentions `APP_SECRET_KEY` |
