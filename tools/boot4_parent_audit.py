"""Run isolated counterfactuals, restoring original sources even on failure."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "boot4-parent-evidence"
OUT.mkdir(exist_ok=True)


def run(repo, label, tests):
    command = ["timeout", "--kill-after=10s", "600s", "mvn", "-o", "-B", "-ntp", "clean", "test", "-Dtest=" + tests]
    result = subprocess.run(command, cwd=ROOT / "backend/servers" / repo,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (OUT / (label + ".log")).write_text("COMMAND: " + " ".join(command) + "\n" + result.stdout)
    print(label, "exit", result.returncode, flush=True)
    for line in result.stdout.splitlines():
        if "Tests run:" in line or "[ERROR]" in line:
            print(line[:1500], flush=True)
    return result.returncode


def experiment(repo, path, old, new, label, tests):
    source = ROOT / "backend/servers" / repo / path
    original = source.read_bytes()
    text = original.decode()
    assert old in text, (source, old)
    try:
        source.write_text(text.replace(old, new))
        return run(repo, label, tests)
    finally:
        source.write_bytes(original)


mode = sys.argv[1]
if mode == "case-import":
    run("case-import-server", "case-import-baseline", "CaseImportTest")
    text = (ROOT / "backend/servers/case-import-server/src/main/java/org/gridsuite/caseimport/server/CaseService.java").read_text()
    current = "e.getStatusCode().isSameCodeAs(HttpStatus.UNPROCESSABLE_ENTITY)"
    if current not in text:
        current = "e.getStatusCode().value() == HttpStatus.UNPROCESSABLE_ENTITY.value()"
    experiment("case-import-server", "src/main/java/org/gridsuite/caseimport/server/CaseService.java",
               current,
               "e.getStatusCode().equals(HttpStatus.UNPROCESSABLE_ENTITY)",
               "case-import-original-equality", "CaseImportTest")
elif mode == "conversion-es8":
    experiment("powsybl-network-conversion-server", "src/test/java/com/powsybl/network/conversion/server/elasticsearch/EmbeddedElasticsearch.java",
               '"9.2.8"', '"8.19.10"', "conversion-es8", "NetworkConversionTest")
elif mode == "study":
    run("study-server", "study-baseline", "StudyControllerCreationTest")
    experiment("study-server", "src/test/java/org/gridsuite/study/server/utils/wiremock/CaseServerStubs.java",
               'wireMock.stubFor(WireMock.post(WireMock.urlPathEqualTo(CASE_URI))',
               'wireMock.stubFor(WireMock.post(WireMock.urlPathEqualTo(CASE_URI))\n            .withHeader("Content-Type", equalTo("application/x-www-form-urlencoded"))',
               "study-strict-content-type", "StudyControllerCreationTest")
elif mode == "case-baseline":
    run("powsybl-case-server", "case-supervision-baseline", "SupervisionControllerTest")
elif mode == "directory":
    run("directory-server", "directory-baseline", "DirectoryTest,DirectoryControllerTest")
elif mode == "timeseries":
    run("timeseries-server", "timeseries-baseline", "TimeSeriesIT")
elif mode in {"conversion-es8-patient", "directory-patient"}:
    if mode == "conversion-es8-patient":
        repo = "powsybl-network-conversion-server"
        path = "src/test/java/com/powsybl/network/conversion/server/elasticsearch/EmbeddedElasticsearch.java"
        tests = "NetworkConversionTest"
    else:
        repo = "directory-server"
        path = "src/test/java/org/gridsuite/directory/server/utils/elasticsearch/EmbeddedElasticsearch.java"
        tests = "DirectoryTest,DirectoryControllerTest"
    text = (ROOT / "backend/servers" / repo / path).read_text()
    replacement = text.replace("elasticsearchContainer.start();",
                               "elasticsearchContainer.withStartupTimeout(java.time.Duration.ofSeconds(180));\n        elasticsearchContainer.start();")
    if mode == "conversion-es8-patient":
        replacement = replacement.replace('"9.2.8"', '"8.19.10"')
    experiment(repo, path, text, replacement, mode, tests)
elif mode == "final":
    run("case-import-server", "case-import-restored-clean", "CaseImportTest")
    run("study-server", "study-restored-clean", "StudyControllerCreationTest")
elif mode == "conversion-baseline":
    run("powsybl-network-conversion-server", "conversion-baseline", "NetworkConversionTest")
elif mode == "simplifications-final":
    run("case-import-server", "case-import-same-code-clean", "CaseImportTest")
    run("powsybl-case-server", "case-host-clean", "SupervisionHostTest")
elif mode == "case-proof-clean":
    experiment("case-import-server", "src/main/java/org/gridsuite/caseimport/server/CaseService.java",
               "e.getStatusCode().isSameCodeAs(HttpStatus.UNPROCESSABLE_ENTITY)",
               "e.getStatusCode().equals(HttpStatus.UNPROCESSABLE_ENTITY)",
               "case-import-equality-clean", "CaseImportTest")
    run("case-import-server", "case-import-same-code-restored-clean", "CaseImportTest")
elif mode == "study-proof-clean":
    experiment("study-server", "src/test/java/org/gridsuite/study/server/utils/wiremock/CaseServerStubs.java",
               'wireMock.stubFor(WireMock.post(WireMock.urlPathEqualTo(CASE_URI))',
               'wireMock.stubFor(WireMock.post(WireMock.urlPathEqualTo(CASE_URI))\n            .withHeader("Content-Type", equalTo("application/x-www-form-urlencoded"))',
               "study-strict-content-type-clean", "StudyControllerCreationTest")
    run("study-server", "study-restored-after-negative-clean", "StudyControllerCreationTest")
else:
    raise ValueError(mode)