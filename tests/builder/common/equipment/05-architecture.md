# Architecture: Stockroom

## In short
Four pages and two new tables in the app that exists. No new package, no new server.

## Parts
| Part | What it does |
| --- | --- |
| `backend/src/main/java/com/wissen/product/equipment/` | The items: rules, database, addresses |
| `frontend/src/features/equipment/` | The overview, the list, one item, the forms, and My equipment |

## Pages
| Page | Address after the # | For |
| --- | --- | --- |
| Overview | `/overview` | Admins |
| Equipment | `/equipment` | Admins |
| One item | `/equipment/<id>`, and `/equipment/<id>/history` for who had it | Admins |
| My equipment | `/my-equipment` | Everybody |

## Calls
An **item** is `{id, number, name, kind, note, version, holderId, holder}`. `kind` is `LAPTOP`, `PHONE`,
`SCREEN` or `OTHER`. `holder` is the name of the person. Without one, `holderId` and `holder` are `null`.

| Call | Gets | Answers | For |
| --- | --- | --- | --- |
| `GET /api/equipment/page` | `search`, `view` (`all`, `free`, `out`), `kind`, `sort` (`NUMBER`, `NAME`), `down`, `page`, `size` | A page of items, as the team's list does | Admins |
| `POST /api/equipment` | `{number, name, kind, note}` | 201 `{id}` | Admins |
| `GET /api/equipment/{id}` | | The item | Admins |
| `PUT /api/equipment/{id}` | `{number, name, kind, note, version}` | The item | Admins |
| `POST /api/equipment/{id}/give` | `{userId}` | 204 | Admins |
| `POST /api/equipment/{id}/take-back` | | 204 | Admins |
| `GET /api/equipment/{id}/history` | `search`, `page`, `size` | A page of `{id, holder, from, until}`, the newest first. `until` is `null` while the person has it | Admins |
| `GET /api/equipment/overview` | | `{all, out, months}` | Admins |
| `GET /api/me/equipment` | `search`, `sort`, `down`, `page`, `size` | A page of the caller's own items | Everybody |

`months` are the last 12 months, the oldest first and the running one last, such as `{"month": "2026-12", "given": 4}`.
`given` counts every time that an item was given out. A month without any has 0. A month begins at midnight UTC.

The person to give an item to is chosen from `GET /api/team`, which exists.
