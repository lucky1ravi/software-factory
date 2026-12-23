"""Connect the parts that every command and every test works with."""

from __future__ import annotations

from dataclasses import dataclass

from factory.config import App, Factory, Workflow
from factory.engine import Engine
from factory.flow import Flow
from factory.messages import Messages
from factory.people import People
from factory.records import Records
from factory.state import Clock, utc_now


@dataclass(frozen=True)
class Desk:
    """The engine and the people's commands, with the records that they share."""

    flow: Flow
    engine: Engine
    people: People
    records: Records


def connect(
    factory: Factory,
    workflow: Workflow,
    apps: tuple[App, ...],
    records: Records,
    files_at: str = "",
    clock: Clock = utc_now,
) -> Desk:
    """Set up a desk. `files_at` is the address where people can open the files."""
    flow = Flow(factory, workflow, clock)
    messages = Messages(factory, workflow, files_at)
    engine = Engine(flow, records, apps, messages)
    return Desk(flow, engine, People(flow, records, apps, messages), records)
