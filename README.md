# Gatewayx

Production-inspired API Gateway learning project built with Python and FastAPI.

## Phase 1 scope

- Structured gateway modules with single-responsibility placeholders.
- Basic FastAPI gateway app and health endpoint.
- Simple user/product/order microservices.
- Docker Compose wiring for local multi-service startup.

## Project layout

```text
gateway-project/

gateway/
    main.py
    config.py
    router.py
    proxy.py
    auth.py
    middleware.py
    limiter.py
    logger.py
    load_balancer.py
    health.py
    service_registry.py

services/
    user_service/
    product_service/
    order_service/

tests/
docs/

requirements.txt
docker-compose.yml
README.md
```

## Run locally

```bash
pip install -r requirements.txt
uvicorn gateway.main:app --reload
```

## Run tests

```bash
pytest -q
```
