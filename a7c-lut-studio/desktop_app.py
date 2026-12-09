#!/usr/bin/env python3
"""Native Windows desktop app for A7C LUT Studio with 1-Click SD Copy & Sony A7C USB Support."""
from __future__ import annotations

import base64
import builtins as _builtins
import ctypes.util
import functools
import http.server
import io
import os
import re
import string
import struct
import sys
import threading
import time
import types
import warnings
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any, Callable, Optional

# Ensure UTF-8 stdout/stderr & safe print on Windows (prevents 'charmap' codec UnicodeEncodeError)
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is None:
        setattr(sys, _stream_name, io.TextIOWrapper(open(os.devnull, "wb"), encoding="utf-8", errors="replace"))
    elif hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

_orig_print = _builtins.print


def _safe_print(*args, **kwargs):
    try:
        _orig_print(*args, **kwargs)
    except Exception:
        try:
            clean = [str(a).encode("ascii", "replace").decode("ascii") for a in args]
            _orig_print(*clean, **kwargs)
        except Exception:
            pass


_builtins.print = _safe_print

import webview

from fw203_manager import EXPECTED_FW203_VER, FW203Deployer

_WINDOW = None
_FW203_TRANSPORT_FACTORY: Optional[Callable[[], Any]] = None

EXPECTED_VER = b"39119_07.2025061901"
EXPECTED_VER_203 = EXPECTED_FW203_VER.encode("ascii")
SUPPORTED_VERS = (EXPECTED_VER, EXPECTED_VER_203)
EXPECTED_KERNEL = "3.0.27_nl-rt106"
FILE_CONTROL = 0xFF01
FILE_CONTROL_WRITE = 1
FILE_CONTROL_READ = 2
TERMINAL_OUTPUT_LIMIT = 512 * 1024



# === SMART FW 2.03 PLUGIN LOADER ===
import json as _json
_FW203_CFG_FILE = Path.home() / ".a7c_lut_studio_fw203.json"

def _load_fw203_plugin_from_dir(folder_path: str | Path) -> dict:
    root = Path(folder_path).resolve()
    if not root.is_dir():
        return {"ok": False, "error": f"Folder not found: {root}"}

    adapter_file = next(root.rglob("fw203_usb_adapter.py"), None)
    cam_file = next(root.rglob("cam.py"), None)
    pmca_init = next(root.rglob("pmca/__init__.py"), None)

    for candidate in (
        adapter_file.parent if adapter_file else None,
        cam_file.parent if cam_file else None,
        pmca_init.parent.parent if pmca_init else None,
        root,
    ):
        if candidate and candidate.is_dir() and str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))

    if pmca_init:
        os.environ["PMCA_ROOT"] = str(pmca_init.parent.parent)

    try:
        import importlib
        import importlib.util
        if adapter_file:
            spec = importlib.util.spec_from_file_location("fw203_usb_adapter_ext", str(adapter_file))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            cls = getattr(mod, "A7CFW203UsbTransport")
        else:
            import jiritsu_lib as _jl
            import cam as _cam
            class _AutoFW203Transport:
                def __init__(self, msc_pid: int = 0x0D29):
                    importlib.reload(_jl)
                    importlib.reload(_cam)
                    _jl.MSC_PID = msc_pid
                    self.jit = _cam.C()
                def run_sh(self, cmd: str) -> tuple[int, str]:
                    c, o = _cam.sh(cmd)
                    return int(c), str(o)
                def write_ram_file(self, remote_path: str, data: bytes) -> None:
                    _cam.sh(f"rm -f {remote_path}")
                    if not data:
                        _cam.sh(f": > {remote_path}")
                        return
                    for off in range(0, len(data), 12288):
                        _cam.write("/tmp/jiritsu/up.bin", data[off:off + 12288])
                        _cam.sh(f"cat /tmp/jiritsu/up.bin >> {remote_path}")
                    _cam.sh("rm -f /tmp/jiritsu/up.bin")
                def read_file(self, remote_path: str) -> bytes:
                    st, data = _cam.read(remote_path)
                    if st == 1 and data is not None:
                        return bytes(data)
                    _cam.sh(f"cp {remote_path} /tmp/jiritsu/rd_full.bin 2>/dev/null")
                    out, idx = bytearray(), 0
                    while True:
                        _cam.sh(f"dd if=/tmp/jiritsu/rd_full.bin of=/tmp/jiritsu/rd_part.bin bs=16384 skip={idx} count=1 2>/dev/null")
                        st2, chunk = _cam.read("/tmp/jiritsu/rd_part.bin")
                        if st2 != 1 or not chunk:
                            break
                        out.extend(chunk)
                        if len(chunk) < 16384:
                            break
                        idx += 1
                    _cam.sh("rm -f /tmp/jiritsu/rd_full.bin /tmp/jiritsu/rd_part.bin")
                    return bytes(out)
            cls = _AutoFW203Transport

        register_fw203_transport(lambda: cls(msc_pid=0x0D29))
        _FW203_CFG_FILE.write_text(_json.dumps({"plugin_dir": str(root)}, ensure_ascii=False), encoding="utf-8")
        return {"ok": True, "plugin_dir": str(root)}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


# === AUTO-LOAD SAVED OR LOCAL PLUGINS ON STARTUP ===
try:
    _exe_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    _saved_dir = _json.loads(_FW203_CFG_FILE.read_text(encoding="utf-8")).get("plugin_dir") if _FW203_CFG_FILE.is_file() else None
    for _cand in (_saved_dir, _exe_dir / "plugins"):
        if _cand and Path(_cand).is_dir() and _load_fw203_plugin_from_dir(_cand).get("ok"):
            break
except Exception:
    pass

def register_fw203_transport(factory_fn: Callable[[], Any]) -> None:
    """Register an external CameraTransport factory for Sony ILCE-7C FW 2.03 (Dependency Injection).

    `factory_fn()` may return either a `CameraTransport` instance directly or a
    context manager yielding a `CameraTransport`.
    """
    global _FW203_TRANSPORT_FACTORY
    _FW203_TRANSPORT_FACTORY = factory_fn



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


def get_fw203_build_dir() -> Path:
    base = get_base_dir()
    for cand in (base / "a7c_payloads_fw203", base / "build_fw203", base.parent / "build_fw203"):
        if cand.is_dir():
            return cand
    return base.parent / "build_fw203"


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


def _get_libusb0_version() -> str:
    """Read Windows file version string (e.g. '1.2.6.0' for Zadig 2.8) of libusb0.dll."""
    if os.name != "nt":
        return ""
    dll_path = next(
        (
            c
            for c in (
                os.environ.get("LIBUSB0_PATH", ""),
                r"C:\Windows\System32\libusb0.dll",
                r"C:\Windows\SysWOW64\libusb0.dll",
            )
            if c and Path(c).is_file()
        ),
        None,
    )
    if not dll_path:
        return ""
    try:
        import ctypes.wintypes as wt

        ver = ctypes.windll.version
        size = ver.GetFileVersionInfoSizeW(dll_path, None)
        if not size:
            return "installed"
        buf = ctypes.create_string_buffer(size)
        if not ver.GetFileVersionInfoW(dll_path, 0, size, buf):
            return "installed"
        lptr = ctypes.c_void_p()
        ulen = wt.UINT()
        if not ver.VerQueryValueW(buf, "\\", ctypes.byref(lptr), ctypes.byref(ulen)):
            return "installed"

        class VS_FIXEDFILEINFO(ctypes.Structure):
            _fields_ = [
                ("dwSignature", wt.DWORD),
                ("dwStrucVersion", wt.DWORD),
                ("dwFileVersionMS", wt.DWORD),
                ("dwFileVersionLS", wt.DWORD),
            ]

        info = ctypes.cast(lptr, ctypes.POINTER(VS_FIXEDFILEINFO)).contents
        ms, ls = info.dwFileVersionMS, info.dwFileVersionLS
        return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
    except Exception:
        return "installed"


def _read_fc(camera, path: str) -> bytes:
    name = path.encode("ascii")
    name += b"\x00" * (4 - len(name) % 4)
    payload = struct.pack("<HH", FILE_CONTROL_READ, len(name)) + name
    resp, data = camera.dev.sendSenserPacket(FILE_CONTROL, payload, None)
    if resp == 128:
        raise RuntimeError(
            "FileControl bị từ chối (mã lỗi 128)! Máy ảnh có thể đang ở Firmware 2.03 "
            "(Sony đã khóa FileControl/Terminal trên FW 2.03). App này chỉ hỗ trợ Sony α7C FW 2.02."
        )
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
        """Fast read-only scan for Sony SD cards / removable drives and Sony A7C USB (Zadig 2.8 libusb-win32)."""
        detected = _detect_sd_drives()
        sd_drives = [d["label"] for d in detected]
        has_cam_sd = any(d["is_camera"] for d in detected)

        libusb0_ver = _get_libusb0_version()
        cam_status = "not_found"
        cam_detail = "Chưa thấy máy ảnh (054C) qua driver Zadig"
        pids: list[str] = []
        try:
            _configure_libusb0()
            import usb.core
            import usb.backend.libusb0 as libusb0

            be = libusb0.get_backend()
            if be is None:
                cam_status = "no_driver"
                cam_detail = "Chưa có libusb0.dll (cần cài Zadig 2.8 libusb-win32)"
            else:
                import usb.util

                devs = list(usb.core.find(find_all=True, idVendor=0x054C, backend=be) or [])
                pids = [f"{d.idProduct:04X}" for d in devs]
                for d in devs:
                    try:
                        usb.util.dispose_resources(d)
                    except Exception:
                        pass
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

        zadig_ready = cam_status in ("msc", "service")
        is_zadig_28 = libusb0_ver.startswith(("1.2.6", "1.2.7"))
        if zadig_ready:
            driver_mode = "zadig"
        elif has_cam_sd:
            driver_mode = "stock"
        else:
            driver_mode = "none"

        fw203_dir = get_fw203_build_dir()
        return {
            "ok": True,
            "sd_drives": sd_drives,
            "has_cam_sd": has_cam_sd,
            "cam_status": cam_status,
            "cam_detail": cam_detail,
            "pids": pids,
            "zadig_ready": zadig_ready,
            "driver_mode": driver_mode,
            "libusb0_ver": libusb0_ver,
            "is_zadig_28": is_zadig_28,
            "fw203_registered": _FW203_TRANSPORT_FACTORY is not None,
            "fw203_payloads_ready": (fw203_dir / "core.bin").is_file(),
            "supported_fws": ["2.02 (39119_07.2025061901)", "2.03 (39119_08.2026013101)"],
        }

    def check_camera_usb(self) -> dict:
        """Lightweight 2s real-time USB presence & driver check for Sony ILCE-7C (Zadig libusb-win32 or Stock Windows MSC)."""
        connected = False
        pid_str = ""
        mode = "none"
        driver_name = "none"
        drive_label = ""
        libusb0_ver = _get_libusb0_version()

        try:
            _configure_libusb0()
            import usb.core
            import usb.backend.libusb0 as libusb0

            be = libusb0.get_backend()
            if be is not None:
                import usb.util

                devs = list(usb.core.find(find_all=True, idVendor=0x054C, backend=be) or [])
                pids = [f"0x{d.idProduct:04X}" for d in devs]
                for d in devs:
                    try:
                        usb.util.dispose_resources(d)
                    except Exception:
                        pass
                if "0x0336" in pids:
                    connected = True
                    pid_str = "0x0336"
                    mode = "service"
                    driver_name = f"Zadig libusb-win32{f' v{libusb0_ver}' if libusb0_ver else ''}"
                elif "0x0D29" in pids:
                    connected = True
                    pid_str = "0x0D29"
                    mode = "msc"
                    driver_name = f"Zadig libusb-win32{f' v{libusb0_ver}' if libusb0_ver else ''}"
        except Exception:
            pass

        if not connected:
            detected_sd = _detect_sd_drives()
            cam_sd = next((d for d in detected_sd if d["is_camera"]), None)
            if cam_sd is not None:
                connected = True
                mode = "stock_msc"
                driver_name = "Windows gốc (Mass Storage)"
                drive_label = cam_sd["label"]

        fw203_ready = (
            _FW203_TRANSPORT_FACTORY is not None
            and (get_fw203_build_dir() / "core.bin").is_file()
        )
        return {
            "ok": True,
            "connected": connected,
            "pid": pid_str,
            "mode": mode,
            "driver": driver_name,
            "drive": drive_label,
            "fw203_ready": fw203_ready,
        }

    def open_zadig(self) -> dict:
        """Open local zadig-2.8.exe if present next to app/Downloads, else open official Zadig 2.8 download page."""
        import webbrowser

        exe_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
        candidates = [
            exe_dir / "zadig-2.8.exe",
            exe_dir / "zadig.exe",
            Path.home() / "Downloads" / "zadig-2.8.exe",
            Path.home() / "Desktop" / "zadig-2.8.exe",
        ]
        for c in candidates:
            if c.is_file():
                try:
                    os.startfile(str(c))
                    return {"ok": True, "launched": str(c)}
                except Exception as exc:
                    return {"ok": False, "error": str(exc)}
        webbrowser.open("https://github.com/pbatard/libwdi/releases/tag/v1.5.0")
        return {"ok": True, "opened_url": "https://github.com/pbatard/libwdi/releases/tag/v1.5.0"}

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

    def _run_with_fw203(self, action: Callable[[FW203Deployer], dict]) -> dict:
        """Invoke `action(FW203Deployer)` using the externally registered CameraTransport factory."""
        if _FW203_TRANSPORT_FACTORY is None:
            return {
                "ok": False,
                "error": (
                    "Chưa đăng ký FW 2.03 transport! Hãy gọi register_fw203_transport(factory_fn) "
                    "trước khi chạy chế độ FW 2.03 (No FW 2.03 CameraTransport registered)."
                ),
            }
        build_dir = get_fw203_build_dir()
        if not (build_dir / "core.bin").is_file():
            return {
                "ok": False,
                "error": f"Không tìm thấy thư mục build_fw203/ tại {build_dir}.",
            }
        try:
            obj = _FW203_TRANSPORT_FACTORY()
            if isinstance(obj, AbstractContextManager) or (hasattr(obj, "__enter__") and hasattr(obj, "__exit__")):
                with obj as transport:
                    return action(FW203Deployer(transport, build_dir))
            try:
                return action(FW203Deployer(obj, build_dir))
            finally:
                if hasattr(obj, "close") and callable(obj.close):
                    try:
                        obj.close()
                    except Exception:
                        pass
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def fw203_ram_preview(self, suggested_name: str = "FILMS18.BIN", b64_data: str = "") -> dict:
        """FW 2.03 Pure-RAM deploy via injected CameraTransport + FW203Deployer."""
        raw_bin = base64.b64decode(b64_data) if b64_data else None
        return self._run_with_fw203(lambda dep: dep.run_ram_preview(suggested_name, raw_bin))




    def select_fw203_plugin_dir(self) -> dict[str, Any]:
        try:
            import webview
            win = webview.windows[0] if webview.windows else None
            if win is None:
                return {"ok": False, "error": "No active window"}
            picked = win.create_file_dialog(webview.FOLDER_DIALOG)
            if not picked:
                return {"ok": False, "cancelled": True}
            folder = picked[0] if isinstance(picked, (list, tuple)) else str(picked)
            return _load_fw203_plugin_from_dir(folder)
        except Exception as e:
            return {"ok": False, "error": f"{type(e).__name__}: {e}"}

    def fw203_install_autoboot(self) -> dict:
        """FW 2.03 Stage 2.3 Auto-Boot install via injected CameraTransport + FW203Deployer."""
        return self._run_with_fw203(lambda dep: dep.install_autoboot())

    def fw203_uninstall_autoboot(self) -> dict:
        """FW 2.03 Restore 100% Stock via injected CameraTransport + FW203Deployer."""
        return self._run_with_fw203(lambda dep: dep.uninstall_autoboot())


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
    try:
        from fw203_usb_adapter import A7CFW203UsbTransport as _A7CFW203UsbTransport
        register_fw203_transport(lambda: _A7CFW203UsbTransport(msc_pid=0x0D29))
    except Exception as _fw203_err:
        print('[WARN] FW203 transport init:', _fw203_err)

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





# === OPTIONAL EXTERNAL FW 2.03 TRANSPORT AUTO-HOOK ===
try:
    from fw203_usb_adapter import A7CFW203UsbTransport as _A7CFW203UsbTransport

    register_fw203_transport(lambda: _A7CFW203UsbTransport(msc_pid=0x0D29))
except ImportError:
    pass

if __name__ == "__main__":
    main()
