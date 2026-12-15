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

The user configuration is placed under `/etc/skel/.config` so it becomes the default for newly created users.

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

This is the desktop foundation, not a finished operating system image. The next stages are the custom Control Center, live-session integration, installer profile, and QEMU validation.
