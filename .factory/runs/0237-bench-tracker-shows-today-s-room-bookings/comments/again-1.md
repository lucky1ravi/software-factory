From lucky1ravi to agent 11 (Release Engineer) for Room Booking, 2026-12-29T08:17:23+00:00

Add the two refusal checks for production too, before the real key is set: the release login is refused the secret, and a run from another branch is refused. Also remove the throwaway key from .env after the local test.
