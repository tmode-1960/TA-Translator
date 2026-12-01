# thomo.ART tA-Translator

Kompakter Windows-Desktop- und Tray-Übersetzer im Stil der **tA-***-Apps (`tA-Studio-Cockpit`, `tA-VideoMaker`, `tA-MusicMaker`) – mit Google Translate im Hintergrund (ohne API-Key).

## Funktionen
- **Smart-Hotkey (Standard: `Ctrl+Alt+T`):**
  - Markierten Text in der **Muttersprache** (Standard: Deutsch) → wird in die **Zielsprache** (Standard: Englisch) übersetzt und **direkt ersetzt** (ideal für das Discord-Textfeld).
  - Markierten Text in einer **Fremdsprache** (z. B. Englisch) → wird in die **Muttersprache** übersetzt und in einem kleinen **Dark-Theme-Popup** am Mauszeiger angezeigt.
- **System-Tray & Autostart:** Läuft unauffällig im Windows-Tray und kann direkt in den Einstellungen für den Windows-Autostart (`--tray`) aktiviert werden.
- **Auto-Updater:** Prüft automatisch auf neue **GitHub Releases** und kann die `.exe` direkt aus der App heraus aktualisieren und neu starten.
- **Datenschutz & Verlauf:** Der Übersetzungsverlauf wird ausschließlich **im Arbeitsspeicher** der aktuellen Sitzung gehalten (maximal 25 Einträge) und beim Beenden verworfen – es werden keine Verlaufsdaten gespeichert oder übertragen.
- **Discord-TOS-konform:** Arbeitet rein lokal über Standard-Windows-Aktionen (`Ctrl+C`/`Ctrl+V`) auf expliziten Hotkey-Druck – keine Discord-Client-Modifikationen, keine API-Automatisierung, kein automatisches Absenden.

## Download & Installation (Windows)
1. Lade die aktuelle `tA-Translator.exe` von der [GitHub Releases](https://github.com/tmode-1960/TA-Translator/releases)-Seite herunter.
2. Starte die `tA-Translator.exe` (keine Installation erforderlich; Einstellungen werden lokal unter `%APPDATA%\tA-Translator\config.json` gespeichert).

> **Hinweis zu Windows SmartScreen:** Da die `.exe` nicht kostenpflichtig code-signiert ist, zeigt Windows beim ersten Start eventuell eine SmartScreen-Warnung an. Klicke dort auf **„Weitere Informationen“ → „Trotzdem ausführen“**.

Ausführliche Bedienungsanleitung: siehe [USER_GUIDE.md](USER_GUIDE.md).

## Entwicklung & Build (`.exe` selbst erstellen)
```bat
pip install -r requirements.txt
python server.py
```
Oder als Standalone-`.exe` bauen:
```bat
build_app.bat
```
Erzeugt `dist\tA-Translator.exe`.

## Lizenz
Veröffentlicht unter der **GNU General Public License v3.0** – siehe [LICENSE](LICENSE).
