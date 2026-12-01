"""GitHub Release Update Checker & Auto-Updater for thomo.ART tA-Translator."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from typing import Any, Callable, Optional

GITHUB_OWNER = "tmode-1960"
GITHUB_REPO = "TA-Translator"
GITHUB_API_LATEST = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
GITHUB_RELEASES_URL = f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/releases"
_EXE_NAME = "tA-Translator.exe"

_ALLOWED_DOWNLOAD_HOSTS = frozenset({
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
    "github-releases.githubusercontent.com",
    "codeload.github.com",
})
_MAX_UPDATE_ARCHIVE_BYTES = 256 * 1024 * 1024  # 256 MB safety cap
_CACHE_TTL_SEC = 1800  # 30 minutes

_STATE: dict[str, Any] = {
    "app_version": "0.0",
    "request_exit_cb": None,
}

_CACHE_LOCK = threading.Lock()
_CHECK_CACHE: dict[str, Any] = {
    "ts": 0.0,
    "payload": None,
}

_INSTALL_LOCK = threading.Lock()
_INSTALL_STATE: dict[str, Any] = {
    "status": "idle",  # idle | downloading | extracting | applying | restarting | error
    "progress": 0,
    "message": "",
    "error": "",
    "target_version": "",
}


def init_module(app_version: str, request_exit_cb: Optional[Callable[[], None]] = None) -> None:
    """Initialize updater with current app version and exit callback."""
    _STATE["app_version"] = str(app_version or "0.0").strip()
    _STATE["request_exit_cb"] = request_exit_cb


def _is_allowed_download_url(url: str) -> bool:
    """Allow only HTTPS release asset URLs hosted on official GitHub domains."""
    val = str(url or "").strip()
    if not val or any(ch in val for ch in ("\r", "\n", "\x00")) or any(ch.isspace() for ch in val):
        return False
    try:
        parsed = urllib.parse.urlparse(val)
    except Exception:
        return False
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and host in _ALLOWED_DOWNLOAD_HOSTS


def _parse_version(ver_str: str) -> tuple[int, ...]:
    cleaned = str(ver_str or "").strip().lstrip("vV")
    nums = re.findall(r"\d+", cleaned)
    if not nums:
        return (0,)
    return tuple(int(n) for n in nums)


def _is_newer_version(latest: str, current: str) -> bool:
    a = _parse_version(latest)
    b = _parse_version(current)
    max_len = max(len(a), len(b))
    a_pad = a + (0,) * (max_len - len(a))
    b_pad = b + (0,) * (max_len - len(b))
    return a_pad > b_pad


def _pick_release_asset(assets: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not isinstance(assets, list):
        return None
    # Prefer standalone tA-Translator .exe asset
    for asset in assets:
        name = str(asset.get("name", "")).lower()
        if name.endswith(".exe") and "translator" in name:
            return asset
    for asset in assets:
        name = str(asset.get("name", "")).lower()
        if name.endswith(".exe"):
            return asset
    # Fallback: .zip archive
    for asset in assets:
        name = str(asset.get("name", "")).lower()
        if name.endswith(".zip"):
            return asset
    return None


def _urlopen_with_retry(
    req: urllib.request.Request,
    timeout: float,
    retries: int = 3,
    delay: float = 1.2,
):
    """Open URL with retries on transient DNS/network errors (not HTTP errors)."""
    last_exc: Optional[Exception] = None
    for attempt in range(1, max(1, retries) + 1):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt >= retries:
                raise
            time.sleep(delay * attempt)
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Unreachable")


def _format_network_error(exc: Exception) -> str:
    """Format network/DNS exceptions into a clear user-facing error message."""
    raw = str(exc)
    low = raw.lower()
    if "getaddrinfo failed" in low or "11001" in low or "11002" in low:
        return (
            "DNS-/Verbindungsfehler zu GitHub (getaddrinfo failed). "
            "Bitte Internetverbindung oder DNS prüfen und erneut versuchen."
        )
    return raw


def check_for_updates(force: bool = False) -> dict[str, Any]:
    """Query GitHub Releases API for the latest release."""
    current_ver = _STATE["app_version"]
    is_frozen = bool(getattr(sys, "frozen", False))

    now = time.time()
    with _CACHE_LOCK:
        if (
            not force
            and _CHECK_CACHE["payload"] is not None
            and (now - _CHECK_CACHE["ts"]) < _CACHE_TTL_SEC
        ):
            return dict(_CHECK_CACHE["payload"])

    req = urllib.request.Request(
        GITHUB_API_LATEST,
        headers={
            "User-Agent": f"tA-Translator/{current_ver}",
            "Accept": "application/vnd.github+json",
        },
        method="GET",
    )

    try:
        with _urlopen_with_retry(req, timeout=6, retries=2, delay=0.8) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            data = json.loads(raw)
    except urllib.error.HTTPError as exc:
        err_msg = f"GitHub HTTP {exc.code}"
        if exc.code == 404:
            err_msg = "Noch kein GitHub-Release veröffentlicht."
        elif exc.code == 403:
            err_msg = "GitHub API Rate-Limit erreicht."
        return {
            "ok": False,
            "update_available": False,
            "current_version": current_ver,
            "is_frozen": is_frozen,
            "can_auto_install": False,
            "releases_url": GITHUB_RELEASES_URL,
            "error": err_msg,
        }
    except Exception as exc:
        return {
            "ok": False,
            "update_available": False,
            "current_version": current_ver,
            "is_frozen": is_frozen,
            "can_auto_install": False,
            "releases_url": GITHUB_RELEASES_URL,
            "error": _format_network_error(exc),
        }

    tag_name = str(data.get("tag_name") or "").strip()
    latest_ver = tag_name.lstrip("vV") or str(data.get("name") or "").strip()
    update_available = bool(latest_ver) and _is_newer_version(latest_ver, current_ver)

    asset = _pick_release_asset(data.get("assets") or [])
    raw_download_url = str(asset.get("browser_download_url") or "") if asset else ""
    download_url = raw_download_url if _is_allowed_download_url(raw_download_url) else ""
    asset_name = str(asset.get("name") or "") if asset else ""
    asset_size = int(asset.get("size") or 0) if asset else 0

    payload: dict[str, Any] = {
        "ok": True,
        "current_version": current_ver,
        "latest_version": latest_ver,
        "tag_name": tag_name or f"v{latest_ver}",
        "update_available": update_available,
        "is_frozen": is_frozen,
        "can_auto_install": bool(is_frozen and sys.platform == "win32" and download_url),
        "release_name": str(data.get("name") or tag_name or ""),
        "release_notes": str(data.get("body") or "").strip(),
        "release_url": str(data.get("html_url") or GITHUB_RELEASES_URL),
        "releases_url": GITHUB_RELEASES_URL,
        "asset_name": asset_name,
        "asset_size": asset_size,
        "download_url": download_url,
    }

    with _CACHE_LOCK:
        _CHECK_CACHE["ts"] = now
        _CHECK_CACHE["payload"] = dict(payload)

    return payload


def _ps_quote(val: str) -> str:
    """Wrap a string safely in PowerShell single quotes."""
    return "'" + str(val).replace("'", "''") + "'"


def _sanitize_cli_args_for_ps(argv: list[str]) -> list[str]:
    """Return safely filtered CLI arguments for PowerShell Start-Process."""
    return [
        a for a in argv
        if isinstance(a, str) and re.fullmatch(r"[A-Za-z0-9_.:/\\=-]+", a)
    ]


def _set_install_state(**kwargs: Any) -> None:
    with _INSTALL_LOCK:
        _INSTALL_STATE.update(kwargs)


def get_install_state() -> dict[str, Any]:
    with _INSTALL_LOCK:
        return dict(_INSTALL_STATE)


def _safe_extract_zip(zip_path: str, dest_dir: str) -> None:
    dest_abs = os.path.abspath(dest_dir)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            target = os.path.abspath(os.path.join(dest_abs, member.filename))
            if not (target == dest_abs or target.startswith(dest_abs + os.sep)):
                raise RuntimeError("Unsafe path in update archive.")
        zf.extractall(dest_abs)


def _find_extracted_exe(extract_dir: str) -> Optional[str]:
    """Locate the updated executable inside an extracted archive."""
    for root, _dirs, files in os.walk(extract_dir):
        for fname in files:
            low = fname.lower()
            if low == _EXE_NAME.lower() or (low.startswith("ta-translator") and low.endswith(".exe")):
                return os.path.join(root, fname)
    return None


def _run_install_worker(info: dict[str, Any]) -> None:
    download_url = info.get("download_url", "")
    asset_name = info.get("asset_name", _EXE_NAME)
    target_ver = info.get("latest_version", "")
    staging_dir = tempfile.mkdtemp(prefix="ta_translator_update_")

    try:
        if not _is_allowed_download_url(download_url):
            raise RuntimeError("Untrusted update download URL.")

        _set_install_state(
            status="downloading",
            progress=5,
            message="Update wird heruntergeladen…",
            error="",
            target_version=target_ver,
        )

        archive_path = os.path.join(staging_dir, asset_name)
        req = urllib.request.Request(
            download_url,
            headers={"User-Agent": f"tA-Translator/{_STATE['app_version']}"},
            method="GET",
        )
        with _urlopen_with_retry(req, timeout=60, retries=3, delay=1.5) as resp:
            final_url = resp.geturl() or download_url
            if not _is_allowed_download_url(final_url):
                raise RuntimeError("Untrusted redirect target for update download.")
            total = int(resp.headers.get("Content-Length") or info.get("asset_size") or 0)
            if total > _MAX_UPDATE_ARCHIVE_BYTES:
                raise RuntimeError("Update archive exceeds maximum allowed size.")
            downloaded = 0
            chunk_size = 65536
            with open(archive_path, "wb") as out_fh:
                while True:
                    chunk = resp.read(chunk_size)
                    if not chunk:
                        break
                    downloaded += len(chunk)
                    if downloaded > _MAX_UPDATE_ARCHIVE_BYTES:
                        raise RuntimeError("Update archive exceeds maximum allowed size.")
                    out_fh.write(chunk)
                    if total > 0:
                        pct = min(75, 5 + int((downloaded / total) * 70))
                        _set_install_state(progress=pct)

        _set_install_state(
            status="extracting",
            progress=80,
            message="Update wird vorbereitet…",
        )

        source_dir = os.path.join(staging_dir, "extracted")
        os.makedirs(source_dir, exist_ok=True)
        new_exe = os.path.join(source_dir, _EXE_NAME)

        if asset_name.lower().endswith(".zip"):
            _safe_extract_zip(archive_path, source_dir)
            found_exe = _find_extracted_exe(source_dir)
            if not found_exe or not os.path.isfile(found_exe):
                raise RuntimeError(f"{_EXE_NAME} wurde im Update-Archiv nicht gefunden.")
            if os.path.abspath(found_exe) != os.path.abspath(new_exe):
                shutil.copy2(found_exe, new_exe)
        else:
            shutil.copy2(archive_path, new_exe)

        if not os.path.isfile(new_exe):
            raise RuntimeError(f"{_EXE_NAME} wurde nicht gefunden.")

        _set_install_state(
            status="applying",
            progress=92,
            message="Installation & Neustart werden vorbereitet…",
        )

        app_exe = os.path.abspath(sys.executable)
        app_dir = os.path.dirname(app_exe)
        pid = os.getpid()
        cli_args = _sanitize_cli_args_for_ps(sys.argv[1:])
        arg_list_line = (
            f"$argList = @({', '.join(_ps_quote(a) for a in cli_args)})\r\n"
            "$startParams = @{ FilePath = $exe; WorkingDirectory = $dst; ArgumentList = $argList }"
            if cli_args
            else "$startParams = @{ FilePath = $exe; WorkingDirectory = $dst }"
        )

        ps_path = os.path.join(staging_dir, "apply_update.ps1")
        ps_script = (
            "$ErrorActionPreference = 'SilentlyContinue'\r\n"
            f"$targetPid = {pid}\r\n"
            f"$srcExe = {_ps_quote(new_exe)}\r\n"
            f"$dst = {_ps_quote(app_dir)}\r\n"
            f"$exe = {_ps_quote(app_exe)}\r\n"
            f"$staging = {_ps_quote(staging_dir)}\r\n"
            "Wait-Process -Id $targetPid -Timeout 10 -ErrorAction SilentlyContinue\r\n"
            "Stop-Process -Id $targetPid -Force -ErrorAction SilentlyContinue\r\n"
            "Start-Sleep -Milliseconds 500\r\n"
            "for ($r = 0; $r -lt 10; $r++) {\r\n"
            "    try {\r\n"
            "        Copy-Item -LiteralPath $srcExe -Destination $exe -Force -ErrorAction Stop\r\n"
            "        break\r\n"
            "    } catch {\r\n"
            "        Start-Sleep -Milliseconds 700\r\n"
            "    }\r\n"
            "}\r\n"
            f"{arg_list_line}\r\n"
            "Remove-Item Env:_MEIPASS* -ErrorAction SilentlyContinue\r\n"
            "Remove-Item Env:_PYI_* -ErrorAction SilentlyContinue\r\n"
            "Start-Process @startParams\r\n"
            "Start-Sleep -Seconds 2\r\n"
            "Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction SilentlyContinue\r\n"
        )
        with open(ps_path, "w", encoding="utf-8-sig", newline="") as pfh:
            pfh.write(ps_script)

        clean_env = {
            k: v for k, v in os.environ.items()
            if not k.upper().startswith(("_MEIPASS", "_PYI_"))
        }
        creation_flags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= getattr(subprocess, "STARTF_USESHOWWINDOW", 0)
        startupinfo.wShowWindow = 0  # SW_HIDE
        subprocess.Popen(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-WindowStyle",
                "Hidden",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                ps_path,
            ],
            env=clean_env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            creationflags=creation_flags,
            startupinfo=startupinfo,
        )

        _set_install_state(
            status="restarting",
            progress=100,
            message="Update installiert – tA-Translator wird neu gestartet…",
        )

        def _delayed_exit() -> None:
            time.sleep(0.9)
            cb = _STATE.get("request_exit_cb")
            if callable(cb):
                cb()

        threading.Thread(target=_delayed_exit, daemon=True).start()

    except Exception as exc:
        _set_install_state(
            status="error",
            progress=0,
            message="Update fehlgeschlagen.",
            error=_format_network_error(exc),
        )
        try:
            shutil.rmtree(staging_dir, ignore_errors=True)
        except Exception:
            pass


def start_install() -> tuple[int, dict[str, Any]]:
    """Start background download and installation of the latest release."""
    if not getattr(sys, "frozen", False) or sys.platform != "win32":
        return 400, {
            "ok": False,
            "error": "Auto-Update ist nur in der kompilierten Windows-App (tA-Translator.exe) verfügbar.",
        }

    with _INSTALL_LOCK:
        if _INSTALL_STATE["status"] in ("downloading", "extracting", "applying", "restarting"):
            return 200, {"ok": True, "state": dict(_INSTALL_STATE)}

    info = check_for_updates(force=True)
    if not info.get("ok") or not info.get("update_available"):
        return 400, {
            "ok": False,
            "error": info.get("error") or "Kein neues Update verfügbar.",
        }
    if not info.get("download_url"):
        return 400, {
            "ok": False,
            "error": "Kein passendes Release-Asset (.exe / .zip) auf GitHub gefunden.",
        }

    with _INSTALL_LOCK:
        _INSTALL_STATE.update({
            "status": "downloading",
            "progress": 1,
            "message": "Download wird gestartet…",
            "error": "",
            "target_version": info.get("latest_version", ""),
        })

    threading.Thread(target=_run_install_worker, args=(info,), daemon=True).start()
    return 200, {"ok": True, "state": get_install_state()}
