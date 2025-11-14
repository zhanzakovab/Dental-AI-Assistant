from typing import List, Dict

def schedule_procedures(procedures: List[Dict], max_duration: int = 120) -> List[Dict]:
    """
    Group procedures into sessions based on total duration.
    
    Args:
        procedures: List of procedure dictionaries with tooth, procedure, cost, duration
        max_duration: Maximum duration per session in minutes (default: 120)
        
    Returns:
        List of session dictionaries with session number, procedures, total_cost, total_duration
    """
    if not procedures:
        return []
    
    sessions = []
    current_session = {
        "session": 1,
        "procedures": [],
        "total_cost": 0,
        "total_duration": 0
    }
    
    for procedure in procedures:
        # Check if adding this procedure would exceed max_duration
        if current_session["total_duration"] + procedure["duration"] > max_duration:
            # Save current session and start a new one
            if current_session["procedures"]:
                sessions.append(current_session)
            
            current_session = {
                "session": len(sessions) + 1,
                "procedures": [],
                "total_cost": 0,
                "total_duration": 0
            }
        
        # Add procedure to current session
        current_session["procedures"].append(procedure)
        current_session["total_cost"] += procedure["cost"]
        current_session["total_duration"] += procedure["duration"]
    
    # Add the last session if it has procedures
    if current_session["procedures"]:
        sessions.append(current_session)
    
    return sessions

