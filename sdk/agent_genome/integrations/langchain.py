"""
LangChain Auto-Instrumentation for Agent Genome.
"""

import time
from typing import Any, Dict, List, Optional
from uuid import UUID

try:
    from langchain_core.callbacks import BaseCallbackHandler
    from langchain_core.outputs import LLMResult
except ImportError:
    raise ImportError("To use the LangChain integration, you must `pip install langchain-core`.")

from agent_genome.client import GenomeClient


class GenomeCallbackHandler(BaseCallbackHandler):
    """Callback handler to automatically send LangChain events to Agent Genome."""

    def __init__(self, api_key: str = "", base_url: str = "", agent_id: str = ""):
        super().__init__()
        self.client = GenomeClient()
        if api_key or base_url or agent_id:
            self.client.configure(
                api_key=api_key or self.client.api_key,
                base_url=base_url or self.client.base_url,
                agent_id=agent_id or self.client.agent_id,
            )
            
        self.runs: Dict[UUID, Dict[str, Any]] = {}

    def on_llm_start(
        self, serialized: Dict[str, Any], prompts: List[str], *, run_id: UUID, **kwargs: Any
    ) -> None:
        """Run when LLM starts running."""
        model_name = kwargs.get("invocation_params", {}).get("model", "unknown")
        # For ChatOpenAI, model name might be nested differently
        if model_name == "unknown":
            model_name = kwargs.get("invocation_params", {}).get("model_name", "unknown")
            
        self.runs[run_id] = {
            "start_time": time.time(),
            "model": model_name,
            "tool_calls": [],
        }

    def on_llm_end(self, response: LLMResult, *, run_id: UUID, **kwargs: Any) -> None:
        """Run when LLM ends running."""
        if run_id not in self.runs:
            return
            
        run_data = self.runs.pop(run_id)
        latency_ms = int((time.time() - run_data["start_time"]) * 1000)
        
        tokens_in = 0
        tokens_out = 0
        if response.llm_output and "token_usage" in response.llm_output:
            usage = response.llm_output["token_usage"]
            tokens_in = usage.get("prompt_tokens", 0)
            tokens_out = usage.get("completion_tokens", 0)
            
        self.client.log_event(
            model=run_data["model"],
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latency_ms=latency_ms,
            tool_calls=run_data["tool_calls"],
            status="success",
        )

    def on_llm_error(self, error: Exception, *, run_id: UUID, **kwargs: Any) -> None:
        """Run when LLM errors."""
        if run_id not in self.runs:
            return
            
        run_data = self.runs.pop(run_id)
        latency_ms = int((time.time() - run_data["start_time"]) * 1000)
        
        self.client.log_event(
            model=run_data["model"],
            latency_ms=latency_ms,
            tool_calls=run_data["tool_calls"],
            status="error",
            error_message=str(error),
        )

    def on_tool_start(
        self, serialized: Dict[str, Any], input_str: str, *, run_id: UUID, parent_run_id: Optional[UUID] = None, **kwargs: Any
    ) -> None:
        """Run when tool starts running."""
        tool_name = serialized.get("name", "unknown")
        # In LangChain, tools are often executed in a separate run that's a child of the agent.
        # We attach tool usage to the nearest parent LLM run if possible.
        if parent_run_id in self.runs:
            self.runs[parent_run_id]["tool_calls"].append({
                "tool": tool_name,
                "action": "call"
            })
