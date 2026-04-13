from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ElectoralProcess:
    id: int
    name: str
    acronym: str
    process_date: datetime
    main_election_id: int
    electoral_process_type: str
    active_on_process_date: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ElectoralProcess:
        return cls(
            id=data["id"],
            name=data["nombre"],
            acronym=data["acronimo"],
            process_date=datetime.fromtimestamp(data["fechaProceso"] / 1000),
            main_election_id=data["idEleccionPrincipal"],
            electoral_process_type=data["tipoProcesoElectoral"],
            active_on_process_date=data["activoFechaProceso"],
        )


@dataclass
class Election:
    id: int
    name: str
    parent: int | None
    has_children: bool
    icon: str
    order: int
    election_id: int
    url: str
    is_main: bool
    description: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Election:
        return cls(
            id=data["id"],
            name=data["nombre"],
            parent=data.get("padre"),
            has_children=data["hijos"],
            icon=data["icono"],
            order=data["orden"],
            election_id=data["idEleccion"],
            url=data["url"],
            is_main=data["esPrincipal"],
            description=data["descripcion"],
        )


@dataclass
class Totals:
    tallied_records_pct: float
    tallied_count: int
    total_records: int
    voter_turnout: float
    last_updated: datetime
    total_votes_cast: int
    total_valid_votes: int

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Totals:
        return cls(
            tallied_records_pct=data["actasContabilizadas"],
            tallied_count=data["contabilizadas"],
            total_records=data["totalActas"],
            voter_turnout=data["participacionCiudadana"],
            last_updated=datetime.fromtimestamp(
                data["fechaActualizacion"] / 1000
            ),
            total_votes_cast=data["totalVotosEmitidos"],
            total_valid_votes=data["totalVotosValidos"],
        )


@dataclass
class Candidate:
    party_name: str
    party_code: int
    total_valid_votes: int
    valid_votes_pct: float
    votes_cast_pct: float
    candidate_name: str | None = None
    candidate_dni: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Candidate:
        return cls(
            party_name=data["nombreAgrupacionPolitica"],
            party_code=data["codigoAgrupacionPolitica"],
            total_valid_votes=data["totalVotosValidos"],
            valid_votes_pct=data["porcentajeVotosValidos"],
            votes_cast_pct=data["porcentajeVotosEmitidos"],
            candidate_name=data.get("nombreCandidato"),
            candidate_dni=data.get("dniCandidato"),
        )


@dataclass
class ElectionResult:
    election_id: int
    totals: Totals | None
    candidates: list[Candidate] = field(default_factory=list)
