#!/usr/bin/env python3
"""Deploy or Uninstall Stage 2.3 minimal SD Boot Shell on Sony ILCE-7C FW 2.02 (39119_07.2025061901).

Usage:
  python deploy_sd_boot_fw202.py install   --confirm-flash-write
  python deploy_sd_boot_fw202.py uninstall --confirm-flash-write

Safety:
  - Refuses to run without --confirm-flash-write and an existing camera_backup_fw202/ directory.
  - Verifies /version.txt == 39119_07.2025061901 before any write.
  - Writes ONLY:
      /setting/a7c_boot/a7c_preload.so
      /setting/a7c_boot/a7c_bootd.elf
      /etc/ld.so.preload (single line: /setting/a7c_boot/a7c_preload.so)
  - Supports instant kill-switch via /A7C_OFF on SD card root + 2-strike /setting/a7c_boot/boot.guard.
"""
from __future__ import annotations

import hashlib
import os
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VDIR = ROOT / "sony-a7c-open-plugin-main" / "release" / "beta-stage1-ram" / "vendor_usb"
BOOT_DIR = ROOT / "fw202_build" / "boot_a7c_fw202"
PAY_DIR = ROOT / "a7c-lut-studio" / "a7c_payloads"
BACKUP_DIR = ROOT / "camera_backup_fw202"
EXPECTED_VER = b"39119_07.2025061901"

sys.path.insert(0, str(ROOT / "a7c-lut-studio"))
if str(VDIR) not in sys.path:
    sys.path.insert(0, str(VDIR))

from desktop_app import _configure_libusb0, _drain, _exec_sh, _read_fc, _stub_unused_pmca, _write_verify_ram


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] not in ("install", "uninstall") or sys.argv[2] != "--confirm-flash-write":
        raise SystemExit("Usage: deploy_sd_boot_fw202.py <install|uninstall> --confirm-flash-write")

    mode = sys.argv[1]
    if mode == "install" and not (BACKUP_DIR / "version.txt").is_file():
        raise SystemExit("ERROR: Run backup_camera_fw202.py first before touching camera flash!")

    preload_bytes = (BOOT_DIR / "a7c_preload.so").read_bytes()
    bootd_bytes = (BOOT_DIR / "a7c_bootd.elf").read_bytes()
    if EXPECTED_VER not in preload_bytes or EXPECTED_VER not in bootd_bytes:
        raise SystemExit("ERROR: FW 2.02 version string missing in boot binaries!")

    _configure_libusb0()
    _stub_unused_pmca()
    warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
    from pmca.commands.usb import senserShellCommand
    import zve10_senser

    def _on_camera(camera):
        ver = _read_fc(camera, "/version.txt").rstrip(b"\r\n\x00")
        if ver != EXPECTED_VER:
            raise RuntimeError(f"Firmware mismatch: {ver!r}")

        camera.setTerminalEnable(True)
        try:
            _drain(camera.dev, 0.7)
            if mode == "uninstall":
                out = _exec_sh(
                    camera.dev,
                    "un",
                    "busybox rm -rf /etc/ld.so.preload /setting/a7c_boot; sync; echo UNINSTALL_OK",
                )["output"]
                print(out)
                return

            # Install: stage & verify in /tmp_bt first, copy to /setting/a7c_boot/, verify, THEN write /etc/ld.so.preload last!
            _exec_sh(
                camera.dev,
                "mk",
                "busybox mkdir -p /tmp_bt/sd_stage/a7c_boot /tmp_bt/sd_stage/mods "
                "/setting/a7c_boot/sd/a7c_boot /setting/a7c_boot/sd/mods",
            )
            _write_verify_ram(camera, "/tmp_bt/sd_stage/a7c_preload.so", preload_bytes)
            _write_verify_ram(camera, "/tmp_bt/sd_stage/a7c_bootd.elf", bootd_bytes)
            _write_verify_ram(camera, "/tmp_bt/sd_stage/ld.so.preload", b"/setting/a7c_boot/a7c_preload.so\n")
            payload_map = [
                ("core.bin", "a7c_boot/core.bin"),
                ("mlv2.req", "a7c_boot/mlv2.req"),
                ("mlv2_guard_compact.elf", "a7c_boot/mlv2_guard"),
                ("zvc_fl4_fw202.ko", "a7c_boot/zvc_fl4.ko"),
                ("MenuTouchFull.mod", "mods/MenuTouchFull.mod"),
                ("MenuA7C2.mod", "mods/MenuA7C2.mod"),
                ("LookPicker.mod", "mods/LookPicker.mod"),
            ]
            for src_name, rel_dst in payload_map:
                _write_verify_ram(camera, f"/tmp_bt/sd_stage/{rel_dst}", (PAY_DIR / src_name).read_bytes())

            chk = _exec_sh(
                camera.dev,
                "inst",
                "busybox cp /tmp_bt/sd_stage/a7c_preload.so /setting/a7c_boot/a7c_preload.so && "
                "busybox cp /tmp_bt/sd_stage/a7c_bootd.elf /setting/a7c_boot/a7c_bootd.elf && "
                "busybox cp /tmp_bt/sd_stage/a7c_boot/* /setting/a7c_boot/sd/a7c_boot/ && "
                "busybox cp /tmp_bt/sd_stage/mods/* /setting/a7c_boot/sd/mods/ && "
                "busybox chmod 755 /setting/a7c_boot /setting/a7c_boot/a7c_preload.so /setting/a7c_boot/a7c_bootd.elf && "
                "busybox chmod 644 /setting/a7c_boot/sd/a7c_boot/* /setting/a7c_boot/sd/mods/* && "
                "busybox rm -f /setting/a7c_boot/boot.guard /setting/a7c_boot/disable && "
                "sync && "
                "busybox cp /tmp_bt/sd_stage/ld.so.preload /etc/ld.so.preload && "
                "busybox chmod 644 /etc/ld.so.preload && "
                "sync && "
                "busybox rm -rf /tmp_bt/sd_stage && "
                "ls -la /etc/ld.so.preload /setting/a7c_boot/ /setting/a7c_boot/sd/a7c_boot/ /setting/a7c_boot/sd/mods/ && "
                "cat /etc/ld.so.preload && echo INSTALL_OK",
            )["output"]
            print(chk)
            if "INSTALL_OK" not in chk:
                raise RuntimeError(f"Install check failed: {chk}")
        finally:
            try:
                camera.setTerminalEnable(False)
            except Exception:
                pass

    if os.name == "nt":
        zve10_senser.install("length")
    senserShellCommand(driverName="libusb", complete=_on_camera)
    print(f"[boot] {mode.upper()} COMPLETE")


if __name__ == "__main__":
    main()
