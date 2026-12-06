#!/usr/bin/env python3
"""Native Windows desktop app for A7C LUT Studio with 1-Click SD Copy & 1-Click Sony A7C FW 2.02 USB Push."""
from __future__ import annotations

import base64
import ctypes.util
import functools
import http.server
import os
import re
import string
import struct
import sys
import threading
import time
import types
import warnings
from pathlib import Path

import webview

_WINDOW = None

EXPECTED_VER = b"39119_07.2025061901"
EXPECTED_KERNEL = "3.0.27_nl-rt106"
FILE_CONTROL = 0xFF01
FILE_CONTROL_WRITE = 1
FILE_CONTROL_READ = 2
TERMINAL_OUTPUT_LIMIT = 512 * 1024


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def get_web_dir() -> Path:
    base = get_base_dir()
    return (base / "web") if (base / "web").is_dir() else base


def get_payload_dir() -> Path:
    base = get_base_dir()
    if (base / "a7c_payloads").is_dir():
        return base / "a7c_payloads"
    return base.parent / "fw202_build"


def get_vendor_usb_dir() -> Path:
    base = get_base_dir()
    if (base / "vendor_usb").is_dir():
        return base / "vendor_usb"
    return base.parent / "sony-a7c-open-plugin-main" / "release" / "beta-stage1-ram" / "vendor_usb"


def _stub_unused_pmca() -> None:
    for mod_name in (
        "axmlparserpy",
        "axmlparserpy.axmlprinter",
        "asn1crypto",
        "asn1crypto.cms",
        "yaml",
        "tlslite",
        "tlslite.api",
        "pmca.apk",
        "pmca.appstore",
        "pmca.marketserver",
        "pmca.marketserver.server",
    ):
        if mod_name not in sys.modules:
            m = types.ModuleType(mod_name)
            if mod_name == "axmlparserpy.axmlprinter":
                m.AXMLPrinter = object
            elif mod_name == "asn1crypto.cms":
                m.ContentInfo = object
            elif mod_name in ("pmca.apk", "pmca.appstore", "pmca.marketserver.server"):
                m.__all__ = []
            sys.modules[mod_name] = m


def _configure_libusb0() -> None:
    candidates = [
        os.environ.get("LIBUSB0_PATH", ""),
        r"C:\Windows\System32\libusb0.dll",
        r"C:\Windows\SysWOW64\libusb0.dll",
    ]
    lib0 = next((c for c in candidates if c and Path(c).is_file()), None)
    if lib0:
        orig_find = ctypes.util.find_library

        def _find(name: str):
            base = name.removesuffix(".dll")
            if base in ("usb-0.1", "libusb0", "usb"):
                return lib0
            return orig_find(name)

        ctypes.util.find_library = _find


def _read_fc(camera, path: str) -> bytes:
    name = path.encode("ascii")
    name += b"\x00" * (4 - len(name) % 4)
    payload = struct.pack("<HH", FILE_CONTROL_READ, len(name)) + name
    resp, data = camera.dev.sendSenserPacket(FILE_CONTROL, payload, None)
    if resp not in (0, 1) or data is None:
        raise RuntimeError(f"FileControl READ failed for {path}: resp={resp!r}")
    return bytes(data)


def _write_verify_ram(camera, dest: str, data: bytes) -> None:
    if not dest.startswith("/tmp_bt/"):
        raise ValueError(f"Refusing write outside /tmp_bt/: {dest}")
    name = dest.encode("ascii")
    name += b"\x00" * (4 - len(name) % 4)
    payload = struct.pack("<HH", FILE_CONTROL_WRITE, len(name)) + name + data
    resp, _ = camera.dev.sendSenserPacket(FILE_CONTROL, payload, None)
    if resp not in (0, 1):
        raise RuntimeError(f"FileControl WRITE failed for {dest}: resp={resp!r}")
    rb = _read_fc(camera, dest)
    if rb != data:
        raise RuntimeError(f"Readback mismatch for {dest}")


def _drain(dev, seconds: float = 0.7) -> None:
    dl = time.monotonic() + seconds
    while time.monotonic() < dl:
        dev.readTerminal()


def _exec_sh(dev, tag: str, cmd: str, timeout: float = 25.0) -> dict:
    nonce = f"{tag}_{time.monotonic_ns()}"
    bt = f"__S_B_{nonce}__"
    dt = f"__S_D_{nonce}__"
    framed = f'echo ""; echo "{bt}"; {cmd}; rc=$?; echo ""; echo "{dt}:$rc"\n'
    dev.writeTerminal(framed.encode("ascii"))
    dl = time.monotonic() + timeout
    raw = bytearray()
    bre = re.compile(rb"(?:^|\n)" + re.escape(bt.encode("ascii")) + rb"\r?\n")
    dre = re.compile(rb"(?:^|\n)" + re.escape(dt.encode("ascii")) + rb":(\d+)\r?(?:\n|$)")
    while time.monotonic() < dl:
        ch = dev.readTerminal()
        if ch:
            raw.extend(ch)
        if len(raw) > TERMINAL_OUTPUT_LIMIT:
            raise RuntimeError(f"Terminal limit exceeded: {tag}")
        mb = bre.search(bytes(raw))
        if mb:
            md = dre.search(bytes(raw), mb.end())
            if md:
                out = bytes(raw[mb.end() : md.start()]).decode("utf-8", errors="replace").replace("\r\n", "\n")
                return {"exit_code": int(md.group(1)), "output": out.strip()}
    raise TimeoutError(f"Timeout waiting for {tag}")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def _detect_sd_drives() -> list[dict]:
    """Detect camera SD cards and removable drives on Windows (prioritizing Sony/DCIM markers)."""
    DRIVE_REMOVABLE = 2
    camera_drives: list[dict] = []
    removable_drives: list[dict] = []
    k32 = ctypes.windll.kernel32 if os.name == "nt" else None

    for letter in string.ascii_uppercase:
        if letter in ("A", "B", "C"):
            continue
        root_str = f"{letter}:\\"
        root = Path(root_str)
        drive_type = k32.GetDriveTypeW(root_str) if k32 else 0
        if drive_type <= 1:  # DRIVE_UNKNOWN or DRIVE_NO_ROOT_DIR
            continue
        try:
            if not os.path.exists(root_str):
                continue
        except OSError:
            continue

        label = ""
        if k32:
            try:
                buf = ctypes.create_unicode_buffer(261)
                if k32.GetVolumeInformationW(root_str, buf, 261, None, None, None, None, 0):
                    label = buf.value.strip()
            except Exception:
                pass

        is_cam = False
        try:
            if (
                (root / "DCIM").is_dir()
                or (root / "PRIVATE" / "SONY").is_dir()
                or (root / "M4ROOT").is_dir()
                or (root / "AVF_INFO").is_dir()
                or (root / "ZVC").is_dir()
            ):
                is_cam = True
        except OSError:
            pass

        if is_cam:
            tag = f"{root_str} ({label or 'Sony SD'})"
            camera_drives.append({"path": root_str, "label": tag, "is_camera": True})
        elif drive_type == DRIVE_REMOVABLE:
            tag = f"{root_str} ({label or 'Removable SD/USB'})"
            removable_drives.append({"path": root_str, "label": tag, "is_camera": False})

    return camera_drives + removable_drives


class DesktopApi:
    def scan_devices(self) -> dict:
        """Fast read-only scan for Sony SD cards / removable drives and Sony A7C USB (054C:0D29 / 054C:0336)."""
        detected = _detect_sd_drives()
        sd_drives = [d["label"] for d in detected]

        cam_status = "not_found"
        cam_detail = "Chưa thấy máy ảnh (054C)"
        try:
            _configure_libusb0()
            import usb.core
            import usb.backend.libusb0 as libusb0

            be = libusb0.get_backend()
            if be is None:
                cam_status = "no_driver"
                cam_detail = "Chưa có libusb0.dll (cần cài Zadig libusb-win32)"
            else:
                devs = list(usb.core.find(find_all=True, idVendor=0x054C, backend=be) or [])
                pids = [f"{d.idProduct:04X}" for d in devs]
                if "0336" in pids:
                    cam_status = "service"
                    cam_detail = "Sony A7C — Service Mode (054C:0336)"
                elif "0D29" in pids:
                    cam_status = "msc"
                    cam_detail = "Sony A7C — Mass Storage (054C:0D29)"
                elif pids:
                    cam_status = "other"
                    cam_detail = f"Sony USB khác (054C:{','.join(pids)})"
        except Exception as exc:
            cam_status = "error"
            cam_detail = str(exc)

        return {
            "ok": True,
            "sd_drives": sd_drives,
            "cam_status": cam_status,
            "cam_detail": cam_detail,
        }

    def save_bin(self, suggested_name: str, b64_data: str) -> dict:
        if not _WINDOW:
            return {"ok": False, "error": "Window not ready"}
        dialog_type = getattr(webview, "SAVE_DIALOG", None)
        if dialog_type is None and hasattr(webview, "FileDialog"):
            dialog_type = webview.FileDialog.SAVE
        path = _WINDOW.create_file_dialog(
            dialog_type,
            save_filename=suggested_name,
            file_types=("Sony A7C ZVLOOK01 Bundle (*.bin)", "All files (*.*)"),
        )
        if not path:
            return {"ok": False, "cancelled": True}
        out_path = Path(path[0] if isinstance(path, (list, tuple)) else path)
        if out_path.suffix.lower() != ".bin":
            out_path = out_path.with_suffix(".bin")
        raw = base64.b64decode(b64_data)
        out_path.write_bytes(raw)
        return {"ok": True, "path": str(out_path), "bytes": len(raw)}

    def save_to_sd(self, suggested_name: str, b64_data: str) -> dict:
        """Auto-detect camera SD card or removable drive, or prompt user to pick SD folder."""
        detected = _detect_sd_drives()
        sd_root = Path(detected[0]["path"]) if detected else None
        if sd_root is None:
            # Fallback: let user pick their SD card drive/folder directly!
            if _WINDOW:
                folder_dlg = getattr(webview, "FOLDER_DIALOG", None)
                if folder_dlg is None and hasattr(webview, "FileDialog"):
                    folder_dlg = webview.FileDialog.FOLDER
                picked = _WINDOW.create_file_dialog(folder_dlg)
                if picked:
                    sd_root = Path(picked[0] if isinstance(picked, (list, tuple)) else picked)
        if sd_root is None:
            return {
                "ok": False,
                "error": "Không thấy ổ đĩa thẻ SD (nếu đang cắm cáp máy ảnh qua Zadig thì dùng nút Nạp USB ở dưới, hoặc cắm thẻ SD vào đầu đọc thẻ).",
            }
        stem = Path(suggested_name).stem
        clean_stem = re.sub(r"[^A-Za-z0-9_]+", "", stem).upper()[:8] or "FILMS18"
        clean_name = f"{clean_stem}.BIN"
        zvc_dir = sd_root if sd_root.name.upper() == "ZVC" else (sd_root / "ZVC")
        zvc_dir.mkdir(parents=True, exist_ok=True)
        out_path = zvc_dir / clean_name
        raw = base64.b64decode(b64_data)
        out_path.write_bytes(raw)
        return {"ok": True, "path": str(out_path), "filename": clean_name, "bytes": len(raw)}

    def list_sd_packs(self) -> dict:
        """Scan /ZVC/*.bin on detected Sony A7C / SD card and decode look names inside each pack."""
        detected = _detect_sd_drives()
        if not detected:
            return {"ok": True, "drive": None, "packs": []}
        sd_root = Path(detected[0]["path"])
        zvc_dir = sd_root / "ZVC"
        if not zvc_dir.is_dir():
            return {"ok": True, "drive": detected[0]["label"], "zvc_dir": str(zvc_dir), "packs": []}

        packs = []
        for entry in sorted(zvc_dir.iterdir(), key=lambda p: p.name.lower()):
            if not entry.is_file() or entry.suffix.lower() != ".bin":
                continue
            raw = entry.read_bytes()
            item = {
                "name": entry.name,
                "path": str(entry),
                "bytes": len(raw),
                "valid": False,
                "count": 0,
                "looks": [],
                "warn_long_name": len(entry.stem) > 8,
            }
            if len(raw) >= 20 + 2156 + 4 and raw[:8] == b"ZVLOOK01":
                ver, count, rsz = struct.unpack_from("<III", raw, 8)
                if ver == 1 and rsz == 2156 and 1 <= count <= 18 and len(raw) == 20 + count * 2156 + 4:
                    names = []
                    for i in range(count):
                        off = 20 + i * 2156
                        name_raw = raw[off + 32 : off + 96].split(b"\x00", 1)[0]
                        id_raw = raw[off : off + 32].split(b"\x00", 1)[0]
                        nm = name_raw.decode("utf-8", "replace").strip() or id_raw.decode("utf-8", "replace").strip()
                        names.append(nm or f"Look {i + 1}")
                    item["valid"] = True
                    item["count"] = count
                    item["looks"] = names
            packs.append(item)
        return {"ok": True, "drive": detected[0]["label"], "zvc_dir": str(zvc_dir), "packs": packs}

    def read_sd_pack(self, filename: str) -> dict:
        """Read a .bin pack from /ZVC/ on detected SD card so user can edit looks in A7C LUT Studio."""
        detected = _detect_sd_drives()
        if not detected:
            return {"ok": False, "error": "Chưa thấy thẻ SD / máy ảnh A7C."}
        safe = Path(filename).name
        target = Path(detected[0]["path"]) / "ZVC" / safe
        if not target.is_file() or target.suffix.lower() != ".bin":
            return {"ok": False, "error": f"Không tìm thấy file {safe} trong /ZVC/."}
        raw = target.read_bytes()
        return {"ok": True, "filename": safe, "bytes": len(raw), "b64": base64.b64encode(raw).decode("ascii")}

    def delete_sd_pack(self, filename: str) -> dict:
        """Delete a .bin pack from /ZVC/ on detected SD card."""
        detected = _detect_sd_drives()
        if not detected:
            return {"ok": False, "error": "Chưa thấy thẻ SD / máy ảnh A7C."}
        safe = Path(filename).name
        target = Path(detected[0]["path"]) / "ZVC" / safe
        if not target.is_file() or target.suffix.lower() != ".bin":
            return {"ok": False, "error": f"Không tìm thấy file {safe} trong /ZVC/."}
        target.unlink()
        return {"ok": True, "filename": safe}

    def _find_payload(self, flat_name: str, dev_rel: str) -> Path:
        pdir = get_payload_dir()
        p1 = pdir / flat_name
        if p1.is_file():
            return p1
        p2 = pdir / dev_rel
        if p2.is_file():
            return p2
        p3 = get_base_dir().parent / "sony-a7c-open-plugin-main" / "release" / "beta-stage1-ram" / "payloads" / "03_lut_kernel" / flat_name
        if p3.is_file():
            return p3
        raise FileNotFoundError(f"Thiếu file payload: {flat_name}")

    def push_to_camera_usb(self, suggested_name: str, b64_data: str) -> dict:
        """Type 1: 1-Click Pure-RAM deploy (mlv2 + MenuTouchFull + MenuA7C2 + LookPicker + zvc_fl4_fw202) + upload .bin to /tmp_bt/ZVC/."""
        try:
            raw_bin = base64.b64decode(b64_data)
            stem = Path(suggested_name).stem
            clean_stem = re.sub(r"[^A-Za-z0-9_]+", "", stem).upper()[:8] or "FILMS18"
            clean_name = f"{clean_stem}.BIN"

            payload_files = [
                (self._find_payload("mlv2_guard_compact.elf", "mlv2/mlv2_guard_compact.elf"), "/tmp_bt/mlv2_guard"),
                (self._find_payload("mlv2.req", "mlv2/mlv2.req"), "/tmp_bt/mlv2.req"),
                (self._find_payload("core.bin", "mlv2/core.bin"), "/tmp_bt/mlv2/core.bin"),
                (self._find_payload("MenuTouchFull.mod", "menu_touch_full/MenuTouchFull.mod"), "/tmp_bt/mods/MenuTouchFull.mod"),
                (self._find_payload("MenuA7C2.mod", "menu_a7c2/MenuA7C2.mod"), "/tmp_bt/mods/MenuA7C2.mod"),
                (self._find_payload("LookPicker.mod", "look_picker/LookPicker.mod"), "/tmp_bt/mods/LookPicker.mod"),
                (self._find_payload("zvc_fl4_fw202.ko", "zvc_fl4_fw202.ko"), "/tmp_bt/zvc_fl4.ko"),
                (self._find_payload("zvc_ctl.elf", "zvc_ctl.elf"), "/tmp_bt/zvc_ctl"),
            ]

            _configure_libusb0()
            _stub_unused_pmca()
            vdir = str(get_vendor_usb_dir())
            if vdir not in sys.path:
                sys.path.insert(0, vdir)
            warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
            from pmca.commands.usb import senserShellCommand
            import zve10_senser

            info = {"connected": False, "installed_now": False}

            def _on_camera(camera):
                info["connected"] = True
                ver = _read_fc(camera, "/version.txt").rstrip(b"\r\n\x00")
                if ver != EXPECTED_VER:
                    raise RuntimeError(f"Sai firmware! Chỉ hỗ trợ A7C Ver. 2.02 (máy báo: {ver.decode('ascii', 'replace')})")

                camera.setTerminalEnable(True)
                try:
                    _drain(camera.dev, 0.7)
                    mounts = _exec_sh(camera.dev, "m", "grep /tmp_bt /proc/mounts || true")["output"]
                    if not re.search(r"\s/tmp_bt\s+tmpfs\s+rw[, ]", mounts):
                        raise RuntimeError("Chưa thấy /tmp_bt! Hãy bật Bluetooth = ON và tắt Airplane Mode trên máy ảnh rồi cắm lại.")

                    _exec_sh(camera.dev, "mk", "busybox mkdir -p /tmp_bt/mlv2 /tmp_bt/mods /tmp_bt/ZVC")
                    for src, dest in payload_files:
                        _write_verify_ram(camera, dest, src.read_bytes())
                    _write_verify_ram(camera, f"/tmp_bt/ZVC/{clean_name}", raw_bin)
                    _exec_sh(camera.dev, "ch", "busybox chmod 700 /tmp_bt/mlv2_guard /tmp_bt/zvc_ctl")

                    ins = _exec_sh(
                        camera.dev,
                        "ins",
                        "(grep -q '^zvc_fl4 ' /proc/modules || insmod /tmp_bt/zvc_fl4.ko) 2>&1; echo RC=$?",
                    )
                    if "RC=0" not in ins["output"]:
                        raise RuntimeError(f"Không nạp được zvc_fl4.ko: {ins['output']}")

                    _exec_sh(camera.dev, "zl", "/tmp_bt/zvc_ctl load")

                    chk = _exec_sh(camera.dev, "chk", "/tmp_bt/mlv2_guard check /tmp_bt/mlv2.req")
                    if "MLV2_RESULT=0" not in chk["output"]:
                        raise RuntimeError(f"mlv2_guard check lỗi: {chk['output']}")
                    if "STATE hooks=stock" in chk["output"]:
                        time.sleep(0.8)
                        inst = _exec_sh(
                            camera.dev,
                            "inst",
                            "/tmp_bt/mlv2_guard install /tmp_bt/mlv2.req > /tmp_bt/mlv2_install.log 2>&1; rc=$?; echo INSTALL_RC=$rc",
                            timeout=120.0,
                        )
                        if "INSTALL_RC=0" not in inst["output"]:
                            raise RuntimeError(f"mlv2_guard install lỗi: {inst['output']}")
                        info["installed_now"] = True
                    else:
                        _write_verify_ram(camera, "/tmp_bt/mlv2/reload", b"MenuA7C2.mod\n")
                finally:
                    try:
                        camera.setTerminalEnable(False)
                    except Exception:
                        pass

            if os.name == "nt":
                zve10_senser.install("length")
            senserShellCommand(driverName="libusb", complete=_on_camera)

            if not info["connected"]:
                return {
                    "ok": False,
                    "error": "Không tìm thấy máy ảnh Sony A7C! Kiểm tra cáp USB, bật máy (Mass Storage) và đã cài driver Zadig libusb-win32.",
                }
            return {
                "ok": True,
                "pack": f"/tmp_bt/ZVC/{clean_name}",
                "bytes": len(raw_bin),
                "installed_now": info["installed_now"],
            }
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def install_auto_boot(self) -> dict:
        """Type 2: Install Stage 2.3 WBI-safe Auto-Boot (/setting/a7c_boot + /etc/ld.so.preload) with mandatory pre-flash backup."""
        try:
            preload_bytes = self._find_payload("a7c_preload.so", "boot_a7c_fw202/a7c_preload.so").read_bytes()
            bootd_bytes = self._find_payload("a7c_bootd.elf", "boot_a7c_fw202/a7c_bootd.elf").read_bytes()
            if EXPECTED_VER not in preload_bytes or EXPECTED_VER not in bootd_bytes:
                raise RuntimeError("Lỗi kiểm tra phiên bản FW 2.02 trong file a7c_preload.so / a7c_bootd.elf!")

            payload_map = [
                (self._find_payload("core.bin", "mlv2/core.bin"), "a7c_boot/core.bin"),
                (self._find_payload("mlv2.req", "mlv2/mlv2.req"), "a7c_boot/mlv2.req"),
                (self._find_payload("mlv2_guard_compact.elf", "mlv2/mlv2_guard_compact.elf"), "a7c_boot/mlv2_guard"),
                (self._find_payload("zvc_fl4_fw202.ko", "zvc_fl4_fw202.ko"), "a7c_boot/zvc_fl4.ko"),
                (self._find_payload("MenuTouchFull.mod", "menu_touch_full/MenuTouchFull.mod"), "mods/MenuTouchFull.mod"),
                (self._find_payload("MenuA7C2.mod", "menu_a7c2/MenuA7C2.mod"), "mods/MenuA7C2.mod"),
                (self._find_payload("LookPicker.mod", "look_picker/LookPicker.mod"), "mods/LookPicker.mod"),
            ]

            _configure_libusb0()
            _stub_unused_pmca()
            vdir = str(get_vendor_usb_dir())
            if vdir not in sys.path:
                sys.path.insert(0, vdir)
            warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
            from pmca.commands.usb import senserShellCommand
            import zve10_senser

            info = {"connected": False, "backup_dir": ""}

            def _on_camera(camera):
                info["connected"] = True
                ver = _read_fc(camera, "/version.txt").rstrip(b"\r\n\x00")
                if ver != EXPECTED_VER:
                    raise RuntimeError(f"Sai firmware! Chỉ hỗ trợ A7C Ver. 2.02 (máy báo: {ver.decode('ascii', 'replace')})")

                camera.setTerminalEnable(True)
                try:
                    _drain(camera.dev, 0.7)
                    mounts = _exec_sh(camera.dev, "m", "grep /tmp_bt /proc/mounts || true")["output"]
                    if not re.search(r"\s/tmp_bt\s+tmpfs\s+rw[, ]", mounts):
                        raise RuntimeError("Chưa thấy /tmp_bt! Hãy bật Bluetooth = ON và tắt Airplane Mode trên máy ảnh rồi cắm lại.")

                    # Mandatory read-only backup BEFORE any flash write
                    ts = time.strftime("%Y%m%d_%H%M%S")
                    bdir = Path.home() / "Documents" / "A7C-LUT-Studio-Backup" / f"fw202_{ts}"
                    bdir.mkdir(parents=True, exist_ok=True)
                    (bdir / "version.txt").write_bytes(ver + b"\n")
                    (bdir / "mounts.txt").write_text(_exec_sh(camera.dev, "bm", "cat /proc/mounts")["output"] + "\n", encoding="utf-8")
                    (bdir / "ld_so_preload_before.txt").write_text(
                        _exec_sh(camera.dev, "bp", "cat /etc/ld.so.preload 2>/dev/null || echo NONE")["output"] + "\n",
                        encoding="utf-8",
                    )
                    (bdir / "setting_ls_before.txt").write_text(
                        _exec_sh(camera.dev, "bs", "ls -la /setting")["output"] + "\n",
                        encoding="utf-8",
                    )
                    info["backup_dir"] = str(bdir)

                    # Stage & verify all files in /tmp_bt/sd_stage/ first
                    _exec_sh(
                        camera.dev,
                        "mk",
                        "busybox mkdir -p /tmp_bt/sd_stage/a7c_boot /tmp_bt/sd_stage/mods "
                        "/setting/a7c_boot/sd/a7c_boot /setting/a7c_boot/sd/mods",
                    )
                    _write_verify_ram(camera, "/tmp_bt/sd_stage/a7c_preload.so", preload_bytes)
                    _write_verify_ram(camera, "/tmp_bt/sd_stage/a7c_bootd.elf", bootd_bytes)
                    _write_verify_ram(camera, "/tmp_bt/sd_stage/ld.so.preload", b"/setting/a7c_boot/a7c_preload.so\n")
                    for src_path, rel_dst in payload_map:
                        _write_verify_ram(camera, f"/tmp_bt/sd_stage/{rel_dst}", src_path.read_bytes())

                    # Copy to /setting/a7c_boot/, chmod, sync, then write /etc/ld.so.preload LAST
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
                        "cat /etc/ld.so.preload && echo INSTALL_OK",
                        timeout=60.0,
                    )["output"]
                    if "INSTALL_OK" not in chk:
                        raise RuntimeError(f"Cài Auto-Boot thất bại: {chk}")
                finally:
                    try:
                        camera.setTerminalEnable(False)
                    except Exception:
                        pass

            if os.name == "nt":
                zve10_senser.install("length")
            senserShellCommand(driverName="libusb", complete=_on_camera)

            if not info["connected"]:
                return {
                    "ok": False,
                    "error": "Không tìm thấy máy ảnh Sony A7C! Kiểm tra cáp USB, bật máy (Mass Storage) và đã cài driver Zadig libusb-win32.",
                }
            return {"ok": True, "backup_dir": info["backup_dir"]}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def uninstall_auto_boot(self) -> dict:
        """Restore Stock (Về zin 100%): cleanly remove /etc/ld.so.preload and /setting/a7c_boot."""
        try:
            _configure_libusb0()
            _stub_unused_pmca()
            vdir = str(get_vendor_usb_dir())
            if vdir not in sys.path:
                sys.path.insert(0, vdir)
            warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pmca\..*")
            from pmca.commands.usb import senserShellCommand
            import zve10_senser

            info = {"connected": False}

            def _on_camera(camera):
                info["connected"] = True
                ver = _read_fc(camera, "/version.txt").rstrip(b"\r\n\x00")
                if ver != EXPECTED_VER:
                    raise RuntimeError(f"Sai firmware! Chỉ hỗ trợ A7C Ver. 2.02 (máy báo: {ver.decode('ascii', 'replace')})")

                camera.setTerminalEnable(True)
                try:
                    _drain(camera.dev, 0.7)
                    out = _exec_sh(
                        camera.dev,
                        "un",
                        "busybox rm -rf /etc/ld.so.preload /setting/a7c_boot; sync; echo UNINSTALL_OK",
                        timeout=30.0,
                    )["output"]
                    if "UNINSTALL_OK" not in out:
                        raise RuntimeError(f"Gỡ Auto-Boot thất bại: {out}")
                finally:
                    try:
                        camera.setTerminalEnable(False)
                    except Exception:
                        pass

            if os.name == "nt":
                zve10_senser.install("length")
            senserShellCommand(driverName="libusb", complete=_on_camera)

            if not info["connected"]:
                return {
                    "ok": False,
                    "error": "Không tìm thấy máy ảnh Sony A7C! Kiểm tra cáp USB, bật máy (Mass Storage) và đã cài driver Zadig libusb-win32.",
                }
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}


def _apply_win32_icon(ico_path: Path, title: str = "A7C LUT Studio") -> None:
    """Force-apply app.ico to both window titlebar and Windows taskbar via Win32 WM_SETICON."""
    if os.name != "nt" or not ico_path.is_file():
        return
    try:
        user32 = ctypes.windll.user32
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        LR_DEFAULTSIZE = 0x0040
        WM_SETICON = 0x0080
        ICON_SMALL = 0
        ICON_BIG = 1
        hicon_big = user32.LoadImageW(0, str(ico_path), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
        hicon_small = user32.LoadImageW(0, str(ico_path), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        if not hicon_big:
            hicon_big = user32.LoadImageW(0, str(ico_path), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
        if not hicon_small:
            hicon_small = hicon_big
        for _ in range(30):
            hwnd = user32.FindWindowW(None, title)
            if hwnd:
                if hicon_big:
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_big)
                if hicon_small:
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
                break
            time.sleep(0.15)
    except Exception:
        pass


def main() -> None:
    global _WINDOW
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("A7C.LUTStudio.Pro.1")
        except Exception:
            pass

    web_dir = get_web_dir()
    ico_path = web_dir / "app.ico"
    handler = functools.partial(QuietHandler, directory=str(web_dir))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    api = DesktopApi()
    _WINDOW = webview.create_window(
        "A7C LUT Studio",
        url=f"http://127.0.0.1:{port}/index.html",
        width=1300,
        height=840,
        min_size=(960, 640),
        background_color="#0b0d12",
        js_api=api,
    )
    if ico_path.is_file():
        threading.Thread(target=_apply_win32_icon, args=(ico_path, "A7C LUT Studio"), daemon=True).start()
    try:
        if ico_path.is_file():
            try:
                webview.start(debug=False, icon=str(ico_path))
            except TypeError:
                webview.start(debug=False)
        else:
            webview.start(debug=False)
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
