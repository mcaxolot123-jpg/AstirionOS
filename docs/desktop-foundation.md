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
| Super + Q | Close focused window |
| Print | Screenshot to clipboard |

## Current scope

The first graphical desktop foundation is in place. The Control Center prototype includes initial controls for Wi-Fi, audio, brightness, Bluetooth, display information, power profiles, resource status and quick-launch tools.

The live-session integration is configured through greetd and an ArchISO pacman hook that creates the temporary user. The ISO still needs to be built and tested in QEMU before this branch can be called boot-validated. The installer profile and persistent installed-system setup remain future stages.
