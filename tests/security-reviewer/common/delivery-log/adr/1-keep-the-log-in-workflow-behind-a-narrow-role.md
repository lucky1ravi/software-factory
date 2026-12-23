# 1. The log is a table of the workflow service, and a narrow database role reads it across companies

Status: proposed

## Context
Platform administrators need one list of the messages of all 40 companies, newest first (REQ-1). Today row-level security shows only one company's rows at a time, and each company must still see only its own data. Workflow sends all emails and SMS, so it knows the recipient, subject and result. Failure reports and the deletion after 90 days also work across companies.

## Decision
Workflow owns the new table `message_log`, with the usual row-level security. A new database role, `delivery_log`, may see all rows of this one table, and has no rights on any other table. Workflow switches to it only inside the transactions for the list, the details, the failure reports and the cleanup. The switch ends with the transaction. The list and the details also check that the person is a platform administrator.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| A database user that ignores row-level security | US$0.40 for its password | A mistake could show any company's notifications or other data | It opens far more than this page needs |
| Ask for each company's messages in turn, and merge them | US$0 | 40 queries for each page. Sorting and "Load more" get complicated | Safest for the data, but slower and easy to get wrong. The failure reports would still have to find the company |
| Keep the log in the identity service, next to the companies | US$0 | Recipients and subjects of residents are copied to a second service, and results arrive later | Identity has the names, but knows nothing about sending |

## Consequences
- Good: a mistake in the new code can reach only this one table.
- Good: no new password and no second set of connections.
- Bad: this is one more way around the separation of companies. It needs its own tests: a normal workflow query must still see only one company.
- Bad: the recipient and subject are now stored in one more place, for 90 days.
- Bad: the list needs identity for the company names. When identity is down, the page can't load.
