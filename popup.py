"""Lightweight floating translation popup in the thomo.ART dark theme."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from typing import Callable, Optional


# thomo.ART Dark Theme Palette (matching tA-Studio-Cockpit)
BG = "#0f1117"
PANEL = "#171a23"
PANEL2 = "#1e2230"
LINE = "#2a2f42"
TEXT = "#e7e9f0"
MUTE = "#9097ad"
ACCENT = "#8b5cf6"
ACCENT2 = "#33d6a6"
DANGER = "#ff5d6c"


class TranslationPopup:
    """Manages a single reusable frameless topmost popup window via tkinter."""

    def __init__(self, on_copy: Optional[Callable[[str], None]] = None):
        self._on_copy = on_copy
        self._queue: queue.Queue = queue.Queue()
        self._ready = threading.Event()
        self._root: Optional[tk.Tk] = None
        self._auto_close_after_id: Optional[str] = None
        self._current_text: str = ""
        self._ui_lang: str = "de"
        self._thread = threading.Thread(target=self._run_tk, name="PopupTkThread", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=3.0)

    def show(
        self,
        translated_text: str,
        source_lang: str,
        target_lang: str,
        x: int,
        y: int,
        auto_close_sec: int = 0,
        is_error: bool = False,
        ui_lang: str = "de",
    ) -> None:
        """Show or update the popup near (x, y)."""
        self._queue.put(
            (
                "show",
                {
                    "text": translated_text,
                    "source_lang": source_lang,
                    "target_lang": target_lang,
                    "x": x,
                    "y": y,
                    "auto_close_sec": auto_close_sec,
                    "is_error": is_error,
                    "ui_lang": ui_lang,
                },
            )
        )

    def hide(self) -> None:
        self._queue.put(("hide", None))

    def stop(self) -> None:
        self._queue.put(("stop", None))

    def _run_tk(self) -> None:
        root = tk.Tk()
        self._root = root
        root.withdraw()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.configure(bg=LINE)

        # Outer 1px border frame
        outer = tk.Frame(root, bg=PANEL, bd=0, highlightthickness=1, highlightbackground=ACCENT)
        outer.pack(fill="both", expand=True)

        # Header bar
        header = tk.Frame(outer, bg=PANEL2, height=28)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        self._lang_label = tk.Label(
            header,
            text="🌐 EN → DE",
            bg=PANEL2,
            fg=ACCENT2,
            font=("Segoe UI", 9, "bold"),
            padx=10,
        )
        self._lang_label.pack(side="left", pady=3)

        close_btn = tk.Label(
            header,
            text="✕",
            bg=PANEL2,
            fg=MUTE,
            font=("Segoe UI", 9, "bold"),
            padx=9,
            cursor="hand2",
        )
        close_btn.pack(side="right", fill="y")
        close_btn.bind("<Button-1>", lambda _e: self._hide_now())
        close_btn.bind("<Enter>", lambda _e: close_btn.configure(fg=TEXT))
        close_btn.bind("<Leave>", lambda _e: close_btn.configure(fg=MUTE))

        # Drag support via header
        self._drag_x = 0
        self._drag_y = 0

        def _start_drag(event):
            self._drag_x = event.x
            self._drag_y = event.y

        def _do_drag(event):
            nx = root.winfo_x() + (event.x - self._drag_x)
            ny = root.winfo_y() + (event.y - self._drag_y)
            root.geometry(f"+{nx}+{ny}")

        header.bind("<ButtonPress-1>", _start_drag)
        header.bind("<B1-Motion>", _do_drag)
        self._lang_label.bind("<ButtonPress-1>", _start_drag)
        self._lang_label.bind("<B1-Motion>", _do_drag)

        # Body text widget (read-only selectable)
        body_frame = tk.Frame(outer, bg=PANEL, padx=10, pady=8)
        body_frame.pack(fill="both", expand=True)

        self._text_box = tk.Text(
            body_frame,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            selectbackground=ACCENT,
            selectforeground="#ffffff",
            font=("Segoe UI", 10),
            relief="flat",
            bd=0,
            wrap="word",
            width=44,
            height=4,
            highlightthickness=0,
        )
        self._text_box.pack(fill="both", expand=True)

        # Footer bar
        footer = tk.Frame(outer, bg=PANEL2, height=30)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self._hint_label = tk.Label(
            footer,
            text="Esc oder Klick daneben schließt",
            bg=PANEL2,
            fg=MUTE,
            font=("Segoe UI", 8),
            padx=10,
        )
        self._hint_label.pack(side="left")

        self._copy_btn = tk.Label(
            footer,
            text="📋 Kopieren",
            bg=ACCENT,
            fg="#ffffff",
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=2,
            cursor="hand2",
        )
        self._copy_btn.pack(side="right", padx=8, pady=4)
        self._copy_btn.bind("<Button-1>", lambda _e: self._copy_current())

        root.bind("<Escape>", lambda _e: self._hide_now())
        root.bind("<FocusOut>", self._on_focus_out)

        self._ready.set()
        self._poll_queue()
        root.mainloop()

    def _on_focus_out(self, _event) -> None:
        if not self._root:
            return
        # Check if focus actually moved outside the popup
        try:
            focused = self._root.focus_get()
            if focused is None:
                self._hide_now()
        except Exception:
            self._hide_now()

    def _copy_current(self) -> None:
        if not self._current_text:
            return
        if self._on_copy:
            self._on_copy(self._current_text)
        elif self._root:
            self._root.clipboard_clear()
            self._root.clipboard_append(self._current_text)
        copied_txt = "✓ Copied" if self._ui_lang == "en" else "✓ Kopiert"
        copy_txt = "📋 Copy" if self._ui_lang == "en" else "📋 Kopieren"
        self._copy_btn.configure(text=copied_txt, bg=ACCENT2, fg="#0f1117")
        if self._root:
            self._root.after(1100, lambda: self._copy_btn.configure(text=copy_txt, bg=ACCENT, fg="#ffffff"))

    def _hide_now(self) -> None:
        if not self._root:
            return
        if self._auto_close_after_id is not None:
            try:
                self._root.after_cancel(self._auto_close_after_id)
            except Exception:
                pass
            self._auto_close_after_id = None
        self._root.withdraw()

    def _show_now(self, payload: dict) -> None:
        if not self._root:
            return
        text = payload["text"]
        src = (payload["source_lang"] or "auto").upper()
        tgt = (payload["target_lang"] or "de").upper()
        is_error = bool(payload.get("is_error"))
        self._ui_lang = "en" if payload.get("ui_lang") == "en" else "de"
        self._current_text = "" if is_error else text

        if is_error:
            err_title = "⚠ Notice" if self._ui_lang == "en" else "⚠ Hinweis"
            self._lang_label.configure(text=err_title, fg=DANGER)
        else:
            self._lang_label.configure(text=f"🌐 {src} → {tgt}", fg=ACCENT2)

        hint_txt = "Esc or click outside to close" if self._ui_lang == "en" else "Esc oder Klick daneben schließt"
        copy_txt = "📋 Copy" if self._ui_lang == "en" else "📋 Kopieren"
        self._hint_label.configure(text=hint_txt)
        self._copy_btn.configure(text=copy_txt, bg=ACCENT, fg="#ffffff")
        if is_error:
            self._copy_btn.pack_forget()
        else:
            if not self._copy_btn.winfo_ismapped():
                self._copy_btn.pack(side="right", padx=8, pady=4)

        # Dynamically size height based on line count & length
        approx_lines = max(2, min(12, sum(max(1, (len(line) // 42) + 1) for line in text.splitlines()) or 2))
        self._text_box.configure(state="normal", height=approx_lines, fg=DANGER if is_error else TEXT)
        self._text_box.delete("1.0", "end")
        self._text_box.insert("1.0", text)
        self._text_box.configure(state="disabled")

        self._root.update_idletasks()
        win_w = max(340, self._root.winfo_reqwidth())
        win_h = max(120, self._root.winfo_reqheight())

        screen_w = self._root.winfo_screenwidth()
        screen_h = self._root.winfo_screenheight()

        pos_x = min(max(8, payload["x"] + 14), screen_w - win_w - 12)
        pos_y = min(max(8, payload["y"] + 18), screen_h - win_h - 48)

        self._root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self._root.deiconify()
        self._root.lift()
        self._root.focus_force()

        if self._auto_close_after_id is not None:
            try:
                self._root.after_cancel(self._auto_close_after_id)
            except Exception:
                pass
            self._auto_close_after_id = None

        auto_close_sec = int(payload.get("auto_close_sec") or 0)
        if auto_close_sec > 0:
            self._auto_close_after_id = self._root.after(auto_close_sec * 1000, self._hide_now)

    def _poll_queue(self) -> None:
        if not self._root:
            return
        try:
            while True:
                cmd, payload = self._queue.get_nowait()
                if cmd == "show":
                    self._show_now(payload)
                elif cmd == "hide":
                    self._hide_now()
                elif cmd == "stop":
                    self._root.quit()
                    return
        except queue.Empty:
            pass
        self._root.after(25, self._poll_queue)
