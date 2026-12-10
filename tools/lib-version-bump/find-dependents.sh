#!/usr/bin/env bash
# Usage: find-dependents.sh <lib> [--markdown]
# Lists the aggregator repositories (backend submodules) depending on a gridsuite lib.
# Output: JSON array on stdout (or a Markdown table with --markdown).
# Entry: {path, url, pom, property, current}
#   property = null and current = "BOM" when the version comes from gridsuite-dependencies.
# Must be run from anywhere; requires jq and the backend submodules checked out.
set -euo pipefail

lib="${1:-}"
format="${2:-json}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
config="$root/.github/config/libs-versions.json"

if [[ -z "$lib" ]] || ! jq -e --arg l "$lib" 'has($l)' "$config" > /dev/null; then
  echo "Unknown lib '$lib'. Known libs: $(jq -r 'keys | join(", ")' "$config")" >&2
  exit 1
fi

artifact="$(jq -r --arg l "$lib" '.[$l].artifactId' "$config")"
mapfile -t properties < <(jq -r --arg l "$lib" '.[$l].properties[]' "$config")

cd "$root"
# path<TAB>url for the backend submodules
mapfile -t submodules < <(
  git config -f .gitmodules --get-regexp '^submodule\..*\.path$' | while read -r key path; do
    name="${key%.path}"
    [[ "$path" == backend/* ]] || continue
    printf '%s\t%s\n' "$path" "$(git config -f .gitmodules "$name.url")"
  done
)

results='[]'
for entry in "${submodules[@]}"; do
  path="${entry%%$'\t'*}"
  url="${entry#*$'\t'}"
  # the lib itself is not its own dependent
  [[ "$path" == "backend/libs/$lib" ]] && continue
  [[ -d "$path" ]] || continue
  mapfile -t poms < <(grep -rl --include=pom.xml --exclude-dir=target --exclude-dir=node_modules \
    -F "<artifactId>$artifact</artifactId>" "$path" 2>/dev/null | sort || true)
  [[ ${#poms[@]} -gt 0 ]] || continue

  pom_found=""; prop_found=""; current="BOM"
  for pom in "${poms[@]}"; do
    for prop in "${properties[@]}"; do
      value="$(grep -oP "<${prop//./\\.}>\K[^<]+" "$pom" | head -1 || true)"
      if [[ -n "$value" ]]; then
        pom_found="${pom#"$path"/}"; prop_found="$prop"; current="$value"
        break 2
      fi
    done
  done
  [[ -n "$pom_found" ]] || pom_found="${poms[0]#"$path"/}"

  results="$(jq -c --arg path "$path" --arg url "$url" --arg pom "$pom_found" \
    --arg prop "$prop_found" --arg current "$current" \
    '. + [{path: $path, url: $url, pom: $pom, property: (if $prop == "" then null else $prop end), current: $current}]' \
    <<< "$results")"
done

if [[ "$format" == "--markdown" ]]; then
  echo "| Repository | Version property | Current value |"
  echo "|---|---|---|"
  jq -r '.[] | "| [\(.path)](\(.url)) | " + (if .property then "`\(.property)`" else "-" end) + " | " + (if .property then "`\(.current)`" else "via BOM gridsuite-dependencies" end) + " |"' <<< "$results"
else
  jq . <<< "$results"
fi
