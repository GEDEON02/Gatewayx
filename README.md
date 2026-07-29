# Gatewayx

Production-inspired API Gateway learning project built with Python and FastAPI.

## Phase 1 scope

- Structured gateway modules with single-responsibility placeholders.
- Basic FastAPI gateway app and health endpoint.
- Simple user/product/order microservices.
- Docker Compose wiring for local multi-service startup.

## Phase 2 – Reverse Proxy

A reverse proxy is a server component that accepts client requests and forwards them to internal backend services on the client's behalf.  
API gateways use reverse proxies to provide a single public entry point while hiding service locations and internal network details from clients.

In this project, the gateway receives requests on:

- `/api/{service_name}/{path:path}`

The router resolves the target service from the service registry, builds the upstream URL, and delegates forwarding to the proxy module.  
The proxy module forwards the original HTTP method, path, query parameters, headers (excluding hop-by-hop headers), and body with HTTPX, then returns the upstream status code, response headers, and response body back to the client.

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
