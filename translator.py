"""Google Translate client for tA-Translator (no API key required)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Tuple

# Full Google Translate language list (ISO 639-1 / BCP-47 codes)
LANGUAGES: dict[str, str] = {
    "de": "Deutsch",
    "en": "Englisch",
    "af": "Afrikaans",
    "sq": "Albanisch",
    "am": "Amharisch",
    "ar": "Arabisch",
    "hy": "Armenisch",
    "as": "Assamesisch",
    "ay": "Aymara",
    "az": "Aserbaidschanisch",
    "bm": "Bambara",
    "eu": "Baskisch",
    "be": "Belarussisch",
    "bn": "Bengalisch",
    "bho": "Bhojpuri",
    "my": "Birmanisch",
    "bs": "Bosnisch",
    "bg": "Bulgarisch",
    "ceb": "Cebuano",
    "ny": "Chichewa",
    "zh-CN": "Chinesisch (vereinfacht)",
    "zh-TW": "Chinesisch (traditionell)",
    "da": "Dänisch",
    "dv": "Dhivehi",
    "doi": "Dogri",
    "eo": "Esperanto",
    "et": "Estnisch",
    "ee": "Ewe",
    "tl": "Filipino (Tagalog)",
    "fi": "Finnisch",
    "fr": "Französisch",
    "fy": "Friesisch",
    "gl": "Galicisch",
    "ka": "Georgisch",
    "el": "Griechisch",
    "gn": "Guaraní",
    "gu": "Gujarati",
    "ht": "Haitianisch",
    "ha": "Hausa",
    "haw": "Hawaiisch",
    "iw": "Hebräisch",
    "hi": "Hindi",
    "hmn": "Hmong",
    "ig": "Igbo",
    "ilo": "Ilokano",
    "id": "Indonesisch",
    "ga": "Irisch",
    "is": "Isländisch",
    "it": "Italienisch",
    "ja": "Japanisch",
    "jw": "Javanisch",
    "yi": "Jiddisch",
    "kn": "Kannada",
    "kk": "Kasachisch",
    "ca": "Katalanisch",
    "km": "Khmer",
    "rw": "Kinyarwanda",
    "ky": "Kirgisisch",
    "gom": "Konkani",
    "ko": "Koreanisch",
    "co": "Korsisch",
    "kri": "Krio",
    "hr": "Kroatisch",
    "ku": "Kurdisch (Kurmandschi)",
    "ckb": "Kurdisch (Sorani)",
    "lo": "Laotisch",
    "la": "Latein",
    "lv": "Lettisch",
    "ln": "Lingala",
    "lt": "Litauisch",
    "lg": "Luganda",
    "lb": "Luxemburgisch",
    "mai": "Maithili",
    "mg": "Malagasy",
    "ms": "Malaiisch",
    "ml": "Malayalam",
    "mt": "Maltesisch",
    "mi": "Maori",
    "mr": "Marathi",
    "mk": "Mazedonisch",
    "mni-Mtei": "Meitei (Manipuri)",
    "lus": "Mizo",
    "mn": "Mongolisch",
    "ne": "Nepalesisch",
    "nl": "Niederländisch",
    "no": "Norwegisch",
    "or": "Odia (Oriya)",
    "om": "Oromo",
    "ps": "Paschtu",
    "fa": "Persisch",
    "pl": "Polnisch",
    "pt": "Portugiesisch",
    "pa": "Punjabi",
    "qu": "Quechua",
    "ro": "Rumänisch",
    "ru": "Russisch",
    "sm": "Samoanisch",
    "sa": "Sanskrit",
    "gd": "Schottisch-Gälisch",
    "sv": "Schwedisch",
    "sr": "Serbisch",
    "st": "Sesotho",
    "sn": "Shona",
    "sd": "Sindhi",
    "si": "Singhalesisch",
    "sk": "Slowakisch",
    "sl": "Slowenisch",
    "so": "Somali",
    "es": "Spanisch",
    "su": "Sundanesisch",
    "sw": "Suaheli",
    "tg": "Tadschikisch",
    "ta": "Tamil",
    "tt": "Tatarisch",
    "te": "Telugu",
    "th": "Thailändisch",
    "ti": "Tigrinya",
    "cs": "Tschechisch",
    "ts": "Tsonga",
    "tr": "Türkisch",
    "tk": "Turkmenisch",
    "ak": "Twi",
    "ug": "Uigurisch",
    "uk": "Ukrainisch",
    "hu": "Ungarisch",
    "ur": "Urdu",
    "uz": "Usbekisch",
    "vi": "Vietnamesisch",
    "cy": "Walisisch",
    "xh": "Xhosa",
    "yo": "Yoruba",
    "zu": "Zulu",
}

_TRANSLATE_ENDPOINTS = (
    ("https://translate.googleapis.com/translate_a/single", "dict-chrome-ex"),
    ("https://clients5.google.com/translate_a/single", "dict-chrome-ex"),
    ("https://translate.googleapis.com/translate_a/single", "gtx"),
)
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def _split_chunks(text: str, max_len: int = 1800) -> list[str]:
    """Split long text into chunks while preserving line breaks where possible."""
    if len(text) <= max_len:
        return [text]

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for line in text.splitlines(keepends=True):
        if len(line) > max_len:
            if current:
                chunks.append("".join(current))
                current = []
                current_len = 0
            for i in range(0, len(line), max_len):
                chunks.append(line[i : i + max_len])
        elif current_len + len(line) > max_len:
            chunks.append("".join(current))
            current = [line]
            current_len = len(line)
        else:
            current.append(line)
            current_len += len(line)

    if current:
        chunks.append("".join(current))
    return chunks


def _request_google_translate(text: str, source_lang: str, target_lang: str, timeout: float = 8.0) -> Tuple[str, str]:
    """Execute a Google Translate request with automatic endpoint fallback."""
    last_exc: Exception | None = None
    raw = ""

    for base_url, client_id in _TRANSLATE_ENDPOINTS:
        params = urllib.parse.urlencode(
            {
                "client": client_id,
                "sl": source_lang,
                "tl": target_lang,
                "dt": "t",
                "q": text,
            }
        )
        url = f"{base_url}?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            last_exc = exc
            continue
    else:
        assert last_exc is not None
        raise last_exc

    data = json.loads(raw)
    translated_parts: list[str] = []
    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
        for seg in data[0]:
            if isinstance(seg, list) and len(seg) > 0 and seg[0]:
                translated_parts.append(str(seg[0]))

    detected_lang = source_lang
    if isinstance(data, list) and len(data) > 2 and isinstance(data[2], str) and data[2]:
        detected_lang = data[2]

    return "".join(translated_parts), detected_lang


def translate_text(
    text: str,
    source_lang: str = "auto",
    target_lang: str = "en",
    timeout: float = 8.0,
) -> Tuple[str, str]:
    """Translate text via Google Translate.

    Returns:
        Tuple of (translated_text, detected_source_language).
    """
    if not text or not text.strip():
        return text, source_lang

    chunks = _split_chunks(text)
    results: list[str] = []
    detected = source_lang

    for idx, chunk in enumerate(chunks):
        translated, det = _request_google_translate(chunk, source_lang, target_lang, timeout=timeout)
        results.append(translated)
        if idx == 0 and det:
            detected = det

    return "".join(results), detected


def _normalize_lang(lang: str) -> str:
    """Normalize language code for comparison (e.g. 'de-DE' -> 'de')."""
    if not lang:
        return ""
    lower = lang.strip().lower()
    if lower.startswith("zh"):
        return "zh-cn"
    return lower.split("-")[0]


def smart_translate(
    text: str,
    native_lang: str = "de",
    target_lang: str = "en",
    timeout: float = 8.0,
) -> dict:
    """Smart translation for the single-hotkey workflow.

    - If the selected text is detected as `native_lang` (default: 'de'),
      translate to `target_lang` (default: 'en') with mode='replace'.
    - Otherwise (e.g. English or any foreign language),
      translate to `native_lang` (default: 'de') with mode='popup'.
    """
    if not text or not text.strip():
        raise ValueError("Kein Text zum Übersetzen vorhanden.")

    # First pass: translate to native_lang with auto-detection to learn source language
    translated_to_native, detected = translate_text(text, source_lang="auto", target_lang=native_lang, timeout=timeout)

    det_norm = _normalize_lang(detected)
    nat_norm = _normalize_lang(native_lang)
    tgt_norm = _normalize_lang(target_lang)

    if det_norm == nat_norm and nat_norm != tgt_norm:
        # Text is in user's native language -> translate to target language and replace in-place
        translated_to_target, _ = translate_text(
            text, source_lang=native_lang, target_lang=target_lang, timeout=timeout
        )
        return {
            "source_text": text,
            "translated_text": translated_to_target,
            "source_lang": detected or native_lang,
            "target_lang": target_lang,
            "mode": "replace",
        }

    return {
        "source_text": text,
        "translated_text": translated_to_native,
        "source_lang": detected or "auto",
        "target_lang": native_lang,
        "mode": "popup",
    }
