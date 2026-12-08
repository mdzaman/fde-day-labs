"""Output 4: a scheduled job. Cron (or n8n, see n8n/weekly-report.json) runs this every Monday 08:00:
   0 8 * * 1  cd /app && python -m m7_deploy.scheduler
It creates the report and posts the approval link to Slack or Teams through an incoming webhook.
"""
from __future__ import annotations

import json
import os
import urllib.request

API = os.getenv("API_URL", "http://localhost:8080")
HOOK = os.getenv("CHAT_WEBHOOK_URL")  # Slack or Teams incoming webhook; never commit it


def main(brief: str = "Weekly health report for ACME") -> dict:
    req = urllib.request.Request(f"{API}/reports", data=json.dumps({"brief": brief}).encode(),
                                 headers={"Content-Type": "application/json", "X-API-Key": os.getenv("API_KEY", "dev-key")})
    with urllib.request.urlopen(req, timeout=300) as r:
        res = json.load(r)
    msg = f"Report ready for approval: {API}/docs#/default/decision (thread {res['thread_id']}, status {res['status']})"
    if HOOK:
        urllib.request.urlopen(urllib.request.Request(HOOK, data=json.dumps({"text": msg}).encode(),
                                                      headers={"Content-Type": "application/json"}), timeout=30)
    print(msg)
    return res


if __name__ == "__main__":
    main()
