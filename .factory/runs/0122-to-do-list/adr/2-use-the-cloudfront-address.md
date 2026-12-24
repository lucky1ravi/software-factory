# 2. Use the address that CloudFront gives the page

Status: proposed

## Context
The page needs a web address (REQ-12), and no requirement names one. The browser ties the saved tasks to the exact address. If the address changes after the first use, the page at the new address starts with an empty list. The old tasks stay behind at the old address, and there is no export to move them.

## Decision
The page uses the address of its CloudFront distribution (`https://….cloudfront.net`) for good. Terraform is set to refuse the deletion of this distribution, because a new one gets another address.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| CloudFront address (chosen) | 0 | Hard to remember, and bound to this distribution | |
| A name under a domain that the company already has | 0.50 if it needs its own Route 53 zone, otherwise 0 | Needs the domain owner's help. The tasks depend on keeping that name | Nobody asked for it, and no file names a domain. A good choice if you want a readable name or may change the host |
| A new domain | 0.50, plus a yearly fee that isn't in our price list | If the domain isn't renewed, the tasks are out of reach | More cost and upkeep without a requirement |

## Consequences
- Good: nothing to buy, renew or set up, and HTTPS is included.
- Bad: the address is long and has to be saved as a bookmark.
- Bad: a later move to an own name or another host leaves all saved tasks behind. If you want your own name, decide it before the first use.
