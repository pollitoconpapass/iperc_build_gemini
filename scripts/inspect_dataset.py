"""Genera docs/MTPE_DATASET_ANALYSIS.md a partir del CSV real. No modifica el CSV."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.services import mtpe_service as mtpe  # noqa: E402


def main() -> None:
    raw = pd.read_csv(settings.mtpe_dataset_path, sep="|", encoding="latin-1", skiprows=2,
                      dtype=str, keep_default_na=False)
    raw.columns = [c.strip() for c in raw.columns]
    df = mtpe.load_dataset()
    out: list[str] = [
        "# Análisis del dataset del MTPE",
        "",
        f"Archivo: `{settings.mtpe_dataset_path.relative_to(ROOT)}` (no se modifica).",
        "",
        f"- Filas: **{len(raw)}**",
        f"- Columnas: **{len(raw.columns)}**",
        "- Codificación: ISO-8859-1 · separador `|` · las dos primeras líneas son títulos (se descartan con `skiprows=2`).",
        f"- Fuente: {mtpe.SOURCE}",
        f"- Periodo: {df['year'].min()}–{df['year'].max()}",
        f"- Filas duplicadas exactas: **{int(raw.duplicated().sum())}** (se conservan, ver limitaciones).",
        "",
        "## Columnas originales",
        "",
        "| Columna | Tipo (leído) | Nulos/vacíos | Valores únicos |",
        "|---|---|---|---|",
    ]
    for column in raw.columns:
        blank = int((raw[column].str.strip() == "").sum())
        out.append(f"| {column} | texto | {blank} | {raw[column].nunique()} |")

    out += ["", "## Valores y normalización", ""]
    for column, normalized in (("ACTIVIDAD_ECONÓMICA", "activity"), ("REGIÓN", "region"),
                               ("SEXO", "sex"), ("V_DESCATOCU", "occupation"),
                               ("V_DESFORMA", "accident_type"), ("V_DESAGENTE", "agent")):
        out += [f"### {column}", "", f"Valores originales: {raw[column].nunique()} → normalizados: {df[normalized].nunique()}", "",
                "| Valor normalizado | Notificaciones |", "|---|---|"]
        for value, count in df[normalized].value_counts().items():
            out.append(f"| {value} | {count} |")
        out.append("")

    out += ["## Distribución por año", "", "| Año | Notificaciones |", "|---|---|"]
    for year, count in df["year"].value_counts().sort_index().items():
        out.append(f"| {int(year)} | {count} |")

    top_agents = df["agent"].value_counts().head(10)
    out += ["", "## Principales agentes del accidente", "", "| Agente | Notificaciones |", "|---|---|"]
    out += [f"| {a} | {c} |" for a, c in top_agents.items()]

    out += [
        "",
        "## Qué se puede y qué no se puede afirmar",
        "",
        "**Se puede afirmar**",
        "",
        "- Número de notificaciones de accidentes mortales por actividad, región, forma y agente.",
        "- Comparaciones relativas entre esas categorías dentro del periodo 2012–2024.",
        "",
        "**No se puede afirmar**",
        "",
        "- Total de accidentes (solo hay mortales).",
        "- Número de trabajadores fallecidos: cada fila es una notificación y no hay identificador de evento ni de persona.",
        "- Fecha exacta, hora, edad, antigüedad ni gravedad: no existen esas columnas.",
        "- Probabilidad de que ocurra un accidente en un establecimiento concreto.",
        "",
        "Los duplicados se conservan porque dos notificaciones idénticas pueden corresponder a dos víctimas "
        "del mismo evento; deduplicar sin identificador de evento alteraría los conteos.",
        "",
    ]

    target = ROOT / "docs/MTPE_DATASET_ANALYSIS.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Escrito {target} ({len(out)} líneas)")


if __name__ == "__main__":
    main()
