# Release: A login ends after 8 hours

## In short
A login lasts 8 hours instead of 12. The risk is low, and going back is starting the old version.

## What people notice
- Everyone has to log in again after 8 hours.

## Before
- [ ] Check whether the installation sets `APP_JWT_EXPIRY_HOURS`. That value counts, and this release changes nothing then.

## Steps
1. Outside opening hours, stop the app and start the new version with `docker compose up --build -d`. The login page opens at port 8080.

## Database
No change

## Servers
No change

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Logins on the next morning | Staff log in once | People are logged out during the day after less than 8 hours |

## Undo
1. Start the old version in the same way. It takes a few minutes, and nothing is lost.

## Afterwards
- Nothing
