# Architecture: Stockroom

## In short
Three pages and one new table in the app that exists. No new package, no new server.

## Parts
| Part | What it does |
| --- | --- |
| `backend/src/main/java/com/wissen/product/equipment/` | The items: rules, database, addresses |
| `frontend/src/features/equipment/` | The list, one item, the forms, and My equipment |

## Pages
| Page | Address after the # | For |
| --- | --- | --- |
| Equipment | `/equipment` | Admins |
| One item | `/equipment/<id>` | Admins |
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
| `GET /api/me/equipment` | `search`, `sort`, `down`, `page`, `size` | A page of the caller's own items | Everybody |

The person to give an item to is chosen from `GET /api/team`, which exists.
