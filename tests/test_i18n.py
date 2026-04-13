# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportAny=false, reportExplicitAny=false

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path("src").resolve()))

from resultadosonpe.i18n import (
    _,
    get_available_locales,
    set_locale,
)


class TestDefaultLocale:
    def test_default_returns_english(self) -> None:
        set_locale("en")
        assert _("Refresh") == "Refresh"

    def test_identity_for_unknown_string(self) -> None:
        set_locale("en")
        assert _("nonexistent key") == "nonexistent key"


class TestSpanishLocale:
    def test_translates_refresh(self) -> None:
        set_locale("es")
        assert _("Refresh") == "Actualizar"

    def test_translates_connecting(self) -> None:
        set_locale("es")
        assert _("Connecting...") == "Conectando..."

    def test_translates_presidential(self) -> None:
        set_locale("es")
        assert _("Presidential") == "Presidencial"

    def test_translates_senators(self) -> None:
        set_locale("es")
        assert _("Senators") == "Senadores"

    def test_translates_andean_parliament(self) -> None:
        set_locale("es")
        assert _("Andean Parliament") == "Parlamento Andino"

    def test_translates_awaiting_data(self) -> None:
        set_locale("es")
        assert _("Awaiting data...") == "Esperando datos..."

    def test_translates_counting_not_started(self) -> None:
        set_locale("es")
        assert _("Counting not started") == "Conteo no iniciado"

    def test_translates_records(self) -> None:
        set_locale("es")
        assert _("Records:") == "Actas:"

    def test_translates_updated(self) -> None:
        set_locale("es")
        assert _("Updated:") == "Actualizado:"

    def test_translates_stale_data(self) -> None:
        set_locale("es")
        assert _("Stale data") == "Datos desactualizados"

    def test_translates_no_nationwide_data(self) -> None:
        set_locale("es")
        assert _("No nationwide data") == "Sin datos a nivel nacional"

    def test_translates_app_title(self) -> None:
        set_locale("es")
        expected = "Resultados Electorales ONPE 2026"
        assert _("ONPE Election Results 2026") == expected

    def test_translates_connecting_to_onpe(self) -> None:
        set_locale("es")
        assert _("Connecting to ONPE...") == "Conectando a ONPE..."

    def teardown_method(self) -> None:
        set_locale("en")


class TestLocaleSwitching:
    def test_switch_back_to_english(self) -> None:
        set_locale("es")
        assert _("Refresh") == "Actualizar"
        set_locale("en")
        assert _("Refresh") == "Refresh"

    def test_unknown_locale_falls_back_to_english(self) -> None:
        set_locale("xx")
        assert _("Refresh") == "Refresh"


class TestAvailableLocales:
    def test_includes_english(self) -> None:
        locales = get_available_locales()
        assert "en" in locales

    def test_includes_spanish(self) -> None:
        locales = get_available_locales()
        assert "es" in locales
