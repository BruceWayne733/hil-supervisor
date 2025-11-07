from fastapi import APIRouter, Request

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

@router.post("/supervisor")
async def supervisor_incoming(req: Request):
    body = await req.json()
    print("[supervisor-webhook]", body)
    return {"ok": True}

@router.post("/customer")
async def customer_outbound(req: Request):
    body = await req.json()
    print("[customer-webhook]", body)
    return {"ok": True}
