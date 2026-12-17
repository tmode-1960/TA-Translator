# Changelog

All notable changes to **thomo.ART tA-Translator** are documented in this file.

## [v1.7] – 2026-12-17
### Password-Manager Clipboard Protection & Version Sync
- **No-Op Clipboard Guard (`win_input.py`, `server.py`):** When the hotkey is pressed with no text selected (`Ctrl+C` does not change the clipboard), `capture_selected_text()` now returns `(None, None)` so the existing clipboard—including password-manager entries and their auto-clear timers—is left completely untouched.
- **Privacy Flag Preservation (`win_input.py`, `server.py`):** Added `ClipboardSnapshot` to detect and preserve Windows clipboard privacy formats (`ExcludeClipboardContentFromMonitorProcessing`, `CanIncludeInClipboardHistory = 0`, `CanUploadToCloudClipboard = 0`) when restoring previous clipboard contents after a translation.
- **README Version Sync (`bump_version.py`):** Extended `bump_version.py` to automatically keep the `README.md` title version in sync on every version bump/sync.

## [v1.6] – 2026-12-01
### Updater Resilience & Static Asset Cache Fix
- **Updater DNS & Network Retries (`updater.py`):** Added `_urlopen_with_retry()` with automatic backoff for transient DNS/network errors (such as `[Errno 11002] getaddrinfo failed`) during release checks and asset downloads, plus `_format_network_error()` for clear user-facing messages.
- **No-Store Static Caching (`server.py`):** Added `Cache-Control: no-store` to static file responses (`/app.js`, `/index.html`, `/style.css`) so browsers never serve stale frontend code after an update.

## [v1.5] – 2026-12-01
### Periodic Background Update Checks
- **Automatic Tray & Interval Checks (`web/app.js`):** Added a 30-minute background update check interval plus an automatic check when restoring the window from the system tray (`visibilitychange`), using the 30-minute cache in `updater.py`.

## [v1.4] – 2026-12-01
### Version Placeholder Fix
- **i18n Template Interpolation (`web/app.js`):** Extended `t(key, vars)` to replace `{...}` placeholders so update status texts and modal version pills show actual version numbers instead of `v{ver}`.

## [v1.3] – 2026-12-01
### GitHub Issue Templates
- **Issue Chooser Forms (`.github/ISSUE_TEMPLATE/feature_request.yml`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `README.md`):** Added structured Feature Request and Bug Report templates tailored to `tA-Translator` and linked them directly in `README.md`.

## [v1.2] – 2026-12-01
### Collapsible Changelog History
- **`README.md`:** Limited visible `Recent Changes (Changelog)` entries to the 5 most recent versions (`v1.2`–`v0.8`) and moved older entries (`v0.6`–`v0.7`) into the collapsible `<details>` block matching `tA-Studio-Cockpit`.

## [v1.1] – 2026-12-01
### StudioCockpit-Style GitHub Update Modal & Header Badges
- **Dedicated Update Modal (`web/index.html`, `web/style.css`, `web/app.js`):** Added a standalone GitHub Update Modal matching `tA-Studio-Cockpit` with version comparison pills (`Current` → `New`), XSS-safe formatted release notes, percentage progress bar, and resilient disconnect/restart polling.
- **Header Badges (`web/index.html`, `web/style.css`, `web/app.js`):** Made the version badge clickable (`brand-badge-clickable`) for manual update checks and switched the update notification to a pulsing amber `⬆️ vX.Y` badge.

## [v1.0] – 2026-12-01
### README Feedback Links
- **`README.md`:** Removed GitHub Discussions links and pointed feedback & bug reports directly to GitHub Issues.

## [v0.9] – 2026-12-01
### English Documentation
- **`README.md` & `CHANGELOG.md`:** Translated the full GitHub documentation and changelog into English to match `tA-Studio-Cockpit`.

## [v0.8] – 2026-12-01
### Documentation, Screenshot & Release Structure
- **`README.md` & `CHANGELOG.md` (`assets/tA-Translator.png`):** Aligned `README.md` structure with `tA-Studio-Cockpit` (feature overview with app screenshot, setup options, privacy & SmartScreen notes, changelog, and GPL-3.0 copyright footer) and introduced a dedicated `CHANGELOG.md`.

## [v0.7] – 2026-12-01
### GitHub Auto-Updater, Release Workflow & Privacy Hardening
- **GitHub Auto-Updater (`updater.py`, `server.py`, `web/index.html`, `web/style.css`, `web/app.js`):** Added automatic release checking against GitHub Releases (`tmode-1960/TA-Translator`), a header update badge, an **App Updates (GitHub)** section in Settings with a progress bar, and 1-click **Update & Restart** for the standalone `.exe`.
- **GitHub Actions Release Pipeline (`.github/workflows/release.yml`, `build_app.bat`):** Added automated PyInstaller builds and GitHub Release publishing on `v*` tags, plus `--nopause` support in `build_app.bat`.
- **License & Docs (`LICENSE`, `.gitignore`, `README.md`, `CHANGELOG.md`):** Licensed the project under **GNU GPL v3.0**, added `.gitignore` rules excluding build/backup/config and history files, and expanded the GitHub documentation.

## [v0.6] – 2026-11-30
### Initial Desktop & Tray Release
- **Smart Hotkey (`Ctrl+Alt+T`):** Automatically detects native vs. foreign language, replaces your own text in-place or displays foreign text in a dark-theme popup next to the mouse cursor (`popup.py`, `win_input.py`).
- **Desktop UI & System Tray (`server.py`, `web/`):** Bilingual interface (German / English) via `pywebview`, manual translator, session history (in-memory only), Windows autostart (`--tray`), and single-instance protection.
