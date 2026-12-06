# A7C LUT Studio

Open-source desktop studio & `.cube` → `ZVLOOK01` (`.bin`) packer / SD card `/ZVC/` manager for **Sony α7C (ILCE-7C FW 2.00 & FW 2.02)**.

Built on the open-source `ZVLOOK01` format and plugin ecosystem from [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) (MIT License).

## ✨ Features / Tính năng nổi bật

- **18 Built-in Pro Film Looks** ready to load out of the box (`FILMS18.BIN`):
  - **Fujifilm:** Velvia Vivid, Classic Chrome, Classic Neg, Astia Soft, Eterna Cinema, Reala Ace
  - **Canon:** Portrait Pink, Landscape Blue, Clean Natural
  - **Ricoh GR:** Positive Film, Negative Film
  - **Cinema & Classic:** Hasselblad Natural, Kodak Portra 400, Kodak Gold 200, CineStill 800T, Kodak 2383 Cinema, Leica High-Contrast BW, ARRI Natural Rec709
- **3D `.cube` → BIONZ X 4-Pipeline Fitter:** Drag & drop any 17³ / 33³ / 65³ `.cube` LUT, preview live A/B split on your own photos, inspect the 96-point Tone Curve & 3×3 Color Matrix.
- **Zero-Driver 1-Click Save to Camera / SD Card:** Plug your Sony A7C (standard Mass Storage) or SD card into Windows — no Zadig driver needed to manage LUTs! Auto-formats strict Sony 8.3 `.BIN` filenames.
- **Built-in `/ZVC/` Pack Manager:** Scan all `.bin` packs currently on your camera / SD card, see every look name inside each `.bin`, open any pack to remove/add looks, or delete unwanted packs in 1 click.
- **Separate Mod Installer & Restore Stock (Zadig USB):** Clearly separated from LUT management with 3 dedicated buttons:
  - **🧪 Type 1 (Pure-RAM):** Test mods in RAM only (zero flash writes; pull battery to reset).
  - **⚡ Type 2 (Auto-Boot):** Install Stage 2.3 WBI-safe Auto-Boot with automatic pre-flash backup (survives battery pull).
  - **🔄 Restore 100% Stock ("Về zin 100%"):** Cleanly removes `/etc/ld.so.preload` and `/setting/a7c_boot` in 1 click.

## 🛡️ Windows SmartScreen ("Windows protected your PC")

Because this is a free, community open-source `.exe` without a paid EV Code Signing Certificate, Windows SmartScreen may show **"Windows protected your PC"** on first launch:

1. Click **More info** (*Thông tin khác*) → **Run anyway** (*Vẫn chạy*).
2. Or verify the SHA-256 checksum in `SHA256SUMS.txt` on the GitHub Release page.
3. Or run directly from Python source (zero `.exe` required):
   ```bash
   pip install pywebview pyusb pycryptodomex
   python desktop_app.py
   ```

## 📄 License

MIT License — see [LICENSE](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/main/LICENSE).
