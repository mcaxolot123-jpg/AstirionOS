# AstirionOS live preview: initialize a Wayland desktop on tty1.
if [[ "$(tty 2>/dev/null)" == "/dev/tty1" && -z "${WAYLAND_DISPLAY:-}" && -z "${DISPLAY:-}" ]]; then
    export XDG_SESSION_TYPE=wayland
    export XDG_SESSION_DESKTOP=wayfire
    export XDG_CURRENT_DESKTOP=Wayfire
    exec wayfire
fi
