#!/usr/bin/env python3
"""Build mlv2 (core.bin + mlv2.req) and LookPicker.mod (English UI) for Sony ILCE-7C FW 2.02 on Windows."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "fw202_src"
OUT = BASE / "fw202_build"
BIN = BASE / "toolchain" / "xpack-arm-none-eabi-gcc-15.2.1-1.1" / "bin"
PY = sys.executable

CC = str(BIN / "arm-none-eabi-gcc.exe")
LD = str(BIN / "arm-none-eabi-ld.exe")
READELF = str(BIN / "arm-none-eabi-readelf.exe")
OBJDUMP = str(BIN / "arm-none-eabi-objdump.exe")

ABI = ["-mcpu=cortex-a5", "-mfpu=vfpv3-d16", "-mfloat-abi=softfp"]
COMMON = [
    "-mthumb", *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-nostdlib",
    "-nostartfiles", "-fno-stack-protector", "-fomit-frame-pointer",
    "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
]

CN_TO_EN = {
    '"关闭 (原厂)"': '"Off (Stock)"',
    '"经典正片 CC"': '"Classic Chrome"',
    '"经典负片 NC"': '"Classic Neg"',
    '"怀旧负片 NN"': '"Nostalgic Neg"',
    '"柔和 Astia"': '"Astia Soft"',
    '"鲜艳 Velvia"': '"Velvia Vivid"',
    '"高反差人像 Hi"': '"PRO Neg. Hi"',
    '"标准人像 Std"': '"PRO Neg. Std"',
    '"标准 Provia"': '"Provia Std"',
    '"理光正片"': '"Ricoh Pos"',
    '"理光负片"': '"Ricoh Neg"',
    '"原片 | A/B 对比"': '"Stock | A/B"',
    '"原厂 | 关闭"': '"Stock | Off"',
    '"SD /ZVC/ 导入"': '"SD /ZVC/ Import"',
    '"SD 滤镜包"': '"SD LUT Pack"',
    '"创意滤镜"': '"Film Looks"',
    '"00  内置 18款默认包"': '"00  Built-in 18 Looks"',
    '"SD /ZVC/ 共 "': '"SD /ZVC/: "',
    '" 包"': '" packs"',
    '"无包 "': '"No packs "',
    '"切换次数已满"': '"Swap limit hit"',
    '"恢复默认失败"': '"Restore failed"',
    '"已恢复默认 18 款"': '"Restored 18 looks"',
    '"内存不足"': '"Out of memory"',
    '"SD 读取失败"': '"SD read failed"',
    '"校验失败: CRC"': '"CRC mismatch"',
    '"包格式无效"': '"Invalid pack"',
    '"内核加载失败"': '"Kernel load err"',
    '"已导入 "': '"Imported "',
    '" 款滤镜"': '" looks"',
    '"对比度"': '"Contrast"',
    '"高光"': '"Highlight"',
    '"阴影"': '"Shadow"',
    '"褪色"': '"Fade"',
    '"饱和度"': '"Saturation"',
    '"强度"': '"Strength"',
    '"滤镜"': '"Looks"',
    '"微调"': '"Tune"',
    '"导入"': '"Import"',
    '"分组"': '"Group"',
    '"重置"': '"Reset"',
    '"刷新"': '"Scan"',
    '"载入"': '"Load"',
    '"对比中"': '"A/B On"',
    '"原片"': '"Orig"',
    '"完成"': '"Done"',
    '"原厂"': '"Stock"',
    '"关闭"': '"Off"',
}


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


def translate_look_picker() -> None:
    lp_c = SRC / "mods" / "look_picker" / "look_picker.c"
    txt = lp_c.read_text(encoding="utf-8")
    for cn, en in CN_TO_EN.items():
        txt = txt.replace(cn, en)
    lp_c.write_text(txt, encoding="utf-8")
    print("[build] Translated LookPicker UI strings to English.", flush=True)


def build_mlv2() -> None:
    d = SRC / "mlv2"
    out = OUT / "mlv2"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)

    reloc_ld = out / "shim-reloc.ld"
    shim_ld_txt = (d / "shim.ld").read_text(encoding="utf-8")
    reloc_ld.write_text(
        shim_ld_txt.replace("0x05662800", "0x05663800").replace("0x05663000", "0x05664000"),
        encoding="utf-8",
    )

    tdefs = ["-DMLV2_TARGET_A7C=1"]
    run([CC, *COMMON, *tdefs, "-fno-pic", "-Wl,--build-id=none", "-T", str(d / "shim.ld"),
         str(d / "shim.c"), str(d / "mlv2_trampoline.S"), "-o", str(out / "shim.elf")])
    run([CC, *COMMON, *tdefs, "-fno-pic", "-Wl,--build-id=none", "-T", str(reloc_ld),
         "-DMLV2_SHIM_ADDR=0x05663800u", "-DMLV2_VIEW_BASE=0x155f6000u",
         str(d / "shim.c"), str(d / "mlv2_trampoline.S"), "-o", str(out / "shim-reloc.elf")])

    run([CC, *COMMON, *tdefs, "-fpie", "-fvisibility=hidden", "-c", str(d / "core.c"), "-o", str(out / "core.o")])
    relocs = run([READELF, "-rW", str(out / "core.o")])
    for bad in ("R_ARM_ABS32", "R_ARM_GOT", "R_ARM_TARGET1", "R_ARM_PLT32", "R_ARM_JUMP_SLOT", "R_ARM_GLOB_DAT"):
        if bad in relocs:
            raise SystemExit(f"core.o has forbidden relocation {bad}")

    libgcc = run([CC, "-mthumb", *ABI, "-print-libgcc-file-name"]).strip()
    run([LD, "--build-id=none", "-T", str(d / "core.ld"), str(out / "core.o"), "-o", str(out / "core.elf"), libgcc])
    run([PY, str(d / "package.py"), str(out), "--target", "a7c"])
    print("[build] mlv2 core.bin + mlv2.req built successfully!", flush=True)


def build_look_picker() -> None:
    d = SRC / "mods" / "look_picker"
    out = OUT / "look_picker"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)

    lp_common = [
        "-mthumb", *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-nostdlib",
        "-nostartfiles", "-fno-stack-protector", "-fomit-frame-pointer",
        "-Wall", "-Wextra", "-Werror", "-fpie", "-fvisibility=hidden",
    ]
    run([CC, *lp_common, "-c", str(d / "look_picker.c"), "-o", str(out / "lp.o")])
    run([CC, *lp_common, "-c", str(d / "look_picker_trampoline.S"), "-o", str(out / "lp_tramp.o")])

    for obj in (out / "lp.o", out / "lp_tramp.o"):
        relocs = run([READELF, "-rW", str(obj)])
        for bad in ("R_ARM_ABS32", "R_ARM_GOT", "R_ARM_TARGET1", "R_ARM_PLT32", "R_ARM_JUMP_SLOT", "R_ARM_GLOB_DAT"):
            if bad in relocs:
                raise SystemExit(f"{obj.name} has forbidden relocation {bad}")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "lp.o"), str(out / "lp_tramp.o"), "-o", str(out / "lp.elf")])

    # FW 2.02 EventManager::push = libObj ref base (0x05d00000) + 0x8a1894 = 0x065a1894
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
        "--out", str(out / "LookPicker.mod"),
    ])
    print("[build] LookPicker.mod (English UI, FW 2.02) built successfully!", flush=True)


def build_menu_touch_full() -> None:
    d = SRC / "mods" / "menu_touch_full"
    out = OUT / "menu_touch_full"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)

    mtf_common = [
        "-mthumb", *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-nostdlib",
        "-nostartfiles", "-fno-stack-protector", "-fomit-frame-pointer",
        "-Wall", "-Wextra", "-Werror", "-fpie", "-fvisibility=hidden",
    ]
    run([CC, *mtf_common, "-DTARGET_ILCE7C=1", "-DMT_SMOD_V2", "-DMT_MAX_TABS=7u",
         "-c", str(d / "menu_touch_full.c"), "-o", str(out / "mtf.o")])
    run([CC, *mtf_common, "-DTARGET_ILCE7C=1",
         "-c", str(d / "menu_touch_full_trampoline.S"), "-o", str(out / "mtf_tramp.o")])

    for obj in (out / "mtf.o", out / "mtf_tramp.o"):
        relocs = run([READELF, "-rW", str(obj)])
        for bad in ("R_ARM_ABS32", "R_ARM_GOT", "R_ARM_TARGET1", "R_ARM_PLT32", "R_ARM_JUMP_SLOT", "R_ARM_GLOB_DAT"):
            if bad in relocs:
                raise SystemExit(f"{obj.name} has forbidden relocation {bad}")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "mtf.o"), str(out / "mtf_tramp.o"), "-o", str(out / "mtf.elf")])

    # FW 2.02 HOOK_REL = 0x05d00000 + 0x618040 = 0x06318040, HOOK_PRS = 0x05d00000 + 0x61814c = 0x0631814c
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
        "--out", str(out / "MenuTouchFull.mod"),
    ])
    print("[build] MenuTouchFull.mod (FW 2.02) built successfully!", flush=True)


def build_menu_a7c2() -> None:
    d = SRC / "mods" / "menu_a7c2"
    out = OUT / "menu_a7c2"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)

    c_flags = [
        "-mthumb", *ABI, "-Os", "-ffreestanding", "-fno-builtin", "-nostdlib",
        "-nostartfiles", "-fno-stack-protector", "-fomit-frame-pointer",
        "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
        "-fpie", "-fvisibility=hidden",
    ]
    run([CC, *c_flags, "-c", str(d / "menu_a7c2.c"), "-o", str(out / "menu_a7c2.o")])
    run([CC, *c_flags, "-c", str(d / "menu_a7c2_trampoline.S"), "-o", str(out / "menu_a7c2_tramp.o")])
    for obj in (out / "menu_a7c2.o", out / "menu_a7c2_tramp.o"):
        relocs = run([READELF, "-rW", str(obj)])
        for bad in ("R_ARM_ABS32", "R_ARM_GOT", "R_ARM_TARGET1", "R_ARM_PLT32", "R_ARM_JUMP_SLOT", "R_ARM_GLOB_DAT"):
            if bad in relocs:
                raise SystemExit(f"{obj.name} has forbidden relocation {bad}")

    run([LD, "--build-id=none", "-T", str(SRC / "mlv2" / "mod_v2.ld"),
         str(out / "menu_a7c2.o"), str(out / "menu_a7c2_tramp.o"), "-o", str(out / "menu_a7c2.elf")])

    # Hook EventQueue::push @ libObj.so + 0x0089ffd6 (0x0659ffd6) — zero conflict with LookPicker!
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
        "--out", str(out / "MenuA7C2.mod"),
    ])
    print("[build] MenuA7C2.mod (FW 2.02) built successfully!", flush=True)


if __name__ == "__main__":
    translate_look_picker()
    build_mlv2()
    build_look_picker()
    build_menu_touch_full()
    build_menu_a7c2()
