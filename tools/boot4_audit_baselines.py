"""Record real, bounded baseline test attempts for the migration audit."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "boot4-audit-evidence"
OUT.mkdir(exist_ok=True)
DELEGATED = {
    "dynamic-mapping-server", "network-modification-server", "config-server",
    "security-analysis-server", "sensitivity-analysis-server",
    "dynamic-margin-calculation-server", "dynamic-security-analysis-server",
    "gateway", "explore-server", "cgmes-gl-server", "user-admin-server",
    "study-server", "powsybl-case-server", "directory-server", "case-import-server",
    "powsybl-network-conversion-server", "timeseries-server",
}
rows = subprocess.check_output(
    ["git", "config", "--file", str(ROOT / ".gitmodules"), "--get-regexp", "path"],
    text=True,
).splitlines()
baseline_file = OUT / "baselines.json"
results = json.loads(baseline_file.read_text()) if baseline_file.exists() else []
for row in rows:
    repo = ROOT / row.split(None, 1)[1]
    if not repo.is_dir() or "backend/servers/" not in str(repo) or repo.name in DELEGATED or not (repo.name.endswith("-server") or repo.name == "monitor-core"):
        continue
    branch = subprocess.check_output(["git", "-C", str(repo), "branch", "--show-current"], text=True).strip()
    if branch != "springboot4":
        continue
    if any(result["repo"] == str(repo.relative_to(ROOT)) and result["exit"] == 0 for result in results):
        continue
    command = ["mvn", "-B", "-ntp", "test"]
    try:
        run = subprocess.run(command, cwd=repo, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, timeout=180)
        output, code = run.stdout, run.returncode
    except subprocess.TimeoutExpired as error:
        output = error.stdout or b""
        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        code = "timeout"
    (OUT / (repo.name + ".log")).write_text(output)
    errors = [line for line in output.splitlines() if "[ERROR]" in line]
    result = {"repo": str(repo.relative_to(ROOT)), "command": " ".join(command),
              "exit": code, "errors": errors[:4]}
    results.append(result)
    print(json.dumps(result), flush=True)
    (OUT / "baselines.json").write_text(json.dumps(results, indent=2) + "\n")