# Changelog

All notable changes to **thomo.ART tA-Translator** are documented in this file.

## [v0.8] – 2026-12-01
### Dokumentation, Screenshot & Release-Struktur
- **`README.md` & `CHANGELOG.md` (`assets/tA-Translator.png`):** Aufbau der `README.md` an `tA-Studio-Cockpit` angeglichen (Funktionsübersicht mit App-Screenshot, Setup-Optionen, Datenschutz- & SmartScreen-Hinweise, Changelog und GPL-3.0-Copyright-Footer) sowie separates `CHANGELOG.md` eingeführt.

## [v0.7] – 2026-12-01
### GitHub Auto-Updater, Release-Workflow & Datenschutz-Härtung
- **GitHub Auto-Updater (`updater.py`, `server.py`, `web/index.html`, `web/style.css`, `web/app.js`):** Automatische Update-Prüfung gegen GitHub Releases (`tmode-1960/TA-Translator`), Update-Badge im Header, **App-Updates (GitHub)**-Bereich in den Einstellungen mit Fortschrittsbalken sowie 1-Klick **„Update installieren & neu starten“** für die Standalone-`.exe`.
- **GitHub Actions Release-Pipeline (`.github/workflows/release.yml`, `build_app.bat`):** Automatischer PyInstaller-Build und Release-Veröffentlichung bei `v*`-Tags sowie `--nopause`-Flag für `build_app.bat`.
- **Lizenz & Doku (`LICENSE`, `.gitignore`, `README.md`, `CHANGELOG.md`):** Projekt unter **GNU GPL v3.0** gestellt, `.gitignore` für Build-/Backup-/Config- und History-Ausschluss ergänzt und `README.md` strukturell an `tA-Studio-Cockpit` angeglichen.

## [v0.6] – 2026-11-30
### Initiales Desktop- & Tray-Release
- **Smart-Hotkey (`Ctrl+Alt+T`):** Erkennt automatisch Muttersprache vs. Fremdsprache, ersetzt eigenen Text direkt im Eingabefeld oder zeigt fremde Texte im Dark-Theme-Popup am Mauszeiger (`popup.py`, `win_input.py`).
- **Desktop-UI & System-Tray (`server.py`, `web/`):** Zweisprachige Oberfläche (Deutsch / Englisch) über `pywebview`, manueller Übersetzer, Sitzungsverlauf (rein im Arbeitsspeicher), Windows-Autostart (`--tray`) und Single-Instance-Schutz.
