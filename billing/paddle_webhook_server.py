"""
Emergent AI Core SDK — Paddle Billing v2 Checkout & Ed25519 License Webhook
Author: Gabriel Oscar Casco <omegavirtualmachine@gmail.com>
Independent Researcher, Formosa, Argentina

Required environment variables (never hardcode secrets in public repos):
  PADDLE_API_KEY          - Paddle Live or Sandbox API key
  PADDLE_WEBHOOK_SECRET   - Paddle Notification Destination signing secret
  PADDLE_PRICE_ID_PRO     - Paddle Price ID for Emergent AI Core PRO
  PADDLE_PRICE_ID_STUDIO  - Paddle Price ID for Emergent AI Core STUDIO
  PADDLE_ENV              - "production" or "sandbox" (default: "sandbox")
"""

import hashlib
import hmac
import json
import os
import time
import urllib.request
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

PADDLE_ENV = os.getenv("PADDLE_ENV", "sandbox").lower()
PADDLE_API_BASE = (
    "https://api.paddle.com"
    if PADDLE_ENV == "production"
    else "https://sandbox-api.paddle.com"
)
PADDLE_API_KEY = os.getenv("PADDLE_API_KEY", "")
PADDLE_WEBHOOK_SECRET = os.getenv("PADDLE_WEBHOOK_SECRET", "")

PRICE_MAP = {
    "pro": os.getenv("PADDLE_PRICE_ID_PRO", ""),
    "studio": os.getenv("PADDLE_PRICE_ID_STUDIO", ""),
}

app = FastAPI(title="Emergent AI Core — Paddle Billing & Licensing API", version="7.0.0")


class CheckoutRequest(BaseModel):
    tier: str = "pro"
    customer_email: str
    customer_name: Optional[str] = None
    hwid: str = "ANY"


def verify_paddle_signature(raw_body: bytes, sig_header: str, secret: str) -> bool:
    """Verify Paddle-Signature (ts=...;h1=...) using HMAC-SHA256."""
    if not sig_header or not secret:
        return False
    parts = dict(item.split("=", 1) for item in sig_header.split(";") if "=" in item)
    ts = parts.get("ts")
    h1 = parts.get("h1")
    if not ts or not h1:
        return False
    signed_payload = f"{ts}:".encode("utf-8") + raw_body
    expected = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, h1)


@app.post("/api/v1/billing/create-checkout")
def create_checkout(req: CheckoutRequest):
    if not PADDLE_API_KEY:
        raise HTTPException(status_code=500, detail="PADDLE_API_KEY not configured")
    price_id = PRICE_MAP.get(req.tier.lower())
    if not price_id:
        raise HTTPException(status_code=400, detail=f"Price ID not configured for tier '{req.tier}'")

    payload = {
        "items": [{"price_id": price_id, "quantity": 1}],
        "custom_data": {"tier": req.tier.lower(), "hwid": req.hwid, "email": req.customer_email},
    }
    http_req = urllib.request.Request(
        f"{PADDLE_API_BASE}/transactions",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {PADDLE_API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(http_req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))["data"]
    return {"transaction_id": data["id"], "checkout_url": data["checkout"]["url"]}


@app.post("/api/v1/billing/paddle-webhook")
async def paddle_webhook(request: Request):
    raw_body = await request.body()
    sig_header = request.headers.get("Paddle-Signature", "")
    if not verify_paddle_signature(raw_body, sig_header, PADDLE_WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Invalid Paddle-Signature")

    event = json.loads(raw_body.decode("utf-8"))
    event_type = event.get("event_type", "")
    if event_type == "transaction.completed":
        data = event.get("data", {})
        custom = data.get("custom_data") or {}
        # Hook your private Ed25519 keygen here (on your private backend only, never in public repo):
        # license_key = issue_ed25519_key(tier=custom.get("tier", "pro"), hwid=custom.get("hwid", "ANY"))
        return {
            "processed": True,
            "event_type": event_type,
            "transaction_id": data.get("id"),
            "tier": custom.get("tier", "pro"),
            "timestamp": int(time.time()),
        }
    return {"processed": False, "event_type": event_type}
