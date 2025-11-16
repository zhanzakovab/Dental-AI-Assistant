from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
from parser import parse_notes
from scheduler import schedule_procedures
from calendar_integration import create_calendar_events

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# In-memory storage for session data (for patient view)
session_data_store = {}

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/process", response_class=HTMLResponse)
async def process_notes(request: Request, notes: str = Form(...)):
    """Process dental notes and render results."""
    if not notes.strip():
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "Please enter treatment notes."
        })
    
    # Parse notes
    parsed_data = parse_notes(notes)
    procedures = parsed_data["procedures"]
    
    if not procedures:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "No procedures found in the notes. Please check the format."
        })
    
    # Schedule procedures into sessions
    sessions = schedule_procedures(procedures, max_duration=120)
    
    # Calculate totals
    total_cost = sum(session["total_cost"] for session in sessions)
    total_duration = sum(session["total_duration"] for session in sessions)
    
    # Store in memory for patient view
    session_data_store["current"] = {
        "patient_name": parsed_data["patient_name"],
        "sessions": sessions,
        "total_cost": total_cost,
        "total_duration": total_duration
    }
    
    return templates.TemplateResponse("results.html", {
        "request": request,
        "patient_name": parsed_data["patient_name"],
        "sessions": sessions,
        "total_cost": total_cost,
        "total_duration": total_duration
    })

@app.get("/patient-view", response_class=HTMLResponse)
async def patient_view(request: Request):
    """Render patient-friendly view of treatment plan."""
    data = session_data_store.get("current")
    
    if not data:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "No treatment plan available. Please process notes first."
        })
    
    return templates.TemplateResponse("patient_view.html", {
        "request": request,
        "patient_name": data["patient_name"],
        "sessions": data["sessions"],
        "total_cost": data["total_cost"],
        "total_duration": data["total_duration"]
    })

@app.post("/add-to-calendar", response_class=HTMLResponse)
async def add_to_calendar(request: Request):
    """Add scheduled sessions to Google Calendar."""
    data = session_data_store.get("current")
    
    if not data:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "No treatment plan available. Please process notes first."
        })
    
    try:
        event_ids = create_calendar_events(
            sessions=data["sessions"],
            patient_name=data["patient_name"]
        )
        
        return templates.TemplateResponse("results.html", {
            "request": request,
            "patient_name": data["patient_name"],
            "sessions": data["sessions"],
            "total_cost": data["total_cost"],
            "total_duration": data["total_duration"],
            "calendar_success": True,
            "events_created": len(event_ids)
        })
    except Exception as e:
        return templates.TemplateResponse("results.html", {
            "request": request,
            "patient_name": data["patient_name"],
            "sessions": data["sessions"],
            "total_cost": data["total_cost"],
            "total_duration": data["total_duration"],
            "calendar_error": str(e)
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

