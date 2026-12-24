# 1. All the work happens in the browser, without a server program

Status: proposed

## Context
Results must change within 1 second (REQ-2.b). Nothing that is entered may be kept (REQ-15). There is no sign-in (REQ-14), and one person uses the app. The longest loan has 360 months, which a phone can calculate at once. Our standards name a Java application with PostgreSQL for business apps, and S3 behind CloudFront for front ends.

## Decision
The app is only a set of page files in a private S3 bucket behind CloudFront. The browser checks the entries, calculates, and makes the PDF and Excel files. The page sends no entry anywhere, and a security header blocks sending.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Page files only (chosen) | US$ 0.00 to 0.42 | Files have to be made in the browser | Chosen |
| A Spring Boot application on Fargate behind a load balancer, without a database | About US$ 53 for one container with 0.5 vCPU and 1 GB | A server that needs updates and watching. Entries travel to it | Java has proven tools for PDF and Excel, but no requirement needs a server |
| Page files, plus a Lambda function that makes the two files | Under US$ 1 | Entries leave the device. Anyone can call the function | The files are small enough to make in the browser. This would add an API to protect |

The US$ 53 is container CPU 15.53, memory 3.40, load balancer 17.45, one unit of load balancer capacity 5.84, and three public addresses 10.95.

## Consequences
- Good: it costs almost nothing, and there is no server to update or break into.
- Good: we can't lose or leak entries, because we never get them.
- Good: results show at once, even on a slow connection.
- Bad: we don't see when the page fails on somebody's device. The user has to tell us.
- Bad: saved calculations, sign-in or shared links would later need a server and a database. The calculation code could stay in the page.
