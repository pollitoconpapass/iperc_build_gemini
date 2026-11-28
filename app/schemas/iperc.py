from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.statistics import StatisticsResult

Probability = Literal["Baja", "Media", "Alta"]
Severity = Literal["Ligeramente dañino", "Dañino", "Extremadamente dañino"]
RiskLevel = Literal["Trivial", "Tolerable", "Moderado", "Importante", "Intolerable"]
HierarchyLevel = Literal["Eliminación", "Sustitución", "Ingeniería", "Administrativo", "EPP"]

DISCLAIMER = (
    "Propuesta preliminar generada con IA. Requiere evaluación, validación y aprobación "
    "por el responsable competente de Seguridad y Salud en el Trabajo."
)


class RiskAssessment(BaseModel):
    probability: Probability | None = None
    severity: Severity | None = None
    level: RiskLevel | None = None
    justification: str | None = None


class Control(BaseModel):
    hierarchy_level: HierarchyLevel
    description: str


class LegalReference(BaseModel):
    document: str
    article: str
    content: str
    page: int | None = None
    source: str
    chunk_id: str


class IpercHazard(BaseModel):
    id: str
    activity: str
    task: str
    hazard: str
    category: str
    risk: str
    consequences: list[str] = Field(default_factory=list)
    visual_evidence: str
    confidence: float = Field(ge=0, le=1)
    initial_risk: RiskAssessment = Field(default_factory=RiskAssessment)
    controls: list[Control] = Field(default_factory=list)
    residual_risk: RiskAssessment = Field(default_factory=RiskAssessment)
    legal_references: list[LegalReference] = Field(default_factory=list)
    mtpe_statistics: StatisticsResult | None = None
    # Contexto de la actividad/región cuando no hay estadística equivalente al peligro.
    mtpe_context: StatisticsResult | None = None
    requires_review: bool = True
    observations: list[str] = Field(default_factory=list)


class IpercDraftHazard(BaseModel):
    """Lo que devuelve Gemini: sin estadísticas ni referencias (las añade el backend)."""

    id: str
    activity: str
    task: str
    hazard: str
    category: str
    risk: str
    consequences: list[str] = Field(default_factory=list)
    initial_risk: RiskAssessment = Field(default_factory=RiskAssessment)
    controls: list[Control] = Field(default_factory=list)
    residual_risk: RiskAssessment = Field(default_factory=RiskAssessment)

    @property
    def has_non_epp_control(self) -> bool:
        return any(c.hierarchy_level != "EPP" for c in self.controls)


class IpercDraft(BaseModel):
    hazards: list[IpercDraftHazard] = Field(default_factory=list)


class Project(BaseModel):
    name: str = "IPERC al Toque"
    activity: str
    region: str
    generated_at: str


class IpercMatrix(BaseModel):
    project: Project
    hazards: list[IpercHazard] = Field(default_factory=list)
    disclaimer: str = DISCLAIMER

    @property
    def needs_review(self) -> bool:
        return any(h.requires_review for h in self.hazards)
