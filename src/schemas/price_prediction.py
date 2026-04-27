from pydantic import BaseModel, Field


class PricePredictionRequest(BaseModel):
    """Single-record regression request. Feature names are illustrative."""

    feature_a: float = Field(description="A continuous numeric feature.")
    feature_b: float = Field(description="A continuous numeric feature.")
    feature_c: float = Field(description="A continuous numeric feature.")
    feature_d: float = Field(description="A continuous numeric feature.")
    flag: bool = Field(description="A binary feature, encoded as 0/1.")


class PricePredictionResponse(BaseModel):
    prediction: float
