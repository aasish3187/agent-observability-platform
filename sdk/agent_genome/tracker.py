"""
Decorator for instrumenting agent functions.
"""

import functools
import time
from typing import Any, Callable, Dict, List, Optional

from .client import GenomeClient


def track(
    model: Optional[str] = None,
    tools: Optional[List[str]] = None,
    data_sources: Optional[List[str]] = None,
):
    """
    Decorator to wrap an agent's execution function and automatically
    log metrics (latency, status, model/tool usage) to Agent Genome.
    
    Usage:
        @track(model="gpt-4", tools=["CRM"], data_sources=["Payroll DB"])
        def run_agent(input_text):
            # ... do work ...
            return result
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            client = GenomeClient()
            start_time = time.time()
            status = "success"
            error_message = None
            
            # Format tool calls and data access for the payload
            formatted_tools = [{"tool": t, "action": "call"} for t in (tools or [])]
            formatted_data = [{"source": ds, "action": "read"} for ds in (data_sources or [])]

            try:
                # Execute the actual agent function
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                status = "error"
                error_message = str(e)
                raise e
            finally:
                latency_ms = int((time.time() - start_time) * 1000)
                
                # In a real SDK, we might try to extract token counts from the LLM
                # response object if possible, but for this decorator we just log 
                # what we know statically + latency/status.
                client.log_event(
                    model=model,
                    latency_ms=latency_ms,
                    tool_calls=formatted_tools,
                    data_accessed=formatted_data,
                    status=status,
                    error_message=error_message,
                    tokens_in=0,  # Would need deeper integration to get actual tokens
                    tokens_out=0,
                )

        return wrapper
    return decorator
