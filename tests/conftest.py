import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

from app.schemas.hazard import Hazard, HazardReport
from app.schemas.iperc import (
    Control,
    IpercHazard,
    IpercMatrix,
    LegalReference,
    Project,
    RiskAssessment,
)
from app.schemas.statistics import StatisticsResult


@pytest.fixture
def report() -> HazardReport:
    return HazardReport(
        scene_summary="Taller con cables en el piso.",
        detected_hazards=[
            Hazard(
                id="hazard_001", name="Cable eléctrico expuesto", description="Cable deteriorado en el suelo.",
                hazard_category="Electrical", visual_evidence="Cable junto a zona de circulación.",
                location_in_scene="Sector izquierdo", timestamp_seconds=8.5, confidence=0.91,
                potential_consequences=["Descarga eléctrica"],
            ),
            Hazard(
                id="hazard_002", name="Objetos en zona de tránsito", description="Cajas apiladas.",
                hazard_category="Order and cleanliness", visual_evidence="Cajas junto a la puerta.",
                confidence=0.42, potential_consequences=["Caída al mismo nivel"],
            ),
        ],
        limitations=["Evidencia parcial"],
    )


@pytest.fixture
def statistics() -> StatisticsResult:
    return StatisticsResult(
        available=True, records=24, filters={"activity": "Construcción"},
        period="2012–2024", activity="Construcción", region="Lima",
        breakdown={"CONTACTO CON ELECTRICIDAD": 24},
        source="MTPE – SAT", limitations="Solo accidentes mortales.",
    )


@pytest.fixture
def matrix() -> IpercMatrix:
    return IpercMatrix(
        project=Project(activity="Construcción", region="Lima", generated_at="2026-11-28T10:00:00+00:00"),
        hazards=[
            IpercHazard(
                id="hazard_001", activity="Trabajos eléctricos", task="Manipulación de instalaciones",
                hazard="Cable eléctrico expuesto", category="Electrical", risk="Contacto eléctrico",
                consequences=["Electrocución"], visual_evidence="Cable en zona de paso", confidence=0.91,
                initial_risk=RiskAssessment(probability="Alta", severity="Extremadamente dañino", level="Intolerable"),
                controls=[Control(hierarchy_level="Ingeniería", description="Canalizar el cableado.")],
                residual_risk=RiskAssessment(probability="Media", severity="Extremadamente dañino", level="Importante"),
                legal_references=[LegalReference(
                    document="Ley N.° 29783", article="Artículo 57", content="Evaluación de riesgos…",
                    page=18, source="https://gob.pe", chunk_id="ley-29783-0066",
                )],
                mtpe_statistics=StatisticsResult(
                    available=True, records=24, period="2012–2024", activity="Construcción", region="Lima",
                    breakdown={"CONTACTO CON ELECTRICIDAD": 24},
                    source="MTPE – SAT", limitations="Solo accidentes mortales.",
                ),
                observations=["Riesgo inicial pendiente de validación: falta justificar probabilidad o severidad."],
            )
        ],
    )
