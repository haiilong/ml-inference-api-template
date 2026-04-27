from pydantic import BaseModel, RootModel


class CategoryClassificationItem(BaseModel):
    """One record in a batch classification request."""

    item_id: int
    feature_1: float
    feature_2: float
    feature_3: float
    feature_4: float


class CategoryClassificationRequest(RootModel[list[CategoryClassificationItem]]):
    pass


class CategoryClassificationResponseItem(BaseModel):
    item_id: int
    predicted_category: int
    confidence: float


class CategoryClassificationResponse(
    RootModel[list[CategoryClassificationResponseItem]]
):
    pass
