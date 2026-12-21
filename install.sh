#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="${HOME}/.local/share/icons"
VARIANTS=()

for arg in "$@"; do
    case "$arg" in
        --global|-g)
            OUT_DIR="/usr/share/icons"
            ;;
        --help|-h)
            echo "Uso: ./install.sh [all|red|orange|yellow|green|cyan|blue|purple|pink ...] [--global]"
            exit 0
            ;;
        *)
            VARIANTS+=("$arg")
            ;;
    esac
done

if [[ ${#VARIANTS[@]} -eq 0 ]]; then
    VARIANTS=("all")
fi

if [[ "$OUT_DIR" == "/usr/share/icons" && "$EUID" -ne 0 ]]; then
    echo "Instalación global requiere privilegios de administrador. Ejecuta con sudo."
    exit 1
fi

python3 "${SCRIPT_DIR}/build.py" "${VARIANTS[@]}" --out "$OUT_DIR"
echo ""
echo "Listo. Temas instalados en ${OUT_DIR}."
echo "Para activarlo en Hyprland, por ejemplo:"
echo "  hyprctl setcursor Brmouselinux-Cyan 24"
