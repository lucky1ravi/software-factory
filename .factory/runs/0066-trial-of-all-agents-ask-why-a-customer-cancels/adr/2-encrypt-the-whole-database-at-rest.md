# 2. A live installation encrypts the whole database and its backups, not single columns

Status: proposed

## Context
On an installation that real customers use, reason and note must be encrypted while sent and stored, backups included (REQ-4.c, REQ-4.d, P6). A person must still be able to correct or erase them outside the app (REQ-5.f). No live installation is described today. Our standard is AWS in Mumbai.

## Decision
A live installation switches on the database's storage encryption (on Amazon RDS, `storage_encrypted`), which covers its backups and snapshots. Elsewhere it uses an encrypted disk, and encrypted backups. Browsers reach the app only over HTTPS, the app refuses a reason or note sent without it (`APP_REQUIRE_HTTPS_FOR_REASONS` is `true`, which is also what Docker Compose passes when nothing is set), and the app connects to the database with TLS. The installation notes in `docs/` list these as conditions for going live, and someone checks them before real customers use the feature.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| The app encrypts reason and note itself, key in Secrets Manager | US$0.40 | A lost key loses the data | More code, and correcting a note by hand needs a special tool |
| PostgreSQL `pgcrypto` for the two columns | 0 | The key travels in queries and may reach database logs | H2 doesn't have it, and the key still needs care |

## Consequences
- Good: no encryption code and no key to manage. It also protects the rest of the personal data.
- Bad: anyone with access to the running database can read the notes.
- Bad: the app can't check the storage setting itself. An existing unencrypted RDS database must be copied to an encrypted one, with a short stop.
