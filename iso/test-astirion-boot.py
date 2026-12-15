#!/usr/bin/env python3
"""QEMU live-boot smoke test with a desktop screenshot for AstirionOS.

The QEMU Guest Agent inspects the guest and the HMP monitor captures the
framebuffer. No virtual hard disk is attached, so host storage is untouched.
"""
from __future__ import annotations

import argparse
import binascii
import base64
import json
import os
import socket
import subprocess
import sys
import tempfile
import struct
import zlib
import time
from pathlib import Path


def request(sock: socket.socket, reader, command: str, arguments: dict | None = None) -> dict:
    payload = {"execute": command}
    if arguments is not None:
        payload["arguments"] = arguments
    sock.sendall(json.dumps(payload).encode("utf-8") + b"\n")
    while True:
        line = reader.readline()
        if not line:
            raise RuntimeError(f"QEMU Guest Agent disconnected during {command}")
        response = json.loads(line)
        if "return" in response or "error" in response:
            if "error" in response:
                raise RuntimeError(f"QGA {command} failed: {response['error']}")
            return response["return"]


def guest_exec(sock: socket.socket, reader, command: str, timeout: int = 120) -> tuple[int, str, str]:
    result = request(
        sock,
        reader,
        "guest-exec",
        {
            "path": "/usr/bin/bash",
            "arg": ["-lc", command],
            "capture-output": True,
        },
    )
    pid = result["pid"]
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        status = request(sock, reader, "guest-exec-status", {"pid": pid})
        if status.get("exited"):
            stdout = base64.b64decode(status.get("out-data", "")).decode("utf-8", "replace")
            stderr = base64.b64decode(status.get("err-data", "")).decode("utf-8", "replace")
            return int(status.get("exitcode", 1)), stdout, stderr
        time.sleep(1)

    raise TimeoutError(f"Guest command timed out: {command}")


def wait_for_agent(sock_path: Path, process: subprocess.Popen, log_path: Path, timeout: int = 240):
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            details = log_path.read_text(encoding="utf-8", errors="replace")[-8000:]
            raise RuntimeError(f"QEMU exited with code {process.returncode}.\n{details}")
        if sock_path.exists():
            try:
                connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                connection.settimeout(10)
                connection.connect(str(sock_path))
                reader = connection.makefile("rb")
                request(connection, reader, "guest-ping")
                return connection, reader
            except (OSError, RuntimeError, json.JSONDecodeError) as error:
                last_error = error
                try:
                    connection.close()
                except Exception:
                    pass
        time.sleep(2)
    details = log_path.read_text(encoding="utf-8", errors="replace")[-8000:]
    raise TimeoutError(f"Guest Agent did not become ready: {last_error}\n{details}")


def ppm_to_png(source: Path, destination: Path) -> None:
    """Convert the P6 PPM framebuffer dump to PNG using only the standard library."""
    data = source.read_bytes()
    cursor = 0
    tokens: list[bytes] = []

    while len(tokens) < 4:
        while cursor < len(data):
            if data[cursor] in b" \\t\\r\\n":
                cursor += 1
            elif data[cursor:cursor + 1] == b"#":
                newline = data.find(b"\\n", cursor)
                if newline < 0:
                    raise RuntimeError("Invalid PPM comment")
                cursor = newline + 1
            else:
                break
        start = cursor
        while cursor < len(data) and data[cursor] not in b" \\t\\r\\n":
            cursor += 1
        if start == cursor:
            raise RuntimeError("Incomplete PPM header")
        tokens.append(data[start:cursor])

    magic, width_token, height_token, maximum_token = tokens
    if magic != b"P6" or maximum_token != b"255":
        raise RuntimeError("QEMU screendump did not produce an 8-bit P6 PPM image")

    width = int(width_token)
    height = int(height_token)
    if data[cursor:cursor + 2] == b"\\r\\n":
        cursor += 2
    elif cursor < len(data) and data[cursor] in b" \\t\\r\\n":
        cursor += 1

    pixels = data[cursor:]
    expected = width * height * 3
    if width <= 0 or height <= 0 or len(pixels) != expected:
        raise RuntimeError(
            f"Invalid PPM pixel data: expected {expected} bytes, got {len(pixels)}"
        )

    def png_chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF)

    scanlines = b"".join(
        b"\\x00" + pixels[row * width * 3:(row + 1) * width * 3]
        for row in range(height)
    )
    png = (
        b"\\x89PNG\\r\\n\\x1a\\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(scanlines, level=6))
        + png_chunk(b"IEND", b"")
    )
    destination.write_bytes(png)


def capture_screenshot(
    monitor_path: Path,
    ppm_path: Path,
    screenshot_path: Path,
    timeout: int = 30,
) -> None:
    """Ask QEMU's human monitor to save the current virtual display."""
    connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    connection.settimeout(1)
    deadline = time.monotonic() + timeout

    while True:
        try:
            connection.connect(str(monitor_path))
            break
        except OSError:
            if time.monotonic() >= deadline:
                connection.close()
                raise TimeoutError("QEMU monitor did not become available")
            time.sleep(0.25)

    def read_prompt() -> bytes:
        data = bytearray()
        prompt_deadline = time.monotonic() + 10
        while b"(qemu)" not in data:
            if time.monotonic() >= prompt_deadline:
                raise TimeoutError("Timed out waiting for the QEMU monitor prompt")
            try:
                chunk = connection.recv(4096)
            except socket.timeout:
                continue
            if not chunk:
                raise RuntimeError("QEMU monitor disconnected")
            data.extend(chunk)
        return bytes(data)

    try:
        read_prompt()
        connection.sendall(f"screendump {ppm_path}\\n".encode("utf-8"))
        response = read_prompt()
        if b"error" in response.lower() or b"unknown command" in response.lower():
            raise RuntimeError(f"QEMU screendump failed: {response.decode('utf-8', 'replace')}")
    finally:
        connection.close()

    if not ppm_path.is_file() or ppm_path.stat().st_size == 0:
        raise RuntimeError("QEMU did not create the framebuffer dump")
    ppm_to_png(ppm_path, screenshot_path)
    if not screenshot_path.is_file() or screenshot_path.stat().st_size == 0:
        raise RuntimeError("PNG desktop screenshot was not created")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("iso", type=Path)
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--output-dir", type=Path, default=Path("out/qemu-smoke"))
    args = parser.parse_args()

    iso = args.iso.resolve()
    if not iso.is_file():
        print(f"ISO not found: {iso}", file=sys.stderr)
        return 2

    qemu = "qemu-system-x86_64"
    if not shutil_which(qemu):
        print("qemu-system-x86_64 is not installed.", file=sys.stderr)
        return 2

    args.output_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.output_dir / "boot-report.txt"
    qemu_log = args.output_dir / "qemu.log"
    screenshot_path = (args.output_dir / "astirion-desktop.png").resolve()
    ppm_path = (args.output_dir / "astirion-desktop.ppm").resolve()

    with tempfile.TemporaryDirectory(prefix="astirion-qemu-") as temporary:
        temp = Path(temporary)
        agent_socket = temp / "qga.sock"
        monitor_socket = temp / "monitor.sock"
        use_kvm = Path("/dev/kvm").exists() and os.access("/dev/kvm", os.R_OK | os.W_OK)
        acceleration = "kvm" if use_kvm else "tcg,thread=multi"
        cpu = "host" if use_kvm else "max"

        command = [
            qemu,
            "-name", "AstirionOS-QEMU-Smoke",
            "-machine", "pc",
            "-accel", acceleration,
            "-cpu", cpu,
            "-m", "3072",
            "-smp", "2",
            "-device", "virtio-vga",
            "-display", "none",
            "-drive", f"file={iso},media=cdrom,readonly=on",
            "-boot", "order=d",
            "-netdev", "user,id=astirion-net",
            "-device", "virtio-net-pci,netdev=astirion-net",
            "-device", "virtio-serial-pci",
            "-chardev", f"socket,path={agent_socket},server=on,wait=off,id=qga0",
            "-device", "virtserialport,chardev=qga0,name=org.qemu.guest_agent.0",
            "-monitor", f"unix:{monitor_socket},server=on,wait=off",
            "-serial", f"file:{qemu_log}",
            "-no-reboot",
        ]

        print("Starting diskless AstirionOS VM.")
        print(f"Acceleration: {acceleration}")
        print("No virtual hard disk or host block device is attached.")

        with qemu_log.open("w", encoding="utf-8") as log:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)

        connection = None
        try:
            connection, reader = wait_for_agent(
                agent_socket, process, qemu_log, timeout=args.timeout
            )
            print("QEMU Guest Agent connected.")

            command = r"""
set -eu
echo '== system services =='
for service in astirion-live-user.service greetd.service NetworkManager.service qemu-guest-agent.service; do
    state="$(systemctl is-active "$service" 2>/dev/null || true)"
    printf '%s: %s\n' "$service" "$state"
    [ "$state" = active ] || exit 20
done

echo '== live user =='
uid="$(id -u astirion)"
printf 'astirion uid: %s\n' "$uid"
[ "$uid" = 1000 ]

echo '== desktop processes =='
for process in wayfire waybar swaync; do
    for attempt in $(seq 1 60); do
        if pgrep -x "$process" >/dev/null 2>&1; then
            break
        fi
        sleep 2
    done
    pgrep -a -x "$process"
done

echo '== user audio processes =='
for process in pipewire wireplumber pipewire-pulse; do
    pgrep -u astirion -a -x "$process"
done

echo '== Wayland socket =='
find /run/user/1000 -maxdepth 1 -type s -name 'wayland-*' -print -quit | grep -q .

echo '== Astirion desktop files =='
for file in \
  /usr/local/bin/astirion-control-center \
  /usr/local/bin/astirion-app-center \
  /usr/local/bin/astirion-installer \
  /usr/local/bin/astirion-actions-service \
  /usr/share/astirion/desktop-packages.txt \
  /usr/share/astirion/themes/graphite/waybar.css; do
    test -r "$file"
    echo "$file: present"
done
"""
            exit_code, stdout, stderr = guest_exec(connection, reader, command, timeout=180)
            capture_screenshot(monitor_socket, ppm_path, screenshot_path)
            print(f"Desktop screenshot: {screenshot_path}")
            report = (
                "AstirionOS QEMU live boot smoke test\n"
                f"ISO: {iso.name}\n"
                f"Acceleration: {acceleration}\n"
                f"Exit code: {exit_code}\n\n"
                f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}\n"
            )
            report_path.write_text(report, encoding="utf-8")
            print(report)
            if exit_code != 0:
                return exit_code
            print("AstirionOS live boot smoke test passed.")
            return 0
        except Exception as error:
            report_path.write_text(
                f"AstirionOS QEMU live boot smoke test failed:\n{error}\n",
                encoding="utf-8",
            )
            print(f"QEMU smoke test failed: {error}", file=sys.stderr)
            return 1
        finally:
            if connection is not None:
                try:
                    connection.close()
                except OSError:
                    pass
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def shutil_which(command: str) -> str | None:
    from shutil import which
    return which(command)


if __name__ == "__main__":
    raise SystemExit(main())
