import os
import json
import difflib
from faster_whisper import WhisperModel

print("Loading faster-whisper model...")
model = WhisperModel("base", compute_type="int8")
print("faster-whisper model loaded!")

# Load Medicines dynamically
json_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'medicines.json')
try:
    with open(json_path, 'r') as f:
        medicines = json.load(f)
except FileNotFoundError:
    print(f"WARNING: Could not find '{json_path}'.")
    medicines = []

# Core Database Mapping for Synonyms
SYNONYMS = {
    "fever": ["paracetamol", "dolo 650", "crocin", "calpol"],
    "cold": ["vicks vaporub", "crocin"],
    "cough": ["benadryl", "vicks vaporub"],
    "pain": ["combiflam", "dolo 650", "aspirin", "disprin"],
    "headache": ["disprin", "aspirin", "crocin"],
    "acidity": ["gelusil", "eno", "pan d", "digene", "rantac"],
    "gas": ["eno", "gelusil", "digene"],
    "vitamins": ["zincovit", "becosules"],
    "immunity": ["zincovit", "becosules"],
    "liver": ["liv 52"],
    "hydration": ["ors"],
    "stomach": ["metrogyl", "gelusil"],
    "infection": ["azithral", "metrogyl"],
    "solo": ["dolo 650"],
    "roller": ["dolo 650"],
    "650": ["dolo 650"]
}

STOP_WORDS = {"a", "an", "the", "i", "need", "want", "some", "medicine", "for", "tablet", "syrup", "give", "me", "please", "can", "get"}

def clean_text(text):
    text = text.lower().strip()
    words = text.split()
    # Remove noise words
    cleaned_words = [w for w in words if w not in STOP_WORDS]
    return " ".join(cleaned_words)

def fuzzy_match(query):
    query = clean_text(query)
    if not query:
        return None, 0.0

    best_match = None
    best_score = 0.0
    
    # 1. Check Synonyms first
    for symptom, meds in SYNONYMS.items():
        score = difflib.SequenceMatcher(None, query, symptom).ratio()
        if score > best_score:
            best_score = score
            best_match = meds[0] # pick primary mapped medicine

    # 2. Check Medicine Names explicitly
    for m in medicines:
        name = m["name"].lower()
        score = difflib.SequenceMatcher(None, query, name).ratio()
        if score > best_score:
            best_score = score
            best_match = name
            
        # Check explicit keywords from JSON
        if "keywords" in m:
            for kw in m["keywords"].split():
                score = difflib.SequenceMatcher(None, query, kw).ratio()
                if score > best_score:
                    best_score = score
                    best_match = name

    # Also extract exact subset phrases
    for m in medicines:
        name = m["name"].lower()
        if name in query:
            return name, 1.0 # Perfect subset match
            
    for symptom, meds in SYNONYMS.items():
        if symptom in query:
            return meds[0], 0.95

    return best_match, best_score

def detect_intent(text):
    text = text.lower()

    if any(w in text for w in ["checkout", "pay", "order", "done", "finish", "checkout page"]):
        return "checkout"
    elif any(w in text for w in ["remove", "delete", "remote", "remov", "no ", "minus", "del"]):
        return "remove"
    elif any(w in text for w in ["add", "buy", "give", "get"]):
        return "add"
    return "add"

def match_medicine(text):
    matched_name, confidence = fuzzy_match(text)
    
    result = {
        "matched_medicine": matched_name,
        "confidence": confidence,
        "suggestions": []
    }
    
    if matched_name and confidence > 0.70:
        # Full solid match
        med_obj = next((m for m in medicines if m["name"].lower() == matched_name), None)
        result["item"] = med_obj
    elif matched_name and confidence > 0.40:
        # Fuzzy area, provide suggestions
        result["suggestions"] = [matched_name]
        # Gather similar
        for m in medicines:
            if difflib.SequenceMatcher(None, matched_name, m["name"].lower()).ratio() > 0.6:
                if m["name"].lower() not in result["suggestions"]:
                    result["suggestions"].append(m["name"].lower())
                    
    return result

def transcribe_audio(audio_bytes):
    temp_file = "temp_audio.webm"
    with open(temp_file, "wb") as f:
        f.write(audio_bytes)
        
    try:
        segments, info = model.transcribe(temp_file, beam_size=5)
        text = " ".join([segment.text for segment in segments])
        return text.strip().lower()
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
