# A login lasts 8 hours

## Why
A login lasted 12 hours, which is longer than a working day.

## Plan
1. Change the default from 12 to 8 hours, in the settings and in the code.

## What changed
| File | Change |
| --- | --- |
| `application.yml` | `app.jwt.expiry-hours` is 8 |
| `JwtService.java` | The value without a setting is 8 too |

## How it was tested
All 32 Java tests pass.

## Risk
Low. Logins from before the release keep their 12 hours. An installation that sets `APP_JWT_EXPIRY_HOURS` keeps its own value.

## What I noticed
Nothing.
