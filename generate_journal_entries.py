import sqlite3
import random
from datetime import date, timedelta

def generate_dummy_data():
    # 1. Setup Date Range
    start_date = date(2026, 1, 1)
    end_date = date(2026, 1, 31)
    delta = end_date - start_date

    # 2. Content Templates
    activities = [
        "Went for a run in the park.", "Had a long meeting with the dev team.", 
        "Read a few chapters of a sci-fi novel.", "Cooked a new pasta recipe.", 
        "Spent the evening debugging a weird SQL error.", "Visited parents for dinner.",
        "Watched a documentary on space.", "Felt really productive today.",
        "Struggled to focus this morning.", "Went grocery shopping.",
        "Started a new side project.", "Cleared out my email inbox."
    ]

    feelings = [
        "Feeling great and energetic.", "A bit tired but satisfied.", 
        "Stressed about deadlines.", "Feeling surprisingly calm.", 
        "Excited for the weekend.", "Just wanted to sleep all day.",
        "Proud of what I accomplished.", "Feeling a bit anxious about the future.",
        "Happy with my progress."
    ]

    # 3. Connect/Create Database
    conn = sqlite3.connect("my_journal.db")
    cursor = conn.cursor()
    
    # Initialize Table
    cursor.execute("DROP TABLE IF EXISTS journal_entries")
    cursor.execute("""
        CREATE TABLE journal_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_date DATE NOT NULL,
            content TEXT NOT NULL,
            entry_type TEXT DEFAULT 'daily',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 4. Generate and Insert Entries
    print(f"Generating entries from {start_date} to {end_date}...")
    
    for i in range(delta.days + 1):
        current_day = start_date + timedelta(days=i)
        
        # Mix snippets to make it look unique
        activity = random.choice(activities)
        feeling = random.choice(feelings)
        # 50% chance to add a second activity
        extra = random.choice(activities) if random.random() > 0.5 else ""
        
        content = f"{activity} {extra} {feeling}"
        
        cursor.execute(
            "INSERT INTO journal_entries (entry_date, content, entry_type) VALUES (?, ?, ?)", 
            (current_day.strftime("%Y-%m-%d"), content, 'daily')
        )

    conn.commit()
    conn.close()
    print("Success! Database 'my_journal.db' created with 31 entries.")

if __name__ == "__main__":
    generate_dummy_data()
