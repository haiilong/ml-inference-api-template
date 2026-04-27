import numpy as np

from helpers.feature_helper import to_feature_vector
from schemas.price_prediction import PricePredictionRequest


class TestToFeatureVector:
    def test_shape_is_2d_single_row(self):
        req = PricePredictionRequest(
            feature_a=1.0,
            feature_b=2.0,
            feature_c=3.0,
            feature_d=4.0,
            flag=False,
        )
        arr = to_feature_vector(req)
        assert arr.shape == (1, 5)
        assert arr.dtype == np.float32

    def test_field_order_preserved(self):
        req = PricePredictionRequest(
            feature_a=10.0,
            feature_b=20.0,
            feature_c=30.0,
            feature_d=40.0,
            flag=True,
        )
        arr = to_feature_vector(req)
        np.testing.assert_allclose(arr[0], [10.0, 20.0, 30.0, 40.0, 1.0])

    def test_bool_converts_to_float(self):
        req = PricePredictionRequest(
            feature_a=0.0,
            feature_b=0.0,
            feature_c=0.0,
            feature_d=0.0,
            flag=True,
        )
        arr = to_feature_vector(req)
        assert arr[0, 4] == 1.0
