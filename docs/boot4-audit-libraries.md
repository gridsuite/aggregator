### Scope and outcome

Audit date: 2026-11-03. Exclusive scope: the eight `springboot4` repositories below; no servers changed. Reviewed `git diff main...HEAD`, including production code, resources, tests and POMs. Versions, package relocations, Boot module splits and the response-error-handler signature are mechanical migration changes and were not individually reverted merely to demonstrate compiler errors.

**Parent handoff:** the requested shared-cache installation succeeded, in order: `com.powsybl:powsybl-ws-dependencies:2.35.0-SNAPSHOT`, then `org.gridsuite:gridsuite-dependencies:51.2.0-SNAPSHOT`. Installation completed at approximately 13:24 local time. No declared target version was changed, and no experimental BOM variant was installed. Boot **4.0.8 is available in this environment**: the tests actually start with that version. No missing underlying BOM blocked these installs. Logs: `docs/boot4-bom-ws-install.log`, `docs/boot4-bom-gridsuite-install.log`.

Only two production simplifications were made: remove ws-commons' redundant explicit nested-configuration `@Import`, and remove redundant `DEFAULT_VIEW_INCLUSION` enablement on the newly created fallback mapper. Retained the substantive Jackson compatibility bridge, date handling, mapper copying, optional Tomcat boundary and all three Jetty overrides. Added focused regression tests; no assertions weakened, versions downgraded permanently, commits made or server files edited.

### Environment and commands

`mvn` uses JDK 25; the default `java` CLI is Java 11. The tests below run through Maven, not the default CLI. Docker was available but these library tests did not require containers. Commands are from the aggregator root.

```sh
mvn -version
mvn -B -ntp -f backend/build/powsybl-ws-dependencies/pom.xml install
mvn -B -ntp -f backend/build/dependencies/pom.xml install
```

Shared cache installation was explicitly authorized by the parent. Underlying local `powsybl-parent` and `powsybl-dependencies` were not changed or installed experimentally. The BOM logs show successful model resolution; the migration BOMs were the missing local artifacts.

```sh
mvn -B -ntp -f backend/libs/actions/pom.xml test
mvn -B -ntp -f backend/libs/computation/pom.xml test
mvn -B -ntp -f backend/libs/network-modification/pom.xml test
mvn -B -ntp -f backend/libs/powsybl-case-datasource/pom.xml test
mvn -B -ntp -f backend/libs/powsybl-ws-commons/pom.xml test
mvn -B -ntp -f backend/libs/powsybl-network-store/pom.xml -pl network-store-client -am test
```

Each has a `docs/boot4-baseline-*.log` (the final network-store run is `docs/boot4-ns-final.log`). Initial broad network-store baseline was superseded by the completed targeted reactor run; do not treat an unfinished broad-run log as a passing full-repository test.

### Repository coverage matrix

| Repository | Main-to-HEAD changes reviewed | Empirical coverage / result |
|---|---|---|
| `backend/build/powsybl-ws-dependencies` | Boot 4.0.8, Cloud 2025.1.0, AWS 4.0.0, three Jetty EE10 overrides, release version | Actual install passes; exact-BOM WireMock/Jetty HTTP probe passes; removal trials below |
| `backend/build/dependencies` | Migration BOM version and ws BOM import version | Actual install passes after ws BOM; parent can resolve 51.2.0-SNAPSHOT |
| `backend/libs/actions` | ws BOM version | 17 tests pass |
| `backend/libs/computation` | ws BOM, AWS 4.0.0, Jackson2 and restclient test modules, customizer/test imports and trailing blank-line removal | 62 tests pass |
| `backend/libs/network-modification` | ws BOM version; follow-up exact Groovy diagnostic adaptation | Clean full suite: 640 tests pass; invalid-generator lookup and unchanged valid-generator target explicitly asserted |
| `backend/libs/powsybl-case-datasource` | Boot version, restclient module and builder import | Six tests pass |
| `backend/libs/powsybl-network-store` | Boot version, restclient/Jackson2 modules, converter construction/ordering/fallback/views/dates, builder/test imports, error-handler signature | Final model + IIDM implementation + client reactor passes; client has 96 tests including three new converter tests |
| `backend/libs/powsybl-ws-commons` | Boot/Tomcat module/imports, optional nested config, property injection, imperative HTTP factory property rename | Final full suite: 34 tests pass, including new missing-Boot-Tomcat-module case |

### Counterfactual method and reproduction

`tools/boot4_libraries_counterfactual.py` makes one source perturbation at a time, invokes real Maven tests, writes the full command/output into `docs/boot4-<case>.log`, and restores original bytes in `finally`. Run against the pre-simplification migration HEAD for cases removing lines already eliminated by this audit. Its process status alone is not the test result: it prints each Maven exit code and deliberately continues across expected failures. Do not run it concurrently with another build or edit of the same repository.

```sh
python3 tools/boot4_libraries_counterfactual.py ns-no-ordering ns-no-fallback ns-no-dates ns-no-view-inclusion ns-no-copy ns-fallback-no-enable
python3 tools/boot4_libraries_counterfactual.py ws-no-import ws-method-condition ws-flattened ws-flattened-current-guards
python3 tools/boot4_libraries_counterfactual.py nm-main-bom
python3 tools/boot4_libraries_jetty.py
```

Network-store counterfactual command:

```sh
mvn -B -ntp -f backend/libs/powsybl-network-store/pom.xml -pl network-store-client -am '-Dtest=*ClientTest,RestClientConverterTest' -Dsurefire.failIfNoSpecifiedTests=false test
```

`failIfNoSpecifiedTests=false` permits upstream reactor modules without the selected client tests; it does not skip the selected tests. The final validation uses **no test selection** and runs the entire selected reactor.

### Jackson compatibility: necessity established

| Removed hunk / behavior | Baseline | Counterfactual and captured evidence | Decision |
|---|---|---|---|
| Move an existing Jackson2 converter to index zero | Mixed Jackson3-before-Jackson2 resource GET passes for both constructors | `boot4-ns-no-ordering.log`: both new mixed-converter tests error; `tools.jackson.databind.exc.InvalidDefinitionException: Cannot construct instance of ... IdentifiableAttributes ... abstract types either need to be mapped to concrete types` at `TopLevelDocument["data"] -> Resource["attributes"]` | Keep: Jackson3 cannot interpret the model's Jackson2 polymorphism |
| Add a Jackson2 fallback when builder has none | Existing client suite passes | `boot4-ns-no-fallback.log`: `HttpMessageConversionException: Type definition error: ... IdentifiableAttributes` and `UnsupportedOperationException: MappingJacksonValue is not supported, use hints instead` | Keep |
| Disable `WRITE_DATES_AS_TIMESTAMPS` | Existing clone test accepts ISO date | `boot4-ns-no-dates.log`: `BufferedNetworkStoreClientTest.testClone` request-body assertion fails, expecting `"caseDate":"2018-01-01T00:00:00Z"` rather than the timestamp emitted without the setting | Keep |
| Enable `DEFAULT_VIEW_INCLUSION` on an existing builder mapper | New view-aware update test with an initially disabled shared mapper passes | `boot4-ns-no-view-inclusion.log`: new `testViewIncludesUnannotatedAttributesWithoutMutatingSharedMapper` fails: `No value at JSON path "$[0].id"` | Keep |
| Copy the builder mapper before enabling views | Shared original remains disabled | `boot4-ns-no-copy.log`: assertions expecting the original mapper to remain disabled fail (`expected: <false> but was: <true>`) | Keep: mutating injected shared state is observable |
| Enable views again on the newly built fallback mapper | Client regression suite passes | `boot4-ns-fallback-no-enable.log`: selected client suite plus new converter tests pass without the line | Remove only this redundant line; new fallback mapper already defaults to inclusion |

The first view-inclusion trial stopped at an unused-import Checkstyle error; it was corrected by also removing the now-unused import, then rerun. An intermediate passing trial lacked injected-mapper view-update coverage; that gap was closed with the new test before making the decision. Likewise, the original client tests alone did not expose a Jackson3-before-Jackson2 builder: the new tests reproduce the failure on both constructors. These initial passes are not evidence that the underlying behavior is dispensable.

New tests in `RestClientConverterTest` use real converters, a real `RestTemplateBuilder`, a mock HTTP transport and actual model deserialization/view-aware request serialization. They do not replace the converter implementations with stubs.

### Optional Tomcat configuration

Baseline and final full ws-commons suites pass. Existing tests cover non-web contexts, absent Tomcat engine, disabled customization and enabled customization; the new `testWhenBootTomcatModuleNotPresent` additionally filters `TomcatConnectorCustomizer`, asserts successful startup, retains the main auto-configuration and asserts no Tomcat customizer bean.

* `boot4-ws-no-import.log`: removing only `@Import` and its import passes. Member `@Configuration` discovery already registers the nested configuration. This is the applied simplification; `boot4-ws-final.log` confirms 34 passing tests after it.
* `boot4-ws-method-condition.log`: moving classpath condition to the bean method (keeping the nested configuration) also passes these tests. No production change made based on that alone.
* `boot4-ws-flattened.log`: main's old flat implementation, with only the Boot package updated, fails the new missing-Boot-module test: `not to have a bean of name: "powsyblTomcatConnectorCustomizer" but found ... TomcatCustomization`. This specifically establishes that the old engine-only condition is insufficient, **not** that nesting is independently necessary.
* `boot4-ws-flattened-current-guards.log`: flattening while retaining both current class-name guards and method parameter injection passes all 34 tests. Thus nesting is **not empirically proved necessary by this suite**. Retained it because `FilteredClassLoader` does not demonstrate every physically absent-class linking path; a genuinely minimal-runtime consumer classpath test would be needed before removing the optional dependency isolation boundary confidently.

The constructor no longer eagerly injects the properties bean; property binding remains covered by the existing positive and invalid-property tests. The new HTTP client factory property path is a mechanical Boot property relocation; no direct assertion of the actual selected factory was added, so that detail is not independently empirically proven here.

### Jetty BOM overrides

`tools/boot4_libraries_jetty.py` copies the **exact** migration BOM into an uninstalled test POM under `tools/boot4-libraries-jetty-probe`, adds only WireMock and JUnit test dependencies and JDK25 compiler settings, then removes each override separately. It runs `dependency:tree test`. `JettyCompatibilityTest` starts a real WireMock listener, performs a real HTTP GET and checks its response. No BOM variant enters the shared cache.

| Variant | Result | Evidence |
|---|---|---|
| All current overrides | HTTP test passes | `boot4-jetty-baseline.log`: core + all EE10 at 12.1.12 |
| Remove all three | Runtime error | `boot4-jetty-without-all.log`: `NoSuchMethodError: 'org.eclipse.jetty.util.component.Environment org.eclipse.jetty.util.component.Environment.ensure(java.lang.String)'` from `ServletContextHandler.<clinit>` |
| Remove servlet only | Same runtime error | `boot4-jetty-without-jetty-ee10-servlet.log` |
| Remove servlets only | Basic HTTP test passes | `boot4-jetty-without-jetty-ee10-servlets.log`: EE10 servlets falls to WireMock's 12.0.8 while core remains 12.1.12 |
| Remove webapp only | Basic HTTP test passes | `boot4-jetty-without-jetty-ee10-webapp.log`: EE10 webapp falls to 12.0.8 while core remains 12.1.12 |

The servlet override is empirically necessary. The other two are **not independently proven necessary by this smoke test**, but removal produces a mixed-version Jetty classpath; neither is removed on the strength of an HTTP test that does not exercise all servlet filters or webapp configuration. Their broader-path necessity remains a coverage gap, not an asserted fact. An initial probe failed to compile because the inherited compiler default was Java 8; corrected only the disposable probe's compiler settings to 25 and reran all variants. Reported outcomes above are from the corrected probe.

### Groovy diagnostic migration: resolved follow-up

`docs/boot4-baseline-network-modification.log`: 640 tests, one assertion failure in `GroovyScriptTest.checkModification:62`:

```text
expected: Cannot set property 'targetP' on null object
 but was: Cannot invoke "Object.getClass()" because "obj" is null
```

The original migration diff here is only the ws BOM version. The earlier temporary old-BOM trial (`boot4-nm-main-bom.log`) was not clean and is therefore historical evidence only, not a fresh-compilation proof. The follow-up reproduced the exact failure on the unchanged migration stack (`boot4-nm-groovy-before.log`: three tests, one assertion failure). `GroovyScript.apply` directly calls `GroovyShell.evaluate(script)` without translating exceptions; the script still dereferences the deliberately absent generator. Resolved dependency evidence (`boot4-nm-groovy-dependencies.log`) identifies `org.apache.groovy:groovy:5.0.8`.

Adapted only the exact expected string in `GroovyScriptTest.checkModification` to `Cannot invoke "Object.getClass()" because "obj" is null`. Kept `assertEquals` and the existing exception assertion, with no alternative accepted message or reduced matcher. Added assertions that the unknown-generator lookup is null before evaluation and that the valid generator's target remains unchanged afterwards. Existing positive script coverage still verifies that a real generator's target becomes 12; empty/blank script checks are unchanged. This establishes the same tested invalid-equipment semantics with the new runtime diagnostic, rather than a production fix or new error translation contract. The clean full suite now passes all 640 tests; no production code or declared version changed.

Other limits: no full network-store repository claim beyond the passing model/IIDM/client reactor; no physical minimal-classpath Tomcat consumer test; no comprehensive webapp/filter-specific Jetty probe; no independent direct HTTP factory selection assertion. No unavailable Boot4 blocker occurred locally. Do not infer server readiness from these library/BOM results.

### Final validation and modifications

* `docs/boot4-ws-final.log`: full ws-commons suite, 34 passing tests after removing redundant `@Import`.
* `docs/boot4-ns-final.log`: complete selected network-store reactor passes **after both final source edits** (client: 96 tests; completed 14:00:01, 2m16s). A previous post-edit attempt hit the 180-second command limit under concurrent build load; rerunning with a 360-second limit completed successfully, without changing code or test selection.
* `docs/boot4-ns-fallback-no-enable.log`: independently, client regression selection plus all three new tests pass with the redundant fallback call removed.
* Production changes are limited to the two removals above. Added `RestClientConverterTest` and the missing-Boot-Tomcat test, audit runners/probe, this report and command/error logs. No commits.

### Fresh-compilation validation (supersedes incremental final runs)

Following the parent's cached-javac warning, ran the exact final simplifications again using `clean test`, with no test selection, skip flags, or shared-cache installation. Earlier counterfactual outcomes above remain incremental observations unless separately stated; do not infer fresh-compilation proof from them. The final clean runs below validate the two applied simplifications on freshly rebuilt classes, not every historical experimental variant.

```sh
mvn -B -ntp -f backend/libs/network-modification/pom.xml clean test
mvn -B -ntp -f backend/libs/powsybl-ws-commons/pom.xml clean test
mvn -B -ntp -f backend/libs/powsybl-network-store/pom.xml -pl network-store-client -am clean test
mvn -B -ntp -f backend/libs/network-modification/pom.xml dependency:tree '-Dincludes=org.apache.groovy:*,org.codehaus.groovy:*'
```

| Final source state | Clean log | Result / completion (local time, 2026-11-03) |
|---|---|---|
| Exact Groovy diagnostic adaptation plus null/state assertions | `docs/boot4-nm-clean-final.log` | BUILD SUCCESS; 640 tests, zero failures/errors/skips; 14:42:35 |
| Redundant nested-configuration `@Import` removed, absent-Boot-Tomcat regression included | `docs/boot4-ws-clean-final.log` | BUILD SUCCESS; 34 tests, zero failures/errors/skips; 14:41:51 |
| Redundant fallback view enablement removed, converter regressions included | `docs/boot4-ns-clean-final.log` | BUILD SUCCESS; all four reactor modules pass; client 96 tests, zero failures/errors/skips; 14:43:03 |

These logs include deletion of repository `target` directories and recompilation of production and test sources. Only repository build outputs were cleaned. Follow-up edits are confined to `network-modification`'s test and this report; ws-commons/network-store sources were validated without further changes. No commits made.
