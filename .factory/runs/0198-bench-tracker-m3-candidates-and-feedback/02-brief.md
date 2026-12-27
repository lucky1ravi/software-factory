# Bench Tracker M3: candidates and feedback

## Goal
Recruiters and admins move candidates through hiring for a position. Recruiters, delivery managers and admins record interview feedback, so hiring decisions are kept in one place.

## What we know
- A candidate has a made-up name, work email, one position and a stage: applied, screened, interview, offer, joined or rejected. A new one starts at applied.
- A candidate can be added only to a position with status "open". A person considered for two positions is added once for each.
- Recruiters and admins add and edit candidates and move them to any stage, also back. Delivery managers only view them.
- All three roles read and add feedback (author, date, yes/unsure/no, note). A candidate can have several. Only the author edits one.
- Setting a candidate to joined asks whether to mark the position filled.
- The list is filtered by position and stage, and downloads as CSV without feedback notes. All three roles may download it (product plan). A position shows its candidates.
- Candidates and feedback are never deleted. Every change goes into the change log, which only admins read and which will repeat interview notes (product plan).
- The note field warns against health, salary and identity numbers. CSV formula protection works as it does for existing downloads.
- Personal data duties P4 (asking to erase) and P5 (a date for deleting) are not met, because nothing is deleted. The plan accepts this for made-up data only. It must be solved before real data is used.

## Questions
1. When a candidate is set to joined, when should the app ask to mark the position filled? The stage is saved whatever the reply. (suggested: When the position is open or on hold)
2. A joined candidate is moved to another stage while the position is filled. What happens to the position? (suggested: Nothing; its status is changed on the position itself)
3. May stages still change when the position is on hold, filled or cancelled, including a second candidate set to joined? (suggested: Yes, any stage; other candidates and the position stay as they are)
4. Can a candidate's position be changed by editing, for example after a wrong pick? (suggested: Yes, to another open position; stage and feedback go with the candidate)
5. May the same work email be added twice to one position? Capitals are ignored. (suggested: No, it is refused)
6. What are the rules for feedback? (suggested: Date is the interview day, preset to today in India and never in the future; note required, up to 2,000 characters; the author can edit date, recommendation and note at any time)
7. How should the list and its CSV look? (suggested: Newest added first, 50 per page, one position and one stage filter; CSV has all filtered matches with name, work email, position code name, position title and stage, and no feedback)
