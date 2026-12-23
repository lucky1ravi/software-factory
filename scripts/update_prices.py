#!/usr/bin/env python3
"""Write .factory/prices.yaml from Amazon's public price list. This needs no login.

Run it when the prices are older than a few months:

    python3 scripts/update_prices.py
"""

from __future__ import annotations

import json
import urllib.request
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SOURCE = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws"
# Another region needs both: its code, and how Amazon shortens it in the price list.
REGION, SHORT, PLACE = "ap-south-1", "APS3", "Mumbai"
EVERYWHERE = ("AmazonCloudFront", "AmazonRoute53")
TARGET = Path(__file__).parents[1] / ".factory" / "prices.yaml"
HEADER = """\
# What cloud services cost, for the Architect's estimates. Don't edit this file:
# scripts/update_prices.py writes it from Amazon's public price list.
#
# These are prices without discounts, free amounts or tax. A month has 730 hours.
"""


@dataclass(frozen=True)
class Item:
    """One price, and how to find it in the list of its service."""

    name: str
    service: str
    usage: str
    per: str
    times: int = 1
    note: str = ""
    also: Mapping[str, str] = field(default_factory=dict)


POSTGRES = {"databaseEngine": "PostgreSQL"}
SMALL = "For tests and small apps"
ITEMS = (
    Item(
        "Container CPU", "AmazonECS", "{short}-Fargate-vCPU-Hours:perCPU", "vCPU hour"
    ),
    Item("Container memory", "AmazonECS", "{short}-Fargate-GB-Hours", "GB hour"),
    Item(
        "Load balancer",
        "AWSELB",
        "{short}-LoadBalancerUsage",
        "hour",
        also={"operation": "LoadBalancing:Application"},
    ),
    Item(
        "Load balancer capacity",
        "AWSELB",
        "{short}-LCUUsage",
        "unit hour",
        note="One unit is enough for 25 new connections a second",
        also={"operation": "LoadBalancing:Application"},
    ),
    Item(
        "Public IPv4 address",
        "AmazonVPC",
        "{short}-PublicIPv4:InUseAddress",
        "hour",
        note="Each task in a public subnet and each zone of the load balancer has one",
    ),
    *(
        Item(
            f"PostgreSQL db.t4g.{size}",
            "AmazonRDS",
            f"{{short}}-InstanceUsage:db.t4g.{size}",
            "hour",
            note=note,
            also=POSTGRES,
        )
        for size, note in (
            ("micro", f"1 GB memory. {SMALL}"),
            ("small", "2 GB memory"),
            ("medium", "4 GB memory"),
            ("large", "8 GB memory"),
        )
    ),
    *(
        Item(
            f"PostgreSQL db.t4g.{size}, two zones",
            "AmazonRDS",
            f"{{short}}-Multi-AZUsage:db.t4g.{size}",
            "hour",
            note="Goes on by itself when one data centre fails",
            also=POSTGRES,
        )
        for size in ("small", "medium", "large")
    ),
    Item(
        "PostgreSQL storage",
        "AmazonRDS",
        "{short}-RDS:GP3-Storage",
        "GB month",
        note="At least 20 GB. Double with two zones",
        also=POSTGRES,
    ),
    Item(
        "PostgreSQL extra backups",
        "AmazonRDS",
        "{short}-RDS:ChargedBackupUsage",
        "GB month",
        note="Only what is larger than the database itself",
        also=POSTGRES,
    ),
    Item("File storage (S3)", "AmazonS3", "{short}-TimedStorage-ByteHrs", "GB month"),
    Item(
        "File uploads (S3)", "AmazonS3", "{short}-Requests-Tier1", "1,000 uploads", 1000
    ),
    Item(
        "File downloads (S3)",
        "AmazonS3",
        "{short}-Requests-Tier2",
        "10,000 downloads",
        10_000,
    ),
    Item(
        "Traffic through CloudFront",
        "AmazonCloudFront",
        "IN-DataTransfer-Out-Bytes",
        "GB",
        note="To visitors in India",
    ),
    Item(
        "Requests through CloudFront",
        "AmazonCloudFront",
        "IN-Requests-Tier2-HTTPS",
        "10,000 requests",
        10_000,
        note="From visitors in India",
    ),
    Item(
        "Traffic without CloudFront",
        "AWSDataTransfer",
        "{short}-DataTransfer-Out-Bytes",
        "GB",
    ),
    Item("Emails (SES)", "AmazonSES", "{short}-Recipients", "1,000 emails", 1000),
    Item("Logs (CloudWatch)", "AmazonCloudWatch", "{short}-DataProcessing-Bytes", "GB"),
    Item(
        "Alarm (CloudWatch)",
        "AmazonCloudWatch",
        "{short}-CW:AlarmMonitorUsage",
        "month",
    ),
    Item(
        "Secret (Secrets Manager)",
        "AWSSecretsManager",
        "{short}-AWSSecretsManager-Secrets",
        "month",
    ),
    Item(
        "Container images (ECR)",
        "AmazonECR",
        "{short}-TimedStorage-ByteHrs",
        "GB month",
    ),
    Item("Domain name zone (Route 53)", "AmazonRoute53", "HostedZone", "month"),
    Item(
        "Function calls (Lambda)",
        "AWSLambda",
        "{short}-Request",
        "1 million calls",
        1_000_000,
    ),
    Item(
        "Function time (Lambda)", "AWSLambda", "{short}-Lambda-GB-Second", "GB second"
    ),
    Item(
        "Queue messages (SQS)",
        "AWSQueueService",
        "{short}-Requests-Tier1",
        "1 million requests",
        1_000_000,
    ),
    Item(
        "Cache cache.t4g.micro (Valkey)",
        "AmazonElastiCache",
        "{short}-NodeUsage:cache.t4g.micro",
        "hour",
        also={"cacheEngine": "Valkey"},
    ),
    Item(
        "Cache cache.t4g.small (Valkey)",
        "AmazonElastiCache",
        "{short}-NodeUsage:cache.t4g.small",
        "hour",
        also={"cacheEngine": "Valkey"},
    ),
)


def read(service: str) -> dict[str, Any]:
    """The price list of one service. Two services have one list for all regions."""
    region = "" if service in EVERYWHERE else f"/{REGION}"
    with urllib.request.urlopen(
        f"{SOURCE}/{service}/current{region}/index.json"
    ) as page:
        data: dict[str, Any] = json.load(page)
    return data


def prices(data: Mapping[str, Any], item: Item) -> Iterator[float]:
    """Every price per unit that fits the item, for the first amounts of a month."""
    wanted = {"usagetype": item.usage.format(short=SHORT), **item.also}
    for code, product in data["products"].items():
        if any(product["attributes"].get(k) != value for k, value in wanted.items()):
            continue
        for term in data["terms"]["OnDemand"].get(code, {}).values():
            for price in term["priceDimensions"].values():
                if price.get("beginRange") == "0":
                    yield float(price["pricePerUnit"]["USD"])


def main() -> None:
    """Look up every item, and stop when one isn't there exactly once."""
    lists: dict[str, dict[str, Any]] = {}
    lines = [
        HEADER,
        f"region: {PLACE} ({REGION})",
        f"checked: {datetime.now(UTC):%Y-%m-%d}",
        f"source: {SOURCE}/index.json",
        "items:",
    ]
    for item in ITEMS:
        if item.service not in lists:
            lists[item.service] = read(item.service)
        found = set(prices(lists[item.service], item))
        if len(found) != 1:
            raise SystemExit(f"{item.name} has these prices, not one: {sorted(found)}")
        usd = f"{found.pop() * item.times:.6f}".rstrip("0").rstrip(".")
        note = f', note: "{item.note}"' if item.note else ""
        lines.append(f'  "{item.name}": {{ usd: {usd}, per: "{item.per}"{note} }}')
    TARGET.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
