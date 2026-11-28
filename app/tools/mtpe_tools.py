"""Puerta única a las consultas del MTPE.

Los esquemas se mantienen por trazabilidad y para poder exponerlos como tools en el futuro;
el flujo actual las invoca directamente desde el backend (ver AGENTS.md §20.2).
"""
from pydantic import BaseModel, Field

from app.services import mtpe_service


class _StatisticsArgs(BaseModel):
    activity: str | None = None
    region: str | None = None
    accident_type: str | None = None
    start_year: int | None = Field(default=None, ge=2012, le=2100)
    end_year: int | None = Field(default=None, ge=2012, le=2100)


class _ActivityArgs(BaseModel):
    activity: str
    region: str | None = None


class _HazardArgs(BaseModel):
    category: str
    activity: str | None = None
    region: str | None = None


TOOL_SCHEMAS = {
    "get_accident_statistics": {
        "description": "Conteo de notificaciones de accidentes mortales según filtros.",
        "parameters": _StatisticsArgs.model_json_schema(),
    },
    "get_activity_statistics": {
        "description": "Estadística general de una actividad económica.",
        "parameters": _ActivityArgs.model_json_schema(),
    },
    "get_accident_type_distribution": {
        "description": "Distribución de notificaciones por forma de accidente.",
        "parameters": _StatisticsArgs.model_json_schema(),
    },
    "get_hazard_context": {
        "description": "Notificaciones equivalentes a una categoría de peligro visual.",
        "parameters": _HazardArgs.model_json_schema(),
    },
    "get_available_categories": {
        "description": "Categorías, regiones y años disponibles en el dataset.",
        "parameters": {"type": "object", "properties": {}},
    },
}


def execute_tool(name: str, arguments: dict) -> dict:
    if name == "get_accident_statistics":
        return mtpe_service.get_accident_statistics(**_StatisticsArgs(**arguments).model_dump()).model_dump()
    if name == "get_activity_statistics":
        return mtpe_service.get_activity_statistics(**_ActivityArgs(**arguments).model_dump()).model_dump()
    if name == "get_accident_type_distribution":
        args = _StatisticsArgs(**arguments)
        return mtpe_service.get_accident_type_distribution(activity=args.activity, region=args.region).model_dump()
    if name == "get_hazard_context":
        return mtpe_service.get_hazard_context(**_HazardArgs(**arguments).model_dump()).model_dump()
    if name == "get_available_categories":
        return mtpe_service.available_categories()
    raise ValueError(f"Herramienta no permitida: {name}")
