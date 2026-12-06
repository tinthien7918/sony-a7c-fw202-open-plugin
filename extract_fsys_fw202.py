#!/usr/bin/env python3
"""Read-only extraction of /usr/lib/libInfraFsys.so from Sony ILCE-7C FW 2.02."""
import os, sys, warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "a7c-lut-studio"))
sys.path.insert(0, str(ROOT / "sony-a7c-open-plugin-main" / "release" / "beta-stage1-ram" / "vendor_usb"))
from desktop_app import _configure_libusb0, _read_fc, _stub_unused_pmca

_configure_libusb0()
_stub_unused_pmca()
warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
from pmca.commands.usb import senserShellCommand
import zve10_senser


def cb(cam):
    data = _read_fc(cam, "/usr/lib/libInfraFsys.so")
    out = ROOT / "fw202_bins" / "libInfraFsys.so"
    out.write_bytes(data)
    # Compute FNV-1a 32-bit of first 4096 bytes (exact match to zsd_fnv32)
    h = 0x811c9dc5
    for b in data[:4096]:
        h = ((h ^ b) * 0x01000193) & 0xffffffff
    print(f"[OK] Saved {out}: len={len(data)}, fnv4096=0x{h:08x}")


if os.name == "nt":
    zve10_senser.install("length")
senserShellCommand(driverName="libusb", complete=cb)
