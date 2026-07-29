"""
OpenAI SDK Auto-Instrumentation for Agent Genome.
"""

import time
import functools
from typing import Any, Callable, Dict, List, Optional
from agent_genome.client import GenomeClient


def track_openai_call(
    agent_id: Optional[str] = None, 
    api_key: Optional[str] = None, 
    base_url: Optional[str] = None,
    data_accessed: Optional[List[Dict[str, Any]]] = None
):
    """
    Decorator to wrap OpenAI client calls.
    
    Usage:
        client = OpenAI()
        
        @track_openai_call()
        def my_call(messages):
            return client.chat.completions.create(
                model="gpt-4o",
                messages=messages
            )
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            genome_client = GenomeClient()
            if api_key or base_url or agent_id:
                genome_client.configure(
                    api_key=api_key or genome_client.api_key,
                    base_url=base_url or genome_client.base_url,
                    agent_id=agent_id or genome_client.agent_id,
                )
                
            start_time = time.time()
            status = "success"
            error_message = None
            
            try:
                response = func(*args, **kwargs)
                return response
            except Exception as e:
                status = "error"
                error_message = str(e)
                raise e
            finally:
                latency_ms = int((time.time() - start_time) * 1000)
                
                model = "unknown"
                tokens_in = 0
                tokens_out = 0
                tool_calls = []
                
                # If it's a successful OpenAI completion object, extract details
                if status == "success" and hasattr(response, "model"):
                    model = response.model
                    
                    if hasattr(response, "usage") and response.usage:
                        tokens_in = getattr(response.usage, "prompt_tokens", 0)
                        tokens_out = getattr(response.usage, "completion_tokens", 0)
                        
                    if hasattr(response, "choices") and response.choices:
                        message = getattr(response.choices[0], "message", None)
                        if message and hasattr(message, "tool_calls") and message.tool_calls:
                            for tc in message.tool_calls:
                                if hasattr(tc, "function"):
                                    tool_calls.append({
                                        "tool": tc.function.name,
                                        "action": "call"
                                    })
                
                genome_client.log_event(
                    model=model,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    latency_ms=latency_ms,
                    tool_calls=tool_calls,
                    data_accessed=data_accessed or [],
                    status=status,
                    error_message=error_message,
                )

        return wrapper
    return decorator
