# Penetration test by people, before a client uses a product

Programs check every change: code and package scans, the Security Reviewer, and a passive scan
of staging. None of them replaces a person who tries to break in. Do this test before the first
client use of a product, and again after a change to sign-in, payments or who sees what.

## Before the test

- Choose a tester or firm that did not build the product. In India, a CERT-In empanelled
  auditor is often asked for.
- Get written permission: from you, the client, and the cloud account's owner. Name the
  addresses, the dates, the hours and who to call.
- Test a copy that looks like production (staging), with made-up data only. Never real people's
  data.
- Give the tester: the design (`05-architecture.md`), the security review, the list of parts
  (`parts-<commit>`), the scan report, and one account for each role in two companies.

## What to test

1. Sign-in: guessing passwords, sessions that don't end, password reset.
2. Who sees what: one company reading or changing another's records, a user doing an
   administrator's work, guessing record numbers.
3. What goes in: SQL and script injection, file uploads, very large input.
4. The server and cloud: open ports, default settings, secrets in pages or logs, what the
   release role may do.
5. Money and limits, where the product has them.
6. For a product with an AI part: orders hidden in text or files, and data it gives away.

## After it

- Each finding gets a severity (`.factory/severity.md`) and becomes a request to the factory,
  most serious first. Nothing serious stays open at launch.
- The tester tries the fixes again and gives a short letter for the client.
- A serious finding that the factory's checks should have caught becomes a lesson or a scan
  rule.
