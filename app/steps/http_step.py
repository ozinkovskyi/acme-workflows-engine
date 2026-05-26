"""HTTP step — fires an outbound HTTP request, captures the response."""

import httpx


async def run(config: dict, ctx: dict) -> dict:
    """Execute the HTTP step.

    Config:
      url: str
      method: GET|POST|PUT|DELETE|PATCH
      headers: dict
      body: dict (JSON)
      timeoutSeconds: int (default 30)
    """
    url = config["url"]
    method = config.get("method", "GET").upper()
    headers = config.get("headers", {})
    body = config.get("body")
    timeout = config.get("timeoutSeconds", 30)

    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.request(method, url, headers=headers, json=body)

    return {
        "status": resp.status_code,
        "headers": dict(resp.headers),
        "body": _safe_json(resp),
    }


def _safe_json(resp):
    try:
        return resp.json()
    except Exception:
        return resp.text
