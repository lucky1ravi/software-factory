"""The security checks: what they find, what they let pass, and what they stop."""

from __future__ import annotations

import json
import os
import shutil
import sys
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from conftest import REPO, RUN, Bench

from factory.code import CodeOrder
from factory.config import load_apps, load_factory
from factory.packages import (
    Package,
    declared_maven,
    listed,
    maven_projects,
    read_bom,
    safe_lock,
    weaknesses,
    with_changes,
)
from factory.pending import code_order
from factory.scan import (
    Accepted,
    Problem,
    Scan,
    Scans,
    ScanSettings,
    load_settings,
    report,
    sbom,
    scan,
)

TODAY = date(2026, 12, 23)
AGENT_9 = "builder"
PASSWORD = 'password = "Pr0dPassw0rd!x"'
GOOD_WORDS = "list menu empty"
# Plays the scanner, so that these tests don't need it. It marks lines with UNSAFE as
# serious, and lines with RISKY as minor.
STAND_IN = f"""#!{sys.executable}
import json, pathlib
found = []
for path in sorted(pathlib.Path(".").rglob("*")):
    if path.is_file() and not path.name.startswith("."):
        for number, line in enumerate(path.read_text(errors="replace").split("\\n"), 1):
            for word, severity in (("UNSAFE", "ERROR"), ("RISKY", "WARNING")):
                if word in line:
                    found.append({{"check_id": "x." + word.lower() + "-code",
                                  "path": path.as_posix(), "start": {{"line": number}},
                                  "end": {{"line": number}},
                                  "extra": {{"severity": severity, "message": word}}}})
print(json.dumps({{"results": found, "errors": []}}))
"""
SETTINGS = ScanSettings("rules: []\n", blocked_licences=("GPL-3.0", "AGPL-3.0"))


@pytest.fixture
def scanner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    program = tmp_path / "semgrep"
    program.write_text(STAND_IN)
    program.chmod(0o755)
    monkeypatch.setenv("FACTORY_SEMGREP", str(program))
    return program


@pytest.fixture
def checked(bench: Bench, scanner: Path) -> Bench:  # noqa: ARG001
    """A factory with the security checks switched on."""
    settings = bench.home / ".factory"
    (settings / "security.yaml").write_text("rules: rules.yaml\n")
    (settings / "rules.yaml").write_text("rules: []\n")
    return bench


def builds(*words: str) -> dict[str, list[dict[str, Any]]]:
    return {AGENT_9: [{"words": text} for text in words]}


def problems(state_attempts: Any) -> list[str]:
    return [p for a in state_attempts if a.agent == AGENT_9 for p in a.problems]


def test_a_new_hole_goes_back_to_the_builder_before_any_approval(
    checked: Bench,
) -> None:
    checked.play(builds(f"{GOOD_WORDS}\nUNSAFE", GOOD_WORDS), type="small_fix")
    checked.start()
    state = checked.go()
    assert state.step.name == "gate-3"
    (said,) = problems(state.attempts)
    assert said.startswith("A security check fails. src/all.txt line 2: UNSAFE")
    assert "src/all.txt line 2" in checked.last_seen(AGENT_9)["prompt"]
    assert {"09-security-scan.md", "09-sbom.json"} <= checked.files(RUN)


def test_a_hole_that_stays_never_reaches_gate_3(checked: Bench) -> None:
    bad = f"{GOOD_WORDS}\nUNSAFE"
    checked.play(builds(bad, bad, bad), type="small_fix")
    checked.start()
    state = checked.go()
    assert state.waiting is not None
    assert (state.waiting.kind, state.waiting.what) == ("decision", AGENT_9)
    assert not checked.pulls


def test_what_was_wrong_before_stops_nothing(checked: Bench) -> None:
    (checked.app / "src" / "old.txt").write_text("UNSAFE\n")
    checked.play(builds(f"{GOOD_WORDS}\nRISKY"), type="small_fix")
    checked.start()
    state = checked.go()
    assert state.step.name == "gate-3"
    (builder,) = (a for a in state.attempts if a.agent == AGENT_9)
    assert any("1 serious security findings before" in n for n in builder.notes)
    assert any(n.startswith("Security, please look:") for n in builder.notes)
    text = (checked.records.folder(RUN) / "09-security-scan.md").read_text()
    assert "src/old.txt line 1" in text
    assert "New serious findings: 0" in text


def test_without_the_scanner_nothing_is_passed(
    checked: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FACTORY_SEMGREP", "/nowhere/semgrep")
    checked.play({}, type="small_fix")
    checked.start()
    with pytest.raises(Exception, match="code scanner isn't installed"):
        checked.go()
    assert not checked.pulls


def test_only_new_code_gets_the_checks() -> None:
    factory = load_factory(REPO)
    apps = load_apps(factory, REPO / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "smart-queue")
    settings = load_settings(REPO, TODAY, "smart-queue")
    assert settings is not None
    assert code_order(factory.agents[AGENT_9], app, settings).scan == settings
    assert code_order(factory.agents["test-designer"], app, settings).scan is None


def test_the_task_planner_hears_which_files_the_builder_may_change() -> None:
    factory = load_factory(REPO)
    apps = load_apps(factory, REPO / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "smart-queue")
    planner = code_order(factory.agents["task-planner"], app)
    builder = code_order(factory.agents[AGENT_9], app)
    assert planner.may_change == ()
    assert planner.planned == builder.may_change
    assert CodeOrder.from_json(asdict(planner)) == planner


def test_an_accepted_finding_counts_only_until_its_date(tmp_path: Path) -> None:
    (tmp_path / ".factory").mkdir()
    (tmp_path / ".factory" / "rules.yaml").write_text("rules: []\n")
    entry = "{app: x, rule: a, where: b.py, why: c, by: d, until: 2027-01-31}"
    (tmp_path / ".factory" / "security.yaml").write_text(
        f"rules: rules.yaml\naccepted: [{entry}]\n"
    )
    kept = load_settings(tmp_path, date(2027, 1, 31), "x")
    late = load_settings(tmp_path, date(2027, 2, 1), "x")
    other = load_settings(tmp_path, date(2027, 1, 31), "y")
    assert kept and len(kept.accepted) == 1
    assert late and late.accepted == ()
    assert other and other.accepted == ()
    assert load_settings(tmp_path / "nothing", TODAY, "x") is None


def problem(where: str, line: int = 1, mark: str = "m") -> Problem:
    return Problem("code", "rule", where, "text", True, line, mark)


def test_moved_lines_are_not_new_and_accepted_ones_stop_nothing() -> None:
    before = Scan((problem("a.py"),))
    after = Scan((problem("a.py", 9), problem("a.py", 20), problem("b.py")))
    scans = Scans(before, after)
    assert [(p.where, p.line) for p in scans.new] == [("a.py", 20), ("b.py", 1)]
    assert [(p.where, p.line) for p in scans.old] == [("a.py", 9)]
    allowed = Scans(before, after, (Accepted("app", "rule", "b.py", "w", "x", "2027"),))
    assert [p.where for p in allowed.new] == ["a.py"]
    assert [p.where for p in allowed.allowed] == ["b.py"]
    assert "Accepted by x until 2027: w" in report(allowed)


def test_packages_are_read_from_the_apps_own_files(tmp_path: Path) -> None:
    lock = {
        "packages": {
            "": {"version": "1.0.0"},
            "node_modules/react": {"version": "19.0.0", "license": "MIT"},
            "node_modules/a/node_modules/@b/c": {"version": "2.0.0"},
            "node_modules/own": {"link": True},
        }
    }
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "package-lock.json").write_text(json.dumps(lock))
    (tmp_path / "requirements.txt").write_text(
        "# top\nFlask_Cors[x]==4.0.0 \\\n    --hash=sha256:00\nnumpy>=1\n-r other.txt\n"
    )
    theirs = tmp_path / "node_modules" / "z"
    theirs.mkdir(parents=True)
    (theirs / "requirements.txt").write_text("evil==1\n")
    packages, skipped = listed(tmp_path)
    assert packages == [
        Package("PyPI", "flask-cors", "4.0.0"),
        Package("npm", "@b/c", "2.0.0"),
        Package("npm", "react", "19.0.0", "MIT"),
    ]
    assert skipped == ["requirements.txt has no exact version for numpy."]


POM = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <properties><jjwt.version>{jjwt}</jjwt.version></properties>
  <dependencies>
    <dependency><groupId>io.jsonwebtoken</groupId><artifactId>jjwt-api</artifactId>
      <version>${{jjwt.version}}</version></dependency>
    <dependency><groupId>org.x</groupId><artifactId>managed</artifactId></dependency>
    {more}
  </dependencies>
</project>
"""


def test_the_packages_of_an_android_app_are_read_from_its_lock_file(
    tmp_path: Path,
) -> None:
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "build.gradle.kts").write_text("", encoding="utf-8")

    packages, skipped = listed(tmp_path)
    assert (packages, len(skipped)) == ([], 1)

    (tmp_path / "app" / "gradle.lockfile").write_text(
        "# This is a Gradle generated file for dependency locking.\n"
        "androidx.activity:activity:1.13.1=releaseRuntimeClasspath\n"
        "empty=\n",
        encoding="utf-8",
    )
    packages, skipped = listed(tmp_path)
    assert packages == [Package("Maven", "androidx.activity:activity", "1.13.1")]
    assert skipped == []


def test_a_new_java_package_is_seen_without_running_maven(tmp_path: Path) -> None:
    (tmp_path / "pom.xml").write_text(POM.format(jjwt="0.12.6", more=""))
    (tmp_path / "module").mkdir()
    (tmp_path / "module" / "pom.xml").write_text("<project/>")
    assert maven_projects(tmp_path) == [tmp_path / "pom.xml"]
    before = declared_maven(tmp_path)
    assert before["io.jsonwebtoken:jjwt-api"] == "0.12.6"
    more = "<dependency><groupId>g</groupId><artifactId>new</artifactId></dependency>"
    (tmp_path / "pom.xml").write_text(POM.format(jjwt="0.9.0", more=more))
    full = [Package("Maven", "io.jsonwebtoken:jjwt-api", "0.12.6", "Apache-2.0")]
    packages, skipped = with_changes(full, before, declared_maven(tmp_path))
    assert packages == [Package("Maven", "io.jsonwebtoken:jjwt-api", "0.9.0")]
    assert skipped == [
        "g:new is new, and its version comes from elsewhere, so it wasn't checked."
    ]


def test_the_list_from_maven_is_read_with_its_licences(tmp_path: Path) -> None:
    components = [
        {
            "group": "g",
            "name": "a",
            "version": "1",
            "purl": "pkg:maven/g/a@1",
            "licenses": [{"license": {"id": "Apache-2.0"}}],
        },
        {"group": "own", "name": "module", "version": "1"},
    ]
    (tmp_path / "bom.json").write_text(json.dumps({"components": components}))
    assert read_bom(tmp_path / "bom.json") == [
        Package("Maven", "g:a", "1", "Apache-2.0")
    ]


WEAK = {
    "GHSA-1": {
        "aliases": ["CVE-1"],
        "summary": "Bad",
        "database_specific": {"severity": "HIGH"},
        "affected": [
            {
                "package": {"name": "a"},
                "ranges": [{"type": "ECOSYSTEM", "events": [{"fixed": "2"}]}],
            }
        ],
    },
    "PYSEC-1": {"aliases": ["CVE-1", "GHSA-1"]},
    "GHSA-2": {"database_specific": {"severity": "LOW"}},
    "GHSA-3": {"withdrawn": "2026-01-01T00:00:00Z"},
    "PYSEC-4": {},
}


def answers(path: str, body: Any) -> dict[str, Any]:
    if path == "querybatch":
        return {
            "results": [
                (
                    {"vulns": [{"id": name} for name in WEAK]}
                    if query["package"]["name"] == "a"
                    else {}
                )
                for query in body["queries"]
            ]
        }
    found: dict[str, Any] = WEAK[path.removeprefix("vulns/")]  # type: ignore[assignment]
    return found


def test_one_weak_point_is_named_once_and_no_rating_counts_as_serious() -> None:
    a, b = Package("PyPI", "a", "1"), Package("PyPI", "b", "1")
    found = {weak.name: weak for weak in weaknesses([a, b], answers)}
    assert set(found) == {"GHSA-1", "GHSA-2", "PYSEC-4"}
    assert found["GHSA-1"].serious and found["GHSA-1"].fixed_in == ("2",)
    assert not found["GHSA-2"].serious
    assert found["PYSEC-4"].serious


@pytest.mark.parametrize(
    ("licence", "stops"),
    [
        ("GPL-3.0-only", True),
        ("AGPL-3.0-or-later", True),
        ("LGPL-3.0", False),
        ("GPL-3.0 OR MIT", False),
        ("GPL-3.0-with-classpath-exception", False),
        ("MIT", False),
        ("", False),
    ],
)
@pytest.mark.usefixtures("scanner")
def test_a_licence_for_open_code_only_is_stopped(
    licence: str, stops: bool, tmp_path: Path
) -> None:
    package = Package("Maven", "g:a", "1", licence)
    found = scan(tmp_path, SETTINGS, [package], ask=lambda _p, _b: {"results": [{}]})
    assert any(p.kind == "licence" for p in found.problems) == stops


def test_the_package_list_is_in_the_form_that_auditors_ask_for() -> None:
    data = json.loads(sbom([Package("npm", "@b/c", "2", "MIT")]))
    assert data["bomFormat"] == "CycloneDX"
    assert data["components"][0]["purl"] == "pkg:npm/%40b/c@2"


# With the real scanner and our own rules. The public sets are left out, so that the
# tests need no internet.
REAL = os.environ.get("FACTORY_SEMGREP") or shutil.which("semgrep")
HOLES = {
    "A.java": """class A {
  String password = "Sup3rSecretPass!";
  void q(String id) throws Exception {
    Runtime.getRuntime().exec("sh -c " + id);
    database.sql("SELECT * FROM t WHERE id = '" + id + "'").update();
  }
}
""",
    "b.py": 'import os\n\ndef f(x):\n    os.system("ping " + x)\n'
    '    db.execute(f"SELECT * FROM t WHERE id={x}")\n',
    "c.tsx": "export const C = ({h}: {h: string}) =>\n"
    "  <div dangerouslySetInnerHTML={{__html: h}} />;\n",
    "src/main/resources/application.yml": "spring:\n  password: Pr0dPassw0rd!x\n",
    "agent.ts": "const agent = new Agent({ rejectUnauthorized: false });\n",
}
FOUND = {
    ("A.java", "password-in-code"),
    ("A.java", "command-built-from-text"),
    ("A.java", "query-built-from-text-java"),
    ("b.py", "shell-command-from-text"),
    ("b.py", "query-built-from-text"),
    ("c.tsx", "unchecked-html"),
    ("agent.ts", "certificate-not-checked"),
    ("src/main/resources/application.yml", "password-in-settings-file"),
}
FINE = {
    "E.java": 'class E {\n  String PASSWORD_ALPHABET = "abcdefghjkmnpqrs";\n'
    '  String PASSWORD_CHANGE_REQUIRED = "PASSWORD_CHANGE_REQUIRED";\n'
    '  void all() { database.sql(COLUMNS + "ORDER BY name"); }\n}\n',
    "f.py": 'import os\n\npassword = os.environ["DB_PASSWORD"]\n'
    'db.execute("SELECT * FROM t WHERE id=%s", (1,))\n',
    "application.yml": "spring:\n  password: ${DB_PASSWORD}\n",
    "README.md": PASSWORD + "\n",
    "tests/test_g.py": PASSWORD + "\n",
}


def real_scan(folder: Path, files: dict[str, str], monkeypatch: Any) -> Scan:
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    monkeypatch.setenv("FACTORY_SEMGREP", str(REAL))
    settings = load_settings(REPO, TODAY, "factory")
    assert settings is not None
    return scan(folder, replace(settings, packs=()))


@pytest.mark.skipif(REAL is None, reason="The code scanner isn't installed")
def test_the_real_scanner_finds_planted_holes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = real_scan(tmp_path, HOLES, monkeypatch)
    assert {(p.where, p.rule) for p in found.problems if p.serious} >= FOUND


@pytest.mark.skipif(REAL is None, reason="The code scanner isn't installed")
def test_the_real_scanner_leaves_good_code_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert real_scan(tmp_path, FINE, monkeypatch).problems == ()


@pytest.mark.skipif(REAL is None, reason="The code scanner isn't installed")
def test_an_agent_cannot_switch_the_checks_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        ".semgrepignore": "g.py\nsub/\n",
        "sub/.semgrepignore": "*.py\n",
        "g.py": f"{PASSWORD}  # nosemgrep\n",
        "sub/h.py": f"{PASSWORD}\n",
    }
    found = real_scan(tmp_path, files, monkeypatch)
    assert {p.where for p in found.problems} == {"g.py", "sub/h.py"}


def test_a_leaked_key_still_stops_the_run(checked: Bench) -> None:
    key = "AKIA" + "ABCDEFGHIJKLMNOP"
    checked.play(builds(f"{GOOD_WORDS}\n{key}"), type="small_fix")
    checked.start()
    state = checked.go()
    assert state.status == "stopped"
    assert not checked.pulls
    assert key not in json.dumps([a.problems for a in state.attempts])


GO_SUM = (
    "example.com/a v1.2.3 h1:abc+/def=\n"
    "example.com/a v1.2.3/go.mod h1:abc=\n"
    "example.com/b v0.1.0/go.mod h1:abc=\n"
)
CARGO = """version = 4

[[package]]
name = "app"
version = "0.1.0"

[[package]]
name = "serde"
version = "1.0.2"
source = "registry+https://github.com/rust-lang/crates.io-index"
"""


def test_go_and_rust_packages_are_read_from_their_lock_files(tmp_path: Path) -> None:
    (tmp_path / "go.mod").write_text("module x\nrequire example.com/a v1.2.3\n")
    (tmp_path / "Cargo.toml").write_text("[package]\n")

    packages, skipped = listed(tmp_path)
    assert packages == []
    assert skipped == [
        "go.mod has no go.sum next to it.",
        "The Rust packages weren't checked: there is no Cargo.lock.",
    ]

    (tmp_path / "go.sum").write_text(GO_SUM)
    (tmp_path / "Cargo.lock").write_text(CARGO)
    packages, skipped = listed(tmp_path)

    assert packages == [
        Package("Go", "example.com/a", "1.2.3"),
        Package("crates.io", "serde", "1.0.2"),
    ]
    assert [p.purl for p in packages] == [
        "pkg:golang/example.com/a@v1.2.3",
        "pkg:cargo/serde@1.0.2",
    ]
    assert not skipped


def test_only_a_lock_file_from_the_public_registry_goes_into_an_app() -> None:
    assert safe_lock("go.sum", GO_SUM)
    assert safe_lock("service/Cargo.lock", CARGO)
    assert not safe_lock("go.sum", "replace example.com/a => ../elsewhere\n")
    assert not safe_lock("Cargo.lock", CARGO.replace("rust-lang", "someone-else"))
    assert not safe_lock("Cargo.lock", "not toml [")
    assert not safe_lock("../Cargo.lock", CARGO)
    assert not safe_lock("yarn.lock", "")


def test_python_and_dotnet_lock_files_are_read(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "app"\ndependencies = ["flask"]\n'
    )
    (tmp_path / "uv.lock").write_text(
        '[[package]]\nname = "app"\nversion = "1.0"\nsource = { virtual = "." }\n'
        '[[package]]\nname = "flask"\nversion = "3.0.0"\n'
        'source = { registry = "https://pypi.org/simple" }\n'
    )
    (tmp_path / "old").mkdir()
    (tmp_path / "old" / "poetry.lock").write_text(
        '[[package]]\nname = "django"\nversion = "4.2.1"\n'
    )
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "web.csproj").write_text(
        '<Project><PackageReference Include="Serilog" Version="3.1.1" /></Project>'
    )
    (tmp_path / "web" / "packages.lock.json").write_text(
        '{"version": 1, "dependencies": {"net8.0": {'
        '"Serilog": {"type": "Direct", "resolved": "3.1.1"},'
        '"shared": {"type": "Project"}}}}'
    )
    found, skipped = listed(tmp_path)
    assert [p.purl for p in found] == [
        "pkg:nuget/Serilog@3.1.1",
        "pkg:pypi/django@4.2.1",
        "pkg:pypi/flask@3.0.0",
    ]
    assert skipped == []


def test_python_and_dotnet_packages_without_a_lock_are_reported(
    tmp_path: Path,
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[tool.poetry.dependencies]\npython = "^3.12"\nflask = "*"\n'
    )
    (tmp_path / "app.csproj").write_text(
        '<Project><PackageReference Include="Serilog" Version="3.1.1" /></Project>'
    )
    assert listed(tmp_path)[1] == [
        "pyproject.toml has no lock file or requirements.txt next to it.",
        "app.csproj has no packages.lock.json next to it.",
    ]
