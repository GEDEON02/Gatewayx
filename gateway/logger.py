"""Structured request logging utilities."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Any, Protocol

from gateway.config import settings


class LogSink(Protocol):
    """Pluggable sink interface for structured logs."""

    def emit(self, payload: dict[str, Any]) -> None:
        """Persist a structured payload."""


class FileLogSink:
    """Writes structured logs to a local file as JSON lines."""

    def __init__(self, file_path: str) -> None:
        self._file_path = Path(file_path)
        self._lock = Lock()

    def emit(self, payload: dict[str, Any]) -> None:
        line = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        with self._lock:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("a", encoding="utf-8") as file:
                file.write(f"{line}\n")


@dataclass(slots=True)
class RequestLogEntry:
    """Structured schema for gateway request logs."""

    timestamp: str
    request_id: str
    method: str
    path: str
    client_ip: str | None
    query_params: dict[str, str]
    target_service: str | None
    status_code: int
    processing_time_ms: float

    @classmethod
    def create(
        cls,
        *,
        request_id: str,
        method: str,
        path: str,
        client_ip: str | None,
        query_params: dict[str, str],
        target_service: str | None,
        status_code: int,
        processing_time_ms: float,
    ) -> "RequestLogEntry":
        return cls(
            timestamp=datetime.now(UTC).isoformat(),
            request_id=request_id,
            method=method,
            path=path,
            client_ip=client_ip,
            query_params=query_params,
            target_service=target_service,
            status_code=status_code,
            processing_time_ms=round(processing_time_ms, 2),
        )

    def to_payload(self) -> dict[str, Any]:
        return asdict(self)


class RequestLogger:
    """Application logger with sink abstraction for future persistence backends."""

    def __init__(self, sink: LogSink) -> None:
        self._sink = sink

    def log_request(self, entry: RequestLogEntry) -> None:
        self._sink.emit(entry.to_payload())

    # TODO(Phase 5): Add PostgreSQL log sink implementation that satisfies LogSink.
    # TODO(Phase 5): Support fan-out/multi-sink logging without changing middleware interface.


_request_logger = RequestLogger(FileLogSink(settings.request_log_file_path))


def configure_request_logger(*, sink: LogSink | None = None, file_path: str | None = None) -> None:
    """Override logging sink at runtime (primarily for tests)."""
    global _request_logger
    if sink is not None:
        _request_logger = RequestLogger(sink)
        return
    target_file_path = file_path or settings.request_log_file_path
    _request_logger = RequestLogger(FileLogSink(target_file_path))


def get_request_logger() -> RequestLogger:
    """Return the shared request logger instance."""
    return _request_logger
