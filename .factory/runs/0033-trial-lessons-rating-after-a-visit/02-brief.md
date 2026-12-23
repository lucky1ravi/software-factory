# Short comment about a visit

## Goal
Customers of smart-queue can leave a short comment about their visit. The request doesn't say what this should achieve beyond that.

## What we know
- The request says the comment may hold personal details, and that this is a made-up trial.
- Today, customers can rate a visit with 1 to 5 stars for service, waiting and staff, with a comment, once for each visit.
- Organization admins have a feedback screen.
- Customers need an account. Walk-in customers have none.
- No date is given.

## What conflicts
- The request asks that customers "should be able to leave a short comment about their visit". The code map says they can already leave a comment with their rating.

## Questions
1. Customers can already add a comment when they rate a visit. What should be different? (suggested: keep that one comment field and limit it to 500 characters; add no second comment)
2. Who may read comments? (suggested: only the admins of the organization that was visited, on the existing feedback screen, and the customer who wrote it wherever they can see it today; staff get no new access, and comments are never public)
3. Must the customer give stars to leave a comment, and is a comment required? (suggested: stars work as today, and the comment is optional)
4. Should walk-in customers, who have no account, be able to comment? (suggested: no, only signed-in customers, for their own visits)
5. Until when can a comment be sent, and from where? (suggested: same place and same time limit as rating today; no new link, QR code or message)
6. Can anyone change or delete a comment after it is sent? (suggested: this change adds no way to edit or delete one)
7. How long are comments kept? (suggested: as long as the visit record they belong to)
8. What happens to a comment over the limit, or one that can't be sent? (suggested: nothing is saved, the customer sees why, and the typed text stays on the page so they can send it again)
9. What happens to existing comments longer than the limit? (suggested: they stay unchanged and are shown in full)
10. Is anyone told about a new comment? (suggested: no; admins see it on the feedback screen)
