import atexit
import logging
import queue
import threading
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import httpx

logger = logging.getLogger(__name__)


class GenomeClient:
    """Client for pushing events to the Agent Genome backend via a background thread."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(GenomeClient, cls).__new__(cls)
            return cls._instance

    def __init__(
        self,
        api_key: str = "",
        base_url: str = "http://localhost:8000/api/v1/",
        agent_id: str = "",
    ):
        if hasattr(self, "_initialized") and self._initialized:
            return

        self.api_key = api_key
        self.base_url = base_url if base_url.endswith("/") else base_url + "/"
        self.agent_id = agent_id
        
        self._queue = queue.Queue(maxsize=1000)
        self._stop_event = threading.Event()
        self._worker_thread = None

        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "X-Genome-API-Key": self.api_key,
                "Content-Type": "application/json",
            },
            timeout=10.0,
        )
        self._initialized = True
        
        # Start background worker only if we have auth config
        if self.api_key and self.agent_id:
            self._start_worker()

    def configure(self, api_key: str, base_url: str, agent_id: str):
        """Reconfigure the singleton instance."""
        self.api_key = api_key
        self.base_url = base_url if base_url.endswith("/") else base_url + "/"
        self.agent_id = agent_id
        self._client.headers["X-Genome-API-Key"] = self.api_key
        self._client.base_url = httpx.URL(self.base_url)
        
        if self.api_key and self.agent_id and not self._worker_thread:
            self._start_worker()

    def _start_worker(self):
        self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker_thread.start()
        atexit.register(self.flush)

    def _worker_loop(self):
        batch = []
        last_flush = time.time()
        
        while not self._stop_event.is_set():
            try:
                # Block for up to 1 second waiting for items
                event = self._queue.get(timeout=1.0)
                batch.append(event)
            except queue.Empty:
                pass
                
            now = time.time()
            if len(batch) >= 20 or (batch and now - last_flush > 5.0):
                self._send_batch(batch)
                batch = []
                last_flush = now
                
        # Send remaining on stop
        if batch:
            self._send_batch(batch)

    def _send_batch(self, batch: List[Dict[str, Any]]):
        for payload in batch:
            self._send_single(payload)

    def _send_single(self, payload: Dict[str, Any], attempt=1):
        try:
            response = self._client.post("events", json=payload)
            response.raise_for_status()
            
            res_data = response.json()
            if res_data.get("status") == "blocked":
                logger.warning(f"Agent Genome Policy Block: {res_data.get('flagged_reason')}")
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (429, 500, 502, 503, 504) and attempt <= 3:
                # Exponential backoff retry
                time.sleep(2 ** attempt)
                self._send_single(payload, attempt + 1)
            else:
                logger.error(f"Failed to log event to Agent Genome (Status {e.response.status_code})")
        except Exception as e:
            if attempt <= 3:
                time.sleep(2 ** attempt)
                self._send_single(payload, attempt + 1)
            else:
                logger.error(f"Failed to log event to Agent Genome: {e}")

    def log_event(
        self,
        model: Optional[str] = None,
        tokens_in: int = 0,
        tokens_out: int = 0,
        latency_ms: int = 0,
        tool_calls: Optional[List[Dict[str, Any]]] = None,
        data_accessed: Optional[List[Dict[str, Any]]] = None,
        status: str = "success",
        error_message: Optional[str] = None,
    ) -> bool:
        """Queue an event for background sending."""
        if not self.api_key or not self.agent_id:
            logger.debug("Agent Genome client not configured with API key and Agent ID.")
            return False

        payload = {
            "agent_id": self.agent_id,
            "model": model,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "latency_ms": latency_ms,
            "tool_calls": tool_calls or [],
            "data_accessed": data_accessed or [],
            "status": status,
            "error_message": error_message,
        }

        try:
            # Put in queue, drop if queue is full to avoid blocking agent
            self._queue.put_nowait(payload)
            return True
        except queue.Full:
            logger.warning("Agent Genome event queue full, dropping event")
            return False

    def flush(self):
        """Force flush queue and stop worker thread (used on shutdown)."""
        if self._worker_thread and self._worker_thread.is_alive():
            self._stop_event.set()
            self._worker_thread.join(timeout=5.0)
