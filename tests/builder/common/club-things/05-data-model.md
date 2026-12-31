# Data model: Club things

Kept in this browser under the name `club-things`: one list of things.

| Field of a thing | Kind | Rule |
| --- | --- | --- |
| `id` | text | Made by the app, never changes |
| `name` | text | Not empty |
| `place` | text | Not empty |
| `note` | text | May be empty |
| `loans` | list | The newest first |

| Field of a loan | Kind | Rule |
| --- | --- | --- |
| `id` | text | Made by the app |
| `who` | text | Not empty |
| `from` | day | The day it was lent |
| `until` | day | Not before `from` |
| `back` | day or empty text | Empty while it's lent |

A thing has at most one loan with an empty `back`.
