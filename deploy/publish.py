"""Put the app on AWS, or bring it up to date. Run it with `publish-web`.

It needs the AWS command line, signed in to your account (`aws login`). It shows
what it will create and waits for your yes before it changes anything.
"""

from __future__ import annotations

import json
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
PACKAGE = HERE / "build" / "package"
STACK = "software-factory-app"
# Mumbai, the region of the factory's standard tools.
REGION = "ap-south-1"
# What the running app reads from the repository.
COPIED = (".factory", "agents", "checks", "permissions", "schemas", "skills")
# Linux wheels, so that a package built on Windows runs on Lambda.
PLATFORMS = ("manylinux2014_x86_64", "manylinux_2_28_x86_64", "manylinux_2_34_x86_64")
sys.path.insert(0, str(HOME / "src"))

from factory.starters import files as starter_files  # noqa: E402
from factory.web.version import VERSION_FILE, from_git  # noqa: E402


def build(target: Path) -> None:
    """One folder with the app, its libraries and the factory's settings."""
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    pip = [sys.executable, "-m", "pip", "install", "--quiet", "--require-hashes"]
    pip += ["--disable-pip-version-check", "--only-binary=:all:", "--target"]
    pip += [str(target), "--python-version", "3.12", "--implementation", "cp"]
    for platform in PLATFORMS:
        pip += ["--platform", platform]
    subprocess.run([*pip, "-r", str(HOME / "requirements-cloud.txt")], check=True)
    skip = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(HOME / "src", target / "src", ignore=skip)
    for name in COPIED:
        shutil.copytree(HOME / name, target / name, ignore=skip)
    # Of the starters, only what the page about them reads.
    for path in starter_files(HOME):
        there = target / path.relative_to(HOME)
        there.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, there)
    for single in (HOME / "roster.yaml", HERE / "lambda_app.py"):
        shutil.copy2(single, target / single.name)
    # The package has no git history, so the screen reads the build from this file.
    (target / VERSION_FILE).write_text(from_git(HOME), encoding="utf-8")


def aws(*words: str, capture: bool = False) -> str:
    command = [shutil.which("aws") or "aws", *words, "--region", REGION]
    done = subprocess.run(command, check=True, text=True, capture_output=capture)
    return done.stdout or ""


def stack() -> dict[str, object] | None:
    """The app's stack in this account, if it exists."""
    try:
        text = aws(
            "cloudformation", "describe-stacks", "--stack-name", STACK, capture=True
        )
    except subprocess.CalledProcessError as error:
        if "does not exist" in error.stderr:
            return None
        sys.exit(error.stderr)
    found: dict[str, object] = json.loads(text)["Stacks"][0]
    return found


def bucket(account: str) -> str:
    """A private bucket for the package, which AWS reads it from."""
    name = f"{STACK}-{account}-{REGION}"
    try:
        aws("s3api", "head-bucket", "--bucket", name, capture=True)
    except subprocess.CalledProcessError:
        aws("s3", "mb", f"s3://{name}", capture=True)
    return name


def main() -> None:
    if not shutil.which("aws"):
        sys.exit("Install the AWS command line first: https://aws.amazon.com/cli/")
    try:
        who = json.loads(aws("sts", "get-caller-identity", capture=True))
    except subprocess.CalledProcessError:
        sys.exit("Sign in to AWS first: run `aws login`, then start this again.")
    existing = stack()
    if existing and existing["StackStatus"] == "ROLLBACK_COMPLETE":
        # A first try that failed leaves an empty stack, which blocks the next one.
        print("Clearing what was left of a failed first try.")
        aws("cloudformation", "delete-stack", "--stack-name", STACK)
        aws("cloudformation", "wait", "stack-delete-complete", "--stack-name", STACK)
        existing = None
    print(f"\nAWS account {who['Account']}, region {REGION}.")
    print(f"You are signed in as {who.get('Arn', 'unknown')}.")
    print("Is this your own account? If not, stop, and run `aws login` again.")
    if existing is None:
        print(
            "This creates one Lambda function, one CloudFront web address, their\n"
            "role and log, and a private S3 bucket. For one person's use this stays\n"
            "within AWS's always-free amounts, apart from a few cents of storage."
        )
    else:
        print("This updates the app that is there already.")
    if input("Type yes to go on: ").strip().lower() != "yes":
        sys.exit("Nothing was changed.")
    given = {}
    if existing is None:
        given["CookieSecret"] = secrets.token_urlsafe(48)
        given["OriginSecret"] = secrets.token_urlsafe(48)
        email = input("Email for a cost warning above US$5 (or leave empty): ")
        given["AlarmEmail"] = email.strip()
    print("Building the package. This takes a minute or two.")
    build(PACKAGE)
    ready = HERE / "build" / "ready.yaml"
    aws(
        "cloudformation", "package", "--template-file", str(HERE / "app.yaml"),
        "--s3-bucket", bucket(who["Account"]), "--output-template-file", str(ready),
        capture=True,
    )  # fmt: skip
    deploy = ["cloudformation", "deploy", "--template-file", str(ready)]
    deploy += ["--stack-name", STACK, "--capabilities", "CAPABILITY_IAM"]
    deploy += ["--no-fail-on-empty-changeset"]
    # Values that are not given here stay as they were.
    if given:
        deploy += ["--parameter-overrides", *[f"{k}={v}" for k, v in given.items()]]
    aws(*deploy)
    outputs = stack()["Outputs"]  # type: ignore[index]
    print(f"\nYour app: {outputs[0]['OutputValue']}")  # type: ignore[index]


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"\nA step failed. {error.stderr or 'See the lines above.'}")
