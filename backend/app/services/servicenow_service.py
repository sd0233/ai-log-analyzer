"""
Thin client around the ServiceNow Table API for creating incidents.

Two modes, controlled by SERVICENOW_MODE in .env:
  - "mock" (default): no network call is made; a realistic-looking INC
    number is generated locally. Lets you demo/run the whole app without a
    real ServiceNow instance.
  - "live": makes a real POST to https://<instance>/api/now/table/incident
    using basic auth. Swap in OAuth here if your ServiceNow instance
    requires it.
"""
import random
import requests

from app.config import settings


class ServiceNowError(Exception):
    pass


def _mock_incident_number() -> str:
    return f"INC{random.randint(1000000, 9999999)}"


def create_incident(short_description: str, description: str, urgency: str = "2") -> str:
    """
    Creates an incident in ServiceNow and returns the incident number.
    urgency: ServiceNow scale, "1" = High, "2" = Medium, "3" = Low.
    """
    if settings.servicenow_mode == "mock":
        return _mock_incident_number()

    if not settings.servicenow_instance_url or not settings.servicenow_username:
        raise ServiceNowError(
            "SERVICENOW_MODE is 'live' but SERVICENOW_INSTANCE_URL / "
            "SERVICENOW_USERNAME are not configured in .env"
        )

    url = f"{settings.servicenow_instance_url.rstrip('/')}/api/now/table/{settings.servicenow_table}"
    payload = {
        "short_description": short_description,
        "description": description,
        "urgency": urgency,
        "category": "Software",
    }
    response = requests.post(
        url,
        json=payload,
        auth=(settings.servicenow_username, settings.servicenow_password),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        timeout=15,
    )
    if response.status_code not in (200, 201):
        raise ServiceNowError(f"ServiceNow API returned {response.status_code}: {response.text[:300]}")

    data = response.json()
    return data["result"]["number"]
