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

## Phase 3 – Dynamic Routing

Hardcoded routing does not scale because every new backend service forces application code changes, redeploys, and growing routing conditionals.  
Phase 3 removes that coupling by introducing a service registry and routing by service metadata instead of hardcoded logic.

### Service registry

The registry is the single source of truth for backend service metadata:

- `name`
- `base_url`
- `enabled`

Example registry entries:

- `user -> http://localhost:8001`
- `product -> http://localhost:8002`
- `order -> http://localhost:8003`

It exposes helper operations:

- `get_service(name)`
- `get_all_services()`
- `service_exists(name)`

### Dynamic routing flow

Incoming route:

- `/api/{service_name}/{path:path}`

Flow:

1. Router parses the service name and downstream path.
2. Router validates malformed routes and returns `400` when invalid.
3. Router resolves the service via the service registry.
4. Unknown or disabled services return `404`.
5. Router constructs `{base_url}/{path}`.
6. Proxy forwards the request and returns upstream response data.

### Architecture diagram

```text
Client
   │
   ▼
Gateway
   │
Router
   │
Service Registry
   │
Proxy
   │
Backend Service
```

### Request lifecycle changes after Phase 3

Before:

- Routing behavior depended on hardcoded or static assumptions in gateway logic.

After:

- Service metadata is centralized in the registry.
- Router behavior is generic and service-agnostic.
- Adding a service is now a registry/config update instead of routing code changes.

### Testing performed

- Registry returns expected service metadata.
- Router constructs expected backend URLs.
- Unknown services return `404`.
- Malformed routes return `400`.
- Multiple services resolve and route correctly.
- Existing reverse proxy forwarding tests remain green.

### Challenges faced

- Keeping route resolution strict while preserving FastAPI proxy route behavior.
- Migrating registry structure without breaking existing proxy tests.

### Design decisions

- Preserve strict module boundaries:
  - `main.py`: endpoint composition only
  - `router.py`: route parsing, validation, URL resolution
  - `service_registry.py`: service metadata and lookup operations
  - `proxy.py`: forwarding only
- Treat disabled services as non-routable (`404`) for predictable client behavior.

## Phase 4 – Request Logging

### Overview

A centralized request logging mechanism was introduced to capture every request passing through the API Gateway.

Instead of logging inside individual microservices, the gateway records all incoming requests before forwarding them to backend services. This provides a single source of truth for monitoring and debugging.

### Information Logged

- Timestamp
- Request ID (UUID)
- HTTP Method
- Request Path
- Query Parameters
- Client IP
- Target Backend Service
- Response Status Code
- Processing Time

### Design Decisions

The logging component has been designed with extensibility in mind. Logs are currently written to a local file, while the architecture allows PostgreSQL persistence to be integrated later without changing the logging interface.

### Why Logging at the Gateway?

Centralized logging simplifies:

- Debugging distributed systems
- Monitoring request flow
- Performance analysis
- Error tracing
- Future analytics


## Phase 5 – JWT Authentication

### Overview

JWT-based authentication was implemented at the API Gateway layer to secure all protected routes.

Instead of validating authentication inside every microservice, the gateway authenticates requests once and forwards only authorized requests to backend services.

### Authentication Flow

Client
→ API Gateway
→ JWT Validation
→ Router
→ Reverse Proxy
→ Backend Service

### Features

- Bearer Token validation
- Signature verification
- Expiration validation
- Public route support
- Protected route enforcement

### Why Authenticate at the Gateway?

Centralizing authentication:

- Reduces duplicated authentication logic
- Keeps microservices lightweight
- Provides consistent security policies
- Simplifies future RBAC implementation

### Future Improvements

- Refresh Tokens
- OAuth2 Integration
- RBAC
- API Keys

## Phase 6 – Rate Limiting

### Overview

Implemented middleware-based rate limiting to protect backend services from excessive requests.

### Features

- Per-client IP rate limiting
- Configurable request limit and time window
- HTTP 429 responses with `Retry-After` header
- Modular design for future Redis integration

### Future Scope

- Redis-backed distributed rate limiting
- Token Bucket / Sliding Window algorithms

## Phase 7 – Load Balancing & Health Monitoring

### Overview

Implemented Round Robin load balancing with background health monitoring to improve availability and fault tolerance.

### Features

- Round Robin request distribution
- Multiple service instances
- Periodic `/health` checks
- Automatic unhealthy instance detection
- HTTP 503 when no healthy instances are available

### Future Scope

- Weighted Round Robin
- Circuit Breaker
- Service Discovery
# Current Project Status

## Implemented Features

- Reverse Proxy
- Dynamic Routing
- Service Registry
- JWT Authentication
- Request Logging
- Rate Limiting
- Round Robin Load Balancing
- Background Health Monitoring

## Planned Features

- Docker Deployment
- Docker Compose
- Redis-backed Rate Limiting
- PostgreSQL Log Persistence
- API Key Authentication
- Metrics & Monitoring
## Run locally

```bash
pip install -r requirements.txt
uvicorn gateway.main:app --reload
```

## Run tests

```bash
pytest -q
```
