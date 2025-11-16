import json
from typing import List, Dict
from chains import parse_notes_chain

def load_cost_rules() -> Dict:
    with open('ai/cost_rules.json', 'r') as f:
        return json.load(f)

def _enrich_procedures_with_costs(procedures: List[Dict]) -> List[Dict]:
    cost_rules = load_cost_rules()
    enriched_procedures = []
    
    for proc in procedures:
        procedure_name = proc["procedure"].lower()
        cost = 100
        duration = 30
        
        for proc_name, proc_data in cost_rules.items():
            if proc_name.lower() in procedure_name or procedure_name in proc_name.lower():
                cost = proc_data['cost']
                duration = proc_data['duration']
                proc["procedure"] = proc_name
                break
        
        enriched_procedures.append({
            "tooth": proc["tooth"],
            "procedure": proc["procedure"],
            "cost": cost,
            "duration": duration
        })
    
    return enriched_procedures

def parse_notes(notes: str) -> Dict:
    result = parse_notes_chain.invoke({"notes": notes})
    
    procedures_dict = [{"tooth": p.tooth, "procedure": p.procedure.lower().strip()} for p in result.procedures]
    enriched_procedures = _enrich_procedures_with_costs(procedures_dict)
    
    return {
        "patient_name": result.patient_name,
        "procedures": enriched_procedures
    }

