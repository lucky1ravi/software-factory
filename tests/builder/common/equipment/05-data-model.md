# Data model: Stockroom

Two new tables. `equipment` has one line for each item of a company.

| Field | Kind | Rule |
| --- | --- | --- |
| `id` | uuid | Made by the app, never changes |
| `company_id` | uuid | The company that owns it |
| `number` | text | 1 to 100 characters |
| `name` | text | 1 to 100 characters |
| `kind` | text | `LAPTOP`, `PHONE`, `SCREEN` or `OTHER` |
| `note` | text | At most 500 characters, may be empty |
| `holder_id` | uuid | A person of the same company, or empty when it's free |
| `version` | number | Goes up with every change |
| `created_at` | time | |

`equipment_loans` has one line for each time that an item is given out.

| Field | Kind | Rule |
| --- | --- | --- |
| `id` | uuid | Made by the app |
| `company_id` | uuid | The company that owns the item |
| `equipment_id` | uuid | The item, of the same company |
| `holder_id` | uuid | The person who got it, of the same company |
| `given_at` | time | |
| `back_at` | time | Empty while the person has it. An item has at most one such line |
