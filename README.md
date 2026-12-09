<p align="center">
  <img src="a7c-lut-studio/app_icon.png" alt="A7C LUT Studio Icon" width="96" />
</p>

# Sony α7C (ILCE-7C FW 2.02 & FW 2.03) Open Plugin & A7C LUT Studio

> [!NOTE]
> **📌 Firmware Support Status (FW 2.02 & FW 2.03):**  
> - **FW 2.02 (`39119_07.2025061901`):** **Full 1-Click Support** via standard USB Service Mode (`Zadig libusb-win32`).
> - **FW 2.03 (`39119_08.2026013101`) — Verified Clean-Room Port:** Sony disabled standard `FileControl` (`0xFF01`) and `Terminal` (`0x601:0x1f`) on FW 2.03 (returning error `128`). This repository provides **clean-room C symbol ports** (`build_fw203.py`: `libObj.so` `.bss` `-0x8` offset adjustment) and a **Dependency-Injection manager (`fw203_manager.py` + UI folder picker)** — **no exploit payloads, proprietary Sony binaries, or third-party transport bypasses are distributed here.** Standard LUT management (`/ZVC/*.BIN`) works natively without drivers on **all** firmware versions (2.00, 2.02, 2.03).

> [!IMPORTANT]
> **⚡ Quick Tip for Users / Lưu ý quan trọng cho người dùng (Đọc nhanh trước khi cài):**
> - **FW 2.02 Fallback / Dự phòng cho máy FW 2.02:** If you are on **Firmware 2.02** and experience any issue running **`v1.2.1`**, please download and use the dedicated, battle-tested **[`v1.1.0` Release](https://github.com)** instead. *(Nếu bạn đang dùng máy **FW 2.02** mà chạy bản **`v1.2.1`** gặp lỗi, hãy tải và dùng bản **[`v1.1.0`](https://github.com)** ổn định dành riêng cho 2.02).*
> - **SD Card Format / New SD Card / Khi format thẻ hoặc đổi thẻ SD mới:** **Your installed Mod (A7C II Menu, Touch UI, LookPicker) will NOT be lost** because it lives inside the camera's internal `/setting/a7c_boot/` partition. Only your LUT files in `/ZVC/*.BIN` on the SD card are wiped—just insert the formatted/new SD card into a PC card reader (or plug the camera via USB **WITHOUT Zadig driver** so Windows mounts it as a normal Mass Storage drive) and click **`🎨 1-Click Save Colors to SD / Camera`** in `A7C-LUT-Studio-Pro.exe` (no mod reinstall needed!). *(**Mod KHÔNG BỊ MẤT khi format thẻ hoặc thay thẻ mới** vì bộ nạp nằm sẵn trong bộ nhớ trong của máy. Chỉ cần cắm thẻ mới vào đầu đọc thẻ PC—hoặc cắm cáp USB **khi KHÔNG dùng driver Zadig** để máy tính nhận ổ đĩa bình thường—rồi bấm nút Xanh **1-Click Nạp màu** trên app là có lại ngay 18 màu phim, không cần cài lại Mod!)*
> - **AI-Assisted Setup / Dùng AI hướng dẫn nhanh:** Because this guide covers multiple firmware versions in detail, feel free to **copy this README (or paste the GitHub repo link) into any AI assistant (ChatGPT, Gemini, Claude, etc.)** and ask it to walk you through the exact steps for your camera! *(Vì tài liệu hướng dẫn khá dài và chi tiết, bạn có thể **copy nội dung trang này hoặc gửi link GitHub cho AI (Gemini, ChatGPT, Claude...)** để AI tóm tắt và hướng dẫn từng bước trực tiếp cho bạn!)*


> **⚠️ Legal Disclaimer & Non-Affiliation Notice**  
> This is an **independent, non-commercial, open-source educational and interoperability research project** created for personal experimentation and learning on user-owned hardware.  
> - **Not affiliated with, endorsed by, or sponsored by Sony Group Corporation** or any camera manufacturer.  
> - **Zero proprietary Sony code, firmware dumps, binaries, encryption keys, or copyrighted UI assets** are distributed in this repository. All source code here is clean-room MIT-licensed C, ARM assembly, Python, and Web (HTML/CSS/JS).  
> - All trademarks (`Sony`, `α7C`, `BIONZ X`, `Fujifilm`, `Canon`, `Ricoh`, `Hasselblad`, `Kodak`, `Leica`, `ARRI`) are the property of their respective owners and are used strictly for descriptive / compatibility reference.
> - **Use at your own risk:** Modifying camera boot files may void your manufacturer warranty; the authors assume zero liability for hardware damage or bricking.
> - **Good-Faith Contact:** If any rights holder believes any content in this repository requires attribution adjustment or removal, please open a GitHub Issue and it will be addressed promptly.

---

### 📦 Bundled Release Payloads & GPL Kernel Disclosure (`v1.2.1` Full Edition)

To provide a seamless 1-click experience without requiring end users to install an ARM cross-compiler (`arm-none-eabi-gcc`), the full `A7C-LUT-Studio-Pro.exe` (`v1.2.1`) release bundles **20 pre-compiled camera runtime files** alongside the open-source MIT USB transport layer (`vendor_usb/pmca/`, `zve10_senser.py`):

- **FW 2.02 Bundle (`a7c_payloads/` — 10 files):** `LookPicker.mod`, `MenuA7C2.mod`, `MenuTouchFull.mod`, `a7c_bootd.elf`, `a7c_preload.so`, `core.bin`, `mlv2.req`, `mlv2_guard_compact.elf`, `zvc_ctl.elf`, `zvc_fl4_fw202.ko`.
- **FW 2.03 Bundle (`build_fw203/` — 10 files):** `LookPicker.mod`, `MenuA7C2.mod`, `MenuTouchFull.mod`, `a7c_bootd.elf`, `a7c_preload.so`, `core.bin`, `mlv2.req`, `mlv2_guard_compact.elf`, `zvc_ctl.elf`, `zvc_fl4_fw203.ko`.
- **GPL Kernel Module Attribution (`zvc_fl4_fw202.ko` & `zvc_fl4_fw203.ko`):** The Linux kernel module `zvc_fl4.ko` (`license=GPL`) originates from the open-source Sony BIONZ X LUT pipeline research by [`dino2048/ZV-E10-Custom-LUT`](https://github.com) and [`waisiwei17/sony-a7c-open-plugin`](https://github.com). Note that on α7C FW 2.02 (`39119_07`) and FW 2.03 (`39119_08`), the Linux kernel ABI (`vermagic`) remains identical, so both firmware bundles share the verified `zvc_fl4.ko` binary with identical SHA-256 checksums.
- **3D LUT Data Provenance (`zvc_looks_data.h`):** All 18 built-in film simulation tables are mathematically converted from open community `.cube` profiles (`FujifilmCameraProfiles` and open color science LUTs) into the `ZVLOOK01` grid format—zero proprietary Sony firmware LUT dumps are included.


## 🤖 AI Development Disclosure

This repository is an **AI-assisted open-source project**.  
The **FW 2.02 (`39119_07.2025061901`)** & **FW 2.03 (`39119_08.2026013101`)** symbol porting, `MenuA7C2.mod` 3-column vertical touch + D-pad UI, English 60fps `LookPicker.mod` enhancements, `libInfraFsys.so` SD `/ZVC/` reader bridge, WBI-safe `bsa_server` Boot Shell adaptation, and the **A7C LUT Studio** Windows desktop application were collaboratively designed, coded, and debugged with **Antigravity (Google DeepMind AI coding assistant)**.

---

## 🙏 Upstream Credits & Open-Source Attribution

This project builds directly upon the pioneering open-source research of the Sony camera hacking community. Full credit goes to the original authors:

- **[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** (MIT License) — Core α7C FW 2.00 architecture: `mlv2` Mod Loader v2, `MenuTouchFull.mod`, `LookPicker.mod`, `zvc_fl4.ko` kernel LUT pipeline, `ZVLOOK01` bundle format, and Stage 2.3 minimal Boot Shell (`a7c_preload.so` + `a7c_bootd.elf`).
- **[ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)** (MIT License) — Sony USB Senser shell & protocol research.
- **Open-Source BIONZ X Community (`zv-e10-toolkit`, `bionz-x-research`)** (MIT License) — BIONZ X reverse-engineering and Windows USB transport fixes.
- **Desktop Dependencies:** `pywebview` (BSD-3), `pyusb` (BSD-3), `pycryptodomex` (BSD-2 / Public Domain). `Zadig` is external and not bundled.

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) for full license texts.

---

## 📸 Real-Hardware Gallery / Ảnh thực tế trên Sony α7C (FW 2.02 & FW 2.03)

| 🎞️ Sample Photo (SOOC Film LUT) / Ảnh chụp thực tế | 📱 A7C II Vertical Touch Menu (`MenuA7C2.mod`) |
| :---: | :---: |
| ![Sample Photo SOOC](docs/images/01_sample_lut.jpg) | ![A7C II Vertical Menu](docs/images/02_menu_a7c2.jpg) |
| *Straight-out-of-camera sample with real-time BIONZ X hardware LUT (`Leica High-Contrast BW`)* | *3-column vertical touch + D-pad menu inspired by α7C II / α7 IV* |

| ⚙️ Classic Menu `★ Mods` Toggle / Bật tắt Mod trong Menu cũ | 📷 Live View with LUT Active / Màn hình sau khi nạp LUT |
| :---: | :---: |
| ![Classic Menu Mods Tab](docs/images/03_mods_tab.jpg) | ![Live View with LUT Active](docs/images/04_liveview_lut.jpg) |
| *Tab 7 (`★ Mods`) to toggle `A7C II Menu`, `Look Picker`, and `Menu Touch Full`* | *Real-time hardware LUT preview directly on the α7C Live View screen* |

<p align="center">
  <b>🎨 In-Camera Look Picker Menu (<code>LookPicker.mod</code> — 60fps Left-Edge Slide) / Menu chỉnh LUT trực tiếp trên máy</b><br/><br/>
  <img src="docs/images/05_look_picker.jpg" alt="Look Picker Menu" width="600" /><br/>
  <i>Switch 18 SD <code>/ZVC/*.BIN</code> film looks, adjust <code>Strength</code>, <code>Tune</code> 6-axis ISP color parameters, and compare <code>Orig</code> live</i>
</p>

---

## ✨ Current Features (Verified on Real Sony α7C FW 2.02 & FW 2.03)

### 1. Camera Plugins (`fw202_src/` & `fw203_src/`)
- **`mlv2` (Mod Loader v2):** Injects Tab 7 (`★ Mods`) into Sony's menu cleanly in RAM (`/tmp_bt`).
- **`MenuA7C2.mod`:** Clean-room 3-column vertical touch + D-pad/wheel menu UI inspired by modern vertical Sony menus, keeping **100% genuine α7C functions** (zero fake features), offscreen old-menu hiding, instant thumb-friendly left icon rail, and zero-freeze Level-2 popup confirmation.
- **`LookPicker.mod` (English, 60fps GPU Slide):**
  - Left-edge flick or hold-`MENU` (0.6s) to slide in a 60fps GPU-animated film-LUT rail.
  - Real-time 18-slot BIONZ X LUT switching + 6-axis pure-RAM ISP hardware tuning (`Contrast`, `Highlight`, `Shadow`, `Fade`, `Saturation`, `Strength`) + instant `A/B` compare.
  - **SD Card `/ZVC/*.BIN` Hot-Import** via verified `/usr/lib/libInfraFsys.so` bridge.
- **`MenuTouchFull.mod`:** Full touchscreen support for Sony's `Fn` quick menu and Classic menu fallback.
- **Stage 2.3 Minimal Boot Shell (`boot/`):**
  - Real-hardware WBI-safe trigger (`/usr/bin/bsa_server` + `/usr/bin/im.elf`) so mods auto-load after battery pull (~4–5s after power-on).
  - Protected by 2-strike `boot.guard` anti-boot-loop + `A7C_OFF` / `disable` kill-switches + 1-command `uninstall`.

### 2. Desktop App (`a7c-lut-studio/`) — **A7C LUT Studio**
- **18 Built-in Pro Film Looks** ready out of the box (`FILMS18.BIN`: Fuji Velvia/Classic Chrome/Classic Neg/Astia/Eterna/Reala Ace, Canon Portrait Pink/Landscape/Clean, Ricoh Positive/Negative, Hasselblad Natural, Kodak Portra/Gold/CineStill/2383, Leica BW, ARRI Natural).
- **3D `.cube` → `ZVLOOK01` (`.bin`) Fitter** with live photo A/B split preview, 96-point Tone Curve, and 3×3 Color Matrix inspector.
- **Zero-Driver 1-Click Save to Camera / SD Card:** Plug your α7C (standard Windows Mass Storage) or SD card into PC — no Zadig driver required for LUTs! Automatically enforces Sony 8.3 `.BIN` naming.
- **Built-in `/ZVC/` SD Pack Manager:** Scan all `.bin` packs on your camera/SD card, view every look name inside each `.bin`, open any pack to remove/add looks, or delete packs in 1 click.
- **Separated Mod Installer & 1-Click Restore Stock (Zadig USB):** Supports both **FW 2.02** and **FW 2.03** (with persistent `plugins/` folder selector & recursive auto-adapter), **⚡ Auto-Boot (survives battery pull, with automatic pre-flash backup)**, and **🔄 Restore 100% Stock ("Về zin 100%")**.

---

## 🎯 Project Goals & Philosophy

- **Open-Source Educational Research:** Explore embedded Linux/ARMv7 interoperability, custom UI rendering, and real-time color science on older Sony cameras that no longer receive official UI/LUT feature updates.
- **Zero-Barrier Usability:** Make LUT management as simple as plugging in a USB cable with standard OS drivers.
- **Safety First:** Mandatory read-only partition backups before any flash write, 2-strike boot loop guard, and instant hardware kill-switches.

---

## 🚀 Quick Start / Hướng dẫn cài đặt (FW 2.02 & FW 2.03)

- **[🇺🇸 English Guide — FW 2.02](#-english-guide-sony-α7c-fw-202)**
- **[🇻🇳 Hướng dẫn Tiếng Việt — FW 2.02](#-hướng-dẫn-tiếng-việt-sony-α7c-fw-202)**
- **[🔌 Firmware 2.03 (`39119_08.2026013101`) Complete A–Z Guide (EN & VI)](#-firmware-203-39119_082026013101-setup-guide--hướng-dẫn-cài-đặt-từ-a-đến-z-cho-fw-203)**

---

### 🇺🇸 English Guide (Sony α7C FW 2.02)

> **Camera Prerequisites:**
> - Sony **ILCE-7C** (α7C Mark 1) running **Firmware Ver. 2.02** (`Setup → Version`).
> - Set **`Bluetooth Function = ON`**, **`Airplane Mode = OFF`**, and **`USB Connection = Mass Storage`**.
> - Battery level **> 50%**.

#### Available Actions in `A7C-LUT-Studio-Pro.exe`

| Mode | After Battery Pull / Power Off | Writes to Camera Flash? | Button in `A7C-LUT-Studio-Pro.exe` |
| :--- | :--- | :--- | :--- |
| **⚡ Install Auto-Boot** | **Survives battery pull** (auto-loads in ~4–5s) | Writes small boot shell to `/setting/a7c_boot` + `/etc/ld.so.preload` (auto-backs up first) | `⚡ Install Auto-Boot` |
| **🔄 Restore 100% Stock** | Returns camera to **100% factory stock** | Cleanly removes `/etc/ld.so.preload` & `/setting/a7c_boot` | `🔄 Restore 100% Stock` |

#### Step 1: Download `A7C-LUT-Studio-Pro.exe`
1. Download **`A7C-LUT-Studio-Pro.exe`** from the **[Releases](https://github.com/tinthien7918/sony-a7c-lut-and-menu/releases)** page (verify SHA-256 against `SHA256SUMS.txt`).
2. *Note:* Because this is an unsigned community open-source binary, Windows SmartScreen may show *"Windows protected your PC"* → click **More info → Run anyway** (or run from source: `python a7c-lut-studio/desktop_app.py`).

#### Step 2: One-Time Mod Install (Auto-Boot)
*Note: Installing or uninstalling the mod requires the **Zadig (`libusb-win32`)** driver once so the app can communicate over Sony USB Service Mode.*
1. Connect your α7C (powered ON, **Mass Storage** mode) to your Windows PC via USB.
2. Download & open **[Zadig](https://zadig.akeo.ie/)** → **Options → List All Devices** → select **`ILCE-7C`** (USB ID `054C:0D29`) → select **`libusb-win32`** → click **Replace Driver**.
3. Open **`A7C-LUT-Studio-Pro.exe`** (click **EN / VI** in the top-right to switch language) and scroll to **🛠️ 2. Install Camera Mod Firmware**:
   - Select **`FW 2.02`**.
   - Click **`⚡ Install Auto-Boot`** → confirm → wait 1–2 min (the app automatically saves a full backup to `Documents\A7C-LUT-Studio-Backup\`) → unplug USB, power off, pull the battery for 10s, and power back on (mods auto-load in ~4–5s).
4. **After installation (recommended):** Open **Device Manager → libusb-win32 USB Devices → right-click `ILCE-7C` → Uninstall device** (check *Attempt to remove the driver*), then replug USB. Your camera will mount as a normal USB drive for **zero-driver LUT management**!

#### Step 3: Everyday LUT Management (Zero Driver Needed)
1. Plug your α7C (standard Windows Mass Storage) or SD card into your PC.
2. Open **`A7C-LUT-Studio-Pro.exe`** → drop `.cube` files (or use the 18 built-in pro film looks) → click **`🎨 1-Click Save Colors to SD / Camera`**.
3. Use **`📂 Packs on Camera / SD Card (/ZVC/)`** at the bottom-right to scan packs, click **`✏️ Edit`** to add/remove looks, or **`🗑️ Delete`** old packs.
4. **In-Camera Controls (How to open menus):**
   - **Open Film LUT Menu (`Look Picker`):** **Swipe from the left edge to the right (`⬅️ → ➡️`)** on the Live View screen (or press & hold the **`MENU`** button for 0.6s).
   - **Load SD LUT Pack:** Inside `Look Picker` → tap **`Import` → `Scan` → select `.BIN` → `Load`**.
   - **Switch A7C II Menu / Classic Menu:** Tap **`Classic`** at the bottom-left of the vertical menu, or toggle mods in Tab 7 (**`★ Mods`**) of the Classic menu.

#### 🔄 How to Restore 100% Factory Stock
- **1-Click via App (Recommended):** Plug camera in with Zadig (`libusb-win32`) → open `A7C-LUT-Studio-Pro.exe` → click **`🔄 Restore 100% Stock`** → confirm → unplug USB & pull battery for 10s.
- **Clean up Windows PC driver (Recommended):** While the camera is plugged in (or right before unplugging), open **Device Manager → libusb-win32 USB Devices → right-click `ILCE-7C` → Uninstall device** (check *Attempt to remove the driver*). Now both your camera and your PC are 100% back to stock!
- **Instant Temporary Disable (No PC Needed):** Simply set **`Bluetooth Function = OFF`** (or **`Airplane Mode = ON`**, or place an empty `A7C_OFF` file in the SD card root) in camera settings, then power off / pull battery for 10s — Auto-Boot won't trigger and the camera boots **100% stock**. Turn `Bluetooth = ON` again whenever you want the mods back!

---

### 🇻🇳 Hướng dẫn Tiếng Việt (Sony α7C FW 2.02)

> **Điều kiện bắt buộc trên máy ảnh:**
> - Sony **ILCE-7C** (α7C Mark 1) đúng **Firmware Ver. 2.02** (`Setup → Version`).
> - Bật **`Bluetooth Function = ON`**, tắt **`Airplane Mode = OFF`**, đặt **`USB Connection = Mass Storage`**.
> - Pin trên **50%**.

#### Các chức năng cài đặt trong `A7C-LUT-Studio-Pro.exe`

| Chế độ | Khi tháo pin / tắt máy | Ghi vào Flash máy? | Nút trong `A7C-LUT-Studio-Pro.exe` |
| :--- | :--- | :--- | :--- |
| **⚡ Cài Auto-Boot** | **Rút pin / tắt máy không mất** (tự nạp sau 4–5s) | Ghi 2 file nhỏ vào `/setting/a7c_boot` + `/etc/ld.so.preload` (tự backup trước) | `⚡ Cài Auto-Boot (Rút pin không mất)` |
| **🔄 Về zin 100%** | Trả máy ảnh về **100% nguyên bản** | Xóa sạch `/etc/ld.so.preload` & `/setting/a7c_boot` | `🔄 Về zin 100%` |

#### Bước 1: Tải `A7C-LUT-Studio-Pro.exe`
1. Tải **`A7C-LUT-Studio-Pro.exe`** từ mục **[Releases](https://github.com/tinthien7918/sony-a7c-lut-and-menu/releases)** (kiểm tra mã SHA-256 trong `SHA256SUMS.txt`).
2. *Lưu ý:* Vì đây là phần mềm mã nguồn mở cộng đồng chưa ký chứng chỉ thương mại, Windows SmartScreen có thể hiện *"Windows protected your PC"* → bấm **More info → Run anyway** (hoặc tự chạy từ mã nguồn: `python a7c-lut-studio/desktop_app.py`).

#### Bước 2: Cài Mod lần đầu (chỉ cần làm 1 lần)
*Lưu ý: Cắm cáp USB để cài Mod hoặc Về zin cần driver **Zadig (`libusb-win32`)** để gửi lệnh USB Service Mode.*
1. Cắm cáp USB từ máy ảnh α7C (đang bật nguồn, chế độ **Mass Storage**) vào PC.
2. Tải & mở **[Zadig](https://zadig.akeo.ie/)** → menu **Options → List All Devices** → chọn **`ILCE-7C`** (USB ID `054C:0D29`) → chọn driver **`libusb-win32`** → bấm **Replace Driver**.
3. Mở **`A7C-LUT-Studio-Pro.exe`**, kéo xuống mục **🛠️ 2. Cài đặt phần mềm Mod** và chọn **`FW 2.02`**:
   - Bấm **`⚡ Cài Auto-Boot (Rút pin không mất)`** → xác nhận → đợi 1–2 phút (app tự động sao lưu vào `Documents\A7C-LUT-Studio-Backup\`) → thấy báo thành công thì rút cáp, tắt máy, tháo pin 10 giây rồi lắp lại (đợi 4–5 giây Mod tự nạp).
4. **Sau khi cài xong (khuyên dùng):** Mở **Device Manager → libusb-win32 USB Devices → chuột phải `ILCE-7C` → Uninstall device** (tick *Attempt to remove the driver*) rồi rút cáp cắm lại. Từ giờ cắm máy ảnh vào PC sẽ nhận ổ đĩa thẻ nhớ bình thường để nạp màu LUT **không cần driver**!

#### Bước 3: Nạp / Quản lý màu LUT hàng ngày (Không cần Zadig)
1. Cắm dây USB vào máy ảnh α7C (driver Windows mặc định) hoặc cắm thẻ SD vào PC.
2. Mở **`A7C-LUT-Studio-Pro.exe`** → kéo thả file `.cube` (hoặc dùng sẵn 18 màu phim mẫu) → bấm nút Xanh **`🎨 1-Click Nạp màu vào Thẻ SD / Máy ảnh`**.
3. Dùng mục **`📂 Gói màu đang có trong Máy ảnh / Thẻ SD (/ZVC/)`** ở góc dưới phải để quét, bấm **`✏️ Mở sửa`** (xóa/thêm màu trong gói cũ) hoặc **`🗑️ Xóa`** gói màu không dùng.
4. **Cách thao tác mở Menu trên máy ảnh:**
   - **Mở Menu màu phim LUT (`Look Picker`):** **Kéo / vuốt từ cạnh trái màn hình sang phải (`⬅️ → ➡️`)** ngay tại màn hình chụp Live View (hoặc nhấn giữ nút **`MENU`** khoảng 0.6 giây).
   - **Nạp gói màu từ thẻ SD:** Trong `Look Picker` → bấm tab **`Import` → `Scan` → chọn file `.BIN` → `Load`**.
   - **Chuyển qua lại giữa Menu A7C II & Menu cũ:** Bấm nút **`Classic`** ở góc dưới bên trái menu dọc, hoặc vào Tab cuối **`★ Mods`** trong menu cũ để bật/tắt từng mod.

#### 🔄 Cách đưa máy ảnh Về zin 100% (Gỡ sạch Auto-Boot)
- **Cách nhanh bằng App (Khuyên dùng):** Cắm máy ảnh với driver Zadig (`libusb-win32`) → mở app → bấm **`🔄 Về zin 100%`** → xác nhận → rút cáp & tháo pin 10 giây. Máy ảnh trở về 100% nguyên bản!
- **Gỡ sạch driver Zadig trên PC (Khuyên dùng):** Mở **Device Manager → libusb-win32 USB Devices → chuột phải `ILCE-7C` → Uninstall device** (tick *Attempt to remove the driver*) để gỡ hẳn driver Zadig, trả cả máy ảnh lẫn máy tính về sạch sẽ nguyên bản 100%!
- **Tắt tạm thời ngay trên máy ảnh (không cần PC):** Chỉ cần vào cài đặt máy ảnh tắt **`Bluetooth Function = OFF`** (hoặc bật **`Airplane Mode = ON`**, hoặc tạo file trống tên `A7C_OFF` ở thư mục gốc thẻ nhớ) rồi tắt máy / tháo pin 10 giây — Auto-Boot sẽ không kích hoạt và máy ảnh khởi động **100% zin**. Khi nào muốn bật lại Mod chỉ cần mở **`Bluetooth = ON`**!

---

## 🔌 Firmware 2.03 (`39119_08.2026013101`) Setup Guide / Hướng dẫn cài đặt từ A đến Z cho FW 2.03

### 🇺🇸 English Guide (Sony α7C FW 2.03)

#### 1. Clean-Room Architecture
- On FW 2.03, Sony disabled the legacy USB `FileControl` protocol (which works directly on FW 2.02).
- To keep this public repository clean and compliant with open-source licensing, `A7C-LUT-Studio-Pro.exe` does not bundle third-party transport bypasses. Instead, it provides a **`📂 Select FW 2.03 Plugin Folder (plugins/)`** button (and also auto-loads a `plugins/` folder placed next to the `.exe`).
- The app performs **recursive auto-discovery** (even if you extract GitHub `-main` ZIP folders directly) and **auto-generates the USB transport adapter** from two public open-source repositories—no manual Python coding required.

#### 2. Camera Prerequisites
1. Go to `Menu → Setup → Version` and confirm **Ver. 2.03**.
2. Set **`Bluetooth Function = ON`** *(Mandatory: the boot loader uses the `/tmp_bt` RAM buffer)*.
3. Set **`Airplane Mode = OFF`**.
4. Set **`USB Connection = Mass Storage`** *(Do NOT use Auto or MTP)*.
5. Ensure battery level is **> 50%**.

#### 3. Prepare the `plugins/` Folder on Windows
1. Download **`A7C-LUT-Studio-Pro.exe`** from **[Releases](https://github.com/tinthien7918/sony-a7c-lut-and-menu/releases)** into a dedicated folder (e.g., `D:\A7C-Studio\`).
2. Create a subfolder named **`plugins\fw203_vendor\`** next to the `.exe`.
3. Download and extract these two public open-source repositories into `plugins\fw203_vendor\`:
   - **Sony USB Protocol (`pmca`):** Download from **[`ma1co/Sony-PMCA-RE`](https://github.com/ma1co/Sony-PMCA-RE)** → copy the `pmca` folder into `plugins\fw203_vendor\pmca\`.
   - **Jiritsu Transport Bridge:** Download from **[`nolan2628/Sony-ZVE-10-Camtool`](https://github.com/nolan2628/Sony-ZVE-10-Camtool)** → copy `jiritsu_lib.py`, `cam.py`, `camdata.py`, and the `payload\` folder (containing `libJit_exec.so`) into `plugins\fw203_vendor\`.
   - *Note:* The app automatically detects these files even if you extract the raw `Sony-PMCA-RE-main` and `Sony-ZVE-10-Camtool-main` ZIP folders directly into `plugins\`, and you do not need to manually write `fw203_usb_adapter.py`.

**Standard Folder Tree:**
```text
D:\A7C-Studio\
├── A7C-LUT-Studio-Pro.exe
└── plugins\
    └── fw203_vendor\
        ├── pmca\              (from ma1co/Sony-PMCA-RE)
        │   ├── usb\
        │   ├── commands\
        │   └── ...
        ├── payload\           (from nolan2628/Sony-ZVE-10-Camtool)
        │   ├── libJit_exec.so
        │   └── ...
        ├── cam.py
        ├── camdata.py
        └── jiritsu_lib.py
```

#### 4. Install USB Driver & Activate Mod (1-Click)
1. **Install `libusb-win32` via Zadig (One-time setup):**
   - Power ON your Sony α7C and connect it to your PC via USB.
   - Open **[Zadig](https://zadig.akeo.ie/)** → **Options → List All Devices** → select **`ILCE-7C`** (`054C:0D29`) → select **`libusb-win32`** → click **Replace Driver**.
2. **Attach Plugin & Install Auto-Boot:**
   - Open **`A7C-LUT-Studio-Pro.exe`**, scroll to **🛠️ 2. Install Camera Mod Firmware**, and select **`FW 2.03`**.
   - Click **`📂 Select FW 2.03 Plugin Folder (plugins/)`** and select your `plugins\` folder (the app remembers this path for future launches and displays **`✅ FW 2.03 Plugin Attached`**).
   - Click **`⚡ Install Auto-Boot`** and wait **1–2 minutes** while the app automatically backs up your camera partitions to `Documents\A7C-LUT-Studio-Backup\` and installs the mod suite (`MenuA7C2`, `MenuTouchFull`, `LookPicker`, CPU0-pinned `a7c_bootd.elf`, and `zvc_fl4.ko`).
3. **Hard Power Cycle (Mandatory):**
   - Once installation succeeds, unplug the USB cable → power OFF the camera → **remove the battery completely for 10 seconds** → reinsert the battery and power ON.
   - Wait **4–5 seconds** after boot; the A7C II vertical menu, full touch UI, and 3D LUT engine will load automatically.

#### 5. Daily Usage, Troubleshooting & Restore 100% Stock (FW 2.03)
- **Loading `.BIN` LUT Packs to SD (`/ZVC/`):** Uninstall `libusb-win32` in **Device Manager** (right-click `ILCE-7C` → *Uninstall device* with *Attempt to remove the driver* checked), then replug USB so Windows mounts the SD card normally. Always use strict **8.3 uppercase filenames** (max 8 characters, e.g., `FILMS18.BIN`).
- **Avoiding `Kernel load err` in `LookPicker`:** You **must** perform the 10-second battery pull after installing Auto-Boot so `a7c_bootd.elf` cleanly loads `zvc_fl4.ko` on CPU 0 during a cold boot.
- **Temporary Disable (No PC Needed):** Set **`Bluetooth Function = OFF`** (or **`Airplane Mode = ON`**, or create an empty `A7C_OFF` file in the SD card root) and pull/reinsert the battery.
- **Restore 100% Stock:** Connect via USB with Zadig (`libusb-win32`) → open `A7C-LUT-Studio-Pro.exe` → select **`FW 2.03`** → click **`🔄 Restore 100% Stock`** → unplug USB and pull the battery for 10 seconds.

---

### 🇻🇳 Hướng dẫn Tiếng Việt (Sony α7C FW 2.03)

#### 1. Cơ chế hoạt động (Clean-Room Architecture)
- Trên FW 2.03, Sony đã khóa giao thức USB `FileControl` cũ (vốn dùng được trực tiếp trên FW 2.02).
- Để đảm bảo an toàn bản quyền mã nguồn mở, file ứng dụng chính `A7C-LUT-Studio-Pro.exe` không đóng gói sẵn công cụ vượt khóa của bên thứ ba, mà cung cấp nút **`📂 Chọn thư mục Plugin FW 2.03 (plugins/)`** (đồng thời tự động nạp thư mục `plugins/` đặt cạnh file `.exe` nếu có).
- Ứng dụng hỗ trợ **tự động tìm đệ quy** (kể cả khi bạn giải nén file ZIP từ GitHub bị lồng thư mục `-main`) và **tự động tạo adapter giao tiếp** từ 2 kho mã nguồn mở công khai bên ngoài — không bắt buộc phải tự viết thêm code Python thủ công.

#### 2. Chuẩn bị trên máy ảnh Sony α7C
1. Vào `Menu → Setup (Cài đặt) → Version (Phiên bản)` kiểm tra đúng **Ver. 2.03**.
2. Bật **`Bluetooth Function = ON`** *(Bắt buộc vì bộ nạp khởi động sử dụng vùng đệm `/tmp_bt`)*.
3. Tắt **`Airplane Mode = OFF`**.
4. Chuyển **`USB Connection = Mass Storage`** *(tuyệt đối không để Auto hay MTP)*.
5. Đảm bảo pin máy ảnh còn **trên 50%**.

#### 3. Chuẩn bị thư mục `plugins/` trên máy tính Windows
1. Tải **`A7C-LUT-Studio-Pro.exe`** từ mục **[Releases](https://github.com/tinthien7918/sony-a7c-lut-and-menu/releases)** về một thư mục riêng (ví dụ: `D:\A7C-Studio\`).
2. Tạo thư mục con **`plugins\fw203_vendor\`** ngay bên cạnh file `.exe`.
3. Tải 2 kho mã nguồn mở công khai sau và giải nén vào thư mục `plugins\fw203_vendor\`:
   - **Giao thức USB gốc (`pmca`):** Tải từ **[`ma1co/Sony-PMCA-RE`](https://github.com/ma1co/Sony-PMCA-RE)** → chép thư mục `pmca` vào `plugins\fw203_vendor\pmca\`.
   - **Bộ giao tiếp kênh Jiritsu:** Tải từ **[`nolan2628/Sony-ZVE-10-Camtool`](https://github.com/nolan2628/Sony-ZVE-10-Camtool)** → chép 3 file `jiritsu_lib.py`, `cam.py`, `camdata.py` cùng thư mục `payload\` (chứa `libJit_exec.so`) vào `plugins\fw203_vendor\`.
   - *Ghi chú:* Ứng dụng tự động nhận diện được cả khi bạn giải nén nguyên thư mục ZIP `Sony-PMCA-RE-main` và `Sony-ZVE-10-Camtool-main` vào trong `plugins\`, không bắt buộc phải tự viết thêm file `fw203_usb_adapter.py`.

**Sơ đồ cây thư mục chuẩn:**
```text
D:\A7C-Studio\
├── A7C-LUT-Studio-Pro.exe
└── plugins\
    └── fw203_vendor\
        ├── pmca\              (từ ma1co/Sony-PMCA-RE)
        │   ├── usb\
        │   ├── commands\
        │   └── ...
        ├── payload\           (từ nolan2628/Sony-ZVE-10-Camtool)
        │   ├── libJit_exec.so
        │   └── ...
        ├── cam.py
        ├── camdata.py
        └── jiritsu_lib.py
```

#### 4. Cài đặt Driver USB & Kích hoạt Mod (1-Click)
1. **Cài driver `libusb-win32` qua Zadig (Chỉ làm 1 lần):**
   - Bật máy ảnh Sony α7C và cắm cáp USB vào máy tính.
   - Mở phần mềm **[Zadig](https://zadig.akeo.ie/)** → chọn **Options → List All Devices** → chọn **`ILCE-7C`** (`054C:0D29`) → chọn driver **`libusb-win32`** → bấm **Replace Driver**.
2. **Gắn Plugin & Cài Auto-Boot trên ứng dụng:**
   - Mở **`A7C-LUT-Studio-Pro.exe`**, kéo xuống mục **🛠️ 2. Cài đặt phần mềm Mod** và chọn phiên bản **`FW 2.03`**.
   - Bấm nút **`📂 Chọn thư mục Plugin FW 2.03 (plugins/)`** và trỏ vào thư mục `plugins\` vừa tạo (ứng dụng sẽ lưu nhớ đường dẫn này cho các lần mở sau và báo xanh **`✅ Đã gắn thành công Plugin FW 2.03`**).
   - Bấm nút **`⚡ Cài Auto-Boot (Rút pin không mất)`** và chờ khoảng **1–2 phút** để ứng dụng tự động sao lưu toàn bộ phân vùng gốc của máy ảnh vào `Documents\A7C-LUT-Studio-Backup\` và nạp bộ mod (bao gồm `MenuA7C2`, `MenuTouchFull`, `LookPicker`, `a7c_bootd.elf` khóa CPU 0 và driver nhân `zvc_fl4.ko`).
3. **Khởi động lại cứng (Hard Power Cycle — Bắt buộc):**
   - Sau khi ứng dụng báo cài đặt thành công, rút cáp USB → tắt nguồn máy ảnh → **tháo hẳn pin ra khỏi máy trong 10 giây** rồi lắp lại và bật nguồn.
   - Đợi khoảng **4–5 giây** sau khi bật máy, hệ thống sẽ tự động nạp đầy đủ Menu dọc A7C II, cảm ứng toàn bộ menu và bảng màu 3D LUT.

#### 5. Sử dụng hàng ngày, xử lý lỗi & Về zin 100% (FW 2.03)
- **Nạp thêm gói màu `.BIN` vào thẻ nhớ (`/ZVC/`):** Gỡ driver `libusb-win32` trong **Device Manager** (chuột phải `ILCE-7C` → *Uninstall device* có tick *Attempt to remove the driver*) rồi cắm lại cáp USB để máy tính nhận máy ảnh như ổ đĩa thẻ nhớ thông thường. Tên file `.BIN` trên thẻ nhớ luôn tuân thủ chuẩn ngắn **8.3** (tối đa 8 ký tự viết hoa, ví dụ `FILMS18.BIN`).
- **Tránh lỗi `Kernel load err` khi bấm `Import` trong `LookPicker`:** Bắt buộc phải **tháo pin 10 giây** sau khi cài Auto-Boot để bộ khởi động `a7c_bootd.elf` nạp `zvc_fl4.ko` trên CPU 0 ngay từ lúc khởi động nguội.
- **Tắt tạm thời không cần máy tính:** Tắt **`Bluetooth Function = OFF`** (hoặc bật **`Airplane Mode = ON`**, hoặc tạo file trống `A7C_OFF` ở thư mục gốc thẻ nhớ) rồi tháo/lắp lại pin.
- **Về zin 100% (Gỡ bỏ hoàn toàn Mod):** Cắm cáp USB với driver Zadig → mở `A7C-LUT-Studio-Pro.exe` → chọn **`FW 2.03`** → bấm **`🔄 Về zin 100%`** → rút cáp và tháo pin 10 giây.

---


> [!TIP]
> **💡 Why is `Bluetooth = ON` required? (And how does `Airplane Mode` affect it?)**
> - **Single Technical Requirement:** Everything relies solely on the Bluetooth service (`bsa_server`) creating a **64 MB RAM disk (`/tmp_bt`)**, which our mod loader uses to run plugins cleanly in RAM without wearing out camera Flash memory.
> - **Role of `Airplane Mode`:** Turning **`Airplane Mode = ON`** automatically disables Bluetooth on Sony cameras, which prevents `/tmp_bt` from mounting. Keeping `Airplane Mode = OFF` simply allows Bluetooth to stay ON.
> - **Built-in Quick Toggle (No PC Needed):** Turning **`Bluetooth = OFF`** (or **`Airplane Mode = ON`**) acts as a safe hardware kill-switch—the camera boots **100% factory stock** without deleting your installed mod. Turn `Bluetooth = ON` again and power cycle whenever you want the mods back.
>
> **💡 Tại sao cần `Bluetooth = ON`? (Và `Airplane Mode` liên quan gì?)**
> - **Điều kiện kỹ thuật duy nhất:** Mod chỉ cần dịch vụ Bluetooth (`bsa_server`) chạy để mở ra vùng đĩa RAM tạm **64 MB (`/tmp_bt`)**, giúp chạy toàn bộ giao diện Mod trên RAM mà không làm hao mòn chip nhớ Flash của máy.
> - **Vai trò của `Airplane Mode`:** Trên máy ảnh Sony, khi bật **`Airplane Mode = ON`** (Chế độ máy bay), máy sẽ tự động ngắt luôn Bluetooth khiến `/tmp_bt` không được tạo. Do đó chỉ cần để **`Airplane Mode = OFF`** để Bluetooth hoạt động bình thường.
> - **Công tắc tắt/bật Mod nhanh (Không cần PC):** Khi cần mượn/trả máy nguyên bản tạm thời, bạn chỉ cần gạt **`Bluetooth = OFF`** (hoặc bật **`Airplane Mode = ON`**) rồi khởi động lại máy — máy sẽ về **100% zin** mà không mất Mod. Khi nào cần dùng lại chỉ cần mở **`Bluetooth = ON`** và tắt/bật máy.

---

## 🛠️ Troubleshooting & Known Fixes / Xử lý lỗi thường gặp (EN & VI)

| Symptom / Hiện tượng | Root Cause / Nguyên nhân | Fix / Cách khắc phục |
| :--- | :--- | :--- |
| **`Kernel load err` when tapping `Import` in LookPicker** | `zvc_fl4.ko` was not yet loaded (or `im.elf`/RTOS ISP was still warm-booted without a full battery pull). | Ensure `zvc_fl4` is included in `/setting/a7c_boot/sd/a7c_boot/`, then **unplug USB and pull the battery for 10s** (hard power cycle) so `a7c_bootd.elf` (`pin_to_cpu0`) loads `zvc_fl4.ko` cleanly on boot. |
| **`'NoneType' object has no attribute 'sequence'`** | Stale USB Service Mode session or collision with background USB polling. | Unplug USB, **pull battery for 10s**, restart the desktop app (v1.2+ auto-pauses 2s USB polling during actions & disposes PyUSB handles). |
| **SD `/ZVC/*.BIN` not appearing in `Scan`** | Filename longer than 8.3 (e.g. `18_pro_films.bin`). Sony `PrFILE` only lists strict 8.3 names. | Use A7C LUT Studio's 1-Click Save (auto-formats to `XXXXXXXX.BIN`, e.g. `FILMS18.BIN`). |
| **`'charmap' codec can't encode characters`** | Windows `--windowed` Python default `cp1252` console encoding. | Run with UTF-8 mode (`--python-option utf8` / updated `desktop_app.py`). |
| **App still shows `Stock Windows` driver** | Camera is using Windows Mass Storage driver (good for LUTs, not Service Mode). | Install `libusb-win32` via **Zadig** for `ILCE-7C` (`054C:0D29` & `054C:0336`) when installing/uninstalling mods; uninstall Zadig afterward for LUTs. |

---

### Option B: Build Firmware 2.02 / 2.03 Mods from Source
Requires `arm-none-eabi-gcc` (Cortex-A5, `-mfpu=vfpv3-d16 -mfloat-abi=softfp`) and Python 3.11+:
```bash
python build_fw202.py
python build_a7c_boot_fw202.py
python build_fw203.py
```

---

## 📄 License

MIT License — see [`LICENSE`](LICENSE).


