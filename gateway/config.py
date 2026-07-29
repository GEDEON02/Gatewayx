"""Configuration for the API Gateway."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(slots=True)
class Settings:
    """Application settings loaded from environment variables."""

    app_name: str = os.getenv("GATEWAY_APP_NAME", "GatewayX")
    app_version: str = os.getenv("GATEWAY_APP_VERSION", "0.1.0")
    auth_enabled: bool = os.getenv("GATEWAY_AUTH_ENABLED", "false").lower() == "true"
    jwt_secret: str = os.getenv("GATEWAY_JWT_SECRET", "change-me")
    request_timeout_seconds: float = float(os.getenv("GATEWAY_TIMEOUT_SECONDS", "10"))
    services: Dict[str, List[str]] = field(
        default_factory=lambda: {
            "user": [os.getenv("USER_SERVICE_URL", "http://user_service:8001")],
            "product": [os.getenv("PRODUCT_SERVICE_URL", "http://product_service:8002")],
            "order": [os.getenv("ORDER_SERVICE_URL", "http://order_service:8003")],
        }
    )


settings = Settings()
