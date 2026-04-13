"""i18n module — gettext wrapper.

Usage::

    from resultadosonpe.i18n import _, set_locale

    set_locale("es")
    print(_("Refresh"))  # -> "Actualizar"
"""

from __future__ import annotations

import gettext
import locale
import os
from pathlib import Path

_LOCALE_DIR = Path(__file__).parent / "locales"
_DOMAIN = "resultadosonpe"

_current: gettext.GNUTranslations | gettext.NullTranslations = (
    gettext.NullTranslations()
)


def _(message: str) -> str:
    return _current.gettext(message)


def ngettext(singular: str, plural: str, n: int) -> str:
    return _current.ngettext(singular, plural, n)


def set_locale(lang: str | None = None) -> None:
    global _current

    if lang is None:
        lang = _detect_language()

    if lang.startswith("en"):
        _current = gettext.NullTranslations()
        return

    try:
        _current = gettext.translation(
            _DOMAIN,
            localedir=str(_LOCALE_DIR),
            languages=[lang],
        )
    except FileNotFoundError:
        _current = gettext.NullTranslations()


def get_available_locales() -> list[str]:
    locales = ["en"]
    if _LOCALE_DIR.is_dir():
        for entry in _LOCALE_DIR.iterdir():
            mo = entry / "LC_MESSAGES" / f"{_DOMAIN}.mo"
            if mo.exists():
                locales.append(entry.name)
    return sorted(locales)


def _detect_language() -> str:
    for var in ("LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES"):
        value = os.environ.get(var, "")
        if value:
            return value.split(".")[0].split("_")[0]
    try:
        system_locale = locale.getlocale()[0] or "en"
        return system_locale.split("_")[0]
    except ValueError, AttributeError:
        return "en"
