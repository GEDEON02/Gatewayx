from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID

from fastapi import FastAPI
from fastapi.testclient import TestClient

from gateway.logger import configure_request_logger
from gateway.middleware import RequestLoggingMiddleware


def _build_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/api/{service_name}/{path:path}")
    async def proxy_stub() -> dict[str, str]:
        return {"status": "ok"}

    return app


def test_request_logging_writes_structured_entry_to_file(tmp_path: Path) -> None:
    log_file = tmp_path / "gateway-requests.log"
    configure_request_logger(file_path=str(log_file))

    client = TestClient(_build_app())
    response = client.get("/api/user/orders", params={"limit": "10"})

    assert response.status_code == 200
    assert log_file.exists()

    log_entries = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(log_entries) == 1

    entry = log_entries[0]
    UUID(entry["request_id"])
    assert entry["timestamp"]
    assert entry["method"] == "GET"
    assert entry["path"] == "/api/user/orders"
    assert entry["client_ip"] is not None
    assert entry["query_params"] == {"limit": "10"}
    assert entry["target_service"] == "user"
    assert entry["status_code"] == 200
    assert isinstance(entry["processing_time_ms"], float)
    assert entry["processing_time_ms"] >= 0
