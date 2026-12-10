// TODO This page should be moved to GOPRO or to the GitLab documentation

# Monter de version une lib Gridsuite et ses microservices

_Texte à copier dans GoPro._

## Contexte
Quand on release une lib (`filter`, `computation`, `network-modification`, `actions`), il faut monter la version dans
tous les dépôts qui en dépendent. Les versions sont centralisées dans `gridsuite-dependencies`, mais de nombreux
serveurs et libs surchargent la version localement (`gridsuite-filter.version`, `filter.version`...). Un oubli
est donc vite arrivé. Le dépôt `gridsuite/aggregator` contient tous les dépôts en submodules et fournit les outils
ci-dessous.

## Ordre des montées de version
Exemple pour `filter`, niveau par niveau (attendre la release du niveau précédent) :
1. `filter` : release de la lib.
2. Libs dépendantes : `actions`, `computation`, `network-modification`. Release de chacune.
   Si `computation` ou `network-modification` change, la même procédure est à répéter pour elle.
3. `gridsuite-dependencies` : bump de la propriété de la lib.
4. Tous les serveurs qui surchargent la version.

## Procédure
1. **Voir les dépendants** : à l'ouverture d'une PR sur la lib, le commentaire « Dependents of `<lib>` » liste les dépôts
   concernés. Sinon, lancer le workflow `Lib dependents report` depuis
   https://github.com/gridsuite/aggregator/actions, ou en local : `tools/lib-version-bump/find-dependents.sh <lib> --markdown`.
2. **Releaser la lib** (workflow `release` habituel) et noter la version.
3. **Créer les PRs** : dans https://github.com/gridsuite/aggregator/actions, lancer `Dispatch lib version bump` avec
   `lib`, `version`, `pat-token` (voir plus bas) et `dry-run` activé pour contrôler les diffs.
   Relancer avec `dry-run` désactivé pour ouvrir les PRs `Bump <lib> to <version>`.
   Le champ `repos` (tableau JSON d'URLs) permet de ne traiter qu'une partie des dépôts, par exemple un seul niveau.
4. **Relire et merger** les PRs (voir le README de l'aggregator, section « Review and merge a PR across all submodules »).
5. Passer au niveau suivant de l'ordre ci-dessus.

Les dépôts marqués `via BOM gridsuite-dependencies` n'ont rien à modifier : ils héritent de la version de
`gridsuite-dependencies`.

## Installer le rapport automatique dans une lib
Copier `tools/lib-version-bump/caller-workflow.example.yml` de l'aggregator dans `.github/workflows/dependents-report.yml`
du dépôt de la lib, et mettre la bonne valeur de `lib`. Aucun secret n'est nécessaire.
Sur une PR venant d'un fork, le commentaire n'est pas posté : le rapport reste visible dans le résumé du job.

## Créer le PAT
GitHub > Settings > Developer settings > Personal access tokens : scopes `repo` et `workflow`, et autorisation SSO
de l'organisation `gridsuite` si demandée. Le token est saisi à chaque lancement et masqué dans les logs.

## Ajouter une nouvelle lib
Ajouter son `artifactId` et ses noms de propriétés de version dans `.github/config/libs-versions.json` de l'aggregator,
puis l'ajouter aux options `lib` des deux workflows.
