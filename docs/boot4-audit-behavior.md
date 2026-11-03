# Boot 4 behavior/minimal-diff audit

## Scope and method

Audited on 2026-11-03, exclusively these repositories under `backend/servers`:

| Repository | Audited HEAD |
| --- | --- |
| security-analysis-server | `038226b` |
| sensitivity-analysis-server | `57e2821` |
| dynamic-margin-calculation-server | `8681cec` |
| dynamic-security-analysis-server | `a640155` |
| gateway | `419b1bd` |
| explore-server | `f57df44` |
| cgmes-gl-server | `af9a3aa` |
| user-admin-server | `fff8a09` |

Reviewed each repository's full `git diff main...HEAD`, including POMs, application configuration, production code and tests. Mechanical package moves, removed APIs, starter splits and version changes were not individually counterfactually proved. No commits and no shared Maven snapshot installations were made by this audit. Other concurrent work and dependency installations are outside this audit's control; the recorded initial dynamic-server failure is therefore a baseline observation, not a claim about a newly rebuilt snapshot.

Maven is 3.9.16, using Oracle JDK 25 from its configured `JAVA_HOME`; `java -version` on the shell PATH reports OpenJDK 11. Maven's own version output confirms the test JVM selection. Commands below run from the aggregator root. Define this shell function to reproduce the common invocation:

```sh
audit_test() {
    repo="$1"
    shift
    mvn -f "backend/servers/$repo/pom.xml" -B -ntp -o "$@" test
}
```

All counterfactuals used the same command as their passing comparison, changing only the stated source hunk (and associated now-unused imports). Failed experiments were restored. Test selection is targeted coverage, not an assertion that the full applications or all eight full suites are green. No assertions were weakened or tests disabled.

## Security analysis

### Unmodified baseline blocker

```sh
audit_test security-analysis-server -Dtest=SecurityAnalysisResultServiceTest
```

Four context errors, before behavior could be exercised. AWSpring S3 autoconfiguration calls a removed Boot API:

```text
java.lang.NoSuchMethodError:
'org.springframework.boot.context.properties.PropertyMapper$Source
 org.springframework.boot.context.properties.PropertyMapper$Source.whenNonNull()'
```

For the following **diagnostic service tests only**, S3 autoconfiguration was disabled on the command line. This is not a production fix, not persisted configuration, and does not validate S3 behavior. RabbitMQ at `localhost:5672` also logs connection refusal; the selected synchronous database/service tests nevertheless finish successfully.

### Empty collection filtering

```sh
audit_test security-analysis-server \
  '-Dtest=FindContingenciesTest#findFilteredContingencyResultsWithEmptySideFilterIncludesFailedContingencies' \
  -Dspring.cloud.aws.s3.enabled=false
```

Baseline: 1 passed. Temporarily reverted the `nonEmptyFilters` normalization and both of its uses in `SecurityAnalysisResultService.findContingenciesPage` to the `main` behavior. Same command: 1 error:

```text
FindContingenciesTest.findFilteredContingencyResultsWithEmptySideFilterIncludesFailedContingencies:237
java.lang.IllegalArgumentException: Other specification must not be null
```

Restored the hunk. This is a real compatibility behavior: an empty-valued side filter must not lose failed contingencies or reach null specification composition. This experiment proves the combined normalization hunk; it does not independently prove every use of the normalized list or every collection-valued filter type. Do not remove it on the assumption that an empty collection is already ignored downstream.

### Converter and Mockito initialization

Added `RestClientConfigTest`: missing Jackson 2 converter and existing Jackson 2 converter paths, using a real `RestClient` plus `MockRestServiceServer`. Both decode lowercase `"ready"` to an enum, exercising the configured mapper rather than just inspecting its type.

```sh
audit_test security-analysis-server -Dtest=RestClientConfigTest
```

Baseline: 2 passed. Remove only the `if (!hasJackson2Converter)` insertion: 1 error on the missing-converter path, existing-converter path still passes:

```text
HttpMessageNotReadableException: Cannot deserialize value of type ...State
from String "ready": not one of the values accepted for Enum class: [READY]
Caused by: tools.jackson.databind.exc.InvalidFormatException
```

Restored fallback. Removing `MockitoExtension` from `SecurityAnalysisResultServiceTest`, with S3 disabled in both comparisons, changes 4 passes to 2 passes/2 errors: `filtersCaptor` is null at `captureContingencyFilters`, and `ArgumentCaptor.capture()` cannot be invoked. Restored extension.

Final focused command passed **7 tests**, zero skipped:

```sh
audit_test security-analysis-server \
  '-Dtest=RestClientConfigTest,SecurityAnalysisResultServiceTest,FindContingenciesTest#findFilteredContingencyResultsWithEmptySideFilterIncludesFailedContingencies' \
  -Dspring.cloud.aws.s3.enabled=false
```

Broader attempts selecting `SecurityAnalysisControllerTest` and later the complete `FindContingenciesTest` alongside service tests exceeded 120-second command budgets after startup. They are **not passes** and do not establish controller/full pagination coverage.

## Sensitivity analysis

```sh
audit_test sensitivity-analysis-server -Dtest=FilterServiceTest
```

Unmodified baseline: 11 context errors with the same AWSpring `PropertyMapper.Source.whenNonNull()` linkage error as security. The following comparisons use `-Dspring.cloud.aws.s3.enabled=false`, with the same S3/RabbitMQ coverage limitations.

```sh
audit_test sensitivity-analysis-server -Dtest=FilterServiceTest -Dspring.cloud.aws.s3.enabled=false
```

Baseline: 11 passed. Removed the lenient `doNothing().when(variantManager).setWorkingVariant(anyString())` stub entirely, since Mockito void mocks already do nothing. Also changed the `TEST_NETWORK_ID` return stub from `lenient().when(...)` to ordinary `when(...)`, removing the unused static `lenient` import. Same 11 tests passed under Mockito's normal strictness; no unnecessary-stubbing error appeared. **Retained this proven simplification.** No assertions changed.

With that simplification in place, temporarily removing `MockitoExtension` produces 3 errors out of 11: the plain `network` mock is null (`Network.getVariantManager()` cannot be invoked). Restored extension.

Added `configuration/RestClientConfigTest` with missing/existing Jackson 2 cases, decoding a literal `NaN` through the real HTTP conversion chain. Baseline: 2 passes. Removing the fallback insertion changes the missing-converter case to:

```text
HttpMessageNotReadableException: Non-standard token 'NaN':
enable JsonReadFeature.ALLOW_NON_NUMERIC_NUMBERS to allow
Caused by: tools.jackson.core.exc.StreamReadException
```

Restored fallback. Final combined validation passed **13 tests**, zero skipped:

```sh
audit_test sensitivity-analysis-server '-Dtest=RestClientConfigTest,FilterServiceTest' \
  -Dspring.cloud.aws.s3.enabled=false
```

## Dynamic margin calculation

Initial `audit_test dynamic-margin-calculation-server` baseline: 22 tests, 20 context errors. The local computation snapshot still referenced Boot 3's removed `org.springframework.boot.autoconfigure.jackson.Jackson2ObjectMapperBuilderCustomizer`, producing `NoClassDefFoundError` while introspecting `org.gridsuite.computation.ComputationConfig`. Property-provider and serializer tests passed. No out-of-scope library source or shared snapshot was changed to hide that baseline failure.

Added `config/RestClientConfigTest`, invoking the actual mapper customizer and decoding lowercase enum JSON with the resulting mapper. No application context or computation configuration loading is required.

```sh
audit_test dynamic-margin-calculation-server -Dtest=RestClientConfigTest
```

Baseline: 1 pass. Counterfactual: restore `converters.add(messageConverter)` instead of `add(0, messageConverter)`. Same test fails with `RestClientException: Error while extracting response ... content type [application/json]`, caused by the preceding default mapper rejecting lowercase `ready`. Restored index zero; final rerun: **1 pass**. First-position insertion is behaviorally necessary, not formatting churn. Full controller/computation/Dynawo execution remains unvalidated here.

## Dynamic security analysis

Initial `audit_test dynamic-security-analysis-server` baseline: 28 tests, 24 context errors with the same computation snapshot/removed Jackson builder customizer linkage as dynamic margin. Four non-context tests passed.

Added the analogous `config/RestClientConfigTest` using this server's actual customizer:

```sh
audit_test dynamic-security-analysis-server -Dtest=RestClientConfigTest
```

Baseline: 1 pass. Append instead of prepend its custom Jackson 2 converter: 1 `RestClientException` during lowercase enum extraction. Restored index zero; final rerun: **1 pass**. This verifies converter precedence, not the full dynamic-analysis workflow or every registered Powsybl module.

## Gateway

```sh
audit_test gateway '-Dtest=BaseUriTest,ElementAccessControlTest,TokenValidationTest'
```

Baseline: **16 passed** (1 base URI, 9 access control, 6 token validation). Real random-port gateway and WireMock servers are used, including the existing token/WebSocket cases.

### Minimal Spring Cloud Contract alternative

Temporarily added test dependency `org.springframework.cloud:spring-cloud-contract-wiremock:5.0.0` and changed only `BaseUriTest` back to `@AutoConfigureWireMock(port = 0)` with its original Spring Cloud Contract import. Kept the existing WireMock integration dependency so unrelated tests could still compile. Ran:

```sh
audit_test gateway -Dtest=BaseUriTest
```

Compilation fails: `cannot find symbol: class AutoConfigureWireMock`, package `org.springframework.cloud.contract.wiremock`, at the import and annotation. Merely upgrading to the Boot-4-era Contract module does not preserve that API. Restored the experiment. This rejects the tested minimal upgrade alternative; it does not prove that no custom/manual WireMock setup or other older-version combination could work. Such a rewrite was not introduced without evidence.

### Stub replacement is necessary

Temporarily reverted the changed `/jwks` `editStub(...)` call in `TokenValidationTest` to `stubFor(...)`, preserving the same stub UUID. Ran `audit_test gateway -Dtest=TokenValidationTest`: 6 tests, 1 error:

```text
"title" : "Duplicate stub mapping ID"
"detail" : "ID of the provided stub mapping '...' is already taken by another stub mapping"
```

Restored `editStub`. Retained the helper-provider/template integration: baseline exercises it, but its whole implementation was not independently removed in this audit. No gateway changes retained.

## Explore

```sh
audit_test explore-server '-Dtest=ExploreTest,RestTemplateConfigTest,DirectoryServiceTest'
```

Baseline: **60 passed** (56 explore, 3 RestTemplate configuration/header propagation, 1 directory).

Post-restoration rerun of the same selection completed 56 explore and 3 RestTemplate tests successfully, but hit its 180-second command budget while starting DirectoryServiceTest. A separate restored `audit_test explore-server -Dtest=DirectoryServiceTest` then passed (1 test, 50 seconds total Maven time). Thus all 60 selected tests were observed passing after restoration, but not in one completed final Maven invocation.

Temporarily removed the first `.with(user(USER_WITH_CASE_LIMIT_EXCEEDED))` in `testMaxCaseCreationExceeded`, leaving its `@WithMockUser` annotation. Ran:

```sh
audit_test explore-server '-Dtest=ExploreTest#testMaxCaseCreationExceeded'
```

Fails: expected HTTP **403**, actual **200**. Explicit request identity is not redundant with method identity under the current test security setup. Restored it. Only this first identity request was individually counterfactually tested; the other added requests are retained, not individually certified by this comparison.

Removed `MockitoExtension` from `DirectoryServiceTest`; `audit_test explore-server -Dtest=DirectoryServiceTest` changes 1 pass to 1 error: `RestTemplate.exchange(...)` returns null, and `ResponseEntity.getBody()` cannot be invoked. Its plain response mock was not initialized. Restored extension. Other new captor extensions in DynamicMapping, Monitor, SingleLineDiagram and Workspace are analogous but were not individually counterfactually exercised; no speculative removals made. No explore changes retained.

## CGMES GL

```sh
audit_test cgmes-gl-server -Dtest=CgmesGlServiceTest
```

Baseline: **1 passed**. Remove `MockitoExtension` and its imports: same test errors with a null mock. Restored extension. `RestClientTest`/Spring's Mockito bean overrides do not replace initialization of this test's plain `@Mock` fields. Controller package moves and `fromHttpUrl` removal are mechanical; the controller/full suite were not part of this comparison. No CGMES changes retained. CGMES has no WireMock migration hunk; the WireMock alternative was tested in gateway.

## User admin

```sh
audit_test user-admin-server '-Dtest=UserGroupServiceTest,UserInfosServiceTest,UserQuotaServiceTest'
```

Baseline: **16 passed** (1 group, 2 infos, 13 quota). Removed `MockitoExtension` and its imports from all three service tests and reran the identical selection: **16 errors**. Representative errors are null `applicationPropsMock.getDefaultMaxAllowedCases()`, `directoryServiceMock.getCasesCount(...)`, and `userGroupRepositoryMock.findByName(...)`; quota setup also loses its injected mocks. Restored all extensions. No user-admin changes retained; controllers/full application workflow were not counterfactually tested.

## Refreshed snapshot and clean-compilation follow-up

After the parent reported successful `mvn -o -B -ntp -f backend/libs/computation/pom.xml install` (62 tests, jar and POM installed), reran these commands **without S3 exclusion**:

```sh
mvn -o -B -ntp -f backend/servers/security-analysis-server/pom.xml -Dtest=SecurityAnalysisResultServiceTest test
mvn -o -B -ntp -f backend/servers/sensitivity-analysis-server/pom.xml -Dtest=FilterServiceTest test
mvn -o -B -ntp -f backend/servers/dynamic-margin-calculation-server/pom.xml test
mvn -o -B -ntp -f backend/servers/dynamic-security-analysis-server/pom.xml test
```

Security: **4 passed**, build success (29.350 seconds). Sensitivity: **11 passed**, build success (31.626 seconds). The previously observed AWSpring linkage blocker no longer reproduces for these contexts with the refreshed shared dependencies. These runs do not establish S3 operation or live RabbitMQ behavior; RabbitMQ connection refusal remains visible.

Both dynamic suites progressed beyond the previous computation configuration linkage blocker to Testcontainers pulling `powsybl/java-dynawo:3.1.0`. Docker Hub requests failed with HTTP 500 from the Docker daemon: `Get "https://registry-1.docker.io/v2/": context deadline exceeded` / `Client.Timeout exceeded while awaiting headers`. Command budgets expired without a final Maven result; neither suite is certified green. This is the current infrastructure blocker, replacing the initial stale-snapshot diagnosis for these reruns.

Following the warning about stale Maven compilation, explicitly validated the retained sensitivity simplification from a clean build, sequentially after its earlier run, without S3 exclusion:

```sh
mvn -o -B -ntp -f backend/servers/sensitivity-analysis-server/pom.xml clean test \
  '-Dtest=RestClientConfigTest,FilterServiceTest'
```

**BUILD SUCCESS: 13 tests, 0 failures, 0 errors, 0 skipped; 1:28 total.** The source diff still removes the no-op `setWorkingVariant` stub and replaces the lenient network return stub with ordinary `when(...)`. This clean validation supersedes the earlier cached-compilation success evidence for that retained simplification. Existing failing counterfactual proofs are retained; no further successful alternatives are claimed. Analogous explore extension/request-identity variants remain untested as listed above.

Evidence logs for these reruns are in the session scratch directory `/tmp/junie/session-261020-105022-1dtm`: `security-refreshed-baseline.log`, `sensitivity-refreshed-baseline.log`, `margin-refreshed-baseline.log`, `dynamic-security-refreshed-baseline.log`, and `sensitivity-clean-final.log`. Scratch logs are ephemeral; the commands and outcomes are recorded here durably.

## Retained delta and limits

- One existing test simplified: sensitivity's redundant no-op stub and unnecessary leniency removed, with its 11-test suite and combined 13-test selection passing.
- Four focused test classes added: security and sensitivity fallback/existing-converter paths, plus both dynamic servers' converter-order behavior (6 new tests total).
- No production behavior, dependency versions or persistent application configuration changed by this audit.
- Retain empty collection filtering, converter fallback/order, Mockito initialization, explicit explore identities and gateway `editStub` based on the experiments above.
- Full-suite green status is **not established**. Initial AWSpring/computation linkage blockers no longer reproduce in the refreshed runs above; dynamic full-suite reruns are blocked by Docker Hub image-pull timeouts. Command-budget expirations are not successful validations. Earlier diagnostic S3 exclusion did not validate S3 or fix startup. The remaining per-request identities, analogous explore captor extensions, complete template-helper rewrite, preferred mapper properties and all serialization-module combinations were not exhaustively counterfactually tested.
- Restored final selections: security 7, sensitivity 13, gateway 16, CGMES 1, user-admin 16, and the two isolated dynamic converter tests all pass. Explore's final split validation is described above. `git diff --check` passes in all eight scoped repositories.
