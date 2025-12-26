import spacy
import re
import subprocess
import sys
import json
import os
from datetime import datetime
from src.skills_data import SKILL_DB

_nlp = None

def load_nlp():
    global _nlp
    if _nlp:
        return _nlp
    
    try:
        _nlp = spacy.load("en_core_web_sm")
    except OSError:
        print("Spacy model not found. Downloading en_core_web_sm...")
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        _nlp = spacy.load("en_core_web_sm")
    
    return _nlp

def normalize_skill_name(skill_raw):
    """
    Normalize skill name to match keys in SKILL_DB.
    """
    s = skill_raw.lower().strip()
    if s in SKILL_DB:
        return SKILL_DB[s]["name"]
    s_no_ver = re.sub(r'\s+\d+(\.\d+)*', '', s)
    if s_no_ver in SKILL_DB:
        return SKILL_DB[s_no_ver]["name"]
    return None

HISTORY_FILE = "analysis_history.json"

def save_history(data):
    """
    Saves analysis result to a local JSON file.
    """
    history = load_history()
    data['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append(data)
    # Keep last 10
    history = history[-10:]
    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=4)
    except Exception as e:
        print(f"Error saving history: {e}")

def load_history():
    """
    Loads analysis history from local JSON file.
    """
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []
