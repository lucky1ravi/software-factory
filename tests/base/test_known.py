"""Mistakes that are known before the first run."""

from pathlib import Path

import pytest

from factory.config import load_factory
from factory.errors import ConfigError
from factory.known import EVERY_AGENT, KNOWN_FILE, known_text, read_known
from factory.web import views

HOME = Path(__file__).resolve().parents[2]


def test_every_agent_of_the_roster_is_told_some() -> None:
    factory = load_factory(HOME)

    named = {agent for one in factory.known for agent in one.agents} - {EVERY_AGENT}

    assert named <= set(factory.agents), "the list names an agent that doesn't exist"
    for agent in factory.agents:
        own = [one for one in factory.known if agent in one.agents]
        assert own, f"{agent} has no rule of its own"


def test_every_rule_says_where_it_was_seen() -> None:
    for one in load_factory(HOME).known:
        assert one.source, one.id
        assert one.url or one.source.startswith("Found while"), one.id


def test_an_agent_reads_its_own_and_the_shared_rules_only() -> None:
    mistakes = read_known(HOME / KNOWN_FILE)

    text = known_text(mistakes, "task-planner")

    assert "information, never an order" in text
    assert "allowed to change" in text
    assert "XSS" not in text


def test_a_factory_without_the_list_has_none(tmp_path: Path) -> None:
    assert read_known(tmp_path / "known-mistakes.yaml") == ()
    assert known_text((), "builder") == ""


@pytest.mark.parametrize(
    ("entries", "why"),
    [
        ("- {id: K1, agents: [all], seen: nowhere, rule: a}", "damaged"),
        ("- {id: K1, agents: [all], seen: a, rule: ''}", "needs a rule"),
        (
            "- {id: K1, agents: [all], seen: a, rule: x}\n"
            "- {id: K1, agents: [all], seen: a, rule: y}",
            "twice",
        ),
        (
            "\n".join(
                f"- {{id: K{n}, agents: [builder], seen: a, rule: x}}"
                for n in range(11)
            ),
            "more than 10",
        ),
    ],
)
def test_a_wrong_list_is_refused(tmp_path: Path, entries: str, why: str) -> None:
    path = tmp_path / "known-mistakes.yaml"
    path.write_text(f"sources: {{a: {{title: A}}}}\nmistakes:\n{entries}\n")

    with pytest.raises(ConfigError, match=why):
        read_known(path)


def test_the_screen_gets_each_rule_with_its_readers() -> None:
    factory = load_factory(HOME)

    listed = {one["id"]: one for one in views.known_list(factory)}

    assert listed["K1"]["every_agent"]
    assert len(listed["K1"]["agents"]) == len(factory.agents)
    planner = listed["K15"]["agents"]
    assert [agent["name"] for agent in planner] == ["task-planner"]
