#!/usr/bin/env python3
"""Read-only camera flash & config backup for Sony ILCE-7C FW 2.02 BEFORE installing SD Boot Shell.
Zero writes to camera flash. Saves /version.txt, /etc/ld.so.preload (if present), /setting listing,
and /proc/mtd + /proc/mounts into camera_backup_fw202/.
"""
from __future__ import annotations

import os
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VDIR = ROOT / "sony-a7c-open-plugin-main" / "release" / "beta-stage1-ram" / "vendor_usb"
BACKUP_DIR = ROOT / "camera_backup_fw202"

if str(VDIR) not in sys.path:
    sys.path.insert(0, str(VDIR))
if str(ROOT / "a7c-lut-studio") not in sys.path:
    sys.path.insert(0, str(ROOT / "a7c-lut-studio"))

from desktop_app import _configure_libusb0, _drain, _exec_sh, _read_fc, _stub_unused_pmca


def main() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    _configure_libusb0()
    _stub_unused_pmca()
    warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
    from pmca.commands.usb import senserShellCommand
    import zve10_senser

    def _on_camera(camera):
        ver = _read_fc(camera, "/version.txt")
        (BACKUP_DIR / "version.txt").write_bytes(ver)
        print("[backup] /version.txt:", ver.decode("ascii", "replace").strip())

        camera.setTerminalEnable(True)
        try:
            _drain(camera.dev, 0.7)
            for fname, cmd in [
                ("mounts.txt", "cat /proc/mounts"),
                ("mtd.txt", "cat /proc/mtd 2>&1 || true"),
                ("uname.txt", "uname -a"),
                ("etc_ld_so_preload.txt", "ls -la /etc/ld.so.preload 2>&1; cat /etc/ld.so.preload 2>&1 || true"),
                ("setting_ls.txt", "ls -la /setting /setting/a7c_boot 2>&1 || true"),
                ("df.txt", "df -h 2>&1 || df"),
            ]:
                out = _exec_sh(camera.dev, fname[:6], cmd)["output"]
                (BACKUP_DIR / fname).write_text(out, encoding="utf-8")
                print(f"[backup] saved {fname} ({len(out)} bytes)")
        finally:
            try:
                camera.setTerminalEnable(False)
            except Exception:
                pass

    if os.name == "nt":
        zve10_senser.install("length")
    senserShellCommand(driverName="libusb", complete=_on_camera)
    print(f"[backup] DONE -> {BACKUP_DIR}")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "a7c-lut-studio"))
    main()
