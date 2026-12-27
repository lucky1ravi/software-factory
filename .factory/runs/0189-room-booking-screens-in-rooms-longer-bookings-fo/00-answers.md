## 2026-12-27T01:37:48+00:00, lucky1ravi

1. Where do people see that a room has a video screen? (suggested: "Video screen" on the room, on the Rooms and Manage rooms screens; nothing on rooms without one)
   - Choose one: "Video screen" on the room, on the Rooms and Manage rooms screens; nothing on rooms without one | Every room says "Video screen" or "No screen", on the Rooms and Manage rooms screens
2. How long does the "Only rooms with a screen" tick last? If no room has a screen, the ticked page will say "No rooms with a screen". (suggested: Stays while changing days; off again after a reload or leaving the Rooms screen)
   - Choose one: Stays while changing days; off again after a reload or leaving the Rooms screen | Remembered on that device until unticked | Kept in the page link, so it can be shared
3. The manager takes the screen off a room that has bookings to come. What happens to those bookings? (suggested: They stay, and nobody is told)
   - Choose one: They stay, and nobody is told | They stay, and the manager is warned how many there are before saving
4. What does the booking box do for someone who already has 3 bookings to come? (suggested: Says "You already have 3 bookings to come. Cancel one in My bookings to book another."; Book can't be pressed)
   - Choose one: Says "You already have 3 bookings to come. Cancel one in My bookings to book another."; Book can't be pressed | Shows only that message and Close, with no booking fields
5. Some local-run files also name other unused things (12-character passwords, mail, company sign-in). Should those be cleaned up too? (suggested: No, only APP_SECRET_KEY and FIRST_COMPANY)
   - Choose one: No, only APP_SECRET_KEY and FIRST_COMPANY | Yes, remove all unused settings and notes from the local-run files

Answer: Use your suggested answers.

## 2026-12-27T02:51:02+00:00, lucky1ravi

1. Do this before the first task, then say so: In `compose.yaml`, delete the line ` APP_SECRET_KEY: ${APP_SECRET_KEY:?set it in .env}`, because the Builder may not change this file and T-001's test LocalRunSettingsTest fails while it is there.
   - Choose one: It is done | Not done yet: go on without it
2. Do this before the first task, then say so: In `compose.yaml`, delete the line ` FIRST_COMPANY: ${FIRST_COMPANY:-My company}`.
   - Choose one: It is done | Not done yet: go on without it
3. Do this before the first task, then say so: In `.env.example`, delete the three lines `# 32 random bytes in Base64: openssl rand -base64 32`, `APP_SECRET_KEY=` and `FIRST_COMPANY=My company`.
   - Choose one: It is done | Not done yet: go on without it

Answer: 1: My choice: It is done
2: My choice: It is done
3: My choice: It is done

