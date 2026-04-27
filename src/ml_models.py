from typing import Any

from enums.model_variant import ModelVariant


class MLModels:
    """Container for models loaded once at startup and shared across requests.

    The actual model objects are typed as `Any` to keep this template
    library-agnostic. Swap in concrete types (e.g. RandomForestRegressor,
    XGBClassifier) when adapting the template to a real project.
    """

    price_standard_model: Any | None = None
    price_premium_model: Any | None = None
    category_classifier: Any | None = None

    def get_price_model(self, variant: ModelVariant) -> Any:
        if variant == ModelVariant.Standard:
            if self.price_standard_model is None:
                raise RuntimeError("Standard price model is not loaded.")
            return self.price_standard_model
        elif variant == ModelVariant.Premium:
            if self.price_premium_model is None:
                raise RuntimeError("Premium price model is not loaded.")
            return self.price_premium_model
        else:
            raise ValueError(
                f"Model not available for variant: {variant.name} ({variant.value})."
            )

    def get_category_model(self) -> Any:
        if self.category_classifier is None:
            raise RuntimeError("Category classifier model is not loaded.")
        return self.category_classifier


ml_models = MLModels()
