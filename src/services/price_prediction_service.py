from enums.model_variant import ModelVariant
from helpers.feature_helper import to_feature_vector
from ml_models import ml_models
from schemas.price_prediction import PricePredictionRequest, PricePredictionResponse


def calculate(
    request: PricePredictionRequest, variant: ModelVariant
) -> PricePredictionResponse:
    model = ml_models.get_price_model(variant)
    features = to_feature_vector(request)
    prediction = model.predict(features)
    return PricePredictionResponse(prediction=float(prediction[0]))
