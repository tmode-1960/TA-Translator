# thomo.ART tA-Translator (v0.8)

Ein kompakter Windows-Desktop- und Tray-Übersetzer im Design der **thomo.ART** Studio-Apps (`tA-Studio-Cockpit`, `tA-VideoMaker`, `tA-MusicMaker`) — mit Google Translate im Hintergrund (ohne API-Key) und direkter Hotkey-Integration für **Discord**, Browser und Desktop-Apps.

> **💬 Feedback & Community:** Du hast eine Idee, Frage oder einen Bug gefunden? Nutze gerne **[GitHub Discussions](https://github.com/tmode-1960/TA-Translator/discussions)** oder eröffne ein **[Issue](https://github.com/tmode-1960/TA-Translator/issues/new/choose)** — Feedback fließt direkt in die Weiterentwicklung ein!

---

## 🧩 Funktionen & Module

### ⚡ Smart-Hotkey & Inline-Übersetzung
* **Bidirektionale Automatik (Standard: `Ctrl+Alt+T`):**
  * **Muttersprache → Zielsprache** (Standard: Deutsch → Englisch): Markierter Text wird übersetzt und **direkt im Textfeld ersetzt** – ideal für Chat-Eingaben in Discord.
  * **Fremdsprache → Muttersprache:** Markierter Text wird übersetzt und in einem kompakten **Dark-Theme-Popup** direkt am Mauszeiger angezeigt (`Esc` oder Klick daneben schließt das Popup).
* **Frei konfigurierbarer Hotkey:** Direkt in der UI per Tastendruck oder Schnellauswahl-Chips (`F9`, `Alt+Q`, `Ctrl+Alt+T`, …) anpassbar.
* **Zwischenablage-Schutz:** Optionales automatisches Wiederherstellen der vorherigen Zwischenablage nach der Übersetzung.

### 💬 Manueller Übersetzer & Sitzungsverlauf
* **Direkte Text-Übersetzung:** Zwei-Felder-Übersetzer im Hauptfenster mit automatischer Spracherkennung, Sprachentausch (`⇄`) und `Ctrl+Enter`-Shortcut.
* **Sitzungsverlauf (In-Memory):** Zeigt die letzten 25 Übersetzungen der aktuellen Sitzung mit 1-Klick-Kopie – wird beim Beenden vollständig verworfen.

### 📌 System-Tray, Autostart & Auto-Updater
* **System-Tray (`pystray`):** Läuft unauffällig im Hintergrund weiter, wenn das Fenster geschlossen oder minimiert wird (Doppelklick öffnet das Fenster, Rechtsklick zum Pausieren oder Beenden).
* **Windows-Autostart:** Optionaler Start direkt im Tray (`--tray`) über die Einstellungen aktivierbar.
* **GitHub Auto-Updater:** Prüft automatisch auf neue GitHub Releases und aktualisiert die Standalone-`.exe` mit einem Klick inklusive automatischem Neustart.

![thomo.ART tA-Translator — Desktop-UI & Smart-Hotkey](assets/tA-Translator.png)

---

## ⚙️ Plattform & Desktop-Features
* **Native Desktop-App (`pywebview` / Edge WebView2):** Läuft als eigenständige Windows-App (`tA-Translator.exe`) ohne Browser-Ballast.
* **Zweisprachige Oberfläche:** Umschaltbar zwischen **Deutsch** und **English**, inklusive ausführlicher In-App-Anleitung (`❓ Hilfe` / [USER_GUIDE.md](USER_GUIDE.md)).
* **Single-Instance-Schutz:** Ein erneuter Start holt automatisch das bereits laufende Fenster in den Vordergrund.

---

## 📋 Voraussetzungen & Setup

### Option A: Standalone Windows Release (`tA-Translator.exe`)
1. Lade die aktuelle `tA-Translator.exe` von [GitHub Releases](https://github.com/tmode-1960/TA-Translator/releases) herunter.
2. Starte **`tA-Translator.exe`** (keine Installation nötig; Einstellungen werden lokal unter `%APPDATA%\tA-Translator\config.json` gespeichert).

> **Hinweis zu Windows SmartScreen:** Da `tA-Translator.exe` nicht kostenpflichtig code-signiert ist, zeigt Windows beim ersten Start eventuell eine Warnung (*„Unbekannter Herausgeber“*) — klicke dort auf **„Weitere Informationen“ → „Trotzdem ausführen“**.

### Option B: Start aus dem Python-Quellcode
1. Python **3.11+** (Windows) und Git.
2. Repository klonen:
   ```bash
   git clone https://github.com/tmode-1960/TA-Translator.git
   cd TA-Translator
   ```
3. Abhängigkeiten installieren:
   ```bash
   pip install -r requirements.txt
   ```
4. App starten oder `.exe` bauen:
   ```bat
   python server.py
   ```
   Oder als Standalone-`.exe` unter `dist\tA-Translator.exe` bauen:
   ```bat
   build_app.bat
   ```

---

## 🔒 Sicherheit & Datenschutz
* **Keine persistente History:** Der Übersetzungsverlauf existiert ausschließlich **im Arbeitsspeicher** der laufenden Sitzung (max. 25 Einträge) und wird niemals auf die Festplatte geschrieben oder weitergegeben.
* **Rein lokal & Discord-TOS-konform:** Arbeitet ausschließlich über lokale Windows-Eingabeaktionen (`Ctrl+C` / `Ctrl+V`) auf expliziten Hotkey-Druck — keine Discord-Client-Modifikationen, keine API-Automatisierung, kein automatisches Absenden.
* **Sicherer Auto-Updater:** Akzeptiert ausschließlich HTTPS-Downloads von offiziellen GitHub-Domains (`github.com`, `*.githubusercontent.com`).

---

## 📝 Recent Changes (Changelog)

* **v0.8:**
  * **Dokumentation & Screenshot (`README.md`, `CHANGELOG.md`, `assets/tA-Translator.png`):** `README.md` strukturell an `tA-Studio-Cockpit` angeglichen (inkl. Screenshot, Sicherheits-/Datenschutzhinweisen, GPL-3.0-Copyright-Footer und verlinktem `CHANGELOG.md`).
* **v0.7:**
  * **GitHub Auto-Updater (`updater.py`, `server.py`, `web/`):** Automatische Release-Prüfung gegen `tmode-1960/TA-Translator`, Header-Update-Badge sowie 1-Klick-Download, Installation und Neustart für `tA-Translator.exe`.
  * **GitHub Actions Release-Pipeline (`.github/workflows/release.yml`, `build_app.bat`):** Automatischer Windows-Build bei `v*`-Tags, `--nopause`-Unterstützung in `build_app.bat`, `LICENSE` (GPL-3.0) und erweiterte Dokumentation.
* **v0.6:**
  * **Initiales Release (`server.py`, `translator.py`, `win_input.py`, `popup.py`, `web/`):** Smart-Hotkey (`Ctrl+Alt+T`), Dark-Theme-Popup am Mauszeiger, manueller Übersetzer, In-Memory-Verlauf, System-Tray, Windows-Autostart (`--tray`) und Single-Instance-Schutz.

👉 Ausführliche Release-Notes: [CHANGELOG.md](CHANGELOG.md)

---

## 💬 Feedback, Feature-Wünsche & Bug-Reports

tA-Translator wird aktiv weiterentwickelt — dein Feedback hilft direkt dabei, neue Funktionen und Verbesserungen zu priorisieren!

* **💡 Ideen & Fragen:** Starte einen Thread in **[GitHub Discussions](https://github.com/tmode-1960/TA-Translator/discussions)**.
* **✨ Feature-Wünsche & 🐛 Bug-Reports:** Erstelle ein **[Issue](https://github.com/tmode-1960/TA-Translator/issues/new/choose)**.

---

## 📄 License

Copyright © 2026 Thomas Möhrling (thomo.ART)  
Licensed under the **GNU General Public License v3.0 (GPL-3.0)** — see [LICENSE](LICENSE) for details.  
`thomo.ART`, `tA-Translator`, logos, and application icons remain reserved brand assets of **Thomas Möhrling (thomo.ART)**.
