#!/usr/bin/env bash
# Terraform Step 2c: check state lock (reads the local lock file, then
# re-runs 'terraform apply tfplan' to capture the full lock error if present).
#
# Git Bash port of the former step2c_check_lock.ps1.
#
# Usage:
#   tests/terraform/step2c_check_lock.sh [TERRAFORM_DIR] [STATE_FILE]
#
# STATE_FILE is relative to TERRAFORM_DIR and matches `path` in backend.tf.

set -uo pipefail

TERRAFORM_DIR="${1:-infra}"
STATE_FILE="${2:-terraform.tfstate}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOGS_DIR="$REPO_ROOT/logs"
mkdir -p "$LOGS_DIR"

TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
LOG_FILE="$LOGS_DIR/tf_step2c_check_lock_${TIMESTAMP}.log"

log() {
  echo "$1" | tee -a "$LOG_FILE"
}

log "Terraform Step 2c: check state lock"
log "Terraform dir: $TERRAFORM_DIR"
log "State file: $STATE_FILE"
log "Timestamp: $(date -Iseconds)"

# 1) Read the local backend's lock file ("<dir>/.<state-file>.lock.info")
STATE_PATH="$TERRAFORM_DIR/$STATE_FILE"
LOCK_FILE="$(dirname "$STATE_PATH")/.$(basename "$STATE_PATH").lock.info"

log ""
log "=== Reading local lock file: $LOCK_FILE ==="
if [[ -f "$LOCK_FILE" ]]; then
  cat "$LOCK_FILE" | tee -a "$LOG_FILE"
  log ""
else
  log "No lock file found (state is not locked)."
fi

# 2) Re-run terraform apply to capture the full lock error message (including LockID)
log ""
log "=== terraform apply tfplan (capturing full output) ==="
log "Command: terraform -chdir=$TERRAFORM_DIR apply tfplan"
apply_output="$(terraform "-chdir=$TERRAFORM_DIR" apply tfplan 2>&1)"
apply_exit_code=$?

echo "$apply_output" | tee -a "$LOG_FILE"
log "Exit code: $apply_exit_code"

log ""
log "=== Done. Full log written to: $LOG_FILE ==="
