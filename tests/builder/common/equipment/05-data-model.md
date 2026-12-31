# Data model: Stockroom

One new table, `equipment`, with one line for each item of a company.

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
