import json
import os
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from quantumleap.config import settings

app = FastAPI(title=settings.app_name, version=settings.api_version)


@app.get("/health")
def health():
    exists = os.path.exists(settings.summary_path)
    payload = {
        "status": "ok" if exists else "degraded",
        "summary_path": settings.summary_path,
    }

    if exists:
        return payload

    return JSONResponse(status_code=503, content=payload)


@app.get("/status")
def status():
    if not os.path.exists(settings.summary_path):
        return JSONResponse(
            status_code=404,
            content={
                "status": "missing",
                "message": "No status summary found.",
            },
        )

    with open(settings.summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data