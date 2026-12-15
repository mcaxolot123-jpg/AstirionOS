#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "\${BASH_SOURCE[0]}")" && pwd)"
PROFILE_DIR="$ROOT_DIR/iso/profile"
OUT_DIR="\${ASTIRION_OUT_DIR:-$ROOT_DIR/out}"
WORK_DIR="\${ASTIRION_WORK_DIR:-/var/tmp/astirionos-work}"

if [[ "\${EUID}" -ne 0 ]]; then
    exec sudo -- "$ROOT_DIR/$(basename -- "\${BASH_SOURCE[0]}")" "$@"
fi

if [[ ! -f "$PROFILE_DIR/profiledef.sh" ]]; then
    printf 'ERROR: no se encontró el perfil ArchISO: %s\n' "$PROFILE_DIR" >&2
    exit 1
fi

if ! command -v mkarchiso >/dev/null 2>&1; then
    printf 'ERROR: falta mkarchiso. Instala el paquete archiso con pacman.\n' >&2
    exit 1
fi

mkdir -p "$OUT_DIR" "$WORK_DIR"

printf '\nASTIRIONOS DESKTOP PREVIEW 0.2\n'
printf 'Perfil: %s\n' "$PROFILE_DIR"
printf 'Salida: %s\n' "$OUT_DIR"
printf 'Trabajo: %s\n\n' "$WORK_DIR"

mkarchiso -v -w "$WORK_DIR" -o "$OUT_DIR" "$PROFILE_DIR"

if [[ -n "\${SUDO_UID:-}" && -n "\${SUDO_GID:-}" ]]; then
    chown -R "$SUDO_UID:$SUDO_GID" "$OUT_DIR"
fi

printf '\nCompilación terminada. Archivos ISO encontrados:\n'
find "$OUT_DIR" -maxdepth 1 -type f -name '*.iso' -print
