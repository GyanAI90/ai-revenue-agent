"""Optional API smoke test.

Run this only on the developer machine after starting FastAPI and configuring
DATABASE_URL. It uses the real local database and does not send external
messages.
"""

import os
import sys

import requests


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
LEAD_ID = os.getenv("TEST_LEAD_ID", "18")


if __name__ == "__main__":
    for path in (
        "/health",
        "/api/leads/work-queue?limit=20",
        f"/api/leads/{LEAD_ID}/next-best-action",
    ):
        response = requests.get(BASE_URL + path, timeout=15)
        print(path, response.status_code)
        print(response.text)
        response.raise_for_status()

    print("API work-queue smoke test passed.")
