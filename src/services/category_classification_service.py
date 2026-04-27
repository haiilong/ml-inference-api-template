import numpy as np
import pandas as pd

from ml_models import ml_models
from schemas.category_classification import (
    CategoryClassificationRequest,
    CategoryClassificationResponse,
    CategoryClassificationResponseItem,
)

FEATURE_COLUMNS = ["feature_1", "feature_2", "feature_3", "feature_4"]


def calculate(
    request: CategoryClassificationRequest,
) -> CategoryClassificationResponse:
    if not request.root:
        return CategoryClassificationResponse(root=[])

    df = pd.DataFrame(item.model_dump() for item in request.root)

    model = ml_models.get_category_model()
    features = df[FEATURE_COLUMNS].to_numpy(dtype=np.float32)

    predictions = model.predict(features)
    probabilities = model.predict_proba(features)
    confidences = probabilities.max(axis=1)

    response_items = [
        CategoryClassificationResponseItem(
            item_id=int(item_id),
            predicted_category=int(pred),
            confidence=float(conf),
        )
        for item_id, pred, conf in zip(df["item_id"], predictions, confidences)
    ]
    return CategoryClassificationResponse(root=response_items)
