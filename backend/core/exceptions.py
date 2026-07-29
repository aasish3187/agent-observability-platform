"""
Custom exceptions and global exception handlers for FastAPI.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AgentGenomeError(Exception):
    """Base exception for Agent Genome."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AgentGenomeError):
    def __init__(self, resource: str, resource_id: str):
        super().__init__(f"{resource} '{resource_id}' not found", status_code=404)


class DuplicateError(AgentGenomeError):
    def __init__(self, resource: str, field: str, value: str):
        super().__init__(
            f"{resource} with {field} '{value}' already exists", status_code=409
        )


class PolicyViolationError(AgentGenomeError):
    def __init__(self, agent_name: str, detail: str):
        super().__init__(
            f"Policy violation by '{agent_name}': {detail}", status_code=403
        )


class ValidationError(AgentGenomeError):
    def __init__(self, detail: str):
        super().__init__(detail, status_code=422)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global exception handlers to the FastAPI app."""

    @app.exception_handler(AgentGenomeError)
    async def genome_error_handler(request: Request, exc: AgentGenomeError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message, "status_code": exc.status_code},
        )

    @app.exception_handler(Exception)
    async def generic_error_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error", "status_code": 500},
        )
