import pytest
from pydantic import ValidationError

from schemas.category_classification import (
    CategoryClassificationItem,
    CategoryClassificationRequest,
    CategoryClassificationResponse,
    CategoryClassificationResponseItem,
)
from schemas.price_prediction import (
    PricePredictionRequest,
    PricePredictionResponse,
)


class TestPricePredictionRequest:
    def test_valid_request(self):
        req = PricePredictionRequest(
            feature_a=1.0,
            feature_b=2.0,
            feature_c=3.0,
            feature_d=4.0,
            flag=True,
        )
        assert req.feature_a == 1.0
        assert req.flag is True

    def test_missing_field_raises(self):
        with pytest.raises(ValidationError):
            PricePredictionRequest(feature_a=1.0, feature_b=2.0)

    def test_model_dump_order(self):
        req = PricePredictionRequest(
            feature_a=1.0,
            feature_b=2.0,
            feature_c=3.0,
            feature_d=4.0,
            flag=False,
        )
        keys = list(req.model_dump().keys())
        assert keys == ["feature_a", "feature_b", "feature_c", "feature_d", "flag"]


class TestPricePredictionResponse:
    def test_prediction_field(self):
        resp = PricePredictionResponse(prediction=0.123)
        assert resp.prediction == pytest.approx(0.123)


class TestCategoryClassificationSchemas:
    def test_request_is_root_model_list(self):
        item = CategoryClassificationItem(
            item_id=1,
            feature_1=0.1,
            feature_2=0.2,
            feature_3=0.3,
            feature_4=0.4,
        )
        req = CategoryClassificationRequest([item])
        assert len(req.root) == 1
        assert req.root[0].item_id == 1

    def test_response_item(self):
        item = CategoryClassificationResponseItem(
            item_id=1, predicted_category=2, confidence=0.85
        )
        assert item.confidence == pytest.approx(0.85)

    def test_empty_request(self):
        req = CategoryClassificationRequest([])
        assert len(req.root) == 0

    def test_empty_response(self):
        resp = CategoryClassificationResponse(root=[])
        assert resp.root == []
