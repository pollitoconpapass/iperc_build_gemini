from typing import Literal

from pydantic import BaseModel, Field

HazardCategory = Literal[
    "Electrical",
    "Fall",
    "Struck-by",
    "Caught-in/between",
    "Chemical",
    "Fire/Explosion",
    "Ergonomic",
    "Order and cleanliness",
    "Machinery",
    "Other",
]

CATEGORY_LABELS: dict[str, str] = {
    "Electrical": "Eléctrico",
    "Fall": "Caída / trabajo en altura",
    "Struck-by": "Golpe por objeto",
    "Caught-in/between": "Atrapamiento",
    "Chemical": "Químico",
    "Fire/Explosion": "Incendio / explosión",
    "Ergonomic": "Ergonómico",
    "Order and cleanliness": "Orden y limpieza",
    "Machinery": "Maquinaria",
    "Other": "Otro",
}


class Hazard(BaseModel):
    id: str = ""
    name: str
    description: str
    hazard_category: HazardCategory
    visual_evidence: str
    location_in_scene: str = ""
    timestamp_seconds: float | None = None
    confidence: float = Field(ge=0, le=1)
    potential_consequences: list[str] = Field(default_factory=list)
    requires_human_verification: bool = True
    # Ubicación en la imagen: [ymin, xmin, ymax, xmax] normalizado 0–1000 (formato nativo de Gemini).
    box_2d: list[int] | None = None
    # Foto donde se ve el peligro (0 = primera). En video se usa el fotograma de `timestamp_seconds`.
    image_index: int | None = None


class HazardReport(BaseModel):
    scene_summary: str
    detected_hazards: list[Hazard] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
