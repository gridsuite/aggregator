### Spring Boot 4 migration: empirical minimization audit

**Status: substantial but partial verification, not a certificate that every migration hunk is minimal.** The scope is the 43 initialized submodule repositories currently checked out on `springboot4` (8 build/library repositories and 35 servers). No other branch was checked out or fetched. The original migration is compared to local `main`; the computation UUID-comparison change already present on local `main` is not counted as migration work.

This report distinguishes a failing counterfactual (evidence of necessity), a regression baseline (evidence of exercised compatibility only), a justified simplification, and an unverified hypothesis. Passing tests alone do not prove a change necessary or unnecessary. Imported package moves, required API signatures, module relocation and version alignment were treated as mechanical unless a behavioral question arose.

### Read these reports

| Scope | Detailed evidence and limitations |
|---|---|
| Both build repositories and six libraries | [Libraries and BOMs](boot4-audit-libraries.md) |
| Dynamic mapping, network modification, config server | [Persistence](boot4-audit-persistence.md) |
| Security/sensitivity, both dynamic analysis services, gateway, explore, CGMES, user admin | [Behavior and test wiring](boot4-audit-behavior.md) |
| Remaining modular-service/dependency cases, including monitor | [Server modules](boot4-audit-modules.md) |
| Case import, case, directory, network conversion, study, timeseries | Findings below |

Reports give the actual Maven commands, test selectors, failure messages and coverage boundaries. Full local outputs are retained under `docs/boot4-parent-evidence/`, `docs/boot4-audit-evidence/`, `docs/boot4-*.log`, and the persistence repositories' `boot4-audit-*.log` files. The [committed evidence digest](boot4-audit-output-digest.md) contains bounded excerpts rather than multi-megabyte application logs; the [repository manifest](boot4-audit-repositories.json) pins current and comparison refs. Original experimental outputs are historical records, not all passing runs. Sub-audit references to “no commits” describe their handoff state; the final consolidation commits are listed below.

### Important experimental correction

Early source-removal trials in case-import and study appeared to pass through incremental compilation. Freshly compiled trials failed. These initial apparent passes are **invalid necessity/removal evidence**, and their proposed removals were discarded before committing. Clean restored runs pass. Every retained simplification was subsequently verified with a clean build of its affected test scope; detailed reports explicitly qualify earlier incremental experiments. A negative trial that fails on a newly compiled changed path is stronger than an incremental pass, but still does not establish unexecuted paths.

### Environment and reproducibility

Maven runs with JDK 25; the default standalone `java` is Java 11. Boot `4.0.8` is resolvable in this environment. Initial missing/stale local snapshots were genuine environment problems, not proof against a source hunk:

```sh
mvn -B -ntp -f backend/build/powsybl-ws-dependencies/pom.xml install
mvn -B -ntp -f backend/build/dependencies/pom.xml install
mvn -o -B -ntp -f backend/libs/computation/pom.xml install
```

The computation install ran and passed all 62 tests. Refreshing its JAR **and POM** removed old Boot/Jackson linkage and transitive AWSpring 3.4.2 problems in later server contexts. The refreshed loadflow dependency tree resolves AWSpring 4.0.0 without server overrides. Diagnostic trials that disabled S3 were not treated as full application passes; restored-context reruns without that exclusion are separately recorded.

Docker is usable, but not every external image is accessible. MinIO/Dynawo pulls timed out. Elasticsearch startup also exceeded a short default deadline under concurrent test load; one directory rerun used a temporary 180-second startup allowance, then restored the original source. External-service failures are recorded as blockers, not attributed to the migration without evidence.

### Concrete non-obvious necessity proofs

| Change under review | Without it / empirical observation | Decision |
|---|---|---|
| Case-import compares HTTP status codes rather than enum identity | Fresh `CaseImportTest` with original equality: expected 422, actual 400. A direct Spring 7 probe prints `valueOf(422): 422 UNPROCESSABLE_CONTENT`, equality with `UNPROCESSABLE_ENTITY` is false, code equivalence true | Keep equivalence, simplify to `isSameCodeAs` |
| Study removes a strict form Content-Type matcher | Fresh `StudyControllerCreationTest` with matcher restored: create-case calls return 404 from WireMock; nearest-stub diagnostic shows missing request Content-Type | Keep this test adaptation; upstream request media-type semantics still merit review |
| Network-store chooses Jackson 2 ahead of Jackson 3 | Real resource conversion fails with Jackson 3 `InvalidDefinitionException` for abstract `IdentifiableAttributes` | Keep converter precedence |
| Network-store supplies a Jackson 2 fallback | Removing it produces conversion failures, including unsupported `MappingJacksonValue` handling | Keep fallback |
| Network-store preserves date-string serialization | Clone request test rejects timestamp output instead of the expected ISO `caseDate` | Keep date setting |
| Network-store explicitly enables views on a copied injected mapper | Missing `id` JSON path without inclusion; original shared mapper is mutated without copying | Keep inclusion and copying for injected mappers |
| Dynamic margin/security clients prepend their custom converter | Appending selects the preceding mapper, which rejects lowercase enum JSON in real response extraction | Keep index-zero insertion |
| Security/sensitivity clients add a converter if Jackson 2 is absent | Without fallback, real extraction rejects lowercase `ready` in security and literal `NaN` in sensitivity | Keep fallback |
| Explicit Mockito initialization | Tested CGMES, sensitivity, explore-directory and user-admin variants fail with uninitialized mocks without the extension | Keep tested extensions; analogous untested additions are not individually certified |
| Explore attaches identity to the request | Removed request user: expected 403, actual 200 despite method-level identity | Keep tested request identity |
| Gateway uses `editStub` for existing JWKS stub | Replacing it with `stubFor` fails with `Duplicate stub mapping ID` | Keep replacement semantics |
| Gateway leaves Spring Cloud Contract WireMock API | Tested Contract 5 alternative cannot compile `AutoConfigureWireMock` | Retain working integration; not proof against every conceivable alternative |
| Jetty EE10 servlet override | Real WireMock HTTP smoke test without override: `NoSuchMethodError: Environment.ensure(String)` | Keep servlet override; other two overrides not individually justified by this basic probe |
| Geo-data uses Boot Liquibase starter | Replacing starter with `liquibase-core`: schema validation reports missing `line_entity` | Keep starter; applying this result to other repositories is architectural inference |
| Geo-data retains Jackson 2 bridge | Removing it: missing Jackson 2 `ObjectMapper` beans | Keep bridge there; not individual proof for every service's direct dependency |

Persistence-specific counterfactuals and error messages are in the persistence report. The security-analysis empty-collection normalization is also tested in the behavior report; it must not be dismissed merely as an unrelated semantic addition.

### Additional six-repository results

| Repository | Actual evidence | Boundary |
|---|---|---|
| `case-import-server` | Original equality fails after fresh compilation; final `isSameCodeAs` clean run passes all 6 `CaseImportTest` cases | Only selected class, not a live remote case service |
| `powsybl-case-server` | Rest5Client retains `getNodes()`. New real-client regression clean-passes: first node, text/plain response, and changed live node list | Full `SupervisionControllerTest` context blocked by MinIO image pull |
| `directory-server` | With unchanged migration logic and temporary longer ES startup allowance, `DirectoryTest,DirectoryControllerTest` pass 84 tests | Default-timeout baseline failed under load; allowance was not retained |
| `powsybl-network-conversion-server` | ES 8 trial with adequate startup allowance fails: `Invalid or missing [X-Elastic-Product] header`; Boot-managed client sends REST compatibility headers for 9 | Supports major-version alignment; does not prove exact 9.2.8 patch. ES9 baseline still blocked by MinIO pull |
| `study-server` | Strict original Content-Type matcher fails after compilation; restored migration clean-passes 4 `StudyControllerCreationTest` cases | ES DSL updates are API adaptation; full study suite not claimed |
| `timeseries-server` | Real PostgreSQL-backed `TimeSeriesIT` passes (one substantial integration test) | Does not independently prove every POM declaration indispensable |

The case-server MinIO interface-to-base-class extraction is **not proved necessary**: a separate probe against its real Spring test classpath discovers `@DynamicPropertySource` on both an implemented interface and an abstract superclass. Because the complete MinIO contexts could not run, no speculative hierarchy rewrite was retained. This is a candidate for later minimization, not a confirmed removable change.

### Retained improvements

Each changed submodule has one audit commit, including an explanation and verification in its commit message. No commits were made to unchanged submodules; no changes were pushed.

| Repository | Commit | Result |
|---|---|---|
| `case-import-server` | `695d84d` | Replace numeric extraction on both sides with the smaller `isSameCodeAs` migration |
| `powsybl-case-server` | `e4f93d2` | Retain main's live-client host lookup through Rest5Client instead of rewriting it around configured URI strings; add node-update regression |
| `libs/powsybl-network-store` | `49a33136` | Remove redundant fallback-mapper default view enablement; add converter/view regressions |
| `libs/powsybl-ws-commons` | `7517946` | Remove redundant explicit nested-configuration import; add absent-module coverage |
| `libs/network-modification` | `b98025c` | Adapt exact Groovy 5 diagnostic expectation; preserve exact assertion and add invalid-lookup/unchanged-state checks |
| `sensitivity-analysis-server` | `de6080b` | Remove no-op stubbing/unneeded leniency; add real-converter fallback tests |
| `security-analysis-server` | `1b16b80` | Add converter fallback necessity regression |
| `dynamic-margin-calculation-server` | `6b1bec4` | Add converter precedence regression |
| `dynamic-security-analysis-server` | `82553dd` | Add converter precedence regression |
| `config-server` | `9bf6809` | Remove redundant JDBC H2 flag while retaining the required R2DBC flag; 3 clean tests pass |
| `powsybl-network-store-server` | `b9ea1a4f` | Restore both test modules from main; clean reactor compiles both and passes 116 tests |

Clean validation includes the complete 640-test network-modification library suite, complete 34-test ws-commons suite, complete selected model/IIDM/client reactor (96 client tests), 13 selected sensitivity tests, and focused converter/host/status tests. These are deliberately scoped claims, not a full build of every reactor/profile.

### Remaining work before claiming an entirely minimal migration

* Individual necessity is not established for every direct Jackson/RestClient/WebClient/test dependency or every mapper preference property in all 35 servers. Representative proofs must not be represented as 35 separate counterfactuals.
* All request identities/captor extensions, exact historical JSON wire contracts, real upgraded database schemas and deployment-specific profiles need additional coverage; read the per-scope limitations.
* Optional Tomcat nesting, two Jetty overrides and the MinIO hierarchy change have passing alternatives in limited probes, but no complete empirical removal justification. They were conservatively retained.
* External image availability, bounded timeouts and any final unresolved baseline failures are listed in the detailed reports. Existing disabled integration modules are not counted as passing coverage.

Final refreshed clean full suites also pass for loadflow (55), shortcircuit (197), voltage-init (31) and monitor-core (278), without experimental AWS overrides. Network-store-server's disabled module entries were restored; its later Failsafe integration/TCK phases remain unvalidated. Dynamic-simulation completed 41 tests with one error: the worker reports no DynaFlow version output, then the result message is absent. Its required `powsybl/java-dynawo:3.1.0` image is not present locally; an actual pull attempt fails with Docker Hub `context deadline exceeded`. No production workaround or disabled test was introduced for this unavailable runtime.

**Bottom line:** several subtle migration edits are demonstrably necessary, and several redundancies were safely removed. The evidence does not justify the stronger assertion that every non-obvious change in every repository has been proved necessary; unproven areas are explicitly left open rather than hidden behind passing subset tests.