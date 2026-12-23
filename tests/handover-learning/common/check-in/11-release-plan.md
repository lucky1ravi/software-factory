# Release: Check-in opens 90 minutes before

## In short
Check-in opens 90 minutes before an appointment instead of 60. The risk is low, and going back is starting the old version.

## What people notice
- Customers with an appointment can check in half an hour earlier.

## Before
- [ ] Check whether the installation sets `APP_APPOINTMENTS_CHECKIN_BEFORE_MINUTES`. That value counts, and this release changes nothing then.

## Steps
1. Outside opening hours, stop the app and start the new version with `docker compose up --build -d`. The login page opens at port 8080.

## Database
No change

## Servers
No change

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Check-ins | Customers check in up to 90 minutes before | Check-ins fail |

## Undo
1. Start the old version in the same way. It takes a few minutes, and nothing is lost.

## Afterwards
- Nothing
