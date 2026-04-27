import pytest

from enums.model_variant import ModelVariant
from ml_models import MLModels


class TestGetPriceModel:
    def setup_method(self):
        self.models = MLModels()

    def test_standard_not_loaded_raises(self):
        with pytest.raises(RuntimeError, match="Standard price model is not loaded"):
            self.models.get_price_model(ModelVariant.Standard)

    def test_premium_not_loaded_raises(self):
        with pytest.raises(RuntimeError, match="Premium price model is not loaded"):
            self.models.get_price_model(ModelVariant.Premium)


class TestGetCategoryModel:
    def setup_method(self):
        self.models = MLModels()

    def test_classifier_not_loaded_raises(self):
        with pytest.raises(
            RuntimeError, match="Category classifier model is not loaded"
        ):
            self.models.get_category_model()
