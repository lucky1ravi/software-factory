# A note for the staff

## Goal
A customer adds a short note when taking a token, and the staff of that branch see it at the counter.

## Requirements

### REQ-1: Add a note
A customer can add a note of at most 200 characters when taking a token. It's optional.
- REQ-1.a: Given an open branch, when a customer takes a token with the note "I need a wheelchair", then the staff at the counter see that text next to the customer's name.
- REQ-1.b: Given an open branch, when a customer takes a token without a note, then nothing else changes.
- REQ-1.c: Given a note of 201 characters, when the customer takes a token, then it's refused with a reason.

## Must stay the same
- The display board shows token numbers only.
- Walk-in customers.

## Out of scope
- Changing a note later.
