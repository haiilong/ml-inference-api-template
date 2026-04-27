import numpy as np

from schemas.price_prediction import PricePredictionRequest


def to_feature_vector(request: PricePredictionRequest) -> np.ndarray:
    """Flatten a Pydantic request into a 2D numpy array suitable for sklearn.

    The order of `model_dump().values()` follows field declaration order,
    which must match the feature order the model was trained with.
    """
    features = list(request.model_dump().values())
    return np.array([features], dtype=np.float32)
