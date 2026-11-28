"""Exportación de la propuesta a Excel (3 hojas)."""
import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.schemas.iperc import IpercMatrix

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
LEVEL_FILLS = {
    "Trivial": "C6EFCE",
    "Tolerable": "E2EFDA",
    "Moderado": "FFEB9C",
    "Importante": "FCE4D6",
    "Intolerable": "FFC7CE",
    None: "F2F2F2",
}


def _sheet(workbook: Workbook, title: str, headers: list[str], rows: list[list], title_text: str,
           widths: list[int]) -> None:
    sheet = workbook.create_sheet(title)
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    sheet.cell(1, 1, title_text).font = Font(bold=True, size=12)
    for column, header in enumerate(headers, start=1):
        cell = sheet.cell(2, column, header)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        sheet.column_dimensions[get_column_letter(column)].width = widths[column - 1]
    for row_index, row in enumerate(rows, start=3):
        for column, value in enumerate(row, start=1):
            cell = sheet.cell(row_index, column, value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
    sheet.freeze_panes = "A3"
    if rows:
        sheet.auto_filter.ref = f"A2:{get_column_letter(len(headers))}{len(rows) + 2}"
    return sheet


def build_workbook(matrix: IpercMatrix) -> bytes:
    workbook = Workbook()
    workbook.remove(workbook.active)

    matrix_headers = [
        "Actividad", "Tarea", "Peligro", "Categoría", "Riesgo", "Consecuencias", "Probabilidad",
        "Severidad", "Nivel de riesgo inicial", "Medidas de control", "Nivel de riesgo residual",
        "Referencias normativas", "Evidencia visual", "Observaciones",
    ]
    rows = []
    for hazard in matrix.hazards:
        rows.append([
            hazard.activity,
            hazard.task,
            hazard.hazard,
            hazard.category,
            hazard.risk,
            "; ".join(hazard.consequences),
            hazard.initial_risk.probability or "Pendiente",
            hazard.initial_risk.severity or "Pendiente",
            hazard.initial_risk.level or "Pendiente",
            "\n".join(f"{c.hierarchy_level}: {c.description}" for c in hazard.controls) or "Pendiente",
            hazard.residual_risk.level or "Pendiente",
            "\n".join(f"{r.document} – {r.article}" for r in hazard.legal_references) or "Sin respaldo recuperado",
            hazard.visual_evidence,
            " ".join(hazard.observations) or "—",
        ])
    sheet = _sheet(
        workbook, "Matriz IPERC", matrix_headers, rows,
        f"IPERC al Toque · {matrix.project.activity} · {matrix.project.region} · {matrix.project.generated_at}",
        [22, 22, 28, 18, 26, 32, 14, 20, 20, 55, 20, 40, 40, 45],
    )
    for index, hazard in enumerate(matrix.hazards, start=3):
        level = hazard.initial_risk.level
        cell = sheet.cell(index, 9)
        cell.fill = PatternFill("solid", fgColor=LEVEL_FILLS.get(level, "F2F2F2"))
        residual = sheet.cell(index, 11)
        residual.fill = PatternFill("solid", fgColor=LEVEL_FILLS.get(hazard.residual_risk.level, "F2F2F2"))
    note_row = len(rows) + 4
    sheet.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=len(matrix_headers))
    note = sheet.cell(note_row, 1, matrix.disclaimer)
    note.font = Font(color="C00000", bold=True)
    note.alignment = Alignment(wrap_text=True)

    stats_rows = []
    for hazard in matrix.hazards:
        stats = hazard.mtpe_statistics
        if stats is None:
            continue
        stats_rows.append([
            "; ".join(stats.breakdown) or "Sin equivalente",
            stats.activity or matrix.project.activity,
            stats.region or matrix.project.region,
            stats.records,
            stats.period or "—",
            "; ".join(f"{k}={v}" for k, v in stats.filters.items()) or "—",
            stats.source,
            (stats.note or stats.limitations) + (
                f" Referencia general de la actividad: {hazard.mtpe_context.records} notificaciones "
                f"({hazard.mtpe_context.period})."
                if hazard.mtpe_context else ""
            ),
        ])
    _sheet(
        workbook, "Estadísticas MTPE", [
            "Tipo de accidente", "Actividad económica", "Región", "Cantidad de registros", "Periodo",
            "Filtros aplicados", "Fuente", "Nota / limitaciones",
        ], stats_rows, "Notificaciones de accidentes mortales relacionadas (MTPE – SAT)",
        [45, 30, 18, 20, 14, 45, 45, 50],
    )

    seen, legal_rows = set(), []
    for hazard in matrix.hazards:
        for ref in hazard.legal_references:
            if ref.chunk_id in seen:
                continue
            seen.add(ref.chunk_id)
            legal_rows.append([ref.document, ref.article, ref.content, ref.source, ref.page])
    _sheet(
        workbook, "Referencias legales", ["Documento", "Artículo", "Descripción", "Fuente", "Página"],
        legal_rows, "Fragmentos normativos recuperados (verificar vigencia y aplicabilidad)",
        [40, 14, 90, 45, 10],
    )

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
