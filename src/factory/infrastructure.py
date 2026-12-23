"""Fixed rules about servers, databases and networks, on a plan that Terraform made.

`terraform show -json` prints such a plan. It can hold passwords, so only the kind and
the name of each resource leave this module.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory.errors import RecordError

# What keeps data, or what the rest finds each other by. Nobody gets these back.
PRECIOUS = (
    "aws_backup_",
    "aws_cloudfront_distribution",
    "aws_cognito_user_pool",
    "aws_db_",
    "aws_docdb_",
    "aws_dynamodb_table",
    "aws_ebs_volume",
    "aws_ecr_repository",
    "aws_ecs_cluster",
    "aws_efs_",
    "aws_elasticache_",
    "aws_kms_key",
    "aws_lb",
    "aws_nat_gateway",
    "aws_opensearch_domain",
    "aws_rds_",
    "aws_route53_zone",
    "aws_s3_bucket",
    "aws_secretsmanager_secret",
    "aws_service_discovery_",
    "aws_subnet",
    "aws_vpc",
)
# Actions that change nothing.
QUIET = (["no-op"], ["read"])
WEB_PORTS = {80, 443}
ANYONE = {"0.0.0.0/0", "::/0"}
Change = Mapping[str, Any]


@dataclass(frozen=True)
class ServerPlan:
    """What a change does to the servers, such as "replace aws_ecs_service.web"."""

    changes: tuple[str, ...] = ()
    dangers: tuple[str, ...] = ()


def read_plan(path: Path) -> list[Change]:
    """The planned changes, without the resources that stay as they are."""
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
        changes = plan["resource_changes"]
        return [one for one in changes if one["change"]["actions"] not in QUIET]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        raise RecordError(f"The plan for the servers can't be read: {error}") from error


def judge(changes: Iterable[Change]) -> ServerPlan:
    """What happens to each resource, and what nobody may do without knowing it."""
    listed = list(changes)
    return ServerPlan(
        changes=tuple(f"{_action(one)} {one['address']}" for one in listed),
        dangers=tuple(text for one in listed for text in _dangers(one)),
    )


def _dangers(one: Change) -> Iterator[str]:
    kind, name = one["type"], one["address"]
    before = one["change"].get("before") or {}
    after = one["change"].get("after") or {}
    action = _action(one)
    if action in ("delete", "replace") and kind.startswith(PRECIOUS):
        yield f"It would {action} {name}. What is in it, or what uses it, is lost."
    if action == "delete":
        return
    if any(_allows_everything(text) for text in _policies(after)):
        yield f"{name} gives the right to do everything with everything."
    for port in _open_ports(kind, after):
        yield f"{name} opens port {port} to the whole internet."
    if after.get("publicly_accessible") and not before.get("publicly_accessible"):
        yield f"{name} would be reachable from the internet."
    if before.get("deletion_protection") and not after.get("deletion_protection"):
        yield f"{name} would lose its protection against being deleted."


def _action(one: Change) -> str:
    actions: Sequence[str] = one["change"]["actions"]
    return "replace" if len(actions) == 2 else actions[0]


def _policies(after: Mapping[str, Any]) -> Iterator[str]:
    """The texts of access rules, which Terraform keeps as JSON in JSON."""
    for name in ("policy", "assume_role_policy"):
        if isinstance(after.get(name), str):
            yield after[name]
    for inline in after.get("inline_policy") or []:
        yield inline.get("policy") or ""


def _allows_everything(policy: str) -> bool:
    try:
        statements = json.loads(policy)["Statement"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return False
    return any(
        one.get("Effect") == "Allow"
        and "*" in _as_list(one.get("Action"))
        and "*" in _as_list(one.get("Resource"))
        for one in _as_list(statements)
    )


def _open_ports(kind: str, after: Mapping[str, Any]) -> Iterator[str]:
    """The ports that a rule opens to everyone, except those of a website."""
    rules: list[Mapping[str, Any]] = []
    if kind == "aws_security_group":
        rules = after.get("ingress") or []
    elif kind == "aws_security_group_rule" and after.get("type") == "ingress":
        rules = [after]
    elif kind == "aws_vpc_security_group_ingress_rule":
        rules = [{**after, "cidr_blocks": [after.get("cidr_ipv4")]}]
    for rule in rules:
        first, last = rule.get("from_port"), rule.get("to_port")
        if ANYONE & set(rule.get("cidr_blocks") or []) and not (
            first == last and first in WEB_PORTS
        ):
            yield str(first) if first == last else f"{first} to {last}"


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else [value]
