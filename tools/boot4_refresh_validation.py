"""Bounded clean validation of refreshed, unmodified repository graphs."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/boot4-audit-evidence"


def run(repo):
    command = ["mvn", "-o", "-B", "-ntp", "clean", "test"]
    with (OUT / f"{repo}-refreshed-clean.log").open("w") as log:
        try:
            code = subprocess.run(command, cwd=ROOT / "backend/servers" / repo,
                                  stdout=log, stderr=subprocess.STDOUT,
                                  timeout=600).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    row = {"repo": repo, "command": " ".join(command), "exit": code,
           "timeout_seconds": 600, "pom_transform": None}
    (OUT / f"{repo}-refreshed-clean.json").write_text(json.dumps(row, indent=2) + "\n")
    print(json.dumps(row), flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(run, ["loadflow-server", "shortcircuit-server",
                            "voltage-init-server", "monitor-core",
                            "dynamic-simulation-server"]))