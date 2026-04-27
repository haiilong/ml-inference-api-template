# ml-inference-api-template

A production-ready FastAPI template for serving synchronous ML model inference. Use it as a starting point. Copy the folder, rename, replace the dummy models with your trained ones, and edit the schemas and services to match your inputs and outputs.

The template ships with two example endpoints that exercise the patterns you typically need in real services:

- `POST /predict/price`: single-record regression. Loads two trained variants and routes between them via a query-parameter enum.
- `POST /predict/category`: batch classification. Demonstrates list-of-records input, pandas-based feature prep, and probability output.
- `GET /health`: liveness and readiness probe target.

> **First time?** The template does not ship with real model files. Run `uv run python scripts/train_dummy_models.py` once after `uv sync` to generate sample models so the API has something to load.

For the deeper "why these tools, why these patterns" discussion, see [TECHNICAL.md](TECHNICAL.md).

## Patterns demonstrated

### 1. Models loaded once at startup with `asynccontextmanager`

`src/app.py` defines a `lifespan` async context manager that loads every model into the `ml_models` singleton (`src/ml_models.py`) before the app accepts traffic. A failure during load aborts startup so the pod is never marked ready with a missing model.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    ml_models.price_standard_model = joblib.load(settings.PRICE_STANDARD_MODEL_PATH)
    # ... load all models ...
    yield
```

### 2. Every endpoint is `async def` plus `run_in_threadpool`

Inference is CPU-bound and synchronous (sklearn and xgboost release the GIL only partially). If we ran it directly inside an `async def` handler we would block the event loop for the duration of every prediction and stall every other in-flight request.

The fix is to keep the handler `async` (so FastAPI runs it on the loop) but offload the actual work to a worker thread:

```python
@app.post("/predict/price")
async def post_predict_price(request, variant=ModelVariant.Standard):
    return await run_in_threadpool(calculate_price, request, variant)
```

The number of worker threads is controlled by anyio's default thread limit (40 in recent versions). Tune `GUNICORN_WORKERS` to scale across CPU cores.

### 3. Request and response logging middleware with whitelist

`access_log_middleware` in `src/app.py` logs the request body, response body, status code, and processing time, but only for endpoints in the `LOGGED_PATHS` set. Health checks, docs, and any other route pass through with no overhead.

Two important caveats:

- The middleware reads the entire response body, so it is **not** compatible with streaming responses. Use it only for endpoints that return small JSON payloads.
- It rebuilds the response after consuming the body so the client still receives the data.

To use a blacklist instead, replace `if request.url.path not in LOGGED_PATHS` with `if request.url.path in EXCLUDED_PATHS`.

### 4. Exception middleware

Two handlers, ordered most specific first:

- `ValueError` returns 422. Used by services to signal bad input that passed Pydantic validation but is still semantically invalid (for example an unknown model variant).
- `Exception` (catch-all) returns 500. Logs the full traceback and returns a generic message so internal details never leak to clients.

### 5. Multi-variant model routing via IntEnum

`src/enums/model_variant.py` defines an `IntEnum`. Declaring it as a query-parameter type in the handler makes FastAPI:

- accept `?variant=1` style integers,
- validate against allowed values (returns 422 on invalid input automatically),
- expose the choices in the OpenAPI schema.

The service layer dispatches to the right loaded model based on the enum value.

## Project structure

```
src/
  app.py                          # FastAPI app, lifespan, middleware, routes
  config.py                       # Pydantic settings (env-driven)
  logger_config.py                # Stdlib logging setup
  ml_models.py                    # Model singleton plus accessor methods
  enums/model_variant.py          # IntEnum for routing
  schemas/                        # Pydantic request and response models
  services/                       # Pure inference logic (no FastAPI imports)
  helpers/                        # Reusable feature-prep utilities
  env/                            # Per-environment .ini files
  models/                         # Trained model files (gitignored)
scripts/
  train_dummy_models.py           # Generates sample models so the API runs out-of-the-box
  local.sh                        # Build and run the container locally
tests/                            # Pytest unit tests
e2e/                              # node-fetch end-to-end tests
k6/                               # Load tests
k8s/                              # Kustomize manifests (base plus staging and production overlays)
Dockerfile                        # Production image (uv-based, single stage)
Dockerfile.test                   # Unit-test image used by CI
.gitlab-ci.yml                    # CI pipeline: verify, test, build, deploy, e2e
pyproject.toml                    # uv-managed dependency definition
uv.lock                           # Locked dependencies (commit this)
```

## Prerequisites

- Python `3.12` (see `.python-version`)
- [`uv`](https://docs.astral.sh/uv/). Install with `pip install uv` if you don't have it.

## Run locally

```bash
# 1. Install dependencies into .venv
uv sync

# 2. Generate dummy models so the app has something to load
uv run python scripts/train_dummy_models.py

# 3. Start the dev server with auto-reload
cd src
uv run uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Open <http://localhost:8000/> for Swagger UI.

When you change dependencies:

```bash
uv lock
uv sync
```

Commit both `pyproject.toml` and `uv.lock`.

## Run in Docker

The Dockerfile uses uv directly. No separate base image. A clean rebuild takes about a minute.

```bash
# Build the image
docker build -t ml-inference-api:local -f Dockerfile .

# Run it (mounts local model files into the container)
docker run -d --name api-test-container \
    -p 8080:80 \
    -v "$(pwd)/src/models:/app/models:ro" \
    ml-inference-api:local

# Or use the helper script
bash scripts/local.sh
```

## Run unit tests

```bash
uv run pytest -v
```

Or in Docker (this is what the CI `unit-test` job runs):

```bash
docker build -t ml-inference-api-test -f Dockerfile.test .
docker run --rm ml-inference-api-test
```

## Run end-to-end tests

The e2e tests hit the real HTTP endpoints with `node-fetch@2`.

```bash
npm install node-fetch@2
E2E_BASE_URL="http://localhost:8000" node e2e/price_prediction.test.js

# Or run them all
for f in e2e/*.test.js; do E2E_BASE_URL="http://localhost:8000" node "$f" || exit 1; done
```

## Load testing

```bash
# After installing k6
k6 run k6/quick_load_test.js
k6 run k6/load_test.js
```

## Deploying

The `.gitlab-ci.yml` pipeline assumes a Docker registry and Kubernetes cluster. Replace these placeholders before using it:

- `REGISTRY`: your Docker registry hostname.
- `STAGING_BASE_URL` and `PRODUCTION_BASE_URL`: base URLs for e2e tests (set as CI variables).
- Runner tags (`docker`, `k8s-stg`, `k8s-prod`): match your GitLab runner labels.
- `k8s/base/kustomization.yml` `newName` field: the registry path for the image.
- `k8s/overlay/*/ingress.yml` `host` values: your real DNS names.
- `k8s/base/deployment.yml` `claimName: ml-models-pvc`: your PVC, or remove the `initContainer` block entirely if you bake models into the image.

Pipeline stages:

1. `verify`: runs `uv lock --check` and `uv sync --locked --no-dev`. Fast lockfile validation.
2. `unit-test`: builds `Dockerfile.test` and runs pytest.
3. `build`: builds and pushes the production image. Manual.
4. `deploy-staging`, `e2e-test-staging`, `deploy-production`, `e2e-test-production`. All manual.

## Environment variables

`src/config.py` reads from `src/env/env.<ENVIRONMENT>.ini` based on the `ENVIRONMENT` env var (defaults to `local`). Override per environment in the kustomize overlays.

| Var | Default | Description |
|-----|---------|-------------|
| `ENVIRONMENT` | `local` | Selects the env file under `src/env/`. |
| `LOG_LEVEL` | `INFO` | Root logger level. |
| `GUNICORN_WORKERS` | `1` | Number of gunicorn worker processes. |

Model paths are also overridable via env vars (see `Settings` in `src/config.py`).

## Adapting the template

Typical steps when starting a new ML inference service from this template:

1. Rename the folder, the `name` in `pyproject.toml`, the deployment, service, and ingress names in `k8s/`, and any image references in CI.
2. Replace `src/schemas/*` with your real request and response models.
3. Replace `src/services/*` with your real inference logic.
4. Update `src/ml_models.py` and the `lifespan` block in `src/app.py` to load the models you actually need.
5. Update `LOGGED_PATHS` in `src/app.py` to match your endpoint names.
6. Update `src/config.py` model paths and the `initContainer` `cp` lines in `k8s/base/deployment.yml`.
7. Replace tests and e2e tests with ones that exercise your endpoints.
