"""Reversible, clean-recompile migration counterfactuals for owned servers."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/boot4-audit-evidence"


def run(repo, label, transform=None, tests=None):
    directory = ROOT / "backend/servers" / repo
    pom = directory / "pom.xml"
    original = pom.read_bytes()
    command = ["mvn", "-o", "-B", "-ntp", "clean", "test"]
    if tests:
        command.append("-Dtest=" + tests)
    try:
        if transform:
            changed = transform(original.decode())
            assert changed != original.decode(), label
            pom.write_text(changed)
        with (OUT / f"{repo}-{label}.log").open("w") as log:
            try:
                result = subprocess.run(command, cwd=directory, stdout=log,
                                        stderr=subprocess.STDOUT, timeout=360)
                code = result.returncode
            except subprocess.TimeoutExpired:
                code = "timeout"
    finally:
        pom.write_bytes(original)
    row = {"repo": repo, "label": label, "command": " ".join(command), "exit": code}
    (OUT / f"{repo}-{label}.json").write_text(json.dumps(row, indent=2) + "\n")
    print(json.dumps(row), flush=True)


def remove(artifact):
    return lambda text: re.sub(
        r"\s*<dependency>\s*<groupId>org.springframework.boot</groupId>\s*"
        r"<artifactId>" + artifact + r"</artifactId>.*?</dependency>",
        "", text, flags=re.S)


def geo():
    repo = "geo-data-server"
    run(repo, "clean-baseline")
    run(repo, "without-jackson2", remove("spring-boot-jackson2"))
    run(repo, "liquibase-core-only", lambda s: s.replace(
        "<groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-starter-liquibase</artifactId>",
        "<groupId>org.liquibase</groupId>\n            <artifactId>liquibase-core</artifactId>"))
    run(repo, "restored")


def rest():
    repo = "study-config-server"
    run(repo, "clean-baseline", tests="SingleLineDiagramServiceTest")
    run(repo, "without-restclient", remove("spring-boot-starter-restclient"), "SingleLineDiagramServiceTest")
    run(repo, "restored", tests="SingleLineDiagramServiceTest")


def aws(repo):
    # Override the stale installed computation POM's AWSpring 3.4.2 transitively.
    dependency = """<dependency>
            <groupId>io.awspring.cloud</groupId>
            <artifactId>spring-cloud-aws-starter-s3</artifactId>
            <version>4.0.0</version>
        </dependency>
        """
    run(repo, "aws4", lambda s: s.replace("<dependencies>", "<dependencies>\n        " + dependency, 1))


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(geo), pool.submit(rest)]
        futures += [pool.submit(aws, repo) for repo in (
            "loadflow-server", "shortcircuit-server", "voltage-init-server")]
        for future in futures:
            future.result()