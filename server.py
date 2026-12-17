"""thomo.ART tA-Translator - Tray & Desktop Translator for Windows.

Features:
- Smart global hotkey (Option A):
  * Selected text in native language (default: German) -> translates to target language (default: English) and replaces selection.
  * Selected text in foreign language -> translates to native language and shows a lightweight dark-theme popup.
- Google Translate backend without API key requirement.
- Compact thomo.ART dark-theme UI via pywebview (Edge WebView2).
- System tray integration (pystray) & Windows autostart (--tray).
- Single-instance protection (re-opening shows the existing window).
"""

from __future__ import annotations

import argparse
import ctypes
import http.server
import json
import mimetypes
import os
import socketserver
import sys
import threading
import time
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from typing import Any, Optional

import pystray
import webview
from PIL import Image

from popup import TranslationPopup
from translator import LANGUAGES, smart_translate, translate_text
import updater
from win_input import (
    HotkeyManager,
    capture_selected_text,
    get_cursor_pos,
    is_autostart_enabled,
    paste_text,
    set_autostart_enabled,
    set_clipboard_text,
)

APP_VERSION = "1.7"
APP_TITLE = f"thomo.ART tA-Translator v{APP_VERSION}"
MUTEX_NAME = "Local\\tA-Translator-SingleInstance"

DEFAULT_CONFIG: dict[str, Any] = {
    "ui_lang": "de",
    "hotkey": "Ctrl+Alt+T",
    "native_lang": "de",
    "target_lang": "en",
    "enabled": True,
    "restore_clipboard": True,
    "popup_auto_close_sec": 0,
}


def _resource_path(rel_path: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)


def _appdata_dir() -> str:
    root = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(root, "tA-Translator")
    os.makedirs(path, exist_ok=True)
    return path


class TranslatorApp:
    """Coordinates HTTP API, global hotkey, popup, tray icon, and pywebview window."""

    def __init__(self, start_in_tray: bool = False):
        self.start_in_tray = start_in_tray
        self.appdata = _appdata_dir()
        self.config_path = os.path.join(self.appdata, "config.json")
        self.port_path = os.path.join(self.appdata, "port.txt")

        self.config: dict[str, Any] = self._load_config()
        self.history: list[dict[str, Any]] = []
        self._history_lock = threading.Lock()
        self._hotkey_action_lock = threading.Lock()

        self.window: Optional[webview.Window] = None
        self.tray_icon: Optional[pystray.Icon] = None
        self.httpd: Optional[socketserver.ThreadingTCPServer] = None
        self.port: int = 0
        self._force_quit = False

        self.popup = TranslationPopup(on_copy=lambda txt: set_clipboard_text(txt))
        self.hotkey_manager = HotkeyManager(
            self.config["hotkey"],
            callback=self._on_hotkey_pressed,
        )
        updater.init_module(APP_VERSION, request_exit_cb=self.quit_app)

    def _load_config(self) -> dict[str, Any]:
        cfg = dict(DEFAULT_CONFIG)
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    cfg.update(loaded)
            except Exception:
                pass
        return cfg

    def _save_config(self) -> None:
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def add_history(
        self,
        source_text: str,
        translated_text: str,
        source_lang: str,
        target_lang: str,
        mode: str,
    ) -> None:
        entry = {
            "id": uuid.uuid4().hex[:10],
            "time": datetime.now().strftime("%H:%M:%S"),
            "source_text": source_text,
            "translated_text": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "mode": mode,
        }
        with self._history_lock:
            self.history.insert(0, entry)
            del self.history[25:]

    def get_state_payload(self) -> dict[str, Any]:
        cfg_with_autostart = dict(self.config)
        cfg_with_autostart["autostart"] = is_autostart_enabled()
        with self._history_lock:
            hist = list(self.history)
        return {
            "version": APP_VERSION,
            "languages": LANGUAGES,
            "config": cfg_with_autostart,
            "hotkey_ok": self.hotkey_manager.is_registered,
            "hotkey_error": self.hotkey_manager.last_error,
            "history": hist,
        }

    def update_settings(self, updates: dict[str, Any]) -> dict[str, Any]:
        if "hotkey" in updates and isinstance(updates["hotkey"], str):
            new_hk = updates["hotkey"].strip()
            if new_hk and new_hk != self.config.get("hotkey"):
                ok, _err = self.hotkey_manager.update_hotkey(new_hk)
                if ok:
                    self.config["hotkey"] = new_hk

        if "ui_lang" in updates and updates["ui_lang"] in ("de", "en"):
            self.config["ui_lang"] = updates["ui_lang"]
            self._refresh_tray_menu()
        if "native_lang" in updates and updates["native_lang"] in LANGUAGES:
            self.config["native_lang"] = updates["native_lang"]
        if "target_lang" in updates and updates["target_lang"] in LANGUAGES:
            self.config["target_lang"] = updates["target_lang"]
        if "enabled" in updates:
            self.config["enabled"] = bool(updates["enabled"])
            self._refresh_tray_menu()
        if "restore_clipboard" in updates:
            self.config["restore_clipboard"] = bool(updates["restore_clipboard"])
        if "popup_auto_close_sec" in updates:
            try:
                self.config["popup_auto_close_sec"] = max(0, int(updates["popup_auto_close_sec"]))
            except (TypeError, ValueError):
                pass
        if "autostart" in updates:
            set_autostart_enabled(bool(updates["autostart"]))
            self._refresh_tray_menu()

        self._save_config()
        return self.get_state_payload()

    def _on_hotkey_pressed(self) -> None:
        if not self.config.get("enabled", True):
            return
        if not self._hotkey_action_lock.acquire(blocking=False):
            return
        try:
            ui_lang = self.config.get("ui_lang", "de")
            cur_x, cur_y = get_cursor_pos()
            selected_text, prev_clip = capture_selected_text()
            if not selected_text or not selected_text.strip():
                if (
                    self.config.get("restore_clipboard", True)
                    and prev_clip is not None
                    and prev_clip.text is not None
                ):
                    set_clipboard_text(prev_clip.text, sensitive=prev_clip.is_sensitive)
                msg = (
                    "No text selected.\nPlease highlight the desired text first."
                    if ui_lang == "en"
                    else "Kein Text markiert.\nBitte markiere zuerst den gewünschten Text."
                )
                self.popup.show(
                    msg,
                    source_lang="",
                    target_lang="",
                    x=cur_x,
                    y=cur_y,
                    auto_close_sec=3,
                    is_error=True,
                    ui_lang=ui_lang,
                )
                return

            result = smart_translate(
                selected_text,
                native_lang=self.config.get("native_lang", "de"),
                target_lang=self.config.get("target_lang", "en"),
            )

            self.add_history(
                source_text=result["source_text"],
                translated_text=result["translated_text"],
                source_lang=result["source_lang"],
                target_lang=result["target_lang"],
                mode=result["mode"],
            )

            restore_val = prev_clip if self.config.get("restore_clipboard", True) else None

            if result["mode"] == "replace":
                paste_text(result["translated_text"], restore_clipboard=restore_val)
            else:
                if restore_val is not None and restore_val.text is not None:
                    set_clipboard_text(restore_val.text, sensitive=restore_val.is_sensitive)
                self.popup.show(
                    result["translated_text"],
                    source_lang=result["source_lang"],
                    target_lang=result["target_lang"],
                    x=cur_x,
                    y=cur_y,
                    auto_close_sec=int(self.config.get("popup_auto_close_sec") or 0),
                    ui_lang=ui_lang,
                )
        except Exception as exc:
            cur_x, cur_y = get_cursor_pos()
            ui_lang = self.config.get("ui_lang", "de")
            prefix = "Translation error:" if ui_lang == "en" else "Übersetzungsfehler:"
            self.popup.show(
                f"{prefix}\n{exc}",
                source_lang="",
                target_lang="",
                x=cur_x,
                y=cur_y,
                auto_close_sec=4,
                is_error=True,
                ui_lang=ui_lang,
            )
        finally:
            self._hotkey_action_lock.release()

    # -----------------------------------------------------------------------
    # Window & Tray Control
    # -----------------------------------------------------------------------
    def show_window(self) -> None:
        if self.window:
            try:
                self.window.show()
                self.window.restore()
            except Exception:
                pass

    def hide_to_tray(self) -> None:
        if self.window:
            try:
                self.window.hide()
            except Exception:
                pass

    def quit_app(self) -> None:
        self._force_quit = True
        self.hotkey_manager.stop()
        self.popup.stop()
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        if self.httpd:
            try:
                self.httpd.shutdown()
            except Exception:
                pass
        if self.window:
            try:
                self.window.destroy()
            except Exception:
                pass
        try:
            if os.path.exists(self.port_path):
                os.remove(self.port_path)
        except OSError:
            pass

    def _refresh_tray_menu(self) -> None:
        if self.tray_icon:
            try:
                self.tray_icon.update_menu()
            except Exception:
                pass

    def _start_tray(self) -> None:
        ico_path = _resource_path("app.ico")
        if os.path.exists(ico_path):
            image = Image.open(ico_path)
        else:
            image = Image.new("RGBA", (64, 64), (139, 92, 246, 255))

        def toggle_enabled(_icon, _item):
            self.update_settings({"enabled": not self.config.get("enabled", True)})

        def toggle_autostart(_icon, _item):
            self.update_settings({"autostart": not is_autostart_enabled()})

        menu = pystray.Menu(
            pystray.MenuItem(
                lambda _item: "Open tA-Translator" if self.config.get("ui_lang") == "en" else "tA-Translator öffnen",
                lambda _i, _m: self.show_window(),
                default=True,
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda _item: "Hotkey enabled" if self.config.get("ui_lang") == "en" else "Hotkey aktiviert",
                toggle_enabled,
                checked=lambda _item: bool(self.config.get("enabled", True)),
            ),
            pystray.MenuItem(
                lambda _item: "Autostart with Windows" if self.config.get("ui_lang") == "en" else "Autostart mit Windows",
                toggle_autostart,
                checked=lambda _item: is_autostart_enabled(),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda _item: "Quit" if self.config.get("ui_lang") == "en" else "Beenden",
                lambda _i, _m: self.quit_app(),
            ),
        )

        self.tray_icon = pystray.Icon("tA-Translator", image, APP_TITLE, menu)
        threading.Thread(target=self.tray_icon.run, name="TrayThread", daemon=True).start()

    # -----------------------------------------------------------------------
    # Embedded HTTP Server
    # -----------------------------------------------------------------------
    def _start_http_server(self) -> None:
        app = self
        web_dir = _resource_path("web")

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format, *args):  # noqa: A002
                pass

            def _send_json(self, code: int, payload: dict) -> None:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def _read_json(self) -> dict:
                length = int(self.headers.get("Content-Length") or 0)
                if length <= 0:
                    return {}
                raw = self.rfile.read(length).decode("utf-8")
                return json.loads(raw) if raw else {}

            def do_GET(self):  # noqa: N802
                parsed = urllib.parse.urlparse(self.path)
                path = parsed.path
                if path == "/api/state":
                    self._send_json(200, app.get_state_payload())
                    return
                if path == "/api/update/check":
                    qs = urllib.parse.parse_qs(parsed.query)
                    force = qs.get("force", ["0"])[0] in ("1", "true", "yes")
                    self._send_json(200, updater.check_for_updates(force=force))
                    return
                if path == "/api/update/status":
                    self._send_json(200, updater.get_install_state())
                    return

                rel = "index.html" if path == "/" else path.lstrip("/")
                safe_rel = os.path.normpath(rel)
                if safe_rel.startswith("..") or os.path.isabs(safe_rel):
                    self.send_error(403)
                    return

                full_path = os.path.join(web_dir, safe_rel)
                if not os.path.isfile(full_path):
                    self.send_error(404)
                    return

                ctype, _ = mimetypes.guess_type(full_path)
                with open(full_path, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):  # noqa: N802
                path = self.path.split("?")[0]
                try:
                    data = self._read_json()
                except Exception as exc:
                    self._send_json(400, {"error": str(exc)})
                    return

                if path == "/api/settings":
                    self._send_json(200, app.update_settings(data))
                    return

                if path == "/api/translate":
                    text = str(data.get("text") or "")
                    src = str(data.get("source_lang") or "auto")
                    tgt = str(data.get("target_lang") or app.config.get("target_lang", "en"))
                    try:
                        translated, detected = translate_text(text, source_lang=src, target_lang=tgt)
                        app.add_history(text, translated, detected, tgt, mode="manual")
                        self._send_json(
                            200,
                            {
                                "translated_text": translated,
                                "source_lang": detected,
                                "target_lang": tgt,
                            },
                        )
                    except Exception as exc:
                        self._send_json(502, {"error": str(exc)})
                    return

                if path == "/api/history/clear":
                    with app._history_lock:
                        app.history.clear()
                    self._send_json(200, {"ok": True})
                    return

                if path == "/api/window/show":
                    app.show_window()
                    self._send_json(200, {"ok": True})
                    return

                if path == "/api/window/minimize_tray":
                    app.hide_to_tray()
                    self._send_json(200, {"ok": True})
                    return

                if path == "/api/app/quit":
                    self._send_json(200, {"ok": True})
                    threading.Thread(target=app.quit_app, daemon=True).start()
                    return

                if path == "/api/update/install":
                    code, payload = updater.start_install()
                    self._send_json(code, payload)
                    return

                self._send_json(404, {"error": "Not found"})

        class ReusableTCPServer(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True

        self.httpd = ReusableTCPServer(("127.0.0.1", 0), Handler)
        self.port = int(self.httpd.server_address[1])
        try:
            with open(self.port_path, "w", encoding="utf-8") as f:
                f.write(str(self.port))
        except OSError:
            pass

        threading.Thread(target=self.httpd.serve_forever, name="HttpServerThread", daemon=True).start()

    def run(self) -> None:
        self._start_http_server()
        self._start_tray()

        url = f"http://127.0.0.1:{self.port}/"
        self.window = webview.create_window(
            APP_TITLE,
            url,
            width=1040,
            height=700,
            min_size=(760, 520),
            background_color="#0f1117",
            hidden=self.start_in_tray,
        )

        def on_closing():
            if not self._force_quit:
                self.hide_to_tray()
                return False
            return True

        self.window.events.closing += on_closing

        icon_path = _resource_path("app.ico")
        webview.start(icon=icon_path if os.path.exists(icon_path) else None)

        # Ensure full cleanup if webview.start() exits
        if not self._force_quit:
            self.quit_app()


def _wake_existing_instance() -> None:
    port_file = os.path.join(_appdata_dir(), "port.txt")
    if not os.path.exists(port_file):
        return
    try:
        with open(port_file, "r", encoding="utf-8") as f:
            port = int(f.read().strip())
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/window/show",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=1.5).read()
    except Exception:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description="thomo.ART tA-Translator")
    parser.add_argument("--tray", action="store_true", help="Start minimized in system tray")
    args = parser.parse_args()

    # Single-instance check via Win32 Mutex
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    mutex = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        if not args.tray:
            _wake_existing_instance()
        sys.exit(0)

    try:
        app = TranslatorApp(start_in_tray=args.tray)
        app.run()
    finally:
        if mutex:
            kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    main()
