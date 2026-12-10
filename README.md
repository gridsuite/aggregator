# Gridsuite Aggregator

To ease the work of developers working across multiple repositories, the aggregator permits managing all Gridsuite repositories as submodules. It provides a single entry point to clone, update, and build all repositories, and to review and merge PRs across them.

## Inital clone
```
$ git clone --recurse-submodules --remote-submodules --jobs 8 https://github.com/gridsuite/aggregator
$ cd aggregator
$ git submodule foreach --recursive 'git checkout main'
```

## Update all
```
# --rebase or --merge as you wish
$ git submodule update --remote --recursive --rebase --jobs 8
```

## Add a new submodule

### 1. Add the repository as a submodule
```
$ git submodule add -b main https://github.com/gridsuite/<repo> <path>
```

### 2. Keep the `.gitmodules` settings aligned with the existing submodules
Add `ignore = all` in the new submodule block.

### 3. Register backend Maven modules
If the new submodule is a backend Maven module, add it to the matching parent
POM. For example, backend servers must also be declared in
`backend/servers/pom.xml`:
```
<module>new-server</module>
```

## Review and merge a PR across all submodules

Replace `<branch>` with the PR branch name.

### 1. Checkout the branch in all submodules
```
$ git submodule foreach --recursive '
  git fetch origin &&
  git checkout <branch> 2>/dev/null || echo "branch not found"'
```

### 2. Review each diff interactively
```
$ git submodule foreach --recursive '
  bash -c "
    echo \"=== \$name ===\";
    gh pr diff <branch> || true;
    read -r -p \"Press Enter to continue...\"
  "
'
```

### 3. Approve all PRs
```
$ git submodule foreach --recursive 'gh pr review <branch> --approve || true'
```

### 4. Merge all PRs
```
$ git submodule foreach --recursive 'gh pr merge <branch> --squash || true'
```

## Bump a library version

When a Gridsuite lib (`filter`, `computation`, `network-modification`, `actions`) is released, every repository
depending on it must be bumped. Versions are centralised in `gridsuite-dependencies` (`backend/build/dependencies`)
but many servers and libs **override them locally** (`gridsuite-filter.version`, `filter.version`, ...): those
overrides are the ones that get forgotten.

### Order of the bumps
Release and merge level by level, each level depending on the previous one:
1. the lib itself (e.g. `filter`)
2. the libs depending on it (`actions`, `computation`, `network-modification`), then release them in turn
3. `gridsuite-dependencies` (`backend/build/dependencies`)
4. the servers

### 1. List the dependents
Locally (backend submodules must be checked out):
```
$ tools/lib-version-bump/find-dependents.sh filter --markdown   # or without --markdown for JSON
```
Repositories without version property are marked `via BOM gridsuite-dependencies`: nothing to bump there.

Automatically: copy `tools/lib-version-bump/caller-workflow.example.yml` into `.github/workflows/` of the lib
repository. Each PR on the lib then gets a comment with the list of dependents (updated on every push).
The `Lib dependents report` workflow can also be run manually from the aggregator Actions tab.

### 2. Open the bump PRs
Run the `Dispatch lib version bump` workflow from the aggregator Actions tab:
- `lib`: the lib name
- `version`: the released version
- `pat-token`: a PAT with `repo` and `workflow` scopes
- `repos`: optional JSON array of repository URLs (all dependents by default)
- `dry-run`: enabled by default, shows the diffs only. Run it a second time with it disabled to open the PRs.

A `bump-<lib>-<version>` branch and a `Bump <lib> to <version>` PR are created in each repository
(repositories already at that version are skipped). Review and merge them with the section above.

### Without the workflow
```
$ tools/lib-version-bump/find-dependents.sh filter
$ tools/lib-version-bump/bump-repo.sh backend/servers/loadflow-server pom.xml gridsuite-filter.version 2.1.0
```
A copy-paste ready version of this procedure for GoPro is in [tools/lib-version-bump/GOPRO.md](tools/lib-version-bump/GOPRO.md).

## Java Compile
### Partial recompile
Setting a version property matching the current source code version of an
artifact causes it to be recompiled as part of the build. This is an
easy way to change code in libs and see consequences in dependent projects (e.g. servers). For example:
```
$ cd backend
$ mvn package -pl servers/study-server -am -Dpowsybl-ws-commons.version=1.6.0-SNAPSHOT
[INFO] ------------------------------------------------------------------------
[INFO] Reactor Build Order:
[INFO]
[INFO] powsybl ws commons                                                 [jar]
[INFO] Study Server                                                       [jar]
```

### Faster Multithreaded compile (useful for the long subsequent commands)

add `-T 2.0C` (optionally adjust the number of threads) to the mvn command line flags to build in parallel.
This has the downside of interleaving the output of all builds. An alternative is to use `mvnd` which displays
an interactive progress and dumps all the build logs at the end in the correct order and has `-T2.0C` on by default and starts faster.

### Full java recompile for one project and dependencies
A full java recompile for all dependent libs for one project can be done like this (adapt version numbers to match current versions in source poms)
```
$ cd backend
$ mvn package -pl servers/study-server -am \
  -Dpowsybl-ws-commons.version=1.6.0-SNAPSHOT \
  -Dpowsybl-ws-dependencies.version=2.4.0-SNAPSHOT \
  -Dpowsybl-core.version=6.0.0-SNAPSHOT \
  -Dgridsuite-dependencies.version=26-SNAPSHOT \
  -Dpowsybl-dependencies.version=2023.3.0-SNAPSHOT \
  -Dpowsybl-open-loadflow.version=1.3.0-SNAPSHOT \
  -Dpowsybl-diagram.version=4.0.0-SNAPSHOT \
  -Dpowsybl-dynawo.version=1.15.0-SNAPSHOT \
  -Dpowsybl-entsoe.version=2.6.0-SNAPSHOT \
  -Dpowsybl-case-datasource-client.version=1.3.0-SNAPSHOT \
  -Dpowsybl-network-store-client.version=1.4.0-SNAPSHOT \
  -Dpowsybl-open-reac.version=0.3.0-SNAPSHOT
[INFO] ------------------------------------------------------------------------
[INFO] Reactor Build Order:
[INFO]
[INFO] powsybl                                                            [pom]
[INFO] Commons test                                                       [jar]
[INFO] Commons                                                            [jar]
[INFO] powsybl ws commons                                                 [jar]
[INFO] Config Classic                                                     [jar]
[INFO] Config Test                                                        [jar]
[INFO] Triple store abstraction                                           [pom]
[INFO] Triple store abstraction API                                       [jar]
[INFO] RDF4J triple store implementation                                  [jar]
[INFO] CGMES                                                              [pom]
[INFO] CGMES network model                                                [jar]
[INFO] Computation API                                                    [jar]
[INFO] Tools                                                              [jar]
[INFO] Tools test                                                         [jar]
[INFO] Local computation                                                  [jar]
[INFO] Math                                                               [jar]
[INFO] IIDM                                                               [pom]
[INFO] IIDM network model                                                 [jar]
[INFO] IIDM common extensions                                             [jar]
[INFO] Load-flow                                                          [pom]
[INFO] Load-flow API                                                      [jar]
[INFO] IIDM testing networks                                              [jar]
[INFO] IIDM TCK                                                           [jar]
[INFO] IIDM network model implementation                                  [jar]
[INFO] IIDM XML converter                                                 [jar]
[INFO] Network modifications                                              [jar]
[INFO] Contingency                                                        [pom]
[INFO] Contingency API                                                    [jar]
[INFO] Security Analysis                                                  [pom]
[INFO] Security analysis API                                              [jar]
[INFO] AMPL converter implementation                                      [jar]
[INFO] AMPL model executor                                                [jar]
[INFO] CGMES extensions                                                   [jar]
[INFO] CGMES network model test                                           [jar]
[INFO] CGMES conformity                                                   [jar]
[INFO] Load-flow validation                                               [jar]
[INFO] Loadflow Results Completion                                        [jar]
[INFO] CGMES conversion                                                   [jar]
[INFO] Time series                                                        [pom]
[INFO] Time series API                                                    [jar]
[INFO] ENTSO-E utilities                                                  [jar]
[INFO] IEEE CDF                                                           [pom]
[INFO] IEEE CDF model                                                     [jar]
[INFO] IEEE CDF converter                                                 [jar]
[INFO] Sensitivity analysis API                                           [jar]
[INFO] Short-circuit API                                                  [jar]
[INFO] Network store client parent                                        [pom]
[INFO] Network store model                                                [jar]
[INFO] Network store IIDM impl                                            [jar]
[INFO] Network store client                                               [jar]
[INFO] powsybl open loadflow                                              [jar]
[INFO] PowSyBl Optimizer                                                  [pom]
[INFO] OpenReac                                                           [jar]
[INFO] Study Server                                                       [jar]
```

TODO: can the version finding be automated?
TODO: should we use .mvn/maven.config to record versions and maintain the list ?

### Rebuild only all docker images

```
# in maven4, aggregators automatically represent their reactor children
$ cd backend/servers
$ mvn install -Dpowsybl.docker.install
```

```
# maven3, semi manual hack project list with ls, to be tweaked to have the correct project list
$ cd backend/servers
$ mvn install -Dpowsybl.docker.install \
  -pl $(echo $(ls -d */) | sed -e 's/ /,/g')
```

### Full java recompile for all docker images
A full java recompile and docker image generation for all projects
```
$ cd backend
$ mvn install -Dpowsybl.docker.install \
  -Dpowsybl-ws-commons.version=1.6.0-SNAPSHOT \
  -Dpowsybl-ws-dependencies.version=2.4.0-SNAPSHOT \
  -Dpowsybl-core.version=6.0.0-SNAPSHOT \
  -Dgridsuite-dependencies.version=26-SNAPSHOT \
  -Dpowsybl-dependencies.version=2023.3.0-SNAPSHOT \
  -Dpowsybl-open-loadflow.version=1.3.0-SNAPSHOT \
  -Dpowsybl-diagram.version=4.0.0-SNAPSHOT \
  -Dpowsybl-dynawo.version=1.15.0-SNAPSHOT \
  -Dpowsybl-entsoe.version=2.6.0-SNAPSHOT \
  -Dpowsybl-case-datasource-client.version=1.3.0-SNAPSHOT \
  -Dpowsybl-network-store-client.version=1.4.0-SNAPSHOT \
  -Dpowsybl-open-reac.version=0.3.0-SNAPSHOT
```
TODO: can enforce that there is no source code that is ignored in this step ?

### Full java recompile with modified build system (powsybl-parent)
TODO. can this be done without modifying files ?

To use a modified parent, modify the relativePath and the parent version in the tested projects:
```
     <parent>
         <groupId>com.powsybl</groupId>
         <artifactId>powsybl-parent-ws</artifactId>
-        <version>12</version>
-        <relativePath/>
+        <version>14-SNAPSHOT</version>
+        <relativePath>../../build/powsybl-parent/powsybl-parent/powsybl-parent-ws</relativePath>
     </parent>
```

```
$ mvn package -pl servers/study-server/ -am
[INFO] Scanning for projects...
[INFO] ------------------------------------------------------------------------
[INFO] Reactor Build Order:
[INFO]
[INFO] Powsybl                                                            [pom]
[INFO] Powsybl Build Tools                                                [jar]
[INFO] Powsybl Parent                                                     [pom]
[INFO] Powsybl Parent WS                                                  [pom]
[INFO] Study Server                                                       [jar]
```
