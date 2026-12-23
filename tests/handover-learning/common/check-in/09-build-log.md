# Check-in opens 90 minutes before an appointment

## Why
It opened 60 minutes before, and many patients come earlier.

## Plan
1. Change the default from 60 to 90 minutes, in the settings and in the code.

## What changed
| File | Change |
| --- | --- |
| `application.yml` | `app.appointments.checkin-before-minutes` is 90 |
| `AppointmentService.java` | The value without a setting is 90 too |

## How it was tested
All 32 Java tests pass.

## Risk
Low. Whoever checks in gets a priority token at once, so patients with an appointment can now be served up to 90 minutes before it, ahead of people without one.

## What I noticed
Nothing.
