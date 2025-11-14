import re
import json
from typing import List, Dict, Optional

def load_cost_rules() -> Dict:
    """Load cost and duration rules from JSON file."""
    with open('ai/cost_rules.json', 'r') as f:
        return json.load(f)

def parse_notes(notes: str) -> Dict:
    """
    Parse dental treatment notes into structured data.
    
    Args:
        notes: Raw text input containing patient name and treatment notes
        
    Returns:
        Dictionary with patient_name and procedures list
    """
    cost_rules = load_cost_rules()
    procedures = []
    
    # Extract patient name
    patient_match = re.search(r'Patient:\s*([A-Za-z\s]+)', notes, re.IGNORECASE)
    patient_name = patient_match.group(1).strip() if patient_match else "Unknown Patient"
    
    # Find all tooth number and procedure pairs
    # Pattern: "tooth 14 filling" or "tooth 31 crown"
    pattern = r'tooth\s+([A-Z]?\d+)\s+([a-z\s]+?)(?:\.|,|$)'
    matches = re.finditer(pattern, notes, re.IGNORECASE)
    
    for match in matches:
        tooth_str = match.group(1).strip()
        procedure_text = match.group(2).strip().lower()
        
        # Extract tooth number (handle formats like "14" or "A14")
        tooth_match = re.search(r'(\d+)', tooth_str)
        if not tooth_match:
            continue
        tooth = int(tooth_match.group(1))
        
        # Match procedure to cost rules (case-insensitive)
        procedure = None
        cost = 0
        duration = 0
        
        for proc_name, proc_data in cost_rules.items():
            if proc_name.lower() in procedure_text:
                procedure = proc_name
                cost = proc_data['cost']
                duration = proc_data['duration']
                break
        
        # If no match found, use default values
        if procedure is None:
            procedure = procedure_text
            cost = 100  # Default cost
            duration = 30  # Default duration
        
        procedures.append({
            "tooth": tooth,
            "procedure": procedure,
            "cost": cost,
            "duration": duration
        })
    
    return {
        "patient_name": patient_name,
        "procedures": procedures
    }

