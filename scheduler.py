import json
from typing import List, Dict, Optional
from ortools.sat.python import cp_model

def load_scheduling_constraints() -> Dict:
    """Load scheduling constraints from JSON file."""
    try:
        with open('ai/scheduling_constraints.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Return default constraints if file doesn't exist
        return {
            "procedure_dependencies": {},
            "recovery_times": {},
            "max_session_duration": 120,
            "min_session_duration": 15
        }

def schedule_procedures(procedures: List[Dict], max_duration: int = 120) -> List[Dict]:
    if not procedures:
        return []
    
    constraints = load_scheduling_constraints()
    max_duration = constraints.get("max_session_duration", max_duration)
    num_procedures = len(procedures)
    
    # Estimate maximum number of sessions needed (upper bound)
    total_duration = sum(p["duration"] for p in procedures)
    max_sessions = max(num_procedures, (total_duration + max_duration - 1) // max_duration)
    
    # Create the model
    model = cp_model.CpModel()
    
    # Decision variables: session[i] = which session procedure i is assigned to
    session_vars = [model.NewIntVar(0, max_sessions - 1, f'session_{i}') for i in range(num_procedures)]
    
    # Binary variables: session_used[j] = 1 if session j is used
    session_used = [model.NewBoolVar(f'session_used_{j}') for j in range(max_sessions)]
    
    # Binary variables: proc_in_session[i][j] = 1 if procedure i is in session j
    proc_in_session = {}
    for i in range(num_procedures):
        for j in range(max_sessions):
            proc_in_session[(i, j)] = model.NewBoolVar(f'proc_{i}_in_session_{j}')
    
    # Link: if session_vars[i] == j, then proc_in_session[i][j] = 1
    for i in range(num_procedures):
        for j in range(max_sessions):
            model.Add(session_vars[i] == j).OnlyEnforceIf(proc_in_session[(i, j)])
            model.Add(session_vars[i] != j).OnlyEnforceIf(proc_in_session[(i, j)].Not())
    
    # Constraint: Each procedure must be in exactly one session
    for i in range(num_procedures):
        model.Add(sum(proc_in_session[(i, j)] for j in range(max_sessions)) == 1)
    
    # Constraint: Each session's total duration must not exceed max_duration
    for j in range(max_sessions):
        # Create variables for duration contributions
        duration_vars = []
        for i in range(num_procedures):
            # If procedure i is in session j, contribute its duration
            duration_contrib = model.NewIntVar(0, procedures[i]["duration"], f'duration_contrib_{i}_{j}')
            # duration_contrib == procedures[i]["duration"] if proc_in_session[(i,j)] == 1, else 0
            model.Add(duration_contrib == procedures[i]["duration"]).OnlyEnforceIf(proc_in_session[(i, j)])
            model.Add(duration_contrib == 0).OnlyEnforceIf(proc_in_session[(i, j)].Not())
            duration_vars.append(duration_contrib)
        
        session_duration = model.NewIntVar(0, max_duration, f'session_duration_{j}')
        model.Add(session_duration == sum(duration_vars))
        model.Add(session_duration <= max_duration)
        
        # Link session_used to whether any procedure is in this session
        model.AddMaxEquality(session_used[j], [proc_in_session[(i, j)] for i in range(num_procedures)])
    
    # Constraint: Procedure dependencies
    # If procedure B requires procedure A, then A must be in an earlier session
    dependencies = constraints.get("procedure_dependencies", {})
    for i, proc_i in enumerate(procedures):
        proc_name_i = proc_i["procedure"].lower()
        for j, proc_j in enumerate(procedures):
            if i == j:
                continue
            proc_name_j = proc_j["procedure"].lower()
            
            # Check if proc_j requires proc_i
            if proc_name_j in dependencies:
                required = dependencies[proc_name_j].get("requires", [])
                if any(req.lower() in proc_name_i for req in required):
                    # proc_i must be in an earlier or same session as proc_j
                    model.Add(session_vars[i] <= session_vars[j])
    
    # Objective: Minimize number of sessions used
    model.Minimize(sum(session_used))
    
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0
    status = solver.Solve(model)
    
    if status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
        raise RuntimeError("Failed to find optimal schedule")
    
    session_assignments = {}
    for i in range(num_procedures):
        session_num = solver.Value(session_vars[i])
        if session_num not in session_assignments:
            session_assignments[session_num] = []
        session_assignments[session_num].append(procedures[i])
    
    # Build result sessions
    sessions = []
    for session_num in sorted(session_assignments.keys()):
        session_procedures = session_assignments[session_num]
        sessions.append({
            "session": len(sessions) + 1,
            "procedures": session_procedures,
            "total_cost": sum(p["cost"] for p in session_procedures),
            "total_duration": sum(p["duration"] for p in session_procedures)
        })
    
    return sessions

