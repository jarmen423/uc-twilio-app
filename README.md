# UC SMS Health Tracker

A production-ready Flask application that serves as a personal SMS health tracker for Ulcerative Colitis symptoms using the Twilio API.

## Features

- 📱 **Daily SMS Prompts**: Automated daily text asking about symptoms
- 📝 **Symptom Logging**: Parse and store symptom reports with urgency scores
- 📊 **Weekly Summaries**: Text "summary" to get a 7-day report
- 🔗 **Quick Access**: Text "link" to get your data spreadsheet URL
- 💾 **Flexible Storage**: Google Sheets (preferred) or SQLite fallback

## Quick Start

### 1. Clone and Install

```bash
git clone <repo-url>
cd uc-texting-app
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

Required variables:
- `TWILIO_ACCOUNT_SID` - Your Twilio Account SID
- `TWILIO_AUTH_TOKEN` - Your Twilio Auth Token
- `SENDER_PHONE` - Your Twilio phone number (+1XXXXXXXXXX)
- `TARGET_PHONE` - Your personal phone number (+1XXXXXXXXXX)

Optional (for Google Sheets):
- `GOOGLE_CREDENTIALS` - Service account JSON as a string
- `GOOGLE_SHEET_URL` - URL of your Google Sheet

### 3. Run the Application

```bash
python app.py
```

The server starts on `http://localhost:5000`.

### 4. Expose for Twilio (Development)

Use ngrok to create a public URL:

```bash
ngrok http 5000
```

Configure your Twilio phone number's webhook URL to:
`https://your-ngrok-url.ngrok.io/sms`

## Usage

### Logging Symptoms

Simply reply to the daily prompt with your symptom report:

```
Had 3 BMs today, urgency 6/10, some cramping
```

The app will:
- Extract the urgency score (6)
- Log the full message with timestamp
- Reply: "Logged. Hope you feel better. 💙"

### Commands

| Text | Action |
|------|--------|
| `link` or `sheet` | Get your Google Sheet URL |
| `summary` or `last week` | Get 7-day summary with averages |

### Summary Example

```
Last 7 days:
Mon 12/23: 5/10
Tue 12/24: 3/10
Wed 12/25: 7/10
Thu 12/26: 4/10
Avg: 4.8/10
```

## Project Structure

```
uc-texting-app/
├── app.py              # Flask application entry point
├── config.py           # Configuration and environment loading
├── scheduler.py        # APScheduler for daily prompts
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
│
├── database/           # Data persistence layer
│   ├── db_interface.py # Unified database interface
│   ├── sheets_handler.py # Google Sheets operations
│   └── sqlite_handler.py # SQLite fallback
│
├── sms/                # SMS handling
│   ├── twilio_client.py # Twilio API wrapper
│   └── message_parser.py # Message parsing
│
└── utils/              # Utilities
    └── formatters.py   # Report formatting
```

## Google Sheets Setup

1. Create a project in [Google Cloud Console](https://console.cloud.google.com)
2. Enable the Google Sheets API
3. Create a Service Account and download the JSON key
4. Share your Google Sheet with the service account email
5. Set `GOOGLE_CREDENTIALS` to the JSON content (as a single line)
6. Set `GOOGLE_SHEET_URL` to your sheet's URL

## Production Deployment

For production, use gunicorn:

```bash
gunicorn app:app --bind 0.0.0.0:5000 --workers 1
```

Note: Use only 1 worker to prevent duplicate scheduler instances.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sms` | POST | Twilio webhook for incoming SMS |
| `/health` | GET | Health check endpoint |

## License

MIT License
