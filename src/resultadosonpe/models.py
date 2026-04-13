from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping


@dataclass
class ProcesoElectoral:
    id: int
    nombre: str
    acronimo: str
    fecha_proceso: datetime
    id_eleccion_principal: int
    tipo_proceso_electoral: str
    activo_fecha_proceso: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ProcesoElectoral":
        return cls(
            id=data["id"],
            nombre=data["nombre"],
            acronimo=data["acronimo"],
            fecha_proceso=datetime.fromtimestamp(data["fechaProceso"] / 1000),
            id_eleccion_principal=data["idEleccionPrincipal"],
            tipo_proceso_electoral=data["tipoProcesoElectoral"],
            activo_fecha_proceso=data["activoFechaProceso"],
        )


@dataclass
class Eleccion:
    id: int
    nombre: str
    padre: int | None
    hijos: bool
    icono: str
    orden: int
    id_eleccion: int
    url: str
    es_principal: bool
    descripcion: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Eleccion":
        return cls(
            id=data["id"],
            nombre=data["nombre"],
            padre=data.get("padre"),
            hijos=data["hijos"],
            icono=data["icono"],
            orden=data["orden"],
            id_eleccion=data["idEleccion"],
            url=data["url"],
            es_principal=data["esPrincipal"],
            descripcion=data["descripcion"],
        )


@dataclass
class Totales:
    actas_contabilizadas: float
    contabilizadas: int
    total_actas: int
    participacion_ciudadana: float
    fecha_actualizacion: datetime
    total_votos_emitidos: int
    total_votos_validos: int

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Totales":
        return cls(
            actas_contabilizadas=data["actasContabilizadas"],
            contabilizadas=data["contabilizadas"],
            total_actas=data["totalActas"],
            participacion_ciudadana=data["participacionCiudadana"],
            fecha_actualizacion=datetime.fromtimestamp(
                data["fechaActualizacion"] / 1000
            ),
            total_votos_emitidos=data["totalVotosEmitidos"],
            total_votos_validos=data["totalVotosValidos"],
        )


@dataclass
class Participante:
    nombre_agrupacion_politica: str
    codigo_agrupacion_politica: int
    total_votos_validos: int
    porcentaje_votos_validos: float
    porcentaje_votos_emitidos: float
    nombre_candidato: str | None = None
    dni_candidato: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Participante":
        return cls(
            nombre_agrupacion_politica=data["nombreAgrupacionPolitica"],
            codigo_agrupacion_politica=data["codigoAgrupacionPolitica"],
            total_votos_validos=data["totalVotosValidos"],
            porcentaje_votos_validos=data["porcentajeVotosValidos"],
            porcentaje_votos_emitidos=data["porcentajeVotosEmitidos"],
            nombre_candidato=data.get("nombreCandidato"),
            dni_candidato=data.get("dniCandidato"),
        )


@dataclass
class ResultadoEleccion:
    election_id: int
    totales: Totales | None
    participantes: list[Participante] = field(default_factory=list)
