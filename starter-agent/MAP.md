# Product today

Product is new. It was made from the factory's starter kit for agents. It answers questions from the documents of one folder, and saves a note when a person agrees. None of its own features are built yet.

## What it does

- A person asks a question on the command line. The agent lists and reads documents, and answers.
- Saving a note is the only change it can make, and the person is asked first.
- A run stops after 10 turns or about US$0.50 (`limits.yaml`, which only a person changes).

## How it is built

- **Python**, in `agent/`: `loop.py` asks the model and runs tools and keeps the limits, `tools.py` says what a tool is, `documents.py` holds the example tools, `instructions.md` is what the model is told.
- **Scores:** `evals/cases/*.yaml` are tasks with what is expected. `attack: true` marks a case that tries to misuse the agent. `evals/run.py` runs them with the real model, which costs money.
- **Tests:** `tests/` use a stand-in for the model, so they need no key and no network.

## How a new feature is added

1. **A new tool** follows `documents.py`: a small schema, a check of every value, `changes=True` if it changes or sends anything, and unit tests that try to break out.
2. **Cases:** at least one ordinary case and, for anything that reads outside words or changes something, one attack case.
3. **Packages:** add the name to `requirements.in`, and both `requirements*.txt` are made again with `uv pip compile --generate-hashes`. A person does this.

## What it doesn't have yet

No screens, no sign-in, no web address and no AWS setup. It runs on one computer for one person. Ask for these as features.
