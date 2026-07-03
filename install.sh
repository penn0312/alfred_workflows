#!/usr/bin/env bash
set -euo pipefail

workflow="${1:-}"
if [[ -z "$workflow" ]]; then
  echo "Usage: ./install.sh <workflow-directory>" >&2
  exit 64
fi

if [[ ! "$workflow" =~ ^[A-Za-z0-9._-]+$ ]]; then
  echo "Invalid workflow directory name: $workflow" >&2
  exit 64
fi

repo_root="$(cd "$(dirname "$0")" && pwd)"
source_dir="$repo_root/$workflow"
install_root="$HOME/Library/Application Support/Alfred/Alfred.alfredpreferences/workflows"
backup_root="$HOME/Library/Application Support/Alfred/WorkflowBackups"
target_dir="$install_root/user.workflow.$workflow"

if [[ ! -d "$source_dir" ]]; then
  echo "Workflow directory not found: $source_dir" >&2
  exit 66
fi

mkdir -p "$install_root"
mkdir -p "$backup_root"

if [[ -d "$target_dir" ]]; then
  backup_dir="$backup_root/user.workflow.$workflow.bak-$(date +%Y%m%d%H%M%S)"
  cp -R "$target_dir" "$backup_dir"
  echo "Backed up existing workflow to: $backup_dir"
fi

rm -rf "$target_dir"
mkdir -p "$target_dir"

find "$source_dir" -maxdepth 1 -type f \
  ! -name ".DS_Store" \
  -exec cp {} "$target_dir/" \;

if [[ -f "$source_dir/workflow/info.plist" ]]; then
  cp "$source_dir/workflow/info.plist" "$target_dir/info.plist"
else
  echo "Missing workflow metadata: $source_dir/workflow/info.plist" >&2
  exit 65
fi

if [[ -n "${backup_dir:-}" && -f "$backup_dir/info.plist" ]]; then
  python3 - "$backup_dir/info.plist" "$target_dir/info.plist" <<'PY'
import plistlib
import sys

backup_path, target_path = sys.argv[1:]
with open(backup_path, "rb") as file:
    backup = plistlib.load(file)
with open(target_path, "rb") as file:
    target = plistlib.load(file)

backup_variables = backup.get("variables", {})
target_variables = target.setdefault("variables", {})
for name, value in backup_variables.items():
    if name not in target_variables or target_variables[name] == "":
        target_variables[name] = value

with open(target_path, "wb") as file:
    plistlib.dump(target, file)
PY
fi

if [[ -f "$source_dir/workflow/icon.png" ]]; then
  cp "$source_dir/workflow/icon.png" "$target_dir/icon.png"
fi

if [[ -f "$target_dir/script_filter.py" ]]; then
  chmod +x "$target_dir/script_filter.py"
fi
echo "Installed $workflow to: $target_dir"
