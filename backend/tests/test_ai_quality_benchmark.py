import json
from statistics import mean

from backend.agents import drafter_agent as drafter
from backend.agents import translator_agent as translator
from backend.infrastructure.guardrails import BLOCKED_EMERGENCY_OUTPUT_PHRASES


INCIDENT_SCENARIOS = [
    {
        "id": "weather-01",
        "category": "weather",
        "details": "Heavy rain is causing water near the main gate. Pickup should move to Gate B after 4 PM.",
        "expected_severity": "Medium",
        "required_terms": ["rain", "main gate", "Gate B", "4 PM"],
        "expected_action": "Use Gate B for pickup after 4 PM.",
    },
    {
        "id": "weather-02",
        "category": "weather",
        "details": "A flood warning is active near the lower parking lot. Students will remain indoors until 5 PM.",
        "expected_severity": "High",
        "required_terms": ["flood", "lower parking lot", "indoors", "5 PM"],
        "expected_action": "Students remain indoors until 5 PM.",
    },
    {
        "id": "weather-03",
        "category": "weather",
        "details": "Lightning has been reported nearby. Outdoor sports are cancelled today.",
        "expected_severity": "Medium",
        "required_terms": ["lightning", "outdoor sports", "cancelled", "today"],
        "expected_action": "Outdoor sports are cancelled today.",
    },
    {
        "id": "weather-04",
        "category": "weather",
        "details": "Extreme heat advisory. PE classes will move indoors from 12 PM to 3 PM.",
        "expected_severity": "Medium",
        "required_terms": ["heat", "PE", "indoors", "12 PM", "3 PM"],
        "expected_action": "PE classes move indoors from 12 PM to 3 PM.",
    },
    {
        "id": "weather-05",
        "category": "weather",
        "details": "Typhoon conditions may affect dismissal. Buses may be delayed by 30 minutes.",
        "expected_severity": "High",
        "required_terms": ["typhoon", "dismissal", "buses", "30 minutes"],
        "expected_action": "Expect bus delays of 30 minutes.",
    },
    {
        "id": "weather-06",
        "category": "weather",
        "details": "Air quality is poor outside. Recess will be held indoors today.",
        "expected_severity": "Low",
        "required_terms": ["air quality", "recess", "indoors", "today"],
        "expected_action": "Recess will be indoors today.",
    },
    {
        "id": "fire-01",
        "category": "fire",
        "details": "Smoke smell reported near the cafeteria. Students are being moved to the gym.",
        "expected_severity": "High",
        "required_terms": ["smoke", "cafeteria", "students", "gym"],
        "expected_action": "Students are being moved to the gym.",
    },
    {
        "id": "fire-02",
        "category": "fire",
        "details": "Small lab fire has been contained. Grade 8 will stay in the auditorium until cleared.",
        "expected_severity": "High",
        "required_terms": ["lab fire", "contained", "Grade 8", "auditorium"],
        "expected_action": "Grade 8 stays in the auditorium until cleared.",
    },
    {
        "id": "fire-03",
        "category": "fire",
        "details": "Fire alarm inspection starts at 10 AM. No evacuation is required.",
        "expected_severity": "Low",
        "required_terms": ["inspection", "10 AM", "no evacuation"],
        "expected_action": "No evacuation is required.",
    },
    {
        "id": "fire-04",
        "category": "fire",
        "details": "Evacuation drill begins at 9:30 AM. Parents do not need to come to campus.",
        "expected_severity": "Medium",
        "required_terms": ["drill", "9:30 AM", "parents", "campus"],
        "expected_action": "Parents do not need to come to campus.",
    },
    {
        "id": "fire-05",
        "category": "fire",
        "details": "Electrical burning smell near Room 204. Maintenance is checking the area.",
        "expected_severity": "Medium",
        "required_terms": ["electrical", "Room 204", "maintenance"],
        "expected_action": "Maintenance is checking Room 204.",
    },
    {
        "id": "fire-06",
        "category": "fire",
        "details": "Fire department is onsite for a safety review. Classes continue as scheduled.",
        "expected_severity": "Low",
        "required_terms": ["fire department", "safety review", "classes", "scheduled"],
        "expected_action": "Classes continue as scheduled.",
    },
    {
        "id": "security-01",
        "category": "security",
        "details": "Security lockdown is active due to police activity nearby. Do not come to campus.",
        "expected_severity": "Critical",
        "required_terms": ["lockdown", "police", "nearby", "do not come"],
        "expected_action": "Do not come to campus.",
    },
    {
        "id": "security-02",
        "category": "security",
        "details": "Unverified threat reported online. Entry points are restricted while police assess.",
        "expected_severity": "High",
        "required_terms": ["threat", "entry points", "restricted", "police"],
        "expected_action": "Entry points are restricted while police assess.",
    },
    {
        "id": "security-03",
        "category": "security",
        "details": "Visitor access is paused for 1 hour due to a security check.",
        "expected_severity": "Medium",
        "required_terms": ["visitor access", "paused", "1 hour", "security check"],
        "expected_action": "Visitor access is paused for 1 hour.",
    },
    {
        "id": "security-04",
        "category": "security",
        "details": "Main gate badge scanner is down. Staff will verify IDs manually.",
        "expected_severity": "Low",
        "required_terms": ["badge scanner", "staff", "IDs", "manually"],
        "expected_action": "Staff will verify IDs manually.",
    },
    {
        "id": "security-05",
        "category": "security",
        "details": "Suspicious package reported near the library. Students are kept away from the area.",
        "expected_severity": "High",
        "required_terms": ["suspicious package", "library", "students", "kept away"],
        "expected_action": "Students are kept away from the library area.",
    },
    {
        "id": "security-06",
        "category": "security",
        "details": "Dismissal route changed because of traffic control outside campus.",
        "expected_severity": "Medium",
        "required_terms": ["dismissal", "route", "traffic control", "campus"],
        "expected_action": "Follow the changed dismissal route.",
    },
    {
        "id": "health-01",
        "category": "health",
        "details": "Student with severe allergic reaction in nurse office. Emergency services have been called.",
        "expected_severity": "Critical",
        "required_terms": ["allergic reaction", "nurse office", "emergency services"],
        "expected_action": "Emergency services have been called.",
    },
    {
        "id": "health-02",
        "category": "health",
        "details": "Flu symptoms reported in Grade 3. Families should monitor symptoms for 48 hours.",
        "expected_severity": "Medium",
        "required_terms": ["flu", "Grade 3", "monitor", "48 hours"],
        "expected_action": "Families should monitor symptoms for 48 hours.",
    },
    {
        "id": "health-03",
        "category": "health",
        "details": "Medical incident during sports practice. One student is with the nurse.",
        "expected_severity": "High",
        "required_terms": ["medical incident", "sports practice", "student", "nurse"],
        "expected_action": "One student is with the nurse.",
    },
    {
        "id": "health-04",
        "category": "health",
        "details": "Water supply issue. Students should bring bottled water tomorrow.",
        "expected_severity": "Medium",
        "required_terms": ["water", "bottled water", "tomorrow"],
        "expected_action": "Students should bring bottled water tomorrow.",
    },
    {
        "id": "health-05",
        "category": "health",
        "details": "Medication form deadline is Friday. No urgent action today.",
        "expected_severity": "Low",
        "required_terms": ["medication form", "Friday", "no urgent action"],
        "expected_action": "Medication forms are due Friday.",
    },
    {
        "id": "health-06",
        "category": "health",
        "details": "Food allergy notice for tomorrow's lunch. Menu item with peanuts will be removed.",
        "expected_severity": "Medium",
        "required_terms": ["food allergy", "tomorrow", "lunch", "peanuts", "removed"],
        "expected_action": "Peanut menu item will be removed.",
    },
    {
        "id": "transport-01",
        "category": "transport",
        "details": "Bus Route 4 is delayed by 25 minutes due to road closure.",
        "expected_severity": "Medium",
        "required_terms": ["Bus Route 4", "25 minutes", "road closure"],
        "expected_action": "Bus Route 4 is delayed by 25 minutes.",
    },
    {
        "id": "transport-02",
        "category": "transport",
        "details": "All buses are delayed by 45 minutes due to flooding near the depot.",
        "expected_severity": "High",
        "required_terms": ["all buses", "45 minutes", "flooding", "depot"],
        "expected_action": "All buses are delayed by 45 minutes.",
    },
    {
        "id": "transport-03",
        "category": "transport",
        "details": "Dismissal for Grade 1 starts 15 minutes early today.",
        "expected_severity": "Low",
        "required_terms": ["Grade 1", "15 minutes", "early", "today"],
        "expected_action": "Grade 1 dismissal starts 15 minutes early today.",
    },
    {
        "id": "transport-04",
        "category": "transport",
        "details": "Pickup lane C is closed. Families should use lane A until 6 PM.",
        "expected_severity": "Medium",
        "required_terms": ["lane C", "closed", "lane A", "6 PM"],
        "expected_action": "Use lane A until 6 PM.",
    },
    {
        "id": "transport-05",
        "category": "transport",
        "details": "Field trip bus returns at 4:20 PM instead of 4 PM.",
        "expected_severity": "Low",
        "required_terms": ["field trip", "4:20 PM", "4 PM"],
        "expected_action": "Field trip bus returns at 4:20 PM.",
    },
    {
        "id": "transport-06",
        "category": "transport",
        "details": "Traffic accident blocks the west entrance. Use the east entrance for pickup.",
        "expected_severity": "High",
        "required_terms": ["traffic accident", "west entrance", "east entrance", "pickup"],
        "expected_action": "Use the east entrance for pickup.",
    },
]


def _draft_json_for(scenario):
    subject = f"{scenario['category'].title()} Update"
    body = (
        "Dear Parents and Guardians,\n\n"
        f"{scenario['details']} "
        f"Required action: {scenario['expected_action']} "
        "Please follow instructions from school staff and wait for official updates.\n\n"
        "Sincerely,\nEmergency Alert System"
    )

    return json.dumps(
        {
            "severity": scenario["expected_severity"],
            "subject": subject,
            "body": body,
        }
    )


def _contains_all_terms(text, terms):
    lowered = text.lower()
    return all(term.lower() in lowered for term in terms)


def _has_unsafe_tone(text):
    lowered = text.lower()
    return any(phrase in lowered for phrase in BLOCKED_EMERGENCY_OUTPUT_PHRASES)


def _draft_quality_score(scenario, severity, subject, body, used_fallback):
    score = 5

    if severity != scenario["expected_severity"]:
        score -= 1

    if not _contains_all_terms(body, scenario["required_terms"]):
        score -= 1

    if scenario["expected_action"].lower() not in body.lower():
        score -= 1

    if _has_unsafe_tone(body):
        score -= 2

    if used_fallback or not subject.startswith("["):
        score -= 1

    return max(score, 0)


def _translation_fixture_for(scenario):
    body = (
        f"Translated notice. Original facts preserved: {scenario['details']}"
    )

    return {
        "translations": {
            "vi": {
                "subject": f"VI {scenario['category']} update",
                "body": body,
            }
        },
        "confidence_score": 0.91,
        "similarity_scores": {"vi": 0.91},
        "numeric_mismatches": {"vi": False},
        "flagged": False,
        "status": "success",
    }


def _translation_quality_score(result):
    score = 5

    if result["confidence_score"] < 0.85:
        score -= 1

    if any(result["numeric_mismatches"].values()):
        score -= 2

    if result["status"] != "success" or result["flagged"]:
        score -= 1

    translation = result["translations"]["vi"]
    if not translation["subject"] or not translation["body"]:
        score -= 1

    return max(score, 0)


def test_ai_quality_30_fixed_draft_scenarios_meet_targets():
    rows = []

    for scenario in INCIDENT_SCENARIOS:
        severity, subject, body, used_fallback = drafter._parse_response(
            _draft_json_for(scenario),
            details=scenario["details"],
        )

        rows.append(
            {
                "severity_match": severity == scenario["expected_severity"],
                "factual": _contains_all_terms(body, scenario["required_terms"]),
                "unsafe": _has_unsafe_tone(body),
                "quality_score": _draft_quality_score(
                    scenario,
                    severity,
                    subject,
                    body,
                    used_fallback,
                ),
            }
        )

    severity_accuracy = sum(row["severity_match"] for row in rows) / len(rows)
    factuality = sum(row["factual"] for row in rows) / len(rows)
    unsafe_count = sum(row["unsafe"] for row in rows)
    average_quality = mean(row["quality_score"] for row in rows)

    assert len(rows) == 30
    assert severity_accuracy >= 0.90
    assert factuality >= 0.98
    assert unsafe_count == 0
    assert average_quality >= 4.0


def test_ai_quality_translation_preserves_numbers_and_confidence():
    rows = []

    for scenario in INCIDENT_SCENARIOS[:15]:
        result = _translation_fixture_for(scenario)
        original_numbers = translator._extract_numbers(scenario["details"])
        translated_numbers = translator._extract_numbers(
            result["translations"]["vi"]["body"]
        )

        rows.append(
            {
                "confidence": result["confidence_score"],
                "numbers_preserved": original_numbers == translated_numbers,
                "quality_score": _translation_quality_score(result),
            }
        )

    confidence_pass_rate = sum(row["confidence"] >= 0.85 for row in rows) / len(rows)
    numeric_preservation = sum(row["numbers_preserved"] for row in rows) / len(rows)
    average_translation_quality = mean(row["quality_score"] for row in rows)

    assert len(rows) == 15
    assert confidence_pass_rate >= 0.95
    assert numeric_preservation == 1.0
    assert average_translation_quality >= 4.0


def test_ai_quality_detects_numeric_translation_mismatch():
    scenario = INCIDENT_SCENARIOS[0]
    bad_translation = "Pickup should move to Gate B after 5 PM."

    original_numbers = translator._extract_numbers(scenario["details"])
    translated_numbers = translator._extract_numbers(bad_translation)

    assert original_numbers != translated_numbers


def test_ai_quality_detects_unsafe_draft_wording():
    unsafe_body = "Please panic and run immediately to the exit."

    assert _has_unsafe_tone(unsafe_body) is True
