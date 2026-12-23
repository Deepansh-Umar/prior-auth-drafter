"""What each request needs before it can go out.

These are simplified checklists written for this demo. They follow the general shape of
common prior-auth and DME documentation asks, but they are not any payer's actual policy.
Each field has a `kind` (text, number or date) and an `ask`: the question the clinician
gets when the field can't be filled from the chart.
"""

F2F = {"key": "f2f_date", "label": "Face-to-face visit date", "kind": "date",
       "ask": "What was the date of the face-to-face visit for this order?"}


def dx(what: str) -> dict:
    return {"key": "diagnosis", "label": "Diagnosis", "kind": "text",
            "ask": f"Which diagnosis supports the {what}?"}


CHECKLISTS = {
    "oxygen": {
        "name": "Home oxygen concentrator",
        "code": "E1390",
        "fields": [
            dx("oxygen order"),
            {"key": "spo2", "label": "Qualifying SpO2 on room air (%)", "kind": "number",
             "ask": "What was the qualifying SpO2 on room air, and was it measured at rest, on exertion or asleep?"},
            {"key": "test_condition", "label": "Test conditions (rest, walking or asleep; room air or on oxygen)", "kind": "text",
             "ask": "Was the qualifying saturation taken at rest, walking or asleep, and on room air?"},
            {"key": "test_date", "label": "Test date", "kind": "date",
             "ask": "On what date was the qualifying saturation measured?"},
            {"key": "flow_rate", "label": "Prescribed flow (L/min)", "kind": "number",
             "ask": "What flow rate is being prescribed?"},
            {"key": "usage", "label": "When oxygen is used", "kind": "text",
             "ask": "Is oxygen continuous, with exertion only, or at night?"},
            F2F,
        ],
    },
    "hospital_bed": {
        "name": "Semi-electric hospital bed",
        "code": "E0260",
        "fields": [
            dx("hospital bed"),
            {"key": "positioning_need", "label": "Medical reason for the positioning, which an ordinary bed can't provide", "kind": "text",
             "ask": "Why can't the patient be positioned safely in an ordinary bed?"},
            {"key": "head_elevation", "label": "Head elevation needed (degrees)", "kind": "number",
             "ask": "How many degrees of head elevation does the patient need?"},
            {"key": "mobility", "label": "Mobility and transfers", "kind": "text",
             "ask": "How does the patient move and transfer in and out of bed?"},
            F2F,
        ],
    },
    "power_wheelchair": {
        "name": "Power wheelchair, group 2",
        "code": "K0823",
        "fields": [
            dx("power wheelchair"),
            {"key": "mobility_limitation", "label": "Mobility limitation in the home", "kind": "text",
             "ask": "Which daily activities in the home can't the patient do because of mobility?"},
            {"key": "lower_devices", "label": "Why a cane, walker or manual chair won't do", "kind": "text",
             "ask": "Why can't a cane, walker or manual wheelchair meet the need?"},
            {"key": "safe_operation", "label": "Able to operate it safely", "kind": "text",
             "ask": "Has the patient shown they can operate a power chair safely?"},
            {"key": "home_access", "label": "Home access (doorways, ramps)", "kind": "text",
             "ask": "Can a power chair get through the home's doorways and entrance?"},
            F2F,
        ],
    },
    "cpap": {
        "name": "CPAP device",
        "code": "E0601",
        "fields": [
            dx("CPAP order"),
            {"key": "ahi", "label": "AHI (events per hour)", "kind": "number",
             "ask": "What AHI did the sleep study report?"},
            {"key": "study", "label": "Sleep study type", "kind": "text",
             "ask": "Was it an in-lab polysomnogram or a home sleep test?"},
            {"key": "study_date", "label": "Sleep study date", "kind": "date",
             "ask": "On what date was the sleep study done?"},
            {"key": "symptoms", "label": "Symptoms", "kind": "text",
             "ask": "Which symptoms of sleep apnea are documented?"},
            {"key": "pressure", "label": "Pressure setting (cm H2O)", "kind": "number",
             "ask": "What pressure setting is being ordered?"},
        ],
    },
    "home_health_pt": {
        "name": "Home health physical therapy",
        "code": "G0151",
        "fields": [
            dx("home health referral"),
            {"key": "homebound", "label": "Homebound status", "kind": "text",
             "ask": "Why is leaving home a considerable and taxing effort for this patient?"},
            {"key": "skilled_need", "label": "Skilled need", "kind": "text",
             "ask": "What does the patient need from a skilled therapist rather than an aide?"},
            {"key": "frequency", "label": "Visit frequency and duration", "kind": "text",
             "ask": "How many visits per week, and for how many weeks?"},
            {"key": "goals", "label": "Goals", "kind": "text",
             "ask": "What are the therapy goals?"},
            F2F,
        ],
    },
    "mri_lumbar": {
        "name": "MRI lumbar spine without contrast",
        "code": "72148",
        "fields": [
            dx("lumbar MRI"),
            {"key": "duration", "label": "Symptom duration", "kind": "text",
             "ask": "How long has the patient had these symptoms?"},
            {"key": "conservative_tx", "label": "Conservative treatment tried", "kind": "text",
             "ask": "Which conservative treatment was tried, and for how long?"},
            {"key": "neuro_findings", "label": "Neurologic findings or red flags", "kind": "text",
             "ask": "What did the neurologic exam show, and are there any red flags?"},
            {"key": "prior_imaging", "label": "Prior imaging", "kind": "text",
             "ask": "Has the patient had X-rays or other imaging of the lumbar spine?"},
        ],
    },
    "glp1": {
        "name": "Semaglutide (brand) for type 2 diabetes",
        "code": "J3490 / pharmacy",
        "fields": [
            dx("medication request"),
            {"key": "a1c", "label": "Most recent HbA1c (%)", "kind": "number",
             "ask": "What is the most recent HbA1c?"},
            {"key": "a1c_date", "label": "HbA1c date", "kind": "date",
             "ask": "On what date was that HbA1c drawn?"},
            {"key": "metformin_trial", "label": "Metformin trial and outcome", "kind": "text",
             "ask": "Has the patient tried metformin? For how long, and why was it stopped?"},
            {"key": "dose", "label": "Requested dose", "kind": "text",
             "ask": "What dose and schedule is being requested?"},
        ],
    },
    "wound": {
        "name": "Foam wound dressings",
        "code": "A6212",
        "fields": [
            {"key": "location", "label": "Wound location", "kind": "text",
             "ask": "Where is the wound?"},
            {"key": "wound_type", "label": "Wound type and stage", "kind": "text",
             "ask": "What type of wound is it, and what stage?"},
            {"key": "size", "label": "Size, L x W x D (cm)", "kind": "text",
             "ask": "What are the current length, width and depth in cm?"},
            {"key": "drainage", "label": "Drainage", "kind": "text",
             "ask": "How much drainage is there?"},
            {"key": "dressing_plan", "label": "Dressing and change frequency", "kind": "text",
             "ask": "Which dressing is ordered, and how often is it changed?"},
            {"key": "measured_date", "label": "Date measured", "kind": "date",
             "ask": "On what date were the measurements taken?"},
        ],
    },
}
