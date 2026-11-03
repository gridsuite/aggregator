### Owned-server migration audit

Scope: the 18 repositories below on `springboot4`, including `monitor-core`, excluding all delegated repositories listed in `tools/boot4_audit_baselines.py`. The historical conversion-server baseline belongs to the parent and is not claimed here. No commits or permanent dependency simplifications were made. Counterfactual dependency edits were restored byte-for-byte by `tools/boot4_modules_probes.py`; the validated restoration of network-store's two disabled reactor modules is retained.

### Evidence and freshness

`docs/boot4-audit-evidence/baselines.json` records historical baseline commands and outcomes; `<repo>.log` contains their output. These ordinary `mvn test` passes **are not clean compilation proof**. Successful cached compilation cannot establish that an added dependency is redundant. Full `git diff main...HEAD` changes were subsequently read for all 18 repositories using individual repository commands, splitting larger diffs by POM/main/test paths and monitor submodule/client/service paths to avoid truncation. Changed-file inventories were cross-checked against the paths read; all changed files were covered. This supersedes the earlier incomplete combined-diff review.

The probe script ran actual `mvn -o -B -ntp clean test` commands, with a test selector only where explicitly noted below. Each probe has a matching `<repo>-<label>.json` and `.log` in the evidence directory. No skip flags were used. All successful removal probes below forced clean recompilation; none is proposed as a permanent simplification.

After the parent's snapshot cache refresh, `tools/boot4_refresh_validation.py` ran unmodified dependency graphs with `mvn -o -B -ntp clean test`, bounded at 600 seconds per repository. Matching `*-refreshed-clean.json` / `.log` record actual results. Loadflow, shortcircuit, voltage-init and monitor-core passed; dynamic-simulation completed with failure in 7:11 rather than timing out. A separate invocation of the same runner passed network-store with both original modules reenabled (48.598 seconds). Its JSON `pom_transform: null` means the runner makes no POM edits: the two module restoration lines were already present when invoked.

### Coverage matrix

Counts describe the logged baseline, not a guarantee of integration coverage. All paths are under `backend/servers/`.

| Repository | Ordinary baseline | Clean/counterfactual coverage and limits |
| --- | --- | --- |
| `powsybl-single-line-diagram-server` | 175 passed | No clean or individual dependency-removal proof |
| `network-map-server` | 423 passed | No clean or individual dependency-removal proof |
| `loadflow-server` | Historical stale graph: 55 run, 48 errors | Refreshed original graph: full clean suite, 55 passed without overrides |
| `actions-server` | 20 passed | No clean or individual dependency-removal proof; URI-builder substitution not independently counterfactually tested |
| `config-notification-server` | 9 passed | No clean or dependency necessity proof |
| `dynamic-simulation-server` | Timed out twice at 180 seconds | Longer full clean run: 41 run, 1 error; DynaFlow version command returns no output, then IEEE14 result message is absent |
| `filter-server` | 58 passed | No clean or individual dependency-removal proof |
| `report-server` | 26 passed | No clean or individual dependency-removal proof |
| `directory-notification-server` | 10 passed | No clean or dependency necessity proof |
| `geo-data-server` | 19 passed | Clean baseline/restoration: 19 passed each; Jackson and Liquibase negative probes below |
| `shortcircuit-server` | Historical stale graph: 81 run, 34 errors | Refreshed original graph: full clean suite, 197 passed without overrides |
| `study-notification-server` | 20 passed | No clean or dependency necessity proof |
| `voltage-init-server` | Historical stale graph: 31 run, 22 errors | Refreshed original graph: full clean suite, 31 passed without overrides |
| `powsybl-network-store-server` | Original reduced reactor: 104 passed | Both modules restored; full clean reactor passes, server 104 + integration module 12 tests; TCK test sources compile, but Failsafe `*IT`/TCK execution not claimed |
| `study-config-server` | 109 passed | Clean baseline/removal/restoration of RestClient starter: only `SingleLineDiagramServiceTest`, 5 passed each |
| `user-identity-oidc-replication-server` | 18 passed | No clean or individual dependency-removal proof |
| `monitor-notification-server` | 4 passed | No clean or dependency necessity proof |
| `monitor-core` | Not in historical runner | Full clean reactor passed: commons 19, monitor-server 170 and worker 89 tests (278 total); AWSpring 4, Jackson customizer and relocated JPA/MVC/RestClient test annotations compile and tested paths pass; no individual necessity or live S3 proof |

### Empirical dependency findings

* **Jackson 2 bridge:** `geo-data-server-without-jackson2` clean test fails with 14 errors out of 19 and missing `com.fasterxml.jackson.databind.ObjectMapper` beans. Clean baseline and restored suite both pass 19 tests. This proves the bridge is necessary for that repository's tested configuration, not that every other repository independently needs a direct declaration. The preferred-JSON-mapper property was not separately removed, nor were all MVC wire formats compared against the pre-migration version.
* **Liquibase starter:** replacing only the starter coordinates with `org.liquibase:liquibase-core` in geo-data produces 13 errors out of 19, including Hibernate schema validation `missing table [line_entity]`. Baseline and restoration pass cleanly. Boot's modular auto-configuration is required there; extending this conclusion to other repositories is architectural inference, not per-repository empirical proof.
* **RestClient starter:** study-config's five `SingleLineDiagramServiceTest` tests pass after removing the direct `spring-boot-starter-restclient` declaration with clean compilation. This establishes only that these tests remain supported by the remaining dependency graph. It does not prove full production auto-configuration, all service tests, or other servers' declarations redundant. No permanent removal was made. RestClient test-starter and customizer-import removals were not separately probed.
* **AWSpring mismatch — historical blocker superseded:** earlier loadflow, shortcircuit and voltage-init logs failed during context initialization with `NoSuchMethodError: PropertyMapper$Source.whenNonNull()`, and the then-installed computation snapshot resolved AWSpring `3.4.2`. Temporary AWSpring 4 overrides passed clean suites and were restored. The parent subsequently refreshed stale snapshots (not a new central fix). Fresh full clean suites now pass on all three original graphs without local overrides: **55 / 197 / 31** tests. Therefore no unresolved AWS mismatch is claimed for the current cache. Successful context/test initialization is not a live S3 integration test.

### Review findings and outstanding proof

* The network-store migration disabled `network-store-integration-test` and `network-store-iidm-tck` in the root POM. Both original `main` module entries were restored and retained after the full clean reactor passed with no migration compile fixes required: server 104 tests, integration module `NetworkStoreValidationTest` 12 tests. Both modules' test sources were freshly compiled. This refutes a compilation-based need to remove them on the current graph. It does **not** certify Failsafe integration or IIDM TCK execution: `clean test` stops before `integration-test`/`verify`, and TCK's existing `integration.skip=true` is activated to false by its `tck` profile. No skips or profiles were added to bypass failures; those later-phase suites remain unvalidated.
* BOM/snapshot version bumps, relocated Boot test annotations, new web/JPA test starters, Jackson mapper preference, and URI-builder substitutions appear throughout the diffs. Ordinary passing tests give regression evidence only for executed paths. Independent necessity counterfactuals for every added declaration, exact pre/post JSON behavior, deployment profiles and live external services remain unproven.
* All 18 full diffs contain no Mockito-specific changes. Mockito references in context are unchanged; no Mockito migration simplification is claimed or separately tested. Network-map additionally removes its JUnit 5.13.4 BOM override and updates network-store to 1.52 snapshots; its ordinary 423-test pass is regression evidence, not fresh compilation or isolated BOM-removal proof. Study-notification adds the WebClient starter; no independent necessity probe was run.
* Dynamic-simulation's longer clean run genuinely completed: 41 tests, one error in `DynamicSimulationControllerIEEE14Test.test01GivenCurvesAndEvents:216`. The worker throws `PowsyblException: No output for DynaFlow version command` from `DynawoUtil.getDynawoVersion` (log lines 1677–1717); the test subsequently receives no result message after 40 seconds and dereferences null. Rabbit connection refusals also occur, but are not the only observed blocker. No assertion, timeout or test was weakened. A working native Dynawo/DynaFlow installation and rerun are needed to validate that path; no speculative application fix was made.