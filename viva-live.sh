#!/usr/bin/env bash
set -euo pipefail
ROOT="/c/Users/Syeda Taanis Shah/Desktop/CC/Projects/Project-5-canary-release-platform"
KEY_NAME="${1:-project5-key}"
TF_DIR="$ROOT/terraform"

terraform -chdir="$TF_DIR" init -input=false
terraform -chdir="$TF_DIR" apply -auto-approve -input=false -var="admin_cidr=0.0.0.0/0" -var="key_name=$KEY_NAME"

echo ""
echo "=== TERRAFORM OUTPUTS ==="
terraform -chdir="$TF_DIR" output

LB_IP="$(terraform -chdir="$TF_DIR" output -raw lb_public_ip 2>/dev/null || true)"
if [ -n "$LB_IP" ]; then
  echo ""
  echo "Open in browser: http://${LB_IP}/"
  echo "Quick check:      curl -i -s http://${LB_IP}/ | head -n 15"
fi

echo ""
echo "Infrastructure is UP. Show the website to your instructor now."
read -r -p "Press ENTER when done to run terraform destroy..."

terraform -chdir="$TF_DIR" destroy -auto-approve -input=false -var="admin_cidr=0.0.0.0/0" -var="key_name=$KEY_NAME"
