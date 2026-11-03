"""Run single-hunk counterfactuals, restoring original source after every run."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
WS = ROOT / "backend/libs/powsybl-ws-commons"
NS = ROOT / "backend/libs/powsybl-network-store"


def run(name, project, args, path=None, transform=None):
    original = path.read_bytes() if path else None
    command = ["mvn", "-B", "-ntp", "-f", str(project / "pom.xml"), *args]
    log = ROOT / "docs" / ("boot4-" + name + ".log")
    try:
        if path:
            changed = transform(original.decode())
            assert changed != original.decode(), name
            path.write_text(changed)
        with log.open("w") as out:
            out.write("COMMAND: " + " ".join(command) + "\n")
            out.flush()
            result = subprocess.run(command, stdout=out, stderr=subprocess.STDOUT, timeout=240)
        print(name, "exit=", result.returncode, "log=", log, flush=True)
    finally:
        if path:
            path.write_bytes(original)


if __name__ == "__main__":
    auto = WS / "src/main/java/com/powsybl/ws/commons/springboot/PowsyblWsCommonAutoConfiguration.java"
    client = NS / "network-store-client/src/main/java/com/powsybl/network/store/client/RestClientImpl.java"
    ns_args = ["-pl", "network-store-client", "-am", "-Dtest=*ClientTest,RestClientConverterTest", "-Dsurefire.failIfNoSpecifiedTests=false", "test"]
    cases = {
        "ws-no-import": (WS, ["test"], auto, lambda s: s.replace("import org.springframework.context.annotation.Import;\n", "").replace("@Import(PowsyblWsCommonAutoConfiguration.TomcatConfiguration.class)\n", "")),
        "ws-method-condition": (WS, ["test"], auto, lambda s: s.replace('    @ConditionalOnClass(name = { "org.apache.catalina.startup.Tomcat", "org.springframework.boot.tomcat.TomcatConnectorCustomizer" })\n', '').replace('        @Bean(name = "powsyblTomcatConnectorCustomizer")', '        @ConditionalOnClass(name = { "org.apache.catalina.startup.Tomcat", "org.springframework.boot.tomcat.TomcatConnectorCustomizer" })\n        @Bean(name = "powsyblTomcatConnectorCustomizer")')),
        "ws-flattened": (WS, ["test"], auto, lambda s: subprocess.check_output(["git", "-C", str(WS), "show", "main:src/main/java/com/powsybl/ws/commons/springboot/PowsyblWsCommonAutoConfiguration.java"], text=True).replace("org.springframework.boot.web.embedded.tomcat.TomcatConnectorCustomizer", "org.springframework.boot.tomcat.TomcatConnectorCustomizer")),
        "ws-flattened-current-guards": (WS, ["test"], auto, lambda s: s[:s.index("    @Configuration(proxyBeanMethods = false)")].replace("import org.springframework.context.annotation.Configuration;\n", "") + '''    @ConditionalOnWebApplication
    @ConditionalOnClass(name = { "org.apache.catalina.startup.Tomcat", "org.springframework.boot.tomcat.TomcatConnectorCustomizer" })
    @ConditionalOnProperty(prefix = "powsybl-ws.autoconfigure", name = "tomcat-customize.enable", matchIfMissing = true)
    @Bean(name = "powsyblTomcatConnectorCustomizer")
    TomcatConnectorCustomizer powsyblCustomizeTomcatConnector(PowsyblWsCommonProperties properties) {
        return new TomcatCustomization(properties.getTomcatCustomize());
    }
}
'''.replace("import org.springframework.context.annotation.Configuration;\n", "")),
        "ns-no-ordering": (NS, ns_args, client, lambda s: s.replace("converters.remove(i);\n                converters.add(0,", "converters.set(i,")),
        "ns-no-fallback": (NS, ns_args, client, lambda s: s.replace("        var converter = createMapping();\n        converter.getObjectMapper().enable(MapperFeature.DEFAULT_VIEW_INCLUSION);\n        converters.add(0, converter);\n", "")),
        "ns-no-dates": (NS, ns_args, client, lambda s: s.replace("            .configure(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS, false)\n", "")),
        "ns-no-view-inclusion": (NS, ns_args, client, lambda s: s.replace(".enable(MapperFeature.DEFAULT_VIEW_INCLUSION)", "").replace("import com.fasterxml.jackson.databind.MapperFeature;\n", "")),
        "ns-no-copy": (NS, ns_args, client, lambda s: s.replace("c.getObjectMapper().copy()", "c.getObjectMapper()")),
        "ns-fallback-no-enable": (NS, ns_args, client, lambda s: s.replace("        converter.getObjectMapper().enable(MapperFeature.DEFAULT_VIEW_INCLUSION);\n", "")),
        "nm-main-bom": (ROOT / "backend/libs/network-modification", ["-Dtest=GroovyScriptTest", "test"], ROOT / "backend/libs/network-modification/pom.xml", lambda s: s.replace("<powsybl-ws-dependencies.version>2.35.0-SNAPSHOT</powsybl-ws-dependencies.version>", "<powsybl-ws-dependencies.version>2.34.0</powsybl-ws-dependencies.version>")),
    }
    for name in sys.argv[1:] or cases:
        run(name, *cases[name])