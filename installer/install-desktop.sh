#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="$ROOT/iso/profile"
PACKAGES_FILE="$ROOT/installer/desktop-packages.txt"

if [[ "$EUID" -ne 0 ]]; then
    printf 'Ejecuta este script como root: sudo bash installer/install-desktop.sh\n' >&2
    exit 1
fi

if [[ "$(uname -m)" != "x86_64" ]]; then
    printf 'La primera edición de escritorio de AstirionOS está preparada para x86_64.\n' >&2
    exit 1
fi

if [[ ! -f /etc/os-release ]] || ! grep -Eq '^ID=arch
    printf 'Este instalador solo está preparado para Arch Linux y derivados compatibles.\n' >&2
    exit 1
fi

ROOT_FS="$(findmnt -n -o FSTYPE / 2>/dev/null || true)"
if [[ "$ROOT_FS" == "overlay" || "$ROOT_FS" == "squashfs" || -d /run/archiso ]]; then
    printf 'Se detectó una sesión live. Reinicia en el sistema instalado antes de aplicar cambios.\n' >&2
    exit 1
fi

if [[ ! -f "$PACKAGES_FILE" || ! -d "$PROFILE/airootfs/etc/skel/.config" ]]; then
    printf 'No se encontraron los archivos del escritorio en el repositorio.\n' >&2
    exit 1
fi

mapfile -t PACKAGES < <(grep -E '^[a-zA-Z0-9@+_.-]+$' "$PACKAGES_FILE" | sort -u)
if [[ "${#PACKAGES[@]}" -lt 10 ]]; then
    printf 'La lista de paquetes parece incompleta. Se cancela.\n' >&2
    exit 1
fi

printf '\nASTIRIONOS — INSTALACIÓN DEL ESCRITORIO\n'
printf 'Se instalarán %s paquetes desde los repositorios configurados en pacman.\n' "${#PACKAGES[@]}"
printf 'Se configurará greetd, Wayfire, Waybar, SwayNC, PipeWire y el centro de control.\n'
printf 'No se modificarán particiones ni se formatearán discos.\n\n'
read -r -p 'Escribe INSTALAR para continuar: ' CONFIRM
if [[ "$CONFIRM" != "INSTALAR" ]]; then
    printf 'Operación cancelada.\n'
    exit 0
fi

pacman -S --needed "${PACKAGES[@]}"

install -d -m 0755 /usr/local/bin
for executable in \
    astirion-session \
    astirion-background \
    astirion-control-center \
    astirion-app-center \
    astirion-installer \
    astirion-actions-service; do
    install -m 0755 "$PROFILE/airootfs/usr/local/bin/$executable" "/usr/local/bin/$executable"
done

install -d -m 0755 /usr/share/astirion
install -m 0644 "$PROFILE/airootfs/usr/share/astirion/control-center.css" /usr/share/astirion/control-center.css
install -m 0644 "$PACKAGES_FILE" /usr/share/astirion/desktop-packages.txt

install -d -m 0755 /usr/share/applications
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-control-center.desktop" /usr/share/applications/
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-app-center.desktop" /usr/share/applications/
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-installer.desktop" /usr/share/applications/

install -d -m 0755 /usr/share/dbus-1/services
install -m 0644 "$PROFILE/airootfs/usr/share/dbus-1/services/org.astirion.Actions1.service" /usr/share/dbus-1/services/

install -d -m 0755 /etc/greetd
install -m 0644 "$PROFILE/airootfs/etc/greetd/installed-config.toml" /etc/greetd/config.toml

install -d -m 0755 /etc/skel/.config
cp -an "$PROFILE/airootfs/etc/skel/.config/." /etc/skel/.config/

for HOME_DIR in /home/*; do
    [[ -d "$HOME_DIR" ]] || continue
    cp -an "$PROFILE/airootfs/etc/skel/.config/." "$HOME_DIR/.config/" 2>/dev/null || true
    OWNER="$(stat -c '%U:%G' "$HOME_DIR")"
    chown -R "$OWNER" "$HOME_DIR/.config" 2>/dev/null || true
done

install -d -m 0755 /etc/NetworkManager/conf.d
install -m 0644 "$PROFILE/airootfs/etc/NetworkManager/conf.d/20-astirion.conf" /etc/NetworkManager/conf.d/20-astirion.conf

systemctl enable greetd.service NetworkManager.service systemd-resolved.service bluetooth.service power-profiles-daemon.service
ln -sfn /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
systemctl --global enable pipewire.socket pipewire-pulse.socket wireplumber.service

printf '\nEscritorio AstirionOS instalado. Reinicia para iniciar sesión con greetd.\n'
printf 'La cuenta y contraseña de tu sistema instalado siguen siendo las que creaste durante archinstall.\n'
 /etc/os-release; then
    printf 'Este instalador solo está preparado para Arch Linux y derivados compatibles.\n' >&2
    exit 1
fi

ROOT_FS="$(findmnt -n -o FSTYPE / 2>/dev/null || true)"
if [[ "$ROOT_FS" == "overlay" || "$ROOT_FS" == "squashfs" || -d /run/archiso ]]; then
    printf 'Se detectó una sesión live. Reinicia en el sistema instalado antes de aplicar cambios.\n' >&2
    exit 1
fi

if [[ ! -f "$PACKAGES_FILE" || ! -d "$PROFILE/airootfs/etc/skel/.config" ]]; then
    printf 'No se encontraron los archivos del escritorio en el repositorio.\n' >&2
    exit 1
fi

mapfile -t PACKAGES < <(grep -E '^[a-zA-Z0-9@+_.-]+$' "$PACKAGES_FILE" | sort -u)
if [[ "${#PACKAGES[@]}" -lt 10 ]]; then
    printf 'La lista de paquetes parece incompleta. Se cancela.\n' >&2
    exit 1
fi

printf '\nASTIRIONOS — INSTALACIÓN DEL ESCRITORIO\n'
printf 'Se instalarán %s paquetes desde los repositorios configurados en pacman.\n' "${#PACKAGES[@]}"
printf 'Se configurará greetd, Wayfire, Waybar, SwayNC, PipeWire y el centro de control.\n'
printf 'No se modificarán particiones ni se formatearán discos.\n\n'
read -r -p 'Escribe INSTALAR para continuar: ' CONFIRM
if [[ "$CONFIRM" != "INSTALAR" ]]; then
    printf 'Operación cancelada.\n'
    exit 0
fi

pacman -S --needed "${PACKAGES[@]}"

install -d -m 0755 /usr/local/bin
for executable in \
    astirion-session \
    astirion-background \
    astirion-control-center \
    astirion-app-center \
    astirion-installer \
    astirion-actions-service; do
    install -m 0755 "$PROFILE/airootfs/usr/local/bin/$executable" "/usr/local/bin/$executable"
done

install -d -m 0755 /usr/share/astirion
install -m 0644 "$PROFILE/airootfs/usr/share/astirion/control-center.css" /usr/share/astirion/control-center.css
install -m 0644 "$PACKAGES_FILE" /usr/share/astirion/desktop-packages.txt

install -d -m 0755 /usr/share/applications
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-control-center.desktop" /usr/share/applications/
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-app-center.desktop" /usr/share/applications/
install -m 0644 "$PROFILE/airootfs/usr/share/applications/astirion-installer.desktop" /usr/share/applications/

install -d -m 0755 /usr/share/dbus-1/services
install -m 0644 "$PROFILE/airootfs/usr/share/dbus-1/services/org.astirion.Actions1.service" /usr/share/dbus-1/services/

install -d -m 0755 /etc/greetd
install -m 0644 "$PROFILE/airootfs/etc/greetd/installed-config.toml" /etc/greetd/config.toml

install -d -m 0755 /etc/skel/.config
cp -an "$PROFILE/airootfs/etc/skel/.config/." /etc/skel/.config/

for HOME_DIR in /home/*; do
    [[ -d "$HOME_DIR" ]] || continue
    cp -an "$PROFILE/airootfs/etc/skel/.config/." "$HOME_DIR/.config/" 2>/dev/null || true
    OWNER="$(stat -c '%U:%G' "$HOME_DIR")"
    chown -R "$OWNER" "$HOME_DIR/.config" 2>/dev/null || true
done

install -d -m 0755 /etc/NetworkManager/conf.d
install -m 0644 "$PROFILE/airootfs/etc/NetworkManager/conf.d/20-astirion.conf" /etc/NetworkManager/conf.d/20-astirion.conf

systemctl enable greetd.service NetworkManager.service bluetooth.service power-profiles-daemon.service
systemctl --global enable pipewire.socket pipewire-pulse.socket wireplumber.service

printf '\nEscritorio AstirionOS instalado. Reinicia para iniciar sesión con greetd.\n'
printf 'La cuenta y contraseña de tu sistema instalado siguen siendo las que creaste durante archinstall.\n'
