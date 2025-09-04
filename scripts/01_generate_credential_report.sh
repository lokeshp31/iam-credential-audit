#!/usr/bin/env bash
set -euo pipefail

PROFILE="${PROFILE:-iam-labs}"
OUTDIR="docs/evidence"
STAMP="$(date +%F)"
OUTCSV="${OUTDIR}/credential-report-${STAMP}.csv"
LOG="${OUTDIR}/credential-report-${STAMP}.log"

mkdir -p "${OUTDIR}"

echo "[*] Requesting credential report..." | tee "${LOG}"
aws iam generate-credential-report --profile "${PROFILE}" >/dev/null

echo "[*] Waiting for report to be ready..." | tee -a "${LOG}"
for i in {1..15}; do
  STATE=$(aws iam generate-credential-report --query 'State' --output text --profile "${PROFILE}" || true)
  sleep 2
done

echo "[*] Fetching report to ${OUTCSV}" | tee -a "${LOG}"
aws iam get-credential-report   --query 'Content' --output text   --profile "${PROFILE}" | base64 --decode > "${OUTCSV}"

echo "[✓] Wrote ${OUTCSV}" | tee -a "${LOG}"
