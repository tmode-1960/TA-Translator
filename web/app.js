(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);

  const I18N = {
    de: {
      toggle_active_title: "Globalen Hotkey pausieren oder aktivieren",
      status_active: "Aktiv",
      status_paused: "Pausiert",
      btn_tray: "🗕 Tray",
      btn_tray_title: "Fenster in den System-Tray minimieren",
      btn_help: "❓ Hilfe",
      btn_help_title: "Anleitung & Hilfe für Einsteiger",
      btn_settings_title: "Einstellungen",
      btn_quit: "⏻ Beenden",
      btn_quit_title: "tA-Translator komplett beenden",
      card_manual: "Manuelle Übersetzung",
      detected_prefix: "Erkannt:",
      manual_auto: "Automatisch erkennen",
      manual_src_title: "Quellsprache",
      manual_tgt_title: "Zielsprache",
      btn_swap_title: "Sprachen tauschen",
      btn_translate: "Übersetzen",
      manual_src_placeholder: "Text eingeben (Ctrl+Enter zum Übersetzen)…",
      manual_tgt_placeholder: "Übersetzung erscheint hier…",
      btn_clear: "Leeren",
      btn_copy: "📋 Kopieren",
      card_history: "Verlauf",
      btn_clear_history: "Verlauf leeren",
      history_empty: "Noch keine Übersetzungen in dieser Sitzung.",
      history_item_title: "Klicken zum Kopieren der Übersetzung",
      mode_replace: "Ersetzt",
      mode_popup: "Popup",
      mode_manual: "Manuell",
      card_hotkey: "Smart-Hotkey (Option A)",
      btn_more_settings: "⚙️ Einstellungen",
      smart_hotkey_info:
        "Markiere beliebigen Text (z. B. in Discord) und drücke deinen Hotkey:<br>" +
        "• <b>Muttersprache</b> → wird in Zielsprache übersetzt &amp; <b>direkt ersetzt</b>.<br>" +
        "• <b>Fremdsprache</b> → wird in Muttersprache übersetzt &amp; im <b>Popup</b> gezeigt.",
      lbl_hotkey: "Globaler Hotkey",
      inp_hotkey_title: "Klicken und gewünschte Tastenkombination drücken",
      btn_change_hotkey: "🎙️ Ändern",
      hotkey_recording: "Tastenkombination drücken… (Esc = Abbruch)",
      lbl_native_lang: "Muttersprache (Standard: DE)",
      lbl_target_lang: "Zielsprache (Standard: EN)",
      settings_title: "⚙️ Einstellungen",
      btn_close: "Schließen",
      settings_ui_lang: "App-Sprache / Language",
      lbl_auto_close: "Popup automatisch schließen",
      opt_auto_close_0: "Aus (Klick daneben oder Esc)",
      opt_auto_close_5: "Nach 5 Sekunden",
      opt_auto_close_10: "Nach 10 Sekunden",
      opt_auto_close_15: "Nach 15 Sekunden",
      chk_restore_clipboard: "Zwischenablage nach Übersetzung wiederherstellen",
      chk_autostart: "Autostart mit Windows (nur im Tray starten)",
      btn_done: "Fertig",
      saved_ok: "Gespeichert ✓",
      copied_ok: "Kopiert ✓",
      copied_hist_ok: "Übersetzung kopiert ✓",
      err_prefix: "Fehler:",
      search_lang_placeholder: "Sprache suchen (z. B. Filipino, tl)…",
      search_lang_empty: "Keine passende Sprache gefunden.",
      help_title: "❓ So funktioniert tA-Translator (Einfache Anleitung)",
      help_footer_tip: "Tipp: Unter ⚙️ kannst du jederzeit zwischen Deutsch & Englisch wechseln.",
      btn_help_done: "Verstanden",
      help_body_html:
        '<div class="help-section">' +
          '<h4>💡 Kurz erklärt: Wofür ist diese App?</h4>' +
          '<p>Mit <b>tA-Translator</b> kannst du Texte direkt in <b>Discord</b>, im Browser oder in anderen Programmen mit nur einem Tastendruck übersetzen – ohne ständig ein Übersetzungs-Fenster öffnen zu müssen.</p>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>✍️ 1. Deinen eigenen Text übersetzen (z. B. in Discord schreiben)</h4>' +
          '<ol>' +
            '<li>Schreibe deine Nachricht ganz normal auf <b>Deutsch</b> in das Textfeld.</li>' +
            '<li>Markiere deinen Text – am schnellsten mit <span class="kbd">Strg + A</span> (alles markieren) oder mit der Maus.</li>' +
            '<li>Drücke deinen Hotkey <span class="kbd js-help-hotkey">Ctrl+Alt+T</span>.</li>' +
            '<li><b>Fertig!</b> Dein deutscher Text wird automatisch durch die <b>englische</b> Übersetzung ersetzt. Danach kannst du wie gewohnt <span class="kbd">Enter</span> zum Absenden drücken.</li>' +
          '</ol>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>👀 2. Fremde Nachrichten lesen (z. B. Englisch → Deutsch)</h4>' +
          '<ol>' +
            '<li>Markiere die fremde Nachricht mit der Maus (linke Maustaste gedrückt halten und über den Text ziehen).</li>' +
            '<li>Drücke deinen Hotkey <span class="kbd js-help-hotkey">Ctrl+Alt+T</span>.</li>' +
            '<li>Neben deiner Maus erscheint ein kleines Fenster mit der <b>deutschen</b> Übersetzung.</li>' +
            '<li>Klicke einfach irgendwo daneben oder drücke <span class="kbd">Esc</span>, um das kleine Fenster wieder zu schließen.</li>' +
          '</ol>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>📌 3. Wo ist die App, wenn ich sie schließe?</h4>' +
          '<p>Wenn du oben rechts auf <b>✕</b> oder <b>🗕 Tray</b> klickst, läuft die App unauffällig im Hintergrund weiter, damit dein Hotkey immer funktioniert.<br>' +
          'Du findest das Symbol unten rechts neben der Windows-Uhr (eventuell hinter dem kleinen Pfeil <b>^</b>).<br>' +
          '• <b>Doppelklick</b> auf das Symbol öffnet dieses Fenster wieder.<br>' +
          '• <b>Rechtsklick</b> öffnet das Menü zum Pausieren oder Beenden.</p>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>🛠️ 4. Wenn mal etwas nicht klappt</h4>' +
          '<ul>' +
            '<li><b>Es passiert nichts?</b> Prüfe, ob der Text wirklich <b>markiert</b> (blau hinterlegt) ist und oben der grüne Punkt <b>Aktiv</b> leuchtet.</li>' +
            '<li><b>Tastenkombination schwer zu drücken?</b> Unter „Globaler Hotkey“ kannst du einfach auf <span class="kbd">F9</span> oder <span class="kbd">Alt+Q</span> klicken – dann reicht sogar eine leichtere Taste.</li>' +
          '</ul>' +
        '</div>',
      update_title: "App-Updates (GitHub)",
      update_idle: "Noch nicht geprüft",
      update_checking: "Prüfe GitHub Releases…",
      update_up_to_date: "Aktuell (v{ver})",
      update_available: "Neue Version v{ver} verfügbar!",
      update_error: "Prüfung fehlgeschlagen",
      btn_check_update: "Nach Updates suchen",
      brand_version_title: "Klicken, um auf GitHub nach Updates zu suchen",
      update_badge_title: "Neues Update verfügbar – klicken für Details",
      update_modal_title: "Update verfügbar",
      update_current_ver: "Aktuell: v{ver}",
      update_new_ver: "Neu: v{ver}",
      update_question: "Eine neue Version ist auf GitHub verfügbar. Möchtest du das Update jetzt herunterladen und installieren?",
      update_release_notes: "Versionshinweise",
      update_source_hint_html: "Hinweis: Die automatische 1-Klick-Installation ist nur in der kompilierten <code>tA-Translator.exe</code> verfügbar. Du kannst das Release direkt auf GitHub öffnen.",
      update_downloading: "Update wird heruntergeladen…",
      update_starting_download: "Starte Download…",
      update_installing: "Installiere…",
      update_restarting: "Update wird installiert – App startet neu…",
      update_connection_lost: "Verbindung zum Server verloren.",
      update_start_failed: "Installation konnte nicht gestartet werden.",
      update_btn_later: "Später",
      update_btn_github: "Auf GitHub öffnen",
      update_btn_install: "⬇️ Jetzt installieren",
    },
    en: {
      toggle_active_title: "Pause or enable global hotkey",
      status_active: "Active",
      status_paused: "Paused",
      btn_tray: "🗕 Tray",
      btn_tray_title: "Minimize window to system tray",
      btn_help: "❓ Help",
      btn_help_title: "Guide & Help for beginners",
      btn_settings_title: "Settings",
      btn_quit: "⏻ Quit",
      btn_quit_title: "Quit tA-Translator completely",
      card_manual: "Manual Translation",
      detected_prefix: "Detected:",
      manual_auto: "Auto-detect",
      manual_src_title: "Source language",
      manual_tgt_title: "Target language",
      btn_swap_title: "Swap languages",
      btn_translate: "Translate",
      manual_src_placeholder: "Enter text (Ctrl+Enter to translate)…",
      manual_tgt_placeholder: "Translation appears here…",
      btn_clear: "Clear",
      btn_copy: "📋 Copy",
      card_history: "History",
      btn_clear_history: "Clear history",
      history_empty: "No translations in this session yet.",
      history_item_title: "Click to copy translation",
      mode_replace: "Replaced",
      mode_popup: "Popup",
      mode_manual: "Manual",
      card_hotkey: "Smart Hotkey (Option A)",
      btn_more_settings: "⚙️ Settings",
      smart_hotkey_info:
        "Highlight any text (e.g. in Discord) and press your hotkey:<br>" +
        "• <b>Native language</b> → translated to target language &amp; <b>replaced in-place</b>.<br>" +
        "• <b>Foreign language</b> → translated to native language &amp; shown in a <b>popup</b>.",
      lbl_hotkey: "Global Hotkey",
      inp_hotkey_title: "Click and press your desired key combination",
      btn_change_hotkey: "🎙️ Change",
      hotkey_recording: "Press key combo… (Esc = cancel)",
      lbl_native_lang: "Native Language (Default: DE)",
      lbl_target_lang: "Target Language (Default: EN)",
      settings_title: "⚙️ Settings",
      btn_close: "Close",
      settings_ui_lang: "App Language / Sprache",
      lbl_auto_close: "Auto-close popup",
      opt_auto_close_0: "Off (click outside or Esc)",
      opt_auto_close_5: "After 5 seconds",
      opt_auto_close_10: "After 10 seconds",
      opt_auto_close_15: "After 15 seconds",
      chk_restore_clipboard: "Restore clipboard after translation",
      chk_autostart: "Autostart with Windows (start in tray)",
      btn_done: "Done",
      saved_ok: "Saved ✓",
      copied_ok: "Copied ✓",
      copied_hist_ok: "Translation copied ✓",
      err_prefix: "Error:",
      search_lang_placeholder: "Search language (e.g. Filipino, tl)…",
      search_lang_empty: "No matching language found.",
      help_title: "❓ How tA-Translator works (Simple Guide)",
      help_footer_tip: "Tip: Under ⚙️ you can switch between German & English anytime.",
      btn_help_done: "Got it",
      help_body_html:
        '<div class="help-section">' +
          '<h4>💡 In short: What does this app do?</h4>' +
          '<p>With <b>tA-Translator</b> you can translate text directly inside <b>Discord</b>, your browser, or any other app with a single shortcut – without opening a translation website.</p>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>✍️ 1. Translate what you type (e.g. writing in Discord)</h4>' +
          '<ol>' +
            '<li>Type your message normally in your <b>native language</b> inside the chat box.</li>' +
            '<li>Highlight your text – fastest way is <span class="kbd">Ctrl + A</span> (select all) or dragging with your mouse.</li>' +
            '<li>Press your hotkey <span class="kbd js-help-hotkey">Ctrl+Alt+T</span>.</li>' +
            '<li><b>Done!</b> Your text is automatically replaced with the translation. Then press <span class="kbd">Enter</span> as usual to send it.</li>' +
          '</ol>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>👀 2. Read foreign messages</h4>' +
          '<ol>' +
            '<li>Highlight the message with your mouse (hold left mouse button and drag across the text).</li>' +
            '<li>Press your hotkey <span class="kbd js-help-hotkey">Ctrl+Alt+T</span>.</li>' +
            '<li>A small popup appears next to your mouse showing the translation.</li>' +
            '<li>Simply click anywhere outside or press <span class="kbd">Esc</span> to close the popup.</li>' +
          '</ol>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>📌 3. Where is the app when I close the window?</h4>' +
          '<p>When you click <b>✕</b> or <b>🗕 Tray</b>, the app keeps running quietly in the background so your hotkey always works.<br>' +
          'You can find its icon in the bottom-right corner next to the Windows clock (possibly behind the small <b>^</b> arrow).<br>' +
          '• <b>Double-click</b> the icon to reopen this window.<br>' +
          '• <b>Right-click</b> to pause or quit the app.</p>' +
        '</div>' +
        '<div class="help-section">' +
          '<h4>🛠️ 4. Troubleshooting</h4>' +
          '<ul>' +
            '<li><b>Nothing happens?</b> Make sure the text is actually <b>highlighted</b> and the green <b>Active</b> dot at the top is on.</li>' +
            '<li><b>Hard to press the shortcut?</b> Under “Global Hotkey” you can simply click <span class="kbd">F9</span> or <span class="kbd">Alt+Q</span> for an easier key.</li>' +
          '</ul>' +
        '</div>',
      update_title: "App Updates (GitHub)",
      update_idle: "Not checked yet",
      update_checking: "Checking GitHub Releases…",
      update_up_to_date: "Up to date (v{ver})",
      update_available: "New version v{ver} available!",
      update_error: "Check failed",
      btn_check_update: "Check for updates",
      brand_version_title: "Click to check for updates on GitHub",
      update_badge_title: "New update available – click for details",
      update_modal_title: "Update Available",
      update_current_ver: "Current: v{ver}",
      update_new_ver: "New: v{ver}",
      update_question: "A new version is available on GitHub. Would you like to download and install it now?",
      update_release_notes: "Release Notes",
      update_source_hint_html: "Note: 1-click auto-install is only available in the compiled <code>tA-Translator.exe</code>. You can open the release directly on GitHub.",
      update_downloading: "Downloading update…",
      update_starting_download: "Starting download…",
      update_installing: "Installing…",
      update_restarting: "Installing update – app is restarting…",
      update_connection_lost: "Lost connection to server.",
      update_start_failed: "Could not start installation.",
      update_btn_later: "Later",
      update_btn_github: "Open on GitHub",
      update_btn_install: "⬇️ Install now",
    },
  };

  const state = {
    uiLang: "de",
    languages: {},
    config: {},
    recordingHotkey: false,
    lastHistoryHash: "",
  };

  function t(key, vars = null) {
    const dict = I18N[state.uiLang] || I18N.de;
    let str = dict[key] ?? I18N.de[key] ?? key;
    if (vars && typeof vars === "object") {
      for (const [k, v] of Object.entries(vars)) {
        str = str.replaceAll(`{${k}}`, String(v ?? ""));
      }
    }
    return str;
  }

  function applyLanguage(lang) {
    state.uiLang = lang === "en" ? "en" : "de";
    document.documentElement.lang = state.uiLang;

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-html]").forEach((el) => {
      el.innerHTML = t(el.dataset.i18nHtml);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      el.title = t(el.dataset.i18nTitle);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });

    const autoOpt = $("selManualSource").querySelector('option[value="auto"]');
    if (autoOpt) autoOpt.textContent = t("manual_auto");
    syncAllSearchableSelects();

    const statusText = $("statusText");
    if (statusText) {
      statusText.textContent = state.config.enabled ? t("status_active") : t("status_paused");
    }

    // Re-render history labels in new language
    state.lastHistoryHash = "";
  }

  async function api(path, body = null) {
    const opts = body !== null
      ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
      : { method: "GET" };
    const res = await fetch(path, opts);
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  const searchableSelects = new Map();

  function syncSearchableSelect(select) {
    const ctrl = searchableSelects.get(select);
    if (ctrl) ctrl.sync();
  }

  function syncAllSearchableSelects() {
    searchableSelects.forEach((ctrl) => ctrl.sync());
  }

  function closeAllSearchableMenus(exceptSelect = null) {
    searchableSelects.forEach((ctrl, sel) => {
      if (sel !== exceptSelect) ctrl.close();
    });
  }

  function enhanceSearchableSelect(select) {
    if (!select || searchableSelects.has(select)) return;

    select.classList.add("ss-native-hidden");
    const wrap = document.createElement("div");
    wrap.className = "ss-wrap";

    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "ss-trigger";
    const triggerLabel = document.createElement("span");
    triggerLabel.className = "ss-trigger-label";
    const caret = document.createElement("span");
    caret.className = "ss-caret";
    caret.textContent = "▾";
    trigger.appendChild(triggerLabel);
    trigger.appendChild(caret);

    const menu = document.createElement("div");
    menu.className = "ss-menu";
    menu.hidden = true;

    const searchWrap = document.createElement("div");
    searchWrap.className = "ss-search-wrap";
    const searchInput = document.createElement("input");
    searchInput.type = "text";
    searchInput.className = "ss-search";
    searchWrap.appendChild(searchInput);

    const listEl = document.createElement("div");
    listEl.className = "ss-list";

    menu.appendChild(searchWrap);
    menu.appendChild(listEl);
    wrap.appendChild(trigger);
    document.body.appendChild(menu);
    select.parentNode.insertBefore(wrap, select.nextSibling);

    let isOpen = false;

    function sync() {
      const selectedOpt = select.options[select.selectedIndex];
      triggerLabel.textContent = selectedOpt ? selectedOpt.textContent : "";
      trigger.title = select.title || "";
      searchInput.placeholder = t("search_lang_placeholder");
    }

    function renderList(filter = "") {
      listEl.innerHTML = "";
      const q = filter.trim().toLowerCase();
      let count = 0;

      for (const opt of select.options) {
        const text = opt.textContent || "";
        const val = opt.value || "";
        if (q && !text.toLowerCase().includes(q) && !val.toLowerCase().includes(q)) {
          continue;
        }
        count++;
        const item = document.createElement("div");
        item.className = "ss-option" + (opt.value === select.value ? " is-selected" : "");

        const nameSpan = document.createElement("span");
        nameSpan.textContent = text.replace(/\s*\([^)]*\)$/, "");

        const codeSpan = document.createElement("span");
        codeSpan.className = "ss-option-code";
        codeSpan.textContent = val;

        item.appendChild(nameSpan);
        item.appendChild(codeSpan);

        item.addEventListener("click", () => {
          select.value = val;
          sync();
          close();
          select.dispatchEvent(new Event("change", { bubbles: true }));
        });
        listEl.appendChild(item);
      }

      if (!count) {
        const empty = document.createElement("div");
        empty.className = "ss-empty";
        empty.textContent = t("search_lang_empty");
        listEl.appendChild(empty);
      }
    }

    function positionMenu() {
      const rect = trigger.getBoundingClientRect();
      const menuW = Math.max(rect.width, 240);
      const maxH = 290;
      const spaceBelow = window.innerHeight - rect.bottom - 10;
      const top = spaceBelow >= 190 ? rect.bottom + 4 : Math.max(8, rect.top - Math.min(maxH, 280) - 4);
      const left = Math.min(rect.left, window.innerWidth - menuW - 10);

      menu.style.width = `${menuW}px`;
      menu.style.left = `${Math.max(8, left)}px`;
      menu.style.top = `${top}px`;
    }

    function open() {
      closeAllSearchableMenus(select);
      isOpen = true;
      trigger.classList.add("is-open");
      searchInput.placeholder = t("search_lang_placeholder");
      searchInput.value = "";
      renderList("");
      menu.hidden = false;
      positionMenu();
      searchInput.focus();
    }

    function close() {
      if (!isOpen) return;
      isOpen = false;
      trigger.classList.remove("is-open");
      menu.hidden = true;
    }

    trigger.addEventListener("click", (e) => {
      e.stopPropagation();
      if (isOpen) close();
      else open();
    });

    menu.addEventListener("click", (e) => e.stopPropagation());

    searchInput.addEventListener("input", () => {
      renderList(searchInput.value);
    });

    searchInput.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        close();
      } else if (e.key === "Enter") {
        e.preventDefault();
        const first = listEl.querySelector(".ss-option");
        if (first) first.click();
      }
    });

    document.addEventListener("click", () => close());
    window.addEventListener("resize", () => { if (isOpen) positionMenu(); });

    searchableSelects.set(select, { sync, close });
    sync();
  }

  function populateLanguages(languages) {
    const selManualSource = $("selManualSource");
    const selManualTarget = $("selManualTarget");
    const selNative = $("selNativeLang");
    const selTarget = $("selTargetLang");

    const entries = Object.entries(languages);
    const buildOptions = (select, includeAuto) => {
      const current = select.value;
      select.innerHTML = "";
      if (includeAuto) {
        const opt = document.createElement("option");
        opt.value = "auto";
        opt.textContent = t("manual_auto");
        select.appendChild(opt);
      }
      for (const [code, label] of entries) {
        const opt = document.createElement("option");
        opt.value = code;
        opt.textContent = `${label} (${code})`;
        select.appendChild(opt);
      }
      if (current) select.value = current;
      enhanceSearchableSelect(select);
      syncSearchableSelect(select);
    };

    buildOptions(selManualSource, true);
    buildOptions(selManualTarget, false);
    buildOptions(selNative, false);
    buildOptions(selTarget, false);
  }

  function applyConfigToUI(cfg, hotkeyOk, hotkeyError) {
    state.config = cfg;
    const newUiLang = cfg.ui_lang === "en" ? "en" : "de";
    if (newUiLang !== state.uiLang) {
      applyLanguage(newUiLang);
    }

    $("selUiLang").value = newUiLang;
    $("inpHotkey").value = cfg.hotkey || "Ctrl+Alt+T";
    $("headerHotkey").textContent = cfg.hotkey || "Ctrl+Alt+T";
    $("selNativeLang").value = cfg.native_lang || "de";
    $("selTargetLang").value = cfg.target_lang || "en";
    syncAllSearchableSelects();
    $("selAutoClose").value = String(cfg.popup_auto_close_sec ?? 0);
    $("chkRestoreClipboard").checked = Boolean(cfg.restore_clipboard);
    $("chkAutostart").checked = Boolean(cfg.autostart);

    const pill = $("btnToggleActive");
    const statusText = $("statusText");
    if (cfg.enabled) {
      pill.classList.add("is-active");
      statusText.textContent = t("status_active");
    } else {
      pill.classList.remove("is-active");
      statusText.textContent = t("status_paused");
    }

    const errBox = $("hotkeyError");
    if (!hotkeyOk && hotkeyError) {
      errBox.textContent = hotkeyError;
      errBox.hidden = false;
    } else {
      errBox.hidden = true;
    }
  }

  function renderHistory(history) {
    const hash = JSON.stringify(history.map((h) => h.id)) + "_" + state.uiLang;
    if (hash === state.lastHistoryHash) return;
    state.lastHistoryHash = hash;

    const container = $("historyList");
    container.innerHTML = "";
    if (!history.length) {
      const empty = document.createElement("div");
      empty.className = "empty-hint";
      empty.textContent = t("history_empty");
      container.appendChild(empty);
      return;
    }

    const modeLabels = {
      replace: t("mode_replace"),
      popup: t("mode_popup"),
      manual: t("mode_manual"),
    };

    for (const item of history) {
      const div = document.createElement("div");
      div.className = "history-item";
      div.title = t("history_item_title");

      const meta = document.createElement("div");
      meta.className = "history-meta";

      const left = document.createElement("span");
      left.textContent = `${(item.source_lang || "auto").toUpperCase()} → ${(item.target_lang || "").toUpperCase()}  •  ${item.time || ""}`;

      const tag = document.createElement("span");
      tag.className = `mode-tag ${item.mode || "manual"}`;
      tag.textContent = modeLabels[item.mode] || item.mode;

      meta.appendChild(left);
      meta.appendChild(tag);

      const src = document.createElement("div");
      src.className = "history-src";
      src.textContent = item.source_text;

      const tgt = document.createElement("div");
      tgt.className = "history-tgt";
      tgt.textContent = item.translated_text;

      div.appendChild(meta);
      div.appendChild(src);
      div.appendChild(tgt);

      div.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(item.translated_text);
          showSaveStatus(t("copied_hist_ok"));
        } catch {}
      });

      container.appendChild(div);
    }
  }

  let saveTimer = null;
  function showSaveStatus(msg) {
    const el = $("saveStatus");
    const modalEl = $("modalSaveStatus");
    if (el) el.textContent = msg;
    if (modalEl) modalEl.textContent = msg;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      if (el) el.textContent = "";
      if (modalEl) modalEl.textContent = "";
    }, 2000);
  }

  async function saveSettings(partial) {
    try {
      const data = await api("/api/settings", partial);
      applyConfigToUI(data.config, data.hotkey_ok, data.hotkey_error);
      renderHistory(data.history || []);
      showSaveStatus(t("saved_ok"));
    } catch (err) {
      showSaveStatus(`${t("err_prefix")} ${err.message}`);
    }
  }

  async function refreshState(initDefaults = false) {
    try {
      const data = await api("/api/state");
      if (data.version) $("brandVersion").textContent = `v${data.version}`;
      if (initDefaults) {
        state.languages = data.languages || {};
        populateLanguages(state.languages);
        $("selManualSource").value = "auto";
        $("selManualTarget").value = data.config.target_lang || "en";
        applyLanguage(data.config.ui_lang || "de");
        syncAllSearchableSelects();
      }
      applyConfigToUI(data.config, data.hotkey_ok, data.hotkey_error);
      renderHistory(data.history || []);
    } catch {}
  }

  async function runManualTranslate() {
    const text = $("txtManualSource").value;
    if (!text.trim()) return;
    const btn = $("btnManualTranslate");
    btn.disabled = true;
    try {
      const data = await api("/api/translate", {
        text,
        source_lang: $("selManualSource").value,
        target_lang: $("selManualTarget").value,
      });
      $("txtManualTarget").value = data.translated_text || "";
      const badge = $("manualDetectedBadge");
      if (data.source_lang && data.source_lang !== "auto") {
        badge.textContent = `${t("detected_prefix")} ${data.source_lang.toUpperCase()}`;
        badge.hidden = false;
      } else {
        badge.hidden = true;
      }
      await refreshState(false);
    } catch (err) {
      $("txtManualTarget").value = `${t("err_prefix")} ${err.message}`;
    } finally {
      btn.disabled = false;
    }
  }

  // Settings & Help Modals
  function openSettingsModal() {
    $("settingsModal").hidden = false;
  }

  function closeSettingsModal() {
    $("settingsModal").hidden = true;
  }

  function openHelpModal() {
    const hk = state.config.hotkey || "Ctrl+Alt+T";
    document.querySelectorAll(".js-help-hotkey").forEach((el) => {
      el.textContent = hk;
    });
    $("helpModal").hidden = false;
  }

  function closeHelpModal() {
    $("helpModal").hidden = true;
  }

  // Hotkey Recorder
  function startHotkeyRecording() {
    state.recordingHotkey = true;
    const inp = $("inpHotkey");
    inp.classList.add("recording");
    inp.value = t("hotkey_recording");
    inp.focus();
  }

  function stopHotkeyRecording(restoreValue = true) {
    state.recordingHotkey = false;
    const inp = $("inpHotkey");
    inp.classList.remove("recording");
    if (restoreValue) {
      inp.value = state.config.hotkey || "Ctrl+Alt+T";
    }
  }

  function keyEventToHotkeyString(e) {
    const key = e.key;
    if (["Control", "Alt", "Shift", "Meta"].includes(key)) return null;

    const parts = [];
    if (e.ctrlKey) parts.push("Ctrl");
    if (e.altKey) parts.push("Alt");
    if (e.shiftKey) parts.push("Shift");

    let main = key.toUpperCase();
    if (main === " ") main = "SPACE";
    else if (main === "ARROWUP") main = "UP";
    else if (main === "ARROWDOWN") main = "DOWN";
    else if (main === "ARROWLEFT") main = "LEFT";
    else if (main === "ARROWRIGHT") main = "RIGHT";
    else if (!/^([A-Z0-9]|F[1-9]|F1[0-2]|SPACE|TAB|INSERT|DELETE|HOME|END|PAGEUP|PAGEDOWN|UP|DOWN|LEFT|RIGHT)$/.test(main)) {
      return null;
    }

    parts.push(main);
    return parts.join("+");
  }

  function bindEvents() {
    $("btnManualTranslate").addEventListener("click", runManualTranslate);
    $("txtManualSource").addEventListener("keydown", (e) => {
      if (e.ctrlKey && e.key === "Enter") {
        e.preventDefault();
        runManualTranslate();
      }
    });

    $("btnSwapManual").addEventListener("click", () => {
      const src = $("selManualSource").value;
      const tgt = $("selManualTarget").value;
      if (src !== "auto") {
        $("selManualSource").value = tgt;
        $("selManualTarget").value = src;
      } else {
        $("selManualTarget").value = tgt === (state.config.target_lang || "en")
          ? (state.config.native_lang || "de")
          : (state.config.target_lang || "en");
      }
      syncAllSearchableSelects();
      const prevOut = $("txtManualTarget").value;
      if (prevOut) {
        $("txtManualSource").value = prevOut;
        runManualTranslate();
      }
    });

    $("btnClearSource").addEventListener("click", () => {
      $("txtManualSource").value = "";
      $("txtManualTarget").value = "";
      $("manualDetectedBadge").hidden = true;
    });

    $("btnCopyTarget").addEventListener("click", async () => {
      const val = $("txtManualTarget").value;
      if (!val) return;
      try {
        await navigator.clipboard.writeText(val);
        showSaveStatus(t("copied_ok"));
      } catch {}
    });

    $("btnClearHistory").addEventListener("click", async () => {
      await api("/api/history/clear", {});
      state.lastHistoryHash = "";
      renderHistory([]);
    });

    $("btnToggleActive").addEventListener("click", () => {
      saveSettings({ enabled: !state.config.enabled });
    });

    $("selUiLang").addEventListener("change", (e) => {
      saveSettings({ ui_lang: e.target.value });
    });

    $("selNativeLang").addEventListener("change", (e) => {
      saveSettings({ native_lang: e.target.value });
    });

    $("selTargetLang").addEventListener("change", (e) => {
      saveSettings({ target_lang: e.target.value });
    });

    $("selAutoClose").addEventListener("change", (e) => {
      saveSettings({ popup_auto_close_sec: Number(e.target.value) });
    });

    $("chkRestoreClipboard").addEventListener("change", (e) => {
      saveSettings({ restore_clipboard: e.target.checked });
    });

    $("chkAutostart").addEventListener("change", (e) => {
      saveSettings({ autostart: e.target.checked });
    });

    $("btnSettings").addEventListener("click", openSettingsModal);
    $("btnOpenSettingsInline").addEventListener("click", openSettingsModal);
    $("btnCloseSettings").addEventListener("click", closeSettingsModal);
    $("btnSettingsDone").addEventListener("click", closeSettingsModal);
    $("settingsModal").addEventListener("click", (e) => {
      if (e.target === $("settingsModal")) closeSettingsModal();
    });

    $("btnHelp").addEventListener("click", openHelpModal);
    $("btnCloseHelp").addEventListener("click", closeHelpModal);
    $("btnHelpDone").addEventListener("click", closeHelpModal);
    $("helpModal").addEventListener("click", (e) => {
      if (e.target === $("helpModal")) closeHelpModal();
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (!$("updateModal").hidden && !$("btnInstallUpdate").disabled) closeUpdateModal(true);
        else if (!$("helpModal").hidden) closeHelpModal();
        else if (!$("settingsModal").hidden) closeSettingsModal();
      }
    });

    $("btnRecordHotkey").addEventListener("click", startHotkeyRecording);
    $("inpHotkey").addEventListener("click", startHotkeyRecording);
    $("inpHotkey").addEventListener("keydown", (e) => {
      if (!state.recordingHotkey) return;
      e.preventDefault();
      e.stopPropagation();
      if (e.key === "Escape") {
        stopHotkeyRecording(true);
        return;
      }
      const combo = keyEventToHotkeyString(e);
      if (combo) {
        stopHotkeyRecording(false);
        saveSettings({ hotkey: combo });
      }
    });
    $("inpHotkey").addEventListener("blur", () => {
      if (state.recordingHotkey) stopHotkeyRecording(true);
    });

    document.querySelectorAll(".chip[data-hotkey]").forEach((chip) => {
      chip.addEventListener("click", () => {
        saveSettings({ hotkey: chip.dataset.hotkey });
      });
    });

    $("btnMinimizeTray").addEventListener("click", () => api("/api/window/minimize_tray", {}));
    $("btnQuitApp").addEventListener("click", () => api("/api/app/quit", {}));

    $("brandVersion").addEventListener("click", () => checkForUpdates(true));
    $("btnUpdateBadge").addEventListener("click", () => {
      if (_latestUpdateInfo) openUpdateModal(_latestUpdateInfo);
      else checkForUpdates(true);
    });
    $("btnCheckUpdate").addEventListener("click", () => checkForUpdates(true));
    $("btnCloseUpdateModal").addEventListener("click", () => closeUpdateModal(true));
    $("btnDismissUpdate").addEventListener("click", () => closeUpdateModal(true));
    $("updateModal").addEventListener("click", (e) => {
      if (e.target === $("updateModal") && !$("btnInstallUpdate").disabled) {
        closeUpdateModal(true);
      }
    });
    $("btnInstallUpdate").addEventListener("click", startUpdateInstall);
  }

  let _latestUpdateInfo = null;
  let _updatePollTimer = null;
  let _consecutivePollErrors = 0;
  let _lastPollStatus = "";

  function formatReleaseNotesHtml(md) {
    const esc = (s) => String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
    const inline = (s) => esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>");

    const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let inList = false;

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) {
        if (inList) { out.push("</ul>"); inList = false; }
        continue;
      }
      const hMatch = line.match(/^(#{1,4})\s+(.*)$/);
      if (hMatch) {
        if (inList) { out.push("</ul>"); inList = false; }
        const tag = hMatch[1].length <= 3 ? "h3" : "h4";
        out.push(`<${tag}>${inline(hMatch[2])}</${tag}>`);
        continue;
      }
      const bqMatch = line.match(/^>\s?(.*)$/);
      if (bqMatch) {
        if (inList) { out.push("</ul>"); inList = false; }
        out.push(`<blockquote>${inline(bqMatch[1])}</blockquote>`);
        continue;
      }
      const liMatch = line.match(/^[-*]\s+(.*)$/);
      if (liMatch) {
        if (!inList) { out.push("<ul>"); inList = true; }
        out.push(`<li>${inline(liMatch[1])}</li>`);
        continue;
      }
      if (inList) { out.push("</ul>"); inList = false; }
      out.push(`<p>${inline(line)}</p>`);
    }
    if (inList) out.push("</ul>");
    return out.join("");
  }

  function updateUpdateVersionLabels() {
    if (!_latestUpdateInfo) return;
    $("updateCurrentVer").textContent = t("update_current_ver", { ver: _latestUpdateInfo.current_version || "?" });
    $("updateNewVer").textContent = t("update_new_ver", { ver: _latestUpdateInfo.latest_version || "?" });
  }

  function openUpdateModal(info) {
    if (!info) return;
    _latestUpdateInfo = info;
    updateUpdateVersionLabels();
    $("btnOpenReleaseUrl").href = info.release_url || info.releases_url || "https://github.com/tmode-1960/TA-Translator/releases";

    const notesWrap = $("updateNotesWrap");
    const notesText = $("updateNotesText");
    if (info.release_notes) {
      notesText.innerHTML = formatReleaseNotesHtml(info.release_notes);
      notesWrap.hidden = false;
    } else {
      notesWrap.hidden = true;
    }

    const canAuto = Boolean(info.can_auto_install);
    const btnInstall = $("btnInstallUpdate");
    btnInstall.hidden = !canAuto;
    btnInstall.disabled = false;
    $("updateSourceHint").hidden = canAuto;
    $("updateProgressWrap").hidden = true;
    $("btnDismissUpdate").disabled = false;
    $("updateModal").hidden = false;
  }

  function closeUpdateModal(rememberDismiss = false) {
    if (_updatePollTimer) {
      clearInterval(_updatePollTimer);
      _updatePollTimer = null;
    }
    if (rememberDismiss && _latestUpdateInfo && _latestUpdateInfo.latest_version) {
      try {
        sessionStorage.setItem("tATranslator.dismissedUpdate", _latestUpdateInfo.latest_version);
      } catch {}
    }
    $("updateModal").hidden = true;
  }

  async function checkForUpdates(manual = false) {
    const statusEl = $("updateStatusText");
    const btnCheck = $("btnCheckUpdate");
    const badge = $("btnUpdateBadge");

    if (manual && statusEl) statusEl.textContent = t("update_checking");
    if (btnCheck) btnCheck.disabled = true;

    try {
      const res = await fetch(manual ? "/api/update/check?force=1" : "/api/update/check");
      const info = await res.json();
      if (!info.ok) {
        if (manual && statusEl) statusEl.textContent = info.error || t("update_error");
        return;
      }

      if (info.update_available) {
        _latestUpdateInfo = info;
        const msg = t("update_available", { ver: info.latest_version });
        if (statusEl) statusEl.textContent = msg;
        if (badge) {
          badge.textContent = `⬆️ v${info.latest_version}`;
          badge.hidden = false;
          badge.title = t("update_badge_title");
        }
        let dismissed = "";
        try { dismissed = sessionStorage.getItem("tATranslator.dismissedUpdate") || ""; } catch {}
        if (manual || dismissed !== info.latest_version) {
          openUpdateModal(info);
        }
      } else {
        if (statusEl) statusEl.textContent = t("update_up_to_date", { ver: info.current_version });
        if (badge) badge.hidden = true;
      }
    } catch {
      if (manual && statusEl) statusEl.textContent = t("update_error");
    } finally {
      if (btnCheck) btnCheck.disabled = false;
    }
  }

  async function startUpdateInstall() {
    const btnInstall = $("btnInstallUpdate");
    const btnDismiss = $("btnDismissUpdate");
    const progWrap = $("updateProgressWrap");
    const progText = $("updateProgressText");
    const progPct = $("updateProgressPct");
    const progFill = $("updateProgressFill");

    _consecutivePollErrors = 0;
    _lastPollStatus = "";
    btnInstall.disabled = true;
    btnDismiss.disabled = true;
    progWrap.hidden = false;
    progText.textContent = t("update_starting_download");
    progPct.textContent = "0%";
    progFill.style.width = "0%";

    try {
      const res = await fetch("/api/update/install", { method: "POST" });
      const data = await res.json();
      if (!res.ok || !data.ok) {
        throw new Error(data.error || t("update_start_failed"));
      }
      _updatePollTimer = setInterval(pollUpdateStatus, 400);
      pollUpdateStatus();
    } catch (err) {
      const msg = String((err && err.message) || err || "");
      const isDisconnect = /failed to fetch|networkerror|load failed|network request failed/i.test(msg);
      if (isDisconnect) {
        progText.textContent = t("update_restarting");
        if (!_updatePollTimer) {
          _updatePollTimer = setInterval(pollUpdateStatus, 400);
        }
        return;
      }
      btnInstall.disabled = false;
      btnDismiss.disabled = false;
      progText.textContent = msg || t("update_error");
    }
  }

  async function pollUpdateStatus() {
    const btnInstall = $("btnInstallUpdate");
    const btnDismiss = $("btnDismissUpdate");
    const progText = $("updateProgressText");
    const progPct = $("updateProgressPct");
    const progFill = $("updateProgressFill");

    try {
      const res = await fetch("/api/update/status");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const st = await res.json();
      _consecutivePollErrors = 0;
      _lastPollStatus = String(st.status || "");

      const pct = Math.max(0, Math.min(100, Number(st.progress || 0)));
      progFill.style.width = `${pct}%`;
      progPct.textContent = `${pct}%`;
      progText.textContent = st.message || t("update_installing");

      if (st.status === "restarting") {
        clearInterval(_updatePollTimer);
        _updatePollTimer = null;
      } else if (st.status === "error") {
        clearInterval(_updatePollTimer);
        _updatePollTimer = null;
        btnInstall.disabled = false;
        btnDismiss.disabled = false;
        progText.textContent = st.error || st.message || t("update_error");
      }
    } catch {
      _consecutivePollErrors += 1;
      if (_consecutivePollErrors >= 5) {
        clearInterval(_updatePollTimer);
        _updatePollTimer = null;
        if (_lastPollStatus === "applying" || _lastPollStatus === "restarting") {
          progFill.style.width = "100%";
          progPct.textContent = "100%";
          progText.textContent = t("update_restarting");
        } else {
          btnInstall.disabled = false;
          btnDismiss.disabled = false;
          progText.textContent = t("update_connection_lost");
        }
      }
    }
  }

  document.addEventListener("DOMContentLoaded", async () => {
    bindEvents();
    await refreshState(true);
    setTimeout(() => checkForUpdates(false), 1500);
    setInterval(() => {
      if (!document.hidden) refreshState(false);
    }, 2500);
    setInterval(() => {
      if (!$("btnInstallUpdate").disabled && $("updateModal").hidden) {
        checkForUpdates(false);
      }
    }, 30 * 60 * 1000);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && !$("btnInstallUpdate").disabled && $("updateModal").hidden) {
        checkForUpdates(false);
      }
    });
  });
})();
