from __future__ import annotations

from datetime import datetime

from .models import Participante


def top_n(participantes: list[Participante], n: int = 10) -> list[Participante]:
    return sorted(
        participantes,
        key=lambda participante: participante.total_votos_validos,
        reverse=True,
    )[:n]


def truncate_name(name: str, max_len: int = 25) -> str:
    if len(name) > max_len:
        return name[: max_len - 1] + "…"
    return name


def extract_display_name(participante: Participante) -> str:
    if not participante.nombre_candidato:
        return truncate_name(participante.nombre_agrupacion_politica)

    words = participante.nombre_candidato.split()
    if len(words) <= 2:
        return words[-1]
    return " ".join(words[-2:])


def format_percentage(value: float) -> str:
    return f"{value:.2f}%"


def format_timestamp(dt: datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M")


def prepare_chart_data(
    participantes: list[Participante],
    n: int = 10,
) -> tuple[list[str], list[int]]:
    top_participantes = top_n(participantes, n=n)
    labels = [extract_display_name(participante) for participante in top_participantes]
    values = [participante.total_votos_validos for participante in top_participantes]
    return labels, values
