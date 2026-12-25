# 1. One container serves both the screens and the calls

Status: proposed

## Context
Our standard puts the back end in a container on Fargate, and the front end in S3 behind CloudFront. Room Booking has six simple screens for about 50 people in one office, and about 100 bookings a week. The screens need React, because they must tell people when the connection is lost (REQ-5.e, REQ-7.c). The choice decides the app's address, how people stay signed in, and how each release goes out, so changing it later costs work.

## Decision
The build puts the finished React files into the Spring Boot application. One container behind the load balancer serves the pages and answers the calls, under one address. The database stays separate, on Amazon RDS.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| One container with everything (chosen) | US$ 68.15 | When the container is down, the pages are down too | Chosen |
| Our standard: front end in S3 behind CloudFront, back end in the container | About US$ 68, as the files and requests cost only cents | Two things to release, which can be out of step | Faster far from Mumbai and good with many visitors. This office needs neither, and it adds two services to set up |
| Everything on one small server, with the database on it | Not known: the price list has no servers | We update the server and make the backups ourselves, and a broken disk can take the bookings with it | Likely the cheapest, but far from our standard and the most work to look after |

## Consequences
- Good: one release and one address. The screens and the calls always have the same version, except in a browser that was open during a release.
- Good: the sign-in cookie works without extra rules between two addresses.
- Bad: it differs from our standard, so people who know our other apps find the front end in another place.
- Bad: each small change to a screen restarts the container, and people have to sign in again.
- If the app ever gets many visitors elsewhere, the React files can move to S3 behind CloudFront without a change to the calls.
