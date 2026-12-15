#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="$ROOT/iso/profile"
WORK_DIR="${ASTIRION_WORK_DIR:-$ROOT/work}"
OUT_DIR="${ASTIRION_OUT_DIR:-$ROOT/out}"

if ! command -v mkarchiso >/dev/null 2>&1; then
    printf 'ERROR: mkarchiso no está instalado.\n' >&2
    printf 'Instálalo con: sudo pacman -S --needed archiso\n' >&2
    exit 1
fi

case "$(uname -m)" in
    x86_64) ;;
    *)
        printf 'ERROR: la primera edición gráfica de AstirionOS está preparada para x86_64, no para %s.\n' "$(uname -m)" >&2
        exit 1
        ;;
esac

if [[ ! -f "$PROFILE/profiledef.sh" ]]; then
    printf 'ERROR: no se encontró el perfil ArchISO en %s\n' "$PROFILE" >&2
    exit 1
fi

printf 'AstirionOS: compilación para %s\n' "$(uname -m)"
printf 'Perfil: %s\n' "$PROFILE"
printf 'Temporal: %s\n' "$WORK_DIR"
printf 'Salida: %s\n\n' "$OUT_DIR"

if [[ "$EUID" -eq 0 ]]; then
    mkarchiso -v -w "$WORK_DIR" -o "$OUT_DIR" "$PROFILE"
elif command -v sudo >/dev/null 2>&1; then
    sudo mkarchiso -v -w "$WORK_DIR" -o "$OUT_DIR" "$PROFILE"
else
    printf 'ERROR: ejecuta como root o instala sudo.\n' >&2
    exit 1
fi

printf '\nCompilación terminada. Imágenes generadas:\n'
find "$OUT_DIR" -maxdepth 1 -type f -name '*.iso' -printf '%f  %k KiB\n' | sort
find "$OUT_DIR" -maxdepth 1 -type f -name '*.img' -printf '%f  %k KiB\n' | sort
