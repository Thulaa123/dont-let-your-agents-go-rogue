#!/usr/bin/env bash
# Create a Model Armor template that blocks prompt injection and jailbreaks.
# Use the region and template name from your lab instructions.
set -euo pipefail

REGION="${REGION:?Set REGION, for example: export REGION=us-central1}"
TEMPLATE_ID="${TEMPLATE_ID:-agent-guard}"

gcloud services enable modelarmor.googleapis.com

# Model Armor templates need the regional endpoint.
gcloud config set api_endpoint_overrides/modelarmor \
    "https://modelarmor.${REGION}.rep.googleapis.com/"

gcloud model-armor templates create "${TEMPLATE_ID}" \
    --location="${REGION}" \
    --pi-and-jailbreak-filter-settings-enforcement=enabled \
    --pi-and-jailbreak-filter-settings-confidence-level=MEDIUM_AND_ABOVE \
    --malicious-uri-filter-settings-enforcement=enabled \
    --basic-config-filter-enforcement=enabled

echo "Created Model Armor template ${TEMPLATE_ID} in ${REGION}"
