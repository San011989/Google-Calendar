# 📅 Agentic Calendar Manager

An AI-powered Streamlit application that uses **OpenAI + LangGraph + Google Calendar API** to create, check, and delete Google Calendar events through a conversational chat interface.

The assistant can understand natural-language scheduling requests such as:

> Book a meeting tomorrow at 3 PM with example@gmail.com

It can automatically convert relative dates and times, create an event in the organizer's Google Calendar, generate a Google Meet link, invite attendees, and return the event details in the chat.

---

## ✨ Features

- 🤖 Conversational AI calendar assistant
- 📅 Check existing Google Calendar events
- ➕ Create and save events directly to the organizer's Google Calendar
- 👤 Add attendees using their email addresses
- ✉️ Send Google Calendar invitations to attendees
- 🎥 Automatically create a Google Meet link
- 🗑️ Delete existing calendar events
- 📝 Automatically generate a meeting title when no title is provided
- 🕐 Supports natural-language dates such as `today`, `tomorrow`, and `day after tomorrow`
- ⏰ Converts times such as `3 PM` and `3:30 PM`
- 🇮🇳 Uses `Asia/Kolkata` timezone
- 🔐 Uses Google OAuth authentication
- 🧠 Uses LangGraph tool calling for agentic workflow
- 💬 Streamlit chat interface
- 🔑 OpenAI API key can be loaded from `.env`

---

## 🏗️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web-based chat UI |
| OpenAI | LLM used by the calendar assistant |
| LangChain | LLM and tool integration |
| LangGraph | Agent workflow and tool execution |
| Google Calendar API | Calendar event management |
| Google OAuth 2.0 | Secure Google account authentication |
| Google Meet | Online meeting link generation |
| python-dotenv | Loading environment variables |

---

## 📁 Project Structure

Recommended project structure:

```text
agentic-calendar-manager/
│
├── calendar_agent.py
├── credentials.json
├── token.json
├── .env
├── .gitignore
└── README.md
```

> Rename `calendar_agent.py` to the actual filename containing the provided Python code if required.

### Important files

- `calendar_agent.py` — Main Streamlit + LangGraph application
- `credentials.json` — Google OAuth Desktop App credentials
- `token.json` — Generated Google OAuth token
- `.env` — OpenAI API configuration
- `README.md` — Project documentation

---

## ⚙️ Prerequisites

Install the following before running the application:

- Python 3.10+
- A Google account
- Google Cloud project
- Google Calendar API enabled
- Google OAuth Desktop App credentials
- OpenAI API key

---

## 📦 Installation

### 1. Create a project folder

```powershell
mkdir agentic-calendar-manager
cd agentic-calendar-manager
```

### 2. Create a virtual environment

Using standard Python:

```powershell
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, you can use:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again:

```powershell
.venv\Scripts\Activate.ps1
```

---

## 📥 Install Dependencies

Install the required packages:

```powershell
pip install streamlit python-dotenv langchain-openai langchain-core langgraph google-auth google-auth-oauthlib google-api-python-client
```

Alternatively, create a `requirements.txt` file containing:

```text
streamlit
python-dotenv
langchain-openai
langchain-core
langgraph
google-auth
google-auth-oauthlib
google-api-python-client
```

Then install:

```powershell
pip install -r requirements.txt
```

---

# 🔑 OpenAI API Configuration

The application loads environment variables using `python-dotenv`.

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o
```

The application reads:

```python
os.getenv("OPENAI_API_KEY")
```

and uses:

```python
os.getenv("OPENAI_MODEL", "gpt-4o")
```

### Security

Never commit your `.env` file to GitHub.

Add the following to `.gitignore`:

```text
.env
credentials.json
token.json
.venv/
__pycache__/
```

---

# 📅 Google Calendar API Setup

The application requires Google OAuth authentication.

## Step 1 — Open Google Cloud Console

Go to the Google Cloud Console and create or select a project.

Enable:

**Google Calendar API**

---

## Step 2 — Configure OAuth Consent Screen

Configure the OAuth consent screen for the Google account that will use the application.

---

## Step 3 — Create OAuth Credentials

Create:

**OAuth Client ID → Desktop App**

Download the credentials JSON file.

Rename it:

```text
credentials.json
```

Place it in the same directory as the Streamlit application.

Example:

```text
agentic-calendar-manager/
├── calendar_agent.py
├── credentials.json
├── .env
└── README.md
```

---

# 🔐 First Google Authentication

When the application needs Google Calendar access for the first time:

1. Start the Streamlit application.
2. The application checks for `token.json`.
3. If `token.json` does not exist, Google OAuth authentication starts.
4. A browser window opens.
5. Sign in with the Google account whose calendar you want to manage.
6. Grant the requested Calendar permission.
7. The application saves the authorization token as:

```text
token.json
```

Future runs can reuse the saved token.

The code also attempts to refresh an expired token when a refresh token is available.

---

# ▶️ Run the Application

Start the Streamlit application with:

```powershell
streamlit run calendar_agent.py
```

If your Python file has another name, replace it accordingly:

```powershell
streamlit run your_file_name.py
```

Streamlit normally opens the application in your browser.

---

# 💬 Example Prompts

## Create a meeting

```text
Book a meeting tomorrow at 3 PM
```

If no title is supplied, the application automatically generates a title similar to:

```text
Meeting - 11 Sep 2026 at 15:00
```

---

## Create a meeting with an attendee

```text
Book a project discussion tomorrow at 3 PM with example@gmail.com
```

The agent extracts the email address and passes it to the calendar booking tool.

---

## Specify a date

```text
Schedule a meeting on 2026-09-15 at 10:30 AM
```

---

## Check calendar availability

```text
What meetings do I have on 2026-09-15?
```

---

## Delete an event

```text
Delete event ID abc123
```

The application uses the Google Calendar event ID to delete the event.

---

# 🧠 Agent Architecture

The application uses LangGraph to connect the LLM with calendar tools.

```text
User
  │
  ▼
Streamlit Chat Interface
  │
  ▼
LangGraph Agent
  │
  ▼
OpenAI Chat Model
  │
  ├───────────────┐
  │               │
  ▼               ▼
Calendar Tools    Normal Response
  │
  ├── check_availability()
  ├── book_calendar()
  └── delete_calendar_event()
  │
  ▼
Google Calendar API
```

The LangGraph workflow contains:

```text
START
  │
  ▼
Agent
  │
  ├── Tool required ──► Tools ──► Agent
  │
  └── No tool ─────────► Final response
```

---

# 🛠️ Available Tools

## `check_availability()`

Checks events scheduled on a specified date in the primary Google Calendar.

The application retrieves calendar events between:

```text
00:00:00 +05:30
```

and

```text
23:59:59 +05:30
```

---

## `book_calendar()`

Creates and saves a Google Calendar event.

It supports:

- Date
- Time
- Title
- Attendee email addresses
- Google Meet conference creation
- Calendar invitation emails

The event is inserted into:

```text
calendarId="primary"
```

The application uses:

```text
sendUpdates="all"
```

so Google Calendar sends invitations to attendees.

---

## `delete_calendar_event()`

Deletes an event from the primary Google Calendar using its event ID.

---

# 🎥 Google Meet

When an event is created, the application requests Google Meet conference data.

If Google returns a video entry point, the application extracts the Meet URL and displays it in the final response.

The response can contain:

```text
Google Calendar Link: ...
Google Meet Link: ...
```

---

# 👥 Attendee Invitations

When an attendee email is supplied, the email is added to the event's Google Calendar attendee list.

Example:

```text
example@gmail.com
```

The application then uses:

```python
sendUpdates="all"
```

Google Calendar sends the invitation to the attendee.

### Important

The application does **not** directly write an event into another person's private calendar.

Instead:

1. The event is created in the organizer's calendar.
2. The recipient is added as an attendee.
3. Google Calendar sends an invitation.
4. The recipient's Google Calendar handles the invitation according to their calendar settings.

The recipient may therefore need to accept the invitation, depending on their Google Calendar configuration.

---

# 📝 Automatic Meeting Title

If the user does not provide a title, the application does not ask for one.

Instead, it generates a title based on the date and time.

Example:

```text
Meeting - 15 Sep 2026 at 15:00
```

This behavior is implemented inside `book_calendar()`.

---

# 🕐 Timezone

The application is configured for:

```python
USER_TIMEZONE = "Asia/Kolkata"
```

Google Calendar event start and end times use this timezone.

Each meeting has a default duration of:

```text
1 hour
```

---

# 🔄 Booking Workflow

When the user asks to book an event, the agent follows this general workflow:

```text
User booking request
        │
        ▼
Understand date/time/title/attendee
        │
        ▼
Convert relative date/time
        │
        ▼
Call book_calendar()
        │
        ▼
Create Google Calendar event
        │
        ├── Add attendee
        │
        ├── Send invitation
        │
        └── Create Google Meet
        │
        ▼
Verify event response
        │
        ▼
Return confirmation
```

The agent is instructed not to claim that an event was successfully booked unless the calendar booking tool returns a successful result.

---

# 🖥️ Streamlit Interface

The application provides:

- Application title
- Configuration sidebar
- OpenAI API status
- Google Calendar authentication information
- Conversation history
- User chat input
- Assistant responses

Example:

```text
📅 Agentic Calendar Manager

User:
Book a meeting tomorrow at 3 PM with example@gmail.com

Assistant:
Meeting created successfully...

Google Calendar Link: ...
Google Meet Link: ...
Invitation sent to: example@gmail.com
```

---

# 🔒 Security Best Practices

Do not upload or commit these files to a public repository:

```text
.env
credentials.json
token.json
```

Recommended `.gitignore`:

```text
.env
credentials.json
token.json
.venv/
__pycache__/
*.pyc
```

If an API key or OAuth credential is accidentally exposed, revoke or rotate it immediately.

---

# 🧪 Troubleshooting

## 1. `OPENAI_API_KEY` is missing

If the application reports that the OpenAI API key is missing, check that `.env` exists:

```text
OPENAI_API_KEY=your_key
```

Make sure the file is located in the project directory from which Streamlit is being run.

---

## 2. `credentials.json` is missing

If Google Calendar authentication fails, make sure:

```text
credentials.json
```

is located beside the Python application.

---

## 3. OAuth authentication fails

Check:

- Google Cloud project
- Google Calendar API enabled
- OAuth client type
- OAuth consent configuration
- Google account permissions
- `credentials.json` contents

If the existing token becomes invalid, remove:

```text
token.json
```

and authenticate again.

---

## 4. Event is created but recipient does not see it immediately

The application sends the attendee invitation through Google Calendar.

However, it does not directly insert an event into the recipient's private calendar.

The recipient's Google Calendar settings determine how the invitation is displayed.

Check:

- Recipient email address
- Spam/promotions folders
- Google Calendar invitation settings
- Whether the recipient needs to accept the invitation

---

## 5. Google Meet link is missing

A Meet link depends on Google Calendar successfully returning conference data.

Check:

- Google Calendar authentication
- Calendar API permissions
- Google account capabilities
- Event creation response

---

## 6. Streamlit command is not recognized

Try:

```powershell
python -m streamlit run calendar_agent.py
```

This is useful when the Streamlit executable is not available directly in the PATH.

---

# 🧹 Reset Google Authentication

To authenticate with another Google account, remove the locally generated token:

```text
token.json
```

Then start the application again:

```powershell
streamlit run calendar_agent.py
```

Google OAuth will run again.

---

# 📌 Important Notes

- The application operates on the authenticated Google account's **primary calendar**.
- Default meeting duration is **1 hour**.
- Timezone is **Asia/Kolkata**.
- Attendee invitations are sent using Google Calendar.
- The application should only report a successful booking after the calendar API confirms successful creation.
- The Google Meet link is generated as part of event creation when conference data is returned.
- Never expose your OpenAI API key, Google OAuth client secret, or `token.json`.

---

# 🚀 Future Enhancements

Possible improvements include:

- 📆 Select different Google calendars
- ⏱️ Custom meeting duration
- 🔁 Recurring events
- ✏️ Update existing events
- 👥 Multiple attendee management
- 📧 Optional event descriptions
- 📍 Add meeting locations
- 🔔 Configure reminders
- 🔎 Search events by title
- 📊 Calendar summary/dashboard
- 🧠 Better natural-language date parsing
- 🗓️ Free/busy time suggestions
- 🔐 Improved secrets management for deployment

---

# 📄 License

This project can be used and modified for educational, demonstration, and development purposes. Add an appropriate project-specific license before distributing it publicly.

---

## 👨‍💻 Project

**Agentic Calendar Manager**

Built using:

**Streamlit + OpenAI + LangGraph + Google Calendar API + Google Meet**
