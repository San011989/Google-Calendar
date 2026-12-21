import os
import datetime
import uuid
import json
from typing import Annotated, TypedDict, List

import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

USER_TIMEZONE = "Asia/Kolkata"
SCOPES = ["https://www.googleapis.com/auth/calendar"]
APP_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(APP_DIR, "token.json")
CREDENTIALS_PATH = os.path.join(APP_DIR, "credentials.json")


# ============================================================
# GOOGLE CALENDAR AUTHENTICATION
# ============================================================

def get_calendar_service():
    """
    Authenticate with Google Calendar.

    First run:
      1. Put your OAuth Desktop App credentials in credentials.json
      2. Run the Streamlit app
      3. A browser window will open for Google authorization
      4. token.json is then saved locally and reused automatically
    """
    creds = None

    try:
        secret_token = st.secrets.get("GOOGLE_TOKEN_JSON")
    except Exception:
        secret_token = None

    if secret_token:
        try:
            token_data = (
                secret_token
                if isinstance(secret_token, dict)
                else json.loads(secret_token)
            )
            creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        except Exception:
            creds = None

    if not creds and os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except Exception:
            creds = None

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None

    if not creds or not creds.valid:
        try:
            secret_credentials = st.secrets.get("GOOGLE_CREDENTIALS_JSON")
        except Exception:
            secret_credentials = None

        if secret_credentials and not secret_token:
            st.error(
                "Generate token.json locally by completing Google OAuth once, "
                "then add its complete JSON as GOOGLE_TOKEN_JSON in "
                "Streamlit Secrets."
            )
            return None

        if not secret_credentials and not os.path.exists(CREDENTIALS_PATH):
            st.error(
                "Google Calendar is not authenticated. "
                "Add GOOGLE_TOKEN_JSON to Streamlit Secrets, or run locally "
                "with credentials.json first."
            )
            return None

        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_PATH,
                SCOPES
            )
            creds = flow.run_local_server(port=0)

            with open(TOKEN_PATH, "w", encoding="utf-8") as token:
                token.write(creds.to_json())

        except Exception as e:
            st.error(f"Google Calendar OAuth failed: {e}")
            return None

    try:
        return build("calendar", "v3", credentials=creds)
    except Exception as e:
        st.error(f"Failed to create Google Calendar service: {e}")
        return None


# ============================================================
# HELPER
# ============================================================

def get_start_end(date_str: str, time_str: str):
    start = datetime.datetime.strptime(
        f"{date_str} {time_str}",
        "%Y-%m-%d %H:%M"
    )

    end = start + datetime.timedelta(hours=1)

    return (
        start.strftime("%Y-%m-%dT%H:%M:%S"),
        end.strftime("%Y-%m-%dT%H:%M:%S")
    )


# ============================================================
# CHECK CALENDAR
# ============================================================

@tool
def check_availability(date_str: str, time_range: str = "all day") -> str:
    """Check existing Google Calendar events for a given date."""

    service = get_calendar_service()

    if not service:
        return (
            "ERROR: Google Calendar is not connected. "
            "Do not claim that the event was booked."
        )

    try:
        start_dt = f"{date_str}T00:00:00+05:30"
        end_dt = f"{date_str}T23:59:59+05:30"

        events_result = service.events().list(
            calendarId="primary",
            timeMin=start_dt,
            timeMax=end_dt,
            singleEvents=True,
            orderBy="startTime"
        ).execute()

        events = events_result.get("items", [])

        if not events:
            return f"No events scheduled for {date_str}."

        busy_slots = []

        for event in events:
            event_id = event.get("id", "")
            start = event["start"].get(
                "dateTime",
                event["start"].get("date")
            )
            end = event["end"].get(
                "dateTime",
                event["end"].get("date")
            )
            summary = event.get("summary", "Untitled Event")

            busy_slots.append(
                f"- {summary} | ID: {event_id} | {start} to {end}"
            )

        return (
            f"Schedule for {date_str}:\n"
            + "\n".join(busy_slots)
        )

    except Exception as e:
        return f"Google Calendar query failed: {e}"


# ============================================================
# BOOK EVENT
# ============================================================

@tool
def book_calendar(
    date_str: str,
    time_str: str,
    title: str = "",
    attendee_emails: str = ""
) -> str:
    """
    Create and save a Google Calendar event in the organizer's
    calendar and invite the specified attendees.

    The attendee receives a Google Calendar invitation.
    Google Calendar controls when/how the invitation appears
    in the recipient's calendar based on their calendar settings.
    """

    service = get_calendar_service()

    if not service:
        return (
            "BOOKING FAILED: Google Calendar is not connected. "
            "The event was NOT saved."
        )

    # --------------------------------------------------------
    # AUTO-GENERATE TITLE
    # --------------------------------------------------------

    if not title or not title.strip():

        parsed_date = datetime.datetime.strptime(
            date_str,
            "%Y-%m-%d"
        )

        formatted_date = parsed_date.strftime("%d %b %Y")

        title = f"Meeting - {formatted_date} at {time_str}"

    try:

        # ----------------------------------------------------
        # START / END
        # ----------------------------------------------------

        start_datetime, end_datetime = get_start_end(
            date_str,
            time_str
        )

        # ----------------------------------------------------
        # PROCESS ATTENDEES
        # ----------------------------------------------------

        attendee_list = []

        if attendee_emails:

            for email in attendee_emails.split(","):

                email = email.strip()

                if email:
                    attendee_list.append({
                        "email": email
                    })

        # ----------------------------------------------------
        # EVENT BODY
        # ----------------------------------------------------

        event_body = {
            "summary": title,

            "description": (
                "Meeting created automatically by "
                "Agentic Calendar Manager.\n\n"
                f"Date: {date_str}\n"
                f"Time: {time_str}\n"
            ),

            "start": {
                "dateTime": start_datetime,
                "timeZone": USER_TIMEZONE
            },

            "end": {
                "dateTime": end_datetime,
                "timeZone": USER_TIMEZONE
            },

            # IMPORTANT:
            # This makes the recipient a Google Calendar guest.
            "attendees": attendee_list,

            # Google Meet
            "conferenceData": {
                "createRequest": {
                    "requestId": f"calendar-agent-{uuid.uuid4()}",
                    "conferenceSolutionKey": {
                        "type": "hangoutsMeet"
                    }
                }
            }
        }

        # ----------------------------------------------------
        # CREATE EVENT
        # ----------------------------------------------------

        event = service.events().insert(
            calendarId="primary",
            body=event_body,
            conferenceDataVersion=1,

            # IMPORTANT:
            # Send invitation/update emails to attendees.
            sendUpdates="all"

        ).execute()

        # ----------------------------------------------------
        # GET EVENT INFORMATION
        # ----------------------------------------------------

        event_id = event.get("id", "")
        calendar_link = event.get("htmlLink", "")

        # ----------------------------------------------------
        # GET GOOGLE MEET LINK
        # ----------------------------------------------------

        meet_link = ""

        conference_data = event.get(
            "conferenceData",
            {}
        )

        for entry in conference_data.get(
            "entryPoints",
            []
        ):

            if entry.get(
                "entryPointType"
            ) == "video":

                meet_link = entry.get(
                    "uri",
                    ""
                )

                break

        # ----------------------------------------------------
        # VERIFY ATTENDEES
        # ----------------------------------------------------

        actual_attendees = event.get(
            "attendees",
            []
        )

        invited_emails = [
            attendee.get("email")
            for attendee in actual_attendees
            if attendee.get("email")
        ]

        # ----------------------------------------------------
        # FAILURE CHECK
        # ----------------------------------------------------

        if not calendar_link:

            return (
                "BOOKING FAILED: Google Calendar did not "
                "return an event URL."
            )

        # ----------------------------------------------------
        # SUCCESS RESPONSE
        # ----------------------------------------------------

        response = (
            f"SUCCESS: Meeting '{title}' was created "
            f"and saved to the organizer's Google Calendar.\n\n"
            f"Date: {date_str}\n"
            f"Time: {time_str}\n"
            f"Event ID: {event_id}\n"
            f"Google Calendar Link: {calendar_link}\n"
        )

        if meet_link:

            response += (
                f"Google Meet Link: {meet_link}\n"
            )

        # ----------------------------------------------------
        # INVITATION INFORMATION
        # ----------------------------------------------------

        if invited_emails:

            response += (
                "\nGoogle Calendar invitation sent to:\n"
                + "\n".join(
                    f"- {email}"
                    for email in invited_emails
                )
            )

            response += (
                "\n\nThe recipient has been added as a "
                "Google Calendar attendee. Google will "
                "handle displaying the invitation in the "
                "recipient's calendar according to their "
                "Google Calendar invitation settings."
            )

        else:

            response += (
                "\n\nNo attendee email was provided, so "
                "no recipient invitation was sent."
            )

        return response

    except Exception as e:

        return (
            f"BOOKING FAILED: {e}\n"
            "The event could not be confirmed as saved."
        )


# ============================================================
# DELETE EVENT
# ============================================================

@tool
def delete_calendar_event(event_id: str) -> str:
    """Delete an event from the primary Google Calendar."""

    service = get_calendar_service()

    if not service:
        return (
            "DELETE FAILED: Google Calendar is not connected."
        )

    try:
        service.events().delete(
            calendarId="primary",
            eventId=event_id
        ).execute()

        return (
            f"SUCCESS: Event ID '{event_id}' was deleted "
            "from Google Calendar."
        )

    except Exception as e:
        return f"DELETE FAILED: {e}"


tools = [
    check_availability,
    book_calendar,
    delete_calendar_event
]


# ============================================================
# LANGGRAPH STATE
# ============================================================

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]


# ============================================================
# AGENT
# ============================================================

def build_agent():

    api_key = (
        os.getenv("OPENAI_API_KEY")
        or st.session_state.get("openai_api_key")
    )

    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY")
        except Exception:
            api_key = None

    if api_key:
        api_key = api_key.strip()

    if not api_key:
        return None

    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        temperature=0,
        api_key=api_key
    )

    llm_with_tools = llm.bind_tools(tools)

    def chatbot_node(state: AgentState):

        today = datetime.datetime.now().strftime(
            "%Y-%m-%d (%A)"
        )

        system_prompt = SystemMessage(
            content=f"""
You are an Agentic Calendar Assistant.

Today's date is {today}.
User timezone is Asia/Kolkata.

IMPORTANT BOOKING RULES:

1. If the user asks to book, schedule, create, arrange, or add
   a meeting/event to their calendar, you MUST use the
   book_calendar tool.

2. Do NOT merely generate a Google Calendar TEMPLATE link.

3. The book_calendar tool creates and SAVES the event directly
   into the user's real Google Calendar.

4. If the user gives relative dates such as:
   - today
   - tomorrow
   - day after tomorrow
   convert them to the correct YYYY-MM-DD date.

5. If the user provides a time such as:
   - 3 PM
   - 3:30 PM
   convert it to 24-hour HH:MM format.

6. If the user does not provide a meeting/event title, do NOT ask
   for a title. Call book_calendar with an empty title so that
   the tool automatically creates a meaningful title.

7. If the user wants to invite another person, ALWAYS extract
   the person's email address and pass it to book_calendar using
   attendee_emails.

8. If an attendee email is provided, book_calendar MUST create
   the event with that email in the Google Calendar attendees list.

9. book_calendar uses sendUpdates="all", so Google sends the
   calendar invitation to the recipient.

10. Do NOT say that the event was directly written into the
    recipient's private calendar. Say that the recipient was
    invited and the Google Calendar invitation was sent.

11. If the user provides an attendee email, the final response
    MUST show:
    - Meeting title
    - Date and time
    - Recipient email
    - Google Calendar event link
    - Google Meet link
    - Confirmation that the invitation was sent

11. Never claim that an event was saved unless book_calendar
    returned SUCCESS.    

12. If no attendee email is provided, do not invent one.

13. For a booking request, do not stop after check_availability.
    If there is no conflict, continue and call book_calendar.

14. Keep the final answer clear and user-friendly.
"""
        )

        response = llm_with_tools.invoke(
            [system_prompt] + state["messages"]
        )

        return {"messages": [response]}

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", chatbot_node)
    workflow.add_node("tools", ToolNode(tools))

    workflow.set_entry_point("agent")

    workflow.add_conditional_edges(
        "agent",
        tools_condition
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile()


# ============================================================
# STREAMLIT UI
# ============================================================

def main():

    st.set_page_config(
        page_title="Agentic Calendar Manager",
        page_icon="📅"
    )

    st.title("📅 Agentic Calendar Manager")

    with st.sidebar:

        st.header("Configuration")

        env_key = os.getenv("OPENAI_API_KEY", "")

        if not env_key:
            try:
                env_key = st.secrets.get("OPENAI_API_KEY", "")
            except Exception:
                env_key = ""

        if env_key:
            st.session_state.openai_api_key = env_key
            st.success("OpenAI API key loaded")

        else:
            api_key_input = st.text_input(
                "OpenAI API Key",
                type="password"
            )

            if api_key_input:
                st.session_state.openai_api_key = api_key_input

        st.divider()

        st.info(
            "Google Calendar:\n\n"
            "Place credentials.json in this project folder. "
            "On first booking, Google authorization will open "
            "in your browser and token.json will be saved."
        )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.get("openai_api_key"):
        st.info(
            "Please enter your OPENAI_API_KEY "
            "or put it in the .env file."
        )
        st.stop()

    app = build_agent()

    if app is None:
        st.error("Agent could not be initialized.")
        st.stop()

    # Display conversation
    for msg in st.session_state.messages:

        if isinstance(msg, HumanMessage):
            with st.chat_message("user"):
                st.write(msg.content)

        elif isinstance(msg, AIMessage) and msg.content:
            with st.chat_message("assistant"):
                st.markdown(msg.content)

    # User prompt
    prompt = st.chat_input(
        "Example: Book a meeting tomorrow at 3 PM"
    )

    if prompt:

        with st.chat_message("user"):
            st.write(prompt)

        st.session_state.messages.append(
            HumanMessage(content=prompt)
        )

        with st.chat_message("assistant"):

            try:
                output = app.invoke({
                    "messages": st.session_state.messages
                })

                st.session_state.messages = output["messages"]

                final_message = output["messages"][-1]

                if final_message.content:
                    st.markdown(final_message.content)

            except Exception as e:
                st.error("The calendar agent stopped before it could finish.")
                st.exception(e)


if __name__ == "__main__":
    main()
