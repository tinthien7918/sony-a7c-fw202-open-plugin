# Sony α7C (ILCE-7C FW 2.02) Open Plugin & A7C LUT Studio

> **⚠️ Legal Disclaimer & Non-Affiliation Notice**  
> This is an **independent, non-commercial, open-source educational and interoperability research project** created for personal experimentation and learning on user-owned hardware.  
> - **Not affiliated with, endorsed by, or sponsored by Sony Group Corporation** or any camera manufacturer.  
> - **Zero proprietary Sony code, firmware dumps, binaries, encryption keys, or copyrighted UI assets** are distributed in this repository. All source code here is clean-room MIT-licensed C, ARM assembly, Python, and Web (HTML/CSS/JS).  
> - All trademarks (`Sony`, `α7C`, `BIONZ X`, `Fujifilm`, `Canon`, `Ricoh`, `Hasselblad`, `Kodak`, `Leica`, `ARRI`) are the property of their respective owners and are used strictly for descriptive / compatibility reference.  
> - **Use at your own risk.** Pure-RAM mode makes zero persistent writes to camera flash.

---

## 🤖 AI Development Disclosure

This repository is an **AI-assisted open-source project**.  
The **FW 2.02 (`39119_07.2025061901`)** symbol porting, `MenuA7C2.mod` 3-column vertical touch + D-pad UI, English 60fps `LookPicker.mod` enhancements, FW 2.02 `libInfraFsys.so` SD `/ZVC/` reader bridge, WBI-safe `bsa_server` Boot Shell adaptation, and the **A7C LUT Studio** Windows desktop application were collaboratively designed, coded, and debugged with **Antigravity (Google DeepMind AI coding assistant)**.

---

## 🙏 Upstream Credits & Open-Source Attribution

This project builds directly upon the pioneering open-source research of the Sony camera hacking community. Full credit goes to the original authors:

- **[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** (MIT License) — Core α7C FW 2.00 architecture: `mlv2` Mod Loader v2, `MenuTouchFull.mod`, `LookPicker.mod`, `zvc_fl4.ko` kernel LUT pipeline, `ZVLOOK01` bundle format, and Stage 2.3 minimal Boot Shell (`a7c_preload.so` + `a7c_bootd.elf`).
- **[ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)** (MIT License) — Sony USB Senser shell & protocol research.
- **[zv-e10-toolkit](https://github.com/ma1co/Sony-PMCA-RE)** & **bionz-x-research** (MIT License) — BIONZ X reverse-engineering and Windows USB transport fixes.

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) for full license texts.

---

## ✨ Current Features (Verified on Real Sony α7C FW 2.02)

### 1. Camera Plugins (`fw202_src/`)
- **`mlv2` (Mod Loader v2 — FW 2.02):** Injects Tab 7 (`★ Mods`) into Sony's menu cleanly in RAM (`/tmp_bt`).
- **`MenuA7C2.mod`:** Clean-room 3-column vertical touch + D-pad/wheel menu UI inspired by modern vertical Sony menus, keeping **100% genuine α7C functions** (zero fake features), offscreen old-menu hiding, instant thumb-friendly left icon rail, and zero-freeze Level-2 popup confirmation.
- **`LookPicker.mod` (English, 60fps GPU Slide):**
  - Left-edge flick or hold-`MENU` (0.6s) to slide in a 60fps GPU-animated film-LUT rail.
  - Real-time 18-slot BIONZ X LUT switching + 6-axis pure-RAM ISP hardware tuning (`Contrast`, `Highlight`, `Shadow`, `Fade`, `Saturation`, `Strength`) + instant `A/B` compare.
  - **FW 2.02 SD Card `/ZVC/*.BIN` Hot-Import** via verified `/usr/lib/libInfraFsys.so` bridge.
- **`MenuTouchFull.mod`:** Full touchscreen support for Sony's `Fn` quick menu and Classic menu fallback.
- **Stage 2.3 Minimal Boot Shell (`fw202_src/boot/`):**
  - Real-hardware WBI-safe trigger (`/usr/bin/bsa_server` + `/usr/bin/im.elf`) so mods auto-load after battery pull (~4–5s after power-on).
  - Protected by 2-strike `boot.guard` anti-boot-loop + `A7C_OFF` / `disable` kill-switches + 1-command `uninstall`.

### 2. Desktop App (`a7c-lut-studio/`) — **A7C LUT Studio**
- **18 Built-in Pro Film Looks** ready out of the box (`FILMS18.BIN`: Fuji Velvia/Classic Chrome/Classic Neg/Astia/Eterna/Reala Ace, Canon Portrait Pink/Landscape/Clean, Ricoh Positive/Negative, Hasselblad Natural, Kodak Portra/Gold/CineStill/2383, Leica BW, ARRI Natural).
- **3D `.cube` → `ZVLOOK01` (`.bin`) Fitter** with live photo A/B split preview, 96-point Tone Curve, and 3×3 Color Matrix inspector.
- **Zero-Driver 1-Click Save to Camera / SD Card:** Plug your α7C (standard Windows Mass Storage) or SD card into PC — no Zadig driver required for LUTs! Automatically enforces Sony 8.3 `.BIN` naming.
- **Built-in `/ZVC/` SD Pack Manager:** Scan all `.bin` packs on your camera/SD card, view every look name inside each `.bin`, open any pack to remove/add looks, or delete packs in 1 click.
- **Separated Advanced Mod Installer (Zadig USB):** Clearly separated from LUT management.

---

## 🎯 Project Goals & Philosophy

- **Open-Source Educational Research:** Explore embedded Linux/ARMv7 interoperability, custom UI rendering, and real-time color science on older Sony cameras that no longer receive official UI/LUT feature updates.
- **Zero-Barrier Usability:** Make LUT management as simple as plugging in a USB cable with standard OS drivers.
- **Safety First:** Pure-RAM testing before any persistent write, mandatory read-only backups, and hardware kill-switches.

---

## 🚀 Quick Start

### Option A: Manage LUTs on Windows (No Driver Needed)
1. Download **`A7C-LUT-Studio-Pro.exe`** from the GitHub **Releases** page (verify checksum with `SHA256SUMS.txt`).
   - *Note:* Because this is an unsigned community open-source binary, Windows SmartScreen may show *"Windows protected your PC"* → click **More info → Run anyway** (or run from source: `python a7c-lut-studio/desktop_app.py`).
2. Plug your Sony α7C (Mass Storage mode) or SD card into your PC.
3. Click **🎨 1-Click Save Colors to SD / Camera** → on camera open **Look Picker → Import → Scan → Load**.

### Option B: Build Firmware 2.02 Mods from Source
Requires `arm-none-eabi-gcc` (Cortex-A5, `-mfpu=vfpv3-d16 -mfloat-abi=softfp`) and Python 3.11+:
```bash
python build_fw202.py
python build_a7c_boot_fw202.py
```

---

## 📄 License

MIT License — see [`LICENSE`](LICENSE).
