from pydantic import BaseModel, Field


class StatisticsFilter(BaseModel):
    activity: str | None = None
    region: str | None = None
    accident_type: str | None = None
    start_year: int | None = Field(default=None, ge=2012, le=2100)
    end_year: int | None = Field(default=None, ge=2012, le=2100)


class StatisticsResult(BaseModel):
    available: bool
    records: int = 0
    filters: dict = Field(default_factory=dict)
    period: str | None = None
    activity: str | None = None
    region: str | None = None
    accident_type: str | None = None
    breakdown: dict[str, int] = Field(default_factory=dict)
    source: str
    limitations: str
    note: str | None = None
