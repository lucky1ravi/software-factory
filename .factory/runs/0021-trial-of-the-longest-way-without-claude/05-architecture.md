# Design: a list

## In short
The list gets a page. It costs US$15.33 more a month.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| leasing | Has homes | Also has the list |

## Main flow
```mermaid
sequenceDiagram
  Staff->>App: Open the list
```

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/list` | Staff | Reads the list | 403 for anyone else | REQ-1 |

## Easy to get wrong
- **An empty list:** the page says so.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Open the list | 95% of calls in under 500 ms | Load test |

## What I assumed
- 100 staff.

## Not needed now
- A cache.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The call that reads the list |
