# osce_streamlit.py
import streamlit as st
from datetime import datetime
import time
import random
import os
import requests

# ---------------------------
# Configuration: stations and checklists
# ---------------------------

STATIONS = {
    "Year 1": {
        "Respiratory Focused History": {
            "brief": "Focused history for cough/shortness of breath; identify red flags.",
            "checklist": [
                "Introduce self and confirm patient identity",
                "Open question about presenting complaint",
                "Ask onset and duration",
                "Character of cough (productive/non-productive)",
                "Associated symptoms (fever, hemoptysis, weight loss)",
                "Red flags (severe breathlessness, cyanosis)",
                "Past medical history (asthma, TB, COPD)",
                "Medication and allergy history",
                "Social history (smoking, occupational exposure)",
                "Summarise and explain next steps"
            ]
        },
        "Gastrointestinal Focused History": {
            "brief": "Abdominal pain history; identify surgical/red flag features.",
            "checklist": [
                "Introduce and confirm identity",
                "Open question about pain and location",
                "Onset, duration, progression",
                "Character, radiation, severity",
                "Associated symptoms (vomiting, diarrhea, bleeding)",
                "Red flags (peritonitis, severe bleeding)",
                "Past surgical history",
                "Medication and allergy history",
                "Social history (alcohol, travel, food)",
                "Explain plan and safety-netting"
            ]
        },
        "Musculoskeletal Focused History": {
            "brief": "Joint pain/swelling history; basic inflammatory vs mechanical features.",
            "checklist": [
                "Introduce and confirm identity",
                "Open question about joint problem",
                "Onset and pattern (acute/chronic)",
                "Pain characteristics and functional impact",
                "Swelling, stiffness, morning stiffness",
                "Systemic features (fever, rash)",
                "Past history and medications",
                "Red flags (severe infection, neuro deficit)",
                "Explain examination and next steps",
                "Provide safety-netting and follow-up"
            ]
        },
        "Communication: Explain Investigations": {
            "brief": "Explain rationale and process for common investigations.",
            "checklist": [
                "Introduce and confirm identity",
                "Explain reason for investigation",
                "Describe procedure simply",
                "Discuss risks and benefits",
                "Obtain verbal consent",
                "Address patient concerns/emotions",
                "Provide expected timeline for results",
                "Document plan and follow-up"
            ]
        },
        "Basic Clinical Reasoning - Fever": {
            "brief": "Systematic approach to fever in adult patient.",
            "checklist": [
                "Introduce and open question",
                "Onset, pattern, associated symptoms",
                "Exposure and travel history",
                "Medication and immunization history",
                "Red flags (sepsis signs)",
                "Plan for examination and investigations",
                "Initial management (antipyretics, fluids)",
                "Safety-netting and follow-up"
            ]
        }
    },
    "Year 3": {
        "Comprehensive History - Chest Pain": {
            "brief": "Chest pain history with cardiac, respiratory, GI differentials.",
            "checklist": [
                "Introduce and confirm identity",
                "OPQRST (Onset, Provocation, Quality, Radiation, Severity, Time)",
                "Associated symptoms (sweating, nausea, syncope)",
                "Cardiac risk factors (HTN, DM, smoking, FH)",
                "Red flags and immediate actions (ACS protocol)",
                "Medication and allergy history",
                "Plan for exam and urgent investigations (ECG, troponin)",
                "Explain management and possible referral",
                "Document and safety-net"
            ]
        },
        "Comprehensive History - Abdominal Pain": {
            "brief": "Comprehensive abdominal pain assessment and red flag identification.",
            "checklist": [
                "Introduce and confirm identity",
                "Pain characterization and progression",
                "Bowel and urinary symptoms",
                "Surgical history and gynecological considerations",
                "Red flags (peritonitis, bleeding)",
                "Medication and allergy history",
                "Plan for exam and investigations (bloods, imaging)",
                "Management plan and follow-up"
            ]
        },
        "Acute Shortness of Breath (stabilization)": {
            "brief": "Rapid assessment and initial stabilization of dyspnea.",
            "checklist": [
                "Introduce and confirm identity",
                "Assess airway, breathing, circulation",
                "Measure/ask about vitals and oxygen use",
                "Identify red flags (hypoxia, severe distress)",
                "Immediate management (oxygen, nebulizer, bronchodilator)",
                "Plan for urgent investigations (CXR, ABG, ECG)",
                "Communicate escalation/transfer if needed",
                "Document and safety-net"
            ]
        },
        "Chronic Disease Management: Diabetes review": {
            "brief": "Chronic care review focusing on control, complications, and education.",
            "checklist": [
                "Introduce and confirm identity",
                "Ask about glycemic control and symptoms",
                "Medication adherence and side effects",
                "Screen for complications (foot, eye, renal)",
                "Lifestyle counseling (diet, exercise, smoking)",
                "Plan for investigations (HbA1c, lipids, urine microalbumin)",
                "Set goals and follow-up",
                "Document and provide patient education"
            ]
        },
        "Mental Health: Depression screening & safety": {
            "brief": "Screen for depression and assess risk/safety.",
            "checklist": [
                "Introduce and confirm identity",
                "Open question about mood and function",
                "Screening questions (sleep, appetite, interest)",
                "Assess suicidal ideation and safety",
                "Past psychiatric history and medications",
                "Plan for management (therapy, meds, urgent referral if needed)",
                "Discuss confidentiality and support",
                "Document and arrange follow-up"
            ]
        }
    }
}

# ---------------------------
# Helper functions
# ---------------------------

def choose_initial_symptoms(station_name):
    keywords = {
        "Respiratory": ["cough", "shortness of breath"],
        "Chest Pain": ["chest pain", "tightness"],
        "Abdominal": ["abdominal pain", "nausea"],
        "Fever": ["fever", "chills"],
        "Diabetes": ["thirst", "polyuria"],
        "Depression": ["low mood", "poor sleep"],
        "Musculoskeletal": ["joint pain", "swelling"],
        "Shortness": ["breathlessness", "wheeze"]
    }
    for k, v in keywords.items():
        if k.lower() in station_name.lower():
            return random.sample(v, k=min(len(v), random.choice([1,2])))
    return random.sample(["pain", "fever", "dizziness", "nausea"], k=random.choice([1,2]))

def pick_emotion():
    choices = ["pain", "anxiety", "fear", "neutral"]
    weights = [0.35, 0.3, 0.15, 0.2]
    return random.choices(choices, weights)[0]

def patient_reply_rule(doctor_text, station, emotion):
    dt = doctor_text.lower()
    if any(x in dt for x in ["what brings", "tell me", "how can i help", "main problem"]):
        return f"It started {random.choice(['2 days ago','a week ago','this morning'])} and I'm worried."
    if any(x in dt for x in ["how long", "duration", "when did"]):
        return f"It began {random.choice(['2 days ago','last week','this morning'])}."
    if any(x in dt for x in ["pain", "severity", "scale", "how bad"]):
        return f"I'd say about {random.choice(['4/10','6/10','8/10'])}."
    if any(x in dt for x in ["medication", "taking", "drug"]):
        return "I take paracetamol sometimes; no regular meds."
    if any(x in dt for x in ["allergy", "allergic"]):
        return "No known drug allergies."
    base = random.choice([
        "It hurts more when I move.",
        "I feel anxious about this.",
        "I'm worried because it doesn't get better."
    ])
    emo = {
        "pain": "*grimacing*",
        "anxiety": "*voice shaky*",
        "fear": "*appears frightened*",
        "neutral": "*calm and cooperative*"
    }[emotion]
    return f"{base} {emo}"

# ---------------------------
# LLM integration placeholder (Gemini)
# ---------------------------

# Replace the placeholder call_llm() in your file with this implementation.
import os
import requests

def call_llm(prompt: str, max_tokens=256):
    """
    Example Gemini HTTP call. Replace URL and payload fields to match your Gemini setup.
    This example uses an HTTP POST to a generic endpoint. Use st.secrets or env vars for keys.
    """
    # Get API key from environment or Streamlit secrets
    api_key = os.environ.get("GEMINI_API_KEY")  # or use st.secrets["GEMINI_API_KEY"] in Streamlit Cloud
    if not api_key:
        return None  # No key configured; fall back to rule-based replies

    # Example endpoint and headers (update to your provider's exact endpoint)
    url = "https://generativeapi.example.com/v1/generate"  # <-- replace with your Gemini endpoint
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        # Adjust this to match the response structure of your Gemini endpoint
        # Example: return data["choices"][0]["text"]
        return data.get("output_text") or data.get("choices", [{}])[0].get("text")
    except Exception as e:
        # If LLM call fails, return None so the app uses rule-based replies
        print("LLM call error:", e)
        return None

# ---------------------------
# Evaluation and feedback
# ---------------------------

def evaluate_transcript(transcript_texts, checklist):
    doc_text = " ".join(transcript_texts).lower()
    results = {}
    hits = 0
    for item in checklist:
        key = item.lower()
        tokens = [w for w in key.split() if len(w) > 3]
        found = any(t in doc_text for t in tokens)
        results[item] = found
        if found:
            hits += 1
    score = int(round((hits / max(1, len(checklist))) * 100))
    return score, results

def generate_feedback(station, checklist, eval_score, eval_results):
    lines = []
    lines.append