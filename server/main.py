from fastapi import FastAPI
from server.api import profile_intake, sync_webhook, audit_reporting

app = FastAPI(
    title="EchoLaw API",
    description="AgentOS Regulatory Intelligence & Compliance Delta Engine",
    version="1.0.0"
)

app.include_router(profile_intake.router, prefix="/api/v1")
app.include_router(sync_webhook.router, prefix="/api/v1/internal")
app.include_router(audit_reporting.router, prefix="/api/v1/audit")

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "EchoLaw", "port": 8026}
