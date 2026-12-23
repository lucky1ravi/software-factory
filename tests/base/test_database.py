"""The copy of the records in a real PostgreSQL."""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from conftest import RAVI, RUN, Bench

from factory import database
from factory.cli import main

PROGRAMS = next(iter(sorted(Path("/usr/lib/postgresql").glob("*/bin"))), None)
# PostgreSQL refuses to run as the administrator.
pytestmark = pytest.mark.skipif(
    PROGRAMS is None or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="No PostgreSQL that this user can start",
)


@pytest.fixture(scope="module")
def address(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    assert PROGRAMS
    data = tmp_path_factory.mktemp("db") / "data"
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    subprocess.run(
        [str(PROGRAMS / "initdb"), "-D", str(data), "-A", "trust", "-U", "factory"],
        check=True,
        capture_output=True,
    )
    control = [str(PROGRAMS / "pg_ctl"), "-D", str(data), "-w"]
    options = f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=''"
    started = [*control, "-o", options, "-l", str(data / "log"), "start"]
    subprocess.run(started, check=True, capture_output=True)
    yield f"postgresql://factory@127.0.0.1:{port}/postgres"
    subprocess.run([*control, "stop", "-m", "immediate"], check=True)
    shutil.rmtree(data, ignore_errors=True)


def count(address: str, table: str) -> int:
    with psycopg.connect(address) as connection:
        row = connection.execute(f"SELECT count(*) FROM {table}").fetchone()
    assert row
    return int(row[0])


def test_runs_are_copied_and_can_be_loaded_again(bench: Bench, address: str) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    state = bench.go()
    bench.people.approve(RUN, "gate-3", RAVI)
    bench.people.feedback(RUN, RAVI, "avoid", "builder", "Say less")
    states = bench.records.all()
    lessons = bench.engine.lessons.all()
    for _ in range(2):
        with psycopg.connect(address) as connection:
            database.load(connection, states, lessons)
    assert count(address, "runs") == 1
    assert count(address, "attempts") == len(state.attempts)
    assert count(address, "approvals") == 1
    assert count(address, "lessons") == 1
    assert count(address, "agent_numbers") >= 2
    assert count(address, "app_months") == 1


def test_the_command_copies_the_records(
    bench: Bench, address: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    bench.play({}, type="small_fix")
    bench.start("0043-more")
    monkeypatch.setenv("DATABASE_URL", address)
    assert main(["--records", str(bench.records.root), "db-load"]) == 0
    assert count(address, "runs") >= 1
    monkeypatch.delenv("DATABASE_URL")
    assert main(["--records", str(bench.records.root), "db-load"]) == 1
