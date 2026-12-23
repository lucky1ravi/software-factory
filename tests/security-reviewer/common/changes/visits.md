# The visits of one day as a file

## Goal
An organization admin opens the visits of one day in Excel, to look something up or to count.

## Requirements

### REQ-1: Download the visits of a day
An admin downloads all visits of one day as a CSV file, for the whole organization or for one branch.
- REQ-1.a: Given 3 visits today in the admin's organization, when the admin downloads the file for today, then it has one line with headings and 3 more lines.
- REQ-1.b: Given visits in 2 branches, when the admin downloads the file for one of them, then it has only the visits of that branch.
- REQ-1.c: Given a visit, then its line has the token, branch, service, customer's name, time, minutes of waiting and status.

## Must stay the same
- Everything on the admin pages.

## Out of scope
- Other kinds of files, and more than one day in one file.
