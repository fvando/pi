"""Minimal logging handler that forwards log records to Seq's raw ingestion
endpoint (CLEF/NDJSON over HTTP), so each service's logs are centralized and
searchable in the Seq UI instead of only appearing in the container's stdout.
"""
import json
import logging
import os
import threading
from datetime import datetime, timezone

import requests

_LEVEL_MAP = {
    logging.DEBUG: "Debug",
    logging.INFO: "Information",
    logging.WARNING: "Warning",
    logging.ERROR: "Error",
    logging.CRITICAL: "Fatal",
}


class SeqHandler(logging.Handler):
    """Fire-and-forget handler: never raises and never blocks the caller
    for long, since observability must not be able to break the request
    path it is observing."""

    def __init__(self, seq_url: str, service_name: str, timeout: float = 2.0):
        super().__init__()
        self.endpoint = f"{seq_url.rstrip('/')}/api/events/raw"
        self.service_name = service_name
        self.timeout = timeout

    def emit(self, record: logging.LogRecord) -> None:
        try:
            event = {
                "@t": datetime.now(timezone.utc).isoformat(),
                "@m": self.format(record),
                "@l": _LEVEL_MAP.get(record.levelno, "Information"),
                "Service": self.service_name,
                "Logger": record.name,
            }
            body = json.dumps(event) + "\n"
            threading.Thread(
                target=self._send, args=(body,), daemon=True
            ).start()
        except Exception:  # noqa: BLE001 -- logging must never raise
            self.handleError(record)

    def _send(self, body: str) -> None:
        try:
            requests.post(
                self.endpoint,
                data=body,
                headers={"Content-Type": "application/vnd.serilog.clef"},
                timeout=self.timeout,
            )
        except Exception:  # noqa: BLE001 -- best-effort, never raise in a thread
            pass


def configure_seq_logging(service_name: str) -> None:
    seq_url = os.getenv("SEQ_URL")
    if not seq_url:
        return
    handler = SeqHandler(seq_url, service_name)
    handler.setLevel(logging.INFO)
    logging.getLogger().addHandler(handler)
