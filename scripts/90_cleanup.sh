#!/usr/bin/env bash
set -euo pipefail
read -rp "This will delete generated evidence CSV/TXT in docs/evidence. Continue? (y/N) " ans
[[ "${ans:-N}" == "y" ]] || exit 0
rm -f docs/evidence/credential-report-*.csv
rm -f docs/evidence/credential-*.txt
echo "[✓] Cleaned evidence files."
