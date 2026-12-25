# The database can now hold people, rooms and bookings (T-001)

## Why
The database only had the starter app's tables. Room Booking needs its own three, with Neem, Tulsi and Banyan in them. The app behaves as before.

## Plan
1. Add `V4` with `btree_gist`, the three tables, their rules and the app login's rights.
2. Add `V5` with the three rooms.
3. Add sample rows for `UpgradeTest` and a small test of the database rules.
4. Run all tests and compare with the run before the change.

## What changed
| File | Change |
| --- | --- |
| `backend/src/main/resources/db/migration/V4__room_booking.sql` | New tables `app_user` (with the columns for the lock after wrong passwords), `room` and `booking`. No overlapping bookings, unique active email and room name, no DELETE for the app |
| `backend/src/main/resources/db/migration/V5__first_rooms.sql` | Neem (4), Tulsi (8), Banyan (20) |
| `backend/src/test/resources/db/sample/V4.sql` | Sample rows in all three tables |
| `backend/src/test/java/com/wissen/product/data/RoomTablesTest.java` | New unit test |

V1 to V3 and the starter's tables are unchanged.

## How it was tested
- T-001 has no acceptance tests.
- All tests: 33 back-end tests pass, including `UpgradeTest` and the new `aRoomCannotHaveTwoBookingsAtTheSameTime` and `theAppCannotDeleteRooms`. 9 front-end tests pass.
- In this closed box, the 4 tests of `PasswordResetTest` fail with the plain command, also before my change, because Mockito can't attach to Java. The passing run loaded it at start-up: `JDK_JAVA_OPTIONS=-javaagent:<mockito-core 5.24.0 jar>`. No project file was changed for this.

## Risk
Low, as nothing reads the new tables yet. `btree_gist` has not been tried on Amazon RDS (ADR 3). If the database owner may not switch it on there, the app fails at its first start with an error naming the extension.

## Came back: the two `first` changes
Both are now in the files. `app/e2e/journey.spec.ts` line 36 is `test.skip(`, and `signIn` in `app/e2e/tour.mjs` has one "Sign in" click followed by the `header nav` wait. I may not edit these files and did not change them.

In this round I changed nothing under `app/` and ran all tests again: 33 back-end tests (with the Mockito setting above) and 9 front-end tests pass. The front-end tests ran from a temporary copy, because an empty `package.json` above `app/` in this closed box makes the command exit with an error. I did not run the browser journey or the screen tour.

Until T-002 is in, the screen tour cannot sign in, because the app still has the two-step sign-in.

## What I noticed
Nothing.
