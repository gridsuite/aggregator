"""Exercise the exact migration BOM's Jetty management without installing variants."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tools/boot4-libraries-jetty-probe"
SOURCE = (ROOT / "backend/build/powsybl-ws-dependencies/pom.xml").read_text()
SOURCE = SOURCE.replace("<artifactId>powsybl-ws-dependencies</artifactId>", "<artifactId>boot4-libraries-jetty-probe</artifactId>")
SOURCE = SOURCE.replace("<packaging>pom</packaging>", "<packaging>jar</packaging>")
SOURCE = SOURCE.replace("<properties>", "<properties><maven.compiler.source>25</maven.compiler.source><maven.compiler.target>25</maven.compiler.target><maven.compiler.release>25</maven.compiler.release>")
DEPENDENCIES = """
    <dependencies>
        <dependency>
            <groupId>org.wiremock</groupId>
            <artifactId>wiremock-jetty12</artifactId>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>org.junit.jupiter</groupId>
            <artifactId>junit-jupiter</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>
"""
PROBE.mkdir(exist_ok=True)
pom = PROBE / "pom.xml"
try:
    for removed in [None, "all", "jetty-ee10-servlet", "jetty-ee10-servlets", "jetty-ee10-webapp"]:
        source = SOURCE
        if removed:
            artifact = "jetty-ee10-(?:servlet|servlets|webapp)" if removed == "all" else removed
            source = re.sub(r'            <dependency>\s*<groupId>org.eclipse.jetty.ee10</groupId>\s*<artifactId>' + artifact + r'</artifactId>\s*<version>12.1.12</version>\s*</dependency>\n', '', source)
        pom.write_text(source.replace("</project>", DEPENDENCIES + "</project>"))
        name = "jetty-" + ("baseline" if removed is None else "without-" + removed)
        with (ROOT / "docs" / ("boot4-" + name + ".log")).open("w") as log:
            command = ["mvn", "-B", "-ntp", "-f", str(pom), "dependency:tree", "test"]
            log.write("COMMAND: " + " ".join(command) + "\n")
            log.flush()
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=180)
        print(name, result.returncode, flush=True)
finally:
    pom.write_text(SOURCE.replace("</project>", DEPENDENCIES + "</project>"))
