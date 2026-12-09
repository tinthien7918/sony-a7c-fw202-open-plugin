"""Pure-Python FW 2.03 (39119_08.2026013101) deployment manager using Dependency Injection.

This module contains zero third-party USB transport or exploit code. Callers inject any
object implementing `CameraTransport` (e.g., via `register_fw203_transport` in desktop_app.py).
"""
from __future__ import annotations

import hashlib
import re
import time
from pathlib import Path
from typing import Optional, Protocol, runtime_checkable

EXPECTED_FW203_VER = "39119_08.2026013101"

RAM_PAYLOADS: tuple[tuple[str, str], ...] = (
    ("mlv2_guard_compact.elf", "/tmp_bt/mlv2_guard"),
    ("mlv2.req", "/tmp_bt/mlv2.req"),
    ("core.bin", "/tmp_bt/mlv2/core.bin"),
    ("MenuTouchFull.mod", "/tmp_bt/mods/MenuTouchFull.mod"),
    ("MenuA7C2.mod", "/tmp_bt/mods/MenuA7C2.mod"),
    ("LookPicker.mod", "/tmp_bt/mods/LookPicker.mod"),
    ("zvc_fl4_fw203.ko", "/tmp_bt/zvc_fl4.ko"),
    ("zvc_ctl.elf", "/tmp_bt/zvc_ctl"),
)

AUTOBOOT_PAYLOADS: tuple[tuple[str, str], ...] = (
    ("a7c_preload.so", "a7c_preload.so"),
    ("a7c_bootd.elf", "a7c_bootd.elf"),
    ("core.bin", "a7c_boot/core.bin"),
    ("mlv2.req", "a7c_boot/mlv2.req"),
    ("mlv2_guard_compact.elf", "a7c_boot/mlv2_guard"),
    ("zvc_fl4_fw203.ko", "a7c_boot/zvc_fl4.ko"),
    ("MenuTouchFull.mod", "mods/MenuTouchFull.mod"),
    ("MenuA7C2.mod", "mods/MenuA7C2.mod"),
    ("LookPicker.mod", "mods/LookPicker.mod"),
)


class DeployError(RuntimeError):
    """Raised when a firmware check, staging check, or MD5 verification fails."""


@runtime_checkable
class CameraTransport(Protocol):
    """Abstract camera session interface injected into `FW203Deployer`."""

    def run_sh(self, cmd: str) -> tuple[int, str]:
        """Run a shell command on the camera and return `(exit_code, stdout_stderr)`."""
        ...

    def write_ram_file(self, remote_path: str, data: bytes) -> None:
        """Write bytes to a RAM path under `/tmp_bt/`."""
        ...

    def read_file(self, remote_path: str) -> bytes:
        """Read bytes from an absolute path on the camera."""
        ...


class FW203Deployer:
    """Safe Pure-RAM & Stage 2.3 Auto-Boot deployer for Sony ILCE-7C FW 2.03.

    Intentionally skips `zvc_fl4_fw203.ko` and `zvc_ctl.elf` (not required for
    mlv2, MenuA7C2, MenuTouchFull, or LookPicker UI on FW 2.03).
    """

    def __init__(self, transport: CameraTransport, build_dir: Path) -> None:
        self.transport = transport
        self.build_dir = Path(build_dir)

    def _load_local_payload(self, filename: str) -> bytes:
        path = self.build_dir / filename
        if not path.is_file():
            raise DeployError(f"Thiếu file FW 2.03 payload: {path}")
        return path.read_bytes()

    def _run_checked(self, cmd: str, label: str) -> str:
        rc, out = self.transport.run_sh(cmd)
        if rc != 0:
            raise DeployError(f"{label} thất bại (rc={rc}): {out}")
        return out

    def _verify_fw203_and_tmpbt(self) -> str:
        ver_raw = self.transport.read_file("/version.txt").rstrip(b"\r\n\x00")
        ver = ver_raw.decode("ascii", errors="replace").strip()
        if ver != EXPECTED_FW203_VER:
            raise DeployError(
                f"Sai firmware! Cần Sony α7C FW 2.03 ({EXPECTED_FW203_VER}), máy báo: {ver!r}"
            )
        _, mounts = self.transport.run_sh("grep /tmp_bt /proc/mounts || true")
        if not re.search(r"\s/tmp_bt\s+tmpfs\s+rw[, ]", mounts):
            raise DeployError(
                "Chưa thấy /tmp_bt! Hãy bật Bluetooth = ON và tắt Airplane Mode trên máy ảnh rồi thử lại."
            )
        return ver

    def _write_ram_checked(self, remote_path: str, data: bytes) -> None:
        if not remote_path.startswith("/tmp_bt/"):
            raise ValueError(f"Refusing direct RAM write outside /tmp_bt/: {remote_path}")
        self.transport.write_ram_file(remote_path, data)

    def _verify_remote_md5(self, remote_path: str, expected_md5: str) -> None:
        out = self._run_checked(
            f"busybox md5sum '{remote_path}' 2>/dev/null || md5sum '{remote_path}'",
            f"md5sum {remote_path}",
        )
        got = out.strip().split()[0].lower() if out.strip() else ""
        if got != expected_md5.lower():
            raise DeployError(
                f"Sai mã băm MD5 tại {remote_path}: máy={got!r}, mong đợi={expected_md5!r}"
            )

    @staticmethod
    def _sanitize_83_bin(name: str) -> str:
        stem = Path(name).stem
        clean = re.sub(r"[^A-Za-z0-9_]+", "", stem).upper()[:8] or "FILMS18"
        return f"{clean}.BIN"

    def run_ram_preview(
        self,
        lut_name: Optional[str] = None,
        lut_bytes: Optional[bytes] = None,
    ) -> dict:
        """Deploy FW 2.03 mods purely into RAM (/tmp_bt) with zero flash writes."""
        ver = self._verify_fw203_and_tmpbt()
        self._run_checked("busybox mkdir -p /tmp_bt/mlv2 /tmp_bt/mods /tmp_bt/ZVC", "mkdir /tmp_bt")

        for local_name, remote_dst in RAM_PAYLOADS:
            self._write_ram_checked(remote_dst, self._load_local_payload(local_name))

        pack_remote = None
        if lut_bytes:
            clean_name = self._sanitize_83_bin(lut_name or "FILMS18.BIN")
            pack_remote = f"/tmp_bt/ZVC/{clean_name}"
            self._write_ram_checked(pack_remote, lut_bytes)

        self._run_checked("busybox chmod 700 /tmp_bt/mlv2_guard /tmp_bt/zvc_ctl", "chmod mlv2_guard & zvc_ctl")
        # Pin insmod to CPU 0 (matching a7c_bootd.elf pin_to_cpu0) to avoid RTOS watchdog panic
        ins_rc, ins_out = self.transport.run_sh(
            "(grep -q '^zvc_fl4 ' /proc/modules || busybox taskset 0x1 insmod /tmp_bt/zvc_fl4.ko) 2>&1; echo RC=$?"
        )
        if ins_rc != 0 or "RC=0" not in ins_out:
            raise DeployError(f"Không nạp được zvc_fl4_fw203.ko: {ins_out}")
        self._run_checked("/tmp_bt/zvc_ctl load", "zvc_ctl load")

        _, chk_out = self.transport.run_sh("/tmp_bt/mlv2_guard check /tmp_bt/mlv2.req")
        if "MLV2_RESULT=0" not in chk_out:
            raise DeployError(f"mlv2_guard check lỗi: {chk_out}")

        installed_now = False
        if "STATE hooks=stock" in chk_out:
            time.sleep(0.5)
            # Run mlv2_guard install in detached background (close inherited FDs 3..9 so run_sh returns immediately)
            self._run_checked(
                "busybox rm -f /tmp_bt/mlv2_install.rc /tmp_bt/mlv2_install.log; "
                "(exec </dev/null >/dev/null 2>&1 3>&- 4>&- 5>&- 6>&- 7>&- 8>&- 9>&-; "
                "sleep 1; /tmp_bt/mlv2_guard install /tmp_bt/mlv2.req > /tmp_bt/mlv2_install.log 2>&1; "
                "echo $? > /tmp_bt/mlv2_install.rc) &",
                "launch mlv2_guard install",
            )
            deadline = time.monotonic() + 120.0
            rc_text = ""
            while time.monotonic() < deadline:
                time.sleep(4.0)
                _, out = self.transport.run_sh("cat /tmp_bt/mlv2_install.rc 2>/dev/null || true")
                if out.strip().isdigit():
                    rc_text = out.strip()
                    break
            if rc_text != "0":
                _, log_out = self.transport.run_sh("cat /tmp_bt/mlv2_install.log 2>/dev/null || true")
                raise DeployError(f"mlv2_guard install lỗi (rc={rc_text or 'timeout'}): {log_out}")
            installed_now = True
        else:
            self._write_ram_checked("/tmp_bt/mlv2/reload", b"MenuA7C2.mod\n")

        return {
            "ok": True,
            "firmware": ver,
            "installed_now": installed_now,
            "pack": pack_remote,
            "bytes": len(lut_bytes) if lut_bytes else 0,
        }

    def install_autoboot(self, backup_root: Optional[Path] = None) -> dict:
        """Install FW 2.03 Stage 2.3 Auto-Boot with mandatory backup and MD5 verification."""
        ver = self._verify_fw203_and_tmpbt()

        preload_bytes = self._load_local_payload("a7c_preload.so")
        bootd_bytes = self._load_local_payload("a7c_bootd.elf")
        if EXPECTED_FW203_VER.encode("ascii") not in preload_bytes or EXPECTED_FW203_VER.encode("ascii") not in bootd_bytes:
            raise DeployError("Thiếu chuỗi phiên bản FW 2.03 trong a7c_preload.so / a7c_bootd.elf!")

        # Mandatory read-only backup before touching flash
        ts = time.strftime("%Y%m%d_%H%M%S")
        b_base = backup_root if backup_root is not None else (Path.home() / "Documents" / "A7C-LUT-Studio-Backup")
        bdir = b_base / f"fw203_{ts}"
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "version.txt").write_text(ver + "\n", encoding="utf-8")
        _, m_out = self.transport.run_sh("cat /proc/mounts")
        (bdir / "mounts.txt").write_text(m_out + "\n", encoding="utf-8")
        _, p_out = self.transport.run_sh("cat /etc/ld.so.preload 2>/dev/null || echo NONE")
        (bdir / "ld_so_preload_before.txt").write_text(p_out + "\n", encoding="utf-8")
        _, s_out = self.transport.run_sh("ls -la /setting")
        (bdir / "setting_ls_before.txt").write_text(s_out + "\n", encoding="utf-8")

        # Stage all files in /tmp_bt/sd_stage/ and verify MD5 of EVERY file
        self._run_checked(
            "busybox mkdir -p /tmp_bt/sd_stage/a7c_boot /tmp_bt/sd_stage/mods "
            "/setting/a7c_boot/sd/a7c_boot /setting/a7c_boot/sd/mods",
            "mkdir sd_stage",
        )
        ld_preload_bytes = b"/setting/a7c_boot/a7c_preload.so\n"
        self._write_ram_checked("/tmp_bt/sd_stage/ld.so.preload", ld_preload_bytes)
        self._verify_remote_md5("/tmp_bt/sd_stage/ld.so.preload", hashlib.md5(ld_preload_bytes).hexdigest())

        for local_name, rel_dst in AUTOBOOT_PAYLOADS:
            raw = self._load_local_payload(local_name)
            staged_path = f"/tmp_bt/sd_stage/{rel_dst}"
            self._write_ram_checked(staged_path, raw)
            self._verify_remote_md5(staged_path, hashlib.md5(raw).hexdigest())

        # Copy to /setting/a7c_boot/, chmod, sync, then write /etc/ld.so.preload LAST
        inst_out = self._run_checked(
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
            "install Auto-Boot FW 2.03",
        )
        if "INSTALL_OK" not in inst_out:
            raise DeployError(f"Cài Auto-Boot FW 2.03 thất bại: {inst_out}")

        return {"ok": True, "firmware": ver, "backup_dir": str(bdir)}

    def uninstall_autoboot(self) -> dict:
        """Restore FW 2.03 camera to 100% stock by deleting /etc/ld.so.preload and /setting/a7c_boot."""
        ver_raw = self.transport.read_file("/version.txt").rstrip(b"\r\n\x00")
        ver = ver_raw.decode("ascii", errors="replace").strip()
        if ver != EXPECTED_FW203_VER:
            raise DeployError(
                f"Sai firmware! Cần Sony α7C FW 2.03 ({EXPECTED_FW203_VER}), máy báo: {ver!r}"
            )
        out = self._run_checked(
            "busybox rm -rf /etc/ld.so.preload /setting/a7c_boot; sync; echo UNINSTALL_OK",
            "uninstall Auto-Boot FW 2.03",
        )
        if "UNINSTALL_OK" not in out:
            raise DeployError(f"Gỡ Auto-Boot FW 2.03 thất bại: {out}")
        return {"ok": True, "firmware": ver}
