# 📔 Personal Journal App

A full-stack journal application with AI-powered weekly summaries using LangGraph, FastAPI, and Streamlit.

## Features

- ✍️ **Write Daily Entries**: Create and store journal entries with dates
- 📖 **View Entries**: Browse all your journal entries with filtering options
- 🤖 **AI Summaries**: Generate intelligent weekly summaries using OpenAI GPT-4o-mini
- 💾 **Persistent Storage**: SQLite database for reliable data storage
- 🎨 **Modern UI**: Clean Streamlit interface for easy interaction

## Tech Stack

- **Backend**: FastAPI
- **Frontend**: Streamlit
- **AI Workflow**: LangGraph
- **LLM**: OpenAI GPT-4o-mini
- **Database**: SQLite

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

Get your API key from: https://platform.openai.com/api-keys

### 3. Generate Sample Data (Optional)

```bash
python generate_journal_entries.py
```

This creates 31 sample journal entries for testing.

## Running the Application

### Step 1: Start the FastAPI Backend

In one terminal:

```bash
python api.py
```

The API will be available at: `http://localhost:8000`

You can view the API docs at: `http://localhost:8000/docs`

### Step 2: Start the Streamlit Frontend

In another terminal:

```bash
streamlit run streamlit_app.py
```

The Streamlit app will open in your browser at: `http://localhost:8501`

## API Endpoints

### GET `/entries`
Fetch journal entries
- Query params: `entry_type` (daily/weekly_summary), `limit`

### POST `/entries`
Create a new journal entry
- Body: `{"entry_date": "YYYY-MM-DD", "content": "text"}`

### POST `/generate-summary`
Generate a weekly summary using LangGraph
- Returns: AI-generated summary of the last 7 days

### GET `/summaries`
Fetch weekly summaries only
- Query params: `limit`

## Project Structure

```
JournalApp/
├── api.py                      # FastAPI backend
├── streamlit_app.py            # Streamlit frontend
├── journal_logic.py            # Original LangGraph workflow
├── generate_journal_entries.py # Sample data generator
├── fetch_journal_entries.py    # Database query utility
├── my_journal.db              # SQLite database
├── .env                       # Environment variables
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Database Schema

```sql
CREATE TABLE journal_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_date DATE NOT NULL,
    content TEXT NOT NULL,
    entry_type TEXT DEFAULT 'daily',  -- 'daily' or 'weekly_summary'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Usage

1. **Create Entry**: Go to "New Entry" tab, write your thoughts, and save
2. **View Entries**: Browse all entries in the "View Entries" tab
3. **Generate Summary**: Click "Generate Summary" to create an AI-powered weekly analysis

## LangGraph Workflow

The weekly summary generation follows this workflow:

```
START → fetch_logs → summarize_node → save_summary → END
```

1. **fetch_logs**: Queries last 7 days of daily entries
2. **summarize_node**: Sends entries to OpenAI for analysis
3. **save_summary**: Stores the summary in the database

## Notes

- Weekly summaries are automatically saved to the database
- The fetch query filters out weekly summaries to avoid recursive analysis
- All entries are stored with `entry_type` to distinguish daily logs from summaries

## Troubleshooting

**Connection Error**: Make sure the FastAPI server is running on port 8000

**OpenAI Error**: Verify your API key is correctly set in the `.env` file

**Database Error**: Delete `my_journal.db` and regenerate with `generate_journal_entries.py`

## License

MIT
