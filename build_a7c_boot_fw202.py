#!/usr/bin/env python3
"""Build Stage 2.3 minimal persistent SD Boot Shell (a7c_preload.so + a7c_bootd.elf)
for Sony ILCE-7C FW 2.02 (39119_07.2025061901) on Windows using xpack arm-none-eabi-gcc.
"""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "fw202_src" / "boot"
OUT = ROOT / "fw202_build" / "boot_a7c_fw202"
TC = ROOT / "toolchain" / "xpack-arm-none-eabi-gcc-15.2.1-1.1" / "bin"

CC = str(TC / "arm-none-eabi-gcc.exe")
STRIP = str(TC / "arm-none-eabi-strip.exe")
READELF = str(TC / "arm-none-eabi-readelf.exe")
OBJDUMP = str(TC / "arm-none-eabi-objdump.exe")

COMMON = [
    "-mcpu=cortex-a5",
    "-mfpu=vfpv3-d16",
    "-mfloat-abi=softfp",
    "-Os",
    "-ffreestanding",
    "-fno-builtin",
    "-fno-tree-loop-distribute-patterns",
    "-fno-stack-protector",
    "-nostdlib",
    "-Wall",
    "-Wextra",
    "-Werror",
    "-Wno-unused-parameter",
]


def run(cmd: list[str]) -> str:
    print("+", " ".join(cmd), flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(f"Command failed ({res.returncode}): {cmd[0]}")
    return res.stdout


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    preload_so = OUT / "a7c_preload.so"
    bootd_elf = OUT / "a7c_bootd.elf"

    # 1. /etc/ld.so.preload minimal shared hook (ARM mode, zero libc, zero RWX)
    run([
        CC, *COMMON, "-fPIC", "-shared",
        "-Wl,-soname,a7c_preload.so,-Bsymbolic,-z,defs,-z,noexecstack,--build-id=none,-z,max-page-size=4096,--hash-style=both",
        str(SRC / "a7c_preload.c"), "-o", str(preload_so),
    ])
    run([STRIP, "-s", str(preload_so)])

    # 2. Static freestanding SD boot daemon (a7c_bootd.elf)
    run([
        CC, *COMMON,
        "-Wl,-e,_start,-z,defs,-z,noexecstack,--build-id=none,-z,max-page-size=4096",
        str(SRC / "a7c_bootd.c"), "-lgcc", "-o", str(bootd_elf),
    ])
    run([STRIP, "-s", str(bootd_elf)])

    # Verify zero DT_NEEDED and zero RWE (RWX) segments
    for f in (preload_so, bootd_elf):
        dyn = run([READELF, "-d", str(f)])
        if "NEEDED" in dyn:
            raise SystemExit(f"ERROR: Unexpected DT_NEEDED in {f.name}")
        ph = run([READELF, "-lW", str(f)])
        if "RWE" in ph:
            raise SystemExit(f"ERROR: Forbidden RWX segment in {f.name}")
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        print(f"[OK] {f.name}: {f.stat().st_size} bytes, sha256={h}")

    # Verify FW 2.02 version string embedded in both binaries
    for f in (preload_so, bootd_elf):
        if b"39119_07.2025061901" not in f.read_bytes():
            raise SystemExit(f"ERROR: FW 2.02 version string missing in {f.name}")
    print("[OK] FW 2.02 version string 39119_07.2025061901 verified in both binaries!")


if __name__ == "__main__":
    main()
