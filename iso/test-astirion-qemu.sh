#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# -ne 1 ]]; then
    printf 'Uso: bash iso/test-astirion-qemu.sh out/astirion-*.iso\n' >&2
    exit 2
fi

ISO="$1"
if [[ ! -f "$ISO" ]]; then
    printf 'No se encontró la ISO: %s\n' "$ISO" >&2
    exit 1
fi

if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
    printf 'QEMU no está instalado. En Arch Linux instala qemu-desktop.\n' >&2
    exit 1
fi

RAM="${ASTIRION_QEMU_RAM_MB:-3072}"
CPUS="${ASTIRION_QEMU_CPUS:-2}"

if [[ ! "$RAM" =~ ^[0-9]+$ || "$RAM" -lt 2048 ]]; then
    printf 'ASTIRION_QEMU_RAM_MB debe ser un número de al menos 2048.\n' >&2
    exit 2
fi
if [[ ! "$CPUS" =~ ^[1-9][0-9]*$ || "$CPUS" -gt 8 ]]; then
    printf 'ASTIRION_QEMU_CPUS debe estar entre 1 y 8.\n' >&2
    exit 2
fi

if [[ -r /dev/kvm && -w /dev/kvm ]]; then
    ACCEL="kvm"
else
    ACCEL="tcg,thread=multi"
    printf 'KVM no está disponible para este usuario; QEMU usará emulación por software.\n'
fi

printf 'Iniciando AstirionOS en QEMU.\n'
printf 'RAM: %s MiB | CPU: %s | Aceleración: %s\n' "$RAM" "$CPUS" "$ACCEL"
printf 'SEGURIDAD: esta prueba no conecta ningún disco duro virtual ni disco físico.\n'
printf 'El instalador se abrirá, pero no encontrará un disco de destino en esta máquina virtual.\n\n'

exec qemu-system-x86_64 \
    -name "AstirionOS First Boot Test" \
    -machine "q35,accel=$ACCEL" \
    -cpu max \
    -m "$RAM" \
    -smp "$CPUS" \
    -device virtio-vga \
    -drive "file=$ISO,media=cdrom,readonly=on" \
    -boot order=d \
    -netdev user,id=astirion-net \
    -device virtio-net-pci,netdev=astirion-net \
    -no-reboot
