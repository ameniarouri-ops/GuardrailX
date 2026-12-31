"""Optional FastAPI wrapper for the GuardrailX engine."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from guardrailx.engine import GuardrailEngine

app = FastAPI(
    title="GuardrailX API",
    description="Explainable input and output checks. A clean result is not a security guarantee.",
    version="0.1.0",
)
engine = GuardrailEngine()


class ScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "guardrailx"}


@app.post("/scan/input")
def scan_input(request: ScanRequest) -> dict:
    try:
        return engine.inspect_input(request.text).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/scan/output")
def scan_output(request: ScanRequest) -> dict:
    try:
        return engine.inspect_output(request.text).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
