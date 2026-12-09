#!/usr/bin/env python3
"""Build complete Sony ILCE-7C FW 2.03 (39119_08.2026013101) plugin & boot suite into build_fw203/.

Verified FW 2.03 symbol comparison vs FW 2.02:
  - viewUnified2.so : 100% identical hooks & functions (delta = 0x0)
  - CautionConfig.so: 100% identical vtable & methods (delta = 0x0)
  - libInfraFsys.so : 100% identical (428,492 bytes, fnv4096 = 0x6ad1d18a)
  - libtestcmd.so   : 100% identical (10,128 bytes, RX cave @ 0x2800)
  - libObj.so .text : 100% identical hooks & functions (delta = 0x0)
  - libObj.so .bss  : pViewManager 0x148d354 -> 0x148d34c (-0x8), g_pEvtMgr 0x148d218 -> 0x148d210 (-0x8)
  - Boot Shell      : A7C_FW_VERSION updated to 39119_08.2026013101
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "fw202_src"
OUT = BASE / "build_fw203"
WORK = OUT / "_work"

TC_ENV = os.environ.get("ARM_GCC_BIN", "")
if TC_ENV and Path(TC_ENV).is_dir():
    BIN = Path(TC_ENV)
else:
    BIN = BASE / "toolchain" / "xpack-arm-none-eabi-gcc-15.2.1-1.1" / "bin"

PY = sys.executable
CC = str(BIN / "arm-none-eabi-gcc.exe")
LD = str(BIN / "arm-none-eabi-ld.exe")
STRIP = str(BIN / "arm-none-eabi-strip.exe")
READELF = str(BIN / "arm-none-eabi-readelf.exe")

ABI = ["-mcpu=cortex-a5", "-mfpu=vfpv3-d16", "-mfloat-abi=softfp"]
COMMON_THUMB = [
    "-mthumb", *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-nostdlib",
    "-nostartfiles", "-fno-stack-protector", "-fomit-frame-pointer",
    "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
    "-DA7C_FW_203=1",
]
COMMON_BOOT = [
    *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-fno-tree-loop-distribute-patterns",
    "-fno-stack-protector", "-nostdlib", "-Wall", "-Wextra", "-Werror",
    "-Wno-unused-parameter", "-DA7C_FW_203=1",
]


def run(cmd: list[str], cwd: Path | None = None) -> str:
    print("+", " ".join(str(x) for x in cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout.strip())
    if r.returncode != 0:
        if r.stderr:
            print(r.stderr.strip(), file=sys.stderr)
        raise SystemExit(r.returncode)
    return r.stdout


def check_no_bad_relocs(obj: Path) -> None:
    relocs = run([READELF, "-rW", str(obj)])
    for bad in ("R_ARM_ABS32", "R_ARM_GOT", "R_ARM_TARGET1", "R_ARM_PLT32", "R_ARM_JUMP_SLOT", "R_ARM_GLOB_DAT"):
        if bad in relocs:
            raise SystemExit(f"{obj.name} has forbidden relocation {bad}")


def build_mlv2() -> None:
    d = SRC / "mlv2"
    out = WORK / "mlv2"
    out.mkdir(parents=True, exist_ok=True)

    reloc_ld = out / "shim-reloc.ld"
    shim_ld_txt = (d / "shim.ld").read_text(encoding="utf-8")
    reloc_ld.write_text(
        shim_ld_txt.replace("0x05662800", "0x05663800").replace("0x05663000", "0x05664000"),
        encoding="utf-8",
    )

    tdefs = ["-DMLV2_TARGET_A7C=1"]
    run([CC, *COMMON_THUMB, *tdefs, "-fno-pic", "-Wl,--build-id=none", "-T", str(d / "shim.ld"),
         str(d / "shim.c"), str(d / "mlv2_trampoline.S"), "-o", str(out / "shim.elf")])
    run([CC, *COMMON_THUMB, *tdefs, "-fno-pic", "-Wl,--build-id=none", "-T", str(reloc_ld),
         "-DMLV2_SHIM_ADDR=0x05663800u", "-DMLV2_VIEW_BASE=0x155f6000u",
         str(d / "shim.c"), str(d / "mlv2_trampoline.S"), "-o", str(out / "shim-reloc.elf")])

    run([CC, *COMMON_THUMB, *tdefs, "-fpie", "-fvisibility=hidden", "-c", str(d / "core.c"), "-o", str(out / "core.o")])
    check_no_bad_relocs(out / "core.o")
    libgcc = run([CC, "-mthumb", *ABI, "-print-libgcc-file-name"]).strip()
    run([LD, "--build-id=none", "-T", str(d / "core.ld"), str(out / "core.o"), "-o", str(out / "core.elf"), libgcc])
    run([PY, str(d / "package.py"), str(out), "--target", "a7c"])

    shutil.copy2(out / "core.bin", OUT / "core.bin")
    shutil.copy2(out / "mlv2.req", OUT / "mlv2.req")


def build_look_picker() -> None:
    d = SRC / "mods" / "look_picker"
    out = WORK / "look_picker"
    out.mkdir(parents=True, exist_ok=True)

    flags = [*COMMON_THUMB, "-fpie", "-fvisibility=hidden"]
    run([CC, *flags, "-c", str(d / "look_picker.c"), "-o", str(out / "lp.o")])
    run([CC, *flags, "-c", str(d / "look_picker_trampoline.S"), "-o", str(out / "lp_tramp.o")])
    check_no_bad_relocs(out / "lp.o")
    check_no_bad_relocs(out / "lp_tramp.o")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "lp.o"), str(out / "lp_tramp.o"), "-o", str(out / "lp.elf")])
    run([
        PY, str(SRC / "mlv2" / "pack_smod.py"),
        "--elf", str(out / "lp.elf"),
        "--name", "Look Picker",
        "--on", "lp_life",
        "--action",
        "--bss", "49152",
        "--data-symbol", "zvc_look_packets",
        "--hook", "0x065a1894:2de9f04184b0044602af0846:lp_event_push_trampoline",
        "--reloc-layout", str(d / "reference_layout_ilce7c.txt"),
        "--out", str(OUT / "LookPicker.mod"),
    ])


def build_menu_touch_full() -> None:
    d = SRC / "mods" / "menu_touch_full"
    out = WORK / "menu_touch_full"
    out.mkdir(parents=True, exist_ok=True)

    flags = [*COMMON_THUMB, "-fpie", "-fvisibility=hidden"]
    run([CC, *flags, "-DTARGET_ILCE7C=1", "-DMT_SMOD_V2", "-DMT_MAX_TABS=7u",
         "-c", str(d / "menu_touch_full.c"), "-o", str(out / "mtf.o")])
    run([CC, *flags, "-DTARGET_ILCE7C=1",
         "-c", str(d / "menu_touch_full_trampoline.S"), "-o", str(out / "mtf_tramp.o")])
    check_no_bad_relocs(out / "mtf.o")
    check_no_bad_relocs(out / "mtf_tramp.o")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "mtf.o"), str(out / "mtf_tramp.o"), "-o", str(out / "mtf.elf")])
    run([
        PY, str(SRC / "mlv2" / "pack_smod.py"),
        "--elf", str(out / "mtf.elf"),
        "--name", "Menu Touch Full",
        "--on", "mt_life",
        "--off", "mt_life",
        "--bss", "640",
        "--hook", "0x06318040:2de9f04788b04ff014080122:mt_full_release",
        "--hook", "0x0631814c:2de9f04788b04ff014090122:mt_full_press",
        "--reloc-layout", str(d / "reference_layout_ilce7c.txt"),
        "--no-reloc", "0x15010042",
        "--no-reloc", "0x15010052",
        "--no-reloc", "0x15010062",
        "--no-reloc", "0x15010072",
        "--no-reloc", "0x15010082",
        "--no-reloc", "0x15010092",
        "--no-reloc", "0x150100a2",
        "--no-reloc", "0x150100f2",
        "--no-reloc", "0x17a2a545",
        "--out", str(OUT / "MenuTouchFull.mod"),
    ])


def build_menu_a7c2() -> None:
    d = SRC / "mods" / "menu_a7c2"
    out = WORK / "menu_a7c2"
    out.mkdir(parents=True, exist_ok=True)

    flags = [*COMMON_THUMB, "-fpie", "-fvisibility=hidden"]
    run([CC, *flags, "-c", str(d / "menu_a7c2.c"), "-o", str(out / "menu_a7c2.o")])
    run([CC, *flags, "-c", str(d / "menu_a7c2_trampoline.S"), "-o", str(out / "menu_a7c2_tramp.o")])
    check_no_bad_relocs(out / "menu_a7c2.o")
    check_no_bad_relocs(out / "menu_a7c2_tramp.o")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "menu_a7c2.o"), str(out / "menu_a7c2_tramp.o"), "-o", str(out / "menu_a7c2.elf")])
    run([
        PY, str(SRC / "mlv2" / "pack_smod.py"),
        "--elf", str(out / "menu_a7c2.elf"),
        "--name", "A7C II Menu",
        "--on", "a7c2_life",
        "--off", "a7c2_life",
        "--bss", "81920",
        "--hook", "0x0659ffd6:90b583b000af04467960:a7c2_evq_push_trampoline",
        "--reloc-layout", str(SRC / "mods" / "menu_touch_full" / "reference_layout_ilce7c.txt"),
        "--data-symbol", "RAIL_TO_TAB",
        "--no-reloc", "0x15010041",
        "--no-reloc", "0x15010042",
        "--no-reloc", "0x15010051",
        "--no-reloc", "0x15010052",
        "--no-reloc", "0x15010061",
        "--no-reloc", "0x15010062",
        "--no-reloc", "0x15010071",
        "--no-reloc", "0x15010072",
        "--no-reloc", "0x15010081",
        "--no-reloc", "0x15010082",
        "--no-reloc", "0x15010092",
        "--no-reloc", "0x150100a2",
        "--no-reloc", "0x150100f1",
        "--no-reloc", "0x150100f2",
        "--out", str(OUT / "MenuA7C2.mod"),
    ])


def build_boot_shell() -> None:
    d = SRC / "boot"
    preload_so = OUT / "a7c_preload.so"
    bootd_elf = OUT / "a7c_bootd.elf"

    run([
        CC, *COMMON_BOOT, "-fPIC", "-shared",
        "-Wl,-soname,a7c_preload.so,-Bsymbolic,-z,defs,-z,noexecstack,--build-id=none,-z,max-page-size=4096,--hash-style=both",
        str(d / "a7c_preload.c"), "-o", str(preload_so),
    ])
    run([STRIP, "-s", str(preload_so)])

    run([
        CC, *COMMON_BOOT,
        "-Wl,-e,_start,-z,defs,-z,noexecstack,--build-id=none,-z,max-page-size=4096",
        str(d / "a7c_bootd.c"), "-lgcc", "-o", str(bootd_elf),
    ])
    run([STRIP, "-s", str(bootd_elf)])

    for f in (preload_so, bootd_elf):
        if "NEEDED" in run([READELF, "-d", str(f)]):
            raise SystemExit(f"ERROR: Unexpected DT_NEEDED in {f.name}")
        if "RWE" in run([READELF, "-lW", str(f)]):
            raise SystemExit(f"ERROR: Forbidden RWX segment in {f.name}")
        if b"39119_08.2026013101" not in f.read_bytes():
            raise SystemExit(f"ERROR: FW 2.03 version string missing in {f.name}")


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    build_mlv2()
    build_look_picker()
    build_menu_touch_full()
    build_menu_a7c2()
    build_boot_shell()
    shutil.rmtree(WORK, ignore_errors=True)

    print("\n=== FW 2.03 BUILD COMPLETE ===")
    for p in sorted(OUT.iterdir()):
        if p.is_file():
            h = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
            print(f"  {p.name:<26} {p.stat().st_size:>8} bytes  sha256={h}...")


if __name__ == "__main__":
    main()
