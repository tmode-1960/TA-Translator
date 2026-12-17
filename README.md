# thomo.ART tA-Translator (v1.7)

A compact Windows desktop and tray translator in the signature **thomo.ART** Studio UI design (`tA-Studio-Cockpit`, `tA-VideoMaker`, `tA-MusicMaker`) — powered by Google Translate (no API key required) with direct hotkey integration for **Discord**, browsers, and desktop apps.

> **💬 Feedback & Support:** Have an idea, question, or bug report? Open an **[Issue](https://github.com/tmode-1960/TA-Translator/issues/new/choose)** — user feedback directly shapes new features!

---

## 🧩 Features & Modules

### ⚡ Smart Hotkey & Inline Translation
* **Bidirectional Auto-Mode (Default: `Ctrl+Alt+T`):**
  * **Native → Target Language** (Default: German → English): Highlighted text is translated and **replaced in-place** — ideal for chat input boxes like Discord.
  * **Foreign → Native Language:** Highlighted text is translated and shown in a compact **dark-theme popup** right next to your mouse cursor (`Esc` or clicking outside closes it).
* **Customizable Hotkey:** Rebind directly in the UI via key capture or quick-select chips (`F9`, `Alt+Q`, `Ctrl+Alt+T`, …).
* **Clipboard Protection:** Optionally restores your previous clipboard contents after each translation.

### 💬 Manual Translator & Session History
* **Direct Text Translation:** Two-pane translator in the main window with automatic language detection, language swap (`⇄`), and `Ctrl+Enter` shortcut.
* **Session History (In-Memory):** Lists the last 25 translations from the current session with 1-click copy — completely cleared on exit.

### 📌 System Tray, Autostart & Auto-Updater
* **System Tray (`pystray`):** Keeps running quietly in the background when closed or minimized (double-click to restore the window, right-click to pause or quit).
* **Windows Autostart:** Optional silent tray startup (`--tray`) toggleable directly in Settings.
* **GitHub Auto-Updater:** Automatically checks for new GitHub Releases and updates the standalone `.exe` in one click, including automatic restart.

![thomo.ART tA-Translator — Desktop UI & Smart Hotkey](assets/tA-Translator.png)

---

## ⚙️ Platform & Desktop Features
* **Native Desktop App (`pywebview` / Edge WebView2):** Runs as a standalone Windows executable (`tA-Translator.exe`) with zero browser clutter.
* **Bilingual UI:** Switchable between **German** and **English**, including an interactive in-app guide (`❓ Help` / [USER_GUIDE.md](USER_GUIDE.md)).
* **Single-Instance Protection:** Launching the app again brings the existing window to the foreground.

---

## 📋 Requirements & Setup

### Option A: Standalone Windows Release (`tA-Translator.exe`)
1. Download the latest `tA-Translator.exe` from [GitHub Releases](https://github.com/tmode-1960/TA-Translator/releases).
2. Run **`tA-Translator.exe`** (no installation required; settings are stored locally in `%APPDATA%\tA-Translator\config.json`).

> **Note on Windows SmartScreen:** `tA-Translator.exe` is unsigned, so Windows may show an *"Unknown publisher"* prompt on first launch — click *More info → Run anyway*.

### Option B: Running from Python Source
1. Python **3.11+** (Windows) and Git.
2. Clone the repository:
   ```bash
   git clone https://github.com/tmode-1960/TA-Translator.git
   cd TA-Translator
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app or build the `.exe`:
   ```bat
   python server.py
   ```
   Or build the standalone `.exe` at `dist\tA-Translator.exe`:
   ```bat
   build_app.bat
   ```

---

## 🔒 Security & Privacy
* **No Persistent History:** Translation history lives strictly **in memory** during the active session (max 25 entries) and is never written to disk or transmitted externally.
* **Local-Only & Discord-TOS-Compliant:** Uses standard local Windows clipboard/input actions (`Ctrl+C` / `Ctrl+V`) on explicit hotkey press only — no Discord client modifications, no API automation, no auto-sending.
* **Verified Auto-Updater:** Accepts HTTPS downloads exclusively from official GitHub domains (`github.com`, `*.githubusercontent.com`).

---

## 📝 Recent Changes (Changelog)

* **v1.7:**
  * **Password-Manager Clipboard Protection (`win_input.py`, `server.py`):** Leaves the clipboard completely untouched when no text is selected on hotkey press, and preserves Windows privacy/history protection flags (`ExcludeClipboardContentFromMonitorProcessing`, `CanIncludeInClipboardHistory`, `CanUploadToCloudClipboard`) when restoring clipboard contents.
  * **README Version Sync (`bump_version.py`):** Automatically keeps the `README.md` header version in sync on every build/bump.
* **v1.6:**
  * **Updater Resilience & Cache Fix (`updater.py`, `server.py`):** Added automatic retries for transient DNS/network errors (`getaddrinfo failed` / `Errno 11002`) during update checks and downloads, cleaner error messages, and `Cache-Control: no-store` for static web assets so stale `app.js` files are never cached across updates.
* **v1.5:**
  * **Periodic Background Update Checks (`web/app.js`):** Added automatic 30-minute background update checks plus a check when restoring the window from the system tray (`visibilitychange`), respecting the 30-minute server cache.
* **v1.4:**
  * **Version Placeholder Fix (`web/app.js`):** Extended `t(key, vars)` to interpolate `{...}` placeholders (such as `{ver}`) so update status labels and modal version pills display actual version numbers instead of literal `v{ver}`.
* **v1.3:**
  * **GitHub Issue Templates (`.github/ISSUE_TEMPLATE/`, `README.md`):** Added structured `feature_request.yml` and `bug_report.yml` forms and linked them directly in `README.md` matching `tA-Studio-Cockpit`.
<details>
<summary>Older releases (v0.6 – v1.2)</summary>

* **v1.2:**
  * **Collapsible Changelog History (`README.md`):** Limited visible changelog entries to the 5 most recent releases and moved older versions into a collapsible `<details>` section matching `tA-Studio-Cockpit`.
* **v1.1:**
  * **StudioCockpit-Style Update Modal (`web/index.html`, `web/style.css`, `web/app.js`):** Replaced the inline settings update controls with a dedicated GitHub Update Modal (version comparison pills, formatted HTML release notes, percentage progress bar, and resilient restart handling), clickable version badge, and pulsing `⬆️ vX.Y` header badge.

* **v1.0:**
  * **README Feedback Links (`README.md`):** Removed GitHub Discussions links and kept direct Issue links.
* **v0.9:**
  * **English Documentation (`README.md`, `CHANGELOG.md`):** Translated `README.md` and `CHANGELOG.md` completely into English, matching `tA-Studio-Cockpit`.
* **v0.8:**
  * **Documentation & Screenshot (`README.md`, `CHANGELOG.md`, `assets/tA-Translator.png`):** Aligned `README.md` structure with `tA-Studio-Cockpit` (including app screenshot, security/privacy notes, GPL-3.0 copyright footer, and linked `CHANGELOG.md`).
* **v0.7:**
  * **GitHub Auto-Updater (`updater.py`, `server.py`, `web/`):** Added automatic release checking against `tmode-1960/TA-Translator`, header update badge, and 1-click download, install, and restart for `tA-Translator.exe`.
  * **GitHub Actions Release Pipeline (`.github/workflows/release.yml`, `build_app.bat`):** Automated Windows `.exe` builds on `v*` tags, added `--nopause` support to `build_app.bat`, `LICENSE` (GPL-3.0), and expanded documentation.
* **v0.6:**
  * **Initial Release (`server.py`, `translator.py`, `win_input.py`, `popup.py`, `web/`):** Smart Hotkey (`Ctrl+Alt+T`), dark-theme cursor popup, manual translator, in-memory history, system tray, Windows autostart (`--tray`), and single-instance protection.

</details>

👉 Detailed release notes: [CHANGELOG.md](CHANGELOG.md)

---

## 💬 Feedback, Feature Requests & Bug Reports

tA-Translator is actively maintained — your feedback, workflow ideas, and bug reports help decide what gets built next!

* **✨ Feature Requests:** Have a concrete feature or improvement in mind? Open a **[Feature Request](https://github.com/tmode-1960/TA-Translator/issues/new?template=feature_request.yml)**.
* **🐛 Bug Reports:** Found a bug or unexpected behavior? Submit a **[Bug Report](https://github.com/tmode-1960/TA-Translator/issues/new?template=bug_report.yml)**.

---

## 📄 License

Copyright © 2026 Thomas Möhrling (thomo.ART)  
Licensed under the **GNU General Public License v3.0 (GPL-3.0)** — see [LICENSE](LICENSE) for details.  
`thomo.ART`, `tA-Translator`, logos, and application icons remain reserved brand assets of **Thomas Möhrling (thomo.ART)**.
