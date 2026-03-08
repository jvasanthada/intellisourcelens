from pydantic import BaseModel, Field


class IntelliSourceLensConfig(BaseModel):
    default_currency: str = Field(default="USD")
    spend_risk_threshold: float = Field(default=0.40)
    governance_enabled: bool = Field(default=True)
