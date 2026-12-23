# How we write code: Python

Use only what the app already has.

## Format and tools
- Black (88 characters), isort in the Black profile, and Ruff, unless the app uses something else.
- Modern syntax: `X | Y`, `list[str]`, `match`.

## Types
- Every function has types for its parameters and its result.
- Write `X | None` where nothing is a possible value.

## Data
- Data with a fixed shape goes into a dataclass (`frozen=True` if it mustn't change) or a Pydantic model, not a plain dict.
- Never use a list, dict or object as a default value of a parameter.

## Errors
- Catch specific exceptions. `except Exception` only at the outer edge, such as a request handler. Never a bare `except:`.
- Define your own exception class for a failure that a caller may want to handle.
- When you raise again with more words, use `raise NewError(...) from error`.

## Logging
- Use `logging`, set up once where the program starts. No `print`.

## Tests
- pytest with fixtures, and `@pytest.mark.parametrize` for many inputs.
- Test what a function promises, not how it does it.

## Style
- f-strings, `with` for files and connections, no `import *`, and no shared state in module variables.
