# Keep one failure small

## Goal
When one part of PropertyOS fails, everything else goes on, and the support team finds out quickly what happened. Last month, a slow billing service took down the whole app for 40 minutes.

## Users
- Staff, owners and residents: go on working while one part fails.
- Support team: finds the cause.

## Requirements

### REQ-1: Contain a failing service
When one service is slow or down, only the features that need it stop working.
- Source: 00-request.md, "one slow service took everything down"
- Screen: no
- REQ-1.a: Given that billing doesn't answer, when a leasing agent opens the listings, then they open as usual in under 2 seconds.
- REQ-1.b: Given that billing needs 30 seconds for each answer, when 200 people open pages that show a balance, then these pages open without the balance in under 3 seconds, and all other pages open as usual.
- REQ-1.c: Given that billing works again, when 1 minute has passed, then the balance shows again, and nobody had to do anything.

### REQ-2: Never do something twice
A call that failed or was slow never makes a payment, a lease or a message twice.
- Source: 00-request.md, "nobody may pay twice"
- Screen: no
- REQ-2.a: Given a payment call that gets no answer, when the time for it is over, then the payment isn't sent again by itself.
- REQ-2.b: Given a read of a lease that fails once, when the next try works, then the page shows the lease, and the user notices nothing.

### REQ-3: Replace only what is broken
A container is replaced only when it's broken itself. In last month's outage, all containers were replaced at once, because the database was away for 20 seconds.
- Source: 00-request.md, "then everything restarted at the same time"
- Screen: no
- REQ-3.a: Given that the database is away for 20 seconds, when it's back, then no container was replaced.
- REQ-3.b: Given that billing is down, when leasing is checked, then leasing stays in use.
- REQ-3.c: Given a service whose program hangs, when 2 minutes have passed, then its container was replaced.
- REQ-3.d: Given one leasing container that can't reach the database while a second one can, when a user opens a listing, then the second one answers.

### REQ-4: Follow one click through all logs
The support team finds everything that one click of a user caused, in the logs of all services, with one search.
- Source: 00-request.md, "we searched eight logs by hand"
- Screen: no
- REQ-4.a: Given an error page with a number on it, when support searches the logs for this number, then they see the lines of every service that took part.
- REQ-4.b: Given a caller who sends a made-up number with line breaks in it, when it's logged, then it can't add false lines to the log.

## Must stay the same
- Everything that users see while all services work.

## Out of scope
- More copies of each service.
- An alarm for the team at night.

## Later
- None
