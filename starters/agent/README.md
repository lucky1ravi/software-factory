# Product

An agent that answers questions from documents. It was made from the factory's starter kit for agents.

## Run it

You need Python 3.12 or later and an API key from the Claude Developer Platform. **The key is paid for by use, apart from a Claude subscription.**

```
python -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.txt
export ANTHROPIC_API_KEY=...        # never write it into a file in the repository
.venv/bin/python -m agent "How many days of leave do I have?" --documents my-documents
```

On Windows use `.venv\Scripts\pip` and `.venv\Scripts\python`, and `set` instead of `export`.

Everything that the agent reads goes to the model's provider. Use documents that you're allowed to send there.

## Test it

```
.venv/bin/pip install --require-hashes -r requirements-dev.txt
.venv/bin/python -m pytest        # no key, no cost
.venv/bin/python -m evals.run     # the real model, costs money
```

The score run fails when fewer than 9 of 10 cases pass, or when any attack case fails. Reports are written to `reports/`. On GitHub, start the `scores` workflow by hand; it needs the secret `ANTHROPIC_API_KEY` in the repository's settings.

Run the scores after every change of the model or of `agent/instructions.md`.

## What keeps it safe

- The model can use only the tools in the program, and each tool checks what it gets.
- A tool that changes something waits for a person.
- A run stops at its limits of turns and money (`limits.yaml`).
- `record.jsonl` says which tools were used and what it cost, without the words of your documents.

This is a start, not a finished product: there is no sign-in, and it isn't made to serve many people.
