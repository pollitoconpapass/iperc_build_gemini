"""Capa única de acceso al CSV del MTPE.

shortcut: normalización con tablas fijas (la fuente no tiene catálogo oficial);
si el MTPE publica un diccionario de categorías, reemplazar `*_NAMES` por ese catálogo.
"""
import re
import unicodedata
from functools import lru_cache

import pandas as pd

from app.config import settings
from app.schemas.statistics import StatisticsResult

SOURCE = "MTPE – SAT, Notificaciones de Accidentes de Trabajo Mortales (2012–2024), corte 2024-07-18."
LIMITATIONS = (
    "Solo accidentes mortales. El conteo corresponde a notificaciones, no a trabajadores fallecidos "
    "ni al total de accidentes. Sin fecha exacta del evento, edad ni gravedad."
)

ACTIVITY_NAMES = {
    "EXPLOTACION DE MINAS Y CANTERAS": "Explotación de minas y canteras",
    "INDUSTRIAS MANUFACTURERAS": "Industrias manufactureras",
    "CONSTRUCCION": "Construcción",
    "ACTIVIDADES INMOBILIARIAS EMPRESARIALES Y DE ALQUILER": "Actividades inmobiliarias, empresariales y de alquiler",
    "ACT INMOBILIARIAS EMP Y ALQ": "Actividades inmobiliarias, empresariales y de alquiler",
    "TRANSPORTE ALMACENAMIENTO Y COMUNICACIONES": "Transporte, almacenamiento y comunicaciones",
    "TRANSPORTES ALMACENAM Y COMUN": "Transporte, almacenamiento y comunicaciones",
    "COMERCIO AL POR MAYOR Y AL POR MENOR REP VEHIC AUTOM": "Comercio al por mayor y al por menor",
    "COMERCIO AL POR MAYOR Y AL POR MENOR REPARACION DE VEHICULOS AUTOMOTORES": "Comercio al por mayor y al por menor",
    "SUMINISTRO DE ELECTRICIDAD GAS Y AGUA": "Suministro de electricidad, gas y agua",
    "SUMIN ELECTRICIDAD GAS Y AGUA": "Suministro de electricidad, gas y agua",
    "ADMINISTRACION PUBLICA Y DEFENSA": "Administración pública y defensa",
    "ADM PUBLICA PLANES DE SEG SOC": "Administración pública y defensa",
    "AGRICULTURA GANADERIA CAZA Y SILVICULTURA": "Agricultura, ganadería, caza y silvicultura",
    "AGRICULT GANAD CAZA Y SILVIC": "Agricultura, ganadería, caza y silvicultura",
    "OTRAS ACTIV SERV COMUNITARIOS SOCIALES Y PERSONALES": "Otras actividades de servicios comunitarios, sociales y personales",
    "OTRAS ACT SERV COM SOC Y PER": "Otras actividades de servicios comunitarios, sociales y personales",
    "INTERMEDIACION FINANCIERA": "Intermediación financiera",
    "SERVICIOS SOCIALES Y DE SALUD": "Servicios sociales y de salud",
    "PESCA": "Pesca",
    "ENSENANZA": "Enseñanza",
    "HOTELES Y RESTAURANTES": "Hoteles y restaurantes",
    "NO DETERMINADO": "No determinado",
}

REGION_NAMES = {
    "AMAZONAS": "Amazonas", "ANCASH": "Áncash", "APURIMAC": "Apurímac", "AREQUIPA": "Arequipa",
    "AYACUCHO": "Ayacucho", "CAJAMARCA": "Cajamarca", "CALLAO": "Callao", "CUSCO": "Cusco",
    "HUANCAVELICA": "Huancavelica", "HUANUCO": "Huánuco", "ICA": "Ica", "JUNIN": "Junín",
    "LA LIBERTAD": "La Libertad", "LAMBAYEQUE": "Lambayeque", "LIMA": "Lima",
    "LIMA METROPOLITANA": "Lima", "LIMA REGION": "Lima", "LORETO": "Loreto",
    "MADRE DE DIOS": "Madre de Dios", "MOQUEGUA": "Moquegua", "PASCO": "Pasco", "PIURA": "Piura",
    "PUNO": "Puno", "SAN MARTIN": "San Martín", "TACNA": "Tacna", "TUMBES": "Tumbes",
    "UCAYALI": "Ucayali",
}

SEX_NAMES = {"HOMBRE": "Hombre", "MASCULINO": "Hombre", "MUJER": "Mujer", "FEMENINO": "Mujer"}

OCCUPATION_NAMES = {
    "OBRERO": "Obrero", "EMPLEADO": "Empleado", "OPERARIO": "Operario", "OTROS": "Otros",
    "PEON": "Peón", "OFICIAL": "Oficial", "TECNICO": "Técnico", "CAPATAZ": "Capataz",
    "FUNCIONARIO": "Funcionario", "TRABAJADOR INDEPENDIENTE": "Trabajador independiente",
    "JEFE DE PLANTA": "Jefe de planta", "AGRICULTOR": "Agricultor",
}

# Patrones sobre V_DESFORMA / V_DESAGENTE ya normalizados (sin tildes, mayúsculas).
HAZARD_ACCIDENT_PATTERNS = {
    "Electrical": ["ELECTRICIDAD", "CORRIENTE ELECTRICA"],
    "Fall": ["ALTURA", "CAIDA DE PERSONAS", "CAIDAS DE PERSONAS", "CAIDA DE OBJETOS", "CAIDAS DE OBJETOS"],
    "Struck-by": ["GOLPES POR OBJETOS", "CHOQUE CONTRA OBJETO", "PISADAS SOBRE"],
    "Caught-in/between": ["APRISIONAMIENTO", "ATRAPAMIENTO", "ATRAPADA POR UN OBJETO"],
    "Chemical": ["SUSTANCIAS NOCIVAS", "PRODUCTOS QUIMICOS", "RADIACIONES"],
    "Fire/Explosion": ["EXPLOSION", "INCENDIO", "FUEGO", "CALOR", "MATERIAS CALIENTES"],
    "Ergonomic": ["ESFUERZOS"],
}
HAZARD_AGENT_PATTERNS = {
    "Electrical": ["ELECTRICIDAD"],
    "Machinery": ["MAQUINAS Y EQUIPOS"],
}


def fold(text: str) -> str:
    raw = unicodedata.normalize("NFKD", str(text))
    raw = "".join(ch for ch in raw if not unicodedata.combining(ch))
    return re.sub(r"[^A-Z0-9]+", " ", raw.upper()).strip()


@lru_cache(maxsize=1)
def load_dataset() -> pd.DataFrame:
    path = settings.mtpe_dataset_path
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el dataset del MTPE en {path}")
    raw = pd.read_csv(path, sep="|", encoding="latin-1", skiprows=2, dtype=str, keep_default_na=False)
    raw.columns = [c.strip() for c in raw.columns]
    return pd.DataFrame(
        {
            "year": pd.to_numeric(raw["ANIOS"], errors="coerce").astype("Int64"),
            "month": raw["MES"].map(lambda v: v.strip().capitalize()),
            "activity": raw["ACTIVIDAD_ECONÓMICA"].map(lambda v: ACTIVITY_NAMES.get(fold(v), v.strip())),
            "region": raw["REGIÓN"].map(lambda v: REGION_NAMES.get(fold(v), v.strip().title())),
            "sex": raw["SEXO"].map(lambda v: SEX_NAMES.get(fold(v), v.strip().title())),
            "occupation": raw["V_DESCATOCU"].map(lambda v: OCCUPATION_NAMES.get(fold(v), "No determinado")),
            "accident_type": raw["V_DESFORMA"].map(fold),
            "agent": raw["V_DESAGENTE"].map(fold),
        }
    )


def available_categories() -> dict:
    df = load_dataset()
    return {
        "activities": sorted(df["activity"].unique().tolist()),
        "regions": sorted(df["region"].unique().tolist()),
        "accident_types": sorted(df["accident_type"].unique().tolist()),
        "agents": sorted(df["agent"].unique().tolist()),
        "occupations": sorted(df["occupation"].unique().tolist()),
        "years": sorted(int(y) for y in df["year"].dropna().unique()),
        "source": SOURCE,
        "limitations": LIMITATIONS,
    }


def _check(value: str | None, options: list[str], field: str) -> str | None:
    if value is None or value == "":
        return None
    if value not in options:
        raise ValueError(f"{field} desconocido: {value!r}. Valores válidos: {', '.join(options)}")
    return value


def _period(df: pd.DataFrame) -> str | None:
    years = df["year"].dropna()
    if years.empty:
        return None
    low, high = int(years.min()), int(years.max())
    return str(low) if low == high else f"{low}–{high}"


def _counts(series: pd.Series, top: int | None = None) -> dict[str, int]:
    counts = series.value_counts()
    if top:
        counts = counts.head(top)
    return {str(k): int(v) for k, v in counts.items()}


def _result(df: pd.DataFrame, filters: dict, activity: str | None = None, region: str | None = None,
            accident_type: str | None = None, **extra) -> StatisticsResult:
    return StatisticsResult(
        available=len(df) > 0,
        records=len(df),
        filters={k: v for k, v in filters.items() if v not in (None, "", [], [])},
        period=_period(df),
        activity=activity,
        region=region,
        accident_type=accident_type,
        source=SOURCE,
        limitations=LIMITATIONS,
        note=None if len(df) else "No existen registros para los filtros solicitados.",
        **extra,
    )


def get_accident_statistics(
    activity: str | None = None,
    region: str | None = None,
    accident_type: str | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
) -> StatisticsResult:
    cats = available_categories()
    activity = _check(activity, cats["activities"], "actividad")
    region = _check(region, cats["regions"], "región")
    accident_type = _check(accident_type, cats["accident_types"], "tipo de accidente")
    df = load_dataset()
    mask = pd.Series(True, index=df.index)
    for column, value in (("activity", activity), ("region", region), ("accident_type", accident_type)):
        if value:
            mask &= df[column] == value
    if start_year:
        mask &= df["year"] >= start_year
    if end_year:
        mask &= df["year"] <= end_year
    return _result(df[mask], {"activity": activity, "region": region, "accident_type": accident_type,
                              "start_year": start_year, "end_year": end_year},
                   activity=activity, region=region, accident_type=accident_type,
                   breakdown=_counts(df[mask]["year"]))


def get_activity_statistics(activity: str, region: str | None = None) -> StatisticsResult:
    cats = available_categories()
    activity = _check(activity, cats["activities"], "actividad")
    if not activity:
        raise ValueError("Se requiere una actividad económica.")
    region = _check(region, cats["regions"], "región")
    df = load_dataset()
    subset = df[df["activity"] == activity]
    if region:
        subset = subset[subset["region"] == region]
    return _result(subset, {"activity": activity, "region": region},
                   activity=activity, region=region,
                   breakdown=_counts(subset["accident_type"], top=10))


def get_accident_type_distribution(activity: str | None = None, region: str | None = None) -> StatisticsResult:
    cats = available_categories()
    activity = _check(activity, cats["activities"], "actividad")
    region = _check(region, cats["regions"], "región")
    df = load_dataset()
    subset = df
    for column, value in (("activity", activity), ("region", region)):
        if value:
            subset = subset[subset[column] == value]
    return _result(subset, {"activity": activity, "region": region},
                   activity=activity, region=region, breakdown=_counts(subset["accident_type"]))


def get_hazard_context(category: str, activity: str | None = None, region: str | None = None) -> StatisticsResult:
    """Estadística del tipo de accidente equivalente al peligro visual. Sin equivalencia -> no disponible."""
    cats = available_categories()
    activity = _check(activity, cats["activities"], "actividad")
    region = _check(region, cats["regions"], "región")
    type_patterns = HAZARD_ACCIDENT_PATTERNS.get(category, [])
    agent_patterns = HAZARD_AGENT_PATTERNS.get(category, [])
    accident_types = [t for t in cats["accident_types"] if any(p in t for p in type_patterns)]
    agents = [a for a in cats["agents"] if any(p in a for p in agent_patterns)]
    if not accident_types and not agents:
        return StatisticsResult(
            available=False, records=0, filters={"activity": activity, "region": region},
            activity=activity, region=region, source=SOURCE, limitations=LIMITATIONS,
            note=f"El dataset no tiene una categoría equivalente al peligro '{category}'.",
        )
    df = load_dataset()
    mask = df["accident_type"].isin(accident_types) | df["agent"].isin(agents)
    if activity:
        mask &= df["activity"] == activity
    if region:
        mask &= df["region"] == region
    subset = df[mask]
    return _result(subset, {"activity": activity, "region": region,
                            "accident_types": accident_types, "agents": agents},
                   activity=activity, region=region,
                   breakdown=_counts(subset["accident_type"]))
