# Boot 4 persistence/minimal-diff empirical audit

## Scope and outcome

Only dynamic-mapping-server, network-modification-server and config-server were audited on springboot4, using their full `git diff main...HEAD` (large network diff was subsequently read in source/test/entity subsets). No commits were made. Maven 3.9.16 runs Oracle JDK 25; the default java CLI being 11 is not the Maven runtime.

Implemented exactly one simplification: config-server `src/test/resources/application-default.yml`, remove `;CASE_INSENSITIVE_IDENTIFIERS=TRUE` from **Liquibase JDBC only**. Retain the R2DBC option. Clean baseline, clean counterfactual and clean final simplified ConfigTest each pass all 3 tests. No mapping simplification is accepted. All temporary source/POM experiments were restored byte-for-byte; the audit scripts/logs are additional untracked evidence.

## Freshness correction and evidence interpretation

The parent reported cached-javac false passes in caseimport equals/study strict-header experiments (fresh failures 422 vs 400 and missing-header 404). Those experiments are outside this scope; they are not evidence for these repositories. Earlier runs here without `clean` are **provisional**, never proof that removal is safe. They are preserved below rather than silently replaced. No local cached success was used to justify a mapping removal. Restoring source timestamps/content without cleaning is insufficient to establish fresh compilation.

The authoritative reruns use `mvn ... clean test`. Maven clean also removes the config-server file H2 database under target, preventing reuse of an old case-insensitive database. The JDBC removal passed clean three times (initial retry, freshness rerun, final simplified tree). The main-branch automaton mapping fails clean; HEAD passes clean before and after. The initial Mockito removal probes stopped at Checkstyle unused imports, not runtime; corrected probes remove the annotation AND its imports, run clean, fail at runtime, and restored tests pass. No tests/assertions were weakened and no skip flags were used.

## Classification and decisions

### dynamic-mapping-server

* Dependency platform bump, Boot Liquibase/test starters and relocated AutoConfigureMockMvc imports: direct Boot 4 module/package migration. Existing controller/filter suites compile and pass clean (41 tests).
* `FilterClientImpl.fromHttpUrl` -> `fromUriString`: Spring API migration; FilterClientTest (9 tests) included in clean baseline. No separate old-method compiler probe: classified obvious API adaptation, not empirical necessity proof.
* `spring-boot-jackson2`: removal fails in targeted run; retained. That older probe was not clean, so do not claim clean isolation of its necessity.
* AutomatonPropertyEntity removes `@MapsId("automatonId")` and makes the duplicate automaton join read-only. Reinstating the full main version fails MappingControllerTest with UnknownParameterException involving `automaton_properties.automaton_id` (RESTRICT - DELETE). Clean HEAD 41/41, clean old mapping failure, clean restored HEAD 41/41. Retain migration; no speculative alternative mapping.

### config-server

* Platform/starter changes and relocated WebTestClient auto-configuration import: obvious Boot 4 modularization. ConfigTest passes clean.
* Removing both H2 flags, or only the R2DBC flag, with clean tests causes all 3 ConfigTest requests to fail: expected 200 OK but 500; R2dbcBadGrammarException, Table `parameters` not found, candidates `PARAMETERS`. Keep R2DBC flag.
* Removing only JDBC flag passes with target/database deleted by Maven clean. Implemented this test-config simplification, verified final clean 3/3. This does not claim anything about production database case sensitivity.

### network-modification-server

* Platform, Elasticsearch starter/client Rest5Client/core5 HttpHost, Liquibase/test starter, Testcontainers 2 artifact names, auto-configuration exclusion/package moves: direct API/module migration; clean targeted baseline 78 tests passes, later restored Mockito subset 37 passes.
* Entity changes examined individually: TwoWindingsTransformerCreationEntity ratedU names; BranchModificationEntity embedded value/op names; DeleteAttachingLineEntity; DeleteVoltageLevelOnLineEntity; LineAttachToVoltageLevelEntity; LineModificationEntity; LineSplitWithVoltageLevelEntity; LinesAttachToSplitLinesEntity; TwoWindingsTransformerModificationEntity; VscModificationEntity. Each entire entity was temporarily replaced by main, then restored. Initial shared selector contained nonexistent `TwoWindingsTransformerCreationInBusBreakerTest`, and some runs ended with a no-matching-tests error: **that is not proof of mapping necessity**. Other suites did expose SQL missing columns such as LINE_TO_ATTACH_TO1_ID, B1_OP, OPERATOR_ACTIVE_POWER_LIMIT_SIDE1_OP, BUS_OR_BUSBAR_SECTION_ID1_OP and NEW_LINE1_ID. Corrected creation selector `TwoWindingsTransformerCreationBusBreakerTest` passes baseline and fails old mapping. These per-entity probes were not clean; retain all mappings conservatively, and do not claim every individual annotation has independently proven necessity. Full per-hunk isolation remains incomplete.
* preferred-json-mapper and Jackson2 dependency removal each fails controller probes. Retained; these older probes were not clean. Independent clean removals would strengthen evidence.
* network-store 1.52.0-SNAPSHOT -> 1.51.0 probe fails; retained. Consult exact errors below rather than infer necessity from a failure category alone.
* Four MockitoExtension additions: corrected clean removal of each annotation and its imports fails; clean restoration passes all 37 tests. Strict-stub counterfactual clean fails with UnnecessaryStubbingException. Retain extensions and lenient stub.
* Testcontainers BOM 2.0.5 removal **passes** clean SupervisionControllerTest (10 tests). This is only a simplification candidate, not implemented: EquipmentIndexationTest/real ES compatibility and effective resolved dependency equivalence were not verified. Earlier interrupted BOM experiment was restored before freshness runs.
* Elasticsearch Docker 8.19.10 -> 9.2.8 and exact changed NPE log-message expectation: not separately counterfactually completed. Retained, necessity unproven. Baselines covering selected service/controller tests do not substitute for the real Elasticsearch equipment-indexation suite.

## Commands, execution details and blockers

Run all Maven commands below from `backend/servers/<repo>` indicated for each result. Driver entry points are now `python3 tools/boot4_persistence_audit.py mapping`, `config`, `entities`, `mapping-retry`, `config-retry`, `network-other`, `fresh`, and `finish` from project root (the driver was originally in dynamic-mapping-server and moved to aggregator tools after the audit). Each driver applies one temporary change and restores original bytes in finally. Main-file probes use `git -C <repo> show main:<path>`. Each Maven child has a 300-second timeout. Outer timeout interrupted early mapping/config and network-other execution; absence of a completed result is not success. Do not rerun drivers concurrently against the same repository.

First command accidentally ran Maven at aggregator root (no POM); repeated from the module. Initial config/network attempts failed to resolve gridsuite-dependencies:51.2.0-SNAPSHOT and reported missing managed versions; later retries resolved and ran. This was an environment/dependency availability blocker, not application failure. Some shell wrappers returned tail's success despite Maven failure: use BUILD/test output and driver-recorded subprocess exit, not wrapper exit. RabbitMQ connection-refused logs appeared in passing tests; not suppressed.

No full suite, production PostgreSQL migration, fresh ES 8/9 integration comparison or application launch was completed. No code outside the three repositories was modified except this explicitly requested report in docs. Completion is partial for the original “EVERY non-obvious hunk” demand: retained unproven changes and limitations are enumerated above. No broader minimality claim is made.

## Recorded runs (including provisional and corrected evidence)

The following is generated from retained driver JSON plus matching log lines. The command/exit is exact; log excerpts are deduplicated and bounded to avoid repeating enormous stack traces. Raw logs remain alongside each repository as `boot4-audit-<label>.log`. Fresh and finish runs are authoritative for accepted simplifications; other successes alone are not removal evidence.


### boot4-audit-results-config-retry.json

#### config-server / no-jdbc-option-retry

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 90.4 seconds. Temporary files: `src/test/resources/application-default.yml`.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 43.30 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### config-server / restored-final

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 70.9 seconds. Temporary files: ``.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 32.50 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### boot4-audit-results-config.json

#### config-server / fresh-baseline

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 48.8 seconds. Temporary files: ``.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 26.97 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### config-server / no-h2-options

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `1`; duration: 61.1 seconds. Temporary files: `src/test/resources/application-default.yml`.

```text
Caused by: io.r2dbc.spi.R2dbcBadGrammarException: [42103] [42S03] Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
[ERROR] Tests run: 3, Failures: 3, Errors: 0, Skipped: 0, Time elapsed: 24.07 s <<< FAILURE! -- in org.gridsuite.config.server.ConfigTest
	Caused by: io.r2dbc.spi.R2dbcBadGrammarException: [42103] [42S03] Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
[ERROR]   ConfigTest.testCreateParameters:63 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR]   ConfigTest.testGetParameters:162 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR]   ConfigTest.testUpdateParameters:321 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR] Tests run: 3, Failures: 3, Errors: 0, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### config-server / no-r2dbc-option

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `1`; duration: 51.9 seconds. Temporary files: `src/test/resources/application-default.yml`.

```text
Caused by: io.r2dbc.spi.R2dbcBadGrammarException: [42103] [42S03] Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
[ERROR] Tests run: 3, Failures: 3, Errors: 0, Skipped: 0, Time elapsed: 23.10 s <<< FAILURE! -- in org.gridsuite.config.server.ConfigTest
	Caused by: io.r2dbc.spi.R2dbcBadGrammarException: [42103] [42S03] Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Table "parameters" not found (candidates are: "PARAMETERS"); SQL statement:
[ERROR]   ConfigTest.testCreateParameters:63 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR]   ConfigTest.testGetParameters:162 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR]   ConfigTest.testUpdateParameters:321 Status expected:<200 OK> but was:<500 INTERNAL_SERVER_ERROR>
[ERROR] Tests run: 3, Failures: 3, Errors: 0, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

### boot4-audit-results-entities.json

#### network-modification-server / entities-baseline

`mvn -B -ntp -Dtest=TwoWindingsTransformerCreationInBusBreakerTest,LineModificationTest,TwoWindingsTransformerModificationTest,DeleteAttachingLineTest,DeleteVoltageLevelOnLineTest,LineAttachToVoltageLevelTest,LineSplitWithVoltageLevelTest,LinesAttachToSplitLinesTest,VscModificationTest test`

Exit: `0`; duration: 122.1 seconds. Temporary files: ``.

```text
[INFO] Tests run: 15, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 85.86 s -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerModificationTest
[INFO] Tests run: 8, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.266 s -- in org.gridsuite.modification.server.modifications.LineSplitWithVoltageLevelTest
[INFO] Tests run: 8, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.152 s -- in org.gridsuite.modification.server.modifications.DeleteVoltageLevelOnLineTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.150 s -- in org.gridsuite.modification.server.modifications.DeleteAttachingLineTest
[INFO] Tests run: 8, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.084 s -- in org.gridsuite.modification.server.modifications.LineAttachToVoltageLevelTest
[INFO] Tests run: 15, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.476 s -- in org.gridsuite.modification.server.modifications.VscModificationTest
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 5.198 s -- in org.gridsuite.modification.server.modifications.LineModificationTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.768 s -- in org.gridsuite.modification.server.modifications.LinesAttachToSplitLinesTest
[INFO] Tests run: 86, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / old-TwoWindingsTransformerCreationEntity

`mvn -B -ntp -Dtest=TwoWindingsTransformerCreationInBusBreakerTest test`

Exit: `1`; duration: 60.1 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/creation/TwoWindingsTransformerCreationEntity.java`.

```text
[INFO] BUILD FAILURE
[ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:3.5.5:test (default-test) on project gridsuite-network-modification-server: No tests matching pattern "TwoWindingsTransformerCreationInBusBreakerTest" were executed! (Set -Dsurefire.failIfNoSpecifiedTests=false to ignore this error.) -> [Help 1]
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-BranchModificationEntity

`mvn -B -ntp -Dtest=LineModificationTest,TwoWindingsTransformerModificationTest test`

Exit: `1`; duration: 93.3 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/BranchModificationEntity.java`.

```text
[ERROR] Tests run: 15, Failures: 0, Errors: 15, Skipped: 0, Time elapsed: 51.96 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerModificationTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_33.BUS_OR_BUSBAR_SECTION_ID1_OP" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_33.BUS_OR_BUSBAR_SECTION_ID1_OP" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_33.BUS_OR_BUSBAR_SECTION_ID1_OP" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_33.BUS_OR_BUSBAR_SECTION_ID1_OP" non trouvée
[ERROR] Tests run: 16, Failures: 0, Errors: 16, Skipped: 0, Time elapsed: 1.377 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LineModificationTest
[ERROR] Tests run: 31, Failures: 0, Errors: 31, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-DeleteAttachingLineEntity

`mvn -B -ntp -Dtest=DeleteAttachingLineTest test`

Exit: `1`; duration: 86.7 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/DeleteAttachingLineEntity.java`.

```text
[ERROR] Tests run: 9, Failures: 0, Errors: 9, Skipped: 0, Time elapsed: 32.91 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.DeleteAttachingLineTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_25.LINE_TO_ATTACH_TO1_ID" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_25.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_25.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_25.LINE_TO_ATTACH_TO1_ID" non trouvée
[ERROR] Tests run: 9, Failures: 0, Errors: 9, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-DeleteVoltageLevelOnLineEntity

`mvn -B -ntp -Dtest=DeleteVoltageLevelOnLineTest test`

Exit: `1`; duration: 50.9 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/DeleteVoltageLevelOnLineEntity.java`.

```text
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0, Time elapsed: 30.67 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.DeleteVoltageLevelOnLineTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_26.LINE_TO_ATTACH_TO1_ID" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_26.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_26.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_26.LINE_TO_ATTACH_TO1_ID" non trouvée
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-LineAttachToVoltageLevelEntity

`mvn -B -ntp -Dtest=LineAttachToVoltageLevelTest test`

Exit: `1`; duration: 155.9 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/LineAttachToVoltageLevelEntity.java`.

```text
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0, Time elapsed: 95.76 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LineAttachToVoltageLevelTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_32.NEW_LINE1_ID" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_32.NEW_LINE1_ID" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_32.NEW_LINE1_ID" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_32.NEW_LINE1_ID" non trouvée
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-LineModificationEntity

`mvn -B -ntp -Dtest=LineModificationTest test`

Exit: `1`; duration: 108.1 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/LineModificationEntity.java`.

```text
[ERROR] Tests run: 16, Failures: 0, Errors: 16, Skipped: 0, Time elapsed: 61.08 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LineModificationTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_33.B1_OP" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_33.B1_OP" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_33.B1_OP" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_33.B1_OP" non trouvée
[ERROR] Tests run: 16, Failures: 0, Errors: 16, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-LineSplitWithVoltageLevelEntity

`mvn -B -ntp -Dtest=LineSplitWithVoltageLevelTest test`

Exit: `1`; duration: 112.1 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/LineSplitWithVoltageLevelEntity.java`.

```text
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0, Time elapsed: 57.16 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LineSplitWithVoltageLevelTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_34.NEW_LINE1_ID" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_34.NEW_LINE1_ID" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_34.NEW_LINE1_ID" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_34.NEW_LINE1_ID" non trouvée
[ERROR] Tests run: 8, Failures: 0, Errors: 8, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-LinesAttachToSplitLinesEntity

`mvn -B -ntp -Dtest=LinesAttachToSplitLinesTest test`

Exit: `1`; duration: 100.6 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/LinesAttachToSplitLinesEntity.java`.

```text
[ERROR] Tests run: 7, Failures: 0, Errors: 7, Skipped: 0, Time elapsed: 43.62 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LinesAttachToSplitLinesTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_35.LINE_TO_ATTACH_TO1_ID" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_35.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_35.LINE_TO_ATTACH_TO1_ID" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_35.LINE_TO_ATTACH_TO1_ID" non trouvée
[ERROR] Tests run: 7, Failures: 0, Errors: 7, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-TwoWindingsTransformerModificationEntity

`mvn -B -ntp -Dtest=TwoWindingsTransformerModificationTest test`

Exit: `1`; duration: 122.1 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/TwoWindingsTransformerModificationEntity.java`.

```text
[ERROR] Tests run: 15, Failures: 0, Errors: 15, Skipped: 0, Time elapsed: 66.02 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerModificationTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_42.RATED_U1_OP" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_42.RATED_U1_OP" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_42.RATED_U1_OP" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_42.RATED_U1_OP" non trouvée
[ERROR] Tests run: 15, Failures: 0, Errors: 15, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-VscModificationEntity

`mvn -B -ntp -Dtest=VscModificationTest test`

Exit: `1`; duration: 117.4 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/modification/VscModificationEntity.java`.

```text
[ERROR] Tests run: 15, Failures: 0, Errors: 15, Skipped: 0, Time elapsed: 55.23 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.VscModificationTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_46.OPERATOR_ACTIVE_POWER_LIMIT_SIDE1_OP" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_46.OPERATOR_ACTIVE_POWER_LIMIT_SIDE1_OP" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_46.OPERATOR_ACTIVE_POWER_LIMIT_SIDE1_OP" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_46.OPERATOR_ACTIVE_POWER_LIMIT_SIDE1_OP" non trouvée
[ERROR] Tests run: 15, Failures: 0, Errors: 15, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

### boot4-audit-results-finish.json

#### network-modification-server / clean-no-mockito-ModificationIndexationTest

`mvn -B -ntp -Dtest=ModificationIndexationTest clean test`

Exit: `1`; duration: 62.0 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/ModificationIndexationTest.java`.

```text
[ERROR] Tests run: 14, Failures: 0, Errors: 14, Skipped: 0, Time elapsed: 42.92 s <<< FAILURE! -- in org.gridsuite.modification.server.service.ModificationIndexationTest
[ERROR] Tests run: 14, Failures: 0, Errors: 14, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / clean-no-mockito-ModificationSearchTest

`mvn -B -ntp -Dtest=ModificationSearchTest clean test`

Exit: `1`; duration: 60.1 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/ModificationSearchTest.java`.

```text
[ERROR] Tests run: 2, Failures: 0, Errors: 2, Skipped: 0, Time elapsed: 40.77 s <<< FAILURE! -- in org.gridsuite.modification.server.service.ModificationSearchTest
[ERROR] Tests run: 2, Failures: 0, Errors: 2, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / clean-no-mockito-NetworkModificationApplicatorTest

`mvn -B -ntp -Dtest=NetworkModificationApplicatorTest clean test`

Exit: `1`; duration: 34.8 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java`.

```text
[ERROR] Tests run: 14, Failures: 0, Errors: 14, Skipped: 0, Time elapsed: 16.82 s <<< FAILURE! -- in org.gridsuite.modification.server.service.NetworkModificationApplicatorTest
[ERROR] org.gridsuite.modification.server.service.NetworkModificationApplicatorTest.shouldThrowExceptionOnBadSeverity -- Time elapsed: 0.006 s <<< ERROR!
[ERROR] Tests run: 14, Failures: 0, Errors: 14, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / clean-no-mockito-SupervisionTest

`mvn -B -ntp -Dtest=SupervisionTest clean test`

Exit: `1`; duration: 45.9 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/SupervisionTest.java`.

```text
[ERROR] Tests run: 7, Failures: 0, Errors: 1, Skipped: 0, Time elapsed: 25.61 s <<< FAILURE! -- in org.gridsuite.modification.server.service.SupervisionTest
[ERROR] Tests run: 7, Failures: 0, Errors: 1, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / clean-restored-mockito

`mvn -B -ntp -Dtest=ModificationIndexationTest,ModificationSearchTest,NetworkModificationApplicatorTest,SupervisionTest clean test`

Exit: `0`; duration: 84.8 seconds. Temporary files: ``.

```text
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 46.75 s -- in org.gridsuite.modification.server.service.ModificationIndexationTest
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 4.470 s -- in org.gridsuite.modification.server.service.NetworkModificationApplicatorTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.601 s -- in org.gridsuite.modification.server.service.SupervisionTest
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.868 s -- in org.gridsuite.modification.server.service.ModificationSearchTest
[INFO] Tests run: 37, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### config-server / clean-final-simplified

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 18.0 seconds. Temporary files: ``.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 10.32 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### boot4-audit-results-fresh.json

#### config-server / fresh-head

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 55.9 seconds. Temporary files: ``.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 25.95 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### config-server / fresh-no-jdbc

`mvn -B -ntp -Dtest=ConfigTest clean test`

Exit: `0`; duration: 55.6 seconds. Temporary files: `src/test/resources/application-default.yml`.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 26.26 s -- in org.gridsuite.config.server.ConfigTest
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### dynamic-mapping-server / fresh-head

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest clean test`

Exit: `0`; duration: 78.8 seconds. Temporary files: ``.

```text
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 20.98 s -- in org.gridsuite.mapping.server.ParameterControllerTest
[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.477 s -- in org.gridsuite.mapping.server.MappingControllerTest
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.809 s -- in org.gridsuite.mapping.server.SupervisionControllerTest
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 5.477 s -- in org.gridsuite.mapping.server.ModelControllerTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 6.537 s -- in org.gridsuite.mapping.server.NetworkControllerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 4.689 s -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[INFO] Tests run: 41, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### dynamic-mapping-server / fresh-old-mapsid

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest clean test`

Exit: `1`; duration: 57.1 seconds. Temporary files: `src/main/java/org/gridsuite/mapping/server/model/AutomatonPropertyEntity.java`.

```text
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 17.22 s -- in org.gridsuite.mapping.server.ParameterControllerTest
[ERROR] Tests run: 4, Failures: 0, Errors: 2, Skipped: 0, Time elapsed: 0.584 s <<< FAILURE! -- in org.gridsuite.mapping.server.MappingControllerTest
Caused by: UnknownParameterException(`automaton_properties.automaton_id` for RESTRICT - DELETE : o.g.m.s.m.AutomatonPropertyEntity)
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.408 s -- in org.gridsuite.mapping.server.SupervisionControllerTest
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.484 s -- in org.gridsuite.mapping.server.ModelControllerTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.180 s -- in org.gridsuite.mapping.server.NetworkControllerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.508 s -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[ERROR] Tests run: 41, Failures: 0, Errors: 2, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### dynamic-mapping-server / fresh-restored

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest clean test`

Exit: `0`; duration: 30.3 seconds. Temporary files: ``.

```text
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 10.22 s -- in org.gridsuite.mapping.server.ParameterControllerTest
[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.633 s -- in org.gridsuite.mapping.server.MappingControllerTest
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.028 s -- in org.gridsuite.mapping.server.SupervisionControllerTest
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.070 s -- in org.gridsuite.mapping.server.ModelControllerTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.297 s -- in org.gridsuite.mapping.server.NetworkControllerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.760 s -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[INFO] Tests run: 41, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / fresh-head

`mvn -B -ntp -Dtest=NamingStrategyTest,SupervisionControllerTest,ModificationIndexationTest,ModificationSearchTest,SupervisionTest,NetworkModificationApplicatorTest,LineModificationTest,TwoWindingsTransformerCreationBusBreakerTest clean test`

Exit: `0`; duration: 111.7 seconds. Temporary files: ``.

```text
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 33.37 s -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerCreationBusBreakerTest
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.189 s -- in org.gridsuite.modification.server.modifications.LineModificationTest
[INFO] Tests run: 6, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 4.778 s -- in org.gridsuite.modification.server.modifications.NamingStrategyTest
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.932 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 34.56 s -- in org.gridsuite.modification.server.service.ModificationIndexationTest
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.510 s -- in org.gridsuite.modification.server.service.NetworkModificationApplicatorTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.786 s -- in org.gridsuite.modification.server.service.SupervisionTest
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.590 s -- in org.gridsuite.modification.server.service.ModificationSearchTest
[INFO] Tests run: 78, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / fresh-no-mockito-ModificationIndexationTest

`mvn -B -ntp -Dtest=ModificationIndexationTest clean test`

Exit: `1`; duration: 8.7 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/ModificationIndexationTest.java`.

```text
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/ModificationIndexationTest.java:35:8: Import inutilisé - org.junit.jupiter.api.extension.ExtendWith. [UnusedImports]
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/ModificationIndexationTest.java:39:8: Import inutilisé - org.mockito.junit.jupiter.MockitoExtension. [UnusedImports]
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoExecutionException
```

#### network-modification-server / fresh-no-mockito-ModificationSearchTest

`mvn -B -ntp -Dtest=ModificationSearchTest clean test`

Exit: `1`; duration: 8.6 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/ModificationSearchTest.java`.

```text
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/ModificationSearchTest.java:33:8: Import inutilisé - org.junit.jupiter.api.extension.ExtendWith. [UnusedImports]
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/ModificationSearchTest.java:35:8: Import inutilisé - org.mockito.junit.jupiter.MockitoExtension. [UnusedImports]
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoExecutionException
```

#### network-modification-server / fresh-no-mockito-NetworkModificationApplicatorTest

`mvn -B -ntp -Dtest=NetworkModificationApplicatorTest clean test`

Exit: `1`; duration: 8.0 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java`.

```text
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java:30:8: Import inutilisé - org.junit.jupiter.api.extension.ExtendWith. [UnusedImports]
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java:35:8: Import inutilisé - org.mockito.junit.jupiter.MockitoExtension. [UnusedImports]
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoExecutionException
```

#### network-modification-server / fresh-no-mockito-SupervisionTest

`mvn -B -ntp -Dtest=SupervisionTest clean test`

Exit: `1`; duration: 8.6 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/SupervisionTest.java`.

```text
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/SupervisionTest.java:11:8: Import inutilisé - org.junit.jupiter.api.extension.ExtendWith. [UnusedImports]
[ERROR] /home/harperjon/Projects/aggregator/backend/servers/network-modification-server/src/test/java/org/gridsuite/modification/server/service/SupervisionTest.java:14:8: Import inutilisé - org.mockito.junit.jupiter.MockitoExtension. [UnusedImports]
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoExecutionException
```

#### network-modification-server / fresh-strict-stub

`mvn -B -ntp -Dtest=NetworkModificationApplicatorTest clean test`

Exit: `1`; duration: 39.1 seconds. Temporary files: `src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java`.

```text
[ERROR] Tests run: 14, Failures: 0, Errors: 10, Skipped: 0, Time elapsed: 17.65 s <<< FAILURE! -- in org.gridsuite.modification.server.service.NetworkModificationApplicatorTest
[ERROR] org.gridsuite.modification.server.service.NetworkModificationApplicatorTest.shouldThrowExceptionOnBadSeverity -- Time elapsed: 0.023 s <<< ERROR!
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[1] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[2] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[3] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[4] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[5] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[6] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[7] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[8] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.computeHigherSeverity(List, ApplicationStatus)[9] » UnnecessaryStubbing
[ERROR]   NetworkModificationApplicatorTest.shouldThrowExceptionOnBadSeverity » UnnecessaryStubbing
[ERROR] Tests run: 14, Failures: 0, Errors: 10, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / fresh-no-testcontainers-bom

`mvn -B -ntp -Dtest=SupervisionControllerTest clean test`

Exit: `0`; duration: 102.8 seconds. Temporary files: `pom.xml`.

```text
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 55.00 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / fresh-restored

`mvn -B -ntp -Dtest=NamingStrategyTest,SupervisionControllerTest,ModificationIndexationTest,ModificationSearchTest,SupervisionTest,NetworkModificationApplicatorTest,LineModificationTest,TwoWindingsTransformerCreationBusBreakerTest clean test`

Exit: `0`; duration: 158.0 seconds. Temporary files: ``.

```text
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 39.52 s -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerCreationBusBreakerTest
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 4.096 s -- in org.gridsuite.modification.server.modifications.LineModificationTest
[INFO] Tests run: 6, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 5.353 s -- in org.gridsuite.modification.server.modifications.NamingStrategyTest
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 4.254 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 50.15 s -- in org.gridsuite.modification.server.service.ModificationIndexationTest
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.376 s -- in org.gridsuite.modification.server.service.NetworkModificationApplicatorTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.332 s -- in org.gridsuite.modification.server.service.SupervisionTest
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 2.649 s -- in org.gridsuite.modification.server.service.ModificationSearchTest
[INFO] Tests run: 78, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### boot4-audit-results-mapping-retry.json

#### dynamic-mapping-server / old-mapsid-retry

`mvn -B -ntp -Dtest=MappingControllerTest test`

Exit: `1`; duration: 113.8 seconds. Temporary files: `src/main/java/org/gridsuite/mapping/server/model/AutomatonPropertyEntity.java`.

```text
[ERROR] Tests run: 4, Failures: 0, Errors: 2, Skipped: 0, Time elapsed: 50.68 s <<< FAILURE! -- in org.gridsuite.mapping.server.MappingControllerTest
Caused by: UnknownParameterException(`automaton_properties.automaton_id` for RESTRICT - DELETE : o.g.m.s.m.AutomatonPropertyEntity)
[ERROR] Tests run: 4, Failures: 0, Errors: 2, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### dynamic-mapping-server / no-jackson2

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,FilterClientTest test`

Exit: `1`; duration: 82.3 seconds. Temporary files: `pom.xml`.

```text
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'mappingController' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/controller/MappingController.class]: Unsatisfied dependency expressed through constructor parameter 1: Error creating bean with name 'exportMappingObjectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'exportMappingMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'exportMappingObjectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'exportMappingMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
Caused by: org.springframework.beans.factory.NoSuchBeanDefinitionException: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
[ERROR] Tests run: 4, Failures: 0, Errors: 4, Skipped: 0, Time elapsed: 26.63 s <<< FAILURE! -- in org.gridsuite.mapping.server.MappingControllerTest
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'mappingController' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/controller/MappingController.class]: Unsatisfied dependency expressed through constructor parameter 0: Error creating bean with name 'mappingServiceImpl' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/service/implementation/MappingServiceImpl.class]: Unsatisfied dependency expressed through constructor parameter 3: Error creating bean with name 'filterClientImpl' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/service/client/filter/impl/FilterClientImpl.class]: Unsatisfied dependency expressed through constructor parameter 2: Error creating bean with name 'objectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'objectMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'mappingServiceImpl' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/service/implementation/MappingServiceImpl.class]: Unsatisfied dependency expressed through constructor parameter 3: Error creating bean with name 'filterClientImpl' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/service/client/filter/impl/FilterClientImpl.class]: Unsatisfied dependency expressed through constructor parameter 2: Error creating bean with name 'objectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'objectMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'filterClientImpl' defined in file [/home/harperjon/Projects/aggregator/backend/servers/dynamic-mapping-server/target/classes/org/gridsuite/mapping/server/service/client/filter/impl/FilterClientImpl.class]: Unsatisfied dependency expressed through constructor parameter 2: Error creating bean with name 'objectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'objectMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
Caused by: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'objectMapper' defined in class path resource [org/gridsuite/mapping/server/RestConfig.class]: Unsatisfied dependency expressed through method 'objectMapper' parameter 0: No qualifying bean of type 'org.springframework.http.converter.json.Jackson2ObjectMapperBuilder' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}
[ERROR] Tests run: 18, Failures: 0, Errors: 18, Skipped: 0, Time elapsed: 5.858 s <<< FAILURE! -- in org.gridsuite.mapping.server.ModelControllerTest
[ERROR] Tests run: 9, Failures: 0, Errors: 9, Skipped: 0, Time elapsed: 2.996 s <<< FAILURE! -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[ERROR] org.gridsuite.mapping.server.service.client.filter.FilterClientTest.testUpdateFiltersGivenException -- Time elapsed: 0.014 s <<< ERROR!
[ERROR] org.gridsuite.mapping.server.service.client.filter.FilterClientTest.testDeleteFiltersGivenException -- Time elapsed: 0.001 s <<< ERROR!
[ERROR] org.gridsuite.mapping.server.service.client.filter.FilterClientTest.testCreateFiltersGivenException -- Time elapsed: 0.001 s <<< ERROR!
[ERROR] org.gridsuite.mapping.server.service.client.filter.FilterClientTest.testGetFiltersGivenException -- Time elapsed: 0.001 s <<< ERROR!
[ERROR] org.gridsuite.mapping.server.service.client.filter.FilterClientTest.testDuplicateFiltersGivenException -- Time elapsed: 0.004 s <<< ERROR!
[ERROR]   FilterClientTest.testCreateFiltersGivenException » IllegalState ApplicationContext failure threshold (1) exceeded: skipping repeated attempt to load context for [WebMergedContextConfiguration@3ac8ba5a testClass = org.gridsuite.mapping.server.service.client.AbstractWireMockRestClientTest, locations = [], classes = [org.gridsuite.mapping.server.MappingApplication], contextInitializerClasses = [], activeProfiles = [], propertySourceDescriptors = [], propertySourceProperties = ["org.springframework.boot.test.context.SpringBootTestContextBootstrapper=true"], contextCustomizers = [org.springframework.boot.test.context.PropertyMappingContextCustomizer@0, org.springframework.boot.test.context.filter.ExcludeFilterContextCustomizer@30e92cb9, org.springframework.boot.test.json.DuplicateJsonObjectContextCustomizerFactory$DuplicateJsonObjectContextCustomizer@6f63c44f, org.springframework.boot.test.autoconfigure.OnFailureConditionReportContextCustomizerFactory$OnFailureConditionReportContextCustomizer@2e6ba49a, org.springframework.test.context.support.DynamicPropertiesContextCustomizer@0, org.springframework.boot.webmvc.test.autoconfigure.WebDriverContextCustomizer@7180e701, org.springframework.boot.web.server.context.SpringBootTestRandomPortContextCustomizer@5a5c128, org.springframework.boot.test.context.SpringBootTestAnnotation@be7c63af], resourceBasePath = "src/main/webapp", contextLoader = org.springframework.boot.test.context.SpringBootContextLoader, parent = null]
[ERROR]   FilterClientTest.testDeleteFiltersGivenException » IllegalState ApplicationContext failure threshold (1) exceeded: skipping repeated attempt to load context for [WebMergedContextConfiguration@3ac8ba5a testClass = org.gridsuite.mapping.server.service.client.AbstractWireMockRestClientTest, locations = [], classes = [org.gridsuite.mapping.server.MappingApplication], contextInitializerClasses = [], activeProfiles = [], propertySourceDescriptors = [], propertySourceProperties = ["org.springframework.boot.test.context.SpringBootTestContextBootstrapper=true"], contextCustomizers = [org.springframework.boot.test.context.PropertyMappingContextCustomizer@0, org.springframework.boot.test.context.filter.ExcludeFilterContextCustomizer@30e92cb9, org.springframework.boot.test.json.DuplicateJsonObjectContextCustomizerFactory$DuplicateJsonObjectContextCustomizer@6f63c44f, org.springframework.boot.test.autoconfigure.OnFailureConditionReportContextCustomizerFactory$OnFailureConditionReportContextCustomizer@2e6ba49a, org.springframework.test.context.support.DynamicPropertiesContextCustomizer@0, org.springframework.boot.webmvc.test.autoconfigure.WebDriverContextCustomizer@7180e701, org.springframework.boot.web.server.context.SpringBootTestRandomPortContextCustomizer@5a5c128, org.springframework.boot.test.context.SpringBootTestAnnotation@be7c63af], resourceBasePath = "src/main/webapp", contextLoader = org.springframework.boot.test.context.SpringBootContextLoader, parent = null]
[ERROR]   FilterClientTest.testDuplicateFiltersGivenException » IllegalState ApplicationContext failure threshold (1) exceeded: skipping repeated attempt to load context for [WebMergedContextConfiguration@3ac8ba5a testClass = org.gridsuite.mapping.server.service.client.AbstractWireMockRestClientTest, locations = [], classes = [org.gridsuite.mapping.server.MappingApplication], contextInitializerClasses = [], activeProfiles = [], propertySourceDescriptors = [], propertySourceProperties = ["org.springframework.boot.test.context.SpringBootTestContextBootstrapper=true"], contextCustomizers = [org.springframework.boot.test.context.PropertyMappingContextCustomizer@0, org.springframework.boot.test.context.filter.ExcludeFilterContextCustomizer@30e92cb9, org.springframework.boot.test.json.DuplicateJsonObjectContextCustomizerFactory$DuplicateJsonObjectContextCustomizer@6f63c44f, org.springframework.boot.test.autoconfigure.OnFailureConditionReportContextCustomizerFactory$OnFailureConditionReportContextCustomizer@2e6ba49a, org.springframework.test.context.support.DynamicPropertiesContextCustomizer@0, org.springframework.boot.webmvc.test.autoconfigure.WebDriverContextCustomizer@7180e701, org.springframework.boot.web.server.context.SpringBootTestRandomPortContextCustomizer@5a5c128, org.springframework.boot.test.context.SpringBootTestAnnotation@be7c63af], resourceBasePath = "src/main/webapp", contextLoader = org.springframework.boot.test.context.SpringBootContextLoader, parent = null]
[ERROR]   FilterClientTest.testGetFiltersGivenException » IllegalState ApplicationContext failure threshold (1) exceeded: skipping repeated attempt to load context for [WebMergedContextConfiguration@3ac8ba5a testClass = org.gridsuite.mapping.server.service.client.AbstractWireMockRestClientTest, locations = [], classes = [org.gridsuite.mapping.server.MappingApplication], contextInitializerClasses = [], activeProfiles = [], propertySourceDescriptors = [], propertySourceProperties = ["org.springframework.boot.test.context.SpringBootTestContextBootstrapper=true"], contextCustomizers = [org.springframework.boot.test.context.PropertyMappingContextCustomizer@0, org.springframework.boot.test.context.filter.ExcludeFilterContextCustomizer@30e92cb9, org.springframework.boot.test.json.DuplicateJsonObjectContextCustomizerFactory$DuplicateJsonObjectContextCustomizer@6f63c44f, org.springframework.boot.test.autoconfigure.OnFailureConditionReportContextCustomizerFactory$OnFailureConditionReportContextCustomizer@2e6ba49a, org.springframework.test.context.support.DynamicPropertiesContextCustomizer@0, org.springframework.boot.webmvc.test.autoconfigure.WebDriverContextCustomizer@7180e701, org.springframework.boot.web.server.context.SpringBootTestRandomPortContextCustomizer@5a5c128, org.springframework.boot.test.context.SpringBootTestAnnotation@be7c63af], resourceBasePath = "src/main/webapp", contextLoader = org.springframework.boot.test.context.SpringBootContextLoader, parent = null]
[ERROR]   FilterClientTest.testUpdateFiltersGivenException » IllegalState Failed to load ApplicationContext for [WebMergedContextConfiguration@3ac8ba5a testClass = org.gridsuite.mapping.server.service.client.AbstractWireMockRestClientTest, locations = [], classes = [org.gridsuite.mapping.server.MappingApplication], contextInitializerClasses = [], activeProfiles = [], propertySourceDescriptors = [], propertySourceProperties = ["org.springframework.boot.test.context.SpringBootTestContextBootstrapper=true"], contextCustomizers = [org.springframework.boot.test.context.PropertyMappingContextCustomizer@0, org.springframework.boot.test.context.filter.ExcludeFilterContextCustomizer@30e92cb9, org.springframework.boot.test.json.DuplicateJsonObjectContextCustomizerFactory$DuplicateJsonObjectContextCustomizer@6f63c44f, org.springframework.boot.test.autoconfigure.OnFailureConditionReportContextCustomizerFactory$OnFailureConditionReportContextCustomizer@2e6ba49a, org.springframework.test.context.support.DynamicPropertiesContextCustomizer@0, org.springframework.boot.webmvc.test.autoconfigure.WebDriverContextCustomizer@7180e701, org.springframework.boot.web.server.context.SpringBootTestRandomPortContextCustomizer@5a5c128, org.springframework.boot.test.context.SpringBootTestAnnotation@be7c63af], resourceBasePath = "src/main/webapp", contextLoader = org.springframework.boot.test.context.SpringBootContextLoader, parent = null]
[ERROR] Tests run: 31, Failures: 0, Errors: 31, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### dynamic-mapping-server / restored-final

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,FilterClientTest test`

Exit: `0`; duration: 90.5 seconds. Temporary files: ``.

```text
[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 45.39 s -- in org.gridsuite.mapping.server.MappingControllerTest
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 8.240 s -- in org.gridsuite.mapping.server.ModelControllerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 5.464 s -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[INFO] Tests run: 31, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### boot4-audit-results-mapping.json

#### dynamic-mapping-server / full-target-baseline

`mvn -B -ntp -Dtest=MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest test`

Exit: `0`; duration: 85.6 seconds. Temporary files: ``.

```text
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 31.85 s -- in org.gridsuite.mapping.server.ParameterControllerTest
[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 3.726 s -- in org.gridsuite.mapping.server.MappingControllerTest
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 6.142 s -- in org.gridsuite.mapping.server.SupervisionControllerTest
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 9.241 s -- in org.gridsuite.mapping.server.ModelControllerTest
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 10.38 s -- in org.gridsuite.mapping.server.NetworkControllerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 6.443 s -- in org.gridsuite.mapping.server.service.client.filter.FilterClientTest
[INFO] Tests run: 41, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### boot4-audit-results-network-other.json

#### network-modification-server / creation-baseline

`mvn -B -ntp -Dtest=TwoWindingsTransformerCreationBusBreakerTest test`

Exit: `0`; duration: 175.4 seconds. Temporary files: ``.

```text
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 80.98 s -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerCreationBusBreakerTest
[INFO] Tests run: 9, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / old-creation-retry

`mvn -B -ntp -Dtest=TwoWindingsTransformerCreationBusBreakerTest test`

Exit: `1`; duration: 150.6 seconds. Temporary files: `src/main/java/org/gridsuite/modification/server/entities/equipment/creation/TwoWindingsTransformerCreationEntity.java`.

```text
[ERROR] Tests run: 9, Failures: 0, Errors: 9, Skipped: 0, Time elapsed: 71.68 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.TwoWindingsTransformerCreationBusBreakerTest
	Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_17.RATED_U1" non trouvée
	Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_17.RATED_U1" non trouvée
Caused by: org.hibernate.exception.SQLGrammarException: Could not prepare statement [Colonne "ME1_17.RATED_U1" non trouvée
Caused by: org.h2.jdbc.JdbcSQLSyntaxErrorException: Colonne "ME1_17.RATED_U1" non trouvée
[ERROR] Tests run: 9, Failures: 0, Errors: 9, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / json-baseline

`mvn -B -ntp -Dtest=CompositeControllerTest,SupervisionControllerTest test`

Exit: `0`; duration: 114.8 seconds. Temporary files: ``.

```text
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 28.12 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[INFO] Tests run: 30, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 44.08 s -- in org.gridsuite.modification.server.CompositeControllerTest
[INFO] Tests run: 40, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

#### network-modification-server / no-preferred-json-mapper

`mvn -B -ntp -Dtest=CompositeControllerTest,SupervisionControllerTest test`

Exit: `1`; duration: 182.9 seconds. Temporary files: `src/main/resources/config/application.yaml`.

```text
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 120.5 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[ERROR] Tests run: 30, Failures: 0, Errors: 29, Skipped: 0, Time elapsed: 31.63 s <<< FAILURE! -- in org.gridsuite.modification.server.CompositeControllerTest
Caused by: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
Caused by: tools.jackson.databind.exc.InvalidDefinitionException: Cannot construct instance of `org.springframework.data.util.Pair` (no Creators, like default constructor, exist): cannot deserialize from Object value (no delegate- or property-based Creator)
[ERROR]   CompositeControllerTest.testAssembleNetworkModificationsIntoNewComposite:873->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromMultiSelectionStoresSelectedReferenceAsCopyKeepingItsDescription:311->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromReferenceAndCompositeKeepsBothDescriptions:368->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromSingleCompositeDoesNotWrap:1380->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testDuplicateCompositeModification:591->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExpandToLeafUuidsNestedComposites:1186->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExtractCompositeModificationToShare:413->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExtractNestedCompositeModificationToShare:472->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testHasReferences:1442->insertSharedCompositeInSecondGroup:1465->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testInsert:235->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testInsertSharedComposite:270->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationCycleDetection:1306->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationFromCompositeToRoot:816->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationFromRootToComposite:1251->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationWithinComposite:761->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNoNotificationWhenModificationUpdated:1165->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNoNotificationWhenNotSharedCompositeReplaced:1144->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationMovedOutOfSharedComposite:1014->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationMovedThroughReference:1045->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationStashedFromSharedComposite:1085->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenSharedCompositeReplaced:1116->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenSharedModificationUpdated:976->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testReferencedModificationsAreWritable:1451->insertSharedCompositeInSecondGroup:1465->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testReplaceCompositeWithSingleCompositeDoesNotWrap:1405->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testSplit:150->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testTheReferencesTellWhetherTheirReaderMayEditThem:1485->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModification:679->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModificationName:641->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModificationWithEmptyList:734->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR] Tests run: 40, Failures: 0, Errors: 29, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / no-jackson2

`mvn -B -ntp -Dtest=CompositeControllerTest,SupervisionControllerTest test`

Exit: `1`; duration: 125.2 seconds. Temporary files: `pom.xml`.

```text
[INFO] Tests run: 10, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 77.55 s -- in org.gridsuite.modification.server.SupervisionControllerTest
[ERROR] Tests run: 30, Failures: 0, Errors: 29, Skipped: 0, Time elapsed: 21.33 s <<< FAILURE! -- in org.gridsuite.modification.server.CompositeControllerTest
Caused by: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
Caused by: com.fasterxml.jackson.databind.exc.InvalidDefinitionException: Cannot construct instance of `org.springframework.data.util.Pair` (no Creators, like default constructor, exist): cannot deserialize from Object value (no delegate- or property-based Creator)
[ERROR]   CompositeControllerTest.testAssembleNetworkModificationsIntoNewComposite:873->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromMultiSelectionStoresSelectedReferenceAsCopyKeepingItsDescription:311->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromReferenceAndCompositeKeepsBothDescriptions:368->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testCreateCompositeFromSingleCompositeDoesNotWrap:1380->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testDuplicateCompositeModification:591->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExpandToLeafUuidsNestedComposites:1186->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExtractCompositeModificationToShare:413->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testExtractNestedCompositeModificationToShare:472->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testHasReferences:1442->insertSharedCompositeInSecondGroup:1465->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testInsert:235->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testInsertSharedComposite:270->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationCycleDetection:1306->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationFromCompositeToRoot:816->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationFromRootToComposite:1251->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testMoveSubModificationWithinComposite:761->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNoNotificationWhenModificationUpdated:1165->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNoNotificationWhenNotSharedCompositeReplaced:1144->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationMovedOutOfSharedComposite:1014->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationMovedThroughReference:1045->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenModificationStashedFromSharedComposite:1085->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenSharedCompositeReplaced:1116->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testNotificationWhenSharedModificationUpdated:976->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testReferencedModificationsAreWritable:1451->insertSharedCompositeInSecondGroup:1465->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testReplaceCompositeWithSingleCompositeDoesNotWrap:1405->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testSplit:150->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testTheReferencesTellWhetherTheirReaderMayEditThem:1485->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModification:679->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModificationName:641->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR]   CompositeControllerTest.testUpdateNetworkCompositeModificationWithEmptyList:734->createSomeSwitchModifications:569 » Servlet Request processing failed: org.springframework.http.converter.HttpMessageConversionException: Type definition error: [simple type, class org.springframework.data.util.Pair]
[ERROR] Tests run: 40, Failures: 0, Errors: 29, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```

#### network-modification-server / old-network-store

`mvn -B -ntp -Dtest=LineModificationTest test`

Exit: `1`; duration: 34.7 seconds. Temporary files: `pom.xml`.

```text
Caused by: java.lang.IllegalStateException: Failed to introspect Class [com.powsybl.network.store.client.RestClientImpl] from ClassLoader [jdk.internal.loader.ClassLoaders$AppClassLoader@341d43cd]
Caused by: java.lang.NoClassDefFoundError: org/springframework/boot/web/client/RestTemplateBuilder
Caused by: java.lang.ClassNotFoundException: org.springframework.boot.web.client.RestTemplateBuilder
Caused by: org.springframework.beans.factory.BeanCreationException: Error creating bean with name 'restClientImpl': Lookup method resolution failed
[ERROR] Tests run: 16, Failures: 0, Errors: 16, Skipped: 0, Time elapsed: 19.34 s <<< FAILURE! -- in org.gridsuite.modification.server.modifications.LineModificationTest
[ERROR] Tests run: 16, Failures: 0, Errors: 16, Skipped: 0
[INFO] BUILD FAILURE
[ERROR] [Help 1] http://cwiki.apache.org/confluence/display/MAVEN/MojoFailureException
```
