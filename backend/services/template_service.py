from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BASE_DIR / "prompts" / "templates"

FILES = {
    "Fire / Smoke Incident":
        "fire_smoke.txt",

    "Severe Weather / Flooding":
        "weather_flooding.txt",

    "Security Threat / Lockdown":
        "security_lockdown.txt",

    "Health / Medical Emergency":
        "health_medical.txt",

    "Transport / Dismissal Delay":
        "transport_delay.txt",

    "General Urgent Notice":
        "general_notice.txt",
}


def get_template(
    incident_type: str
) -> str:
    filename = FILES.get(
        incident_type,
        "general_notice.txt"
    )

    path = TEMPLATE_DIR / filename

    return path.read_text(
        encoding="utf-8"
    ).strip()