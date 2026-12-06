#!/usr/bin/env python3
"""Prepare SD card layout for Sony ILCE-7C FW 2.02 Stage 2.3 SD Boot Shell.
Copies verified FW 2.02 payloads to:
  <SD>:/a7c_boot/core.bin
  <SD>:/a7c_boot/mlv2.req
  <SD>:/a7c_boot/mlv2_guard
  <SD>:/a7c_boot/zvc_fl4.ko
  <SD>:/mods/MenuTouchFull.mod
  <SD>:/mods/MenuA7C2.mod
  <SD>:/mods/LookPicker.mod

Usage:
  python prepare_sd_card_fw202.py E:\\
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAY = ROOT / "a7c-lut-studio" / "a7c_payloads"


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: prepare_sd_card_fw202.py <SD_ROOT_PATH>")
    sd = Path(sys.argv[1])
    if not sd.exists():
        raise SystemExit(f"SD path not found: {sd}")

    boot_dir = sd / "a7c_boot"
    mods_dir = sd / "mods"
    boot_dir.mkdir(parents=True, exist_ok=True)
    mods_dir.mkdir(parents=True, exist_ok=True)

    copies = [
        (PAY / "core.bin", boot_dir / "core.bin"),
        (PAY / "mlv2.req", boot_dir / "mlv2.req"),
        (PAY / "mlv2_guard_compact.elf", boot_dir / "mlv2_guard"),
        (PAY / "zvc_fl4_fw202.ko", boot_dir / "zvc_fl4.ko"),
        (PAY / "MenuTouchFull.mod", mods_dir / "MenuTouchFull.mod"),
        (PAY / "MenuA7C2.mod", mods_dir / "MenuA7C2.mod"),
        (PAY / "LookPicker.mod", mods_dir / "LookPicker.mod"),
    ]
    for src, dst in copies:
        if not src.is_file():
            raise SystemExit(f"Missing payload: {src}")
        shutil.copy2(src, dst)
        print(f"[SD] copied {src.name} -> {dst} ({dst.stat().st_size} bytes)")
    print("[SD] DONE! (Tip: create an empty file A7C_OFF in SD root anytime to disable all mods.)")


if __name__ == "__main__":
    main()
