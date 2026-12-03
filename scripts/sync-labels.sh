#!/usr/bin/env bash
# Apply the organization's standard labels (labels.tsv) to one or more repositories.
# Usage: scripts/sync-labels.sh UbuntuTools/macify [UbuntuTools/dictado ...]
set -euo pipefail

labels_file="$(dirname "$0")/../labels.tsv"

if [[ $# -eq 0 ]]; then
  echo "usage: $0 OWNER/REPO..." >&2
  exit 64
fi

for repo in "$@"; do
  echo "Syncing labels in ${repo}"
  while IFS=$'\t' read -r name color description; do
    [[ -z "${name}" ]] && continue
    gh label create "${name}" --repo "${repo}" --color "${color}" \
      --description "${description}" --force >/dev/null
  done < "${labels_file}"
done
