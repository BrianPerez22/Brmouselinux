#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${HOME}/.local/share/icons"
if [[ "${1:-}" == "--global" || "${1:-}" == "-g" ]]; then
    TARGET_DIR="/usr/share/icons"
fi

if [[ "$TARGET_DIR" == "/usr/share/icons" && "$EUID" -ne 0 ]]; then
    echo "Desinstalación global requiere sudo."
    exit 1
fi

rm -rf "${TARGET_DIR}"/Brmouselinux-*
echo "Variantes de Brmouselinux eliminadas de ${TARGET_DIR}."
