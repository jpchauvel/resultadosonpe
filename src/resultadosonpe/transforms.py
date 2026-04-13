from __future__ import annotations

from datetime import datetime

from .models import Candidate


def top_n(candidates: list[Candidate], n: int = 10) -> list[Candidate]:
    return sorted(
        candidates,
        key=lambda c: c.total_valid_votes,
        reverse=True,
    )[:n]


def truncate_name(name: str, max_len: int = 25) -> str:
    if len(name) > max_len:
        return name[: max_len - 1] + "\u2026"
    return name


def extract_display_name(candidate: Candidate) -> str:
    if not candidate.candidate_name:
        return truncate_name(candidate.party_name)

    words = candidate.candidate_name.split()
    if len(words) <= 2:
        return words[-1]
    return " ".join(words[-2:])


def format_percentage(value: float) -> str:
    return f"{value:.2f}%"


def format_timestamp(dt: datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M")


def prepare_chart_data(
    candidates: list[Candidate],
    n: int = 10,
) -> tuple[list[str], list[int], list[float]]:
    top_candidates = top_n(candidates, n=n)
    labels = [extract_display_name(c) for c in top_candidates]
    values = [c.total_valid_votes for c in top_candidates]
    pcts = [c.valid_votes_pct for c in top_candidates]
    return labels, values, pcts
