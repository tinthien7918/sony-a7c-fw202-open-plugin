<p align="center">
  <img src="a7c-lut-studio/app_icon.png" alt="A7C LUT Studio Icon" width="96" />
</p>

# Sony α7C (ILCE-7C FW 2.02 & FW 2.03 BETA) Open Plugin & A7C LUT Studio

> [!NOTE]
> **📌 Firmware Support Status (FW 2.02 Stable & FW 2.03 Beta):**  
> - **FW 2.02 (`39119_07.2025061901`):** **Full 1-Click Support** via standard USB Service Mode (`Zadig libusb-win32`).
> - **FW 2.03 (`39119_08.2026013101`) — Beta / Clean-Room Port:** Sony disabled standard `FileControl` (`0xFF01`) and `Terminal` (`0x601:0x1f`) on FW 2.03 (returning error `128`). This repository provides **clean-room C symbol ports** (`build_fw203.py`: `libObj.so` `.bss` `-0x8` offset adjustment) and a **Dependency-Injection manager (`fw203_manager.py` / `register_fw203_transport`)** — **no exploit payloads, proprietary Sony binaries, or third-party transport bypasses are distributed here.** Standard LUT management (`/ZVC/*.BIN`) works natively without drivers on **all** firmware versions (2.00, 2.02, 2.03).

> **⚠️ Legal Disclaimer & Non-Affiliation Notice**  
> This is an **independent, non-commercial, open-source educational and interoperability research project** created for personal experimentation and learning on user-owned hardware.  
> - **Not affiliated with, endorsed by, or sponsored by Sony Group Corporation** or any camera manufacturer.  
> - **Zero proprietary Sony code, firmware dumps, binaries, encryption keys, or copyrighted UI assets** are distributed in this repository. All source code here is clean-room MIT-licensed C, ARM assembly, Python, and Web (HTML/CSS/JS).  
> - All trademarks (`Sony`, `α7C`, `BIONZ X`, `Fujifilm`, `Canon`, `Ricoh`, `Hasselblad`, `Kodak`, `Leica`, `ARRI`) are the property of their respective owners and are used strictly for descriptive / compatibility reference.
> - **Use at your own risk.** Pure-RAM mode makes zero persistent writes to camera flash.
> - **Good-Faith Contact:** If any rights holder believes any content in this repository requires attribution adjustment or removal, please open a GitHub Issue and it will be addressed promptly.

---

## 🤖 AI Development Disclosure

This repository is an **AI-assisted open-source project**.  
The **FW 2.02 (`39119_07.2025061901`)** symbol porting, `MenuA7C2.mod` 3-column vertical touch + D-pad UI, English 60fps `LookPicker.mod` enhancements, FW 2.02 `libInfraFsys.so` SD `/ZVC/` reader bridge, WBI-safe `bsa_server` Boot Shell adaptation, and the **A7C LUT Studio** Windows desktop application were collaboratively designed, coded, and debugged with **Antigravity (Google DeepMind AI coding assistant)**.

---

## 🙏 Upstream Credits & Open-Source Attribution

This project builds directly upon the pioneering open-source research of the Sony camera hacking community. Full credit goes to the original authors:

- **[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** (MIT License) — Core α7C FW 2.00 architecture: `mlv2` Mod Loader v2, `MenuTouchFull.mod`, `LookPicker.mod`, `zvc_fl4.ko` kernel LUT pipeline, `ZVLOOK01` bundle format, and Stage 2.3 minimal Boot Shell (`a7c_preload.so` + `a7c_bootd.elf`).
- **[ma1co/Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)** (MIT License) — Sony USB Senser shell & protocol research.
- **Open-Source BIONZ X Community (`zv-e10-toolkit`, `bionz-x-research`)** (MIT License) — BIONZ X reverse-engineering and Windows USB transport fixes.
- **Desktop Dependencies:** `pywebview` (BSD-3), `pyusb` (BSD-3), `pycryptodomex` (BSD-2 / Public Domain). `Zadig` is external and not bundled.

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) for full license texts.

---

## 📸 Real-Hardware Gallery / Ảnh thực tế trên Sony α7C FW 2.02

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
- **Separated Mod Installer & 1-Click Restore Stock (Zadig USB):** Includes **🧪 Type 1 (Pure-RAM)**, **⚡ Type 2 (Auto-Boot — survives battery pull, with automatic pre-flash backup)**, and **🔄 Restore 100% Stock ("Về zin 100%")**.

---

## 🎯 Project Goals & Philosophy

- **Open-Source Educational Research:** Explore embedded Linux/ARMv7 interoperability, custom UI rendering, and real-time color science on older Sony cameras that no longer receive official UI/LUT feature updates.
- **Zero-Barrier Usability:** Make LUT management as simple as plugging in a USB cable with standard OS drivers.
- **Safety First:** Pure-RAM testing before any persistent write, mandatory read-only backups, and hardware kill-switches.

---

## 🚀 Quick Start / Hướng dẫn cài đặt (English & Tiếng Việt)

- **[🇺🇸 English Guide](#-english-guide-sony-α7c-fw-202)**
- **[🇻🇳 Hướng dẫn Tiếng Việt](#-hướng-dẫn-tiếng-việt-sony-α7c-fw-202)**

---

### 🇺🇸 English Guide (Sony α7C FW 2.02)

> **Camera Prerequisites:**
> - Sony **ILCE-7C** (α7C Mark 1) running **Firmware Ver. 2.02** (`Setup → Version`).
> - Set **`Bluetooth Function = ON`**, **`Airplane Mode = OFF`**, and **`USB Connection = Mass Storage`**.
> - Battery level **> 50%**.

#### Choose Your Install Mode (Type 1 vs Type 2 vs Restore Stock)

| Mode | After Battery Pull / Power Off | Writes to Camera Flash? | Button in `A7C-LUT-Studio-Pro.exe` |
| :--- | :--- | :--- | :--- |
| **⚡ Type 2: Auto-Boot** | **Survives battery pull** (auto-loads in ~4–5s) | Writes small boot shell to `/setting/a7c_boot` + `/etc/ld.so.preload` (auto-backs up first) | `⚡ Type 2: Install Auto-Boot` |
| **🔄 Restore 100% Stock** | Returns camera to **100% factory stock** | Cleanly removes `/etc/ld.so.preload` & `/setting/a7c_boot` | `🔄 Restore 100% Stock` |

#### Step 1: Download `A7C-LUT-Studio-Pro.exe`
1. Download **`A7C-LUT-Studio-Pro.exe`** from the **[Releases](https://github.com/tinthien7918/sony-a7c-fw202-open-plugin/releases)** page (verify SHA-256 against `SHA256SUMS.txt`).
2. *Note:* Because this is an unsigned community open-source binary, Windows SmartScreen may show *"Windows protected your PC"* → click **More info → Run anyway** (or run from source: `python a7c-lut-studio/desktop_app.py`).

#### Step 2: One-Time Mod Install (Type 1 or Type 2)
*Note: Installing the mod (Type 1, Type 2, or Restore Stock) requires the **Zadig (`libusb-win32`)** driver once so the app can communicate over Sony USB Service Mode.*
1. Connect your α7C (powered ON, **Mass Storage** mode) to your Windows PC via USB.
2. Download & open **[Zadig](https://zadig.akeo.ie/)** → **Options → List All Devices** → select **`ILCE-7C`** (USB ID `054C:0D29`) → select **`libusb-win32`** → click **Replace Driver**.
3. Open **`A7C-LUT-Studio-Pro.exe`** (click **EN / VI** in the top-right to switch language) and scroll to **🛠️ 2. Install Camera Mod Firmware**:
   - For **zero-flash testing**: click **`🧪 Type 1: Pure-RAM Test`**.
   - For **permanent daily use (survives battery pull)**: click **`⚡ Type 2: Install Auto-Boot`** → confirm → wait 5–10s (the app automatically saves a backup to `Documents\A7C-LUT-Studio-Backup\`) → unplug USB, power off, pull the battery for 10s, and power back on (mods auto-load in ~4–5s).
4. **After Type 2 is installed (recommended):** Open **Device Manager → libusb-win32 USB Devices → right-click `ILCE-7C` → Uninstall device** (check *Attempt to remove the driver*), then replug USB. Your camera will mount as a normal USB drive for **zero-driver LUT management**!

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
- **Instant Temporary Disable (No PC Needed):** Simply set **`Bluetooth Function = OFF`** (or **`Airplane Mode = ON`**) in camera settings, then power off / pull battery for 10s — Auto-Boot won't trigger and the camera boots **100% stock**. Turn `Bluetooth = ON` again whenever you want the mods back!

---

### 🇻🇳 Hướng dẫn Tiếng Việt (Sony α7C FW 2.02)

> **Điều kiện bắt buộc trên máy ảnh:**
> - Sony **ILCE-7C** (α7C Mark 1) đúng **Firmware Ver. 2.02** (`Setup → Version`).
> - Bật **`Bluetooth Function = ON`**, tắt **`Airplane Mode = OFF`**, đặt **`USB Connection = Mass Storage`**.
> - Pin trên **50%**.

#### Chọn chế độ cài đặt (Kiểu 1 vs Kiểu 2 vs Về zin)

| Chế độ | Khi tháo pin / tắt máy | Ghi vào Flash máy? | Nút trong `A7C-LUT-Studio-Pro.exe` |
| :--- | :--- | :--- | :--- |
| **⚡ Kiểu 2: Auto-Boot** | **Rút pin / tắt máy không mất** (tự nạp sau 4–5s) | Ghi 2 file nhỏ vào `/setting/a7c_boot` + `/etc/ld.so.preload` (tự backup trước) | `⚡ Kiểu 2: Cài Auto-Boot (Rút pin không mất)` |
| **🔄 Về zin 100%** | Trả máy ảnh về **100% nguyên bản** | Xóa sạch `/etc/ld.so.preload` & `/setting/a7c_boot` | `🔄 Về zin 100%` |

#### Bước 1: Tải `A7C-LUT-Studio-Pro.exe`
1. Tải **`A7C-LUT-Studio-Pro.exe`** từ mục **[Releases](https://github.com/tinthien7918/sony-a7c-fw202-open-plugin/releases)** (kiểm tra mã SHA-256 trong `SHA256SUMS.txt`).
2. *Lưu ý:* Vì đây là phần mềm mã nguồn mở cộng đồng chưa ký chứng chỉ thương mại, Windows SmartScreen có thể hiện *"Windows protected your PC"* → bấm **More info → Run anyway** (hoặc tự chạy từ mã nguồn: `python a7c-lut-studio/desktop_app.py`).

#### Bước 2: Cài Mod lần đầu (Kiểu 1 hoặc Kiểu 2 — chỉ cần làm 1 lần)
*Lưu ý: Cắm cáp USB để cài Mod (Kiểu 1, Kiểu 2 hoặc Về zin) cần driver **Zadig (`libusb-win32`)** để gửi lệnh USB Service Mode.*
1. Cắm cáp USB từ máy ảnh α7C (đang bật nguồn, chế độ **Mass Storage**) vào PC.
2. Tải & mở **[Zadig](https://zadig.akeo.ie/)** → menu **Options → List All Devices** → chọn **`ILCE-7C`** (USB ID `054C:0D29`) → chọn driver **`libusb-win32`** → bấm **Replace Driver**.
3. Mở **`A7C-LUT-Studio-Pro.exe`**, kéo xuống mục **🛠️ 2. Cài đặt phần mềm Mod**:
   - Muốn **chạy thử an toàn tuyệt đối (0% ghi Flash)**: bấm **`🧪 Kiểu 1: Chạy thử trên RAM`**.
   - Muốn **dùng lâu dài, rút pin không mất**: bấm **`⚡ Kiểu 2: Cài Auto-Boot`** → xác nhận → đợi 5–10 giây (app tự động sao lưu vào `Documents\A7C-LUT-Studio-Backup\`) → thấy báo thành công thì rút cáp, tắt máy, tháo pin 10 giây rồi lắp lại (đợi 4–5 giây Mod tự nạp).
4. **Sau khi cài xong Kiểu 2 (khuyên dùng):** Mở **Device Manager → libusb-win32 USB Devices → chuột phải `ILCE-7C` → Uninstall device** (tick *Attempt to remove the driver*) rồi rút cáp cắm lại. Từ giờ cắm máy ảnh vào PC sẽ nhận ổ đĩa thẻ nhớ bình thường để nạp màu LUT **không cần driver**!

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
- **Tắt tạm thời ngay trên máy ảnh (không cần PC):** Chỉ cần vào cài đặt máy ảnh tắt **`Bluetooth Function = OFF`** (hoặc bật **`Airplane Mode = ON`**) rồi tắt máy / tháo pin 10 giây — Auto-Boot sẽ không kích hoạt và máy ảnh khởi động **100% zin**. Khi nào muốn bật lại Mod chỉ cần mở **`Bluetooth = ON`**!

---


---

## 🔌 Firmware 2.03 (`39119_08.2026013101`) Setup Guide / Hướng dẫn cài đặt từ A đến Z cho FW 2.03

Because Sony disabled standard USB FileControl on FW 2.03, `A7C-LUT-Studio-Pro.exe` keeps the public release clean and automatically loads an external transport plugin from a local `plugins/` folder placed next to the `.exe`.

### 🇻🇳 Các bước cài đặt chi tiết cho Sony α7C FW 2.03
1. **Chuẩn bị trên máy ảnh**: Vào `Menu → Setup → Version` kiểm tra đúng **Ver. 2.03**, bật **Bluetooth Function = ON**, tắt **Airplane Mode = OFF**, đặt **USB Connection = Mass Storage**, pin > 50%.
2. **Tạo thư mục `plugins` cạnh file `.exe`**:
   - Tải **`A7C-LUT-Studio-Pro.exe`** từ mục **[Releases](https://github.com)** vào một thư mục riêng (ví dụ `D:\A7C-Studio\`), tạo thư mục con **`plugins\fw203_vendor\`**.
   - Tải thư mục `pmca` từ **[`ma1co/Sony-PMCA-RE`](https://github.com)** chép vào `plugins\fw203_vendor\pmca\`.
   - Tải `jiritsu_lib.py`, `cam.py`, `camdata.py` và thư mục `payload` từ **[`nolan2628/Sony-ZVE-10-Camtool`](https://github.com)** chép vào `plugins\fw203_vendor\`.
   - Tạo một file mới tên là **`fw203_usb_adapter.py`** bên trong thư mục **`plugins\`** và dán nguyên đoạn code cầu nối dưới đây vào:

```python
import os
import sys
from pathlib import Path

VENDOR_DIR = Path(__file__).resolve().parent / "fw203_vendor"
os.environ["PMCA_ROOT"] = str(VENDOR_DIR)
if str(VENDOR_DIR) not in sys.path:
    sys.path.insert(0, str(VENDOR_DIR))

import jiritsu_lib
import cam

class A7CFW203UsbTransport:
    def __init__(self, msc_pid: int = 0x0D29):
        import importlib
        importlib.reload(jiritsu_lib)
        importlib.reload(cam)
        jiritsu_lib.MSC_PID = msc_pid
        self.jit = cam.C()

    def run_sh(self, cmd: str) -> tuple[int, str]:
        code, output = cam.sh(cmd)
        return int(code), str(output)

    def write_ram_file(self, remote_path: str, data: bytes) -> None:
        cam.sh(f"rm -f {remote_path}")
        if not data:
            cam.sh(f": > {remote_path}")
            return
        for off in range(0, len(data), 12288):
            cam.write("/tmp/jiritsu/up.bin", data[off:off + 12288])
            cam.sh(f"cat /tmp/jiritsu/up.bin >> {remote_path}")
        cam.sh("rm -f /tmp/jiritsu/up.bin")

    def read_file(self, remote_path: str) -> bytes:
        st, data = cam.read(remote_path)
        if st == 1 and data is not None:
            return bytes(data)
        cam.sh(f"cp {remote_path} /tmp/jiritsu/rd_full.bin 2>/dev/null")
        out, idx = bytearray(), 0
        while True:
            cam.sh(f"dd if=/tmp/jiritsu/rd_full.bin of=/tmp/jiritsu/rd_part.bin bs=16384 skip={idx} count=1 2>/dev/null")
            st2, chunk = cam.read("/tmp/jiritsu/rd_part.bin")
            if st2 != 1 or not chunk:
                break
            out.extend(chunk)
            if len(chunk) < 16384:
                break
            idx += 1
        cam.sh("rm -f /tmp/jiritsu/rd_full.bin /tmp/jiritsu/rd_part.bin")
        return bytes(out)
```
3. **Cài driver & Kích hoạt Mod**:
   - Cài driver `libusb-win32` qua **Zadig** cho `ILCE-7C` (`054C:0D29`).
   - Mở **`A7C-LUT-Studio-Pro.exe`** → chọn **`FW 2.03`** → bấm **⚡ Cài Auto-Boot (Rút pin không mất)**.
   - Sau khi báo thành công, rút cáp USB, **tháo pin máy ảnh 10 giây** rồi lắp lại và bật nguồn.

## 🛠️ Troubleshooting & Known Fixes / Xử lý lỗi thường gặp (EN & VI)

| Symptom / Hiện tượng | Root Cause / Nguyên nhân | Fix / Cách khắc phục |
| :--- | :--- | :--- |
| **`Kernel load err` when tapping `Import` in LookPicker** | `zvc_fl4.ko` was not yet loaded (or `im.elf`/RTOS ISP was still warm-booted without a full battery pull). | Ensure `zvc_fl4` is included in `/setting/a7c_boot/sd/a7c_boot/`, then **unplug USB and pull the battery for 10s** (hard power cycle) so `a7c_bootd.elf` (`pin_to_cpu0`) loads `zvc_fl4.ko` cleanly on boot. |
| **`'NoneType' object has no attribute 'sequence'`** | Stale USB Service Mode session or collision with background USB polling. | Unplug USB, **pull battery for 10s**, restart the desktop app (v1.2+ auto-pauses 2s USB polling during actions & disposes PyUSB handles). |
| **SD `/ZVC/*.BIN` not appearing in `Scan`** | Filename longer than 8.3 (e.g. `18_pro_films.bin`). Sony `PrFILE` only lists strict 8.3 names. | Use A7C LUT Studio's 1-Click Save (auto-formats to `XXXXXXXX.BIN`, e.g. `FILMS18.BIN`). |
| **`'charmap' codec can't encode characters`** | Windows `--windowed` Python default `cp1252` console encoding. | Run with UTF-8 mode (`--python-option utf8` / updated `desktop_app.py`). |
| **App still shows `Stock Windows` driver** | Camera is using Windows Mass Storage driver (good for LUTs, not Service Mode). | Install `libusb-win32` via **Zadig** for `ILCE-7C` (`054C:0D29` & `054C:0336`) when installing/uninstalling mods; uninstall Zadig afterward for LUTs. |

---

### Option B: Build Firmware 2.02 Mods from Source
Requires `arm-none-eabi-gcc` (Cortex-A5, `-mfpu=vfpv3-d16 -mfloat-abi=softfp`) and Python 3.11+:
```bash
python build_fw202.py
python build_a7c_boot_fw202.py
```

---

## 📄 License

MIT License — see [`LICENSE`](LICENSE).
