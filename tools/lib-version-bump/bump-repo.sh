#!/usr/bin/env bash
# Usage: bump-repo.sh <repo_dir> <pom> <property> <version>
# Replaces the value of <property> in <repo_dir>/<pom>.
# Exit codes: 0 = changed, 2 = already at that version / property absent, 1 = error.
set -euo pipefail

repo_dir="${1:?repo_dir}"; pom="${2:?pom}"; property="${3:?property}"; version="${4:?version}"
file="$repo_dir/$pom"
[[ -f "$file" ]] || { echo "Missing $file" >&2; exit 1; }
[[ "$version" =~ ^[0-9A-Za-z._-]+$ ]] || { echo "Invalid version '$version'" >&2; exit 1; }

prop_re="${property//./\\.}"
current="$(grep -oP "<${prop_re}>\K[^<]+" "$file" | head -1 || true)"
if [[ -z "$current" ]]; then
  echo "Property $property not found in $file" >&2
  exit 2
fi
if [[ "$current" == "$version" ]]; then
  echo "$file already at $version"
  exit 2
fi
sed -i -E "s#(<${prop_re}>)[^<]*(</${prop_re}>)#\1${version}\2#" "$file"
echo "$file: $property $current -> $version"
