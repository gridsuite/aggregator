import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
SERVERS = ROOT / 'backend/servers'
RESULTS = []


def run(repo, label, tests, changes=(), clean=False):
    directory = SERVERS / repo
    originals = {}
    command = ['mvn', '-B', '-ntp', '-Dtest=' + tests]
    if clean or sys.argv[1] == 'fresh':
        command.append('clean')
    command.append('test')
    log = directory / ('boot4-audit-' + label + '.log')
    start = time.time()
    try:
        for path, transform in changes:
            file = directory / path
            originals[file] = file.read_bytes()
            file.write_text(transform(originals[file].decode()))
        with log.open('w') as output:
            result = subprocess.run(command, cwd=directory, stdout=output, stderr=subprocess.STDOUT, timeout=300)
        code = result.returncode
    except subprocess.TimeoutExpired:
        code = 'timeout-300s'
    finally:
        for file, content in originals.items():
            file.write_bytes(content)
    text = log.read_text()
    summaries = [line for line in text.splitlines() if 'Tests run:' in line or '[ERROR]' in line or 'Caused by:' in line]
    row = dict(repo=repo, label=label, command=' '.join(command), exit=code, seconds=round(time.time()-start, 1), changes=[p for p, _ in changes], evidence=summaries)
    RESULTS.append(row)
    (SERVERS / ('dynamic-mapping-server/boot4-audit-results-' + sys.argv[1] + '.json')).write_text(json.dumps(RESULTS, indent=2))
    print(repo, label, code, row['seconds'], flush=True)
    print('\n'.join(summaries[-8:]), flush=True)


def main_version(repo, path):
    return subprocess.check_output(['git', '-C', str(SERVERS / repo), 'show', 'main:' + path], text=True)


if sys.argv[1] == 'fresh':
    repo = 'config-server'
    path = 'src/test/resources/application-default.yml'
    run(repo, 'fresh-head', 'ConfigTest')
    run(repo, 'fresh-no-jdbc', 'ConfigTest', [(path, lambda s: s.replace('jdbc:h2:file:./target/config;CASE_INSENSITIVE_IDENTIFIERS=TRUE', 'jdbc:h2:file:./target/config'))])
    repo = 'dynamic-mapping-server'
    tests = 'MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest'
    run(repo, 'fresh-head', tests)
    path = 'src/main/java/org/gridsuite/mapping/server/model/AutomatonPropertyEntity.java'
    run(repo, 'fresh-old-mapsid', tests, [(path, lambda _: main_version(repo, path))])
    run(repo, 'fresh-restored', tests)
    repo = 'network-modification-server'
    tests = 'NamingStrategyTest,SupervisionControllerTest,ModificationIndexationTest,ModificationSearchTest,SupervisionTest,NetworkModificationApplicatorTest,LineModificationTest,TwoWindingsTransformerCreationBusBreakerTest'
    run(repo, 'fresh-head', tests)
    for test in ['ModificationIndexationTest', 'ModificationSearchTest', 'NetworkModificationApplicatorTest', 'SupervisionTest']:
        path = 'src/test/java/org/gridsuite/modification/server/service/' + test + '.java'
        run(repo, 'fresh-no-mockito-' + test, test, [(path, lambda s: s.replace('@ExtendWith(MockitoExtension.class)\n', ''))])
    path = 'src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java'
    run(repo, 'fresh-strict-stub', 'NetworkModificationApplicatorTest', [(path, lambda s: s.replace('lenient().when(networkInfos.getNetwork())', 'when(networkInfos.getNetwork())'))])
    run(repo, 'fresh-no-testcontainers-bom', 'SupervisionControllerTest', [('pom.xml', lambda s: s.replace('            <dependency>\n                <groupId>org.testcontainers</groupId>\n                <artifactId>testcontainers-bom</artifactId>\n                <version>2.0.5</version>\n                <type>pom</type>\n                <scope>import</scope>\n            </dependency>\n', ''))])
    run(repo, 'fresh-restored', tests)
elif sys.argv[1] == 'finish':
    repo = 'network-modification-server'
    for test in ['ModificationIndexationTest', 'ModificationSearchTest', 'NetworkModificationApplicatorTest', 'SupervisionTest']:
        path = 'src/test/java/org/gridsuite/modification/server/service/' + test + '.java'
        run(repo, 'clean-no-mockito-' + test, test, [(path, lambda s: s.replace('@ExtendWith(MockitoExtension.class)\n', '').replace('import org.mockito.junit.jupiter.MockitoExtension;\n', '').replace('import org.junit.jupiter.api.extension.ExtendWith;\n', ''))], clean=True)
    run(repo, 'clean-restored-mockito', 'ModificationIndexationTest,ModificationSearchTest,NetworkModificationApplicatorTest,SupervisionTest', clean=True)
    run('config-server', 'clean-final-simplified', 'ConfigTest', clean=True)
elif sys.argv[1] == 'mapping':
    repo = 'dynamic-mapping-server'
    tests = 'MappingControllerTest,ModelControllerTest,NetworkControllerTest,ParameterControllerTest,SupervisionControllerTest,FilterClientTest'
    run(repo, 'full-target-baseline', tests)
    path = 'src/main/java/org/gridsuite/mapping/server/model/AutomatonPropertyEntity.java'
    run(repo, 'old-mapsid', tests, [(path, lambda _: main_version(repo, path))])
    run(repo, 'no-jackson2', tests, [('pom.xml', lambda s: s.replace('        <dependency>\n            <groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-jackson2</artifactId>\n        </dependency>\n', ''))])
elif sys.argv[1] == 'config':
    repo = 'config-server'
    path = 'src/test/resources/application-default.yml'
    run(repo, 'fresh-baseline', 'ConfigTest', clean=True)
    for label, prefix in [('no-h2-options', ''), ('no-r2dbc-option', 'r2dbc:'), ('no-jdbc-option', 'jdbc:')]:
        def transform(s, prefix=prefix):
            return '\n'.join(line.replace(';CASE_INSENSITIVE_IDENTIFIERS=TRUE', '') if prefix in line else line for line in s.split('\n'))
        run(repo, label, 'ConfigTest', [(path, transform)], clean=True)
elif sys.argv[1] == 'entities':
    repo = 'network-modification-server'
    cases = {
        'creation/TwoWindingsTransformerCreationEntity': 'TwoWindingsTransformerCreationBusBreakerTest',
        'modification/BranchModificationEntity': 'LineModificationTest,TwoWindingsTransformerModificationTest',
        'modification/DeleteAttachingLineEntity': 'DeleteAttachingLineTest',
        'modification/DeleteVoltageLevelOnLineEntity': 'DeleteVoltageLevelOnLineTest',
        'modification/LineAttachToVoltageLevelEntity': 'LineAttachToVoltageLevelTest',
        'modification/LineModificationEntity': 'LineModificationTest',
        'modification/LineSplitWithVoltageLevelEntity': 'LineSplitWithVoltageLevelTest',
        'modification/LinesAttachToSplitLinesEntity': 'LinesAttachToSplitLinesTest',
        'modification/TwoWindingsTransformerModificationEntity': 'TwoWindingsTransformerModificationTest',
        'modification/VscModificationEntity': 'VscModificationTest',
    }
    tests = ','.join(dict.fromkeys(','.join(cases.values()).split(',')))
    run(repo, 'entities-baseline', tests)
    for entity, tests in cases.items():
        path = 'src/main/java/org/gridsuite/modification/server/entities/equipment/' + entity + '.java'
        old = main_version(repo, path)
        run(repo, 'old-' + entity.split('/')[-1], tests, [(path, lambda _, old=old: old)])
elif sys.argv[1] == 'mapping-retry':
    repo = 'dynamic-mapping-server'
    path = 'src/main/java/org/gridsuite/mapping/server/model/AutomatonPropertyEntity.java'
    run(repo, 'old-mapsid-retry', 'MappingControllerTest', [(path, lambda _: main_version(repo, path))])
    run(repo, 'no-jackson2', 'MappingControllerTest,ModelControllerTest,FilterClientTest', [('pom.xml', lambda s: s.replace('        <dependency>\n            <groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-jackson2</artifactId>\n        </dependency>\n', ''))])
    run(repo, 'restored-final', 'MappingControllerTest,ModelControllerTest,FilterClientTest')
elif sys.argv[1] == 'config-retry':
    repo = 'config-server'
    path = 'src/test/resources/application-default.yml'
    run(repo, 'no-jdbc-option-retry', 'ConfigTest', [(path, lambda s: s.replace('jdbc:h2:file:./target/config;CASE_INSENSITIVE_IDENTIFIERS=TRUE', 'jdbc:h2:file:./target/config'))], clean=True)
    run(repo, 'restored-final', 'ConfigTest', clean=True)
elif sys.argv[1] == 'network-other':
    repo = 'network-modification-server'
    run(repo, 'creation-baseline', 'TwoWindingsTransformerCreationBusBreakerTest')
    path = 'src/main/java/org/gridsuite/modification/server/entities/equipment/creation/TwoWindingsTransformerCreationEntity.java'
    run(repo, 'old-creation-retry', 'TwoWindingsTransformerCreationBusBreakerTest', [(path, lambda _: main_version(repo, path))])
    tests = 'CompositeControllerTest,SupervisionControllerTest'
    run(repo, 'json-baseline', tests)
    path = 'src/main/resources/config/application.yaml'
    run(repo, 'no-preferred-json-mapper', tests, [(path, lambda s: s.replace('  http:\n    converters:\n      preferred-json-mapper: jackson2\n\n', ''))])
    run(repo, 'no-jackson2', tests, [('pom.xml', lambda s: s.replace('        <dependency>\n            <groupId>org.springframework.boot</groupId>\n            <artifactId>spring-boot-jackson2</artifactId>\n        </dependency>\n', ''))])
    run(repo, 'old-network-store', 'LineModificationTest', [('pom.xml', lambda s: s.replace('<network-store.version>1.52.0-SNAPSHOT</network-store.version>', '<network-store.version>1.51.0</network-store.version>'))])
    run(repo, 'no-testcontainers-bom', 'SupervisionControllerTest', [('pom.xml', lambda s: s.replace('            <dependency>\n                <groupId>org.testcontainers</groupId>\n                <artifactId>testcontainers-bom</artifactId>\n                <version>2.0.5</version>\n                <type>pom</type>\n                <scope>import</scope>\n            </dependency>\n', ''))])
    for test in ['ModificationIndexationTest', 'ModificationSearchTest', 'NetworkModificationApplicatorTest', 'SupervisionTest']:
        path = 'src/test/java/org/gridsuite/modification/server/service/' + test + '.java'
        run(repo, 'no-mockito-' + test, test, [(path, lambda s: s.replace('@ExtendWith(MockitoExtension.class)\n', ''))])
    path = 'src/test/java/org/gridsuite/modification/server/service/NetworkModificationApplicatorTest.java'
    run(repo, 'strict-stub', 'NetworkModificationApplicatorTest', [(path, lambda s: s.replace('lenient().when(networkInfos.getNetwork())', 'when(networkInfos.getNetwork())'))])
    run(repo, 'es-baseline', 'EquipmentIndexationTest')
    path = 'src/test/java/org/gridsuite/modification/server/utils/elasticsearch/EmbeddedElasticsearch.java'
    run(repo, 'es8', 'EquipmentIndexationTest', [(path, lambda s: s.replace('9.2.8', '8.19.10'))])
    run(repo, 'restored-final', 'LineModificationTest,TwoWindingsTransformerCreationBusBreakerTest,CompositeControllerTest,SupervisionControllerTest,ModificationIndexationTest,ModificationSearchTest,NetworkModificationApplicatorTest,SupervisionTest')