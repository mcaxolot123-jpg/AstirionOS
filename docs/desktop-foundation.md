# AstirionOS Desktop Foundation

## Design direction

AstirionOS uses a restrained Liquid Glass treatment over matte surfaces:

- Matte charcoal and graphite backgrounds.
- Muted silver text and quiet matte-red accents.
- Translucent panels with compositor-provided background blur.
- Thin borders and soft shadows, without chrome gradients or neon glow.
- Blur is deliberately moderate so the desktop remains readable and usable on modest hardware.

## Desktop stack

- **Wayfire:** Wayland compositor, window management, blur and opacity rules.
- **Waybar:** AstirionOS taskbar, tray, window list, system status and launcher buttons.
- **SwayNC:** notification daemon and notification center.
- **Wofi:** application launcher.
- **Foot:** terminal.
- **Thunar:** file manager.
- **Astirion Control Center:** GTK4 system settings prototype.
- **Astirion App Center:** GTK4 frontend for installed desktop apps and official pacman repositories.
- **Astirion Installer:** GTK4 preflight screen that launches the interactive Arch installer.
- **SERAPHIM bridge:** local session D-Bus actions, ready for a future permission-aware assistant integration.

The first graphical desktop target is **x86_64**. The AArch64 profile remains base-only until the desktop package set is validated there.

## Live session

The image creates a disposable live account before greetd starts:

- Username: `astirion`
- Password: `astirion`
- These credentials are for the temporary live image only.
- The live account has passwordless sudo because it is a temporary test environment.
- Do not reuse this password for a real installed account.

A systemd oneshot service creates the account before greetd. It is not created by a pacman package hook.

The live greetd configuration starts the desktop once automatically. After logging out, the greeter can be used to log back in with the temporary live credentials. The installed-system greetd configuration does not auto-login; use the account and password created during installation.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| Super + Enter | Terminal |
| Super + D | Application launcher |
| Super + E | File manager |
| Super + I | AstirionOS Control Center |
| Super + N | Notification center |
| Super + Left / Right | Switch virtual desktop |
| Super + Shift + Left / Right | Move window between desktops |
| Super + Q | Close focused window |
| Super + Left click | Move window |
| Super + Right click | Resize window |
| Super + Alt + mouse wheel | Adjust focused-window opacity |
| Print | Screenshot to clipboard |

## Control Center

The current GTK4 prototype provides:

- Wi-Fi toggle through NetworkManager.
- Audio output volume through PipeWire.
- Display brightness through brightnessctl.
- Bluetooth power and Blueman access.
- Display information through wlr-randr and a Wdisplays launcher.
- Power profile selection through power-profiles-daemon.
- RAM, filesystem usage and load-average summaries.
- Quick access to Thunar, Foot and btop.
- Three saved themes: Graphite, Carbon and High Contrast.
- Wallpaper selection saved to the user's profile.
- A SERAPHIM information page describing the current local action bridge.

The selected theme applies to the Control Center, Waybar and SwayNC. The wallpaper helper applies the selected image to the current session.

## App Center

The App Center reads package search results from the locally configured pacman repositories and shows installed desktop applications.

- Package installation and removal are launched in a visible terminal.
- A confirmation dialog appears before starting a package operation.
- Pacman still displays its own transaction summary and asks for confirmation.
- AstirionOS desktop/runtime packages are protected from removal by the App Center.
- This prototype uses pacman repositories. It does not install AUR packages, Flatpaks or AppImages.

## Installer scope and safety

The graphical installer is a GTK4 preflight interface, not a custom partition manager. After showing firmware, network, RAM and detected disks, it requires the user to acknowledge the data-loss warning before opening `archinstall` in a visible terminal.

It does not choose a disk, create partitions or format storage automatically. Carefully review the drive model and size in archinstall. Make a backup before installing.

After installing a minimal Arch Linux x86_64 system and rebooting, clone this repository branch and run the post-install desktop setup:

```bash
git clone --branch feature/astirion-liquid-glass-desktop \
  --single-branch \
  https://github.com/mcaxolot123-jpg/AstirionOS.git AstirionOS-dev
cd AstirionOS-dev
sudo bash installer/install-desktop.sh
```

The post-install script requires root, checks the OS and architecture, refuses to run from an ArchISO live session, displays the package operation, and requires the exact word `INSTALAR` before proceeding. It does not partition or format disks. It enables greetd and the desktop services; after it completes, reboot to use the AstirionOS session.

The package install list uses official Arch repositories and currently targets x86_64.

## SERAPHIM integration boundary

The local `org.astirion.Actions1` D-Bus service is a small allowlist for future SERAPHIM integration. It can:

- List supported capabilities.
- Launch an installed desktop application by desktop-file ID.
- Set output volume within the 0–100% range.
- Toggle Wi-Fi.
- Open the notification center.
- Open Astirion Control Center.

Each capability is disabled by default and must be enabled in the SERAPHIM page of the Control Center. The application-launch method is additionally restricted to Thunar and the Control Center; it cannot launch terminals, the App Center or the installer. The bridge does not accept shell commands, arbitrary executable paths, package-management commands or privileged system actions. No external AI model is connected in this branch. SERAPHIM itself is a future project stage, not an active background assistant.

## Build the development ISO

Build on an Arch Linux or Arch-based x86_64 system:

```bash
sudo pacman -S --needed git archiso qemu-desktop
git clone https://github.com/mcaxolot123-jpg/AstirionOS.git AstirionOS-dev
cd AstirionOS-dev
git fetch origin feature/astirion-liquid-glass-desktop
git switch feature/astirion-liquid-glass-desktop
bash iso/build-astirion.sh
```

The ISO is written to `out/`; ArchISO's working files are written to `work/`. Both directories are ignored by Git.

## Diskless first-boot test

Run the image in QEMU:

```bash
bash iso/test-astirion-qemu.sh out/astirion-*.iso
```

The test launcher deliberately attaches no hard disk. It is intended to check the live desktop, login, bar, notifications and settings without exposing physical storage to the VM. Because it has no target disk, it is not an installation test.

The RAM and CPU settings can be changed:

```bash
ASTIRION_QEMU_RAM_MB=4096 ASTIRION_QEMU_CPUS=3 \
  bash iso/test-astirion-qemu.sh out/astirion-*.iso
```

### First-boot checklist

- [ ] QEMU boots the ISO to greetd / the live desktop.
- [ ] Wayfire starts without a fatal plugin or renderer error.
- [ ] Waybar appears and its taskbar lists open windows.
- [ ] Wofi opens with Super + D.
- [ ] Notifications open with Super + N.
- [ ] Control Center opens with Super + I.
- [ ] Graphite, Carbon and High Contrast themes update the bar and notifications.
- [ ] NetworkManager sees the virtual network adapter.
- [ ] PipeWire exposes an output device and the volume control responds.
- [ ] Log out and log back in through greetd.
- [ ] Installer preflight opens archinstall; with the diskless VM it must show no install target.

**Validation status:** source checks and the automated ISO build run in GitHub Actions. The interactive QEMU first-boot checklist is still pending until the image is booted and tested.

## Continuous integration

The workflow `.github/workflows/desktop-validation.yml`:

1. Compiles the Python sources and checks shell syntax.
2. Validates the Wayfire, JSON, TOML and package configuration.
3. Builds the x86_64 ArchISO image inside a clean Arch Linux container.
4. Uploads the ISO as a short-lived workflow artifact.

A successful CI build means the image compiled; it does not prove that the graphical session has booted correctly.

## Current limitations

- This is a development branch and a live-ISO desktop foundation, not a stable production release.
- The installer frontend delegates disk and partition operations to archinstall.
- The App Center currently manages pacman repository packages only.
- The Control Center still needs more detailed device management, a real process-management page, and more maintenance actions.
- SERAPHIM is not connected to an AI model.
- First-boot QEMU validation is a separate manual step and has not been claimed as complete.
