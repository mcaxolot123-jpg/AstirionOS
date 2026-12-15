#!/usr/bin/env python3
"""Static checks for the AstirionOS desktop branch."""
from __future__ import annotations

import configparser
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "iso" / "profile"
AIROOTFS = PROFILE / "airootfs"
ERRORS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        ERRORS.append(message)


def package_lines(path: Path) -> list[str]:
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def main() -> int:
    python_files = [
        AIROOTFS / "usr/local/bin/astirion-control-center",
        AIROOTFS / "usr/local/bin/astirion-app-center",
        AIROOTFS / "usr/local/bin/astirion-installer",
        AIROOTFS / "usr/local/bin/astirion-actions-service",
    ]
    for path in python_files:
        try:
            source = path.read_text(encoding="utf-8")
            compile(source, str(path), "exec")
        except (OSError, SyntaxError) as error:
            ERRORS.append(f"Python syntax: {path.relative_to(ROOT)}: {error}")

    json_files = [
        AIROOTFS / "etc/skel/.config/waybar/config.jsonc",
        AIROOTFS / "etc/skel/.config/swaync/config.json",
    ]
    for path in json_files:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            ERRORS.append(f"JSON: {path.relative_to(ROOT)}: {error}")

    try:
        with (AIROOTFS / "etc/greetd/config.toml").open("rb") as handle:
            live_greetd = tomllib.load(handle)
        with (AIROOTFS / "etc/greetd/installed-config.toml").open("rb") as handle:
            installed_greetd = tomllib.load(handle)
        check("initial_session" in live_greetd, "Live greetd config must have initial_session.")
        check("initial_session" not in installed_greetd, "Installed greetd config must not auto-login.")
    except (OSError, tomllib.TOMLDecodeError) as error:
        ERRORS.append(f"Greetd TOML: {error}")

    wayfire_path = AIROOTFS / "etc/skel/.config/wayfire.ini"
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    try:
        parser.read(wayfire_path, encoding="utf-8")
        check(parser.has_section("core"), "Wayfire config is missing [core].")
        plugins = parser.get("core", "plugins", fallback="").split()
        for plugin in ("blur", "foreign-toplevel", "vswitch", "window-rules"):
            check(plugin in plugins, f"Wayfire is missing required plugin: {plugin}.")
        check(parser.has_section("autostart"), "Wayfire config is missing [autostart].")
    except (OSError, configparser.Error) as error:
        ERRORS.append(f"Wayfire INI: {error}")

    manifest_path = ROOT / "installer/desktop-packages.txt"
    x86_path = PROFILE / "packages.x86_64"
    try:
        manifest = package_lines(manifest_path)
        x86_packages = package_lines(x86_path)
        live_manifest = package_lines(AIROOTFS / "usr/share/astirion/desktop-packages.txt")
        check(manifest == live_manifest, "Live ISO protected package manifest differs from the installer manifest.")
        duplicates = sorted({name for name in manifest if manifest.count(name) > 1})
        duplicates.extend(sorted({name for name in x86_packages if x86_packages.count(name) > 1}))
        check(not duplicates, f"Duplicate package entries: {sorted(set(duplicates))}")
        valid_name = re.compile(r"^[A-Za-z0-9@+_.-]+$")
        invalid = sorted({name for name in manifest + x86_packages if not valid_name.fullmatch(name)})
        check(not invalid, f"Invalid package names: {invalid}")
        missing = sorted(set(manifest) - set(x86_packages))
        check(not missing, f"Desktop packages missing from x86_64 ISO profile: {missing}")
        check("qemu-guest-agent" in x86_packages, "QEMU Guest Agent is missing from the x86_64 ISO package list.")
    except OSError as error:
        ERRORS.append(f"Package manifests: {error}")

    required_files = [
        "etc/systemd/system/multi-user.target.wants/astirion-live-user.service",
        "usr/lib/systemd/system/astirion-live-user.service",
        "usr/local/bin/astirion-create-live-user",
        "usr/local/bin/astirion-session",
        "usr/local/bin/astirion-background",
        "usr/local/bin/astirion-apply-theme",
        "usr/local/bin/astirion-control-center",
        "usr/local/bin/astirion-app-center",
        "usr/local/bin/astirion-installer",
        "usr/local/bin/astirion-actions-service",
        "usr/local/bin/astirion-apply-theme",
        "usr/share/astirion/control-center.css",
        "usr/share/astirion/desktop-packages.txt",
        "usr/share/astirion/themes/graphite/waybar.css",
        "usr/share/astirion/themes/graphite/swaync.css",
        "usr/share/astirion/themes/carbon/waybar.css",
        "usr/share/astirion/themes/carbon/swaync.css",
        "usr/share/astirion/themes/contrast/waybar.css",
        "usr/share/astirion/themes/contrast/swaync.css",
        "usr/share/applications/astirion-control-center.desktop",
        "usr/share/applications/astirion-app-center.desktop",
        "usr/share/applications/astirion-installer.desktop",
        "usr/share/dbus-1/services/org.astirion.Actions1.service",
    ]
    for relative in required_files:
        check((AIROOTFS / relative).exists() or (AIROOTFS / relative).is_symlink(),
              f"Missing required desktop file: {relative}")

    live_user_helper = AIROOTFS / "usr/local/bin/astirion-create-live-user"
    try:
        helper_source = live_user_helper.read_text(encoding="utf-8")
        check(
            "/dev/virtio-ports/org.qemu.guest_agent.0" in helper_source,
            "Live user helper must detect the QEMU Guest Agent virtio port.",
        )
        check(
            "systemctl start qemu-guest-agent.service" in helper_source,
            "Live user helper must start QEMU Guest Agent only when the virtio port exists.",
        )
    except OSError as error:
        ERRORS.append(f"QEMU Guest Agent setup: {error}")

    qemu_test = ROOT / "iso/test-astirion-boot.py"
    try:
        qemu_source = qemu_test.read_text(encoding="utf-8")
        compile(qemu_source, str(qemu_test), "exec")
        check("def capture_screenshot(" in qemu_source, "QEMU smoke test must capture the live desktop.")
        check("astirion-desktop.png" in qemu_source, "QEMU smoke test must export a PNG desktop screenshot.")
        check('"-monitor", f"unix:{monitor_socket},server=on,wait=off"' in qemu_source,
              "QEMU smoke test must expose a monitor for framebuffer capture.")
    except (OSError, SyntaxError) as error:
        ERRORS.append(f"QEMU boot test Python: {error}")

    print(f"Checked {len(python_files) + 1} Python files, {len(json_files)} JSON files, Wayfire config and package manifests.")
    if ERRORS:
        for error in ERRORS:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("AstirionOS desktop static validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
