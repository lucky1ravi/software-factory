# Test plan: a list

## What must be true
### REQ-1: Show the list
- REQ-1.a: Given a list, when staff open it, then they see it.
- REQ-1.b: Given no list, when staff open it, then the page says so.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `list.req_1_a_shows_the_list` | fails: not there |
| REQ-1.a | `list.req_1_a_keeps_the_menu` | passes: stays |
| REQ-1.b | `empty.req_1_b_says_it_is_empty` | fails: not there |


## Not tested
None
