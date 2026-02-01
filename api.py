from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import sqlite3
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

app = FastAPI(title="Journal App API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class JournalEntry(BaseModel):
    entry_date: str
    content: str


class JournalEntryResponse(BaseModel):
    id: int
    entry_date: str
    content: str
    entry_type: str
    created_at: str


class WeeklySummaryRequest(BaseModel):
    days: Optional[int] = 7


class WeeklySummaryResponse(BaseModel):
    week_start: str
    week_end: str
    summary: str
    summary_saved: bool


class WeeklyState(TypedDict):
    week_start: str
    week_end: str
    week_summary: str
    raw_logs: List[str]
    summary_saved: bool


async def fetch_logs_db():
    """Async wrapper for database fetch operation"""
    def _fetch():
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        conn = sqlite3.connect("my_journal.db")
        cursor = conn.cursor()
        
        query = """
        SELECT entry_date, content 
        FROM journal_entries 
        WHERE entry_date BETWEEN ? AND ? 
        AND (entry_type IS NULL OR entry_type = 'daily')
        ORDER BY entry_date ASC 
        """
        
        cursor.execute(query, (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")))
        logs = cursor.fetchall()
        conn.close()
        
        return logs, start_date, end_date
    
    return await asyncio.to_thread(_fetch)


def fetch_logs(state: WeeklyState) -> WeeklyState:
    """Synchronous version for LangGraph"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    conn = sqlite3.connect("my_journal.db")
    cursor = conn.cursor()
    
    query = """
    SELECT entry_date, content 
    FROM journal_entries 
    WHERE entry_date BETWEEN ? AND ? 
    AND (entry_type IS NULL OR entry_type = 'daily')
    ORDER BY entry_date ASC 
    """
    
    cursor.execute(query, (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")))
    logs = cursor.fetchall()
    conn.close()
    
    formatted_logs = [f"Date: {log[0]}\nEntry: {log[1]}\n\n" for log in logs]
    
    return {
        "raw_logs": formatted_logs,
        "week_start": start_date.strftime("%Y-%m-%d"),
        "week_end": end_date.strftime("%Y-%m-%d"),
    }


async def summarize_async(raw_logs: List[str], week_start: str, week_end: str) -> str:
    """Async wrapper for LLM summarization"""
    def _summarize():
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
        
        prompt = f"""
        You are a helpful assistant that summarizes a week's worth of journal entries. 
        Here are the entries for the week of {week_start} to {week_end}: 
        {raw_logs}

        Make sure that you are concise and to the point when you summarise. 
        

        Please write a weekly summary in **markdown format** that: 
        1. Highlights the key themes and patterns in the entries 
        2. Provides insights and analysis based on the entries 
        3. Offers actionable recommendations for improvement 
        4. Ends with a 1-sentence reflection on the week
        
        Format your response using markdown with:
        - Headings (##, ###) for sections
        - Bold text for emphasis
        - Bullet points for lists
        - Code blocks if referencing any specific items

        
        """
        
        response = llm.invoke(prompt)
        return response.content
    
    return await asyncio.to_thread(_summarize)


def summarize_node(state: WeeklyState) -> WeeklyState:
    """Synchronous version for LangGraph"""
    if not state["raw_logs"]:
        return {"week_summary": f"No entries found for this week from {state['week_start']} to {state['week_end']}"}
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    
    prompt = f"""
    You are a helpful assistant that summarizes a week's worth of journal entries. 
    Here are the entries for the week of {state['week_start']} to {state['week_end']}: 
    {state['raw_logs']}

    Make sure that you are concise and to the point when you summarise. 
    

    Please write a weekly summary in **markdown format** that: 
    1. Highlights the key themes and patterns in the entries 
    2. Provides insights and analysis based on the entries 
    3. Offers actionable recommendations for improvement 
    4. Ends with a 1-sentence reflection on the week
    
    Format your response using markdown with:
    - Headings (##, ###) for sections
    - Bold text for emphasis
    - Bullet points for lists
    - Code blocks if referencing any specific items

    
    """
    
    response = llm.invoke(prompt)
    
    return {"week_summary": response.content}


async def save_summary_db(summary: str):
    """Async wrapper for saving summary to database"""
    def _save():
        conn = sqlite3.connect("my_journal.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) FROM pragma_table_info('journal_entries') 
            WHERE name='entry_type'
        """)
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                ALTER TABLE journal_entries 
                ADD COLUMN entry_type TEXT DEFAULT 'daily'
            """)
        
        cursor.execute("""
            INSERT INTO journal_entries (entry_date, content, entry_type) 
            VALUES (?, ?, 'weekly_summary')
        """, (datetime.now().strftime("%Y-%m-%d"), summary))
        
        conn.commit()
        conn.close()
    
    await asyncio.to_thread(_save)


def save_summary(state: WeeklyState) -> WeeklyState:
    """Synchronous version for LangGraph"""
    conn = sqlite3.connect("my_journal.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT COUNT(*) FROM pragma_table_info('journal_entries') 
        WHERE name='entry_type'
    """)
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            ALTER TABLE journal_entries 
            ADD COLUMN entry_type TEXT DEFAULT 'daily'
        """)
    
    cursor.execute("""
        INSERT INTO journal_entries (entry_date, content, entry_type) 
        VALUES (?, ?, 'weekly_summary')
    """, (datetime.now().strftime("%Y-%m-%d"), state["week_summary"]))
    
    conn.commit()
    conn.close()
    
    return {"summary_saved": True}


@app.get("/")
async def read_root():
    return {"message": "Journal App API", "version": "1.0"}


@app.get("/entries", response_model=List[JournalEntryResponse])
async def get_entries(entry_type: Optional[str] = None, limit: Optional[int] = None):
    """
    Fetch journal entries. 
    - entry_type: Filter by 'daily' or 'weekly_summary' (optional)
    - limit: Limit number of results (optional)
    """
    try:
        def _fetch_entries():
            conn = sqlite3.connect("my_journal.db")
            cursor = conn.cursor()
            
            query = "SELECT id, entry_date, content, entry_type, created_at FROM journal_entries"
            params = []
            
            if entry_type:
                query += " WHERE entry_type = ?"
                params.append(entry_type)
            
            query += " ORDER BY entry_date DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor.execute(query, params)
            entries = cursor.fetchall()
            conn.close()
            return entries
        
        entries = await asyncio.to_thread(_fetch_entries)
        
        return [
            {
                "id": entry[0],
                "entry_date": entry[1],
                "content": entry[2],
                "entry_type": entry[3] or "daily",
                "created_at": entry[4]
            }
            for entry in entries
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/entries", response_model=JournalEntryResponse)
async def create_entry(entry: JournalEntry):
    """Create a new journal entry"""
    try:
        def _create_entry():
            conn = sqlite3.connect("my_journal.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO journal_entries (entry_date, content, entry_type) 
                VALUES (?, ?, 'daily')
            """, (entry.entry_date, entry.content))
            
            entry_id = cursor.lastrowid
            conn.commit()
            
            cursor.execute("""
                SELECT id, entry_date, content, entry_type, created_at 
                FROM journal_entries WHERE id = ?
            """, (entry_id,))
            
            new_entry = cursor.fetchone()
            conn.close()
            return new_entry
        
        new_entry = await asyncio.to_thread(_create_entry)
        
        return {
            "id": new_entry[0],
            "entry_date": new_entry[1],
            "content": new_entry[2],
            "entry_type": new_entry[3],
            "created_at": new_entry[4]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-summary", response_model=WeeklySummaryResponse)
async def generate_summary(request: WeeklySummaryRequest = WeeklySummaryRequest()):
    """Generate a weekly summary using async operations"""
    try:
        # Fetch logs asynchronously
        logs, start_date, end_date = await fetch_logs_db()
        
        if not logs:
            return {
                "week_start": start_date.strftime("%Y-%m-%d"),
                "week_end": end_date.strftime("%Y-%m-%d"),
                "summary": f"No entries found for this week from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                "summary_saved": False
            }
        
        formatted_logs = [f"Date: {log[0]}\nEntry: {log[1]}\n\n" for log in logs]
        
        # Generate summary asynchronously
        summary = await summarize_async(
            formatted_logs, 
            start_date.strftime("%Y-%m-%d"), 
            end_date.strftime("%Y-%m-%d")
        )
        
        # Save summary asynchronously
        await save_summary_db(summary)
        
        return {
            "week_start": start_date.strftime("%Y-%m-%d"),
            "week_end": end_date.strftime("%Y-%m-%d"),
            "summary": summary,
            "summary_saved": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/summaries", response_model=List[JournalEntryResponse])
async def get_summaries(limit: Optional[int] = 10):
    """Fetch weekly summaries only"""
    return await get_entries(entry_type="weekly_summary", limit=limit)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
