import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import get_google_calendar_credentials_path, get_google_calendar_token_path

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_calendar_service():
    """
    Get authenticated Google Calendar service.
    
    Returns:
        Google Calendar API service object
    """
    creds = None
    token_path = get_google_calendar_token_path() or "token.json"
    credentials_path = get_google_calendar_credentials_path() or "credentials.json"
    
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Google Calendar credentials file not found at {credentials_path}. "
                    "Please download credentials.json from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
    
    try:
        service = build('calendar', 'v3', credentials=creds)
        return service
    except HttpError as error:
        raise RuntimeError(f"An error occurred: {error}")

def create_calendar_events(sessions: List[Dict], patient_name: str, start_date: Optional[datetime] = None) -> List[str]:
    """
    Create Google Calendar events for scheduled dental sessions.
    
    Args:
        sessions: List of session dictionaries with procedures, total_cost, total_duration
        patient_name: Name of the patient
        start_date: Starting date for the first session (defaults to tomorrow)
        
    Returns:
        List of created event IDs
    """
    if not sessions:
        return []
    
    service = get_calendar_service()
    
    # Default to tomorrow if no start date provided
    if start_date is None:
        start_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
    else:
        start_date = start_date.replace(hour=9, minute=0, second=0, microsecond=0)
    
    event_ids = []
    current_date = start_date
    
    for session in sessions:
        # Build procedure description
        procedure_list = []
        for proc in session["procedures"]:
            procedure_list.append(f"Tooth {proc['tooth']}: {proc['procedure']}")
        
        description = f"Patient: {patient_name}\n\n"
        description += "Procedures:\n" + "\n".join(f"- {p}" for p in procedure_list)
        description += f"\n\nTotal Cost: ${session['total_cost']}"
        description += f"\nDuration: {session['total_duration']} minutes"
        
        # Create event
        event = {
            'summary': f"Dental Treatment - {patient_name} (Session {session['session']})",
            'description': description,
            'start': {
                'dateTime': current_date.isoformat(),
                'timeZone': 'America/New_York',  # TODO: Make timezone configurable
            },
            'end': {
                'dateTime': (current_date + timedelta(minutes=session['total_duration'])).isoformat(),
                'timeZone': 'America/New_York',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},  # 1 day before
                    {'method': 'popup', 'minutes': 30},  # 30 minutes before
                ],
            },
        }
        
        try:
            event = service.events().insert(calendarId='primary', body=event).execute()
            event_ids.append(event.get('id'))
            print(f"Event created: {event.get('htmlLink')}")
        except HttpError as error:
            print(f"An error occurred creating event: {error}")
            raise
        
        # Schedule next session 1 week after (or adjust based on recovery times)
        current_date = current_date + timedelta(days=7)
    
    return event_ids

def get_calendar_events(start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Dict]:
    """
    Get calendar events for a date range.
    
    Args:
        start_date: Start of date range (defaults to today)
        end_date: End of date range (defaults to 30 days from start)
        
    Returns:
        List of event dictionaries
    """
    service = get_calendar_service()
    
    if start_date is None:
        start_date = datetime.now()
    if end_date is None:
        end_date = start_date + timedelta(days=30)
    
    try:
        events_result = service.events().list(
            calendarId='primary',
            timeMin=start_date.isoformat() + 'Z',
            timeMax=end_date.isoformat() + 'Z',
            maxResults=100,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        return events
    except HttpError as error:
        print(f"An error occurred: {error}")
        return []

