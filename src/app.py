import json
import time
from contextlib import asynccontextmanager

import joblib
from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import ORJSONResponse

from config import settings
from enums.model_variant import ModelVariant
from logger_config import get_logger
from ml_models import ml_models
from schemas.category_classification import (
    CategoryClassificationRequest,
    CategoryClassificationResponse,
)
from schemas.price_prediction import (
    PricePredictionRequest,
    PricePredictionResponse,
)
from services.category_classification_service import (
    calculate as calculate_category,
)
from services.price_prediction_service import (
    calculate as calculate_price,
)

logger = get_logger()


# --- Lifespan: load ML models once at startup ---
# Using `asynccontextmanager` keeps every request fast (no per-request load).
# A failure here aborts startup so the pod never serves traffic with a missing model.
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup: Loading ML models...")
    try:
        ml_models.price_standard_model = joblib.load(settings.PRICE_STANDARD_MODEL_PATH)
        ml_models.price_premium_model = joblib.load(settings.PRICE_PREMIUM_MODEL_PATH)
        ml_models.category_classifier = joblib.load(settings.CATEGORY_MODEL_PATH)

        logger.info("All models loaded successfully.")
    except Exception as e:
        logger.critical(f"Failed to load models during startup: {e}", exc_info=True)
        raise

    yield

    logger.info("Application shutdown.")


# --- App definition ---
app = FastAPI(
    title="ML Inference API Template",
    description="Production-ready FastAPI template for serving ML model inference.",
    docs_url="/",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)


# --- Access-log middleware ---
# Captures request and response bodies for the whitelisted prediction endpoints.
# Because it consumes the full response body to log it, this middleware is NOT
# compatible with streaming responses. Keep payload sizes small.
LOGGED_PATHS = {
    "/predict/price",
    "/predict/category",
}


@app.middleware("http")
async def access_log_middleware(request: Request, call_next) -> Response:
    if request.url.path not in LOGGED_PATHS:
        return await call_next(request)

    start_time = time.time()

    request_body_bytes = await request.body()
    request_body_json = None
    if request_body_bytes:
        try:
            request_body_json = json.loads(request_body_bytes)
        except json.JSONDecodeError:
            request_body_json = "Invalid JSON in request body"

    response = await call_next(request)

    response_body_bytes = b""
    async for chunk in response.body_iterator:
        response_body_bytes += chunk

    response_body_json = None
    if response_body_bytes:
        try:
            response_body_json = json.loads(response_body_bytes)
        except json.JSONDecodeError:
            response_body_json = "Response body is not valid JSON"

    process_time_ms = (time.time() - start_time) * 1000

    log_details = {
        "path": request.url.path,
        "status_code": response.status_code,
        "process_time_ms": f"{process_time_ms:.2f}",
        "request_body": request_body_json,
        "response_body": response_body_json,
    }
    logger.info(log_details)

    # Rebuild the response so the client still receives the body we consumed.
    return Response(
        content=response_body_bytes,
        status_code=response.status_code,
        headers=dict(response.headers),
        media_type=response.media_type,
    )


# --- Exception handlers ---
# `ValueError` is reserved for client-data problems (bad inputs that pass
# Pydantic validation but fail in the service layer).
@app.exception_handler(ValueError)
async def value_error_exception_handler(request: Request, exc: ValueError):
    logger.error(f"Client data error: {exc}", exc_info=True)
    return ORJSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Internal server error: {repr(exc)}", exc_info=True)
    return ORJSONResponse(
        status_code=500,
        content={"detail": "An unexpected internal server error occurred."},
    )


# --- Health check ---
@app.get("/health", tags=["Health"], summary="Check service health")
async def healthcheck() -> str:
    return "1"


# --- Prediction endpoints ---
# Every endpoint is `async def` so FastAPI runs it on the event loop directly.
# The actual model inference is CPU-bound and synchronous, so it's offloaded
# to a worker thread via `run_in_threadpool`. This prevents a slow prediction
# from blocking the event loop and stalling all in-flight requests.
@app.post(
    "/predict/price",
    tags=["PricePrediction"],
    response_model=PricePredictionResponse,
    summary="Predict a continuous price for a single record.",
)
async def post_predict_price(
    request: PricePredictionRequest,
    variant: ModelVariant = ModelVariant.Standard,
) -> PricePredictionResponse:
    return await run_in_threadpool(calculate_price, request, variant)


@app.post(
    "/predict/category",
    tags=["CategoryClassification"],
    response_model=CategoryClassificationResponse,
    summary="Classify a batch of records.",
)
async def post_predict_category(
    request: CategoryClassificationRequest,
) -> CategoryClassificationResponse:
    return await run_in_threadpool(calculate_category, request)
