# How we write code: every language

These are Ravindra's coding standards. In a file that exists, its own style comes first. Where the app doesn't follow a rule yet, keep to the rule in new code, and don't rewrite old code for it.

## In every language

- **Handle errors explicitly.** Never silently swallow an exception/error. Catch specific types, not everything. If you catch something you can't meaningfully handle, let it propagate or re-raise with added context — don't catch-and-ignore.
- **Comment the "why," not the "what."** Code should be readable enough that comments restating what a line does are unnecessary. Reserve comments for non-obvious reasoning, trade-offs, or warnings a future reader needs.
- **One responsibility per function/method.** If describing what a function does requires the word "and," that's a sign to split it.
- **No dead code.** Don't leave commented-out code, unused imports, or placeholder functions in delivered code.
- **Never hardcode secrets.** Credentials, API keys, and connection strings come from environment variables or a secrets manager — never inline, never committed.
- **Validate and sanitize external input.** Anything crossing a trust boundary (user input, API payloads, file uploads) gets validated before use.
- **Write tests for non-trivial logic.** Not for the sake of a coverage number — cover business logic and edge cases, not trivial getters/setters/pass-throughs.
- **Prefer composition over inheritance** when both would reasonably work.
- **Fail loudly, don't fail silently.** Don't let a bug hide behind a default value or an empty catch block.

## Data that is already there

- A database change that exists is never edited. Add a new one.
- A new change must work on a database that has rows in it, and keep them: give a new column a default or allow it to be empty, and fill it before you require it.
- Removing or altering data needs a requirement that asks for it.

## Security

The control program checks every change for unsafe code, passwords and keys written into the code, weak packages and licences. A serious finding comes back to be put right.

- Read passwords, keys and addresses from the settings or a secrets store.
- Give a database, a shell or a page values as values. Never paste them into the command as text.
- Check who the person is and what they may do on the server, for every request that reads or changes data.
- Never write personal data, passwords or tokens into logs.
- A new package needs a reason. Take a well-known one that is still looked after.
