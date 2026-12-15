# AstirionOS Desktop Foundation

This branch introduces the first desktop configuration layer for AstirionOS.

## Design direction

- Matte charcoal and graphite surfaces.
- Muted silver text and restrained matte-red accents.
- Real translucency with compositor-provided background blur.
- No chrome-like gradients, neon glow, or exaggerated metallic highlights.
- Blur is intentionally restrained to reduce GPU load.

## Desktop stack

- **Wayfire:** Wayland compositor, window management and blur.
- **Waybar:** AstirionOS taskbar layout and status modules.
- **SwayNC:** notification daemon and notification center.
- **Wofi:** application launcher.
- **Foot:** lightweight terminal.
- **Thunar:** file manager.
- **Astirion Control Center:** first GTK4 control-panel prototype.

The default user configuration is placed under `/etc/skel/.config`. The ISO build creates a temporary live user named `astirion`, and greetd starts the desktop session for that user.

## Initial keyboard shortcuts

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
| Print | Screenshot to clipboard |

## Current scope

The first graphical desktop foundation is in place. The Control Center prototype includes initial controls for Wi-Fi, audio, brightness, Bluetooth, display information, power profiles, resource status and quick-launch tools.

The live-session integration is configured through greetd and an ArchISO pacman hook that creates the temporary user. The ISO still needs to be built and tested in QEMU before this branch can be called boot-validated. The installer profile and persistent installed-system setup remain future stages.

## Build the development ISO

Build on an Arch Linux or Arch-based system, from the development branch:

```bash
sudo pacman -S --needed git archiso
git clone https://github.com/mcaxolot123-jpg/AstirionOS.git
cd AstirionOS
git fetch origin feature/astirion-liquid-glass-desktop
git switch feature/astirion-liquid-glass-desktop
bash iso/build-astirion.sh
```

The build script uses the profile matching the host architecture. The generated ISO is written to `out/`; ArchISO's working files are written to `work/`. Both directories are ignored by Git.

Do not install this image on a main machine yet. First boot it in QEMU and verify the login/session, taskbar, notifications, audio, networking, brightness, and Control Center. No successful ISO build or QEMU boot is claimed by this repository change.

## Known limitations

- The taskbar lists open windows using Wayfire's foreign-toplevel protocol. Glass blur is restrained, and selected windows can use adjustable opacity with Super + Alt + mouse wheel. Wayfire does not currently expose the `ext-workspace-v1` protocol used by Waybar's generic workspace module, so workspace navigation is provided by Wayfire shortcuts instead.
- The Control Center is an early functional prototype; theme editing, device details, process controls and maintenance actions need more implementation and testing.
- This branch is a live ISO desktop foundation, not yet a full installed-system installer or updater.
