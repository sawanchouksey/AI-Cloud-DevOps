"""
Resources module — loads personal data files for the Digital Twin context.
"""

from pypdf import PdfReader
import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Read LinkedIn PDF
try:
    reader = PdfReader(os.path.join(DATA_DIR, "linkedin.pdf"))
    linkedin = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            linkedin += text
except FileNotFoundError:
    linkedin = "LinkedIn profile not available"

# Read other data files
try:
    with open(os.path.join(DATA_DIR, "summary.txt"), "r", encoding="utf-8") as f:
        summary = f.read()
except FileNotFoundError:
    summary = "Summary not available"

try:
    with open(os.path.join(DATA_DIR, "style.txt"), "r", encoding="utf-8") as f:
        style = f.read()
except FileNotFoundError:
    style = "Professional and approachable communication style"

try:
    with open(os.path.join(DATA_DIR, "facts.json"), "r", encoding="utf-8") as f:
        facts = json.load(f)
except FileNotFoundError:
    facts = {
        "full_name": "Your Name",
        "name": "Your Name",
        "current_role": "AI Engineer",
        "location": "Your Location",
        "specialties": ["AI/ML", "Cloud Architecture", "DevOps"],
        "years_experience": 5,
    }
