"""A copy of the factory's records in PostgreSQL, for searching and reporting.

The records in Git stay the truth: they keep their whole history and no agent can
reach them. This copy can be thrown away and loaded again at any time. It needs the
extra package "db".
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from factory.lessons import Lesson
from factory.state import RunState

if TYPE_CHECKING:
    import psycopg

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  run_id text PRIMARY KEY, app text, type text, size text, status text NOT NULL,
  waiting_for text, started_by text NOT NULL, started_at timestamptz NOT NULL,
  source text NOT NULL, client_work boolean NOT NULL, spent_usd numeric NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
  run_id text NOT NULL REFERENCES runs ON DELETE CASCADE, number int NOT NULL,
  agent text NOT NULL, task text, started_at timestamptz NOT NULL,
  ended_at timestamptz, outcome text, usd numeric NOT NULL, turns int NOT NULL,
  problems text[] NOT NULL, PRIMARY KEY (run_id, number)
);
CREATE TABLE IF NOT EXISTS approvals (
  run_id text NOT NULL REFERENCES runs ON DELETE CASCADE, number int NOT NULL,
  gate text NOT NULL, task text, approved_by text NOT NULL,
  approved_at timestamptz NOT NULL, PRIMARY KEY (run_id, number)
);
CREATE TABLE IF NOT EXISTS events (
  run_id text NOT NULL REFERENCES runs ON DELETE CASCADE, number int NOT NULL,
  at timestamptz NOT NULL, by_whom text NOT NULL, what text NOT NULL,
  PRIMARY KEY (run_id, number)
);
CREATE TABLE IF NOT EXISTS lessons (
  id text PRIMARY KEY, agent text NOT NULL, app text, kind text NOT NULL,
  status text NOT NULL, rule text NOT NULL, taught_by text NOT NULL,
  taught_at timestamptz NOT NULL, run_id text NOT NULL, repeats int NOT NULL
);
CREATE OR REPLACE VIEW agent_numbers AS
  SELECT agent, count(*) AS tries,
         count(*) FILTER (WHERE outcome = 'passed') AS passed,
         count(*) FILTER (WHERE outcome = 'failed') AS sent_back,
         count(*) FILTER (WHERE outcome = 'broken') AS crashed,
         round(sum(usd), 2) AS usd
  FROM attempts WHERE outcome IS NOT NULL GROUP BY agent;
CREATE OR REPLACE VIEW app_months AS
  SELECT coalesce(app, '(new)') AS app, date_trunc('month', started_at) AS month,
         count(*) AS runs, count(*) FILTER (WHERE status = 'done') AS done,
         round(sum(spent_usd), 2) AS usd
  FROM runs GROUP BY 1, 2;
"""


def load(
    connection: psycopg.Connection[Any],
    runs: Sequence[RunState],
    lessons: Sequence[Lesson],
) -> None:
    """Replace what the database holds about these runs, all or nothing."""
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(SCHEMA)
        for state in runs:
            _load_run(cursor, state)
        cursor.execute("DELETE FROM lessons")
        cursor.executemany(
            "INSERT INTO lessons VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            [
                (
                    one.id,
                    one.agent,
                    one.app,
                    one.kind,
                    one.status,
                    one.text,
                    one.by,
                    one.at,
                    one.run_id,
                    one.repeats,
                )
                for one in lessons
            ],
        )


def _load_run(cursor: psycopg.Cursor[Any], state: RunState) -> None:
    cursor.execute("DELETE FROM runs WHERE run_id = %s", (state.run_id,))
    waiting = state.waiting.kind if state.waiting else None
    cursor.execute(
        "INSERT INTO runs VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            state.run_id,
            state.app,
            state.type,
            state.size,
            state.status,
            waiting,
            state.started_by,
            state.started_at,
            state.source,
            state.client_work,
            state.spent_usd,
        ),
    )
    cursor.executemany(
        "INSERT INTO attempts VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        [
            (
                state.run_id,
                number,
                a.agent,
                a.task,
                a.started_at,
                a.ended_at,
                a.outcome,
                a.usd,
                a.turns,
                a.problems,
            )
            for number, a in enumerate(state.attempts, 1)
        ],
    )
    cursor.executemany(
        "INSERT INTO approvals VALUES (%s,%s,%s,%s,%s,%s)",
        [
            (state.run_id, number, a.gate, a.task, a.by, a.at)
            for number, a in enumerate(state.approvals, 1)
        ],
    )
    cursor.executemany(
        "INSERT INTO events VALUES (%s,%s,%s,%s,%s)",
        [
            (state.run_id, number, e.at, e.by, e.what)
            for number, e in enumerate(state.log, 1)
        ],
    )
