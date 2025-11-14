# Dental Treatment Planner MVP

A FastAPI web application that parses dental treatment notes, schedules procedures into sessions, and generates both dentist and patient-friendly views.

## Features

- Parse natural language dental notes into structured treatment plans
- Automatically group procedures into sessions (max 120 minutes per session)
- Calculate costs and durations based on configurable rules
- Generate professional dentist view with detailed table
- Generate patient-friendly view with simplified layout

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

Or using uvicorn directly:
```bash
uvicorn app:app --reload
```

3. Open your browser and navigate to:
```
http://localhost:8000
```

## Usage

1. Enter treatment notes in the format:
   ```
   Patient: John Doe. Tooth 14 filling, tooth 31 crown, tooth 22 cleaning.
   ```

2. Click "Generate Treatment Plan" to see the structured plan

3. Review the dentist view with detailed table showing sessions, teeth, procedures, costs, and durations

4. Click "Generate Patient View" to see a patient-friendly version

## Configuration

Edit `ai/cost_rules.json` to customize procedure costs and durations:

```json
{
  "filling": {
    "cost": 150,
    "duration": 30
  },
  "crown": {
    "cost": 1200,
    "duration": 90
  }
}
```

## Project Structure

```
dental-ai-assistant/
├── app.py                 # FastAPI main application
├── parser.py              # Note parsing logic
├── scheduler.py           # Session grouping logic
├── ai/
│   └── cost_rules.json    # Cost and duration rules
├── templates/
│   ├── index.html         # Main input form
│   ├── results.html       # Dentist view with table
│   └── patient_view.html  # Patient-friendly view
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Notes

- The application stores session data in memory (no database)
- Maximum session duration is 120 minutes (configurable in scheduler.py)
- Procedures are grouped using a greedy algorithm
- Unknown procedures default to $100 cost and 30 minutes duration

