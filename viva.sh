#!/usr/bin/env bash
set -euo pipefail
ROOT="/c/Users/Syeda Taanis Shah/Desktop/CC/Projects/Project-5-canary-release-platform"
KEY_NAME="${1:-project5-key}"
cd "$ROOT/terraform"
terraform init -input=false
terraform apply -auto-approve -input=false -var="admin_cidr=0.0.0.0/0" -var="key_name=$KEY_NAME"
terraform output
terraform destroy -auto-approve -input=false -var="admin_cidr=0.0.0.0/0" -var="key_name=$KEY_NAME"
