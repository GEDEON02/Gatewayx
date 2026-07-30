"""Configuration for the API Gateway."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass(slots=True)
class Settings:
    """Application settings loaded from environment variables."""

    app_name: str = os.getenv("GATEWAY_APP_NAME", "GatewayX")
    app_version: str = os.getenv("GATEWAY_APP_VERSION", "0.1.0")
    jwt_secret: str = os.getenv("GATEWAY_JWT_SECRET", "change-me")
    jwt_algorithm: str = os.getenv("GATEWAY_JWT_ALGORITHM", "HS256")
    request_log_file_path: str = os.getenv("GATEWAY_LOG_FILE", "gateway.log")
    request_timeout_seconds: float = float(os.getenv("GATEWAY_TIMEOUT_SECONDS", "10"))
    
    # Phase 5 Configuration
    rate_limit: int = int(os.getenv("GATEWAY_RATE_LIMIT", "100"))
    rate_window_seconds: int = int(os.getenv("GATEWAY_RATE_WINDOW", "60"))
    health_check_interval_seconds: int = int(os.getenv("GATEWAY_HEALTH_CHECK_INTERVAL", "10"))

    services: Dict[str, Dict[str, Any]] = field(
        default_factory=lambda: {
            "user": {
                "instances": [os.getenv("USER_SERVICE_URL", "http://localhost:8001")],
                "enabled": os.getenv("USER_SERVICE_ENABLED", "true").lower() == "true",
            },
            "product": {
                "instances": [os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8002")],
                "enabled": os.getenv("PRODUCT_SERVICE_ENABLED", "true").lower() == "true",
            },
            "order": {
                "instances": [os.getenv("ORDER_SERVICE_URL", "http://localhost:8003")],
                "enabled": os.getenv("ORDER_SERVICE_ENABLED", "true").lower() == "true",
            },
        }
    )

settings = Settings()
