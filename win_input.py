"""Windows-specific hotkey, clipboard, keyboard simulation, and autostart utilities."""

from __future__ import annotations

import ctypes
import sys
import threading
import time
import winreg
from ctypes import wintypes
from typing import Callable, NamedTuple, Optional, Tuple, Union

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# ---------------------------------------------------------------------------
# Win32 Constants & Structs
# ---------------------------------------------------------------------------
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000

WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
WM_APP_UPDATE_HOTKEY = 0x8001

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002

VK_CONTROL = 0x11
VK_LCONTROL = 0xA2
VK_RCONTROL = 0xA3
VK_MENU = 0x12  # Alt
VK_LMENU = 0xA4
VK_RMENU = 0xA5
VK_SHIFT = 0x10
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_LWIN = 0x5B
VK_RWIN = 0x5C

ULONG_PTR = ctypes.c_uint64 if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_uint32


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("ki", KEYBDINPUT),
        ("mi", MOUSEINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", _INPUT_UNION),
    ]


# Configure 64-bit safe signatures
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalFree.restype = wintypes.HGLOBAL
kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalSize.restype = ctypes.c_size_t
kernel32.GetCurrentThreadId.argtypes = []
kernel32.GetCurrentThreadId.restype = wintypes.DWORD

user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.CloseClipboard.argtypes = []
user32.CloseClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.argtypes = []
user32.EmptyClipboard.restype = wintypes.BOOL
user32.GetClipboardData.argtypes = [wintypes.UINT]
user32.GetClipboardData.restype = wintypes.HANDLE
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
user32.GetClipboardSequenceNumber.argtypes = []
user32.GetClipboardSequenceNumber.restype = wintypes.DWORD
user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]
user32.RegisterClipboardFormatW.restype = wintypes.UINT
user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
user32.IsClipboardFormatAvailable.restype = wintypes.BOOL

user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = wintypes.SHORT
user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostThreadMessageW.restype = wintypes.BOOL


# ---------------------------------------------------------------------------
# Hotkey Parsing
# ---------------------------------------------------------------------------
_SPECIAL_VKS: dict[str, int] = {
    "SPACE": 0x20,
    "TAB": 0x09,
    "ENTER": 0x0D,
    "RETURN": 0x0D,
    "ESC": 0x1B,
    "ESCAPE": 0x1B,
    "INSERT": 0x2D,
    "DELETE": 0x2E,
    "HOME": 0x24,
    "END": 0x23,
    "PAGEUP": 0x21,
    "PAGEDOWN": 0x22,
    "UP": 0x26,
    "DOWN": 0x28,
    "LEFT": 0x25,
    "RIGHT": 0x27,
    "OEM_PLUS": 0xBB,
    "OEM_MINUS": 0xBD,
}
for _i in range(1, 13):
    _SPECIAL_VKS[f"F{_i}"] = 0x70 + (_i - 1)


def parse_hotkey(hotkey_str: str) -> Tuple[int, int]:
    """Parse a hotkey string like 'Ctrl+Alt+T' into (win32_modifiers, vk_code)."""
    if not hotkey_str or not hotkey_str.strip():
        raise ValueError("Hotkey darf nicht leer sein.")

    parts = [p.strip().upper() for p in hotkey_str.split("+") if p.strip()]
    if not parts:
        raise ValueError(f"Ungültiger Hotkey: {hotkey_str}")

    mods = MOD_NOREPEAT
    vk: Optional[int] = None

    for part in parts:
        if part in ("CTRL", "CONTROL", "STRG"):
            mods |= MOD_CONTROL
        elif part in ("ALT", "MENU"):
            mods |= MOD_ALT
        elif part in ("SHIFT", "UMSCHALT"):
            mods |= MOD_SHIFT
        elif part in ("WIN", "META", "SUPER"):
            mods |= MOD_WIN
        elif part in _SPECIAL_VKS:
            vk = _SPECIAL_VKS[part]
        elif len(part) == 1 and ("A" <= part <= "Z" or "0" <= part <= "9"):
            vk = ord(part)
        else:
            raise ValueError(f"Unbekannte Taste im Hotkey: {part}")

    if vk is None:
        raise ValueError(f"Keine Haupttaste im Hotkey gefunden: {hotkey_str}")

    return mods, vk


# ---------------------------------------------------------------------------
# Global Hotkey Listener
# ---------------------------------------------------------------------------
class HotkeyManager:
    """Manages a single global Win32 hotkey in a background thread."""

    HOTKEY_ID = 1

    def __init__(self, hotkey_str: str, callback: Callable[[], None]):
        self._hotkey_str = hotkey_str
        self._callback = callback
        self._thread_id: Optional[int] = None
        self._ready = threading.Event()
        self._registered_ok = False
        self._last_error: str = ""
        self._lock = threading.Lock()
        self._running = True
        self._thread = threading.Thread(target=self._run, name="HotkeyThread", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=3.0)

    @property
    def is_registered(self) -> bool:
        return self._registered_ok

    @property
    def last_error(self) -> str:
        return self._last_error

    def _register_current(self) -> bool:
        user32.UnregisterHotKey(None, self.HOTKEY_ID)
        try:
            mods, vk = parse_hotkey(self._hotkey_str)
        except ValueError as exc:
            self._registered_ok = False
            self._last_error = str(exc)
            return False

        ok = bool(user32.RegisterHotKey(None, self.HOTKEY_ID, mods, vk))
        if not ok:
            err = ctypes.get_last_error()
            self._registered_ok = False
            self._last_error = (
                f"Hotkey '{self._hotkey_str}' konnte nicht registriert werden (Win32-Fehler {err}). "
                "Eventuell wird er bereits von einer anderen App belegt."
            )
            return False

        self._registered_ok = True
        self._last_error = ""
        return True

    def _run(self) -> None:
        self._thread_id = int(kernel32.GetCurrentThreadId())
        # Ensure message queue is created before RegisterHotKey
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0) if hasattr(user32, "PeekMessageW") else None

        self._register_current()
        self._ready.set()

        while self._running:
            ret = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if ret <= 0:
                break
            if msg.message == WM_HOTKEY and msg.wParam == self.HOTKEY_ID:
                threading.Thread(target=self._callback, name="HotkeyAction", daemon=True).start()
            elif msg.message == WM_APP_UPDATE_HOTKEY:
                self._register_current()
                self._ready.set()

        user32.UnregisterHotKey(None, self.HOTKEY_ID)

    def update_hotkey(self, new_hotkey: str) -> Tuple[bool, str]:
        with self._lock:
            self._hotkey_str = new_hotkey
            if not self._thread_id:
                return False, "Hotkey-Thread läuft nicht."
            self._ready.clear()
            user32.PostThreadMessageW(self._thread_id, WM_APP_UPDATE_HOTKEY, 0, 0)
            self._ready.wait(timeout=3.0)
            return self._registered_ok, self._last_error

    def stop(self) -> None:
        self._running = False
        if self._thread_id:
            user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)


# ---------------------------------------------------------------------------
# Clipboard & Keyboard Simulation
# ---------------------------------------------------------------------------
class ClipboardSnapshot(NamedTuple):
    """Snapshot of clipboard text and Windows privacy/history protection flags."""

    text: Optional[str]
    is_sensitive: bool = False


_FMT_EXCLUDE_MONITOR = user32.RegisterClipboardFormatW("ExcludeClipboardContentFromMonitorProcessing")
_FMT_CAN_HISTORY = user32.RegisterClipboardFormatW("CanIncludeInClipboardHistory")
_FMT_CAN_CLOUD = user32.RegisterClipboardFormatW("CanUploadToCloudClipboard")


def get_clipboard_sequence_number() -> int:
    return int(user32.GetClipboardSequenceNumber())


def _read_clipboard_dword_locked(fmt_id: int) -> Optional[int]:
    if not fmt_id or not user32.IsClipboardFormatAvailable(fmt_id):
        return None
    handle = user32.GetClipboardData(fmt_id)
    if not handle or kernel32.GlobalSize(handle) < 4:
        return None
    ptr = kernel32.GlobalLock(handle)
    if not ptr:
        return None
    try:
        return int(ctypes.c_uint32.from_address(ptr).value)
    finally:
        kernel32.GlobalUnlock(handle)


def _is_clipboard_sensitive_locked() -> bool:
    if _FMT_EXCLUDE_MONITOR and user32.IsClipboardFormatAvailable(_FMT_EXCLUDE_MONITOR):
        return True
    if _read_clipboard_dword_locked(_FMT_CAN_HISTORY) == 0:
        return True
    if _read_clipboard_dword_locked(_FMT_CAN_CLOUD) == 0:
        return True
    return False


def _set_clipboard_dword_locked(fmt_id: int, value: int) -> None:
    if not fmt_id:
        return
    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, 4)
    if not h_mem:
        return
    ptr = kernel32.GlobalLock(h_mem)
    if not ptr:
        kernel32.GlobalFree(h_mem)
        return
    try:
        ctypes.c_uint32.from_address(ptr).value = value
    finally:
        kernel32.GlobalUnlock(h_mem)
    if not user32.SetClipboardData(fmt_id, h_mem):
        kernel32.GlobalFree(h_mem)


def _apply_clipboard_sensitivity_locked() -> None:
    _set_clipboard_dword_locked(_FMT_EXCLUDE_MONITOR, 1)
    _set_clipboard_dword_locked(_FMT_CAN_HISTORY, 0)
    _set_clipboard_dword_locked(_FMT_CAN_CLOUD, 0)


def get_clipboard_snapshot(retries: int = 8, delay: float = 0.025) -> ClipboardSnapshot:
    """Read Unicode text and privacy/history flags from Windows clipboard safely."""
    for _ in range(retries):
        if user32.OpenClipboard(None):
            try:
                sensitive = _is_clipboard_sensitive_locked()
                handle = user32.GetClipboardData(CF_UNICODETEXT)
                if not handle:
                    return ClipboardSnapshot(text=None, is_sensitive=sensitive)
                ptr = kernel32.GlobalLock(handle)
                if not ptr:
                    return ClipboardSnapshot(text=None, is_sensitive=sensitive)
                try:
                    return ClipboardSnapshot(text=ctypes.wstring_at(ptr), is_sensitive=sensitive)
                finally:
                    kernel32.GlobalUnlock(handle)
            finally:
                user32.CloseClipboard()
        time.sleep(delay)
    return ClipboardSnapshot(text=None, is_sensitive=False)


def get_clipboard_text(retries: int = 8, delay: float = 0.025) -> Optional[str]:
    """Read Unicode text from Windows clipboard safely."""
    return get_clipboard_snapshot(retries=retries, delay=delay).text


def set_clipboard_text(
    text: str,
    retries: int = 8,
    delay: float = 0.025,
    sensitive: bool = False,
) -> bool:
    """Write Unicode text to Windows clipboard safely, optionally preserving privacy flags."""
    data = (text + "\0").encode("utf-16-le")
    for _ in range(retries):
        if user32.OpenClipboard(None):
            try:
                user32.EmptyClipboard()
                h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
                if not h_mem:
                    return False
                ptr = kernel32.GlobalLock(h_mem)
                if not ptr:
                    kernel32.GlobalFree(h_mem)
                    return False
                try:
                    ctypes.memmove(ptr, data, len(data))
                finally:
                    kernel32.GlobalUnlock(h_mem)
                if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                    kernel32.GlobalFree(h_mem)
                    return False
                if sensitive:
                    _apply_clipboard_sensitivity_locked()
                return True
            finally:
                user32.CloseClipboard()
        time.sleep(delay)
    return False


def _make_key_input(vk: int, key_up: bool = False) -> INPUT:
    flags = KEYEVENTF_KEYUP if key_up else 0
    return INPUT(
        type=INPUT_KEYBOARD,
        union=_INPUT_UNION(ki=KEYBDINPUT(wVk=vk, wScan=0, dwFlags=flags, time=0, dwExtraInfo=0)),
    )


def _send_inputs(inputs: list[INPUT]) -> None:
    arr = (INPUT * len(inputs))(*inputs)
    user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))


def wait_and_release_modifiers(timeout: float = 0.35) -> None:
    """Wait briefly for user to release hotkey modifiers, then force key-up for safety."""
    modifier_vks = [
        VK_CONTROL, VK_LCONTROL, VK_RCONTROL,
        VK_MENU, VK_LMENU, VK_RMENU,
        VK_SHIFT, VK_LSHIFT, VK_RSHIFT,
        VK_LWIN, VK_RWIN,
    ]
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        any_down = any(user32.GetAsyncKeyState(vk) & 0x8000 for vk in modifier_vks)
        if not any_down:
            break
        time.sleep(0.015)

    # Release any still-held modifier keys logically so Ctrl+C/V is clean
    ups = [_make_key_input(vk, key_up=True) for vk in modifier_vks if user32.GetAsyncKeyState(vk) & 0x8000]
    if ups:
        _send_inputs(ups)
        time.sleep(0.02)


def send_ctrl_combo(char_vk: int) -> None:
    """Send Ctrl+<key> cleanly."""
    inputs = [
        _make_key_input(VK_CONTROL, key_up=False),
        _make_key_input(char_vk, key_up=False),
        _make_key_input(char_vk, key_up=True),
        _make_key_input(VK_CONTROL, key_up=True),
    ]
    _send_inputs(inputs)


def capture_selected_text(timeout: float = 0.45) -> Tuple[Optional[str], Optional[ClipboardSnapshot]]:
    """Simulate Ctrl+C to capture currently selected text.

    Returns:
        Tuple of (captured_text, previous_clipboard_snapshot).
        When Ctrl+C does not modify the clipboard (nothing selected),
        returns (None, None) so the caller does not touch the clipboard.
    """
    prev_clip = get_clipboard_snapshot()
    seq_before = get_clipboard_sequence_number()

    wait_and_release_modifiers()
    send_ctrl_combo(ord("C"))

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if get_clipboard_sequence_number() != seq_before:
            time.sleep(0.02)
            captured = get_clipboard_text()
            return captured, prev_clip
        time.sleep(0.015)

    return None, None


def paste_text(
    text: str,
    restore_clipboard: Optional[Union[ClipboardSnapshot, str]] = None,
) -> bool:
    """Put `text` into clipboard and simulate Ctrl+V, then optionally restore clipboard."""
    if not set_clipboard_text(text):
        return False
    wait_and_release_modifiers(timeout=0.15)
    send_ctrl_combo(ord("V"))
    if restore_clipboard is not None:
        if isinstance(restore_clipboard, ClipboardSnapshot):
            if restore_clipboard.text is not None:
                time.sleep(0.16)
                set_clipboard_text(
                    restore_clipboard.text,
                    sensitive=restore_clipboard.is_sensitive,
                )
        else:
            time.sleep(0.16)
            set_clipboard_text(restore_clipboard)
    return True


def get_cursor_pos() -> Tuple[int, int]:
    """Return current Windows cursor (x, y) coordinates."""
    pt = wintypes.POINT()
    if user32.GetCursorPos(ctypes.byref(pt)):
        return int(pt.x), int(pt.y)
    return 400, 300


# ---------------------------------------------------------------------------
# Windows Autostart (HKCU Run)
# ---------------------------------------------------------------------------
_RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
_APP_REG_NAME = "tA-Translator"


def get_autostart_command() -> str:
    """Build the command line stored in Windows Run registry key."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --tray'
    # Dev mode: prefer pythonw.exe if available to avoid console window
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        pythonw = exe[:-10] + "pythonw.exe"
        import os
        if os.path.exists(pythonw):
            exe = pythonw
    import os
    script = os.path.abspath(os.path.join(os.path.dirname(__file__), "server.py"))
    return f'"{exe}" "{script}" --tray'


def is_autostart_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, _APP_REG_NAME)
            return True
    except FileNotFoundError:
        return False
    except OSError:
        return False


def set_autostart_enabled(enabled: bool) -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, _APP_REG_NAME, 0, winreg.REG_SZ, get_autostart_command())
            else:
                try:
                    winreg.DeleteValue(key, _APP_REG_NAME)
                except FileNotFoundError:
                    pass
        return True
    except OSError:
        return False
