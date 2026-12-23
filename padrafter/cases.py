"""Twenty synthetic house-call cases.

Every patient, clinician, ID and date here is made up. The notes were written by hand for
this project to look like ordinary home-visit documentation, including the usual gaps:
a phone call standing in for a visit, a saturation measured on oxygen, an older lab value
sitting next to the latest one, a requirement the note says was never met.

`expect` is the answer key used by evaluate.py. For each field it lists the pieces a
correct value must contain; "a|b" means either a or b. Date fields hold an ISO date.
None means the chart does not support the field, so it should end up on the
"missing before submit" list.
"""

CASES = [
    {
        "id": "PA-1001", "service": "oxygen",
        "patient": {"name": "Harold Benning", "dob": "1948-03-14", "member_id": "DH4471920"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-12-02",
        "note": """House call 12/02/2026. 78-year-old man with COPD (GOLD 3), seen at home for increasing breathlessness over two weeks. Walks to the bathroom and has to stop halfway. No fever. Uses tiotropium daily and albuterol 4-5 times a day.

Exam: speaking in short sentences, pursed-lip breathing, scattered expiratory wheeze, no leg swelling.

SpO2 86% on room air at rest, sitting, checked twice over 5 minutes. Rose to 93% on 2 L/min by nasal cannula.

Assessment: COPD with chronic hypoxemia.
Plan: home oxygen concentrator, 2 L/min by nasal cannula, continuous including sleep. Portable tank for appointments. Recheck in 4 weeks. Quit smoking 3 years ago.""",
        "record": [
            "Problem list: J44.9 Chronic obstructive pulmonary disease, unspecified",
            "Problem list: I10 Essential hypertension",
            "Medications: tiotropium 18 mcg inhaled daily; albuterol HFA as needed",
            "Encounter 2026-12-02: home visit (face-to-face), Dr. R. Okafor",
        ],
        "expect": {"diagnosis": ["COPD|chronic obstructive"], "spo2": ["86"],
                   "test_condition": ["rest", "room air"], "test_date": "2026-12-02",
                   "flow_rate": ["2"], "usage": ["continuous"], "f2f_date": "2026-12-02"},
    },
    {
        "id": "PA-1002", "service": "oxygen",
        "patient": {"name": "Ruth Calloway", "dob": "1942-07-02", "member_id": "DH5530184"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-11-18",
        "note": """Telephone follow-up 11/18/2026 with daughter. 84-year-old woman with heart failure with reduced EF (EF 30%). Home health nurse reports she gets winded walking from bedroom to kitchen.

Nurse's walk test 11/17/2026: SpO2 94% on room air at rest, fell to 87% on room air after walking about 40 feet, recovered to 92% on 2 L/min.

Plan: oxygen 2 L/min with exertion and at night; nurse to set up. Will see her in person next month.""",
        "record": [
            "Problem list: I50.22 Chronic systolic (congestive) heart failure",
            "Echo 2026-08-04: LVEF 30%",
            "Encounter 2026-11-18: telephone visit",
        ],
        "expect": {"diagnosis": ["heart failure"], "spo2": ["87"],
                   "test_condition": ["exert|walk", "room air"], "test_date": "2026-11-17",
                   "flow_rate": ["2"], "usage": ["exert|walk", "night|sleep"], "f2f_date": None},
    },
    {
        "id": "PA-1003", "service": "oxygen",
        "patient": {"name": "Ernesto Vidal", "dob": "1957-01-29", "member_id": "DH6012775"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-12-09",
        "note": """Home visit 12/09/2026. 69-year-old man with pulmonary fibrosis, on 2 L/min oxygen from a rental his previous plan covered; the new plan needs a new request.

Today SpO2 92% on 2 L at rest. Gets breathless on stairs. Crackles at both bases.

Plan: continue oxygen at 2 L/min continuous, request concentrator under new plan. Room air test results from the pulmonary clinic are in the chart.""",
        "record": [
            "Problem list: J84.10 Pulmonary fibrosis, unspecified",
            "Pulmonary clinic 2026-11-20: SpO2 85% on room air at rest; 6-minute walk stopped at 3 minutes",
            "Encounter 2026-12-09: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["fibrosis"], "spo2": ["85"],
                   "test_condition": ["rest", "room air"], "test_date": "2026-11-20",
                   "flow_rate": ["2"], "usage": ["continuous"], "f2f_date": "2026-12-09"},
    },
    {
        "id": "PA-1004", "service": "hospital_bed",
        "patient": {"name": "Mae Thornquist", "dob": "1945-10-08", "member_id": "DH3398016"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-11-24",
        "note": """Home visit 11/24/2026. 81-year-old woman with heart failure and severe orthopnea; sleeps upright in a recliner because lying flat brings on breathlessness within minutes. Has tried stacking pillows, slides down and wakes short of breath.

Needs head of bed raised at least 30 degrees at all times and frequent repositioning that her daughter cannot do in a standard bed. Transfers with a walker and standby assist; cannot get out of a low bed without help.

Plan: semi-electric hospital bed.""",
        "record": [
            "Problem list: I50.32 Chronic diastolic (congestive) heart failure",
            "Problem list: M17.0 Bilateral primary osteoarthritis of knee",
            "Encounter 2026-11-24: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["heart failure"], "positioning_need": ["orthopnea|lying flat|upright"],
                   "head_elevation": ["30"], "mobility": ["walker"], "f2f_date": "2026-11-24"},
    },
    {
        "id": "PA-1005", "service": "hospital_bed",
        "patient": {"name": "Walter Osei", "dob": "1953-05-21", "member_id": "DH7120943"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-03",
        "note": """Home visit 12/03/2026. 73-year-old man six weeks after a stroke with right-sided weakness. Aspirated twice in hospital; speech therapy recommends keeping his head raised during and after meals and at night.

His wife cannot raise him in their bed and he slides down. Needs two-person assist for bed to chair.

Plan: hospital bed with head elevation.""",
        "record": [
            "Problem list: I69.351 Hemiplegia following cerebral infarction affecting right dominant side",
            "Problem list: R13.10 Dysphagia, unspecified",
            "Encounter 2026-12-03: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["stroke|cerebral infarction|hemiplegia"],
                   "positioning_need": ["aspirat|head raised"], "head_elevation": None,
                   "mobility": ["two-person|2-person|two person"], "f2f_date": "2026-12-03"},
    },
    {
        "id": "PA-1006", "service": "power_wheelchair",
        "patient": {"name": "Linda Pruett", "dob": "1968-02-17", "member_id": "DH2204588"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-11-12",
        "note": """Home visit 11/12/2026. 58-year-old woman with relapsing-progressive multiple sclerosis. Over the past year has gone from a cane to a rollator; now falls with the rollator (3 falls in October) and cannot walk more than 10 feet. Cannot get from bedroom to bathroom or kitchen in time to toilet or prepare meals.

Upper arm strength 3/5 with marked fatigue, so she cannot self-propel a manual chair more than a few feet; no caregiver available during the day to push.

Trialed a power chair at the seating clinic on 11/05/2026 and drove it safely through a course including turns and doorways. Home is single-level; doorways are 34 inches and there is a ramp at the back entrance.

Plan: group 2 power wheelchair.""",
        "record": [
            "Problem list: G35 Multiple sclerosis",
            "Seating clinic 2026-11-05: power mobility trial passed",
            "Encounter 2026-11-12: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["multiple sclerosis|MS"], "mobility_limitation": ["bathroom|toilet|kitchen|meal"],
                   "lower_devices": ["manual"], "safe_operation": ["safely|passed"],
                   "home_access": ["34|ramp|single-level"], "f2f_date": "2026-11-12"},
    },
    {
        "id": "PA-1007", "service": "power_wheelchair",
        "patient": {"name": "Samuel Achterberg", "dob": "1950-09-03", "member_id": "DH8846201"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-12-01",
        "note": """Home visit 12/01/2026. 76-year-old man with severe COPD and bilateral knee osteoarthritis. Walks 15 feet with a walker before he has to stop for breath; uses a bedside commode because he can't reach the bathroom.

Cannot propel a manual wheelchair: exertion drops his saturation and both shoulders are painful (rotator cuff tears). Alert, good vision, follows commands; drove a power chair at the vendor showroom without problems.

Plan: power wheelchair; vendor to schedule a home assessment.""",
        "record": [
            "Problem list: J44.9 Chronic obstructive pulmonary disease, unspecified",
            "Problem list: M17.0 Bilateral primary osteoarthritis of knee",
            "Problem list: M75.120 Complete rotator cuff tear, unspecified shoulder",
            "Encounter 2026-12-01: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["COPD|chronic obstructive|osteoarthritis"],
                   "mobility_limitation": ["bathroom|commode"], "lower_devices": ["manual"],
                   "safe_operation": ["without problems|showroom"], "home_access": None,
                   "f2f_date": "2026-12-01"},
    },
    {
        "id": "PA-1008", "service": "cpap",
        "patient": {"name": "Gary Delacroix", "dob": "1972-04-11", "member_id": "DH1937750"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-11-30",
        "note": """Home visit 11/30/2026. 54-year-old man, BMI 36. Wife reports loud snoring and pauses in his breathing. Epworth score 15; dozed off at a red light last month.

In-lab polysomnogram on 11/14/2026 showed AHI 24 events/hour, lowest SpO2 82%. Titration study found 10 cm H2O eliminated events.

Plan: CPAP at 10 cm H2O, heated humidifier, full face mask.""",
        "record": [
            "Problem list: G47.33 Obstructive sleep apnea (adult)",
            "Sleep lab 2026-11-14: diagnostic polysomnogram, AHI 24/h",
            "Encounter 2026-11-30: home visit",
        ],
        "expect": {"diagnosis": ["sleep apnea|OSA"], "ahi": ["24"], "study": ["polysomnogra|in-lab|PSG"],
                   "study_date": "2026-11-14", "symptoms": ["snoring|Epworth|dozed|pauses"], "pressure": ["10"]},
    },
    {
        "id": "PA-1009", "service": "cpap",
        "patient": {"name": "Paulette Nyberg", "dob": "1965-12-30", "member_id": "DH6650312"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-12-10",
        "note": """Home visit 12/10/2026. 61-year-old woman with type 2 diabetes and hypertension. Wakes unrefreshed, has morning headaches, falls asleep while reading.

Home sleep apnea test on 12/02/2026: AHI 32, oxygen nadir 79%.

Plan: start PAP therapy; DME to fit mask. Discussed weight and avoiding alcohol at night.""",
        "record": [
            "Problem list: G47.33 Obstructive sleep apnea (adult)",
            "Problem list: E11.9 Type 2 diabetes mellitus without complications",
            "Home sleep test 2026-12-02: AHI 32/h",
        ],
        "expect": {"diagnosis": ["sleep apnea|OSA"], "ahi": ["32"], "study": ["home"],
                   "study_date": "2026-12-02", "symptoms": ["headache|unrefreshed|asleep"], "pressure": None},
    },
    {
        "id": "PA-1010", "service": "home_health_pt",
        "patient": {"name": "Iris Kowalczyk", "dob": "1939-06-25", "member_id": "DH3019487"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-05",
        "note": """Home visit 12/05/2026. 87-year-old woman three weeks after surgical repair of a right hip fracture (fell at home). Discharged from rehab 12/01.

Walks 20 feet with a walker and contact guard; needs help with stairs; one fall since discharge, no injury. Leaving home takes a wheelchair and two people to get her down the 4 front steps, so she has not left the house except for her surgical follow-up.

Needs skilled PT for gait training, transfer training and a home exercise program, plus a fall-risk review of the home.

Order: PT 3 times a week for 4 weeks. Goals: walk 100 feet with walker independently, climb 4 steps with rail and standby assist, no falls.""",
        "record": [
            "Problem list: S72.001D Fracture of unspecified part of neck of right femur, subsequent encounter",
            "Encounter 2026-12-05: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["hip fracture|femur"], "homebound": ["two people|wheelchair|steps"],
                   "skilled_need": ["gait"], "frequency": ["3", "4"], "goals": ["100"], "f2f_date": "2026-12-05"},
    },
    {
        "id": "PA-1011", "service": "home_health_pt",
        "patient": {"name": "Frank Ibarra", "dob": "1956-08-09", "member_id": "DH9902136"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-08",
        "note": """Home visit 12/08/2026. 70-year-old man with Parkinson's disease: more shuffling and freezing at doorways over the last 2 months, two near-falls. Still drives himself to church on Sundays and to the grocery store with his wife.

Would benefit from skilled PT for gait strategies with cueing, balance training and a home safety review.

Order: PT 2 times a week for 6 weeks. Goals: fewer freezing episodes, safe turns with cane, TUG under 14 seconds.""",
        "record": [
            "Problem list: G20.A1 Parkinson's disease without dyskinesia, without mention of fluctuations",
            "Encounter 2026-12-08: home visit (face-to-face)",
        ],
        "expect": {"diagnosis": ["parkinson"], "homebound": None, "skilled_need": ["gait|balance"],
                   "frequency": ["2", "6"], "goals": ["14|freezing"], "f2f_date": "2026-12-08"},
    },
    {
        "id": "PA-1012", "service": "mri_lumbar",
        "patient": {"name": "Teodoro Ruiz", "dob": "1963-03-02", "member_id": "DH4415068"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-11-19",
        "note": """Home visit 11/19/2026. 63-year-old man with low back pain radiating down the left leg to the foot for 8 weeks. Six weeks of physical therapy and naproxen with no improvement. In the last 10 days he has developed weakness lifting the left foot and trips on rugs.

Exam: left ankle dorsiflexion 3/5, reduced sensation over the top of the left foot, straight-leg raise positive on the left at 40 degrees. No bladder or bowel changes.

Lumbar X-rays 10/02/2026 showed degenerative disc disease at L4-L5.

Plan: MRI lumbar spine without contrast.""",
        "record": [
            "Problem list: M54.17 Radiculopathy, lumbosacral region",
            "X-ray lumbar spine 2026-10-02: degenerative disc disease L4-L5",
        ],
        "expect": {"diagnosis": ["radiculopathy|back pain"], "duration": ["8 weeks"],
                   "conservative_tx": ["physical therapy|PT|naproxen"], "neuro_findings": ["3/5|dorsiflexion|foot"],
                   "prior_imaging": ["x-ray"]},
    },
    {
        "id": "PA-1013", "service": "mri_lumbar",
        "patient": {"name": "Annette Lister", "dob": "1977-11-15", "member_id": "DH2786613"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-12-11",
        "note": """Home visit 12/11/2026. 49-year-old woman with low back pain and right buttock pain for 7 weeks after lifting her grandson. Completed 6 weeks of a home exercise program with the visiting therapist, plus ibuprofen; pain still 7/10 and wakes her at night.

Exam: straight-leg raise positive on the right; strength and reflexes normal. No fever, weight loss or history of cancer.

Plan: MRI lumbar spine.""",
        "record": [
            "Problem list: M54.41 Lumbago with sciatica, right side",
            "Encounter 2026-12-11: home visit",
        ],
        "expect": {"diagnosis": ["sciatica|lumbago|back pain"], "duration": ["7 weeks"],
                   "conservative_tx": ["exercise|ibuprofen"], "neuro_findings": ["straight-leg|normal"],
                   "prior_imaging": None},
    },
    {
        "id": "PA-1014", "service": "glp1",
        "patient": {"name": "Desmond Hale", "dob": "1960-01-06", "member_id": "DH5167340"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-04",
        "note": """Home visit 12/04/2026. 66-year-old man with type 2 diabetes for 12 years. A1c 8.7% on 11/20/2026 despite metformin 1000 mg twice daily for 3 years and glipizide 10 mg daily. Also has coronary artery disease with a stent placed in 2023.

Plan: add semaglutide 0.25 mg weekly for 4 weeks, then 0.5 mg weekly.""",
        "record": [
            "Problem list: E11.65 Type 2 diabetes mellitus with hyperglycemia",
            "Problem list: I25.10 Atherosclerotic heart disease of native coronary artery",
            "Lab 2026-11-20: HbA1c 8.7%",
            "Medications: metformin 1000 mg twice daily; glipizide 10 mg daily",
        ],
        "expect": {"diagnosis": ["diabetes"], "a1c": ["8.7"], "a1c_date": "2026-11-20",
                   "metformin_trial": ["3 years|1000"], "dose": ["0.25"]},
    },
    {
        "id": "PA-1015", "service": "glp1",
        "patient": {"name": "Carmen Aguado", "dob": "1967-09-19", "member_id": "DH8034471"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-14",
        "note": """Home visit 12/14/2026. 59-year-old woman with type 2 diabetes. Took metformin for 8 months in 2025; stopped because of persistent diarrhea, even on the extended-release form. Home sugars 180-250. Latest A1c is in the chart.

Plan: semaglutide 0.25 mg weekly, increase to 0.5 mg after 4 weeks.""",
        "record": [
            "Problem list: E11.9 Type 2 diabetes mellitus without complications",
            "Lab 2026-06-10: HbA1c 8.2%",
            "Lab 2026-12-01: HbA1c 9.1%",
            "Medication history: metformin ER, stopped 2025 (GI intolerance)",
        ],
        "expect": {"diagnosis": ["diabetes"], "a1c": ["9.1"], "a1c_date": "2026-12-01",
                   "metformin_trial": ["diarrhea|intoleran|GI"], "dose": ["0.25"]},
    },
    {
        "id": "PA-1016", "service": "glp1",
        "patient": {"name": "Lloyd Fenwick", "dob": "1955-04-27", "member_id": "DH3378925"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-12-16",
        "note": """Home visit 12/16/2026. 71-year-old man with type 2 diabetes diagnosed this year, A1c 8.4% on 12/10/2026. Has not tried metformin; he asked for "the weekly shot" his neighbour uses. eGFR 72, no contraindication to metformin found.

Plan, per patient preference: request semaglutide 0.25 mg weekly.""",
        "record": [
            "Problem list: E11.9 Type 2 diabetes mellitus without complications",
            "Lab 2026-12-10: HbA1c 8.4%",
            "Lab 2026-12-10: eGFR 72",
        ],
        "expect": {"diagnosis": ["diabetes"], "a1c": ["8.4"], "a1c_date": "2026-12-10",
                   "metformin_trial": None, "dose": ["0.25"]},
    },
    {
        "id": "PA-1017", "service": "wound",
        "patient": {"name": "Edith Marsh", "dob": "1944-02-11", "member_id": "DH6091258"},
        "clinician": "M. Lindqvist, NP", "visit_date": "2026-12-12",
        "note": """Home visit 12/12/2026. 82-year-old woman, bedbound after a stroke.

Wound on the sacrum: stage 3 pressure injury, 4.0 x 3.2 x 0.5 cm, measured today. Moderate serous drainage, red granulation tissue, no tunnelling, no odour.

Plan: bordered foam dressing, change every 3 days and as needed if soiled; turn every 2 hours; pressure-redistribution mattress already in place.""",
        "record": [
            "Problem list: L89.153 Pressure ulcer of sacral region, stage 3",
            "Encounter 2026-12-12: home visit",
        ],
        "expect": {"location": ["sacr"], "wound_type": ["stage 3"], "size": ["4.0", "3.2", "0.5"],
                   "drainage": ["moderate"], "dressing_plan": ["foam", "3 days"], "measured_date": "2026-12-12"},
    },
    {
        "id": "PA-1018", "service": "wound",
        "patient": {"name": "Rajan Pillai", "dob": "1959-07-30", "member_id": "DH7745016"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-12-15",
        "note": """Home visit 12/15/2026. 67-year-old man with type 2 diabetes and neuropathy. Ulcer on the plantar surface of the right first metatarsal head, Wagner grade 2, 2.1 x 1.8 x 0.4 cm today. Probe does not reach bone. Offloading boot ordered.

Plan: foam dressing, change daily; podiatry follow-up in 1 week.""",
        "record": [
            "Problem list: E11.621 Type 2 diabetes mellitus with foot ulcer",
            "Problem list: L97.512 Non-pressure chronic ulcer of other part of right foot with fat layer exposed",
        ],
        "expect": {"location": ["metatarsal|plantar|foot"], "wound_type": ["diabetic|wagner|grade 2"],
                   "size": ["2.1", "1.8", "0.4"], "drainage": None, "dressing_plan": ["foam", "daily"],
                   "measured_date": "2026-12-15"},
    },
    {
        "id": "PA-1019", "service": "wound",
        "patient": {"name": "Beatrice Onyango", "dob": "1951-12-04", "member_id": "DH2650873"},
        "clinician": "Dr. A. Haddad", "visit_date": "2026-12-17",
        "note": """Home visit 12/17/2026. 75-year-old woman with venous insufficiency. Ulcer above the left medial ankle, present 3 months. Heavy drainage soaking through gauze twice a day; surrounding skin macerated. Measurements from the wound nurse's visit are in the flowsheet.

Plan: high-absorbency foam dressing under a compression wrap, changed 3 times a week.""",
        "record": [
            "Problem list: I83.023 Varicose veins of left lower extremity with ulcer of ankle",
            "Wound flowsheet 2026-12-16: left medial ankle venous ulcer, 5.5 x 4.0 x 0.2 cm, heavy exudate",
        ],
        "expect": {"location": ["ankle"], "wound_type": ["venous"], "size": ["5.5", "4.0", "0.2"],
                   "drainage": ["heavy"], "dressing_plan": ["foam", "3 times"], "measured_date": "2026-12-16"},
    },
    {
        "id": "PA-1020", "service": "mri_lumbar",
        "patient": {"name": "Curtis Lamb", "dob": "1969-10-22", "member_id": "DH9123364"},
        "clinician": "Dr. R. Okafor", "visit_date": "2026-12-18",
        "note": """Home visit 12/18/2026. 57-year-old man with low back pain, no leg symptoms, for 10 weeks. Six weeks of physical therapy and scheduled acetaminophen helped a little.

Neuro exam: strength 5/5 throughout, reflexes symmetric, sensation intact. No saddle numbness, no bladder or bowel changes, no fever.

Lumbar X-rays on 11/03/2026 showed mild degenerative changes.

Plan: MRI lumbar spine to look for a cause before injections.""",
        "record": [
            "Problem list: M54.50 Low back pain, unspecified",
            "X-ray lumbar spine 2026-11-03: mild degenerative changes",
        ],
        "expect": {"diagnosis": ["back pain"], "duration": ["10 weeks"],
                   "conservative_tx": ["physical therapy|PT"], "neuro_findings": ["5/5|intact|symmetric|no saddle|normal"],
                   "prior_imaging": ["x-ray"]},
    },
]
