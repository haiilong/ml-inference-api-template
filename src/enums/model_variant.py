from enum import IntEnum


class ModelVariant(IntEnum):
    """Selects which trained variant to use for a price prediction request.

    Using IntEnum lets FastAPI accept the integer query parameter and
    automatically validate it (returns 422 on unsupported values).
    """

    Standard = 1
    Premium = 2
